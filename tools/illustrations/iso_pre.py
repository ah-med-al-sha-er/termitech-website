"""Pre-construction soil treatment as an isometric cutaway (Business page).

A block of ground cut through the corner of a building under construction. Its two front faces are
sections through the strip foundations; the front corner of the floor slab is cut back to show the treated
layer beneath it. Small workers (mini.py), drawn in the plane of the face they are cut through, are
stopped in the untreated soil just short of the barrier.

Light from the top left: top faces carry no shading, faces turned to the left a light vertical hatch, faces
turned to the right a dense one. Treated soil is red tint plus red hatch, as in the 2-D diagrams.
Plain geometry only (no ids, clip paths, masks or gradients). Run from out/, like diagrams.py:
writes out/pre-construction-3d.svg.
"""
import math, os
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from lib import fmt, d_poly, d_smooth, hatch, stipple, taper, clean, rot
import mini

INK, DET, RED, TINT = '#17140F', '#6E685F', '#CE1619', '#F7D9D8'
SOIL, PALE = '#EFEAE1', '#D3CBBD'          # soil fill; its shading hatch
W, H = 800, 540

# ── projection: X runs down to the right, Y down to the left, Z up
C, S = math.cos(math.radians(30)), 0.5
OX, OY = 374, 24                           # the block's back top corner on the page
def P(x, y, z): return (OX + (x - y) * C, OY + (x + y) * S - z)

# a face is a plane with 2-D coordinates (a map to the page) and the way it is lit
def top(z):   return lambda a, b: P(a, b, z), 'top'      # (x, y) at height z
def left(y):  return lambda a, b: P(a, y, b), 'left'     # (x, z) on the plane Y = y, turned to the left
def right(x): return lambda a, b: P(x, a, b), 'right'    # (y, z) on the plane X = x, turned to the right
SHADE = {'top': 0, 'left': 6.5, 'right': 3.2}            # shading hatch spacing (0 = none)
ZONE = {'top': 9.5, 'left': 6.0, 'right': 4.5}           # red hatch spacing
ZONE_W = {'top': .7, 'left': .8, 'right': .8}

# ── the block and the building (world units; ground at Z = 0)
A, B, D = 372, 312, 150            # block: X 0..A, Y 0..B, Z -D..0
X0, Y0 = 151, 131                  # outer faces of the two stem walls: the building's corner
XS, YS = 290, 240                  # slab cut back from here to the front corner ...
XF, YF = 332, 276                  # ... and the treated layer from here, showing the fill
CW, CH = 28, 64                    # corner column stub: width, top
# strip foundation in section; u is measured from the wall's outer face into the building
T = 20                             # stem wall thickness
SLAB, Z3, FILL = (-5, 9), (-20, -5), (-56, -20)
FOOT = (-27, 47, -80, -57)         # footing: u0, u1, z0, z1
EXC = (-43, 63, -80)               # excavation: outer side, inner side, floor
K1 = 10                            # treated depth of the excavation's floor and sides
TOPSOIL = -26
BIG = 999

def section():
    """Regions of the foundation section in (u, z)."""
    u0, u1, z0, z1 = FOOT
    conc = unary_union([box(u0, z0, u1, z1), box(0, z1, T, SLAB[1])])
    inside = box(T, Z3[0], BIG, 20)                              # under-slab layer and slab
    exc = box(EXC[0], EXC[2], EXC[1], 0)
    return {'conc': conc, 'slab': box(T, SLAB[0], BIG, SLAB[1]), 'z3': box(T, Z3[0], BIG, Z3[1]),
            'z2': exc.difference(conc).difference(inside),
            'z1': box(EXC[0] - K1, EXC[2] - K1, EXC[1] + K1, 0).difference(exc).difference(inside),
            'fill': box(EXC[1] + K1, FILL[0], BIG, FILL[1])}

def front_face(length, base, cut1, cut2):
    """A front face of the block: its outline and regions, in face coordinates (a along the face, z)."""
    outline = (box(0, -D, length, SLAB[1]).difference(box(0, 0, base, 20))
               .difference(box(cut1, SLAB[0], BIG, 20)).difference(box(cut2, Z3[0], BIG, 20)))
    parts = {k: affinity.translate(g, base, 0).intersection(outline) for k, g in section().items()}
    soil = outline.difference(unary_union(list(parts.values())))
    wave = [(a, TOPSOIL + 2.2 * math.sin(a / 21 + base) + 1.2 * math.sin(a / 9)) for a in range(-2, length + 4, 4)]
    upper = Polygon([(-2, 30)] + wave + [(length + 4, 30)]).intersection(box(-1, -BIG, base + EXC[0] - K1, BIG))
    parts['topsoil'] = soil.intersection(upper)
    parts['subsoil'] = soil.difference(upper)
    return outline, parts, LineString(wave).intersection(upper.buffer(.01))

