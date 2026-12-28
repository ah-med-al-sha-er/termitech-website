"""Drawing kit for the Termitech specimen plates (second edition).

Everything is generated as plain geometry: tapered filled strokes for limbs, smooth outlines for
body parts, and engraving-style tone (contour hatching, parallel hatching, stipple) computed with
shapely, so the output needs no clipPath/mask/ids and stays safe to inline many times per page.

Colour only through the site's theme classes:
  sb  light body fill + ink stroke      st  tint fill + ink stroke
  sf  ink fill                          sk  ink stroke
  sd  detail stroke                     sdf detail fill
  sw  background-colour stroke (knock-out halos)
"""
import math, random
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity

INK = '#17140F'; DET = '#6E685F'; TINT = '#EEE9E0'; WHITE = '#fff'; RED = '#CE1619'
SHADOW = (0.62, 0.78)           # direction pointing INTO the shadow (light comes from top-left)

# ───────────────────────────────────────────── vectors
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def mul(p, s): return (p[0] * s, p[1] * s)
def lerp(a, b, t): return a + (b - a) * t
def lerp2(p, q, t): return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def unit(v):
    l = math.hypot(v[0], v[1]) or 1e-9
    return (v[0] / l, v[1] / l)
def perp(v): return (-v[1], v[0])
def rot(p, deg, o=(0, 0)):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)
def mirror(pts, cx=120): return [(2 * cx - x, y) for x, y in pts]
def jitter(pts, amt, seed=0):
    r = random.Random(seed)
    return [(x + r.uniform(-amt, amt), y + r.uniform(-amt, amt)) for x, y in pts]

# ───────────────────────────────────────────── curves
def crs(pts, n=10, closed=False):
    """Centripetal Catmull-Rom through pts (no overshoot on uneven spacing)."""
    P = [tuple(p) for p in pts]
    if len(P) < 3 and not closed:
        return resample(P, count=max(2, n))
    ext = ([P[-1]] + P + [P[0], P[1]]) if closed else ([add(P[0], sub(P[0], P[1]))] + P + [add(P[-1], sub(P[-1], P[-2]))])
    spans = len(P) if closed else len(P) - 1
    out = []
    for i in range(spans):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        t0 = 0.0
        t1 = t0 + max(dist(p0, p1), 1e-4) ** 0.5
        t2 = t1 + max(dist(p1, p2), 1e-4) ** 0.5
        t3 = t2 + max(dist(p2, p3), 1e-4) ** 0.5
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            A1 = add(mul(p0, (t1 - t) / (t1 - t0)), mul(p1, (t - t0) / (t1 - t0)))
            A2 = add(mul(p1, (t2 - t) / (t2 - t1)), mul(p2, (t - t1) / (t2 - t1)))
            A3 = add(mul(p2, (t3 - t) / (t3 - t2)), mul(p3, (t - t2) / (t3 - t2)))
            B1 = add(mul(A1, (t2 - t) / (t2 - t0)), mul(A2, (t - t0) / (t2 - t0)))
            B2 = add(mul(A2, (t3 - t) / (t3 - t1)), mul(A3, (t - t1) / (t3 - t1)))
            out.append(add(mul(B1, (t2 - t) / (t2 - t1)), mul(B2, (t - t1) / (t2 - t1))))
    if not closed:
        out.append(P[-1])
    return out

def cumlen(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + dist(a, b))
    return L

def resample(pts, step=None, count=None):
    L = cumlen(pts); total = L[-1] or 1e-9
    if count is None:
        count = max(2, int(round(total / step)) + 1)
    out, j = [], 0
    for i in range(count):
        s = total * i / (count - 1)
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        seg = (L[j + 1] - L[j]) or 1e-9
        out.append(lerp2(pts[j], pts[j + 1], (s - L[j]) / seg))
    return out

def point_at(pts, t):
    """Point and unit tangent at fraction t of arc length."""
    L = cumlen(pts); s = L[-1] * min(max(t, 0), 1)
    for j in range(len(L) - 1):
        if L[j + 1] >= s:
            seg = (L[j + 1] - L[j]) or 1e-9
            return lerp2(pts[j], pts[j + 1], (s - L[j]) / seg), unit(sub(pts[j + 1], pts[j]))
    return pts[-1], unit(sub(pts[-1], pts[-2]))

