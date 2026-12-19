#include "controls.h"

static ESP32Encoder  encoder;
static long          lastEncoderVal = 0;
static bool          lastSW         = HIGH;
static unsigned long lastClickTime  = 0;
static bool          lastBtn        = HIGH;
static unsigned long lastBtnTime    = 0;
static bool          lightsOff      = false;
static Preferences   prefs;
#define DEBOUNCE_MS 50

void controls_setup(int initialBrightness) {
  // On/off button: plain momentary, wired GPIO -> button -> GND (no external resistor)
  pinMode(BUTTON_PIN, INPUT_PULLUP);

  // Encoder click
  pinMode(SW_PIN, INPUT_PULLUP);

  // Encoder rotation
  ESP32Encoder::useInternalWeakPullResistors = puType::up;
  encoder.attachHalfQuad(DT_PIN, CLK_PIN);
  encoder.setCount(initialBrightness / 5);  // scale brightness into encoder steps
  lastEncoderVal = initialBrightness / 5;
}

// Each press (HIGH -> LOW edge, debounced) toggles lights on/off
bool controls_is_off() {
  bool currentBtn = digitalRead(BUTTON_PIN);
  if (currentBtn != lastBtn && millis() - lastBtnTime > DEBOUNCE_MS) {
    lastBtnTime = millis();
    lastBtn = currentBtn;
    if (currentBtn == LOW) lightsOff = !lightsOff;
  }
  return lightsOff;
}

long controls_encoder_raw() {
  return encoder.getCount();
}

int controls_get_brightness() {
  long val = encoder.getCount();
  if (val != lastEncoderVal) {
    lastEncoderVal = val;
    return constrain(val * 5, 10, 255);
  }
  return -1;  // no change
}

bool controls_encoder_clicked() {
  bool currentSW = digitalRead(SW_PIN);
  if (currentSW == LOW && lastSW == HIGH) {
    if (millis() - lastClickTime > DEBOUNCE_MS) {
      lastClickTime = millis();
      lastSW = currentSW;
      return true;
    }
  }
  lastSW = currentSW;
  return false;
}

uint8_t controls_get_hue() {
  static uint8_t lastHue = 255;  // 255 = uninitialized; forces a real read on first call
  long sum = 0;
  for (int i = 0; i < 10; i++) sum += analogRead(POT_PIN);
  uint8_t h = map(sum / 10, 0, 4095, 0, 255);
  if (abs((int)h - (int)lastHue) < 3) return lastHue;
  lastHue = h;
  return h;
}

void controls_save_effect(int effect) {
  prefs.begin("tower", false);
  prefs.putInt("effect", effect);
  prefs.end();
}

int controls_load_effect() {
  prefs.begin("tower", true);
  int effect = prefs.getInt("effect", 0);  // default to 0 if nothing saved
  prefs.end();
  return effect;
}