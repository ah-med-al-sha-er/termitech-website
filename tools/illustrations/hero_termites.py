"""Replace the hero 'beneath' stick termites (symbol + 71 <use>) with small drawn workers as plain paths.
Gallery shapes, positions and the file's root/background content stay byte-identical."""
import sys, math, random, re, json, subprocess, pathlib
import hero as H0                      # original generator (same LINES / CLUSTERS / RNG seed)
from lib import *
from shapely.geometry import Polygon as SP, Point as SPt
import mini

def chambers_and_placements():
    """Re-run the original chamber + placement logic with the original RNG sequence, keeping the shapes."""
    rnd = random.Random(1996)
    shapes, boxes = [], []
    by_plank = {}
    for (p, i, x0, pts) in H0.LINES:
        by_plank.setdefault(p, []).append((i, x0, pts))
    for (cx, cy, rx, ry) in H0.CLUSTERS:
        for p, lst in by_plank.items():
            for (i, x0, pts), (j, x1, pts2) in zip(lst, lst[1:]):
                mid = (x0 + x1) / 2
                if abs(mid - cx) > rx: continue
                if rnd.random() < 0.28: continue
                span = ry * math.sqrt(max(0, 1 - ((mid - cx) / rx) ** 2))
                if span < 24: continue
                y1 = cy - span * rnd.uniform(0.55, 1.0)
                y2 = cy + span * rnd.uniform(0.55, 1.0)
                cuts = [y1, y2] if rnd.random() < 0.5 else [y1, (y1 + y2) / 2 - 6, (y1 + y2) / 2 + 6, y2]
                for a, b in zip(cuts[0::2], cuts[1::2]):
                    if b - a < 18: continue
                    left, right = [], []
                    steps = max(4, int((b - a) / 15))
                    for k in range(steps + 1):
                        y = a + (b - a) * k / steps
                        t = (y - a) / (b - a)
                        taper_ = math.sin(math.pi * t) ** 0.32
                        xl = H0.x_on(pts, y); xr = H0.x_on(pts2, y)
                        w = (xr - xl) / 2 - 1.4
                        m = (xl + xr) / 2
                        left.append((m - w * taper_, y)); right.append((m + w * taper_, y))
                    shape = left + list(reversed(right))
                    shapes.append(shape)
                    boxes.append([round(min(x for x, _ in shape)), round(a), round(max(x for x, _ in shape)), round(b)])
    places = []
    for bi, (x1, y1, x2, y2) in enumerate(boxes):
        if y2 - y1 < 28 or rnd.random() < 0.35: continue
        n = 1 if y2 - y1 < 60 else 2
        for k in range(n):
            cx = (x1 + x2) / 2
            cy = y1 + (y2 - y1) * (k + 1) / (n + 1)
            rot_ = (0 if rnd.random() < 0.5 else 180) + rnd.uniform(-10, 10)
            places.append((bi, cx, cy, rot_))
    return shapes, boxes, places

def ell_d(c, rx, ry, th):
    a = math.radians(th)
    p0 = (c[0] + rx * math.cos(a), c[1] + rx * math.sin(a)); p1 = (2 * c[0] - p0[0], 2 * c[1] - p0[1])
    return (f'M{fmt(p0[0])} {fmt(p0[1])}A{fmt(rx)} {fmt(ry)} {fmt(th)} 1 0 {fmt(p1[0])} {fmt(p1[1])}'
            f'A{fmt(rx)} {fmt(ry)} {fmt(th)} 1 0 {fmt(p0[0])} {fmt(p0[1])}Z')

