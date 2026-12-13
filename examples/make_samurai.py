# Detailed samurai portrait (armour bust, sun, clouds, mountains, sword, blossoms),
# drawn with hidden-line removal and written straight to plotter G-code.
# Needs: pip install shapely numpy
# Run: python make_samurai.py  -> samurai.svg + samurai.gcode
# MIT licence (see LICENSE.md).
import math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, CX = 200.0, 140.0, 100.0      # sheet frame, mm; CX = mirror axis
ORIGIN = (33.0, 16.0)               # where the frame's lower-left corner lands on the bed (pen coords)
OFF = (6.35, -88.0)                 # pen offset: pen = nozzle + OFF
Z_TOUCH, PRESS, LIFT = 10.0, 0.6, 0.6
V_DRAW, V_TRAVEL, V_Z, ACCEL, SCV = 120, 300, 20, 5000, 8
WAIT = int(os.environ.get("WAIT", "45"))
JOIN = 0.4                          # strokes closer than this are drawn without lifting
HOP = 5.0                           # ...and up to this far if the jump only runs over ink that is drawn anyway

# ---------------- geometry helpers ----------------
def bez(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array(p, float) for p in (p0, p1, p2, p3)]
    q = (1-t)**3*P[0] + 3*(1-t)**2*t*P[1] + 3*(1-t)*t**2*P[2] + t**3*P[3]
    return [tuple(r) for r in q]

def chain(*segs):
    pts = []
    for s in segs: pts += list(s) if not pts else list(s)[1:]
    return pts

def mir(pts): return [(2*CX - x, y) for x, y in pts]
def mirg(g): return affinity.scale(g, -1, 1, origin=(CX, 0))

def sym(half):
    """half outline from a point on the axis (top) to a point on the axis (bottom) -> closed polygon."""
    return Polygon(half + mir(half)[::-1][1:-1])

def circ(c, r, n=None):
    n = n or max(12, int(2*math.pi*r/0.8))
    return [(c[0] + r*math.cos(2*math.pi*i/n), c[1] + r*math.sin(2*math.pi*i/n)) for i in range(n+1)]

def ring(g):
    """outline(s) of a polygon or multipolygon as LineStrings."""
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty: continue
        out.append(LineString(p.exterior.coords))
        out += [LineString(i.coords) for i in p.interiors]
    return out

def hatch(poly, sp, ang=0.0):
    """parallel hatch of poly, joined into zig-zags where the link stays inside."""
    if poly.is_empty: return []
    r = affinity.rotate(poly.buffer(0), -ang, origin=(0, 0))
    if r.is_empty: return []
    inside = r.buffer(0.05)
    x0, y0, x1, y1 = r.bounds
    rows, flip = [], False
    for y in np.arange(y0 + sp/2, y1, sp):
        cut = LineString([(x0-1, y), (x1+1, y)]).intersection(r)
        segs = [list(g.coords) for g in getattr(cut, "geoms", [cut]) if g.length > 0.05]
        segs.sort(key=lambda s: s[0][0])
        if flip: segs = [s[::-1] for s in segs[::-1]]
        rows += segs; flip = not flip
    paths = []
    for s in rows:
        if paths:
            e = paths[-1][-1]
            if math.dist(e, s[0]) < 3*sp and LineString([e, s[0]]).within(inside):
                paths[-1] += s; continue
        paths.append(list(s))
    return [affinity.rotate(LineString(p), ang, origin=(0, 0)) for p in paths if len(p) > 1]

def meander(top, bot, step=1.5):
    """lacing: vertical stripes between two edge curves, drawn as one zig-zag stroke."""
    top, bot = LineString(top), LineString(bot)
    n = max(2, int(max(top.length, bot.length)/step))
    pts, down = [], True
    for i in range(n+1):
        a, b = top.interpolate(i/n, normalized=True), bot.interpolate(i/n, normalized=True)
        pair = [(a.x, a.y), (b.x, b.y)]
        pts += pair if down else pair[::-1]
        down = not down
    return LineString(pts)

def sag(p, q, d, n=20):
    """slightly sagging curve from p to q (d mm down in the middle)."""
    m = ((p[0]+q[0])/2, (p[1]+q[1])/2 - d)
    return bez(p, (p[0]+(m[0]-p[0])*0.9, p[1]+(m[1]-p[1])*0.9+d*0.25), (q[0]+(m[0]-q[0])*0.9, q[1]+(m[1]-q[1])*0.9+d*0.25), q, n)

