# 03-phum: watch face design

Target: Amazfit Bip 6, 390 x 450 px square AMOLED, Zepp OS 5.0, API_LEVEL 4.2, `appType: "watchface"`, platform `{ "st": "s", "dw": 390 }`, assets in `assets/bip6.s/`.

## Concept

**Phum Village Terraces.** The face is a warm green Khmer village postcard organized like a small settlement, read top to bottom:

1. **Garden sky**: golden champa flowers in the top corners, leafy date rule, then the time, huge and deep brown, as the single strongest element.
2. **Village horizon**: a strip of rural Khmer life: a center stilted wooden house with a thatched roof, two flanking stilted huts, sugar palms, leafy trees, lush green ground and colorful bunting.
3. **Veranda cards**: cream, wood-framed data cards widening downward, each with a thatched lintel strip. Battery and steps get full-width cards; the bottom card splits into a heart-rate panel on the left and a golden RUN gate on the right, the thumb-friendly action corner of the screen.

Rationale: the reference style is bright, communal and hand-drawn, so the interface borrows village forms instead of dark stone: huts and pallets become cards, thatch becomes a lintel, bunting adds color, champa flowers mark the corners. Cream cards carry the data so legibility stays high on AMOLED and the illustration never fights the numbers. Digital time stays primary for arm's-length reading, while the three ring gauges give proportional, analog-style readout at a glance. Steps read as goal progress (`6,240 / 8,000`, arc at 78%), not as a raw count. The RUN gate is the only saturated yellow-orange button, so it reads as the one action. No animation.

Cultural care: the village uses recognizable Khmer rural forms: stilted timber houses with steep thatched roofs, sugar palms (thnot), veranda posts and ladders, triangular bunting and golden romdoul/champa-like blossoms. The stepped corners of the cards are a soft reference to Khmer redented moldings. The style reference image contains Khmer script; none of it is copied, and no pseudo-script is invented. All lettering on the face is English/numbers only.

## Visual references

- **Khmer stilted wooden houses**: steep pitched thatched roofs with layered rows and eave fringe, plank walls, dark door and window openings, raised floor on timber stilts, ladder. Center house around cx 195; side huts around cx 98 and 298.
- **Sugar palms (thnot) and leafy trees**: slender ringed trunks with fan crowns framing the village at the left and right, plus a smaller back palm.
- **Rural community life**: colorful triangular bunting swags in red, yellow, blue, green, pink and orange strung between the palms and the homes; lush green ground with grass tufts and tiny wildflowers.
- **Golden Khmer flowers**: five-petal golden yellow blossoms (romdoul/champa-like) with orange centers and deep green leaves in the top corners and a small bloom on the date rule.
- **Soft green decorative swirl background**: fresh green gradient with pale and darker green curled vine swirls and leaf silhouettes.
- **Veranda cards**: warm cream panels with wood borders, thatched lintel fringe and soft drop shadows; round ring gauges as enamel-like badges.

## Palette

