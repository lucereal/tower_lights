# Pin Layout — LED Tower Controller

## LCD Screen (ST7789V via TFT_eSPI)

Pins defined in `build_opt.h` in this sketch folder. It overrides the shared TFT_eSPI `User_Setup.h`, so do not edit that file for this project. Do not add comments to `build_opt.h`: it holds compiler flags.

| LCD Pin | ESP32 GPIO | Notes |
|---------|-----------|-------|
| DIN (MOSI) | 23 | SPI data |
| CLK (SCLK) | 18 | SPI clock |
| CS | 15 | |
| DC | 2 | |
| RST | 16 | |
| BL | 3.3V | hardwired, always on |
| VCC | 3.3V | |
| GND | GND | |

## Controls

Pins defined in `controls.h`

| Component | ESP32 GPIO | Notes |
|-----------|-----------|-------|
| On/off button | **19** | Plain momentary (N.O.): GPIO 19 → button → GND. `INPUT_PULLUP`, no resistor, no 3.3V. Press toggles. ⚠️ moved from 18 — GPIO 18 is taken by LCD CLK |
| Encoder CLK | 32 | |
| Encoder DT | 33 | |
| Encoder SW (click) | 25 | |
| Potentiometer wiper | 34 | input-only pin, 3.3V max |

## LED Towers

Pins defined in `led_controller.h`

| Component | ESP32 GPIO | Notes |
|-----------|-----------|-------|
| Tower 1 RGB data | 4 | SK6812, 13 LEDs |
| Tower 2 RGB data | 5 | SK6812, 13 LEDs |
| Tower 1 white MOSFET | 26 | LEDC PWM |
| Tower 2 white MOSFET | 27 | LEDC PWM |
