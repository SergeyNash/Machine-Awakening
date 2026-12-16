"""Generate the Mode 1 BG3 skyline in 2bpp using three four-colour ramps."""
from math import hypot, sin, pi
from pathlib import Path
from random import Random
import struct

# Each ramp shares colour zero (the hardware backdrop).
RAMPS = [
    [(3,5,12),(6,11,19),(11,19,24), (2,4,8),(4,9,15),(10,18,22), (3,7,12),(7,13,18),(28,15,5)],
    [(1,7,9),(2,13,13),(4,19,17), (1,4,6),(2,10,12),(10,28,21), (2,6,9),(3,13,15),(12,24,17)],
    [(10,4,4),(17,6,3),(24,10,3), (5,3,5),(12,5,4),(31,19,5), (8,4,6),(18,7,3),(31,13,3)],
    [(5,3,12),(13,5,17),(29,12,16), (3,2,8),(8,5,15),(23,11,24), (6,3,11),(14,7,20),(9,23,30)],
    [(2,5,12),(2,10,16),(4,18,24),(1,4,8),(3,12,19),(9,26,29),(2,6,9),(3,13,15),(19,31,27)],
    [(6,4,13),(9,9,21),(11,19,30),(3,2,7),(9,5,16),(23,12,31),(6,3,11),(14,7,20),(29,18,30)],
    [(4,8,4),(9,13,5),(15,17,4),(3,5,2),(7,12,4),(18,23,5),(4,9,7),(10,13,6),(26,26,12)],
    [(8,3,7),(14,4,8),(23,8,8),(5,2,6),(15,5,10),(31,16,6),(7,4,7),(17,4,12),(24,11,7)],
]


