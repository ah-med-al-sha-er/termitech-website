"""Drill-and-inject treatment of an existing building as an isometric cutaway (termite control page).

The same block of ground as iso_pre.py, now under a finished building: the corner of a room with its
floor slab and two walls. Holes are drilled through the slab along the foot of each wall; the front faces
cut through one hole on each side, showing the injector in it and the termiticide spread through the
soil beneath the floor and against the foundation. Workers in the soil under the building are stopped at
the treated soil. A radar unit against one wall checks for activity inside it, next to a mud tube; a bait
station in the ground outside is cut in half to show the bait inside.

Shares projection, materials, workers and markers with iso_pre.py. Writes out/post-construction-3d.svg.
"""
import math, os
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from lib import fmt, d_poly, d_smooth, hatch, taper
import iso_pre as I
from iso_pre import (P, top, left, right, put, paint, area_d, lines_d, lines, polys, marker, stopped, tunnel,
                     INK, DET, PALE, A, B, D, X0, Y0, T, SLAB, FILL, FOOT, BIG, TOPSOIL, W, H)

WH = 50                            # walls rise to here above ground
FLOOR = SLAB[1]                    # top of the floor slab
HOLE = 9                           # drilled holes sit this far from the wall's inner face
GAP = 24                           # ... at this spacing
XB, RB, ZB = 56, 11, -32           # bait station: centre (X, on the left face), radius, bottom

def section():
    """Regions of the section through a wall and the floor, in (u, z); u runs from the wall's outer face."""
    u0, u1, z0, z1 = FOOT
    conc = unary_union([box(u0, z0, u1, z1), box(0, z1, T, WH)])
    hole = box(T + HOLE - 2.5, SLAB[0], T + HOLE + 2.5, FLOOR)
    slab = box(T, SLAB[0], BIG, FLOOR).difference(hole)
    plume = (LineString([(T + HOLE, SLAB[0]), (T + HOLE + 6, -24), (T + HOLE + 2, -46)])
             .buffer(22, quad_segs=12).union(Point(T + HOLE + 22, -13).buffer(17, quad_segs=12))
             .difference(conc).difference(box(T, SLAB[0], BIG, 40)))
    fill = box(T, FILL[0], BIG, SLAB[0]).difference(conc).difference(plume)
    return {'conc': conc, 'slab': slab, 'hole': hole, 'plume': plume, 'fill': fill}

def front_face(length, base, station=False):
    """A front face: its outline and regions in face coordinates (a along the face, z)."""
    outline = unary_union([box(0, -D, length, 0), box(base, 0, length, FLOOR), box(base, 0, base + T, WH)])
    parts = {k: affinity.translate(g, base, 0).intersection(outline) for k, g in section().items()}
    if station:
        parts['station'] = box(XB - RB, ZB, XB + RB, 0)
    soil = outline.difference(unary_union(list(parts.values())))
    wave = [(a, TOPSOIL + 2.2 * math.sin(a / 21 + base) + 1.2 * math.sin(a / 9)) for a in range(-2, length + 4, 4)]
    upper = Polygon([(-2, 30)] + wave + [(length + 4, 30)]).intersection(box(-1, -BIG, base, BIG))
    parts['topsoil'] = soil.intersection(upper)
    parts['subsoil'] = soil.difference(upper)
    return outline, parts, LineString(wave).intersection(upper.buffer(.01))

