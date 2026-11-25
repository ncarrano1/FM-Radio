import pcbnew,re,os,math,sys
P=os.path.expanduser('~/KiCad/fm_radio/'); SYS='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
OX,OY=50,50
mm=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
# fresh board
b=pcbnew.CreateEmptyBoard(); pcbnew.SaveBoard(P+'fm_radio.kicad_pcb',b); b=pcbnew.LoadBoard(P+'fm_radio.kicad_pcb')
NS=b.GetDesignSettings().m_NetSettings
CLS={'Power':(0.4,0.2,0.8,0.4),'Power_FP':(0.3,0.2,0.8,0.4),'RF':(1.1,0.2,0.6,0.3),'RF_IN':(0.5,0.2,0.6,0.3)}
dn=NS.GetDefaultNetclass(); dn.SetTrackWidth(mm(0.25)); dn.SetClearance(mm(0.2)); dn.SetViaDiameter(mm(0.6)); dn.SetViaDrill(mm(0.3))
for n,(w,cl,vd,vdr) in CLS.items():
    nc=pcbnew.NETCLASS(n); nc.SetTrackWidth(mm(w)); nc.SetClearance(mm(cl)); nc.SetViaDiameter(mm(vd)); nc.SetViaDrill(mm(vdr)); NS.SetNetclass(n,nc)
for n in ['VBAT','VAMP','VDD_RF','VOLED','/BAT_RAW','/BAT_SW','/SPK_P','/SPK_N']: NS.SetNetclassPatternAssignment(n,'Power')
for n in ['GND','+3V3']: NS.SetNetclassPatternAssignment(n,'Power_FP')
NS.SetNetclassPatternAssignment('/RF_ANT','RF'); NS.SetNetclassPatternAssignment('/FMI','RF_IN')
net=open(P+'fm_radio.net').read()
comps={}
for blk in re.split(r'\(comp\s+\(ref',net.split('(libparts')[0])[1:]:
    ref=re.match(r'\s*"([^"]+)"',blk).group(1)
    comps[ref]=dict(value=re.search(r'\(value "([^"]*)"',blk).group(1),fp=re.search(r'\(footprint "([^"]*)"',blk).group(1),
      lcsc=re.search(r'\(name "LCSC"\)\s*"([^"]*)"',blk),
      ts=re.search(r'\(tstamps "([^"]+)"',blk).group(1))
padnet={}
for blk in re.split(r'\(net\s+\(code',net[net.find('(nets'):])[1:]:
    name=re.search(r'\(name "([^"]+)"',blk).group(1)
    for r,p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',blk): padnet[(r,p)]=name
NETS={}
def getnet(n):
    if n not in NETS:
        ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); NETS[n]=ni
    return NETS[n]
FPS={}
def load(lib,name):
    d=(P+'fm_radio.pretty') if lib=='fm_radio' else SYS+lib+'.pretty'
    return pcbnew.FootprintLoad(d,name)
for ref,c in comps.items():
    lib,name=c['fp'].split(':'); fp=load(lib,name); fp.SetReference(ref); fp.SetValue(c['value']); fp.SetFPID(pcbnew.LIB_ID(lib,name))
    fp.SetPath(pcbnew.KIID_PATH('/'+c['ts']))
    if c['lcsc']:
        try: fp.SetField('LCSC',c['lcsc'].group(1))
        except Exception as e: pass
    b.Add(fp); FPS[ref]=fp
    for pad in fp.Pads():
        n=padnet.get((ref,pad.GetNumber()))
        if n and not n.startswith('unconnected'): pad.SetNet(getnet(n))
def padpos(ref,num):
    for p in FPS[ref].Pads():
        if p.GetNumber()==str(num): 
            q=p.GetPosition(); return (pcbnew.ToMM(q.x)-OX,pcbnew.ToMM(q.y)-OY)
def place(ref,x,y,rot=0,back=False,near=None,axis=None,center=None):
    fp=FPS[ref]; fp.SetPosition(V(x,y))
    if back: fp.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    if axis:
        best=None
        for r in ((0,180) if axis=='h' else (90,270)):
            fp.SetOrientationDegrees(r); px,py=padpos(ref,1); d=math.hypot(px-near[0],py-near[1])
            if best is None or d<best[0]: best=(d,r)
        rot=best[1]
    fp.SetOrientationDegrees(rot)
    if center:   # shift so midpoint of pads named center is at x,y
        ps=[p.GetPosition() for p in fp.Pads() if p.GetNumber()==center]
        cx=sum(q.x for q in ps)/len(ps); cy=sum(q.y for q in ps)/len(ps)
        fp.Move(pcbnew.VECTOR2I(int(V(x,y).x-cx),int(V(x,y).y-cy)))
