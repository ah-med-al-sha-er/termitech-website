"""Tiny geometry kit for the Termitech specimen illustrations."""
import math

def f(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith('.0') else s
    return s.replace('-0.', '-.') if s.startswith('-0.') else (s[1:] if s.startswith('0.') else s)

def cr_points(pts, closed=False, n=12):
    """Sample a Catmull-Rom spline through pts. Returns dense list of points."""
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(P[-2])
    return out

def cr_path(pts, closed=False):
    """Catmull-Rom through pts as cubic Bezier path data."""
    P = list(pts)
    n = len(P)
    if closed:
        get = lambda i: P[i % n]
        rng = range(n)
    else:
        get = lambda i: P[max(0, min(n - 1, i))]
        rng = range(n - 1)
    d = [f"M{f(P[0][0])} {f(P[0][1])}"]
    for i in rng:
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}")
    if closed:
        d.append('Z')
    return ''.join(d)

def mirror(pts, cx=120):
    return [(2 * cx - x, y) for (x, y) in pts]

def sym_shape(half, cx=120):
    """half: points from top-centre down the RIGHT side to bottom-centre. Returns closed path."""
    right = half
    left = [(2 * cx - x, y) for (x, y) in reversed(half[1:-1])]
    return cr_path(right + left, closed=True), right + left

def poly_d(pts, closed=True):
    d = 'M' + ' L'.join(f"{f(x)} {f(y)}" for x, y in pts)
    return d + ('Z' if closed else '')

def arclen(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    return L

def tapered(pts, w0, w1, n=6, cap=True):
    """Filled, tapering stroke along a smooth curve through pts. Returns path d."""
    S = cr_points(pts, n=n)
    L = arclen(S)
    tot = L[-1] or 1
    left, right = [], []
    for i, p in enumerate(S):
        a = S[max(0, i - 1)]
        b = S[min(len(S) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        nx, ny = -dy / m, dx / m
        w = (w0 + (w1 - w0) * (L[i] / tot)) / 2
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    # round tip cap
    tip = []
    if cap:
        p = S[-1]; a = S[-2]
        ang = math.atan2(p[1] - a[1], p[0] - a[0])
        r = w1 / 2
        for k in range(1, 6):
            t = ang + math.pi / 2 - k * math.pi / 6
            tip.append((p[0] + math.cos(t) * r, p[1] + math.sin(t) * r))
    outline = left + tip + list(reversed(right))
    return poly_d(outline)

def along(pts, count, n=24):
    """Points evenly spaced by arc length along a smooth curve (with tangent angle)."""
    S = cr_points(pts, n=n)
    L = arclen(S)
    tot = L[-1]
    out = []
    for k in range(count):
        target = tot * k / (count - 1) if count > 1 else 0
        j = next((i for i, v in enumerate(L) if v >= target), len(L) - 1)
        j = max(1, j)
        a, b = S[j - 1], S[j]
        seg = L[j] - L[j - 1] or 1
        t = (target - L[j - 1]) / seg
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        out.append((x, y, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    return out

def halfwidth_at(outline, y, cx=120):
    """Approximate half-width of a closed outline at height y (max |x-cx| of crossings)."""
    best = 0
    pts = outline + [outline[0]]
    for a, b in zip(pts, pts[1:]):
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            t = (y - a[1]) / (b[1] - a[1])
            x = a[0] + (b[0] - a[0]) * t
            best = max(best, abs(x - cx))
    return best

def segment_arcs(outline_dense, ys, inset=2.5, bow=3.0, cx=120):
    d = []
    for y in ys:
        w = halfwidth_at(outline_dense, y, cx) - inset
        if w <= 1:
            continue
        d.append(f"M{f(cx - w)} {f(y)} Q{f(cx)} {f(y + bow)} {f(cx + w)} {f(y)}")
    return ''.join(d)

def svg(body, w=240, h=240, title=''):
    t = f'<title>{title}</title>' if title else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round">{t}{body}</svg>')
