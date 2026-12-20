"""Two-page, three-speed landscapes. BG3 tiles 508..511 are animated."""
from math import hypot, atan2, pi, sin
from random import Random
from struct import pack

# sky, focal machinery, foreground, steel shadows, steel highlights
COLORS = [
    '06231e 105044 52cf82 04191a 116757 61ffc4 041820 13504b 46d881 10342e 227564',
    '381528 822524 ec6231 260f20 ad351a ffb33b 210d17 7c241a ff6614 441c19 92412b',
    '492440 cc592c ffc540 21152f 7c3e32 ffd451 120d24 513151 ff9521 3c2431 966126',
    '06244d 0d628d 54eaff 051932 0a5174 4ad8ee 041635 0d4867 5cffe3 0c2d47 176587',
    '281451 63349c d77bed 160f38 6138b5 ff91fd 120b27 423172 51e2ff 261747 66388a',
    '390d29 8c1732 f74643 200e23 961b35 ff6654 180b1e 641c38 ff4336 39182c 861e35',
    '182542 495d85 ade1ff 0d1426 385679 f1faff 0b1224 31425b 6cf5ed 1c293f 596e87',
]


def rgb(z):
    return [tuple(v >> 3 for v in bytes.fromhex(c)) for c in COLORS[z-1].split()]


