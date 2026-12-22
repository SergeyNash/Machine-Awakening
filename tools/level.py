"""Generate level geometry, SNES map pages and matching C definitions."""
from pathlib import Path
from russian import check
import struct
import depth
import service
import lighting
import atmosphere
import awakening
import title
from typing import NamedTuple


class Room(NamedTuple):
    name: str
    press: int = 0
    second: int = 0
    left: int = 0
    right: int = 0
    height: int = 16
    width: int = 48
    tracks: int = 0
    phase: int = 0


ZONES = ("РЕМЦЕХ","РЕАКТОР","ЛИТЕЙНАЯ","РАЗГОН","ПРИЛИВЫ","ПРИЗМА","ВСПЛЕСК","ЯДРО")
SECTIONS = (
    "СИГНАЛ", "ПЕРЕХОД", "ПРОТИВОХОД",
    "ДИРИЖЁР", "ЛИФТ", "КОДА",
    "УНИСОН", "ЛЮКИ", "ЗАЛП",
    "СДВИГ", "ПЕРЕПРАВА", "ЭСТАФЕТА",
    "ОТЛИВ", "ПРОТИВОТОК", "ПОДЪЁМ",
    "ДВА ЛУЧА", "РАЗЛОМ", "ДОЖДЬ",
    "ЦЕПЬ", "ЭКСПРЕСС", "РАЗРЯД",
    "СПЕКТР", "ЗАПАЛ", "ПРОБУЖДЕНИЕ",
)
ROOMS = [
    Room("SIGNAL", 192, 0, 272, 328),
    Room("TRANSFER", left=96, right=416, width=32, tracks=2),
    Room("COUNTER", 176, 256, phase=78),
    Room("CONDUCTOR", left=96, right=416, width=32, tracks=2),
    Room("LIFT", 0, 392, 184, 352, 0, 64, 1, 104),
    Room("CODA", 0, 400, 80, 400, 16, 32, 2, 26),
    Room("UNISON", 184, 248, phase=78),
    Room("HATCHES", phase=26),
    Room("VOLLEY"),
    Room("OFFSET", 176, 272, phase=0),
    Room("CROSSING", phase=78),
    Room("RELAY", 176, 248, phase=52),
    Room("EBB"), Room("COUNTERFLOW", 168, 320),
    Room("HOIST", 0, 392, 184, 352, 0, 64, 1, 52),
    Room("TWIN BEAMS"), Room("SPLIT", 160, 400, 264, 320, phase=52),
    Room("RAIN"), Room("CIRCUIT", 168, 264),
    Room("EXPRESS", 0, 376, 184, 352, 0, 64, 1, 0),
    Room("DISCHARGE"), Room("SPECTRUM"), Room("FUSE"),
    Room("AWAKENING", 176, 248),
]
FONT = {
    'A':'0e11111f1111','B':'1e111e11111e','C':'0f101010100f','D':'1e111111111e',
    'E':'1f101e10101f','F':'1f101e101010','G':'0f101017110f','H':'11111f111111',
    'I':'0e040404040e','J':'07020202120c','K':'11121c141211','L':'10101010101f',
    'M':'111b15111111','N':'111915131111','O':'0e111111110e','P':'1e11111e1010',
    'Q':'0e111111150f','R':'1e11111e1412','S':'0f100e01011e','T':'1f0404040404',
    'U':'11111111110e','V':'111111110a04','W':'11111115150a','X':'110a04040a11',
    'Y':'110a04040404','Z':'1f020408101f','0':'0e111515110e','1':'040c0404040e',
    '2':'0e110204081f','3':'1e010601011e','4':'02060a121f02','5':'1f101e01011e',
    '6':'0e101e11110e','7':'1f0102040808','8':'0e110e11110e','9':'0e11110f010e',
    '/':'010102040810','-':'00001f000000','>':'100804040810',
}


# Separate banks of 39 tiles. Deduplicate identical Latin button and Cyrillic shapes.
BANKS = ([], [])


