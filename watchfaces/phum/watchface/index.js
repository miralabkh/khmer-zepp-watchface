// Phum watch face entry.
// Target: Amazfit Bip 6 (390 x 450), Zepp OS 5.0, API_LEVEL 4.2.
// Layout coordinates match designs/03-phum/DESIGN.md.
// Uses the WatchFace lifecycle with @zos/ui, @zos/sensor, @zos/router and timer.

import * as UI from '@zos/ui'
import { Time, Battery, Step, HeartRate } from '@zos/sensor'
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

const COLORS = {
  ink: 0x33230f, // time and values, deep brown
  date: 0x3f2a12,
  battery: 0x2b7f4b, // leaf green
  steps: 0xb96b0c, // amber brown
  stepGoal: 0x7f5a26,
  heart: 0xc9432f, // hibiscus red
  heartUnit: 0xa8452f,
}

// Fallback when the user's daily step goal is unavailable or zero.
const DEFAULT_STEP_GOAL = 8000

// Time cells: four 68 x 116 digit sprites at y 44.
const TIME_Y = 44
const DIGIT_X = [45, 111, 214, 280]

// Gauge rings: track centerline radius 16.25, stroke 7, widget box 40 x 40.
const GAUGES = [
  { key: 'battery', cx: 78, cy: 266.5, color: COLORS.battery, icon: 'icon_battery.png' },
  { key: 'steps', cx: 68, cy: 335.5, color: COLORS.steps, icon: 'icon_steps.png' },
  { key: 'heart', cx: 58, cy: 404.5, color: COLORS.heart, icon: 'icon_heart.png' },
]

// hmSensor TIME.week is 1 = Monday .. 7 = Sunday, so week % 7 indexes WEEK.
const WEEK = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
const MONTH = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

let digitWidgets = []
let arcWidgets = {}
let dateWidget = null
let batteryWidget = null
let stepsMainWidget = null
let stepsGoalWidget = null
let heartValueWidget = null
let heartUnitWidget = null

let timeSensor = null
let batterySensor = null
let stepSensor = null
let heartSensor = null
let clockTimer = null
let clockTimerKind = null
let onPerMinuteHandler = null
let last = {}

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

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v))
}

function pad2(n) {
  return (n < 10 ? '0' : '') + n
}

