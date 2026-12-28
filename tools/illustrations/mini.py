"""Small termite worker (head toward -y), shared by the construction diagrams and the hero.
All geometry in local units; ~26 units from antenna tips to abdomen tip.

At about 18 px it has to read as a termite, not an ant: a round head, straight beaded antennae and a
broad waist (the thorax meets the abdomen at almost its full width, with no pinch)."""
import math
from lib import *

# Body parts are capsules: centre line (two points) and radius. The hero strokes them with round caps;
# the diagrams draw their outlines. The thorax (pronotum, then the wider meso/metanotum) overlaps the front
# of the abdomen, so the body widens steadily from the neck and the waist stays broad.
HEAD = ((0.0, -8.3), (0.0, -8.0), 3.1)
THORAX = [((0.0, -5.0), (0.0, -4.0), 2.45),
          ((0.0, -2.6), (0.0, -1.6), 3.0)]
ABDOMEN = ((0.0, 2.1), (0.0, 6.9), 3.7)
BANDS = (3.5, 5.7, 7.9)          # abdomen segment lines (y)
WAIST = (0.0, -0.6)              # head and thorax bend about this point
ANT = ((1.5, -10.4), (3.7, -16.5))   # straight antenna, right side: base on the front of the head, tip

# leg joints (right side): coxa, knee, tip
LEGS_R = [((1.6, -4.5), (4.3, -5.6), (5.4, -8.6)),
          ((1.9, -2.9), (4.9, -2.6), (6.4, -0.5)),
          ((1.8, -1.3), (4.6, 1.1), (5.6, 4.8))]


def half_width(cap, y):
    """Half-width of a vertical capsule at height y."""
    (_, y0), (_, y1), r = cap
    d = max(0.0, y0 - y, y - y1)
    return math.sqrt(max(0.0, r * r - d * d))


def capsule_pts(cap, n=8):
    """Outline of a capsule as points (a half circle round each end)."""
    a, b, r = cap
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = []
    for c, start in ((b, ang - math.pi / 2), (a, ang + math.pi / 2)):
        for k in range(n + 1):
            t = start + math.pi * k / n
            pts.append((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    return pts


def geom(pose=None):
    """pose: dict with 'legs' (6 angle offsets in degrees: R0,R1,R2,L0,L1,L2), 'ant' (2 angle offsets),
    'bend' (degrees, head+thorax relative to the abdomen)."""
    pose = pose or {}
    lo = pose.get('legs', [0] * 6)
    ao = pose.get('ant', [0, 0])
    bend = pose.get('bend', 0.0)
    def B(p):      # bend the front half about the waist
        return rot(p, bend, WAIST) if p[1] < WAIST[1] else p
    g = {'legs': [], 'ant': [], 'seg': []}
    for side in (1, -1):
        for i, (c, k, t) in enumerate(LEGS_R):
            off = lo[i if side > 0 else 3 + i] * side
            cw = (c[0] * side, c[1]); kw = rot((k[0] * side, k[1]), off, cw); tw = rot((t[0] * side, t[1]), off * 1.15, cw)
            mid = lerp2(kw, tw, 0.55)          # a gentle bend at the tarsus
            g['legs'].append([B(cw), B(kw), B(mid), B(tw)] if i == 0 else [cw, kw, mid, tw])
    for side, a_off in ((1, ao[0]), (-1, ao[1])):
        base = (ANT[0][0] * side, ANT[0][1])
        tip = rot((ANT[1][0] * side, ANT[1][1]), a_off * side, base)
        g['ant'].append([B(base), B(tip)])
    g['head'] = [B(p) for p in capsule_pts(HEAD)]
    thorax = unary_union([Polygon(capsule_pts(c)) for c in THORAX]).simplify(0.02)
    g['thorax'] = [B(p) for p in list(thorax.exterior.coords)[:-1]]
    g['abd'] = capsule_pts(ABDOMEN)
    for y in BANDS:
        hw = half_width(ABDOMEN, y) - 0.75
        g['seg'].append([(-hw, y), (0.0, y + 0.45), (hw, y)])
    return g
