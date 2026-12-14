"""Generate level geometry, SNES map pages and matching C definitions."""
from pathlib import Path
import struct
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


ROOMS = [
    Room("SIGNAL", 128, 0, 272, 328),
    Room("TRANSFER", left=96, right=416, width=32, tracks=2),
    Room("COUNTER", 176, 256, phase=78),
    Room("CONDUCTOR", left=96, right=416, width=32, tracks=2),
    Room("PRESSURE", 0, 392, 184, 352, 24, 48, 1, 104),
    Room("CODA", 0, 400, 80, 400, 16, 32, 2, 26),
    Room("UNISON", 184, 248, phase=78),
    Room("HATCHES", phase=26),
    Room("VOLLEY"),
    Room("OFFSET", 176, 272, phase=0),
    Room("CROSSING", phase=78),
    Room("FINALE", 176, 248, phase=52),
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


def lettering(tile):
    data = bytearray()
    for color in "6a":
        for glyph in FONT.values():
            rows = ['00000000']
            for row in bytes.fromhex(glyph):
                rows.append('0' + ''.join(color if row & (16 >> x) else '0'
                                          for x in range(5)) + '00')
            data += tile(rows + ['00000000'])
    return data


def write(cells, x, y, text, ink=0):
    for i, char in enumerate(text):
        cells[y][x+i] = 0 if char == ' ' else 16 + ink*len(FONT) + list(FONT).index(char)


def layout(room, number):
    zone = (number - 1) // 3
    cells = [[0]*64 for _ in range(32)]
    for y in range(5, 24):
        for x in range(64):
            if x % 8 == 0:
                cells[y][x] = 6
            elif y in (5, 13, 20):
                cells[y][x] = 2
            elif zone == 0:
                cells[y][x] = 1 if y < 10 or y > 16 else 0
            elif zone == 1:
                cells[y][x] = 5 if x % 8 in (2, 3) else 0
            elif zone == 2:
                cells[y][x] = 5 if y % 6 == 0 else (1 if x % 4 == 2 else 0)
            else:
                cells[y][x] = 12 if x % 8 in (3, 5) else 0
    cells[24] = [3]*64
    cells[25] = [9]*64
    cells[26] = cells[27] = [5]*64
    for x in range(room.left//8, room.right//8):
        for y in range(15, 28):
            cells[y][x] = 0
    if room.left:
        cells[25][room.left//8-1] = cells[25][room.right//8] = 4
    for index, center in enumerate((room.press, room.second)):
        if not center:
            continue
        mid = center//8
        for y in range(6, 24):
            cells[y][mid-4:mid+4] = [0]*8
            if y < 14:
                cells[y][mid-1:mid+1] = [12, 13]
        for y in (14, 15, 22):
            cells[y][mid-4] = cells[y][mid+3] = 94 if index else 10
        cells[25][mid-3:mid+3] = [4]*6
    if number % 3 == 0:
        for y in range(15, 24):
            cells[y][57:63] = [6] + [8]*4 + [6]
        cells[14][57:63] = [9]*6
        cells[13][59:61] = [7, 7]
        switch = 56 if number == 6 else 54
        cells[18][switch] = 14
        cells[21][switch] = 7
        cells[22][switch] = cells[23][switch] = 6
        write(cells, 55, 9, 'Y POWER', 1)
    else:
        cells[20][54:57] = [15]*3
        cells[24][59:61] = [9, 9]
    write(cells, 1, 2, f'L{zone+1} {("SERVICE","REACTOR","FOUNDRY","OVERDRIVE")[zone]}', 1)
    write(cells, 15, 2, f'{(number-1)%3+1}/3 {room.name}')
    if room.right - room.left > 64:
        for col in range(room.left//8, room.right//8):
            cells[26][col] = 96
            if col % 5 == 0:
                for y in range(16, 26):
                    cells[y][col] = 97
    if number == 1:
        write(cells, 2, 9, 'GO', 1)
        write(cells, 23, 10, 'B JUMP')
    if number == 2:
        write(cells, 3, 8, 'SWAP ON THE CHIME', 1)
    if number == 3:
        write(cells, 25, 19, 'HOLD', 1)
        cells[24][25:29] = [9]*4
    if room.tracks and number != 4:
        for i in range(6):
            cells[12][4+i] = 98 | ((i+1)<<10)
            if room.tracks == 2:
                cells[13][4+i] = 99 | ((i+1)<<10)
        for col in range(room.left//8+1, room.right//8-1):
            cells[23][col] = 96
    if number in LANES:
        write(cells, 1, 7, 'Y EDIT', 1)
        cells[20][4] = 7
        cells[21][4] = cells[22][4] = cells[23][4] = 6
    if number in (8, 11):
        for start in (18, 36):
            for y in range(24, 28):
                cells[y][start:start+12] = [0]*12
            cells[25][start-1] = cells[25][start+12] = 4
        if number == 11:
            write(cells, 3, 10, 'WATCH THE FLASH', 1)
    if number in (9, 11, 12):
        write(cells, 39, 12, 'B JUMP', 1)
        if number == 9:
            write(cells, 3, 9, 'JUMP THE DARTS', 1)
        cells[21][50] = 100 | (7<<10)
        cells[22][50] = 100 | (7<<10)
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
    lines = (['SYSTEM ONLINE', 'NODES 4/4', 'START TO REPLAY'] if end
             else ['MACHINE AWAKENING', 'B JUMP  Y LINK', 'PRESS START'])
    for y, line in zip((9, 14, 19), lines):
        write(cells, (32-len(line))//2, y, line, int(y != 14))
    if not end:
        write(cells, 10, 11, 'PULSE  V1-3', 1)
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


def editor(i):
    cells = [[95]*32 for _ in range(32)]
    for y in range(1, 16):
        cells[y] = [0]*32
    write(cells, 1, 2, 'BEAT LAB    B SET    X PLAY', 1)
    write(cells, 1, 4, 'NEED')
    for j in range(8 if i >= 9 else 4):
        write(cells, 13+j*2, 4, str(j+1))
    for j, (name, count) in enumerate(LANES[i]):
        write(cells, 1, 6+j*2, f'{count} {name}', 1)
    write(cells, 1, 13, 'SELECT CLEAR    Y RUN', 1)
    write(cells, 1, 15, 'FILL EACH ROW TO ITS NUMBER')
    write(cells, 1, 21, 'ON', 1)
    write(cells, 5, 21, ('FLOOR SOLID' if i in (8,11) else 'PRESS DOWN' if i in (1,7,10,12) else 'DECK B SOLID' if i == 4 else 'SHOT OR OPEN'))
    write(cells, 1, 25, 'IN GAME   SELECT TO EDIT')
    return struct.pack('<1024H', *(v | 0x2000 for row in cells for v in row))


def generate():
    maps = [screen(False)] + [layout(r, i) for i, r in enumerate(ROOMS, 1)] + [screen(True)]
    asm, header = [], []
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
    for i in [0, 1, 4, 7, 10, len(maps)-1]:
        header.append(f"    case {i}:")
        count = 1 if i in (0, len(maps)-1) else 3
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
    Path('build/maps.inc').write_text('\n'.join(asm)+'\n')
    Path('build/level.h').write_text('\n'.join(header)+'\n')
