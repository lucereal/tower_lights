#include "led_controller.h"

// Two towers stored end-to-end: [0..12] = tower 1, [13..25] = tower 2
static CRGB leds[LED_COUNT * 2];

// Shared effect state
static uint8_t  _rainbowHue  = 0;
static uint8_t  _breathVal   = 0;
static int8_t   _breathDir   = 1;
static bool     _strobeOn    = false;
static int      _cometPos    = 0;
static unsigned long _lastUpdate = 0;

#define EFFECT_SPEED_MS  50   // base tick rate for animated effects

// ── Internal helpers ───────────────────────────────────────────────────────

static void fillBoth(CRGB color) {
  fill_solid(leds,             LED_COUNT, color);
  fill_solid(leds + LED_COUNT, LED_COUNT, color);
}

static void syncWhite(uint8_t b) {
  ledcWrite(WHITE_PIN_1, b);
  ledcWrite(WHITE_PIN_2, b);
}

// ── Public API ─────────────────────────────────────────────────────────────

void led_setup() {
  FastLED.addLeds<SK6812, LED_DATA_PIN_1, LED_COLOR_ORDER>(leds,             LED_COUNT);
  FastLED.addLeds<SK6812, LED_DATA_PIN_2, LED_COLOR_ORDER>(leds + LED_COUNT, LED_COUNT);
  FastLED.setBrightness(LED_BRIGHTNESS);

  ledcAttach(WHITE_PIN_1, 5000, 8);
  ledcAttach(WHITE_PIN_2, 5000, 8);
  syncWhite(0);                     // white off until fx_white() is selected
}

void led_set_brightness(uint8_t b) {
  FastLED.setBrightness(b);
}

void led_clear() {
  fill_solid(leds, LED_COUNT * 2, CRGB::Black);
  FastLED.show();
  syncWhite(0);
}

// ── Effects ────────────────────────────────────────────────────────────────

void fx_solid(uint8_t hue) {
  fillBoth(CHSV(hue, 255, 255));
  FastLED.show();
}

void fx_rainbow() {
  if (millis() - _lastUpdate < EFFECT_SPEED_MS) return;
  fill_rainbow(leds,             LED_COUNT, _rainbowHue, 10);
  fill_rainbow(leds + LED_COUNT, LED_COUNT, _rainbowHue, 10);
  FastLED.show();
  _rainbowHue++;
  _lastUpdate = millis();
}

void fx_comet(uint8_t hue) {
  if (millis() - _lastUpdate < EFFECT_SPEED_MS) return;
  fill_solid(leds, LED_COUNT * 2, CRGB::Black);
  for (int i = 0; i < 10; i++) {
    int pos = _cometPos - i;
    if (pos < 0) pos += LED_COUNT;
    uint8_t brightness = 255 / (i + 1);
    leds[pos]             = CHSV(hue, 255, brightness);  // tower 1
    leds[pos + LED_COUNT] = CHSV(hue, 255, brightness);  // tower 2
  }
  FastLED.show();
  _cometPos = (_cometPos + 1) % LED_COUNT;
  _lastUpdate = millis();
}

void fx_breath(uint8_t hue) {
  if (millis() - _lastUpdate < EFFECT_SPEED_MS) return;
  fillBoth(CHSV(hue, 255, _breathVal));
  FastLED.show();
  _breathVal += _breathDir * 3;
  if (_breathVal >= 252 || _breathVal <= 3) _breathDir = -_breathDir;
  _lastUpdate = millis();
}

void fx_strobe(uint8_t hue) {
  if (millis() - _lastUpdate < EFFECT_SPEED_MS) return;
  _strobeOn = !_strobeOn;
  if (_strobeOn) {
    fillBoth(CHSV(hue, 255, 255));
  } else {
    fill_solid(leds, LED_COUNT * 2, CRGB::Black);
  }
  FastLED.show();
  _lastUpdate = millis();
}

void fx_sparkle(uint8_t hue) {
  if (millis() - _lastUpdate < EFFECT_SPEED_MS) return;
  fill_solid(leds, LED_COUNT * 2, CRGB::Black);
  leds[random(LED_COUNT)]             = CHSV(hue, 255, 255);  // tower 1
  leds[random(LED_COUNT) + LED_COUNT] = CHSV(hue, 255, 255);  // tower 2
  FastLED.show();
  _lastUpdate = millis();
}

void fx_white(uint8_t b) {
  // RGB off, white MOSFETs at current brightness
  fill_solid(leds, LED_COUNT * 2, CRGB::Black);
  FastLED.show();
  syncWhite(b);
}