def tangents(pts):
    T = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        T.append(unit(sub(b, a)))
    return T

def wfun(spec):
    """Width spec -> function of t. spec: number, (w0, w1), or [(t, w), ...] keyframes (smoothstep)."""
    if callable(spec):
        return spec
    if isinstance(spec, (int, float)):
        return lambda t: spec
    if len(spec) == 2 and not isinstance(spec[0], (tuple, list)):
        w0, w1 = spec
        return lambda t: lerp(w0, w1, t)
    keys = sorted(spec)
    def f(t):
        if t <= keys[0][0]: return keys[0][1]
        for (ta, wa), (tb, wb) in zip(keys, keys[1:]):
            if t <= tb:
                u = (t - ta) / ((tb - ta) or 1e-9)
                u = u * u * (3 - 2 * u)
                return lerp(wa, wb, u)
        return keys[-1][1]
    return f

def taper(center, width, smooth=True, cap0=True, cap1=True, step=0.8):
    """Variable-width stroke as a closed outline polygon (list of points)."""
    base = crs(center, 12) if (smooth and len(center) > 2) else list(center)
    pts = resample(base, step=step)
    if len(pts) < 3:
        pts = resample(base, count=3)
    T = tangents(pts); L = cumlen(pts); tot = L[-1] or 1e-9
    wf = wfun(width)
    left, right = [], []
    for p, t, s in zip(pts, T, L):
        w = max(wf(s / tot), 0.05) / 2
        n = perp(t)
        left.append(add(p, mul(n, w))); right.append(sub(p, mul(n, w)))
    out = list(left)
    if cap1:
        w = max(wf(1), 0.05) / 2; t = T[-1]; n = perp(t)
        for k in range(1, 4):
            a = math.pi * k / 4
            out.append(add(pts[-1], add(mul(n, w * math.cos(a)), mul(t, w * math.sin(a)))))
    out += list(reversed(right))
    if cap0:
        w = max(wf(0), 0.05) / 2; t = T[0]; n = perp(t)
        for k in range(1, 4):
            a = math.pi * k / 4
            out.append(add(pts[0], add(mul(n, -w * math.cos(a)), mul(t, -w * math.sin(a)))))
    return out

def clean(poly_pts, tol=0.05):
    """Fix self-intersections and drop redundant points; returns list of exterior rings."""
    g = Polygon(poly_pts).buffer(0)
    g = g.simplify(tol, preserve_topology=True)
    geoms = getattr(g, 'geoms', [g])
    return [list(x.exterior.coords)[:-1] for x in geoms if not x.is_empty and x.area > 0.02]

def ellipse(c, rx, ry, rotdeg=0, n=28):
    return [rot((c[0] + rx * math.cos(2 * math.pi * k / n), c[1] + ry * math.sin(2 * math.pi * k / n)), rotdeg, c) for k in range(n)]

def sym(half, cx=120, n=10):
    """Closed symmetric outline from a right-half control polyline (top-centre ... bottom-centre)."""
    full = list(half) + [(2 * cx - x, y) for x, y in reversed(half[1:-1])]
    return crs(full, n, closed=True)

def poly(pts):
    return Polygon(pts).buffer(0)

def ring_points(geom):
    geoms = getattr(geom, 'geoms', [geom])
    out = []
    for g in geoms:
        if g.is_empty: continue
        if g.geom_type == 'Polygon':
            out.append(list(g.exterior.coords))
    return out

def lines_of(geom, minlen=0.8):
    out = []
    if geom.is_empty: return out
    geoms = getattr(geom, 'geoms', [geom])
    for g in geoms:
        if g.geom_type == 'LineString' and g.length >= minlen:
            out.append(list(g.coords))
        elif g.geom_type in ('MultiLineString', 'GeometryCollection'):
            out += lines_of(g, minlen)
    return out

