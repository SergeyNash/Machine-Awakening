"""Industrial line. Reuse tunnel atlas slots, with dedicated machine faces."""
from math import atan2, hypot, tau
from pathlib import Path
from struct import pack
from course import sprites

def generate(layout,write,Room,tile,asm,header):
    data=bytearray()
    for i,(name,end,hints) in enumerate([
        ('ВАГОН',288,[(10,'ВАГОН'),(45,'ПАР')]),
        ('МАГНИТ',288,[(10,'A МАГНИТ'),(45,'СВАРКА')]),
        ('ЛИФТ',248,[(11,'ЛИФТ'),(37,'ПОТОК'),(55,'ВЫХОД >')])]):
        cells=layout(Room('TUNNEL'),7+i,True)
        hud=[[95]*32 for _ in range(32)]
        write(hud,1,1,'РЕАКТОР',1)
        write(hud,10,1,str(i+10)+'/12')
        write(hud,1,2,'ЛИНИЯ',1)
        write(hud,10,2,name)
        for y in range(24,28):
            cells[y][16:end//8]=[95]*(end//8-16)
        cells[24][15]=cells[24][end//8]=4
        for col,label in hints:
            write(cells,col,10,label,1)
        if i==2:
            for y in range(18,24):
                cells[y][58:63]=[6,8,8,8,6]
            cells[17][58:63]=[9]*5
        data.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
        data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    atlas=sprites(tile)
    def face(t,rows):
        assert len(rows)==16 and all(len(r)==16 for r in rows)
        for y in (0,8):
            for x in (0,8):
                ix=(t-64+x//8+y*2)*32
                atlas[ix:ix+32]=tile([r[x:x+8] for r in rows[y:y+8]])
    face(72,['1'*16,'5'*16,'1444444444444441']+['1388888888888831']*4+
         ['13aaa311113aaa31']*2+['1355510000155531']*3+['1000010000100001']*4)
    for f in range(2):
        face(100+2*f,[''.join('5' if (x+y+f)%7==0 else '4' if (x*x+y+3*f)%7<3 else '0'
             for x in range(16)) for y in range(16)])
        def blade(x,y):
            r=hypot(x,y)
            return ('1' if r>7 else '5' if r<2 else '4' if
                    (atan2(y,x)*4/tau+f/2+r/15)%1<0.5 else '2')
        face(136+2*f,[''.join(blade(x-7.5,y-7.5) for x in range(16)) for y in range(16)])
    face(104,['00000'+('008580' if y%4<2 else '085800')+'00000' for y in range(16)])
    data.extend(atlas)
    hud=[[95]*32 for _ in range(32)]
    write(hud,8,2,'ЛИНИЯ ПРОЙДЕНА',1)
    data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    assert len(data)==23552
    Path('build/mill.bin').write_bytes(data)
    asm.append('.section "mill" superfree\nmill:\n.incbin "build/mill.bin"\n.ends')
    header.append('extern u8 mill;')