| Hex | Role | Contrast note |
|---|---|---|
| `#CEE8AC` | background green top | time on this: 11.4:1 |
| `#BEDF9A` | background upper mid | time on this: 10.2:1 |
| `#AAD385` | background mid | |
| `#95C575` | background lower mid | |
| `#83B565` | background bottom | |
| `#E8F5CE` / `#89BA68` | decorative swirls (light / dark, alpha) | |
| `#8DBE66` / `#78AB54` | ground hills | |
| `#FFF8E7` | veranda card top | value contrast: 14.3:1 |
| `#F8EAC8` | veranda card bottom | label contrast: 5.4:1 |
| `#7A4F2E` | card border, gauge rim | |
| `#D2A66B` / `#E8C48C` / `#B0804C` | thatch (base / light / dark) | |
| `#9C6B43` / `#BA8958` / `#6B4528` / `#4A2F1C` | wood (base / light / dark / deep) | |
| `#422A18` | door and window openings | |
| `#3F7A3C` / `#4F8F46` / `#7DB35E` | tree and palm foliage | |
| `#F6C94D` / `#FFE37A` / `#D99D26` / `#96561E` | champa flowers (petal / light / dark / center) | |
| `#E2563C` / `#F6C84E` / `#4C98B8` / `#6CB25C` / `#D66A8A` / `#E08A2E` | bunting flags | |
| `#33230F` | time and values (deep brown) | on card: 14.3:1 |
| `#3F2A12` | date | on green: 10.2:1 |
| `#8A4E12` | time colon (dark amber) | on green: 5.0:1 |
| `#7A5732` | static labels | on card: 5.4 to 6.1:1 |
| `#7F5A26` | steps goal text (`/ 8,000`) | on card: 5.2:1 |
| `#A8452F` | BPM unit | on card: 5.0:1 |
| `#F3E3C4` / `#C9AC78` | gauge inner disc / track | |
| `#2B7F4B` | battery (leaf green) | on disc: 3.9:1 |
| `#B96B0C` | steps (amber brown) | on disc: 3.2:1 |
| `#C9432F` | heart rate (hibiscus red) | on disc: 3.8:1 |
| `#F8D264` / `#E7AA34` | RUN gate gold gradient (top / bottom) | |
| `#8A5A1E` / `#FFF2C0` | RUN gate border / top highlight | |
| `#33230F` | RUN icon and label ink | on gate: 10.4:1 top, 7.4:1 bottom |

## Layout map (390 x 450)

Safe margin 14 px on all sides. Content lives in x 14..376, y 14..435. Coordinates are device pixels on 390 x 450.

### Static plate (background.png)

| Element | Geometry |
|---|---|
| Green gradient, sun glow, swirls, leaf silhouettes | full screen 0,0,390,450 |
| Corner champa clusters | top-left blooms centered (36, 37) r 20, (58, 24) r 10, (26, 63) r 11; mirrored top-right at (354, 37), (332, 24), (364, 63); leaves kept inside the 14 px margin |
| Date rule | y 40, vine segments x 64..176 and x 214..326 with small leaves; center bloom at (195, 39.5), r 7.2 |
| Village band | y 166..240 (kept clear of time ink ending at y 159) |
| Center stilted house | cx 195; roof apex y 166, eave y 200, roof 120 x 34; wall width 72, floor y 220, stilts to y 240; door, two windows, ladder |
| Left hut | cx 98; roof apex y 185, eave y 215, roof 78 x 30; wall width 46, floor y 230, stilts to y 239 |
| Right hut | cx 298; roof apex y 182, eave y 213, roof 82 x 31; wall width 48, floor y 229, stilts to y 239 |
| Sugar palms | trunks/crowns at cx 44 (top y 178, crown 26), cx 346 (top y 172, crown 27), cx 276 (top y 192, crown 17) |
| Leafy trees | clusters around (96, 205) r 22, (304, 201) r 24, (246, 224) r 13 |
| Ground | rolling hills from y ~222 to bottom; grass tufts and wildflower dots in the strip above the cards |
| Bunting | left swag (48, 192) to (139, 200), right swag (251, 200) to (344, 186), 7 flags each |
| Battery card | x 34, y 236, w 322, h 61 |
| Steps card | x 24, y 305, w 342, h 61 |
| Heart card | x 14, y 374, w 220, h 61 |
| Gauge discs | diameter 48, centered (78, 266.5), (68, 335.5), (58, 404.5) |
| Gauge track rings | outer radius 19.5, stroke 6.5 (covers r 13..19.5), 12 o'clock start tick |
| Static labels | `BATTERY` at x 116, center y 266.5; `STEPS` at x 106, center y 335.5; `HEART RATE` at x 96, center y 388 (stacked above the value to fit the 220 px panel) |