# ── output helpers
OUT = []
def put(s): OUT.append(s)
def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
def lines(g):
    if g.is_empty: return []
    return [list(g.coords)] if g.geom_type == 'LineString' else [list(l.coords) for l in getattr(g, 'geoms', []) if l.geom_type == 'LineString']
def area_d(T_, g):
    return ''.join(d_poly([T_(*q) for q in r.coords[:-1]], True) for p in polys(g) for r in (p.exterior, *p.interiors))
def lines_d(T_, segs): return ''.join(d_poly([T_(*q) for q in s]) for s in segs)
def dots_d(T_, pts): return ''.join(f'M{fmt(x)} {fmt(y)}h.1' for x, y in (T_(*p) for p in pts))

def face_matrix(face):
    """The face's map to the page as a shapely affine matrix."""
    o = face[0](0, 0); e1 = face[0](1, 0); e2 = face[0](0, 1)
    return [e1[0] - o[0], e2[0] - o[0], e1[1] - o[1], e2[1] - o[1], o[0], o[1]]

def to_face(face, g):
    """Page geometry back into a face's coordinates."""
    a, b, d, e, xo, yo = face_matrix(face)
    det = a * e - b * d
    ia, ib, id_, ie = e / det, -b / det, -d / det, a / det
    return affinity.affine_transform(g, [ia, ib, id_, ie, -(ia * xo + ib * yo), -(id_ * xo + ie * yo)])

def paint(face, g, kind, seed=1, avoid=None):
    """Fill one region of a face by material and light. `avoid`: keep soil texture clear of this."""
    T_, side = face
    if g.is_empty: return
    a = area_d(T_, g)
    if kind == 'zone':
        put(f'<path d="{a}" fill="{TINT}"/>')
        put(f'<path d="{lines_d(T_, hatch(g, 135, ZONE[side], inset=0))}" stroke="{RED}" stroke-width="{ZONE_W[side]}"/>')
        put(f'<path d="{a}" stroke="{RED}" stroke-width="1.1"/>')
        return
    if kind == 'conc':
        put(f'<path d="{a}" fill="#fff"/>')
        if SHADE[side]:
            put(f'<path d="{lines_d(T_, hatch(g, 90, SHADE[side] * .9, inset=0))}" stroke="{DET}" stroke-width=".55"/>')
        put(f'<path d="{a}" stroke="{INK}" stroke-width="1.8"/>')
        return
    put(f'<path d="{a}" fill="{SOIL}"/>')
    tex = g.difference(avoid) if avoid is not None else g
    if SHADE[side]:
        put(f'<path d="{lines_d(T_, hatch(tex, 90, SHADE[side], inset=0))}" stroke="{PALE}" stroke-width=".6"/>')
    sp, dot = {'topsoil': (5.2, 2), 'subsoil': (8.5, 2.4), 'fill': (4.6, 1.7), 'ground': (11, 2)}[kind]
    pts = stipple(tex, spacing=sp, seed=seed, tries=int(tex.area / sp ** 2 * 3) + 50)
    put(f'<path d="{dots_d(T_, pts)}" stroke="{DET}" stroke-width="{dot}" stroke-opacity=".6"/>')

# ── termites: the diagrams' small worker, lying in the plane of the face it is cut through
K = 0.85                                   # worker scale: its body is about a quarter of the excavation's depth
WIDE = 7.4                                 # the worker's abdomen width, in its own units
def worker(face, a0, z0, heading, pose):
    """Worker in a face's plane with its waist at (a0, z0); heading 0 = up (+z), 90 = along +a.
    Returns the drawing (page), its footprint and antenna tips (face coordinates), and its map into the face."""
    def M(p):
        r = rot(p, heading)
        return (a0 + K * r[0], z0 - K * r[1])
    tr = lambda pts: [M(p) for p in pts]
    pg = lambda pts: [face[0](*q) for q in pts]
    w = lambda x, lo: fmt(max(x * K, lo))  # line weights keep a floor, so the small worker still reads
    g = mini.geom(pose)
    legs = []
    for pl in g['legs']:
        legs += clean(taper(pl, [(0, 1.5), (0.38, 1.18), (0.46, 0.98), (1, 0.56)], smooth=False, step=0.35), 0.03)
    legs = [tr(p) for p in legs]
    svg = ('<g class="t">'
           f'<path fill="{INK}" d="{"".join(d_poly(pg(p), True) for p in legs)}"/>'
           f'<path stroke="{INK}" stroke-width="{w(1.3, 1.1)}" stroke-dasharray="0 {w(1.7, 1.5)}" d="{"".join(d_poly(pg(tr(x))) for x in g["ant"])}"/>'
           f'<path fill="#fff" stroke="{INK}" stroke-width="{w(.95, .9)}" d="{d_smooth(pg(tr(g["abd"])), True)}"/>'
           f'<path stroke="{DET}" stroke-width="{w(.45, .45)}" d="{"".join(d_smooth(pg(tr(s))) for s in g["seg"])}"/>'
           f'<path fill="#fff" stroke="{INK}" stroke-width="{w(.85, .85)}" d="{d_smooth(pg(tr(g["thorax"])), True)}"/>'
           f'<path fill="#EEE9E0" stroke="{INK}" stroke-width="{w(.85, .85)}" d="{d_smooth(pg(tr(g["head"])), True)}"/>'
           '</g>')
    foot = unary_union([Polygon(p) for p in legs] + [LineString(tr(x)).buffer(K) for x in g['ant']] +
                       [Polygon(tr(g[b])) for b in ('abd', 'thorax', 'head')])
    return svg, foot.buffer(1.5), [Point(tr(x)[-1]) for x in g['ant']], M