def worker(tx, ty, ang, sc, pose):
    """Compact geometry for one small worker: legs and antennae as polylines, body parts as
    round-capped capsules (an ink pass under a light pass gives the outline).
    Returns path data, the placement footprint and the drawn body outline."""
    lo = pose['legs']; ao = pose['ant']; bend = pose['bend']
    waist = mini.WAIST
    def B(p): return rot(p, bend, waist) if p[1] < waist[1] else p
    def W(p): return add(rot(mul(p, sc), ang), (tx, ty))
    legs = []
    for i, (c, k, t) in enumerate(mini.LEGS_R):
        pts = []
        for side in (-1, 1):
            off = lo[i if side > 0 else 3 + i] * side
            cw = (c[0] * side, c[1]); kw = rot((k[0] * side, k[1]), off, cw); tw = rot((t[0] * side, t[1]), off * 1.15, cw)
            f = B if i == 0 else (lambda q: q)
            seq = [f(tw), f(kw), f(cw)] if side < 0 else [f(cw), f(kw), f(tw)]
            pts += seq
        legs.append(d_poly([W(q) for q in pts]))
    ant = []
    for side, a_off in ((-1, ao[1]), (1, ao[0])):
        base = (mini.ANT[0][0] * side, mini.ANT[0][1])
        pts = [base, rot((mini.ANT[1][0] * side, mini.ANT[1][1]), a_off * side, base)]
        pts = [B(q) for q in pts]
        ant += (list(reversed(pts)) if side < 0 else pts)
    seg = lambda a, b: d_poly([W(a), W(b)])
    bands = [(y, mini.half_width(mini.ABDOMEN, y) - 0.9) for y in mini.BANDS]
    out = {
        'legs': ''.join(legs),
        'ant': d_poly([W(q) for q in ant]),
        'abd': seg(*mini.ABDOMEN[:2]),
        **{f'thorax{i}': seg(*map(B, c[:2])) for i, c in enumerate(mini.THORAX)},
        'head': seg(*map(B, mini.HEAD[:2])),
        'seg': ''.join(seg((-hw, y), (hw, y)) for y, hw in bands),
    }
    def cap_poly(c, bent):
        f = (lambda p: W(B(p))) if bent else W
        return SP(mini.capsule_pts((f(c[0]), f(c[1]), c[2] * sc), 6))
    body = unary_union([cap_poly(mini.ABDOMEN, False), cap_poly(mini.HEAD, True)] + [cap_poly(c, True) for c in mini.THORAX])
    # Placement footprint: the earlier worker's abdomen and head ellipses, unchanged on purpose. The placement
    # search below draws its random numbers according to this test, so keeping it keeps every termite where
    # it was (the lens readout's activity areas are matched to the drawing).
    B0 = lambda p: rot(p, bend, (0.0, -0.6)) if p[1] < -0.6 else p
    ac = W((0.0, 4.5)); hc = W(B0((0.0, -8.2)))
    foot = SP(ellipse(ac, 3.9 * sc, 6.1 * sc, ang, 16)).union(SP(ellipse(hc, 3.3 * sc, 3.0 * sc, ang + bend, 12)))
    return out, foot, body

OUTSIDE = []          # placement footprint not inside its chamber
OUTSIDE_DRAWN = []    # drawn body not inside its chamber
SIZES = []

def build(seed=7, scale=0.85, keep_every=None):
    shapes, boxes, places = chambers_and_placements()
    rr = random.Random(seed)
    polys = [SP(crs(sh, 8, closed=True)).buffer(0) for sh in shapes]
    out = {}
    n = 0
    for idx, (bi, cx, cy, rot_) in enumerate(places):
        if keep_every and idx % keep_every == keep_every - 1:
            continue
        ch = polys[bi]
        A = 15.0
        ph = rr.uniform(-1, 1)
        tuck = [-16, 12, 18]
        legs = [tuck[0] + ph * A, tuck[1] - ph * A, tuck[2] + ph * A, tuck[0] - ph * A, tuck[1] + ph * A, tuck[2] - ph * A]
        legs = [l + rr.uniform(-5, 5) for l in legs]
        pose = {'legs': legs, 'ant': [rr.uniform(-14, 10), rr.uniform(-14, 10)], 'bend': rr.uniform(-9, 9)}
        best = None
        def centre_x(y):
            seg = ch.intersection(LineString([(ch.bounds[0] - 5, y), (ch.bounds[2] + 5, y)]))
            segs = [g_ for g_ in getattr(seg, 'geoms', [seg]) if g_.geom_type == 'LineString' and not g_.is_empty]
            if not segs: return None
            g_ = max(segs, key=lambda q: q.length)
            return (g_.coords[0][0] + g_.coords[-1][0]) / 2
        base = 0.0 if abs(((rot_ + 180) % 360) - 180) < 90 else 180.0
        for sc_try in (scale, scale * 0.9, scale * 0.8):
            for attempt in range(12):
                dy = rr.uniform(-3.5, 3.5) if attempt < 10 else 0.0
                yy = cy + dy
                xa, xb, xm = centre_x(yy - 3), centre_x(yy + 3), centre_x(yy)
                if None in (xa, xb, xm):
                    xa = xb = xm = cx
                lean = math.degrees(math.atan2(xa - xb, 6.0))
                da = rr.uniform(-4, 4) if attempt < 10 else 0.0
                g, foot, body = worker(xm, yy, base + lean + da, sc_try, pose)
                if ch.buffer(-0.3).contains(foot):
                    best = (g, sc_try, body); break
                if attempt == 10 and sc_try == scale:
                    fallback = (g, sc_try, body)
            if best: break
        if best is None:
            best = fallback
            OUTSIDE.append((round(cx, 1), round(cy, 1)))
        g, sc_used, body = best
        if not ch.buffer(-0.3).contains(body):
            OUTSIDE_DRAWN.append((round(cx, 1), round(cy, 1)))
        SIZES.append(sc_used)
        grp = 'n' if sc_used == scale else ('m' if sc_used > scale * 0.85 else 's')
        for k, d in g.items():      # body capsules are grouped by size (their stroke width scales)
            out.setdefault(k, {'n': '', 'm': '', 's': ''})['n' if k in ('legs', 'ant', 'seg') else grp] += d
        n += 1
    return out, len(places), n, shapes

