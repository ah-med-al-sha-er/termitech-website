import math, random, json
from geo import f, cr_path, cr_points
INK = '#17140F'; RED = '#CE1619'; DET = '#6E685F'
W, H = 600, 680
rnd = random.Random(1996)

PLANKS = [(0, 196), (198, 402), (404, W)]
SPACING = 13
KNOTS = [(96, 170, 16), (300, 470, 20), (520, 250, 13), (122, 560, 11)]

def grain_x(x0, y, plank_idx, li):
    a = plank_idx * 1.7 + li * 0.13
    dx = 2.4 * math.sin(y / H * 2 * math.pi * 1.1 + a) + 1.2 * math.sin(y / H * 2 * math.pi * 2.7 + a * 1.9)
    for kx, ky, R in KNOTS:
        d = x0 - kx
        if abs(d) > R * 7:
            continue
        s = 1 if d >= 0 else -1
        amp = R * 1.25 * math.exp(-abs(d) / (R * 2.4))
        dx += s * amp * math.exp(-((y - ky) / (R * 2.6)) ** 2)
    return x0 + dx

def build_lines():
    lines = []  # (plank, idx, [(x,y)...])
    for p, (a, b) in enumerate(PLANKS):
        n = int((b - a - 8) / SPACING)
        off = a + (b - a - (n - 1) * SPACING) / 2
        for i in range(n):
            x0 = off + i * SPACING
            pts = [(grain_x(x0, y, p, i), y) for y in range(-20, H + 41, 34)]
            pts = [(min(max(x, a + 2), b - 2), y) for x, y in pts]
            lines.append((p, i, x0, pts))
    return lines

LINES = build_lines()

def knots_svg(stroke, width, opacity):
    out = []
    for kx, ky, R in KNOTS:
        for k, s in enumerate((1.0, 0.72, 0.46, 0.22)):
            out.append(f'<ellipse cx="{kx}" cy="{ky}" rx="{f(R * 0.62 * s + 1)}" ry="{f(R * 1.5 * s + 1)}"/>')
    return f'<g stroke="{stroke}" stroke-width="{width}" stroke-opacity="{opacity}" fill="none">' + ''.join(out) + '</g>'

def grain_svg(stroke, width, opacity, cls):
    d = ''.join(cr_path([(round(x), y) for x, y in pts]) for (_, _, _, pts) in LINES)
    return f'<path class="{cls}" d="{d}" stroke="{stroke}" stroke-width="{width}" stroke-opacity="{opacity}" fill="none"/>'

def seams_svg(stroke, width):
    out = []
    for (a, b) in PLANKS[1:]:
        out.append(f'M{a - 1} 0V{H}')
    return f'<path d="{"".join(out)}" stroke="{stroke}" stroke-width="{width}"/>'

def x_on(line_pts, y):
    for (x1, y1), (x2, y2) in zip(line_pts, line_pts[1:]):
        if y1 <= y <= y2:
            t = (y - y1) / (y2 - y1)
            return x1 + (x2 - x1) * t
    return line_pts[-1][0]

# ── galleries: chambers between adjacent grain lines in a few activity clusters
CLUSTERS = [(250, 250, 120, 150), (350, 520, 120, 120), (480, 140, 90, 100), (120, 380, 90, 120), (150, 610, 70, 60)]
def chambers():
    out, boxes = [], []
    by_plank = {}
    for (p, i, x0, pts) in LINES:
        by_plank.setdefault(p, []).append((i, x0, pts))
    for (cx, cy, rx, ry) in CLUSTERS:
        for p, lst in by_plank.items():
            for (i, x0, pts), (j, x1, pts2) in zip(lst, lst[1:]):
                mid = (x0 + x1) / 2
                if abs(mid - cx) > rx:
                    continue
                if rnd.random() < 0.28:
                    continue
                span = ry * math.sqrt(max(0, 1 - ((mid - cx) / rx) ** 2))
                if span < 24:
                    continue
                y1 = cy - span * rnd.uniform(0.55, 1.0)
                y2 = cy + span * rnd.uniform(0.55, 1.0)
                # split into 1–2 chambers
                cuts = [y1, y2] if rnd.random() < 0.5 else [y1, (y1 + y2) / 2 - 6, (y1 + y2) / 2 + 6, y2]
                for a, b in zip(cuts[0::2], cuts[1::2]):
                    if b - a < 18:
                        continue
                    left, right = [], []
                    steps = max(4, int((b - a) / 15))
                    for k in range(steps + 1):
                        y = a + (b - a) * k / steps
                        t = (y - a) / (b - a)
                        taper = math.sin(math.pi * t) ** 0.32
                        xl = x_on(pts, y); xr = x_on(pts2, y)
                        w = (xr - xl) / 2 - 1.4
                        m = (xl + xr) / 2
                        left.append((m - w * taper, y)); right.append((m + w * taper, y))
                    shape = left + list(reversed(right))
                    out.append(cr_path(shape, closed=True))
                    boxes.append([round(min(x for x, _ in shape)), round(a), round(max(x for x, _ in shape)), round(b)])
    return out, boxes