def disc(cx, cy, r, z, n=28):
    """A circle lying flat at height z, as page points."""
    return [P(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]

def build():
    I.OUT.clear()
    L, R = left(B), right(A)
    faces = [(L, *front_face(A, X0, station=True)), (R, *front_face(B, Y0))]
    # workers: face, start and a target (face coordinates), pose, gallery bend, what stops them
    workers = [
        (L, (X0 + 124, -34), (X0 + T + HOLE + 20, -24), {'legs': [6, -4, 5, -6, 3, -3], 'ant': [10, -12]}, 1, 'plume'),
        (L, (X0 + 84, -124), (X0 + 58, -64), {'legs': [4, -3, 5, -5, 3, -4], 'ant': [12, -10]}, -1, 'plume'),
        (L, (XB - 44, -58), (XB - RB, -24), {'legs': [-3, 4, -5, 5, -3, 4], 'ant': [14, -9]}, -1, 'station'),
        (R, (Y0 + 86, -122), (Y0 + 58, -64), {'legs': [3, -5, 4, -4, 5, -3], 'ant': [9, -13]}, 1, 'plume'),
        (R, (Y0 + 124, -36), (Y0 + T + HOLE + 20, -24), {'legs': [5, -3, 6, -4, 2, -5], 'ant': [11, -11], 'bend': 5}, -1, 'plume'),
    ]
    stop = {(f[1], k): parts[k] for f, _, parts, _ in faces for k in ('plume', 'station') if k in parts}
    drawn = [(face, bend, *stopped(face, *at, tg, pose, stop[(face[1], what)]))
             for face, at, tg, pose, bend, what in workers]
    avoid = {side: unary_union([fp for f, _, _, fp, _, _ in drawn if f[1] == side]) for side in ('left', 'right')}

    # 1. ground round the building, with the bait station's lid half in view at the front edge
    g0 = top(0)
    lid = Point(XB, B).buffer(RB, quad_segs=12).intersection(box(0, 0, A, B))
    paint(g0, box(0, 0, A, B).difference(box(X0, Y0, A, B)).difference(lid), 'ground', seed=5)
    paint(g0, lid, 'conc')
    put(f'<path d="{d_poly([P(XB - 6, B - 4, 0), P(XB + 6, B - 4, 0)])}" stroke="{INK}" stroke-width="1.4"/>')
    # 2. walls: inner faces, then tops
    paint(right(X0 + T), box(Y0 + T, FLOOR, B, WH), 'conc')
    paint(left(Y0 + T), box(X0 + T, FLOOR, A, WH), 'conc')
    paint(top(WH), unary_union([box(X0, Y0, X0 + T, B), box(X0, Y0, A, Y0 + T)]), 'conc')
    # 3. floor slab, with the drilled holes along the foot of each wall
    paint(top(FLOOR), box(X0 + T, Y0 + T, A, B), 'conc')
    holes = ([(X0 + T + HOLE, y) for y in range(Y0 + T + 16, B - 4, GAP)] +
             [(x, Y0 + T + HOLE) for x in range(X0 + T + 16 + GAP, A - 4, GAP)])
    put(f'<path d="{"".join(d_poly(disc(x, y, 2.6, FLOOR), True) for x, y in holes)}" fill="{DET}" stroke="{INK}" stroke-width=".9"/>')
    # 4. on the far wall: a mud tube rising from the floor, and the radar unit checking the wall
    wall = left(Y0 + T)
    mx = X0 + T + 44
    tube = [(mx + 2.2 * math.sin(z / 5.5) + .06 * (z - FLOOR), z) for z in range(FLOOR, 50, 2)]
    put(f'<path d="{d_smooth([wall[0](*q) for q in tube])}" stroke="{PALE}" stroke-width="5.5"/>')
    put(f'<path d="{d_smooth([wall[0](*q) for q in tube])}" stroke="{DET}" stroke-width="1" stroke-dasharray="1.5 2.5"/>')
    rx, rz, rw, rh, rd = mx + 30, 24, 24, 15, 7
    for r in (13, 19, 25):
        arc = [(rx + rw / 2 + r * math.cos(t), rz + rh / 2 + r * math.sin(t)) for t in [math.radians(a) for a in range(120, 241, 6)]]
        put(f'<path d="{d_poly([wall[0](*q) for q in arc])}" stroke="{DET}" stroke-width=".9"/>')
    paint(left(Y0 + T + rd), box(rx, rz, rx + rw, rz + rh), 'conc')
    paint(top(rz + rh), box(rx, Y0 + T, rx + rw, Y0 + T + rd), 'conc')
    paint(right(rx + rw), box(Y0 + T, rz, Y0 + T + rd, rz + rh), 'conc')
    scr = left(Y0 + T + rd)[0]
    put(f'<path d="{d_poly([scr(rx + 4, rz + 4), scr(rx + 13, rz + 4), scr(rx + 13, rz + rh - 4), scr(rx + 4, rz + rh - 4)], True)}" stroke="{INK}" stroke-width=".9"/>')
    # 5. the two front faces
    for face, outline, parts, wave in faces:
        av = avoid[face[1]]
        for k in ('topsoil', 'subsoil', 'fill'):
            paint(face, parts[k], k, seed={'topsoil': 3, 'subsoil': 4, 'fill': 6}[k], avoid=av)
        put(f'<path d="{lines_d(face[0], lines(wave))}" stroke="{DET}" stroke-width=".8"/>')
        soil = unary_union([parts['topsoil'], parts['subsoil'], parts['fill']])
        for f, bend, _, _, _, M in drawn:
            if f is face:
                tunnel(face, M, bend, soil)
        paint(face, parts['plume'], 'zone')
        paint(face, parts['slab'], 'conc')
        paint(face, parts['conc'], 'conc')
        put(f'<path d="{area_d(face[0], parts["hole"])}" fill="{DET}"/>')
        if 'station' in parts:
            st = parts['station']
            paint(face, st, 'conc')
            bait = box(XB - RB + 4, ZB + 4, XB + RB - 4, -7)
            put(f'<path d="{lines_d(face[0], hatch(bait, 45, 2.6, inset=0))}" stroke="{DET}" stroke-width=".7"/>')
            put(f'<path d="{area_d(face[0], bait)}" stroke="{INK}" stroke-width="1"/>')
        put(f'<path d="{area_d(face[0], outline)}" stroke="{INK}" stroke-width="1.8"/>')
    # 6. silhouette
    sil = [P(0, B, 0), P(0, 0, 0), P(A, 0, 0), P(A, 0, -D), P(A, B, -D), P(0, B, -D), P(0, B, 0)]
    put(f'<path d="{d_poly(sil)}" stroke="{INK}" stroke-width="2.6"/>')
    # 7. the injector in the front hole on the left: rod through the slab, handle and hose above
    hx = X0 + T + HOLE
    top_ = FLOOR + 34
    put(f'<path d="{d_poly([P(hx, B, top_), P(hx, B, -14)])}" stroke="{INK}" stroke-width="2.6"/>')
    put(f'<path d="{d_poly([P(hx - 11, B, top_), P(hx + 11, B, top_)])}" stroke="{INK}" stroke-width="3.4"/>')
    # the sprayer tank on the floor behind it, joined to the injector by its hose
    cx, cy, r, h = X0 + T + 46, B - 74, 10, 30
    body = MultiPoint(disc(cx, cy, r, FLOOR) + disc(cx, cy, r, FLOOR + h)).convex_hull
    put(f'<path d="{d_poly(list(body.exterior.coords)[:-1], True)}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    shade = [[P(cx + r * math.cos(t), cy + r * math.sin(t), FLOOR + 1), P(cx + r * math.cos(t), cy + r * math.sin(t), FLOOR + h - 1)]
             for t in [math.radians(a) for a in range(-40, 50, 14)]]
    put(f'<path d="{"".join(d_poly(l) for l in shade)}" stroke="{DET}" stroke-width=".55"/>')
    put(f'<path d="{d_poly(disc(cx, cy, r, FLOOR + h), True)}" fill="#fff" stroke="{INK}" stroke-width="1.4"/>')
    put(f'<path d="{d_poly([P(cx, cy, FLOOR + h), P(cx, cy, FLOOR + h + 12)])}" stroke="{INK}" stroke-width="2"/>')
    put(f'<path d="{d_poly([P(cx - 6, cy, FLOOR + h + 12), P(cx + 6, cy, FLOOR + h + 12)])}" stroke="{INK}" stroke-width="2.4"/>')
    hose = [P(cx + 6, cy + 6, FLOOR + 6), P(cx + 4, cy + 22, FLOOR + 1.5), P(hx + 22, B - 18, FLOOR + 1.5),
            P(hx + 8, B - 4, FLOOR + 12), P(hx + 2, B, top_ - 5)]
    put(f'<path d="{d_smooth(hose)}" stroke="{INK}" stroke-width="1.8"/>')
    # 8. termites, then markers
    for _, _, svg, _, _, _ in drawn:
        put(svg)
    t1 = P(A - 40 - (A - 40 - (X0 + T + 16 + GAP)) % GAP, Y0 + T + HOLE, FLOOR); m1 = (t1[0] + 46, t1[1] - 48)
    t2 = P(X0 + T + HOLE + 8, B, -32); m2 = (t2[0] - 84, t2[1] + 40)
    t3 = P(rx + rw / 2, Y0 + T + rd, rz + rh); m3 = (t3[0] + 34, t3[1] - 52)
    t4 = P(XB, B - 4, 0); m4 = (t4[0] - 40, t4[1] - 44)
    for n, (m, t) in enumerate([(m1, t1), (m2, t2), (m3, t3), (m4, t4)], 1):
        put(marker(n, *m, *t))
    return ('<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round" '
            f'class="diagram" viewBox="0 0 {W} {H}">' + ''.join(I.OUT) + '</svg>')

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    open('out/post-construction-3d.svg', 'w').write(build())
