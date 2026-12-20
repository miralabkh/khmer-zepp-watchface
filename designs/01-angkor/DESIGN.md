# 01 Angkor

Minimal modern watch face for the Amazfit Bip 6 (390 x 450 square AMOLED, Zepp OS 5.0, API_LEVEL 4.2). Angkor Wat's five lotus-bud towers stand as a dark silhouette in a green landscape at dawn: deep teal sky, a low peach glow on the horizon, sunlit fields, sugar palms and broadleaf trees. A large sandstone time dominates; date and battery sit on one quiet row; steps-goal progress and an amber RUN button share the footer.

## Concept and rationale

- **Dawn over Angkor, in green.** The five-tower silhouette sits on a tiered terrace above sunlit rice fields, framed by Cambodian sugar palms and broadleaf trees on both sides. A warm peach glow rises behind the temple; a dark green foreground anchors the footer and keeps data readable.
- **Architectural, not decorative.** The motif references real Khmer prasat form: a central lotus-bud tower flanked by two shorter inner and two outer towers, each on a stepped pedestal, on a three-tier terrace with low side galleries. No Khmer script or invented glyphs.
- **Greens kept deep and controlled.** The top sky stays dark teal so the sandstone time reads at a glance on AMOLED. The fields are lush but graded from a sunlit mid green near the temple down to a deep forest green behind the footer, so text contrast stays strong.
- **One accent.** Amber is used only for progress, battery charge, the small divider rule, the dawn rim on the tower tops, and the RUN button. Everything else is teal, green and warm sandstone.
- **Orderly data.** Date (left) and battery (right) form a single tracked-caps row under the time. Steps progress and the RUN button share a balanced footer: progress block left, thumb-sized action pill right. Left edges align at x = 36, right edges at x = 350.

### Visual references

- Angkor Wat west facade and its five-tower emblem silhouette: central lotus-bud tower tallest, four corner towers shorter, stepped terraces and galleries below.
- Khmer prasat lotus-bud towers: tiered square pedestal, gently swelling bud, pointed tip.
- Cambodian rural landscape: sugar palms (Borassus flabellifer), rice fields, distant tree lines, and dawn light over the plains around Angkor.
- The user's reference image (`/home/kimhor/Projects/zepp-khqr/debug/bug1.jpg`) for the RUN pill concept only: a bottom-right pill with runner icon and RUN label. Scene, layout, palette and geometry here are original.

## Palette

| Token | Hex | Use | Contrast note |
|---|---|---|---|
| sky top / mid / low | `#071317` `#0B1E22` `#10282A` | Vertical dawn-teal gradient | Dark behind time and date |
| sky horizon | `#19302B` | Base color at the horizon | Warm glow added over it |
| dawn glow | `#F69E60` | Added at low alpha behind temple (center x=195, y=302) + horizon band | Reads as soft peach dawn |
| far hills | `#26483C` to `#1A372E` | Hazy horizon hills | Background depth |
| sunlit mid field | `#487E48` `#3A6E40` `#224830` | Green band under and around temple base | Lush lit greens |
| foreground field | `#2C5A38` `#183724` `#0B1C12` `#07110B` | Gradient from crest to bottom | Dark green behind footer |
| far trees | `#264C3E` | Distant tree canopies | Subtle against hills |
| broadleaf trees | `#183B2C` `#1E4432` | Side tree clusters | Mid green |
| sugar palms (far / near) | `#163626` `#0E261A` | Four palm silhouettes | Dark green against glow |
| corner shrubs | `#122E21` | Bottom corners | Frame | 
| silhouette | `#0C0F0B` | Temple fill | Deep earth shadow |
| rim light | `#F4B06A` | Top-edge highlight on tower tops | Dawn catch light |
| rule | `#E0A260` | 28 px divider between status row and motif | ~6:1 on sky |
| time | `#F3E8D3` | Time | 13.8:1 worst-case |
| date / battery | `#D6C8B0` | Date, battery icon and percent | 8.8:1 date, 9.1:1 battery |
| label | `#C8BAA0` | STEPS label | 6.2:1 |
| value | `#EDE0C8` | Steps count / goal | 10.9:1 |
| amber | `#D08B47` | Progress fill, battery fill, RUN fill | 6.7:1 with dark ink |
| amber light | `#EEB876` | Percent text | 6.6:1 |
| track | `#54604A` | Progress track | 2.6:1, quiet but visible |
| ink on amber | `#17110C` | Runner icon, RUN label | 6.7:1 on `#D08B47` |
| pressed amber | `#B2763C` | RUN pressed state | With same dark ink |