def svg_fragment(o, scale=0.85):
    parts = [f'<path stroke="#17140f" stroke-width="1.1" d="{o["legs"]["n"]}"/>',
             f'<path stroke="#17140f" stroke-width="{fmt(1.25)}" stroke-dasharray="0 {fmt(1.7)}" d="{o["ant"]["n"]}"/>']
    # body capsules: one ink pass and one light pass per size group (n = normal, m = 90 %, s = 80 %)
    groups = [('n', scale), ('m', scale * 0.9), ('s', scale * 0.8)]
    def passes(caps, ow, light):    # caps: [(key, radius)]; all ink passes first, so their outlines merge
        out = []
        for key, rad in caps:
            for g, sc in groups:
                if o[key][g]:
                    out.append((f'<path stroke="#17140f" stroke-width="{fmt(2 * rad * sc + ow)}" d="{o[key][g]}"/>',
                                f'<path stroke="{light}" stroke-width="{fmt(2 * rad * sc - ow)}" d="{o[key][g]}"/>'))
        return [a for a, _ in out] + [b for _, b in out]
    parts += passes([('abd', mini.ABDOMEN[2])], 1.0, '#fff')
    parts.append(f'<path stroke="#6e685f" stroke-width=".5" d="{o["seg"]["n"]}"/>')
    parts += passes([(f'thorax{i}', c[2]) for i, c in enumerate(mini.THORAX)], 0.9, '#fff')
    parts += passes([('head', mini.HEAD[2])], 0.9, '#eee9e0')
    return ''.join(parts)

if __name__ == '__main__':
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
    keep_every = int(sys.argv[4]) if len(sys.argv) > 4 else None
    s = src.read_text()
    i = s.index('<symbol id="hero-t"')
    head_part = s[:i]
    assert s.endswith('</svg>')
    o, n_places, n_used, shapes = build(scale=scale, keep_every=keep_every)
    new = head_part + svg_fragment(o, scale) + '</svg>'
    dst.with_suffix('.raw.svg').write_text(new)
    subprocess.run(['npx', 'svgo', '--config', 'svgo.config.mjs', str(dst.with_suffix('.raw.svg').resolve()), '-o', str(dst.resolve())],
                   cwd=pathlib.Path(__file__).resolve().parent, check=True, capture_output=True)
    out = dst.read_text()
    root_old = s[:s.index('>') + 1]; root_new = out[:out.index('>') + 1]
    out = root_old + out[len(root_new):]          # keep the original root <svg> attributes exactly
    dst.write_text(out)
    from collections import Counter
    print('bodies not fully inside their chamber:', len(OUTSIDE), OUTSIDE[:8], '| drawn:', len(OUTSIDE_DRAWN), OUTSIDE_DRAWN[:8],
          '| sizes:', Counter(round(x, 3) for x in SIZES))
    print('placements', n_places, 'drawn', n_used, '| size', len(s), '->', len(out),
          '| head part identical:', out[:len(head_part)] == head_part, '| ids:', re.findall(r'\sid="', out), '| uses:', out.count('<use'))
