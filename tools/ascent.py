"""Cross-section of the eight nodes. Four poses per ascent, bottom to top."""
import struct
from pathlib import Path
import prologue as g

def generate(tile,palette,glyphs,zones):
    g.font=glyphs
    box,disc=g.rect,g.disk
    asm=[];header=[];cases=[]
    def text(x,y,s,c):
        for j,ch in enumerate(s):
            if ch==' ':continue
            for k,v in enumerate(bytes.fromhex(glyphs[ch])):
                for b in range(5):
                    if v&(16>>b):g.dot(x+7*j+b,y+k,c)
    for done in range(1,9):
        tiles={};maps=bytearray()
        for f in range(4):
            g.pic=g.blank()
            lit=done-(f==0)
            target=min(8,done+(f>=2))
            g.label(7,'УЗЛЫ  '+str(lit)+'/8',13)
            for x in range(0,256,8):
                y=23+(x*7//8)%15
                box(x,y,7,44-y,3)
                for k in range(y+2,43,4): box(x+2,k,3,1,10 if lit==8 else 4)
            box(0,44,256,2,5)
            box(113,28,30,16,1)
            g.wheel(128,32,12,f if lit==8 else 0)
            if lit!=8:disc(128,32,5,3)
            for x in (118,136):box(x,45,2,148,5)
            for i,name in enumerate(zones,1):
                y=184-(i-1)*18
                active=i<=lit
                edge=13 if active else 4
                a=12 if active else 3
                box(4,y-8,110,16,2)
                box(142,y-8,110,16,2)
                box(6,y-7,2,14,edge)
                text(14,y-3,str(i)+' '+name,10 if i==target and not (lit==8 and f==3) else edge if active else 5)
                box(92,y-1,26,2,edge)
                box(138,y-1,18,2,edge)
                if active:box(118,y-17,2,18,13)
                for x in (156,186,216):
                    if i in (2,8):
                        disc(x+10,y,7,a);disc(x+10,y,5,1);disc(x+10,y,2,edge)
                    elif i==3:
                        box(x,y-6,21,12,a);box(x+3,y-3,15,7,9 if active else 4)
                    elif i in (1,4):
                        box(x,y-5,24,10,a)
                        for j in range(3):box(x+3+j*7,y-3,4,4,edge)
                    else:
                        for j in range(21):
                            h=abs(j%10-5)
                            box(x+j,y+3-h,1,1+h,edge if j%5==0 else a)
            y=184-18*(done-1)-(0,0,9,18)[f]
            if done==8 and f==3:y=32
            box(121,y-7,15,15,1);box(122,y-6,13,13,9)
            box(123,y-4,11,8,2);box(125,y-2,7,3,14)
            if f<2:g.label(205,zones[done-1],10)
            elif done==8:g.label(205,'ГОРОД ПРОСНУЛСЯ',10)
            else:g.label(205,'МИР '+str(done+1)+'/8   '+zones[done],10)
            for y in range(0,256,8):
                for x in range(0,256,8):
                    raw=b''.join(r[x:x+8] for r in g.pic[y:y+8])
                    maps.extend(struct.pack('<H',tiles.setdefault(raw,len(tiles))))
        assert len(tiles)<=512,len(tiles)
        gfx=b''.join(bytes(tile([''.join(format(p,'x') for p in raw[i:i+8]) for i in range(0,64,8)])) for raw in tiles)
        colors=[tuple(v>>3 for v in bytes.fromhex(h)) for h in g.WARM.split()]
        name='liftMap'+str(done)
        Path('build/'+name+'.bin').write_bytes(palette(colors)+maps+gfx)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
        cases.append(f'case {done}: showFilm(&{name},{len(gfx)},9);break;')
    with open('build/maps.inc','a') as out: print(*asm,sep='\n',file=out)
    with open('build/level.h','a') as out:print(*header,'static void ascent(u16 n){switch(n){',*cases,'}}',sep='\n',file=out)
