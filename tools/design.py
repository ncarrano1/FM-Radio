# ================= POWER =================
T('POWER',8,11,3,True)
place('BT1',10,22,rp=(-1,-0.5,'right'),vp=(-1,0.5,'right'))
W(pin('BT1',2),(10,25)); gnd((10,25),0); W((10,25),(13,25)); place('#FLG01',13,25)
place('SW1',18,18,rp=(0,-2.2,None),vp=(0,2.3,None))
W(pin('BT1',1),(10,18),pin('SW1',2)); NC('SW1',3)
place('Q1',30,18,90,rp=(0,-2.6,None),vp=(0,-1.9,None))
W(pin('SW1',1),pin('Q1',3))
V('R1',30,21); W(pin('Q1',1),(30,21)); gnd((30,24))
W(pin('Q1',2),(59,17))
pwr('VBAT',(34,17)); place('#FLG02',37,17)
V('C1',40,19); W((40,17),(40,19)); gnd((40,22))
V('C2',44,19); W((44,17),(44,19)); gnd((44,22))
V('R2',48,19); W((48,17),(48,19)); V('R3',48,23); W((48,22),(48,23)); gnd((48,26))
V('C4',52,23); W((48,22),(52,22),(52,23)); gnd((52,26)); L('VBAT_SENSE',(52,22),2)
place('U3',62,18,rp=(0,-2.9,None),vp=(0,-2.2,None))
W(pin('U3',3),(58,18),(58,17)); gnd(pin('U3',2)); NC('U3',4)
W(pin('U3',5),(76,17)); V('C3',68,19); W((68,17),(68,19)); gnd((68,22)); pwr('+3V3',(71,17))
H('FB1',76,17); W((79,17),(90,17)); V('C5',82,19); W((82,17),(82,19)); gnd((82,22)); V('C6',86,19); W((86,17),(86,19)); gnd((86,22)); pwr('VDD_RF',(90,17)); place('#FLG04',88,17)
W((74,17),(74,27),(76,27)); H('FB2',76,27); W((79,27),(90,27)); V('C7',82,29); W((82,27),(82,29)); gnd((82,32)); V('C8',86,29); W((86,27),(86,29)); gnd((86,32)); pwr('VOLED',(90,27)); psym('power:PWR_FLAG','PWR_FLAG',(88,27))
pwr('VBAT',(38,35)); W((38,35),(42,35)); H('L2',42,35); W((45,35),(58,35)); pwr('VAMP',(58,35)); place('#FLG03',55,35)
V('C9',48,37); W((48,35),(48,37)); gnd((48,40)); V('C10',52,37); W((52,35),(52,37)); gnd((52,40))
# ================= RECEIVER =================
T('FM RECEIVER',8,56,3,True)
place('J1',10,66,0,'y',rp=(0,-2.2,None),vp=(0,-1.5,None)); gnd(pin('J1',2))
W(pin('J1',1),(26,66))
V('D1',15,68); W((15,66),(15,68)); gnd((15,71))
V('L1',20,68); W((20,66),(20,68)); gnd((20,71))
H('C15',26,66)
place('U1',40,69,rp=(-4,-5.6,'left'),vp=(1,5.6,'left'))
W((29,66),pin('U1',6))
W(pin('U1',7),(32,67)); gnd((32,67)); W(pin('U1',8),(33,68),(33,67)); NC('U1',5); NC('U1',4)
pwr('VDD_RF',pin('U1',14)); gnd(pin('U1',15))
W(pin('U1',2),(23,70),(23,76),(24,76)); H('Y1',24,76); W((27,76),(29,76),(29,71),pin('U1',13))
V('C13',23,77); W((23,76),(23,77)); gnd((23,80)); V('C14',29,77); W((29,76),(29,77)); gnd((29,80))
L('SI_LOUT',pin('U1',1),3); L('SI_ROUT',pin('U1',16),3)
W(pin('U1',11),(60,68),(60,67),(62,67)); H('R7',62,67,True); L('I2C1_SCL',(65,67),2)
W(pin('U1',12),(61,69),(61,70),(62,70)); H('R8',62,70,True); L('I2C1_SDA',(65,70),2)
V('R5',54,63); W((54,66),(54,68)); pwr('+3V3',(54,63))
V('R6',57,63); W((57,66),(57,69)); pwr('+3V3',(57,63))
W(pin('U1',9),(58,70),(58,71)); V('R4',58,71); gnd((58,74)); items.append(('label','SI_RST',(47,70),0))
W(pin('U1',10),(52,71)); gnd((52,71))
L('SI_INT',pin('U1',3),2)
# ================= MCU =================
T('MCU',128,11,3,True)
place('U2',150,42,rp=(3,-18.6,'left'),vp=(3,18.6,'left'))
W(pin('U2',4),(150,22)); W(pin('U2',6),(151,22),(122,22)); pwr('+3V3',(146,22))
W(pin('U2',5),(137,29),(137,22))
for r,x in (('C18',122),('C19',127),('C20',132)):
    V(r,x,23); W((x,22),(x,23)); gnd((x,26))