Veranda cards: cream gradient `#FFF8E7` to `#F8EAC8`, 1.4 px wood border `#7A4F2E`, concave stepped corners (8 px notch, 3 px step), thin inner cream highlight, thatched lintel strip at y+1.4..y+5.9 with small fringe points, soft green drop shadow. The bottom-right area x 242..376, y 374..435 is left clear for the RUN button asset.

### Dynamic elements (mockup and hmUI)

| Element | x | y | w | h | Notes |
|---|---|---|---|---|---|
| Date | 70 | 16 | 250 | 20 | `SAT 20 DEC`, centered at (195, 26); ink ~140..250 x 20..33 |
| Time digit slots | 45, 111, 176, 214, 280 | 44 | 68, 68, 40, 68, 68 | 116 | H1, H2, colon, M1, M2; ink box x 45..345, y 45..159 |
| Battery value | 234 | 248 | 100 | 37 | `82%`, right edge 334, vertical center 266.5 |
| Steps count | 208 | 317 | 82 | 37 | `6,240`, right edge 290, baseline aligned with goal |
| Steps goal | 282 | 325 | 62 | 27 | `/ 8,000`, right edge 344 |
| Heart value | 96 | 397 | 58 | 32 | `72` or `120`; left edge 96, vertical center 413, room for 3 digits |
| Heart unit | 134 or 154 | 411 | 40 | 18 | `BPM`; left edge 134 for 2 chars, 154 for 3-digit values |
| Gauge arcs | cx-20 | cy-20 | 40 | 40 | centers (78, 266.5), (68, 335.5), (58, 404.5) |
| Icons | 64, 54, 44 | 252, 321, 390 | 28 | 28 | centered in rings; 0.5 px floor in hmUI |
| RUN button | 242 | 374 | 134 | 61 | full rect is the hit area; asset `btn_run.png` |

Mockup sample values: time `10:09`, date `SAT 20 DEC`, battery `82%`, steps `6,240 / 8,000` (78%), heart `72 BPM`, plus the RUN button.

## Typography

| Use | Face | Size | Color | Tracking |
|---|---|---|---|---|
| Time | Ubuntu Sans Condensed Bold (variable wdth 75, wght 700) | 156 px | `#33230F`, colon `#8A4E12` | tabular digits, advance 65.52 px |
| Date | Ubuntu Medium | 16 px | `#3F2A12` | 3 px (`char_space` in hmUI TEXT) |
| Card labels | Ubuntu Medium | 14 px | `#7A5732` | 2 px (baked into plate) |
| Battery value | Ubuntu Bold | 31 px | `#33230F` | 0 |
| Steps count | Ubuntu Bold | 29 px | `#33230F` | 0 |
| Steps goal | Ubuntu Medium | 16 px | `#7F5A26` | 0 |
| Heart value | Ubuntu Bold | 28 px | `#33230F` | 0 |
| Heart unit | Ubuntu Medium | 14 px | `#A8452F` | 0 |
| RUN label | Ubuntu Bold | 19 px | `#33230F` | 2 px (baked into button) |

Time is tabular so digit swaps never shift the line. Shipping typography uses digit sprites cut from the same font in deep brown, so the face does not depend on device fonts. Date and values use native TEXT with the system sans fallback; if exact type is required, swap them to sprite/IMG_NUM variants later.

## RUN button

