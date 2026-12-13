# Handwritten engineering homework page: lettering, math (fractions, powers, Greek),
# boxed answers and quick sketches (beam, supports, rod, shaft, moment diagram),
# with a natural hand wobble. Writes homework.svg / .gcode / _preview.png.
# Needs: pip install numpy scipy pillow
# Run: python make_homework.py
# MIT licence (see LICENSE.md).
import math, os, random
import numpy as np
from plotgcode import write_all

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 200.0, 137.0
rng = random.Random(11)
PATHS = []

# ---------------- primitives (glyph grid: cap height 6, x-height 4, baseline 0) ----------------
def arc(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(8, int(abs(a1 - a0)/12))
    return [(cx + rx*math.cos(math.radians(a0 + (a1 - a0)*i/n)), cy + ry*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

def spl(pts, n=6):
    """Catmull-Rom spline through pts."""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i-1, i, i+1, i+2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5*((2*p1) + (-p0 + p2)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (-p0 + 3*p1 - 3*p2 + p3)*t**3)))
    out.append(tuple(pts[-1])); return out

def S(*p): return list(p)
def J(*parts):                                  # join pieces into one stroke
    out = []
    for p in parts: out += p if not out else p[1:] if math.dist(out[-1], p[0]) < 0.05 else p
    return out
def dot(x, y): return [(x, y), (x + 0.05, y + 0.28)]

O_ = lambda cx, cy, rx, ry, a=90: arc(cx, cy, rx, ry, a, a + 360, 36)
G = {
 # capitals
 "A": (4.2, [S((0, 0), (2.1, 6), (4.2, 0)), S((0.75, 2.1), (3.45, 2.1))]),
 "B": (3.9, [J(S((0, 0), (0, 6), (2.2, 6)), arc(2.2, 4.55, 1.45, 1.45, 90, -90), S((2.2, 3.1), (0, 3.1))),
             J(S((0, 3.1), (2.3, 3.1)), arc(2.3, 1.55, 1.6, 1.55, 90, -90), S((2.3, 0), (0, 0)))]),
 "C": (4.2, [arc(2.3, 3, 2.3, 3, 45, 315)]),
 "D": (4.1, [J(S((0, 0), (0, 6), (1.6, 6)), arc(1.6, 3, 2.5, 3, 90, -90), S((1.6, 0), (0, 0)))]),
 "E": (3.5, [S((3.5, 6), (0, 6), (0, 0), (3.5, 0)), S((0, 3.1), (2.8, 3.1))]),
 "F": (3.4, [S((3.4, 6), (0, 6), (0, 0)), S((0, 3.1), (2.7, 3.1))]),
 "G": (4.4, [J(arc(2.3, 3, 2.3, 3, 45, 350), S((4.6, 2.5), (4.5, 2.5), (2.6, 2.5)))]),
 "H": (4.0, [S((0, 0), (0, 6)), S((4, 0), (4, 6)), S((0, 3.1), (4, 3.1))]),
 "I": (1.0, [S((0.5, 0), (0.5, 6))]),
 "J": (3.2, [J(S((3.2, 6), (3.2, 1.6)), arc(1.6, 1.6, 1.6, 1.6, 0, -180))]),
 "K": (3.8, [S((0, 0), (0, 6)), S((3.7, 6), (0, 2.1)), S((1.3, 3.4), (3.9, 0))]),
 "L": (3.3, [S((0, 6), (0, 0), (3.3, 0))]),
 "M": (5.0, [S((0, 0), (0.2, 6), (2.5, 1.6), (4.8, 6), (5.0, 0))]),
 "N": (4.0, [S((0, 0), (0, 6), (4, 0), (4, 6))]),
 "O": (4.6, [O_(2.3, 3, 2.3, 3)]),
 "P": (3.8, [J(S((0, 0), (0, 6), (2.2, 6)), arc(2.2, 4.5, 1.6, 1.5, 90, -90), S((2.2, 3.0), (0, 3.0)))]),
 "Q": (4.6, [O_(2.3, 3, 2.3, 3), S((2.9, 1.3), (4.8, -0.4))]),
 "R": (3.9, [J(S((0, 0), (0, 6), (2.2, 6)), arc(2.2, 4.5, 1.6, 1.5, 90, -90), S((2.2, 3.0), (0, 3.0))), S((1.7, 3.0), (3.9, 0))]),
 "S": (3.9, [J(arc(2.0, 4.55, 1.85, 1.45, 15, 270), arc(2.0, 1.55, 2.0, 1.55, 90, -165))]),
 "T": (4.0, [S((0, 6), (4, 6)), S((2, 6), (2, 0))]),
 "U": (4.0, [J(S((0, 6), (0, 2)), arc(2, 2, 2, 2, 180, 360), S((4, 2), (4, 6)))]),
 "V": (4.2, [S((0, 6), (2.1, 0), (4.2, 6))]),
 "W": (5.6, [S((0, 6), (1.4, 0), (2.8, 4.6), (4.2, 0), (5.6, 6))]),
 "X": (4.0, [S((0, 0), (4, 6)), S((0, 6), (4, 0))]),
 "Y": (4.0, [S((0, 6), (2, 3), (4, 6)), S((2, 3), (2, 0))]),
 "Z": (4.0, [S((0, 6), (4, 6), (0, 0), (4, 0))]),
 # lower case
 "a": (3.5, [O_(1.7, 2, 1.7, 2, 0), S((3.45, 4), (3.45, 0))]),
 "b": (3.5, [S((0, 6.2), (0, 0)), O_(1.75, 2, 1.75, 2, 180)]),
 "c": (3.2, [arc(1.75, 2, 1.75, 2, 40, 320)]),
 "d": (3.5, [O_(1.75, 2, 1.75, 2, 0), S((3.5, 6.2), (3.5, 0))]),
 "e": (3.4, [J(S((0.05, 2.0), (3.4, 2.0)), arc(1.7, 2, 1.7, 2, 0, 325))]),
 "f": (2.6, [J(arc(2.2, 5.1, 1.0, 1.1, 20, 180), S((1.2, 5.1), (1.2, 0))), S((0.1, 3.9), (2.5, 3.9))]),
 "g": (3.5, [O_(1.75, 2, 1.75, 2, 0), J(S((3.5, 4), (3.5, -0.5)), arc(1.75, -0.5, 1.75, 1.5, 0, -165))]),
 "h": (3.2, [S((0, 6.2), (0, 0)), J(arc(1.6, 2.4, 1.6, 1.6, 180, 0), S((3.2, 2.4), (3.2, 0)))]),
 "i": (0.7, [S((0.35, 4), (0.35, 0)), dot(0.35, 5.3)]),
 "j": (1.8, [J(S((1.5, 4), (1.5, -0.9)), arc(0.5, -0.9, 1.0, 1.1, 0, -170)), dot(1.5, 5.3)]),
 "k": (3.1, [S((0, 6.2), (0, 0)), S((3, 4), (0, 1.4)), S((1.1, 2.3), (3.2, 0))]),
 "l": (1.2, [J(S((0.3, 6.2), (0.3, 0.8)), arc(1.0, 0.8, 0.7, 0.8, 180, 300))]),
 "m": (5.2, [S((0, 4), (0, 0)), J(arc(1.3, 2.7, 1.3, 1.3, 180, 0), S((2.6, 2.7), (2.6, 0))), J(arc(3.9, 2.7, 1.3, 1.3, 180, 0), S((5.2, 2.7), (5.2, 0)))]),
 "n": (3.2, [S((0, 4), (0, 0)), J(arc(1.6, 2.4, 1.6, 1.6, 180, 0), S((3.2, 2.4), (3.2, 0)))]),
 "o": (3.5, [O_(1.75, 2, 1.75, 2)]),
 "p": (3.5, [S((0, 4), (0, -2)), O_(1.75, 2, 1.75, 2, 180)]),
 "q": (3.5, [O_(1.75, 2, 1.75, 2, 0), S((3.5, 4), (3.5, -2))]),
 "r": (2.6, [S((0, 4), (0, 0)), arc(1.7, 2.5, 1.7, 1.5, 180, 55)]),
 "s": (3.0, [J(arc(1.5, 3.05, 1.4, 0.95, 15, 270), arc(1.5, 1.05, 1.5, 1.05, 90, -165))]),
 "t": (2.4, [J(S((0.9, 5.6), (0.9, 0.8)), arc(1.7, 0.8, 0.8, 0.8, 180, 300)), S((0, 4), (2.3, 4))]),
 "u": (3.2, [J(S((0, 4), (0, 1.6)), arc(1.6, 1.6, 1.6, 1.6, 180, 360), S((3.2, 1.6), (3.2, 4))), S((3.2, 4), (3.2, 0))]),
 "v": (3.2, [S((0, 4), (1.6, 0), (3.2, 4))]),
 "w": (4.6, [S((0, 4), (1.15, 0), (2.3, 3), (3.45, 0), (4.6, 4))]),
 "x": (3.0, [S((0, 0), (3, 4)), S((0, 4), (3, 0))]),
 "y": (3.2, [S((0, 4), (1.6, 0)), S((3.2, 4), (1.1, -1.6), (0.5, -2))]),
 "z": (3.0, [S((0, 4), (3, 4), (0, 0), (3, 0))]),
 # digits
 "0": (3.8, [O_(1.9, 3, 1.9, 3)]),
 "1": (2.2, [S((0.4, 4.8), (1.8, 6), (1.8, 0))]),
 "2": (3.8, [J(arc(1.9, 4.3, 1.8, 1.7, 165, -25), S((3.53, 3.58), (0, 0), (3.9, 0)))]),
 "3": (3.7, [J(arc(1.8, 4.55, 1.65, 1.45, 150, -90), arc(1.8, 1.6, 1.95, 1.6, 90, -150))]),
 "4": (3.9, [S((2.9, 0), (2.9, 6), (0, 1.8), (3.9, 1.8))]),
 "5": (3.7, [J(S((3.5, 6), (0.5, 6), (0.25, 3.3)), arc(1.8, 1.9, 1.95, 1.9, 135, -150))]),
 "6": (3.8, [J(arc(2.6, 2.9, 2.45, 3.1, 75, 180), arc(1.95, 1.85, 1.85, 1.85, 180, 540))]),
 "7": (3.7, [S((0, 6), (3.7, 6), (1.2, 0))]),
 "8": (3.8, [J(arc(1.9, 4.6, 1.55, 1.4, -90, 270), arc(1.9, 1.6, 1.85, 1.6, 90, 450))]),
 "9": (3.8, [J(arc(1.9, 4.15, 1.85, 1.85, 0, 360), S((3.75, 4.15), (3.6, 1.6)), arc(2.0, 1.4, 1.6, 1.4, 5, -150))]),
 # punctuation and maths
 " ": (2.2, []),
 ".": (0.6, [dot(0.3, 0)]),
 ",": (0.8, [S((0.5, 0.3), (0.45, -0.2), (0, -1.0))]),
 ":": (0.6, [dot(0.3, 0), dot(0.3, 3.0)]),
 "=": (3.2, [S((0, 2.1), (3.2, 2.1)), S((0, 3.7), (3.2, 3.7))]),
 "+": (3.2, [S((0, 2.9), (3.2, 2.9)), S((1.6, 1.3), (1.6, 4.5))]),
 "-": (2.2, [S((0, 2.9), (2.2, 2.9))]),
 "−": (3.0, [S((0, 2.9), (3.0, 2.9))]),
 "×": (3.0, [S((0.1, 1.3), (2.9, 4.4)), S((0.1, 4.4), (2.9, 1.3))]),
 "·": (0.8, [dot(0.4, 2.8)]),
 "(": (1.6, [arc(3.1, 2.8, 2.9, 4.4, 138, 222)]),
 ")": (1.6, [arc(-1.5, 2.8, 2.9, 4.4, 42, -42)]),
 "<": (3.0, [S((3, 4.6), (0, 2.9), (3, 1.2))]),
 "/": (2.6, [S((0, -0.6), (2.6, 6.4))]),
 "→": (4.4, [S((0, 2.9), (4.4, 2.9)), S((3.3, 3.8), (4.4, 2.9), (3.3, 2.0))]),
 "✓": (3.6, [S((0, 2.6), (1.3, 0.2), (3.8, 5.8))]),
 "#": (4.0, [S((1.4, 0), (1.9, 6)), S((2.6, 0), (3.1, 6)), S((0.2, 2), (4, 2)), S((0.4, 4), (4.2, 4))]),
 "σ": (3.9, [J(S((3.9, 4), (1.7, 4)), arc(1.7, 2, 1.7, 2, 90, 450))]),
 "δ": (3.4, [J(spl([(3.0, 5.9), (2.0, 6.2), (0.9, 5.6), (1.2, 4.7), (2.4, 3.9)]), arc(1.7, 1.95, 1.7, 1.95, 70, 430))]),
 "π": (3.8, [S((0, 3.8), (0.6, 4.1), (3.8, 4.1)), S((1.1, 4.1), (0.8, 0)), S((2.8, 4.1), (2.8, 0.5), (3.3, 0))]),
 "Σ": (3.8, [S((3.8, 6), (0, 6), (2.2, 3), (0, 0), (3.8, 0))]),
 "τ": (3.2, [S((0, 3.7), (0.5, 4), (3.2, 4)), J(S((1.6, 4), (1.6, 0.8)), arc(2.3, 0.8, 0.7, 0.8, 180, 300))]),
}
LOWER_DESC = set("gjpqy,")

# ---------------- hand-writing engine ----------------
def tremor(x, y):
    """smooth hand wobble field, mm."""
    return (0.07*math.sin(0.9*x + 0.4*y + 1.3) + 0.04*math.sin(2.3*y - 1.1*x + 0.3),
            0.07*math.sin(0.8*y + 0.3*x + 2.1) + 0.04*math.sin(2.1*x + 0.9*y + 1.7))

def densify(pts, step=0.4):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b)/step))
        out += [(a[0] + (b[0]-a[0])*k/n, a[1] + (b[1]-a[1])*k/n) for k in range(1, n + 1)]
    return out

