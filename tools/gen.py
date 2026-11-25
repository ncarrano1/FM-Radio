import re,uuid,json,sys
import lab
SRC='sch_labels_v1.bak'; OUT=lab.P
PWRLIB='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym'
U=2.54
s=open(SRC).read()
k=s.find('(lib_symbols'); libblk=lab.blk(s,k); head=s[:k]; rest=s[k+len(libblk):]
# --- PJ-342 pin relocation (pins to the left side) ---
NEWPJ={'3':6.35,'4':3.81,'7':1.27,'6':-1.27,'2':-3.81,'5':-6.35}
def fixpj(t,name):
    i=t.find('(symbol "%s"'%name); b=lab.blk(t,i); nb=b
    for m in list(re.finditer(r'\(pin \w+ \w+\s*\(at [-\d.]+ [-\d.]+ [-\d.]+\)',b)):
        pb=lab.blk(b,m.start()); nu=re.search(r'\(number "([^"]*)"',pb).group(1)
        npb=re.sub(r'\(at [-\d.]+ [-\d.]+ [-\d.]+\)','(at -10.16 %g 0)'%NEWPJ[nu],pb,count=1)
        nb=nb.replace(pb,npb)
    return t.replace(b,nb)
libblk=fixpj(libblk,'fm_radio:PJ-342')
symf='fm_radio.kicad_sym'
_t=fixpj(open(symf).read(),'PJ-342'); open(symf,'w').write(_t)
# --- add power symbols to lib ---
pl=open(PWRLIB).read()
for n in ['GND','+3V3','VCC']:
    if '(symbol "power:%s"'%n in libblk: continue
    b=lab.blk(pl,pl.find('(symbol "%s"'%n)).replace('(symbol "%s"'%n,'(symbol "power:%s"'%n,1)
    libblk=libblk[:-1].rstrip()+'\n\t\t'+b+'\n\t)'
head=head.replace('(paper "A2")','(paper "A2")\n\t(title_block\n\t\t(title "FM Radio: Si4732 + STM32G030")\n\t\t(date "2026-11-25")\n\t\t(rev "A")\n\t\t(comment 1 "Designed by Claude Fable 5.2")\n\t)') if 'title_block' not in head else head
full=head+libblk
LP={}
def libpins(lid):
    if lid not in LP: LP[lid]=lab.libpins(full,lid)
    return LP[lid]
# --- existing instances ---
INST={}
for m in re.finditer(r'\(symbol\s+\(lib_id "([^"]+)"\)',rest):
    b=lab.blk(rest,m.start()); ref=re.search(r'\(property "Reference" "([^"]+)"',b).group(1)
    INST[ref]=[m.group(1),b]
PL={}   # ref -> (lid,x,y,rot,mir)
items=[]; wires=[]; pinpts=[]
def tf(px,py,rot,mir):
    if mir=='y': px=-px
    return {0:(px,-py),90:(-py,-px),180:(-px,py),270:(py,px)}[rot]
def r2(v): return round(v+0.0,2)
def place(ref,gx,gy,rot=0,mir=None,rp=None,vp=None):
    lid=INST[ref][0]; PL[ref]=(lid,gx*U,gy*U,rot,mir,rp,vp)
def pin(ref,num):
    lid,x,y,rot,mir,_,_=PL[ref]; p=libpins(lid)
    num=str(num)
    if num not in p: num=[k for k,v in p.items() if v[3]==num][0]
    dx,dy=tf(p[num][0],p[num][1],rot,mir); return (r2((x+dx)/U),r2((y+dy)/U))
VERT_NATIVE=('Device:R_US','Device:C','Device:C_Polarized','Device:L','Device:FerriteBead')
def V(ref,x,top,flip=False):
    lid=INST[ref][0]
    rot=(180 if flip else 0) if lid in VERT_NATIVE else (90 if flip else 270)
    place(ref,x,top+1.5,rot)
def H(ref,left,y,flip=False):
    lid=INST[ref][0]
    rot=(270 if flip else 90) if lid in VERT_NATIVE else (180 if flip else 0)
    place(ref,left+1.5,y,rot)
def W(*pts):
    for a,b in zip(pts,pts[1:]):
        assert a[0]==b[0] or a[1]==b[1],(a,b)
        if a!=b: wires.append((a,b))
PW=[0]
def psym(lid,val,pt,rot=0):
    PW[0]+=1; items.append(('pwr',lid,val,pt,rot,'#PWR%03d'%PW[0]))
def gnd(pt,d=1):
    e=(pt[0],pt[1]+d); W(pt,e); psym('power:GND','GND',e)
def pwr(name,pt,d=1):
    e=(pt[0],pt[1]-d); W(pt,e); psym('power:+3V3' if name=='+3V3' else 'power:VCC',name,e)
def L(name,pt,dx=0):
    e=(pt[0]+dx,pt[1]); W(pt,e); items.append(('label',name,e,180 if dx<0 else 0))
