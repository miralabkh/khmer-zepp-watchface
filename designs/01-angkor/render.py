#!/usr/bin/env python3
"""Render the 01-angkor watch face assets.

Produces (all inside this folder):
  background.png        390 x 450  clean static plate (dawn sky, green landscape, temple silhouette)
  mockup.png            390 x 450  finished preview with sample values
  preview@2x.png        780 x 900  double resolution preview
  run-button.png        100 x 50   RUN pill, normal state (RGBA)
  run-button-press.png  100 x 50   RUN pill, pressed state (RGBA)

Design target: Amazfit Bip 6, 390 x 450 square AMOLED, Zepp OS 5.0, API_LEVEL 4.2.
Only python3 + Pillow are required. Everything is drawn at 4x and downsampled.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 390, 450
S = 4  # supersampling factor for vector shapes and text
MW, MH = W * S, H * S

# ---------------------------------------------------------------- palette (hex)
# Sky (deep dawn teal, dark enough for sandstone text at the top)
BG_TOP = (7, 19, 23)        # #071317
BG_MID = (11, 30, 34)       # #0B1E22
BG_LOW = (16, 40, 42)       # #10282A
BG_HORIZON = (25, 48, 43)   # #19302B
GLOW = (246, 158, 96)       # #F69E60 warm dawn peach-amber added at low alpha

# Landscape greens (sunlit far field to deep shadow foreground)
FAR_HILL_TOP = (38, 72, 60)      # #26483C
FAR_HILL_BOT = (26, 55, 46)      # #1A372E
MID_FIELD_TOP = (72, 126, 72)    # #487E48
MID_FIELD_MID = (58, 110, 64)    # #3A6E40
MID_FIELD_BOT = (34, 72, 48)     # #224830
FG_TOP = (44, 90, 56)            # #2C5A38
FG_MID = (24, 55, 36)            # #183724
FG_LOW = (11, 28, 18)            # #0B1C12
FG_BOT = (7, 17, 11)             # #07110B
FAR_TREE = (38, 76, 62)          # #264C3E
BROADLEAF = (24, 59, 44)         # #183B2C
BROADLEAF_ALT = (30, 68, 50)     # #1E4432
PALM_FAR = (22, 54, 38)          # #163626
PALM_NEAR = (14, 38, 26)         # #0E261A
BUSH = (18, 46, 33)              # #122E21

SILHOUETTE = (12, 15, 11)   # #0C0F0B deep earth shadow
RIM = (244, 176, 106)       # #F4B06A first-light edge on tower tops

TIME_COLOR = (243, 232, 211)     # #F3E8D3 warm sandstone
DATE_COLOR = (214, 200, 176)     # #D6C8B0 muted sand (date + battery)
LABEL_COLOR = (200, 186, 160)    # #C8BAA0
VALUE_COLOR = (237, 224, 200)    # #EDE0C8
RULE_COLOR = (224, 162, 96)      # #E0A260
AMBER = (208, 139, 71)           # #D08B47 progress fill + RUN button
AMBER_LIGHT = (238, 184, 118)    # #EEB876 percent text
TRACK_COLOR = (84, 96, 74)       # #54604A progress track (muted green)
INK_DARK = (23, 17, 12)          # #17110C text/icon on amber
PRESS_AMBER = (178, 118, 60)     # #B2763C RUN pressed fill

# Geometry (1x pixels, 390 x 450)
CX = 195.0
GROUND_Y = 340.0
SAFE = 14.0  # minimum content margin from screen edges

# Temple terraces / galleries (x0, y0, x1, y1)
TERRACES = [
    (46, 331, 344, 340),   # lowest terrace, 298 wide
    (74, 323, 316, 331),   # second terrace
    (112, 315, 278, 323),  # third terrace
    (74, 311, 132, 323),   # left gallery block
    (258, 311, 316, 323),  # right gallery block
    (82, 307, 126, 311),   # left gallery roof cap
    (264, 307, 308, 311),  # right gallery roof cap
    (166, 305, 224, 315),  # central shrine plinth
    (176, 300, 214, 305),  # central plinth cap
]

# Towers: (cx, base_y, tip_y, half_width_at_pedestal_base)
TOWERS = [
    (195, 313, 217, 18.0),  # central lotus-bud tower
    (150, 315, 247, 14.0),  # inner left
    (240, 315, 247, 14.0),  # inner right
    (104, 311, 263, 11.0),  # outer left
    (286, 311, 263, 11.0),  # outer right
]

# Footer geometry (1x pixels)
STEPS_LABEL_TOP = 368.0
STEPS_VALUE_TOP = 381.0
BAR_X, BAR_Y, BAR_W, BAR_H = 36.0, 411.0, 206.0, 6.0
RUN_X, RUN_Y, RUN_W, RUN_H = 250.0, 368.0, 100.0, 50.0

# Battery status (top right, same row as the date)
BAT_X, BAT_Y, BAT_W, BAT_H = 289.0, 170.0, 24.0, 13.0
BAT_NUB_X, BAT_NUB_Y, BAT_NUB_W, BAT_NUB_H = 313.0, 173.0, 3.0, 7.0
BAT_FILL_X, BAT_FILL_Y, BAT_FILL_H = 292.0, 173.0, 7.0
BAT_FILL_MAX_W = 18.0

# Sample values
SAMPLE_STEPS = 6240
SAMPLE_GOAL = 8000
SAMPLE_BATTERY = 82

# ---------------------------------------------------------------- typography
FONT_PATH = "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf"


def load_font(size_px, weight=400, width=100):
    """Load Ubuntu Sans variable font at 1x size_px, rendered at master scale."""
    font = ImageFont.truetype(FONT_PATH, int(round(size_px * S)))
    try:
        font.set_variation_by_axes([width, weight])
    except Exception:
        pass
    return font


# ---------------------------------------------------------------- utilities


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def color_at(y, stops, use_smooth=True):
    for i in range(len(stops) - 1):
        y0, c0 = stops[i]
        y1, c1 = stops[i + 1]
        if y <= y1:
            t = (y - y0) / (y1 - y0) if y1 > y0 else 0.0
            if use_smooth:
                t = smoothstep(t)
            else:
                t = max(0.0, min(1.0, t))
            return tuple(lerp(c0[k], c1[k], t) for k in range(3))
    return stops[-1][1]


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


# ---------------------------------------------------------------- sky


GRAD_STOPS = [
    (0.0, BG_TOP),
    (120.0, BG_MID),
    (210.0, BG_LOW),
    (290.0, BG_HORIZON),
    (450.0, BG_HORIZON),
]

GLOW_CY = 302.0
GLOW_RX = 205.0
GLOW_RY = 95.0


def make_sky():
    """Deep dawn teal sky with a low peach glow behind the temple.

    Computed at 2x in pure python, then upscaled to the 4x master.
    """
    w2, h2 = W * 2, H * 2
    data = bytearray(w2 * h2 * 3)
    idx = 0
    for py in range(h2):
        y1 = (py + 0.5) / 2.0
        base_r, base_g, base_b = color_at(y1, GRAD_STOPS, use_smooth=True)
        dy = (y1 - GLOW_CY) / GLOW_RY
        dy2 = dy * dy
        band = 0.09 * math.exp(-(((y1 - 306.0) / 62.0) ** 2))
        for px in range(w2):
            x1 = (px + 0.5) / 2.0
            dx = (x1 - CX) / GLOW_RX
            r2 = dx * dx + dy2
            g = 0.40 * math.exp(-1.55 * r2) + 0.10 * math.exp(-4.5 * r2) + band
            r = base_r + GLOW[0] * g
            gg = base_g + GLOW[1] * g
            b = base_b + GLOW[2] * g
            data[idx] = 255 if r > 255 else (0 if r < 0 else int(r + 0.5))
            data[idx + 1] = 255 if gg > 255 else (0 if gg < 0 else int(gg + 0.5))
            data[idx + 2] = 255 if b > 255 else (0 if b < 0 else int(b + 0.5))
            idx += 3
    img = Image.frombytes("RGB", (w2, h2), bytes(data))
    return img.resize((MW, MH), Image.BICUBIC)


# ---------------------------------------------------------------- temple

def bud_curve(u):
    """Lotus-bud half-width profile, u in [0, 1] from base to tip. No pinched neck."""
    if u <= 0.14:
        return 0.80 + 0.08 * math.sin(math.pi * 0.5 * u / 0.14)
    k = (u - 0.14) / 0.86
    return 0.88 * (max(0.0, math.cos(math.pi * 0.5 * k)) ** 1.08)


def tower_polygon(cx, base_y, tip_y, half_w):
    """Angkor-style prasat silhouette: stepped pedestal, lotus-bud spire."""
    h = base_y - tip_y
    pts = []

    # Stepped pedestal built upward on the right side.
    tiers = [
        (0.000, 1.00),
        (0.065, 1.00),
        (0.065, 0.92),
        (0.130, 0.92),
        (0.130, 0.85),
        (0.195, 0.85),
        (0.195, 0.80),
        (0.250, 0.80),
    ]
    for t, wf in tiers:
        pts.append((cx + half_w * wf, base_y - t * h))

    # Lotus bud, sampled continuously.
    bud_start = 0.250
    bud_len = 1.0 - bud_start
    steps = 40
    for i in range(1, steps + 1):
        u = i / steps
        wf = bud_curve(u)
        y = tip_y + (1.0 - u) * bud_len * h
        pts.append((cx + half_w * wf, y))

    # Mirror for left side.
    left = [(2 * cx - x, y) for x, y in reversed(pts)]
    return pts + left


def temple_shapes():
    tower_polys = []
    for cx, base_y, tip_y, half_w in TOWERS:
        tower_polys.append(tower_polygon(cx, base_y, tip_y, half_w))
    base_polys = []
    for x0, y0, x1, y1 in TERRACES:
        base_polys.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return tower_polys, base_polys


# ---------------------------------------------------------------- landscape


def far_hills_y(x):
    return 331.0 + 4.5 * math.sin(x / 44.0 + 0.4) + 2.0 * math.sin(x / 17.0 + 2.2)


def mid_field_y(x):
    return 343.0 + 4.2 * math.sin(x / 55.0 + 2.0) + 1.8 * math.sin(x / 23.0 + 0.7)


def foreground_y(x):
    return 357.0 + 3.2 * math.sin(x / 58.0 + 4.0) + 1.4 * math.sin(x / 21.0 + 1.1)


def curve_points(fn, step=2.0):
    pts = []
    x = 0.0
    while x < W:
        pts.append((x, fn(x)))
        x += step
    pts.append((float(W), fn(W)))
    return pts


def fill_gradient_polygon(layer, top_pts, stops):
    """Fill from a wavy top curve down to the bottom with a vertical gradient."""
    poly = top_pts + [(float(W), float(H)), (0.0, float(H))]
    mask = Image.new("L", (MW, MH), 0)
    ImageDraw.Draw(mask).polygon(sc(poly), fill=255)

    strip = Image.new("RGB", (1, H))
    sp = strip.load()
    for y in range(H):
        col = color_at(y, stops, use_smooth=False)
        sp[0, y] = tuple(int(round(c)) for c in col)
    grad = strip.resize((MW, MH), Image.BILINEAR).convert("RGBA")
    layer.paste(grad, (0, 0), mask)


def capsule(draw, p0, p1, width, fill):
    """Round-capped line segment in master coordinates."""
    x0, y0 = p0
    x1, y1 = p1
    draw.line([x0, y0, x1, y1], fill=fill, width=int(round(width)))
    rad = width / 2.0
    draw.ellipse([x0 - rad, y0 - rad, x0 + rad, y0 + rad], fill=fill)
    draw.ellipse([x1 - rad, y1 - rad, x1 + rad, y1 + rad], fill=fill)


def draw_canopy(layer, cx, cy, r, color, alpha=255):
    """Rounded broadleaf canopy made of overlapping lobes (1x coords)."""
    draw = ImageDraw.Draw(layer)
    lobes = [
        (0.0, 0.0, 1.0),
        (-0.64, 0.26, 0.62),
        (0.62, 0.18, 0.68),
        (0.14, -0.48, 0.56),
        (-0.30, -0.34, 0.52),
    ]
    fill = color + (alpha,)
    for ox, oy, rr in lobes:
        x0 = (cx + ox * r - rr * r) * S
        y0 = (cy + oy * r - rr * r) * S
        x1 = (cx + ox * r + rr * r) * S
        y1 = (cy + oy * r + rr * r) * S
        draw.ellipse([x0, y0, x1, y1], fill=fill)


def draw_sugar_palm(layer, base_x, base_y, height, lean, crown_scale, color):
    """Cambodian sugar palm silhouette: curved trunk with a fan crown (1x coords)."""
    draw = ImageDraw.Draw(layer)
    top_x = base_x + lean
    top_y = base_y - height * 0.78
    ctrl_x = base_x + lean * 0.25
    ctrl_y = base_y - height * 0.42

    px, py = base_x, base_y
    segs = 16
    for i in range(1, segs + 1):
        t = i / segs
        x = (1 - t) ** 2 * base_x + 2 * (1 - t) * t * ctrl_x + t * t * top_x
        y = (1 - t) ** 2 * base_y + 2 * (1 - t) * t * ctrl_y + t * t * top_y
        w = lerp(3.4, 1.9, t) * (0.75 + 0.25 * crown_scale)
        capsule(draw, (px * S, py * S), (x * S, y * S), w * S, color)
        px, py = x, y

    L = 24.0 * crown_scale
    angles = [-172, -143, -114, -86, -58, -29, 0, 24]
    for deg in angles:
        a = math.radians(deg)
        dx, dy = math.cos(a), math.sin(a)
        p0 = (top_x, top_y)
        p1 = (top_x + dx * L * 0.56, top_y + dy * L * 0.54 - L * 0.03)
        p2 = (top_x + dx * L, top_y + dy * L * 0.94 + L * 0.22)
        capsule(draw, (p0[0] * S, p0[1] * S), (p1[0] * S, p1[1] * S), 2.9 * crown_scale * S, color)
        capsule(draw, (p1[0] * S, p1[1] * S), (p2[0] * S, p2[1] * S), 2.0 * crown_scale * S, color)

    r = 2.9 * crown_scale
    draw.ellipse([(top_x - r) * S, (top_y - r) * S, (top_x + r) * S, (top_y + r) * S], fill=color)


def draw_grass_tufts(layer, xs, base_fn, base_offset, seed, max_h=5.0, colors=None):
    rng = random.Random(seed)
    draw = ImageDraw.Draw(layer)
    if colors is None:
        colors = [(36, 74, 48, 235), (24, 56, 38, 235), (52, 92, 58, 220)]
    for x in xs:
        y0 = base_fn(x) + base_offset + rng.uniform(-1.5, 1.5)
        for _ in range(rng.randint(2, 3)):
            dx_tip = rng.uniform(-2.8, 2.8)
            h = rng.uniform(2.0, max_h)
            col = rng.choice(colors)
            draw.line(
                [x * S, y0 * S, (x + dx_tip) * S, (y0 - h) * S],
                fill=col,
                width=max(1, int(round(1.0 * S))),
            )


def build_landscape(master):
    """Composite landscape and temple layers onto the 4x sky master (RGBA)."""
    # ---- far hills: hazy green horizon band ----
    hills = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    far_pts = curve_points(far_hills_y)
    fill_gradient_polygon(
        hills, far_pts,
        [(316.0, FAR_HILL_TOP), (338.0, (29, 60, 51)), (380.0, FAR_HILL_BOT), (450.0, (18, 40, 34))],
    )

    # Distant tree canopies along the far crest.
    distant = [
        (6, 7), (20, 9), (36, 6), (55, 8), (72, 6), (90, 7),
        (118, 6), (268, 6),
        (300, 7), (320, 9), (338, 6), (356, 8), (374, 9), (386, 6),
    ]
    for tx, tr in distant:
        draw_canopy(hills, tx, far_hills_y(tx) - tr * 0.35, tr, FAR_TREE)
    master = Image.alpha_composite(master, hills)

    # ---- sunlit mid field ----
    mid = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    mid_pts = curve_points(mid_field_y)
    fill_gradient_polygon(
        mid, mid_pts,
        [(332.0, MID_FIELD_TOP), (344.0, MID_FIELD_MID), (356.0, (38, 78, 48)), (375.0, MID_FIELD_BOT), (450.0, (20, 44, 30))],
    )
    master = Image.alpha_composite(master, mid)

    # ---- mid-distance broadleaf trees at the sides (behind palms and temple) ----
    trees = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    draw_canopy(trees, 14, 329, 16, BROADLEAF)
    draw_canopy(trees, 32, 339, 11, BROADLEAF_ALT)
    draw_canopy(trees, 376, 328, 16, BROADLEAF)
    draw_canopy(trees, 356, 340, 11, BROADLEAF_ALT)
    draw_canopy(trees, 6, 344, 12, BROADLEAF_ALT)
    draw_canopy(trees, 386, 343, 12, BROADLEAF_ALT)
    master = Image.alpha_composite(master, trees)

    # ---- sugar palms framing the temple ----
    palms = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    draw_sugar_palm(palms, 29, 360, 88, 5, 1.02, PALM_FAR + (255,))
    draw_sugar_palm(palms, 365, 360, 92, -6, 1.06, PALM_FAR + (255,))
    draw_sugar_palm(palms, 61, 364, 68, -3, 0.84, PALM_NEAR + (255,))
    draw_sugar_palm(palms, 331, 364, 70, 3, 0.86, PALM_NEAR + (255,))
    master = Image.alpha_composite(master, palms)

    # ---- temple: rim light, solid silhouette ----
    tower_polys, base_polys = temple_shapes()
    rim_layer = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim_layer)
    for poly in tower_polys:
        rd.polygon(sc([(x, y - 0.95) for x, y in poly]), fill=RIM + (225,))
    master = Image.alpha_composite(master, rim_layer)

    solid_layer = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(solid_layer)
    for poly in base_polys:
        sd.polygon(sc(poly), fill=SILHOUETTE + (255,))
    for poly in tower_polys:
        sd.polygon(sc(poly), fill=SILHOUETTE + (255,))
    master = Image.alpha_composite(master, solid_layer)

    # ---- near foreground field (below the temple base, dark behind footer text) ----
    fg = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    fg_pts = curve_points(foreground_y)
    fill_gradient_polygon(
        fg, fg_pts,
        [
            (348.0, FG_TOP),
            (360.0, (35, 76, 48)),
            (372.0, FG_MID),
            (390.0, (17, 42, 28)),
            (415.0, FG_LOW),
            (450.0, FG_BOT),
        ],
    )
    master = Image.alpha_composite(master, fg)

    # ---- foreground grass tufts on the crest, plus a few at the temple base ----
    grass = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    rng = random.Random(2026)
    crest_xs = []
    x = 2.0
    while x < W - 2:
        crest_xs.append(x)
        x += rng.uniform(4.0, 9.5)
    draw_grass_tufts(grass, crest_xs, foreground_y, 0.6, 2026, max_h=5.2)

    # Sparse tufts in front of the lowest terrace to root the temple in the field.
    base_tufts = [52, 64, 76, 121, 172, 219, 270, 305, 324, 338]
    draw_grass_tufts(
        grass, base_tufts,
        lambda _x: 345.0, 0.0, 77, max_h=4.2,
        colors=[(22, 52, 35, 230), (30, 64, 42, 225), (16, 42, 29, 230)],
    )
    master = Image.alpha_composite(master, grass)

    # ---- side shrubs framing the bottom corners ----
    shrubs = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    draw_canopy(shrubs, 10, 362, 14, BUSH)
    draw_canopy(shrubs, 382, 360, 14, BUSH)
    master = Image.alpha_composite(master, shrubs)

    return master


def build_plate():
    """Returns 4x master RGB of the clean static plate."""
    master = make_sky().convert("RGBA")

    # Small amber accent rule between date row and motif (sits on the sky).
    rule = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rule)
    rd.rounded_rectangle(
        [(195 - 13) * S, 196.0 * S, (195 + 13) * S, 197.4 * S],
        radius=1.0 * S,
        fill=RULE_COLOR + (240,),
    )
    master = Image.alpha_composite(master, rule)

    master = build_landscape(master)
    return master.convert("RGB")


# ---------------------------------------------------------------- mockup text


def text_width(font, text, tracking=0.0):
    w = sum(font.getlength(ch) for ch in text)
    if len(text) > 1:
        w += tracking * (len(text) - 1)
    return w


def draw_tracked(layer, text, font, x_left, ink_top, fill, tracking=0.0, anchor="left"):
    """Draw text with letter spacing, aligned by ink top. Returns ink width."""
    draw = ImageDraw.Draw(layer)
    width = text_width(font, text, tracking)
    bbox = font.getbbox(text, anchor="ls")
    baseline = ink_top - bbox[1]
    if anchor == "center":
        x = x_left - width / 2.0
    elif anchor == "right":
        x = x_left - width
    else:
        x = x_left
    for ch in text:
        draw.text((x, baseline), ch, font=font, fill=fill, anchor="ls")
        x += font.getlength(ch) + tracking
    return width


def draw_battery(layer, level_pct):
    """Minimal battery glyph + percent, top right of the date row."""
    draw = ImageDraw.Draw(layer)

    def r(v):
        return v * S

    # Body outline.
    draw.rounded_rectangle(
        [r(BAT_X), r(BAT_Y), r(BAT_X + BAT_W), r(BAT_Y + BAT_H)],
        radius=r(3.0),
        outline=DATE_COLOR + (235,),
        width=max(1, int(round(1.5 * S))),
    )
    # Nub.
    draw.rounded_rectangle(
        [r(BAT_NUB_X), r(BAT_NUB_Y), r(BAT_NUB_X + BAT_NUB_W), r(BAT_NUB_Y + BAT_NUB_H)],
        radius=r(1.0),
        fill=DATE_COLOR + (235,),
    )
    # Charge fill.
    ratio = max(0.0, min(1.0, level_pct / 100.0))
    fw = BAT_FILL_MAX_W * ratio
    if fw > 0.5:
        draw.rounded_rectangle(
            [r(BAT_FILL_X), r(BAT_FILL_Y), r(BAT_FILL_X + fw), r(BAT_FILL_Y + BAT_FILL_H)],
            radius=r(1.4),
            fill=AMBER + (255,),
        )
    # Percent text.
    pct_font = load_font(15, weight=500)
    draw_tracked(
        layer, f"{level_pct}%", pct_font, 350.0 * S, 171.2 * S,
        DATE_COLOR + (255,), tracking=0.4 * S, anchor="right",
    )


def draw_runner(layer, x, y, size, color):
    """Simple right-facing runner pictogram drawn in a size x size box (1x units)."""
    def P(ux, uy):
        return ((x + ux / 24.0 * size) * S, (y + uy / 24.0 * size) * S)

    draw = ImageDraw.Draw(layer)
    px_scale = size / 24.0 * S
    stroke = 2.25 * px_scale
    limb = 2.05 * px_scale

    # Head.
    hx, hy = P(15.6, 4.7)
    hr = 2.65 * px_scale
    draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=color)

    # Torso (leaning forward).
    capsule(draw, P(14.1, 8.9), P(10.2, 14.5), 3.0 * px_scale, color)

    # Back arm (bent, elbow back, hand driving up behind).
    capsule(draw, P(13.0, 9.4), P(9.3, 11.6), limb, color)
    capsule(draw, P(9.3, 11.6), P(6.2, 9.8), limb, color)

    # Front arm (bent, driving forward and up).
    capsule(draw, P(13.8, 9.3), P(17.4, 11.4), limb, color)
    capsule(draw, P(17.4, 11.4), P(18.9, 8.6), limb, color)

    # Back leg (extended behind, knee bent, foot lifted).
    capsule(draw, P(10.0, 14.8), P(6.6, 17.8), stroke * 0.92, color)
    capsule(draw, P(6.6, 17.8), P(3.1, 17.8), stroke * 0.92, color)

    # Front leg (knee forward, shin down, foot planted).
    capsule(draw, P(10.2, 14.6), P(14.6, 16.1), stroke * 0.92, color)
    capsule(draw, P(14.6, 16.1), P(15.2, 20.5), stroke * 0.92, color)
    capsule(draw, P(15.2, 20.5), P(17.8, 20.6), stroke * 0.92, color)


def draw_run_button(layer, pressed=False):
    """Amber RUN pill with runner icon + RUN label, positioned at RUN_X/Y."""
    draw = ImageDraw.Draw(layer)

    def r(v):
        return v * S

    fill = PRESS_AMBER if pressed else AMBER
    draw.rounded_rectangle(
        [r(RUN_X), r(RUN_Y), r(RUN_X + RUN_W), r(RUN_Y + RUN_H)],
        radius=r(RUN_H / 2.0),
        fill=fill + (255,),
    )

    icon_size = 24.0
    run_font = load_font(13.5, weight=640)
    label = "RUN"
    tracking = 2.0 * S
    t_width = text_width(run_font, label, tracking) / S
    gap = 6.5
    content_w = icon_size + gap + t_width
    start_x = RUN_X + (RUN_W - content_w) / 2.0
    cy = RUN_Y + RUN_H / 2.0

    icon_x = start_x
    icon_y = cy - icon_size / 2.0
    draw_runner(layer, icon_x, icon_y, icon_size, INK_DARK + (255,))

    # Vertically center the label's ink on the pill.
    bbox = run_font.getbbox(label, anchor="ls")
    ink_h = -bbox[1]
    text_top = cy * S - ink_h / 2.0
    draw_tracked(
        layer, label, run_font, (start_x + icon_size + gap) * S, text_top,
        INK_DARK + (255,), tracking=tracking, anchor="left",
    )


def draw_progress_bar(layer, ratio):
    """Rounded track + amber fill at BAR_X/Y/W/H."""
    draw = ImageDraw.Draw(layer)

    def r(v):
        return v * S

    draw.rounded_rectangle(
        [r(BAR_X), r(BAR_Y), r(BAR_X + BAR_W), r(BAR_Y + BAR_H)],
        radius=r(BAR_H / 2.0),
        fill=TRACK_COLOR + (255,),
    )
    ratio = max(0.0, min(1.0, ratio))
    if ratio > 0:
        fw = max(BAR_H, BAR_W * ratio)
        draw.rounded_rectangle(
            [r(BAR_X), r(BAR_Y), r(BAR_X + fw), r(BAR_Y + BAR_H)],
            radius=r(BAR_H / 2.0),
            fill=AMBER + (255,),
        )


def build_mockup(plate):
    layer = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))

    # Time: large, centered, airy light weight.
    time_font = load_font(130, weight=360)
    t_bbox = time_font.getbbox("10:09", anchor="ls")
    t_h = -t_bbox[1]
    time_top = 46.0 * S
    draw_tracked(
        layer, "10:09", time_font, CX * S, time_top,
        TIME_COLOR + (255,), tracking=-0.5 * S, anchor="center",
    )
    time_bottom = (time_top + t_h) / S

    # Date left, battery right on the same quiet status row.
    date_font = load_font(21, weight=450)
    draw_tracked(
        layer, "SUN 20 DEC", date_font, 36.0 * S, 169.0 * S,
        DATE_COLOR + (255,), tracking=3.4 * S, anchor="left",
    )
    draw_battery(layer, SAMPLE_BATTERY)

    # Steps block: label + percent, count / goal, progress bar.
    label_font = load_font(11.5, weight=500)
    pct_font = load_font(12, weight=580)
    value_font = load_font(24, weight=470)
    draw_tracked(
        layer, "STEPS", label_font, 36.0 * S, STEPS_LABEL_TOP * S,
        LABEL_COLOR + (255,), tracking=2.4 * S, anchor="left",
    )
    ratio = max(0.0, min(1.0, SAMPLE_STEPS / float(SAMPLE_GOAL)))
    pct = int(round(ratio * 100))
    draw_tracked(
        layer, f"{pct}%", pct_font, 242.0 * S, (STEPS_LABEL_TOP - 0.5) * S,
        AMBER_LIGHT + (255,), tracking=0.8 * S, anchor="right",
    )
    draw_tracked(
        layer, f"{SAMPLE_STEPS:,} / {SAMPLE_GOAL:,}", value_font, 36.0 * S,
        STEPS_VALUE_TOP * S, VALUE_COLOR + (255,), tracking=0.3 * S, anchor="left",
    )
    draw_progress_bar(layer, ratio)

    # RUN pill button.
    draw_run_button(layer, pressed=False)

    out = Image.alpha_composite(plate.convert("RGBA"), layer).convert("RGB")
    print(f"time ink: top={time_top / S:.1f} bottom={time_bottom:.1f} height={t_h / S:.1f}")
    return out, layer


# ---------------------------------------------------------------- export


def add_dither(img, amplitude, seed):
    rng = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            px[x, y] = (
                max(0, min(255, int(r + rng.uniform(-amplitude, amplitude) + 0.5))),
                max(0, min(255, int(g + rng.uniform(-amplitude, amplitude) + 0.5))),
                max(0, min(255, int(b + rng.uniform(-amplitude, amplitude) + 0.5))),
            )
    return img


def export(master, name, size, dither=0.42):
    img = master.resize(size, Image.LANCZOS)
    if dither:
        img = add_dither(img, dither, seed=sum(size) * 7)
    path = os.path.join(HERE, name)
    img.save(path, "PNG", optimize=True)
    print(f"wrote {name} {img.size}")


def export_button(name, pressed=False):
    layer = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    draw_run_button(layer, pressed=pressed)
    crop = layer.crop((int(RUN_X * S), int(RUN_Y * S), int((RUN_X + RUN_W) * S), int((RUN_Y + RUN_H) * S)))
    img = crop.resize((int(RUN_W), int(RUN_H)), Image.LANCZOS)
    path = os.path.join(HERE, name)
    img.save(path, "PNG", optimize=True)
    print(f"wrote {name} {img.size}")


def main():
    plate = build_plate()
    mockup, mock_layer = build_mockup(plate)

    export(plate, "background.png", (W, H))
    export(mockup, "mockup.png", (W, H))
    export(mockup, "preview@2x.png", (W * 2, H * 2))
    export_button("run-button.png", pressed=False)
    export_button("run-button-press.png", pressed=True)


if __name__ == "__main__":
    main()