- **Asset**: `assets/bip6.s/btn_run.png`, 134 x 61 RGBA. Golden yellow gradient `#F8D264` to `#E7AA34`, 1.4 px `#8A5A1E` border, pale top highlight and lower inner shade, same redented stepped corners as the cards. Content is a dark `#33230F` running-person pictogram (28 x 28) plus `RUN` (Ubuntu Bold 19 px, 2 px tracking), centered as a group; the icon faces right.
- **Placement and hit area**: x 242, y 374, w 134, h 61. Bottom-right corner, 14 px from the right edge and 15 px from the bottom edge. The entire 134 x 61 rect is tappable, well above a 44 px thumb target; nothing overlaps it.
- **Jump action**: create it as `hmUI.widget.IMG_CLICK` with `src: 'btn_run.png'` and `type: hmUI.data_type.OUTDOOR_RUNNING`. The watchface API docs list `OUTDOOR_RUNNING` as "Outdoor running, can only be used with IMG_CLICK for jumping", so the jump is handled by the widget type itself, no JS callback is required. `hmApp.startApp` is a Mini Program API and is not listed under the watchface API; do not rely on it here. Flag for device verification on Bip 6 / API_LEVEL 4.2: confirm `hmUI.data_type.OUTDOOR_RUNNING` opens the running page, and decide whether a different sport entry (`WALKING`, `FREE_TRAINING`) is preferred. `IMG_CLICK` has no documented pressed state; if press feedback is required, add a pressed overlay via a second IMG toggled on `CLICK_DOWN`/`CLICK_UP` (not included in the mockup).

## Assets

Delivered in `designs/03-phum/`:

- `background.png`: 390 x 450 RGB static plate (green swirl background, corner flowers, leafy date rule, village scene, cream veranda cards, tracks, static labels; no time, date, values, arcs, icons or RUN button).
- `mockup.png`: 390 x 450 RGB finished preview with sample values and RUN button.
- `preview@2x.png`: 780 x 900 RGB upscale for review.
- `render.py`: Pillow renderer (background, mockup, icons, digit sprites, RUN button).
- `watchface-index.js`: hmUI skeleton matching this document.
- `assets/bip6.s/icon_battery.png`, `icon_steps.png`, `icon_heart.png`: 28 x 28 RGBA in green, amber brown and hibiscus red.
- `assets/bip6.s/btn_run.png`: 134 x 61 RGBA golden RUN gate.
- `assets/bip6.s/digits/0.png` .. `9.png`: 68 x 116 RGBA deep brown time sprites; `colon.png`: 40 x 116 RGBA dark amber.

Not yet made: app icon, store cover images, project `app.json`.

## hmUI widget mapping

| Layer | Widget | Rect / placement | Asset or params |
|---|---|---|---|
| Static plate | `IMG` | 0, 0, 390 x 450 | `background.png` |
| Gauge icons | 3 x `IMG` | 28 x 28 centered in each ring | `icon_battery.png`, `icon_steps.png`, `icon_heart.png` |
| Colon | `IMG` | 176, 44, 40 x 116 | `digits/colon.png` |
| Hour/min digits | 4 x `IMG` | at x 45, 111, 214, 280; y 44 | `digits/0.png`..`9.png`, swap via `hmUI.prop.SRC` |
| Date | `TEXT` | 70, 16, 250 x 20 | centered, 16 px, `char_space: 3`, `#3F2A12` |
| Battery value | `TEXT` | 234, 248, 100 x 37 | right/center, 31 px bold, `#33230F` |
| Steps count | `TEXT` | 208, 317, 82 x 37 | right/center, 29 px bold, `#33230F` |
| Steps goal | `TEXT` | 282, 325, 62 x 27 | right/center, 16 px, `#7F5A26` |
| Heart value | `TEXT` | 96, 397, 58 x 32 | left/center, 28 px bold, `#33230F` |
| Heart unit | `TEXT` | 134 or 154, 411, 40 x 18 | left/center, 14 px, `#A8452F`; shifts right for 3-digit heart rates |
| Battery gauge | `ARC` | 58, 246, 40 x 40 | radius 16.25, line_width 7, start -90, `#2B7F4B` |
| Steps gauge | `ARC` | 48, 315, 40 x 40 | radius 16.25, line_width 7, start -90, `#B96B0C` |
| Heart gauge | `ARC` | 38, 384, 40 x 40 | radius 16.25, line_width 7, start -90, `#C9432F` |
| RUN button | `IMG_CLICK` | 242, 374, 134 x 61 | `btn_run.png`, `type: hmUI.data_type.OUTDOOR_RUNNING` |