# ───────────────────────────────────────────── tone
def hatch(region, angle, spacing, inset=0.5, minlen=1.0, phase=0.0, trim=0.0):
    """Parallel straight hatching clipped to a shapely region. angle in degrees (0 = horizontal)."""
    if inset:
        region = region.buffer(-inset)
    if region.is_empty:
        return []
    c = region.centroid
    R = affinity.rotate(region, -angle, origin=c)
    x0, y0, x1, y1 = R.bounds
    segs = []
    y = y0 + spacing * (0.5 + phase)
    while y < y1:
        g = LineString([(x0 - 2, y), (x1 + 2, y)]).intersection(R)
        for ln in lines_of(g, minlen):
            ln = LineString(ln)
            if trim and ln.length > 2 * trim + minlen:
                a = ln.interpolate(trim); b = ln.interpolate(ln.length - trim)
                ln = LineString([a, b])
            back = affinity.rotate(ln, angle, origin=c)
            segs.append(list(back.coords))
        y += spacing
    return segs

def contour_hatch(region, rings=5, spacing=0.9, start=0.75, thresholds=None, shadow=SHADOW, minlen=1.5, step=0.6):
    """Lines that follow the outline inside the shadow side, shortening toward the inside
    like engraved modelling. thresholds[i] = minimum dot(outward normal, shadow dir) to keep."""
    if thresholds is None:
        thresholds = [lerp(-0.15, 0.72, i / max(rings - 1, 1)) for i in range(rings)]
    out = []
    sd = unit(shadow)
    for i in range(rings):
        g = region.buffer(-(start + i * spacing), join_style=1)
        if g.is_empty: break
        for ring in ring_points(g):
            pts = resample(ring, step=step)
            T = tangents(pts)
            # outward normal for a CCW ring is (t.y, -t.x); detect orientation
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:]))
            sgn = 1 if area > 0 else -1
            keep = []
            for p, t in zip(pts, T):
                n = (t[1] * sgn, -t[0] * sgn)
                keep.append(n[0] * sd[0] + n[1] * sd[1] >= thresholds[i])
            # rotate so that we start at a gap
            if all(keep):
                out.append(pts); continue
            k0 = keep.index(False)
            pts = pts[k0:] + pts[:k0]; keep = keep[k0:] + keep[:k0]
            run = []
            for p, kp in zip(pts, keep):
                if kp: run.append(p)
                elif run:
                    if cumlen(run)[-1] >= minlen: out.append(run)
                    run = []
            if run and cumlen(run)[-1] >= minlen: out.append(run)
    return out

def stipple(region, spacing=1.4, seed=1, density=None, tries=4000):
    """Blue-noise dots inside region. density(p) -> keep probability (0..1)."""
    r = random.Random(seed)
    x0, y0, x1, y1 = region.bounds
    pts = []
    grid = {}
    cell = spacing / math.sqrt(2)
    def ok(p):
        gx, gy = int(p[0] / cell), int(p[1] / cell)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                q = grid.get((gx + dx, gy + dy))
                if q and dist(p, q) < spacing:
                    return False
        return True
    for _ in range(tries):
        p = (r.uniform(x0, x1), r.uniform(y0, y1))
        if not region.contains(Point(p)) or not ok(p):
            continue
        if density and r.random() > density(p):
            continue
        pts.append(p); grid[(int(p[0] / cell), int(p[1] / cell))] = p
    return pts

def shade_side(p, centre, shadow=SHADOW):
    """0..1, how far p sits toward the shadow side of centre."""
    v = unit(sub(p, centre))
    return max(0.0, v[0] * unit(shadow)[0] + v[1] * unit(shadow)[1])

# ───────────────────────────────────────────── output
def fmt(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    if s in ('-0', ''): s = '0'
    if s.startswith('0.'): s = s[1:]
    elif s.startswith('-0.'): s = '-' + s[2:]
    return s

def d_poly(pts, closed=False):
    s = 'M' + ' '.join(f'{fmt(x)} {fmt(y)}' for x, y in pts[:1])
    s += ''.join(f'L{fmt(x)} {fmt(y)}' for x, y in pts[1:])
    return s + ('Z' if closed else '')

def d_smooth(pts, closed=False):
    """Uniform Catmull-Rom through pts as cubic Beziers."""
    P = list(pts); n = len(P)
    if n < 3:
        return d_poly(P, closed)
    get = (lambda i: P[i % n]) if closed else (lambda i: P[max(0, min(n - 1, i))])
    out = [f'M{fmt(P[0][0])} {fmt(P[0][1])}']
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f'C{fmt(c1[0])} {fmt(c1[1])} {fmt(c2[0])} {fmt(c2[1])} {fmt(p2[0])} {fmt(p2[1])}')
    return ''.join(out) + ('Z' if closed else '')