Contrast ratios are measured against the brightest background pixel behind each text block in the rendered 390 x 450 plate.

## Layout map (390 x 450)

All coordinates in design pixels, origin top left. Content stays at least 14 px from every edge; actual content margins are 36 px left, 40 px right, 46 px top, 32 px bottom.

### Static plate (background.png, 390 x 450)

| Element | x | y | w | h | Notes |
|---|---|---|---|---|---|
| Sky + dawn glow | 0 | 0 | 390 | 450 | Deep teal gradient; glow center 195, 302; horizon glow band around y = 306 |
| Accent rule | 181 | 196 | 28 | 1.4 | Rounded, centered on sky |
| Far hills | 0 | 324 to 338 crest | 390 | to 450 | Wavy silhouette at y = 331 ± 6.5; hazy green |
| Mid field | 0 | 337 to 349 crest | 390 | to 450 | Sunlit green; gradient down |
| Broadleaf clusters | 0 to 46 and 344 to 390 | 310 to 356 | n/a | n/a | Side trees behind palms |
| Sugar palms | x 29, 61 (left); 331, 365 (right) | 264 to 364 | n/a | 68 to 92 | Four trunks with fan crowns |
| Temple silhouette | 46 | 217 | 298 | 123 | Bounds including terraces; base y = 340 |
| Foreground field | 0 | 353 to 361 crest | 390 | to 450 | Wavy crest at y = 357 ± 4.6; deepens to footer |
| Grass tufts | along crest + 10 base tufts | 341 to 361 | n/a | 2 to 5.2 | Small blades; roots temple and crest |
| Corner shrubs | 0 to 24, 368 to 390 | 346 to 376 | n/a | n/a | Frame bottom corners |

Motif geometry (reproducible from `render.py`):

- Central tower: center x = 195, tip y = 217, base y = 313, base half width 18.0.
- Inner pair: x = 150 and 240, tip y = 247, base y = 315, base half width 14.0.
- Outer pair: x = 104 and 286, tip y = 263, base y = 311, base half width 11.0.
- Towers: stepped pedestal (bottom 25% of height) + lotus-bud spire (top 75%), continuous bud curve, no neck pinch.
- Terraces: y 331 to 340 (x 46 to 344), y 323 to 331 (x 74 to 316), y 315 to 323 (x 112 to 278); gallery blocks y 311 to 323 (x 74 to 132 and 258 to 316); gallery roof caps y 307 to 311 (x 82 to 126 and 264 to 308); central plinth y 305 to 315 (x 166 to 224) and cap y 300 to 305 (x 176 to 214).

Landscape layers in draw order: sky + glow, accent rule, far hills + distant canopies, sunlit mid field, broadleaf clusters, sugar palms, temple rim + solid silhouette, foreground field, grass tufts, corner shrubs.

Sugar palm placements (base x, base y, height, lean, crown scale): far left (29, 360, 88, +5, 1.02), near left (61, 364, 68, -3, 0.84), far right (365, 360, 92, -6, 1.06), near right (331, 364, 70, +3, 0.86).

### Dynamic widgets and button

