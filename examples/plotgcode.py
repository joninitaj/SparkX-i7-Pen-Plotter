# Shared output for the example generators: orders strokes, writes SVG, a PNG
# preview and plotter G-code for the SparkX i7 pen plotter.
#
# Speeds vary along each stroke: long straight lines are drawn at `draw`, tight
# curves, corners and tiny strokes (letters, details) slow down to `detail`,
# and pen-up travel runs at `travel`.
# MIT licence (see LICENSE.md).
import math, os
import numpy as np

#            travel  draw  detail  accel  corner
PRESETS = {
    "fine":   (200,    50,    25,   1500,   4),
    "normal": (300,    90,    40,   3000,   5),
    "fast":   (400,   160,    70,   5000,   8),
}

def speeds_for(p, vmax, vmin):
    """per-segment speed for stroke p (n points -> n-1 speeds)."""
    p = np.asarray(p, float); n = len(p) - 1
    seg = p[1:] - p[:-1]; L = np.hypot(seg[:, 0], seg[:, 1]) + 1e-9
    turn = np.zeros(n + 1)                                  # turning angle at each vertex
    if n > 1:
        u = seg/L[:, None]
        turn[1:-1] = np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1), -1, 1)))
    # curvature over ~1.5 mm: angle turned per mm near each vertex
    cum = np.concatenate([[0], np.cumsum(L)])
    v = np.empty(n)
    for i in range(n):
        lo = np.searchsorted(cum, cum[i] - 1.5); hi = np.searchsorted(cum, cum[i+1] + 1.5)
        bend = turn[max(lo, 0):min(hi + 1, n + 1)].sum()/max(cum[min(hi, n)] - cum[max(lo, 0)], 0.5)   # deg per mm
        f = 1.0 - min(1.0, bend/25.0)
        v[i] = vmin + (vmax - vmin)*f
    total = cum[-1]
    if total < 6.0: v = np.minimum(v, vmin + (vmax - vmin)*total/6.0)   # tiny strokes: letters, ticks
    for i in range(min(3, n)):                              # ease in after the pen drops
        v[i] = min(v[i], vmin + (vmax - vmin)*cum[i]/3.0)
    return np.round(v/5)*5

