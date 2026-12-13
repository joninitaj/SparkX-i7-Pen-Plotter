# Classic hand-drafted engineering drawing of a flange (front view + section A-A,
# dimensions, centre lines, hatching, title block), written straight to plotter G-code.
# Run: python make_technical_drawing.py  -> technical_drawing.svg + technical_drawing.gcode
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 200.0, 140.0                 # sheet frame, mm
ORIGIN = (33.0, 16.0)               # where the frame's lower-left corner lands on the bed (pen coords)
OFF = (6.35, -88.0)                 # pen offset: pen = nozzle + OFF
Z_TOUCH, PRESS, LIFT = 10.0, 0.6, 0.6
V_DRAW, V_TRAVEL, V_Z, ACCEL = 120, 300, 20, 5000
WAIT = int(os.environ.get("WAIT", "45"))

paths = []
def line(*pts): paths.append([tuple(p) for p in pts])

# ---------- single-stroke font (grid 4 wide x 6 high) ----------
O_ = [(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0)]
P_ = [(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3)]
FONT = {
 "A":[[(0,0),(0,4),(2,6),(4,4),(4,0)],[(0,3),(4,3)]],
 "B":[[(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3)],[(3,3),(4,2),(4,1),(3,0),(0,0)]],
 "C":[[(4,5),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1)]],
 "D":[[(0,0),(0,6),(2,6),(4,4),(4,2),(2,0),(0,0)]],
 "E":[[(4,6),(0,6),(0,0),(4,0)],[(0,3),(3,3)]],
 "F":[[(4,6),(0,6),(0,0)],[(0,3),(3,3)]],
 "G":[[(4,5),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1),(4,3),(2,3)]],
 "H":[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3),(4,3)]],
 "I":[[(1,6),(3,6)],[(2,6),(2,0)],[(1,0),(3,0)]],
 "J":[[(4,6),(4,1),(3,0),(1,0),(0,1)]],
 "K":[[(0,0),(0,6)],[(4,6),(0,2)],[(1,3),(4,0)]],
 "L":[[(0,6),(0,0),(4,0)]],
 "M":[[(0,0),(0,6),(2,3),(4,6),(4,0)]],
 "N":[[(0,0),(0,6),(4,0),(4,6)]],
 "O":[O_],
 "P":[P_],
 "Q":[O_,[(2,2),(4,0)]],
 "R":[P_,[(2,3),(4,0)]],
 "S":[[(4,5),(3,6),(1,6),(0,5),(0,4),(1,3),(3,3),(4,2),(4,1),(3,0),(1,0),(0,1)]],
 "T":[[(0,6),(4,6)],[(2,6),(2,0)]],
 "U":[[(0,6),(0,1),(1,0),(3,0),(4,1),(4,6)]],
 "V":[[(0,6),(2,0),(4,6)]],
 "W":[[(0,6),(1,0),(2,3),(3,0),(4,6)]],
 "X":[[(0,0),(4,6)],[(0,6),(4,0)]],
 "Y":[[(0,6),(2,3),(4,6)],[(2,3),(2,0)]],
 "Z":[[(0,6),(4,6),(0,0),(4,0)]],
 "0":[O_,[(1,1),(3,5)]],
 "1":[[(1,5),(2,6),(2,0)],[(1,0),(3,0)]],
 "2":[[(0,5),(1,6),(3,6),(4,5),(4,4),(0,0),(4,0)]],
 "3":[[(0,5),(1,6),(3,6),(4,5),(4,4),(3,3),(4,2),(4,1),(3,0),(1,0),(0,1)],[(1,3),(3,3)]],
 "4":[[(3,0),(3,6),(0,2),(4,2)]],
 "5":[[(4,6),(0,6),(0,3),(3,3),(4,2),(4,1),(3,0),(0,0)]],
 "6":[[(4,5),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1),(4,2),(3,3),(0,3)]],
 "7":[[(0,6),(4,6),(1,0)]],
 "8":[[(1,3),(0,4),(0,5),(1,6),(3,6),(4,5),(4,4),(3,3),(1,3),(0,2),(0,1),(1,0),(3,0),(4,1),(4,2),(3,3)]],
 "9":[[(4,3),(1,3),(0,4),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0),(0,1)]],
 ":":[[(2,1),(2,1.5)],[(2,4),(2,4.5)]],
 "-":[[(1,3),(3,3)]],
 "/":[[(0,0),(4,6)]],
 ".":[[(2,0),(2,0.5)]],
 "Ø":[[(1,1),(0,2),(0,4),(1,5),(3,5),(4,4),(4,2),(3,1),(1,1)],[(0,0),(4,6)]],
 " ":[],
}
ADV = 5.5   # advance per character in grid units

