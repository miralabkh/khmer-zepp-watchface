// 02-chnam-thmey watch face: hmUI skeleton for Amazfit Bip 6 (390 x 450, API_LEVEL 4.2)
// Bright festive Khmer countryside theme: turquoise sky, rice fields, pagoda, ox cart,
// sugar palms, bunting, kites, conical hat, rice stalks.
// Target: appType "watchface", target key bip6, designWidth 390, platform { st: "s", dw: 390 }
// Asset files referenced below live in assets/bip6.s/ (copy from this design folder).
// No Khmer script is rendered; all identity comes from the illustration plate.

const FONT_TIME = 86; // mockup uses URW Bookman Demi 86; tune 80-86 against the device font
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

Page({
  build() {
    const STYLE_TIME = {
      x: 55, y: 58, w: 280, h: 78,
      color: COLORS.ink,
      text_size: FONT_TIME,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
    };

    const STYLE_DATE = {
      x: 109, y: 161, w: 172, h: 27,
      color: COLORS.ink,
      text_size: 19,
      char_space: 0,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
    };

    const STYLE_BATTERY = {
      x: 63, y: 381, w: 56, h: 24,
      color: COLORS.data,
      text_size: 21,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
    };

    const STYLE_STEPS = {
      x: 152, y: 371, w: 132, h: 22,
      color: COLORS.data,
      text_size: 21,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
    };

    const STYLE_PERCENT = {
      x: 233, y: 394, w: 50, h: 24,
      color: COLORS.percent,
      text_size: 16,
      align_h: hmUI.align.CENTER_H,
      align_v: hmUI.align.CENTER_V,
      text_style: hmUI.text_style.NONE,
    };

    function updateText(widget, style, text, overrides) {
      widget.setProperty(hmUI.prop.MORE, Object.assign({}, style, overrides || {}, { text: text }));
    }

    // 1. Static illustrated plate (clean: no data, no icons, no RUN seal)
    hmUI.createWidget(hmUI.widget.IMG, {
      x: 0, y: 0, w: 390, h: 450, src: 'background.png',
    });

    const timeSensor = hmSensor.createSensor(hmSensor.id.TIME);
    const batterySensor = hmSensor.createSensor(hmSensor.id.BATTERY);
    const stepSensor = hmSensor.createSensor(hmSensor.id.STEP);

    // 2. Time, primary: centred on the cream sun disc (ink centre in mockup: 195, 97)
    const timeText = hmUI.createWidget(hmUI.widget.TEXT, Object.assign({}, STYLE_TIME, { text: '10:09' }));

    // 3. Date on the gold ribbon (ribbon band x 116 to 274, y 161 to 188)
    const dateText = hmUI.createWidget(hmUI.widget.TEXT, Object.assign({}, STYLE_DATE, { text: 'SUN 20 DEC' }));

    // 4. Battery: teal glyph + live percentage
    hmUI.createWidget(hmUI.widget.IMG, {
      x: 34, y: 386, w: 28, h: 14, src: 'ic-battery.png',
    });
    const batteryText = hmUI.createWidget(hmUI.widget.TEXT, Object.assign({}, STYLE_BATTERY, { text: '82%' }));

    // 5. Steps progress: footprint + "6,240 / 8,000" + bar fill + "78%"
    hmUI.createWidget(hmUI.widget.IMG, {
      x: 138, y: 375, w: 14, h: 14, src: 'ic-steps.png',
    });
    const stepsText = hmUI.createWidget(hmUI.widget.TEXT, Object.assign({}, STYLE_STEPS, { text: '6,240 / 8,000' }));

    // Dynamic bar fill inside the well (starts at the 78% sample; updated by updateSteps)
    const progressFill = hmUI.createWidget(hmUI.widget.FILL_RECT, {
      x: BAR_X, y: BAR_Y, w: Math.round(BAR_W * 0.78), h: BAR_H,
      radius: 2, color: COLORS.progress,
    });
    const percentText = hmUI.createWidget(hmUI.widget.TEXT, Object.assign({}, STYLE_PERCENT, { text: '78%' }));

    // 6. RUN button: tappable red seal that jumps to Outdoor Running.
    // The widget rectangle (290, 362, 84, 64) is the hit area; the visible pill is
    // inset 8 px (298, 370, 68, 48) with transparent padding inside btn-run.png.
    // Click handling is declarative: hmUI.data_type.OUTDOOR_RUNNING is documented
    // as usable only with IMG_CLICK, so no separate callback is needed.
    // FLAG: verify the jump on Bip 6 hardware and in the simulator (API_LEVEL 4.2).
    hmUI.createWidget(hmUI.widget.IMG_CLICK, {
      x: 290, y: 362, w: 84, h: 64,
      src: 'btn-run.png',
      type: hmUI.data_type.OUTDOOR_RUNNING,
    });

    // --- data updates ---
    function updateTime() {
      updateText(timeText, STYLE_TIME, pad2(timeSensor.hour) + ':' + pad2(timeSensor.minute));
      // hmSensor TIME.week is 1-7; assumed Monday = 1. Verify on device.
      const weekIndex = Math.max(0, Math.min(6, (timeSensor.week || 1) - 1));
      const monthIndex = Math.max(0, Math.min(11, (timeSensor.month || 1) - 1));
      const dateStr = WEEKDAYS[weekIndex] + ' ' + pad2(timeSensor.day) + ' ' + MONTHS[monthIndex];
      updateText(dateText, STYLE_DATE, dateStr);
    }

    function updateBattery() {
      const level = Math.max(0, Math.min(100, Math.round(batterySensor.current || 0)));
      updateText(batteryText, STYLE_BATTERY, level + '%');
    }

    function updateSteps() {
      const current = Math.max(0, Math.floor(stepSensor.current || 0));
      const rawGoal = stepSensor.target;
      const goal = rawGoal && rawGoal > 0 ? Math.floor(rawGoal) : DEFAULT_STEP_GOAL;
      const ratio = Math.max(0, Math.min(1, current / goal));
      const stepsStr = formatSteps(current) + ' / ' + formatSteps(goal);

      // Shrink the count line for five-digit values so it stays inside the panel.
      const stepsSize = stepsStr.length <= 13 ? 21 : stepsStr.length === 14 ? 20 : 19;
      updateText(stepsText, STYLE_STEPS, stepsStr, { text_size: stepsSize });
      updateText(percentText, STYLE_PERCENT, Math.round(ratio * 100) + '%');

      const fillW = Math.round(BAR_W * ratio);
      if (fillW <= 0) {
        progressFill.setProperty(hmUI.prop.VISIBLE, false);
      } else {
        progressFill.setProperty(hmUI.prop.VISIBLE, true);
        // hmUI docs: setProperty(MORE) on FILL_RECT must include x, y, w, h
        progressFill.setProperty(hmUI.prop.MORE, {
          x: BAR_X, y: BAR_Y, w: fillW, h: BAR_H,
          radius: 2, color: COLORS.progress,
        });
      }
    }

    updateTime();
    updateBattery();
    updateSteps();

    // Refresh time/date every second (minute precision shown), sensors on change
    timer.createTimer(1000, 1000, updateTime);
    batterySensor.addEventListener(hmSensor.event.CHANGE, updateBattery);
    stepSensor.addEventListener(hmSensor.event.CHANGE, updateSteps);
  },
});
