#pragma once
#include <FastLED.h>

// ── Hardware pins ──────────────────────────────────────────────────────────
#define LED_DATA_PIN_1  4
#define LED_DATA_PIN_2  5
#define WHITE_PIN_1     26
#define WHITE_PIN_2     27

// ── Strip config ───────────────────────────────────────────────────────────
#define LED_COUNT       13          // RGB LEDs per tower
#define LED_BRIGHTNESS  128         // FastLED brightness (0–255)

// ── Color order — swap to GRB if colors look wrong ────────────────────────
#define LED_COLOR_ORDER RGB

// ── Setup ──────────────────────────────────────────────────────────────────
void led_setup();

// ── Brightness (also mirrors to white MOSFETs) ─────────────────────────────
void led_set_brightness(uint8_t b);

// ── Clear ──────────────────────────────────────────────────────────────────
void led_clear();

// ── Effects (call repeatedly from loop) ───────────────────────────────────
void fx_solid(uint8_t hue);
void fx_rainbow();
void fx_comet(uint8_t hue);
void fx_breath(uint8_t hue);
void fx_strobe(uint8_t hue);
void fx_sparkle(uint8_t hue);
void fx_white(uint8_t b);               // white MOSFETs at brightness b, RGB off