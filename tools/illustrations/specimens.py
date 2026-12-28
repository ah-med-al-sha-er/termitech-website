"""The eleven Termitech specimen plates, second edition."""
from lib import *

H_INK = 'sk'      # class used for engraved tone (ink hairlines)
H_W = 0.4

def tone(pl, g, rings=4, spacing=0.95, start=0.85, thr=None, cls=H_INK, w=H_W, step=0.6):
    if rings:
        pl.strokes(contour_hatch(g, rings, spacing, start, thr, step=step), cls, w)

def cast(pl, top, under, dx=1.4, dy=1.8, angle=-35, spacing=1.0, cls=H_INK, w=H_W):
    """Cast-shadow hatching where `top` overlaps `under` (shadow falls down-right)."""
    sh = translate_geom(top, dx, dy).intersection(under).difference(top.buffer(0.35))
    if not sh.is_empty:
        pl.strokes(hatch(sh, angle, spacing, inset=0.25, minlen=0.6), cls, w)

def dark_tone(pl, region, shade_x=None, edge=0.3, spacing=0.95, w=0.44, angle=58):
    """Engraved dark area instead of solid ink: tint zones with a hairline edge (edge=None: no tint) and
    dense hatching, cross-hatched on the shadow side (x > shade_x) unless shade_x is None."""
    zones = [z for z in getattr(region, 'geoms', [region]) if z.geom_type == 'Polygon' and z.area > 0.8]
    if edge is not None:
        pl.add('st', [Sub(r, True, 'poly') for z in zones for r in clean(list(z.exterior.coords)[:-1], 0.1)], edge)
    pl.strokes([l for z in zones for l in hatch(z, angle, spacing, inset=0.15, minlen=0.6)], 'sk', w)
    if shade_x is not None:
        shade = Polygon([(shade_x, -50), (300, -50), (300, 300), (shade_x, 300)])
        pl.strokes([l for z in zones for l in hatch(z.intersection(shade), angle - 90, spacing * 1.25, inset=0.15, minlen=0.6)], 'sk', round(w * 0.85, 2))

def inside_outline(ctrl, wmin, wmax):
    """The part of a body() clear of its outline and shadow-side weight, for laying tone inside it."""
    dense = bez_sample(ctrl, True, 12)
    cres = unary_union([Polygon(r).buffer(0) for r in shadow_crescents(dense, wmin, wmax)])
    return Polygon(dense).buffer(-(wmin / 2 + 0.18)).difference(cres.buffer(0.15))

CUTS = []   # joint knock-out lines collected by insect_leg(); flushed by legs_out()

def insect_leg(coxa, knee, ankle, tip, fw=3.4, tw=2.0, tsw=1.25, ntars=4, sag=0.0, tsag=0.0,
               gap=0.0, claw=1.3, femur_bulge=1.0, spines=0, spine_len=1.8, seed=0):
    """Femur + tibia + segmented tarsus + claws as filled polygons.
    Joint knock-outs (background-coloured hairlines) are appended to CUTS."""
    polys = []
    d = unit(sub(knee, coxa)); n = perp(d)
    fm = add(lerp2(coxa, knee, 0.5), mul(n, sag))
    polys.append(taper([coxa, fm, knee], [(0, fw * 0.7), (0.45, fw * femur_bulge), (1, fw * 0.58)], step=0.7))
    d2 = unit(sub(ankle, knee)); n2 = perp(d2)
    tm = add(lerp2(knee, ankle, 0.5), mul(n2, tsag))
    polys.append(taper([knee, tm, ankle], [(0, tw * 0.78), (0.6, tw * 0.74), (1, tw * 0.66)], step=0.7))
    CUTS.append([add(knee, mul(n2, tw * 0.62)), add(knee, mul(n2, -tw * 0.62))])
    # tibial spines along the outer edge
    r = random.Random(seed)
    for k in range(spines):
        t = (k + 1) / (spines + 1)
        p = lerp2(knee, ankle, t)
        side = 1 if k % 2 == 0 else -1
        base = add(p, mul(n2, side * tw * 0.3))
        tipp = add(base, add(mul(d2, spine_len * 0.85), mul(n2, side * spine_len * 0.55 * r.uniform(0.8, 1.1))))
        polys.append(taper([base, tipp], (0.62, 0.08), smooth=False, step=0.4))
    # tarsus: gently curved chain of segments
    d3 = unit(sub(tip, ankle)); n3 = perp(d3)
    ctrl = [ankle, add(lerp2(ankle, tip, 0.5), mul(n3, dist(ankle, tip) * 0.06)), tip]
    line = crs(ctrl, 10)
    lens = [1.0] + [0.6] * (ntars - 2) + [0.95] if ntars > 2 else [1.0] * ntars
    tot = sum(lens); acc = 0.0
    a0, _ = point_at(line, 0.0)
    for i, L in enumerate(lens):
        t0 = acc / tot; t1 = (acc + L) / tot
        acc += L
        a, ta = point_at(line, t0); b, tb = point_at(line, t1)
        w0 = lerp(tsw, tsw * 0.72, i / max(ntars - 1, 1))
        polys.append(taper([a, b], [(0, w0 * 0.95), (0.6, w0), (1, w0 * 0.8)], smooth=False, step=0.45))
        cut_at, tg = (a, ta)
        nn = perp(tg)
        CUTS.append([add(cut_at, mul(nn, w0 * 0.62)), add(cut_at, mul(nn, -w0 * 0.62))])
    if claw:
        polys += claws(tip, sub(tip, point_at(line, 0.9)[0]), size=claw)
    return polys

def legs_out(pl, legs, cut_w=0.42, tol=0.08):
    pl.fills(legs, 'sf', tol=tol)
    pl.strokes(CUTS, 'sw', cut_w)
    CUTS.clear()

def bead_antenna(pl, base, path_pts, n=14, r0=2.3, r1=1.75, scape_len=5.5, w=0.75):
    """Moniliform antenna: elongated scape, then a chain of beads (st fill, ink outline)."""
    line = crs([base] + path_pts, 12)
    sc_end, _ = point_at(line, scape_len / cumlen(line)[-1])
    beads = []
    # scape as a long oval
    mid = lerp2(base, sc_end, 0.5); ang = math.degrees(math.atan2(sc_end[1] - base[1], sc_end[0] - base[0]))
    beads.append(ellipse(mid, dist(base, sc_end) / 2 + 0.6, r0 * 0.78, ang, 18))
    rest = [p for p in line if cumlen([base, p])[-1] >= 0]  # keep all
    L = cumlen(line); tot = L[-1]
    s0 = scape_len + 0.6
    for i in range(n):
        s = s0 + (tot - s0) * (i + 0.5) / n
        p, tg = point_at(line, s / tot)
        r = lerp(r0, r1, i / max(n - 1, 1))
        a = math.degrees(math.atan2(tg[1], tg[0]))
        beads.append(ellipse(p, r * 1.08, r * 0.86, a, 14))
    for b in beads:
        pl.outline('st', b, w, smooth=False)
    return beads

# ═══════════════════════════════════════════════════════════════ TERMITE (worker, dorsal)
def lobed_half(profile, seams, dip=0.7, cx=120):
    """Right-half control points for a segmented abdomen: profile [(y, half-width)], dips at seams."""
    ys = [y for y, _ in profile]; hs = [h for _, h in profile]
    def hw(y):
        for (ya, ha), (yb, hb) in zip(profile, profile[1:]):
            if ya <= y <= yb:
                u = (y - ya) / ((yb - ya) or 1e-9); u = u * u * (3 - 2 * u)
                return lerp(ha, hb, u)
        return 0.0
    keys = sorted(set([ys[0], ys[-1]] + list(seams) + [(a + b) / 2 for a, b in zip(seams, seams[1:])]))
    pts = [(cx, ys[0])]
    for y in keys[1:-1]:
        d = dip if y in seams else 0.0
        pts.append((cx + max(hw(y) - d, 0.5), y))
    pts.append((cx, ys[-1]))
    return pts

def seam_lines(g, ys, bow=2.6, span=36.0, w0=0.22, w1=0.95, inset=1.4, light_cut=6.0):
    """Segment seams as tapered strokes, fading out toward the lit (left) side."""
    out = []
    inner = g.buffer(-inset)
    for y in ys:
        arc = [(x, y + bow * (1 - ((x - 120) / span) ** 2)) for x in [120 - span - 4 + i * 2.4 for i in range(int((2 * span + 8) / 2.4) + 1)]]
        for ln in lines_of(LineString(arc).intersection(inner), 3):
            ln = [p for p in ln if p[0] > ln[0][0] + light_cut * 0.5]
            if len(ln) > 2:
                out.append(taper(ln, (w0, w1), smooth=False, step=1.2))
    return out

def termite():
    pl = Plate('termite')
    # antennae: moniliform (bead-like); the head covers their sockets
    for base, path in (((132.0, 50.5), [(141.0, 44.0), (149.5, 36.0), (156.0, 26.5), (159.5, 16.0), (160.0, 6.0)]),
                       ((108.0, 50.5), [(99.5, 43.5), (92.5, 34.5), (88.5, 24.0), (88.0, 13.5), (90.8, 4.5)])):
        line = crs([base] + path, 12); tot = cumlen(line)[-1]
        sc0, _ = point_at(line, 0.0); sc1, _ = point_at(line, 6.5 / tot)
        ang = math.degrees(math.atan2(sc1[1] - sc0[1], sc1[0] - sc0[0]))
        specs = [(lerp2(sc0, sc1, 0.55), 4.0, 2.05, ang)]
        n = 13
        for i in range(n):
            s0 = 7.6 + (tot - 7.6) * (i + 0.5) / n
            p, tg = point_at(line, s0 / tot)
            r = lerp(2.75, 2.15, i / (n - 1))
            specs.append((p, r * 1.1, r * 0.9, math.degrees(math.atan2(tg[1], tg[0]))))
        pl.ellipses('st', specs, 0.85)

    # legs (stout, short), behind the body; the right side splays a little, leaving the waist clear
    legs = []
    R = [((131.0, 88.5), (148.0, 80.5), (157.0, 70.0), (162.0, 60.5)),
         ((131.5, 99.5), (151.0, 96.0), (164.0, 103.0), (171.5, 106.5)),
         ((132.0, 109.0), (148.0, 124.0), (156.0, 141.0), (158.5, 151.5))]
    L = [((109.0, 88.5), (93.0, 83.0), (85.0, 72.5), (81.5, 62.5)),
         ((108.5, 99.5), (88.0, 98.5), (76.0, 105.5), (68.5, 110.0)),
         ((108.0, 109.0), (88.5, 120.5), (80.0, 137.5), (77.5, 147.5))]
    for c, k, a, t in R + L:
        legs += insect_leg(c, k, a, t, fw=5.0, tw=3.3, tsw=2.0, ntars=4, sag=-0.5 if c[0] > 120 else 0.5, claw=2.1)
    legs_out(pl, legs)

    # abdomen: broad, joined to the thorax without a waist
    seams = [119.5, 129.0, 139.0, 149.0, 159.0, 169.0, 178.5, 187.5, 195.5]
    prof = [(110.4, 11.0), (114.0, 16.5), (119.5, 22.0), (129.0, 27.8), (139.0, 31.0), (149.0, 32.6), (159.0, 32.8),
            (169.0, 31.4), (178.5, 28.4), (187.5, 23.4), (195.5, 16.8), (201.5, 9.6), (205.2, 0.0)]
    abd = symctrl(lobed_half(prof, seams, dip=0.75))
    gA = pl.body(abd, 'sb', 0.7, 1.8, halo=1.1)
    pl.fills(seam_lines(gA, seams, bow=2.8, span=34.5), 'sf', tol=0.06)
    tone(pl, gA, rings=5, spacing=1.0, start=1.25)
    cer = [taper([(120 + s * 5.0, 202.0), (120 + s * 8.2, 206.6), (120 + s * 10.0, 209.8)], (1.7, 0.5), step=0.6) for s in (1, -1)]
    pl.fills(cer, 'sf')

    # thorax plates, back to front (each anterior plate overlaps the next)
    meta = symctrl([(120, 102.4), (127.5, 102.6), (133.0, 104.6), (135.0, 108.6), (133.2, 112.0), (127.0, 113.6), (120, 113.8)])
    gMeta = pl.body(meta, 'sb', 0.55, 1.1, halo=0.9)
    cast(pl, gMeta, gA)
    tone(pl, gMeta, rings=1, spacing=0.95, start=1.0, thr=[0.3])
    meso = symctrl([(120, 93.2), (126.5, 93.4), (131.0, 95.0), (133.0, 98.6), (131.6, 101.8), (126.0, 103.2), (120, 103.4)])
    gMeso = pl.body(meso, 'sb', 0.55, 1.1, halo=0.9)
    cast(pl, gMeso, gMeta)
    tone(pl, gMeso, rings=1, spacing=0.95, start=1.0, thr=[0.3])
    pro = symctrl([(120, 81.4), (125.0, 80.6), (131.0, 80.4), (135.6, 82.0), (137.4, 85.6), (135.6, 89.8), (130.6, 92.8), (124.8, 94.0), (120, 94.0)])
    gPro = pl.body(pro, 'sb', 0.6, 1.25, halo=0.9)
    cast(pl, gPro, gMeso)
    tone(pl, gPro, rings=2, spacing=0.95, start=1.0, thr=[0.1, 0.5])

    # mandibles, then head capsule, then clypeus/labrum on top
    mand = [taper([(113.4, 47.0), (114.4, 41.0), (117.8, 36.0), (121.4, 34.6)], [(0, 3.9), (0.55, 2.7), (1, 0.35)], step=0.5),
            taper([(126.6, 47.0), (125.8, 41.2), (122.6, 36.8), (119.2, 35.4)], [(0, 3.9), (0.55, 2.7), (1, 0.35)], step=0.5)]
    pl.fills(mand, 'sf')
    head = symctrl([(120, 45.5), (127.5, 45.8), (134.0, 48.8), (139.0, 54.8), (141.2, 62.5), (140.4, 70.2),
                    (136.6, 76.6), (129.6, 80.8), (120, 82.0)])
    gH = pl.body(head, 'st', 0.75, 1.9, halo=1.2)
    cast(pl, gH, gPro, dx=1.2, dy=1.7)
    tone(pl, gH, rings=4, spacing=1.0, start=1.25)
    pl.strokes([[(120, 78.5), (120, 64.0)], [(120, 64.0), (114.0, 56.4)], [(120, 64.0), (126.0, 56.4)]], 'sk', 0.6)
    clyp = symctrl([(120, 41.4), (124.6, 41.9), (126.9, 44.3), (125.8, 47.1), (120, 47.7)])
    pl.body(clyp, 'sb', 0.5, 1.1, halo=0.5)

    pl.mark(1, (151.6, 33.6), (184.0, 25.0))
    pl.mark(2, (133.6, 116.6), (191.0, 111.0))
    pl.fit(186)
    return pl


