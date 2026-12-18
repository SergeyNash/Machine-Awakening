"""Palette ramps and four VU tiles for the SERVICE power sequence."""
from struct import pack
from pathlib import Path
import service
import skyline


def generate(asm,header,tile):
    cold = [(1,3,7),(3,7,13),(17,22,25),
            (1,3,7),(3,7,13),(3,5,8),
            (1,3,6),(2,4,8),(3,6,10)]
    live = skyline.COLORS.copy()
    live[5]=(17,10,4)
    dawn = [(12,5,17),(31,12,15),(31,29,23),
            (7,4,12),(31,12,15),(31,26,10),
            (3,3,8),(6,6,13),(8,18,23)]
    steel = service.STEEL
    night = [(r*2//3,g*3//4,b*4//5) for r,g,b in steel]
    # Keep safety stripes legible even when the nearby lamps are dark.
    night[12:] = [(3,6,9),(7,5,4),(16,9,3),(20,13,6)]
    partial = steel[:13]+[(12,6,3),(21,12,4),(25,16,6)]
    warm = steel[:5]+[(7,6,11),(10,8,14),(14,10,16),(18,13,17),
                      (21,16,20),(26,21,21),(31,26,21),(9,31,30),
                      (21,9,3),(31,18,4),(31,29,14)]
    data=bytearray()
    for sky0,sky1,metal0,metal1 in ((cold,live,night,partial),(live,dawn,partial,warm)):
        for t in range(0 if not data else 1,17):
            for a,b in ((sky0,sky1),(metal0,metal1)):
                for i,(start,end) in enumerate(zip(a,b)):
                    if len(a)==9 and i in (0,3,6): data.extend(bytes(2))
                    color=[(u*(16-t)+v*t)//16 for u,v in zip(start,end)]
                    data.extend(pack('<H',color[0]+32*color[1]+1024*color[2]))
                data.extend(bytes(8 if len(a)==9 else 0))
    assert len(data)==33*64
    for y0 in (0,8):
        for bars in ((2,4,3,1),(3,6,4,2),(5,7,6,4),(7,5,3,6)):
            for x0 in (0,8):
                rows=[]
                for y in range(y0,y0+8):
                    rows.append(''.join(('7' if y>5 else '8') if
                        x%4!=3 and y%2==0 and 16-y<=2*bars[x//4] else '1'
                        for x in range(x0,x0+8)))
                data.extend(tile(rows))
    Path('build/wake.bin').write_bytes(data)
    asm.append('.section "wake" superfree\nwake:\n.incbin "build/wake.bin"\n.ends')
    header.append('extern u8 wake;')
