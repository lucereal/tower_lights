#pragma once
#include <Arduino.h>
#include <ESP32Encoder.h>
#include <Preferences.h>

// ── Pin definitions ────────────────────────────────────────────────────────
#define BUTTON_PIN  19
#define CLK_PIN     32
#define DT_PIN      33
#define SW_PIN      25
#define POT_PIN     34

// ── Setup ──────────────────────────────────────────────────────────────────
void controls_setup(int initialBrightness);

// ── Button: returns true if lights should be off ───────────────────────────
bool controls_is_off();

// ── Encoder rotate: returns new brightness if changed, -1 if unchanged ─────
int controls_get_brightness();

// ── Encoder click: returns true once per press ────────────────────────────
bool controls_encoder_clicked();

// ── Potentiometer: returns current hue (0–255) ────────────────────────────
uint8_t controls_get_hue();

// ── Persist last effect to flash ──────────────────────────────────────────
void controls_save_effect(int effect);
int  controls_load_effect();
long controls_encoder_raw();          // returns 0 if nothing saved yet