| Element | Widget box x / y / w / h | Ink or visual bounds | Notes |
|---|---|---|---|
| Time `10:09` | 15 / 43 / 360 / 100 | 47 to 347, 46 to 140.2 | Centered; 130 px; sample 10:09 |
| Date `SUN 20 DEC` | 36 / 164 / 210 / 26 | 36.5 to 180, 169 to 184.5 | Left aligned; sample date |
| Battery glyph | 289 / 170 / 24 / 13 | 289 to 316.2, 170 to 183.2 | Outline + nub + fill |
| Battery fill | 292 / 173 / 15 / 7 | 82% of 18 px max | Rounded rect, amber |
| Battery nub | 313 / 173 / 3 / 7 | Included above | Rounded rect |
| Battery percent `82%` | 308 / 165 / 42 / 24 | 320 to 349.5, 171.2 to 182.2 | Right aligned; sample 82% |
| STEPS label | 36 / 364 / 80 / 16 | 36.2 to 78.2, 368 to 376.5 | Tracked caps |
| Percent `78%` | 170 / 364 / 72 / 16 | 216.8 to 241.8, 367.5 to 376.5 | Right aligned at x = 242 |
| Steps value `6,240 / 8,000` | 36 / 378 / 206 / 28 | 37.5 to 179, 381 to 404.5 | Sample count / goal |
| Progress track | 36 / 411 / 206 / 6 | 36 to 242, 411 to 417 | Radius 3 |
| Progress fill | 36 / 411 / 161 / 6 | 78% of 206 = 161 px | Radius 3, amber |
| RUN pill (visual) | 250 / 368 / 100 / 50 | Pill 250 to 350, 368 to 418 | Asset `run-button.png` |
| RUN touch target / press | 250 / 368 / 100 / 50 | Same as pill | `IMG_CLICK`, type `OUTDOOR_RUNNING` |
| Runner icon (in asset) | 268.7 to 292.7 box | ink 270.5 to 288.8, 383 to 402.8 | 24 px box, dark ink |
| RUN label (in asset) | starts x = 299.2 | ink 300.2 to 330.2, 388.2 to 398 | 13.5 px, tracked |

The footer block spans y = 368 to 418 on the deep green foreground. Gap between progress bar end (x = 242) and RUN pill (x = 250) is 8 px.

## Typography

- **Design target:** Ubuntu Sans (variable). Time Light (~360 weight), date 450, labels 500, percent 580, steps value 470, RUN 640. Chosen for a humanist geometric shape and tabular-feeling digits; all sample times (`10:09`, `23:59`, `00:00`) measure the same width.
- **Sizes and tracking (mockup):**

| Role | Size | Tracking | Case |
|---|---|---|---|
| Time | 130 px | -0.5 px | Numerals |
| Date | 21 px | +3.4 px | Upper |
| Battery percent | 15 px | +0.4 px | Numerals |
| Labels (STEPS) | 11.5 px | +2.4 px | Upper |
| Percent | 12 px | +0.8 px | Numerals |
| Steps value | 24 px | +0.3 px | Numerals + comma |
| RUN | 13.5 px | +2.0 px | Upper |

- **On device:** hmUI `TEXT` supports `text_size` and `char_space` (verified in watchface API docs), so tracking is reproducible. Native watchface font differs from Ubuntu Sans; the skeleton specifies the same sizes and boxes. Tune `text_size` and y in the simulator if the system font is wider or taller.
- **Fallback:** if the native time weight is not close enough, export time digits as PNG sprites. Not included in v1; native TEXT is the intended route.
- No Khmer script text anywhere.

## Assets

Ship in `assets/bip6.s/` (paths in code are relative to that root):

| File | Size | Format | Purpose |
|---|---|---|---|
| `background.png` | 390 x 450 | RGB PNG | Static plate: dawn sky, peach glow, far hills, sunlit fields, sugar palms, broadleaf trees, temple silhouette, foreground grass. No text or icons. |
| `run-button.png` | 100 x 50 | RGBA PNG | RUN pill normal state (amber `#D08B47`, dark runner + RUN) |
| `run-button-press.png` | 100 x 50 | RGBA PNG | RUN pill pressed state (deep amber `#B2763C`) |

