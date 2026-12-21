"""Generate four synchronized Mode 1 animation frames per interlude."""
import struct
from pathlib import Path
from russian import check
from math import isqrt

SCRIPT = [
    ('РЕМЦЕХ   СЕГОДНЯ', 'ЧЕТЫРЕ УДАРА В ТРУБЕ. ПАУЗА.', 'Я РОБОТ. МЕНЯ РАЗБУДИЛИ.', 'ОТВЕЧУ НА ПРЕССЕ.'),
    ('ОТВЕТ', 'Я ОТВЕТИЛ УДАРАМИ ПРЕССА.', 'ВНИЗУ МИГНУЛО ОКНО. ТАМ ЛЮДИ!', 'БЕЗ ТОКА ЛИФТ НЕ ПОДНЯТЬ.'),
    ('СВЯЗЬ', 'Я МАША. ЭТО Я СТУЧАЛА.', 'МЫ НА НИЖНЕЙ СТАНЦИИ.', 'ЗАПУСТИ ВСЕ ВОСЕМЬ УЗЛОВ!'),
    ('ЛИФТ', 'ШЕСТЬ УЗЛОВ УЖЕ В СТРОЮ.', 'ЛЮДИ В КАБИНЕ. МАША СТУЧИТ.', 'ОСТАЛИСЬ ВСПЛЕСК И ЯДРО.'),
    ('РАССВЕТ', 'ЛИФТ ВЫВЕЗ ЛЮДЕЙ НАВЕРХ.', 'МАША СТУЧИТ ПО МОЕЙ ЛАДОНИ.', 'ЧЕТЫРЕ УДАРА. Я ОТВЕЧАЮ.'),
    ('ГОРОД   ДЕСЯТЬ ЛЕТ НАЗАД', 'ВОСЕМЬ УЗЛОВ ПИТАЛИ ГОРОД.', 'БАШНЯ ЗАДАВАЛА ИМ ОБЩИЙ ТАКТ.', 'ОДНАЖДЫ ОНА ПРОПУСТИЛА УДАР.'),
    ('НИЖНЯЯ СТАНЦИЯ', 'УЗЛЫ ВСТАЛИ. ЛИФТ ЗАМЕР.', 'ЛЮДИ ОБЖИЛИ СТАНЦИЮ ВНИЗУ.', 'СВЕРХУ НИКТО НЕ ОТВЕЧАЛ.'),
]