def emit(pts, wobble=1.0):
    pts = densify(pts)
    PATHS.append([(x + wobble*tremor(x, y)[0], y + wobble*tremor(x, y)[1]) for x, y in pts])

SLANT = 0.13
def glyph(ch, x, y, h):
    """draw one character with its baseline-left at (x, y); returns the advance."""
    if ch not in G: raise KeyError(f"no glyph for {ch!r}")
    w, strokes = G[ch]
    k = h/6.0
    sc = 1 + rng.gauss(0, 0.035); dy = rng.gauss(0, 0.05)*h; rot = math.radians(rng.gauss(0, 1.6))
    cr, sr = math.cos(rot), math.sin(rot)
    for st in strokes:
        pts = []
        for gx, gy in st:
            lx, ly = gx*k*sc, gy*k*sc
            lx, ly = lx*cr - ly*sr, lx*sr + ly*cr
            pts.append((x + lx + SLANT*ly, y + dy + ly))
        if len(pts) > 1: emit(pts)
    return (w + 1.35)*k*(1 + rng.gauss(0, 0.04))

def parse_group(s, i):
    """s[i] is '{' -> (content, index after '}'); else a single char."""
    if s[i] == "{":
        depth, j = 1, i + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0); j += 1
        return s[i+1:j-1], j
    return s[i], i + 1

