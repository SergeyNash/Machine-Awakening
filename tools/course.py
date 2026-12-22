"""Platforming tunnel. All coordinates in native SNES pixels."""
from math import hypot, atan2, cos, sin, tau
from pathlib import Path
from struct import pack


def sprites(tile):
    frames=[]
    for phase in range(4):
        rows=[]
        for y in range(16):
            row=''
            for x in range(16):
                u,v=x-7.5,y-7.5
                d=hypot(u,v)
                tooth=(atan2(v,u)*10/tau+phase/4)%1
                row+=('0' if d>6+2.4*tooth else '5' if d>5.6 else
                      '3' if d>4.7 else '1' if d>3.7 else
                      '8' if d>2.5 else 'e' if d>1 else '1')
            rows.append(row)
        frames.append(rows)
    frames.append([''.join('5' if abs(x%8-3.5)<.5+y/8 else
                           'a' if abs(x%8-3.5)<1+y/5 else '0'
                           for x in range(16)) for y in range(13)] +
                  ['8881888188818881','1333333333333331','1111111111111111'])
    frames.append(['1111111111111111','1554444444444431','1433333333333321',
                   '1421111111111221']+
                  ['1421'+''.join('8' if (x+y)%6<3 else '1' for x in range(8))+'1221'
                   for y in range(8)]+['1421111111111221','1333333333333321',
                    '1222222222222221','1111111111111111'])
    frames.append(['0000000330000000','0000001551000000','0000001221000000',
                   '0000001551000000']*4)
    for warning in (False,True):
        frames.append(['0'*16]*12+['0008800000088000','0080000000000800',
                       '0' + ('a' if warning else '8')*14+'0','0111111111111110'])
    frames.append(['1'*16,'5444444444444445','4333333333333334']+
                  ['4211'+''.join('8' if (x+y)%8<4 else '1' for x in range(8))+'1124'
                   for y in range(10)]+['4333333333333334','3222222222222223','1'*16])
    for color in ('7','8','a','f'):
        frames.append(['1'*16,'5'*16,color*16,'1333333333333331','14b1b1b1b1b1b141',
                       '1322222222222231','0111111111111110']+['0'*16]*9)
    for f in range(4):
        frames.append([''.join('0' if y<int(2+sin((x+4*f)*tau/16)*1.5) else
                               '5' if y<3 else 'e' if y<5 else
                               '8' if (x+y*2+f*4)%16<6 else 'a' for x in range(16))
                       for y in range(16)])
    frames.append([''.join('9' if (x+2*y)%16<6 else 'a' for x in range(16)) for y in range(16)])
    frames.append(['0000000000000000']*4+['0000001111000000','0000015443100000',
                   '0000141881410000','0000141881410000','0000013333100000',
                   '0000001111000000']+['0'*16]*6)
    data=bytearray(3*1024)
    for i,rows in enumerate(frames):
        for y in (0,8):
            for x in (0,8):
                idx=(i//8)*32 + i%8*2 + (y//8)*16 + x//8
                data[idx*32:idx*32+32]=tile([r[x:x+8] for r in rows[y:y+8]])
    assert len(data)==3072 and len(frames)<=24
    return data


def generate(layout,write,Room,tile,asm,header):
    # The pendulum swings on a fixed-length chain. Platforms are diametrically opposed.
    angles=[tau*i/156 for i in range(156)]
    tables={
        'bobX':[round(60*sin(1.08*sin(a))) for a in angles],
        'bobY':[round(60*cos(1.08*sin(a))) for a in angles],
        'orbitX':[round(42*cos(a)) for a in angles],
        'orbitY':[round(20*sin(a)) for a in angles],
    }
    for name,values in tables.items():
        header.append('static s16 '+name+'[156]={'+','.join(map(str,values))+'};')
    assets=bytearray()
    for i in range(3):
        cells=layout(Room('TUNNEL'),7+i,True)
        hud=[[95]*32 for _ in range(32)]
        write(hud,1,1,'РЕМЦЕХ',1)
        write(hud,10,1,str(i+10)+'/12')
        write(hud,1,2,'КОНВЕЙЕР',1)
        write(hud,10,2,('ЦЕХ','МОСТ','ПАР')[i])
        for a,b in ([],[(352,448)],[(112,248),(304,432)])[i]:
            for y in range(24,28):
                cells[y][a//8:b//8]=[95]*((b-a)//8)
            cells[24][a//8-1]=cells[24][b//8]=4
        if i==0:
            write(cells,6,12,'A ПРЫЖОК',1)
            write(cells,43,11,'ГРУЗ',1)
        elif i==1:
            write(cells,24,12,'ЖДИ',1)
            write(cells,42,12,'БЕГИ',1)
        else:
            write(cells,11,11,'ПЛАТФОРМЫ',1)
            write(cells,41,12,'ПАР',1)
            write(cells,55,15,'ВЫХОД >',1)
            for y in range(18,24):
                cells[y][58:63]=[6,8,8,8,6]
            cells[17][58:63]=[9]*5
        assets.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
        assets.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    assets.extend(sprites(tile))
    assert len(assets)==3*6144+3072
    hud=[[95]*32 for _ in range(32)]
    write(hud,8,2,'КОНВЕЙЕР ЗАПУЩЕН',1)
    assets.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    Path('build/course.bin').write_bytes(assets)
    asm.append('.section "tunnel" superfree\ntunnel:\n.incbin "build/course.bin"\n.ends')
    header.append('extern u8 tunnel;')