# ---------------- the scene, listed FRONT to BACK ----------------
items = []                          # (occluding polygon or None, [detail lines])
def add(poly, lines=(), outline=True):
    L = list(lines)
    if poly is not None and outline: L += ring(poly)
    items.append((poly, L))

# --- cherry blossoms (front-most, in the background areas) ---
def blossom(c, R, rot):
    pts = []
    for i in range(361):
        th = math.radians(i)
        phi = ((math.degrees(th) - rot) % 72) - 36
        r = R*(0.42 + 0.58*math.cos(math.radians(phi)*1.25))
        if abs(phi) < 7: r -= 0.2*R*(1 - abs(phi)/7)
        pts.append((c[0] + r*math.cos(th), c[1] + r*math.sin(th)))
    poly = Polygon(pts)
    lines = [LineString(circ(c, R*0.16, 10))]
    for k in range(5):
        a = math.radians(rot + 72*k)
        lines.append(LineString([(c[0]+R*0.2*math.cos(a), c[1]+R*0.2*math.sin(a)), (c[0]+R*0.5*math.cos(a), c[1]+R*0.5*math.sin(a))]))
        lines.append(LineString(circ((c[0]+R*0.56*math.cos(a), c[1]+R*0.56*math.sin(a)), 0.35, 6)))
    add(poly, lines)

def petal(c, L, ang):
    pts = chain(bez((0, 0), (L*0.3, L*0.45), (L*0.85, L*0.35), (L, 0.12*L)), [(L*0.88, 0)],
                bez((L, -0.12*L), (L*0.85, -L*0.35), (L*0.3, -L*0.45), (0, 0)))
    p = affinity.translate(affinity.rotate(Polygon(pts), ang, origin=(0, 0)), *c)
    add(p, [affinity.translate(affinity.rotate(LineString([(L*0.15, 0), (L*0.6, 0)]), ang, origin=(0, 0)), *c)])

for c, R, rot in [((17, 124), 6.0, 10), ((44, 101), 4.2, 40), ((186, 129), 5.5, 25), ((14, 80), 4.6, 60),
                  ((191, 60), 4.0, 5), ((122, 131), 3.6, 50), ((60, 128), 3.2, 15), ((180, 30), 4.4, 33)]:
    blossom(c, R, rot)
for c, L, a in [((34, 128), 4.0, -30), ((10, 100), 3.6, 200), ((150, 132), 3.4, 160), ((193, 96), 3.2, 250),
                ((52, 112), 3.0, 120), ((8, 30), 3.6, 70), ((194, 14), 3.4, -60), ((28, 62), 3.0, 95)]:
    petal(c, L, a)

# --- maedate: crest disc with sun, horns (kuwagata) ---
DISC = (CX, 112.5)
sun_lines = [LineString(circ(DISC, 4.6)), LineString(circ(DISC, 2.0, 14))]
for k in range(12):
    a = math.radians(15 + 30*k); r0, r1 = (2.6, 4.0) if k % 2 else (2.6, 3.4)
    sun_lines.append(LineString([(DISC[0]+r0*math.cos(a), DISC[1]+r0*math.sin(a)), (DISC[0]+r1*math.cos(a), DISC[1]+r1*math.sin(a))]))
add(Polygon(circ(DISC, 6.2)), sun_lines + [*hatch(Polygon(circ(DISC, 0.9, 10)), 0.5, 0)])
base = Polygon([(94, 103.5), (106, 103.5), (104.5, 108), (95.5, 108)])
add(base, [LineString([(95, 105.2), (105, 105.2)])])
hr = Polygon(chain(bez((103, 106), (118, 106), (134, 114), (140, 135)),
                   bez((140, 135), (131, 121), (118, 112.5), (103, 111.5))))
mid = LineString(bez((104, 108.8), (118, 109.5), (131, 117), (139.5, 134.5)))
hl = mirg(hr)
shade = hr.intersection(Polygon(chain(bez((103, 106), (118, 106), (134, 114), (140, 135)), mid.coords[::-1])))
add(unary_union([hr, hl]), [mid, mirg(mid)] + hatch(shade, 0.9, 60) + hatch(mirg(shade), 0.9, 120))

