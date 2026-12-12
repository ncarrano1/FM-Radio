# fm_radio firmware

STM32G030C8T6 + Si4732-A10 + 2.42" SSD1309 OLED. PlatformIO project using the STM32Cube HAL.

## Controls

| Control | Action |
|---|---|
| TUNING turn | 200 kHz steps, 87.9 to 107.9 MHz, wraps at the band edges |
| TUNING short push | seek up to the next station |
| TUNING long push (0.6 s) | seek down |
| VOLUME turn | volume 0 to 63 (set inside the Si4732) |
| VOLUME push | mute / unmute |
| Headphones plugged in | speaker amp shuts down |

The last frequency and volume are written to flash 3 seconds after the last change.

## Display

- top row: STEREO / MONO / SEEK, `HP` when headphones are in, `MUTE`, battery gauge (blinks when low)
- large frequency digits with MHz
- RDS station name (replaced by a volume bar for 1.5 s while the volume knob turns)
- RDS RadioText, first 21 characters; `LOW BAT` on the right when the battery is under 3.3 V
- bottom row: `RSSI` with a bar (full at 60 dBµV) and `SNR` in dB

The OLED driver keeps a copy of what is on the glass and sends only the bytes that changed.

## Build

```bash
pio run
```

Output: `.pio/build/fm_radio/firmware.bin` (and `firmware.elf`). The first build downloads the STM32G0 HAL package.

## Flash with STM32CubeProgrammer

Hardware chain: NUCLEO-L476RG CN4 (both CN2 jumpers removed) -> Adafruit 2743 SWD breakout -> Adafruit 1675 ribbon -> J3 on the board, red stripe on the pin-1 side (pin 1 is marked with a dot and "1").

1. Fit three AA cells and switch POWER to ON. The board is not powered from the ST-LINK; J3 pins 7/8 only let it sense 3.3 V.
2. Plug the Nucleo into USB.
3. Open STM32CubeProgrammer. On the right choose **ST-LINK**, Port **SWD**, Mode **Normal**, Reset mode **Software reset**. Click **Connect**. The device should read as STM32G03x.
4. Open the **Erasing & Programming** tab (download-arrow icon on the left).
5. **Browse** to `.pio/build/fm_radio/firmware.bin`. Set **Start address** to `0x08000000`.
6. Tick **Verify programming** and **Run after programming**. Click **Start Programming**.
7. Click **Disconnect**. If the display stays blank after the very first flash of a new chip, switch POWER off and on once: an STM32G0 that was empty at power-up stays in its bootloader until the next power cycle.

Command-line equivalent:

```bash
/Applications/STMicroelectronics/STM32Cube/STM32CubeProgrammer/STM32CubeProgrammer.app/Contents/Resources/bin/STM32_Programmer_CLI -c port=SWD -w .pio/build/fm_radio/firmware.bin 0x08000000 -v -rst
```

If Connect fails, try Mode **Under reset** (J3 pin 1 is NRST), and check that the POWER switch is on.

## Source layout

| File | Purpose |
|---|---|
| `src/board.c` | clocks (HSI 16 MHz), GPIO, I2C1 (Si4732, 100 kHz), I2C2 (OLED, 400 kHz), ADC battery reading |
| `src/si4732.c` | Si4732 commands per Skyworks AN332: power-up, tune, seek, signal quality, RDS station name and RadioText. Group decoding follows the PU2CLR SI4735 library logic |
| `src/ssd1309.c` | SSD1309 driver, 5x7 font, changed-bytes-only refresh |
| `src/input.c` | encoder and push-switch sampling at 1 kHz |
| `src/settings.c` | frequency and volume in the last flash page (0x0800F800), append-log to limit wear |
| `src/main.c` | user interface and control loop |
| `boards/fm_radio_g030c8.json` | board definition; flash size is capped at 62 KB so the firmware cannot overlap the settings page |

## Not yet tested on hardware

This firmware builds without warnings but has not run on a board. First things to check at bring-up:

- the OLED answers at 0x3C or 0x3D (both are probed) and the picture is the right way up
- the Si4732 answers at 0x11 (0x63 is also probed); the screen shows "Si4732 not found" if neither does
- encoder direction (swap the sign in `input.c` if a knob runs backwards)
- battery thresholds in `main.c` (3.0 V empty, 4.5 V full, 3.3 V low warning)
