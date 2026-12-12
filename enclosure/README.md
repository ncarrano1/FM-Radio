# FM radio enclosure

Three printed parts that wrap the REV A board: a back cover, a battery door and a front cover.
Outside size is 156.6 x 106.6 x 60.4 mm.

**Status: designed in CAD and checked against a model of the board. Not yet printed or test-fitted.**
The main clearances have been checked against caliper measurements of the built radio; see "Measurements".

| Front | Back |
|---|---|
| ![front](renders/enclosure_front.png) | ![back](renders/enclosure_back.png) |

![exploded](renders/enclosure_exploded.png)

## Files

| File | Part | Size (mm) | Volume |
|---|---|---|---|
| `fm_radio_back_cover.step` / `.stl` | back cover | 156.6 x 106.6 x 43.9 | 113 cm3 |
| `fm_radio_front_cover.step` / `.stl` | front cover | 156.6 x 106.6 x 18.0 | 56 cm3 |
| `fm_radio_battery_door.step` / `.stl` | battery door | 61.4 x 58.7 x 5.6 | 8 cm3 |

`enclosure.py` is the parametric source (CadQuery). `render.py` makes the pictures.
`board_geometry.json` holds the component outlines read from the KiCad board.

## How it goes together

- **Back cover.** The board drops in from the front and rests on a 2 mm ledge around its edge, plus four corner posts.
  The space behind the speaker is about 0.41 litre.
- **Battery bay.** A recess in the back, open at the top edge, so the cells sit just under the door instead of 20 mm down a well.
  The door hooks under the top edge of the opening and is held by one M3 screw.
- **Front cover.** Sits on the board's four corners. It has:
  - a bevelled window over the OLED's active area
  - two 22.5 mm holes that the knobs pass through
  - a grille matching the board's speaker holes, with a ring wall that ducts the sound from the board to the grille
  - a notch on the right side for the power switch, open to the front and the side so a fingertip reaches the lever
  - legends debossed 0.5 mm: VOLUME, TUNING, OFF / ON, PHONES and the title
- **Joint.** The two covers meet in a half-lap just in front of the board, so the board edge is hidden.
- **Openings on the split line:** SMA jack (top left) and headphone jack (right side, with a relief so the plug seats fully).

## Hardware

| Qty | Item | Use |
|---|---|---|
| 4 | M3 x 30 socket head cap screw | from the back, through the corner posts and the board, into the front cover |
| 1 | M3 x 10 pan or socket head screw | battery door |
| 1 | M3 hex nut | slides sideways into the slot in the door boss, inside the back cover; a drop of glue keeps it there |

The four case screws form their own thread in 2.6 mm pilot holes in the front cover (6 mm of engagement). Tighten gently.

## Assembly order

1. Push the M3 nut into its slot under the battery bay floor.
2. Slide the knobs up their shafts so each knob's base is about 9 mm above the board, and tighten the set screws.
   With the knobs fully down they only stand about 4 mm proud of the panel.
3. Lower the board, with speaker and battery holder fitted, into the back cover. Loosely fill the space behind the speaker with polyester wadding.
4. Lower the front cover over the knobs, the OLED and the switch lever.
5. Fit the four M3 x 30 screws from the back.
6. Fit cells, hook the door in at the top, and fit its screw.

Reflashing needs the front cover off: there is no opening over the SWD header.

## Ordering from Xometry

- Upload the three `.step` files (the `.stl` files are there as a fallback).
- Process: **HP Multi Jet Fusion** or **SLS**, material **Nylon PA12**. Neither needs support structures, so the inside ledges, the bay floor and the nut slot print cleanly.
- Finish: standard, dyed black if you want a dark case.
- The design assumes about +/-0.3 mm print accuracy: 0.5 mm clearance around the board, 0.3 mm in the half-lap joint, 1.25 mm around each knob.
- FDM would also work but needs supports under the bay floor and inside the front cover, and the 1.1 mm joint lip is fragile in FDM.

Thinnest features: 1.1 mm (joint lip), 1.4 mm (rim), 1.6 mm (duct ring and switch-bay walls), 1.8 mm (bay floor), 2.0 mm (front panel), 2.8 mm (walls).

## Measurements

Caliper measurements of the built radio (December 2026) against what the model allows:

| What | Measured | Limit in the model | Clearance |
|---|---|---|---|
| Top of the OLED's metal frame above the main board | 15.25 mm | under 15.8 mm | 0.75 mm to the inside of the panel |
| Back of the speaker magnet below the back of the board, with foam | 31 mm | under 37.5 mm | 7 mm |
| Top of the AA cells below the back of the board | 16.0 mm | under 17.2 mm | 1.4 mm to the bay floor |
| Battery holder outline | matches the PCB silkscreen | about +/-2 mm | |
| Power switch lever: right edge from the right board edge | 6.4 mm | slot spans 4.9 to 9.0 mm | see note |
| Power switch lever tip above the board | 8.6 mm | | stands 1.6 mm above the bay floor |

Note on the switch: the datasheet puts the 2 mm wide lever centred on the switch, which would put its right edge 5.5 mm from the board edge.
The measured 6.4 mm is 0.9 mm further left. The slot was widened to the left so it fits either position.

Not measured; the model uses datasheet values:

| What | Model assumes | Allowance |
|---|---|---|
| Knob diameter | 20.0 mm | hole is 22.5 mm |
| Shaft tip above the board | 20 mm | knobs must be able to sit with their base at 9 mm |
| SMA jack flange | 6.5 mm square, centred on the board thickness, centre 14 mm from the left edge | notch is 8 mm wide |
| Headphone jack collar | 5 mm diameter, centre 86.5 mm from the top and 2.5 mm above the board, 2 mm past the edge | slot is 6.6 mm wide |
| Anything on the back within 2 mm of the board edge | nothing except the SMA legs and the jack peg, which are cut out | ledge needs it clear |
| Board outline | 150.0 x 100.0 mm | cavity is 151.0 x 101.0 mm |

To change anything, edit the matching constant at the top of `enclosure.py` and re-run it.

## Regenerating

```bash
pip install cadquery
python enclosure.py
python render.py
```

`enclosure.py` prints a fit check: it intersects each cover with solids standing in for the board and its tall parts, and reports any overlap.
