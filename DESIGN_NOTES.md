# fm_radio REV A: design notes

Status on 2026-12-11: **REV A is built and working.** The first board was assembled by JLCPCB, finished by hand as described under "Build notes", and flashed with the firmware in this repo without changes.

![The built radio](docs/fm_radio_built.jpg)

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

## Part choices

| Part | Why |
|---|---|
| Si4732-A10 (C2155558) | Specified. Supply 2.7-3.6 V per its datasheet, so it runs from the 3.3 V LDO. I2C mode, crystal clock, analog audio out. |
| STM32G030C8T6 (C529329) | Lowest-cost in-stock STM32G0 with two I2C buses. Firmware uses 14 KB of 64 KB. |
| TPS7A2033 (C2862740) | Low-noise, high-PSRR, 140 mV dropout. No JLC Basic LDO is both low-noise and low-dropout. |
| TPA6211A1 (C7718) | Class-AB as required, fully differential, runs from 2.5-5.5 V straight off the battery. |
| LM4808 (C141374) | The Si4732 outputs cannot drive headphones. Dual driver gives true stereo. |
| Second EC11 instead of a pot | Volume is digital in the Si4732, so it can be stored in flash and tracks all outputs exactly. |
| Visaton FRS 7 - 4 Ohm speaker (Art. No. 2011) | Replaces the FUET FS66W04100-H31 (LCSC C19191053) the board was laid out for, which was hard to source. Same 66 mm square frame and 53 mm hole pattern, so it bolts on unchanged. 4 ohm, Fs 220 Hz, 88 dB at 1 W / 1 m, 8 W, measured response published. JLC has no PCB-pin speaker of 40 mm or more, so it is bolted on and wired to J5. |
| BH-AA-A1AJ029 (C7525429) | The only 3xAA PCB-pin holder in stock. |
| AO3401A P-FET | Reverse-battery protection at about 0.03 V drop. |

Design-decision notes for each circuit block are printed on the schematic itself.

## Audio numbers

- Speaker amp gain 4 (L and R summed). Full volume gives 1.5 V peak, 0.29 W into 4 ohm.
- Amp clips at 2.4 V peak on a 3.0 V battery: 4 dB margin typical, 3 dB worst case.
- With the 88 dB Visaton speaker, 0.29 W is about 83 dB at 1 m.
- High-pass 241 Hz (33 nF, 20 k). The Visaton speaker resonates at 220 Hz, so the corner now sits just above Fs rather than just below; no part change is needed.
- The Si4732 output level these figures rest on (80 mVrms at 22.5 kHz deviation) is from memory of the Si473x datasheet. Confirm it at bring-up.

## Board

- 150 x 100 mm, 2 layers, 1.6 mm. Bottom layer is the ground pour; it is solid under the RF section and cut by signal tracks near the MCU and encoders.
- Net class widths: RF 1.1 mm (0.2 mm gap), FMI 0.5 mm, power 0.4 mm, +3V3 and GND 0.3 mm, signals 0.25 mm.
- **Trace-width exceptions: none.** Every net has one width (`trace_width_check.txt`).
- +3V3 and GND are 0.3 mm rather than 0.4 mm because they reach 0.5 mm-pitch MCU pins.
- The 50 ohm coplanar geometry is an estimate, not a field-solver result. The trace is 12.7 mm long.
- All 52 top-side SMD ground pads have their own via; pours connect without thermal reliefs.
- Small-part reference designators are on the fab layer, not the silkscreen. Use `fab/fm_radio_assembly_top.pdf` to find parts.
- Routing was done by Freerouting except the antenna trace. The two audio lines from the Si4732 to the amps are long (about 155 mm).

## OLED module: pinout warning

- The board is designed for the QDtech / LCDwiki **MC242GX** 2.42" SSD1309 IIC module: 72 x 43 mm, holes on 68 x 39 mm, header on the short edge.
- Socket order is **GND, VCC, SCL, SDA**, printed beside J4.
- **Many sellers' modules swap VCC and GND, and some put the header in a different place.** Check the silkscreen on your module against the board before plugging it in. A swapped module will be reverse-powered.
- The suggested listing (Hosyond, Amazon B0G2RFLG1L) was matched to the MC242GX drawing by its spec text only, not by its photos. Compare the photo with the drawing before buying.
- Hardware: 4 x M2.5 x 11 mm female-female standoffs and 8 x M2.5 x 5 mm screws. If your module's holes are 2.5 mm, use M2 x 10 mm standoffs with 1 mm washers instead.
- Parts under the module must stay under 8 mm tall. The tallest there now is 3 mm.
- The module's I2C address jumper may be 0x3C or 0x3D; the firmware probes both.

## Speaker and back cover

