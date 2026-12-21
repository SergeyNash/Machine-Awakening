"""Repair shop wings. Map ledges and collision data share coordinates."""
from pathlib import Path
from struct import pack

def generate(layout,write,Room,tile,asm,header):
    stairs=[[(96,160),(144,128),(192,96),(144,64),(248,112),(312,128),(368,160)],
            [(80,160),(128,128),(176,96),(224,64),(280,96),(336,128),(392,160)]]
    for axis,name in enumerate(('shopX','shopY')):
        header.append('static s16 '+name+'[14]={'+','.join(str(p[axis]) for row in stairs for p in row)+'};')
    for wing,label in enumerate(('drive','relay')):
        data=bytearray()
        for i in range(3):
            cells=layout(Room('TUNNEL'),(4 if wing else 7)+i,True)
            hud=[[95]*32 for _ in range(32)]
            write(hud,1,2,'РЕМЦЕХ',1)
            write(hud,9,2,('ПРИВОД ','РЕЛЕ ')[wing]+str(i+1),1)
            for y in range(28,32): cells[y]=[95]*64
            if not i:
                write(cells,1,10,'X ПУЛЬТ',1)
                write(cells,1,12,'A УДАР   X ПУСК',1)
                write(cells,1,14,('2 УДАРА','3 УДАРА')[wing],1)
                write(cells,1,16,'B НАЗАД',1)
                write(cells,22,10,'ВОРОТА',1)
            elif i==1:
                for y in range(24,28): cells[y][14:50]=[95]*36
                if wing: cells[16][4:8]=[4,9,9,4]
                for x,y in stairs[wing]:
                    cells[y//8][x//8:x//8+4]=[4,9,9,4]
                write(cells,2,14,'ВВЕРХ',1)
            else:
                write(cells,8,11,('ВОЛНА','ПРЫЖОК')[wing],1)
                write(cells,38,12,'В ТАКТ',1)
                write(cells,54,14,'ВЫХОД >',1)
                for y in range(18,24): cells[y][58:63]=[6,8,8,8,6]
                cells[17][58:63]=[9]*5
            data.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
            data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
        hud=[[95]*32 for _ in range(32)]
        write(hud,8,2,('ПРИВОД ГОТОВ','РЕЛЕ ГОТОВО')[wing],1)
        data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
        Path('build/'+label+'.bin').write_bytes(data)
        asm.append(f'.section "{label}" superfree\n{label}:\n.incbin "build/{label}.bin"\n.ends')
        header.append('extern u8 '+label+';')
