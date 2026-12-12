# fm_radio

MCU-controlled FM stereo receiver: Si4732-A10 + STM32G030C8T6 + plug-in 2.42" SSD1309 OLED, 3xAA, class-AB speaker amp and stereo headphone output. Designed for full assembly by JLCPCB.

![The built radio tuned to 101.7 MHz](docs/fm_radio_built.jpg)

**Status: built and working (REV A, December 2026).** Tuning, seek, volume, mute, stereo indication, RDS name and text, the signal meter, headphone switching and settings memory have all been checked on the first board.

| Front | Back |
|---|---|
| ![3D render, front](render_front_3d.png) | ![3D render, back](render_back_3d.png) |

## Block diagram

```mermaid
flowchart LR
    ANT(["SMA antenna"]) --> RFIN["Input network<br/>ESD diode, 56 nH, 1 nF"] --> SI["Si4732-A10<br/>FM + RDS receiver<br/>32.768 kHz crystal"]

    subgraph CTRL ["Control"]
        MCU["STM32G030C8T6"]
        ENC1["TUNING encoder<br/>push: seek"]
        ENC2["VOLUME encoder<br/>push: mute"]
        OLED["2.42 in SSD1309 OLED<br/>plug-in module"]
        SWD["SWD header"]
    end

    subgraph AUDIO ["Audio"]
        SPKAMP["TPA6211A1<br/>class-AB speaker amp"]
        HPAMP["LM4808<br/>stereo headphone amp"]
        SPK(["Speaker<br/>66 mm, 4 ohm"])
        JACK(["3.5 mm jack"])
    end

    subgraph POWER ["Power"]
        BAT(["3 x AA"]) --> PSW["Power switch<br/>reverse-battery FET"]
        PSW --> LDO["TPS7A2033<br/>3.3 V LDO"]
        PSW --> FILT["10 uH + 220 uF<br/>audio rail filter"]
    end

    SI -->|"L + R"| SPKAMP --> SPK
    SI -->|"L / R"| HPAMP --> JACK
    MCU <-->|"I2C, reset"| SI
    MCU -->|"I2C"| OLED
    ENC1 --> MCU
    ENC2 --> MCU
    SWD <--> MCU
    MCU -->|"shutdown"| SPKAMP
    JACK -->|"plug detect"| MCU

    LDO -.->|"3.3 V"| SI
    LDO -.->|"3.3 V"| MCU
    LDO -.->|"3.3 V"| OLED
    FILT -.->|"battery rail"| SPKAMP
    FILT -.->|"battery rail"| HPAMP
    PSW -.->|"battery sense"| MCU
```

Solid arrows are signals; dotted arrows are power.

See DESIGN_NOTES.md for part choices, the OLED pinout warning, the speaker and back cover, bring-up results and build notes.

- `fm_radio.kicad_sch`, `fm_radio.kicad_pcb` - KiCad 10 project (`fm_radio_schematic.pdf` is the printable schematic)
- `fm_radio.pretty`, `fm_radio.kicad_sym`, `3d/` - project footprints, symbols and placeholder 3D models
- `firmware/` - PlatformIO project; see `firmware/README.md` for build and flashing steps
- `drc_report.txt`, `erc_report.txt`, `trace_width_check.txt` - check outputs
- `fm_radio_BOM_checkpoint1.md` - part selection with JLC stock as of 2026-11-25 (written before the schematic; the schematic is authoritative)
- `tools/` - the scripts that generated the schematic drawing, placement, vias, pours and silkscreen. They contain absolute paths from the machine they were written on.
