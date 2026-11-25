# fm_radio — Checkpoint 1: BOM (for approval)

Stock, price, library type and assembly process were read live from JLCPCB's part API on 2026-11-25.
"Need" = 5 boards × qty per board × 1.2. Price is the JLC unit price at the quantity this order would buy.
Passive values and quantities are estimates until the schematic (checkpoint 2); the part numbers will not change without asking.

## Architecture decisions

- **Receiver clock:** 32.768 kHz crystal directly on the Si4732 (GPO3/DCLK–RCLK) with 22 pF load caps, exactly as in AN383. The crystal is the same Epson FC-135 the app note names, and it is a JLC Basic part.
- **Si4732 supply:** datasheet range is 2.7–3.6 V, so it runs from the 3.3 V LDO.
- **FM input:** SMA → ESD diode (1 pF) → 56 nH shunt inductor → 1 nF series cap → FMI, per AN383 section 7 (whip antenna). AMI is tied to RFGND/GND as AN383 specifies for an unused input.
- **MCU:** STM32G030C8T6 (LQFP-48, 64 KB flash, 8 KB RAM). Two I2C buses: I2C1 for the Si4732, I2C2 for the OLED.
- **Volume: second EC11 encoder, not a pot.** Volume is set digitally inside the Si4732 (64 steps). Reasons: you asked for volume to be remembered in flash, which a pot cannot do; one control then sets speaker and both headphone channels with perfect tracking; no dual-gang pot or pot noise in the audio path; push = mute.
- **Headphones: stereo.** An LM4808 dual headphone driver takes L and R straight from the Si4732. The jack's switch contact tells the MCU to shut down the speaker amp.
- **Speaker amp:** TPA6211A1 (class-AB, BTL), fed from the battery through 10 µH + 220 µF. MCU drives its shutdown pin.
- **Reverse-battery protection:** AO3401A P-FET (Basic) after the power switch.

## JLC-assembled parts

| Ref | Part | LCSC | Qty/bd | Need | Live stock | Unit $ | Library | Mount |
|---|---|---|---|---|---|---|---|---|
| U1 | Skyworks SI4732-A10-GSR, SOIC-16 | C2155558 | 1 | 6 | 228 | 2.73 | Extended | SMD |
| U2 | ST STM32G030C8T6, LQFP-48 | C529329 | 1 | 6 | 42,884 | 1.21 | Extended | SMD |
| U3 | TI TPS7A2033PDBVR, 3.3 V 300 mA LDO, 7 µVrms class | C2862740 | 1 | 6 | 93,000 | 0.20 | Extended | SMD |
| U4 | TI TPA6211A1DGNR, class-AB speaker amp | C7718 | 1 | 6 | 427 | 0.48 | Extended | SMD |
| U5 | TI LM4808MX/NOPB, stereo headphone driver | C141374 | 1 | 6 | 15,805 | 0.46 | Extended | SMD |
| Q1 | AO3401A P-FET (reverse-battery) | C15127 | 1 | 6 | 1,062,350 | 0.08 | Basic | SMD |
| D1 | H3V3SD3B ESD diode, 1 pF, SOD-323 | C20615802 | 1 | 6 | 533,935 | 0.04 | Extended (snapshot says Preferred) | SMD |
| Y1 | Epson Q13FC13500004 (FC-135) 32.768 kHz | C32346 | 1 | 6 | 549,351 | 0.15 | Basic | SMD |
| L1 | Murata LQW18AN56NJ00D 56 nH (AN383 part) | C98080 | 1 | 6 | 10,409 | 0.08 | Extended | SMD |
| L2 | FNR4030S100MT 10 µH 1.6 A (amp supply filter) | C167879 | 1 | 6 | 160,542 | 0.05 | Extended | SMD |
| FB1–3 | Murata BLM18PG121SN1D ferrite bead | C14709 | 3 | 18 | 2,312,173 | 0.015 | Basic | SMD |
| C (bulk) | 220 µF 16 V electrolytic 6.3×7.7 (amp supply, 2× headphone coupling) | C3342 | 3 | 18 | 160,929 | 0.036 | Extended | SMD |
| C (RF) | 1 nF C0G 0603 (FMI coupling, AN383 calls for C0G) | C106246 | 1 | 6 | 1,344,064 | 0.005 | Extended | SMD |
| J1 | BAT Wireless BWSMA-KE-P001 edge SMA female (standard polarity) | C496550 | 1 | 6 | 78,323 | 0.31 | Extended | SMD edge |
| J2 | SHOU HAN PJ-342 3.5 mm jack with switch | C668606 | 1 | 6 | 56,120 | 0.18 | Extended | SMD |
| J3 | XFCN PZ127VS-12-10-H10-A38, 2×5 1.27 mm (SWD) | C2935458 | 1 | 6 | 72,095 | 0.16 | Extended | SMD |
| J4 | XFCN PM254V-11-04-H85, 1×4 2.54 mm socket, 8.5 mm (OLED) | C541851 | 1 | 6 | 55,845 | 0.07 | Extended | THT |
| SW1 | SHOU HAN SS12D07VG4 slide switch (power) | C2939726 | 1 | 6 | 115,441 | 0.04 | Extended | THT |
| SW2, SW3 | Alps EC11E15244B2 encoder with push (tune, volume) | C470754 | 2 | 12 | 4,064 | 2.06 | Extended | THT |
| BT1 | MYOUNG BH-AA-A1AJ029, 3×AA holder, PCB pins | C7525429 | 1 | 6 | 117 | 0.74 | Extended | THT |
| LS1 | Speaker: see below | | 1 | 6 | | | | |