# ═══════════════════════════════════════════════════════════════ shared helpers
def filiform(pl_polys, cuts, pts, w0=1.25, w1=0.32, seg=2.4, cut_upto=0.7, cutw=0.3):
    """Thread-like antenna: tapered fill plus segment knock-outs on the thicker part."""
    line = crs(pts, 14)
    pl_polys.append(taper(pts, (w0, w1), step=0.9))
    tot = cumlen(line)[-1]
    s0 = seg
    wf = wfun((w0, w1))
    while s0 < tot * cut_upto:
        p, tg = point_at(line, s0 / tot)
        w = wf(s0 / tot); nn = perp(tg)
        cuts.append([add(p, mul(nn, w * 0.6)), add(p, mul(nn, -w * 0.6))])
        s0 += seg * (1 + 0.5 * s0 / tot)

def edge_curve(pts, n=40):
    return resample(crs(pts, 12), count=n)

def veins_between(inner, outer, fracs, t0=0.04, t1=0.97, n=24):
    """Curves interpolated between two edge curves (same direction, base -> apex)."""
    A = resample(inner, count=n); B = resample(outer, count=n)
    out = []
    for f in fracs:
        ln = [lerp2(a, b, f) for a, b in zip(A, B)]
        k0 = int(t0 * (n - 1)); k1 = int(t1 * (n - 1))
        out.append(ln[k0:k1 + 1])
    return out

def clip_lines(lines, g, inset=0.8, minlen=1.5):
    out = []
    gi = g.buffer(-inset)
    for ln in lines:
        out += lines_of(LineString(ln).intersection(gi), minlen)
    return out

# ═══════════════════════════════════════════════════════════════ GERMAN COCKROACH (dorsal)
def cockroach():
    pl = Plate('cockroach')
    # antennae: long and whip-like, from beneath the pronotum
    ant, cuts = [], []
    filiform(ant, cuts, [(124.5, 55.5), (131.0, 48.5), (141.5, 37.0), (156.0, 27.5), (173.0, 21.5), (191.0, 20.5), (206.0, 25.5), (216.0, 34.0)])
    filiform(ant, cuts, [(115.5, 55.5), (110.0, 48.5), (100.5, 37.5), (87.0, 28.0), (70.0, 22.0), (52.5, 21.0), (37.0, 26.5), (27.5, 35.5)])
    pl.fills(ant, 'sf', tol=0.07)
    pl.strokes(cuts, 'sw', 0.3)

    legs = []
    R = [((136.0, 78.0), (151.0, 70.0), (163.0, 57.0), (170.0, 46.5), 4),
         ((138.0, 100.0), (158.0, 104.0), (173.0, 120.0), (183.0, 131.5), 5),
         ((137.0, 117.0), (159.0, 135.0), (172.0, 160.0), (180.0, 178.5), 6)]
    L = [((104.0, 78.0), (89.5, 71.5), (79.0, 59.5), (73.5, 48.5), 4),
         ((102.0, 100.0), (82.5, 106.5), (68.5, 123.0), (59.5, 135.0), 5),
         ((103.0, 117.0), (82.0, 138.5), (70.5, 163.0), (64.5, 181.0), 6)]
    for i, (c, k, a, t, sp) in enumerate(R + L):
        legs += insect_leg(c, k, a, t, fw=4.6, tw=2.5, tsw=1.45, ntars=5, sag=-0.6 if c[0] > 120 else 0.6,
                           claw=1.8, spines=sp, spine_len=3.0, seed=i)
    legs_out(pl, legs, 0.38)

    # cerci
    cer = [taper([(120 + s * 4.2, 184.0), (120 + s * 8.0, 192.0), (120 + s * 10.6, 199.0)], (2.2, 0.5), step=0.7) for s in (1, -1)]
    pl.fills(cer, 'sf')
    cc = []
    for s_ in (1, -1):
        line = crs([(120 + s_ * 4.2, 184.0), (120 + s_ * 8.0, 192.0), (120 + s_ * 10.6, 199.0)], 10)
        for t in (0.3, 0.52, 0.72):
            p, tg = point_at(line, t); nn = perp(tg)
            cc.append([add(p, mul(nn, 1.2)), add(p, mul(nn, -1.2))])
    pl.strokes(cc, 'sw', 0.32)

    # tegmina (leathery forewings): the left lies under the right
    outerR = edge_curve([(133.0, 89.0), (140.5, 92.5), (144.0, 104.0), (145.2, 120.0), (144.2, 140.0), (141.0, 160.0), (135.4, 176.0), (127.4, 187.0), (119.5, 189.0)])
    innerR = edge_curve([(121.0, 89.5), (119.4, 100.0), (117.6, 120.0), (115.8, 150.0), (113.6, 172.0), (113.8, 183.0), (119.5, 189.0)])
    wingR = outerR + list(reversed(innerR[:-1])) + [(127.0, 88.6)]
    outerL = edge_curve(mirror([(133.0, 89.0), (140.5, 92.5), (144.0, 104.0), (145.2, 120.0), (144.2, 140.0), (141.0, 160.0), (134.6, 176.4), (125.6, 187.6), (119.0, 190.4)]))
    innerL = edge_curve([(119.0, 89.5), (121.6, 100.0), (123.6, 120.0), (125.4, 150.0), (125.4, 176.0), (120.5, 188.0)])
    wingL = outerL + list(reversed(innerL[:-1])) + [(113.0, 88.6)]
    ctrlL = resample(wingL + [wingL[0]], count=30)[:-1]
    ctrlR = resample(wingR + [wingR[0]], count=30)[:-1]
    gL = pl.body(ctrlL, 'st', 0.7, 1.6, halo=1.0)
    vL = veins_between(innerL, outerL, [0.52])
    pl.strokes(clip_lines(vL, gL, 1.0), 'sd', 0.45)
    tone(pl, gL, rings=1, spacing=1.0, start=1.1, thr=[0.35])
    gR = pl.body(ctrlR, 'st', 0.7, 1.8, halo=1.0)
    cast(pl, gR, gL, dx=-1.6, dy=1.2, angle=40, spacing=0.95)
    vR = veins_between(innerR, outerR, [0.36, 0.7])
    pl.strokes(clip_lines(vR, gR, 1.0), 'sd', 0.45)
    # anal (claval) furrow near the base of the right tegmen
    pl.strokes(clip_lines([crs([(121.5, 93.0), (126.5, 104.0), (128.5, 118.0), (127.0, 128.0)], 8)], gR, 0.8), 'sk', 0.6)
    tone(pl, gR, rings=3, spacing=0.95, start=1.1, thr=[0.0, 0.35, 0.65])

    # head, mostly hidden beneath the front of the shield
    hd = symctrl([(120, 52.6), (125.6, 53.0), (129.4, 55.6), (130.4, 60.0), (126.0, 63.0), (120, 63.4)])
    gHd = pl.body(hd, 'st', 0.6, 1.3, halo=0.9)
    pl.fills([ellipse((128.0, 57.4), 1.6, 2.2, -20, 12), ellipse((112.0, 57.4), 1.6, 2.2, 20, 12)], 'sf')
    # pronotum shield with the two dark stripes
    shield = symctrl([(120, 58.0), (128.5, 58.4), (136.5, 60.6), (143.0, 64.8), (147.0, 71.0), (148.2, 78.5),
                      (146.4, 85.4), (140.6, 90.2), (130.5, 93.0), (120, 93.6)])
    gS = pl.body(shield, 'st', 0.75, 1.9, halo=1.2)
    cast(pl, gS, gR.union(gL), dx=1.0, dy=1.7)
    # translucent rim of the shield
    rim = lines_of(gS.buffer(-3.4).exterior.intersection(Polygon([(0, 0), (240, 0), (240, 240), (0, 240)])), 2)
    pl.strokes([[p for p in r] for r in rim], 'sd', 0.45)
    stripes = []
    for s_ in (1, -1):
        stripes.append(taper([(120 + s_ * 5.4, 63.2), (120 + s_ * 6.2, 71.0), (120 + s_ * 7.2, 80.0), (120 + s_ * 8.2, 89.6)],
                             [(0, 2.6), (0.2, 4.0), (0.85, 4.6), (1, 3.8)], step=0.8))
    pl.fills(stripes, 'sf')
    tone(pl, gS, rings=4, spacing=0.95, start=1.2)

    pl.mark(1, (112.4, 76.0), (60.0, 86.0))
    pl.mark(2, (173.0, 21.5), (190.0, 44.0))
    pl.fit(188)
    return pl