STY = {
    'sb': lambda w: f'class="sb" fill="{WHITE}" stroke="{INK}" stroke-width="{fmt(w)}"',
    'st': lambda w: f'class="st" fill="{TINT}" stroke="{INK}" stroke-width="{fmt(w)}"',
    'sf': lambda w: f'class="sf" fill="{INK}"',
    'sk': lambda w: f'class="sk" stroke="{INK}" stroke-width="{fmt(w)}"',
    'sd': lambda w: f'class="sd" stroke="{DET}" stroke-width="{fmt(w)}"',
    'sdf': lambda w: f'class="sdf" fill="{DET}"',
    'sw': lambda w: f'class="sw" stroke="{WHITE}" stroke-width="{fmt(w)}"',
}

class Sub:
    """One subpath: points + how to draw them."""
    __slots__ = ('pts', 'closed', 'mode')
    def __init__(self, pts, closed=False, mode='poly'):
        self.pts, self.closed, self.mode = list(pts), closed, mode

class Plate:
    def __init__(self, name):
        self.name = name
        self.items = []      # (cls, width, [Sub], extra_attrs)
        self.marks = []      # (n, feature_pt, label_pt)

    # generic
    def add(self, cls, subs, w=1.0, extra=''):
        subs = [s for s in subs if s and len(s.pts) >= 1]
        if not subs:
            return
        if self.items and self.items[-1][0] == cls and abs(self.items[-1][1] - w) < 1e-6 and self.items[-1][3] == extra and cls not in ('sb', 'st') and not extra:
            self.items[-1][2].extend(subs)      # merge with the previous path (same look, adjacent in z-order)
            return
        self.items.append((cls, w, subs, extra))

    # convenience
    def outline(self, cls, pts, w=1.3, halo=0.0, smooth=True, closed=True, extra=''):
        mode = 'smooth' if smooth else 'poly'
        if halo:
            self.add('sw', [Sub(pts, closed, mode)], w + 2 * halo)
        self.add(cls, [Sub(pts, closed, mode)], w, extra)

    def fills(self, polys, cls='sf', tol=0.07, halo=0.0, extra=''):
        subs = []
        for p in polys:
            for ring in clean(p, tol):
                subs.append(Sub(ring, True, 'poly'))
        if halo:
            self.add('sw', [Sub(x.pts, True, 'poly') for x in subs], 2 * halo)
        self.add(cls, subs, 1, extra)

    def strokes(self, lines, cls='sd', w=0.4, smooth=False):
        subs = []
        for ln in lines:
            if len(ln) < 2: continue
            if not smooth and len(ln) > 2:
                ln = list(LineString(ln).simplify(0.1).coords)
            subs.append(Sub(ln, False, 'smooth' if smooth and len(ln) > 2 else 'poly'))
        self.add(cls, subs, w)

    def dots(self, pts, cls='sd', d=0.9):
        self.add(cls, [Sub([p], False, 'dot') for p in pts], d)

    def mark(self, n, feature, label):
        self.marks.append((n, feature, label))

    # geometry over all drawn items (for fitting)
    def bbox(self):
        xs, ys = [], []
        for cls, w, subs, _ in self.items:
            for s in subs:
                if s.mode == 'ellipse':
                    (cx, cy), (rx, ry), _a = s.pts
                    xs += [cx - rx, cx + rx]; ys += [cy - rx, cy + rx]
                    continue
                for x, y in s.pts:
                    xs.append(x); ys.append(y)
        return min(xs), min(ys), max(xs), max(ys)

    def transform(self, fn, scale=1.0):
        for cls, w, subs, _ in self.items:
            for s in subs:
                if s.mode == 'ellipse':
                    c, (rx, ry), a = s.pts
                    s.pts = [fn(c), (rx * scale, ry * scale), a]
                else:
                    s.pts = [fn(p) for p in s.pts]
        self.marks = [(n, fn(a), fn(b)) for n, a, b in self.marks]

    def fit(self, size=186, centre=(120, 120), keep_marks=True):
        x0, y0, x1, y1 = self.bbox()
        s = size / max(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.transform(lambda p: (centre[0] + (p[0] - cx) * s, centre[1] + (p[1] - cy) * s), s)
        return s

    def svg(self):
        body = []
        for cls, w, subs, extra in self.items:
            parts = []
            for s in subs:
                if s.mode == 'dot':
                    x, y = s.pts[0]; parts.append(f'M{fmt(x)} {fmt(y)}h.1')
                elif s.mode == 'ellipse':
                    (cx, cy), (rx, ry), (a, _) = s.pts
                    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                    x1, y1 = cx + rx * ca, cy + rx * sa; x2, y2 = cx - rx * ca, cy - rx * sa
                    parts.append(f'M{fmt(x1)} {fmt(y1)}A{fmt(rx)} {fmt(ry)} {fmt(a)} 1 0 {fmt(x2)} {fmt(y2)}A{fmt(rx)} {fmt(ry)} {fmt(a)} 1 0 {fmt(x1)} {fmt(y1)}Z')
                elif s.mode == 'smooth':
                    parts.append(d_smooth(s.pts, s.closed))
                else:
                    parts.append(d_poly(s.pts, s.closed))
            attrs = STY[cls](w)
            if extra:
                attrs += ' ' + extra
            body.append(f'<path d="{"".join(parts)}" {attrs}/>')
        for n, (fx, fy), (lx, ly) in self.marks:
            body.append(
                f'<g class="mk" data-n="{n}"><path d="M{fmt(fx)} {fmt(fy)}L{fmt(lx)} {fmt(ly)}" stroke="{RED}" stroke-width=".8"/>'
                f'<circle cx="{fmt(fx)}" cy="{fmt(fy)}" r="1.6" fill="{RED}"/>'
                f'<circle cx="{fmt(lx)}" cy="{fmt(ly)}" r="6.5" fill="{RED}"/>'
                f'<text x="{fmt(lx)}" y="{fmt(ly + 3.15)}" fill="#fff" font-family="Plex Sans, system-ui, sans-serif" '
                f'font-size="9" font-weight="600" text-anchor="middle">{n}</text></g>')
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" fill="none" stroke-linecap="round" '
                'stroke-linejoin="round" class="specimen">' + ''.join(body) + '</svg>')

