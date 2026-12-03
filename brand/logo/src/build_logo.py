"""Noa logo, Fused 4: builds clean single-outline SVGs from first principles.
Run from the repo root:  python3 brand/logo/src/build_logo.py
Needs: fonttools, brotli, skia-pathops."""
import math, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
import pathops

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "brand", "logo")
FONT = os.path.join(ROOT, "brand", "fonts", "MonaSans-Variable.woff2")   # SIL OFL 1.1

# ---- Wordmark: "noa" in Mona Sans Expanded (wdth 125, wght 640), tracking -0.02em ----
f = instantiateVariableFont(TTFont(FONT), {"wdth": 125, "wght": 640})
gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
XH = 543.0                                   # x-height of this instance, in font units
word = pathops.Path(); x = 0.0
for ch in "noa":
    g = cmap[ord(ch)]
    gs[g].draw(TransformPen(word.getPen(), (1, 0, 0, -1, x, 0)))   # flip to SVG y-down
    x += gs[g].width - 0.02 * upm
word = pathops.simplify(word, fix_winding=True, clockwise=False)
wx0, wy0, wx1, wy1 = word.bounds

# ---- Symbol: four lobes, fused (the "Fused 4" route) ----
BASE = [(-0.32, -0.02), (0.06, -0.38), (0.44, -0.20), (-0.02, 0.30)]   # front, top, back, lower
SIZES = [0.26, 0.20, 0.16, 0.17]; SCALE = 0.82; LINKS = [(0, 1), (1, 2), (0, 3)]; V = 0.62; HANDLE = 2.4
dots = [(bx * SCALE * XH, by * SCALE * XH, s * SCALE * XH) for (bx, by), s in zip(BASE, SIZES)]

def bridge(c1, r1, c2, r2, v=V, handle=HANDLE):
    """Metaball connector between two circles, as an SVG path string."""
    (x1, y1), (x2, y2) = c1, c2; d = math.hypot(x2 - x1, y2 - y1)
    if d > r1 + r2 * 2.5 or d <= abs(r1 - r2): return None
    if d < r1 + r2:
        u1 = math.acos((r1*r1 + d*d - r2*r2) / (2*r1*d)); u2 = math.acos((r2*r2 + d*d - r1*r1) / (2*r2*d))
    else: u1 = u2 = 0
    ab = math.atan2(y2 - y1, x2 - x1); ms = math.acos((r1 - r2) / d)
    a1 = ab + u1 + (ms - u1) * v; a2 = ab - u1 - (ms - u1) * v
    a3 = ab + math.pi - u2 - (math.pi - u2 - ms) * v; a4 = ab - math.pi + u2 + (math.pi - u2 - ms) * v
    P = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    p1, p2, p3, p4 = P(c1, r1, a1), P(c1, r1, a2), P(c2, r2, a3), P(c2, r2, a4)
    d2 = min(v * handle, math.hypot(p1[0]-p3[0], p1[1]-p3[1]) / (r1 + r2)) * min(1, d * 2 / (r1 + r2))
    h1, h2 = P(p1, r1 * d2, a1 - math.pi/2), P(p2, r1 * d2, a2 + math.pi/2)
    h3, h4 = P(p3, r2 * d2, a3 + math.pi/2), P(p4, r2 * d2, a4 - math.pi/2)
    esc = 1 if d > r1 + r2 else 0; q = lambda p: f"{p[0]:.4f} {p[1]:.4f}"
    # The neck runs through both centres so it overlaps the circles: the union then fuses into one outline
    return f"M{q(p1)}C{q(h1)} {q(h3)} {q(p3)}L{q(c2)}L{q(p4)}C{q(h4)} {q(h2)} {q(p2)}L{q(c1)}Z"

def circle_path(cx, cy, r):
    """Circle as four exact-ish cubic quadrants (kappa), so the union stays smooth."""
    k = 0.5522847498 * r
    return (f"M{cx+r} {cy}C{cx+r} {cy+k} {cx+k} {cy+r} {cx} {cy+r}C{cx-k} {cy+r} {cx-r} {cy+k} {cx-r} {cy}"
            f"C{cx-r} {cy-k} {cx-k} {cy-r} {cx} {cy-r}C{cx+k} {cy-r} {cx+r} {cy-k} {cx+r} {cy}Z")

