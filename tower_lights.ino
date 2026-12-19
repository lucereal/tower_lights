#include "led_controller.h"
#include "controls.h"
#include "display.h"

// ── Effect list ────────────────────────────────────────────────────────────
#define NUM_EFFECTS     7

// ── State ──────────────────────────────────────────────────────────────────
int     currentEffect = 0;
int     brightness    = LED_BRIGHTNESS;
uint8_t hue           = 0;

void setup() {
  Serial.begin(115200);
  controls_setup(brightness);
  led_setup();
  led_set_brightness(brightness);
  display_setup();

  // Resume last effect from flash
  currentEffect = controls_load_effect();
  Serial.print("Loaded effect: "); Serial.println(currentEffect);
  display_set_effect(currentEffect);
}

static unsigned long lastDiagTime = 0;

void loop() {
  // --- Periodic diagnostics ---
  if (millis() - lastDiagTime >= 1000) {
    lastDiagTime = millis();
    Serial.print("[DIAG] btn_raw="); Serial.print(digitalRead(BUTTON_PIN));
    Serial.print(" enc_count=");     Serial.print(controls_encoder_raw());
    Serial.print(" sw_raw=");        Serial.print(digitalRead(SW_PIN));
    Serial.print(" pot_raw=");       Serial.println(analogRead(POT_PIN));
  }

  // --- Button: press toggles lights on/off ---
  if (controls_is_off()) {
    Serial.println("[WARN] controls_is_off() returned true — skipping loop body");
    led_clear();
    return;
  }

  // --- Encoder rotate: brightness ---
  int newBrightness = controls_get_brightness();
  if (newBrightness != -1) {
    brightness = newBrightness;
    led_set_brightness(brightness);
    display_set_brightness(brightness);
    Serial.print("Brightness: "); Serial.println(brightness);
  }

  // --- Encoder click: cycle effects ---
  if (controls_encoder_clicked()) {
    currentEffect = (currentEffect + 1) % NUM_EFFECTS;
    led_clear();
    controls_save_effect(currentEffect);
    display_set_effect(currentEffect);
    Serial.print("Effect: "); Serial.println(currentEffect);
  }

  // --- Pot: hue ---
  hue = controls_get_hue();
  display_set_hue(hue);

  display_update();

  // --- Run current effect ---
  switch (currentEffect) {
    case 0: fx_solid(hue);        break;
    case 1: fx_rainbow();         break;
    case 2: fx_comet(hue);        break;
    case 3: fx_breath(hue);       break;
    case 4: fx_strobe(hue);       break;
    case 5: fx_sparkle(hue);      break;
    case 6: fx_white(brightness); break;
  }
}
