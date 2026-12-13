# Image -> pen drawing. Turns any photo or painting into a hand-drawn-looking pen
# drawing: strokes follow the forms in the picture (flow-field hatching), get denser
# where the picture is darker, cross-hatch in the shadows, plus contour lines.
# Speeds: --preset fine | normal | fast (detail strokes always slow down).
# Writes <name>.svg (use it in i7-plotter.html, "Actual size"), <name>.gcode
# (ready to plot) and <name>_preview.png.
#
# Needs: pip install numpy opencv-python scipy pillow
# Run:   python image_to_plot.py picture.jpg [--name out] [--width 200] [--height 140]
#        [--crop x0,y0,x1,y1 (fractions)] [--detail 1.0] [--contrast 1.0] [--preset normal]
# MIT licence (see LICENSE.md).
import argparse, math, os, time, random
import numpy as np, cv2
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("--name", default=None)
ap.add_argument("--width", type=float, default=200.0, help="drawing width, mm")
ap.add_argument("--height", type=float, default=140.0, help="max drawing height, mm")
ap.add_argument("--crop", default="0,0,1,1", help="x0,y0,x1,y1 as fractions of the image")
ap.add_argument("--detail", type=float, default=1.0, help=">1 = denser lines (slower), <1 = lighter")
ap.add_argument("--contrast", type=float, default=1.0)
ap.add_argument("--flowbias", type=float, default=6.0, help="higher = straighter hatching, lower = strokes follow the forms more")
ap.add_argument("--gamma", type=float, default=1.4, help=">1 = lighter mid-tones, <1 = darker")
ap.add_argument("--sharpen", type=float, default=0.8, help="local contrast boost (faces, folds)")
ap.add_argument("--stop", action="store_true", help="hatching stops at outlines (engraving look)")
ap.add_argument("--edges", type=float, default=1.0, help="contour line amount, 0 = none")
ap.add_argument("--preset", default="normal", choices=["fine", "normal", "fast"], help="speed preset (see plotgcode.py)")
ap.add_argument("--origin", default="33,16", help="where the drawing's lower-left lands, pen coords, mm")
ap.add_argument("--offset", default="6.35,-88.0", help="pen minus nozzle, mm")
ap.add_argument("--touch", type=float, default=10.0)
ap.add_argument("--wait", type=int, default=45)
ap.add_argument("--outdir", default=os.path.dirname(os.path.abspath(__file__)))
A = ap.parse_args()
NAME = A.name or os.path.splitext(os.path.basename(A.image))[0]
t0 = time.time()
rng = random.Random(3)

# ---------------- load, crop, tone ----------------
img = cv2.imdecode(np.fromfile(A.image, np.uint8), cv2.IMREAD_GRAYSCALE)
c = [float(v) for v in A.crop.split(",")]
h0, w0 = img.shape
img = img[int(c[1]*h0):int(c[3]*h0), int(c[0]*w0):int(c[2]*w0)]
W = A.width; H = min(A.height, W*img.shape[0]/img.shape[1]); W = min(W, H*img.shape[1]/img.shape[0])
PX = 8.0                                                    # pixels per mm for the analysis
gw, gh = int(W*PX), int(H*PX)
UP = max(1.0, gw/img.shape[1])                              # >1 when a small crop is enlarged
img = cv2.resize(img, (gw, gh), interpolation=cv2.INTER_AREA if UP <= 1 else cv2.INTER_CUBIC)
img = cv2.createCLAHE(clipLimit=1.0*A.contrast, tileGridSize=(8, 8)).apply(img)
g = img.astype(float)/255.0
dark = ndimage.gaussian_filter(1.0 - g, 1.2)
dark = dark + A.sharpen*(dark - ndimage.gaussian_filter(dark, 5.0))     # keep local detail (faces, folds)
lo, hi = np.percentile(dark, 3), np.percentile(dark, 99.5)
dark = np.clip((dark - lo)/(hi - lo), 0, 1)**A.gamma