def scenery(zone):
    rng = Random(1600+zone)
    px = [[1]*256 for _ in range(256)]
    ramp = [[5]*32 for _ in range(32)]

    def dot(x,y,c,ink=5):
        if 0 <= y < 256:
            px[y][x%256] = c
            ramp[y//8][(x%256)//8] = ink

    def rect(x,y,w,h,c,ink=5):
        for v in range(y,y+h):
            for u in range(x,x+w):
                dot(u,v,c,ink)

    # Reflected light in the upper haze.
    rect(0,84,256,98,2)
    for x in range(256):
        for y in range(76,92):
            dot(x,y,1+int((x*5+y*3)%16 < y-76))
    if zone in (0,3):
        # Maintenance district / spires under an artificial sun.
        if zone==3:
            for y in range(55,123):
                for x in range(44,112):
                    if hypot(x-78,y-89)<32 and y%6!=0:
                        dot(x,y,3)
        for x in range(0,256,8):
            y=rng.randrange(88,134)
            rect(x,y,8,90,1)
            rect(x+3,y-9,1,9,1)
        for x in range(0,256,24):
            y=rng.randrange(91,147) if zone==0 else rng.randrange(68,146)
            rect(x,y,18,115,0,6)
            rect(x+2,y,4,105,1,6)
            rect(x+5,y-7,8,7,0,6)
            rect(x+7,y-14,1,10,0,6)
            dot(x+7,y-15,3,6)
            for v in range(y+4,176,6):
                for u in (3,7,11,15):
                    rect(x+u,v,2,2,rng.choice([1,1,2,3]),6)
            if zone==3:
                rect(x+17,y,1,86,3,7)
    if zone==1:
        # Ribbed coolant vessels.
        for x in range(0,256,64):
            rect(x+24,48,16,137,0,6)
            for u in range(-23,24):
                cap=int((23**2-u*u)**.5*.55)
                rect(x+32+u,88-cap,1,68+cap*2,2 if u<-12 else 1,6)
            for y in (82,90,143,151):
                rect(x+7,y,51,5,0,6)
                rect(x+8,y,49,1,2,6)
            for y in range(98,139,5):
                rect(x+25,y,14,3,3 if y>110 else 0,7)
            rect(x+14,97,2,41,2,6)
    if zone==2:
        # Blast furnaces and falling metal.
        for x in range(0,256,64):
            rect(x+4,56,12,120,0,6)
            rect(x+9,60,2,114,2,6)
            for y in range(65,118):
                w=12+min(11,(y-65)//3,(118-y)//2)
                rect(x+40-w,y,w*2,1,0,6)
                rect(x+39-w,y,3,1,2,6)
            for y in (70,93,110):
                rect(x+17,y,46,3,1,6)
            for j in (34,39,44):
                rect(x+j,118,3,54,3,7)
                rect(x+j,118,1,54,2,7)
            for _ in range(23):
                dot(x+rng.randrange(14,60),rng.randrange(126,172),3,7)
    if zone == 4:
        for x in range(256):
            for y in range(102,177,7):
                dot(x,y+int(3*sin((x+y)/9)),3 if x%19<7 else 1)
        for x in range(0,256,64):
            rect(x,80,10,96,0,6)
            rect(x+2,83,2,80,2,6)
            rect(x-4,78,18,5,1,6)
            rect(x+3,74,4,4,3,6)
    if zone == 5:
        for x in range(0,256,64):
            for y in range(62,150):
                w=24-abs(y-106)//2
                rect(x+32-w,y,w*2,1,0,6)
                rect(x+33-w,y,w-1,1,2,6)
                rect(x+32,y,w-1,1,1,6)
                dot(x+32,y,3,6)
                dot(x+32-w,y,3,6)
    if zone == 6:
        for x in range(0,256,64):
            rect(x+28,60,8,101,0,6)
            for y in range(78,141,10):
                rect(x+13,y,38,6,1,6)
                rect(x+14,y+1,36,2,3,6)
            for y in range(95,124):
                dot(x+int(5*sin(y)),y,3,7)
    if zone == 7:
        for x in range(256):
            for y in range(52,164):
                d=int(hypot(x%128-64,y-106))
                dot(x,y,3 if d<14 or d in (19,34,46) else 2 if d<33 else 1 if d<48 else 0,6)
        for x in range(0,256,32):
            rect(x,58,4,100,0,7)
    # Light spilling from overhead fixtures. Dither between adjacent tones
    # only in open sky so the parallax layer never paints over machinery.
    for y in range(56,142):
        for x in range(256):
            if ramp[y//8][x//8]!=5 or not px[y][x]:
                continue
            distance=abs((x+(y-56)//3)%128-68)
            if distance < 12+(y-56)//5 and y<120:
                if distance < 9+(y-56)//5 or (x+y)%2==0:
                    if y<84 or (x+y)%4==0:
                        px[y][x]=min(3,px[y][x]+1)
    if zone in (0,3,4):
        # Paired stacks with ladders and beacon caps.
        for x,top in ((24,68),(216,81)):
            for y in range(top,145):
                w=4+(y-top)//26
                rect(x-w,y,w*2,1,0,6)
                dot(x-w+1,y,2,6)
                if (y-top)%14==4:
                    rect(x-w-2,y,w*2+4,2,1,6)
            rect(x-2,top-3,4,2,3,7)
    if zone in (1,2,6):
        for x in range(0,256,64):
            for y in range(60,144,8):
                rect(x+1,y,5,1,2,6)
                rect(x,y,1,8,0,6)
                rect(x+6,y,1,8,0,6)
            if zone==1:
                for dx in (16,45):
                    rect(x+dx,95,2,44,0,6)
                    for y in range(98,140,8):
                        rect(x+dx,y,2,2,2,6)
            if zone==6:
                for v in range(0,61):
                    w=int((900-(v-30)**2)**.5)
                    for dx in (-w,w):
                        dot(x+32+dx,78+v,2,6)
    if zone==5:
        for x in range(0,256,64):
            for y in range(76,138):
                w=(31-abs(y-107))//3
                rect(x+32-w,y,w*2+1,1,0,6)
                dot(x+32,y,3,7)
                dot(x+32+w,y,2,7)
    if zone==7:
        for x in range(256):
            for y in range(58,146):
                dx=x%128-64
                d=int(hypot(dx,y-106))
                if d in (38,39,40) and (abs(dx)%10)<7:
                    dot(x,y,2,7)
                if d<6:
                    dot(x,y,3,7)
                if abs(y-106)<=1 and abs(dx)<31:
                    dot(x,y,3,7)
    # Catenaries, lattice gantry, near silhouettes.
    for x in range(256):
        for k in (0,5):
            y=59+int(16*sin(pi*(x%128)/128))+k
            px[y][x]=0
        dot(x,155+abs(x%16-8),0,6)
    for x in range(0,256,8):
        rect(x,145,1,10,0,6)
    for y in (145,154,168):
        rect(0,y,256,2,0,6)
    for x in range(0,256,32):
        rect(x,171,31,48,0,6)
        rect(x+2,173,27,3,1,6)
        rect(x+4,179,2,3,3,6)
    tiles, indices = {}, []
    for y in range(0,256,8):
        for x in range(0,256,8):
            data=bytes(sum(((px[y+j][x+k]>>p)&1)<<(7-k) for k in range(8))
                       for j in range(8) for p in (0,1))
            idx=tiles.setdefault(data,len(tiles))
            indices.append(idx | (ramp[y//8][x//8]<<10))
    assert len(tiles)<=512, (zone,len(tiles))
    return b''.join(tiles),struct.pack('<1024H',*indices)


def generate(asm,header):
    header.append('static void backdrop(u16 zone) { switch (zone) {')
    for zone,colors in enumerate(RAMPS):
        tiles,grid=scenery(zone)
        for name,data in [('far',tiles),('sky',grid)]:
            label=f'{name}{zone}'
            Path(f'build/{label}.bin').write_bytes(data)
            asm.append(f'.section "{label}" superfree\n{label}:\n.incbin "build/{label}.bin"\n.ends')
            header.insert(0,f'extern u8 {label};')
        header += [f'case {zone}:', f'dmaCopyVram(&far{zone}, 0x1000, {len(tiles)});',
                   f'dmaCopyVram(&sky{zone}, 0x7400, 2048);']
        for k,(r,g,b) in enumerate(colors):
            header.append(f'setPaletteColor({21+k+k//3}, RGB5({r},{g},{b}));')
        header.append('break;')
    header.append('} }')
    header.append('static u16 glow[32] = {')
    for colors in RAMPS:
        for amp in (16,14,12,10):
            r,g,b = [v*amp//16 for v in colors[5]]
            header.append(f'RGB5({r},{g},{b}),')
    header.append('};')
