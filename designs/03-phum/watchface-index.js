// 03-phum watchface entry: hmUI skeleton matching DESIGN.md.
// Target: Amazfit Bip 6 (390 x 450), Zepp OS 5.0, API_LEVEL 4.2.
// Widget and sensor names below follow the watchface API docs (hmUI.widget.ARC,
// TEXT, IMG, IMG_CLICK, hmSensor STEP/TIME/BATTERY/HEART). Still verify on device.

// Warm green Khmer village palette (see DESIGN.md).
const COLORS = {
  ink: 0x33230f,
  date: 0x3f2a12,
  battery: 0x2b7f4b,
  steps: 0xb96b0c,
  stepGoal: 0x7f5a26,
  heart: 0xc9432f,
  heartUnit: 0xa8452f,
}

const DEFAULT_STEP_GOAL = 8000 // fallback if hmSensor STEP.target is unavailable or 0

// Time slots: 68 x 116 digit cells (colon 40 x 116), y 44, ink box x 45..345, y 45..159.
const TIME_Y = 44
const DIGIT_SLOTS = [
  { key: 'h1', x: 45 },
  { key: 'h2', x: 111 },
  { key: 'm1', x: 214 },
  { key: 'm2', x: 280 },
]

// Gauge rings: centerline radius 16.25, stroke 7, widget box 40 x 40 (x = cx - 20).
const GAUGES = [
  { key: 'battery', cx: 78, cy: 266.5, color: COLORS.battery, icon: 'icon_battery.png' },
  { key: 'steps', cx: 68, cy: 335.5, color: COLORS.steps, icon: 'icon_steps.png' },
  { key: 'heart', cx: 58, cy: 404.5, color: COLORS.heart, icon: 'icon_heart.png' },
]

// hmSensor TIME.week is 1 = Monday .. 7 = Sunday, so week % 7 indexes this array.
const WEEK = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
const MONTH = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v))
}

function pad2(n) {
  return String(n).padStart(2, '0')
}