gnd(pin('U2',7)); L('NRST',pin('U2',10),-2)
for p,n in ((11,'VBAT_SENSE'),(14,'HP_DET'),(15,'AMP_SD'),(16,'ENC1_SW'),(17,'ENC1_A'),(18,'ENC1_B'),(19,'SI_RST'),(20,'SI_INT'),(22,'I2C2_SCL'),(23,'I2C2_SDA'),(35,'SWDIO'),(36,'SWCLK'),(42,'ENC2_A'),(43,'ENC2_B'),(44,'ENC2_SW'),(45,'I2C1_SCL'),(46,'I2C1_SDA')):
    L(n,pin('U2',p),2)
for p in "1 2 3 8 9 12 13 21 24 25 26 27 28 29 30 31 32 33 34 37 38 39 40 41 47 48".split(): NC('U2',p)
place('J3',185,30,rp=(0.5,-3.6,None),vp=(0.5,3.6,None))
W(pin('J3',1),(176,28)); L('NRST',(176,28),0); items[-1]=('label','NRST',(176,28),180)
V('C21',178,29); W((178,28),(178,29)); gnd((178,32))
W(pin('J3',5),(181,30)); gnd((181,30))
L('SWCLK',pin('J3',2),2); L('SWDIO',pin('J3',4),2)
W(pin('J3',6),(198,30)); gnd((198,30))
W(pin('J3',7),(182,31),(182,34),(190,34),(190,31),pin('J3',8)); W((190,34),(194,34)); pwr('+3V3',(194,34))
NC('J3',3); NC('J3',9); NC('J3',10)
# ================= UI =================
T('USER INTERFACE',128,66,3,True)
def enc(sw,ra,rb,ca,cb,n,y):
    place(sw,150,y,rp=(0,-4.2,None),vp=(0,4.2,None))
    W(pin(sw,'A'),(145,y-1),(145,y-6),(130,y-6)); L(n+'_A',(130,y-6),0); items[-1]=('label',n+'_A',(130,y-6),180)
    V(ra,140,y-10); W((140,y-7),(140,y-6)); pwr('+3V3',(140,y-10))
    V(ca,135,y-5); W((135,y-6),(135,y-5)); gnd((135,y-2),0.5)
    W(pin(sw,'C'),(143,y)); gnd((143,y))
    W(pin(sw,'B'),(145,y+1),(145,y+6),(130,y+6)); items.append(('label',n+'_B',(130,y+6),180))
    V(rb,140,y+2); W((140,y+5),(140,y+6)); pwr('+3V3',(140,y+2),0.5)
    V(cb,135,y+7); W((135,y+6),(135,y+7)); gnd((135,y+10))
    L(n+'_SW',pin(sw,'S1'),3); W(pin(sw,'S2'),(155,y+1)); gnd((155,y+1))