Design source and previews in this folder:

| File | Purpose |
|---|---|
| `mockup.png` | 390 x 450 finished preview (10:09, SUN 20 DEC, 82%, 6,240 / 8,000, 78%, RUN) |
| `preview@2x.png` | 780 x 900 review render |
| `render.py` | Python + Pillow generator for every PNG above (4x supersampled) |
| `watchface-index.js` | hmUI skeleton matching this document |

## hmUI widget mapping

| Order | Widget | Geometry | Source / text | Update |
|---|---|---|---|---|
| 1 | `IMG` | 0, 0 (390 x 450 intrinsic) | `background.png` | Static |
| 2 | `TEXT` | 15, 43, 360, 100 | `HH:MM`, `#F3E8D3`, size 130, center | TIME sensor CHANGE |
| 3 | `TEXT` | 36, 164, 210, 26 | `SUN 20 DEC`, `#D6C8B0`, size 21, left, `char_space` 3.4 | TIME sensor CHANGE |
| 4 | `FILL_RECT` | 292, 173, w, 7 | Battery fill, `#D08B47`, radius 1.4 | BATTERY CHANGE, `w = round(18 * pct / 100)` |
| 5 | `FILL_RECT` | 313, 173, 3, 7 | Battery nub, `#D6C8B0`, radius 1 | Static |
| 6 | `STROKE_RECT` | 289, 170, 24, 13 | Battery outline, `#D6C8B0`, radius 3, `line_width` 1.5 | Static |
| 7 | `TEXT` | 308, 165, 42, 24 | `82%`, `#D6C8B0`, size 15, right, `char_space` 0.4 | BATTERY CHANGE |
| 8 | `TEXT` | 36, 364, 80, 16 | `STEPS`, `#C8BAA0`, size 11.5, left, `char_space` 2.4 | Static |
| 9 | `TEXT` | 170, 364, 72, 16 | `78%`, `#EEB876`, size 12, right, `char_space` 0.8 | STEP CHANGE |
| 10 | `TEXT` | 36, 378, 206, 28 | `6,240 / 8,000`, `#EDE0C8`, size 24, left | STEP CHANGE |
| 11 | `FILL_RECT` | 36, 411, 206, 6 | Track, `#54604A`, radius 3 | Static |
| 12 | `FILL_RECT` | 36, 411, w, 6 | Fill, `#D08B47`, radius 3 | STEP CHANGE, `w = max(6, round(206 * ratio))`; hidden at 0 |
| 13 | `IMG` | 250, 368 (100 x 50 intrinsic) | `run-button.png` | Static visual |
| 14 | `IMG_CLICK` | 250, 368, 100, 50 | `run-button-press.png`, `type: OUTDOOR_RUNNING` | Native tap action |

## RUN button

- **Assets:** `run-button.png` (normal) and `run-button-press.png` (pressed), both 100 x 50 RGBA with transparent corners, pill radius 25.
- **Hit area:** x = 250 to 350, y = 368 to 418 (100 x 50 px, about 12.8 x 6.4 mm on the Bip 6 display). It is the only interactive target on the face and sits in the lower right, clear of the edge and of the progress bar.
- **Action:** `hmUI.createWidget(hmUI.widget.IMG_CLICK, { x: 250, y: 368, w: 100, h: 50, src: 'run-button-press.png', type: hmUI.data_type.OUTDOOR_RUNNING })`.
- **Why this call:** the watchface API documents `hmUI.data_type.OUTDOOR_RUNNING` ("Outdoor running, can only be used with IMG_CLICK for jumping", API_LEVEL 1.0+) and `IMG_CLICK` as the watchface-native jump widget. `hmApp.startApp` is a Mini Program API, not a watchface API, so it is not used.
- **Press feedback:** the docs describe `IMG_CLICK.src` as the image shown when clicked. The skeleton layers a normal `IMG` underneath and an `IMG_CLICK` with the pressed asset on top, so the button is visible in both states.
- **Flag for device verification (Bip 6, API_LEVEL 4.2):** confirm that `OUTDOOR_RUNNING` opens the running workout page on the target firmware, and confirm whether `IMG_CLICK.src` renders only while pressed. If `src` renders persistently, drop the separate normal `IMG` and use the normal asset in `IMG_CLICK`, or make the hotspot transparent and rely on the press overlay. If a JS callback is ever required instead, `@zos/router` `launchApp({ appId: SYSTEM_APP_SPORT, native: true })` is documented at API_LEVEL 3.0+ for Mini Programs but must be tested inside the watchface runtime.