def generate(tile, palette, robot, glyphs):
    font = dict(glyphs, **{'!':'040404040004','.':'000000000404', '?':'0e1102040004','Ъ':'18180e09090e'})
    asm, header, cases = [], [], []
    for scene, lines in enumerate(SCRIPT):
        colors = [(1,2,4),(2,3,7),(4,6,12),(5,10,16),(7,16,22),(11,22,25),
                  (24,29,30),(31,20,6),(31,12,4),(30,6,3),(5,30,25),(31,30,20),
                  (12,6,17),(17,8,17),(24,10,14),(30,15,12)]
        if scene == 4:
            colors[2:5] = [(11,6,18),(20,9,16),(30,15,12)]
        tiles, maps = {}, bytearray()
        for f in range(4):
            pic = [bytearray(256) for _ in range(256)]

            def box(x,y,w,h,c):
                a,b=max(0,x),min(256,x+w)
                if b>a:
                    for row in pic[y:y+h]:
                        row[a:b]=bytes([c])*(b-a)

            def disc(x,y,r,c):
                for i in range(-r,r+1):
                    d=isqrt(r*r-i*i)
                    box(x-d,y+i,2*d+1,1,c)

            def text(y,s,c):
                check(s, 30)
                for n,ch in enumerate(s):
                    if ch==' ': continue
                    for j,v in enumerate(bytes.fromhex(font[ch])):
                        for k in range(5):
                            if v & (16>>k):
                                box(128-4*len(s)+8*n+k+1,y+j,1,1,c)

            def bot(x,y,z):
                pose = 'edit' if scene==4 else ('blink' if f==3 else 'idle')
                for j,row in enumerate(robot[pose]):
                    for i,p in enumerate(row):
                        if p!='0':
                            ink=[0,0,2,4,5,6,7,10,8,9,9,1,3,7,11,11][int(p,16)]
                            box(x+i*z,y+j*z,z,z,ink)

            box(0,24,256,104,2)
            box(0,64,256,64,3)
            box(0,88,256,40,4)
            for i in range(32):
                box((i*101)%256,28+(i*i*31+i*3)%50,1,1,6 if i%4==f else 5)
            if scene==5:
                # The tower sends a pulse along the overhead power lines.
                for j,col in enumerate((2,12,13,14,15,9)):
                    box(0,44+j*12,256,12,col)
                disc(183,76,26,11)
                for j in range(4): box(154,81+j*5,58,1+j,14)
                for i in range(32):
                    h=12+i*13%25
                    box(i*8,116-h,8,h,12)
                for i in range(16):
                    x=i*16
                    h=20+i*37%43
                    box(x,128-h,15,h,1)
                    box(x+3,122-h,2,6,1)
                    box(x+1,129-h,2,h-1,3)
                    for j in range(132-h,123,7):
                        box(x+6,j,5,2,7 if (i+j)%3 else 3)
                for x in range(256):
                    y=72+((x%64)*(64-x%64))//64
                    box(x,y,1,3,0)
                    box(x,y+1,1,1,10 if x//16 in (7-f,8+f) else 5)
                for w,y in ((52,104),(40,82),(30,49),(12,37),(2,26)):
                    box(128-w//2,y,w,128-y,0)
                    box(130-w//2,y,2,128-y,5)
                for x in (118,124,130,136): box(x,87,2,39,10 if f==0 else 4)
                for r,c in ((25,0),(23,5),(21,1),(18,7),(16,0),(12,3),(10,0),(5,10)):
                    disc(128,62,r,c)
                for dx,dy in ((0,-15),(15,0),(0,15),(-15,0)):
                    disc(128+dx,62+dy,2,11)
                box(0,121,256,7,0)
                for i in range(8): box(12+30*i,123,22,2,10 if i in (3-f,4+f) else 4)
            elif scene==6:
                # Looking up the shaft from the occupied station.
                for x in range(0,256,32):
                    box(x,24,28,104,1)
                    box(x+2,24,2,104,4)
                    for y in range(30,124,24): box(x+6,y,18,3,3)
                box(74,24,108,104,0)
                for x in (76,175):
                    box(x,24,4,104,5)
                    for y in range(26,128,12): box(x,y,4,3,2)
                for x in (103,116,139,152): box(x,24,2,28,4)
                box(86,49,84,66,4)
                box(88,51,80,62,1)
                box(92,56,72,48,8)
                box(94,59,68,42,7)
                for x in (96,155): box(x,59,4,42,9)
                for x,h in ((110,25),(146,29),(126,17)):
                    disc(x,99-h,5,1)
                    box(x-6,104-h,13,h,1)
                for x in (89,164): box(x,54,2,49,6)
                for i in range(10): box(89+8*i,107,4,4,7)
                for x in (18,196):
                    box(x,41,40,26,0)
                    for i in range(4): box(x+5+i*8,46,5,15,9 if f==0 else 3)
                for i in range(12): box((i*71)%256,26+(i*29+f*3)%94,1,2,6)
                box(0,114,256,14,1)
                box(0,115,256,2,5)
                for i in range(16): box(i*16,121,12,3,3)
            elif scene in (1,4):
                disc(180,63 if scene==1 else 82,24,6 if scene==1 else 11)
                for i in range(16):
                    top=64+(i*37%5)*8
                    box(16*i,top,15,128-top,1)
                    box(16*i+3,top-5,2,5,1)
                    for j in range(top+4,120,8):
                        box(16*i+4,j,6,2,7 if scene==4 and (i+j)%4<=f else 2)
                if scene==1:
                    box(96,44,48,84,0)
                    for y in range(52,119,12):
                        for x in range(102,140,10):
                            box(x,y,6,7,11 if (x,y)==(122,76) else 3)
                else:
                    # A child taps on the maintenance unit's outstretched hand.
                    bot(82,64,4)
                    box(131,100,24,5,5)
                    disc(166,88,8,0)
                    box(158,87,9,7,7)
                    box(160,88,2,2,0)
                    box(161,96,10,19,8)
                    box(161,115,4,13,0)
                    box(168,115,4,13,0)
                    for i in range(12):
                        box(161-i,99-i*(f%2)//2,2,3,0)
            elif scene==3:
                for x in (0,32,192,224):
                    box(x,24,30,104,1)
                    box(x+3,24,3,104,5)
                    for i in range(6):
                        box(x+10,25+i*18,14,3,7 if i%4==f else 3)
                for x in (84,124,164): box(x,24,3,60,0)
                box(70,62,116,63,0)
                box(74,66,108,3,7)
                for x in range(78,180,18):
                    box(x,74,14,32,4)
                    disc(x+7,90,4,1)
                    box(x+2,95,11,11,1)
                box(74,112,108,5,5)
            else:
                for x in (8,24,216,232):
                    box(x,24,12,104,1)
                    box(x+2,24,2,104,5)
                if scene==0:
                    bot(38,39,5)
                else:
                    for r,c in ((40,1),(35,5),(32,1),(27,3),(22,1),(13,4),(9,0)):
                        disc(79,78,r,c)
                    disc(79,78,3+f,10)
                box(126,55,80,48,1)
                box(128,57,76,44,0)
                for i in range(32):
                    h=(1,3,8,15,7,4,2,1)[(i-f*2)%8]
                    box(134+2*i,79-h,1,2*h,10)
            # Eight relays under the scene track the actual campaign milestones.
            for k in range(8):
                box(65+16*k,130,13,9,1)
                box(67+16*k,132,9,5,10 if scene==5 or (k<scene*2 and scene<5) else 3)
            if scene==0:
                box(118,108,98,10,1)
                box(118,110,98,3,5)
                for k in range(4):
                    box(131+21*k,107,6,12,15 if k==f else 4)
            if scene==2:
                for k in range(4):
                    box(132+k*18,106,14,4,7 if k<=f else 3)
            if scene==3:
                box(118,76,3,28,1)
                box(117,91,5,6,7)
            box(0,128,256,1,5)

            text(10,lines[0],7)
            for i,line in enumerate(lines[1:]): text(150+14*i,line,6)
            text(202,'START   ПРОПУСТИТЬ',5)
            for y in range(0,256,8):
                for x in range(0,256,8):
                    pattern=bytes(tile([''.join(format(v,'x') for v in row[x:x+8]) for row in pic[y:y+8]]))
                    maps.extend(struct.pack('<H',tiles.setdefault(pattern,len(tiles))))
        assert len(tiles)<=512
        name=f'film{scene}'
        data=palette(colors)+maps+b''.join(tiles)
        Path(f'build/{name}.bin').write_bytes(data)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
        cases.append(f'    case {scene}: showFilm(&{name}, {len(tiles)*32}, id); break;')
    with open('build/maps.inc','a') as out:
        print(*asm,sep='\n',file=out)
    with open('build/level.h','a') as out:
        print(*header,'static void showFilm(u8 *, u16, u16);','static void film(u16 id) {','    switch (id) {',*cases,'    }','}',sep='\n',file=out)