# --- visor (mabizashi) ---
visor = sym(chain(bez((CX, 104), (112, 104), (126, 102.5), (134, 99.5)), [(134, 99.5)],
                  bez((134, 99.5), (124, 96.5), (110, 95.6), (CX, 95.6))))
vline = LineString(bez((70, 101.2), (88, 103.3), (112, 103.3), (130, 101.2)))
add(visor, [vline] + hatch(visor.intersection(box(0, 0, 200, 98.6)), 0.75, 8))

# --- fukigaeshi (turned-back wings) with crests ---
def fuki():
    p = Polygon(chain(bez((124.5, 103), (131, 107), (140, 109.5), (146, 107)),
                      bez((146, 107), (148, 100), (145, 90), (138, 84.5)),
                      bez((138, 84.5), (133, 86), (128, 88.5), (124.5, 92))))
    inner = p.buffer(-1.4)
    mon_c = (137.5, 97.5)
    L = ring(inner) + [LineString(circ(mon_c, 4.2)), LineString(circ(mon_c, 3.3)), LineString(circ(mon_c, 1.0, 10))]
    for k in range(8):
        a = math.radians(22.5 + 45*k)
        L.append(LineString([(mon_c[0]+1.0*math.cos(a), mon_c[1]+1.0*math.sin(a)), (mon_c[0]+3.3*math.cos(a), mon_c[1]+3.3*math.sin(a))]))
    for t in np.linspace(0.08, 0.92, 7):          # rivets along the edge
        q = inner.exterior.interpolate(t, normalized=True)
        if q.distance(Point(mon_c)) > 5.5: L.append(LineString(circ((q.x, q.y), 0.45, 8)))
    return p, L
fp, fL = fuki()
add(unary_union([fp, mirg(fp)]), fL + [mirg(l) for l in fL])

# --- mask (menpo): mustache, teeth, mouth, face plate ---
must = []
for k in range(5):
    o = k*0.9
    s = LineString(chain(bez((101.2, 78.6 - o*0.3), (106, 79 - o), (111, 77.5 - o), (114.5, 72.5 - o*0.8)),
                         bez((114.5, 72.5 - o*0.8), (116.5, 69.5 - o*0.6), (119.5, 70 - o*0.5), (119, 72.5 - o*0.3), 10)))
    must += [s, mirg(s)]
add(unary_union([m.buffer(0.45) for m in must]), must, outline=False)
mouth = Polygon(chain(bez((93, 74.3), (97, 75.4), (103, 75.4), (107, 74.3)), bez((107, 74.3), (104, 69.5), (96, 69.5), (93, 74.3))))
teeth = []
for i in range(6):
    x = 94.6 + i*1.8
    t = box(x, 72.3, x+1.6, 75.4).intersection(mouth)
    if not t.is_empty: teeth.append(t)
add(unary_union(teeth))
add(mouth, hatch(mouth, 0.5, 30))
menpo = sym(chain(bez((CX, 93), (102.5, 93), (104, 89), (108, 88.3)),
                  bez((108, 88.3), (115, 87.6), (121.5, 88.7), (125.5, 85.5)),
                  bez((125.5, 85.5), (127.5, 78), (122, 68), (112, 62.8)),
                  bez((112, 62.8), (107, 60.4), (103, 60), (CX, 60))))
nose = LineString(chain(bez((102.3, 91.5), (103.5, 86.5), (104.6, 83.5), (104.6, 81)),
                        bez((104.6, 81), (104.6, 79.4), (102.6, 79.2), (101.6, 80.2)), bez((101.6, 80.2), (101, 79.3), (100.4, 79.2), (CX, 79.3), 6)))
cheek = LineString(bez((109.5, 85.2), (114, 83.5), (117, 80), (117.5, 75.5)))
cheek2 = LineString(bez((119.5, 84.5), (122.5, 80), (122, 74), (118, 67.5)))
nostril = LineString(circ((103, 81.2), 0.6, 8))
chin = [LineString([(CX + dx, 66.5), (CX + dx*1.6, 61.5)]) for dx in (-1.6, -0.5, 0.5, 1.6)]
mlines = [nose, mirg(nose), cheek, mirg(cheek), cheek2, mirg(cheek2), nostril, mirg(nostril)] + chin
mlines += [LineString(circ((123.2, 80), 0.7, 8)), LineString(circ((76.8, 80), 0.7, 8))]  # ear holes
mlines += hatch(menpo.intersection(Polygon(chain(cheek2.coords, [(121, 60), (132, 60), (132, 90)])).buffer(0)), 1.1, 70)
add(menpo, mlines)