# ───────────────────────────────────────────── insect parts
def segmented_leg(joints, widths, gap=0.0, smooth=False):
    """A limb as separate tapered segments between consecutive joints.
    widths: list of (w_start, w_mid, w_end) per segment. Returns list of polygons."""
    out = []
    for i, (a, b) in enumerate(zip(joints, joints[1:])):
        w0, wm, w1 = widths[min(i, len(widths) - 1)]
        d = unit(sub(b, a))
        a2 = add(a, mul(d, gap)); b2 = sub(b, mul(d, gap))
        mid = lerp2(a2, b2, 0.5)
        out.append(taper([a2, mid, b2], [(0, w0), (0.45, wm), (1, w1)], smooth=False))
    return out

def chain(pts, n, r0, r1, squash=0.82):
    """Bead chain along a polyline: n ellipses (moniliform antenna)."""
    line = crs(pts, 10) if len(pts) > 2 else pts
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        p, tg = point_at(line, t)
        r = lerp(r0, r1, i / max(n - 1, 1))
        ang = math.degrees(math.atan2(tg[1], tg[0]))
        out.append(ellipse(p, r * 1.05, r * squash, ang, n=14))
    return out

def claws(tip, direction, size=1.6, spread=26):
    """Two tiny curved claws at a tarsus tip, as filled tapers."""
    d = unit(direction)
    out = []
    for sgn in (-1, 1):
        a = math.radians(spread * sgn)
        v = (d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a))
        b = add(tip, mul(v, size)); c = add(add(b, mul(perp(v), -0.38 * sgn * size)), mul(v, 0.25 * size))
        out.append(taper([tip, b, c], (0.62, 0.1), smooth=True, step=0.3))
    return out

def setae(edge_pts, every=3.0, length=1.6, side=1, seed=3, angle=35):
    """Short hairs along a polyline, pointing outward (side=+1 left normal, -1 right)."""
    r = random.Random(seed)
    pts = resample(edge_pts, step=every)
    T = tangents(pts)
    out = []
    for p, t in zip(pts[1:-1], T[1:-1]):
        n = mul(perp(t), side)
        v = unit(add(mul(n, math.cos(math.radians(angle))), mul(t, math.sin(math.radians(angle)))))
        L = length * r.uniform(0.7, 1.15)
        out.append([p, add(p, mul(v, L))])
    return out