def measure(s, h):
    """width of a math string without drawing (dry run on a copy of the state)."""
    global PATHS
    state = rng.getstate(); saved = PATHS; PATHS = []
    w = write(s, 0, 0, h)
    PATHS = saved; rng.setstate(state)
    return w

def write(s, x, y, h=2.4):
    """write text with light maths markup: _{..} ^{..} \\frac{a}{b} \\sqrt{..}. returns width."""
    x0, i = x, 0
    while i < len(s):
        c = s[i]
        if c in "_^":
            grp, i = parse_group(s, i + 1)
            x += write(grp, x, y + (-0.32*h if c == "_" else 0.55*h), 0.64*h)
        elif s.startswith("\\frac", i):
            a, i = parse_group(s, i + 5); b, i = parse_group(s, i)
            hh = 0.82*h; wa, wb = measure(a, hh), measure(b, hh); wf = max(wa, wb) + 0.5*h
            bar = y + 0.48*h
            write(a, x + (wf - wa)/2, bar + 0.38*h, hh)
            write(b, x + (wf - wb)/2, bar - 0.38*h - hh, hh)
            emit([(x + 0.1*h, bar + rng.gauss(0, 0.05)), (x + wf - 0.1*h, bar + rng.gauss(0, 0.05))])
            x += wf + 0.25*h
        elif s.startswith("\\sqrt", i):
            a, i = parse_group(s, i + 5)
            wa = measure(a, h); top = y + 1.25*h
            emit([(x, y + 0.45*h), (x + 0.22*h, y + 0.58*h), (x + 0.5*h, y - 0.12*h), (x + 0.85*h, top), (x + 1.05*h + wa, top)])
            x += 0.95*h; x += write(a, x, y, h) + 0.2*h
        else:
            x += glyph(c, x, y, h); i += 1
    return x - x0

