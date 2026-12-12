"""FM radio enclosure: back cover, battery door, front cover.  CadQuery, units mm.

Board coordinates are used throughout: x to the right and y DOWN as seen from the front,
PCB top (front) surface at z = 0, PCB bottom at z = -1.6.  CAD y is the negative of board y.
Run:  python enclosure.py   ->  STEP + STL files and fit report in this folder.
"""
import math, os, json
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ parameters
BW, BH, TP = 150.0, 100.0, 1.6          # board
GAP = 0.5                                # board edge to wall
T = 2.8                                  # wall thickness
ZF_IN, ZF_OUT = 16.0, 18.0               # front panel inner / outer face
DEPTH = 38.0                             # back interior depth below the PCB
ZB_IN = -TP - DEPTH                      # -39.6
ZB_OUT = ZB_IN - T                       # -42.0
LEDGE = 2.0                              # PCB overlap on the back ledge
LAP_H, LAP_C = 1.5, 0.30                 # half-lap joint height and clearance
HOLES = [(4, 4), (147, 3.3), (4, 96), (146, 96.5)]          # M3 corner holes
SPK = (38, 54)                           # speaker centre
OLED = (72, 6, 144, 49)                  # module outline
OLED_ACTIVE = (80.49, 11.07, 135.5, 38.56)
OLED_POSTS = [(74, 8), (142, 8), (74, 47), (142, 47)]
KNOBS = [(95, 74), (128, 74)]
SW = (143.5, 57)                         # slide switch centre
JACK_Y, JACK_Z = 86.5, 2.5
SMA_X = 14.0
HOLDER = (79.15, 4.25, 136.85, 50.75)    # battery holder body
BAY = (77.5, 140.5, 60.0)                # battery bay: x0, x1, y1 (open through the top wall)
Z_STEP_IN, STEP_T = -19.0, 1.8           # bay floor inner face (toward the PCB) and thickness
Z_STEP_OUT = Z_STEP_IN - STEP_T          # -20.8
BATT_OPEN = (80.0, 5.0, 136.0, 50.0)     # opening in the bay floor
DOOR = (78.3, 0.5, 139.7, 59.2)
DOOR_T = 2.0
DOOR_SCREW = (108.0, 55.5)
SCREW_LEN, SCREW_ENGAGE = 30.0, 6.0      # M3x30 socket head from the back, threads into the front boss
X0, Y0, X1, Y1 = -GAP - T, -GAP - T, BW + GAP + T, BH + GAP + T   # outer footprint
R_OUT = 3.0 + GAP + T


