import pcbnew,os,json
P=os.path.expanduser('~/KiCad/fm_radio/'); b=pcbnew.LoadBoard(P+'fm_radio.kicad_pcb'); out=[]
for fp in b.GetFootprints():
    a=fp.GetAttributes()
    if a & (pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_POS_FILES): continue
    lcsc=''
    for f in fp.GetFields():
        if f.GetName()=='LCSC': lcsc=f.GetText()
    pads=[(p.GetNumber(),pcbnew.ToMM(p.GetPosition().x)-50,pcbnew.ToMM(p.GetPosition().y)-50,p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH) for p in fp.Pads()]
    out.append(dict(ref=fp.GetReference(),value=fp.GetValue(),fp=str(fp.GetFPID().GetLibItemName()),lcsc=lcsc,bottom=fp.GetLayer()==pcbnew.B_Cu,rot=fp.GetOrientationDegrees(),
        x=pcbnew.ToMM(fp.GetPosition().x)-50,y=pcbnew.ToMM(fp.GetPosition().y)-50,tht=bool(a & pcbnew.FP_THROUGH_HOLE),pads=pads))
json.dump(out,open('parts.json','w')); print(len(out))
