import math,os
D=os.path.expanduser('~/KiCad/fm_radio/fm_radio.pretty/')
def fp(name,attr,body,ref_y,descr):
    return f'''(footprint "{name}"
\t(version 20241229)
\t(generator "pcbnew")
\t(generator_version "9.0")
\t(layer "F.Cu")
\t(descr "{descr}")
\t(property "Reference" "REF**" (at 0 {ref_y} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
\t(property "Value" "{name}" (at 0 {-ref_y} 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
\t(attr {attr})
{body})
'''
def line(x1,y1,x2,y2,layer,w=0.12): return f'\t(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'
def rect(x1,y1,x2,y2,layer,w=0.12): return f'\t(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))\n'
def circ(x,y,r,layer,w=0.12): return f'\t(fp_circle (center {x} {y}) (end {x+r} {y}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))\n'
def smd(n,x,y,w,h,side='F'): 
    ly=f'"{side}.Cu" "{side}.Mask"'+(f' "{side}.Paste"' if side=='F' else '')
    return f'\t(pad "{n}" smd rect (at {x} {y}) (size {w} {h}) (layers {ly}))\n'
def tht(n,x,y,d,drill,shape='circle',h=None): return f'\t(pad "{n}" thru_hole {shape} (at {x} {y}) (size {d} {h or d}) (drill {drill}) (layers "*.Cu" "*.Mask"))\n'
def npth(x,y,d): return f'\t(pad "" np_thru_hole circle (at {round(x,3)} {round(y,3)}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask"))\n'
W={}
# SMA edge: origin on board edge, board is +Y
b=smd(1,0,2.4,1.3,4.0)
for sx in (-2.6,2.6): b+=smd(2,sx,2.4,1.7,4.0,'F')+smd(2,sx,2.4,1.7,4.0,'B')
b+=rect(-3.25,-9.5,3.25,0,'F.Fab',0.1)+rect(-3.75,-9.75,3.75,4.5,'F.CrtYd',0.05)+line(-3.6,4.75,-3.0,4.75,'F.SilkS')
W['SMA_BWSMA-KE-P001_EdgeMount']=fp('SMA_BWSMA-KE-P001_EdgeMount','smd',b,6,'Edge-mount SMA female, BAT Wireless BWSMA-KE-P001, 1.6 mm board')
# PJ-342: origin at body front edge on centreline, body into +X
b=smd(2,2.2,-3.6,1.5,2.0)+smd(3,9.5,-3.6,1.5,2.0)+smd(4,11.5,-3.3,1.5,2.6)+smd(5,2.2,3.6,1.5,2.0)+smd(6,5.5,3.6,1.5,2.0)+smd(7,11.0,3.6,1.5,2.0)
b+=npth(2.4,0,1.5)+npth(9.4,0,1.5)+rect(0,-2.6,12,2.6,'F.Fab',0.1)+rect(-2,-1.8,0,1.8,'F.Fab',0.1)+rect(-2.25,-5.1,12.75,5.1,'F.CrtYd',0.05)
b+=line(0.2,-2.75,1.2,-2.75,'F.SilkS')+line(3.2,-2.75,8.5,-2.75,'F.SilkS')+line(3.2,2.75,4.5,2.75,'F.SilkS')+line(6.5,2.75,10,2.75,'F.SilkS')+line(12.15,-1.8,12.15,2.4,'F.SilkS')
W['Jack_3.5mm_PJ-342_SMD']=fp('Jack_3.5mm_PJ-342_SMD','smd',b,-6,'3.5 mm stereo jack SHOU HAN PJ-342, tip and ring switches')
# slide switch
b=tht(1,-2,0,1.3,0.85,'rect',1.9)+tht(2,0,0,1.3,0.85,'oval',1.9)+tht(3,2,0,1.3,0.85,'oval',1.9)+tht('MP',-4.15,0,2.0,1.3)+tht('MP',4.15,0,2.0,1.3)
b+=rect(-4.35,-2.2,4.35,2.2,'F.Fab',0.1)+rect(-5.4,-2.6,5.4,2.6,'F.CrtYd',0.05)+line(-4.45,-2.3,4.45,-2.3,'F.SilkS')+line(-4.45,2.3,4.45,2.3,'F.SilkS')
W['SW_Slide_SS12D07VG4']=fp('SW_Slide_SS12D07VG4','through_hole',b,-3.5,'Vertical slide switch SHOU HAN SS12D07VG4, SPDT')
# battery holder 3xAA
b=tht(1,26.85,15.0,2.8,1.4,'rect')+tht(2,26.85,0,2.8,1.4)
b+=rect(-28.85,-23.25,28.85,23.25,'F.Fab',0.1)+rect(-29.35,-23.75,29.35,23.75,'F.CrtYd',0.05)+rect(-28.95,-23.35,28.95,23.35,'F.SilkS',0.15)
for y in (-7.75,7.75): b+=line(-28.95,y,28.95,y,'F.SilkS',0.12)
W['BatteryHolder_MYOUNG_BH-AA-A1AJ029_3xAA']=fp('BatteryHolder_MYOUNG_BH-AA-A1AJ029_3xAA','through_hole',b,-24.5,'3xAA holder MYOUNG BH-AA-A1AJ029, 2 wire pins')
# speaker grille + mount for FUET FS66W04100-H31 (66 mm square, 53 mm slot pitch)
b='';n=0;p=4.2;R=26.4
for j in range(-8,9):
    for i in range(-8,9):
        x=i*p+(p/2 if j%2 else 0); y=j*p*math.sqrt(3)/2
        if math.hypot(x,y)+1.5<=R: b+=npth(x,y,3.0); n+=1
for sx in (-26.5,26.5):
    for sy in (-26.5,26.5): b+=npth(sx,sy,4.3)
b+=rect(-33,-33,33,33,'B.Fab',0.1)+rect(-33.5,-33.5,33.5,33.5,'B.CrtYd',0.05)+circ(0,0,27.6,'F.SilkS',0.2)
W['Speaker_FS66W_Grille_Mount']=fp('Speaker_FS66W_Grille_Mount','board_only exclude_from_pos_files exclude_from_bom',b,-29.5,f'Grille ({n} x 3.0 mm holes, 4.2 mm hex pitch) and 4 x M4 holes for FUET FS66W04100-H31 on the back')
print('grille holes',n,'open area mm2',round(n*math.pi*1.5**2),'pct of 56mm cone',round(100*n*math.pi*1.5**2/(math.pi*28**2),1))
b=rect(-36,-21.5,36,21.5,'F.Fab',0.1)+rect(-36,-21.5,36,21.5,'Dwgs.User',0.1)
for sx in (-1,1):
    for sy in (-1,1):
        b+=line(sx*36,sy*21.5,sx*36,sy*17.5,'F.SilkS',0.15)+line(sx*36,sy*21.5,sx*30.5,sy*21.5,'F.SilkS',0.15)
W['OLED_Module_MC242GX']=fp('OLED_Module_MC242GX','board_only exclude_from_pos_files exclude_from_bom',b,-23,'Outline of 2.42 in SSD1309 IIC OLED module (QDtech MC242GX, 72 x 43 mm) on 11 mm standoffs. Parts under it must be under 8 mm tall.')
for k,v in W.items(): open(D+k+'.kicad_mod','w').write(v)