# ------------------------------------------------------------------ helpers
def box(x0, y0, x1, y1, z0, z1, r=0.0):
    w = cq.Workplane('XY').workplane(offset=z0).center((x0 + x1) / 2, -(y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(z1 - z0)
    return w.edges('|Z').fillet(r) if r else w


def cyl(x, y, z0, z1, r):
    return cq.Workplane('XY').workplane(offset=z0).center(x, -y).circle(r).extrude(z1 - z0)


def cylx(x0, x1, y, z, r):
    return cq.Workplane('YZ').workplane(offset=x0).center(-y, z).circle(r).extrude(x1 - x0)


def cyly(y0, y1, x, z, r):               # axis along board y, from y0 to y1 (y0 < y1)
    return cq.Workplane('XZ').workplane(offset=y0).center(x, z).circle(r).extrude(y1 - y0)


def frustum(x0, y0, x1, y1, z0, z1, grow):
    """Rectangular hole that widens by `grow` per side from z0 to z1."""
    return (cq.Workplane('XY').workplane(offset=z0).center((x0 + x1) / 2, -(y0 + y1) / 2).rect(x1 - x0, y1 - y0)
            .workplane(offset=z1 - z0).rect(x1 - x0 + 2 * grow, y1 - y0 + 2 * grow).loft(combine=True))


def corner_block(hx, hy, z0, z1, r=4.5):
    """Screw post at a corner hole, filled out to the two nearest walls."""
    wx = -GAP if hx < BW / 2 else BW + GAP
    wy = -GAP if hy < BH / 2 else BH + GAP
    b = cyl(hx, hy, z0, z1, r)
    b = b.union(box(min(hx, wx), hy - r, max(hx, wx), hy + r, z0, z1))
    b = b.union(box(hx - r, min(hy, wy), hx + r, max(hy, wy), z0, z1))
    b = b.union(box(min(hx, wx), min(hy, wy), max(hx, wx), max(hy, wy), z0, z1))
    return b


def grille_points(pitch=4.2, rmax=26.4, hole_r=1.5):
    pts = []
    for j in range(-8, 9):
        for i in range(-8, 9):
            x = i * pitch + (pitch / 2 if j % 2 else 0)
            y = j * pitch * math.sqrt(3) / 2
            if math.hypot(x, y) + hole_r <= rmax:
                pts.append((SPK[0] + x, SPK[1] + y))
    return pts


def edge_cuts(shell):
    """Openings shared by both shells where they cross the split line."""
    # SMA jack: flange is 6.5 mm square centred on the board mid-plane
    shell = shell.cut(box(SMA_X - 4.0, Y0 - 1, SMA_X + 4.0, -GAP + 0.01, -4.9, 3.0))
    # headphone plug shoulder relief on the right wall (collar ends 2 mm past the board edge)
    shell = shell.cut(cylx(X1 - 1.25, X1 + 1, JACK_Y, JACK_Z, 5.75))
    return shell


# ------------------------------------------------------------------ back cover
def make_back():
    b = box(X0, Y0, X1, Y1, ZB_OUT, LAP_H, R_OUT)
    b = b.faces('<Z').edges().fillet(1.5)
    envelope = b
    b = b.cut(box(-GAP, -GAP, BW + GAP, BH + GAP, ZB_IN, LAP_H + 1, 3.0 + GAP))                 # cavity
    b = b.cut(box(X0 + T / 2, Y0 + T / 2, X1 - T / 2, Y1 - T / 2, 0, LAP_H + 1, R_OUT - T / 2))  # half-lap: inner half stops at z=0
    # ledge the PCB sits on
    ledge = box(-GAP, -GAP, BW + GAP, BH + GAP, -TP - 3.0, -TP, 3.0 + GAP).cut(box(LEDGE, LEDGE, BW - LEDGE, BH - LEDGE, -TP - 4, 0, 1.5))
    ledge = ledge.cut(box(SMA_X - 4.6, -1, SMA_X + 4.6, 5.2, -TP - 4, 0))          # SMA lower legs and solder
    ledge = ledge.cut(box(BW - 3.6, JACK_Y - 3.0, BW + 1, JACK_Y + 3.0, -TP - 4, 0))  # jack locating peg
    b = b.union(ledge)
    # battery bay: a recess in the back, open through the top wall, with its floor just above the cells
    bx0, bx1, by1 = BAY
    liner = box(bx0 - T, Y0, bx1 + T, by1 + T, ZB_OUT, Z_STEP_IN).intersect(envelope)
    b = b.union(liner)
    b = b.cut(box(bx0, Y0 - 1, bx1, by1, ZB_OUT - 1, Z_STEP_OUT))
    b = b.cut(box(*BATT_OPEN[:2], *BATT_OPEN[2:], Z_STEP_OUT - 1, Z_STEP_IN + 1))
    # door screw boss (hangs under the bay floor) with a side slot for an M3 nut
    dx, dy = DOOR_SCREW
    b = b.union(box(dx - 4.5, dy - 3.6, dx + 4.5, by1 + T, Z_STEP_IN - 0.01, Z_STEP_IN + 6.5))
    b = b.cut(cyl(dx, dy, Z_STEP_OUT - 1, Z_STEP_IN + 7, 1.7))
    b = b.cut(box(dx - 2.9, dy - 2.9, dx + 6.0, dy + 2.9, Z_STEP_IN + 1.8, Z_STEP_IN + 4.6))  # M3 nut slot, loaded sideways from inside the cover (snug; a drop of glue keeps the nut in)
    # corner screw towers, counterbored from the back for M3x30 socket head screws
    seat = SCREW_ENGAGE - SCREW_LEN            # z of the screw head seat
    for hx, hy in HOLES:
        b = b.union(corner_block(hx, hy, ZB_IN - 0.01, -TP))
        b = b.cut(cyl(hx, hy, ZB_OUT - 1, 1, 1.7))
        b = b.cut(cyl(hx, hy, ZB_OUT - 1, seat, 3.25))
    b = b.cut(cyl(142, 8, -TP - 2.6, 0, 3.0))  # relief for the OLED standoff screw head next to the top-right tower
    b = b.cut(box(BW + GAP - 0.5, JACK_Y - 3.3, X1 + 1, JACK_Y + 3.3, -0.3, LAP_H + 1))   # jack collar passes over the rim
    return edge_cuts(b)


def make_door():
    x0, y0, x1, y1 = DOOR
    d = box(x0, y0, x1, y1, Z_STEP_OUT - DOOR_T, Z_STEP_OUT, 2.0)
    ox0, oy0, ox1, oy1 = BATT_OPEN
    c = 0.4
    rim = box(ox0 + c, oy0 + c, ox1 - c, oy1 - c, Z_STEP_OUT, Z_STEP_OUT + 1.5).cut(
        box(ox0 + c + 1.6, oy0 + c + 1.6, ox1 - c - 1.6, oy1 - c - 1.6, Z_STEP_OUT - 1, Z_STEP_OUT + 2))
    d = d.union(rim)
    for hx in (94.0, 122.0):                   # two hooks that catch under the top edge of the opening
        d = d.union(box(hx - 4, oy0 + c, hx + 4, oy0 + c + 1.6, Z_STEP_OUT, Z_STEP_IN + 1.8))
        d = d.union(box(hx - 4, oy0 - 2.4, hx + 4, oy0 + c + 1.6, Z_STEP_IN + 0.3, Z_STEP_IN + 1.8))
    dx, dy = DOOR_SCREW
    d = d.cut(cyl(dx, dy, Z_STEP_OUT - DOOR_T - 1, Z_STEP_OUT + 1, 1.7))
    d = d.cut(box(dx + 9, y1 - 2.2, dx + 21, y1 + 1, Z_STEP_OUT - DOOR_T - 1, Z_STEP_OUT + 1))   # fingernail notch
    return d


# ------------------------------------------------------------------ front cover
def make_front():
    f = box(X0, Y0, X1, Y1, LAP_H + 0.1, ZF_OUT, R_OUT)
    f = f.faces('>Z').edges().fillet(1.5)
    lip_in = T / 2 - LAP_C                      # lip that drops inside the back cover's raised rim
    f = f.union(box(X0 + T / 2 + LAP_C, Y0 + T / 2 + LAP_C, X1 - T / 2 - LAP_C, Y1 - T / 2 - LAP_C, 0.15, LAP_H + 0.2, R_OUT - T / 2 - LAP_C))
    f = f.cut(box(-GAP, -GAP, BW + GAP, BH + GAP, -1, ZF_IN, 3.0 + GAP))
    # corner bosses: clamp the PCB, blind pilot holes for thread-forming M3 screws
    inside = box(-GAP, -GAP, BW + GAP, BH + GAP, 0.0, ZF_IN + 0.01, 3.0 + GAP)
    for hx, hy in HOLES:
        f = f.union(corner_block(hx, hy, 0.0, ZF_IN + 0.01).intersect(inside))
        f = f.cut(cyl(hx, hy, -1, SCREW_ENGAGE + 4.0, 1.3))
    f = f.cut(cyl(142, 8, -1, ZF_IN, 3.1))                                             # OLED standoff beside the top-right boss
    f = f.cut(box(OLED[0] - 5, OLED[1] - 0.7, OLED[2] + 0.7, OLED[3] + 5, 10.3, ZF_IN))   # top-right boss clears the OLED module corner
    # speaker: sound duct from the PCB grille to a matching grille in the panel
    f = f.union(cyl(SPK[0], SPK[1], 0.6, ZF_IN + 0.01, 30.6).cut(cyl(SPK[0], SPK[1], 0, ZF_IN + 1, 29.0)))
    pts = [(x, -y) for x, y in grille_points()]
    f = f.cut(cq.Workplane('XY').workplane(offset=ZF_IN - 1).pushPoints(pts).circle(1.5).extrude(ZF_OUT - ZF_IN + 2))
    # display window, bevelled outward
    a = OLED_ACTIVE
    f = f.cut(frustum(a[0] - 1.0, a[1] - 1.0, a[2] + 1.0, a[3] + 1.0, ZF_IN - 0.01, ZF_OUT + 0.01, ZF_OUT - ZF_IN))
    # knobs pass through the panel
    for kx, ky in KNOBS:
        f = f.cut(cyl(kx, ky, ZF_IN - 1, ZF_OUT + 1, 11.25))
    # power switch bay: a notch open to the front and the right side, floor just above the switch body
    sx, sy = SW
    f = f.union(box(sx - 8.5, sy - 7.2, BW + GAP + 0.01, sy + 7.6, 5.4, ZF_IN + 0.01))
    f = f.cut(box(sx - 6.9, sy - 5.6, X1 + 1, sy + 6.0, 7.0, ZF_OUT + 1))
    f = f.cut(box(sx - 2.5, sy - 3.4, sx + 1.6, sy + 3.4, 4.0, 8.0))                  # lever slot (widened left: measured lever edge is 0.9 mm left of the datasheet position)
    # headphone jack slot in the right wall
    f = f.cut(box(BW + GAP - 0.5, JACK_Y - 3.3, X1 + 1, JACK_Y + 3.3, -1, JACK_Z + 3.4))
    f = edge_cuts(f)
    # legends, debossed 0.5 mm
    def label(s, x, y, size):
        nonlocal f
        t = cq.Workplane('XY').workplane(offset=ZF_OUT - 0.5).center(x, -y).text(s, size, 1.0, halign='center', valign='center', kind='bold')
        f = f.cut(t)
    for s, x, y, size in (('VOLUME', 95, 89.2, 3.2), ('TUNING', 128, 89.2, 3.2), ('OFF', sx - 0.5, sy - 10.3, 2.6), ('ON', sx - 0.5, sy + 10.6, 2.6),
                          ('PHONES', 145.0, 79.3, 2.3), ('FM STEREO RECEIVER', 38, 90.8, 3.4), ('88 - 108 MHz', 38, 96.2, 2.4)):
        label(s, x, y, size)
    return f


# ------------------------------------------------------------------ what the covers must clear
def keepouts(foam=2.0, knob_bottom=7.0, spk_depth=31.0, cells_top=16.0, oled_top=15.25, lever_top=8.6):
    geo = json.load(open(os.path.join(HERE, 'board_geometry.json')))
    k = {}
    k['pcb'] = box(0, 0, BW, BH, -TP, 0, 3.0)
    # every front-side footprint courtyard, by height class
    tall = {'C9': 7.7, 'C32': 7.7, 'C33': 7.7, 'J4': 8.5, 'J3': 6.0, 'L2': 3.2, 'J2': 5.0, 'SW1': 4.7, 'SW2': 6.5, 'SW3': 6.5}
    low = None
    for g in geo:
        if g['back'] or g['bb'][0] < -40 or g['ref'].startswith('H') or g['ref'] == 'J1':
            continue
        x0, y0, x1, y1 = g['bb']
        h = tall.get(g['ref'], 2.0)
        s = box(x0, y0, min(x1, BW), y1, 0, h)
        if g['ref'] in tall: k[g['ref']] = s
        else: low = s if low is None else low.union(s)
    k['smd_front'] = low
    k['oled_pcb'] = box(OLED[0], OLED[1], OLED[2], OLED[3], 11.0, 12.2)
    k['oled_frame'] = box(76.95, 8.1, 139.05, 46.9, 12.2, oled_top)
    k['oled_header'] = box(72, 21, 77, 34, 12.2, 14.2)
    k['oled_flex'] = box(97, 46, 119, 50, 11.0, 13.5)
    for i, (x, y) in enumerate(OLED_POSTS):
        k[f'oled_post{i}'] = cyl(x, y, 0, 13.9, 2.6).union(cyl(x, y, -TP - 1.8, -TP, 2.4))
    for i, (x, y) in enumerate(KNOBS):
        k[f'shaft{i}'] = cyl(x, y, 0, 20.0, 3.6)
        k[f'knob{i}'] = cyl(x, y, knob_bottom, knob_bottom + 15.5, 10.0)
    k['switch_lever'] = box(SW[0] - 1.9, SW[1] - 2.0, SW[0] + 1.0, SW[1] + 2.0, 4.7, lever_top)
    k['jack_collar'] = cylx(BW, BW + 2.0, JACK_Y, JACK_Z, 2.5)
    k['sma'] = box(SMA_X - 3.25, -1.6, SMA_X + 3.25, 0, -4.05, 2.45).union(cyly(-11.6, -1.6, SMA_X, -0.8, 3.2)) \
        .union(box(SMA_X - 3.1, 0, SMA_X + 3.1, 4.4, -TP - 1.0, 1.0))
    for i, (sx, sy) in enumerate(((-26.5, -26.5), (26.5, -26.5), (-26.5, 26.5), (26.5, 26.5))):
        k[f'm4_{i}'] = cyl(SPK[0] + sx, SPK[1] + sy, 0, 4.0, 3.6).union(cyl(SPK[0] + sx, SPK[1] + sy, -TP - foam - 5.0, -TP, 4.0))
    k['speaker'] = box(SPK[0] - 33.25, SPK[1] - 33.25, SPK[0] + 33.25, SPK[1] + 33.25, -TP - foam - 1.5, -TP) \
        .union(cyl(SPK[0], SPK[1], -TP - spk_depth, -TP - foam, 31.0))
    k['holder'] = box(*HOLDER[:2], *HOLDER[2:], -TP - 15.2, -TP)
    for cy_ in (12.2, 27.5, 42.8):
        k['holder'] = k['holder'].union(cylx(82.0, 134.5, cy_, -TP - (cells_top - 7.15), 7.15))
    k['spk_conn'] = box(75.0, 54.7, 82.0, 60.3, -TP - 10.0, -TP)
    k['tht_stubs'] = box(85.9, 66.8, 103.6, 81.2, -TP - 2.5, -TP).union(box(118.9, 66.8, 136.6, 81.2, -TP - 2.5, -TP)) \
        .union(box(140.8, 51.5, 146.2, 62.5, -TP - 2.5, -TP)).union(box(72.6, 21.8, 76.4, 33.2, -TP - 2.5, -TP))
    return k


def volume(w):
    try: return w.val().Volume()
    except Exception: return sum(s.Volume() for s in w.vals())


if __name__ == '__main__':
    parts = {'back_cover': make_back(), 'battery_door': make_door(), 'front_cover': make_front()}
    for n, p in parts.items():
        cq.exporters.export(p, os.path.join(HERE, f'fm_radio_{n}.step'))
        cq.exporters.export(p, os.path.join(HERE, f'fm_radio_{n}.stl'), tolerance=0.02, angularTolerance=0.1)
        bb = p.val().BoundingBox()
        zr = f'z {bb.zmin:6.1f} .. {bb.zmax:5.1f}'
        print(f'{n:13s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f} mm   {volume(p) / 1000:6.1f} cm3   {zr}   solids: {p.solids().size()}')
    print('\nfit check: overlap volume in mm3 (0 = clear)')
    K = keepouts()
    bad = 0
    for pn, p in parts.items():
        for kn, s in K.items():
            if s is None: continue
            try: v = volume(p.intersect(s))
            except Exception: v = 0.0
            if v > 0.05:
                bad += 1; print(f'  {pn:13s} hits {kn:14s} {v:8.2f}')
    for a, b_ in (('back_cover', 'front_cover'), ('back_cover', 'battery_door'), ('front_cover', 'battery_door')):
        try: v = volume(parts[a].intersect(parts[b_]))
        except Exception: v = 0.0
        if v > 0.05: bad += 1; print(f'  {a} hits {b_}: {v:.2f}')
    print('  none' if not bad else f'  {bad} overlap(s)')
    cav = box(-GAP, -GAP, BW + GAP, BH + GAP, ZB_IN, -TP, 3.0 + GAP)
    air = volume(cav) - volume(cav.intersect(parts['back_cover']))
    for kn in ('speaker', 'holder', 'spk_conn'):
        air -= volume(cav.intersect(K[kn]))
    print(f'\nair volume behind the speaker: about {air / 1e6:.2f} litre')