def NC(ref,num): items.append(('nc',pin(ref,num)))
def T(txt,gx,gy,h=1.6,bold=False): items.append(('text',txt,(gx,gy),h,bold))
OVR={}
exec(open('design.py').read())
# ---------- emit ----------
out=[]
def prop(name,val,x,y,ang,just,hide=False):
    return f'\t\t(property "{name}" "{val}"\n\t\t\t(at {r2(x)} {r2(y)} {ang})\n'+('\t\t\t(hide yes)\n' if hide else '')+f'\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'+(f'\t\t\t\t(justify {just})\n' if just else '')+'\t\t\t)\n\t\t)\n'
allpins=[]
for ref,(lid,x,y,rot,mir,rp,vp) in PL.items():
    b=INST[ref][1]
    b=re.sub(r'\(at [-\d.]+ [-\d.]+ [-\d.]+\)',f'(at {r2(x)} {r2(y)} {rot})'+(f'\n\t\t(mirror {mir})' if mir else ''),b,count=1)
    val=re.search(r'\(property "Value" "([^"]*)"',b).group(1)
    two=lid in VERT_NATIVE or lid in('Device:D_TVS','Device:Crystal')
    vertical = two and ((lid in VERT_NATIVE) == (rot in (0,180)))
    fa = 0 if rot in (0,180) else 90
    if rp is None:
        if two and vertical: rp=(1.0,-0.5,'left'); vp=(1.0,0.5,'left')
        elif two and lid in('Device:C','Device:C_Polarized','Device:Crystal'): rp=(0,-2.1,None); vp=(0,-1.45,None)
        elif two: rp=(0,-1.45,None); vp=(0,-0.85,None)
        else: rp=(0,-3,None); vp=(0,3,None)
    if ref in OVR: rp,vp=OVR[ref]
    for nm,v,pp in (('Reference',ref,rp),('Value',val,vp)):
        i=b.find('(property "%s"'%nm); pb=lab.blk(b,i)
        j=pp[2]
        b=b.replace('\t\t'+pb+'\n',prop(nm,v,x+pp[0]*U,y+pp[1]*U,fa,j,ref[0]=='#'),1) if ('\t\t'+pb+'\n') in b else b.replace(pb,prop(nm,v,x+pp[0]*U,y+pp[1]*U,fa,j,ref[0]=='#').strip(),1)
    out.append('\t'+b+'\n')
    for num in libpins(lid): allpins.append(pin(ref,num))
PATH=re.search(r'\(path "(/[0-9a-f-]+)"',rest).group(1)
for it in items:
    if it[0]=='pwr':
        _,lid,val,pt,rot,ref=it; x,y=pt[0]*U,pt[1]*U; allpins.append(pt)
        vy = y+3.3 if lid=='power:GND' else y-3.6
        out.append(f'\t(symbol\n\t\t(lib_id "{lid}")\n\t\t(at {r2(x)} {r2(y)} {rot})\n\t\t(unit 1)\n\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(in_pos_files yes)\n\t\t(dnp no)\n\t\t(uuid "{uuid.uuid4()}")\n'+prop('Reference',ref,x,y,0,None,True)+prop('Value',val,x,vy,0,None,lid in('power:GND','power:PWR_FLAG'))+prop('Footprint','',x,y,0,None,True)+prop('Datasheet','',x,y,0,None,True)+prop('Description','Power symbol',x,y,0,None,True)+f'\t\t(pin "1"\n\t\t\t(uuid "{uuid.uuid4()}")\n\t\t)\n\t\t(instances\n\t\t\t(project "fm_radio"\n\t\t\t\t(path "{PATH}"\n\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')
    elif it[0]=='label':
        _,n,pt,ang=it; out.append(f'\t(label "{n}"\n\t\t(at {r2(pt[0]*U)} {r2(pt[1]*U)} {ang})\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify {"right" if ang==180 else "left"} bottom)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    elif it[0]=='nc':
        pt=it[1]; out.append(f'\t(no_connect\n\t\t(at {r2(pt[0]*U)} {r2(pt[1]*U)})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    elif it[0]=='text':
        _,t,pt,h,bold=it; t=t.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
        out.append(f'\t(text "{t}"\n\t\t(exclude_from_sim no)\n\t\t(at {r2(pt[0]*U)} {r2(pt[1]*U)} 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {h} {h})\n'+('\t\t\t\t(bold yes)\n' if bold else '')+f'\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
for a,b in wires:
    out.append(f'\t(wire\n\t\t(pts\n\t\t\t(xy {r2(a[0]*U)} {r2(a[1]*U)}) (xy {r2(b[0]*U)} {r2(b[1]*U)})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
# junctions
ends={}
for a,b in wires:
    for p in (a,b): ends[p]=ends.get(p,0)+1
for p in allpins: ends[p]=ends.get(p,0)+1 if p in ends else ends.get(p,0)
def inside(p,a,b):
    return (a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))
J=set()
for p,c in ends.items():
    if c>=3 or any(inside(p,a,b) for a,b in wires): J.add(p)
for p in J: out.append(f'\t(junction\n\t\t(at {r2(p[0]*U)} {r2(p[1]*U)})\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
missing=[r for r in INST if r not in PL and not r.startswith('#')]
print('unplaced:',missing,'wires',len(wires),'junctions',len(J))
open(OUT,'w').write(full+'\n'+''.join(out)+'\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n')
