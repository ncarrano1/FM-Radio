# FM Radio

MCU-controlled FM stereo receiver: Si4732-A10 + STM32G030C8T6 + plug-in 2.42" SSD1309 OLED, 3xAA, class-AB speaker amp and stereo headphone output. Designed for full assembly by JLCPCB.

![The built radio tuned to 101.7 MHz](docs/fm_radio_built.jpg)

**Status: built and working (REV A, December 2026).** Tuning, seek, volume, mute, stereo indication, RDS name and text, the signal meter, headphone switching and settings memory have all been checked on the first board.

| Front | Back |
|---|---|
| ![3D render, front](render_front_3d.png) | ![3D render, back](render_back_3d.png) |

## Hardware

![Hardware block diagram](docs/hardware_block_diagram.svg)

## Firmware

![Firmware block diagram](docs/firmware_block_diagram.svg)

## Enclosure

A 3D-printable case in three parts: back cover, battery door and front cover, designed against a model of the board and caliper measurements of the built radio. Files and print notes are in [`enclosure/`](enclosure/README.md).

![The radio in its printed enclosure, tuned to 101.7 MHz](docs/fm_radio_enclosure.jpg)

| Front | Back |
|---|---|
| ![Enclosure, front](enclosure/renders/enclosure_front.png) | ![Enclosure, back](enclosure/renders/enclosure_back.png) |

![Enclosure, exploded view](enclosure/renders/enclosure_exploded.png)

See DESIGN_NOTES.md for part choices, the OLED pinout warning, the speaker and back cover, bring-up results and build notes.

- `fm_radio.kicad_sch`, `fm_radio.kicad_pcb` - KiCad 10 project (`fm_radio_schematic.pdf` is the printable schematic)
- `fm_radio.pretty`, `fm_radio.kicad_sym`, `3d/` - project footprints, symbols and placeholder 3D models
- `enclosure/` - 3D-printable back cover, battery door and front cover (STEP, STL, CadQuery source); see `enclosure/README.md`
- `firmware/` - PlatformIO project; see `firmware/README.md` for build and flashing steps
- `drc_report.txt`, `erc_report.txt`, `trace_width_check.txt` - check outputs
- `fm_radio_BOM_checkpoint1.md` - part selection with JLC stock as of 2026-11-25 (written before the schematic; the schematic is authoritative)
- `tools/` - the scripts that generated the schematic drawing, placement, vias, pours and silkscreen. They contain absolute paths from the machine they were written on.