JLC Basic passives (0603 unless noted; no extended fee):

| Part | LCSC | Est. qty/bd | Live stock |
|---|---|---|---|
| 100 nF 50 V X7R | C14663 | 12 | 50,064,272 |
| 22 nF 50 V X7R (Si4732 VDD, AN383) | C21122 | 1 | 1,039,060 |
| 22 pF 50 V C0G (crystal load) | C1653 | 2 | 2,607,735 |
| 47 nF 50 V X7R (amp high-pass) | C1622 | 2 | 527,059 |
| 470 nF 25 V X7R (audio coupling) | C1623 | 4 | 817,738 |
| 1 µF 50 V X5R | C15849 | 4 | 11,598,390 |
| 4.7 µF 16 V X5R | C19666 | 2 | 2,793,223 |
| 10 µF 25 V X5R 0805 | C15850 | 4 | 9,166,617 |
| 22 µF 25 V X5R 0805 | C45783 | 2 | 4,558,881 |
| 0 Ω | C21189 | 2 | 14,705,794 |
| 100 Ω | C22775 | 2 | 12,336,337 |
| 1 kΩ | C21190 | 2 | 38,319,267 |
| 2 kΩ (I2C series, AN383) | C22975 | 4 | 8,743,141 |
| 4.7 kΩ (I2C pull-ups) | C23162 | 4 | 18,331,597 |
| 10 kΩ | C25804 | 8 | 40,502,832 |
| 20 kΩ | C4184 | 6 | 5,237,792 |
| 47 kΩ | C25819 | 2 | 2,760,386 |
| 100 kΩ | C25803 | 4 | 12,316,660 |

## Speaker: comparison and the conflict with the hard requirements

JLC stocks 305 speakers. Only two have PCB pins: FS-2308 (23 mm) and FS-3013 (30 mm). Every speaker of 40 mm and up has solder lugs or wire leads, whatever the catalog's SMT/THT flag says. So "JLC-soldered PCB-mount speaker ≥ 40 mm" cannot be met from JLC stock.

Sensitivity is normalised to 1 W / 1 m (a figure given at 0.1 W / 0.1 m is 10 dB lower at 1 W / 1 m).

| | AM radio: Adafruit 1313 | FUET FS-3013 | INGHAi GSPK504522BOX | FUET FS66W04100-H31 | FUET FS77W04150-H41 | FUET FS102W0480-H35 |
|---|---|---|---|---|---|---|
| LCSC | off-board | C482323 | C22447098 | C19191053 | C19191057 | C19191063 |
| Size | 77.8 mm (per link) | Ø30 mm | 50×45×22 mm sealed box | 66 mm square, 31 deep | 78 mm square, 41 deep | 102 mm square, 35 deep |
| Fs | 260 Hz | 700 Hz | 250 Hz | 250 Hz | **130 Hz** | 200 Hz |
| Response | not checked | 700 Hz–10 kHz | 250 Hz–10 kHz | Fs–20 kHz | Fs–15 kHz | not listed |
| THD (max) | not checked | 10 % | 5 % | **5 %** | **5 %** | 5 % |
| Sensitivity @1 W/1 m | 93 dB | ~80 dB | ~69 dB | **95 dB** | 89 dB | 96 dB |
| Impedance / power | 8 Ω / 1 W | 8 Ω / 1 W | 4 Ω / 3 W | 4 Ω / 10 W | 4 Ω / 15 W | 4 Ω / 8 W |
| Cone / surround | paper | mylar | not listed | paper, rubber surround | paper, rubber surround | not checked |
| Connection | wires | **PCB pins, JLC solders** | 200 mm lead with PH2.0 plug | solder lugs | solder lugs | solder lugs |
| Live stock / price | | 417 / $1.29 | 140 / $1.74 | 55 / $3.29 | 10 / $3.89 | 186 / $3.04 |

The Adafruit figures are from yesterday's notes and were not re-read today. The AM sheet names the item "Mini Metal Speaker 0.5 W" but links to PID 1313, which is a 3" 1 W speaker.

Options:

