#include "display.h"
#include <TFT_eSPI.h>

// ── Config ─────────────────────────────────────────────────────────────────
#define SCREEN_W         320   // landscape (rotation 1)
#define SCREEN_H         240
#define ACTIVE_TIMEOUT   2000  // ms to show the "big value" screen after a change
#define REDRAW_INTERVAL  80    // max redraw rate ~12 fps; prevents flicker on fast pot moves

// ── Effect name table (must match order in main .ino) ──────────────────────
static const char* EFFECT_NAMES[] = {
  "Solid", "Rainbow", "Comet", "Breath", "Strobe", "Sparkle", "White"
};
#define NUM_EFFECTS (sizeof(EFFECT_NAMES) / sizeof(EFFECT_NAMES[0]))

// ── Module state ───────────────────────────────────────────────────────────
enum ActiveField { FIELD_NONE, FIELD_BRIGHTNESS, FIELD_HUE, FIELD_EFFECT };

static TFT_eSPI      tft;
static uint8_t       _brightness  = 128;
static uint8_t       _hue         = 0;
static int           _effect      = 0;
static ActiveField   _active      = FIELD_NONE;
static unsigned long _activeStart = 0;
static unsigned long _lastDraw    = 0;
static bool          _dirty       = true;

// ── Color helpers ──────────────────────────────────────────────────────────

// Convert hue 0–255 (full sat/val) to RGB565.
static uint16_t hue_to_color565(uint8_t h) {
  uint8_t r, g, b;
  uint8_t region = h / 43;
  uint8_t rem    = (h - region * 43) * 6;
  switch (region) {
    case 0: r = 255; g = rem;       b = 0;         break;
    case 1: r = 255 - rem; g = 255; b = 0;         break;
    case 2: r = 0;   g = 255;       b = rem;       break;
    case 3: r = 0;   g = 255 - rem; b = 255;       break;
    case 4: r = rem; g = 0;         b = 255;       break;
    default: r = 255; g = 0;        b = 255 - rem; break;
  }
  return tft.color565(r, g, b);
}

// Center a string horizontally; charW = pixels per character.
static int centerX(const char* s, int charW) {
  return (SCREEN_W - strlen(s) * charW) / 2;
}

// ── Screens ────────────────────────────────────────────────────────────────

// Home screen: compact three-row summary.
static void draw_home() {
  tft.fillScreen(TFT_BLACK);

  // ── Row 0 — Brightness (y 0–79) ───────────────────────────────────────
  tft.setTextSize(2);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.setCursor(10, 22);
  tft.print("BRIGHTNESS");

  char buf[8];
  sprintf(buf, "%d", _brightness);
  tft.setTextSize(3);
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  // Right-align: textSize 3 = 18 px per char
  tft.setCursor(SCREEN_W - 10 - (int)strlen(buf) * 18, 16);
  tft.print(buf);

  tft.drawFastHLine(0, 80, SCREEN_W, TFT_DARKGREY);

  // ── Row 1 — Hue (y 80–159) ────────────────────────────────────────────
  tft.setTextSize(2);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.setCursor(10, 102);
  tft.print("HUE");

  tft.fillRoundRect(SCREEN_W - 90, 92, 80, 28, 5, hue_to_color565(_hue));

  tft.drawFastHLine(0, 160, SCREEN_W, TFT_DARKGREY);

  // ── Row 2 — Effect (y 160–239) ────────────────────────────────────────
  tft.setTextSize(2);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.setCursor(10, 182);
  tft.print("EFFECT");

  const char* name = EFFECT_NAMES[_effect % NUM_EFFECTS];
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  // Right-align: textSize 2 = 12 px per char
  tft.setCursor(SCREEN_W - 10 - (int)strlen(name) * 12, 182);
  tft.print(name);
}

// Active screen: one value shown large for ACTIVE_TIMEOUT ms.
static void draw_active() {
  tft.fillScreen(TFT_BLACK);

  const char* label = "";
  switch (_active) {
    case FIELD_BRIGHTNESS: label = "BRIGHTNESS"; break;
    case FIELD_HUE:        label = "HUE";        break;
    case FIELD_EFFECT:     label = "EFFECT";     break;
    default: return;
  }

  // Label — small, centered, near top
  tft.setTextSize(2);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.setCursor(centerX(label, 12), 24);
  tft.print(label);

  if (_active == FIELD_BRIGHTNESS) {
    char buf[8];
    sprintf(buf, "%d", _brightness);
    // Big number
    tft.setTextSize(6);  // 36 px per char, 48 px tall
    tft.setTextColor(TFT_WHITE, TFT_BLACK);
    tft.setCursor(centerX(buf, 36), 80);
    tft.print(buf);
    // Progress bar
    int barW = map(_brightness, 0, 255, 0, SCREEN_W - 40);
    tft.drawRoundRect(20, 180, SCREEN_W - 40, 18, 4, TFT_DARKGREY);
    if (barW > 0)
      tft.fillRoundRect(20, 180, barW, 18, 4, TFT_WHITE);

  } else if (_active == FIELD_HUE) {
    char buf[8];
    sprintf(buf, "%d", _hue);
    tft.setTextSize(6);
    tft.setTextColor(TFT_WHITE, TFT_BLACK);
    tft.setCursor(centerX(buf, 36), 76);
    tft.print(buf);
    // Filled color swatch
    tft.fillRoundRect(20, 172, SCREEN_W - 40, 34, 6, hue_to_color565(_hue));

  } else if (_active == FIELD_EFFECT) {
    const char* name = EFFECT_NAMES[_effect % NUM_EFFECTS];
    tft.setTextSize(4);  // 24 px per char, 32 px tall
    tft.setTextColor(TFT_WHITE, TFT_BLACK);
    tft.setCursor(centerX(name, 24), 96);
    tft.print(name);
  }
}

// ── Public API ─────────────────────────────────────────────────────────────

void display_setup() {
  tft.init();
  tft.setRotation(1);  // landscape
  tft.fillScreen(TFT_BLACK);
  _dirty = true;
}

void display_set_brightness(uint8_t b) {
  if (b == _brightness) return;
  _brightness  = b;
  _active      = FIELD_BRIGHTNESS;
  _activeStart = millis();
  _dirty       = true;
}

void display_set_hue(uint8_t h) {
  if (h == _hue) return;
  _hue         = h;
  _active      = FIELD_HUE;
  _activeStart = millis();
  _dirty       = true;
}

void display_set_effect(int e) {
  if (e == _effect) return;
  _effect      = e;
  _active      = FIELD_EFFECT;
  _activeStart = millis();
  _dirty       = true;
}

void display_update() {
  unsigned long now = millis();

  // Expire the active (big-value) view
  if (_active != FIELD_NONE && now - _activeStart >= ACTIVE_TIMEOUT) {
    _active = FIELD_NONE;
    _dirty  = true;
  }

  if (!_dirty) return;
  if (now - _lastDraw < REDRAW_INTERVAL) return;

  _lastDraw = now;
  _dirty    = false;

  if (_active == FIELD_NONE) draw_home();
  else                       draw_active();
}