# ───────────────────────────────────────────── smooth shapes that match their output exactly
def symctrl(half, cx=120):
    """Full closed control polygon from a right-half list (top-centre ... bottom-centre)."""
    return list(half) + [(2 * cx - x, y) for x, y in reversed(half[1:-1])]

def bez_sample(P, closed=True, n=8):
    """Sample the same uniform Catmull-Rom Beziers that d_smooth() writes."""
    P = list(P); m = len(P)
    if m < 3:
        return resample(P, count=max(2, n))
    get = (lambda i: P[i % m]) if closed else (lambda i: P[max(0, min(m - 1, i))])
    out = []
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        for k in range(n):
            t = k / n; u = 1 - t
            out.append((u**3 * p1[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t**3 * p2[0],
                        u**3 * p1[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t**3 * p2[1]))
    if not closed:
        out.append(P[-1])
    return out

def _shape(self, cls, ctrl, w=1.2, halo=0.0, closed=True, extra=''):
    self.outline(cls, ctrl, w, halo=halo, smooth=True, closed=closed, extra=extra)
    return Polygon(bez_sample(ctrl, closed, 10)).buffer(0)
Plate.shape = _shape

def translate_geom(g, dx, dy):
    return affinity.translate(g, dx, dy)

# ───────────────────────────────────────────── weighted outlines (heavier on the shadow side)
def weighted_ring(dense, wmin=0.8, wmax=2.0, shadow=SHADOW, bias=0.15, tol=0.07, closed=True):
    """Ink outline whose weight swells on the shadow side. Returns list of rings (exterior + holes)."""
    pts = resample(dense + ([dense[0]] if closed else []), step=0.7)
    if closed: pts = pts[:-1]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    sgn = 1 if area > 0 else -1
    T = tangents(pts) if not closed else [unit(sub(pts[(i + 1) % len(pts)], pts[i - 1])) for i in range(len(pts))]
    sd = unit(shadow)
    outer, inner = [], []
    for p, t in zip(pts, T):
        n = (t[1] * sgn, -t[0] * sgn)           # outward normal
        k = (n[0] * sd[0] + n[1] * sd[1] + bias) / (1 + bias)
        k = max(0.0, min(1.0, k)); k = k * k * (3 - 2 * k)
        w = lerp(wmin, wmax, k)
        outer.append(add(p, mul(n, w * 0.45))); inner.append(sub(p, mul(n, w * 0.55)))
    ringg = Polygon(outer).buffer(0).difference(Polygon(inner).buffer(0)).simplify(tol, preserve_topology=True)
    rings = []
    for g in getattr(ringg, 'geoms', [ringg]):
        if g.is_empty or g.geom_type != 'Polygon': continue
        rings.append(list(g.exterior.coords)[:-1])
        rings += [list(h.coords)[:-1] for h in g.interiors]
    return rings

def _body(self, ctrl, cls='sb', wmin=0.75, wmax=1.9, halo=1.0, bias=0.15, shadow=SHADOW):
    """Filled body part with a weighted ink outline. Returns the shapely polygon."""
    dense = bez_sample(ctrl, True, 12)
    if halo:
        self.add('sw', [Sub(ctrl, True, 'smooth')], wmax + 2 * halo)
    self.add(cls, [Sub(ctrl, True, 'smooth')], 0.12)
    rings = weighted_ring(dense, wmin, wmax, shadow, bias)
    self.add('sf', [Sub(r, True, 'poly') for r in rings], 1, 'fill-rule="evenodd"')
    return Polygon(dense).buffer(0)
Plate.body = _body

def _ellipses(self, cls, specs, w=0.8):
    """specs: [(centre, rx, ry, angle_deg)] drawn with two arcs each (compact)."""
    subs = []
    for c, rx, ry, a in specs:
        subs.append(Sub([c, (rx, ry), (a, 0)], True, 'ellipse'))
    self.add(cls, subs, w)
Plate.ellipses = _ellipses



def shadow_crescents(dense, wmin, wmax, shadow=SHADOW, bias=0.15, tol=0.07):
    """Extra outline weight on the shadow side only (the base stroke supplies wmin all round)."""
    pts = resample(dense + [dense[0]], step=0.7)[:-1]
    m = len(pts)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    sgn = 1 if area > 0 else -1
    sd = unit(shadow)
    ks, ns = [], []
    for i in range(m):
        t = unit(sub(pts[(i + 1) % m], pts[i - 1]))
        n = (t[1] * sgn, -t[0] * sgn)
        k = (n[0] * sd[0] + n[1] * sd[1] + bias) / (1 + bias)
        k = max(0.0, min(1.0, k)); k = k * k * (3 - 2 * k)
        ks.append(k); ns.append(n)
    on = [k > 0.03 for k in ks]
    if all(on):
        return weighted_ring(dense, wmin, wmax, shadow, bias, tol)
    if not any(on):
        return []
    s0 = on.index(False)
    order = list(range(s0, m)) + list(range(0, s0))
    runs, cur = [], []
    for i in order:
        if on[i]: cur.append(i)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    out = []
    for run in runs:
        if len(run) < 3: continue
        outer, inner = [], []
        for i in run:
            w = lerp(wmin, wmax, ks[i])
            outer.append(add(pts[i], mul(ns[i], w * 0.47)))
            inner.append(sub(pts[i], mul(ns[i], w * 0.53)))
        g = Polygon(outer + list(reversed(inner))).buffer(0).simplify(tol, preserve_topology=True)
        for gg in getattr(g, 'geoms', [g]):
            if not gg.is_empty and gg.geom_type == 'Polygon':
                out.append(list(gg.exterior.coords)[:-1])
    return out

def _body2(self, ctrl, cls='sb', wmin=0.75, wmax=1.9, halo=1.0, bias=0.15, shadow=SHADOW):
    """Filled body part: base stroke at wmin plus a shadow-side weight crescent. Returns the polygon."""
    if len(ctrl) > 40:      # dense outline (tapers, tubes): write it as a simplified polygon instead
        return self.body_poly(ctrl, cls, wmin, wmax, halo, tol=0.09, bias=bias, shadow=shadow)
    dense = bez_sample(ctrl, True, 12)
    if halo:
        self.add('sw', [Sub(ctrl, True, 'smooth')], wmax + 2 * halo)
    self.add(cls, [Sub(ctrl, True, 'smooth')], wmin)
    cres = shadow_crescents(dense, wmin, wmax, shadow, bias)
    if cres:
        self.add('sf', [Sub(r, True, 'poly') for r in cres], 1)
    return Polygon(dense).buffer(0)
Plate.body = _body2


def _bodies(self, ctrls, cls='sb', wmin=0.75, wmax=1.9, halo=1.0, bias=0.15, shadow=SHADOW):
    """Several non-overlapping parts drawn as one batch (fewer elements). Returns polygons."""
    if halo:
        self.add('sw', [Sub(c, True, 'smooth') for c in ctrls], wmax + 2 * halo)
    self.add(cls, [Sub(c, True, 'smooth') for c in ctrls], wmin)
    cres = []
    gs = []
    for c in ctrls:
        dense = bez_sample(c, True, 12)
        cres += shadow_crescents(dense, wmin, wmax, shadow, bias)
        gs.append(Polygon(dense).buffer(0))
    if cres:
        self.add('sf', [Sub(r, True, 'poly') for r in cres], 1)
    return gs
Plate.bodies = _bodies


def _body_poly(self, pts, cls='sb', wmin=0.75, wmax=1.9, halo=1.0, tol=0.1, bias=0.15, shadow=SHADOW):
    """Like body(), for long outlines given as dense points: written as a simplified polygon."""
    g = Polygon(pts).buffer(0).simplify(tol, preserve_topology=True)
    ring = list(g.exterior.coords)[:-1]
    if halo:
        self.add('sw', [Sub(ring, True, 'poly')], wmax + 2 * halo)
    self.add(cls, [Sub(ring, True, 'poly')], wmin)
    cres = shadow_crescents(resample(ring + [ring[0]], step=0.7)[:-1], wmin, wmax, shadow, bias)
    if cres:
        self.add('sf', [Sub(r, True, 'poly') for r in cres], 1)
    return g
Plate.body_poly = _body_poly
