# 02-chnam-thmey: bright festive Khmer countryside watch face

**Device:** Amazfit Bip 6, 390 x 450 px square AMOLED, Zepp OS 5.0, API_LEVEL 4.2
**Role in the set:** festive illustrated face, celebrating Khmer New Year in the countryside.

## Concept

02-chnam-thmey is a bright, hand-illustrated Khmer countryside scene for Khmer New Year. A turquoise sky with soft clouds, a colorful bunting swag and two kites sits above lush green rice paddies, sugar palms, a tiered Khmer pagoda, an ox cart loaded with rice sacks, a conical hat on a fence post and golden rice stalks. The time sits large and dark-teal on a warm cream sun disc at the top, the date sits on a gold ribbon with red swallow tails, and a cream panel along the bottom holds battery, steps progress toward the daily goal, and a festive red RUN button. Identity comes from motifs, palette and illustration; no Khmer script or pseudo-script is used or imitated.

Why it works at a glance:

- Time is the largest object, set in deep teal on a calm cream sun (10:1+ contrast), with the date on a high-contrast gold ribbon directly below.
- The bottom cream panel is quiet and high-contrast: teal values on cream (9:1), green fill on a pale well (4.6:1), cream on red RUN button (5.1:1).
- Illustration stays behind and around the data; the sun disc and cream panel are calm clearings in the scene.
- RUN is the only saturated red button on the face, so the action is obvious and thumb-sized.

## Visual references

- **Khmer New Year (Choul Chnam Thmey) countryside:** bunting pennants and diamond kites in the sky, a Khmer pagoda on a rise, sugar palm trees (tonle sab), flooded and ripening rice paddies, an ox cart with spoked wooden wheels carrying rice sacks, a woven conical hat (ngob) on a wooden fence, and golden rice stalks in the foreground.
- **Flat festive illustration:** clean shapes, warm sun glow, layered greens, bright accent colors (lotus red, marigold yellow, jade teal, jasmine cream, lotus pink).

## Palette

| Token | Hex | Use |
| --- | --- | --- |
| Sky top | `#43B0CE` | upper sky |
| Sky horizon | `#BEEEEB` | lower sky |
| Sun centre | `#FFFDF0` | sun disc behind time |
| Sun edge | `#FFEAB2` | sun disc rim |
| Ink teal | `#0B3F4A` | time, date |
| Data teal | `#0E4B4A` | battery, steps count |
| Percent green | `#1F6B4A` | progress percent |
| Icon teal | `#12524C` | battery and footprint glyph assets |
| Ribbon gold | `#F6C445` | date ribbon band |
| Ribbon gold dark | `#D69E2A` | ribbon band lower edge |
| Ribbon gold hi | `#FFE391` | ribbon highlight |
| Ribbon red | `#C83E2C` | ribbon tails |
| Ribbon red dark | `#A62C1F` | tail folds |
| Cream | `#FFF7E2` | ribbon studs, accents |
| Panel top | `#FFFBF0` | cream panel gradient top |
| Panel bottom | `#FBEBCC` | cream panel gradient bottom |
| Panel edge | `#236B4E` | panel border, separators |
| Gold line | `#E0A942` | inner panel hairline |
| Progress green | `#237A4B` | bar fill |
| Well | `#EAF3DF` | progress track well |
| Track edge | `#2B7A58` | progress track frame |
| Button red | `#BF3823` | RUN button face |
| Button dark | `#922618` | RUN button lip |
| Button hi | `#DE5A3E` | RUN top highlight |
| Button text | `#FFF6E2` | RUN runner + label |
| Scene greens | `#92D6BA`, `#6CC28F`, `#A6D980`, `#84CB71`, `#63BD63`, `#49A956` | hills, tree line, rice terraces |
| Scene warm | `#C9512C`, `#A43E1F`, `#F2C14E`, `#EBC68F`, `#F0D898`, `#BF9168`, `#9E663A` | pagoda roofs, gold trim, path, hat, ox, wood |
| Water paddy | `#8FDDE2` | flooded plot centre-right |
| Golden rice | `#EBCB5E` | ripening plots, rice grain heads |

Measured WCAG contrast: time `#0B3F4A` on sun 10.4 to 11.3:1; date `#0B3F4A` on ribbon gold 7.1:1; data `#0E4B4A` on panel 9.1:1; percent `#1F6B4A` on panel 5.9:1; progress fill on well 4.7:1; RUN cream on red 5.1:1; icon teal on panel 8.3:1.

## Typography

Mockup uses **URW Bookman Demi** for the time and date (warm, rounded, friendly serif) and **P052 Bold** for compact numeric data. On device all live text is native `hmUI` TEXT in the system font; sizes below are design targets to verify on hardware.

