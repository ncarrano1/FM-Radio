import pcbnew,os,collections
P=os.path.expanduser('~/KiCad/fm_radio/')
b=pcbnew.LoadBoard(P+'fm_radio.kicad_pcb')
print('ses',pcbnew.ImportSpecctraSES(b,P+'fm_radio.ses'))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(P+'fm_radio.kicad_pcb',b)
