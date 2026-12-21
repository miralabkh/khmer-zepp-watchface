#!/usr/bin/env python3
"""Render Zepp App Marketplace assets for the Phum watch face ("Khmer Village").

Outputs to watchfaces/phum/store/:
  icon-store-240.png    240 x 240 RGBA, circular artwork, transparent corners
  icon-system-248.png   248 x 248 RGBA, 240 x 240 opaque content + 4 px safety border
  screenshot-1..3.png   360 x 360 RGBA, 312 x 360 face centered, transparent sides

Rectangular Bip 6 (390 x 450) screenshots scale to 312 x 360 with 24 px
transparent margins left and right, no top or bottom margin.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, "..", "..", "watchfaces", "phum", "store"))
W, H = R.W, R.H


def draw_face(bg, date_text, time_text, battery, steps, goal, heart):
    img = bg.convert("RGBA")

    arcs = R.make_arc_layer([
        (34 + 44, 236 + 30.5, battery / 100.0, R.BATTERY),
        (24 + 44, 305 + 30.5, min(1.0, steps / float(goal)), R.STEPS),
        (14 + 44, 374 + 30.5, min(1.0, heart / 150.0), R.HEART),
    ])
    img = Image.alpha_composite(img, arcs)
    R.compose_gauge_icons(img)
    d = ImageDraw.Draw(img, "RGBA")

    date_font = ImageFont.truetype(R.FONT_MED, 16)

    def tracked_w(text, font, tracking):
        return sum(font.getlength(ch) + tracking for ch in text) - tracking

    dw = tracked_w(date_text, date_font, 3.0)
    R.draw_tracked(d, (W - dw) / 2.0, 26, date_text, date_font, R.DATE + (255,), tracking=3.0)

    size = 156
    ft_time = ImageFont.truetype(R.FONT_COND, size)
    ft_time.set_variation_by_axes([75, 700])
    hours, minutes = time_text.split(":")
    parts = [(hours, R.INK), (":", R.COLON), (minutes, R.INK)]
    adv = sum(ft_time.getlength(p[0]) for p in parts)
    bb_full = ft_time.getbbox(time_text)
    center_y = 102
    origin_x = (W - adv) / 2.0 - bb_full[0]
    origin_y = center_y - (bb_full[1] + bb_full[3]) / 2.0
    x = origin_x
    for text, col in parts:
        d.text((x, origin_y), text, font=ft_time, fill=col + (255,), anchor="la")
        x += ft_time.getlength(text)

    f_val = ImageFont.truetype(R.FONT_BOLD, 31)
    f_unit = ImageFont.truetype(R.FONT_MED, 14)
    cy = 236 + 30.5
    right = 34 + 322 - 22
    batt_text = "%d%%" % battery
    bb = f_val.getbbox(batt_text, anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    d.text((right, ybase), batt_text, font=f_val, fill=R.INK + (255,), anchor="rs")

    f_step_main = ImageFont.truetype(R.FONT_BOLD, 29)
    f_step_goal = ImageFont.truetype(R.FONT_MED, 16)
    cy = 305 + 30.5
    right = 24 + 342 - 22
    step_text = "{:,}".format(steps)
    bb = f_step_main.getbbox(step_text, anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    goal_text = "/ {:,}".format(goal)
    gw = f_step_goal.getlength(goal_text)
    d.text((right, ybase), goal_text, font=f_step_goal, fill=R.GOAL + (255,), anchor="rs")
    d.text((right - gw - 5, ybase), step_text, font=f_step_main, fill=R.INK + (255,), anchor="rs")

    f_hr = ImageFont.truetype(R.FONT_BOLD, 28)
    cy = 413.0
    heart_text = str(heart)
    bb = f_hr.getbbox(heart_text, anchor="ls")
    ybase = cy - (bb[1] + bb[3]) / 2.0
    d.text((96, ybase), heart_text, font=f_hr, fill=R.INK + (255,), anchor="ls")
    uw = f_hr.getlength(heart_text)
    d.text((96 + uw + 6, ybase + 1), "BPM", font=f_unit, fill=R.HEART_UNIT + (255,), anchor="ls")

    img.alpha_composite(R.run_button_image(), (242, 374))
    return img.convert("RGB")


def rectangular_screenshot(face):
    """390 x 450 face -> 360 x 360 transparent canvas, 312 x 360 centered."""
    scaled = face.resize((312, 360), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    canvas.alpha_composite(scaled, (24, 0))
    return canvas


def main():
    os.makedirs(OUT, exist_ok=True)
    bg = Image.open(os.path.join(HERE, "background.png")).convert("RGB")

    states = [
        ("SAT 20 DEC", "10:09", 82, 6240, 8000, 72),
        ("THU 01 JAN", "08:30", 93, 2145, 8000, 65),
        ("SUN 15 FEB", "19:45", 64, 9120, 10000, 78),
    ]
    faces = [draw_face(bg, *s) for s in states]

    for i, face in enumerate(faces, 1):
        rectangular_screenshot(face).save(os.path.join(OUT, "screenshot-%d.png" % i))

    # Store icon: circular artwork filling a 240 x 240 transparent square.
    src = faces[0].crop((0, 0, 390, 390))
    disc = src.resize((240, 240), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (240 * 4, 240 * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 240 * 4 - 1, 240 * 4 - 1], fill=255)
    mask = mask.resize((240, 240), Image.LANCZOS)
    disc.putalpha(mask)
    disc.save(os.path.join(OUT, "icon-store-240.png"))

    # System icon: 240 x 240 opaque square artwork + 4 px transparent safety zone.
    sys_icon = Image.new("RGBA", (248, 248), (0, 0, 0, 0))
    sys_art = src.resize((240, 240), Image.LANCZOS).convert("RGBA")
    sys_icon.paste(sys_art, (4, 4))
    sys_icon.save(os.path.join(OUT, "icon-system-248.png"))

    print("wrote", OUT)
    for name in sorted(os.listdir(OUT)):
        im = Image.open(os.path.join(OUT, name))
        print(" ", name, im.size, im.mode)


if __name__ == "__main__":
    main()