| Role | Sample | Mockup | hmUI TEXT box (x, y, w, h) and device style |
| --- | --- | --- | --- |
| Time | `10:09` | Bookman Demi 86, `#0B3F4A`, ink 256 x 61 centred (195, 97) | (55, 58, 280, 78), size 86, centred; tune 80 to 86 to stay inside the 296 px sun |
| Date | `SUN 20 DEC` | Bookman Demi 19, `#0B3F4A`, ink 121 x 14 centred (195, 174.5) | (109, 161, 172, 27), size 19, `char_space` 0, centred |
| Battery | `82%` | P052 Bold 21, `#0E4B4A`, centred (91, 393) | (63, 381, 56, 24), size 21, centred |
| Steps / goal | `6,240 / 8,000` | P052 Bold 21, `#0E4B4A`, centred (218, 382) | (152, 371, 132, 22), size 21, auto-shrinks to 20 or 19 for longer strings |
| Progress | `78%` | P052 Bold 16, `#1F6B4A`, centred (258, 406) | (233, 394, 50, 24), size 16, centred |
| RUN | `RUN` | Bookman Demi 14, tracking 0.7, `#FFF6E2` | baked into `btn-run.png` (not live text) |

Notes: sample date `SUN 20 DEC` is Sunday 20 December 2026. The ribbon band is 158 px wide (x 116 to 274), so worst-case dates such as `MON 30 NOV` still fit. Latin digits only.

## Layout map (390 x 450)

### Static illustration (background.png)

| Element | Geometry |
| --- | --- |
| Sky | full width, y 0 to 212: gradient `#43B0CE` to `#BEEEEC`, warm glow behind sun |
| Bunting | string quadratic (-10, 12) to (195, 68) to (400, 14); 16 triangular flags, t 0.08 to 0.92, hang 13 to 15 px, six rotating colors; drawn in front of sun top |
| Clouds | puffs at (46, 56) scale 0.95, (348, 50) scale 1.05, low clouds (84, 166) and (304, 166) |
| Sun disc | centre (195, 98), rx 148, ry 64 (bbox x 47 to 343, y 34 to 162); radial cream `#FFFDF0` to `#FFEAB2` with soft glow |
| Kites | left diamond centre (27, 98), 24 x 34, tail to (30, 160); right centre (363, 96), tail to (352, 158); red/yellow and teal/pink with bows |
| Date ribbon | gold band (116, 161, 158, 27), radius 10; red swallow tails out to x 98 and x 292; studs at (124, 174.5), (266, 174.5) |
| Hills and fields | far hill top y approx 203, mid hill y approx 215; rice terraces top edges y approx 226, 244, 268, 298, filled down to bottom |
| Field accents | golden plot left x 0 to 128 at y f3+4 to f3+25; flooded paddy x 176 to 276 at y f3+8 to f3+31; far golden strip x 280 to 390 at y f2+3 to f2+15 |
| Path | cubic (-26, 398) to (86, 352) to (214, 330) to (326, 268), half-width tapers 46 to 3.2, tan with lighter top edge and ruts |
| Sugar palms | crowns at (44, 198) frond 30; (104, 216) frond 22; (152, 226) frond 19; trunks down to y 294 to 306; slight leans |
| Pagoda | centre x 329, platform (296 to 362) y 255 to 266, wall tiers y 236 to 252, 208 to 224, 184 to 198; roofs at y 218 to 240 (w 24 to 76), 192 to 212 (w 18 to 62), 170 to 188 (w 12 to 44); gold lotus spire with pennant top y 136; overall x approx 283 to 375, y 136 to 272 |
| Ox cart | cart bed x 100 to 186, y 287 to 314; wheels at (126, 331) r 22.5 and (170, 326) r 20.5; ox body centre (222, 319), horns up to y 286, hooves to y 350; overall x 100 to 264, y 286 to 353 |
| Fence and conical hat | posts at x 44 (y 316 to 368) and x 84 (y 326 to 368), two rails; hat centred (53, 315), tip y 300, base y 330, half-width 23, tilted -8 deg, straw with woven rings and rim band |
| Rice stalks | left cluster x 0 to 38, tops y 312 to 360; right cluster x 358 to 388, tops y 302 to 352; golden drooping grain heads and green leaves, behind the panel |
| Bottom panel | (16, 360, 358, 66), radius 16; gradient `#FFFBF0` to `#FBEBCC`; border 2.6 px `#236B4E`; inner gold hairline inset 4.6 px; separators at x 122.5 and 289.5, y 372 to 414 |
| Progress track | outer rounded rect (140, 402, 98, 8), radius 4, `#2B7A58`; well (142, 404, 94, 4), radius 2, `#EAF3DF` |
| Bottom grass | grass strip and blades below panel, y 426 to 450, plus small yellow flowers |

