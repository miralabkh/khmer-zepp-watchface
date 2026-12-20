/**
 * 01-angkor watchface, hmUI skeleton
 *
 * Target: Amazfit Bip 6 (target key "bip6"), 390 x 450, designWidth 390,
 * platform { st: "s", dw: 390 }, Zepp OS 5.0, API_LEVEL 4.2.
 * Assets live under assets/bip6.s/ and are referenced relative to that root:
 *   background.png, run-button.png, run-button-press.png
 * background.png is a dawn scene: deep teal sky, peach glow, lush green
 * fields, sugar palms and the Angkor Wat five-tower silhouette.
 * Layout, colours and behaviour mirror DESIGN.md in this folder.
 */

const FALLBACK_STEP_GOAL = 8000

const COLORS = {
  time: 0xf3e8d3,
  date: 0xd6c8b0,
  label: 0xc8baa0,
  value: 0xede0c8,
  amber: 0xd08b47,
  amberLight: 0xeeb876,
  track: 0x54604a,
}

const WEEKDAYS = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

// Footer geometry (1x design pixels on the 390 x 450 canvas)
const BAR_X = 36
const BAR_Y = 411
const BAR_W = 206
const BAR_H = 6
const BAR_RADIUS = 3

// Battery glyph geometry
const BAT_FILL_X = 292
const BAT_FILL_Y = 173
const BAT_FILL_H = 7
const BAT_FILL_MAX_W = 18

// RUN button geometry (also the touch hit area)
const RUN_X = 250
const RUN_Y = 368
const RUN_W = 100
const RUN_H = 50

function pad2(n) {
  return n < 10 ? '0' + n : '' + n
}

function formatNumber(n) {
  const s = String(Math.max(0, Math.round(n)))
  let out = ''
  for (let i = 0; i < s.length; i++) {
    if (i > 0 && (s.length - i) % 3 === 0) out += ','
    out += s[i]
  }
  return out
}

// Day of week from a Gregorian date, 0 = Sunday .. 6 = Saturday.
// Avoids relying on the device's week numbering (hmSensor TIME.week is 1..7).
function weekdayIndex(year, month, day) {
  const offsets = [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4]
  let y = year
  if (month < 3) y -= 1
  return (
    (y + Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400) + offsets[month - 1] + day) % 7 + 7
  ) % 7
}

