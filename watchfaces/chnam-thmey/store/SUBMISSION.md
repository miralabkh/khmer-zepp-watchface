# Khmer New Year (Chnam Thmey) watchface submission

Copy-paste sheet for the Zepp Console watchface release page.

## Where to submit

- Console path: **My Service → Application Service → Watchface** (not Application)
- Watchface entry: **Khmer New Year**
- Watchface `appId`: `1143267` (must match `watchfaces/chnam-thmey/app.json`)
- If the console says the name is duplicate, an Application entry already uses "Khmer New Year". Rename or delete that unused Application entry, then use the watchface entry ID.

## Package

- Path: `watchfaces/chnam-thmey/dist/1143267-Khmer_New_Year-1.0.0-20261222211941.zab`
- Rebuild:
  ```bash
  cd watchfaces/chnam-thmey
  zeus build -t "Amazfit Bip 6"
  zeus prune --ip
  ```
- Build with `-t "Amazfit Bip 6"` so the package has one resolution (390x450). A plain `zeus build` can bundle Bip Max (432x514) and the console rejects multi-resolution watchface packages.
- Package type: watchface (`manifest.json` shows `"appType":"watchface"`)
- Version: `1.0.0` (`version.code` 1)
- Supported device: Amazfit Bip 6, 390 x 450, API_LEVEL 4.2
- App name in `app.json`: `Khmer New Year`
- Vendor: `kimhorP`

## Basic information

- Country/region: all regions (choose in console)
- Watchface category: **Abundant Data**
- Watch Face Language: English (`en-US`)
- Watch Face Preview (square screen): `watchfaces/chnam-thmey/preview.png`
  - 390 x 450, PNG, RGB, 152 KB, normal mode, not AOD

## Assets

- Store icon (240 x 240, circular, transparent corners): `watchfaces/chnam-thmey/store/icon-store-240.png`
- System icon (248 x 248, 240 opaque + 4 px transparent border): `watchfaces/chnam-thmey/store/icon-system-248.png`
- Screenshots (360 x 360, transparent, rectangular layout):
  - `watchfaces/chnam-thmey/store/screenshot-1.png`
  - `watchfaces/chnam-thmey/store/screenshot-2.png`
  - `watchfaces/chnam-thmey/store/screenshot-3.png`

## Watch Face Description

Khmer New Year (Chnam Thmey) is a bright, festive Khmer countryside watch face for the Amazfit Bip 6. A turquoise sky with bunting and kites sits above rice paddies, sugar palms, a Khmer pagoda, an ox cart and golden rice stalks. The large time sits on a warm cream sun disc, the date on a gold ribbon, and a cream panel shows battery and steps progress toward the daily goal, with a red RUN button that opens the outdoor running screen. Everything is read on the watch: no account, companion app, or network connection is needed.

## Review Notes

Watch face only, no Mini Program pages or side service. Uses `@zos/ui`, `@zos/sensor`, and `@zos/router`. Permission `data:user.hd.step` is read on the watch only to display steps and progress. No network requests, no data collection or sharing, nothing leaves the device. The RUN button opens the built-in outdoor running workout. Built for Amazfit Bip 6 (390 x 450, API_LEVEL 4.2). All visible text is live text; background, icons and RUN button are PNG assets. No Khmer script assets are used.

## Privacy statement

Khmer New Year does not collect, transmit, or share any user data. Steps and battery level are read on the watch and displayed only on the watch face.

## Permissions and declarations

- Calling permissions: `data:user.hd.step`
- SDK included: no
- Work statement: this watchface is an original design and implementation for the Amazfit Bip 6. It does not use third-party trademarks, logos, or official Amazfit/Zepp branding.

## Readiness checklist

- [x] Watchface `appId` 1143267 set in `app.json` (replace if the console entry shows a different ID)
- [x] App name and `i18n.en-US.appName` set to "Khmer New Year"
- [x] Permissions match code: `data:user.hd.step`
- [x] Package built for Bip 6 only, `appType: "watchface"`, version 1.0.0 (code 1)
- [x] Normal-mode preview 390 x 450, PNG, under 1 MB
- [x] Store icon, system icon and three 360 x 360 screenshots generated
- [ ] Submit from the Watchface page in the console
