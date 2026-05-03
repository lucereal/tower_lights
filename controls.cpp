#include "controls.h"

static ESP32Encoder  encoder;
static long          lastEncoderVal = 0;
static bool          lastSW         = HIGH;
static unsigned long lastClickTime  = 0;
static Preferences   prefs;
#define DEBOUNCE_MS 50

void controls_setup(int initialBrightness) {
  // Button
  pinMode(BUTTON_PIN, INPUT);

  // Encoder click
  pinMode(SW_PIN, INPUT_PULLUP);

  // Encoder rotation
  ESP32Encoder::useInternalWeakPullResistors = puType::up;
  encoder.attachHalfQuad(DT_PIN, CLK_PIN);
  encoder.setCount(initialBrightness / 5);  // scale brightness into encoder steps
  lastEncoderVal = initialBrightness / 5;
}

bool controls_is_off() {
  return digitalRead(BUTTON_PIN) == LOW;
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
  long sum = 0;
  for (int i = 0; i < 10; i++) sum += analogRead(POT_PIN);
  return map(sum / 10, 0, 4095, 0, 255);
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