def to_path(svgd):
    """Parse and normalise direction, so overlapping pieces add up instead of cancelling in the union."""
    p = pathops.Path(); parse_path(svgd, p.getPen())
    return pathops.simplify(p, fix_winding=True, clockwise=False)

parts = [to_path(circle_path(*d)) for d in dots]
for i, j in LINKS:
    b = bridge(dots[i][:2], dots[i][2], dots[j][:2], dots[j][2])
    if b: parts.append(to_path(b))
symbol = pathops.Path(); pathops.union(parts, symbol.getPen())
symbol = pathops.simplify(symbol, fix_winding=True)
sx0, sy0, sx1, sy1 = symbol.bounds

# Fillet the symbol's inside corners (where two bridges meet on one dot) and refit as clean cubics
import sys; sys.path.insert(0, HERE)
from smooth import smooth_path
FILLET = 0.065 * XH                         # about 35 units: rounds the crease to match the dots, leaves convex curves untouched
symbol = to_path(smooth_path(symbol, FILLET))
sx0, sy0, sx1, sy1 = symbol.bounds

# Place the symbol left of the word: gap 0.42 x-height, centred on the x-height
GAP = 0.42 * XH
dx = wx0 - GAP - sx1; dy = -XH / 2 - (sy0 + sy1) / 2
placed = pathops.Path(); symbol.draw(TransformPen(placed.getPen(), (1, 0, 0, 1, dx, dy)))
placed = pathops.simplify(placed, fix_winding=True, clockwise=False)
lockup = pathops.Path(); pathops.union([placed, word], lockup.getPen())
lockup = pathops.simplify(lockup, fix_winding=True)
placed = pathops.simplify(placed, fix_winding=True)

def svgd(path, ox=0, oy=0, s=1.0):
    pen = SVGPathPen(None, ntos=lambda v: (f"{v:.2f}".rstrip("0").rstrip(".")) or "0")
    path.draw(TransformPen(pen, (s, 0, 0, s, ox, oy))); return pen.getCommands()

INK, WHITE, BLACK, BG = "#1C1F22", "#FFFFFF", "#000000", "#E9EBEA"
def write(name, d, w, h, fill, extra=""):
    open(os.path.join(OUT, name), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" role="img" aria-label="Noa">{extra}<path fill="{fill}" d="{d}"/></svg>\n')

# Lockup (tight bounds), symbol (square), wordmark (tight)
lx0, ly0, lx1, ly1 = lockup.bounds; LW, LH = lx1 - lx0, ly1 - ly0
for name, fill in [("noa-logo.svg", INK), ("noa-logo-black.svg", BLACK), ("noa-logo-white.svg", WHITE)]:
    write(name, svgd(lockup, -lx0, -ly0), LW, LH, fill)
px0, py0, px1, py1 = placed.bounds; side = max(px1 - px0, py1 - py0); pad = side * 0.0
SW = SH = side
sox = -px0 + (SW - (px1 - px0)) / 2; soy = -py0 + (SH - (py1 - py0)) / 2
for name, fill in [("noa-symbol.svg", INK), ("noa-symbol-black.svg", BLACK), ("noa-symbol-white.svg", WHITE)]:
    write(name, svgd(placed, sox, soy), SW, SH, fill)
for name, fill in [("noa-wordmark.svg", INK), ("noa-wordmark-white.svg", WHITE)]:
    write(name, svgd(word, -wx0, -wy0), wx1 - wx0, wy1 - wy0, fill)
# Favicon: symbol with 12% padding, flips to white in dark browser themes
fp = side * 0.12; FS = side + 2 * fp
style = '<style>path{fill:#1C1F22}@media (prefers-color-scheme:dark){path{fill:#FFFFFF}}</style>'
open(os.path.join(OUT, "favicon.svg"), "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FS:.2f} {FS:.2f}">{style}<path d="{svgd(placed, sox + fp, soy + fp)}"/></svg>\n')
# Geometry facts for the README
print(f"lockup {LW:.0f} x {LH:.0f} units; x-height {XH:.0f}; symbol {px1-px0:.0f} x {py1-py0:.0f}; ratio {LW/LH:.3f}")