function formatSteps(n) {
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

Page({
  build() {
    // Static plate: towers, terraces, gauge tracks, static labels. No data on it.
    hmUI.createWidget(hmUI.widget.IMG, { x: 0, y: 0, src: 'background.png' })

    // Static metric icons inside the rings.
    GAUGES.forEach((g) => {
      hmUI.createWidget(hmUI.widget.IMG, {
        x: g.cx - 14,
        y: Math.floor(g.cy - 14),
        src: g.icon,
      })
    })

    // Gold colon, fixed.
    hmUI.createWidget(hmUI.widget.IMG, { x: 176, y: TIME_Y, src: 'digits/colon.png' })

    // Hour and minute glyphs, swapped via SRC.
    this._digitWidgets = {}
    DIGIT_SLOTS.forEach((slot) => {
      this._digitWidgets[slot.key] = hmUI.createWidget(hmUI.widget.IMG, {
        x: slot.x,
        y: TIME_Y,
        src: 'digits/0.png',
      })
    })

    // Date. TEXT supports char_space for tracking.
    this._dateWidget = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 70,
      y: 16,
      w: 250,
      h: 20,
      text: 'SAT 20 DEC',
      text_size: 16,
      char_space: 3,
      color: COLORS.date,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
    })

    // Battery value.
    this._batteryText = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 234,
      y: 248,
      w: 100,
      h: 37,
      text: '82%',
      text_size: 31,
      color: COLORS.ink,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.RIGHT,
      align_v: hmUI.align.CENTER_V,
    })

    // Steps: current count plus daily goal, right aligned as a pair.
    this._stepsMain = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 208,
      y: 317,
      w: 82,
      h: 37,
      text: '6,240',
      text_size: 29,
      color: COLORS.ink,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.RIGHT,
      align_v: hmUI.align.CENTER_V,
    })
    this._stepsGoal = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 282,
      y: 325,
      w: 62,
      h: 27,
      text: '/ 8,000',
      text_size: 16,
      color: COLORS.stepGoal,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.RIGHT,
      align_v: hmUI.align.CENTER_V,
    })

    // Heart rate panel: label is baked into the plate, value and unit are text.
    this._heartText = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 96,
      y: 397,
      w: 44,
      h: 32,
      text: '72',
      text_size: 28,
      color: COLORS.ink,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.LEFT,
      align_v: hmUI.align.CENTER_V,
    })
    this._heartUnit = hmUI.createWidget(hmUI.widget.TEXT, {
      x: 134,
      y: 411,
      w: 40,
      h: 18,
      text: 'BPM',
      text_size: 14,
      color: COLORS.heartUnit,
      text_style: hmUI.text_style.NONE,
      align_h: hmUI.align.LEFT,
      align_v: hmUI.align.CENTER_V,
    })

    // Gauge arcs over the baked tracks. ARC takes x/y/w/h plus radius; angles use
    // 0 deg at 3 o'clock, so -90 is 12 o'clock and sweeps clockwise.
    this._arcs = {}
    GAUGES.forEach((g) => {
      this._arcs[g.key] = hmUI.createWidget(hmUI.widget.ARC, {
        x: g.cx - 20,
        y: Math.floor(g.cy - 20),
        w: 40,
        h: 40,
        radius: 16.25,
        start_angle: -90,
        end_angle: -90,
        line_width: 7,
        color: g.color,
      })
    })

    // RUN button: IMG_CLICK with type OUTDOOR_RUNNING jumps to the system running page.
    // Hit area is the full 134 x 61 asset. See DESIGN.md for the API note.
    this._runButton = hmUI.createWidget(hmUI.widget.IMG_CLICK, {
      x: 242,
      y: 374,
      w: 134,
      h: 61,
      src: 'btn_run.png',
      type: hmUI.data_type.OUTDOOR_RUNNING,
    })

    // Sensors.
    this._timeSensor = hmSensor.createSensor(hmSensor.id.TIME)
    this._batterySensor = hmSensor.createSensor(hmSensor.id.BATTERY)
    this._stepSensor = hmSensor.createSensor(hmSensor.id.STEP)
    this._heartSensor = hmSensor.createSensor(hmSensor.id.HEART)

    this._last = {}

    // Event-driven updates (no continuous polling timer needed).
    this._timeSensor.addEventListener(this._timeSensor.event.MINUTEEND, () => {
      this._refreshTime()
      this._refreshDate()
    })
    this._timeSensor.addEventListener(this._timeSensor.event.DAYCHANGE, () => this._refreshDate())
    this._batterySensor.addEventListener(hmSensor.event.CHANGE, () => this._refreshBattery())
    this._stepSensor.addEventListener(hmSensor.event.CHANGE, () => this._refreshSteps())
    this._heartSensor.addEventListener(this._heartSensor.event.LAST, () => this._refreshHeart())

    this._refreshTime()
    this._refreshDate()
    this._refreshBattery()
    this._refreshSteps()
    this._refreshHeart()
  },

  _setDigit(key, digit) {
    this._digitWidgets[key].setProperty(hmUI.prop.SRC, `digits/${digit}.png`)
  },

  _setArc(key, fraction) {
    const end = -90 + 360 * clamp(fraction, 0, 1)
    this._arcs[key].setProperty(hmUI.prop.MORE, { end_angle: end })
  },

  _refreshTime() {
    const hh = pad2(this._timeSensor.hour)
    const mm = pad2(this._timeSensor.minute)
    if (this._last.time === hh + mm) return
    this._last.time = hh + mm
    this._setDigit('h1', hh[0])
    this._setDigit('h2', hh[1])
    this._setDigit('m1', mm[0])
    this._setDigit('m2', mm[1])
  },

  _refreshDate() {
    const t = this._timeSensor
    const weekday = WEEK[t.week % 7] || ''
    const day = pad2(t.day)
    const month = MONTH[(t.month - 1) % 12] || ''
    const text = `${weekday} ${day} ${month}`
    if (this._last.date === text) return
    this._last.date = text
    this._dateWidget.setProperty(hmUI.prop.MORE, { text })
  },

  _refreshBattery() {
    const battery = clamp(Math.round(this._batterySensor.current || 0), 0, 100)
    if (this._last.battery === battery) return
    this._last.battery = battery
    this._batteryText.setProperty(hmUI.prop.MORE, { text: `${battery}%` })
    this._setArc('battery', battery / 100)
  },

  _refreshSteps() {
    const steps = Math.max(0, Math.round(this._stepSensor.current || 0))
    const target = Number(this._stepSensor.target) || 0
    const goal = target > 0 ? target : DEFAULT_STEP_GOAL
    const key = `${steps}/${goal}`
    if (this._last.steps === key) return
    this._last.steps = key
    this._stepsMain.setProperty(hmUI.prop.MORE, { text: formatSteps(steps) })
    this._stepsGoal.setProperty(hmUI.prop.MORE, { text: `/ ${formatSteps(goal)}` })
    this._setArc('steps', steps / goal)
  },

  _refreshHeart() {
    const heart = Math.round(this._heartSensor.last || 0)
    if (this._last.heart === heart) return
    this._last.heart = heart
    this._heartText.setProperty(hmUI.prop.MORE, { text: heart > 0 ? String(heart) : '--' })
    this._setArc('heart', heart > 0 ? heart / 150 : 0)
  },
})