# direction field: along the edges (structure tensor, smoothed for flowing strokes)
gs = ndimage.gaussian_filter(g, 2.0)
gx, gy = ndimage.sobel(gs, 1), ndimage.sobel(gs, 0)
S = 16.0
jxx, jxy, jyy = (ndimage.gaussian_filter(a, S) for a in (gx*gx, gx*gy, gy*gy))
bias = A.flowbias*float(np.median(gx*gx + gy*gy))                                                # flat areas lean to a 35 deg hatch
jxx = jxx + bias*math.sin(math.radians(35))**2; jyy = jyy + bias*math.cos(math.radians(35))**2
jxy = jxy - bias*math.sin(math.radians(35))*math.cos(math.radians(35))
theta = 0.5*np.arctan2(2*jxy, jxx - jyy) + math.pi/2        # image coords (x right, y down)
FX, FY = np.cos(theta), -np.sin(theta)                       # -> mm coords (y up)

def at(a, x, y):
    i = min(gh - 1, max(0, int((H - y)*PX))); j = min(gw - 1, max(0, int(x*PX)))
    return a[i, j]

# ---------------- evenly spaced streamlines (Jobard-Lefer), several layers ----------------
GR = 0.25                                                   # occupancy grid, mm
OW, OH = int(W/GR) + 2, int(H/GR) + 2
ink = np.zeros((OH, OW), bool)                              # every stroke, for pen-down hops

def layer(rot, thr, smin, smax, maxlen=70.0, step=0.5):
    occ = np.zeros((OH, OW), bool)
    smin /= A.detail; smax /= A.detail
    cr, sr = math.cos(rot), math.sin(rot)
    def sep(x, y):
        d = at(dark, x, y)
        if d < thr: return None
        return smin + (smax - smin)*(1 - (d - thr)/(1 - thr))**1.5
    def free(x, y, r):
        i, j = int(y/GR), int(x/GR); k = max(1, int(r/GR))
        return not occ[max(0, i-k):i+k+1, max(0, j-k):j+k+1].any()
    def dirn(x, y, px, py):
        fx, fy = at(FX, x, y), at(FY, x, y)
        fx, fy = fx*cr - fy*sr, fx*sr + fy*cr
        if fx*px + fy*py < 0: fx, fy = -fx, -fy
        return fx, fy
    def trace(x, y, dx, dy):
        pts = []; length = 0.0
        while length < maxlen:
            fx, fy = dirn(x, y, dx, dy)
            mx, my = x + fx*step/2, y + fy*step/2           # RK2
            if not (0 < mx < W and 0 < my < H): break
            fx2, fy2 = dirn(mx, my, fx, fy)
            if fx2*dx + fy2*dy < 0.3: break                 # turn too sharp
            nx, ny = x + fx2*step, y + fy2*step
            if not (0.5 < nx < W - 0.5 and 0.5 < ny < H - 0.5): break
            if A.stop and wall[int(ny/GR), int(nx/GR)] and length > 0: break   # stop at an outline, like an engraver
            s = sep(nx, ny)
            if s is None or not free(nx, ny, 0.55*s): break
            pts.append((nx, ny)); x, y, dx, dy = nx, ny, fx2, fy2; length += step
        return pts
    lines, queue = [], []
    def try_seed(x, y):
        s = sep(x, y)
        if s is None or not free(x, y, s*0.9): return
        fx, fy = dirn(x, y, 1, 0)
        fwd = trace(x, y, fx, fy); back = trace(x, y, -fx, -fy)
        pts = back[::-1] + [(x, y)] + fwd
        if len(pts)*step < 0.9: return
        for px, py in pts: occ[int(py/GR), int(px/GR)] = True; ink[int(py/GR), int(px/GR)] = True
        lines.append(pts)
        for k in range(0, len(pts), 3):                     # new seeds beside this line
            px, py = pts[k]; s = sep(px, py) or smax
            fx, fy = dirn(px, py, 1, 0)
            s1, s2 = s*rng.uniform(0.9, 1.12), s*rng.uniform(0.9, 1.12)   # slight irregularity, like a hand
            queue.append((px - fy*s1, py + fx*s1)); queue.append((px + fy*s2, py - fx*s2))
    gstep = max(1.0, smin*2)
    for yy in np.arange(gstep/2, H, gstep):
        for xx in np.arange(gstep/2, W, gstep):
            try_seed(xx, yy)
            while queue:
                qx, qy = queue.pop()
                if 0.5 < qx < W - 0.5 and 0.5 < qy < H - 0.5: try_seed(qx, qy)
    return lines