def termite_symbol():
    return ('<symbol id="hero-t" viewBox="-8 -13 16 26" overflow="visible">'
            f'<g stroke="{INK}" stroke-width="1" stroke-linecap="round" fill="none"><path d="M-1.6 -4.6 L-5 -6.6 M1.6 -4.6 L5 -6.6 M-1.8 -1.2 L-5.6 -1.6 M1.8 -1.2 L5.6 -1.6 M-1.8 1.4 L-5 4.6 M1.8 1.4 L5 4.6 M-1.3 -9.4 L-3.2 -12.6 M1.3 -9.4 L3.2 -12.6"/></g>'
            f'<ellipse cx="0" cy="-7.8" rx="2.5" ry="2.3" fill="#EEE9E0" stroke="{INK}" stroke-width="1"/>'
            f'<ellipse cx="0" cy="-3.2" rx="2" ry="2" fill="#fff" stroke="{INK}" stroke-width="1"/>'
            f'<ellipse cx="0" cy="3.6" rx="3" ry="5.4" fill="#fff" stroke="{INK}" stroke-width="1"/>'
            '</symbol>')

def svgwrap(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" '
            f'preserveAspectRatio="xMidYMid slice" fill="none" stroke-linecap="round" stroke-linejoin="round"><title>{title}</title>{body}</svg>')

def surface():
    g = [f'<rect width="{W}" height="{H}" fill="#FBF9F5"/>',
         grain_svg(INK, 1, 0.32, 'grain'), knots_svg(INK, 1, 0.42), seams_svg(INK, 1.3)]
    return svgwrap(''.join(g), 'Timber surface')

def beneath():
    ch, boxes = chambers()
    g = [f'<rect width="{W}" height="{H}" fill="#F1EBE2"/>',
         grain_svg(DET, 1, 0.45, 'grain'), knots_svg(DET, 1, 0.5), seams_svg(INK, 1.3),
         f'<path d="{"".join(ch)}" fill="#F6D3D1" stroke="{RED}" stroke-width="1.2"/>',
         termite_symbol()]
    # place termites inside some chambers, along the grain
    uses = []
    for (x1, y1, x2, y2) in boxes:
        if y2 - y1 < 28 or rnd.random() < 0.35:
            continue
        n = 1 if y2 - y1 < 60 else 2
        for k in range(n):
            cx = (x1 + x2) / 2
            cy = y1 + (y2 - y1) * (k + 1) / (n + 1)
            rot = (0 if rnd.random() < 0.5 else 180) + rnd.uniform(-10, 10)
            uses.append(f'<use href="#hero-t" xlink:href="#hero-t" x="-8" y="-13" width="16" height="26" transform="translate({f(cx)} {f(cy)}) rotate({f(rot)})"/>')
    g.append(''.join(uses))
    return svgwrap(''.join(g), 'Termite galleries beneath the surface'), boxes

if __name__ == '__main__':
    open('out/hero-surface.svg', 'w').write(surface())
    b, boxes = beneath()
    open('out/hero-beneath.svg', 'w').write(b)
    json.dump(boxes, open('out/hero-boxes.json', 'w'))
    print(len(boxes), 'chambers')
