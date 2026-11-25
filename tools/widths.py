# trace-width check: every net must use exactly one width (all segments, all layers)
import pcbnew,os,collections,sys
b=pcbnew.LoadBoard(os.path.expanduser('~/KiCad/fm_radio/fm_radio.kicad_pcb'))
w=collections.defaultdict(lambda: collections.Counter()); L=collections.defaultdict(float); lay=collections.defaultdict(set)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': continue
    n=t.GetNetname(); w[n][round(pcbnew.ToMM(t.GetWidth()),3)]+=1; L[n]+=pcbnew.ToMM(t.GetLength()); lay[n].add(b.GetLayerName(t.GetLayer()))
bad=0
print(f"{'net':28}{'widths (mm): segments':30}{'len mm':>8}  layers")
for n in sorted(w):
    flag='' if len(w[n])==1 else '   <-- MULTIPLE WIDTHS'; bad+=len(w[n])>1
    print(f"{n:28}{', '.join(f'{k}: {v}' for k,v in sorted(w[n].items())):30}{L[n]:8.1f}  {','.join(sorted(lay[n]))}{flag}")
print(f'\n{len(w)} routed nets, {bad} with more than one width')
vias=collections.Counter((round(pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)),2),round(pcbnew.ToMM(t.GetDrill()),2)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA'); print('vias (dia,drill):',dict(vias))