enc('SW2','R9','R10','C22','C23','ENC1',80)
enc('SW3','R11','R12','C24','C25','ENC2',104)
place('J4',166,82,180,rp=(-1,-3.4,None),vp=(-1,2.8,None))
W(pin('J4',1),(169,83)); gnd((169,83))
W(pin('J4',2),(171,82),(171,74),(179,74)); pwr('VOLED',(171,74))
W(pin('J4',4),(184,80)); H('R14',184,80,True); L('I2C2_SDA',(187,80),2)
W(pin('J4',3),(183,81),(183,83),(184,83)); H('R13',184,83,True); L('I2C2_SCL',(187,83),2)
V('R16',175,75); W((175,74),(175,75)); W((175,78),(175,80))
V('R15',179,75); W((179,74),(179,75)); W((179,78),(179,81))
# ================= AUDIO =================
T('AUDIO',8,112,3,True)
place('U4',50,132,rp=(-4,-3.6,'left'),vp=(1,3.6,'left'))
W(pin('U4',1),(44,130),(44,120),(30,120)); items.append(('label','AMP_SD',(30,120),180))
V('R21',38,121); W((38,120),(38,121)); gnd((38,124))
W(pin('U4',2),(43,131),(43,126),(41,126),(41,127)); V('C26',41,127); gnd((41,130),0.5)
W(pin('U4',3),(41,133)); H('R19',38,133); H('C29',32,133); W((35,133),(38,133))
W((41,133),(41,136)); H('R20',38,136); H('C30',32,136); W((35,136),(38,136))
W((32,133),(31,133),(31,136),(32,136)); gnd((31,136))
W(pin('U4',4),(43,134),(43,140),(40,140)); H('R17',37,140); H('C27',32,140); W((35,140),(37,140)); L('SI_LOUT',(32,140),-2)
W((43,140),(43,143),(40,143)); H('R18',37,143); H('C28',32,143); W((35,143),(37,143)); L('SI_ROUT',(32,143),-2)
W(pin('U4',6),(50,126)); pwr('VAMP',(50,126)); W((50,127),(53,127)); V('C11',53,127); gnd((53,130),0.5)
W(pin('U4',7),(49,137),(51,137),pin('U4',9)); gnd((50,137))
place('J5',66,131,rp=(1,-2,None),vp=(1,2.6,None))
W(pin('U4',5),pin('J5',1)); W(pin('U4',8),(60,133),(60,132),pin('J5',2))
# headphone amp
place('U5',110,132,rp=(-4,-3.6,'left'),vp=(1,3.6,'left'))
H('C16',88,130); L('SI_LOUT',(88,130),-2); H('R22',94,130); W((91,130),(94,130)); W((97,130),pin('U5',2))
W((101,130),(101,118),(106,118)); H('R23',106,118); W((109,118),(118,118),(118,130)); W(pin('U5',1),(118,130))
H('C17',88,134); L('SI_ROUT',(88,134),-2); H('R24',94,134); W((91,134),(94,134)); W((97,134),pin('U5',6))
W((101,134),(101,144),(106,144)); H('R25',106,144); W((109,144),(118,144),(118,134)); W(pin('U5',7),(118,134))
W(pin('U5',3),(103,131),(103,133),pin('U5',5)); W((103,132),(80,132),(76,132))
V('R26',80,128); pwr('VAMP',(80,128)); W((80,131),(80,133)); V('R27',80,133); gnd((80,136))
W((76,132),(76,133)); V('C31',76,133); gnd((76,136))
V('C12',72,129); pwr('VAMP',(72,129)); gnd((72,132))
pwr('VAMP',pin('U5',8),2); gnd(pin('U5',4))
W((118,121),(122,121)); H('C32',122,121); W((125,121),(142,121),(142,127.5),(144,127.5))
V('R28',128,122); W((128,121),(128,122)); gnd((128,125))
W((118,138),(122,138)); H('C33',122,138); W((125,138),(141,138),(141,130.5),(144,130.5))
V('R29',128,139); W((128,138),(128,139)); gnd((128,142))
place('J2',148,130,rp=(0,-4.3,None),vp=(0,4.3,None))
W((144,128.5),(139,128.5)); H('R30',136,128.5,True); W((136,128.5),(129,128.5)); items.append(('label','HP_DET',(129,128.5),180))
V('R31',134,125.5); pwr('+3V3',(134,125.5)); V('C34',131,128.5); gnd((131,131.5))
NC('J2',7)
W((144,131.5),(143,131.5),(143,132.5),(144,132.5)); gnd((143,132.5))