def text_width(s, h): return (len(s) * ADV - 1.5) * h / 6

def text(s, x, y, h=3.0, ang=0.0, align="left"):
    k = h / 6; c, si = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    if align == "center": x, y = x - c * text_width(s, h) / 2, y - si * text_width(s, h) / 2
    for i, ch in enumerate(s):
        for stroke in FONT[ch]:
            pts = []
            for gx, gy in stroke:
                lx, ly = (gx + i * ADV) * k, gy * k
                pts.append((x + lx * c - ly * si, y + lx * si + ly * c))
            line(*pts)

# ---------- drafting helpers ----------
def circle(cx, cy, r, n=None):
    n = n or max(24, int(r * 3))
    line(*[(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)])

def dashed(p, q, pattern):              # pattern e.g. (8,2,1,2) = centre line
    L = math.dist(p, q); ux, uy = (q[0]-p[0])/L, (q[1]-p[1])/L
    s, i = 0.0, 0
    while s < L:
        seg = pattern[i % len(pattern)]; e = min(L, s + seg)
        if i % 2 == 0: line((p[0]+ux*s, p[1]+uy*s), (p[0]+ux*e, p[1]+uy*e))
        s, i = e, i + 1

def centre_line(p, q): dashed(p, q, (10, 1.5, 1.5, 1.5))

def centre_circle(cx, cy, r):
    n, a = 0, 0.0
    circ = 2 * math.pi * r; pattern = (10, 1.5, 1.5, 1.5); i = 0; s = 0.0
    while s < circ - 0.5:
        seg = pattern[i % 4]; e = min(circ, s + seg)
        if i % 2 == 0:
            m = max(2, int((e - s) / 1.5) + 1)
            line(*[(cx + r*math.cos((s + (e-s)*j/m)/r), cy + r*math.sin((s + (e-s)*j/m)/r)) for j in range(m + 1)])
        s, i = e, i + 1

def arrow(tip, frm, size=3.0):
    ang = math.atan2(frm[1]-tip[1], frm[0]-tip[0])
    a1, a2 = ang + math.radians(15), ang - math.radians(15)
    line((tip[0]+size*math.cos(a1), tip[1]+size*math.sin(a1)), tip, (tip[0]+size*math.cos(a2), tip[1]+size*math.sin(a2)))

def dim(p, q, label, side_text=(0, 1.2), vertical=False):
    line(p, q); arrow(p, q); arrow(q, p)
    mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2
    if vertical: text(label, mx - side_text[1], my, 3, ang=90, align="center")
    else: text(label, mx, my + side_text[1], 3, align="center")

def hatch(polys, spacing=2.5, ang=45):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [p for poly in polys for p in poly]
    # rotate into hatch frame: u along the lines, v across them
    vs = [-p[0]*s + p[1]*c for p in pts]
    v = min(vs) + spacing / 2
    while v < max(vs):
        xs = []
        for poly in polys:
            for a, b in zip(poly, poly[1:] + poly[:1]):
                va, vb = -a[0]*s + a[1]*c, -b[0]*s + b[1]*c
                if (va <= v) != (vb <= v):
                    t = (v - va) / (vb - va)
                    xs.append((a[0] + t*(b[0]-a[0])) * c + (a[1] + t*(b[1]-a[1])) * s)
        xs.sort()
        for u0, u1 in zip(xs[0::2], xs[1::2]):
            line((u0*c - v*s, u0*s + v*c), (u1*c - v*s, u1*s + v*c))
        v += spacing