def stopped(face, a, z, target, pose, barrier, gap=1.2):
    """Walk a worker from (a, z) towards `target` until its antennae are `gap` short of the barrier."""
    heading = math.degrees(math.atan2(target[0] - a, target[1] - z))
    d = (math.sin(math.radians(heading)), math.cos(math.radians(heading)))
    tips = worker(face, a, z, heading, pose)[2]
    t = 0.0
    while t < 400 and min(barrier.distance(Point(p.x + d[0] * t, p.y + d[1] * t)) for p in tips) > gap:
        t += 0.25
    return worker(face, a + d[0] * t, z + d[1] * t, heading, pose)

def tunnel(face, M, bend, soil):
    """The worker's gallery through untreated soil: a short, gently curving run behind it, to under its abdomen."""
    path = [M((bend * 3.4, 46)), M((-bend * 1.6, 31)), M((0, 18)), M((0, 7))]
    tube = Polygon(taper(path, WIDE * K * 1.1, smooth=True, step=1)).buffer(0).intersection(soil)
    put(f'<path d="{area_d(face[0], tube)}" fill="#fff" stroke="{DET}" stroke-width=".75"/>')

# ── markers: the 2-D diagrams' marker, scaled to this wider view box so it shows at the same size
MK = 800 / 520
def marker(n, x, y, tx, ty):
    return (f'<g class="mk"><path d="M{fmt(tx)} {fmt(ty)}L{fmt(x)} {fmt(y)}" stroke="{RED}" stroke-width="{fmt(MK)}"/>'
            f'<circle cx="{fmt(tx)}" cy="{fmt(ty)}" r="{fmt(2 * MK)}" fill="{RED}"/>'
            f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(9 * MK)}" fill="{RED}"/>'
            f'<text x="{fmt(x)}" y="{fmt(y + 3.6 * MK)}" fill="#fff" font-size="{fmt(11 * MK)}" font-weight="500" '
            f'font-family="Plex Mono, ui-monospace, monospace" text-anchor="middle">{n}</text></g>')