def WL(n,pt): items.append(('label',n,pt,0))
for n,pt in (('BAT_RAW',(11,18)),('BAT_SW',(21,17)),('RF_ANT',(21,66)),('FMI',(30,66)),('XTAL_A',(24,70)),('XTAL_B',(30,71)),('SI_SCL',(46,68)),('SI_SDA',(50,69)),('SPK_P',(56,131)),('SPK_N',(56,133)),('HP_L',(130,121)),('HP_R',(130,138)),('HP_BIAS',(82,132))): WL(n,pt)
import textwrap
def NOTES(title,gx,gy,width,bullets):
    lines=[title]
    for b in bullets: lines+=textwrap.wrap(b,width,initial_indent='- ',subsequent_indent='  ')
    T('\n'.join(lines),gx,gy,1.5)
NOTES('DESIGN DECISIONS: POWER',58,37,112,[
 '3xAA gives 3.0-4.8 V (5.4 V with lithium cells), inside every IC supply range, so there is no boost converter and no switching noise next to the receiver.',
 'Q1 P-FET instead of a series diode: reverse-battery protection that drops about 0.03 V rather than 0.3-0.6 V, which matters at the end of battery life.',
 'U3 TPS7A2033: low-noise, high-PSRR LDO with 140 mV dropout. The Si4732 datasheet range is 2.7-3.6 V. Below about 3.45 V battery the rail follows the battery down and the radio keeps working to about 2.9 V.',
 'FB1 + C5/C6: private filtered rail for the Si4732. C5 (22 nF) is the VDD bypass AN383 requires; it goes right at pins 14/15.',
 'FB2 + C7/C8: the OLED module carries its own boost converter. The bead keeps that switching current off the receiver rail.',
 'L2 + C9 (corner about 3.4 kHz): the audio amps run from the battery, not the LDO, so speaker current peaks cannot modulate the 3.3 V rail.',
 'R2/R3: battery gauge. 100k/100k halves VBAT (2.7 V max at the ADC pin) and draws 24 uA, only while switched on.'])
NOTES('DESIGN DECISIONS: FM RECEIVER',74,75,90,[
 'Input network is AN383 section 7 (whip antenna): ESD diode at the connector, 56 nH shunt that resonates with the roughly 22 pF whip inside the FM band, then 1 nF C0G into FMI.',
 'D1 is a 1 pF part: AN383 asks for 1 pF or less so the diode does not detune the antenna.',
 'AMI is tied to RFGND/GND: the AN383 instruction for an unused AM input.',
 'Y1 32.768 kHz crystal on GPO3/RCLK with 22 pF loads (Epson FC-135, the part AN383 names): the reference clock is made at the chip, so no clock trace crosses the board. This gives up digital audio out, which is not used.',
 'SEN = GND selects I2C address 0x11 (firmware also probes 0x63). GPO1 floats on its internal pull-up and the MCU holds GPO2/INT low during reset: that selects 2-wire bus mode.',
 'R4 holds the chip in reset until the MCU is running.',
 'R7/R8 100 R series resistors (AN383 allows 25 R to 2 k): slower I2C edges put less digital noise into the FM band. 100 R still gives a valid logic low against the 4.7 k pull-ups; 2 k would not.'])