# ---------- the sheet ----------
line((0,0),(W,0),(W,H),(0,H),(0,0))
# title block
TB = 120
line((TB,0),(TB,24),(W,24)); line((TB,12),(W,12)); line((150,0),(150,12)); line((160,12),(160,24))
text("FLANGE", 124, 15, 6)
text("DWG 001", 164, 16, 3)
text("SCALE 1:1", 123, 4.5, 3)
text("BY: I7 PLOTTER", 153, 4.5, 3)
# notes
text("1. ALL DIMENSIONS IN MM", 5, 11, 3)
text("2. MATERIAL: STEEL", 5, 5, 3)

# part: plate Ø70 x 10, hub Ø36 x 18, bore Ø20, 4 holes Ø8 on PCD Ø52
FX, FY = 50.0, 78.0          # front view centre
R_PL, R_HUB, R_BORE, R_PCD, R_HOLE = 35, 18, 10, 26, 4
circle(FX, FY, R_PL); circle(FX, FY, R_HUB); circle(FX, FY, R_BORE)
for k in range(4):
    a = k * math.pi / 2; hx, hy = FX + R_PCD*math.cos(a), FY + R_PCD*math.sin(a)
    circle(hx, hy, R_HOLE)
    centre_line((hx - (R_HOLE+2.5)*math.cos(a+math.pi/2), hy - (R_HOLE+2.5)*math.sin(a+math.pi/2)),
                (hx + (R_HOLE+2.5)*math.cos(a+math.pi/2), hy + (R_HOLE+2.5)*math.sin(a+math.pi/2)))
centre_circle(FX, FY, R_PCD)
centre_line((FX-41, FY), (FX+41, FY))
# cutting plane A-A (vertical through the centre), view arrows pointing right
for sgn in (1, -1):
    y0, y1 = FY + sgn*38.5, FY + sgn*41.5
    line((FX, y0), (FX, y1)); line((FX, y1), (FX+7, y1)); arrow((FX+7, y1), (FX, y1))
    text("A", FX+9, y1 - 1.5, 3.5)
centre_line((FX, FY-37), (FX, FY+37))
# hole callout
hx, hy = FX - 2.83, FY + R_PCD + 2.83
line((hx, hy), (38, 124), (6, 124)); arrow((hx, hy), (38, 124))
text("4X Ø8 ON PCD Ø52", 6, 125.5, 3)
text("FRONT VIEW", FX, 26, 3.5, align="center")

# section A-A: axis horizontal at y = FY, plate x 105..115, hub 115..133
X0, XP, XE = 105.0, 115.0, 133.0
upper = [(X0, FY+R_BORE), (XE, FY+R_BORE), (XE, FY+R_HUB), (XP, FY+R_HUB), (XP, FY+R_PCD-R_HOLE), (X0, FY+R_PCD-R_HOLE)]
tip = [(X0, FY+R_PCD+R_HOLE), (XP, FY+R_PCD+R_HOLE), (XP, FY+R_PL), (X0, FY+R_PL)]
mirror = lambda poly: [(x, 2*FY - y) for x, y in poly][::-1]
polys = [upper, tip, mirror(upper), mirror(tip)]
for poly in polys: line(*(poly + poly[:1]))
hatch(polys)
centre_line((X0-4, FY), (XE+4, FY))
for sgn in (1, -1): centre_line((X0-3, FY+sgn*R_PCD), (XP+3, FY+sgn*R_PCD))
# dimensions
line((X0-1, FY+R_PL), (96, FY+R_PL)); line((X0-1, FY-R_PL), (96, FY-R_PL))
dim((98, FY-R_PL), (98, FY+R_PL), "Ø70", vertical=True)
line((XE+1, FY+R_HUB), (142, FY+R_HUB)); line((XE+1, FY-R_HUB), (142, FY-R_HUB))
dim((140, FY-R_HUB), (140, FY+R_HUB), "Ø36", vertical=True)
line((XE+1, FY+R_BORE), (152, FY+R_BORE)); line((XE+1, FY-R_BORE), (152, FY-R_BORE))
dim((150, FY-R_BORE), (150, FY+R_BORE), "Ø20", vertical=True)
line((X0, FY-R_PL-1), (X0, 31)); line((XE, FY-R_HUB-1), (XE, 31))
dim((X0, 33), (XE, 33), "28")
line((X0, FY+R_PL+1), (X0, 124)); line((XP, FY+R_PL+1), (XP, 124))
dim((X0, 122), (XP, 122), "10")
text("SECTION A-A", 119, 25.5, 3.5, align="center")

