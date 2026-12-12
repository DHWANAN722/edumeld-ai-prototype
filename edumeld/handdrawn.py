"""Hand-drawn style tomatoes (messy marker look) as SVG, matching the Ketchup logo."""
import math
import random

RED, RED_DK, LINE = "#D6352E", "#8E1A16", "#5C0E0C"
GREEN, GREEN_DK, GREEN_HI = "#3E9A3A", "#1E5A20", "#62B04C"
INK = "#2A120A"


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _pts(points):
    return " ".join(f"{_f(x)},{_f(y)}" for x, y in points)


def _line(points, color, width, opacity=1, extra=""):
    return (f'<polyline points="{_pts(points)}" fill="none" stroke="{color}" stroke-width="{_f(width)}" '
            f'stroke-linecap="round" stroke-linejoin="round"{f" opacity={chr(34)}{opacity}{chr(34)}" if opacity != 1 else ""}{extra}/>')


def _blob(rnd, cx, cy, rx, ry, wob, start=0, sweep=360, step=10, dip=0):
    out = []
    for d in range(0, sweep + 1, step):
        a = math.radians(start + d)
        k = 1 + rnd.uniform(-wob, wob)
        y = cy + math.sin(a) * ry * k
        x = cx + math.cos(a) * rx * k
        if dip and math.sin(a) < -0.85:      # little dent at the top of a tomato
            y += dip * (-math.sin(a) - 0.85) / 0.15
        out.append((x, y))
    return out


def _wob(rnd, pts, a):
    return [(x + rnd.uniform(-a, a), y + rnd.uniform(-a, a)) for x, y in pts]


