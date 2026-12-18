"""SERVICE night panorama, two adjacent BG3 pages with three scroll bands."""
from math import hypot
from random import Random
from struct import pack

COLORS = [(2,5,12),(6,12,21),(28,30,26),
          (2,5,11),(6,12,21),(28,16,5),
          (2,4,8),(3,7,13),(6,12,20)]


def panorama():
    rng = Random(2405)
    pixels = [bytearray(512) for _ in range(256)]

    def rect(x,y,w,h,tone):
        for row in pixels[y:y+h]:
            for u in range(x,x+w):
                row[u%512] = tone

    def bank(x,y,w,h,c):
        for dx in range(-w,w+1):
            rise = round(h * (1-(dx/w)**2)**.5)
            rect(x+dx,y-rise,1,rise+1,c)

    # The upper band moves only 160 px during a complete run.
    rect(0,48,512,48,1)
    for x in range(512):
        for y in range(48,68):
            if y < 58 or (x*3+y*5)%8 >= y-58:
                pixels[y][x]=0
    for i in range(38):
        rect(rng.randrange(416),rng.randrange(54,85),1,1,2)
    for x,y in [(4,84),(95,83),(147,73),(209,85),(268,78),(309,88),(372,67)]:
        for dx,w,h in [(-18,10,3),(-7,12,10),(4,10,6),(15,12,3)]:
            bank(x+dx,y,w,h,2)
        rect(x-32,y,66,2,2)
        rect(x-16,y+3,28,1,2)
        rect(x-22,y-1,31,1,1)
        rect(x+4,y-4,9,1,1)
    for y in range(61,94):
        for x in range(39,73):
            if hypot(x-56,y-77)<15 and hypot(x-62,y-72)>13:
                rect(x,y,1,1,3)
    for x in range(512):
        for y in range(88,96):
            if (x*5+y*3)%8 <= y-88:
                pixels[y][x]=2
    # Soft horizon behind the factories. Keep seams flat where HDMA changes.
    rect(0,96,512,64,2)
    for x in range(0,512,8):
        y=rng.choice((112,120,128,136))
        rect(x,y,8,152-y,1)
        if x%24==0:
            rect(x+2,y-5,4,5,1)
    for x in range(0,512,16):
        y=105+(x//16*7)%12
        if x%48:
            rect(x+4,y,6,127-y,1)
            rect(x+6,y-3,1,3,1)
    # Steam stacks with bands, access platforms and thin aerials.
    for x,y in [(20,106),(105,100),(117,106),(207,111),(238,99),
                (276,108),(288,108),(366,101),(389,112),(458,103),(472,106)]:
        rect(x-3,y,7,151-y,0)
        rect(x-2,y+2,2,147-y,1)
        rect(x-4,y,9,2,0)
        for v in range(y+8,141,12):
            rect(x-4,v,9,2,0)
            rect(x-3,v,3,1,2)
        rect(x-1,y-2,2,1,3)
    for x,y in [(20,106),(117,106),(207,111),(288,108),(389,112),(472,106)]:
        # Break up the top edge of each plume against the pale horizon.
        for i in range(y-98):
            if i==(y-98)-1: continue
            rect(x+i,y-2-i,2+i,1,1)
        bank(x+5,y-5,4,2,1)
        bank(x+10,y-6,5,2,1)
        rect(x+10,y-5,4,1,2)
        rect(x+16,y-7,3,1,1)
        rect(x-1,y-2,2,1,3)
    # Long elevated pipe runs bridging the gaps between buildings.
    for x,y,w in [(0,132,88),(80,124,80),(184,129,91),(288,119,72),(374,134,144)]:
        rect(x,y,w,4,0)
        rect(x,y+1,w,1,1)
        for u in range(x,x+w,24):
            rect(u,y,2,24,0)
    for x,y,w in [(0,123,24),(36,137,19),(70,112,23),(126,128,34),
                  (154,114,27),(195,135,32),(246,125,23),(302,132,28),
                  (344,119,30),(395,126,40),(442,119,14),(479,130,24)]:
        rect(x,y,w,158-y,0)
        rect(x+1,y+1,4,155-y,1)
        rect(x+6,y-5,9,5,0)
        rect(x+8,y-10,1,8,0)
        for v in range(y+4,150,6):
            for u in range(x+7,x+w-2,5):
                rect(u,v,2,2,3 if rng.randrange(9)==0 else 1)
    # Domed gas holders and a crane in the transfer district.
    for x,y in [(51,132),(181,136),(267,138),(413,121)]:
        bank(x,y,15,12,0)
        rect(x-15,y,31,153-y,0)
        rect(x-12,y,5,151-y,1)
        for v in range(y,151,9):
            rect(x-16,v,33,2,1)
    for x,y in [(216,106),(497,113)]:
        rect(x-2,y,4,44,0)
        rect(x-32,y,43,2,0)
        for u in range(25):
            rect(x-u,y+u//2,1,2,0)
        rect(x-29,y,1,13,0)
        rect(x-30,y+12,3,3,0)
    # Counter bay: a pair of roof trusses over a distant generating hall.
    for x in (318,422):
        for u in range(35):
            rise = min(u,34-u)//2
            rect(x+u,112-rise,1,2,0)
            if u%6==0:
                rect(x+u,114-rise,1,8+rise,1)
        rect(x,121,35,3,0)
        rect(x,124,3,27,0)
        rect(x+32,124,3,27,0)
    rect(0,151,512,9,0)
    for x in range(0,512,32):
        rect(x+1,158,30,1,1)
        rect(x+4,155,8,1,2)
        rect(x+13,155,1,1,2)
    # Near silhouettes travel twice as fast as the industrial district.
    for x in range(0,512,64):
        rect(x,161,64,1,2)
        rect(x,170,64,3,1)
        for u in range(0,64,8):
            rect(x+u,161,1,10,1)
            rect(x+u,173+abs(u%16-8),2,2,1)
        for u in range(64):
            rect(x+u,173+abs(u%16-8),1,2,1)
        rect(x+4,171,4,21,1)
        rect(x+36,171,4,21,1)
        rect(x,185,64,1,2)
        rect(x,186,64,3,1)
        rect(x+14,184,3,6,1)
        if x%128==0:
            rect(x+22,155,15,16,1)
            rect(x+24,157,11,12,0)
            for u in range(3):
                rect(x+25,159+u*3,9,1,2)
    rect(0,192,512,64,0)
    tiles,lookup,grid = [],{},[]
    for page in (0,256):
        for y in range(0,256,8):
            palette=5 if y<96 else 6 if y<152 else 7
            for x in range(page,page+256,8):
                data=bytes(sum(((pixels[y+j][x+k]>>p)&1)<<(7-k) for k in range(8))
                           for j in range(8) for p in (0,1))
                if data not in lookup:
                    idx=len(tiles)
                    tiles.append(data)
                    lookup[data]=idx
                    lookup.setdefault(bytes(int(f'{v:08b}'[::-1],2) for v in data),idx|0x4000)
                grid.append(lookup[data] | palette<<10)
    assert len(tiles)<=512, len(tiles)
    return b''.join(tiles),pack('<2048H',*grid)
