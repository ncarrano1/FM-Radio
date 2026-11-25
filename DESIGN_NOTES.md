# fm_radio REV A: design notes

Status on 2026-11-25: schematic, layout, firmware and fab outputs are done. No board has been built, so everything under "Bring-up" is still to be proven.

## Block diagram

```
 SMA antenna                                        3 x AA (3.0-4.8 V)
     |                                                    |
 ESD 1 pF, 56 nH shunt, 1 nF                    POWER switch, P-FET (reverse battery)
     |                                                    |
     v                                    VBAT -----------+-----------------+
 +-----------+   I2C1 100 kHz   +-------------+           |                 |
 |  Si4732   |<---------------->| STM32G030   |      TPS7A2033 LDO     10 uH + 220 uF
 |  FM + RDS |   RST, INT       |             |        3.3 V                |
 | 32.768k   |                  |  I2C2 400k  |--> OLED socket (bead)      VAMP
 +-----------+                  |             |           |                 |
   L |   | R                    |  2 encoders |      bead -> Si4732         |
     |   |                      |  SWD header |                             |
     |   +----------+           +------+------+                             |
     |   |          |             AMP_SD | HP_DET                           |
     v   v          v                    v                                  |
  LM4808 stereo   TPA6211A1 (L+R, gain 4, 241 Hz high-pass) <--------------+
  headphone amp        |
     |                 v
  3.5 mm jack     speaker FS66W04100-H31, 4 ohm (back of board, fires through grille)
```

## Part choices

| Part | Why |
|---|---|
| Si4732-A10 (C2155558) | Specified. Supply 2.7-3.6 V per its datasheet, so it runs from the 3.3 V LDO. I2C mode, crystal clock, analog audio out. |
| STM32G030C8T6 (C529329) | Lowest-cost in-stock STM32G0 with two I2C buses. Firmware uses 14 KB of 64 KB. |
| TPS7A2033 (C2862740) | Low-noise, high-PSRR, 140 mV dropout. No JLC Basic LDO is both low-noise and low-dropout. |
| TPA6211A1 (C7718) | Class-AB as required, fully differential, runs from 2.5-5.5 V straight off the battery. |
| LM4808 (C141374) | The Si4732 outputs cannot drive headphones. Dual driver gives true stereo. |
| Second EC11 instead of a pot | Volume is digital in the Si4732, so it can be stored in flash and tracks all outputs exactly. |
| FS66W04100-H31 speaker (C19191053) | Best trade of sensitivity (95 dB), THD (5 % max) and size among JLC stock. JLC has no PCB-pin speaker of 40 mm or more, so it is bolted on and wired to J5. |
| BH-AA-A1AJ029 (C7525429) | The only 3xAA PCB-pin holder in stock. |
| AO3401A P-FET | Reverse-battery protection at about 0.03 V drop. |

Design-decision notes for each circuit block are printed on the schematic itself.

## Audio numbers

- Speaker amp gain 4 (L and R summed). Full volume gives 1.5 V peak, 0.29 W into 4 ohm.
- Amp clips at 2.4 V peak on a 3.0 V battery: 4 dB margin typical, 3 dB worst case.
- High-pass 241 Hz (33 nF, 20 k), just under the speaker's 250 Hz Fs.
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

- The speaker mounts on the back with 4 x M4 screws and nuts through the 53 mm hole pattern, cone facing the grille. A thin foam or rubber gasket between the frame and the board stops buzzing and seals the front.
- Solder a JST PH 2-pin lead to the speaker lugs and plug it into J5 (marked SPKR on the back). Polarity does not matter for a single speaker.
- Grille: 121 holes of 3.0 mm, 34.7 % of a 56 mm cone area.
- **Recommended back volume: about 0.4 litre, sealed.** A cover over the whole back of the board with 34 mm inside depth gives roughly that after the speaker, holder and parts are subtracted, and 34 mm is also the minimum depth to clear the 31 mm speaker.
- This is an estimate. The speaker datasheet gives no Thiele-Small parameters, so the box resonance cannot be calculated. A smaller box will raise the resonance above 250 Hz and thin the bass; bigger is safe. Loosely fill it with polyester wadding.
- The cover fixes to the four M3 corner holes. A 2.5 mm band along the board edge is kept free for the cover wall (drawn on the Cmts.User layer). The cover needs openings for the SMA, the jack and the battery holder, or a removable lid over the holder.

## Things to verify on the first board

- **Battery holder footprint.** Pin spacing is 15 +/- 3 mm on the drawing and the distance from the end was estimated at 2 mm. Polarity was read from the drawing. Check with a meter before fitting cells; the P-FET protects the board if it is reversed. The holder has only two wire pins, so fix it with double-sided foam tape.
- **SMA footprint.** The datasheet's leg dimensions are ambiguous; ground pads were sized to cover both readings.
- **Jack pinout.** Tip, ring and sleeve were inferred from contact positions. Check continuity with a plug inserted.
- **Slide switch and jack footprints** were drawn from datasheets and not tried against parts.
- **CPL rotations.** Only U1 was checked against JLC's footprint. Check U2-U5, Q1, the three electrolytics and J1-J3 in JLC's placement preview.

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

- Speaker FS66W04100-H31, LCSC C19191053 (not in the JLC assembly order)
- JST PH 2-pin lead, 4 x M4 x 10 mm screws and nuts for the speaker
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