exec(open('placement.py').read())
# extra mechanical footprints
def mech(lib,name,ref,x,y):
    fp=load(lib,name); fp.SetReference(ref); fp.SetValue(name); fp.SetFPID(pcbnew.LIB_ID(lib,name)); b.Add(fp); fp.SetPosition(V(x,y))
    fp.SetAttributes(fp.GetAttributes()|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); fp.Reference().SetVisible(False); FPS[ref]=fp; return fp
for i,(x,y) in enumerate(OLED_HOLES): mech('MountingHole','MountingHole_2.7mm_M2.5','H%d'%(i+1),x,y)
for i,(x,y) in enumerate(CORNER_HOLES): mech('MountingHole','MountingHole_3.2mm_M3','H%d'%(i+5),x,y)
mech('fm_radio','Speaker_FS66W_Grille_Mount','LS1',*SPK)
# outline with rounded corners
def edge(item): item.SetLayer(pcbnew.Edge_Cuts); item.SetWidth(mm(0.1)); b.Add(item)
R=3
for (x1,y1,x2,y2) in ((R,0,BW-R,0),(BW,R,BW,BH-R),(BW-R,BH,R,BH),(0,BH-R,0,R)):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); edge(s)
for (cx,cy,sx,sy,ex,ey) in ((R,R,0,R,R,0),(BW-R,R,BW-R,0,BW,R),(BW-R,BH-R,BW,BH-R,BW-R,BH),(R,BH-R,R,BH,0,BH-R)):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetCenter(V(cx,cy)); s.SetStart(V(sx,sy)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90,pcbnew.DEGREES_T)); edge(s)
ds=b.GetDesignSettings(); ds.SetAuxOrigin(V(0,BH))
# ---- text housekeeping ----
SILKREF=('U','J','SW','BT')
for ref,fp in FPS.items():
    back=fp.GetLayer()==pcbnew.B_Cu
    for f in fp.GetFields():
        if f.GetName()=='LCSC': f.SetVisible(False)
    r=fp.Reference(); r.SetTextSize(pcbnew.VECTOR2I(mm(0.8),mm(0.8))); r.SetTextThickness(mm(0.12))
    if not ref.startswith(SILKREF): r.SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
# ---- geometry helpers ----
def tomm(p): return (pcbnew.ToMM(p.x)-OX,pcbnew.ToMM(p.y)-OY)
PADS=[];HOLES=[]
for ref,fp in FPS.items():
    for p in fp.Pads():
        bb=p.GetBoundingBox(); x1,y1=tomm(pcbnew.VECTOR2I(bb.GetLeft(),bb.GetTop())); x2,y2=tomm(pcbnew.VECTOR2I(bb.GetRight(),bb.GetBottom()))
        th=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        PADS.append(dict(ref=ref,num=p.GetNumber(),net=p.GetNetname(),r=(x1,y1,x2,y2),top=p.IsOnLayer(pcbnew.F_Cu),bot=p.IsOnLayer(pcbnew.B_Cu),smd=not th,pad=p,c=tomm(p.GetPosition()),fc=tomm(fp.GetPosition())))
        if th: HOLES.append((*tomm(p.GetPosition()),pcbnew.ToMM(p.GetDrillSize().x)/2))
def drect(px,py,r): 
    dx=max(r[0]-px,0,px-r[2]); dy=max(r[1]-py,0,py-r[3]); return math.hypot(dx,dy)
def dseg(px,py,a,c):
    vx,vy=c[0]-a[0],c[1]-a[1]; L=vx*vx+vy*vy; t=max(0,min(1,((px-a[0])*vx+(py-a[1])*vy)/L)) if L else 0
    return math.hypot(px-a[0]-t*vx,py-a[1]-t*vy)
