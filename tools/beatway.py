"""Beatway maps and sprite atlas. The HUD stays independent of stage lighting."""
from pathlib import Path
from struct import pack
from course import sprites

def steps(hud,write,n):
    for i in range(n):
        write(hud,(20+3*i if n==4 else 16+2*i),1,str(i+1))

def generate(layout,write,Room,tile,asm,header):
    data=bytearray()
    for i,name in enumerate(('ТАКТ','БАС','БЕГ')):
        cells=layout(Room('TUNNEL'),7+i,True)
        hud=[[95]*32 for _ in range(32)]
        write(hud,1,1,"4/8   5/8");write(hud,5,1,">",1)
        write(hud,1,2,'ПУЛЬС',1)
        write(hud,9,2,str(i+1)+'/3 '+name,1)
        steps(hud,write,4)
        if i==0:
            for y in range(24,28):
                cells[y][14:32]=[95]*18
            write(cells,9,12,'A В ТАКТ',1)
            write(cells,40,12,'ВОЛНА',1)
        if i==1:
            write(cells,5,12,'БАС',1)
            write(cells,27,10,'ПРЫЖОК',1)
            write(cells,41,10,'A ИЛИ B',1)
            write(cells,38,12,'2 УДАРА В ТАКТ',1)
        if i==2:
            write(cells,5,12,'БЕГИ >',1)
            write(cells,54,13,'ВЫХОД >',1)
            for y in range(18,24): cells[y][58:63]=[6,8,8,8,6]
            cells[17][58:63]=[9]*5
        data.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
        data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    hud=[[95]*32 for _ in range(32)]
    write(hud,7,2,'ПУЛЬС ПОЙМАН',1)
    data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
    atlas=sprites(tile)
    def icon(t,rows):
        assert len(rows)==16 and all(len(r)==16 for r in rows)
        for y in (0,8):
            for x in (0,8):
                ix=(t-64+x//8+y*2)*32
                atlas[ix:ix+32]=tile([r[x:x+8] for r in rows[y:y+8]])
    for t,c in [(72,'7'),(76,'8'),(96,'3')]:
        icon(t,['0'*16]*2+['00'+'1'*12+'00','01'+c*12+'10']+
             ['01'+c*2+('5' if c!='3' else '2')*8+c*2+'10']*6+
             ['01'+c*12+'10','00'+'1'*12+'00']+['0'*16]*4)
    icon(108,['00000a8558a00000']*16)
    icon(110,[''.join('5' if y==h else '7' if y>h else '0'
              for h in (14,12,10,7,4,1,4,8,11,8,4,2,6,9,12,14)) for y in range(16)])
    icon(128,['0000111111110000','0001777777771000','0017322222237100']+
         ['0017355555237100']*3+['0001777777771000','0000111111110000']+
         ['0017717337177100']*4+['0000177777710000']+['0001710000171000']*3)
    icon(130,['1111111111111111','1555555555555551','1433333333333331']+
         ['1427777777777721']*5+['1433333333333331']+['1aa8811aa8811aa1']*4+
         ['1555555555555551','1333333333333331','1111111111111111'])
    icon(132,[''.join('1' if abs(x-k)<2 else '5' if x==k+2 else
                      '3' if y in (0,15) else '8' if (x+y)%8<4 else '2'
                      for x in range(16)) for k in (8,7,6,5,7,9,10,9,8,7,6,5,6,7,8,8)])
    for t,digit in [(134,('111','101','101','101','111')),(136,('010','110','010','010','111'))]:
        rows=['0'*16]*3
        for a,b,c in zip(digit,('0001','0010','0100','1000','0000'),('111','001','111','100','111')):
            rows+=['111'+(a+b+c).replace('1','5').replace('0','1')+'111']*2
        icon(t,rows+['0'*16]*3)
    # The same two glyphs represent a module in the level and its HUD slot.
    for t,c in [(102,'7'),(104,'3')]:
        note=['0000000000000000','0000000000111100','0000000111cccc10',
              '0000001ccccccc10','0000001cc1111100']+['0000001cc1000000']*4+[
              '0001111cc1000000','001cccccc1000000','01c55cccc1000000',
              '01cccccc10000000','001cccc100000000','0001111000000000','0000000000000000']
        icon(t,[row.replace('c',c).replace('5','5' if t==102 else '3') for row in note])
    data.extend(atlas)
    assert len(data)==23552
    Path('build/beatway.bin').write_bytes(data)
    asm.append('.section "beatway" superfree\nbeatway:\n.incbin "build/beatway.bin"\n.ends')
    header.append('extern u8 beatway;')
