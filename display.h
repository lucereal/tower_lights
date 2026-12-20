#pragma once
#include <Arduino.h>

// ── LCD display module (ST7789V via TFT_eSPI) ─────────────────────────────
// Shows brightness, hue, and effect on a 240×320 IPS screen.
// When a value changes, it is highlighted full-screen for 2 s, then the
// summary home screen resumes.
// Call display_update() every loop — all timing is non-blocking.

void display_setup();

// Push new values — each call is a no-op if the value did not change.
void display_set_brightness(uint8_t b);
void display_set_hue(uint8_t hue);
void display_set_effect(int effect);

// Call once per loop to drive redraws.
void display_update();