def line_(*pts, wobble=1.0): emit(list(pts), wobble)

def boxed(s, x, y, h=2.4):
    w = write(s, x, y, h)
    p = 0.9
    x0, y0, x1, y1 = x - p, y - 0.35*h - 0.45, x + w + p*0.9, y + 1.12*h + 0.45
    o = lambda: rng.uniform(0.3, 1.0)
    line_((x0 - o(), y0), (x1 + o(), y0 + rng.gauss(0, 0.15)))
    line_((x1, y0 - o()), (x1 + rng.gauss(0, 0.15), y1 + o()))
    line_((x1 + o(), y1), (x0 - o(), y1 + rng.gauss(0, 0.15)))
    line_((x0, y1 + o()), (x0 + rng.gauss(0, 0.15), y0 - o()))
    return w

def underline(x, y, w):
    line_((x - 0.5, y), (x + w + 0.8, y + rng.gauss(0, 0.2)))

# ---------------- sketch helpers ----------------
def arrow(p, q, head=1.5):
    line_(p, q)
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    line_((q[0] - head*math.cos(a - 0.4), q[1] - head*math.sin(a - 0.4)), q, (q[0] - head*math.cos(a + 0.4), q[1] - head*math.sin(a + 0.4)))

def ground(x0, x1, y, step=1.3):
    line_((x0, y), (x1, y))
    for x in np.arange(x0 + 0.6, x1, step): line_((x, y), (x - 1.1, y - 1.3))