def jointed(polys, cuts, pts, widths, cutw_scale=0.62):
    """Chain of segments through pts (one segment per span), widths per segment; knock-outs at joints."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w = widths[min(i, len(widths) - 1)]
        polys.append(taper([a, b], [(0, w * 0.86), (0.55, w), (1, w * 0.9)], smooth=False, step=0.45))
        if i:
            tg = unit(sub(b, a)); nn = perp(tg)
            cuts.append([add(a, mul(nn, w * cutw_scale)), add(a, mul(nn, -w * cutw_scale))])

def toothed_mandible(base_outer, tip, base_inner, bow=1.6, teeth=4, depth=0.9, side=1):
    """Closed polygon: curved outer edge, toothed inner edge."""
    mid = add(lerp2(base_outer, tip, 0.5), mul(perp(unit(sub(tip, base_outer))), -bow * side))
    outer = crs([base_outer, mid, tip], 10)
    inner = []
    for k in range(1, teeth * 2 + 1):
        t = k / (teeth * 2 + 1)
        p = lerp2(tip, base_inner, t)
        if k % 2:  # tooth tip pokes inward (toward the midline)
            p = add(p, mul(unit(sub((120, p[1]), p)), depth))
        inner.append(p)
    return outer + inner + [base_inner]

# ═══════════════════════════════════════════════════════════════ ANT (worker, dorsal)
def ant():
    pl = Plate('ant')
    polys, cuts = [], []
    # elbowed antennae: a long straight scape held out sideways, then a sharp turn forward into the funiculus
    for socket, elbow, tip, bend in (((124.0, 50.4), (154.0, 42.6), (154.0, 14.5), 1.0), ((116.0, 50.4), (86.4, 42.4), (85.8, 15.0), -1.0)):
        polys.append(taper([socket, lerp2(socket, elbow, 0.5), elbow], [(0, 1.7), (0.7, 2.3), (1, 2.9)], step=0.6))
        mid = add(lerp2(elbow, tip, 0.5), mul(perp(unit(sub(tip, elbow))), bend))
        line = crs([elbow, mid, tip], 12)
        n = 11
        pts = [point_at(line, i / n)[0] for i in range(n + 1)]
        widths = [1.9] + [1.5] * (n - 4) + [2.0, 2.45, 2.6]
        jointed(polys, cuts, pts, widths)
        p, tg = point_at(line, 1.3 / cumlen(line)[-1])          # knock-out across the pedicel: the joint reads
        nn = perp(tg)
        cuts.append([add(p, mul(nn, 1.35)), add(p, mul(nn, -1.35))])
    legs = []
    R = [((129.0, 84.0), (147.0, 74.0), (159.0, 59.0), (167.0, 46.0)),
         ((127.0, 100.0), (149.0, 99.0), (167.0, 107.0), (178.5, 112.5)),
         ((126.5, 112.0), (141.0, 130.0), (150.5, 154.0), (154.0, 172.0))]
    L = [((111.0, 84.0), (94.0, 76.0), (82.5, 61.5), (75.0, 49.0)),
         ((113.0, 100.0), (91.0, 99.5), (73.5, 109.5), (62.0, 117.0)),
         ((113.5, 112.0), (92.0, 126.5), (79.0, 151.0), (73.5, 168.5))]
    for c, k, a, t in R + L:
        legs += insect_leg(c, k, a, t, fw=3.6, tw=2.1, tsw=1.3, ntars=5, sag=-0.4 if c[0] > 120 else 0.4, claw=1.7)
    pl.fills(polys, 'sf', tol=0.07)
    pl.strokes(cuts, 'sw', 0.36)
    legs_out(pl, legs, 0.38)

    # gaster: glossy, dark
    gaster = symctrl([(120, 137.5), (128.5, 138.2), (136.5, 142.5), (142.5, 150.5), (145.4, 161.0), (145.0, 172.5),
                      (141.0, 184.0), (133.0, 193.5), (124.0, 198.4), (120, 199.0)])
    gG = pl.body(gaster, 'st', 0.8, 2.0, halo=1.2)
    pl.fills(seam_lines(gG, [153.5, 169.5, 183.5], bow=3.2, span=27.0, w0=0.25, w1=1.0), 'sf', tol=0.06)
    tone(pl, gG, rings=7, spacing=0.85, start=1.1)
    pl.strokes(hatch(gG.difference(translate_geom(gG, -7, -9)).intersection(gG.buffer(-1)), 50, 1.3, inset=0.4), 'sk', 0.36)
    pl.strokes([crs([(108.5, 150.0), (112.0, 145.4), (117.5, 143.4)], 6)], 'sw', 1.0, smooth=False)
    # waist: petiole and postpetiole nodes
    post = symctrl([(120, 128.6), (124.2, 129.4), (126.6, 132.4), (126.2, 136.0), (123.2, 138.4), (120, 138.8)])
    gPP = pl.body(post, 'st', 0.6, 1.45, halo=1.0)
    cast(pl, gPP, gG)
    tone(pl, gPP, rings=2, spacing=0.8, start=0.8, thr=[0.0, 0.45])
    pet = symctrl([(120, 117.4), (122.3, 118.0), (123.2, 120.4), (125.4, 123.0), (125.6, 126.2), (123.2, 128.6), (120, 129.2)])
    gP = pl.body(pet, 'st', 0.6, 1.45, halo=1.0)
    cast(pl, gP, gPP)
    tone(pl, gP, rings=2, spacing=0.8, start=0.8, thr=[0.0, 0.45])
    # mesosoma (pronotum, mesonotum, propodeum)
    meso = symctrl([(120, 76.5), (126.5, 77.2), (131.0, 80.5), (132.4, 85.5), (131.0, 90.5), (128.4, 93.4), (128.8, 96.8),
                    (127.8, 100.6), (125.8, 103.2), (126.8, 106.6), (127.0, 111.5), (124.6, 116.0), (120, 118.0)])
    gM = pl.body(meso, 'st', 0.7, 1.7, halo=1.1)
    cast(pl, gM, gP)
    pl.strokes([crs([(113.6, 92.2), (120, 94.0), (126.4, 92.2)], 6), crs([(115.6, 102.6), (120, 104.0), (124.4, 102.6)], 6)], 'sk', 0.65)
    tone(pl, gM, rings=4, spacing=0.85, start=0.95)
    # mandibles, head, eyes
    mand = [toothed_mandible((128.0, 46.6), (119.0, 36.4), (123.0, 46.2), side=1),
            toothed_mandible((112.0, 46.6), (121.0, 37.6), (117.0, 46.2), side=-1)]
    pl.fills(mand, 'sf', tol=0.03)
    head = symctrl([(120, 44.6), (127.0, 44.8), (133.5, 47.0), (138.0, 51.6), (139.8, 58.6), (139.0, 66.2),
                    (135.6, 72.2), (129.2, 76.2), (120, 75.0)])
    gH = pl.body(head, 'st', 0.8, 1.95, halo=1.2)
    cast(pl, gH, gM, dx=1.2, dy=1.6)
    tone(pl, gH, rings=5, spacing=0.88, start=1.0)
    eyes = [ellipse((136.4, 59.0), 2.7, 3.6, 8, 16), ellipse((103.6, 59.0), 2.7, 3.6, -8, 16)]
    pl.fills(eyes, 'sf')
    pl.dots([(135.6, 57.6), (102.8, 57.6)], 'sw', 1.0)
    pl.strokes([crs([(116.4, 48.0), (115.2, 54.0), (116.0, 61.0)], 6), crs([(123.6, 48.0), (124.8, 54.0), (124.0, 61.0)], 6)], 'sk', 0.6)
    clyp = symctrl([(120, 44.0), (124.6, 44.6), (126.2, 47.4), (123.8, 49.6), (120, 50.0)])
    pl.body(clyp, 'st', 0.5, 1.0, halo=0.5)

    pl.mark(1, (154.0, 42.6), (184.0, 30.0))
    pl.mark(2, (125.4, 123.5), (190.0, 127.0))
    pl.fit(186)
    return pl

# ═══════════════════════════════════════════════════════════════ BED BUG (adult, dorsal)
def bedbug():
    pl = Plate('bedbug')
    polys, cuts = [], []
    for pts in ((124.0, 50.6), (126.8, 47.6), (134.0, 40.4), (140.6, 33.4), (145.8, 26.6)), ((116.0, 50.6), (113.2, 47.6), (106.2, 40.8), (100.6, 34.0), (96.2, 27.0)):
        jointed(polys, cuts, pts, [2.0, 1.75, 1.45, 1.3])
    pl.fills(polys, 'sf', tol=0.07)
    pl.strokes(cuts, 'sw', 0.34)
    legs = []
    R = [((136.0, 70.0), (152.0, 63.0), (161.5, 52.5), (166.5, 43.5)),
         ((137.0, 90.0), (158.5, 89.0), (172.5, 96.0), (180.5, 101.0)),
         ((136.0, 102.0), (160.0, 109.0), (175.0, 124.0), (181.5, 133.5))]
    L = [((104.0, 70.0), (88.5, 63.5), (79.0, 53.5), (74.5, 44.5)),
         ((103.0, 90.0), (81.5, 90.0), (67.5, 98.0), (59.5, 103.5)),
         ((104.0, 102.0), (80.0, 110.5), (65.5, 126.0), (59.0, 136.0))]
    for c, k, a, t in R + L:
        legs += insect_leg(c, k, a, t, fw=4.0, tw=2.4, tsw=1.5, ntars=3, sag=-0.5 if c[0] > 120 else 0.5, claw=1.8)
    legs_out(pl, legs, 0.38)

    # abdomen: broad, flat oval with a lobed (connexival) margin
    seams = [104.0, 115.5, 127.5, 139.5, 151.5, 163.0, 174.0, 184.0]
    prof = [(92.4, 10.5), (95.5, 20.5), (104.0, 29.5), (115.5, 36.0), (127.5, 39.6), (139.5, 40.6), (151.5, 39.4),
            (163.0, 35.6), (174.0, 29.2), (184.0, 20.4), (190.5, 11.5), (194.6, 0.0)]
    abd = symctrl(lobed_half(prof, seams, dip=0.9))
    gA = pl.body(abd, 'st', 0.8, 2.1, halo=1.2)
    pl.fills(seam_lines(gA, seams, bow=3.4, span=40.0, w0=0.22, w1=0.9, inset=1.8), 'sf', tol=0.06)
    tone(pl, gA, rings=7, spacing=0.92, start=1.2)
    edge = list(LineString(bez_sample(abd, True, 10)).coords)
    pl.strokes([p for p in setae([q for q in edge if q[0] > 121 and q[1] > 96], every=3.2, length=1.5, side=-1, seed=4)], 'sk', 0.35)
    pl.strokes([p for p in setae([q for q in edge if q[0] < 119 and q[1] > 96], every=3.2, length=1.5, side=-1, seed=5)], 'sk', 0.35)
    # wing pads and scutellum
    padR = [(124.5, 81.6), (133.5, 81.4), (141.0, 83.4), (144.0, 88.4), (141.6, 94.0), (133.5, 96.6), (125.5, 96.0), (123.2, 89.0)]
    padL = mirror(padR)
    gPR = pl.body(padR, 'st', 0.6, 1.5, halo=1.0); cast(pl, gPR, gA)
    gPL = pl.body(padL, 'st', 0.6, 1.5, halo=1.0); cast(pl, gPL, gA)
    tone(pl, gPR, rings=2, spacing=0.85, start=0.9, thr=[0.0, 0.45]); tone(pl, gPL, rings=2, spacing=0.85, start=0.9, thr=[0.0, 0.45])
    scut = [(113.0, 80.8), (127.0, 80.8), (121.2, 91.6), (118.8, 91.6)]
    pl.body(scut, 'st', 0.5, 1.2, halo=0.8)
    # pronotum: wide crescent wrapping the head
    pro = symctrl([(120, 66.6), (126.0, 66.0), (130.4, 63.2), (134.6, 60.0), (140.6, 59.4), (145.6, 62.0), (148.6, 66.8),
                   (149.2, 72.6), (146.4, 77.6), (138.6, 80.8), (128.6, 81.8), (120, 82.0)])
    gPro = pl.body(pro, 'st', 0.75, 1.9, halo=1.2)
    cast(pl, gPro, gPR.union(gPL).union(gA))
    tone(pl, gPro, rings=4, spacing=0.9, start=1.0)
    ped = list(LineString(bez_sample(pro, True, 10)).coords)
    pl.strokes(setae([q for q in ped if q[0] > 134 and q[1] < 80], every=2.8, length=1.4, side=-1, seed=6), 'sk', 0.35)
    pl.strokes(setae([q for q in ped if q[0] < 106 and q[1] < 80], every=2.8, length=1.4, side=-1, seed=7), 'sk', 0.35)
    # head with prominent eyes
    head = symctrl([(120, 44.0), (122.6, 44.4), (124.4, 47.0), (125.4, 51.6), (126.6, 56.0), (127.4, 60.6), (126.0, 64.8), (122.6, 67.4), (120, 67.8)])
    gH = pl.body(head, 'st', 0.7, 1.6, halo=1.1)
    tone(pl, gH, rings=3, spacing=0.85, start=0.9)
    pl.fills([ellipse((128.4, 60.4), 2.3, 2.9, 8, 14), ellipse((111.6, 60.4), 2.3, 2.9, -8, 14)], 'sf', halo=0.5)
    pl.dots([(127.8, 59.3), (111.0, 59.3)], 'sw', 0.9)
    pl.strokes([[(120, 46.0), (120, 56.0)], crs([(116.6, 52.0), (120, 54.0), (123.4, 52.0)], 4)], 'sk', 0.5)

    pl.mark(1, (146.0, 158.0), (192.0, 178.0))
    pl.mark(2, (137.5, 87.5), (194.0, 74.0))
    pl.fit(184)
    return pl

# ═══════════════════════════════════════════════════════════════ MOSQUITO (female Aedes, dorsal)
def banded_leg(polys, bands, coxa, knee, ankle, tip, fw=2.1, tw=1.5, tsw=1.05, ntars=5, sag=0.0, band_len=2.4):
    polys += insect_leg(coxa, knee, ankle, tip, fw=fw, tw=tw, tsw=tsw, ntars=ntars, sag=sag, claw=1.2)
    d3 = unit(sub(tip, ankle)); n3 = perp(d3)
    line = crs([ankle, add(lerp2(ankle, tip, 0.5), mul(n3, dist(ankle, tip) * 0.06)), tip], 10)
    lens = [1.0] + [0.6] * (ntars - 2) + [0.95]
    tot = sum(lens); acc = 0.0
    for i, L in enumerate(lens[:-1]):
        a, tg = point_at(line, acc / tot + 0.004)
        b, _ = point_at(line, min(1, acc / tot + band_len / cumlen(line)[-1]))
        w = lerp(tsw, tsw * 0.72, i / max(ntars - 1, 1)) * 1.12
        bands.append(taper([a, b], w, smooth=False, step=0.5, cap0=False, cap1=False))
        acc += L

def mosquito():
    pl = Plate('mosquito')
    polys, hairs = [], []
    # antennae of the biting female: a thin flagellum with short, sparse whorls of fine hairs at each joint
    # (the male's are plumose)
    for sgn in (1, -1):
        X = lambda pts: [(120 + sgn * (x - 120), y) for x, y in pts]
        line = crs(X([(122.2, 56.4), (125.4, 48.0), (129.6, 39.6), (134.2, 32.0), (137.6, 25.4)]), 10)
        polys.append(taper(line, (0.9, 0.32), smooth=False, step=0.8))
        n = 13
        for k in range(1, n):
            p, tg = point_at(line, k / n)
            for sg in (1, -1):
                v = unit(add(mul(perp(tg), sg), mul(tg, 0.9)))
                hairs.append([p, add(p, mul(v, 1.35 - 0.6 * k / n))])
    # proboscis, flanked by the female's short palps
    polys.append(taper([(120.0, 56.0), (120.3, 36.0), (120.6, 15.5)], [(0, 1.7), (0.85, 0.9), (0.96, 1.15), (1, 0.7)], step=0.8))
    for sgn in (1, -1):
        polys.append(taper([(120 + sgn * 1.5, 56.0), (120 + sgn * 2.1, 51.4), (120 + sgn * 2.9, 47.4)], (1.25, 0.9), step=0.5))
    pl.fills(polys, 'sf', tol=0.06)
    pl.strokes(hairs, 'sk', 0.24)

    # legs: very long and slender, white bands at the base of each tarsal segment
    legs, bands = [], []
    R = [((127.5, 77.0), (143.0, 60.0), (162.0, 44.0), (186.0, 28.5)),
         ((129.0, 88.0), (152.0, 86.0), (177.0, 95.5), (205.0, 101.5)),
         ((127.0, 97.0), (146.0, 116.0), (165.0, 146.0), (183.0, 178.0))]
    L = [((112.5, 77.0), (97.0, 60.5), (78.5, 45.0), (55.0, 30.5)),
         ((111.0, 88.0), (88.0, 86.5), (63.0, 97.0), (35.5, 104.0)),
         ((113.0, 97.0), (94.0, 117.0), (76.0, 148.5), (60.5, 180.0))]
    for c, k, a, t in R + L:
        banded_leg(legs, bands, c, k, a, t, sag=-0.4 if c[0] > 120 else 0.4)
    legs_out(pl, legs, 0.32)
    pl.fills(bands, 'sb', tol=0.05)
    pl.items[-1] = ('sb', 0.32, pl.items[-1][2], '')

    # wings: narrow, scaled veins, fringed hind margin (translucent), spread for display
    for sgn in (1, -1):
        X = lambda pts: [(120 + sgn * (x - 120), y) for x, y in pts]
        lead = edge_curve(X([(131.0, 82.0), (141.5, 88.5), (158.0, 101.5), (176.0, 117.0), (190.0, 130.5), (196.4, 138.4)]))
        trail = edge_curve(X([(130.0, 87.0), (135.0, 94.0), (149.5, 107.5), (166.5, 123.5), (181.5, 136.5), (191.6, 142.8)]))
        wing = lead + list(reversed(trail[:-1]))
        ctrl = resample(wing + [wing[0]], count=26)[:-1]
        pl.outline('sw', ctrl, 2.0)
        g = Polygon(bez_sample(ctrl, True, 10)).buffer(0)
        pl.outline('sb', ctrl, 0.5, extra='fill-opacity=".68"')
        veins = veins_between(trail, lead, [0.2, 0.42, 0.62, 0.8], t0=0.05, t1=0.99)
        vv = clip_lines(veins, g, 0.5)
        pl.strokes(vv, 'sd', 0.42)
        sc = [p for p in resample(lead, step=2.2)[1:-1]]
        pl.dots(sc, 'sk', 0.6)
        pl.strokes(setae(trail[2:], every=1.6, length=1.6, side=1 if sgn > 0 else -1, seed=9, angle=40), 'sd', 0.28)

    # abdomen: dark tergites in tint and engraved hatching, pale basal bands left clear
    abd = symctrl([(120, 100.4), (125.4, 101.4), (127.6, 106.0), (128.4, 120.0), (128.0, 136.0), (126.6, 150.0),
                   (124.4, 162.0), (122.0, 170.0), (120, 172.6)])
    gA = pl.body(abd, 'sb', 0.7, 1.7, halo=1.1)
    pale = [LineString([(x, y + 1.4 * (1 - ((x - 120) / 9.5) ** 2)) for x in [107 + i * 1.3 for i in range(21)]]).buffer(1.5, cap_style=2)
            for y in (104.5, 115.0, 126.5, 138.0, 149.0, 159.5, 167.6)]
    dark_tone(pl, inside_outline(abd, 0.7, 1.7).difference(unary_union(pale)), 124.5, spacing=1.05)
    tone(pl, gA, rings=2, spacing=0.9, start=1.1, thr=[0.15, 0.55])
    # scutellum
    pl.body(symctrl([(120, 98.0), (123.8, 98.4), (126.2, 100.4), (124.4, 102.6), (120, 103.0)]), 'st', 0.5, 1.0, halo=0.6)
    # scutum: dark (tint and hatching) with the white 'lyre' pattern of Aedes aegypti knocked out of it
    scu = symctrl([(120, 68.4), (126.6, 69.4), (131.6, 73.6), (134.0, 80.6), (133.4, 88.6), (129.6, 95.0), (124.0, 98.6), (120, 99.2)])
    gS = pl.body(scu, 'st', 0.7, 1.6, halo=1.2)
    dark_tone(pl, gS.buffer(-0.5), 127.0, edge=None, spacing=1.05)
    tone(pl, gS, rings=2, spacing=0.9, start=1.0, thr=[0.2, 0.55])
    lyre = [crs([(126.8, 71.6), (129.8, 76.0), (128.4, 82.0), (129.6, 88.0), (127.8, 93.2)], 8),
            crs([(113.2, 71.6), (110.2, 76.0), (111.6, 82.0), (110.4, 88.0), (112.2, 93.2)], 8)]
    pl.strokes(lyre, 'sw', 1.5)
    pl.strokes([[(118.7, 72.0), (118.7, 91.0)], [(121.3, 72.0), (121.3, 91.0)]], 'sw', 0.75)
    # head: almost all compound eye
    head = [(120, 55.2), (126.8, 57.0), (128.6, 62.4), (126.4, 68.0), (120, 70.0), (113.6, 68.0), (111.4, 62.4), (113.2, 57.0)]
    gH = pl.body(head, 'st', 0.6, 1.3, halo=1.1)
    eyes = [crs([(121.6, 57.0), (126.4, 58.2), (127.8, 62.6), (125.8, 67.0), (121.6, 68.4), (122.6, 63.0)], 6, closed=True)]
    eyes.append(mirror(eyes[0]))
    pl.fills(eyes, 'sf')
    pl.strokes([[(120, 57.4), (120, 67.6)]], 'sw', 0.9)

    pl.mark(1, (120.4, 28.0), (146.0, 16.0))
    pl.mark(2, (175.5, 163.0), (200.0, 150.0))
    pl.fit(190)
    return pl

def wing_map(lead, trail):
    """Map wing-local (u along, v across: 0 = leading edge, 1 = trailing edge) into the drawing."""
    A = resample(lead, count=60); B = resample(trail, count=60)
    def f(u, v):
        u = max(0.0, min(1.0, u)); i = u * 59; k = int(min(i, 58)); t = i - k
        a = lerp2(A[k], A[k + 1], t); b = lerp2(B[k], B[k + 1], t)
        return lerp2(a, b, v)
    return f

def vein(f, uv, n=8):
    pts = [f(u, v) for u, v in uv]
    return crs(pts, n) if len(pts) > 2 else resample(pts, count=n)

# ═══════════════════════════════════════════════════════════════ HOUSE FLY (dorsal, wings spread at rest)
def fly():
    pl = Plate('fly')
    # legs: three a side, clear of the wings: fore legs forward, mid legs out in front of the wings,
    # hind legs back beside the abdomen, behind the wings
    legs = []
    R = [((128.0, 66.0), (142.0, 58.5), (151.5, 47.0), (157.5, 36.5)),
         ((133.0, 77.0), (152.6, 73.4), (168.0, 77.6), (179.5, 83.0)),
         ((131.0, 104.0), (147.0, 125.0), (155.0, 146.0), (159.5, 162.0))]
    L = [((112.0, 66.0), (98.5, 59.5), (89.5, 48.0), (84.0, 38.0)),
         ((107.0, 77.0), (87.6, 73.8), (72.4, 78.2), (60.8, 83.8)),
         ((109.0, 104.0), (93.2, 125.4), (85.4, 146.4), (80.6, 162.6))]
    hairs = []
    for i, (c, k, a, t) in enumerate(R + L):
        legs += insect_leg(c, k, a, t, fw=3.6, tw=2.4, tsw=1.5, ntars=4, sag=-0.5 if c[0] > 120 else 0.5, claw=1.6)
        hairs += setae([k, a], every=2.7, length=1.8, side=1 if c[0] > 120 else -1, seed=20 + i, angle=50)
    pl.strokes(hairs, 'sk', 0.34)
    legs_out(pl, legs, 0.36)

    # wings: clear, held apart at rest; Musca venation with the sharp bend of M1
    for sgn in (1, -1):
        X = lambda pts: [(120 + sgn * (x - 120), y) for x, y in pts]
        lead = edge_curve(X([(135.5, 81.0), (151.0, 86.0), (168.0, 93.5), (184.0, 104.0), (195.0, 115.5), (199.5, 125.5)]))
        trail = edge_curve(X([(137.0, 91.5), (144.0, 101.5), (154.0, 112.5), (167.0, 123.5), (181.0, 131.0), (193.0, 132.0), (199.5, 125.5)]))
        f = wing_map(lead, trail)
        wing = lead + list(reversed(trail[1:-1]))
        ctrl = resample(wing + [wing[0]], count=28)[:-1]
        pl.outline('sw', ctrl, 2.2)
        g = Polygon(bez_sample(ctrl, True, 10)).buffer(0)
        pl.outline('sb', ctrl, 0.6, extra='fill-opacity=".62"')
        vv = [vein(f, [(0.04, 0.12), (0.16, 0.06), (0.28, 0.0)]),                  # Sc
              vein(f, [(0.04, 0.16), (0.24, 0.09), (0.43, 0.0)]),                  # R1
              vein(f, [(0.06, 0.22), (0.45, 0.13), (0.86, 0.02)]),                 # R2+3
              vein(f, [(0.08, 0.3), (0.55, 0.24), (1.0, 0.04)]),                   # R4+5
              vein(f, [(0.1, 0.42), (0.45, 0.42), (0.7, 0.44), (0.76, 0.36), (0.98, 0.12)]),  # M1 with its bend
              vein(f, [(0.1, 0.58), (0.4, 0.6), (0.64, 0.66), (0.84, 1.0)]),       # CuA1
              vein(f, [(0.06, 0.76), (0.2, 0.86), (0.32, 1.0)]),                   # A1+CuA2
              vein(f, [(0.42, 0.25), (0.42, 0.42)], 3),                            # r-m
              vein(f, [(0.64, 0.44), (0.62, 0.65)], 3)]                            # dm-cu
        pl.strokes(clip_lines(vv, g, 0.3, 1.0), 'sk', 0.55)
        pl.strokes([lead[:int(len(lead) * 0.97)]], 'sk', 0.85)
        # calypter lobes near the wing base
        cal = X([(134.0, 97.0), (139.0, 98.5), (141.0, 103.5), (137.5, 106.5), (133.0, 104.5)])
        pl.body(cal, 'sb', 0.5, 0.9, halo=0.6)

    # abdomen: pale with a dark median stripe and tessellated sides
    abd = symctrl([(120, 105.6), (130.0, 106.4), (137.6, 111.0), (141.6, 119.4), (142.4, 130.0), (140.4, 141.0),
                   (135.0, 151.0), (127.4, 157.6), (120, 159.4)])
    gA = pl.body(abd, 'st', 0.75, 1.9, halo=1.2)
    seams = [118.0, 131.0, 143.5]
    pl.fills(seam_lines(gA, seams, bow=3.0, span=23.0, w0=0.3, w1=1.0), 'sf', tol=0.06)
    pl.fills([taper([(120, 107.0), (120.2, 130.0), (120, 155.0)], [(0, 3.0), (0.5, 4.2), (1, 2.0)], step=1.0)], 'sf')
    tess = []
    for i, (y0, y1) in enumerate(zip([106.0] + seams, seams + [159.0])):
        for sgn in (1, -1):
            cell = Polygon([(120 + sgn * 6, y0 + 1.5), (120 + sgn * 16, y0 + 1.2), (120 + sgn * 15, (y0 + y1) / 2 + 1), (120 + sgn * 6, (y0 + y1) / 2 + 2)]).buffer(1.2)
            tess += hatch(cell.intersection(gA.buffer(-1.5)), 55 * sgn, 1.25, inset=0.2, minlen=0.8)
    pl.strokes(tess, 'sk', 0.36)
    tone(pl, gA, rings=4, spacing=0.9, start=1.1)
    br = []
    for y in seams:
        for x in (127.0, 134.0, 113.0, 106.0):
            if abs(x - 120) < 23 - (y - 130) * 0.25:
                br.append(taper([(x, y + 0.5), (x + (0.6 if x > 120 else -0.6), y + 3.6)], (0.75, 0.12), smooth=False, step=0.5))
    pl.fills(br, 'sf')
    # scutellum
    scl = symctrl([(120, 101.6), (126.4, 102.4), (129.6, 106.0), (127.6, 110.0), (120, 112.4)])
    gScl = pl.body(scl, 'st', 0.6, 1.4, halo=1.0)
    cast(pl, gScl, gA)
    pl.fills([taper([(123.6, 110.4), (125.0, 116.5)], (0.9, 0.12), smooth=False), taper([(116.4, 110.4), (115.0, 116.5)], (0.9, 0.12), smooth=False)], 'sf')
    # thorax: grey with four dark stripes and bristles
    th = symctrl([(120, 64.6), (128.0, 65.0), (134.6, 67.6), (138.6, 73.0), (139.6, 81.0), (138.8, 89.6), (135.6, 97.0), (129.6, 102.6), (120, 104.4)])
    gT = pl.body(th, 'st', 0.75, 1.9, halo=1.2)
    cast(pl, gT, gScl)
    st = []
    for sgn in (1, -1):
        st.append(taper([(120 + sgn * 3.2, 67.4), (120 + sgn * 3.4, 84.0), (120 + sgn * 3.0, 100.6)], [(0, 1.6), (0.15, 2.8), (0.85, 2.8), (1, 1.4)], step=1.0))
        st.append(taper([(120 + sgn * 9.6, 69.4), (120 + sgn * 10.8, 76.0), (120 + sgn * 11.0, 81.6)], [(0, 1.8), (0.3, 3.4), (1, 2.6)], step=1.0))
        st.append(taper([(120 + sgn * 11.0, 85.4), (120 + sgn * 10.6, 92.0), (120 + sgn * 9.0, 97.6)], [(0, 2.6), (0.6, 3.2), (1, 1.6)], step=1.0))
    pl.fills(st, 'sf')
    tone(pl, gT, rings=4, spacing=0.9, start=1.1)
    bris = []
    for sgn in (1, -1):
        for (x, y, dx, dy) in ((137.2, 72.0, 4.6, -1.6), (138.8, 80.0, 5.0, 0.6), (137.6, 89.0, 4.8, 2.4), (134.0, 97.0, 3.8, 3.6), (127.6, 66.0, 2.0, -4.4)):
            bris.append(taper([(120 + sgn * (x - 120), y), (120 + sgn * (x - 120 + dx), y + dy)], (0.95, 0.1), smooth=False, step=0.5))
    pl.fills(bris, 'sf')
    # head: huge compound eyes, dark frons, antennae with aristae
    ar = []
    for sgn in (1, -1):
        b = (120 + sgn * 2.2, 46.8); t = (120 + sgn * 3.6, 41.6)
        ar.append(taper([b, t], (1.9, 1.3), smooth=False))
        line = crs([t, (120 + sgn * 5.4, 37.6), (120 + sgn * 8.2, 34.6)], 6)
        ar.append(taper(line, (0.55, 0.2), smooth=False, step=0.5))
        for k in range(1, 6):
            p, tg = point_at(line, k / 6.5)
            hairs = [[p, add(p, mul(unit(add(mul(perp(tg), sg), mul(tg, 0.6))), 1.3))] for sg in (1, -1)]
            pl.strokes(hairs, 'sk', 0.28)
    pl.fills(ar, 'sf')
    head = symctrl([(120, 45.6), (128.0, 46.0), (134.5, 48.6), (138.0, 53.0), (138.4, 58.6), (135.4, 63.6), (129.0, 66.0), (120, 65.0)])
    gH = pl.body(head, 'st', 0.75, 1.8, halo=1.2)
    cast(pl, gH, gT)
    for sgn in (1, -1):
        eye = [(120 + sgn * (x - 120), y) for x, y in [(123.4, 47.0), (130.8, 47.2), (136.4, 50.8), (137.6, 56.6), (135.0, 62.2), (129.0, 64.4), (124.2, 62.6), (122.8, 55.0)]]
        gE = pl.body(eye, 'st', 0.6, 1.3, halo=0.0)
        cells = []
        for j in range(-14, 15):
            for i in range(-14, 15):
                p = (130.0 + i * 1.62 + (j % 2) * 0.81, 55.6 + j * 1.4)
                cells.append(p)
        cells = [p for p in cells if gE.buffer(-0.9).contains(Point(p[0] if sgn > 0 else 240 - p[0], p[1]))]
        cells = [((p[0] if sgn > 0 else 240 - p[0]), p[1]) for p in cells]
        pl.dots(cells, 'sd', 0.55)
        tone(pl, gE, rings=4, spacing=0.8, start=0.8)
    pl.fills([[(118.2, 47.6), (121.8, 47.6), (122.6, 55.0), (122.0, 63.8), (118.0, 63.8), (117.4, 55.0)]], 'sf')
    pl.dots([(120, 60.8), (118.6, 62.6), (121.4, 62.6)], 'sw', 0.8)

    pl.mark(1, (130.6, 75.0), (184.0, 46.0))
    pl.mark(2, (130.6, 50.0), (150.0, 24.0))
    pl.fit(184)
    return pl

# ═══════════════════════════════════════════════════════════════ WASP (Vespula-type worker, dorsal, wings spread)
def wasp():
    pl = Plate('wasp')
    polys, cuts = [], []
    for sgn, path in ((1, [(123.4, 41.5), (128.6, 34.0), (135.6, 26.6), (141.6, 18.4), (144.2, 10.4)]),
                      (-1, [(116.6, 41.5), (111.6, 34.4), (105.0, 27.0), (98.8, 19.4), (95.2, 11.6)])):
        scape = path[:2]
        polys.append(taper(scape, [(0, 1.8), (1, 2.3)], smooth=False, step=0.5))
        line = crs(path[1:], 10)
        n = 11
        pts = [point_at(line, i / n)[0] for i in range(n + 1)]
        jointed(polys, cuts, pts, [1.7] + [1.55] * (n - 2) + [1.3])
    pl.fills(polys, 'sf', tol=0.1)
    pl.strokes(cuts, 'sw', 0.34)

    # legs: three a side, clear of the wings: fore legs forward, mid legs out behind the hind wings,
    # hind legs back beside the gaster
    legs = []
    R = [((128.0, 64.0), (140.0, 56.0), (149.0, 45.5), (154.5, 36.5)),
         ((128.0, 95.0), (149.0, 123.0), (166.0, 139.0), (176.0, 153.0)),
         ((126.5, 101.0), (143.5, 129.0), (150.0, 153.0), (153.0, 172.0))]
    L = [((112.0, 64.0), (100.0, 56.5), (91.0, 46.0), (85.5, 37.0)),
         ((112.0, 95.0), (91.2, 123.4), (74.4, 139.6), (64.6, 153.6)),
         ((113.5, 101.0), (96.6, 129.4), (90.2, 153.6), (87.4, 172.6))]
    for c, k, a, t in R + L:
        legs += insect_leg(c, k, a, t, fw=3.0, tw=2.1, tsw=1.4, ntars=5, sag=-0.4 if c[0] > 120 else 0.4, claw=1.5)
    legs_out(pl, legs, 0.36, tol=0.12)

    # wings: forewing over hindwing, smoky, with the dark stigma
    for sgn in (1, -1):
        X = lambda pts: [(120 + sgn * (x - 120), y) for x, y in pts]
        hl = edge_curve(X([(132.0, 90.0), (148.0, 99.0), (166.0, 108.0), (180.0, 114.5), (186.0, 119.0)]))
        ht = edge_curve(X([(132.0, 95.0), (140.0, 104.0), (154.0, 115.0), (170.0, 122.0), (181.5, 123.6), (186.0, 119.0)]))
        hw = hl + list(reversed(ht[1:-1]))
        hctrl = resample(hw + [hw[0]], count=26)[:-1]
        gHW = Polygon(bez_sample(hctrl, True, 10)).buffer(0)
        pl.outline('st', hctrl, 0.55, extra='fill-opacity=".5"')
        fh = wing_map(hl, ht)
        pl.strokes(clip_lines([vein(fh, [(0.05, 0.3), (0.5, 0.2), (0.85, 0.12)]), vein(fh, [(0.1, 0.62), (0.45, 0.6), (0.7, 0.75)])], gHW, 0.3, 1.0), 'sk', 0.45)
        fl = edge_curve(X([(133.0, 68.5), (150.0, 70.0), (172.0, 76.0), (192.0, 88.0), (202.5, 99.0)]))
        ft = edge_curve(X([(134.0, 79.0), (142.0, 89.0), (160.0, 101.0), (180.0, 108.0), (196.0, 107.6), (202.5, 99.0)]))
        f = wing_map(fl, ft)
        fw_ = fl + list(reversed(ft[1:-1]))
        fctrl = resample(fw_ + [fw_[0]], count=30)[:-1]
        pl.outline('sw', fctrl, 2.2)
        gFW = Polygon(bez_sample(fctrl, True, 10)).buffer(0)
        pl.outline('st', fctrl, 0.6, extra='fill-opacity=".5"')
        vv = [vein(f, [(0.03, 0.18), (0.3, 0.12), (0.56, 0.02)]),                       # Sc+R to stigma
              vein(f, [(0.05, 0.34), (0.3, 0.3), (0.5, 0.28)]),                         # M+Cu stem
              vein(f, [(0.5, 0.28), (0.6, 0.16), (0.72, 0.1), (0.94, 0.04)]),           # Rs (marginal cell)
              vein(f, [(0.5, 0.28), (0.7, 0.36), (0.9, 0.44)]),                         # M
              vein(f, [(0.06, 0.55), (0.34, 0.56), (0.55, 0.62), (0.74, 0.86)]),        # Cu
              vein(f, [(0.6, 0.15), (0.63, 0.33)], 3), vein(f, [(0.7, 0.11), (0.73, 0.37)], 3),
              vein(f, [(0.8, 0.08), (0.83, 0.4)], 3),                                   # submarginal cells
              vein(f, [(0.36, 0.3), (0.4, 0.57)], 3), vein(f, [(0.55, 0.3), (0.58, 0.62)], 3)]
        pl.strokes(clip_lines(vv, gFW, 0.3, 1.0), 'sk', 0.5)
        pl.strokes([fl[:int(len(fl) * 0.96)]], 'sk', 0.8)
        stig = [f(0.5, 0.0), f(0.58, 0.0), f(0.6, 0.05), f(0.52, 0.09), f(0.48, 0.05)]
        pl.fills([stig], 'sf')

    # gaster: dark bands with the central point (tint and engraved hatching), pale posterior bands
    gas = symctrl([(120, 110.0), (126.5, 110.8), (133.6, 115.4), (138.6, 124.0), (140.4, 136.0), (139.6, 150.0),
                   (136.0, 164.0), (130.6, 177.0), (124.6, 188.0), (120, 194.6)])
    gG = pl.body(gas, 'sb', 0.75, 1.9, halo=1.2)
    seams = [123.0, 138.5, 153.5, 167.5, 180.5, 190.0]
    bands = []
    starts = [110.0] + seams[:-1]
    for i, (y0, y1) in enumerate(zip(starts, seams)):
        depth = (y1 - y0) * (0.4 if i else 0.62)
        bump = 3.4 if i else 0.0
        curve = [(x, y0 + depth + bump * max(0.0, 1 - abs(x - 120) / 4.2) ** 1.4 - 0.9 * (1 - math.cos((x - 120) / 7.0))) for x in [96 + j * 0.8 for j in range(61)]]
        bands.append(Polygon([(96, y0 - 2)] + curve + [(144, y0 - 2)]).buffer(0))
    dark = unary_union(bands).intersection(inside_outline(gas, 0.75, 1.9))
    pl.strokes(clip_lines(contour_hatch(gG, 3, 0.92, 1.1), gG.difference(dark), 0.0, 1.2), 'sk', H_W)
    dark_tone(pl, dark, spacing=1.0, w=0.46, angle=20)
    pl.fills(seam_lines(gG, seams, bow=2.6, span=20.0, w0=0.3, w1=0.9, inset=1.2), 'sf', tol=0.06)
    pl.fills([taper([(120, 194.0), (120, 198.4)], (1.0, 0.2), smooth=False)], 'sf')
    # petiole: the narrow waist
    pet = symctrl([(120, 102.4), (122.0, 102.8), (122.7, 105.6), (123.0, 109.0), (121.8, 111.8), (120, 112.4)])
    gP = pl.body(pet, 'st', 0.55, 1.2, halo=1.0)
    cast(pl, gP, gG)
    # thorax: propodeum, scutellum, scutum, pronotum
    prop = symctrl([(120, 94.6), (126.6, 95.2), (130.2, 98.4), (128.0, 102.8), (120, 104.6)])
    gPr = pl.body(prop, 'st', 0.6, 1.4, halo=1.0)
    cast(pl, gPr, gP)
    tone(pl, gPr, rings=3, spacing=0.85, start=0.9)
    pl.dots([(124.6, 99.0), (115.4, 99.0)], 'sw', 1.6)
    scl = symctrl([(120, 88.6), (126.6, 89.0), (129.4, 91.6), (126.8, 95.0), (120, 95.8)])
    gSc = pl.body(scl, 'sb', 0.6, 1.3, halo=0.9)
    cast(pl, gSc, gPr)
    scu = symctrl([(120, 61.2), (127.6, 61.8), (133.6, 65.6), (136.2, 72.0), (136.0, 80.0), (133.0, 87.0), (127.0, 90.4), (120, 91.0)])
    gS = pl.body(scu, 'st', 0.75, 1.8, halo=1.2)
    dark_tone(pl, gS.buffer(-0.5), edge=None, spacing=1.05, w=0.46)
    pl.strokes([[(117.2, 67.0), (116.8, 80.0)], [(122.8, 67.0), (123.2, 80.0)]], 'sw', 1.3)
    pl.strokes([crs([(129.6, 64.0), (133.4, 70.0), (133.6, 78.0)], 6), crs([(110.4, 64.0), (106.6, 70.0), (106.4, 78.0)], 6)], 'sw', 0.9)
    col = symctrl([(120, 57.6), (127.6, 57.8), (133.0, 60.0), (134.0, 63.4), (127.0, 63.0), (120, 62.4)])
    pl.body(col, 'sb', 0.55, 1.3, halo=0.9)
    # head: kidney-shaped eyes, ocelli, clypeus, mandibles
    mand = [taper([(117.0, 37.0), (118.0, 33.4), (120.6, 31.6)], (2.4, 0.4), step=0.4), taper([(123.0, 37.0), (122.0, 33.4), (119.4, 31.6)], (2.4, 0.4), step=0.4)]
    pl.fills(mand, 'sf')
    head = symctrl([(120, 37.6), (126.0, 38.0), (131.8, 40.8), (135.2, 46.0), (135.6, 52.0), (133.0, 56.6), (127.0, 59.6), (120, 60.4)])
    gH = pl.body(head, 'sb', 0.75, 1.8, halo=1.2)
    cast(pl, gH, gS)
    tone(pl, gH, rings=3, spacing=0.85, start=1.0)
    for sgn in (1, -1):
        eye = [(120 + sgn * (x - 120), y) for x, y in [(128.0, 39.8), (132.8, 42.0), (135.2, 47.6), (134.8, 53.4), (131.8, 57.4), (128.0, 56.6), (129.6, 51.6), (129.0, 47.2), (126.6, 44.0)]]
        pl.body(eye, 'sf', 0.5, 1.0, halo=0.0)
    clyp = symctrl([(120, 35.6), (124.6, 36.4), (126.0, 40.2), (123.6, 44.6), (120, 46.0)])
    pl.body(clyp, 'sb', 0.5, 1.0, halo=0.6)
    pl.fills([taper([(120, 38.6), (120, 43.4)], (1.3, 0.6), smooth=False)], 'sf')
    pl.dots([(120, 51.6), (117.8, 54.6), (122.2, 54.6)], 'sk', 1.25)

    pl.mark(1, (122.9, 107.0), (195.0, 103.0))
    pl.mark(2, (136.6, 158.0), (190.0, 174.0))
    pl.fit(188)
    return pl

# ═══════════════════════════════════════════════════════════════ vertebrate helpers
def fur(region, flow, spacing=2.3, lengths=(1.8, 3.0), seed=1, density=None, jitter=10.0):
    r = random.Random(seed)
    out = []
    for p in stipple(region, spacing, seed, density, tries=6000):
        d = flow(p)
        a = math.radians(r.uniform(-jitter, jitter))
        d = (d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a))
        L = r.uniform(*lengths)
        out.append([sub(p, mul(d, L * 0.35)), add(p, mul(d, L * 0.65))])
    return out

def limb(pts, widths, step=0.9):
    """Soft limb outline (for vertebrates) as a closed control polygon via a taper."""
    return taper(pts, widths, step=step)

# ═══════════════════════════════════════════════════════════════ RAT (lateral, walking)
def fur_contours(g, depths, keep, dash=(3.2, 1.3), seed=3, jit=0.5):
    """Engraved fur: inset outlines broken into short dashes, kept where keep(p, depth) is true."""
    r = random.Random(seed)
    out = []
    for d in depths:
        gi = g.buffer(-d, join_style=1)
        for ring in ring_points(gi):
            pts = resample(ring, step=0.5)
            i = r.randint(0, 6)
            while i < len(pts) - 2:
                L = int((dash[0] + r.uniform(-0.8, 0.8)) / 0.5)
                seg = pts[i:i + L]
                if len(seg) >= 3 and all(keep(p, d) for p in seg[::2]):
                    a, b = seg[0], seg[-1]
                    n = perp(unit(sub(b, a)))
                    a2 = add(a, mul(n, r.uniform(-jit, jit) * 0.6))
                    b2 = add(b, mul(n, r.uniform(-jit, jit) + 0.35))
                    out.append([a2, add(lerp2(a2, b2, 0.5), mul(n, r.uniform(-0.25, 0.25))), b2])
                i += L + int((dash[1] + r.uniform(0, 1.0)) / 0.5)
    return out

def digits(base_pts, tip_pts, w0=2.0, w1=0.9):
    """Small fingers/toes: tapered fills from base points to tip points."""
    return [taper([b, lerp2(b, t, 0.55), t], (w0, w1), smooth=False, step=0.5) for b, t in zip(base_pts, tip_pts)]

def rat():
    pl = Plate('rat')
    # ── tail: thick at the root, scaly rings; it leaves the rump and trails behind on the ground in a gentle curve
    tail = [(70.0, 112.0), (59.2, 114.4), (48.8, 119.2), (39.8, 126.2), (32.4, 134.8), (26.2, 144.4), (20.0, 153.4),
            (12.4, 160.2), (2.8, 163.2), (-6.4, 162.6), (-12.6, 159.8)]
    tl = crs(tail, 14)
    tw = [(0, 8.0), (0.06, 6.8), (0.35, 4.3), (0.75, 2.2), (1, 0.9)]
    gT = pl.body(taper(tl, tw, smooth=False, step=1.1), 'sb', 0.66, 1.4, halo=0.0)
    rings = []
    tot = cumlen(tl)[-1]; wf = wfun(tw); s0 = 9.0
    while s0 < tot - 3:
        p, tg = point_at(tl, s0 / tot); w = wf(s0 / tot) * 0.5
        nn = perp(tg)
        rings.append([add(p, mul(nn, w * 0.9)), add(add(p, mul(tg, -0.55)), mul(nn, w * 0.1)), add(p, mul(nn, -w * 0.9))])
        s0 += 2.5 + 0.9 * s0 / tot
    pl.strokes(rings, 'sk', 0.42)
    tone(pl, gT, rings=2, spacing=0.9, start=0.9, thr=[0.1, 0.5])

    # ── far legs (in shadow): far hind planted under the belly, far fore a step behind the near one
    far = [limb([(112.0, 136.0), (108.6, 147.0), (106.0, 155.4)], [(0, 9.6), (0.6, 5.8), (1, 4.6)]),
           limb([(104.6, 156.6), (112.0, 159.6), (120.6, 161.2)], [(0, 5.4), (0.5, 4.0), (1, 3.1)]),
           limb([(146.0, 130.0), (145.0, 144.0), (144.6, 155.4)], [(0, 7.8), (0.6, 4.6), (1, 3.8)]),
           limb([(144.4, 155.0), (148.6, 158.6), (152.4, 160.8)], [(0, 4.2), (1, 2.9)])]
    gfs = pl.bodies(far, 'st', 0.55, 1.15, halo=0.0)
    pl.strokes([l for g in gfs for l in hatch(g, 58, 1.0, inset=0.6)], 'sk', 0.36)
    pl.fills(digits([(120.0, 160.2), (120.2, 161.6), (119.4, 162.4)], [(125.0, 159.6), (125.6, 161.8), (124.4, 163.6)], 1.6, 0.8)
             + digits([(151.8, 159.8), (152.0, 161.2)], [(155.4, 159.6), (155.6, 162.0)], 1.4, 0.7), 'sf')

    # ── near legs, drawn before the body so they come out from under the fur
    # hind: the shank drops from the haunch to the heel; the long bare foot is planted under the hip
    shank = limb([(80.0, 130.0), (75.6, 145.0), (72.4, 155.0)], [(0, 14.0), (0.55, 9.0), (1, 6.8)])
    gS = pl.body(shank, 'st', 0.66, 1.65, halo=0.0)
    tone(pl, gS, rings=2, spacing=0.9, start=0.9, thr=[0.1, 0.5])
    foot = [(66.8, 160.2), (68.2, 156.4), (72.2, 154.2), (76.6, 155.6), (84.4, 158.0), (92.0, 159.4), (95.6, 160.8),
            (94.4, 162.8), (85.6, 163.4), (75.6, 163.2), (69.8, 162.6)]
    toes = [taper([(93.8, 159.8), (98.8, 158.8), (103.2, 159.6)], (2.5, 1.2), step=0.5),
            taper([(94.6, 161.0), (99.8, 161.2), (104.0, 162.4)], (2.4, 1.15), step=0.5),
            taper([(94.2, 162.0), (98.6, 163.2), (102.0, 164.8)], (2.3, 1.1), step=0.5),
            taper([(92.6, 162.6), (95.8, 164.4), (98.0, 166.0)], (2.1, 1.0), step=0.5)]
    pl.add('sb', [Sub(clean(t_, 0.08)[0], True, 'poly') for t_ in toes], 0.55)
    gF = pl.body(foot, 'sb', 0.66, 1.55, halo=0.0)
    pl.strokes([crs([(71.6, 159.0), (77.0, 160.2), (84.0, 160.8)], 4)], 'sd', 0.4)
    # fore: forearm under the shoulder, small bare hand on the ground
    arm = limb([(160.0, 126.0), (162.0, 142.0), (163.4, 154.4)], [(0, 12.0), (0.6, 6.8), (1, 5.2)])
    gA = pl.body(arm, 'st', 0.66, 1.65, halo=0.0)
    tone(pl, gA, rings=2, spacing=0.9, start=0.9, thr=[0.15, 0.55])
    hand = digits([(164.2, 153.6), (164.6, 155.0), (164.2, 156.2), (163.2, 156.8)],
                  [(171.2, 156.6), (171.8, 159.2), (170.4, 161.4), (167.6, 162.4)], 2.0, 1.0)
    pl.add('sb', [Sub(clean(t_, 0.08)[0], True, 'poly') for t_ in hand], 0.5)
    pl.fills([taper([(103.2, 159.6), (105.0, 160.2)], (0.75, 0.15), smooth=False), taper([(104.0, 162.4), (105.6, 163.4)], (0.75, 0.15), smooth=False),
              taper([(102.0, 164.8), (103.2, 166.2)], (0.7, 0.15), smooth=False), taper([(98.0, 166.0), (98.8, 167.4)], (0.65, 0.15), smooth=False),
              taper([(171.8, 159.2), (173.2, 159.8)], (0.6, 0.15), smooth=False), taper([(170.4, 161.4), (171.4, 162.4)], (0.6, 0.15), smooth=False)], 'sf')

    # ── ear stands up behind the crown
    ear = [(183.6, 101.0), (185.4, 92.6), (183.8, 85.2), (178.6, 80.4), (172.2, 79.8), (167.4, 83.6), (166.0, 91.0), (168.0, 99.6)]
    gE = pl.body(ear, 'st', 0.76, 1.75, halo=0.0)
    pl.strokes([crs([(181.4, 95.4), (182.2, 88.2), (179.0, 83.0), (173.6, 82.0)], 6), crs([(176.0, 96.4), (173.4, 91.2), (174.4, 86.6)], 6)], 'sk', 0.55)
    pl.strokes(hatch(gE.buffer(-1.4).intersection(Polygon([(160, 88), (190, 88), (190, 101), (160, 101)])), 50, 1.0, inset=0.2), 'sk', 0.36)

    # ── body: pointed snout, short neck, rounded back highest over the loins, round haunch, belly close to the ground
    body = [(213.0, 120.2), (210.8, 116.2), (205.0, 111.8), (197.0, 106.8), (188.8, 102.0), (180.0, 98.6), (171.2, 97.6),
            (163.0, 100.6), (154.4, 100.0), (144.6, 96.2), (131.0, 90.0), (116.0, 85.6), (101.0, 84.4), (87.6, 86.6),
            (76.4, 92.0), (67.6, 100.4), (62.2, 109.6), (59.4, 119.6), (60.6, 130.0), (65.4, 138.6), (72.8, 144.4),
            (84.0, 147.6), (96.0, 147.0), (104.0, 146.0), (113.0, 146.8), (127.0, 146.8), (141.0, 144.6), (151.6, 141.8),
            (159.6, 138.6), (166.0, 135.0), (172.6, 131.8), (180.6, 130.0), (189.6, 128.8), (198.0, 127.2), (205.6, 125.0),
            (210.6, 122.8)]
    gB = pl.body(body, 'st', 0.8, 2.2, halo=1.0)
    hip = (81.0, 122.0)                                       # centre of the round haunch
    def keep(p, d):
        if dist(p, hip) < 21.5 and d > 2.0: return False        # the haunch has its own fur, below
        if p[0] > 176: return d < 2.5 and p[1] > 114          # head: a little fur along the jaw only
        return p[1] > 114 - d * 1.2 or (d < 2.2 and p[1] > 96)
    pl.strokes(fur_contours(gB, [1.6, 3.7, 6.0, 8.6, 11.4, 14.4], keep, dash=(2.8, 1.9), seed=8, jit=0.9), 'sk', 0.42)
    thigh = Point(hip).buffer(21.5).intersection(gB.buffer(-2.6))
    pl.strokes(fur_contours(thigh, [0.4, 2.6, 4.9, 7.4], lambda p, d: shade_side(p, hip) > 0.25 + d * 0.06, dash=(2.6, 1.6), seed=4, jit=0.6), 'sk', 0.42)
    back = Polygon([(64, 76), (162, 76), (162, 104), (64, 104)]).intersection(gB.buffer(-1.5))
    def flow(p): return unit((-1.0, 0.12 + (p[1] - 94) * 0.02))
    pl.strokes(fur(back, flow, spacing=4.0, lengths=(1.6, 2.6), seed=21, density=lambda p: 0.5), 'sk', 0.38)
    rim = sorted([p for p in bez_sample(body, True, 10) if (p[1] < 100 and 68 < p[0] < 158)])
    pl.strokes(setae(rim, every=3.4, length=1.8, side=-1, seed=13, angle=62), 'sk', 0.42)
    lower = sorted([p for p in bez_sample(body, True, 10) if p[1] > 139 and 76 < p[0] < 158])
    pl.strokes(setae(lower, every=2.3, length=2.4, side=1, seed=12, angle=58), 'sk', 0.42)
    # haunch, shoulder and cheek contours
    pl.strokes([crs([(84.0, 100.6), (96.6, 108.8), (102.6, 121.0), (100.6, 133.6), (93.0, 143.4)], 8),
                crs([(150.4, 111.0), (155.0, 122.0), (155.0, 134.6)], 6),
                crs([(184.6, 113.4), (183.4, 120.2), (178.6, 126.2)], 5)], 'sk', 0.62)

    # ── head details: eye, nose, mouth, whiskers
    pl.fills([ellipse((190.4, 108.6), 3.3, 2.9, -14, 18)], 'sf', halo=0.9)
    pl.dots([(189.4, 107.5)], 'sw', 1.1)
    pl.strokes([crs([(186.2, 105.8), (190.2, 104.0), (194.6, 106.2)], 5)], 'sk', 0.5)
    pl.fills([ellipse((210.6, 118.6), 2.2, 1.7, 20, 12)], 'sf')
    pl.dots([(210.0, 118.0)], 'sw', 0.6)
    pl.strokes([crs([(210.0, 121.6), (208.4, 123.2), (205.0, 124.0)], 4)], 'sk', 0.6)
    wh = []
    r = random.Random(5)
    for k in range(8):
        a = math.radians(-34 + k * 9.6)
        base = (203.6 + r.uniform(-1.2, 1.2), 116.6 + (k - 3.5) * 0.75)
        L = 14.0 + 4 * math.sin(k * 1.3 + 0.4) + r.uniform(-1.2, 1.2)
        tip = add(base, (math.cos(a) * L, math.sin(a) * L))
        wh.append(crs([base, add(lerp2(base, tip, 0.5), (0, 1.0 + k * 0.22)), tip], 6))
    pl.strokes(wh, 'sk', 0.36)
    pl.dots([(201.8, 115.4), (203.0, 117.8), (200.8, 118.8), (203.6, 114.2), (199.8, 116.6)], 'sk', 0.6)

    pt, _ = point_at(tl, 0.5)
    pl.mark(1, pt, (pt[0] + 14.0, pt[1] + 34.0))
    pl.mark(2, (176.0, 88.4), (158.0, 60.0))
    pl.fit(204, centre=(114, 120))                            # the long tail trails left: weight the body to the middle
    return pl

# ═══════════════════════════════════════════════════════════════ GECKO (Hemidactylus, dorsal)
def toe(base, ang, L, pad=2.3):
    """A gecko digit: slim base, dilated pad, fine claw."""
    d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    p1 = add(base, mul(d, L * 0.45)); p2 = add(base, mul(d, L * 0.8)); tip = add(base, mul(d, L))
    out = clean(taper([base, p1, p2, tip], [(0, 1.35), (0.4, 1.45), (0.72, pad), (0.9, pad * 0.75), (1, 0.6)], step=0.6), 0.1)[0]
    nn = perp(d)
    lam = []
    for f in (0.64, 0.76):
        c = add(base, mul(d, L * f)); w = pad * 0.36
        lam.append([add(c, mul(nn, w)), add(c, mul(d, 0.45)), add(c, mul(nn, -w))])
    claw = taper([tip, add(tip, mul(d, 1.2))], (0.48, 0.1), smooth=False, step=0.3)
    return out, lam, claw

def gecko():
    pl = Plate('gecko')
    # limbs first; the body covers shoulders and hips
    limbs = [([(128.0, 74.0), (142.0, 71.0), (151.0, 70.4), (156.0, 64.0), (158.6, 58.6)], (158.6, 58.6), [-146, -110, -80, -50, -18], [5.8, 7.8, 8.8, 8.4, 6.6]),
             ([(112.0, 74.0), (98.0, 71.6), (89.4, 72.6), (84.6, 66.4), (81.6, 61.0)], (81.6, 61.0), [-28, -62, -94, -124, -158], [5.8, 7.8, 8.8, 8.4, 6.6]),
             ([(130.6, 117.0), (144.0, 120.0), (153.6, 122.4), (156.4, 131.0), (157.6, 137.6)], (157.6, 137.6), [-40, -8, 24, 56, 92], [6.4, 8.8, 10.0, 9.2, 7.2]),
             ([(109.4, 117.0), (96.0, 120.4), (86.4, 123.6), (83.4, 132.0), (82.0, 139.0)], (82.0, 139.0), [-140, -172, 156, 124, 88], [6.4, 8.8, 10.0, 9.2, 7.2])]
    lams, claws_, toes_ = [], [], []
    for pts, foot, angs, lens in limbs:
        for a, L in zip(angs, lens):
            o, lam, cl = toe(foot, a, L)
            toes_.append(o); lams += lam; claws_.append(cl)
    pl.add('sb', [Sub(t, True, 'poly') for t in toes_], 0.68)
    pl.strokes(lams, 'sk', 0.34)
    pl.fills(claws_, 'sf')
    for pts, foot, angs, lens in limbs:
        gl = pl.body(limb(pts, [(0, 9.4), (0.45, 6.0), (0.55, 5.4), (1, 4.4)], step=1.0), 'sb', 0.72, 1.8, halo=0.9)
        tone(pl, gl, rings=2, spacing=0.85, start=1.05, thr=[0.1, 0.5])
    # tail, with whorls and small spiny tubercles
    tail = crs([(120.0, 122.0), (121.6, 142.0), (119.4, 158.0), (112.6, 174.0), (105.0, 190.0), (101.4, 206.0), (104.4, 219.0), (111.0, 228.4)], 14)
    tw = [(0, 13.6), (0.12, 11.6), (0.5, 7.0), (0.85, 3.0), (1, 1.0)]
    gT = pl.body(taper(tail, tw, smooth=False, step=1.1), 'sb', 0.78, 2.05, halo=1.0)
    tot = cumlen(tail)[-1]; wf = wfun(tw); s0 = 12.0; wl, sp = [], []; k = 0
    while s0 < tot - 4:
        p, tg = point_at(tail, s0 / tot); w = wf(s0 / tot) * 0.5; nn = perp(tg)
        wl.append([add(p, mul(nn, w * 0.94)), add(p, mul(tg, 0.9)), add(p, mul(nn, -w * 0.94))])
        if k % 3 == 0 and w > 1.8:
            for sg in (1, -1):
                e = add(p, mul(nn, sg * w * 0.97))
                sp.append(taper([e, add(e, add(mul(nn, sg * 1.2), mul(tg, 1.0)))], (0.85, 0.1), smooth=False, step=0.3))
        s0 += 4.8 - 1.6 * s0 / tot; k += 1
    pl.strokes(wl, 'sk', 0.5)
    pl.fills(sp, 'sf')
    tone(pl, gT, rings=3, spacing=0.9, start=1.2)
    # body: faint crossbands and rows of tubercles
    body = symctrl([(120, 61.6), (126.4, 62.6), (130.6, 66.0), (133.8, 72.6), (136.6, 82.6), (138.2, 94.0), (138.4, 105.0),
                    (136.8, 115.0), (132.8, 123.6), (126.8, 129.6), (120, 131.6)])
    gB = pl.body(body, 'sb', 0.82, 2.15, halo=1.2)
    bandl = []
    for y in (80.0, 96.0, 112.0):
        band = Polygon([(100, y - 2.4), (120, y - 3.8), (140, y - 2.6), (140, y + 2.8), (120, y + 1.6), (100, y + 2.2)]).intersection(gB.buffer(-2.4))
        bandl += hatch(band, 62, 0.95, inset=0.2, minlen=0.8)
    pl.strokes(bandl, 'sk', 0.36)
    tub = []
    rr = random.Random(17)
    for col, x in enumerate((-10.4, -5.6, -1.6, 1.6, 5.6, 10.4)):
        for k in range(12):
            y = 71.0 + k * 4.9 + (col % 2) * 2.4 + rr.uniform(-0.6, 0.6)
            pt = (120 + x * (1 - 0.2 * ((y - 98) / 30) ** 2) + rr.uniform(-0.5, 0.5), y)
            big = abs(x) > 3
            if gB.buffer(-3.0).contains(Point(pt)) and (big or k % 2 == 0):
                rx = (1.15 if big else 0.7) * rr.uniform(0.85, 1.1)
                tub.append((pt, rx, rx * 0.8, 0))
    pl.ellipses('sk', tub, 0.42)
    tone(pl, gB, rings=4, spacing=0.92, start=1.25)
    # head: long and flat; the eyes sit on its sides and bulge just past the outline
    head = symctrl([(120, 28.6), (123.8, 29.0), (127.6, 31.2), (130.8, 35.4), (133.2, 41.0), (134.6, 47.6), (134.4, 53.6),
                    (132.0, 58.8), (127.2, 62.6), (120, 63.8)])
    gH = pl.body(head, 'sb', 0.82, 2.1, halo=1.2)
    cast(pl, gH, gB, dx=1.0, dy=1.5)
    tone(pl, gH, rings=3, spacing=0.9, start=1.2)
    for sgn in (1, -1):
        c = (120 + sgn * 13.0, 45.0); a = -sgn * 12          # long axis follows the side of the head
        E = lambda pts: [rot(add(c, (sgn * x, y)), a, c) for x, y in pts]
        # from above only the outer half of the eyeball shows: a dome bulging past the outline, its inner edge
        # tucked under the brow
        dome = E([(4.1 * math.cos(math.radians(t)), 6.0 * math.sin(math.radians(t))) for t in (-112, -80, -45, 0, 45, 80, 112)]
                 + [(-2.2, 2.7), (-2.5, 0.0), (-2.2, -2.7)])
        gEy = pl.body(dome, 'st', 0.75, 1.6, halo=0.7)
        pl.fills([E([(1.1, -3.8), (1.75, -1.45), (1.48, 0), (1.75, 1.55), (1.1, 3.8), (0.45, 1.55), (0.72, 0), (0.45, -1.45)])], 'sf')
        tone(pl, gEy, rings=2, spacing=0.7, start=0.75, thr=[0.2, 0.55])
        if sgn > 0:
            eye_pt = E([(1.4, -1.8)])[0]
    pl.dots([(122.4, 31.8), (117.6, 31.8)], 'sk', 0.9)

    pl.mark(1, (164.2, 50.6), (196.0, 50.0))
    pl.mark(2, eye_pt, (170.0, 24.0))
    pl.fit(188)
    return pl

# ═══════════════════════════════════════════════════════════════ SNAKE (dorsal, resting coil)
def tube(line, wspec, t0, t1, step=1.0):
    """Outline of a section [t0, t1] of a variable-width tube along a dense centre line."""
    L = cumlen(line); tot = L[-1]; wf = wfun(wspec)
    pts = [p for p, s_ in zip(line, L) if t0 * tot <= s_ <= t1 * tot]
    pts = resample(pts, step=step)
    T = tangents(pts); Ls = cumlen(pts); off = t0 * tot
    left, right = [], []
    for p, t, s_ in zip(pts, T, Ls):
        w = wf((off + s_) / tot) / 2; n = perp(t)
        left.append(add(p, mul(n, w))); right.append(sub(p, mul(n, w)))
    return left, right

def blob(c, rx, ry, ang, seed, n=8, jit=0.18):
    r = random.Random(seed)
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        f = 1 + r.uniform(-jit, jit)
        pts.append(rot((c[0] + rx * f * math.cos(a), c[1] + ry * f * math.sin(a)), ang, c))
    return crs(pts, 3, closed=True)

class Tube:
    """A body of varying width along a dense centre line (tail -> head)."""
    def __init__(self, ctrl, wspec, step=0.6):
        self.c = resample(crs(ctrl, 16), step=step)
        self.L = cumlen(self.c); self.tot = self.L[-1]
        self.T = tangents(self.c)
        self.wf = wfun(wspec)
    def at(self, t):
        """centre, unit tangent, unit left normal, half width at arc fraction t"""
        t = min(max(t, 0.0), 1.0)
        s_ = t * self.tot
        k = max(0, min(len(self.L) - 2, next((i for i in range(len(self.L) - 1) if self.L[i + 1] >= s_), len(self.L) - 2)))
        u = (s_ - self.L[k]) / ((self.L[k + 1] - self.L[k]) or 1e-9)
        p = lerp2(self.c[k], self.c[k + 1], u)
        tg = unit(lerp2(self.T[k], self.T[k + 1], u))
        return p, tg, perp(tg), self.wf(t) / 2
    def map(self, t, v):
        p, tg, n, hw = self.at(t)
        return add(p, mul(n, v * hw))
    def outline(self, step=0.8):
        left, right = [], []
        n_ = max(8, int(self.tot / step))
        for i in range(n_ + 1):
            t = i / n_
            left.append(self.map(t, 1.0)); right.append(self.map(t, -1.0))
        return left + list(reversed(right))

def snake():
    pl = Plate('snake')
    # relaxed S (head at the top): three bends of unequal size and spacing
    C = [(186.0, 198.0), (171.0, 207.5), (141.0, 213.5), (106.0, 211.5), (77.0, 203.0), (59.5, 189.0), (62.5, 173.5),
         (84.0, 163.5), (121.0, 157.5), (155.0, 150.0), (178.5, 138.0), (185.0, 121.5), (174.0, 105.5), (147.5, 95.5),
         (113.0, 89.0), (84.0, 80.0), (68.5, 65.0), (72.5, 48.5), (88.5, 39.0), (104.0, 35.0)]
    W = [(0, 0.8), (0.05, 2.7), (0.15, 7.0), (0.3, 12.4), (0.46, 16.0), (0.62, 16.8), (0.76, 15.4), (0.88, 12.8), (0.96, 10.6), (1.0, 10.4)]
    tb = Tube(C, W)
    p1, tg1, n1, hw1 = tb.at(1.0)
    ang = math.degrees(math.atan2(tg1[1], tg1[0])) + 90                 # head frame: local -y = snout, +x = left side
    def H(pts): return [rot(add(p1, q), ang, p1) for q in pts]
    # one continuous outline: left flank, head, right flank (no seam at the neck)
    side = [(5.2, 0.0), (5.8, -2.6), (7.5, -5.8), (8.7, -9.6), (8.5, -13.4), (7.3, -17.0), (5.4, -20.4), (3.0, -22.9), (0, -23.7)]
    headpts = H(crs(side + [(-x, y) for x, y in reversed(side[:-1])], 6))
    nside = max(40, int(tb.tot / 0.9))
    left = [tb.map(k / nside, 1.0) for k in range(nside)]
    right = [tb.map(k / nside, -1.0) for k in range(nside)]
    outline = left + headpts + list(reversed(right))
    whole = Polygon(outline).buffer(0).simplify(0.09, preserve_topology=True)
    ring = list(whole.exterior.coords)[:-1]
    pl.add('sb', [Sub(ring, True, 'poly')], 0.7)
    neckcut = Polygon(H([(-14, 0.0), (14, 0.0), (14, 40), (-14, 40)]))
    gHead = whole.difference(Polygon(H([(-14, 0.0), (14, 0.0), (14, 60), (-14, 60)]))) if False else whole.intersection(Polygon(H([(-14, 0.0), (14, 0.0), (14, -40), (-14, -40)])))
    gB = whole.difference(gHead)
    # weight on the shadow side, thinning to nothing along the tail
    tail = LineString(tb.c[:int(len(tb.c) * 0.2)]).buffer(9.0, cap_style=1)
    fade = LineString(tb.c[:int(len(tb.c) * 0.1)]).buffer(9.0, cap_style=1)
    cres = []
    for r_ in shadow_crescents(resample(ring + [ring[0]], step=0.7)[:-1], 0.7, 1.9):
        g = Polygon(r_).buffer(0).difference(fade)
        g2 = g.intersection(tail).buffer(-0.25).buffer(0)
        g = g.difference(tail).union(g2)
        for gg in getattr(g, 'geoms', [g]):
            if not gg.is_empty and gg.geom_type == 'Polygon' and gg.area > 0.05:
                cres.append(list(gg.simplify(0.07).exterior.coords)[:-1])
    pl.add('sf', [Sub(r_, True, 'poly') for r_ in cres], 1)
    sd = unit(SHADOW)

    # dorsal scale net on the shadow side: two families of diagonal scale rows
    net = []
    for fam in (1, -1):
        a = 0.02
        while a < 0.985:
            hw = tb.at(a)[3]
            D = max(2.0, 3.4 * hw) / tb.tot
            pts = []
            for k in range(9):
                u = k / 8
                p, tg, n, hw2 = tb.at(a + D * u)
                v = (-1 + 2 * u) * fam * 0.94
                sideh = 1 if (n[0] * sd[0] + n[1] * sd[1]) > 0 else -1
                pts.append((add(p, mul(n, v * hw2)), v * sideh > 0.18))
            run = []
            for q, kp in pts:
                if kp: run.append(q)
                elif run:
                    if len(run) > 1: net.append(run)
                    run = []
            if len(run) > 1: net.append(run)
            a += (1.6 + 0.2 * hw) / tb.tot
    pl.strokes(clip_lines(net, gB, 0.5, 0.8), 'sd', 0.36)

    # calm dorsal saddles that follow the body: organic edges, varied size and spacing
    rr = random.Random(11)
    def saddle(tc, vc, a, b, seed, n=10):
        r2 = random.Random(seed)
        ph = [r2.uniform(0, 2 * math.pi) for _ in range(2)]
        pts = []
        for kk in range(n):
            th = 2 * math.pi * kk / n
            rad = 1 + 0.1 * math.sin(2 * th + ph[0]) + 0.07 * math.sin(3 * th + ph[1]) + r2.uniform(-0.05, 0.05)
            pts.append(tb.map(tc + a * math.cos(th) * rad / tb.tot, vc + b * math.sin(th) * rad))
        return crs(pts, 3, closed=True)
    shapes = []
    t = 0.075
    k = 0
    while t < 0.955:
        p, tg, n, hw = tb.at(t)
        grow = min(1.0, max(0.0, (t - 0.08) / 0.3))
        q = saddle(t, rr.uniform(-0.08, 0.08), hw * rr.uniform(0.42, 0.68) * (0.75 + 0.25 * grow), (0.42 + 0.34 * grow) * rr.uniform(0.9, 1.08), k)
        shapes.append(q)
        if 0.22 < t < 0.9 and rr.random() < 0.55:      # occasional small spot low on one flank
            sg = 1 if rr.random() < 0.5 else -1
            shapes.append(saddle(t + hw * rr.uniform(1.0, 1.4) / tb.tot, sg * 0.8, hw * 0.22, 0.12, 500 + k, n=6))
        t += (hw * rr.uniform(1.9, 3.3) + 2.4) / tb.tot
        k += 1
    clipped = []
    for q in shapes:
        g = Polygon(q).buffer(0).intersection(gB.buffer(-1.2))
        if not g.is_empty and g.geom_type == 'Polygon' and g.area > 0.6:
            clipped.append(list(g.simplify(0.12).exterior.coords)[:-1])
    pl.add('sdf', [Sub(q, True, 'poly') for q in clipped], 1)
    tone(pl, whole, rings=2, spacing=1.0, start=1.2, thr=[0.15, 0.55])

    # head: large dorsal shields (light), eyes bulging on the margins, forked tongue
    tongue = H([(0, -23.2), (0.3, -27.0), (0, -30.2)])
    tines = [H([(0, -30.0), (-1.5, -32.2), (-2.9, -33.0)]), H([(0, -30.0), (1.3, -32.4), (2.5, -33.4)])]
    pl.fills([taper(tongue, (1.05, 0.75), smooth=False, step=0.4)] + [taper(t_, (0.72, 0.25), smooth=False, step=0.3) for t_ in tines], 'sf')
    shields = [H([(0, -20.8), (0, -18.4)]), crs(H([(-4.6, -19.2), (0, -18.4), (4.6, -19.2)]), 4),          # internasals
               H([(0, -18.4), (0, -15.4)]), crs(H([(-6.0, -15.9), (-2.9, -15.4), (2.9, -15.4), (6.0, -15.9)]), 4),  # prefrontals
               H([(-2.9, -15.4), (-2.7, -10.2), (0, -6.4), (2.7, -10.2), (2.9, -15.4)]),                    # frontal
               H([(0, -6.4), (0, -1.2)]),                                                                    # parietals
               crs(H([(0, -1.2), (3.2, -0.6), (5.6, -3.0)]), 4), crs(H([(0, -1.2), (-3.2, -0.6), (-5.6, -3.0)]), 4)]
    pl.strokes(shields, 'sd', 0.45)
    pl.dots(H([(-2.9, -20.6), (2.9, -20.6)]), 'sk', 0.9)                                   # nostrils
    eyes = [ellipse(H([(sg * 7.55, -13.4)])[0], 1.4, 2.0, ang, 16) for sg in (1, -1)]
    pl.fills(eyes, 'sf')
    pl.dots([H([(sg * 7.7, -14.2)])[0] for sg in (1, -1)], 'sw', 0.6)                    # highlights
    pl.fit(188)
    return pl

# ═══════════════════════════════════════════════════════════════ PIGEON (rock dove, lateral)
def pigeon():
    pl = Plate('pigeon')
    # far leg (behind)
    pl.body([(127.0, 147.0), (131.0, 147.0), (130.6, 160.0), (129.6, 168.6), (126.2, 168.6), (126.4, 159.0)], 'st', 0.5, 1.0, halo=0.0)
    pl.fills([taper([(128.0, 168.0), (119.6, 170.0)], (2.0, 0.8), smooth=False), taper([(128.0, 168.0), (134.4, 170.4)], (2.0, 0.8), smooth=False)], 'sf')
    # tail: grey, slightly fanned, dark terminal band
    tail = [(92.0, 109.0), (68.0, 116.6), (48.0, 122.6), (38.4, 126.2), (36.0, 132.2), (38.8, 138.6), (58.0, 136.6), (80.0, 132.0), (95.0, 129.0)]
    gT = pl.body(tail, 'st', 0.66, 1.5, halo=0.0)
    band = Polygon([(20, 110), (50, 110), (51, 150), (20, 150)]).intersection(gT.buffer(-0.5))
    pl.fills([list(band.exterior.coords)[:-1]], 'sf')
    pl.strokes(clip_lines([crs([(94.0, 115.0), (66.0, 124.4), (40.0, 131.0)], 8), crs([(94.0, 122.0), (66.0, 129.6), (40.0, 135.4)], 8)], gT, 0.8), 'sk', 0.45)
    tone(pl, gT, rings=2, spacing=0.9, start=1.0, thr=[0.1, 0.5])
    # body: full rounded breast and belly, larger head on a thick neck
    body = [(189.0, 63.2), (186.2, 56.6), (178.0, 51.0), (168.4, 51.4), (161.8, 56.8), (159.0, 65.0), (157.4, 75.0), (152.4, 84.0),
            (140.0, 90.0), (120.0, 96.0), (100.0, 103.0), (86.0, 109.0), (80.6, 116.0), (84.0, 126.0), (96.0, 134.0),
            (112.0, 143.6), (128.0, 149.6), (146.0, 150.8), (164.0, 146.2), (180.0, 136.4), (192.0, 122.6), (197.2, 107.0),
            (195.4, 92.6), (190.4, 82.4), (186.4, 75.2), (188.0, 70.0)]
    gB = pl.body(body, 'st', 0.72, 1.86, halo=1.0)
    # iridescent neck: overlapping scallops and a soft sheen of hatching
    neck = Polygon([(156, 68), (190, 76), (198, 100), (186, 118), (160, 106), (152, 86)]).intersection(gB.buffer(-1.4))
    arcs = []
    for jj in range(9):
        for ii in range(9):
            cx = 156.0 + ii * 4.2 + (jj % 2) * 2.1; cy = 78.0 + jj * 4.1
            if neck.buffer(-0.8).contains(Point(cx, cy)):
                arcs.append([(cx - 1.9, cy - 0.5), (cx, cy + 1.05), (cx + 1.9, cy - 0.5)])
    pl.strokes(arcs, 'sd', 0.42)
    sheen = Polygon(ellipse((183.0, 99.0), 10.5, 15.5, -18, 28)).intersection(gB.buffer(-1.6))
    pl.strokes(hatch(sheen, -50, 1.25, inset=0.3), 'sk', 0.36)
    # breast feather texture, sparse, on the lower curve
    br = []
    rr = random.Random(3)
    for jj in range(5):
        for ii in range(7):
            cx = 128.0 + ii * 9.0 + (jj % 2) * 4.5 + rr.uniform(-1, 1); cy = 128.0 + jj * 4.6
            if gB.buffer(-3.0).contains(Point(cx, cy)) and cy > 118:
                br.append(crs([(cx - 2.6, cy - 0.8), (cx, cy + 1.0), (cx + 2.6, cy - 0.8)], 3))
    pl.strokes(br, 'sd', 0.4)
    tone(pl, gB, rings=4, spacing=0.92, start=1.35)
    # legs: short red legs, scaled tarsus, three toes forward and one back
    pl.body([(141.6, 148.0), (146.0, 148.0), (146.2, 158.0), (146.8, 167.6), (142.6, 167.6), (142.0, 158.0)], 'st', 0.55, 1.1, halo=0.9)
    pl.strokes([[(142.0, 155.6), (146.2, 155.6)], [(142.1, 159.2), (146.3, 159.2)], [(142.2, 162.8), (146.5, 162.8)], [(142.4, 166.0), (146.7, 166.0)]], 'sk', 0.4)
    toes = [taper([(145.0, 167.0), (153.0, 168.4), (160.4, 169.6)], (2.5, 0.95), step=0.5), taper([(145.0, 167.6), (151.0, 171.0), (156.2, 173.2)], (2.3, 0.9), step=0.5),
            taper([(144.4, 167.4), (138.0, 169.2), (133.0, 170.0)], (2.1, 0.85), step=0.5)]
    pl.add('st', [Sub(clean(t_, 0.06)[0], True, 'poly') for t_ in toes], 0.55)
    pl.fills([taper([(160.4, 169.6), (162.2, 170.6)], (0.85, 0.15), smooth=False), taper([(156.2, 173.2), (157.6, 174.4)], (0.85, 0.15), smooth=False),
              taper([(133.0, 170.0), (131.2, 170.6)], (0.75, 0.15), smooth=False)], 'sf')
    # folded wing along the body: coverts, the two black bars, primaries over the tail
    wing = [(161.0, 92.4), (150.0, 90.6), (132.0, 95.0), (110.0, 101.6), (88.0, 110.6), (68.0, 119.2), (54.6, 125.8),
            (66.0, 129.8), (86.0, 131.8), (108.0, 131.6), (128.0, 128.8), (146.0, 121.8), (157.8, 111.0), (162.4, 101.0)]
    gW = pl.body(wing, 'sb', 0.7, 1.68, halo=1.4)
    cov = []
    for jj in range(3):
        for ii in range(4):
            cx = 154.0 - ii * 7.0 - jj * 3.4; cy = 101.0 + jj * 6.2 + ii * 1.2
            if gW.buffer(-2.4).contains(Point(cx, cy)) and cx > 128:
                cov.append(crs([(cx + 3.0, cy - 1.4), (cx + 1.3, cy + 1.1), (cx - 1.5, cy + 1.2), (cx - 3.0, cy - 0.6)], 4))
    pl.strokes(cov, 'sk', 0.45)
    bars = []
    for (x0, x1) in ((114.0, 121.6), (97.0, 104.6)):
        bar = Polygon([(x0 + 6, 94), (x1 + 6, 94), (x1 - 6, 136), (x0 - 6, 136)]).intersection(gW.buffer(-1.0))
        bars.append(list(bar.exterior.coords)[:-1])
    pl.fills(bars, 'sf', tol=0.06)
    fe = []
    for k in range(4):
        a = (92.0 - k * 7.4, 114.0 + k * 3.0); b = (56.6 + k * 0.6, 126.0 - k * 0.1)
        fe.append(crs([a, add(lerp2(a, b, 0.5), (0, 1.4)), b], 6))
    pl.strokes(clip_lines(fe, gW, 1.0), 'sk', 0.5)
    tone(pl, gW, rings=3, spacing=0.9, start=1.25)
    # head: bill with white cere, orange eye with a pale orbital ring
    bill = [(188.6, 64.2), (194.0, 65.4), (199.6, 67.4), (203.6, 70.0), (203.2, 71.6), (198.4, 70.8), (192.0, 70.4), (188.6, 69.6)]
    pl.body(bill, 'sf', 0.5, 0.9, halo=0.0)
    cere = [(188.6, 63.4), (191.6, 61.0), (196.0, 62.2), (197.6, 65.2), (194.0, 66.4), (189.6, 66.2)]
    pl.body(cere, 'sb', 0.5, 0.9, halo=0.6)
    pl.body(ellipse((177.0, 63.0), 4.1, 4.1, 0, 20), 'sb', 0.55, 1.1, halo=0.0)
    pl.body(ellipse((177.4, 63.0), 2.8, 2.8, 0, 16), 'st', 0.5, 0.8, halo=0.0)
    pl.fills([ellipse((177.7, 63.0), 1.45, 1.45, 0, 12)], 'sf')
    pl.dots([(176.8, 62.0)], 'sw', 0.8)

    pl.mark(1, (113.0, 116.0), (82.0, 84.0))
    pl.fit(186)
    return pl

SPECIMENS = {'termite': termite, 'cockroach': cockroach, 'ant': ant, 'bedbug': bedbug, 'mosquito': mosquito, 'fly': fly, 'wasp': wasp, 'rat': rat, 'gecko': gecko, 'snake': snake, 'pigeon': pigeon}
