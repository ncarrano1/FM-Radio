import os
D=os.path.expanduser('~/KiCad/fm_radio/3d/')
def mat(c,sh=0.2): return f'appearance Appearance {{ material Material {{ diffuseColor {c[0]} {c[1]} {c[2]} shininess {sh} specularColor 0.2 0.2 0.2 }} }}'
def box(cx,cy,cz,sx,sy,sz,c): return f'Transform {{ translation {cx} {cy} {cz} children [ Shape {{ {mat(c)} geometry Box {{ size {sx} {sy} {sz} }} }} ] }}\n'
import math
def prism(axis,a0,a1,c1,c2,r,c,n=28):
    pts=[];idx=[]
    def P(a,u,v): return {'z':(u,v,a),'x':(a,u,v),'y':(u,a,v)}[axis]
    for a in (a0,a1):
        for k in range(n): pts.append(P(a,c1+r*math.cos(2*math.pi*k/n),c2+r*math.sin(2*math.pi*k/n)))
    pts.append(P(a0,c1,c2)); pts.append(P(a1,c1,c2))
    for k in range(n):
        k2=(k+1)%n; idx+= [f'{k},{k2},{n+k2},{n+k},-1', f'{2*n},{k2},{k},-1', f'{2*n+1},{n+k},{n+k2},-1']
    return 'Shape { '+mat(c)+' geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ '+', '.join('%.3f %.3f %.3f'%p for p in pts)+' ] } coordIndex [ '+', '.join(idx)+' ] } }\n'
def cylz(cx,cy,z0,z1,r,c): return prism('z',z0,z1,cx,cy,r,c)
def cylx(x0,x1,cy,cz,r,c): return prism('x',x0,x1,cy,cz,r,c)
def cyly(y0,y1,cx,cz,r,c): return prism('y',y0,y1,cx,cz,r,c)
def save(n,body): open(D+n+'.wrl','w').write('#VRML V2.0 utf8\nTransform { scale 0.3937 0.3937 0.3937 children [\n'+body+'] }\n')
BR=(0.75,0.6,0.25); BLK=(0.08,0.08,0.08); GR=(0.35,0.35,0.37); SIL=(0.75,0.75,0.78); BLU=(0.05,0.2,0.45)
# OLED module MC242GX on 11 mm standoffs. origin = module centre
b=''
for sx in (-34,34):
    for sy in (-19.5,19.5): b+=cylz(sx,sy,0,11,2.25,BR)+cylz(sx,sy,12.2,13.6,2.2,SIL)
b+=box(0,0,11.6,72,43,1.2,BLU)+box(0,0,13.62,62.1,38.8,2.85,GR)+box(0,2.685,15.15,55.0,27.5,0.2,(0.02,0.02,0.03))
b+=box(-33.5,0,9.75,2.5,10.2,2.5,BLK)
# lit pixels suggestion: frequency text bar blocks
for i,(w,x) in enumerate(((5,-14),(5,-8),(5,-2),(1.2,2.2),(5,6))): b+=box(x,5.5,15.3,w,9,0.1,(0.75,0.95,1.0))
b+=box(0,-6.5,15.3,40,1.6,0.1,(0.75,0.95,1.0))+box(-12,-10.2,15.3,22,1.6,0.1,(0.55,0.8,0.9))
save('oled_mc242gx',b)
# 3xAA holder, origin centre
b=box(0,0,2.0,57.7,46.5,4.0,BLK)+box(-27.9,0,7.6,1.9,46.5,15.2,BLK)+box(27.9,0,7.6,1.9,46.5,15.2,BLK)
for y in (-15.5,0,15.5): b+=cylx(-25,25,y,8.2,7.1,(0.85,0.55,0.1))+cylx(25,26.2,y,8.2,2.6,SIL)
save('holder_3xaa',b)
# speaker on the back (negative z), origin centre
b=box(0,0,-2.1,66,66,1.0,BLK)+cylz(0,0,-14,-2.6,30,GR)+cylz(0,0,-32.6,-14,22,SIL)
save('speaker_fs66w',b)
# SMA edge jack. connector points to model +Y
G=(0.85,0.7,0.3)
b=box(0,0.75,-0.8,6.5,1.5,6.5,G)+cyly(1.5,9.5,0,-0.8,3.1,G)
for sx in (-2.6,2.6): b+=box(sx,-2.0,0.45,1.7,4.0,0.9,G)+box(sx,-2.0,-2.05,1.7,4.0,0.9,G)
b+=box(0,-2.0,0.25,0.95,4.0,0.5,G)
save('sma_edge',b)
# PJ-342, body into +X
b=box(6,0,2.5,12,6.0,5.0,BLK)+cylx(-2,0,0,2.5,2.5,BLK)
save('pj342',b)
# slide switch
b=box(0,0,2.35,8.7,4.4,4.7,SIL)+box(1.0,0,6.7,2.0,2.0,4.0,BLK)
save('ss12d07',b)
# EC11 (origin at pin A; body centre at +7.5, -2.5 in footprint coords => model y +... handled by offset)
b=box(0,0,3.25,12.4,12.0,6.5,GR)+cylz(0,0,6.5,13.5,3.5,SIL)+cylz(0,0,13.5,26.5,3.0,SIL)
save('ec11',b)
print(os.listdir(D))
