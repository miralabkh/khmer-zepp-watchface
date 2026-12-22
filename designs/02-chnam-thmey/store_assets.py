#!/usr/bin/env python3
"""Render Zepp App Marketplace assets for the Chnam Thmey watch face ("Khmer New Year").

Outputs to watchfaces/chnam-thmey/store/:
  icon-store-240.png    240 x 240 RGBA, circular artwork, transparent corners
  icon-system-248.png   248 x 248 RGBA, 240 x 240 opaque content + 4 px safety border
  screenshot-1..3.png   360 x 360 RGBA, 312 x 360 face centered, transparent sides

Rectangular Bip 6 (390 x 450) screenshots scale to 312 x 360 with 24 px
transparent margins left and right, no top or bottom margin.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, "..", "..", "watchfaces", "chnam-thmey", "store"))
W, H = R.W, R.H


def draw_face(bg, date_text, time_text, battery, steps, goal):
    canvas = bg.copy()
    pct = min(1.0, steps / float(goal))

    R.draw_text_center(canvas, time_text, R.FONT_DISPLAY, 86.0, 195.0, 97.0, R.INK)
    R.draw_text_center(canvas, date_text, R.FONT_DISPLAY, 19.0, 195.0, 174.5, R.INK)
    R.paste_patch(canvas, R.get_patch("battery"), 34.0, 386.0)
    R.draw_text_center(canvas, "%d%%" % battery, R.FONT_DATA, 21.0, 91.0, 393.0, R.INK_DATA)
    R.paste_patch(canvas, R.get_patch("steps"), 138.0, 375.0)
    R.draw_text_center(
        canvas, "{:,} / {:,}".format(steps, goal), R.FONT_DATA, 21.0, 218.0, 382.0, R.INK_DATA
    )
    R.draw_progress_fill(canvas, pct)
    R.draw_text_center(canvas, "%d%%" % int(round(pct * 100)), R.FONT_DATA, 16.0, 258.0, 406.0, R.INK_GREEN)
    R.paste_patch(canvas, R.get_patch("run"), R.RUN_ASSET_X, R.RUN_ASSET_Y)
    return canvas.resize((W, H), Image.LANCZOS).convert("RGB")


def rectangular_screenshot(face):
    scaled = face.resize((312, 360), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    canvas.alpha_composite(scaled, (24, 0))
    return canvas


def main():
    os.makedirs(OUT, exist_ok=True)
    bg = R.build_plate(with_data=False)

    states = [
        ("SUN 20 DEC", "10:09", 82, 6240, 8000),
        ("WED 01 JAN", "08:30", 93, 2145, 8000),
        ("FRI 15 FEB", "19:45", 64, 9120, 10000),
    ]
    faces = [draw_face(bg, *s) for s in states]

    for i, face in enumerate(faces, 1):
        rectangular_screenshot(face).save(os.path.join(OUT, "screenshot-%d.png" % i))

    src = faces[0].crop((0, 0, 390, 390))
    disc = src.resize((240, 240), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (240 * 4, 240 * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 240 * 4 - 1, 240 * 4 - 1], fill=255)
    mask = mask.resize((240, 240), Image.LANCZOS)
    disc.putalpha(mask)
    disc.save(os.path.join(OUT, "icon-store-240.png"))

    sys_icon = Image.new("RGBA", (248, 248), (0, 0, 0, 0))
    sys_icon.paste(src.resize((240, 240), Image.LANCZOS).convert("RGBA"), (4, 4))
    sys_icon.save(os.path.join(OUT, "icon-system-248.png"))

    print("wrote", OUT)
    for name in sorted(os.listdir(OUT)):
        im = Image.open(os.path.join(OUT, name))
        print(" ", name, im.size, im.mode)


if __name__ == "__main__":
    main()
