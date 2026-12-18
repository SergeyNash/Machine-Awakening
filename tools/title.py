"""Unique 4bpp title panorama in VRAM otherwise used by level sections."""
from math import isqrt, sin, pi
from random import Random
from pathlib import Path
from russian import check


def generate(cells, font, tile, palette, asm, header):
    rng = Random(21)
    pixels = [bytearray(256) for _ in range(80)]

    def rect(x, y, w, h, color):
        a,b = max(0,x), min(256,x+w)
        if b>a:
            for row in pixels[max(0,y):max(0,y+h)]:
                row[a:b] = bytes([color])*(b-a)

    for y in range(80):
        rect(0,y,256,1,1+min(4,y//13))
    for _ in range(70):
        rect(rng.randrange(256), rng.randrange(42), 1,1, rng.choice([6,8]))
    for y in range(-32,33):
        w = isqrt(1024-y*y)
        if y<0 or y%5:
            rect(205-w,41+y,2*w+1,1,11-min(2,(y+32)//22))
    for x in range(0,256,8):
        y = rng.randrange(34,63)
        rect(x,y,7,48,3)
        rect(x+1,y-5,1,6,3)
    for x in range(0,256,16):
        y = rng.randrange(41,63) if 32<x<220 else rng.randrange(22,44)
        rect(x,y,14,60,1)
        rect(x+1,y-6,9,6,1)
        rect(x+4,y-15,1,13,1)
        rect(x+4,y-16,1,1,10)
        rect(x+1,y,2,42,2)
        for v in range(y+3,75,5):
            for u in (4,8,11):
                rect(x+u,v,2,1,rng.choice([2,2,3,7,10]))
    for x in range(256):
        rect(x,9+int(21*sin(pi*x/256)),1,1,1)
        rect(x,13+int(25*sin(pi*x/256)),1,1,1)
    for x in (8,239):
        rect(x,4,9,76,1)
        rect(x+1,5,1,68,6)
        for y in range(8,78,10):
            rect(x-2,y,13,2,1)
            rect(x+3,y+1,3,1,10)
    rect(0,75,256,5,1)
    rect(0,77,256,1,6)

    # Hand-shaded sloped lettering with a dark keyline over the skyline.
    for name,y0,scale,inks in [('ПРОБУЖДЕНИЕ',12,3,[15,14,13,6,14,13]),
                                ('МАШИНЫ',39,4,[12,12,11,10,9,10])]:
        check(name, 224 // (6*scale))
        for outline in (True,False):
            for i,ch in enumerate(name):
                for row,bits in enumerate(bytes.fromhex(font[ch])):
                    for j in range(5):
                        if not bits & (16>>j):
                            continue
                        for h in range(scale):
                            dy=row*scale+h
                            x=128-(6*len(name)-1)*scale//2+(i*6+j)*scale+2-dy//5
                            if outline:
                                rect(x-2,y0+dy-2,scale+4,7,1)
                            else:
                                rect(x,y0+dy,scale,1,inks[row])
    patterns = {}
    for y in range(10):
        for x in range(32):
            data=bytes(tile([''.join(format(c,'x') for c in r[x*8:x*8+8])
                             for r in pixels[y*8:y*8+8]]))
            cells[y][x]=(384+patterns.setdefault(data,len(patterns))) | (3<<10)
    colors=[(1,2,4),(1,2,5),(3,4,10),(6,6,15),(12,7,17),(21,9,17),
            (6,16,21),(10,22,25),(5,14,19),(25,6,4),(31,12,3),(31,20,5),
            (31,27,13),(6,25,26),(18,31,29),(31,31,29)]
    gfx=b''.join(patterns)
    assert len(gfx)<=0x3000
    Path('build/title.bin').write_bytes(palette(colors)+gfx)
    asm.append('.section "titleArt" superfree\ntitleArt:\n.incbin "build/title.bin"\n.ends')
    header.extend(['extern u8 titleArt;',f'#define TITLE_BYTES {len(gfx)}'])
