import json,os
p=os.path.expanduser('~/KiCad/fm_radio/fm_radio.kicad_pro'); d=json.load(open(p))
am=json.load(open(os.path.expanduser('~/KiCad/am_trf_radio/am_trf_radio.kicad_pro')))
base=dict(am['net_settings']['classes'][0])
def cls(name,w,cl,vd,vdr,prio):
    c=dict(base); c.update(name=name,track_width=w,clearance=cl,via_diameter=vd,via_drill=vdr,priority=prio); return c
d['net_settings']={'classes':[cls('Default',0.25,0.2,0.6,0.3,2147483647),cls('Power',0.4,0.2,0.8,0.4,0),cls('Power_FP',0.3,0.2,0.8,0.4,3),cls('RF',1.1,0.2,0.6,0.3,1),cls('RF_IN',0.5,0.2,0.6,0.3,2)],
 'meta':{'version':5},'net_colors':None,'netclass_assignments':None,
 'netclass_patterns':[{'netclass':'Power','pattern':n} for n in ['VBAT','VAMP','VDD_RF','VOLED','/BAT_RAW','/BAT_SW','/SPK_P','/SPK_N']]+[{'netclass':'Power_FP','pattern':'GND'},{'netclass':'Power_FP','pattern':'+3V3'},{'netclass':'RF','pattern':'/RF_ANT'},{'netclass':'RF_IN','pattern':'/FMI'}]}
ds=d.setdefault('board',{}).setdefault('design_settings',{})
ds['rules']=dict(am['board']['design_settings']['rules']); ds['rules'].update(min_clearance=0.2,min_track_width=0.2,min_hole_clearance=0.25,min_copper_edge_clearance=0.25)
sev=dict(am['board']['design_settings'].get('rule_severities',{})); ds['rule_severities']=sev
json.dump(d,open(p,'w'),indent=2); print('ok',[c['name'] for c in d['net_settings']['classes']])