## Steps goal progress

- Read `stepSensor = hmSensor.createSensor(hmSensor.id.STEP)`. API exposes `current` and `target` (daily step goal).
- `goal = stepSensor.target > 0 ? stepSensor.target : FALLBACK_STEP_GOAL`, with `FALLBACK_STEP_GOAL = 8000` (documented default when the sensor gives no goal).
- `ratio = clamp(current / goal, 0, 1)`; percent = `round(ratio * 100)`; bar width = `max(6, round(206 * ratio))` px, hidden when ratio is 0. Counts over goal cap the bar and percent at 100%.
- Display: `STEPS` label, percent at the right end of the bar column, `6,240 / 8,000` value below, rounded bar at the bottom. Sample = 6,240 of 8,000, which is 78% and a 161 px fill.
- Value uses one native `TEXT` widget with uniform styling so it updates without runtime text measurement. The two-tone emphasis was dropped deliberately for clean device updates.
- Listen on `hmSensor.event.CHANGE` for TIME, BATTERY and STEP; call each updater once in `build()`.

## Legibility checks

- Time ink 300 px wide, 94 px tall, centered on the dark teal sky, 13.8:1 worst-case contrast.
- Date and battery row sits on the darker upper sky, 8.8:1 and 9.1:1, uncluttered by the landscape.
- Steps value is 24 px warm sandstone at 10.9:1; STEPS label 6.2:1; percent 6.6:1; progress fill amber on deep green.
- RUN button dark ink on amber is 6.7:1; pill area is large and isolated on the deep green footer.
- Track is a quiet 2.6:1 against the footer and still visible when the bar is partially filled.
- All content boxes stay inside x 36 to 350, y 46 to 418.

## Remaining work to ship

1. **Scaffold the Zeus CLI watchface project** (or the shared angkor-face project) for target `bip6`: `appType: "watchface"`, `designWidth: 390`, platform `{ "st": "s", "dw": 390 }`, runtime `apiVersion` floor 4.2 (or lower if device tests pass), `module.watchface.path` pointing to the watchface entry, assets under `assets/bip6.s/`.
2. **Port the skeleton:** copy `watchface-index.js` to the watchface entry and copy `background.png`, `run-button.png`, `run-button-press.png` into `assets/bip6.s/`.
3. **Simulator check on Bip 6 (390 x 450):** verify TEXT metrics and `char_space`, STROKE_RECT `line_width: 1.5`, FILL_RECT radius and `prop.MORE` updates, battery fill width, bar fill at 0% and 100%, and the weekday function.
4. **Device check:** verify `IMG_CLICK` + `OUTDOOR_RUNNING` launches the running workout on Bip 6 firmware; verify pressed-image behavior and adjust the layering if needed.
5. **Sensor check:** confirm `stepSensor.target` returns the user's configured daily goal and updates on change; confirm fallback 8000 when target is 0 or missing.
6. **Display check:** review the green landscape and text contrast at real AMOLED brightness levels; tune sky/green gradient stops if the greens read too dark or too bright on hardware.
7. **Optional AOD pass:** this design targets the normal always-lit face only; if AOD is required, add a dimmed plate and `show_level` rules.
8. **Package and submit:** capture store screenshots, run `zeus build`, and follow watchface submission steps for the Zepp app.