### Dynamic content (mockup.png and hmUI widgets)

| Element | x, y, w, h | Centre / details | Sample |
| --- | --- | --- | --- |
| Time | box (55, 58, 280, 78) | ink centre (195, 97) | `10:09` |
| Date | box (109, 161, 172, 27) | ink centre (195, 174.5) | `SUN 20 DEC` |
| Battery glyph | (34, 386, 28, 14) | `ic-battery.png`, teal outline + terminal | static |
| Battery value | box (63, 381, 56, 24) | ink centre (91, 393) | `82%` |
| Footprint glyph | (138, 375, 14, 14) | `ic-steps.png`, teal footprint | static |
| Steps / goal | box (152, 371, 132, 22) | ink centre (218, 382) | `6,240 / 8,000` |
| Progress fill | (142, 404, 73, 4), radius 2 | `#237A4B`; width = round(94 * ratio) | 73 px = 78% |
| Progress percent | box (233, 394, 50, 24) | ink centre (258, 406) | `78%` |
| RUN button asset | (290, 362, 84, 64) | visible pill at (298, 370, 68, 48); hit area = full 84 x 64 | `RUN` |

Safe margins: panel starts at x 16 and y 360, bottom at y 426; RUN hit area ends at x 374 (16 px from the right edge) and y 426 (24 px from the bottom edge). All text and icons sit at least 16 px from the screen edges; sky bunting, sun, hills and plants are illustration and may approach the top and side edges.

## RUN button

- **Asset:** `assets/bip6.s/btn-run.png`, 84 x 64 px RGBA. Transparent 8 px padding around a visible rounded pill at local (8, 8, 68, 48), radius 14. Face `#BF3823` with a `#922618` bottom lip, `#DE5A3E` top highlight and a soft warm shadow. Cream `#FFF6E2` running-person glyph (about 23 px) above the cream label `RUN` (Bookman Demi 14, tracking 0.7).
- **Screen placement:** asset at x 290, y 362, w 84, h 64. Visible pill at (298, 370, 68, 48), centre (332, 394), inside the bottom panel's right cell.
- **Hit area:** x 290 to 374, y 362 to 426 (84 x 64 px), comfortably larger than a 44 x 44 thumb target, 16 px from the right edge and 24 px from the bottom edge.
- **Click handler:** declarative, not a JS callback. Create an `hmUI.widget.IMG_CLICK` widget with `src: 'btn-run.png'` and `type: hmUI.data_type.OUTDOOR_RUNNING`, which routes a tap to Outdoor Running. Per the watchface API, `OUTDOOR_RUNNING` can only be used with `IMG_CLICK`. `hmApp.startApp` is a Mini Program API and is not used here.
- **Docs checked:** `https://docs.zepp.com/docs/watchface/api/hmUI/widget/IMG_CLICK/` and `https://docs.zepp.com/docs/watchface/api/hmUI/widget/data_type/` (OUTDOOR_RUNNING listed at API_LEVEL 1.0, available at 4.2).
- **Flag for verification:** confirm on Bip 6 hardware (API_LEVEL 4.2) and in the simulator that (a) `btn-run.png` renders while idle, since the docs comment on `src` says "Image to be displayed when clicked", and (b) the tap opens Outdoor Running directly. If `IMG_CLICK` only paints on press, place a normal `IMG` of `btn-run.png` beneath the `IMG_CLICK` hit widget.

## Steps progress

- **Source:** `const step = hmSensor.createSensor(hmSensor.id.STEP)`; watchface `STEP` exposes `current` and `target` (verified in docs). Fallback: `DEFAULT_STEP_GOAL = 8000` when `target` is missing or 0.
- **Math:** `ratio = clamp(current / goal, 0, 1)`; bar fill width `round(94 * ratio)` px inside the well; percent label `round(ratio * 100) + '%'`; counts formatted with thousands separators.
- **Sample:** `6,240 / 8,000` = 78%, fill width 73 px of 94 px.
- **Over goal:** bar and percent clamp at 100%.
- **Robust text:** count line uses 21 px for 13 characters or fewer, 20 px at 14, 19 px at 15 or more, so `10,000 / 10,000` still fits the 132 px box. Battery box fits `100%`.
- **Rendering:** track and well are static ornament in `background.png`; fill is an `hmUI.widget.FILL_RECT` updated with `setProperty(hmUI.prop.MORE, { x, y, w, h })` (docs require x, y, w, h on every MORE update) and hidden with `hmUI.prop.VISIBLE` when width is 0.

