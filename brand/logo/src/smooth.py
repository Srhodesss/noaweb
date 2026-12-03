"""Round off sharp inside corners of a filled outline, then refit it as smooth cubic Beziers.
Method: rasterise at high resolution, morphological closing with a round fillet radius
(fills concave corners only, convex curves are untouched), trace the edge at sub-pixel
accuracy, and fit cubics with Schneider's algorithm (Graphics Gems, 1990)."""
import numpy as np
from scipy import ndimage
from skimage import draw, measure
from fontTools.pens.basePen import BasePen

class FlattenPen(BasePen):
    def __init__(self, steps=24):
        super().__init__(None); self.contours = []; self.cur = []; self.steps = steps
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps; mt = 1 - t
            self.cur.append((mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0],
                             mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]))
    def _closePath(self): self.contours.append(self.cur); self.cur = []
    _endPath = _closePath

# ---- Schneider curve fitting ----
def _bez(ctrl, t):
    mt = 1 - t
    return (mt**3)[:, None]*ctrl[0] + (3*mt*mt*t)[:, None]*ctrl[1] + (3*mt*t*t)[:, None]*ctrl[2] + (t**3)[:, None]*ctrl[3]
def _q1(ctrl, t):
    mt = 1 - t
    return (3*mt*mt)[:, None]*(ctrl[1]-ctrl[0]) + (6*mt*t)[:, None]*(ctrl[2]-ctrl[1]) + (3*t*t)[:, None]*(ctrl[3]-ctrl[2])
def _q2(ctrl, t):
    mt = 1 - t
    return (6*mt)[:, None]*(ctrl[2]-2*ctrl[1]+ctrl[0]) + (6*t)[:, None]*(ctrl[3]-2*ctrl[2]+ctrl[1])
def _chord(pts):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; return d / d[-1]
def _gen(pts, u, t1, t2):
    p0, p3 = pts[0], pts[-1]
    A1 = (3*(1-u)**2*u)[:, None]*t1; A2 = (3*(1-u)*u*u)[:, None]*t2
    C = np.array([[np.sum(A1*A1), np.sum(A1*A2)], [np.sum(A1*A2), np.sum(A2*A2)]])
    tmp = pts - _bez(np.array([p0, p0, p3, p3]), u)
    X = np.array([np.sum(A1*tmp), np.sum(A2*tmp)])
    det = C[0, 0]*C[1, 1] - C[0, 1]*C[1, 0]
    seg = np.linalg.norm(p3 - p0)
    if abs(det) > 1e-12:
        a1 = (X[0]*C[1, 1] - X[1]*C[0, 1]) / det; a2 = (C[0, 0]*X[1] - C[1, 0]*X[0]) / det
    else: a1 = a2 = seg / 3
    if a1 < 1e-6*seg or a2 < 1e-6*seg: a1 = a2 = seg / 3
    return np.array([p0, p0 + t1*a1, p3 + t2*a2, p3])
def _err(pts, ctrl, u):
    d = np.sum((_bez(ctrl, u) - pts)**2, axis=1); i = int(np.argmax(d)); return d[i], i
def _repar(ctrl, pts, u):
    d = _bez(ctrl, u) - pts; q1 = _q1(ctrl, u); q2 = _q2(ctrl, u)
    num = np.sum(d*q1, axis=1); den = np.sum(q1*q1 + d*q2, axis=1)
    return np.clip(u - np.where(np.abs(den) > 1e-12, num/den, 0), 0, 1)
def fit(pts, t1, t2, err):
    if len(pts) == 2:
        dist = np.linalg.norm(pts[1]-pts[0]) / 3; return [np.array([pts[0], pts[0]+t1*dist, pts[1]+t2*dist, pts[1]])]
    u = _chord(pts); ctrl = _gen(pts, u, t1, t2); e, split = _err(pts, ctrl, u)
    if e < err: return [ctrl]
    if e < err*4:
        for _ in range(20):
            u = _repar(ctrl, pts, u); ctrl = _gen(pts, u, t1, t2); e, split = _err(pts, ctrl, u)
            if e < err: return [ctrl]
    split = min(max(split, 1), len(pts)-2)
    tc = pts[split-1] - pts[split+1]; tc = tc / (np.linalg.norm(tc) or 1)
    return fit(pts[:split+1], t1, tc, err) + fit(pts[split:], -tc, t2, err)

def smooth_path(path, fillet, scale=12.0, tol=0.15):
    """path: a pathops.Path (one or more contours, nonzero fill). fillet: radius in path units.
    Returns an SVG path string in the same units."""
    fp = FlattenPen(); path.draw(fp)
    x0, y0, x1, y1 = path.bounds; pad = fillet * 2 + 4
    W = int((x1 - x0 + 2*pad) * scale) + 1; H = int((y1 - y0 + 2*pad) * scale) + 1
    mask = np.zeros((H, W), bool)
    for c in fp.contours:
        a = np.array(c); rr, cc = draw.polygon((a[:, 1]-y0+pad)*scale, (a[:, 0]-x0+pad)*scale, (H, W))
        mask[rr, cc] ^= True                      # even-odd: holes stay open
    R = fillet * scale
    dil = ndimage.distance_transform_edt(~mask) <= R          # dilate by R
    clo = ndimage.distance_transform_edt(dil) > R             # erode by R: concave corners get an R fillet
    img = ndimage.gaussian_filter(clo.astype(float), 1.2)
    out = []
    for cnt in measure.find_contours(img, 0.5):
        pts = np.c_[cnt[:, 1], cnt[:, 0]]
        if len(pts) < 20: continue
        pts = pts[:-1] if np.allclose(pts[0], pts[-1]) else pts
        # rotate so the contour starts at its leftmost point, then close it
        i = int(np.argmin(pts[:, 0])); pts = np.r_[pts[i:], pts[:i], pts[i:i+1]]
        tan = pts[1] - pts[-2]; tan = tan / np.linalg.norm(tan)
        segs = fit(pts, tan, -tan, (tol * scale) ** 2)     # tol is in path units
        tx = lambda p: f"{p[0]/scale + x0 - pad:.2f} {p[1]/scale + y0 - pad:.2f}"
        d = f"M{tx(segs[0][0])}" + "".join(f"C{tx(s[1])} {tx(s[2])} {tx(s[3])}" for s in segs) + "Z"
        out.append(d)
    return "".join(out)
