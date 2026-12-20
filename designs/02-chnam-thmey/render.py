#!/usr/bin/env python3
"""Render script for 02-chnam-thmey (bright festive Khmer countryside, Amazfit Bip 6).

Draws at 4x supersample, then downsamples to:
  background.png  (390 x 450, illustration plate only, no data, no icons, no RUN button)
  mockup.png      (390 x 450, + time, date, battery, steps progress, RUN button)
  preview@2x.png  (780 x 900)
  assets/bip6.s/  (background.png, ic-battery.png, ic-steps.png, btn-run.png)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
S = 4
W, H = 390, 450
CW, CH = W * S, H * S

# ----------------------------------------------------------------------------
# Palette (RGB)
# ----------------------------------------------------------------------------
SKY_TOP = (67, 176, 206)
SKY_BOT = (190, 238, 235)
SUN_CENTER = (255, 253, 240)
SUN_EDGE = (255, 234, 178)

INK = (11, 63, 74)            # time + date on cream / gold
INK_DATA = (14, 75, 74)       # battery + steps values on cream panel
INK_GREEN = (31, 107, 74)     # progress percent
ICON_TEAL = (18, 82, 76)      # glyph assets

RIBBON_GOLD = (246, 196, 69)
RIBBON_GOLD_DARK = (214, 158, 42)
RIBBON_GOLD_HI = (255, 227, 145)
RIBBON_RED = (200, 62, 44)
RIBBON_RED_DARK = (166, 44, 31)
CREAM = (255, 247, 226)

PANEL_HI = (255, 251, 240)
PANEL_LO = (251, 235, 204)
PANEL_EDGE = (35, 107, 78)
GOLD_LINE = (224, 169, 66)

PROGRESS = (35, 122, 75)
WELL = (234, 243, 223)
TRACK_EDGE = (43, 122, 88)

BUTTON_RED = (191, 56, 35)
BUTTON_DARK = (146, 38, 24)
BUTTON_HI = (222, 90, 62)
BUTTON_TEXT = (255, 246, 226)

FONT_DISPLAY = "/usr/share/fonts/opentype/urw-base35/URWBookman-Demi.otf"
FONT_DATA = "/usr/share/fonts/opentype/urw-base35/P052-Bold.otf"

FLAG_COLORS = [
    (216, 67, 44), (246, 196, 69), (47, 167, 163),
    (242, 138, 160), (255, 246, 220), (78, 174, 91),
]

# ----------------------------------------------------------------------------
# Geometry helpers (base 390 x 450 units)
# ----------------------------------------------------------------------------
def to_px(pts):
    return [(x * S, y * S) for x, y in pts]


def cubic(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def quad(p0, p1, p2, n=20):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        out.append((mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0],
                    mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]))
    return out


def move(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def rotate(pts, deg, cx=0.0, cy=0.0):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def ribbon(centerline, widths):
    left, right = [], []
    n = len(centerline)
    for i, (x, y) in enumerate(centerline):
        if i == 0:
            dx, dy = centerline[1][0] - x, centerline[1][1] - y
        elif i == n - 1:
            dx, dy = x - centerline[i - 1][0], y - centerline[i - 1][1]
        else:
            dx, dy = centerline[i + 1][0] - centerline[i - 1][0], centerline[i + 1][1] - centerline[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = widths[i]
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def ellipse_pts(cx, cy, rx, ry, ang=0.0, n=26):
    pts = []
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def leaf_poly(base, ang_deg, length, half_w, bend=0.22, n=24):
    cl = quad((0.0, 0.0), (length * 0.5, -bend * length), (length, 0.0), n)
    ws = [half_w * (math.sin(math.pi * (i / n) ** 0.75)) ** 0.9 for i in range(n + 1)]
    pts = rotate(ribbon(cl, ws), ang_deg)
    return move(pts, base[0], base[1])


# ----------------------------------------------------------------------------
# Drawing helpers: white-on-mask (m*) and direct RGB (f*)
# ----------------------------------------------------------------------------
def new_mask():
    return Image.new("L", (CW, CH), 0)


def mpoly(d, pts, fill=255):
    d.polygon(to_px(pts), fill=fill)


def mline(d, pts, width, fill=255, closed=False, round_caps=True):
    p = to_px(pts)
    if closed and p:
        p = p + [p[0]]
    wpx = max(1, int(round(width * S)))
    d.line(p, fill=fill, width=wpx, joint="curve")
    if round_caps and p:
        r = wpx / 2.0
        for x, y in (p[0], p[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def mdot(d, x, y, r, fill=255):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)


def mell(d, cx, cy, rx, ry, fill=255, outline=None, width=1.0):
    box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
    if outline is None:
        d.ellipse(box, fill=fill)
    else:
        d.ellipse(box, outline=fill, width=max(1, int(round(width * S))))


def fp(d, pts, fill):
    d.polygon(to_px(pts), fill=fill)


def fl(d, pts, width, fill, closed=False, round_caps=True):
    p = to_px(pts)
    if closed and p:
        p = p + [p[0]]
    wpx = max(1, int(round(width * S)))
    d.line(p, fill=fill, width=wpx, joint="curve")
    if round_caps and p:
        r = wpx / 2.0
        for x, y in (p[0], p[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def fe(d, cx, cy, rx, ry, fill):
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill)


def fring(d, cx, cy, r, width, fill):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
              outline=fill, width=max(1, int(round(width * S))))


def composite_color(canvas, mask, rgb, alpha=255):
    if alpha < 255:
        mask = mask.point(lambda v: v * alpha // 255)
    canvas.paste(Image.new("RGB", (CW, CH), rgb), (0, 0), mask)


def vgrad_img(w_px, h_px, c_top, c_bot):
    col = Image.new("RGB", (1, h_px))
    cp = col.load()
    for yy in range(h_px):
        t = yy / max(1, h_px - 1)
        cp[0, yy] = tuple(int(round(c_top[i] + (c_bot[i] - c_top[i]) * t)) for i in range(3))
    return col.resize((w_px, h_px))


# ----------------------------------------------------------------------------
# Sky, sun, clouds, bunting, kites, ribbon
# ----------------------------------------------------------------------------
def build_sky_field():
    small = Image.new("RGB", (W, H))
    px = small.load()
    for y in range(H):
        t = min(1.0, y / 212.0) ** 1.08
        for x in range(W):
            r = SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t
            g = SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t
            b = SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t
            d = math.hypot((x - 195) / 175.0, (y - 98) / 115.0)
            gl = max(0.0, 1.0 - d)
            gl = gl * gl * 0.22
            r += (255 - r) * gl
            g += (250 - g) * gl * 0.9
            b += (205 - b) * gl * 0.7
            px[x, y] = (int(min(255, r)), int(min(255, g)), int(min(255, b)))
    return small.resize((CW, CH), Image.BICUBIC).convert("RGB")


def draw_sun(canvas):
    cx, cy, rx, ry = 195.0, 98.0, 148.0, 64.0
    glow = new_mask()
    gd = ImageDraw.Draw(glow)
    mell(gd, cx, cy, rx + 7, ry + 7)
    glow = glow.filter(ImageFilter.GaussianBlur(7 * S)).point(lambda v: int(v * 0.55))
    composite_color(canvas, glow, (255, 244, 204), alpha=255)

    sw, sh = int(2 * rx), int(2 * ry)
    grad = Image.new("RGB", (sw, sh))
    gp = grad.load()
    for yy in range(sh):
        for xx in range(sw):
            d = math.hypot((xx - sw / 2) / (sw / 2), (yy - sh / 2) / (sh / 2))
            f = min(1.0, d) ** 1.35
            gp[xx, yy] = (255, int(253 - 19 * f), int(240 - 62 * f))
    grad = grad.resize((sw * S, sh * S), Image.BICUBIC)
    sm = new_mask()
    sd = ImageDraw.Draw(sm)
    mell(sd, cx, cy, rx, ry)
    x0, y0 = int((cx - rx) * S), int((cy - ry) * S)
    canvas.paste(grad, (x0, y0), sm.crop((x0, y0, x0 + sw * S, y0 + sh * S)))

    ring = new_mask()
    rd = ImageDraw.Draw(ring)
    mell(rd, cx, cy, rx - 1.2, ry - 1.2, fill=None, outline=255, width=1.2)
    composite_color(canvas, ring, (255, 245, 210), alpha=110)


def draw_cloud(canvas, cx, cy, scale=1.0, alpha=240):
    puffs = [(-28, 5, 18, 11), (-10, -3, 21, 15), (12, -2, 22, 14),
             (33, 5, 16, 10), (-42, 7, 10, 7), (44, 8, 9, 6), (0, 8, 40, 9)]
    shadow = new_mask()
    sd = ImageDraw.Draw(shadow)
    for dx, dy, rx, ry in puffs:
        mell(sd, cx + dx * scale, cy + (dy + 2.6) * scale, rx * scale, ry * scale)
    shadow = shadow.filter(ImageFilter.GaussianBlur(1.2 * S)).point(lambda v: int(v * 0.55))
    composite_color(canvas, shadow, (168, 222, 226), alpha=255)

    m = new_mask()
    md = ImageDraw.Draw(m)
    for dx, dy, rx, ry in puffs:
        mell(md, cx + dx * scale, cy + dy * scale, rx * scale, ry * scale)
    composite_color(canvas, m, (255, 255, 255), alpha=alpha)


def draw_bunting(canvas):
    d = ImageDraw.Draw(canvas)
    p0, p1, p2 = (-10.0, 12.0), (195.0, 68.0), (400.0, 14.0)
    curve = quad(p0, p1, p2, 100)
    fl(d, curve, 1.8, (116, 74, 44))
    n = 16
    for i in range(n):
        t = 0.08 + i * (0.84 / (n - 1))
        mt = 1 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        dx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        dy = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        ang = math.atan2(dy, dx)
        bx, by = math.cos(ang) * 6.6, math.sin(ang) * 6.6
        length = 15.0 if i % 2 == 0 else 13.0
        sway = 2.0 * math.sin(i * 1.9)
        tri = [(x - bx, y - by), (x + bx, y + by), (x + sway, y + length)]
        fp(d, tri, FLAG_COLORS[i % len(FLAG_COLORS)])


def draw_kite(canvas, cx, cy, hw, hh, cols, tail_end, bow_cols):
    d = ImageDraw.Draw(canvas)
    top, bot = (cx, cy - hh), (cx, cy + hh)
    left, right = (cx - hw, cy), (cx + hw, cy)
    mid = (cx, cy)
    fp(d, [top, left, mid], cols[0])
    fp(d, [top, right, mid], cols[1])
    fp(d, [left, bot, mid], cols[2])
    fp(d, [right, bot, mid], cols[3])
    fl(d, [top, bot], 1.2, (116, 72, 42))
    fl(d, [left, right], 1.2, (116, 72, 42))
    ctrl = ((cx + tail_end[0]) / 2 + 9, (bot[1] + tail_end[1]) / 2 - 6)
    tail = quad(bot, ctrl, tail_end, 24)
    fl(d, tail, 1.3, (255, 246, 220))
    for t in (0.28, 0.55, 0.8):
        px_, py_ = tail[int(t * (len(tail) - 1))]
        fp(d, [(px_, py_), (px_ - 4.2, py_ - 3.0), (px_ + 3.0, py_ + 2.2)], bow_cols[0])
        fp(d, [(px_, py_), (px_ + 4.2, py_ - 3.0), (px_ - 3.0, py_ + 2.2)], bow_cols[1])


def draw_date_ribbon(canvas):
    d = ImageDraw.Draw(canvas)
    # red swallow tails behind the gold band
    for sx in (-1, 1):
        x_in = 195 + sx * 79
        x_out = 195 + sx * 98
        x_notch = 195 + sx * 90
        tail = [(x_in, 164.5), (x_out, 168.5), (x_notch, 174.5),
                (x_out, 181.5), (x_in, 186.0)]
        fp(d, tail, RIBBON_RED)
        fp(d, [(x_in, 164.5), (x_in + sx * 5, 164.8), (x_in + sx * 5, 185.4), (x_in, 186.0)], RIBBON_RED_DARK)
        fe(d, x_out - sx * 5.5, 174.5, 1.6, 1.6, CREAM)

    # gold band
    d.rounded_rectangle([116 * S, 161 * S, 274 * S, 188 * S], radius=10 * S, fill=RIBBON_GOLD)
    d.rounded_rectangle([118 * S, 162.6 * S, 272 * S, 165.0 * S], radius=2 * S, fill=RIBBON_GOLD_HI)
    d.rounded_rectangle([118 * S, 184.6 * S, 272 * S, 187.0 * S], radius=2 * S, fill=RIBBON_GOLD_DARK)
    # small end studs
    for sx in (124, 266):
        fe(d, sx, 174.5, 2.1, 2.1, CREAM)


# ----------------------------------------------------------------------------
# Landscape: hills, fields, path, palms, pagoda, cart, hat, rice
# ----------------------------------------------------------------------------
def fill_below(d, fn, color, bottom=455.0, step=5):
    pts = [(x, fn(x)) for x in range(-5, W + 6, step)]
    pts = pts + [(W + 5, bottom), (-5, bottom)]
    fp(d, pts, color)


def draw_landscape(canvas):
    d = ImageDraw.Draw(canvas)

    def hill_far(x):
        return 203.0 + 7 * math.sin(x * 0.018 + 0.6) + 4 * math.sin(x * 0.041 + 2.0)

    def hill_mid(x):
        return 215.0 + 6 * math.sin(x * 0.022 + 2.2) + 3 * math.sin(x * 0.055)

    def f1(x):
        return 226.0 + 5 * math.sin(x * 0.012 + 0.3) - 0.012 * x

    def f2(x):
        return 244.0 + 6 * math.sin(x * 0.014 + 1.4) - 0.02 * x

    def f3(x):
        return 268.0 + 7 * math.sin(x * 0.010 + 2.5) - 0.03 * x

    def f4(x):
        return 298.0 + 6 * math.sin(x * 0.013 + 0.8) - 0.04 * x

    fill_below(d, hill_far, (146, 214, 186))
    fill_below(d, hill_mid, (108, 194, 143))

    # distant tree puffs along the middle hill
    for tx, ty, r in [(18, 212, 7), (34, 210, 9), (52, 213, 7), (70, 208, 8), (92, 211, 7),
                      (148, 212, 8), (166, 214, 6), (250, 211, 7), (268, 209, 8), (286, 212, 6),
                      (372, 210, 8), (386, 213, 7)]:
        fe(d, tx, ty, r, r * 0.9, (74, 164, 122))
        fe(d, tx - r * 0.3, ty - r * 0.3, r * 0.55, r * 0.5, (95, 181, 133))

    fill_below(d, f1, (166, 217, 128))
    fill_below(d, f2, (132, 203, 113))
    fill_below(d, f3, (99, 189, 99))
    fill_below(d, f4, (73, 169, 86))

    # terrace embankment lines
    for fn, hi in ((f2, (218, 240, 190)), (f3, (204, 236, 176)), (f4, (186, 228, 163))):
        top = [(x, fn(x) - 1.2) for x in range(-5, W + 6, 6)]
        bot = [(x, fn(x) + 1.6) for x in range(-5, W + 6, 6)]
        fl(d, top, 1.4, hi)
        fl(d, bot, 1.2, (62, 142, 84))

    # far golden plot near pagoda
    gold_top = [(x, f2(x) + 3) for x in range(280, 396, 6)]
    gold_bot = [(x, f2(x) + 15) for x in range(396, 279, -6)]
    fp(d, gold_top + gold_bot, (232, 203, 95))
    for x in range(288, 386, 9):
        y = f2(x) + 8
        fl(d, [(x, y), (x + 3.5, y + 1.2)], 1.4, (201, 169, 70))

    # mid-left golden rice plot inside field 3
    g_top = [(x, f3(x) + 4) for x in range(-4, 128, 6)]
    g_bot = [(x, f3(x) + 25) for x in range(128, -5, -6)]
    fp(d, g_top + g_bot, (235, 205, 94))
    for x in range(4, 124, 9):
        for row, dy in enumerate((9, 14, 19)):
            y = f3(x) + dy + (row % 2) * 1.0
            fl(d, [(x + row * 2, y), (x + 3.0 + row * 2, y + 2.0)], 1.3, (206, 173, 68))
    # divider lines in gold plot
    fl(d, [(0, f3(0) + 4), (126, f3(126) + 4)], 1.2, (249, 230, 158))

    # water paddy centre-right inside field 3
    w_top = [(x, f3(x) + 8) for x in range(176, 276, 6)]
    w_bot = [(x, f3(x) + 31) for x in range(276, 175, -6)]
    fp(d, w_top + w_bot, (143, 221, 226))
    # pale sky reflection band near the far bank
    refl_top = [(x, f3(x) + 9) for x in range(180, 272, 6)]
    refl_bot = [(x, f3(x) + 16) for x in range(272, 179, -6)]
    fp(d, refl_top + refl_bot, (182, 238, 239))
    # seedling rows and soft ripples
    for row, dy in enumerate((13, 20, 27)):
        for j, x in enumerate(range(186 + row * 4, 268, 15)):
            y = f3(x) + dy
            for k in (-2.2, 0.0, 2.2):
                fl(d, [(x + k, y), (x + k * 1.4, y - 3.0)], 1.2, (58, 152, 90))
    for x in range(196, 260, 22):
        y = f3(x) + 11
        fl(d, [(x, y), (x + 10, y - 0.5)], 1.0, (205, 244, 244))

    # subtle crop rows in near field
    for rix in range(6):
        pts = [(x, f4(x) + 12 + rix * 11 - 0.035 * x) for x in range(-5, W + 6, 8)]
        if rix % 2 == 0:
            fl(d, pts, 1.2, (94, 188, 100))
        else:
            fl(d, pts, 1.1, (61, 152, 78))

    # path: cubic sweep from lower-left to pagoda steps
    p0, p1, p2, p3 = (-26.0, 398.0), (86.0, 352.0), (214.0, 330.0), (326.0, 268.0)
    cl = cubic(p0, p1, p2, p3, 64)
    ws = [max(3.2, 46.0 * (1 - i / 64.0) ** 1.08 + 2.2) for i in range(65)]
    fp(d, ribbon(cl, ws), (235, 198, 143))
    # edge highlights via offset polylines
    for side, col, w_, off in ((1, (249, 225, 182), 1.6, -1.0), (-1, (196, 148, 98), 1.5, 1.2)):
        edge = []
        for i, (x, y) in enumerate(cl):
            if i == 0:
                dx, dy = cl[1][0] - x, cl[1][1] - y
            elif i == len(cl) - 1:
                dx, dy = x - cl[i - 1][0], y - cl[i - 1][1]
            else:
                dx, dy = cl[i + 1][0] - cl[i - 1][0], cl[i + 1][1] - cl[i - 1][1]
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
            edge.append((x + side * nx * (ws[i] + off), y + side * ny * (ws[i] + off)))
        fl(d, edge, w_, col)
    # wheel ruts on path
    for frac in (-0.38, 0.36):
        rut = []
        for i, (x, y) in enumerate(cl):
            if i == 0:
                dx, dy = cl[1][0] - x, cl[1][1] - y
            elif i == len(cl) - 1:
                dx, dy = x - cl[i - 1][0], y - cl[i - 1][1]
            else:
                dx, dy = cl[i + 1][0] - cl[i - 1][0], cl[i + 1][1] - cl[i - 1][1]
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
            rut.append((x + nx * ws[i] * frac, y + ny * ws[i] * frac))
        fl(d, rut[:46], 1.1, (211, 168, 115))

    return f3, f4


def draw_palm(canvas, x, base_y, crown_y, frond_len, frond_w, trunk_w=6.2, lean=0.0):
    d = ImageDraw.Draw(canvas)
    cl = quad((x, base_y), (x + lean * 0.7, (base_y + crown_y) / 2), (x + lean, crown_y), 24)
    ws = [trunk_w / 2 * (1.0 - 0.42 * i / 24) + 0.45 for i in range(25)]
    fp(d, ribbon(cl, ws), (139, 101, 66))
    left = [(px - w * 0.55, py) for (px, py), w in zip(cl, ws)]
    fl(d, left, 1.2, (173, 131, 90))
    for i in range(3, 24, 3):
        px_, py_ = cl[i]
        w = ws[i]
        fl(d, [(px_ - w * 0.9, py_ - 1.4), (px_ + w * 0.9, py_ + 1.2)], 1.0, (111, 77, 48))

    cx, cy = cl[-1]

    def frond(a0, a1, length, half_w, col, vein_col):
        pts = [(cx, cy)]
        xx, yy = cx, cy
        n = 16
        for i in range(1, n + 1):
            t = i / n
            a = math.radians(a0 + (a1 - a0) * t)
            xx += math.cos(a) * length / n
            yy += math.sin(a) * length / n
            pts.append((xx, yy))
        ws_ = [half_w * (math.sin(math.pi * (0.10 + 0.90 * i / n)) ** 0.8) for i in range(n + 1)]
        fp(d, ribbon(pts, ws_), col)
        fl(d, pts[1:int(n * 0.8)], 1.0, vein_col)

    # back fronds, darker
    for a in (-214, -187, -160, -133, -106, -79, -52, -25, 2, 29):
        droop = -24 if a < -90 else 24
        frond(a, a + droop, frond_len * 0.92, frond_w * 0.86, (38, 122, 78), (31, 104, 67))
    # front fronds, fresher greens
    for idx, a in enumerate((-200, -173, -146, -119, -92, -65, -38, -11, 16)):
        droop = -26 if a < -90 else 26
        col = (64, 158, 94) if idx % 2 == 0 else (82, 177, 102)
        frond(a, a + droop, frond_len * (0.94 + 0.06 * math.cos(math.radians(a + 90))),
              frond_w, col, (45, 128, 78))
    fe(d, cx, cy + 1.5, 4.6, 4.6, (66, 118, 52))
    # palm fruit cluster
    for fx, fy in ((-4.5, 6.5), (0.5, 8.0), (4.0, 6.0)):
        fe(d, cx + fx, cy + fy, 2.7, 2.7, (176, 120, 62))
        fe(d, cx + fx - 0.7, cy + fy - 0.8, 1.0, 1.0, (207, 156, 90))


def khmer_roof(d, cx, y_top, y_bot, w_top, w_bot):
    h = y_bot - y_top
    left = cubic((cx - w_bot / 2, y_bot),
                 (cx - w_bot / 2 + 2.5, y_bot - h * 0.55),
                 (cx - w_top / 2 - 2.5, y_top + h * 0.35),
                 (cx - w_top / 2, y_top), 16)
    right = [(2 * cx - x, y) for x, y in reversed(left)]
    fp(d, left + right, (201, 81, 44))
    # dark eave band
    fl(d, [(cx - w_bot / 2 - 1, y_bot - 1), (cx + w_bot / 2 + 1, y_bot - 1)], 2.8, (164, 62, 31))
    # gold ridge
    fl(d, [(cx - w_top / 2 - 1.5, y_top), (cx + w_top / 2 + 1.5, y_top)], 2.4, (242, 193, 80))
    fe(d, cx, y_top - 1.5, 2.6, 2.6, (242, 193, 80))
    # upturned gold eave horns
    for sx in (-1, 1):
        ex = cx + sx * w_bot / 2
        fp(d, [(ex - sx * 2, y_bot), (ex + sx * 6.5, y_bot - 4.2), (ex + sx * 8.5, y_bot - 11.5),
               (ex + sx * 3.5, y_bot - 4.0), (ex + sx * 2.5, y_bot - 0.5)], (242, 193, 80))
    # vertical roof ribs
    for f in (0.3, 0.5, 0.7):
        xx = cx - w_top / 2 + w_top * f
        fl(d, [(xx, y_top + 1.5), (cx - w_bot / 2 + w_bot * f, y_bot - 3.5)], 0.9, (176, 67, 35))


def draw_pagoda(canvas):
    d = ImageDraw.Draw(canvas)
    cx = 329.0
    # mound
    fe(d, cx, 267, 64, 17, (94, 180, 106))
    # stepped platform
    fp(d, [(296, 266), (362, 266), (357, 257), (301, 257)], (232, 207, 162))
    fp(d, [(301, 257), (357, 257), (353, 250), (305, 250)], (247, 229, 188))
    fp(d, [(305, 250), (353, 250), (350, 245), (308, 245)], (255, 241, 211))
    # central stairs
    fp(d, [(324, 266), (336, 266), (333, 246), (327, 246)], (223, 196, 148))
    for i in range(4):
        yy = 250 + i * 4
        fl(d, [(325, yy), (335, yy)], 0.9, (196, 168, 122))

    # wall 1
    fp(d, [(301, 236), (357, 236), (357, 252), (301, 252)], (255, 241, 211))
    fp(d, [(301, 236), (308, 236), (308, 252), (301, 252)], (233, 208, 166))
    fp(d, [(350, 236), (357, 236), (357, 252), (350, 252)], (233, 208, 166))
    for colx in (312, 319, 339, 346):
        fl(d, [(colx, 237), (colx, 251)], 1.6, (247, 228, 190))
    # central doorway
    fp(d, [(324.5, 242), (333.5, 242), (333.5, 252), (324.5, 252)], (140, 58, 36))
    fe(d, 329, 242, 4.5, 5.0, (140, 58, 36))
    fl(d, [(324.5, 252), (324.5, 243), (326.0, 239.5), (329, 238.0), (332.0, 239.5), (333.5, 243), (333.5, 252)], 1.1, (242, 193, 80))
    # side niches
    for nx in (308.5, 349.5):
        fe(d, nx, 243, 2.2, 3.4, (140, 58, 36))
    # roof 1
    khmer_roof(d, cx, 218, 240, 24, 76)
    # second tier wall (drawn above roof 1, overlaps ridge)
    fp(d, [(309, 208), (349, 208), (349, 224), (309, 224)], (255, 241, 211))
    fp(d, [(309, 208), (315, 208), (315, 224), (309, 224)], (233, 208, 166))
    fp(d, [(343, 208), (349, 208), (349, 224), (343, 224)], (233, 208, 166))
    for nx in (320, 338):
        fe(d, nx, 216, 2.0, 3.1, (140, 58, 36))
    fp(d, [(325.5, 212), (332.5, 212), (332.5, 223), (325.5, 223)], (140, 58, 36))
    # roof 2
    khmer_roof(d, cx, 192, 212, 18, 62)
    # third tier wall
    fp(d, [(317, 184), (341, 184), (341, 198), (317, 198)], (255, 241, 211))
    fp(d, [(317, 184), (321, 184), (321, 198), (317, 198)], (233, 208, 166))
    fp(d, [(337, 184), (341, 184), (341, 198), (337, 198)], (233, 208, 166))
    for nx in (325, 333):
        fe(d, nx, 191, 1.7, 2.7, (140, 58, 36))
    # roof 3
    khmer_roof(d, cx, 170, 188, 12, 44)
    # gold lotus-bud spire
    spire = (
        cubic((cx - 5.2, 172), (cx - 8.0, 164), (cx - 5.4, 156), (cx, 146), 14) +
        [(cx, 146)] + []
    )
    right = [(2 * cx - x, y) for x, y in reversed(spire[:-1])]
    fp(d, spire[:-1] + [(cx, 146)] + right, (242, 193, 80))
    fe(d, cx, 145.5, 2.6, 2.6, (242, 193, 80))
    fe(d, cx - 4.8, 166, 2.4, 4.6, (230, 170, 62))
    fe(d, cx + 4.8, 166, 2.4, 4.6, (230, 170, 62))
    # tiny pennant on the spire
    fl(d, [(cx, 145), (cx, 136)], 1.2, (122, 72, 42))
    fp(d, [(cx, 136), (cx + 10, 139), (cx, 142)], (216, 67, 44))


def draw_wheel(d, cx, cy, r, angle0=0.0):
    fring(d, cx, cy, r, 5.2, (110, 68, 38))
    fring(d, cx, cy, r - 4.6, 2.0, (196, 138, 83))
    for i in range(8):
        a = math.radians(angle0 + i * 45)
        fl(d, [(cx + 4.6 * math.cos(a), cy + 4.6 * math.sin(a)),
               (cx + (r - 5.6) * math.cos(a), cy + (r - 5.6) * math.sin(a))], 2.3, (132, 84, 48))
    fe(d, cx, cy, 5.2, 5.2, (110, 68, 38))
    fe(d, cx, cy, 2.0, 2.0, (243, 200, 110))


def draw_cart_and_ox(canvas):
    d = ImageDraw.Draw(canvas)

    # --- ox (facing right) ---
    # back legs
    for lx, ly0, ly1 in ((203, 326, 344), (214, 327, 346)):
        fl(d, [(lx, ly0), (lx + 0.5, ly1)], 4.6, (150, 107, 72))
        fe(d, lx + 0.8, ly1 + 0.6, 2.7, 2.0, (96, 66, 44))
    # tail
    fl(d, quad((198, 314), (190, 320), (192, 334), 10), 2.2, (150, 107, 72))
    fe(d, 192, 336, 2.6, 3.4, (110, 74, 48))
    # body
    fe(d, 222, 319, 25, 12.5, (191, 145, 104))
    fe(d, 231, 311, 10.5, 8.4, (200, 155, 113))  # hump / shoulder
    fe(d, 221, 325, 18, 5.4, (215, 176, 138))    # belly light
    fe(d, 208, 321, 6.5, 6.5, (174, 128, 90))    # hindquarter shade
    # front legs
    for lx, ly0, ly1 in ((230, 327, 347), (240, 327, 348)):
        fl(d, [(lx, ly0), (lx + 0.8, ly1)], 4.8, (191, 145, 104))
        fe(d, lx + 0.9, ly1 + 0.7, 2.8, 2.1, (96, 66, 44))
    # neck + head
    fp(d, [(238, 313), (247, 304), (254, 310), (244, 323)], (191, 145, 104))
    fe(d, 250, 309, 8.4, 6.6, (200, 155, 113))
    fe(d, 258, 312.5, 5.2, 4.2, (228, 194, 160))  # muzzle
    fp(d, [(250, 301), (256, 299), (253, 305)], (174, 128, 90))  # ear
    # horns (cream, curved up)
    fl(d, quad((250, 302), (243, 296), (243, 288), 12), 2.6, (245, 229, 194))
    fl(d, quad((254, 301), (261, 294), (262, 286), 12), 2.6, (245, 229, 194))
    fe(d, 253.5, 307.5, 1.2, 1.2, (70, 46, 32))
    fe(d, 257.5, 313.5, 1.0, 0.8, (146, 102, 74))
    # red collar
    fl(d, [(242, 311), (245, 320)], 3.4, (200, 62, 44))
    fe(d, 243.5, 315.5, 2.4, 2.4, (242, 193, 80))

    # --- cart ---
    # shafts to ox yoke
    fl(d, [(184, 296), (245, 299)], 3.0, (132, 84, 48))
    fl(d, [(183, 304), (242, 308)], 2.6, (110, 68, 38))
    # cart bed (slight tilt)
    fp(d, [(100, 297), (184, 290), (186, 307), (102, 314)], (158, 102, 58))
    fp(d, [(103, 299), (181, 292), (182, 300), (104, 307)], (190, 132, 82))
    fl(d, [(101, 296), (184, 289)], 3.6, (122, 76, 44))
    fl(d, [(102, 313), (185, 306)], 3.0, (110, 68, 38))
    # plank lines
    fl(d, [(116, 296), (118, 310)], 1.2, (122, 76, 44))
    fl(d, [(146, 293), (148, 308)], 1.2, (122, 76, 44))
    fl(d, [(170, 291), (172, 306)], 1.2, (122, 76, 44))
    # rear upright and front board
    fl(d, [(102, 292), (104, 313)], 3.2, (110, 68, 38))
    fl(d, [(184, 287), (187, 306)], 3.2, (110, 68, 38))
    # rice sacks in the cart
    for sx, sy, rx, ry in ((128, 288, 14, 10.5), (151, 284, 15, 11), (166, 291, 10, 8)):
        fe(d, sx, sy, rx, ry, (236, 206, 118))
        fe(d, sx - rx * 0.25, sy - ry * 0.3, rx * 0.5, ry * 0.45, (247, 226, 156))
        fe(d, sx, sy - ry * 0.95, 3.0, 2.6, (255, 241, 200))
        fl(d, [(sx - 4, sy - ry * 0.95), (sx + 4, sy - ry * 0.95)], 1.6, (200, 62, 44))

    # wheels (in front)
    draw_wheel(d, 126, 331, 22.5, 12)
    draw_wheel(d, 170, 326, 20.5, 26)


def draw_fence_and_hat(canvas):
    d = ImageDraw.Draw(canvas)
    # fence posts and rails (left foreground)
    for px_, top, bot in ((44, 316, 368), (84, 326, 368)):
        fp(d, [(px_ - 3.4, top), (px_ + 3.4, top + 1.0), (px_ + 4.2, bot), (px_ - 4.0, bot)], (163, 111, 64))
        fp(d, [(px_ - 3.4, top), (px_ - 1.0, top + 0.4), (px_ - 1.0, bot), (px_ - 4.0, bot)], (196, 144, 92))
        fe(d, px_ + 0.8, top + 0.6, 3.6, 2.8, (138, 92, 52))
    for y0, y1 in ((337, 343), (352, 357)):
        fp(d, [(38, y0), (90, y1), (90, y1 + 4.0), (38, y0 + 4.0)], (176, 122, 72))
        fl(d, [(38, y0), (90, y1)], 1.2, (207, 156, 104))

    # conical hat hanging on the first post (slight tilt)
    cx, tipy, basey, hw = 53.0, 300.0, 330.0, 23.0
    body = (
        cubic((cx, tipy), (cx - 6, tipy + 10), (cx - hw * 0.9, basey - 4), (cx - hw, basey), 15) +
        cubic((cx - hw, basey), (cx - hw * 0.4, basey + 5.0), (cx + hw * 0.4, basey + 5.0), (cx + hw, basey), 15) +
        cubic((cx + hw, basey), (cx + hw * 0.9, basey - 4), (cx + 6, tipy + 10), (cx, tipy), 15)
    )
    body = rotate(body, -8, cx, (tipy + basey) / 2)
    fp(d, body, (240, 216, 152))
    # shade on right half
    shade = rotate([(cx, tipy), (cx + hw, basey + 2), (cx + 2, basey + 4.5), (cx + 1, tipy + 8)], -8, cx, (tipy + basey) / 2)
    fp(d, shade, (217, 184, 112))
    # woven rings
    for k, col in ((0.24, (255, 238, 188)), (0.48, (205, 172, 102)), (0.72, (255, 238, 188))):
        yy = tipy + (basey - tipy) * k
        hw_k = hw * k
        arc = quad((cx - hw_k, yy + 1.0), (cx, yy + 6.0), (cx + hw_k, yy + 1.0), 12)
        fl(d, rotate(arc, -8, cx, (tipy + basey) / 2), 1.2, col)
    # rim band
    rim = rotate(quad((cx - hw + 1, basey - 1.5), (cx, basey + 4.0), (cx + hw - 1, basey - 1.5), 14), -8, cx, (tipy + basey) / 2)
    fl(d, rim, 2.4, (184, 128, 72))
    # apex knot
    fe(d, cx, tipy + 1, 2.2, 2.2, (184, 128, 72))


# ----------------------------------------------------------------------------
# Rice stalks and foreground
# ----------------------------------------------------------------------------
def draw_rice_stalk(d, base, top, curve, flip=1, scale=1.0, grain_len=22.0):
    mid = ((base[0] + top[0]) / 2 + curve, (base[1] + top[1]) / 2)
    stem = quad(base, mid, top, 20)
    fl(d, stem, 2.1 * scale, (110, 154, 62))
    for t, ang in ((0.32, -56 if flip > 0 else -124), (0.55, -64 if flip > 0 else -116)):
        p = stem[int(t * 20)]
        lp = leaf_poly((p[0], p[1]), ang, 22 * scale, 2.9 * scale,
                       bend=0.28 if flip > 0 else -0.28)
        fp(d, lp, (92, 162, 76))
        fl(d, [(p[0], p[1]), (p[0] + (8 * scale if flip > 0 else -8 * scale), p[1] - 13 * scale)], 0.7, (64, 128, 60))
    # drooping grain head
    head_end = (top[0] + flip * grain_len * 0.85, top[1] + grain_len * 0.35)
    head_ctrl = (top[0] + flip * grain_len * 0.35, top[1] - grain_len * 0.35)
    head = quad(top, head_ctrl, head_end, 18)
    fl(d, head, 1.4 * scale, (154, 172, 74))
    for i in range(4, 18, 2):
        t = i / 18.0
        px_, py_ = head[i]
        dx = head[i + 1][0] - head[i - 1][0]
        dy = head[i + 1][1] - head[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        side = 1 if (i // 2) % 2 == 0 else -1
        gx = px_ + nx * side * 2.4 * scale
        gy = py_ + ny * side * 2.4 * scale
        fe(d, gx, gy, 2.5 * scale, 1.7 * scale, (236, 199, 92))
        fe(d, gx - 0.5 * scale, gy - 0.5 * scale, 1.3 * scale, 0.8 * scale, (250, 224, 134))
    fe(d, head_end[0], head_end[1], 2.2 * scale, 2.2 * scale, (236, 199, 92))


def draw_rice_clusters(canvas):
    d = ImageDraw.Draw(canvas)
    left_specs = [
        ((2, 456), (6, 330), -6, 1, 1.05),
        ((10, 456), (20, 312), -8, 1, 1.15),
        ((20, 456), (34, 338), -4, 1, 0.95),
        ((30, 456), (8, 360), 4, -1, 0.85),
    ]
    for base, top, curve, flip, sc in left_specs:
        draw_rice_stalk(d, base, top, curve, flip=flip, scale=sc)
    right_specs = [
        ((388, 456), (382, 318), 6, -1, 1.12),
        ((378, 456), (364, 302), 8, -1, 1.2),
        ((368, 456), (354, 334), 4, -1, 0.98),
        ((358, 456), (380, 352), -4, 1, 0.88),
    ]
    for base, top, curve, flip, sc in right_specs:
        draw_rice_stalk(d, base, top, curve, flip=flip, scale=sc)


def draw_bottom_grass(canvas):
    d = ImageDraw.Draw(canvas)
    # grass strip below the panel, y 426..450
    fe(d, 195, 455, 230, 21, (72, 158, 76))
    fe(d, 195, 457, 220, 16, (55, 136, 68))
    blade_x = [4, 16, 28, 42, 56, 70, 86, 100, 114, 130, 146, 162, 178, 196, 214, 232, 248, 264, 280, 296, 312, 328, 344, 358, 370, 382, 388]
    import random
    rng = random.Random(7)
    for i, bx in enumerate(blade_x):
        h_ = 8 + rng.random() * 12
        lean = rng.uniform(-7, 7)
        col = [(79, 164, 80), (55, 136, 68), (104, 182, 88)][i % 3]
        pts = quad((bx, 452), (bx + lean * 0.4, 452 - h_ * 0.6), (bx + lean, 452 - h_), 10)
        ws = [2.4 * (1 - 0.9 * j / 10) + 0.3 for j in range(11)]
        fp(d, ribbon(pts, ws), col)
    for fx, fy in ((46, 438), (118, 442), (276, 440), (334, 437), (362, 442)):
        fe(d, fx, fy, 2.0, 2.0, (255, 220, 110))
        fe(d, fx, fy, 0.9, 0.9, (255, 244, 200))


# ----------------------------------------------------------------------------
# Bottom panel (static)
# ----------------------------------------------------------------------------
def draw_panel(canvas):
    x, y, w, h = 16.0, 360.0, 358.0, 66.0
    # soft shadow under panel
    sm = new_mask()
    sd = ImageDraw.Draw(sm)
    sd.rounded_rectangle([x * S, (y + 3.5) * S, (x + w) * S, (y + h + 3.5) * S], radius=16 * S, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(3.2 * S)).point(lambda v: int(v * 0.55))
    composite_color(canvas, sm, (22, 74, 50), alpha=255)

    # cream gradient fill
    pm = new_mask()
    pd = ImageDraw.Draw(pm)
    pd.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=16 * S, fill=255)
    Wp, Hp = int(w * S), int(h * S)
    g = vgrad_img(Wp, Hp, PANEL_HI, PANEL_LO)
    x0, y0 = int(x * S), int(y * S)
    canvas.paste(g, (x0, y0), pm.crop((x0, y0, x0 + Wp, y0 + Hp)))

    # border + inner gold hairline
    bm = new_mask()
    bd = ImageDraw.Draw(bm)
    bd.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=16 * S,
                         outline=255, width=max(1, int(round(2.6 * S))))
    composite_color(canvas, bm, PANEL_EDGE, alpha=255)
    im_ = new_mask()
    idr = ImageDraw.Draw(im_)
    idr.rounded_rectangle([(x + 4.6) * S, (y + 4.6) * S, (x + w - 4.6) * S, (y + h - 4.6) * S],
                          radius=12 * S, outline=255, width=max(1, int(round(1.0 * S))))
    composite_color(canvas, im_, GOLD_LINE, alpha=215)

    # vertical separators
    sep = new_mask()
    sdr = ImageDraw.Draw(sep)
    for sx in (122.5, 289.5):
        mline(sdr, [(sx, y + 12), (sx, y + h - 12)], 1.0, round_caps=True)
    composite_color(canvas, sep, (43, 122, 88), alpha=72)

    # progress track (static): deep green outer, pale well inside
    outer = new_mask()
    od = ImageDraw.Draw(outer)
    od.rounded_rectangle([140 * S, 402 * S, 238 * S, 410 * S], radius=4 * S, fill=255)
    composite_color(canvas, outer, TRACK_EDGE, alpha=255)
    well = new_mask()
    wd = ImageDraw.Draw(well)
    wd.rounded_rectangle([142 * S, 404 * S, 236 * S, 408 * S], radius=2 * S, fill=255)
    composite_color(canvas, well, WELL, alpha=255)


def draw_progress_fill(canvas, pct):
    fw = 94.0 * max(0.0, min(1.0, pct))
    if fw <= 0.2:
        return
    m = new_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([142 * S, 404 * S, (142 + fw) * S, 408 * S], radius=2 * S, fill=255)
    composite_color(canvas, m, PROGRESS, alpha=255)


# ----------------------------------------------------------------------------
# Icons and RUN button (flat bright assets + mockup overlays)
# ----------------------------------------------------------------------------
def draw_battery(d, ox=0.0, oy=0.0):
    d.rounded_rectangle(
        [(ox + 1.2) * S, (oy + 1.4) * S, (ox + 23.2) * S, (oy + 12.6) * S],
        radius=2.2 * S, outline=255, width=max(1, int(round(1.9 * S))),
    )
    d.rounded_rectangle(
        [(ox + 24.4) * S, (oy + 4.7) * S, (ox + 26.8) * S, (oy + 9.3) * S],
        radius=0.9 * S, fill=255,
    )


def draw_footprint(d, ox=0.0, oy=0.0):
    mpoly(d, move(ellipse_pts(7.2, 5.8, 3.7, 2.9, -12), ox, oy))
    mpoly(d, move(ellipse_pts(5.2, 10.3, 2.6, 2.4, -10), ox, oy))
    mpoly(d, [(ox + 5.0, oy + 6.4), (ox + 8.2, oy + 6.9), (ox + 7.1, oy + 8.6), (ox + 4.7, oy + 8.4)])
    for tx, ty, r in [(2.5, 3.1, 1.0), (4.7, 1.7, 1.12), (7.3, 1.3, 1.08), (9.7, 1.9, 0.94), (11.5, 3.1, 0.8)]:
        mdot(d, ox + tx, oy + ty, r)


def draw_runner(d, ox=0.0, oy=0.0, sc=1.0):
    def p(x, y):
        return (ox + x * sc, oy + y * sc)

    def ws(vals):
        return [v * sc for v in vals]

    mdot(d, ox + 16.6 * sc, oy + 4.6 * sc, 2.7 * sc)
    cl = quad(p(15.6, 8.0), p(13.8, 11.6), p(11.0, 14.6), 14)
    mpoly(d, ribbon(cl, ws([2.8 - 0.7 * i / 14 for i in range(15)])))
    mdot(d, cl[-1][0], cl[-1][1], 2.1 * sc)
    cl = quad(p(15.0, 8.8), p(19.2, 10.4), p(21.8, 7.4), 14)
    mpoly(d, ribbon(cl, ws([2.0 - 0.45 * i / 14 for i in range(15)])))
    mdot(d, cl[-1][0], cl[-1][1], 1.5 * sc)
    cl = quad(p(14.0, 9.4), p(9.6, 11.2), p(6.8, 8.2), 14)
    mpoly(d, ribbon(cl, ws([2.0 - 0.45 * i / 14 for i in range(15)])))
    mdot(d, cl[-1][0], cl[-1][1], 1.5 * sc)
    cl = quad(p(11.4, 14.4), p(15.8, 16.4), p(16.8, 22.4), 16)
    mpoly(d, ribbon(cl, ws([2.7 - 0.9 * i / 16 for i in range(17)])))
    mdot(d, cl[-1][0], cl[-1][1], 1.6 * sc)
    mpoly(d, [p(16.0, 21.6), p(20.8, 23.4), p(16.6, 24.4)])
    cl = quad(p(10.8, 14.8), p(6.6, 17.6), p(3.0, 21.6), 16)
    mpoly(d, ribbon(cl, ws([2.7 - 0.9 * i / 16 for i in range(17)])))
    mdot(d, cl[-1][0], cl[-1][1], 1.6 * sc)
    mpoly(d, [p(3.4, 20.8), p(1.0, 23.8), p(5.2, 22.6)])


# button: asset 84 x 64 at (290, 362); visible pill at (298, 370, 68, 48)
RUN_ASSET_X, RUN_ASSET_Y, RUN_ASSET_W, RUN_ASSET_H = 290.0, 362.0, 84.0, 64.0
RUN_VIS = (8.0, 8.0, 68.0, 48.0)

_font_cache = {}


def get_font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, int(round(size * S)))
    return _font_cache[key]


def text_width(text, font):
    b = font.getbbox(text)
    return (b[2] - b[0]) / S


def render_run_button_patch():
    wb, hb = RUN_ASSET_W, RUN_ASSET_H
    w_px, h_px = int(round(wb * S)), int(round(hb * S))
    vx, vy, vw, vh = RUN_VIS
    rad = 14.0

    def pill_pts(x, y, w, h, r):
        return ellipse_pts(x + w / 2, y + h / 2, w / 2, h / 2) if False else [
            (x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r),
            (x + w - r, y + h), (x + r, y + h), (x, y + h - r), (x, y + r),
        ]

    # shadow included in the asset (soft, warm)
    sh = Image.new("L", (w_px, h_px), 0)
    shd = ImageDraw.Draw(sh)
    shd.rounded_rectangle([(vx) * S, (vy + 2.4) * S, (vx + vw) * S, (vy + vh + 2.4) * S],
                          radius=rad * S, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(1.6 * S)).point(lambda v: int(v * 0.62))
    patch = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    patch.paste(Image.new("RGBA", (w_px, h_px), (74, 30, 18, 255)), (0, 0), sh)

    # pill base (dark lip, then bright face shifted up for a raised edge)
    base = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    bd.rounded_rectangle([vx * S, vy * S, (vx + vw) * S, (vy + vh) * S], radius=rad * S, fill=BUTTON_DARK)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([vx * S, vy * S, (vx + vw) * S, (vy + vh - 2.2) * S], radius=rad * S, fill=BUTTON_RED)
    d.rounded_rectangle([(vx + 2) * S, (vy + 1.8) * S, (vx + vw - 2) * S, (vy + 4.0) * S],
                        radius=1.2 * S, fill=BUTTON_HI)
    patch.alpha_composite(base)

    # cream runner + RUN label
    det = Image.new("L", (w_px, h_px), 0)
    dd = ImageDraw.Draw(det)
    draw_runner(dd, 33.0, 13.0, sc=0.88)
    font = get_font(FONT_DISPLAY, 14.0)
    label = "RUN"
    tracking = 0.7
    widths = [font.getlength(ch) / S for ch in label]
    total = sum(widths) + tracking * (len(label) - 1)
    b = dd.textbbox((0, 0), label, font=font)
    th = b[3] - b[1]
    x = 42.0 - total / 2.0
    y = 45.2 * S - th / 2.0 - b[1]
    for ch, wch in zip(label, widths):
        dd.text((x * S, y), ch, font=font, fill=255)
        x += wch + tracking
    patch.paste(Image.new("RGBA", (w_px, h_px), BUTTON_TEXT + (255,)), (0, 0), det)
    return patch


_PATCHES = {}


def get_patch(name):
    if name not in _PATCHES:
        if name == "battery":
            p = Image.new("RGBA", (28 * S, 14 * S), (0, 0, 0, 0))
            m = Image.new("L", (28 * S, 14 * S), 0)
            draw_battery(ImageDraw.Draw(m), 0, 0)
            p.paste(Image.new("RGBA", p.size, ICON_TEAL + (255,)), (0, 0), m)
            _PATCHES[name] = p
        elif name == "steps":
            p = Image.new("RGBA", (14 * S, 14 * S), (0, 0, 0, 0))
            m = Image.new("L", (14 * S, 14 * S), 0)
            draw_footprint(ImageDraw.Draw(m), 0, 0)
            p.paste(Image.new("RGBA", p.size, ICON_TEAL + (255,)), (0, 0), m)
            _PATCHES[name] = p
        elif name == "run":
            _PATCHES[name] = render_run_button_patch()
        else:
            raise KeyError(name)
    return _PATCHES[name]


def paste_patch(canvas, patch, x, y):
    px0, py0 = int(round(x * S)), int(round(y * S))
    canvas.paste(patch, (px0, py0), patch)


def export_assets():
    assets = os.path.join(OUT_DIR, "assets", "bip6.s")
    os.makedirs(assets, exist_ok=True)
    specs = [
        ("battery", "ic-battery.png", 28, 14),
        ("steps", "ic-steps.png", 14, 14),
        ("run", "btn-run.png", 84, 64),
    ]
    for name, fname, w, h in specs:
        get_patch(name).resize((w, h), Image.LANCZOS).save(os.path.join(assets, fname))
    return assets


# ----------------------------------------------------------------------------
# Text (mockup only; same colours and boxes as watchface-index.js)
# ----------------------------------------------------------------------------
def draw_text_center(img, text, font_path, size, cx, cy, fill, tracking=0.0):
    d = ImageDraw.Draw(img)
    font = get_font(font_path, size)
    if tracking == 0.0:
        b = d.textbbox((0, 0), text, font=font)
        tw, th = b[2] - b[0], b[3] - b[1]
        x = cx * S - tw / 2 - b[0]
        y = cy * S - th / 2 - b[1]
        d.text((x, y), text, font=font, fill=fill)
    else:
        widths = [font.getlength(ch) / S for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        b = d.textbbox((0, 0), text, font=font)
        th = b[3] - b[1]
        x = cx - total / 2
        y = cy * S - th / 2 - b[1]
        for ch, w in zip(text, widths):
            d.text((x * S, y), ch, font=font, fill=fill)
            x += w + tracking


# ----------------------------------------------------------------------------
# Build plate
# ----------------------------------------------------------------------------
def build_plate(with_data=False):
    canvas = build_sky_field()

    # bunting and clouds, then sun, with the swag dipping in front of the sun top
    draw_cloud(canvas, 46, 56, 0.95)
    draw_cloud(canvas, 348, 50, 1.05)
    draw_sun(canvas)
    draw_bunting(canvas)
    draw_cloud(canvas, 84, 166, 0.62, alpha=215)
    draw_cloud(canvas, 304, 166, 0.58, alpha=215)
    draw_kite(canvas, 27, 98, 12, 17, [(216, 67, 44), (246, 196, 69), (246, 196, 69), (216, 67, 44)],
              (30, 160), [(242, 138, 160), (246, 196, 69)])
    draw_kite(canvas, 363, 96, 12, 17, [(47, 167, 163), (242, 138, 160), (242, 138, 160), (47, 167, 163)],
              (352, 158), [(246, 196, 69), (216, 67, 44)])
    draw_date_ribbon(canvas)

    # landscape
    draw_landscape(canvas)
    draw_palm(canvas, 44, 294, 198, 30, 4.2, trunk_w=6.8, lean=2.0)
    draw_palm(canvas, 104, 304, 216, 22, 3.3, trunk_w=5.4, lean=-1.0)
    draw_palm(canvas, 152, 306, 226, 19, 3.0, trunk_w=4.8, lean=1.0)
    draw_pagoda(canvas)
    draw_cart_and_ox(canvas)
    draw_rice_clusters(canvas)
    draw_fence_and_hat(canvas)
    draw_panel(canvas)
    draw_bottom_grass(canvas)

    if not with_data:
        return canvas

    # --- dynamic layer ---
    # time: Bookman Demi 86, ink centred at (195, 97)
    draw_text_center(canvas, "10:09", FONT_DISPLAY, 86.0, 195.0, 97.0, INK)
    # date on gold ribbon
    draw_text_center(canvas, "SUN 20 DEC", FONT_DISPLAY, 19.0, 195.0, 174.5, INK)
    # battery
    paste_patch(canvas, get_patch("battery"), 34.0, 386.0)
    draw_text_center(canvas, "82%", FONT_DATA, 21.0, 91.0, 393.0, INK_DATA)
    # steps
    paste_patch(canvas, get_patch("steps"), 138.0, 375.0)
    draw_text_center(canvas, "6,240 / 8,000", FONT_DATA, 21.0, 218.0, 382.0, INK_DATA)
    draw_progress_fill(canvas, 0.78)
    draw_text_center(canvas, "78%", FONT_DATA, 16.0, 258.0, 406.0, INK_GREEN)
    # RUN button overlay
    paste_patch(canvas, get_patch("run"), RUN_ASSET_X, RUN_ASSET_Y)
    return canvas


def save_outputs():
    background = build_plate(with_data=False)
    mockup = build_plate(with_data=True)

    bg_final = background.resize((W, H), Image.LANCZOS)
    bg_final.save(os.path.join(OUT_DIR, "background.png"))

    mock_final = mockup.resize((W, H), Image.LANCZOS)
    mock_final.save(os.path.join(OUT_DIR, "mockup.png"))

    mockup.resize((W * 2, H * 2), Image.LANCZOS).save(os.path.join(OUT_DIR, "preview@2x.png"))

    assets_dir = export_assets()
    bg_final.save(os.path.join(assets_dir, "background.png"))
    print("wrote background.png, mockup.png, preview@2x.png, assets/bip6.s/*")


if __name__ == "__main__":
    save_outputs()