VIAS=[]; SEGS=[]   # SEGS: (a,b,halfwidth,net)
GND=getnet('GND')
def ok(x,y,net='GND',r=0.4):
    if not (1.0<x<BW-1.0 and 1.0<y<BH-1.0): return False
    for p in PADS:
        if p['net']!=net and (p['top'] or p['bot']) and drect(x,y,p['r'])<r+0.22: return False
    for hx,hy,hr in HOLES:
        if 0<math.hypot(x-hx,y-hy)<hr+r+0.35: return False
    for vx,vy in VIAS:
        if math.hypot(x-vx,y-vy)<0.95: return False
    for a,c,hw,n in SEGS:
        if n!=net and dseg(x,y,a,c)<hw+r+0.22: return False
    return True
def track(a,c,w,netname,layer=pcbnew.F_Cu,lock=True):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(getnet(netname)); t.SetLocked(lock); b.Add(t); SEGS.append((a,c,w/2,netname))
def via(x,y,netname='GND',d=0.8,dr=0.4):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y))
    try: v.SetWidth(pcbnew.F_Cu,mm(d))
    except Exception: v.SetWidth(mm(d))
    v.SetDrill(mm(dr)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(getnet(netname)); v.SetLocked(True); b.Add(v); VIAS.append((x,y))
# ---- RF coplanar trace (hand routed, net class RF 1.1 mm) ----
ra=padpos('J1',1); rl=padpos('L1',1); rd=padpos('D1',1); rc=padpos('C15',1)
track(ra,(ra[0],6.0),1.1,'/RF_ANT'); track((ra[0],6.0),rl,1.1,'/RF_ANT'); track((ra[0],6.0),rd,1.1,'/RF_ANT'); track((ra[0],6.0),rc,1.1,'/RF_ANT')
print('RF pads',ra,rl,rd,rc)
# ---- GND via at every top-side SMD GND pad ----
fail=[]
for p in PADS:
    if p['net']!='GND' or not p['smd'] or not p['top']: continue
    cx,cy=p['c']; x1,y1,x2,y2=p['r']; hw,hh=(x2-x1)/2,(y2-y1)/2
    if p['ref']=='U4' and p['num']=='9':
        via(cx,cy-0.47,d=0.8,dr=0.4); via(cx,cy+0.47+0.48,d=0.8,dr=0.4) if False else via(cx,cy+0.47); continue
    ox,oy=cx-p['fc'][0],cy-p['fc'][1]; n=math.hypot(ox,oy) or 1; ox,oy=ox/n,oy/n
    dirs=sorted([(1,0),(-1,0),(0,1),(0,-1),(.7071,.7071),(-.7071,.7071),(.7071,-.7071),(-.7071,-.7071)],key=lambda d:-(d[0]*ox+d[1]*oy))
    done=False
    for extra in (0.3,0.6,1.0,1.5):
        for dx,dy in dirs:
            ext=min(hw/abs(dx) if dx else 1e9, hh/abs(dy) if dy else 1e9)
            x=round(cx+dx*(ext+0.4+extra),3); y=round(cy+dy*(ext+0.4+extra),3)
            if ok(x,y):
                via(x,y); track((cx,cy),(x,y),0.3,'GND'); done=True; break
        if done: break
    if not done: fail.append((p['ref'],p['num']))
print('GND vias',len(VIAS),'failed',fail)
# ---- via fence along the RF line ----
nf=0
for x,y in ((18.4,4.2),(20.8,4.2),(23.0,4.4),(17.0,7.8),(19.4,7.8),(12.2,8.2),(15.9,8.9),(10.0,8.0)):
    if ok(x,y): via(x,y); nf+=1
print('fence vias',nf)
# ---- GND zones, solid connection, both layers ----
for layer in (pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(GND); o=z.Outline(); o.NewOutline()
    for x,y in ((0,0),(BW,0),(BW,BH),(0,BH)): o.Append(V(x,y).x,V(x,y).y)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName('GND_'+b.GetLayerName(layer)); b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(P+'fm_radio.kicad_pcb',b)
if '--dsn' in sys.argv:
    print('dsn',pcbnew.ExportSpecctraDSN(b,P+'fm_radio.dsn'))
print('footprints',len(b.GetFootprints()),'nets',len(NETS))
for r,n in (('U1',6),('U1',1),('U1',14),('U2',1),('U2',6),('J4',1),('J4',4),('BT1',1),('BT1',2),('J2',3),('J1',1),('SW2','A'),('J3',1)): print(r,n,[round(v,2) for v in padpos(r,n)])
