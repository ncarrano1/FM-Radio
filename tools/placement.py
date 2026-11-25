BW,BH=150,100
SPK=(38,54)
OLED_HOLES=[(74,8),(142,8),(74,47),(142,47)]
CORNER_HOLES=[(4,4),(147,3.3),(4,96),(146,96.5)]
# RF
place('J1',14,0,0)
place('D1',11.0,6,axis='h',near=(14,6)); place('L1',14,7.75,axis='v',near=(14,6)); place('C15',21,6,axis='h',near=(14,6))
place('U1',24,12,270)
place('Y1',32.5,12,axis='v',near=(27,9)); place('C13',35.2,10.4,axis='h',near=(32.5,10.7)); place('C14',35.2,13.6,axis='h',near=(32.5,13.3))
place('C5',26.2,17.2,axis='h',near=(25,17.2)); place('C6',26.2,18.8,axis='h',near=(25,18.8)); place('FB1',25.4,21.2,axis='v',near=(25.4,23))
place('R4',17.0,14.9,axis='h',near=(19.6,15)); place('R7',21.5,17.9,axis='v',near=(21.5,20)); place('R8',23.4,17.9,axis='v',near=(23.4,20))
place('R5',19.6,17.9,axis='v',near=(19.6,20)); place('R6',17.7,17.9,axis='v',near=(17.7,20))
# OLED socket + bus
place('J4',74.5,31.31,180)
place('R14',79.5,23.7,axis='h',near=(82,23.7)); place('R13',79.5,26.2,axis='h',near=(82,26.2)); place('R16',79.5,21.9,axis='h',near=(82,21.9)); place('R15',83.2,27.5,axis='h',near=(85,27.5))
place('FB2',80,31.8,axis='h',near=(83,31.8)); place('C7',80,34,axis='h',near=(78,34)); place('C8',80,36,axis='h',near=(78,36))
# MCU
place('U2',106,25,0)
place('C19',99.2,24.9,axis='v',near=(99.2,23)); place('C20',97.5,24.9,axis='v',near=(97.5,23)); place('C18',95.8,24.9,axis='v',near=(95.8,23)); place('C21',99.0,28.6,axis='h',near=(101,28.6))
place('R2',114.5,33.5,axis='h',near=(117,33.5)); place('R3',114.5,35.2,axis='h',near=(113,35.2)); place('C4',114.5,36.9,axis='h',near=(113,36.9))
# battery, power
place('BT1',108,27.5,0,back=True)
place('SW1',143.5,57,90)
place('Q1',138,41.5,90); place('R1',134.6,36.5,axis='v',near=(134.6,35))
place('C1',131.5,43.5,axis='v',near=(131.5,41)); place('C2',129.5,43.5,axis='v',near=(129.5,41)); place('U3',125.5,43.5,90); place('C3',121.8,43.5,axis='v',near=(121.8,41))
# speaker amp
place('U4',86,43,0); place('C26',80.9,41.4,axis='h',near=(84,41.4)); place('R21',80.9,39.6,axis='h',near=(84,39.6)); place('C11',86,39.6,axis='h',near=(87.5,39.6))
for i,(c,r,side) in enumerate((('C29','R19','p'),('C30','R20','p'),('C27','R17','n'),('C28','R18','n'))):
    y=39.2+i*1.75; place(r,91.2,y,axis='h',near=(89,y)); place(c,94.4,y,axis='h',near=(96,y) if side=='n' else (96,y))
place('L2',101.5,44,0); place('C10',96.8,47.2,axis='h',near=(99,47.2)); place('C9',90,53.6,180)
place('J5',77.5,58,0,back=True)
# encoders
place('SW3',95,74,0,center='MP'); place('SW2',128,74,0,center='MP')
for (ra,rb,ca,cb,x) in (('R11','R12','C24','C25',84.5),('R9','R10','C22','C23',117)):
    place(ra,x,69.5,axis='h',near=(x-2,69.5)); place(ca,x,71.3,axis='h',near=(x+2,71.3)); place(rb,x,76.5,axis='h',near=(x-2,76.5)); place(cb,x,78.3,axis='h',near=(x+2,78.3))
# SWD
place('J3',88,95.2,0)
# headphone
place('J2',150,86.5,180)
place('U5',120,90.5,0); place('C16',110.8,88,axis='h',near=(109,88)); place('R22',114,88,axis='h',near=(112,88)); place('C17',110.8,93,axis='h',near=(109,93)); place('R24',114,93,axis='h',near=(112,93))
place('R23',120,86,axis='h',near=(118,86)); place('R25',120,95,axis='h',near=(118,95)); place('C12',124.6,88.4,axis='v',near=(124.6,87)); place('R26',126.4,88.4,axis='v',near=(126.4,87)); place('R27',126.4,92.2,axis='v',near=(126.4,91)); place('C31',124.6,92.2,axis='v',near=(124.6,91))
place('C32',132.4,85.4,0); place('C33',132.4,93.0,0)
place('R28',139.5,80.3,axis='h',near=(138,80.3)); place('R30',142.8,80.3,axis='h',near=(144,80.3)); place('R31',146.0,78.6,axis='h',near=(147,78.6)); place('C34',146.0,80.3,axis='h',near=(144.5,80.3)); place('R29',140.2,93.6,axis='h',near=(138,93.6))