1. **FS66W04100-H31 bolted to the back of the PCB, firing through the grille (recommended).** Lowest THD class, rubber surround, 95 dB so it is loud on half a watt, and 55 in stock. Two short wires from its lugs go to a JLC-fitted 2-pin header. This needs two solder joints on the speaker lugs (or 2.8 mm push-on terminals if the lugs take them; the datasheet does not dimension the lugs).
2. **FS77W04150-H41**, same mounting. Best bass (130 Hz) but 6 dB quieter, 240 g, and only 10 in stock against 6 needed.
3. **GSPK504522BOX**, the only solder-free ≥ 40 mm choice: it plugs into a JLC-fitted PH2.0 header and has its own sealed box. It is about 26 dB less sensitive than the FS66W, so it would be quiet.
4. **FS-3013**, the only one JLC can solder. 30 mm, Fs 700 Hz, 10 % THD; it breaks the ≥ 40 mm rule and will sound thin.

## OLED module, standoffs and screws (you buy)

**Module:** Hosyond 2.42" 128×64 SSD1309 IIC OLED, https://www.amazon.com/Hosyond-inches-Display-SSD1309-Arduino/dp/B0G2RFLG1L
This is the QDtech/LCDwiki MC242GX board, the only 4-pin 2.42" module I found with a published dimensioned drawing: https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf
Amazon blocked automated reading, so the match between the listing and the MC242GX drawing rests on the listing's spec text, not its photos. Please compare the listing photo with the drawing before ordering.

Read from the drawing (tolerance ±0.3 mm):

| Item | Value |
|---|---|
| PCB | 72.0 × 43.0 × 1.2 mm |
| Mounting holes | 4, on a 68.0 × 39.0 mm rectangle, 2.0 mm in from each edge |
| Hole diameter | drawing shows both ⌀2.5 and ⌀3.0 (likely 2.5 drill, 3.0 ring) |
| Header | on the left SHORT edge, 2.5 mm in, 2.54 mm pitch, 5 holes with 4 pins fitted, centred on the edge |
| Pin order | GND, VCC, SCL, SDA (5th hole RES is empty) |
| Header | on the rear face, 2.5 mm plastic body + 5.84 mm pin |
| Rear parts | 2.2 mm tall max |
| Supply | 3–5 V, 52 mA max, onboard boost and I2C pull-ups |
| I2C address | 0x3C or 0x3D by jumper; factory default not published |

Consequences for the board:
- The socket goes at the module's short edge, not along the top. I will fit the 1×4 socket on the four populated pins and leave the RES position empty.
- Module rear face sits 8.5 mm (socket) + 2.5 mm (header body) = **11.0 mm** above the board.
- Rear parts clear anything under 8 mm, so low-profile SMD parts can sit under the module.

**Hardware to buy:**
- 4 × M2.5 × 11 mm female-female standoffs (the Raspberry Pi HAT size)
- 8 × M2.5 × 5 mm pan-head screws
- If the module's holes turn out to be 2.5 mm: 4 × M2 × 10 mm standoffs, 4 × M2 1 mm washers, 8 × M2 × 5 mm screws instead. The board holes will be 2.7 mm so either fits.

Other sellers' 2.42" boards agree on the 68 × 39 mm hole pattern but differ in outline by about 0.5 mm, and none publishes its header position. A different listing may not fit.

## Estimated JLC order cost, 5 boards

| Item | Estimate |
|---|---|
| PCB, 2-layer, about 160 × 100 mm, 5 pcs | $15–25 |
| Assembly setup + stencil (standard PCBA, parts on both sides) | $33 |
| Extended-part fees: 13 SMD types × $3 | $39 |
| Extended-part fees on the 4 THT types, if JLC charges them | $0–12 |
| Through-hole hand soldering (about 30 joints per board) | $6–10 |
| SMT placement (about 110 parts per board) | $2 |
| Parts, 5 sets (about $14.5 per board without speaker) | $73 |
| Speakers, 5 × FS66W04100 | $16 |
| Shipping (about 2 kg with speakers and holders) | $30–45 |
| **Total before import duty** | **about $215–255** |

These are estimates from JLC's published fee schedule, not a quote. US import duty is not included and I could not check the current rate.

## Risk flags

- **Si4732:** stock fell from 367 (snapshot, 24 Nov) to 228 today. 6 needed.
- **Battery holder BH-AA-A1AJ029:** 117 in stock, single source. It is the only 3×AA PCB-pin holder in stock.
- **TPA6211A1DGNR:** 427 in stock. The automotive-grade TPA6211A1TDGNRQ1 (C473345, 3,214 in stock, $0.86) is the same pinout if it runs out; I would ask first.
- **STM32G030C8T6:** 64 KB flash is enough for this firmware at -Os but leaves less room than the G070CB (128 KB), which has only 139 in stock.
- **H3V3SD3B:** the live API marks it Extended while the snapshot marks it Preferred, so it may or may not carry the $3 fee.
- **1 nF C0G** costs a $3 fee only to match AN383 exactly; the Basic X7R 1 nF (C1588) would work at 100 MHz and save it.
