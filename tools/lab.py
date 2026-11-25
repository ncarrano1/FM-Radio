import re,sys,json,uuid
P='fm_radio.kicad_sch'
def blk(s,i):
    d=0;j=i
    while True:
        c=s[j]
        if c=='"':
            j+=1
            while s[j]!='"':
                if s[j]=='\\': j+=1
                j+=1
        elif c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return s[i:j+1]
        j+=1
def libpins(s,lib_id):
    i=s.find('(symbol "%s"'%lib_id); b=blk(s,i)
    m=re.search(r'\(extends "([^"]+)"',b)
    if m: return libpins(s,lib_id.split(':')[0]+':'+m.group(1))
    out={}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',b):
        pb=blk(b,m.start())
        nm=re.search(r'\(name "([^"]*)"',pb).group(1); nu=re.search(r'\(number "([^"]*)"',pb).group(1)
        out[nu]=(float(m.group(1)),float(m.group(2)),float(m.group(3) or 0),nm)
    return out
def comps(s):
    out={}
    k=s.find('(lib_symbols'); end=k+len(blk(s,k))
    for m in re.finditer(r'\(symbol\s+\(lib_id "([^"]+)"\)\s+\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',s[end:]):
        b=blk(s,end+m.start()); ref=re.search(r'\(property "Reference" "([^"]+)"',b).group(1)
        out[ref]=(m.group(1),float(m.group(2)),float(m.group(3)),float(m.group(4)))
    return out
def pinpos(s,C,ref,pin):
    lib,x,y,r=C[ref]; lp=libpins(s,lib)
    if pin not in lp:
        pin=[k for k,v in lp.items() if v[3]==pin][0]
    px,py,a,_=lp[pin]
    assert r==0, (ref,r)
    return round(x+px,2),round(y-py,2),a
def label(n,x,y,a):
    ang={0:180,180:0,90:270,270:90}[int(a)]; j='right' if ang in(180,270) else 'left'
    return f'\t(label "{n}"\n\t\t(at {x} {y} {ang})\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify {j} bottom)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
def nc(x,y): return f'\t(no_connect\n\t\t(at {x} {y})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
if __name__=='__main__':
    s=open(P).read(); C=comps(s); job=json.load(open(sys.argv[1])); add='';n=0;skip=0
    existing={(m.group(2),m.group(3)):m.group(1) for m in re.finditer(r'\(label "([^"]+)"\s+\(at ([-\d.]+) ([-\d.]+)',s)}
    for ref,pins in job.get('nets',{}).items():
        for pin,net in pins.items():
            x,y,a=pinpos(s,C,ref,str(pin)); key=(f'{x:g}',f'{y:g}')
            if key in existing:
                if existing[key]!=net: print('CONFLICT',ref,pin,existing[key],net)
                skip+=1; continue
            add+=label(net,f'{x:g}',f'{y:g}',a); n+=1
    ncs={(m.group(1),m.group(2)) for m in re.finditer(r'\(no_connect\s+\(at ([-\d.]+) ([-\d.]+)',s)}
    for ref,pins in job.get('nc',{}).items():
        for pin in pins:
            x,y,a=pinpos(s,C,ref,str(pin))
            if (f'{x:g}',f'{y:g}') in ncs: continue
            add+=nc(f'{x:g}',f'{y:g}'); n+=1
    i=s.rfind('(sheet_instances'); 
    if i<0: i=s.rfind(')')
    i=s.rfind('\n',0,i)+1
    s=s[:i]+add+s[i:]; open(P,'w').write(s); print('added',n,'skipped',skip)