# --- eyes in the dark under the visor ---
for sgn in (1, -1):
    ex = CX + sgn*10.5
    eye = Polygon(chain(bez((ex - sgn*6, 89.4), (ex - sgn*3, 93.2), (ex + sgn*3, 93.6), (ex + sgn*6.2, 92.2)),
                        bez((ex + sgn*6.2, 92.2), (ex + sgn*3, 89.4), (ex - sgn*3, 88.4), (ex - sgn*6, 89.4))))
    ic = (ex - sgn*0.6, 91.0)
    iris = Polygon(circ(ic, 1.9)).intersection(eye)
    add(eye, hatch(iris, 0.45, 45) + [LineString(circ(ic, 1.9)).intersection(eye)])

# --- throat guard (yodare-kake), 3 lames, upper ones in front ---
for i in range(3):
    yt, w = 65.5 - 5*i, 15 + 3*i
    top = sag((CX - w, yt), (CX + w, yt), 1.6)
    bot = sag((CX - w - 1.5, yt - 6), (CX + w + 1.5, yt - 6), 1.8)
    add(Polygon(top + bot[::-1]), [meander(top, bot, 1.4)])

# --- shadow under the visor ---
shadow = box(73, 80, 127, 99)
add(shadow, hatch(shadow, 0.6, 20) + hatch(shadow, 0.9, -40), outline=False)

# --- helmet bowl (hachi) with ridges, band and rivets ---
tehen = Polygon(circ((CX, 124.6), 3.2))
add(tehen, [LineString(circ((CX, 124.6), 1.8, 12))])
A, B, Y0 = 31.0, 25.0, 99.0
bowl = Polygon([(CX + A*math.cos(t), Y0 + B*math.sin(t)) for t in np.linspace(0, math.pi, 60)])
band_top = Y0 + 3.2
bl = [LineString([(CX - A*math.sqrt(1 - (3.2/B)**2), band_top), (CX + A*math.sqrt(1 - (3.2/B)**2), band_top)])]
for k in range(-8, 9):
    u = math.sin(k*math.pi/18)
    pts = [(CX + u*A*math.sqrt(max(0, 1 - v*v)), Y0 + B*v) for v in np.linspace(3.2/B, 0.9, 16)]
    bl.append(LineString(pts))
    if k: bl.append(LineString(circ((CX + u*A*0.99, Y0 + 1.6), 0.45, 8)))
shade_bowl = bowl.intersection(box(CX + 14, band_top, 200, 140))
bl += hatch(shade_bowl, 1.0, 45)
add(bowl, bl)

# --- neck guard (shikoro), 4 flaring lames ---
def sh_edge(j):
    Wj, yj = 31 + 6*j, 99.5 - 6.8*j
    return [(CX + x, yj - 5*(x/Wj)**2) for x in np.linspace(-Wj, Wj, 41)]
for j in range(4):
    top, bot = sh_edge(j), sh_edge(j+1)
    add(Polygon(top + bot[::-1]), [meander(top, bot, 1.5)])

# --- shoulder guards (sode), 7 lames each ---
def sode():
    L0, L1, R0, R1 = (126, 66), (132, -6), (168, 59), (178, -9)
    lerp = lambda a, b, s: (a[0] + (b[0]-a[0])*s, a[1] + (b[1]-a[1])*s)
    edges = []
    for k in range(8):
        s = 0 if k == 0 else 0.1 + 0.9*(k-1)/6
        p, q = lerp(L0, L1, s), lerp(R0, R1, s)
        edges.append(sag(p, q, -2.5 if k == 0 else 1.2))
    out = []
    for k in range(7):
        top, bot = edges[k], edges[k+1]
        poly = Polygon(top + bot[::-1])
        if k == 0:
            L = [LineString(poly.buffer(-1.0).exterior.coords)]
            for t in np.linspace(0.1, 0.9, 6):
                a, b = LineString(top).interpolate(t, normalized=True), LineString(bot).interpolate(t, normalized=True)
                L.append(LineString(circ(((a.x+b.x)/2, (a.y+b.y)/2), 0.5, 8)))
        else:
            L = [meander(top, bot, 1.45)]
            L += hatch(poly.intersection(box(171, -10, 200, 70)), 0.8, 75)   # shade the outer edge
        out.append((poly, L))
    return out