def build():
    OUT.clear()
    L, R = left(B), right(A)
    faces = [(L, *front_face(A, X0, XS, XF)), (R, *front_face(B, Y0, YS, YF))]
    # termites in the untreated soil, each stopped just short of the barrier at the end of its gallery:
    # face, start and a target on the barrier (face coordinates), pose, which way its gallery bends
    workers = [
        (L, (64, -52), (98, -54), {'legs': [6, -4, 5, -6, 3, -3], 'ant': [10, -12]}, 1),
        (L, (150, -120), (150, -90), {'legs': [-3, 4, -5, 5, -3, 4], 'ant': [14, -9]}, -1),
        (L, (272, -46), (274, -20), {'legs': [5, -3, 6, -4, 2, -5], 'ant': [11, -11], 'bend': 5}, 1),
        (R, (40, -46), (78, -48), {'legs': [4, -3, 5, -5, 3, -4], 'ant': [12, -10]}, -1),
        (R, (154, -120), (152, -90), {'legs': [3, -5, 4, -4, 5, -3], 'ant': [9, -13]}, 1),
    ]
    barrier = {f[1]: unary_union([parts[k] for k in ('z1', 'z2', 'z3')]) for f, _, parts, _ in faces}
    drawn = [(face, bend, *stopped(face, *at, tg, pose, barrier[face[1]])) for face, at, tg, pose, bend in workers]
    avoid = {side: unary_union([fp for f, _, _, fp, _, _ in drawn if f[1] == side]) for side in ('left', 'right')}

    # 1. top surfaces at ground level: soil, then the treated bands round the building
    g0 = top(0)
    q = lambda d: box(X0 + d, Y0 + d, A, B)
    paint(g0, box(0, 0, A, B).difference(q(EXC[0] - K1)), 'ground', seed=5)
    paint(g0, q(EXC[0] - K1).difference(q(EXC[0])), 'zone')
    paint(g0, q(EXC[0]).difference(q(0)), 'zone')
    # 2. stem walls and slab, flush; the slab cut back at the front corner
    g9 = top(SLAB[1])
    cut1, cut2 = box(XS, YS, A, B), box(XF, YF, A, B)
    paint(g9, q(0).difference(cut1), 'conc')
    put(f'<path d="{lines_d(g9[0], [[(X0 + T, B), (X0 + T, Y0 + T), (A, Y0 + T)]])}" stroke="{DET}" stroke-width="1"/>')
    # 3. the cut back: slab ends, the treated layer and its ends, the fill
    paint(right(XS), box(YS, SLAB[0], B, SLAB[1]), 'conc')
    paint(left(YS), box(XS, SLAB[0], A, SLAB[1]), 'conc')
    paint(top(Z3[1]), cut1.difference(cut2), 'zone')
    paint(right(XF), box(YF, Z3[0], B, Z3[1]), 'zone')
    paint(left(YF), box(XF, Z3[0], A, Z3[1]), 'zone')
    paint(top(Z3[0]), cut2, 'fill', seed=8)
    # 4. corner column stub with starter bars
    paint(top(CH), box(X0, Y0, X0 + CW, Y0 + CW), 'conc')
    paint(right(X0 + CW), box(Y0, SLAB[1], Y0 + CW, CH), 'conc')
    paint(left(Y0 + CW), box(X0, SLAB[1], X0 + CW, CH), 'conc')
    bars = [[P(X0 + bx, Y0 + by, CH), P(X0 + bx, Y0 + by, CH + 22)] for bx in (6, CW - 6) for by in (6, CW - 6)]
    put(f'<path d="{"".join(d_poly(b) for b in bars)}" stroke="{INK}" stroke-width="1.8"/>')
    # 5. the two front faces: sections through the strip foundations
    for face, outline, parts, wave in faces:
        av = avoid[face[1]]
        for k in ('topsoil', 'subsoil', 'fill'):
            paint(face, parts[k], k, seed={'topsoil': 3, 'subsoil': 4, 'fill': 6}[k], avoid=av)
        fill = parts['fill']
        lifts = [LineString([(-1, z), (BIG, z)]).intersection(fill).difference(av) for z in (-32, -44)]
        put(f'<path d="{lines_d(face[0], [s for l in lifts for s in lines(l)])}" stroke="{DET}" stroke-width=".7" stroke-dasharray="6 5"/>')
        base_line = LineString([(-1, FILL[0]), (BIG, FILL[0])]).intersection(fill.buffer(.01)).difference(av)
        put(f'<path d="{lines_d(face[0], lines(wave) + lines(base_line))}" stroke="{DET}" stroke-width=".8"/>')
        soil = unary_union([parts['topsoil'], parts['subsoil'], fill])
        for f, bend, _, _, _, M in drawn:
            if f is face:
                tunnel(face, M, bend, soil)
        for k in ('z1', 'z2', 'z3'):
            paint(face, parts[k], 'zone')
        paint(face, parts['slab'], 'conc')
        paint(face, parts['conc'], 'conc')
        put(f'<path d="{area_d(face[0], outline)}" stroke="{INK}" stroke-width="1.8"/>')
    # 6. silhouette
    sil = [P(0, B, 0), P(0, 0, 0), P(A, 0, 0), P(A, 0, -D), P(A, B, -D), P(0, B, -D), P(0, B, 0)]
    put(f'<path d="{d_poly(sil)}" stroke="{INK}" stroke-width="2.6"/>')
    # 7. termites, then markers
    for _, _, svg, _, _, _ in drawn:
        put(svg)
    t1 = P(A, 112, -85); m1 = P(A, 96, -128)
    t2 = P(130, B - 40, 0); m2 = (t2[0] - 56, t2[1] - 40)
    t3 = P(331, 258, Z3[1]); m3 = (t3[0] + 52, t3[1] - 54)
    put(marker(1, *m1, *t1))
    put(marker(2, *m2, *t2))
    put(marker(3, *m3, *t3))
    return ('<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round" '
            f'class="diagram" viewBox="0 0 {W} {H}">' + ''.join(OUT) + '</svg>')

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    open('out/pre-construction-3d.svg', 'w').write(build())
