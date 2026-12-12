"""Generate docs/hardware_block_diagram.svg and docs/firmware_block_diagram.svg."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs') + os.sep
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
INK, MUTED, LANE = '#1f2328', '#57606a', '#f6f8fa'
# tone -> (line / border colour, block fill)
TONE = {'blue': ('#0969da', '#ddf4ff'), 'green': ('#1a7f37', '#dafbe1'), 'purple': ('#8250df', '#fbefff'),
        'orange': ('#bc4c00', '#fff1e5'), 'amber': ('#9a6700', '#fff8c5'), 'pink': ('#bf3989', '#ffeff7'),
        'gray': ('#6e7781', '#ffffff')}
V33, VAMP = '#9a6700', '#cf222e'


class Svg:
    def __init__(self, w, h, title):
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                  f'font-family="{FONT}" role="img" aria-label="{title}">',
                  f'<title>{title}</title>', '<defs>']
        for name, (col, _) in TONE.items():
            self.o.append(f'<marker id="a-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                          f'orient="auto-start-reverse"><path d="M0,0.8 L10,5 L0,9.2 z" fill="{col}"/></marker>')
        self.o += ['</defs>', f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#ffffff" stroke="#d0d7de"/>']

    def lane(self, x, y, w, h, label, tone=None):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{LANE}" stroke="#d8dee4"/>')
        col = TONE[tone][0] if tone else MUTED
        if tone:
            self.o.append(f'<rect x="{x}" y="{y + 8}" width="4" height="{h - 16}" rx="2" fill="{col}"/>')
        self.o.append(f'<text x="{x + 14}" y="{y + 18}" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{col}">{label}</text>')

    def block(self, x, y, w, h, title, sub=(), tone='gray', key=False, tags=()):
        col, fill = TONE[tone]
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{col}" stroke-width="{2.2 if key else 1.3}"/>')
        sub = [sub] if isinstance(sub, str) else list(sub)
        ty = y + h / 2 - (len(sub) * 14) / 2 + 4.5
        self.o.append(f'<text x="{x + w / 2}" y="{ty:.1f}" text-anchor="middle" font-size="13.5" font-weight="600" fill="{INK}">{title}</text>')
        for i, t in enumerate(sub):
            self.o.append(f'<text x="{x + w / 2}" y="{ty + 15 + i * 14:.1f}" text-anchor="middle" font-size="11.5" fill="#424a53">{t}</text>')
        tx = x + 8
        for label, c in tags:
            tw = 7.0 * len(label) + 10
            self.pill(tx, y - 9, label, c, tw)
            tx += tw + 4

    def pill(self, x, y, label, col, w=None):
        w = w or 7.0 * len(label) + 10
        self.o.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="17" rx="8.5" fill="{col}"/>')
        self.o.append(f'<text x="{x + w / 2:.1f}" y="{y + 12.2}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">{label}</text>')

    def line(self, pts, tone, both=False, dash=False, arrow=True):
        col = TONE[tone][0]
        d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
        m = f' marker-end="url(#a-{tone})"' if arrow else ''
        if both: m += f' marker-start="url(#a-{tone})"'
        da = ' stroke-dasharray="5 4"' if dash else ''
        self.o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.9" stroke-linejoin="round"{da}{m}/>')

    def dot(self, x, y, tone):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{TONE[tone][0]}"/>')

    def label(self, x, y, t, tone=None, anchor='middle', size=11, bold=False, bg=True, col=None):
        col = col or (TONE[tone][0] if tone else MUTED)
        if bg:
            w = 6.1 * len(t) + 8
            bx = {'middle': x - w / 2, 'start': x - 4, 'end': x - w + 4}[anchor]
            self.o.append(f'<rect x="{bx:.1f}" y="{y - 11}" width="{w:.1f}" height="15" rx="3" fill="{LANE}"/>')
        fw = ' font-weight="600"' if bold else ''
        self.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{fw} fill="{col}">{t}</text>')

    def swatch(self, x, y, tone):
        col, fill = TONE[tone]
        self.o.append(f'<rect x="{x}" y="{y - 7}" width="22" height="14" rx="4" fill="{fill}" stroke="{col}" stroke-width="1.3"/>')

    def save(self, name):
        open(OUT + name, 'w').write('\n'.join(self.o) + '\n</svg>\n')


# =====================================================================================================
# Hardware.  blue = RF, green = audio, purple = digital control, orange = power
# =====================================================================================================
RFc, AU, CT, PW = 'blue', 'green', 'purple', 'orange'
s = Svg(960, 668, 'FM radio hardware block diagram')
s.lane(12, 12, 936, 236, 'RF AND AUDIO')
s.lane(12, 262, 936, 176, 'CONTROL', CT)
s.lane(12, 452, 936, 168, 'POWER', PW)

s.block(30, 96, 104, 64, 'Antenna', ['SMA, telescopic'], RFc)
s.block(168, 96, 156, 64, 'Input network', ['ESD diode · 56 nH · 1 nF'], RFc)
s.block(358, 82, 152, 92, 'Si4732-A10', ['FM + RDS receiver', '32.768 kHz crystal'], RFc, key=True, tags=[('3V3', V33)])
s.block(600, 44, 170, 64, 'LM4808', ['stereo headphone amp'], AU, tags=[('VAMP', VAMP)])
s.block(600, 160, 170, 64, 'TPA6211A1', ['class-AB speaker amp'], AU, tags=[('VAMP', VAMP)])
s.block(806, 44, 124, 64, 'Headphone jack', ['3.5 mm, with switch'], AU)
s.block(806, 160, 124, 64, 'Speaker', ['66 mm, 4 Ω'], AU)
s.line([(134, 128), (168, 128)], RFc)
s.line([(324, 128), (358, 128)], RFc)
s.line([(510, 108), (536, 108), (536, 76), (600, 76)], AU)
s.line([(510, 148), (536, 148), (536, 180), (600, 180)], AU)
s.label(568, 70, 'L / R', AU)
s.label(568, 174, 'L + R', AU)
s.line([(770, 76), (806, 76)], AU)
s.line([(770, 192), (806, 192)], AU)

s.block(322, 300, 278, 100, 'STM32G030C8T6', ['Cortex-M0+ · 64 KB flash', 'internal 16 MHz oscillator'], CT, key=True, tags=[('3V3', V33)])
s.block(30, 292, 212, 50, 'TUNING encoder', ['turn: 200 kHz steps · push: seek'], CT)
s.block(30, 366, 212, 50, 'VOLUME encoder', ['turn: 0–63 · push: mute'], CT)
s.block(680, 292, 250, 50, 'OLED display', ['2.42 in · SSD1309 · plug-in module'], CT, tags=[('3V3', V33)])
s.block(680, 366, 250, 50, 'SWD header', ['ST-LINK programming'], CT)
s.line([(242, 317), (322, 317)], CT)
s.line([(242, 391), (322, 391)], CT)
s.line([(600, 317), (680, 317)], CT)
s.label(640, 311, 'I2C2', CT)
s.line([(680, 391), (600, 391)], CT, both=True)
s.line([(434, 300), (434, 174)], CT, both=True)
s.label(426, 242, 'I2C1 · reset · int', CT, anchor='end')
s.line([(562, 300), (562, 206), (600, 206)], CT)
s.label(570, 242, 'shutdown', CT, anchor='start')
s.line([(930, 76), (940, 76), (940, 255), (588, 255), (588, 300)], CT)
s.label(800, 251, 'plug detect', CT)

s.block(30, 506, 96, 56, '3 × AA', ['3.0–4.8 V'], PW)
s.block(156, 506, 118, 56, 'Power switch', (), PW)
s.block(304, 506, 150, 56, 'P-FET', ['reverse-battery guard'], PW)
s.line([(126, 534), (156, 534)], PW)
s.line([(274, 534), (304, 534)], PW)
s.line([(454, 534), (500, 534)], PW, arrow=False)
s.dot(500, 534, PW)
s.label(478, 526, 'VBAT', PW, bold=True)
s.block(548, 474, 168, 50, 'TPS7A2033', ['low-noise 3.3 V LDO'], PW)
s.block(548, 548, 168, 50, 'LC filter', ['10 µH + 220 µF'], PW)
s.line([(500, 534), (500, 499), (548, 499)], PW)
s.line([(500, 534), (500, 573), (548, 573)], PW)
s.line([(716, 499), (748, 499)], PW)
s.line([(716, 573), (748, 573)], PW)
s.pill(752, 490.5, '3V3', V33)
s.pill(752, 564.5, 'VAMP', VAMP)
s.label(792, 503, 'MCU, receiver, OLED', anchor='start', bg=False)
s.label(800, 577, 'both audio amps', anchor='start', bg=False)
s.line([(500, 499), (500, 400)], PW, dash=True)
s.label(508, 426, 'battery sense (÷2 → ADC)', PW, anchor='start')

y = 646
x = 30
for tone, name, step in ((RFc, 'RF', 78), (AU, 'audio', 96), (CT, 'digital control', 150), (PW, 'power', 104)):
    s.swatch(x, y, tone)
    s.line([(x + 28, y), (x + 54, y)], tone)
    s.label(x + 61, y + 4, name, anchor='start', bg=False, col=INK)
    x += 54 + step
s.pill(x, y - 8.5, '3V3', V33); s.pill(x + 40, y - 8.5, 'VAMP', VAMP)
s.label(x + 92, y + 4, 'supply rail feeding a block', anchor='start', bg=False, col=INK)
s.save('hardware_block_diagram.svg')

# =====================================================================================================
# Firmware.  One colour per path: input, radio, display, settings, board
# =====================================================================================================
IN, RA, DI, SE, BO = 'purple', 'blue', 'green', 'amber', 'pink'
f = Svg(960, 626, 'FM radio firmware block diagram')
f.lane(12, 12, 936, 172, 'APPLICATION · main.c')
f.lane(12, 198, 936, 132, 'MODULES')
f.lane(12, 344, 936, 92, 'CUBE HAL')
f.lane(12, 450, 936, 102, 'HARDWARE')

f.label(480, 52, 'One main loop: each task runs on its own interval', size=13.5, bold=True, bg=False, col=INK)
tasks = [('Tune and seek', 'TUNING knob and push', IN), ('Volume and mute', 'VOLUME knob and push', IN),
         ('Signal quality', 'RSSI, SNR, stereo · 300 ms', RA), ('RDS', 'station name, text · 40 ms', RA),
         ('Battery gauge', 'every 2 s', BO), ('Audio routing', 'amp off on retune, mute, plug', BO),
         ('Save settings', '3 s after the last change', SE), ('Redraw screen', 'every 50 ms', DI)]
for i, (t, sub, tone) in enumerate(tasks):
    f.block(32 + (i % 4) * 226, 68 + (i // 4) * 54, 208, 44, t, [sub], tone)

cols = [32, 216, 400, 584, 768]
W = 160
tones = [IN, RA, DI, SE, BO]
mods = [('input.c', ['encoders and buttons', 'quadrature decode', '20 ms debounce, long press']),
        ('si4732.c', ['Si4732 driver', 'tune, seek, signal quality', 'RDS name and text decode']),
        ('ssd1309.c', ['display driver', 'frame buffer, 5×7 font', 'sends only changed bytes']),
        ('settings.c', ['settings store', 'frequency and volume', 'append log, rare erases']),
        ('board.c', ['board support', 'clocks, pins, battery volts', 'amp enable, plug detect'])]
hal = [('SysTick · GPIO', '1 kHz sampling'), ('I2C1', '100 kHz'), ('I2C2', '400 kHz'), ('FLASH', 'program · erase'), ('ADC · GPIO', '')]
hw = [('Encoders', ['TUNING · VOLUME']), ('Si4732-A10', ['FM + RDS receiver']), ('SSD1309 OLED', ['128 × 64']),
      ('Flash page 31', ['last 2 KB of 64 KB']), ('Board signals', ['battery ÷2, amp shutdown', 'jack switch'])]
dirs = ['up', 'both', 'down', 'both', 'both']
for x, tone, (t, sub), (ht, hs), (wt, ws), d in zip(cols, tones, mods, hal, hw, dirs):
    f.block(x, 224, W, 92, t, sub, tone, key=True)
    f.block(x, 368, W, 54, ht, [hs] if hs else [], tone)
    f.block(x, 476, W, 62, wt, ws, tone)
    cx = x + W / 2
    for (y0, y1) in ((184, 224), (316, 368), (422, 476)):
        if d == 'up':
            f.line([(cx, y1), (cx, y0)], tone)
        elif d == 'down':
            f.line([(cx, y0), (cx, y1)], tone)
        else:
            f.line([(cx, y0), (cx, y1)], tone, both=True)

y = 578
x = 30
for tone, name, step in ((IN, 'input', 76), (RA, 'radio', 74), (DI, 'display', 86), (SE, 'settings', 92), (BO, 'board', 0)):
    f.swatch(x, y, tone)
    f.label(x + 29, y + 4, name, anchor='start', bg=False, col=INK)
    x += 29 + step
f.label(30, 606, 'Arrows show the direction data flows. Each task is colored by the path it mainly uses. HAL is the STM32Cube library. '
        'Firmware uses 14 KB of the 62 KB available.', anchor='start', size=11, bg=False)
f.save('firmware_block_diagram.svg')
print('written', sorted(n for n in os.listdir(OUT) if n.endswith('.svg')))
