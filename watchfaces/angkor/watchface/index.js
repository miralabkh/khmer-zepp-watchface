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

import * as UI from '@zos/ui'
import { Time, Battery, Step } from '@zos/sensor'
import { launchApp, SYSTEM_APP_SPORT } from '@zos/router'

// Legacy watchface globals may or may not exist; use the module API and resolve
// the watchface-only jump widget/constant defensively.
const LEGACY_UI = typeof hmUI !== 'undefined' ? hmUI : null
const IMG_CLICK_WIDGET =
  UI.widget.IMG_CLICK !== undefined
    ? UI.widget.IMG_CLICK
    : LEGACY_UI && LEGACY_UI.widget
      ? LEGACY_UI.widget.IMG_CLICK
      : undefined
const OUTDOOR_RUNNING =
  UI.data_type && UI.data_type.OUTDOOR_RUNNING !== undefined
    ? UI.data_type.OUTDOOR_RUNNING
    : LEGACY_UI && LEGACY_UI.data_type
      ? LEGACY_UI.data_type.OUTDOOR_RUNNING
      : undefined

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

let clockTimer = null
let clockTimerKind = null
let timeSensor = null
let batterySensor = null
let stepSensor = null
let onPerMinuteHandler = null
let batteryChangeHandler = null
let stepChangeHandler = null

function stopClockTimer() {
  if (clockTimer === null) return
  try {
    if (clockTimerKind === 'zos' && typeof timer !== 'undefined' && timer && typeof timer.stopTimer === 'function') {
      timer.stopTimer(clockTimer)
    } else if (clockTimerKind === 'js' && typeof clearInterval === 'function') {
      clearInterval(clockTimer)
    }
  } catch (e) {}
  clockTimer = null
  clockTimerKind = null
}

function startClockTimer(callback) {
  stopClockTimer()
  try {
    if (typeof timer !== 'undefined' && timer && typeof timer.createTimer === 'function') {
      clockTimer = timer.createTimer(1000, 1000, callback, {})
      clockTimerKind = 'zos'
      return
    }
  } catch (e) {}
  try {
    if (typeof setInterval === 'function') {
      clockTimer = setInterval(callback, 1000)
      clockTimerKind = 'js'
    }
  } catch (e) {}
}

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

