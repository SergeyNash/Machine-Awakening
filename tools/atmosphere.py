"""SERVICE-only sprite overlays in slots otherwise used by later levels."""
from math import hypot


def effects(tile, palette):
    frames = []
    # Short ballistic sprays. Mirror this right-hand burst on the left.
    for phase in range(4):
        pixels = [['0']*16 for _ in range(16)]
        for vx,vy in ((1,5),(2,4),(3,3),(4,2),(2,2),(1,3),(3,1)):
            for trail in range(5-phase):
                t = phase+1.35-trail*.23
                x = round(vx*t)
                y = 15-round(vy*t-.55*t*t)
                if 0<=x<16 and 0<=y<16:
                    pixels[y][x] = ('55ee8' if phase<2 else 'ee889')[trail]
        if phase==0:
            pixels[14][:7]='55eeee8'
            pixels[15][:10]='555eeee888'
        frames.append([''.join(row) for row in pixels])
    for phase in range(3):
        pixels = [['0']*16 for _ in range(16)]
        for cx,cy,r in ((6,11,2),(9,9,3),(6,7,3),(10,5,2)):
            for y in range(16):
                for x in range(16):
                    d=hypot(cx-x,cy-y)
                    if d>r+phase or (x*7+y*5)%11<phase*3:
                        continue
                    pixels[y][x] = '3' if y<cy and d>r+phase-1 else '2' if x<cx else '1'
        frames.append([''.join(row) for row in pixels])
    frames.append([''.join('4' if (x,y)==(6,5) else '2' if (x,y) in ((1,13),(14,2)) else '0'
                           for x in range(16)) for y in range(16)])
    mist = [(0,0,0),(7,12,17),(12,20,24),(20,26,28),(14,29,30)]
    smoke = [(0,0,0),(3,7,13),(4,9,16),(7,13,20)]
    data = palette(mist)+palette(smoke)
    for start in (0,4):
        for y in (0,8):
            for sprite in frames[start:start+4]:
                for x in (0,8):
                    data += tile([row[x:x+8] for row in sprite[y:y+8]])
    assert len(data)==1088
    return data