wall = np.zeros((OH, OW), bool)                             # hatching stops at these lines
contours = []
# ---------------- contour lines (edges) ----------------
if A.edges > 0:
    # ink lines (difference of Gaussians): picks the dark lines an artist would draw -
    # creases, eyes, mouths, outlines on the dark side - once, not as a double edge
    gl = img.astype(float)/255.0
    sg = 1.0*UP                                             # line scale follows the source resolution
    dog = ndimage.gaussian_filter(gl, sg) - ndimage.gaussian_filter(gl, sg*1.8)
    m = ndimage.gaussian_filter(gl, 12); sd = np.sqrt(np.maximum(ndimage.gaussian_filter(gl*gl, 12) - m*m, 0)) + 0.03
    dogn = dog/sd                                           # local contrast: faces count as much as armour
    from skimage.filters import apply_hysteresis_threshold
    from skimage.morphology import skeletonize, remove_small_objects
    # strong lines plus the weaker parts that connect to them, so strokes stay whole
    e = apply_hysteresis_threshold(-dogn, -np.percentile(dogn, 14.0*A.edges), -np.percentile(dogn, 6.0*A.edges))
    e = remove_small_objects(e, int(1.5*PX))
    e = ndimage.binary_closing(e, np.ones((3, 3)))          # bridge 1-pixel gaps
    e = skeletonize(e)
    ys, xs = np.nonzero(e)
    pix = set(zip(ys.tolist(), xs.tolist()))
    NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    deg = {p: sum((p[0]+a, p[1]+b) in pix for a, b in NB) for p in pix}
    seen = set()
    starts = [p for p in pix if deg[p] == 1] + list(pix)
    for s in starts:
        if s in seen: continue
        run = [s]; seen.add(s); cur = s
        while True:
            nxt = [(cur[0]+a, cur[1]+b) for a, b in NB if (cur[0]+a, cur[1]+b) in pix and (cur[0]+a, cur[1]+b) not in seen]
            if not nxt: break
            cur = nxt[0]; seen.add(cur); run.append(cur)
        if len(run) >= 1.0*PX:                              # >= 1.2 mm
            pts = [(j/PX, H - i/PX) for i, j in run]
            k = np.array(pts); k = ndimage.uniform_filter1d(k, 3, axis=0, mode="nearest")
            pts = [tuple(p) for p in k]
            contours.append(pts)
            for px, py in pts:
                ii, jj = int(py/GR), int(px/GR)
                if 0 <= ii < OH and 0 <= jj < OW: ink[ii, jj] = True; wall[ii, jj] = True

paths = []
paths += layer(0.0, 0.34, 0.55, 2.6)                        # along the forms
paths += layer(math.pi/3, 0.66, 0.65, 2.0)                  # crossing at 60 deg: shadows
paths += layer(-math.pi/3, 0.88, 0.7, 1.5)                  # deepest shadows
n_hatch = len(paths)

paths += contours

# ---------------- simplify, write ----------------
def rdp(pts, eps=0.05):
    a = np.asarray(pts)
    if len(a) < 3: return a
    keep = np.zeros(len(a), bool); keep[0] = keep[-1] = True
    stack = [(0, len(a) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        p, q = a[i], a[j]; d = q - p; n = math.hypot(*d) or 1e-9
        dist = np.abs(d[0]*(a[i+1:j, 1] - p[1]) - d[1]*(a[i+1:j, 0] - p[0]))/n
        k = int(np.argmax(dist))
        if dist[k] > eps: keep[i+1+k] = True; stack += [(i, i+1+k), (i+1+k, j)]
    return a[keep]
paths = [rdp(p) for p in paths if len(p) > 1]
print(f"{len(paths)} strokes ({n_hatch} hatching), built in {time.time()-t0:.0f}s")
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plotgcode import write_all
write_all(paths, W, H, NAME, A.outdir, title=NAME, preset=A.preset, wait=A.wait, touch=A.touch,
          origin=tuple(float(v) for v in A.origin.split(",")), offset=tuple(float(v) for v in A.offset.split(",")), hop=4.0)