- The speaker mounts on the back with 4 x M4 x 10 mm screws and nuts through the 53 mm hole pattern (the Visaton pattern is 53.4 mm; its 4.5 x 5.8 mm slots absorb the difference), cone facing the grille. Put a 1 to 2 mm foam ring between the frame and the board: the cone can move 1.5 mm toward the board, and the ring also stops buzzing. Turn the terminal tabs toward J5.
- The speaker has 2.8 x 0.5 mm flat tabs. Fit 2.8 mm (0.110 in) female push-on terminals to a JST PH 2-pin lead and plug it into J5 (marked SPKR on the back); no soldering is needed. Polarity does not matter for a single speaker.
- Grille: 121 holes of 3.0 mm, 34.7 % of a 56 mm cone area.
- **Recommended back volume: as large as practical, and at least 0.5 litre; a vented or open back is also fine.** A cover over the whole back of the board needs 35 mm inside depth to clear the 32 mm speaker, which gives roughly 0.4 litre after the speaker, holder and parts are subtracted, so go deeper if you can.
- Reason: Visaton gives Vas 0.3 litre and Qts 1.22. In a sealed 0.4 litre box that works out to a resonance near 290 Hz with a peak of several dB, which sounds boomy and thin. This driver is intended for large or leaky enclosures. Loosely fill a sealed cover with polyester wadding.
- The back silkscreen still reads "SPEAKER FS66W04100-H31"; the boards were made before the change. The footprint is the same.
- The cover fixes to the four M3 corner holes. A 2.5 mm band along the board edge is kept free for the cover wall (drawn on the Cmts.User layer). The cover needs openings for the SMA, the jack and the battery holder, or a removable lid over the holder.

## First-board results (2026-12-11)

Confirmed working on the first board:

- Battery holder footprint and polarity, reverse-battery FET, 3.3 V rail (3.24 V measured by the ST-LINK).
- SWD header pinout with the Nucleo / Adafruit 2743 / 1675 chain; the chip identified as STM32G03x and flashed first time.
- Si4732 on I2C with the crystal clock: tuning in 200 kHz steps, seek, stereo indication, RDS station name and RadioText, signal bar and SNR.
- OLED module (Hosyond, MC242GX layout) on M2.5 x 11 mm standoffs: pin order, hole pattern and height all fit.
- Both encoders and their push switches, in the right direction.
- Headphone jack pinout, both channels, and speaker shut-off when headphones are plugged in.
- Speaker amp with the Visaton FRS 7 - 4 Ohm; frequency and volume restored after a power cycle.
- CPL rotations: inferred correct for the ICs, since every function works. The electrolytic capacitors were not individually inspected.

Not yet tested: the low-battery warning (needs run-down cells) and clipping at full volume on a scope.

## Build notes

- **JLC did not fit the SMA jack (J1).** A Superbat SMA female end-launch connector for 0.062 in boards was soldered on by hand; it fits the J1 pads.
- The OLED was fitted with a 4-pin header on GND/VCC/SCL/SDA, leaving RES empty.
- Standoffs: M2.5 x 11 mm brass female-female with M2.5 x 6 mm pan-head screws.
- Speaker: Visaton FRS 7 - 4 Ohm on 4 x M4 screws, wires soldered to its tabs and plugged into J5 with a JST PH lead.
- Knobs: 20 x 15.5 mm aluminium, 6 mm shaft, set screw. Antenna: 73 cm SMA-male telescopic whip.
- Still unverified on paper: the slide switch footprint and ON/OFF labelling were drawn from the datasheet (they work as labelled on this board).

## Bring-up steps

1. Before fitting cells, measure resistance from VBAT to GND at C1 (should not be a short), and check the holder polarity against the + mark.
2. Leave the OLED unplugged. Fit cells, switch on, and measure: VBAT about 4.5 V, +3V3 3.3 V, VAMP about 4.5 V, Si4732 pin 14 at 3.3 V.
3. Check current draw with a meter in series: expect a few mA with a blank MCU.
4. Flash the firmware (see `firmware/README.md`). After the first flash of a blank chip, power-cycle once.
5. Check the OLED pin order, switch off, plug the module in on its standoffs, switch on. The frequency should appear. "Si4732 not found" means the receiver did not answer on I2C1.
6. Fit the antenna and extend it. Tune to a known strong station and check the signal bar and SNR.
7. Plug in headphones first and check both channels, then unplug and check that the speaker comes on and `HP` disappears.
8. Turn each knob and confirm direction; if one is reversed, swap the sign in `firmware/src/input.c`.
9. Check that STEREO appears on a strong station and that the RDS name fills in within a few seconds.
10. At full volume on a loud station, look at the speaker output on a scope for clipping. If it clips, raise R17-R20 (gain = 80 k / R).
11. Change station and volume, wait 5 seconds, power-cycle, and confirm both are restored.

## Antenna to buy

An **SMA male (standard polarity, not RP-SMA) telescopic whip for 88-108 MHz**, about 50 to 75 cm extended. The 56 nH matching inductor follows the Skyworks note for a whip of about 56 cm. Search for "SMA male telescopic FM antenna 88-108 MHz". Avoid stubby Wi-Fi or 433 MHz antennas, and check the listing says SMA male with a centre pin.

## Other items to buy

- Speaker: Visaton FRS 7 - 4 Ohm, Art. No. 2011 (not the 8 ohm Art. No. 2012). Not in the JLC assembly order.
- JST PH 2-pin lead, two 2.8 mm female push-on terminals, 4 x M4 x 10 mm screws and nuts, and a foam ring for the speaker
- OLED module, standoffs and screws as above
- Two knobs for 6 mm flatted shafts, 3 AA cells
- SMA male telescopic FM antenna

## Files

| Path | Contents |
|---|---|
| `fm_radio.kicad_sch`, `fm_radio.kicad_pcb` | KiCad 10 design |
| `fab/` | Gerbers and zip, BOM, CPL, rotation check, assembly drawings |
| `firmware/` | PlatformIO project and flashing README |
| `drc_report.txt`, `erc_report.txt`, `trace_width_check.txt` | check outputs |
| `tools/` | scripts that generated the schematic drawing, layout and fab files |
