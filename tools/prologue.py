"""Two Mode 1 planes per shot, four foreground poses and a travelling backdrop."""
from math import cos, sin, pi, isqrt
from pathlib import Path
import struct
from russian import check

SCRIPT = [
    ('КОГДА-ТО НАШ ГОРОД ЗВУЧАЛ.',),
    ('ПРЕССЫ, ТУРБИНЫ, ПОЕЗДА.', 'У КАЖДОГО БЫЛ СВОЙ ГОЛОС.'),
    ('БАШНЯ ДЕРЖАЛА ОБЩИЙ ТАКТ.', 'ЕЙ ОТВЕЧАЛИ ВОСЕМЬ УЗЛОВ.'),
    ('ЧЕТВЁРТОГО УДАРА НЕ БЫЛО.',),
    ('ДЕСЯТЬ ЛЕТ СПУСТЯ',),
    ('ЛИФТЫ ВСТАЛИ. НИЖНЯЯ СТАНЦИЯ', 'СТАЛА НАШИМ ДОМОМ.'),
    ('МАМА ГОВОРИЛА, ЧТО ТРУБЫ', 'ПОМНЯТ ГОЛОС КАЖДОГО ДОМА.'),
    (),
    ('КАЖДЫЙ ВЕЧЕР Я СТУЧАЛА.', 'ЧЕТЫРЕ РАЗА. ПОТОМ ЖДАЛА.'),
    ('А СЕГОДНЯ МЕНЯ УСЛЫШАЛИ.',),
    ('ИЗ СТАРОГО ЦЕХА ОТВЕТИЛ ПРЕСС.',),
    ()
]
# 0 transparent, 1 black matte, 2..6 steel, 7..10 amber, 11..14 current,
# 15 isolated subtitle ink. Cold shots use a second grade.
WARM='030610 030610 0d1327 20223f 383c5e 61718b 98b6bf 68283b b44136 f38238 ffdb85 0c485c 13899b 26e6cb cdfff0 ffeaca'
COLD='030610 030610 081326 102642 214359 416279 7997a1 422137 803036 e66132 ffb457 09364b 136480 1cbfbf b5faff d0f6ff'

def blank():
    return [bytearray(256) for _ in range(256)]

def rect(x,y,w,h,c):
    a,b=max(x,0),min(x+w,256)
    if a<b:
        for row in pic[max(y,0):max(y+h,0)]:
            row[a:b]=bytes([c])*(b-a)

def dot(x,y,c):
    if 0<=x<256 and 0<=y<256: pic[y][x]=c

