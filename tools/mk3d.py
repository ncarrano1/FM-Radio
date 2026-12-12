"""Generate the project's 3D models (VRML) in ../3d. Authored in mm; KiCad VRML units are 0.1 inch."""
import os, math

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d') + os.sep


U = 1 / 2.54      # mm -> VRML model units


def mat(c, sh=0.3, emis=None, spec=0.25):
    e = f' emissiveColor {emis[0]} {emis[1]} {emis[2]}' if emis else ''
    return (f'appearance Appearance {{ material Material {{ diffuseColor {c[0]} {c[1]} {c[2]} '
            f'shininess {sh} specularColor {spec} {spec} {spec}{e} }} }}')


def box(cx, cy, cz, sx, sy, sz, c, **k):
    # written as an explicit 8-corner face set in model units (0.1 inch), so no nested scaling is involved
    pts = [(cx + dx * sx / 2, cy + dy * sy / 2, cz + dz * sz / 2) for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
    faces = '0,1,3,2,-1, 4,6,7,5,-1, 0,4,5,1,-1, 2,3,7,6,-1, 0,2,6,4,-1, 1,5,7,3,-1'
    return ('Shape { ' + mat(c, **k) + ' geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ '
            + ', '.join('%.4f %.4f %.4f' % (x * U, y * U, z * U) for x, y, z in pts) + ' ] } coordIndex [ ' + faces + ' ] } }\n')


def frustum(axis, a0, a1, c1, c2, r0, r1, c, n=40, **k):
    """Cylinder or cone section along an axis. KiCad ignores VRML Cylinder nodes, so use a face set."""
    def P(a, u, v):
        return {'z': (u, v, a), 'x': (a, u, v), 'y': (u, a, v)}[axis]
    pts, idx = [], []
    for a, r in ((a0, r0), (a1, r1)):
        for i in range(n):
            pts.append(P(a, c1 + r * math.cos(2 * math.pi * i / n), c2 + r * math.sin(2 * math.pi * i / n)))
    pts += [P(a0, c1, c2), P(a1, c1, c2)]
    for i in range(n):
        j = (i + 1) % n
        idx += [f'{i},{j},{n + j},{n + i},-1', f'{2 * n},{j},{i},-1', f'{2 * n + 1},{n + i},{n + j},-1']
    return ('Shape { ' + mat(c, **k) + ' geometry IndexedFaceSet { solid FALSE creaseAngle 1.0 coord Coordinate { point [ '
            + ', '.join('%.4f %.4f %.4f' % (p[0] * U, p[1] * U, p[2] * U) for p in pts) + ' ] } coordIndex [ ' + ', '.join(idx) + ' ] } }\n')


def cylz(cx, cy, z0, z1, r, c, **k): return frustum('z', z0, z1, cx, cy, r, r, c, **k)
def cylx(x0, x1, cy, cz, r, c, **k): return frustum('x', x0, x1, cy, cz, r, r, c, **k)
def cyly(y0, y1, cx, cz, r, c, **k): return frustum('y', y0, y1, cx, cz, r, r, c, **k)
def hexz(cx, cy, z0, z1, r, c, **k): return frustum('z', z0, z1, cx, cy, r, r, c, n=6, **k)


def save(name, body):
    open(D + name + '.wrl', 'w').write('#VRML V2.0 utf8\nGroup { children [\n' + body + '] }\n')


BRASS = (0.78, 0.62, 0.25); GOLD = (0.86, 0.70, 0.28); BLK = (0.07, 0.07, 0.08)
STEEL = (0.72, 0.73, 0.75); ALU = (0.60, 0.61, 0.63); PCB = (0.04, 0.18, 0.45); WHITE = (0.95, 0.95, 0.95)
LIT = (0.85, 0.95, 1.0)

FONT = {'0': (0x3E, 0x51, 0x49, 0x45, 0x3E), '1': (0x00, 0x42, 0x7F, 0x40, 0x00), '7': (0x01, 0x71, 0x09, 0x05, 0x03),
        '.': (0x00, 0x60, 0x60, 0x00, 0x00), 'S': (0x46, 0x49, 0x49, 0x49, 0x31), 'T': (0x01, 0x01, 0x7F, 0x01, 0x01),
        'E': (0x7F, 0x49, 0x49, 0x49, 0x41), 'R': (0x7F, 0x09, 0x19, 0x29, 0x46), 'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
        'M': (0x7F, 0x02, 0x0C, 0x02, 0x7F), 'H': (0x7F, 0x08, 0x08, 0x08, 0x7F), 'z': (0x44, 0x64, 0x54, 0x4C, 0x44),
        'I': (0x00, 0x41, 0x7F, 0x41, 0x00), 'G': (0x3E, 0x41, 0x49, 0x49, 0x7A), ' ': (0, 0, 0, 0, 0)}


def text(s, x, ytop, z, p):
    """Lit 5x7 text; p = pixel size in mm; x = left edge; ytop = top edge."""
    b = ''
    for ch in s:
        for col, bits in enumerate(FONT[ch]):
            run = None
            for row in range(8):                      # merge vertical runs into one box
                on = row < 7 and (bits >> row) & 1
                if on and run is None: run = row
                if not on and run is not None:
                    h = (row - run) * p
                    b += box(x + (col + 0.5) * p, ytop - run * p - h / 2, z, p, h, 0.08, LIT, emis=LIT)
                    run = None
        x += 6 * p
    return b


def lit(cx, cy, z, sx, sy): return box(cx, cy, z, sx, sy, 0.08, LIT, emis=LIT)


# ---------------- OLED module, QDtech MC242GX, on 11 mm standoffs. Origin = module centre ----------------
b = ''
for sx in (-34, 34):
    for sy in (-19.5, 19.5):
        b += hexz(sx, sy, 0, 11, 2.5, BRASS, sh=0.6) + cylz(sx, sy, 12.2, 13.5, 2.2, STEEL, sh=0.7)
b += box(0, 0, 11.6, 72, 43, 1.2, PCB)
b += box(0, 0, 13.6, 62.1, 38.8, 2.8, (0.20, 0.20, 0.22), sh=0.5)               # metal frame
b += box(0, 0.75, 15.02, 60.5, 37.0, 0.1, (0.03, 0.03, 0.04), sh=0.9, spec=0.6)  # glass
b += box(0, -20.0, 12.25, 22, 3.0, 0.15, (0.80, 0.50, 0.10))                    # flex tail
b += box(-33.5, 0, 9.75, 2.5, 10.2, 2.5, BLK)                                   # header body
z = 15.12
b += text('STEREO', -26.5, 15.2, z, 0.42)
b += lit(22.5, 13.7, z, 7.0, 0.3) + lit(22.5, 11.3, z, 7.0, 0.3) + lit(19.0, 12.5, z, 0.3, 2.7) + lit(26.0, 12.5, z, 0.3, 2.7)
b += lit(26.6, 12.5, z, 0.6, 1.3) + lit(21.8, 12.5, z, 4.6, 1.5)                 # battery gauge
b += text('101.7', -21.0, 9.6, z, 1.25) + text('MHz', 17.5, 3.6, z, 0.42)
b += text('SIG', -26.5, -7.2, z, 0.42)
b += lit(-2.0, -7.0, z, 30, 0.3) + lit(-2.0, -9.9, z, 30, 0.3) + lit(-17.0, -8.45, z, 0.3, 3.2) + lit(13.0, -8.45, z, 0.3, 3.2)
b += lit(-7.0, -8.45, z, 18.5, 1.5)
save('oled_mc242gx', b)

# ---------------- 3xAA holder with cells. Origin = body centre ----------------
b = box(0, 0, 1.0, 57.7, 46.5, 2.0, BLK)
b += box(-28.1, 0, 7.6, 1.5, 46.5, 15.2, BLK) + box(28.1, 0, 7.6, 1.5, 46.5, 15.2, BLK)
b += box(0, 22.5, 5.5, 57.7, 1.5, 11.0, BLK) + box(0, -22.5, 5.5, 57.7, 1.5, 11.0, BLK)
for y in (-7.75, 7.75):
    b += box(0, y, 4.0, 54.7, 1.2, 8.0, BLK)
for k, y in enumerate((-15.3, 0, 15.3)):
    d = 1 if k % 2 == 0 else -1                                   # cells alternate direction
    b += cylx(-24.5 * d, 16.0 * d, y, 9.0, 7.1, (0.10, 0.10, 0.11), sh=0.5)        # body
    b += cylx(16.0 * d, 23.5 * d, y, 9.0, 7.1, (0.80, 0.55, 0.12), sh=0.6)         # coloured band
    b += cylx(23.5 * d, 24.5 * d, y, 9.0, 7.0, STEEL, sh=0.8) + cylx(24.5 * d, 26.0 * d, y, 9.0, 2.7, STEEL, sh=0.8)
    b += cylx(-25.0 * d, -24.5 * d, y, 9.0, 6.8, STEEL, sh=0.8)
    b += cylx(-27.3 * d, -25.0 * d, y, 9.0, 3.2, STEEL, sh=0.8)                    # spring
save('holder_3xaa', b)

# ---------------- Visaton FRS 7 on the back (negative z; board is 1.6 thick). Origin = centre ----------------
z0 = -1.6
b = box(0, 0, z0 - 0.25, 66.5, 66.5, 0.5, (0.25, 0.25, 0.25))                     # gasket
b += box(0, 0, z0 - 1.0, 66.5, 66.5, 1.0, BLK, sh=0.4)                             # frame flange
b += frustum('z', z0 - 1.5, z0 - 12.0, 0, 0, 31.0, 24.0, BLK, sh=0.4)              # basket
b += cylz(0, 0, z0 - 26.5, z0 - 12.0, 30.0, (0.22, 0.22, 0.24), sh=0.3)            # magnet
b += cylz(0, 0, z0 - 30.4, z0 - 26.5, 26.0, STEEL, sh=0.7)                         # back plate
b += box(0, -31.0, z0 - 6.0, 14, 3.0, 4.0, (0.75, 0.65, 0.45))                     # terminal strip
b += box(-3.5, -32.0, z0 - 9.5, 2.8, 0.5, 5.0, STEEL) + box(3.5, -32.0, z0 - 9.5, 2.8, 0.5, 5.0, STEEL)
for sx in (-26.5, 26.5):
    for sy in (-26.5, 26.5):
        b += cylz(sx, sy, 0, 2.6, 3.4, BLK, sh=0.5) + hexz(sx, sy, z0 - 5.2, z0 - 2.0, 3.9, STEEL, sh=0.7)   # screw head, nut
save('speaker_fs66w', b)

# ---------------- SMA end-launch jack. Mating direction = model +Y, axis at board mid-plane ----------------
zc = -0.8
b = box(0, 0.8, zc, 6.5, 1.6, 6.5, GOLD, sh=0.8)
b += cyly(1.6, 3.6, 0, zc, 3.2, GOLD, sh=0.8)
for i in range(11):                                                # thread
    y = 3.6 + i * 0.75
    b += cyly(y, y + 0.4, 0, zc, 3.17, GOLD, sh=0.8) + cyly(y + 0.4, y + 0.75, 0, zc, 2.85, GOLD, sh=0.8)
b += cyly(11.85, 11.9, 0, zc, 2.1, WHITE)                          # PTFE face
for sx in (-2.55, 2.55):
    b += box(sx, -2.0, 0.48, 0.96, 4.0, 0.96, GOLD, sh=0.8) + box(sx, -2.0, -2.08, 0.96, 4.0, 0.96, GOLD, sh=0.8)
b += cyly(-3.9, 0, 0, 0.45, 0.45, GOLD, sh=0.8)
save('sma_edge', b)

# ---------------- PJ-342 jack. Body into +X from the board edge ----------------
b = box(6.0, 0, 2.5, 12.0, 6.0, 5.0, BLK, sh=0.4)
b += cylx(-2.0, 0, 0, 2.5, 2.5, STEEL, sh=0.8) + cylx(-2.05, -2.0, 0, 2.5, 1.8, (0.02, 0.02, 0.02))
save('pj342', b)

# ---------------- SS12D07 slide switch ----------------
b = box(0, 0, 2.35, 8.7, 4.4, 4.7, STEEL, sh=0.7) + box(0, 0, 4.75, 5.0, 2.2, 0.1, BLK)
b += box(1.0, 0, 6.7, 2.0, 2.0, 4.0, BLK)
save('ss12d07', b)

# ---------------- EC11 encoder with a 20 x 15.5 mm knob. Origin = body centre ----------------
b = box(0, 0, 3.25, 12.4, 12.0, 6.5, ALU, sh=0.6)
b += cylz(0, 0, 6.5, 8.5, 3.5, STEEL, sh=0.8) + cylz(0, 0, 8.5, 9.4, 3.0, STEEL, sh=0.8)
b += cylz(0, 0, 9.4, 24.2, 10.0, BLK, sh=0.6, spec=0.5)
b += frustum('z', 24.2, 24.9, 0, 0, 10.0, 9.3, BLK, sh=0.6, spec=0.5)
b += box(0, 7.6, 24.95, 1.0, 2.6, 0.1, WHITE, emis=(0.8, 0.8, 0.8))
save('ec11', b)
print(sorted(os.listdir(D)))