def lettering(tile, backing="0"):
    data = bytearray()
    for color, bank in zip("6a", BANKS):
        for glyph in bank + ["00"*6]*(39-len(bank)):
            rows = ['00000000']
            for row in bytes.fromhex(glyph):
                rows.append('0' + ''.join(color if row & (16 >> x) else '0'
                                          for x in range(5)) + '00')
            paper = '1' if color=='6' and glyph in [GLYPHS[d] for d in '5678'] else backing
            data += tile([r.replace('0',paper) for r in rows + ['00000000']])
    return data


def write(cells, x, y, text, ink=0):
    check(text, (32 if y == 2 else len(cells[y])) - x)
    bank = BANKS[ink]
    for i, char in enumerate(text):
        if char == ' ':
            cells[y][x+i] = 0
            continue
        glyph = GLYPHS[char]
        if glyph not in bank:
            if len(bank)==39:
                label(cells,x+i,y,char,"a" if ink else "6")
                continue
            bank.append(glyph)
        cells[y][x+i] = 16 + ink*39 + bank.index(glyph)


def layout(room, number, tunnel=False):
    zone = (number - 1) // 3
    cells = [[0]*64 for _ in range(32)]
    # Steel window bays, floor trusses and recessed maintenance lights.
    def metal(rows):
        return art(rows.split())

    brace = metal('00000127 00001274 00012745 00127453 01274532 12745321 27453210 74532100')
    collar = metal('71111111 75555555 73442333 71221111 72333333 73333333 71111111 70000000')
    pipe = metal('77777777 22222222 55555555 44444444 33333333 22222222 11111111 77777777')
    rim = metal('77777777 55555555 33333333 22222222 77777777 34444443 33333333 77777777')
    rail = metal('66666665 55555554 34444443 22222222 17222271 17777771 13333331 77777777')
    vent = metal('11111111 73333337 77272727 77272727 77272727 77272727 71111117 77777777')
    bolt = metal('77777777 12222221 12344321 12355321 12277221 11222211 77777777 11111111')
    seam = metal('66666667 34444447 23222227 11111117 12111217 11111117 77777777 77777777')
    conduit = metal('77777777 11222211 34444433 22222222 77777777 91111119 77777777 11111111')
    post = metal('72432771 72432771 72432771 72432771 72432771 72432771 72432771 72432771')
    strut = metal('77243327 77243327 77724332 07772433 00777243 00077724 00007772 00000777')
    inset = metal('77777777 71111117 71999917 71888817 71999917 71111117 77777777 77777777')
    lamp = metal('77777777 73333337 7ffffff7 76666667 7ffffff7 14444441 12222221 00000000')
    lamp_end = metal('77777777 11111111 22227777 55537333 33227333 77777777 00000000 00000000')
    cross = metal('27777772 32777723 73277237 77322377 77233277 72377327 23777732 37777773')
    overhang = metal('11111111 17777771 17777771 17777771 17777771 17777771 77777777 00000000')
    for x in range(64):
        q = x%16
        cells[4][x] = pipe if q not in (0,7,8,15) else bolt
        cells[5][x] = (bolt,vent,vent,inset)[x%4] if q in (0,1,2,3,12,13,14,15) else cross
        cells[6][x] = rim
        cells[7][x] = overhang
        for y in range(8,24):
            cells[y][x] = 95
        if q in (0,15):
            for y in range(7,24):
                cells[y][x] = (bolt if y in (8,16,22) else post) | (0x4000 if q==15 else 0)
        if q in (1,14):
            cells[8][x] = strut | (0x4000 if q==14 else 0)
        if q in (1,14):
            flip = 0x4000 if q==14 else 0
            cells[9][x] = brace | flip

        if q in (0,15):
            for y in (10,19):
                cells[y][x] = collar | (0x4000 if q==15 else 0)
        if q in (2,13):
            cells[8][x] = brace | (0x4000 if q==13 else 0)
        if q in (5,10):
            cells[7][x] = lamp_end | (0x4000 if q==10 else 0)
        if 6<=q<=9:
            cells[7][x] = lamp
        cells[23][x] = 95 if q not in (0,15) else bolt
        cells[24][x] = seam if x%4==3 else rail
        cells[25][x] = (bolt,vent,vent,bolt,conduit,conduit,conduit,conduit)[x%8]
    cells[26] = [rim]*64
    cells[27] = [cross if x%4 else bolt for x in range(64)]
    # Architectural silhouettes frame the landscape. Keep the floor and hazards intact.
    if zone:
        for x in range(64):
            q=x%16
            if q in (0,15) and zone in (3,4,5,6):
                for y in range(10,23):
                    cells[y][x]=95
            if zone==1:
                cells[5][x]=vent if q%4 else bolt
                if q in (0,15):
                    for y in range(11,19):
                        cells[y][x]=collar if y%3==0 else post
            if zone==2:
                cells[5][x]=inset if q%4 else vent
                if q in (3,12): cells[8][x]=cross
            if zone==3:
                cells[5][x]=strut if q%4 else lamp
                cells[27][x]=pipe
            if zone==4:
                cells[5][x]=pipe if q%4 else collar
                cells[7][x]=vent if q%4 else lamp
            if zone==5:
                cells[5][x]=brace | (0x4000 if q%2 else 0)
                cells[27][x]=cross
            if zone==6:
                cells[5][x]=cross if q%4 else inset
                cells[7][x]=bolt if q%4 else lamp
            if zone==7:
                cells[5][x]=lamp if q in (1,2,13,14) else vent
                if q in (0,15):
                    for y in range(10,23):
                        cells[y][x]=inset if y%4 else bolt
    if tunnel: return cells
    for x in range(room.left//8, room.right//8):
        for y in range(15, 28):
            cells[y][x] = 95 if y < 22 else 0
    if room.left:
        cells[25][room.left//8-1] = cells[25][room.right//8] = 4
    for index, center in enumerate((room.press, room.second)):
        if not center:
            continue
        mid = center//8
        for y in range(6, 24):
            cells[y][mid-4:mid+4] = [95]*8
            if y < 10:
                cells[y][mid-1:mid+1] = [12, 13]
        # Bolted socket at the top of each piston.
        cells[6][mid-4:mid+4] = [rim,bolt,vent,12,13,vent,bolt,rim]
        cells[7][mid-3:mid+3] = [strut,inset,12,13,inset,strut|0x4000]
        for y in (14, 15, 22):
            cells[y][mid-4] = cells[y][mid+3] = 94 if index else 10
        half = 2 if number==1 else 3
        cells[25][mid-half:mid+half] = [4]*(half*2)
        for dx in (-half,half-1):
            cells[24][mid+dx] = art(['aaaaaaaa','77777777','66666666','55555555','33333333','22222222','11111111','11111111'])
    if number % 3 == 0:
        for y in range(15, 24):
            cells[y][57:63] = [6] + [8]*4 + [6]
        cells[14][57:63] = [9]*6
        cells[13][59:61] = [7, 7]
        switch = 56 if number == 6 else 54
        cells[18][switch] = 14
        cells[21][switch] = 7
        cells[22][switch] = cells[23][switch] = 6
        write(cells, 55, 9, 'X ПУСК', 1)
    else:
        cells[20][54:57] = [15]*3
        cells[24][59:61] = [9, 9]
    write(cells, 1, 2, ZONES[zone], 1)
    write(cells, 11, 2, f'{(number-1)%3+1}/12 {SECTIONS[number-1]}')
    if room.right - room.left > 64:
        for col in range(room.left//8, room.right//8):
            cells[26][col] = 96
            if col % 5 == 0:
                for y in range(16, 26):
                    cells[y][col] = 97
    if number == 1:
        write(cells, 42, 16, 'ЛЕНТА >', 1)
    if number in (5,15,20):
        write(cells, 14, 11, 'ЛИФТ', 1)
        for y in range(8,28):
            for col in (30,35):
                cells[y][col] = art(['01233210','01233210','01244210','01233210']*2)
    if number == 7:
        write(cells, 38, 13, 'П1  A ПРЫЖОК', 1)
        cells[24][42:44] = [4,4]
        cells[23][41] = cells[23][44] = 10
    if number in (10,24):
        write(cells, 39, 10, 'П2 ЛАЗЕР', 1)
        for col in (44,45):
            cells[12][col] = cells[24][col] = 94
    if number in (14,15):
        write(cells, 25 if number==14 else 9, 15, 'НАЗАД' if number==14 else 'РАЗГОН', 1)
    if number in (16,22):
        for mid in (23,39):
            for col in (mid-1,mid):
                cells[12][col] = cells[24][col] = 94 if mid==39 else 10
        write(cells,22,10,'1',1)
        write(cells,38,10,'2',1)
    if number in (19,21,23):
        mid = {19:27,21:29,23:33}[number]
        cells[24][mid-2:mid+2] = [4]*4
        write(cells,mid-2,16,'ПРЫЖОК',1)
    if number == 20:
        write(cells,23,10,'БЫСТРЫЙ ЛИФТ',1)
    if number == 2:
        write(cells, 3, 8, 'НА ЗВОНОК СМЕНИ ПЛАТФОРМУ', 1)
    if number == 3:
        write(cells, 25, 19, 'ЖДИ', 1)
        cells[24][25:29] = [9]*4
    if room.tracks and number != 4:
        for i in range(6):
            cells[12][4+i] = 98 | ((i+1)<<10)
            if room.tracks == 2:
                cells[13][4+i] = 99 | ((i+1)<<10)
        for col in range(room.left//8+1, room.right//8-1):
            cells[23][col] = 96
    if number in LANES:
        terminal(cells)
    if number in (8,11,13,18,23):
        for start in (18, 36):
            for y in range(24, 28):
                cells[y][start:start+12] = [0]*12
            cells[25][start-1] = cells[25][start+12] = 4
        if number == 11:
            write(cells, 3, 10, 'СЛЕДИ ЗА ВСПЫШКОЙ', 1)
    if number in (9,11,12,18,21,22,24):
        write(cells, 39, 12, 'A ПРЫЖОК', 1)
        if number in (9,21):
            write(cells, 3, 9, 'ПЕРЕПРЫГНИ СТРЕЛЫ', 1)
        cells[21][50] = 100 | (7<<10)
        cells[22][50] = 100 | (7<<10)
    # Keep vents clear of press markings, lift tracks and gaps.
    for start in range(0,64,16):
        for offset in (6,12,5,13):
            x = start+offset
            if cells[25][x:x+2]==[conduit]*2 and cells[26][x:x+2]==[rim]*2:
                cells[25][x:x+2] = [252,253]
                cells[26][x:x+2] = [254,255]
                break
    return cells


def screen(end):
    cells = [[0]*64 for _ in range(32)]
    for y in (4, 23):
        cells[y][:32] = [9]*32
    for x in (2, 3, 28, 29):
        for y in range(5, 23):
            cells[y][x] = 6 if x in (2,29) else 5
    for x in range(6, 26):
        cells[6][x] = cells[21][x] = 96
    for x in (7, 23):
        for y in range(12, 17):
            cells[y][x] = 97
    if end:
        for y,line in [(7,'СТУДИЯ'),(9,'ВСЕ     СОЛО'),(20,'START В МЕНЮ')]:
            write(cells, (32-len(line))//2, y, line, 1)
        write(cells, 9, 11, 'L  ТВОЙ МИКС R', 1)
        write(cells, 9, 19, 'A СМЕНА РЕЖИМА', 1)
        write(cells, 8, 15, '1 2 3 4 5 6 7 8')

    else:
        write(cells, 8, 11, 'L             R', 1)
        write(cells, 10, 18, 'START ИГРАТЬ', 1)
        write(cells, 3, 22, 'A КОНВЕЙЕР B ЛИНИЯ X ЯРУСЫ', 1)
        write(cells, 5, 24, 'SELECT ПУЛЬС', 1)
        # Rotate the six for 3.9 without displacing a glyph from the full HUD bank.
        write(cells, 24, 24, '3.6')
        cells[24][26] |= 0xc000
        write(cells, 27, 24, '.2')
        write(cells, 8, 15, '1 2 3 4 5 6 7 8')
        write(cells, 5, 20, 'Y', 1)
        write(cells, 7, 20, 'СТУДИЯ ПОСЛЕ 1 УРОВНЯ')
    return cells


LANES = {
    1: [('PRESS', 2)], 4: [('DECK B ON', 3)],
    7: [('PRESS A', 2), ('PRESS B', 2)],
    8: [('FLOOR A', 2), ('FLOOR B', 2)],
    9: [('SHOT', 2), ('DOOR OPEN', 2)],
    10: [('PRESS A', 4), ('PRESS B', 4)],
    11: [('FLOOR A', 4), ('FLOOR B', 4), ('SHOT', 2)],
    12: [('PRESS A', 4), ('PRESS B', 4), ('SHOT', 2)],
}


LANES.update({
    13: [('FLOOR A',3),('FLOOR B',3)],
    14: [('PRESS A',4),('PRESS B',3)],
    16: [('LASER A',4),('LASER B',4)],
    18: [('FLOOR A',3),('FLOOR B',3),('SHOT',3)],
    19: [('PRESS A',4),('PRESS B',4)],
    21: [('SHOT',3),('DOOR OPEN',2)],
    22: [('LASER A',4),('LASER B',4),('SHOT',2)],
    23: [('FLOOR A',3),('FLOOR B',3)],
    24: [('PRESS A',4),('PRESS B',4),('SHOT',3)],
})

# The window uses opaque Mode 1 tiles on BG2. Tile 95 stays transparent.
GLYPHS = dict(FONT)
GLYPHS.update(dict(zip("АВЕКМНОРСТУХ", [FONT[c] for c in "ABEKMHOPCTYX"])))
GLYPHS.update({
    'Б':'1f101e11111e','Г':'1f1010101010','Д':'0e0a0a0a1f11',
    'И':'111315191111','Й':'0a1113151911','Л':'0f0909090911',
    'П':'1f1111111111','Ч':'1111110f0101','Ш':'15151515151f',
    'Ы':'11111d15151d','Ь':'10101e11111e','Я':'0f11110f0911',
    'З':'1e010601011e','Ж':'15150e0e1515','Ц':'121212121f01',
    'Щ':'151515151f01','Ю':'1215151d1512','Ё':'0a1f101e101f',
    '.':'000000000404','У':'11110f01021c','Э':'1e010f01011e','Ъ':'18180e09090e','Ф':'040e15150e04','+':'0004041f0404'})
EXTRA = []


def art(rows):
    if rows not in EXTRA:
        EXTRA.append(rows)
    assert len(EXTRA) <= 154
    return 102 + EXTRA.index(rows)


def label(cells, x, y, text, ink='6'):
    check(text, len(cells[y]) - x)
    for j, ch in enumerate(text):
        if ch != ' ':
            lines = ['11111111']
            for row in bytes.fromhex(GLYPHS[ch]):
                lines.append('1'+''.join(ink if row & (16 >> k) else '1' for k in range(5))+'11')
            cells[y][x+j] = art(lines + ['11111111'])


def terminal(cells):
    label(cells, 2, 14, 'X ПУЛЬТ', 'a')
    cells[15][5] = art(['00000000','ccccccc0','0ccccc00','00ccc000','000c0000']+['00000000']*3)
    for j, pattern in enumerate([
        ['00111111','01666666','016ddddd','016d1111','016ddddd','016d1111','016ddddd','01611111'],
        ['11111100','66666110','dddd6110','111d6110','dddd6110','111d6110','dddd6110','11116110'],
        ['16666666','11333333','00111111','00164433','00163333','00163aa3','00163333','00111111'],
        ['66666611','33333111','11111100','33333100','33333100','3aa33100','33333100','11111100'],
        ['00164333']*7+['01666666'],['33333100']*7+['66666610']]):
        cells[21+j//2][5+j%2] = art(pattern)


def editor(i, hint=0, wing=None):
    cells = [[95]*32 for _ in range(32)]
    if wing is None:
        write(cells,1,2,ZONES[(i-1)//3],1)
        write(cells,11,2,str((i-1)%3+1)+'/12 '+SECTIONS[i-1])
    else:
        write(cells,1,2,'РЕМЦЕХ',1)
        write(cells,10,2,('4/12','7/12')[wing])
    n = len(LANES[i])
    top, bottom = 5, 16+2*(n-1)
    for y in range(top,bottom+1):
        for x in range(1,19):
            cells[y][x] = art([''.join('c' if (y==top and v==0 or y==bottom and v==7 or
                x==1 and u==0 or x==18 and u==7) else '1' for u in range(8)) for v in range(8)])
    title = {1:'ПРЕСС 01',4:'ПЛАТФОРМА',7:'ДВА ПРЕССА',8:'ДВА ЛЮКА',
             9:'СТРЕЛЫ И ДВЕРЬ',10:'ДВА ПРЕССА',11:'ЛЮКИ И СТРЕЛЫ',12:'ПРЕССЫ И СТРЕЛЫ'}
    title.update({13:'ОТЛИВ',14:'ДВА ПРЕССА',16:'ДВА ЛАЗЕРА',18:'ЛЮКИ И СТРЕЛЫ',
                  19:'ЦЕПЬ',21:'РАЗРЯД И ДВЕРЬ',22:'ЛАЗЕРЫ И СТРЕЛЫ',
                  23:'ЛЮКИ И РАЗРЯД',24:'ПРОБУЖДЕНИЕ'})
    if wing is not None:
        write(cells,2,6,('ЗАЛ ПРИВОДОВ','РЕЛЕЙНАЯ')[wing],1)
        label(cells,2,8,('ВЫБЕРИ 2 УДАРА','ВКЛЮЧИ 3 ДОЛИ')[wing])
        for k in range(8 if wing else 4):
            (write if k>=4 else label)(cells,3+2*k if wing else 5+3*k,9,str(k+1))
    else:
        label(cells,2,6,title[i],'a')
        if n==1:
            prompts = ('ВЫБЕРИ 2 УДАРА','ДОБАВЬ 1 УДАР','НАЖМИ X ДЛЯ ИГРЫ')
            label(cells,2,8,prompts[hint] if i==1 else 'ВКЛЮЧИ 3 ДОЛИ')
            for k in range(4):
                label(cells,5+3*k,9,str(k+1))
        else:
            if i not in (7,10):
                cue = {14:'ЛЕНТА НАЗАД',16:'ОБА ЛАЗЕРА ВКЛ',19:'П1 + РАЗРЯД',21:'СТ + РАЗРЯД',
                       22:'ОБА ЛАЗЕРА ВКЛ',23:'Л1 + РАЗРЯД',24:'П2 + ЛАЗЕР'}
                label(cells,2,8,cue.get(i,'ЗАПОЛНИ СТРОКИ'))
            for r,(name,_) in enumerate(LANES[i]):
                label(cells,2,10+2*r,{'PRESS A':'П1','PRESS B':'П2','FLOOR A':'Л1','FLOOR B':'Л2','SHOT':'СТ','DOOR OPEN':'ДВ','LASER A':'1','LASER B':'2'}[name])
        if i in (7,10):
            label(cells,2,8,'П1 + РАЗРЯД' if i==7 else 'П2 + ЛАЗЕР')
    for y,key1,act1,key2,act2 in [(bottom-3,'A','УДАР' if i==1 and wing is None else 'ШАГ','Y','СЛУШАТЬ'),(bottom-1,'X','ГОТОВО','B','ВЫЙТИ')]:
        label(cells,3,y,act1,'c' if key1=='X' else '6')
        label(cells,11,y,act2)
        for x,key in ((2,key1),(10,key2)):
            # Generate inverted keycaps directly to save scarce VRAM tiles.
            ink = 'c' if key == 'X' else 'a'
            rows = [ink*8]
            for bits in bytes.fromhex(GLYPHS[key]):
                rows.append(ink + ''.join('1' if bits & (16 >> k) else ink for k in range(5)) + ink*2)
            cells[y][x] = art(rows + [ink*8])
    if i == 1 and wing is None:
        for x in range(19,ROOMS[i-1].press//8):
            cells[9][x]=art(['00000000']*3+['44444444']*2+['00000000']*3)
        cells[9][ROOMS[i-1].press//8]=art(['000cc000','00cccc00','0cc11cc0','cc1111cc','cc1111cc','0cc11cc0','00cccc00','000cc000'])
    return struct.pack('<1024H', *(v | 0x2000 for row in cells for v in row))


def rotors(tile, asm, header):
    from math import atan2, hypot, pi
    # Four contiguous 4bpp tiles at the end of the BG1 character page.
    assert 102 + len(EXTRA) <= 252
    frames = bytearray()
    for phase in range(8):
        rows = []
        for y in range(16):
            line = ''
            for x in range(16):
                u,v = x-7.5,y-7.5
                d = hypot(u,v)
                blade = int((atan2(v,u)/pi*16 + d*.65 - phase) % 8)
                c = '1' if d>7.8 else '5' if d>6.8 and v<0 else '3' if d>6.8 else '7'
                if d<6: c = '72234577'[blade]
                if d<2: c = '5' if d<1 else '1'
                line += c
            rows.append(line)
        for y in (0,8):
            for x in (0,8):
                frames.extend(tile([r[x:x+8] for r in rows[y:y+8]]))
    Path('build/rotors.bin').write_bytes(frames)
    asm.append('.section "rotors" superfree\nrotors:\n.incbin "build/rotors.bin"\n.ends')
    header.append('extern u8 rotors;')


def generate(tile, palette):
    maps = [screen(False)] + [layout(r, i) for i, r in enumerate(ROOMS, 1)] + [screen(True)]
    asm, header = [], []
    import course
    course.generate(layout,write,Room,tile,asm,header)
    import mill
    mill.generate(layout,write,Room,tile,asm,header)
    import shaft
    shaft.generate(layout,write,Room,tile,asm,header)
    import beatway
    beatway.generate(layout,write,Room,tile,asm,header)
    import workshop
    workshop.generate(layout,write,Room,tile,asm,header)
    import routes
    routes.generate(layout,write,Room,asm,header)
    title.generate(maps[0], GLYPHS, tile, palette, asm, header)
    depth.generate(asm,header)
    lighting.generate(asm,header)
    awakening.generate(asm,header,tile)
    for i in range(1,4):
        service.fit(maps[i], ROOMS[i-1], art)
    # The amber route signs need opaque lettering over the inspection lamps.

    signs = lettering(tile, '1')[39*32:]
    Path("build/steel.bin").write_bytes(palette(service.STEEL) + service.press(tile) + signs + atmosphere.effects(tile, palette) + service.signal(tile, palette))
    asm.append('.section "steel" superfree\nsteel:\n.incbin "build/steel.bin"\n.ends')
    header.append("extern u8 steel;")
    # The title can use the space occupied by editor pages during gameplay.
    pages = bytearray()
    for name in ZONES:
        cells = [[95]*32 for _ in range(32)]
        write(cells, (32-len(name))//2, 11, name, 1)
        pages.extend(struct.pack('<1024H', *(v | 0x2000 for row in cells for v in row)))
    cells = [[95]*32 for _ in range(32)]
    for y in range(6,15):
        cells[y][3:29] = [0]*26
    for y, line in [(7, 'ПАУЗА'), (9, 'START   ПРОДОЛЖИТЬ'), (11, 'SELECT  В МЕНЮ'),
                    (13, 'ЗАПИСЬ В КОНЦЕ УРОВНЯ')]:
        label(cells, (32-len(line))//2, y, line, 'a' if y==7 else '6')
    pause = struct.pack('<1024H', *(v | 0x2000 for row in cells for v in row))
    overview=bytearray()
    for current in range(8):
        panel=[row[:] for row in cells]
        for y in range(15,26): panel[y][3:29]=[0]*26
        label(panel,10,15,'L R  КАРТА')
        for i,name in enumerate(ZONES):
            y=24-i
            write(panel,8,y,str(i+1)+'/8')
            write(panel,13,y,name,1)
            if i==current: write(panel,6,y,'>',1)
            if i<current: panel[y][23]=9
        overview.extend(struct.pack('<1024H', *(v | 0x2000 for row in panel for v in row)))
    for name, data in [('hudNames',pages), ('hudPause',pause), ('hudOverview',overview)]:
        Path(f'build/{name}.bin').write_bytes(data)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
    for h in (1,2):
        Path(f'build/hudPrompt{h}.bin').write_bytes(editor(1,h))
        asm.append(f'.section "prompt{h}" superfree\nprompt{h}:\n.incbin "build/hudPrompt{h}.bin"\n.ends')
        header.append(f'extern u8 prompt{h};')
    for i, cells in enumerate(maps):
        hud = [95]*1024
        if 0 < i < len(maps)-1:
            hud[64:96] = [v | 0x2000 for v in cells[2][:32]]
            cells[2] = [0]*64
        Path(f"build/hud{i}.bin").write_bytes(struct.pack("<1024H", *hud))
        data = [v for page in (0, 32) for row in cells for v in row[page:page+32]]
        Path(f"build/map{i}.bin").write_bytes(struct.pack("<2048H", *data))
        asm.append(f'.section "map{i}" superfree\nmap{i}:\n.incbin "build/map{i}.bin"\nhud{i}:\n.incbin "build/hud{i}.bin"\n.ends')
        if i in LANES:
            Path(f"build/hudEdit{i}.bin").write_bytes(editor(i))
            asm.append(f'.section "edit{i}" superfree\nedit{i}:\n.incbin "build/hudEdit{i}.bin"\n.ends')
            header.append(f"extern u8 edit{i};")
        header.append(f"extern u8 map{i}, hud{i};")
    header += ['static void loadMap(u16 room)', '{', '    switch (room)', '    {']
    for i in [0, *range(1,len(maps)-1,3), len(maps)-1]:
        header.append(f"    case {i}:")
        count = 1 if i in (0, len(maps)-1) else 3
        if i == 0:
            header.append("        dmaCopyCGram(&titleArt, 48, 32);")
            header.append("        dmaCopyVram(&titleArt+32, 0x3800, TITLE_BYTES);")
            header.append("        dmaCopyVram(&hudNames, 0x5800, 16384);")
        if i == 1:
            header += ['        dmaCopyVram(&prompt1, 0x6c00, 2048);',
                       '        dmaCopyVram(&prompt2, 0x7000, 2048);']
        for part in range(count):
            if i+part in LANES:
                header.append(f"        dmaCopyVram(&edit{i+part}, {0x6000 + part*1024:#x}, 2048);")
            header.append(f"        dmaCopyVram(&map{i+part}, {0x3000 + part*2048:#x}, 4096);")
            header.append(f"        dmaCopyVram(&hud{i+part}, {0x5000 + part*1024:#x}, 2048);")
        header.append("        break;")
    header += ['    }', '}', 'static void geometry(u16 room)', '{', '    switch (room)', '    {']
    for i, r in enumerate(ROOMS, 1):
        header.append(f'    case {i}: configure({", ".join(map(str, r[1:]))}); break;')
    header += ['    }', '}']
    header += ['static void quotas(u16 id)', '{', '    switch (id)', '    {']
    for i, lanes in LANES.items():
        counts = [n for _, n in lanes] + [0]*3
        header.append(f'    case {i}: rows = {len(lanes)}; need[0] = {counts[0]}; need[1] = {counts[1]}; need[2] = {counts[2]}; break;')
    header += ['    default: rows = 0;', '    }', '}']
    for wing,name in enumerate(('drive','relay')):
        with Path('build/'+name+'.bin').open('ab') as out:
            out.write(editor(1,wing=wing))
    rotors(tile, asm, header)
    Path('build/maps.inc').write_text('\n'.join(asm)+'\n')
    Path('build/level.h').write_text('\n'.join(header)+'\n')
