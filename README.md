# fm_radio

MCU-controlled FM stereo receiver: Si4732-A10 + STM32G030C8T6 + plug-in 2.42" SSD1309 OLED, 3xAA, class-AB speaker amp and stereo headphone output. Designed for full assembly by JLCPCB.

Status: schematic, layout (150 x 100 mm, 2 layers) and firmware are done; the board has not been built or tested yet. See DESIGN_NOTES.md for part choices, the OLED pinout warning, speaker enclosure, bring-up steps and what to verify on the first board.

- `fm_radio.kicad_sch`, `fm_radio.kicad_pcb` - KiCad 10 project (`fm_radio_schematic.pdf` is the printable schematic)
- `fm_radio.pretty`, `fm_radio.kicad_sym`, `3d/` - project footprints, symbols and placeholder 3D models
- `firmware/` - PlatformIO project; see `firmware/README.md` for build and flashing steps
- `drc_report.txt`, `erc_report.txt`, `trace_width_check.txt` - check outputs
- `fm_radio_BOM_checkpoint1.md` - part selection with JLC stock as of 2026-11-25 (written before the schematic; the schematic is authoritative)
- `tools/` - the scripts that generated the schematic drawing, placement, vias, pours and silkscreen. They contain absolute paths from the machine they were written on.