function formatSteps(n) {
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function endAngle(fraction) {
  return -90 + 360 * clamp(fraction, 0, 1)
}

function readBattery() {
  return clamp(Math.round(batterySensor.getCurrent() || 0), 0, 100)
}

function readSteps() {
  return Math.max(0, Math.round(stepSensor.getCurrent() || 0))
}

function readGoal() {
  const target = Number(stepSensor.getTarget()) || 0
  return target > 0 ? Math.round(target) : DEFAULT_STEP_GOAL
}

function readHeart() {
  return Math.max(0, Math.round(heartSensor.getLast() || 0))
}

function formatDate() {
  const t = timeSensor
  // getDay(): 1 = Monday .. 7 = Sunday; WEEK is Sunday-first.
  const weekday = WEEK[(t.getDay() || 1) % 7] || ''
  const day = pad2(t.getDate())
  const month = MONTH[(t.getMonth() - 1) % 12] || ''
  return weekday + ' ' + day + ' ' + month
}

function setDigit(index, digit) {
  digitWidgets[index].setProperty(UI.prop.SRC, 'digits/' + digit + '.png')
}

function setArc(key, fraction) {
  const g = GAUGES.find((item) => item.key === key)
  if (!g || !arcWidgets[key]) return
  arcWidgets[key].setProperty(UI.prop.MORE, {
    x: g.cx - 20,
    y: Math.floor(g.cy - 20),
    w: 40,
    h: 40,
    radius: 16.25,
    start_angle: -90,
    end_angle: endAngle(fraction),
    line_width: 7,
    color: g.color,
  })
}

function refreshTime() {
  const hh = pad2(timeSensor.getHours())
  const mm = pad2(timeSensor.getMinutes())
  const key = hh + mm
  if (last.time === key) return
  last.time = key
  setDigit(0, hh.charAt(0))
  setDigit(1, hh.charAt(1))
  setDigit(2, mm.charAt(0))
  setDigit(3, mm.charAt(1))
}

function refreshDate() {
  const text = formatDate()
  if (last.date === text) return
  last.date = text
  dateWidget.setProperty(UI.prop.TEXT, text)
}

function refreshBattery() {
  const battery = readBattery()
  if (last.battery === battery) return
  last.battery = battery
  batteryWidget.setProperty(UI.prop.TEXT, battery + '%')
  setArc('battery', battery / 100)
}

function refreshSteps() {
  const steps = readSteps()
  const goal = readGoal()
  const key = steps + '/' + goal
  if (last.steps === key) return
  last.steps = key
  stepsMainWidget.setProperty(UI.prop.TEXT, formatSteps(steps))
  stepsGoalWidget.setProperty(UI.prop.TEXT, '/ ' + formatSteps(goal))
  setArc('steps', goal > 0 ? steps / goal : 0)
}

function refreshHeart() {
  const heart = readHeart()
  if (last.heart === heart) return
  last.heart = heart
  const text = heart > 0 ? String(heart) : '--'
  heartValueWidget.setProperty(UI.prop.TEXT, text)
  // Three-digit values need more room: move BPM right so all digits show.
  heartUnitWidget.setProperty(UI.prop.MORE, {
    x: text.length >= 3 ? 154 : 134,
    y: 411,
    w: 40,
    h: 18,
  })
  setArc('heart', heart > 0 ? clamp(heart, 0, 150) / 150 : 0)
}

function tick() {
  refreshTime()
  refreshDate()
  // Sensor events drive these too; the tick is a cheap fallback in case one is missed.
  refreshBattery()
  refreshSteps()
  refreshHeart()
}

function onHeartLast() {
  refreshHeart()
}

WatchFace({
  onInit() {
    last = {}
    digitWidgets = []
    arcWidgets = {}
  },

  build() {
    // Data sources.
    timeSensor = new Time()
    batterySensor = new Battery()
    stepSensor = new Step()
    heartSensor = new HeartRate()

    // Snapshot initial values so every widget is born with real data, not zeros.
    const bootTime = pad2(timeSensor.getHours()) + pad2(timeSensor.getMinutes())
    const bootDigits = [bootTime.charAt(0), bootTime.charAt(1), bootTime.charAt(2), bootTime.charAt(3)]
    const bootDate = formatDate()
    const bootBattery = readBattery()
    const bootSteps = readSteps()
    const bootGoal = readGoal()
    const bootHeart = readHeart()

    // Static plate: village illustration, veranda cards, gauge tracks, static labels.
    UI.createWidget(UI.widget.IMG, { x: 0, y: 0, w: 390, h: 450, src: 'background.png' })

    // Metric icons centered inside each gauge ring.
    GAUGES.forEach((g) => {
      UI.createWidget(UI.widget.IMG, {
        x: g.cx - 14,
        y: Math.floor(g.cy - 14),
        src: g.icon,
      })
    })

    // Static colon between hour and minute.
    UI.createWidget(UI.widget.IMG, { x: 176, y: TIME_Y, src: 'digits/colon.png' })

    // Hour and minute digit sprites, swapped through UI.prop.SRC.
    DIGIT_X.forEach((x, i) => {
      digitWidgets.push(
        UI.createWidget(UI.widget.IMG, {
          x: x,
          y: TIME_Y,
          src: 'digits/' + bootDigits[i] + '.png',
        })
      )
    })

    // Date line under the corner flowers.
    dateWidget = UI.createWidget(UI.widget.TEXT, {
      x: 70,
      y: 16,
      w: 250,
      h: 20,
      text: bootDate,
      text_size: 16,
      char_space: 3,
      color: COLORS.date,
      text_style: UI.text_style.NONE,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
    })

    // Battery value, right aligned on the battery veranda card.
    batteryWidget = UI.createWidget(UI.widget.TEXT, {
      x: 234,
      y: 248,
      w: 100,
      h: 37,
      text: bootBattery + '%',
      text_size: 31,
      color: COLORS.ink,
      text_style: UI.text_style.NONE,
      align_h: UI.align.RIGHT,
      align_v: UI.align.CENTER_V,
    })

    // Steps: current count and user goal, right aligned as a pair.
    stepsMainWidget = UI.createWidget(UI.widget.TEXT, {
      x: 186,
      y: 317,
      w: 104,
      h: 37,
      text: formatSteps(bootSteps),
      text_size: 29,
      color: COLORS.ink,
      text_style: UI.text_style.NONE,
      align_h: UI.align.RIGHT,
      align_v: UI.align.CENTER_V,
    })
    stepsGoalWidget = UI.createWidget(UI.widget.TEXT, {
      x: 272,
      y: 325,
      w: 72,
      h: 27,
      text: '/ ' + formatSteps(bootGoal),
      text_size: 16,
      color: COLORS.stepGoal,
      text_style: UI.text_style.NONE,
      align_h: UI.align.RIGHT,
      align_v: UI.align.CENTER_V,
    })

    // Heart rate panel: label is baked into the plate, value and unit are text.
    const bootHeartText = bootHeart > 0 ? String(bootHeart) : '--'
    heartValueWidget = UI.createWidget(UI.widget.TEXT, {
      x: 96,
      y: 397,
      w: 58,
      h: 32,
      text: bootHeartText,
      text_size: 28,
      color: COLORS.ink,
      text_style: UI.text_style.NONE,
      align_h: UI.align.LEFT,
      align_v: UI.align.CENTER_V,
    })
    heartUnitWidget = UI.createWidget(UI.widget.TEXT, {
      x: bootHeartText.length >= 3 ? 154 : 134,
      y: 411,
      w: 40,
      h: 18,
      text: 'BPM',
      text_size: 14,
      color: COLORS.heartUnit,
      text_style: UI.text_style.NONE,
      align_h: UI.align.LEFT,
      align_v: UI.align.CENTER_V,
    })

    // Gauge arcs drawn over the baked cream tracks. Angles: 0 deg at 3 o'clock,
    // -90 is 12 o'clock, sweep clockwise.
    GAUGES.forEach((g) => {
      const fraction =
        g.key === 'battery'
          ? bootBattery / 100
          : g.key === 'steps'
            ? bootGoal > 0
              ? bootSteps / bootGoal
              : 0
            : bootHeart > 0
              ? clamp(bootHeart, 0, 150) / 150
              : 0
      arcWidgets[g.key] = UI.createWidget(UI.widget.ARC, {
        x: g.cx - 20,
        y: Math.floor(g.cy - 20),
        w: 40,
        h: 40,
        radius: 16.25,
        start_angle: -90,
        end_angle: endAngle(fraction),
        line_width: 7,
        color: g.color,
      })
    })

    // RUN gate: IMG_CLICK with OUTDOOR_RUNNING jumps straight to the running page.
    // The full 134 x 61 asset rect is the touch target.
    const runVisual = UI.createWidget(UI.widget.IMG, {
      x: 242,
      y: 374,
      w: 134,
      h: 61,
      src: 'btn_run.png',
    })
    if (IMG_CLICK_WIDGET !== undefined && OUTDOOR_RUNNING !== undefined) {
      UI.createWidget(IMG_CLICK_WIDGET, {
        x: 242,
        y: 374,
        w: 134,
        h: 61,
        src: 'btn_run.png',
        type: OUTDOOR_RUNNING,
      })
    } else if (runVisual && typeof runVisual.addEventListener === 'function') {
      runVisual.addEventListener(UI.event.CLICK_UP, () => {
        try {
          launchApp({ appId: SYSTEM_APP_SPORT, native: true })
        } catch (e) {}
      })
    }

    // Record what is already on screen so refreshes only touch changed values.
    last = {
      time: bootTime,
      date: bootDate,
      battery: bootBattery,
      steps: bootSteps + '/' + bootGoal,
      heart: bootHeart,
    }

    // Sensor events.
    batterySensor.onChange(refreshBattery)
    stepSensor.onChange(refreshSteps)
    heartSensor.onLastChange(onHeartLast)

    // Time has no generic change event; refresh on per-minute and a one second
    // poll. Both paths dedupe values so they do not double-draw.
    onPerMinuteHandler = tick
    if (typeof timeSensor.onPerMinute === 'function') {
      try {
        timeSensor.onPerMinute(onPerMinuteHandler)
      } catch (e) {}
    }
    startClockTimer(tick)

    try {
      UI.createWidget(UI.widget.WIDGET_DELEGATE, {
        resume_call: () => {
          tick()
          startClockTimer(tick)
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
    if (heartSensor) heartSensor.offLastChange(onHeartLast)
    if (batterySensor) batterySensor.offChange(refreshBattery)
    if (stepSensor) stepSensor.offChange(refreshSteps)
  },
})