# ---------- order paths (nearest neighbour, may reverse) ----------
todo, ordered, cur = paths[:], [], (0.0, 0.0)
while todo:
    best = min(range(len(todo)), key=lambda i: min(math.dist(cur, todo[i][0]), math.dist(cur, todo[i][-1])))
    p = todo.pop(best)
    if math.dist(cur, p[-1]) < math.dist(cur, p[0]): p = p[::-1]
    ordered.append(p); cur = p[-1]

# ---------- outputs ----------
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+10}mm" height="{H+10}mm" viewBox="-5 -5 {W+10} {H+10}">',
       '<rect x="-5" y="-5" width="210" height="150" fill="white"/><g fill="none" stroke="#123" stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round">']
for p in ordered: svg.append('<polyline points="' + " ".join(f"{x:.2f},{H-y:.2f}" for x, y in p) + '"/>')
svg.append("</g></svg>")
open(os.path.join(HERE, "technical_drawing.svg"), "w", encoding="utf-8").write("\n".join(svg))

def nz(p): return (ORIGIN[0] + p[0] - OFF[0], ORIGIN[1] + p[1] - OFF[1])
zd, zu = Z_TOUCH - PRESS, Z_TOUCH + LIFT
g = ["; SparkX i7 pen plotter - technical drawing (flange), 200 x 140 mm", "G21", "G90",
     "M104 S0 ; nozzle heater off", "M140 S0 ; bed heater off",
     f"SET_VELOCITY_LIMIT ACCEL={ACCEL} SQUARE_CORNER_VELOCITY=8",
     "G28 ; home - clip OFF, nothing on the bed", "G0 Z40 F600"]
x, y = nz(ordered[0][0])
g += [f"G0 X{x:.2f} Y{y:.2f} F{V_TRAVEL*60}", f"G0 Z{Z_TOUCH} F{V_Z*60}",
      f"M117 Tape paper, clip on, pen on paper ({WAIT}s)", f"G4 P{WAIT*1000}", "M117 Drawing..."]
draw_len = 0.0
for p in ordered:
    x, y = nz(p[0]); g += [f"G0 Z{zu} F{V_Z*60}", f"G0 X{x:.2f} Y{y:.2f} F{V_TRAVEL*60}", f"G1 Z{zd} F{V_Z*60}"]
    for a, b in zip(p, p[1:]):
        draw_len += math.dist(a, b); x, y = nz(b); g.append(f"G1 X{x:.2f} Y{y:.2f} F{V_DRAW*60}")
g += [f"G0 Z40 F{V_Z*60}", "SET_VELOCITY_LIMIT ACCEL=10000 SQUARE_CORNER_VELOCITY=12", "M117 Done - pop the plotter clip off now", "G4 P15000"]
open(os.path.join(HERE, "technical_drawing.gcode"), "w").write("\n".join(g) + "\n")
xs = [nz(pt)[0] for p in ordered for pt in p]; ys = [nz(pt)[1] for p in ordered for pt in p]
est = draw_len / V_DRAW + len(ordered) * (2 * (zu - zd) / V_Z + 0.5) + WAIT + 15
print(f"strokes {len(ordered)}, drawn {draw_len/1000:.1f} m, nozzle X {min(xs):.1f}..{max(xs):.1f} Y {min(ys):.1f}..{max(ys):.1f}, ~{est/60:.0f} min")