NOTES('DESIGN DECISIONS: MCU',196,38,62,[
 'STM32G030C8T6: lowest-cost in-stock STM32G0 with two I2C peripherals; 64 KB flash is enough for this firmware.',
 'Two separate I2C buses: OLED frame traffic never shares wires with the receiver.',
 'Internal HSI oscillator, no MCU crystal: one less harmonic source near 88-108 MHz.',
 'Encoders are read as plain GPIO. On this package the pins a second timer encoder input would need are not bonded out.',
 'J3 copies the ornament pinout, not the ARM standard one. Pins 7/8 only let the ST-LINK sense target voltage; the board runs from its batteries while programming.',
 'C21 on NRST for noise immunity. VREF+ and the VBAT pin are tied to 3V3.'])
NOTES('DESIGN DECISIONS: USER INTERFACE',196,70,62,[
 'Second encoder instead of a volume pot: volume is set inside the Si4732 (0-63), so it can be stored in flash, is identical for the speaker and both headphone channels, and puts no pot track in the audio path.',
 '10 k pull-up + 10 nF on each A/B line (time constant 0.1 ms) removes contact bounce without missing detents at fast spin.',
 'Push switches use the MCU internal pull-ups and are debounced in firmware.',
 'J4 pin order GND/VCC/SCL/SDA matches the MC242GX module. Other sellers may swap VCC and GND: check the module silk before plugging in.',
 'R15/R16 pull-ups go to the OLED rail. The module has its own as well; the parallel value is fine at 100-400 kHz.',
 'R13/R14 100 R: edge-rate limiting on the OLED bus, which is the longest digital run on the board.'])
NOTES('DESIGN DECISIONS: AUDIO',158,114,95,[
 'U4 TPA6211A1: class-AB as required (no class-D switching to interfere with FM), fully differential, about 0.03 % THD at this power.',
 'Gain = 2 x 40 k / 20 k = 4 for a mono signal (L and R are summed at IN-). Full-volume output is 1.5 V peak; the amp clips at 2.4 V peak on a 3.0 V battery, so there is 4 dB of margin (3 dB worst case).',
 'IN+ has the same two 33 nF + 20 k legs, returned to ground. Matched input impedances preserve the differential amp CMRR and keep turn-on symmetrical.',
 'C27-C30 33 nF with 20 k: 241 Hz first-order high-pass, just under the speaker Fs of 250 Hz, so the cone is not driven where it cannot reproduce.',
 'R21 pulls SHUTDOWN low: the amp stays off until firmware enables it after the Si4732 output has settled, and is shut down before power-off or mute. No pop.',
 'C26 220 nF is the datasheet bypass value; it sets PSRR and the turn-on ramp. C11/C12 are local supply decoupling at U4 pin 6 and U5 pin 8.',
 'U5 LM4808: the Si4732 line outputs cannot drive 32 ohm headphones. A dual driver gives true stereo. Gain is 47 k / 20 k = 2.35; bias is VAMP/2 from R26/R27 with C31.',
 'C32/C33 220 uF: 23 Hz corner into 32 ohm. R28/R29 keep the caps charged with no plug in, for less plug-in thump.',
 'J2 tip switch to HP_DET: closed (low) with no plug, open (high through R31) when plugged. Firmware then shuts down the speaker amp. R30/C34 filter audio off the detect line.',
 'Speaker FS66W04100-H31 (4 ohm, 95 dB, Fs 250 Hz) connects to J5 with a 2-wire JST-PH lead.'])

OVR.update({'Q1':((2.4,1.0,'left'),(2.4,1.8,'left')),'R31':((-1,-0.5,'right'),(-1,0.5,'right')),'J4':((-1,-3.4,None),(-1,3.6,None)),
 'U3':((0,-3.3,None),(0,-2.6,None)),'D1':((-1,-0.5,'right'),(-1,0.5,'right')),'Y1':((0,-2.9,None),(0,-2.2,None)),'C26':((-1,-0.5,'right'),(-1,0.5,'right')),
 'R26':((-1,-0.5,'right'),(-1,0.5,'right')),'R27':((-1,-0.5,'right'),(-1,0.5,'right')),'C31':((-1,-0.5,'right'),(-1,0.5,'right'))})
