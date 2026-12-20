"""Original 16x16 maintenance robot. Shared OBJ palette, facing right."""
from pathlib import Path

HELMET = [
    '.....1111111....',
    '....15555ee41...',
    '...15444dd4441..',
    '..1884111111111.',
    '..1ed211ff11f11.',
    '..18d2117711711.',
    '...193411111131.',
    '....1223444441..',
]
CHEST = [
    '...188dddd881...',
    '..154123551341..',
    '..14312d791241..',
    '..121122221121..',
]
# Four scanlines of contact, compression, passing and extension.
FEET = [
    '....14311341.... ....13211231.... ...1455113451... ...1111111111...',
    '...143111341.... ..13311001331... .1455100013451.. .1111100011111..',
    '....13111341.... ...134111231.... ...111113451.... .......11111....',
    '....134113451... .....1311111.... .....14551...... .....11111......',
    '...1331113451... ..13411001111... ..11110000000... ................',
    '..13451111341... ..11111001331... .........14551.. .........11111..',
    '....133111331... ....111111111... ...14551134551.. ...11111111111..',
]


def pose(feet=0, bob=0, lean=0, scarf=0, eye='open', arm='idle', beat=False):
    a=[list('.'*16) for _ in range(16)]

    def stamp(x,y,rows):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c not in '.0' and 0<=x+i<16 and 0<=y+j<16:
                    a[y+j][x+i]=c

    stamp(0,12,FEET[feet].split())
    stamp(0,8+bob,CHEST)
    stamp(0,7+bob+scarf,['.1881','18891','19..1'])
    if arm=='back':
        stamp(0,9,['15411','14321','11111'])
        stamp(11,10,['1341','1241','1111'])
    elif arm=='front':
        stamp(2,9,['15441','14351','11111'])
        stamp(11,8,['11441','12331','11111'])
    elif arm=='reach':
        stamp(10,9,['111151','234451','111111'])
    elif arm=='up':
        stamp(0,6,['151','141','1311','1121'])
        stamp(12,7,['1151','1341','1211'])
    elif arm=='listen':
        stamp(1,6,['151','1441','1331','1121'])
    stamp(lean,bob,HELMET)
    if eye=='blink':
        stamp(7+lean,4+bob,['1111111','1ff11f1'])
    if eye=='look':
        stamp(7+lean,4+bob,['11ff1f1','1177171'])
    if beat:
        stamp(2+lean,4+bob,['1ff','1f7'])
        stamp(7,10+bob,['ff'])
    return [''.join(row).replace('.','0') for row in a]


FRAMES = {
    'idle':pose(),
    'blink':pose(eye='blink'),
    'look':pose(eye='look',scarf=-1),
    'run0':pose(1,lean=1,scarf=-1,arm='back'),
    'run1':pose(2,bob=1,lean=1,scarf=-1,arm='back'),
    'run2':pose(3,lean=1,scarf=-1),
    'run3':pose(1,lean=1,scarf=-2,arm='front'),
    'run4':pose(5,bob=1,lean=1,scarf=-1,arm='front'),
    'run5':pose(3,lean=1,scarf=-2,arm='front'),
    'rise':pose(4,lean=1,scarf=1,arm='back',eye='look'),
    'hang':pose(4,scarf=-1,arm='up'),
    'fall':pose(1,scarf=-2,arm='up'),
    'land':pose(6,bob=2,scarf=-1,eye='blink'),
    'edit':pose(arm='reach',eye='look'),
    'listen':pose(arm='listen'),
    'nod':pose(6,bob=1,arm='listen',beat=True),
    'pulse':pose(6,bob=1,beat=True),
    'start':pose(arm='up',beat=True),
}


def generate(tile):
    data=bytearray()
    header=[]
    for i,(name,rows) in enumerate(FRAMES.items()):
        header.append(f'#define HERO_{name.upper()} {i}')
        for y in (0,8):
            for x in (0,8):
                data+=tile([r[x:x+8] for r in rows[y:y+8]])
    assert len(data)==128*len(FRAMES)
    Path('build/hero.bin').write_bytes(data)
    Path('build/hero.h').write_text('\n'.join(header)+'\n')
