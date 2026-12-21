"""Generate ledges, holes and collision tables from one profile per bay."""
from pathlib import Path
from struct import pack

def generate(layout,write,Room,tile,asm,header):
    data=bytearray()
    ledges=[
        [(96,160),(144,128),(192,96),(144,64),(248,112),(312,128),(376,160)],
        [(96,160),(144,128),(192,96),(240,64),(296,96),(352,128),(400,160)],
        [(80,160),(128,128),(176,96),(232,88),(280,64),(336,96),(392,128)]]
    holes=[[],[(112,416)],[(144,184),(304,344)]]
    for axis,name in enumerate(('ledgeX','ledgeY')):
        header.append('static s16 '+name+'[21]={'+','.join(str(p[axis]) for row in ledges for p in row)+'};')
    for axis,name in enumerate(('holeL','holeR')):
        header.append('static s16 '+name+'[6]={'+','.join(str(p[axis]) for row in holes for p in (row+[(0,0)]*2)[:2])+'};')
    for i,name in enumerate(('ОБХОД','ШАХТА','МОСТ')):
        cells=layout(Room('TUNNEL'),7+i,True)
        hud=[[95]*32 for _ in range(32)]
        write(hud,1,1,"3/8   4/8");write(hud,5,1,">",1)
        write(hud,1,2,'ЯРУСЫ',1)
        write(hud,9,2,str(i+1)+'/3 '+name)
        for y in range(28,32):
            cells[y]=[95]*64
        for a,b in holes[i]:
            for y in range(24,28):
                cells[y][a//8:b//8]=[95]*((b-a)//8)
        for x,y in ledges[i]:
            cells[y//8][x//8:x//8+4]=[4,9,9,4]
        if i==0: write(cells,3,14,'A ВВЕРХ',1)
        if i==2:
            write(cells,55,14,'ВЫХОД >',1)
            for y in range(18,24): cells[y][58:63]=[6,8,8,8,6]
            cells[17][58:63]=[9]*5
        data.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
        data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    hud=[[95]*32 for _ in range(32)]
    write(hud,7,2,'ЯРУСЫ ПРОЙДЕНЫ',1)
    data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    from course import sprites
    atlas=sprites(tile)
    def icon(t,rows):
        for y in (0,8):
            for x in (0,8):
                ix=(t-64+x//8+y*2)*32
                atlas[ix:ix+32]=tile([r[x:x+8] for r in rows[y:y+8]])
    for t,color in [(72,'8'),(74,'7'),(76,'2')]:
        def gem(d):
            return '0' if d>7 else '1' if d>6 else color if d>4 or d<3 else '5' if t!=76 else '3'
        icon(t,[''.join(gem(abs(x-7.5)+abs(y-7.5)) for x in range(16)) for y in range(16)])
    for t,c in [(96,'8'),(98,'7')]:
        icon(t,['0000111111110000','0001'+c*8+'1000','0011111111111100',
                '0015555555555100','0015111111113100']+
                ['00151'+c*6+'13100']*4+
                ['0015111111113100','0013333333333100','0000115555110000',
                 '0000113333110000','0011111111111100','0155555555555510','1111111111111111'])
    data.extend(atlas)
    assert len(data)==23552
    Path('build/shaft.bin').write_bytes(data)
    asm.append('.section "shaft" superfree\nshaft:\n.incbin "build/shaft.bin"\n.ends')
    header.append('extern u8 shaft;')