def pin(x, y):
    line_((x, y), (x - 2.0, y - 3.0), (x + 2.0, y - 3.0), (x, y)); ground(x - 3.0, x + 3.0, y - 3.0)

def roller(x, y):
    line_((x, y), (x - 1.8, y - 2.4), (x + 1.8, y - 2.4), (x, y))
    for cx in (x - 1.0, x + 1.0): line_(*[(cx + 0.6*math.cos(t), y - 3.0 + 0.6*math.sin(t)) for t in np.linspace(0, 2*math.pi, 14)])
    ground(x - 3.0, x + 3.0, y - 3.6)

def dim(x0, x1, y, label, h=2.0):
    line_((x0, y - 1.0), (x0, y + 1.6)); line_((x1, y - 1.0), (x1, y + 1.6))
    arrow(((x0 + x1)/2, y), (x0, y), 1.1); arrow(((x0 + x1)/2, y), (x1, y), 1.1)
    w = measure(label, h); write(label, (x0 + x1)/2 - w/2, y + 0.8, h)

# ======================================================================
# Header
write("ME 2110  Mechanics of Materials", 4, 130.5, 2.7)
w = write("HW #4", 92, 130.5, 2.9); underline(92, 129.6, w)
write("Name:", 130, 130.5, 2.5); line_((140, 130.2), (163, 130.4))
write("Date: 12/13", 167, 130.5, 2.5)
line_((2, 127.6), (198, 127.4))
line_((100.5, 125.5), (100.2, 4))

