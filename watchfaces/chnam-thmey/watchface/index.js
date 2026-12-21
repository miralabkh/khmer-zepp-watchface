// Chnam Thmey watch face for Amazfit Bip 6 (390 x 450, API_LEVEL 4.2)
// Bright festive Khmer countryside: turquoise sky, rice fields, pagoda, ox cart,
// sugar palms, bunting, kites, conical hat, rice stalks.
// No Khmer script is rendered; identity comes from the illustration plate.

import * as UI from '@zos/ui';
import { Time, Battery, Step } from '@zos/sensor';
import { launchApp, SYSTEM_APP_SPORT } from '@zos/router';

// Legacy watchface globals may or may not exist; use the module API and resolve
// the watchface-only jump widget/constant defensively.
const LEGACY_UI = typeof hmUI !== 'undefined' ? hmUI : null;
const IMG_CLICK_WIDGET =
  UI.widget.IMG_CLICK !== undefined
    ? UI.widget.IMG_CLICK
    : LEGACY_UI && LEGACY_UI.widget
      ? LEGACY_UI.widget.IMG_CLICK
      : undefined;
const OUTDOOR_RUNNING =
  UI.data_type && UI.data_type.OUTDOOR_RUNNING !== undefined
    ? UI.data_type.OUTDOOR_RUNNING
    : LEGACY_UI && LEGACY_UI.data_type
      ? LEGACY_UI.data_type.OUTDOOR_RUNNING
      : undefined;

const FONT_TIME = 86; // design target; tune 80 to 86 against the device font
const DEFAULT_STEP_GOAL = 8000; // fallback when hmSensor STEP.target is missing or 0

const COLORS = {
  ink: 0x0b3f4a,       // time + date (deep teal on cream sun / gold ribbon)
  data: 0x0e4b4a,      // battery + steps values on cream panel
  percent: 0x1f6b4a,   // progress percent
  progress: 0x237a4b,  // bar fill
};

const WEEKDAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];

// Progress well in background.png: x 142, y 404, inner width 94, height 4
const BAR_X = 142;
const BAR_Y = 404;
const BAR_W = 94;
const BAR_H = 4;

function pad2(n) {
  return n < 10 ? '0' + n : '' + n;
}