for (p, L) in sode():
    add(unary_union([p, mirg(p)]), L + [mirg(l) for l in L])

# --- crest on the chest and the cuirass (do) ---
mc = (CX, 27)
mon = [LineString(circ(mc, 8)), LineString(circ(mc, 6.6)), LineString(circ(mc, 2.0, 12))]
for k in range(8):
    a = math.radians(22.5*0 + 45*k)
    spoke = Polygon([(mc[0] + 2.0*math.cos(a-0.25), mc[1] + 2.0*math.sin(a-0.25)), (mc[0] + 6.6*math.cos(a-0.09), mc[1] + 6.6*math.sin(a-0.09)),
                     (mc[0] + 6.6*math.cos(a+0.09), mc[1] + 6.6*math.sin(a+0.09)), (mc[0] + 2.0*math.cos(a+0.25), mc[1] + 2.0*math.sin(a+0.25))])
    mon += ring(spoke)
add(Polygon(circ(mc, 8)), mon, outline=False)
muna = Polygon(sag((CX - 27, 59), (CX + 27, 59), -2) + sag((CX - 28, 51), (CX + 28, 51), 1)[::-1])
add(muna, [LineString(muna.buffer(-0.9).exterior.coords)])
ys = [51, 43.5, 36, 28.5, 21, 13.5, 6, -1.5]
for i in range(len(ys) - 1):
    w0, w1 = 28 + (51 - ys[i])*0.1, 28 + (51 - ys[i+1])*0.1
    top, bot = sag((CX - w0, ys[i]), (CX + w0, ys[i]), 1), sag((CX - w1, ys[i+1]), (CX + w1, ys[i+1]), 1)
    add(Polygon(top + bot[::-1]), [meander(top, bot, 1.5)])

# --- katana over the right shoulder ---
T, U = np.array([149.0, 83.0]), np.array([math.cos(math.radians(30)), math.sin(math.radians(30))])
V = np.array([-U[1], U[0]])
P = lambda s, v=0.0: tuple(T + U*s + V*v)
kashira = Polygon(chain([P(41, -3.0)], bez(P(44, -3.1), P(46.5, -2.6), P(46.5, 2.6), P(44, 3.1), 12), [P(41, 3.0)]))
add(kashira, [LineString([P(43, -3.0), P(43, 3.0)])])
tsuka = Polygon([P(5, -3.3), P(41, -3.0), P(41, 3.0), P(5, 3.3)])
wrap = []
for off in (0, 2.5):
    zz = [P(5 + off + 5*i, (-3.2 if i % 2 == 0 else 3.2)) for i in range(8)]
    wrap.append(LineString(zz).intersection(tsuka))
for i in range(7):                     # little diamonds of ray-skin between the wraps
    s = 8.75 + 5*i
    if s < 40: wrap.append(LineString([P(s - 1.1, 0), P(s, 1.2), P(s + 1.1, 0), P(s, -1.2), P(s - 1.1, 0)]))
menuki = Polygon(circ(P(23, 0), 1.6, 12))
add(menuki, [LineString(circ(P(23, 0), 0.7, 8))])
add(tsuka, wrap)
fuchi = Polygon([P(2.2, -3.6), P(5, -3.5), P(5, 3.5), P(2.2, 3.6)])
add(fuchi)
tsuba = affinity.rotate(Polygon(circ((0, 0), 1, 48)), 0)
tsuba = affinity.translate(affinity.rotate(affinity.scale(tsuba, 2.2, 9.5, origin=(0, 0)), 30, origin=(0, 0)), *T)
tin = affinity.translate(affinity.rotate(affinity.scale(Polygon(circ((0, 0), 1, 40)), 1.4, 7.8, origin=(0, 0)), 30, origin=(0, 0)), *T)
add(tsuba, ring(tin) + hatch(tsuba.difference(tin), 0.7, 30 + 90))
saya = Polygon([P(-1.5, -3.5), P(-122, -3.0), P(-125, 0), P(-122, 3.0), P(-1.5, 3.5)])
add(saya, [LineString([P(-12, -3.45), P(-12, 3.45)]), LineString([P(-14, -3.45), P(-14, 3.45)]),
           LineString([P(-112, -3.1), P(-112, 3.1)])])

