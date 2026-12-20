#!/usr/bin/env python3
"""Render background.png and mockup.png for 03-phum (390 x 450, Amazfit Bip 6).

Warm green Khmer village style: stilted huts, thatched roofs, sugar palms,
bunting, champa flowers, soft green swirl background, cream veranda cards.
Pure Pillow. Background is drawn at 3x and downsampled; mockup text at 1x.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 390, 450
S = 3

FONT_COND = "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf"
FONT_BOLD = "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf"
FONT_MED = "/usr/share/fonts/truetype/ubuntu/Ubuntu-M.ttf"

# ---------------- Village palette ----------------
BG_STOPS = [
    (0.00, (206, 232, 172)),
    (0.30, (190, 223, 154)),
    (0.55, (170, 211, 133)),
    (0.78, (149, 197, 117)),
    (1.00, (130, 181, 100)),
]
SWIRL_LIGHT = (232, 245, 206)
SWIRL_DARK = (137, 186, 104)

INK = (51, 35, 15)             # #33230F deep brown, time and values
DATE = (63, 42, 18)            # #3F2A12
COLON = (138, 78, 18)          # #8A4E12 dark amber colon
BROWN_LABEL = (122, 87, 50)    # #7A5732
GOAL = (127, 90, 38)           # #7F5A26
CARD_TOP = (255, 248, 231)     # #FFF8E7
CARD_BOT = (248, 234, 200)     # #F8EAC8
CARD_BORDER = (122, 79, 46)    # #7A4F2E
CARD_SHADOW = (45, 75, 38)

THATCH = (210, 166, 107)
THATCH_LIGHT = (232, 196, 140)
THATCH_DARK = (176, 128, 76)
WOOD = (156, 107, 67)
WOOD_LIGHT = (186, 137, 88)
WOOD_DARK = (107, 69, 40)
WOOD_DEEP = (74, 47, 28)
OPENING = (66, 42, 24)

LEAF_DARK = (63, 122, 60)
LEAF_MID = (79, 143, 70)
LEAF_LIGHT = (125, 179, 94)
LEAF_PALE = (169, 206, 131)

FLOWER = (246, 201, 77)        # #F6C94D
FLOWER_LIGHT = (255, 227, 122)
FLOWER_DARK = (217, 157, 38)
FLOWER_CENTER = (150, 86, 20)

BATTERY = (43, 127, 75)        # #2B7F4B
STEPS = (185, 107, 12)         # #B96B0C
HEART = (201, 67, 47)          # #C9432F
HEART_UNIT = (168, 69, 47)     # #A8452F
TRACK = (201, 172, 120)        # #C9AC78
RING_DISC = (243, 227, 196)    # #F3E3C4

RUN_TOP = (248, 210, 100)
RUN_BOT = (231, 170, 52)
RUN_BORDER = (138, 90, 30)
RUN_HI = (255, 242, 192)
RUN_INK = (51, 35, 15)

BUNTING = [
    (226, 86, 60),    # red
    (246, 200, 78),   # yellow
    (76, 152, 184),   # blue
    (108, 178, 92),   # green
    (214, 106, 138),  # pink
    (224, 138, 46),   # orange
]


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vgrad(w, h, stops):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        f = y / max(1, h - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            f0, c0 = stops[i]
            f1, c1 = stops[i + 1]
            if f0 <= f <= f1:
                t = (f - f0) / max(1e-6, f1 - f0)
                c = lerp(c0, c1, t)
                break
        for x in range(w):
            px[x, y] = c
    return img


def P(x, y):
    return (x * S, y * S)


def scaled_pts(pts):
    return [(x * S, y * S) for x, y in pts]


def bezier(p0, p1, p2, p3=None, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        if p3 is None:
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        else:
            x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
                 + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
            y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
                 + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    return pts


def rotate_pt(x, y, ang_deg):
    a = math.radians(ang_deg)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def leaf_poly(cx, cy, ang_deg, length, width, droop=0.0, n=16):
    """Pointed leaf polygon starting at (cx, cy), pointing along ang_deg (screen)."""
    upper, lower = [], []
    for i in range(n + 1):
        t = i / n
        x = length * t
        half = width * 0.5 * (math.sin(math.pi * t) ** 0.85)
        rx_u, ry_u = rotate_pt(x, -half, ang_deg)
        rx_l, ry_l = rotate_pt(x, half, ang_deg)
        drop = droop * t * t
        upper.append((cx + rx_u, cy + ry_u + drop))
        lower.append((cx + rx_l, cy + ry_l + drop))
    return upper + lower[::-1]


def petal_poly(cx, cy, ang_deg, r, width_factor=0.44, n=16):
    """Rounded petal polygon from near center out to radius r."""
    upper, lower = [], []
    for i in range(n + 1):
        t = i / n
        x = r * (0.10 + 0.90 * t)
        half = r * width_factor * (math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.75)
        rx_u, ry_u = rotate_pt(x, -half, ang_deg)
        rx_l, ry_l = rotate_pt(x, half, ang_deg)
        upper.append((cx + rx_u, cy + ry_u))
        lower.append((cx + rx_l, cy + ry_l))
    return upper + lower[::-1]


def draw_curve(d, pts, color, width, cap=True):
    sp = scaled_pts(pts)
    w = max(1, int(round(width * S)))
    d.line(sp, fill=color, width=w, joint="curve")
    if cap:
        r = w / 2.0
        for p in (sp[0], sp[-1]):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


# ---------------- Background art ----------------

def draw_swirls():
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")

    def spiral(cx, cy, r, turns, start_deg, direction, color, alpha, width):
        pts = []
        steps = int(turns * 40)
        for i in range(steps + 1):
            t = i / steps
            ang = math.radians(start_deg) + direction * t * turns * 2 * math.pi
            rr = r * (0.10 + 0.90 * t)
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.line(scaled_pts(pts), fill=color + (alpha,), width=max(1, int(width * S)), joint="curve")
        r0 = max(1, int(width * S / 2))
        for p in (scaled_pts([pts[0]])[0], scaled_pts([pts[-1]])[0]):
            d.ellipse([p[0] - r0, p[1] - r0, p[0] + r0, p[1] + r0], fill=color + (alpha,))

    def bg_leaf(cx, cy, ang, length, width, color, alpha):
        poly = leaf_poly(cx, cy, ang, length, width, droop=length * 0.10)
        d.polygon(scaled_pts(poly), fill=color + (alpha,))

    # soft background leaves and curls (kept low contrast behind time)
    bg_leaf(22, 78, -40, 42, 20, SWIRL_LIGHT, 70)
    bg_leaf(368, 70, 215, 44, 20, SWIRL_LIGHT, 70)
    bg_leaf(16, 148, -55, 34, 16, SWIRL_DARK, 45)
    bg_leaf(374, 140, 235, 36, 16, SWIRL_DARK, 45)
    bg_leaf(94, 128, 35, 26, 12, SWIRL_LIGHT, 55)
    bg_leaf(300, 122, 145, 28, 12, SWIRL_LIGHT, 55)

    spiral(52, 104, 38, 1.65, 205, 1, SWIRL_LIGHT, 110, 3.0)
    spiral(338, 100, 40, 1.65, -25, -1, SWIRL_LIGHT, 110, 3.0)
    spiral(30, 158, 24, 1.45, 190, 1, SWIRL_DARK, 70, 2.4)
    spiral(360, 152, 25, 1.45, -10, -1, SWIRL_DARK, 70, 2.4)
    spiral(84, 56, 18, 1.35, 180, 1, SWIRL_LIGHT, 95, 2.2)
    spiral(306, 54, 19, 1.35, 0, -1, SWIRL_LIGHT, 95, 2.2)
    return layer.filter(ImageFilter.GaussianBlur(0.35 * S))


def draw_flower(d, cx, cy, r, rot=-90, leaves=True):
    if leaves:
        for ang, L, W, col in (
            (35, r * 1.20, r * 0.52, LEAF_DARK),
            (150, r * 1.15, r * 0.50, LEAF_MID),
            (-70, r * 0.95, r * 0.44, LEAF_MID),
        ):
            poly = leaf_poly(cx, cy, ang, L, W)
            d.polygon(scaled_pts(poly), fill=col + (255,))
            vein = [(cx, cy), (cx + L * 0.85 * math.cos(math.radians(ang)),
                               cy + L * 0.85 * math.sin(math.radians(ang)))]
            d.line(scaled_pts(vein), fill=lerp(col, (30, 70, 30), 0.35) + (255,),
                   width=max(1, int(1.0 * S)))
    for i in range(5):
        ang = rot + i * 72
        poly = petal_poly(cx, cy, ang, r, 0.46)
        d.polygon(scaled_pts(poly), fill=FLOWER + (255,))
        d.line(scaled_pts(poly + [poly[0]]), fill=FLOWER_DARK + (190,),
               width=max(1, int(0.7 * S)), joint="curve")
        # inner warm streak toward the center
        streak = petal_poly(cx, cy, ang, r * 0.62, 0.20)
        d.polygon(scaled_pts(streak), fill=lerp(FLOWER, FLOWER_LIGHT, 0.65) + (210,))
    # center
    cr = r * 0.22
    d.ellipse(P(cx - cr, cy - cr) + P(cx + cr, cy + cr), fill=FLOWER_DARK + (255,))
    d.ellipse(P(cx - cr * 0.62, cy - cr * 0.62) + P(cx + cr * 0.62, cy + cr * 0.62),
              fill=(255, 238, 160, 255))
    d.ellipse(P(cx - cr * 0.26, cy - cr * 0.26) + P(cx + cr * 0.26, cy + cr * 0.26),
              fill=FLOWER_CENTER + (255,))


def draw_corner_flowers(d):
    # top-left cluster, kept inside 14 px margin
    draw_flower(d, 36, 37, 20, rot=-84, leaves=True)
    draw_flower(d, 58, 24, 10, rot=-70, leaves=False)
    draw_flower(d, 26, 63, 11, rot=-104, leaves=False)
    # top-right cluster
    draw_flower(d, 354, 37, 20, rot=-96, leaves=True)
    draw_flower(d, 332, 24, 10, rot=-110, leaves=False)
    draw_flower(d, 364, 63, 11, rot=-76, leaves=False)


def draw_rule(d):
    # leafy vine rule under the date, with a small golden flower at center
    y = 40
    for (xa, xb) in ((64, 176), (214, 326)):
        for x in range(xa, xb):
            t = min(1.0, (x - xa) / 22.0, (xb - x) / 22.0)
            a = int(170 * t)
            d.point([(x * S, y * S), (x * S, (y + 1) * S)], fill=(104, 118, 58, a))
        # tiny leaves along the vine
        for x in (xa + 18, xa + 42, xb - 18, xb - 42):
            d.polygon(scaled_pts([(x, y), (x + 4, y - 4), (x + 7, y - 1), (x + 2, y + 1)]),
                      fill=(104, 140, 66, 220))
    draw_flower(d, 195, y - 0.5, 7.2, rot=-90, leaves=False)


def draw_ground(canvas, d):
    # soft rolling lush green ground
    d.ellipse(P(-70, 222) + P(460, 276), fill=(141, 190, 102, 255))
    d.ellipse(P(-40, 214) + P(300, 250), fill=(160, 204, 118, 255))
    d.ellipse(P(120, 216) + P(430, 252), fill=(150, 197, 110, 255))
    d.ellipse(P(-60, 230) + P(450, 282), fill=(120, 171, 84, 255))
    # sunlit grass patch near center
    d.ellipse(P(118, 230) + P(300, 242), fill=(178, 214, 132, 200))


def draw_palm(canvas, d, cx, base_y, top_y, crown_r, lean=0.0, ambient=0.0):
    def tint(c):
        return lerp(c, (176, 212, 140), ambient) if ambient > 0 else c

    trunk_c = tint((134, 95, 58))
    trunk_d = tint((104, 71, 42))
    trunk_l = tint((176, 134, 88))
    # curved trunk
    pts = bezier((cx + lean, base_y), (cx + lean * 0.55, (base_y + top_y) / 2.0),
                 (cx, top_y), n=26)
    d.line(scaled_pts(pts), fill=trunk_c + (255,), width=max(2, int(4.4 * S)), joint="curve")
    hi = [(x - 1.1, y) for x, y in pts]
    d.line(scaled_pts(hi), fill=trunk_l + (210,), width=max(1, int(1.0 * S)), joint="curve")
    # trunk rings
    for i in range(2, len(pts) - 1, 3):
        x, y = pts[i]
        d.line(scaled_pts([(x - 2.4, y + 0.4), (x + 2.4, y - 0.4)]),
               fill=trunk_d + (190,), width=max(1, int(1.0 * S)))
    # crown fronds
    angles = [-198, -166, -134, -106, -76, -46, -16, 16]
    lens = [0.86, 0.98, 1.06, 1.10, 1.10, 1.05, 0.96, 0.84]
    cols = [tint(LEAF_DARK), tint(LEAF_MID), tint(LEAF_DARK), tint(LEAF_LIGHT),
            tint(LEAF_MID), tint(LEAF_DARK), tint(LEAF_LIGHT), tint(LEAF_DARK)]
    for ang, lf, col in zip(angles, lens, cols):
        L = crown_r * lf
        poly = leaf_poly(cx, top_y, ang, L, L * 0.42, droop=L * 0.34)
        d.polygon(scaled_pts(poly), fill=col + (255,))
        tip = (cx + L * 0.82 * math.cos(math.radians(ang)),
               top_y + L * 0.82 * math.sin(math.radians(ang)) + L * 0.34 * 0.67)
        mid = (cx + L * 0.48 * math.cos(math.radians(ang)),
               top_y + L * 0.48 * math.sin(math.radians(ang)) + L * 0.34 * 0.23)
        d.line(scaled_pts([(cx, top_y), mid, tip]), fill=lerp(col, (30, 65, 30), 0.32) + (200,),
               width=max(1, int(1.0 * S)), joint="curve")
    # crown heart
    d.ellipse(P(cx - 3.2, top_y - 2.6) + P(cx + 3.2, top_y + 3.2), fill=tint((106, 86, 42)) + (255,))


def draw_tree(canvas, d, cx, cy, r, ambient=0.0):
    def tint(c):
        return lerp(c, (176, 212, 140), ambient) if ambient > 0 else c
    trunk = tint((120, 84, 52))
    d.line(scaled_pts([(cx, cy + r * 0.5), (cx, cy + r * 1.5)]), fill=trunk + (255,),
           width=max(2, int(4.0 * S)))
    blobs = [
        (-0.62, 0.18, 0.62, LEAF_DARK),
        (0.55, 0.12, 0.66, LEAF_DARK),
        (0.0, -0.30, 0.78, LEAF_MID),
        (-0.34, -0.05, 0.55, LEAF_LIGHT),
        (0.28, -0.12, 0.48, LEAF_LIGHT),
    ]
    for ox, oy, rr, col in blobs:
        x = cx + ox * r
        y = cy + oy * r
        rad = rr * r
        d.ellipse(P(x - rad, y - rad) + P(x + rad, y + rad), fill=tint(col) + (255,))


def draw_bunting(d, p0, cp, p1, n=7, flag_w=6.5, flag_h=8.0, color_offset=0):
    pts = bezier(p0, cp, p1, n=28)
    d.line(scaled_pts(pts), fill=(92, 66, 40, 255), width=max(1, int(1.1 * S)), joint="curve")
    for k in range(n):
        t = (k + 0.5) / n
        idx = min(len(pts) - 2, int(t * (len(pts) - 1)))
        x, y = pts[idx]
        x2, y2 = pts[idx + 1]
        # tangent unit
        dx, dy = x2 - x, y2 - y
        ln = math.hypot(dx, dy) or 1.0
        tx, ty = dx / ln, dy / ln
        nx, ny = -ty, tx  # perpendicular; choose downward side
        if ny < 0:
            nx, ny = -nx, -ny
        hw = flag_w / 2.0
        a = (x - tx * hw, y - ty * hw)
        b = (x + tx * hw, y + ty * hw)
        tip = (x + nx * flag_h * 0.75, y + ny * flag_h + 0.8)
        col = BUNTING[(k + color_offset) % len(BUNTING)]
        d.polygon(scaled_pts([a, b, tip]), fill=col + (255,))
        d.line(scaled_pts([a, b]), fill=lerp(col, (40, 30, 15), 0.30) + (180,),
               width=max(1, int(0.7 * S)))


def draw_hut(canvas, d, cx, eave_y, roof_w, roof_h, wall_w, floor_y, stilt_bottom,
             ambient=0.0, ladder=True):
    def tint(c):
        return lerp(c, (176, 212, 140), ambient) if ambient > 0 else c

    wood = tint(WOOD)
    wood_l = tint(WOOD_LIGHT)
    wood_d = tint(WOOD_DARK)
    wood_dp = tint(WOOD_DEEP)
    thatch = tint(THATCH)
    thatch_l = tint(THATCH_LIGHT)
    thatch_d = tint(THATCH_DARK)
    opening = tint(OPENING)

    wall_half = wall_w / 2.0
    apex_y = eave_y - roof_h

    # stilts (behind everything else)
    for off in (-0.40 * wall_w, -0.13 * wall_w, 0.13 * wall_w, 0.40 * wall_w):
        x = cx + off
        d.line(scaled_pts([(x, floor_y), (x, stilt_bottom)]), fill=wood_d + (255,),
               width=max(2, int(2.8 * S)))
        d.line(scaled_pts([(x - 0.7, floor_y), (x - 0.7, stilt_bottom)]), fill=wood_l + (180,),
               width=max(1, int(0.8 * S)))
    # cross braces
    d.line(scaled_pts([(cx - 0.40 * wall_w, floor_y + 8), (cx - 0.13 * wall_w, stilt_bottom - 2)]),
           fill=wood_dp + (210,), width=max(1, int(1.4 * S)))
    d.line(scaled_pts([(cx + 0.40 * wall_w, floor_y + 8), (cx + 0.13 * wall_w, stilt_bottom - 2)]),
           fill=wood_dp + (210,), width=max(1, int(1.4 * S)))

    # wall (wooden planks)
    wall_top = eave_y - 1.5
    wy0 = int(wall_top * S)
    wy1 = int(floor_y * S)
    for ys in range(wy0, wy1 + 1):
        t = (ys - wy0) / max(1, wy1 - wy0)
        c = lerp(wood_l, wood, 0.35 + 0.55 * t)
        d.line([(int((cx - wall_half) * S), ys), (int((cx + wall_half) * S), ys)], fill=c + (255,))
    # plank lines
    for x in range(int(cx - wall_half + 5), int(cx + wall_half - 2), 6):
        d.line(scaled_pts([(x, wall_top + 1.5), (x, floor_y)]), fill=wood_d + (160,),
               width=max(1, int(0.8 * S)))
    # corner posts
    for sgn in (-1, 1):
        x = cx + sgn * (wall_half - 1.2)
        d.line(scaled_pts([(x, wall_top), (x, floor_y)]), fill=wood_dp + (240,),
               width=max(1, int(1.8 * S)))
    # door and small window
    dw = min(11.0, wall_w * 0.22)
    door_top = floor_y - (floor_y - wall_top) * 0.86
    d.rectangle(P(cx - dw / 2, door_top) + P(cx + dw / 2, floor_y), fill=opening + (255,))
    d.rectangle(P(cx - dw / 2 - 1.2, door_top - 1.2) + P(cx + dw / 2 + 1.2, door_top + 0.6),
                fill=wood_l + (255,))
    if wall_w >= 60:
        for sgn in (-1, 1):
            wx = cx + sgn * wall_w * 0.30
            wy = wall_top + (floor_y - wall_top) * 0.34
            d.rectangle(P(wx - 3.2, wy) + P(wx + 3.2, wy + 7.2), fill=opening + (255,))
            d.rectangle(P(wx - 3.2, wy - 0.8) + P(wx + 3.2, wy + 0.6), fill=wood_l + (255,))
    elif wall_w >= 44:
        for sgn in (-1, 1):
            wx = cx + sgn * wall_w * 0.31
            wy = wall_top + (floor_y - wall_top) * 0.30
            d.rectangle(P(wx - 2.4, wy) + P(wx + 2.4, wy + 5.4), fill=opening + (255,))
            d.rectangle(P(wx - 2.4, wy - 0.7) + P(wx + 2.4, wy + 0.5), fill=wood_l + (255,))
    # floor beam
    d.rectangle(P(cx - wall_half - 5, floor_y - 0.4) + P(cx + wall_half + 5, floor_y + 3.2),
                fill=wood_l + (255,))
    d.line(scaled_pts([(cx - wall_half - 5, floor_y + 3.2), (cx + wall_half + 5, floor_y + 3.2)]),
           fill=wood_d + (255,), width=max(1, int(1.2 * S)))
    d.line(scaled_pts([(cx - wall_half - 5, floor_y - 0.4), (cx + wall_half + 5, floor_y - 0.4)]),
           fill=tint((226, 184, 130)) + (220,), width=max(1, int(0.8 * S)))

    # ladder on the right side
    if ladder:
        lx0 = cx + wall_w * 0.30
        lx1 = cx + wall_w * 0.44
        d.line(scaled_pts([(lx0, floor_y + 1), (lx1, stilt_bottom - 1)]), fill=wood_d + (255,),
               width=max(1, int(1.5 * S)))
        d.line(scaled_pts([(lx0 + 4, floor_y + 1), (lx1 + 4, stilt_bottom - 1)]), fill=wood_d + (255,),
               width=max(1, int(1.5 * S)))
        for k in range(3):
            t = (k + 1) / 4.0
            ry = floor_y + 1 + (stilt_bottom - floor_y - 2) * t
            rx = lx0 + (lx1 - lx0) * t
            d.line(scaled_pts([(rx, ry), (rx + 4, ry)]), fill=wood_d + (255,),
                   width=max(1, int(1.1 * S)))

    # thatched roof: row-by-row gradient triangle with layered bands
    roof_half = roof_w / 2.0
    y_start = int(apex_y * S)
    y_end = int(eave_y * S)
    for ys in range(y_start, y_end + 1):
        t = (ys / S - apex_y) / max(1e-6, roof_h)
        half = roof_half * max(0.0, min(1.0, t))
        band = ((t * 3.6 + 0.1) % 1.0)
        c = lerp(thatch_l, thatch, min(1.0, t * 0.9))
        if t < 0.06:
            c = lerp(c, thatch_d, 0.35)
        elif band < 0.15:
            c = lerp(c, thatch_d, 0.48)
        elif band > 0.88:
            c = lerp(c, thatch_l, 0.35)
        d.line([(int((cx - half) * S), ys), (int((cx + half) * S), ys)], fill=c + (255,))
    # thatch texture strokes
    for row in range(3, 9):
        t = row / 10.0
        yy = apex_y + roof_h * t
        half = roof_half * t
        step = 5.0
        x = cx - half + 2.5
        while x < cx + half - 1.5:
            d.line(scaled_pts([(x, yy), (x - 1.4, yy + 2.6)]),
                   fill=thatch_d + (120,), width=max(1, int(0.9 * S)))
            x += step
    # roof slope outlines and ridge
    d.line(scaled_pts([(cx, apex_y), (cx - roof_half, eave_y), (cx + roof_half, eave_y), (cx, apex_y)]),
           fill=thatch_d + (235,), width=max(1, int(1.3 * S)), joint="curve")
    d.line(scaled_pts([(cx, apex_y + 1.5), (cx - roof_half * 0.55, apex_y + roof_h * 0.55)]),
           fill=thatch_l + (190,), width=max(1, int(1.3 * S)))
    # eave overhang with small thatch fringe
    eave_y0 = eave_y
    d.rectangle(P(cx - roof_half - 2.5, eave_y0) + P(cx + roof_half + 2.5, eave_y0 + 3.2),
                fill=thatch_d + (255,))
    d.line(scaled_pts([(cx - roof_half - 2.5, eave_y0), (cx + roof_half + 2.5, eave_y0)]),
           fill=thatch_l + (230,), width=max(1, int(1.1 * S)))
    x = cx - roof_half - 1.0
    while x < cx + roof_half:
        d.polygon(scaled_pts([(x, eave_y0 + 3.0), (x + 4.2, eave_y0 + 3.0), (x + 2.1, eave_y0 + 6.0)]),
                  fill=thatch + (255,))
        x += 4.6
    # small crossed roof finial at apex
    d.line(scaled_pts([(cx - 2, apex_y - 2.2), (cx + 2, apex_y + 1.6)]), fill=wood_d + (255,),
           width=max(1, int(1.2 * S)))
    d.line(scaled_pts([(cx + 2, apex_y - 2.2), (cx - 2, apex_y + 1.6)]), fill=wood_d + (255,),
           width=max(1, int(1.2 * S)))


def draw_ground_details(d):
    # grass tufts and tiny blossoms in the visible strip above the cards
    tufts = [(24, 234), (40, 231), (72, 235), (108, 232), (318, 233), (344, 231),
             (366, 234), (132, 236), (268, 236), (86, 228)]
    for i, (x, y) in enumerate(tufts):
        col = lerp((96, 143, 66), (120, 165, 82), (i % 3) / 2.0)
        for dx, h in ((-2.5, -3.2), (0, -4.6), (2.5, -3.0)):
            d.line(scaled_pts([(x, y), (x + dx, y + h)]), fill=col + (255,),
                   width=max(1, int(1.1 * S)))
    # tiny wildflower dots
    for (x, y, c) in ((58, 230, (255, 233, 140)), (302, 229, (255, 233, 140)),
                      (160, 234, (255, 246, 214)), (246, 233, (255, 233, 140)),
                      (18, 229, (255, 246, 214)), (374, 228, (255, 240, 170))):
        d.ellipse(P(x - 1.5, y - 1.5) + P(x + 1.5, y + 1.5), fill=c + (255,))


def draw_rule_and_village(canvas, d):
    draw_ground(canvas, d)

    # back foliage behind side huts
    draw_tree(canvas, d, 96, 205, 22, ambient=0.22)
    draw_tree(canvas, d, 304, 201, 24, ambient=0.20)
    draw_tree(canvas, d, 246, 224, 13, ambient=0.30)

    # sugar palms framing the village
    draw_palm(canvas, d, 44, 238, 178, 26, lean=5, ambient=0.08)
    draw_palm(canvas, d, 346, 238, 172, 27, lean=-5, ambient=0.06)
    draw_palm(canvas, d, 276, 236, 192, 17, lean=-2, ambient=0.26)

    # side huts (slightly recessed)
    draw_hut(canvas, d, 98, 215, 78, 30, 46, 230, 239, ambient=0.16, ladder=False)
    draw_hut(canvas, d, 298, 213, 82, 31, 48, 229, 239, ambient=0.14, ladder=False)
    # center stilted house
    draw_hut(canvas, d, 195, 200, 120, 34, 72, 220, 240, ambient=0.0, ladder=True)

    # colorful bunting swags between palms and home
    draw_bunting(d, (48, 192), (94, 215), (139, 200), n=7, flag_w=7.0, flag_h=9.2, color_offset=0)
    draw_bunting(d, (251, 200), (298, 215), (344, 186), n=7, flag_w=7.0, flag_h=9.2, color_offset=3)

    draw_ground_details(d)


def stepped_rect_pts(x1, y1, x2, y2, n=7, s=3):
    """Rectangle with concave redented (stepped) corners, Khmer molding feel."""
    return [
        (x1 + n, y1), (x2 - n, y1),
        (x2 - n, y1 + s), (x2 - s, y1 + s), (x2 - s, y1 + n), (x2, y1 + n),
        (x2, y2 - n), (x2 - s, y2 - n), (x2 - s, y2 - s), (x2 - n, y2 - s), (x2 - n, y2),
        (x1 + n, y2), (x1 + n, y2 - s), (x1 + s, y2 - s), (x1 + s, y2 - n), (x1, y2 - n),
        (x1, y1 + n), (x1 + s, y1 + n), (x1 + s, y1 + s), (x1 + n, y1 + s),
    ]


def card_shadow_layer(rects):
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(layer)
    for x1, y1, tw, th in rects:
        pts = stepped_rect_pts(x1, y1 + 2.4, x1 + tw, y1 + th + 2.4, n=8, s=3)
        sd.polygon(scaled_pts(pts), fill=CARD_SHADOW + (88,))
    return layer.filter(ImageFilter.GaussianBlur(3.2 * S))


def draw_card(img, d, x1, y1, tw, th, label, label_cy=None):
    x2, y2 = x1 + tw, y1 + th
    pts = stepped_rect_pts(x1, y1, x2, y2, n=8, s=3)
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).polygon(scaled_pts(pts), fill=255)

    # cream fill gradient
    grad = Image.new("RGB", (W * S, H * S), CARD_BOT)
    gd = ImageDraw.Draw(grad)
    gy0, gy1 = int(y1 * S), int(y2 * S)
    for y in range(gy0, gy1 + 1):
        t = (y - gy0) / max(1, gy1 - gy0)
        c = lerp(CARD_TOP, CARD_BOT, t)
        gd.line([(int(x1 * S), y), (int(x2 * S), y)], fill=c)
    img.paste(grad, (0, 0), mask)

    # wood border
    d.line(scaled_pts(pts + [pts[0]]), fill=CARD_BORDER + (255,), width=max(1, int(1.4 * S)),
           joint="curve")
    # inner cream highlight line
    inner = stepped_rect_pts(x1 + 2.0, y1 + 2.0, x2 - 2.0, y2 - 2.0, n=7, s=2)
    d.line(scaled_pts(inner + [inner[0]]), fill=(255, 252, 238, 190),
           width=max(1, int(0.8 * S)), joint="curve")

    # thatch eave strip along the top (a small roof-lintel nod)
    d.rectangle(P(x1 + 12, y1 + 1.4) + P(x2 - 12, y1 + 4.4), fill=THATCH + (245,))
    d.line(scaled_pts([(x1 + 12, y1 + 4.4), (x2 - 12, y1 + 4.4)]), fill=THATCH_DARK + (230,),
           width=max(1, int(0.8 * S)))
    x = x1 + 14.0
    while x < x2 - 14:
        d.polygon(scaled_pts([(x, y1 + 4.2), (x + 3.4, y1 + 4.2), (x + 1.7, y1 + 5.9)]),
                  fill=THATCH_DARK + (225,))
        x += 6.0

    # gauge
    cy = y1 + th / 2.0
    gx = x1 + 44
    r_out = 24
    d.ellipse(P(gx - r_out, cy - r_out) + P(gx + r_out, cy + r_out), fill=RING_DISC + (255,))
    d.ellipse(P(gx - r_out, cy - r_out) + P(gx + r_out, cy + r_out),
              outline=CARD_BORDER + (255,), width=max(1, int(1.1 * S)))
    w_ring = 6.5
    d.ellipse(P(gx - r_out + 4.5, cy - r_out + 4.5) + P(gx + r_out - 4.5, cy + r_out - 4.5),
              outline=TRACK + (255,), width=max(1, int(w_ring * S)))
    # start tick at 12 o'clock
    d.line(scaled_pts([(gx, cy - r_out + 1.2), (gx, cy - r_out + 6.4)]),
           fill=CARD_BORDER + (220,), width=max(1, int(1.2 * S)))

    # static label
    ft = ImageFont.truetype(FONT_MED, int(14 * S))
    ly = label_cy if label_cy is not None else cy
    draw_tracked(d, (x1 + 82) * S, ly * S, label, ft, BROWN_LABEL + (255,),
                 tracking=2.0 * S, anchor_v="m")
    return (gx, cy)


def draw_background():
    img = vgrad(W * S, H * S, BG_STOPS).convert("RGBA")

    # soft sunlit glow behind the time and warm glow over the village
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(P(195 - 170, 102 - 150) + P(195 + 170, 102 + 150), fill=(255, 250, 226, 86))
    gd.ellipse(P(195 - 150, 214 - 62) + P(195 + 150, 214 + 62), fill=(255, 238, 170, 58))
    glow = glow.filter(ImageFilter.GaussianBlur(34 * S))
    img = Image.alpha_composite(img, glow)

    # soft swirls and background leaves
    img = Image.alpha_composite(img, draw_swirls())

    d = ImageDraw.Draw(img, "RGBA")

    # date rule under the date and small center bloom
    draw_rule(d)

    # golden corner flowers
    draw_corner_flowers(d)

    # Khmer village scene
    draw_rule_and_village(img, d)
    d = ImageDraw.Draw(img, "RGBA")

    # veranda cards
    rects = [
        (34, 236, 322, 61),
        (24, 305, 342, 61),
        (14, 374, 220, 61),
    ]
    img = Image.alpha_composite(img, card_shadow_layer(rects))
    d = ImageDraw.Draw(img, "RGBA")
    card_labels = [
        ("BATTERY", 34, 236, 322, 61, None),
        ("STEPS", 24, 305, 342, 61, None),
        ("HEART RATE", 14, 374, 220, 61, 388.0),
    ]
    for label, x1, y1, tw, th, label_cy in card_labels:
        draw_card(img, d, x1, y1, tw, th, label, label_cy)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


# ---------------- Dynamic layers (mockup + assets) ----------------

def draw_tracked(d, x, y, text, font, fill, tracking=0.0, anchor_v="l"):
    widths = [font.getlength(ch) for ch in text]
    bb = font.getbbox(text, anchor="ls")
    y_base = y
    if anchor_v == "m":
        y_base = y - (bb[1] + bb[3]) / 2.0
    cx = x
    for ch, wch in zip(text, widths):
        d.text((cx, y_base), ch, font=font, fill=fill, anchor="ls")
        cx += wch + tracking


def make_arc_layer(gauges):
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for gx, cy, frac, color in gauges:
        r = 24 - 4.5
        width = 6.5
        start = -90.0
        end = start + 360.0 * frac
        box = [(gx - r) * S, (cy - r) * S, (gx + r) * S, (cy + r) * S]
        d.arc(box, start, end, fill=color + (255,), width=int(round(width * S)))
        cr = width / 2.0
        for ang in (start, end):
            ex = gx + r * math.cos(math.radians(ang))
            ey = cy + r * math.sin(math.radians(ang))
            d.ellipse([(ex - cr) * S, (ey - cr) * S, (ex + cr) * S, (ey + cr) * S],
                      fill=color + (255,))
    return layer.resize((W, H), Image.LANCZOS)


def icon_layer(kind, color):
    """Draw a 28x28 metric icon on an 80px canvas."""
    size = 80
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = color + (255,)
    if kind == "battery":
        pts = [(48, 8), (24, 42), (38, 42), (30, 70), (57, 34), (43, 34)]
        d.polygon(pts, fill=col)
    elif kind == "steps":
        for (cx_f, top, ang) in ((23, 12, -6), (57, 20, 6)):
            foot = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            fd = ImageDraw.Draw(foot)
            fd.ellipse([cx_f - 12, top, cx_f + 12, top + 26], fill=col)
            fd.rounded_rectangle([cx_f - 7, top + 16, cx_f + 7, top + 38], radius=6, fill=col)
            fd.ellipse([cx_f - 9, top + 28, cx_f + 9, top + 46], fill=col)
            foot = foot.rotate(ang, resample=Image.BICUBIC, center=(cx_f, top + 26))
            img.alpha_composite(foot)
    elif kind == "heart":
        d.ellipse([17, 18, 43, 44], fill=col)
        d.ellipse([37, 18, 63, 44], fill=col)
        d.polygon([(20, 36), (60, 36), (40, 68)], fill=col)
        d.ellipse([22, 34, 58, 54], fill=col)
    return img.resize((28, 28), Image.LANCZOS)


def runner_icon(size=28, color=RUN_INK):
    canvas = 80
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = color + (255,)

    def limb(pts, width):
        d.line(pts, fill=col, width=int(round(width)), joint="curve")
        r = width / 2.0
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    d.ellipse([44, 7, 62, 25], fill=col)
    limb([(47, 30), (35, 47)], 11)
    limb([(47, 32), (60, 38), (65, 27)], 8.5)
    limb([(43, 33), (29, 39), (21, 35)], 8.5)
    limb([(35, 47), (50, 51), (56, 66)], 9.5)
    limb([(35, 47), (26, 58), (12, 62)], 9.5)
    return img.resize((size, size), Image.LANCZOS)


def run_button_image():
    """134 x 61 golden RUN gate with runner icon and label (RGBA)."""
    bw, bh = 134, 61
    mask = Image.new("L", (bw * S, bh * S), 0)
    pts = stepped_rect_pts(0.75, 0.75, bw - 0.75, bh - 0.75, n=8, s=3)
    ImageDraw.Draw(mask).polygon(scaled_pts(pts), fill=255)
    grad = Image.new("RGB", (bw * S, bh * S), RUN_BOT)
    gd = ImageDraw.Draw(grad)
    for y in range(bh * S):
        t = y / max(1, bh * S - 1)
        c = lerp(RUN_TOP, RUN_BOT, t)
        gd.line([(0, y), (bw * S, y)], fill=c)
    shape = Image.new("RGBA", (bw * S, bh * S), (0, 0, 0, 0))
    shape.paste(grad.convert("RGBA"), (0, 0), mask)
    sd = ImageDraw.Draw(shape)
    sd.line(scaled_pts(pts + [pts[0]]), fill=RUN_BORDER + (255,),
            width=max(1, int(1.4 * S)), joint="curve")
    sd.line(scaled_pts([(23, 4.6), (bw - 23, 4.6)]), fill=RUN_HI + (150,),
            width=max(1, int(1.1 * S)))
    sd.line(scaled_pts([(22, bh - 4.5), (bw - 22, bh - 4.5)]), fill=(150, 96, 22, 95),
            width=max(1, int(1.2 * S)))
    btn = shape.resize((bw, bh), Image.LANCZOS)

    icon = runner_icon(28, RUN_INK)
    font = ImageFont.truetype(FONT_BOLD, 19)
    tracking = 2.0
    run_w = sum(font.getlength(ch) + tracking for ch in "RUN") - tracking
    group_w = 28 + 7 + run_w
    x0 = (bw - group_w) / 2.0
    btn.alpha_composite(icon, (int(round(x0)), int(round((bh - 28) / 2.0))))
    d = ImageDraw.Draw(btn, "RGBA")
    bb = font.getbbox("RUN", anchor="ls")
    ybase = bh / 2.0 - (bb[1] + bb[3]) / 2.0
    cx = x0 + 28 + 7
    for ch in "RUN":
        d.text((cx, ybase), ch, font=font, fill=RUN_INK + (255,), anchor="ls")
        cx += font.getlength(ch) + tracking
    return btn


def compose_gauge_icons(base):
    icons = [
        ("battery", 34 + 44, 236 + 30.5, BATTERY),
        ("steps", 24 + 44, 305 + 30.5, STEPS),
        ("heart", 14 + 44, 374 + 30.5, HEART),
    ]
    for kind, gx, cy, color in icons:
        ic = icon_layer(kind, color)
        base.alpha_composite(ic, (int(gx - 14), int(cy - 14)))


def draw_mockup(bg):
    img = bg.convert("RGBA")

    # gauge arcs (battery 82%, steps 6,240 / 8,000 = 78%, heart 72 / 150 = 48%)
    arcs = make_arc_layer([
        (34 + 44, 236 + 30.5, 0.82, BATTERY),
        (24 + 44, 305 + 30.5, 6240 / 8000.0, STEPS),
        (14 + 44, 374 + 30.5, 72 / 150.0, HEART),
    ])
    img = Image.alpha_composite(img, arcs)
    compose_gauge_icons(img)
    d = ImageDraw.Draw(img, "RGBA")

    # date
    date_font = ImageFont.truetype(FONT_MED, 16)
    def tracked_w(text, font, tracking):
        return sum(font.getlength(ch) + tracking for ch in text) - tracking
    dw = tracked_w("SAT 20 DEC", date_font, 3.0)
    draw_tracked(d, (W - dw) / 2.0, 26, "SAT 20 DEC", date_font, DATE + (255,), tracking=3.0)

    # time 10:09 with warm amber colon
    size = 156
    ft_time = ImageFont.truetype(FONT_COND, size)
    ft_time.set_variation_by_axes([75, 700])
    parts = [("10", INK), (":", COLON), ("09", INK)]
    adv = sum(ft_time.getlength(p[0]) for p in parts)
    bb_full = ft_time.getbbox("10:09")
    center_y = 102
    origin_x = (W - adv) / 2.0 - bb_full[0]
    origin_y = center_y - (bb_full[1] + bb_full[3]) / 2.0
    x = origin_x
    for text, col in parts:
        d.text((x, origin_y), text, font=ft_time, fill=col + (255,), anchor="la")
        x += ft_time.getlength(text)

    # battery value
    f_val = ImageFont.truetype(FONT_BOLD, 31)
    f_unit = ImageFont.truetype(FONT_MED, 14)
    cy = 236 + 30.5
    right = 34 + 322 - 22
    bb = f_val.getbbox("82%", anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    d.text((right, ybase), "82%", font=f_val, fill=INK + (255,), anchor="rs")

    # steps value: "6,240" bold plus "/ 8,000" goal
    f_step_main = ImageFont.truetype(FONT_BOLD, 29)
    f_step_goal = ImageFont.truetype(FONT_MED, 16)
    cy = 305 + 30.5
    right = 24 + 342 - 22
    bb = f_step_main.getbbox("6,240", anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    goal_text = "/ 8,000"
    gw = f_step_goal.getlength(goal_text)
    d.text((right, ybase), goal_text, font=f_step_goal, fill=GOAL + (255,), anchor="rs")
    d.text((right - gw - 5, ybase), "6,240", font=f_step_main, fill=INK + (255,), anchor="rs")

    # heart panel: stacked label (baked at y 388) + value centered at y 413
    f_hr = ImageFont.truetype(FONT_BOLD, 28)
    cy = 413.0
    bb = f_hr.getbbox("72", anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    d.text((96, ybase), "72", font=f_hr, fill=INK + (255,), anchor="ls")
    uw = f_hr.getlength("72")
    d.text((96 + uw + 6, ybase + 1), "BPM", font=f_unit, fill=HEART_UNIT + (255,), anchor="ls")

    # RUN button asset
    img.alpha_composite(run_button_image(), (242, 374))
    return img.convert("RGB")


def main():
    bg = draw_background()
    bg.save(os.path.join(HERE, "background.png"))
    mock = draw_mockup(bg)
    mock.save(os.path.join(HERE, "mockup.png"))
    mock.resize((W * 2, H * 2), Image.LANCZOS).save(os.path.join(HERE, "preview@2x.png"))

    assets = os.path.join(HERE, "assets", "bip6.s")
    os.makedirs(assets, exist_ok=True)
    for kind, color in (("battery", BATTERY), ("steps", STEPS), ("heart", HEART)):
        icon_layer(kind, color).save(os.path.join(assets, f"icon_{kind}.png"))
    run_button_image().save(os.path.join(assets, "btn_run.png"))

    dig_dir = os.path.join(assets, "digits")
    os.makedirs(dig_dir, exist_ok=True)
    ft_time = ImageFont.truetype(FONT_COND, 156)
    ft_time.set_variation_by_axes([75, 700])
    for digit in "0123456789":
        cell = Image.new("RGBA", (68, 116), (0, 0, 0, 0))
        ImageDraw.Draw(cell).text((0, -35), digit, font=ft_time, fill=INK + (255,), anchor="la")
        cell.save(os.path.join(dig_dir, f"{digit}.png"))
    colon = Image.new("RGBA", (40, 116), (0, 0, 0, 0))
    ImageDraw.Draw(colon).text((0, -35), ":", font=ft_time, fill=COLON + (255,), anchor="la")
    colon.save(os.path.join(dig_dir, "colon.png"))
    print("rendered", bg.size, mock.size)


if __name__ == "__main__":
    main()