WatchFace({
  build() {
    // ---- sensors (read once before creating widgets) ----
    timeSensor = new Time()
    batterySensor = new Battery()
    stepSensor = new Step()

    // ---- static plate: dawn teal sky, peach glow, green landscape, Angkor Wat silhouette ----
    UI.createWidget(UI.widget.IMG, {
      x: 0,
      y: 0,
      src: 'background.png',
    })

    // ---- time: large, centred, light weight ----
    const timeWidget = UI.createWidget(UI.widget.TEXT, {
      x: 15,
      y: 43,
      w: 360,
      h: 100,
      color: COLORS.time,
      text_size: 130,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      text: pad2(timeSensor.getHours()) + ':' + pad2(timeSensor.getMinutes()),
    })

    // ---- date row: date left, battery right ----
    const dateWidget = UI.createWidget(UI.widget.TEXT, {
      x: 36,
      y: 164,
      w: 210,
      h: 26,
      color: COLORS.date,
      text_size: 21,
      align_h: UI.align.LEFT,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      char_space: 3.4,
      text: 'SUN 20 DEC',
    })

    // Battery glyph: fill, nub, outline, percent text.
    const batteryFill = UI.createWidget(UI.widget.FILL_RECT, {
      x: BAT_FILL_X,
      y: BAT_FILL_Y,
      w: BAT_FILL_MAX_W,
      h: BAT_FILL_H,
      radius: 1.4,
      color: COLORS.amber,
    })
    UI.createWidget(UI.widget.FILL_RECT, {
      x: 313,
      y: 173,
      w: 3,
      h: 7,
      radius: 1,
      color: COLORS.date,
    })
    UI.createWidget(UI.widget.STROKE_RECT, {
      x: 289,
      y: 170,
      w: 24,
      h: 13,
      radius: 3,
      line_width: 1.5,
      color: COLORS.date,
    })
    const batteryText = UI.createWidget(UI.widget.TEXT, {
      x: 308,
      y: 165,
      w: 42,
      h: 24,
      color: COLORS.date,
      text_size: 15,
      align_h: UI.align.RIGHT,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      char_space: 0.4,
      text: batterySensor.getCurrent() + '%',
    })

    // ---- steps block: label, percent, count / goal, progress bar ----
    UI.createWidget(UI.widget.TEXT, {
      x: 36,
      y: 364,
      w: 80,
      h: 16,
      color: COLORS.label,
      text_size: 11.5,
      align_h: UI.align.LEFT,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      char_space: 2.4,
      text: 'STEPS',
    })
    const percentWidget = UI.createWidget(UI.widget.TEXT, {
      x: 170,
      y: 364,
      w: 72,
      h: 16,
      color: COLORS.amberLight,
      text_size: 12,
      align_h: UI.align.RIGHT,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      char_space: 0.8,
      text: '0%',
    })
    const stepsWidget = UI.createWidget(UI.widget.TEXT, {
      x: 36,
      y: 378,
      w: 206,
      h: 28,
      color: COLORS.value,
      text_size: 24,
      align_h: UI.align.LEFT,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
      text: '0 / 8,000',
    })
    UI.createWidget(UI.widget.FILL_RECT, {
      x: BAR_X,
      y: BAR_Y,
      w: BAR_W,
      h: BAR_H,
      radius: BAR_RADIUS,
      color: COLORS.track,
    })
    const progressFill = UI.createWidget(UI.widget.FILL_RECT, {
      x: BAR_X,
      y: BAR_Y,
      w: BAR_H,
      h: BAR_H,
      radius: BAR_RADIUS,
      color: COLORS.amber,
    })

    // ---- RUN button ----
    // Normal visual state.
    UI.createWidget(UI.widget.IMG, {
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
    if (IMG_CLICK_WIDGET !== undefined && OUTDOOR_RUNNING !== undefined) {
      UI.createWidget(IMG_CLICK_WIDGET, {
        x: RUN_X,
        y: RUN_Y,
        w: RUN_W,
        h: RUN_H,
        src: 'run-button-press.png',
        type: OUTDOOR_RUNNING,
      })
    } else {
      // Fallback: open the Sport app page when the watchface jump widget is unavailable.
      const hotspot = UI.createWidget(UI.widget.IMG, {
        x: RUN_X,
        y: RUN_Y,
        w: RUN_W,
        h: RUN_H,
        src: 'run-button-press.png',
      })
      if (hotspot && typeof hotspot.addEventListener === 'function') {
        hotspot.addEventListener(UI.event.CLICK_UP, () => {
          try {
            launchApp({ appId: SYSTEM_APP_SPORT, native: true })
          } catch (e) {}
        })
      }
    }

    // ---- updates ----
    function updateTime() {
      const t = timeSensor
      timeWidget.setProperty(UI.prop.TEXT, pad2(t.getHours()) + ':' + pad2(t.getMinutes()))
      // getDay(): 1 = Monday .. 7 = Sunday; WEEKDAYS is Sunday-first.
      const wd = WEEKDAYS[(t.getDay() || 1) % 7]
      const mon = MONTHS[Math.max(0, Math.min(11, t.getMonth() - 1))]
      dateWidget.setProperty(UI.prop.TEXT, wd + ' ' + t.getDate() + ' ' + mon)
    }

    function updateBattery() {
      const level = Math.max(0, Math.min(100, Math.round(batterySensor.getCurrent() || 0)))
      batteryText.setProperty(UI.prop.TEXT, level + '%')
      const w = Math.round(BAT_FILL_MAX_W * (level / 100))
      if (w < 1) {
        batteryFill.setProperty(UI.prop.VISIBLE, false)
      } else {
        batteryFill.setProperty(UI.prop.VISIBLE, true)
        batteryFill.setProperty(UI.prop.MORE, {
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
      const current = Math.max(0, stepSensor.getCurrent() || 0)
      const target = stepSensor.getTarget() > 0 ? stepSensor.getTarget() : FALLBACK_STEP_GOAL
      const ratio = Math.max(0, Math.min(1, current / target))
      const pct = Math.round(ratio * 100)

      stepsWidget.setProperty(UI.prop.TEXT, formatNumber(current) + ' / ' + formatNumber(target))
      percentWidget.setProperty(UI.prop.TEXT, pct + '%')

      if (ratio <= 0) {
        progressFill.setProperty(UI.prop.VISIBLE, false)
      } else {
        progressFill.setProperty(UI.prop.VISIBLE, true)
        progressFill.setProperty(UI.prop.MORE, {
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

    function refreshAll() {
      updateTime()
      updateBattery()
      updateSteps()
    }

    onPerMinuteHandler = refreshAll
    if (typeof timeSensor.onPerMinute === 'function') {
      try {
        timeSensor.onPerMinute(onPerMinuteHandler)
      } catch (e) {}
    }

    batteryChangeHandler = updateBattery
    stepChangeHandler = updateSteps
    batterySensor.onChange(batteryChangeHandler)
    stepSensor.onChange(stepChangeHandler)

    startClockTimer(refreshAll)

    try {
      UI.createWidget(UI.widget.WIDGET_DELEGATE, {
        resume_call: () => {
          refreshAll()
          startClockTimer(refreshAll)
        },
        pause_call: () => {
          stopClockTimer()
        },
      })
    } catch (e) {}
  },
  onDestroy() {
    stopClockTimer()
    if (timeSensor && onPerMinuteHandler && typeof timeSensor.offPerMinute === 'function') {
      try {
        timeSensor.offPerMinute(onPerMinuteHandler)
      } catch (e) {}
    }
    if (batterySensor && batteryChangeHandler) batterySensor.offChange(batteryChangeHandler)
    if (stepSensor && stepChangeHandler) stepSensor.offChange(stepChangeHandler)
  },
})