# ---------------- Problem 1: simply supported beam ----------------
X = 4.0
w = write("PROBLEM 1", X, 121.0, 2.9); underline(X, 120.0, w)
write("Given: simply supported beam, L = 6 m,", X, 114.5)
write("P = 12 kN at a = 2 m, b × h = 100 × 200 mm", X, 109.5)
write("Find: R_{A}, R_{B}, M_{max}, σ_{max}", X, 104.5)
# sketch
bx0, bx1, by = 16.0, 82.0, 92.0
line_((bx0 - 1.5, by), (bx1 + 1.5, by)); line_((bx0 - 1.5, by + 2.6), (bx1 + 1.5, by + 2.6))
line_((bx0 - 1.5, by), (bx0 - 1.5, by + 2.6)); line_((bx1 + 1.5, by), (bx1 + 1.5, by + 2.6))
pin(bx0, by); roller(bx1, by)
px = bx0 + (bx1 - bx0)*2/6
arrow((px, by + 10.5), (px, by + 2.8), 1.6); write("P = 12 kN", px + 1.5, by + 8.2, 2.2)
write("A", bx0 - 5.2, by - 2.4, 2.4); write("B", bx1 + 3.6, by - 2.4, 2.4)
arrow((bx0, by - 9.5), (bx0, by - 4.6), 1.2); write("R_{A}", bx0 - 6.4, by - 9.4, 2.2)
arrow((bx1, by - 9.5), (bx1, by - 5.2), 1.2); write("R_{B}", bx1 - 6.5, by - 9.4, 2.2)
dim(bx0, px, by - 12.5, "a = 2 m"); dim(bx0, bx1, by - 17.5, "L = 6 m")
# cross-section
line_((90, 97), (93, 97), (93, 103), (90, 103), (90, 97)); write("b", 91.0, 94.3, 1.8); write("h", 94.0, 99.3, 1.8)
# moment diagram
my = 59.5
line_((bx0, my), (bx1, my)); line_((bx0, my), (px, my + 8.0), (bx1, my))
for xx in np.arange(bx0 + 2, bx1 - 1, 2.6):
    top = my + 8.0*((xx - bx0)/(px - bx0) if xx < px else (bx1 - xx)/(bx1 - px))
    if top - my > 0.8: line_((xx, my + 0.3), (xx, top - 0.3), wobble=0.6)
