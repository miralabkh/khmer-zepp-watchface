<div align="center">

# khmer-zepp-watchface

**Three Khmer-inspired watch faces for the Amazfit Bip 6, with a readable clock, battery, step goal and a one-tap RUN button.**

[Watch faces](#watch-faces) · [Build](#build) · [Features](#features) · [Design files](#design-files)

</div>

<p align="center">
  <img src="designs/01-angkor/mockup.png" alt="Angkor watch face with a sandstone digital clock above the five-tower Angkor Wat silhouette at dawn, step progress and an amber RUN button" width="200">
  <img src="designs/02-chnam-thmey/mockup.png" alt="Khmer New Year watch face with a teal digital clock on a cream sun over rice paddies, a pagoda, an ox cart, kites and a red RUN button" width="200">
  <img src="designs/03-phum/mockup.png" alt="Khmer Village watch face with a brown digital clock above stilted thatched huts, champa flowers, battery, steps and heart rate cards and a yellow RUN button" width="200">
</p>

## What it is

A set of three Zepp OS watch faces for the Amazfit Bip 6 (390 x 450, Zepp OS 5.0, API_LEVEL 4.2). Each one puts a Khmer landscape on the screen, Angkor Wat at dawn, the Khmer New Year countryside, or a stilted village, while keeping the time, date, battery and daily step progress readable at a glance on a small AMOLED display.

All three are standalone watch faces. There is no companion app, no phone-side settings, and no account.

## Watch faces

| Face | Folder | On the face |
| --- | --- | --- |
| Angkor | [`watchfaces/angkor`](watchfaces/angkor) | Large sandstone time over the Angkor Wat silhouette at dawn; date, battery, steps toward the daily goal, amber RUN pill |
| Chnam Thmey (Khmer New Year) | [`watchfaces/chnam-thmey`](watchfaces/chnam-thmey) | Teal time on a cream sun over rice paddies, a pagoda, an ox cart and kites; date ribbon, battery, steps toward the daily goal, red RUN button |
| Phum (Khmer Village) | [`watchfaces/phum`](watchfaces/phum) | Brown digit-sprite time over stilted huts and champa flowers; battery, steps and heart rate cards, yellow RUN gate |

## Build

Install [Node.js with npm](https://nodejs.org/en/download), then install the Zeus CLI:

```sh
npm install -g @zeppos/zeus-cli
```

Clone the repo and build a face:

```sh
git clone https://github.com/miralabkh/khmer-zepp-watchface.git
cd khmer-zepp-watchface/watchfaces/angkor
zeus build -t "Amazfit Bip 6"
```

The build writes a `.zab` package to `dist/`. Run the same command in `watchfaces/chnam-thmey` or `watchfaces/phum` for the other faces.

Keep the `-t "Amazfit Bip 6"` target. Without it, Zeus can bundle a Bip Max (432 x 514) resolution and the Zepp Console rejects multi-resolution watchface packages.

To preview a face on a connected device, run `zeus preview -t "Amazfit Bip 6"` from the face folder.

## Features

- Live time and date updates on the watch. Angkor and Chnam Thmey draw the time with native text; Phum assembles it from digit sprite assets.
- Battery percent, step count, and progress toward the daily step goal. Falls back to 8,000 steps when the watch reports no goal.
- RUN button wired to the built-in Outdoor Running workout through the watchface `IMG_CLICK` action.
- Last heart rate on Phum, shown as `--` when no reading is available.
- Self-contained: no phone-side settings app, no network access, no data collection.

## Design files

Each face has a design document with palette, contrast checks, layout coordinates and the widget mapping:

- [01 Angkor design](designs/01-angkor/DESIGN.md)
- [02 Chnam Thmey design](designs/02-chnam-thmey/DESIGN.md)
- [03 Phum design](designs/03-phum/DESIGN.md)

The `render.py` script in each design folder regenerates the background, button assets, mockup and `preview@2x.png` using Python 3 and Pillow. Store icons, screenshots and Zepp Console submission notes are in [`watchfaces/chnam-thmey/store/`](watchfaces/chnam-thmey/store) and [`watchfaces/phum/store/`](watchfaces/phum/store).