Page({
  build() {
    // ---- sensors (read once before creating widgets) ----
    const timeSensor = hmSensor.createSensor(hmSensor.id.TIME)
    const batterySensor = hmSensor.createSensor(hmSensor.id.BATTERY)
    const stepSensor = hmSensor.createSensor(hmSensor.id.STEP)

    // ---- static plate: dawn teal sky, peach glow, green landscape, Angkor Wat silhouette ----
    hmUI.createWidget(hmUI.widget.IMG, {
      x: 0,
      y: 0,
      src: 'background.png',
    })

    // ---- time: large, centred, light weight ----
    const timeWidget = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 15,
      y: 43,
      w: 360,
      h: 100,
      color: COLORS.time,
      text_size: 130,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      text: pad2(timeSensor.hour) + ':' + pad2(timeSensor.minute),
    })

    // ---- date row: date left, battery right ----
    const dateWidget = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 36,
      y: 164,
      w: 210,
      h: 26,
      color: COLORS.date,
      text_size: 21,
      align_h: hmUI.align.LEFT,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      char_space: 3.4,
      text: 'SUN 20 DEC',
    })

    // Battery glyph: fill, nub, outline, percent text.
    const batteryFill = hmUI.createWidget(hmUI.widget.FILL_RECT, {
      x: BAT_FILL_X,
      y: BAT_FILL_Y,
      w: BAT_FILL_MAX_W,
      h: BAT_FILL_H,
      radius: 1.4,
      color: COLORS.amber,
    })
    hmUI.createWidget(hmUI.widget.FILL_RECT, {
      x: 313,
      y: 173,
      w: 3,
      h: 7,
      radius: 1,
      color: COLORS.date,
    })
    hmUI.createWidget(hmUI.widget.STROKE_RECT, {
      x: 289,
      y: 170,
      w: 24,
      h: 13,
      radius: 3,
      line_width: 1.5,
      color: COLORS.date,
    })
    const batteryText = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 308,
      y: 165,
      w: 42,
      h: 24,
      color: COLORS.date,
      text_size: 15,
      align_h: hmUI.align.RIGHT,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      char_space: 0.4,
      text: batterySensor.current + '%',
    })

    // ---- steps block: label, percent, count / goal, progress bar ----
    hmUI.createWidget(hmUI.widget.TEXT, {
      x: 36,
      y: 364,
      w: 80,
      h: 16,
      color: COLORS.label,
      text_size: 11.5,
      align_h: hmUI.align.LEFT,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      char_space: 2.4,
      text: 'STEPS',
    })
    const percentWidget = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 170,
      y: 364,
      w: 72,
      h: 16,
      color: COLORS.amberLight,
      text_size: 12,
      align_h: hmUI.align.RIGHT,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      char_space: 0.8,
      text: '0%',
    })
    const stepsWidget = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 36,
      y: 378,
      w: 206,
      h: 28,
      color: COLORS.value,
      text_size: 24,
      align_h: hmUI.align.LEFT,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
      text: '0 / 8,000',
    })
    hmUI.createWidget(hmUI.widget.FILL_RECT, {
      x: BAR_X,
      y: BAR_Y,
      w: BAR_W,
      h: BAR_H,
      radius: BAR_RADIUS,
      color: COLORS.track,
    })
    const progressFill = hmUI.createWidget(hmUI.widget.FILL_RECT, {
      x: BAR_X,
      y: BAR_Y,
      w: BAR_H,
      h: BAR_H,
      radius: BAR_RADIUS,
      color: COLORS.amber,
    })

    // ---- RUN button ----
    // Normal visual state.
    hmUI.createWidget(hmUI.widget.IMG, {
      x: RUN_X,
      y: RUN_Y,
      src: 'run-button.png',
    })
    // Touch target over the pill. The watchface-native way to jump to a system
    // page is IMG_CLICK with data_type; OUTDOOR_RUNNING opens the running workout
    // ("Outdoor running, can only be used with IMG_CLICK", API_LEVEL 1.0+).
    // Per docs, src is the image shown when clicked (pressed feedback).
    // Verify OUTDOOR_RUNNING and press feedback on Bip 6 / API_LEVEL 4.2.
    // If a JS callback is ever needed instead, @zos/router launchApp({ appId:
    // SYSTEM_APP_SPORT, native: true }) is documented at API_LEVEL 3.0+ for Mini
    // Programs and must be checked inside the watchface runtime.
    hmUI.createWidget(hmUI.widget.IMG_CLICK, {
      x: RUN_X,
      y: RUN_Y,
      w: RUN_W,
      h: RUN_H,
      src: 'run-button-press.png',
      type: hmUI.data_type.OUTDOOR_RUNNING,
    })

    // ---- updates ----
    function updateTime() {
      const t = timeSensor
      timeWidget.setProperty(hmUI.prop.MORE, {
        x: 15,
        y: 43,
        w: 360,
        h: 100,
        text: pad2(t.hour) + ':' + pad2(t.minute),
      })
      const wd = WEEKDAYS[weekdayIndex(t.year, t.month, t.day)]
      const mon = MONTHS[Math.max(0, Math.min(11, t.month - 1))]
      dateWidget.setProperty(hmUI.prop.MORE, {
        x: 36,
        y: 164,
        w: 210,
        h: 26,
        text: wd + ' ' + t.day + ' ' + mon,
      })
    }

    function updateBattery() {
      const level = Math.max(0, Math.min(100, Math.round(batterySensor.current || 0)))
      batteryText.setProperty(hmUI.prop.MORE, {
        x: 308,
        y: 165,
        w: 42,
        h: 24,
        text: level + '%',
      })
      const w = Math.round(BAT_FILL_MAX_W * (level / 100))
      if (w < 1) {
        batteryFill.setProperty(hmUI.prop.VISIBLE, false)
      } else {
        batteryFill.setProperty(hmUI.prop.VISIBLE, true)
        batteryFill.setProperty(hmUI.prop.MORE, {
          x: BAT_FILL_X,
          y: BAT_FILL_Y,
          w,
          h: BAT_FILL_H,
          radius: 1.4,
          color: COLORS.amber,
        })
      }
    }

    function updateSteps() {
      const current = Math.max(0, stepSensor.current || 0)
      const target = stepSensor.target > 0 ? stepSensor.target : FALLBACK_STEP_GOAL
      const ratio = Math.max(0, Math.min(1, current / target))
      const pct = Math.round(ratio * 100)

      stepsWidget.setProperty(hmUI.prop.MORE, {
        x: 36,
        y: 378,
        w: 206,
        h: 28,
        text: formatNumber(current) + ' / ' + formatNumber(target),
      })
      percentWidget.setProperty(hmUI.prop.MORE, {
        x: 170,
        y: 364,
        w: 72,
        h: 16,
        text: pct + '%',
      })

      if (ratio <= 0) {
        progressFill.setProperty(hmUI.prop.VISIBLE, false)
      } else {
        progressFill.setProperty(hmUI.prop.VISIBLE, true)
        progressFill.setProperty(hmUI.prop.MORE, {
          x: BAR_X,
          y: BAR_Y,
          w: Math.max(BAR_H, Math.round(BAR_W * ratio)),
          h: BAR_H,
          radius: BAR_RADIUS,
          color: COLORS.amber,
        })
      }
    }

    updateTime()
    updateBattery()
    updateSteps()

    timeSensor.addEventListener(hmSensor.event.CHANGE, updateTime)
    batterySensor.addEventListener(hmSensor.event.CHANGE, updateBattery)
    stepSensor.addEventListener(hmSensor.event.CHANGE, updateSteps)
  },
})
