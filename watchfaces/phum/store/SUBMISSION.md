# Khmer Village (Phum) watchface submission

Copy-paste sheet for the Zepp Console watchface release page.

## Where to submit

- Console path: **My Service → Application Service → Watchface** (not Application)
- Watchface entry: **Khmer Village**
- Watchface `appId`: `1143062` (must match `watchfaces/phum/app.json`)

## Package

- Path: `watchfaces/phum/dist/1143062-Khmer_Village-1.0.0-20261221204548.zab`
- Rebuild:
  ```bash
  cd watchfaces/phum
  zeus build -t "Amazfit Bip 6"
  zeus prune --ip
  ```
- Build with `-t "Amazfit Bip 6"` so the package has one resolution (390x450). A plain `zeus build` also bundled Bip Max (432x514) and the console rejected it.
- Package type: watchface (`manifest.json` shows `"appType":"watchface"`)
- Version: `1.0.0` (`version.code` 1)
- Supported device: Amazfit Bip 6, 390 x 450, API_LEVEL 4.2
- App name in `app.json`: `Khmer Village`
- Vendor: `kimhorP`

## Basic information

- Country/region: all regions (choose in console)
- Watchface category: **Abundant Data**
- Watch Face Language: English (`en-US`)
- Watch Face Preview (square screen): `watchfaces/phum/preview.png`
  - 390 x 450, PNG, RGB, 117 KB, normal mode, not AOD

## Assets

- Store icon (240 x 240, circular, transparent corners): `watchfaces/phum/store/icon-store-240.png`
- System icon (248 x 248, 240 opaque + 4 px transparent border): `watchfaces/phum/store/icon-system-248.png`
- Screenshots (360 x 360, transparent, rectangular layout):
  - `watchfaces/phum/store/screenshot-1.png`
  - `watchfaces/phum/store/screenshot-2.png`
  - `watchfaces/phum/store/screenshot-3.png`

## Watch Face Description

Khmer Village (Phum) is a warm green Khmer countryside watch face for the Amazfit Bip 6. Stilted thatched huts sit among sugar palms, with bunting and golden champa flowers framing a large digital clock. The face shows the date, battery level, steps with daily goal, and last heart rate, plus a RUN button that opens the outdoor running screen. Everything is read on the watch: no account, companion app, or network connection is needed.

## Review Notes

Watch face only, no Mini Program pages or side service. Uses `@zos/ui`, `@zos/sensor`, and `@zos/router`. Permissions `data:user.hd.step` and `data:user.hd.heart_rate` are read on the watch only to display current steps and last heart rate. No network requests, no data collection or sharing, nothing leaves the device. The RUN button opens the built-in outdoor running workout. Built for Amazfit Bip 6 (390 x 450, API_LEVEL 4.2). All visible text is live text; the background, digit sprites, gauge icons and button are PNG assets.

## Privacy statement

Khmer Village does not collect, transmit, or share any user data. Steps, heart rate, and battery level are read on the watch and displayed only on the watch face.

## Permissions and declarations

- Calling permissions: `data:user.hd.step`, `data:user.hd.heart_rate`
- SDK included: no
- Work statement: this watchface is an original design and implementation for the Amazfit Bip 6. It does not use third-party trademarks, logos, or official Amazfit/Zepp branding.