write("M", bx0 - 6.0, my + 2.0, 2.4); write("16 kN·m", px - 3.5, my + 9.4, 2.0)
# solution
y = 50.5
w = write("ΣM_{A} = 0:  R_{B}(6) − 12(2) = 0", X, y); write("→", X + w + 1.5, y); boxed("R_{B} = 4 kN", X + w + 9, y)
y -= 7.0
w = write("ΣF_{y} = 0:  R_{A} + 4 − 12 = 0", X, y); write("→", X + w + 1.5, y); boxed("R_{A} = 8 kN", X + w + 9, y)
y -= 7.0
write("M_{max} = R_{A}·a = 8(2) = 16 kN·m", X, y)
y -= 10.0
write("I = \\frac{bh^{3}}{12} = \\frac{100(200)^{3}}{12} = 6.67×10^{7} mm^{4}", X, y)
y -= 11.5
write("σ_{max} = \\frac{Mc}{I} = \\frac{16×10^{6}(100)}{6.67×10^{7}}", X, y)
write("(c = h/2)", 76, y + 0.5, 2.0)
y -= 9.0
boxed("σ_{max} = 24.0 MPa", X + 26, y)

# ---------------- Problem 2: axial rod ----------------
X = 104.0
w = write("PROBLEM 2", X, 121.0, 2.9); underline(X, 120.0, w)
write("Given: steel rod, d = 20 mm, L = 1.5 m,", X, 114.5)
write("F = 30 kN, E = 200 GPa.   Find: σ, δ", X, 109.5)
wx, ry0, ry1, rx1 = 110.0, 96.0, 99.4, 166.0
line_((wx, 91.5), (wx, 104.0))
for yy in np.arange(92.2, 104, 1.4): line_((wx, yy), (wx - 1.4, yy - 1.2))
line_((wx, ry0), (rx1, ry0)); line_((wx, ry1), (rx1, ry1)); line_((rx1, ry0), (rx1, ry1))
arrow((rx1 + 0.3, (ry0 + ry1)/2), (rx1 + 13, (ry0 + ry1)/2), 1.6); write("F", rx1 + 10.5, 99.5, 2.4)
dim(wx, rx1, 89.0, "L = 1.5 m")
write("d", 150.0, 100.6, 2.2)
y = 76.0
write("A = \\frac{πd^{2}}{4} = \\frac{π(20)^{2}}{4} = 314.2 mm^{2}", X, y)
y -= 12.0
w = write("σ = \\frac{F}{A} = \\frac{30 000}{314.2} =", X, y); boxed("95.5 MPa", X + w + 3.0, y)
y -= 12.0
w = write("δ = \\frac{FL}{AE} = \\frac{30 000(1500)}{314.2(200 000)} =", X, y); boxed("0.716 mm", X + w + 3.0, y)
y -= 9.0
write("σ < σ_{y} = 250 MPa  → OK ✓", X, y)

# ---------------- Problem 3: torsion ----------------
y -= 9.0
w = write("PROBLEM 3", X, y, 2.9); underline(X, y - 1.0, w)
write("T = 500 N·m, d = 40 mm", X, y - 6.0)
sx0, sx1, sy = 160.0, 186.0, y - 4.0          # shaft sketch with torque arrow
line_((sx0, sy + 2.6), (sx1, sy + 2.6)); line_((sx0, sy - 2.6), (sx1, sy - 2.6))
line_(*[(sx0 + 1.0*math.cos(t), sy + 2.6*math.sin(t)) for t in np.linspace(0, 2*math.pi, 24)])
line_(*[(sx1 + 1.0*math.cos(t), sy + 2.6*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 12)])
tq = [(sx1 + 4.0 + 1.6*math.cos(t), sy + 4.2*math.sin(t)) for t in np.linspace(-2.2, 2.2, 18)]
line_(*tq); e = tq[-1]
line_((e[0] - 0.4, e[1] + 1.4), e, (e[0] + 1.3, e[1] + 0.4)); write("T", sx1 + 6.5, sy + 2.0, 2.2)
y -= 17.0
w = write("τ_{max} = \\frac{16T}{πd^{3}} = \\frac{16(500×10^{3})}{π(40)^{3}} =", X, y); boxed("39.8 MPa", X + w + 3.0, y)

write_all(PATHS, W, H, "homework", HERE, title="engineering homework")