def write_all(paths, W, H, name, outdir, title=None, preset="normal", travel=None, draw=None, detail=None,
              accel=None, corner=None, origin=(33.0, 16.0), offset=(6.35, -88.0), touch=10.0, press=0.6, lift=0.6,
              wait=45, join=0.4, hop=3.0, keep_order=False):
    """paths: list of [(x, y), ...] in mm, y up, inside 0..W x 0..H."""
    t_, d_, de_, a_, c_ = PRESETS[preset]
    travel = travel or t_; draw = draw or d_; detail = detail or de_; accel = accel or a_; corner = corner or c_
    paths = [np.asarray(p, float) for p in paths if len(p) > 1]
    GR = 0.25
    OW, OH = int(W/GR) + 4, int(H/GR) + 4
    ink = np.zeros((OH, OW), bool)
    for p in paths:                                        # raster of all ink, for invisible pen-down hops
        for a, b in zip(p, p[1:]):
            n = max(2, int(math.dist(a, b)/GR) + 1)
            for t in np.linspace(0, 1, n):
                x, y = a + (b - a)*t
                ink[min(OH-1, max(0, int(y/GR))), min(OW-1, max(0, int(x/GR)))] = True
    from scipy import ndimage
    inkd = ndimage.binary_dilation(ink, iterations=1)
    def over_ink(a, b):
        n = max(2, int(math.dist(a, b)/GR))
        for t in np.linspace(0, 1, n):
            x, y = a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t
            if not inkd[min(OH-1, max(0, int(y/GR))), min(OW-1, max(0, int(x/GR)))]: return False
        return True

    if keep_order:
        ordered = paths
    else:                                                  # nearest neighbour, prefers hops that stay on ink
        ends = np.array([[p[0][0], p[0][1], p[-1][0], p[-1][1]] for p in paths])
        alive = np.ones(len(paths), bool); ordered = []; cur = (0.0, H)
        for _ in range(len(paths)):
            d0 = np.hypot(ends[:, 0] - cur[0], ends[:, 1] - cur[1]); d1 = np.hypot(ends[:, 2] - cur[0], ends[:, 3] - cur[1])
            d0[~alive] = d1[~alive] = 1e9
            dm = np.minimum(d0, d1); i = int(np.argmin(dm)); rev = d1[i] < d0[i]
            if dm[i] >= join:
                for j in np.argsort(dm)[:10]:
                    if dm[j] >= hop: break
                    r = d1[j] < d0[j]; q = (ends[j, 2], ends[j, 3]) if r else (ends[j, 0], ends[j, 1])
                    if over_ink(cur, q): i, rev = int(j), r; break
            alive[i] = False
            p = paths[i][::-1] if rev else paths[i]
            ordered.append(p); cur = tuple(p[-1])

    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, name)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{H:.1f}mm" viewBox="0 0 {W:.2f} {H:.2f}">',
           '<g fill="none" stroke="#123" stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round">']
    for p in ordered: svg.append('<polyline points="' + " ".join(f"{x:.2f},{H-y:.2f}" for x, y in p) + '"/>')
    svg.append("</g></svg>")
    open(base + ".svg", "w", encoding="utf-8").write("\n".join(svg))
    try:
        from PIL import Image, ImageDraw
        SC = 8
        im = Image.new("RGB", (int(W*SC) + 40, int(H*SC) + 40), (252, 252, 248)); dr = ImageDraw.Draw(im)
        for p in ordered: dr.line([(x*SC + 20, (H - y)*SC + 20) for x, y in p], fill=(20, 40, 110), width=3, joint="curve")
        im.save(base + "_preview.png")
    except ImportError:
        pass

    ox, oy = origin; fx, fy = offset
    def nz(p): return (ox + p[0] - fx, oy + p[1] - fy)
    zd, zu = touch - press, touch + lift
    VZ = 20
    g = [f"; SparkX i7 pen plotter - {title or name}, {W:.0f} x {H:.0f} mm",
         f"; preset {preset}: travel {travel}, draw {draw}, detail {detail} mm/s, accel {accel}", "G21", "G90",
         "M104 S0 ; nozzle heater off", "M140 S0 ; bed heater off",
         f"SET_VELOCITY_LIMIT VELOCITY={max(travel, draw):.0f} ACCEL={accel:.0f} SQUARE_CORNER_VELOCITY={corner}",
         "G28 ; home - pen pulled up / off, nothing on the bed", "G0 Z40 F600"]
    x, y = nz(ordered[0][0])
    g += [f"G0 X{x:.2f} Y{y:.2f} F{travel*60:.0f}", f"G0 Z{touch} F{VZ*60}",
          f"M117 Tape paper, drop the pen onto it ({wait}s)", f"G4 P{wait*1000}", "M117 Drawing..."]
    draw_t, draw_len, lifts, last = 0.0, 0.0, 0, None
    for p in ordered:
        x, y = nz(p[0]); d = math.dist(last, p[0]) if last is not None else 1e9
        if d < join or (d < hop and over_ink(last, p[0])):
            g.append(f"G1 X{x:.2f} Y{y:.2f} F{detail*60:.0f}"); fcur = detail
        else:
            lifts += 1
            g += [f"G0 Z{zu:.2f} F{VZ*60}", f"G0 X{x:.2f} Y{y:.2f} F{travel*60:.0f}", f"G1 Z{zd:.2f} F{VZ*60}"]; fcur = None
        v = speeds_for(p, draw, detail)
        for (a, b), s in zip(zip(p, p[1:]), v):
            L = math.dist(a, b); draw_len += L; draw_t += L/s
            x, y = nz(b)
            if s != fcur: g.append(f"G1 X{x:.2f} Y{y:.2f} F{s*60:.0f}"); fcur = s
            else: g.append(f"G1 X{x:.2f} Y{y:.2f}")
        last = tuple(p[-1])
    g += [f"G0 Z40 F{VZ*60}", "SET_VELOCITY_LIMIT VELOCITY=500 ACCEL=10000 SQUARE_CORNER_VELOCITY=12",
          "M117 Done - pull the pen up / off now", "G4 P15000"]
    open(base + ".gcode", "w").write("\n".join(g) + "\n")
    xs = [nz(pt)[0] for p in ordered for pt in p]; ys = [nz(pt)[1] for p in ordered for pt in p]
    zt = 2*(math.sqrt((zu - zd)/100.0)*2)
    est = draw_t*1.15 + lifts*(zt + 0.15) + wait + 15
    print(f"{name} [{preset}]: {len(ordered)} strokes, pen lifts {lifts}, drawn {draw_len/1000:.1f} m, "
          f"nozzle X {min(xs):.1f}..{max(xs):.1f} Y {min(ys):.1f}..{max(ys):.1f}, ~{est/60:.0f} min to plot")