Update cadence: event-driven. Time on `hmSensor` TIME `MINUTEEND`, date on `MINUTEEND`/`DAYCHANGE`, battery on `hmSensor.event.CHANGE`, steps on `hmSensor.event.CHANGE`, heart on `HEART.event.LAST`. No animation and no continuous timer.

Data sources (verified in watchface API docs): `STEP.current` and `STEP.target` give steps and the user's daily goal; use `target` when > 0, otherwise fall back to the configurable default `DEFAULT_STEP_GOAL = 8000`. `BATTERY.current` is the battery level. `HEART.last` is the last measured heart rate. `TIME.week` is 1 = Monday .. 7 = Sunday, `TIME.month` is 1..12.

## How each gauge is drawn

- **Static part (background.png)**: 48 px cream inner disc `#F3E3C4` with wood rim `#7A4F2E`, 6.5 px circular track `#C9AC78` (r 13..19.5), 1.2 px wood-brown start tick at 12 o'clock. The 28 px metric icon is a separate `IMG` centered in the ring, so the plate stays free of data icons.
- **Dynamic part**: one `hmUI.widget.ARC` per gauge, over the baked track. ARC parameters from the watchface API: `x, y, w, h, radius, start_angle, end_angle, line_width, color`; angles use 0 deg at 3 o'clock, so `start_angle: -90` is 12 o'clock and the sweep is clockwise. `radius: 16.25`, `line_width: 7`, box 40 x 40 centered on the gauge.
  - Battery: fraction = level / 100. Sample 82% -> 295.2 deg, leaf green `#2B7F4B`.
  - Steps: fraction = min(steps, goal) / goal, goal = `STEP.target` or 8000. Sample 6,240 / 8,000 = 78% -> 280.8 deg, amber brown `#B96B0C`.
  - Heart: fraction = clamp(bpm, 0, 150) / 150. Sample 72 -> 48% -> 172.8 deg, hibiscus red `#C9432F`.
- The mockup shows rounded caps; the `ARC` widget may render butt caps. If rounded caps or exact stroke geometry are required, overlay two small cap `IMG` widgets or draw the ring in a `CANVAS` widget. Fallback if `ARC` geometry differs on API_LEVEL 4.2: 20 pre-rendered ring segments per gauge swapped with `IMG` (not preferred; costs assets and update logic).

## Remaining work to ship

1. **Manifest**: add the `bip6` target (`appType: "watchface"`, `designWidth: 390`, platform `{ "st": "s", "dw": 390 }`, `module.watchface.path`), assets under `assets/bip6.s/`, runtime API_LEVEL 4.2. Do not reuse another design's `app.json`.
2. **Device verification**: test `IMG_CLICK` + `hmUI.data_type.OUTDOOR_RUNNING` opens the system running page on Bip 6; confirm `STEP.target` returns the user's goal and refreshes after changing it in the Zepp app; confirm `ARC` radius/line geometry and `HEART.event.LAST`; confirm `TEXT.char_space` renders as expected.
3. **Legibility on hardware**: check deep brown time on the green top, the amber step arc/icon on cream, and the small goal and BPM text under real AMOLED brightness; adjust contrast if needed. Check `background.png` file size stays within the watchface asset budget after flattening (single RGB PNG, no extra layers at runtime).
4. **Date localization and edge states**: week/month labels for non-English locales (or fixed English format), 12/24h if desired (design is 24h), heart rate unavailable (`--` and empty arc), battery charging/full, zero steps, steps over goal (value keeps real count, arc clamps at 100%).
5. **RUN button polish**: optional pressed state if product requires it; test the transparent edge of `btn_run.png` does not block touches on the heart card (8 px gap) and that the hit area feels correct with a thumb.
6. **Packaging**: app icon, store cover screenshots, `zeus build`, real-device check for contrast, 14 px margin, and arm's-length legibility. Keep Ubuntu font attribution with the project if sprites are regenerated; no Khmer script assets are used, so no Khmer font is required at runtime.