def paint(z,phase):
    rng = Random(300+z)
    px = [bytearray(512) for _ in range(256)]

    def box(x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w):
                px[j][i%512] = c

    def line(x,y,u,v,c):
        n = max(1,abs(u-x),abs(v-y))
        for i in range(n+1):
            px[y+(v-y)*i//n][(x+(u-x)*i//n)%512] = c

    def circle(x,y,r,c):
        for j in range(-r,r+1):
            w = int((r*r-j*j)**.5)
            box(x-w,y+j,2*w+1,1,c)

    def tower(x,y,w):
        box(x,y,w,152-y,0)
        box(x+2,y+2,w-4,150-y,1)
        for j in range(y+5,150,7):
            box(x+4,j,w-8,2,2)

    # Roofline, with a different horizon above each half of the level.
    box(0,64,512,88,1)
    box(0,78,512,74,2)
    for x in range(0,512,8):
        box(x,75+x%3,6,1,2)
    if z in (3,4,6):
        circle(74,83,18,3)
        for x in range(512):
            y=92-int(8*sin(x*pi/64)+4*sin(x*pi/16))
            box(x,y,1,152-y,1)
        for x in range(0,512,16):
            h=rng.randrange(9,30)
            box(x,113-h,13,h+39,0)
            box(x+3,108-h,2,6,0)
            for y in range(116-h,135,6):
                box(x+2,y,3,1,2)
    else:
        for x in range(0,512,32):
            box(x,64,12,88,0)
            box(x+2,64,3,88,1)
            for j in range(68,96,7):
                box(x+15,j,12,2,1)
            line(x,64,x+30,94,0)
            line(x+1,64,x+31,94,0)
    if z == 1:  # Jacketed coolant drums and a radial turbine
        for x in range(0,512,32):
            tower(x,99,26)
            box(x+7,105,10,39,2)
            box(x+9,105,2,39,3)
            for y in (108,136):
                box(x,y,26,4,0)
                box(x,y,24,1,2)
        for x in (95,351):
            for r,c in [(45,0),(41,2),(39,1),(35,3),(34,0)]:
                circle(x,111,r,c)
            for j in range(-32,33):
                for i in range(-32,33):
                    d=hypot(i,j)
                    if d<32:
                        angle=(atan2(j,i)*6/pi+d*.07)%1
                        px[111+j][x+i]=0 if angle<.23 else 1 if angle<.68 else 2 if angle<.94 else 3
            for r,c in [(14,0),(12,2),(10,1),(7,3),(5,2)]:
                circle(x,111,r,c)
            for i in range(-15,17):
                for j in range(-15,17):
                    if 7<hypot(i,j)<12 and (atan2(j,i)*2/pi+phase/8)%1<.32:
                        px[111+j][x+i]=3
            for i in (-29,29):
                box(x+i,108,2,6,3)
    elif z == 2:  # Suspended ladles pouring molten metal
        for x in range(0,512,48):
            tower(x,91,36)
            box(x+7,95,21,57,0)
        for x in (72,216,360,472):
            for i in (-18,18):
                box(x+i,64,4,29,0)
                box(x+i,65,1,27,3)
            for j in range(38):
                w=28-j//4
                box(x-w,89+j,w*2,1,0)
                box(x-w+3,89+j,2*w-6,1,1)
                box(x+w-9,89+j,5,1,2)
            for y in (89,96,118):
                box(x-29,y,58,4,0)
                box(x-28,y,56,1,2)
            box(x-25,91,50,3,3)
            for i in range(-8,9):
                box(x+i,106+abs(i),1,46-abs(i),3 if abs(i)<5 else 2)
            for y in range(126,152):
                box(x-11,y,23,1,1)
                w=(y+phase*2)%16
                box(x-6-w//6,y,13+w//4,1,2)
                box(x-4+w//6,y,6,1,3)
                if w<4: box(x+4,y,2,1,3)
            for j in range(4):
                box(x-19+j*3,98,1,17,2)
            box(x-28,87,56,1,3)
        for _ in range(100):
            box(rng.randrange(512),rng.randrange(124,151),1,2,3)
    elif z == 3:  # Elevated express train
        box(0,110,512,25,0)
        for x in range(0,512,32):
            line(x,139,x+15,151,0)
            line(x+15,151,x+31,139,0)
        box(0,135,512,5,0)
        box(0,136,512,1,3)
        for x in (8,72,136,328,392):
            box(x,110,62,24,1)
            box(x,111,62,3,2)
            for i in range(4):
                box(x+4+14*i,117,11,6,3)
                box(x+5+14*i,119,10,4,2)
            box(x,127,62,2,3)
            for j in range(4):
                box(x+j*14+12,117,1,6,1)
                box(x+j*14+4,130,9,1,2)
            box(x+1,114,1,15,2)
            box(x+58,115,2,10,0)
        for x in (198,454):
            for j in range(24):
                box(x,110+j,8+j*2,1,2 if j<4 or j==18 else 1)
            line(x+10,115,x+24,122,3)
            box(x+36,129,8,2,3)
    elif z == 4:  # Spillways and foaming surf
        for x in (32,160,368,448):
            tower(x,85,56)
            box(x+7,103,42,49,0)
            for i in range(10):
                box(x+8+i*4,106,4,46,(2,3,2,1,2)[i%5])
            box(x+2,99,52,2,3)
            for k in range(9):
                box(x+10+k*4,107+(k*7+phase*4)%30,1,3,3)
                box(x+9+k*4,137-(k*13+phase*3)%24,2,2,1)
            for k in range(4):
                box(x+6+11*k,90,7,3,2)
        box(0,138,512,14,2)
        for x in range(0,512,8):
            box(x,138+x%3,7,1,3)
            box(x,143+x%5,5,1,1)
    elif z == 5:  # Faceted crystal resonators
        for x in range(0,512,64):
            line(x,128,x+63,96,3)
            line(x,129,x+63,97,2)
        for x,r in [(27,16),(91,42),(164,23),(230,32),(290,20),(359,40),(455,32)]:
            for j in range(-r,r+1):
                w=(r-abs(j))*2//3
                box(x-w,111+j,w*2+1,1,0)
                if w>2:
                    box(x-w+2,111+j,w-2,1,2 if j<0 else 1)
                    box(x+1,111+j,w-2,1,1 if j<0 else 2)
                box(x-w,111+j,1,1,3)
            for j in range(-r+4,r-3):
                w=(r-abs(j))*2//3
                box(x+w//2,111+j,1,1,3 if j<0 else 0)
                box(x-w//2,111+j,1,1,1 if j<0 else 2)
            line(x,111-r,x,111+r,3)
            line(x-r*2//3,111,x+r*2//3,111,3)
        for x in (91,359):
            r=abs(phase-4)
            box(x-r*2,111,r*4+1,1,3)
            box(x-r,110,r*2+1,3,3)
            if r>2:
                for i in (-1,1): line(x-4,111+i*4,x+4,111-i*4,3)
    elif z == 6:  # Coils linked by forked arcs
        for x in range(32,512,128):
            tower(x-9,88,18)
            for y in range(94,147,8):
                box(x-18,y,36,6,0)
                box(x-16,y,32,2,2)
                box(x-12,y,5,1,3)
            circle(x,87,12,0)
            circle(x,87,9,2)
            circle(x-3,84,3,3)
            for dx in (0,1):
                t=(0,1,2,1,0,-1,-2,-1)[phase]
                points=[(9,88),(36,106),(28,108),(61+t,119+t),(49,105),(81,112),(70,102),(119,88)]
                for (u,v),(a,b) in zip(points,points[1:]):
                    line(x+u,v+dx,x+a,b+dx,3 if not dx else 2)
            line(x+61+t,119+t,x+78,136,2)
    else:  # Iris and articulated conduits
        for x in (95,351):
            for side in (-1,1):
                for i in range(24,128):
                    y=110+int(14*sin(i*.06))
                    box(x+i*side,y-11,1,23,0)
                    box(x+i*side,y-9,1,16,2 if i%8<2 else 1)
                    box(x+i*side,y-6,1,1,3)
            for r,c in [(48,0),(44,2),(42,1),(37,3),(36,0),(32,1),(24,0),(20,3),(16,2),(12,1),(8,0)]:
                circle(x,110,r,c)
            for j in range(-33,34):
                for i in range(-33,34):
                    if 25<hypot(i,j)<34 and (atan2(j,i)*8/pi)%1<.35:
                        px[110+j][x+i]=2
            eye=int(3*sin(phase*pi/4))
            circle(x+eye,110,8,0)
            circle(x+eye-6,104,4,3)
            circle(x+eye+4,114,1,2)
            for y in (80,140):
                box(x-6,y,13,1,3)
    # The near deck travels at half camera speed.
    box(0,152,512,40,0)
    for x in range(0,512,32):
        if z in (2,4):
            box(x,152,32,40,1)
            for j in range(5):
                box(x+3*j,153+7*j,22-j*3,2,2)
                box(x+5*j,154+7*j,12-j,1,3)
        else:
            box(x,159,30,31,1)
            box(x,161,29,1,2)
            for j in range(3):
                box(x+4,166+5*j,15,2,2)
            box(x+23,166,2,4,3)
            if z in (1,7):
                line(x,152,x+12,163,2)
                line(x+1,152,x+13,163,2)
    # Dim catwalk and pools of reflected light, below the gameplay silhouettes.
    for x in range(0,512,64):
        if z in (2,4):
            for i in range(7):
                box(x+3*i,162+4*i,i+1,1,2)
        else:
            box(x+29,161,5,31,0)
            box(x+31,161,1,31,2)
            for i in range(4):
                box(x+37+i*5,165,3,5,0)
                box(x+38+i*5,166,1,2,2)
    return px


def panorama(z):
    frames=[paint(z,n) for n in range(8)]
    tiles,lookup,grid = [],{},[]
    moving={}

    def tile(data):
        return bytes(sum(((data[j*8+k]>>p)&1)<<(7-k) for k in range(8))
                     for j in range(8) for p in (0,1))

    for page in (0,256):
        for y in range(0,256,8):
            for x in range(page,page+256,8):
                raw=[b''.join(row[x:x+8] for row in px[y:y+8]) for px in frames]
                if any(v!=raw[0] for v in raw):
                    idx=476+moving.setdefault(tuple(raw),len(moving))
                    grid.append(idx | (6<<10))
                    continue
                data=tile(raw[0])
                if data not in lookup:
                    idx=len(tiles)
                    tiles.append(data)
                    rev=bytes(int(f'{v:08b}'[::-1],2) for v in data)
                    for flags,row in ((0,data),(0x4000,rev)):
                        lookup.setdefault(row,idx|flags)
                        lookup.setdefault(b''.join(row[i:i+2] for i in range(14,-1,-2)),idx|flags|0x8000)
                idx=lookup[data]
                if y==152 and (z in (2,4) or x%32<16):
                    idx=508+(x//8)%4
                grid.append(idx | (5 if y<88 else 6 if y<152 else 7)<<10)
    assert len(tiles)<=476 and len(moving)<=32,(z,len(tiles),len(moving))
    frames=b''.join(b''.join(tile(track[n]) for track in moving).ljust(512,b'\0') for n in range(8))
    return b''.join(tiles),pack('<2048H',*grid),frames


def motion(z):
    """Eight phases for coolant strips, lava, express arrows, waves and pulses."""
    out=bytearray()
    for phase in range(8):
        for tile in range(4):
            for y in range(8):
                row=[]
                for x in range(tile*8,tile*8+8):
                    u=(x-phase*4)%32
                    if z in (2,4):
                        wave=int(2*sin(pi*u/16)+sin(pi*x/8))
                        c=3 if y==3+wave else 2 if y>3+wave else 1
                        if z==2 and (x+phase*2)%16<4 and y>5: c=3
                    elif z==3:
                        c=3 if (x-phase+abs(y-4))%8<2 else 1
                    elif z==5:
                        c=3 if abs(y-4)+abs((x-phase)%8-4)==3 else 1
                    else:
                        v=4 if z==1 else (1,3,4,5,4,2,6,4)[u%8] if z==6 else (4,4,4,2,0,6,4,4)[u%8]
                        c=3 if y==v and u<12 else 2 if y==v else 1
                    row.append(c)
                for p in (0,1):
                    out.append(sum(((c>>p)&1)<<(7-i) for i,c in enumerate(row)))
    return out


def lighting(z):
    """Sixteen steps to operating light, then sixteen to full power."""
    out=bytearray()
    # The final switch changes the hue as well as the brightness of the sky.
    dawn = [(12,31,20),(31,20,7),(31,14,20),(10,27,31),(28,13,31),(31,12,5),(21,30,31)][z-1]
    for n in range(33):
        for i,col in enumerate(rgb(z)[:9]):
            if i%3==0: out.extend(b'\0\0')
            gain=12+min(n,16)*4//16
            target=(31,31,26) if i%3==2 else rgb(z)[i+1]
            color=[min(31,a*gain//16+max(n-16,0)*max(b-a,0)//(24 if i%3==2 else 48))
                   for a,b in zip(col,target)]
            if i<3 and n>16:
                color=[(a*(32-n)+b*(n-16)*(i+1)//3)//16 for a,b in zip(color,dawn)]
            out.extend(pack('<H',sum(v<<(5*k) for k,v in enumerate(color))))
        out.extend(bytes(8))
    return out
