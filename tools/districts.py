"""Unique BG3 panoramas for the six passages. Scroll seam at y=152."""
from math import sin,pi,isqrt
from pathlib import Path
from struct import pack

STYLES = [
    '102435 21647a 68b6cc 081828 145068 5cd4c9 081623 135464 3fa8a8',
    '22213a 544a74 d38766 171934 52486d f3ba6d 161629 473355 c88156',
    '0b2431 215766 82af9b 071f30 1b4862 82e0be 051629 163849 488e88',
    '191638 403777 af7cff 0e102b 383279 53ecfa 0c1026 232850 c05bdf',
    '291c30 674254 d99554 1a1328 59405a ffbd62 110f21 453045 ba7041',
    '0a1f30 164465 5298dc 07182a 164363 42d9d5 071022 113059 437899',
]

def build(style):
    buf=[bytearray(512) for _ in range(256)]
    def box(x,y,w,h,c):
        for row in buf[max(0,y):y+h]:
            row[x:x+w]=bytes([c])*w
    def line(x,y,u,v,c):
        n=max(abs(u-x),abs(v-y),1)
        for i in range(n+1):buf[y+(v-y)*i//n][x+(u-x)*i//n]=c
    def disc(x,y,r,c):
        for j in range(-r,r+1):
            d=isqrt(r*r-j*j)
            box(x-d,y+j,2*d+1,1,c)
    box(0,40,512,152,1)
    for x in range(0,512,32):
        box(x,44,2,108,2)
        box(x+6,53,20,2,2)
        for y in range(62,151,14):box(x+8,y,16,2,2)
    for j in range(4):
        x=j*128
        if style==0: # Ventilation bridge and receding coolant pipes
            for k in range(3):
                y=74+26*k
                box(x,y,128,15,0);box(x,y+2,128,8,2);box(x,y+3,128,1,3)
                for dx in (15,89):box(x+dx,y-2,7,19,0);box(x+dx+2,y,2,15,2)
            for r,c in ((29,0),(26,2),(24,1),(20,2),(19,1),(8,2),(5,3)):disc(x+55,105,r,c)
            for k in range(-12,13,6):box(x+41,105+k,29,2,0)
        elif style==1: # Overhead assembly line
            box(x,66,128,8,0);box(x,68,128,2,3)
            for dx in (8,72):
                y=92+((j+dx//64)%3)*12
                box(x+dx,70,44,9,2)
                for k in (6,34):box(x+dx+k,77,4,y-77,0)
                box(x+dx,y,44,24,0);box(x+dx+3,y+3,38,16,2)
                for k in range(5):line(x+dx+4+k*7,y+15,x+dx+10+k*7,y+6,1)
                box(x+dx+15,y+20,14,2,3)
        elif style==2: # Deep elevator well
            box(x+21,48,86,104,0)
            for k in (25,99):
                box(x+k,48,4,104,2);box(x+k,48,1,104,3)
            for k in (39,58,68,88):box(x+k,48,1,104,2)
            y=(85,60,106,75)[j]
            box(x+33,y,62,38,2);box(x+36,y+3,56,32,1)
            for k in (41,66):box(x+k,y+6,20,23,0);box(x+k+2,y+8,16,2,3)
            for k in range(4):line(x+1,52+24*k,x+19,74+24*k,2)
        elif style==3: # Bass cones, equalizer towers and signal trace
            for k in range(16):
                h=3+int(2*sin(k*1.7+j)+2)
                for m in range(h):box(x+8*k,84-4*m,6,2,3 if m==h-1 else 2)
            if j%2==0:
                for dx,r in ((37,33),(96,22)):
                    for a,c in ((r,0),(r-3,2),(r-6,1),(r-9,2),(r-10,0),(9,2),(6,3),(4,1)):disc(x+dx,116,a,c)
            else:
                box(x+5,91,118,49,0);box(x+7,93,114,45,1)
                for k in range(12):box(x+9+9*k,96,1,39,2)
                for k in range(4):box(x+9,99+k*10,110,1,2)
                for k in range(108):
                    h=(0,0,0,0,2,4,2,0,-8,-16,-6,9,15,6,0,0,0,0)[k%18]
                    if k:line(x+9+k,116+prev,x+10+k,116+h,3)
                    prev=h
        elif style==4: # Meshing transmission wheels
            for dx,y,r in ((36,100,31),(94,119,23)):
                for a,c in ((r,0),(r-3,2),(r-7,1),(r-9,0)):disc(x+dx,y,a,c)
                for k in range(12):
                    u=round(sin(k*pi/6)*(r-2));v=round(sin((k+3)*pi/6)*(r-2))
                    box(x+dx+u-3,y+v-3,7,7,2)
                    if k%2==0:line(x+dx,y,x+dx+u,y+v,2)
                disc(x+dx,y,9,2);disc(x+dx,y,6,1);disc(x+dx,y,3,3)
        else: # Relay cabinets and printed circuits
            for k in range(3):
                a=x+5+k*40
                box(a,65,36,82,0);box(a+2,67,32,78,2);box(a+4,69,28,74,1)
                for m in range(6):
                    y=75+m*11
                    box(a+6,y,24,8,0);box(a+8,y+2,12,2,2)
                    box(a+24,y+2,3,3,3 if (j+m+k)%3 else 2)
    box(0,152,512,40,1)
    for x in range(0,512,64):
        box(x,153,64,3,2)
        if style==3:
            for k in range(8):
                for m in range(1+(k*5+x//64)%6):box(x+8*k,184-4*m,6,2,2 if m<4 else 3)
        else:
            for k in range(4):
                line(x+16*k,158,x+16*k+15,180,2)
                line(x+16*k,180,x+16*k+15,158,2)
            box(x+12,183,40,2,3)
    tiles={};grid=[]
    for page in (0,256):
        for y in range(0,256,8):
            for x in range(page,page+256,8):
                b=bytes(sum(((buf[y+i][x+j]>>p)&1)<<(7-j) for j in range(8)) for i in range(8) for p in (0,1))
                grid.append(tiles.setdefault(b,len(tiles))|((5 if y<88 else 6 if y<152 else 7)<<10))
    assert len(tiles)<=476
    colors=[tuple(v>>3 for v in bytes.fromhex(h)) for h in STYLES[style].split()]
    pal=bytearray()
    for f in range(8):
        for i,(r,g,b) in enumerate(colors):
            if not i%3:pal.extend(bytes(2))
            level=(16,15,14,13,12,12,13,14)[f] if i%3==2 else 16
            pal.extend(pack('<H',sum(v*level//16<<(5*k) for k,v in enumerate((r,g,b)))))
    return pal+pack('<2048H',*grid)+b''.join(tiles)

def generate(asm,header):
    rows=[]
    for i in range(6):
        name='district'+str(i)
        data=build(i)
        Path('build/'+name+'.bin').write_bytes(data)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
        rows.append(f'case {i}: p=&{name}; n={len(data)-4288}; break;')
    header.extend(['static u8 *loadDistrict(u16 id){u8 *p;u16 n;switch(id){',*rows,
        'default:return 0;} dmaCopyVram(p+192,0x7400,4096);dmaCopyVram(p+4288,0x1000,n);dmaCopyCGram(p,20,24);return p;}'])
