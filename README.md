# angkor-face

A Khmer-inspired watch face for Amazfit watches, built around an Angkor-style motif.

**Status:** concept, not built yet. This README is a first pass and will be revised.

## Problem

Most watch faces for Amazfit watches look generic: dark backgrounds, standard digital clocks, no local identity. There is no simple Khmer-inspired watch face that still keeps the essentials (time, date, battery, step count) readable at a glance on a small screen.

## Design concepts

Three directions explored for the Amazfit Bip 6 (390 x 450 px). Each includes a RUN button that opens the running page and step progress toward the daily goal.

| Angkor | Chnam Thmey | Phum |
| --- | --- | --- |
| <img src="designs/01-angkor/mockup.png" width="240" alt="Angkor watch face mockup"> | <img src="designs/02-chnam-thmey/mockup.png" width="240" alt="Chnam Thmey watch face mockup"> | <img src="designs/03-phum/mockup.png" width="240" alt="Phum watch face mockup"> |
| Minimal green Angkor Wat at dawn | Bright festive Khmer countryside | Warm green Khmer village |

## How it works

1. The watch face renders a static Angkor-inspired background image sized for the target device.
2. The time and date are drawn on top as native text, so they stay crisp and update every second.
3. Small status elements (battery, steps, heart rate) sit in cleared areas of the background that stay readable without covering the motif.
4. The user installs the watch face on the phone via the Zepp app and picks it from the watch face list.

Assumption: the design is a single static background with native text widgets, not an animated face.

## Scope

In:
- One watch face with an Angkor-inspired Khmer motif.
- Native time, date, battery, and step display.
- Target devices listed explicitly in the project manifest.

Out:
- Phone-side settings app for colors or layout.
- Animated backgrounds and multi-screen faces.
- Khmer script text (native text rendering depends on device font support; the motif carries the Khmer identity).

## Planned stack

- Zepp OS watch face project built with Zeus CLI.
- Background image exported as PNG for the target screen resolution.
- Native watch face text and data widgets (time, date, battery, steps).
