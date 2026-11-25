import json,math,urllib.request,collections,csv,os,re,time
import jlc
BH=100.0; FAB=os.path.expanduser('~/KiCad/fm_radio/fab/')
parts=json.load(open('parts.json'))
cache=json.load(open('ee_cache.json')) if os.path.exists('ee_cache.json') else {}
def ee(l):
    if l not in cache:
        try:
            import subprocess
            r=subprocess.run(['curl','-s','-m','30',f'https://easyeda.com/api/products/{l}/components?version=6.4.19.5','-H','User-Agent: Mozilla/5.0 (Macintosh)','-H','Accept: application/json'],capture_output=True,text=True).stdout
            d=json.loads(r)['result']; ds=d['packageDetail']['dataStr']
            pads=[]
            for s in ds['shape']:
                f=s.split('~')
                if f[0]=='PAD': pads.append((f[8],float(f[2])*0.254,float(f[3])*0.254))
            cache[l]=dict(title=d['packageDetail']['title'],ox=float(ds['head']['x'])*0.254,oy=float(ds['head']['y'])*0.254,pads=pads)
        except Exception as e: cache[l]=dict(err=str(e)[:80])
        json.dump(cache,open('ee_cache.json','w')); time.sleep(0.2)
    return cache[l]
def cen(pts): xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; return ((min(xs)+max(xs))/2,(min(ys)+max(ys))/2)
def ang(dx,dy): return math.degrees(math.atan2(-dy,dx))
rows=[];notes={}
for p in sorted(parts,key=lambda p:(re.sub(r'\d','',p['ref']),int(re.sub(r'\D','',p['ref'])))):
    kp=[(n,x,y) for n,x,y,np_ in p['pads'] if n and not np_]
    kc=cen([(x,y) for _,x,y in kp])
    e=ee(p['lcsc']) if p['lcsc'] else {'err':'no LCSC'}
    status='';rot=None;pos=kc
    if 'err' not in e and e['pads']:
        ec=cen([(x,y) for _,x,y in e['pads']])
        def vec(pads,c,num):
            q=[(x-c[0],y-c[1]) for n,x,y in pads if n==num]
            if not q: return None
            return (sum(a for a,_ in q)/len(q),sum(b for _,b in q)/len(q))
        est=[]
        for num in ('1','2','3','4'):
            kv=vec(kp,kc,num); ev=vec(e['pads'],ec,num)
            if kv and ev and math.hypot(*kv)>0.2 and math.hypot(*ev)>0.2:
                kx=-kv[0] if p['bottom'] else kv[0]      # bottom side: compare as seen from the bottom
                est.append(round((ang(kx,kv[1])-ang(*ev))/90)*90%360)
        if est and len(set(est))==1 and len(e['pads'])==len(kp):
            rot=est[0]; status='verified against JLC footprint'
        elif est:
            rot=collections.Counter(est).most_common(1)[0][0]; status='CHECK: pad numbering or count differs from JLC footprint (%d vs %d pads)'%(len(kp),len(e['pads']))
        if rot is not None and not p['bottom']:
            dx,dy=e['ox']-ec[0],e['oy']-ec[1]; t=math.radians(rot)
            pos=(kc[0]+dx*math.cos(t)+dy*math.sin(t), kc[1]-dx*math.sin(t)+dy*math.cos(t))
    if rot is None:
        TAB=[('^SOT-23',180),('^SOIC-',270),('^LQFP-',270),('^MSOP-',270),('^CP_Elec',180)]
        off=next((o for pat,o in TAB if re.match(pat,p['fp'])),0)
        sym=p['fp'].startswith(('R_','C_','L_','Crystal','D_SOD'))
        rot=(p['rot']+off)%360
        if p['tht']: status='THT hand-solder: orientation fixed by the holes; KiCad rotation listed'
        elif sym: status='non-polarised 2-pad part: rotation is not critical'
        elif off: status='standard KiCad-to-JLC correction applied; not checked against JLC footprint'
        else: status='CHECK IN JLC PREVIEW: no known correction; KiCad rotation listed'
    rows.append((p,pos,int(rot)%360,status,e.get('title','')))
with open(FAB+'fm_radio_JLC_CPL.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for p,pos,rot,st,_ in rows: w.writerow([p['ref'],'%.4fmm'%pos[0],'%.4fmm'%(BH-pos[1]),'Bottom' if p['bottom'] else 'Top',rot])
# rotation report grouped by footprint
rep=collections.OrderedDict()
for p,pos,rot,st,title in rows:
    k=(p['fp'],p['lcsc'],title,st,(rot-int(round(p['rot'])))%360)
    rep.setdefault(k,[]).append(p['ref'])
print('%-52s %-10s %-34s %6s  %s'%('KiCad footprint','LCSC','JLC footprint','offset','status / refs'))
for (fpn,l,title,st,off),refs in rep.items(): print('%-52s %-10s %-34s %6d  %s [%s]'%(fpn[:52],l,title[:34],off,st,' '.join(refs)[:60]))
# BOM
groups=collections.OrderedDict()
for p,_,_,_,_ in rows: groups.setdefault((p['lcsc'],p['fp']),[]).append(p)
live={}
with open(FAB+'fm_radio_JLC_BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #','Notes'])
    print('\nBOM / live stock (need = 6 x qty):')
    for (l,fpn),ps in groups.items():
        r=live.setdefault(l,jlc.live(l)); need=6*len(ps)
        desc=re.sub(r'\s*ROHS$','',r['desc'] or '')
        cm=f"{ps[0]['value']} ({r['mpn']})"
        note=('THT, JLC hand-solder' if ps[0]['tht'] else '')+('; BOTTOM side' if ps[0]['bottom'] else '')
        w.writerow([cm,','.join(p['ref'] for p in ps),fpn,l,note.strip('; ')])
        print('%-9s %-28s qty %2d need %3d stock %9d %-6s %-4s $%.4f %s'%(l,r['mpn'][:28],len(ps),need,r['stock'],r['lib'],r['proc'],r['p10'] or 0,'' if r['stock']>=need else '<-- SHORT'))