function formatSteps(n) {
  return String(Math.max(0, Math.floor(n))).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

let clockTimer = null;
let clockTimerKind = null;
let timeSensor = null;
let batterySensor = null;
let stepSensor = null;
let onPerMinuteHandler = null;
let batteryChangeHandler = null;
let stepChangeHandler = null;

function stopClockTimer() {
  if (clockTimer === null) return;
  try {
    if (clockTimerKind === 'zos' && typeof timer !== 'undefined' && timer && typeof timer.stopTimer === 'function') {
      timer.stopTimer(clockTimer);
    } else if (clockTimerKind === 'js' && typeof clearInterval === 'function') {
      clearInterval(clockTimer);
    }
  } catch (e) {}
  clockTimer = null;
  clockTimerKind = null;
}

function startClockTimer(callback) {
  stopClockTimer();
  try {
    if (typeof timer !== 'undefined' && timer && typeof timer.createTimer === 'function') {
      clockTimer = timer.createTimer(1000, 1000, callback, {});
      clockTimerKind = 'zos';
      return;
    }
  } catch (e) {}
  try {
    if (typeof setInterval === 'function') {
      clockTimer = setInterval(callback, 1000);
      clockTimerKind = 'js';
    }
  } catch (e) {}
}

WatchFace({
  build() {
    const STYLE_TIME = {
      x: 55, y: 58, w: 280, h: 78,
      color: COLORS.ink,
      text_size: FONT_TIME,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
    };

    const STYLE_DATE = {
      x: 109, y: 161, w: 172, h: 27,
      color: COLORS.ink,
      text_size: 19,
      char_space: 0,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
    };

    const STYLE_BATTERY = {
      x: 63, y: 381, w: 56, h: 24,
      color: COLORS.data,
      text_size: 21,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
    };

    const STYLE_STEPS = {
      x: 152, y: 371, w: 132, h: 22,
      color: COLORS.data,
      text_size: 21,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
    };

    const STYLE_PERCENT = {
      x: 233, y: 394, w: 50, h: 24,
      color: COLORS.percent,
      text_size: 16,
      align_h: UI.align.CENTER_H,
      align_v: UI.align.CENTER_V,
      text_style: UI.text_style.NONE,
    };

    function updateText(widget, style, text, overrides) {
      if (overrides) {
        widget.setProperty(UI.prop.MORE, Object.assign({}, style, overrides));
      }
      widget.setProperty(UI.prop.TEXT, text);
    }

    // 1. Static illustrated plate (clean: no data, no icons, no RUN seal)
    UI.createWidget(UI.widget.IMG, {
      x: 0, y: 0, w: 390, h: 450, src: 'background.png',
    });

    timeSensor = new Time();
    batterySensor = new Battery();
    stepSensor = new Step();

    // 2. Time, primary: centred on the cream sun disc (ink centre in mockup: 195, 97)
    const timeText = UI.createWidget(UI.widget.TEXT, Object.assign({}, STYLE_TIME, { text: '10:09' }));

    // 3. Date on the gold ribbon (ribbon band x 116 to 274, y 161 to 188)
    const dateText = UI.createWidget(UI.widget.TEXT, Object.assign({}, STYLE_DATE, { text: 'SUN 20 DEC' }));

    // 4. Battery: teal glyph + live percentage
    UI.createWidget(UI.widget.IMG, {
      x: 34, y: 386, w: 28, h: 14, src: 'ic-battery.png',
    });
    const batteryText = UI.createWidget(UI.widget.TEXT, Object.assign({}, STYLE_BATTERY, { text: '82%' }));

    // 5. Steps progress: footprint + "6,240 / 8,000" + bar fill + "78%"
    UI.createWidget(UI.widget.IMG, {
      x: 138, y: 375, w: 14, h: 14, src: 'ic-steps.png',
    });
    const stepsText = UI.createWidget(UI.widget.TEXT, Object.assign({}, STYLE_STEPS, { text: '6,240 / 8,000' }));

    // Dynamic bar fill inside the well (starts at the 78% sample; updated by updateSteps)
    const progressFill = UI.createWidget(UI.widget.FILL_RECT, {
      x: BAR_X, y: BAR_Y, w: Math.round(BAR_W * 0.78), h: BAR_H,
      radius: 2, color: COLORS.progress,
    });
    const percentText = UI.createWidget(UI.widget.TEXT, Object.assign({}, STYLE_PERCENT, { text: '78%' }));

    // 6. RUN button: tappable red pill that jumps to Outdoor Running.
    // The widget rectangle (290, 362, 84, 64) is the hit area; the visible pill is
    // inset 8 px (298, 370, 68, 48) with transparent padding inside btn-run.png.
    // Click handling is declarative: UI.data_type.OUTDOOR_RUNNING is documented
    // as usable only with IMG_CLICK, so no separate callback is needed.
    const runVisual = UI.createWidget(UI.widget.IMG, {
      x: 290, y: 362, w: 84, h: 64, src: 'btn-run.png',
    });
    if (IMG_CLICK_WIDGET !== undefined && OUTDOOR_RUNNING !== undefined) {
      UI.createWidget(IMG_CLICK_WIDGET, {
        x: 290, y: 362, w: 84, h: 64,
        src: 'btn-run.png',
        type: OUTDOOR_RUNNING,
      });
    } else if (runVisual && typeof runVisual.addEventListener === 'function') {
      runVisual.addEventListener(UI.event.CLICK_UP, () => {
        try {
          launchApp({ appId: SYSTEM_APP_SPORT, native: true });
        } catch (e) {}
      });
    }

    // --- data updates ---
    function updateTime() {
      updateText(timeText, STYLE_TIME, pad2(timeSensor.getHours()) + ':' + pad2(timeSensor.getMinutes()));
      // getDay(): 1 = Monday .. 7 = Sunday; WEEKDAYS is Monday-first.
      const weekIndex = Math.max(0, Math.min(6, (timeSensor.getDay() || 1) - 1));
      const monthIndex = Math.max(0, Math.min(11, (timeSensor.getMonth() || 1) - 1));
      const dateStr = WEEKDAYS[weekIndex] + ' ' + pad2(timeSensor.getDate()) + ' ' + MONTHS[monthIndex];
      updateText(dateText, STYLE_DATE, dateStr);
    }

    function updateBattery() {
      const level = Math.max(0, Math.min(100, Math.round(batterySensor.getCurrent() || 0)));
      updateText(batteryText, STYLE_BATTERY, level + '%');
    }

    function updateSteps() {
      const current = Math.max(0, Math.floor(stepSensor.getCurrent() || 0));
      const rawGoal = stepSensor.getTarget();
      const goal = rawGoal && rawGoal > 0 ? Math.floor(rawGoal) : DEFAULT_STEP_GOAL;
      const ratio = Math.max(0, Math.min(1, current / goal));
      const stepsStr = formatSteps(current) + ' / ' + formatSteps(goal);

      // Shrink the count line for five-digit values so it stays inside the panel.
      const stepsSize = stepsStr.length <= 13 ? 21 : stepsStr.length === 14 ? 20 : 19;
      updateText(stepsText, STYLE_STEPS, stepsStr, { text_size: stepsSize });
      updateText(percentText, STYLE_PERCENT, Math.round(ratio * 100) + '%');

      const fillW = Math.round(BAR_W * ratio);
      if (fillW <= 0) {
        progressFill.setProperty(UI.prop.VISIBLE, false);
      } else {
        progressFill.setProperty(UI.prop.VISIBLE, true);
        // hmUI docs: setProperty(MORE) on FILL_RECT must include x, y, w, h
        progressFill.setProperty(UI.prop.MORE, {
          x: BAR_X, y: BAR_Y, w: fillW, h: BAR_H,
          radius: 2, color: COLORS.progress,
        });
      }
    }

    updateTime();
    updateBattery();
    updateSteps();

    function refreshAll() {
      updateTime();
      updateBattery();
      updateSteps();
    }

    onPerMinuteHandler = refreshAll;
    if (typeof timeSensor.onPerMinute === 'function') {
      try {
        timeSensor.onPerMinute(onPerMinuteHandler);
      } catch (e) {}
    }

    batteryChangeHandler = updateBattery;
    stepChangeHandler = updateSteps;
    batterySensor.onChange(batteryChangeHandler);
    stepSensor.onChange(stepChangeHandler);

    startClockTimer(refreshAll);

    try {
      UI.createWidget(UI.widget.WIDGET_DELEGATE, {
        resume_call: () => {
          refreshAll();
          startClockTimer(refreshAll);
        },
        pause_call: () => {
          stopClockTimer();
        },
      });
    } catch (e) {}
  },
  onDestroy() {
    stopClockTimer();
    if (timeSensor && onPerMinuteHandler && typeof timeSensor.offPerMinute === 'function') {
      try {
        timeSensor.offPerMinute(onPerMinuteHandler);
      } catch (e) {}
    }
    if (batterySensor && batteryChangeHandler) batterySensor.offChange(batteryChangeHandler);
    if (stepSensor && stepChangeHandler) stepSensor.offChange(stepChangeHandler);
  },
});