def line(x,y,u,v,c,w=1):
    n=max(abs(u-x),abs(v-y),1)
    for i in range(n+1):
        rect(x+(u-x)*i//n,y+(v-y)*i//n,w,w,c)

def disk(x,y,r,c):
    for k in range(-r,r+1):
        d=isqrt(r*r-k*k)
        rect(x-d,y+k,d*2+1,1,c)

def label(y,s,c,z=1):
    check(s, 256//(7*z))
    for n,ch in enumerate(s):
        if ch==' ': continue
        for j,v in enumerate(bytes.fromhex(font[ch])):
            for k in range(5):
                if v&(16>>k): rect(128+(7*n-7*len(s)//2+k+1)*z,y+j*z,z,z,c)

def pipe(x,y,w,h):
    for off,col in enumerate((1,5,6,4,3,2,1)):
        rect(x,y+off*h//7,w,h-off*h//7,col)
    for k in range(x+12,x+w-5,56):
        rect(k,y-2,7,h+4,1)
        rect(k+1,y-1,4,h+2,4)
        rect(k+2,y,1,h-2,6)

def wheel(x,y,r,f):
    for a,c in ((r,1),(r-3,5),(r-5,2),(r-8,11),(r-10,1)):
        disk(x,y,a,c)
    for k in range(12):
        t=(k+f/4)*pi/6
        dx,dy=round((r-6)*cos(t)),round((r-6)*sin(t))
        if k%2==0: line(x-1,y-1,x+dx-1,y+dy-1,4,3)
        rect(x+dx-1,y+dy-1,3,3,13 if k%3==0 else 6)
    for a,c in ((9,1),(7,12),(5,2),(3,14)): disk(x,y,a,c)

def skyline(cold):
    for j,c in enumerate((2,3,4,5 if cold else 7,4 if cold else 8,3 if cold else 9)):
        rect(0,20+j*21,256,180,c)
    disk(185,76,30,6 if cold else 10)
    for i in range(6): rect(151,78+i*5,69,1+i//2,4 if cold else 8)
    for i in range(40):
        dot((i*73)%256,26+i*7%40,5)
    for i in range(32):
        h=24+i*29%46
        rect(i*8,162-h,9,h,3 if cold else 7)
    for i in range(16):
        x=i*16
        y=82+i*37%52
        rect(x,y,15,180-y,2)
        rect(x+1,y,2,180-y,4)
        rect(x+4,y-8,6,8,2)
        rect(x+6,y-16,1,12,2)
        for j in range(y+4,166,7):
            rect(x+5,j,6,2,3 if cold else (9 if j%3 else 10))
    for i in range(8):
        x=i*32
        rect(x,140+i%3*6,28,40,1)
        rect(x+3,145+i%3*6,19,1,4 if cold else 12)

def factory():
    rect(0,0,256,224,2)
    for x in range(0,256,32):
        rect(x,26,27,148,3)
        rect(x+2,26,2,148,4)
        for y in range(34,176,24):
            rect(x+6,y,16,19,1)
            for j in range(3): rect(x+8,y+3+5*j,12,2,11)
    pipe(0,52,256,10)
    pipe(0,133,256,17)
    for x in range(0,256,64):
        line(x,36,x+64,111,1,5)
        line(x,35,x+64,110,5)

def girder(x):
    rect(x,20,19,164,1)
    for k,c in ((1,4),(3,3),(15,5)): rect(x+k,20,2,164,c)
    for y in range(32,178,32):
        rect(x-3,y,25,8,2)
        rect(x-3,y,25,1,6)
        for k in (1,14): rect(x+k,y+3,3,2,5)

def city(f,cold):
    for x in (11,225):
        girder(x)
    for i in range(256):
        y=34+i*(256-i)//480
        if not cold or i<94 or i>156:
            rect(i,y,1,2,1)
            if not cold and i%32==f*8: rect(i,y,4,2,13)
    for x in (37,52,201):
        y=108+x%17
        rect(x,y,11,52,1)
        rect(x+2,y,2,52,4)
        for j in range(2): rect(x-1,y+4+j*9,13,3,7 if cold else 9)
        if not cold:
            for j in range(4):
                disk(x+5+(j+f)%4,y-6-j*6-f,3+j,5 if j<2 else 4)
    rect(0,155,256,24,1)
    for i in range(0,256,8): rect(i,147,1,8,1)
    rect(0,146,256,2,1)
    pipe(0,160,256,12)
    if not cold:
        # Windows of the elevated train pass behind the guard rail.
        for x in range(-48+12*f,256,48):
            rect(x,130,46,16,2)
            rect(x+2,130,42,1,6)
            rect(x,144,46,2,8)
            for k in range(4):rect(x+3+10*k,134,8,6,10 if k!=2 else 9)
    if cold:
        line(95,84,92+f,107,1,2)
        for j in range(20): line((j*37)%256,28+(j*43+f*7)%129,(j*37)%256-2,34+(j*43+f*7)%129,5)

def tower(f):
    for w,y in ((106,151),(82,132),(60,65),(32,44),(12,29)):
        x=128-w//2
        rect(x,y,w,177-y,1)
        rect(x+2,y,w-4,2,5)
        rect(x+4,y,2,177-y,4)
        rect(x+w-6,y,2,177-y,11)
    for i in range(8):
        rect(99+i*8,129,4,39,11)
        rect(99+i*8,129+f*7,4,7,13)
    wheel(128,87,42,f)
    for k in range(8):
        x=10+k*31
        rect(x,158,18,16,1)
        rect(x+2,161,14,7,12)
        rect(x+4,163,10,3,14 if k%4==f else 13)

def girl(f):
    # Three-quarter profile, heavy coat, copper hair and an oversized wrench.
    for x in (57,82):
        rect(x,142,17,29,1)
        rect(x,167,23,8,2)
        rect(x+1,167,19,2,5)
    disk(71,129,29,1)
    rect(44,125,56,28,1)
    rect(50,121,43,28,11)
    rect(54,125,9,23,12)
    rect(87,125,3,22,13)
    disk(71,82,35,1)
    disk(73,80,32,7)
    disk(78,79,29,8)
    disk(87,88,22,9)
    rect(91,75,16,27,10)
    rect(105,90,6,5,10)
    # Fringe, cheek, scarf folds and a pair of steel clasps.
    line(89,74,98,78,7,2)
    rect(97,92,3,2,9)
    rect(102,99,5,1,7)
    line(82,118,78,145,5,2)
    for y in (126,138):rect(72,y,8,3,6)
    disk(99,86,3,1)
    dot(100,85,14)
    for i in range(5):
        line(55+8*i,62,70+7*i,75-i,7,6)
    disk(53,91,16,7)
    disk(49,104,11,8)
    line(48,53,85,49,9,4)
    rect(43,68,31,9,1)
    disk(71,72,12,2)
    disk(71,72,9,5)
    disk(71,72,6,1)
    rect(68,70,7,3,13)
    for i in range(4): rect(43+i*2,106+i*3,59-i*2,4,9 if i==0 else 8)
    x,y=((136,66),(153,80),(133,58),(141,69))[f]
    line(78,125,117,118,1,13)
    line(79,125,117,118,12,9)
    line(112,134,x,y,1,8)
    line(114,134,x+2,y,6,4)
    disk(x+3,y,11,5)
    disk(x+7,y-4,6,2)
    disk(122,120,9,1)
    disk(123,119,6,5)
    for i,c in enumerate((1,4,6,5,3,2,1)): rect(167+5*i,24,6,152,c)
    for k in (37,129):
        rect(162,k,46,12,1)
        rect(164,k+1,42,6,5)
    if f==1:
        for i in range(3): line(158,75,145+9*i,57,10)

def face(f,awake):
    # Bevelled helmet, gasket, glass and independently lit optics.
    for x in (46,183):
        rect(x,88,28,54,1)
        rect(x+2,92,24,43,7)
        rect(x+5,95,18,33,9)
        for i in range(3): rect(x+8,101+i*7,12,3,1)
    for k,c in enumerate((1,3,6,5,4,2)):
        x=60+k*3
        y=34+k*3
        rect(x,y+12,256-2*x,110-k*6,c)
        rect(x+12,y,232-2*x,132-k*6,c)
        for j in range(12): rect(x+12-j,y+j,232-2*x+2*j,1,c)
    rect(82,40,92,6,6)
    rect(114,36,28,29,1)
    rect(119,37,18,25,9)
    for i in range(3): rect(122,42+6*i,12,3,7)
    for i,c in enumerate((1,5,11,1)):
        rect(66+i*3,69+i*3,124-i*6,64-i*6,c)
    for x in (101,154):
        disk(x,100,14,2)
        if awake:
            h=(3,6,10,10)[f]
            rect(x-8,100-h,16,2*h,12)
            rect(x-5,100-h,10,2*h,13)
            rect(x-3,101-h,6,h,14)
        else: rect(x-8,100,16,2,4)
    for x in range(105,152,8): rect(x,140,4,14,1)
    for x in (82,172): disk(x,141,4,6);disk(x,141,2,2)
    for i in range(12): dot(77+i*31%97,49+i*17%16,3)

def render(s,f,robot):
    if s in (0,4): city(f,s==4)
    elif s==1:
        girder(16);girder(219)
        wheel(81,102,39,f)
        for x in (145,167): rect(x,24,13,96,5);rect(x+2,24,3,96,6)
        y=(78,103,127,99)[f]
        rect(130,y,66,23,1)
        rect(133,y+2,60,8,5)
        for x in range(136,192,10): line(x,y+13,x-5,y+18,9,3)
        rect(122,151,82,27,1);rect(126,151,74,3,9)
        if f==2:
            for i in range(7): line(161,150,106+i*18,133+i%3*5,10)
    elif s in (2,3): tower(f)
    elif s==5:
        girder(55);girder(181)
        for x in (94,104,152,162):rect(x,24,2,49,6)
        rect(79,66,98,98,1);rect(83,71,90,5,5)
        rect(88,80,80,61,8);rect(92,83,72,54,9)
        for x,h in ((105,37),(127,23),(150,42)):
            disk(x,135-h,6,1);rect(x-7,141-h,15,h,1)
        for x in range(86,168,12):line(x,148,x+5,143,9,3)
        rect(119,72,18,2,10 if f==0 else 7)
        pipe(0,161,256,11)
    elif s==6: girl(f)
    elif s==7:
        girder(20);girder(211)
        for y in (58,92,126): pipe(0,y,256,24)
        for j in range(4):
            x=f*64+12+j*9
            rect(x,95,6,6,14 if j==3 else 13)
            rect(x,106,6,4,13)
    elif s in (8,9): face(f,s==9)
    elif s==10:
        girder(28);girder(208)
        pipe(0,152,256,18)
        for i in range(8):
            x=16+i*30
            rect(x,53,15,30,1);rect(x+3,56,9,24,11)
            rect(x+4,60,7,16,13 if i%4==f else 12)
        for x in (154,174):
            rect(x,84,11,45,5)
            rect(x+2,84,2,45,6)
        top=(132,111,102,115)[f]
        rect(144,top,52,19,1)
        rect(147,top+2,46,4,5)
        for x in range(151,192,9):line(x,top+9,x-5,top+14,9,3)
        if not f:
            for x in (134,140,198,205):line(170,151,x,135,10)
        for y,row in enumerate(robot[('pulse','edit','look','idle')[f]]):
            for x,ch in enumerate(row):
                if ch!='0':rect(63+4*x,89+4*y,4,4,[0,1,2,4,5,6,14,10,9,8,7,1,3,13,10,14][int(ch,16)])
    else:
        rect(0,24,256,152,1)
        wheel(128,55,26,f)
        for y,s in ((87,'ПРОБУЖДЕНИЕ'),(115,'МАШИНЫ')):
            label(y+3,s,11,3);label(y,s,14,3)
        for i in range(8):
            x=65+i*16
            rect(x,151,13,9,11);rect(x+2,153,9,5,10 if i%4==f else 13)

def generate(tile,palette,robot,glyphs):
    global pic,font
    font=dict(glyphs,**{'.':'000000000404',',':'000000000408','-':'00001f000000','Ъ':'18180e09090e'})
    asm,head,calls=[],[],[]
    for s,lines in enumerate(SCRIPT):
        colors=[tuple(v>>3 for v in bytes.fromhex(k)) for k in (COLD if 4<=s<=9 else WARM).split()]
        patterns={}
        maps=bytearray()
        for f in range(5):
            pic=blank()
            if f==4:
                if s in (0,2,3,4): skyline(s==4)
                elif s!=11: factory()
            else:
                render(s,f,robot)
                rect(0,0,256,24,1);rect(0,176,256,80,1)
                rect(0,175,256,1,3)
                for j,t in enumerate(lines): label(190+j*13+(6 if len(lines)==1 else 0),t,15)
            for y in range(0,256,8):
                for x in range(0,256,8):
                    raw=b''.join(row[x:x+8] for row in pic[y:y+8])
                    maps.extend(struct.pack('<H',patterns.setdefault(raw,len(patterns))))
        gfx=b''.join(bytes(tile([''.join(format(p,'x') for p in raw[i:i+8]) for i in range(0,64,8)])) for raw in patterns)
        print('shot',s,len(patterns))
        assert len(patterns)<=896
        for suffix,data in [('Map',palette(colors)+maps),('Art',gfx)]:
            name=f'cut{s}{suffix}'
            Path(f'build/{name}.bin').write_bytes(data)
            asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
            head.append(f'extern u8 {name};')
        calls.append(f'    if (!skipFilm) shot({s}, &cut{s}Map, &cut{s}Art, {len(gfx)});')
    with open('build/maps.inc','a') as out: print(*asm,sep='\n',file=out)
    with open('build/cuts.h','w') as out: print(*head,'static void prologue(void) {',*calls,'}',sep='\n',file=out)
