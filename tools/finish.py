import pcbnew,os,shutil
P=os.path.expanduser('~/KiCad/fm_radio/'); shutil.copy('pcb_routed.bak',P+'fm_radio.kicad_pcb')
b=pcbnew.LoadBoard(P+'fm_radio.kicad_pcb'); mm=pcbnew.FromMM; OX=OY=50
def V(x,y): return pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
FPS={f.GetReference():f for f in b.GetFootprints()}
def pp(ref,num):
    for p in FPS[ref].Pads():
        if p.GetNumber()==str(num): q=p.GetPosition(); return (pcbnew.ToMM(q.x)-OX,pcbnew.ToMM(q.y)-OY)
def text(s,x,y,h=1.0,layer=pcbnew.F_SilkS,just='c',bold=False,ang=0):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(max(0.12,h*0.15)))
    t.SetHorizJustify({'c':pcbnew.GR_TEXT_H_ALIGN_CENTER,'l':pcbnew.GR_TEXT_H_ALIGN_LEFT,'r':pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just]); t.SetBold(bold)
    if layer in (pcbnew.B_SilkS,pcbnew.B_Fab): t.SetMirrored(True)
    if ang: t.SetTextAngleDegrees(ang)
    b.Add(t); return t
def line(x1,y1,x2,y2,layer=pcbnew.F_SilkS,w=0.15):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def dot(x,y,r=0.3,layer=pcbnew.F_SilkS):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(V(x,y)); s.SetEnd(V(x+r/2,y)); s.SetLayer(layer); s.SetWidth(mm(r)); b.Add(s)
def model(ref,name,off=(0,0,0)):
    fp=FPS[ref]; ms=fp.Models(); ms.clear(); m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/3d/%s.wrl'%name; m.m_Offset=pcbnew.VECTOR3D(*off); ms.push_back(m)
# OLED module outline footprint
fp=pcbnew.FootprintLoad(P+'fm_radio.pretty','OLED_Module_MC242GX'); fp.SetReference('DS1'); fp.SetValue('OLED 2.42in SSD1309 (plug-in)'); fp.SetFPID(pcbnew.LIB_ID('fm_radio','OLED_Module_MC242GX')); b.Add(fp); fp.SetPosition(V(108,27.5)); fp.Reference().SetVisible(False); FPS['DS1']=fp
model('DS1','oled_mc242gx'); model('BT1','holder_3xaa'); model('LS1','speaker_fs66w'); model('J1','sma_edge'); model('J2','pj342'); model('SW1','ss12d07')
model('SW2','ec11',(7.5,-2.5,0)); model('SW3','ec11',(7.5,-2.5,0))
# schematic parity: descriptions and no-connect nets from the netlist
import re
net=open(P+'fm_radio.net').read()
for blk in re.split(r'\(comp\s+\(ref',net.split('(libparts')[0])[1:]:
    ref=re.match(r'\s*"([^"]+)"',blk).group(1); d=re.search(r'\(description "([^"]*)"',blk)
    if d and ref in FPS:
        try: FPS[ref].SetLibDescription(d.group(1))
        except Exception: pass
        for fld in FPS[ref].GetFields():
            if fld.GetName()=='Description': fld.SetText(d.group(1)); fld.SetVisible(False)
    ds=re.search(r'\(datasheet "([^"]*)"',blk)
    if ds and ref in FPS:
        for fld in FPS[ref].GetFields():
            if fld.GetName()=='Datasheet': fld.SetText(ds.group(1)); fld.SetVisible(False)
for blk in re.split(r'\(net\s+\(code',net[net.find('(nets'):])[1:]:
    name=re.search(r'\(name "([^"]+)"',blk).group(1)
    if not name.startswith('unconnected'): continue
    ni=pcbnew.NETINFO_ITEM(b,name); b.Add(ni)
    for r,pn in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',blk):
        for pad in FPS[r].Pads():
            if pad.GetNumber()==pn: pad.SetNet(ni)
# reference tidy-up
FPS['J2'].Reference().SetLayer(pcbnew.F_Fab); FPS['J3'].Reference().SetLayer(pcbnew.F_Fab); FPS['U4'].Reference().SetPosition(V(84.6,46.2)); FPS['BT1'].Reference().SetVisible(False); FPS['J5'].Reference().SetLayer(pcbnew.B_Fab)
# ---- front panel legends ----
text('FM STEREO RECEIVER',38,88.2,2.0,bold=True); text('88 - 108 MHz   RDS',38,91.6,1.2)
text('REV A',9,95.6,0.8,just='l'); text('Designed by Claude Fable 5.2',9,97.2,0.8,just='l')
text('ANT',21.5,1.9,1.2,just='l',bold=True); text('SMA 50R',21.5,3.5,0.8,just='l')
line(8.2,1.5,8.2,24.0); line(8.2,24.0,37.9,24.0); line(37.9,24.0,37.9,1.5); text('FM RECEIVER',36.9,2.3,0.9,just='r')
text('VOLUME',95,62.6,1.5,bold=True); text('PUSH: MUTE',95,64.9,0.9)
text('TUNING',128,62.6,1.5,bold=True); text('PUSH: SEEK',128,64.9,0.9)
p1=pp('SW1',1); p3=pp('SW1',3)
text('POWER',143.5,50.8,1.2,bold=True); text('ON',147.6,p1[1],0.9); text('OFF',147.7,p3[1],0.9)
text('PHONES',143.6,75.9,1.2,bold=True)
text('AUDIO OUT',110,84.0,0.9,just='l')
j1=pp('J3',1); text('SWD',88,90.3,1.2,bold=True); text('1',j1[0]-2.6,j1[1],0.9); dot(j1[0]-1.75,j1[1]-1.1,0.3)
for n,lab in ((1,'GND'),(2,'VCC'),(3,'SCL'),(4,'SDA')):
    q=pp('J4',n); text(lab,71.4,q[1],0.8,just='r')
text('OLED',71.4,20.6,0.9,just='r',bold=True); text('CHECK PIN ORDER',71.4,35.0,0.8,just='r'); text('OF YOUR MODULE',71.4,36.4,0.8,just='r')
text('2.42in SSD1309 OLED on 11 mm standoffs',108,4.2,0.8)
# ---- back side ----
B=pcbnew.B_SilkS
text('3 x AA',108,54.0,1.5,B,bold=True); bp=pp('BT1',1); bn=pp('BT1',2); text('+',bp[0]+3.2,bp[1],1.6,B,bold=True); text('-',bn[0]+3.2,bn[1],1.6,B,bold=True)
text('SPKR',77.5,62.2,1.0,B,bold=True); text('SPEAKER FS66W04100-H31  4R',38,90.5,1.0,B); text('4 x M4',38,92.4,0.8,B)
text('fm_radio REV A',120,96.5,1.0,B)
C=pcbnew.Cmts_User
for (x1,y1,x2,y2) in ((2.5,2.5,147.5,2.5),(147.5,2.5,147.5,97.5),(147.5,97.5,2.5,97.5),(2.5,97.5,2.5,2.5)): line(x1,y1,x2,y2,C,0.1)
text('Back cover keep-out: 2.5 mm wall band along the edge; 4 x M3 corner holes; inner depth 34 mm min (speaker 31 mm)',75,99.0,0.8,C)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(P+'fm_radio.kicad_pcb',b); print('saved', 'SW1 pin1',p1,'J3 pin1',j1)