# --- clouds and mist bands ---
def cloud(x0, x1, y, h, swirl_left=True):
    n = int((x1 - x0)/(h*0.9))
    bumps = [Point(x0 + (x1-x0)*(i+0.5)/n, y + h*0.35*(1 + 0.4*math.sin(i*2.1))).buffer(h*0.55) for i in range(n)]
    body = unary_union(bumps + [box(x0 + h*0.3, y - h*0.35, x1 - h*0.3, y + h*0.3)]).buffer(0.01)
    cx = x0 + h*0.6 if swirl_left else x1 - h*0.6
    sw = [(cx + (h*0.5)*t/(4*math.pi)*math.cos(t)*(1 if swirl_left else -1), y + 0.1*h + (h*0.5)*t/(4*math.pi)*math.sin(t)) for t in np.linspace(0, 4*math.pi, 60)]
    inner = [LineString([(x0 + h*1.2, y - h*0.05), (x1 - h*1.2, y - h*0.05)])]
    add(body, [LineString(sw)] + inner)
cloud(4, 58, 112, 8, True)
cloud(146, 197, 119, 7, False)
cloud(160, 198, 72, 6, False)
for (x0, x1, y) in [(3, 62, 49), (148, 197, 43)]:
    add(Polygon(chain(bez((x0 + 3, y + 2.5), (x0 - 1, y + 2.5), (x0 - 1, y - 2.5), (x0 + 3, y - 2.5), 10),
                      bez((x1 - 3, y - 2.5), (x1 + 1, y - 2.5), (x1 + 1, y + 2.5), (x1 - 3, y + 2.5), 10))),
        [LineString([(x0 + 5, y), (x1 - 5, y)])])

# --- mountains ---
fuji = Polygon([(-5, 40), (20, 82), (24, 85), (28, 84.5), (32, 85.5), (36, 82), (75, 44), (75, -10), (-5, -10)])
snow = LineString([(15.5, 74.5), (19, 72), (21, 76), (24, 71.5), (27, 76.5), (30, 71), (33, 75.5), (36.5, 72), (40.5, 74.5)])
ridges = [LineString([(24, 85), (14, 60)]), LineString([(28, 84.5), (26, 66)]), LineString([(32, 85.5), (40, 62)]),
          LineString([(36, 82), (52, 58)])]
add(fuji, [snow] + [r.intersection(Polygon(fuji.exterior.coords).difference(box(0, 72, 200, 90))) for r in ridges]
    + hatch(fuji.intersection(Polygon([(28, 84.5), (75, 44), (75, 30), (40, 30), (36, 70)])).difference(box(0, 71, 200, 90)), 1.6, -50))
peak2 = Polygon([(140, 30), (168, 64), (172, 66), (176, 63.5), (205, 40), (205, -10), (140, -10)])
add(peak2, [LineString([(162, 57), (166, 59.5), (168.5, 56), (171.5, 60), (174.5, 56.5), (178, 59)])]
    + hatch(peak2.intersection(Polygon([(172, 66), (205, 40), (205, 30), (178, 30)])).difference(box(0, 56, 200, 70)), 1.6, -50))

# --- the sun (back-most) ---
sun = Polygon(circ((CX, 96), 60, 160))
add(sun, hatch(sun, 1.8, 0))

# ---------------- hidden-line removal ----------------
FRAME = box(3.0, 3.0, W - 3.0, H - 3.0)
mask = Polygon()
strokes = []
def emit(g):
    for s in getattr(g, "geoms", [g]):
        if s.geom_type == "LineString" and s.length > 0.25: strokes.append(s)
        elif hasattr(s, "geoms"): emit(s)
for poly, lines in items:
    for l in lines:
        if l.is_empty: continue
        vis = l.difference(mask) if not mask.is_empty else l
        emit(vis.intersection(FRAME))
    if poly is not None: mask = mask.union(poly.buffer(0))
strokes = [s.simplify(0.04) for s in strokes]
paths = [list(s.coords) for s in strokes]
INK = prep(unary_union(strokes).buffer(0.3))   # where a pen-down jump would be invisible
paths += [[(0, 0), (W, 0), (W, H), (0, H), (0, 0)], [(3, 3), (W-3, 3), (W-3, H-3), (3, H-3), (3, 3)]]

# ---------------- outputs (shared writer: speed presets, slows down on curves) ----------------
import sys; sys.path.insert(0, HERE)
from plotgcode import write_all
write_all(paths, W, H, "samurai", HERE, title="samurai portrait", preset=os.environ.get("PRESET", "normal"), wait=WAIT)