## Assets

Design-folder files; copy `assets/bip6.s/` contents into the Zeus project at `assets/bip6.s/`. Obsolete dark-gold assets were replaced in place.

| File | Size / mode | Purpose |
| --- | --- | --- |
| `background.png` | 390 x 450 RGB | clean festive countryside plate, no data, icons or RUN seal; also copied to `assets/bip6.s/background.png` |
| `assets/bip6.s/ic-battery.png` | 28 x 14 RGBA | teal battery outline glyph `#12524C` |
| `assets/bip6.s/ic-steps.png` | 14 x 14 RGBA | teal footprint glyph `#12524C` |
| `assets/bip6.s/btn-run.png` | 84 x 64 RGBA | red rounded RUN pill with cream runner and label, 8 px transparent hit padding |
| `mockup.png` | 390 x 450 RGB | finished preview with sample data |
| `preview@2x.png` | 780 x 900 RGB | 2x preview |
| `render.py` | Python 3 + Pillow 10.2 | regenerates all PNGs and assets |
| `watchface-index.js` | JS | hmUI skeleton matching this document |

Regenerate with `python3 render.py` from this folder.

## hmUI widget mapping

| Order | Widget | Box (x, y, w, h) | Source / colour | Data / update |
| --- | --- | --- | --- | --- |
| 1 | `IMG` | (0, 0, 390, 450) | `background.png` | static |
| 2 | `TEXT` | (55, 58, 280, 78) | `0x0B3F4A`, size 86, centred | time via `hmSensor TIME` every second |
| 3 | `TEXT` | (109, 161, 172, 27) | `0x0B3F4A`, size 19, `char_space` 0 | `SUN 20 DEC` via `TIME.week/day/month` every second |
| 4 | `IMG` | (34, 386, 28, 14) | `ic-battery.png` | static |
| 5 | `TEXT` | (63, 381, 56, 24) | `0x0E4B4A`, size 21, centred | battery `current` on `CHANGE` |
| 6 | `IMG` | (138, 375, 14, 14) | `ic-steps.png` | static |
| 7 | `TEXT` | (152, 371, 132, 22) | `0x0E4B4A`, size 21 (20/19) | `current / target` on `CHANGE` |
| 8 | `FILL_RECT` | (142, 404, w, 4), radius 2 | `0x237A4B` | `w = round(94 * ratio)` on `CHANGE` |
| 9 | `TEXT` | (233, 394, 50, 24) | `0x1F6B4A`, size 16, centred | percent on `CHANGE` |
| 10 | `IMG_CLICK` | (290, 362, 84, 64) | `btn-run.png`, type `hmUI.data_type.OUTDOOR_RUNNING` | declarative jump to Outdoor Running |

## Remaining work to ship

1. **Create the Zeus CLI watchface project** (not done here by design). Use `appType: "watchface"`, target `bip6` with `designWidth: 390`, platform `{ "st": "s", "dw": 390 }`, and `module.watchface.path` pointing at the skeleton. Copy `assets/bip6.s/*`; add the app icon and preview images.
2. **Verify RUN on device:** test `IMG_CLICK` + `hmUI.data_type.OUTDOOR_RUNNING` on Bip 6 / API_LEVEL 4.2 in simulator and hardware. Confirm idle rendering and whether the tap opens Outdoor Running or the workout list; apply the `IMG` underlay fallback if needed.
3. **Verify native font metrics:** tune time size 80 to 86 so `10:09` and `23:59` stay inside the 296 px sun disc; confirm date fits the 158 px ribbon band; confirm `100%` battery and `10,000 / 10,000` steps fit their boxes.
4. **Verify date/time conventions:** confirm `hmSensor TIME.week` indexing (skeleton assumes Monday = 1) and whether to force 24-hour time; optionally check `hmSetting.getTimeFormat()`.
5. **Verify step goal:** confirm `stepSensor.target` returns the user's daily goal on 4.2; otherwise the 8000 default applies. No phone settings page per scope.
6. **Verify `FILL_RECT` updates:** check radius rendering at 4 px height, the 0 px hidden case, and that x/y/w/h are sent with every MORE update.
7. **On-device visual check:** confirm brightness and legibility at arm's length on the 1.97 inch AMOLED in sunlight, and that the RUN pill reads as tappable against the cream panel.
8. **Store submission:** produce required watchface icons, screenshots and listing; check AMOLED or AOD policy requirements (AOD is out of scope and not designed here).
9. Optional polish: heart-rate line (brief marks it optional), pressed-state feedback for RUN, and small animation-free scene tweaks after device review.