def tomato(kind="baby", seed=None):
    """kind: dad (mustache, cross brows), mom (bow, lashes), baby, plain (no face)."""
    rnd = random.Random(seed if seed is not None else {"dad": 3, "mom": 5, "baby": 8, "plain": 11}.get(kind, 1))
    cx, cy, rx, ry = 50, 59, 38, 35
    s = []
    # scribbled shadow
    for i in range(3):
        y = 96 + i * 1.3
        s.append(_line(_wob(rnd, [(24 + i * 4, y), (50, y + .6), (76 - i * 4, y)], .6), "#000", 2, .14))
    body = _blob(rnd, cx, cy, rx, ry, .018, dip=4)
    s.append(f'<polygon points="{_pts([(x + .9, y - .7) for x, y in body])}" fill="{RED}"/>')
    # marker hatching on the lower right
    for i in range(7):
        a = math.radians(20 + i * 13)
        r = rnd.uniform(.72, .88)
        x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
        ln = rnd.uniform(7, 11)
        s.append(_line([(x - ln * .55, y + ln * .2), (x + ln * .45, y - ln * .25)], RED_DK, 1.7, .55))
    # shine: one wobbly arc and a dot
    arc = [(cx + math.cos(math.radians(d)) * rx * .74, cy + math.sin(math.radians(d)) * ry * .74) for d in range(168, 236, 9)]
    s.append(_line(_wob(rnd, arc, .5), "#FFE9E2", 3.2, .9))
    a = math.radians(154)
    s.append(_line([(cx + math.cos(a) * rx * .74, cy + math.sin(a) * ry * .74), (cx + math.cos(a) * rx * .74 + .4, cy + math.sin(a) * ry * .74 - .8)], "#FFE9E2", 3.2, .9))
    # outline drawn twice, never quite closing
    for p in range(2):
        st = rnd.uniform(0, 360)
        s.append(_line(_blob(rnd, cx, cy, rx + p * .6, ry + p * .4, .012, start=st, sweep=345, step=9, dip=4), LINE, 1.9 - p * .5))
    # face
    if kind != "plain":
        eyes = []
        for ex in (39, 61):
            e = _blob(rnd, ex, 55, 5.2, 6.6, .05, step=30)
            eyes.append(f'<polygon points="{_pts(e)}" fill="#fff" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>')
        for ex in (40, 62):
            eyes.append(f'<circle class="pup" cx="{ex + rnd.uniform(-.3, .3):.1f}" cy="56" r="3.1" fill="{INK}"/>')
            eyes.append(f'<circle cx="{ex + 1.1:.1f}" cy="54.4" r="1" fill="#fff"/>')
        s.append('<g class="eyes">' + "".join(eyes) + "</g>")
        for chx in (29, 71):   # scribbled cheeks
            loop = _blob(rnd, chx, 65, 4.4, 2.6, .12, step=40, sweep=700)
            s.append(_line(loop, "#FF8FA0", 1.6, .75))
        if kind == "dad":
            m = _wob(rnd, [(37, 67), (42, 63.5), (49, 65.5), (50, 64.5), (51, 65.5), (58, 63.5), (63, 67), (57, 69), (50, 67.5), (43, 69)], .5)
            s.append(f'<polygon points="{_pts(m)}" fill="#3B1A0E" stroke="#3B1A0E" stroke-width="1.4" stroke-linejoin="round"/>')
            s.append(_line(_wob(rnd, [(32, 41), (37, 42.5), (43, 44.5)], .4), INK, 3))
            s.append(_line(_wob(rnd, [(68, 41), (63, 42.5), (57, 44.5)], .4), INK, 3))
            s.append(_line(_wob(rnd, [(44, 73.5), (50, 75.5), (56, 73.5)], .3), INK, 2.4))
        elif kind == "mom":
            bow = []
            for side in (-1, 1):
                loop = _blob(rnd, 74 + side * 6.5, 30 - side * 1.5, 6.5, 4.6, .08, step=30)
                bow.append(f'<polygon points="{_pts(loop)}" fill="#FF5FA2" stroke="#9E1452" stroke-width="1.5" stroke-linejoin="round"/>')
            bow.append(f'<circle cx="74" cy="30" r="3" fill="#9E1452"/>')
            for ex in (39, 61):
                for dx in (-4, 0, 4):
                    s.append(_line([(ex + dx * .9, 48.6), (ex + dx * 1.3, 45.8)], INK, 1.3))
            mo = _wob(rnd, [(42, 66), (46, 71), (50, 72.5), (54, 71), (58, 66)], .4)
            s.append(f'<polygon points="{_pts(mo)}" fill="#7A1A10" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
        else:
            s.append(_line(_wob(rnd, [(44, 66.5), (47, 70), (50, 71), (53, 70), (56, 66.5)], .35), INK, 2.5))
    # sepals ("horns"): pointy leaves, coloured past the lines
    top = (50, 25)
    for tx, ty in [(-25, 9), (-14, 16), (1, 18), (15, 15), (25, 7)]:
        tip = (top[0] + tx * rnd.uniform(.9, 1.1), top[1] + ty * rnd.uniform(.9, 1.1))
        ang = math.atan2(tip[1] - top[1], tip[0] - top[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        L = math.hypot(tip[0] - top[0], tip[1] - top[1])
        w = 3.4
        mid = (top[0] + (tip[0] - top[0]) * .45, top[1] + (tip[1] - top[1]) * .45)
        leaf = [(top[0] + nx * 1.5, top[1] + ny * 1.5), (mid[0] + nx * w, mid[1] + ny * w), tip,
                (mid[0] - nx * w, mid[1] - ny * w), (top[0] - nx * 1.5, top[1] - ny * 1.5)]
        s.append(f'<polygon points="{_pts([(x + .8, y + .6) for x, y in leaf])}" fill="{GREEN}"/>')
        for k in range(2):
            t = .3 + k * .3
            p = (top[0] + (tip[0] - top[0]) * t, top[1] + (tip[1] - top[1]) * t)
            s.append(_line([(p[0] + nx * (w + 1.5), p[1] + ny * (w + 1.5)), (p[0] - nx * (w + 1.2), p[1] - ny * (w + 1.2))], GREEN_HI, 2, .6))
        s.append(f'<polygon points="{_pts(_wob(rnd, leaf, .35))}" fill="none" stroke="{GREEN_DK}" stroke-width="1.5" stroke-linejoin="round"/>')
        s.append(_line([top, (top[0] + (tip[0] - top[0]) * .8, top[1] + (tip[1] - top[1]) * .8)], GREEN_DK, .8, .8))
    # stem and the little circle on top
    stem = _wob(rnd, [(47.5, 25), (46.5, 17), (48.5, 9.5), (53, 9), (53.5, 15), (52.8, 25)], .4)
    s.append(f'<polygon points="{_pts(stem)}" fill="#5E8E34" stroke="{GREEN_DK}" stroke-width="1.5" stroke-linejoin="round"/>')
    for yy in (13, 17, 21):
        s.append(_line([(47.2, yy + 1), (53.2, yy - .6)], GREEN_DK, 1, .6))
    c = _blob(rnd, 50, 24.5, 5.6, 4.4, .07, step=30)
    s.append(f'<polygon points="{_pts(c)}" fill="#4C8E36" stroke="{GREEN_DK}" stroke-width="1.5" stroke-linejoin="round"/>')
    s.append(_line([(47.5, 23), (50, 22)], "#A6D98A", 1.3, .9))
    if kind == "mom":
        s += bow
    return '<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">' + "".join(s) + "</svg>"


def inner(svg):
    return svg.split(">", 1)[1].rsplit("</svg>", 1)[0]


def mini(x, y, r, seed=1):
    """A small hand-drawn tomato with a face, centred at (x, y) with body radius r, for sticker sheets."""
    k = r / 37
    return f'<g transform="translate({_f(x)} {_f(y)}) scale({k:.3f}) translate(-50 -59)">{inner(tomato("baby", seed))}</g>'


def splat(seed=21):
    rnd = random.Random(seed)
    pts = []
    for d in range(0, 361, 12):
        a = math.radians(d)
        r = rnd.uniform(.85, 1.05) if d % 24 else rnd.uniform(1.12, 1.28)
        pts.append((100 + math.cos(a) * 74 * r, 50 + math.sin(a) * 23 * r))
    s = [f'<polygon points="{_pts([(x + 1, y - .8) for x, y in pts])}" fill="#D0241B"/>']
    for p in range(2):
        st = rnd.uniform(0, 360)
        seg = [pts[(i + int(st / 12)) % len(pts)] for i in range(len(pts) - 2)]
        s.append(_line(_wob(rnd, seg, .8), LINE, 2 - p * .6))
    for cx, cy, r in [(12, 26, 5), (188, 30, 4), (160, 14, 3), (40, 12, 2.6), (128, 74, 3)]:
        d = _blob(rnd, cx, cy, r, r, .15, step=45)
        s.append(f'<polygon points="{_pts(d)}" fill="#D0241B" stroke="{LINE}" stroke-width="1.2"/>')
    s.append(_line(_wob(rnd, [(64, 48), (72, 46), (82, 47)], .5), "#FFE9E2", 3, .7))
    s.append(_line(_wob(rnd, [(90, 40), (96, 47), (103, 39)], .4), GREEN, 4))
    s.append(_line(_wob(rnd, [(90, 40), (96, 47), (103, 39)], .4), GREEN_DK, 1.4))
    return '<svg viewBox="0 0 200 80" xmlns="http://www.w3.org/2000/svg">' + "".join(s) + "</svg>"
