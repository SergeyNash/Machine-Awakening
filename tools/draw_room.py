"""Draw the calibration bay and encode its graphics as SNES assets."""

import level
import story
import struct
import sys
from pathlib import Path


ROOM_PALETTE = [
    (1, 2, 4), (3, 5, 8), (4, 7, 11), (6, 9, 13), (8, 12, 16),
    (11, 16, 20), (23, 28, 31), (3, 4, 6), (29, 13, 3), (10, 4, 2),
    (31, 21, 4), (18, 8, 2), (6, 30, 24), (7, 28, 17), (10, 15, 19), (1, 2, 4),
]
ROBOT_PALETTE = [
    (0, 0, 0), (3, 5, 8), (6, 12, 16), (11, 20, 23), (20, 27, 28),
    (30, 30, 26), (24, 17, 4), (4, 29, 24), (31, 18, 3), (18, 8, 1), (31, 6, 2),
]
ROBOT = [
    "................", "....11111111....", "....14444331....", "...1554444321...",
    "...1431777711...", "...1431777711...", "...1543333321...", "....13322111....",
    "...1134442111...", "..121346421221..", "..121344421221..", "..111322221111..",
    "....12211221....", "....12311321....", "...1222112221...", "...1111111111...",
]
WALL, PANEL, PIPE, FLOOR, STRIPES, GRATE, COLUMN, LIGHT, DOOR, RIM = range(10)


def tile(rows):
    assert len(rows) == 8 and all(len(row) == 8 for row in rows)
    data = bytearray()
    for first_plane in (0, 2):
        for row in rows:
            for plane in (first_plane, first_plane + 1):
                data.append(sum(((int(pixel, 16) >> plane) & 1) << (7 - x)
                                for x, pixel in enumerate(row)))
    return data


def palette(colors):
    values = [r | (g << 5) | (b << 10) for r, g, b in colors]
    return struct.pack("<16H", *values, *([0] * (16 - len(values))))


def background_tiles():
    graphics = b"".join(tile(rows) for rows in [
        ["11111111"] * 8,
        ["33333331", "32222221", "32222221", "32222221",
         "32222221", "32222221", "32226221", "11111111"],
        ["11111111", "44444444", "55555555", "44444444",
         "33333333", "11111111", "22222222", "22222222"],
        ["66666666", "44444444", "54644444", "44444444",
         "33333333", "33333333", "22222222", "11111111"],
        ["77aa77aa", "7aa77aa7", "aa77aa77", "a77aa77a"] * 2,
        ["33333333", "37171713", "37171713", "37171713",
         "37171713", "37171713", "37171713", "33333333"],
        ["14554471", "14554471", "14554471", "14554471"] * 2,
        ["77777777", "79444497", "79888897", "79888897",
         "79888897", "79888897", "79333397", "77777777"],
        ["eeeeeeee"] * 8,
        ["55555555", "44444444", "33333333", "33333333",
         "33333333", "33333333", "33333333", "77777777"],
        ["77777777", "7dddddd7", "7dddddd7", "7dddddd7",
         "7dddddd7", "7dddddd7", "7dddddd7", "77777777"],
        ["11111111", "1dd11111", "11dd1111", "111dd111",
         "111dd111", "11dd1111", "1dd11111", "11111111"],
        ["11234432"] * 8,
        ["23443211"] * 8,
        ["71111117", "78811887", "71888817", "71188117",
         "71188117", "71188117", "71111117", "77777777"],
        ["11111111", "16611111", "11661111", "11166111",
         "11166111", "11661111", "16611111", "11111111"],
    ]) + level.lettering(tile) + tile(["77777777"] + ["7bbbbbb7"]*6 + ["77777777"])


    graphics += bytes(32)
    graphics += tile(["22222222", "11111111", "111c1111", "11111111"] * 2)
    graphics += tile(["11123111", "11132111", "11123111", "11132111"] * 2)
    for color in ("1", "2"):
        graphics += tile(["00000000"] + ["0"+color*6+"0"]*4 + ["00000000"]*3)
    graphics += tile(["77777777", "79999997", "79111197", "79111197",
                      "79111197", "79111197", "79999997", "77777777"])
    graphics += tile(["00000000"] + ["03333330"]*4 + ["00000000"]*3)
    graphics += b"".join(tile(rows) for rows in level.EXTRA)
    return graphics


def robot_tiles():
    # A 16x16 SNES sprite reads the bottom pair one 16-tile row later.
    pixels = [row.replace(".", "0") for row in ROBOT]
    head = ["1111111111111111", "4444444444444444", "3333333333333333",
            "3151222332221513", "3111222332221113", "1111111111111111"]
    for row in range(6):
        head.append("".join("8" if (x + row) % 8 < 4 else "1" for x in range(16)))
    head.extend(["1111111111111111", "3777777777777773",
                 "3333333333333333", "1111111111111111"])
    shaft = ["1123454322344321"] * 14 + ["1222222222222221", "1333333333333331"]
    sparks = ["".join("8" if abs(x - 8) == abs(y - 8) else "0"
                      for x in range(16)) for y in range(16)]
    platform = ["7777777777777777", "5555555555555555", "3333333333333333",
                "1221221221221221", "1111111111111111", "2222222222222222",
                "1777111111117771", "1111111111111111"] + ["0" * 16] * 8
    stride = pixels[:13] + ["...123111321....", "..122211112221..", "..1111....1111.."]
    leap = pixels[:12] + ["...1221111221...", "..12221..12221..", "..11111..11111..", "0000000000000000"]
    stride = [row.replace(".", "0") for row in stride]
    leap = [row.replace(".", "0") for row in leap]
    dart = ["0"*16]*4 + [
        "0000080000000000", "0000880000000008", "0008580000000088",
        "0085555555555558", "0885555555555558", "0008580000000088",
        "0000880000000008", "0000080000000000"] + ["0"*16]*4
    hatch = ["5555555555555555", "7777777777777777", "3333333333333333",
             "3111111111111113", "3188811881188813", "3111111111111113",
             "3333333333333333", "1111111111111111"] + ["0"*16]*8
    warning = [row.replace("7", "a").replace("5","8") for row in hatch]
    lock = ["1881188118811881" if i%4 < 2 else "8118811881188118" for i in range(16)]
    graphics = bytearray(256 * 32)
    amber = [row.replace("7", "8") for row in platform]
    sprites = (pixels, head, shaft, sparks, platform, stride, leap, amber,
               dart, hatch, warning, lock)
    for edge, fill in [('3','1'),('5','7'),('8','1'),('8','7'),('7','7'),('a','a')]:
        line = '0'+edge*14+'0'
        sprites += (['0'*16, line, line]+['0'+edge*2+fill*10+edge*2+'0']*10+[line,line,'0'*16],)
    sprites += (['8888888888888888']*3+['0'*16]*13,)
    for mask in range(8):
        mini = []
        for lane, ink in enumerate("785"):
            mini += ["1"+(ink if mask & (1<<lane) else "2")*14+"1"]*4 + ["1"*16]
        sprites += (mini+["1"*16],)
    # Tile 102 onward. A pair of digits shares one sprite with the slash.
    for target in (2,3,4):
        for value in range(target+1):
            ink = '7' if value == target else '8'
            digits = [bytes.fromhex(level.FONT[k]) for k in str(value)+'/'+str(target)]
            lines = ['0'*16]
            for y in range(6):
                lines.append(''.join(''.join(ink if glyph[y] & (16>>x) else '0'
                             for x in range(5)) for glyph in digits)+'0')
            sprites += (lines+['0'*16]*9,)
    for edge, fill in [('3','1'),('5','7'),('8','1'),('8','7')]:
        line = edge*10+'0'*6
        sprites += (['0'*16]*2+[line]+[edge+fill*8+edge+'0'*6]*8+[line]+['0'*16]*4,)
    sprites += (['8'*10+'0'*6]*2+['0'*16]*14,)
    # Slots 44-47: impact flecks, pressure vapour and a second run pose.
    flash = [''.join('5' if (x,y) in ((3,8),(10,4),(12,11)) else
                     '8' if (x,y) in ((4,9),(9,5),(11,12),(7,13),(2,6)) else '0'
                     for x in range(16)) for y in range(16)]
    vapour = [''.join('4' if (x-6)**2+(y-8)**2<32 and (x+3*y)%5==0 else '0'
                      for x in range(16)) for y in range(16)]
    run = pixels[:12] + ['0000122112231000','0001221001233100',
                         '0013310000111100','0011110000000000']
    blink = pixels[:4]+['0001431111111000','0001431777711000']+pixels[6:]
    sprites += (flash, vapour, run, blink)
    # Slots 48-51: belt tread with a moving chevron.
    for offset in range(0,8,2):
        belt = ['5555555555555555']
        for y in range(7):
            belt.append(''.join('8' if (x+abs(y-3)-offset)%8 < 3 else '1'
                                for x in range(16)))
        sprites += (belt+['3222222332222223','2155511221555112',
                         '2133311221333112','1111111111111111']+['0'*16]*4,)
    for phase in range(2):
        arc=[''.join('5' if y==6+abs((x+phase*3)%8-4) else
                     '7' if y==7+abs((x+phase*3)%8-4) else '0'
                     for x in range(16)) for y in range(16)]
        sprites += (arc,)
    beam=['000001a555a10000','000000a858a00000']*8
    aim=['0000000880000000']*3+['0'*16]*5
    warning=['0'*16]*13+['8880111188801111']*3
    lift=['5555555555555555','7777777777777777','3333333333333333',
          '1222222222222221','1222882222228821','1228228222282221',
          '1282222822822221','1111111111111111','0033444444443300',
          '0001222222221000']+['0'*16]*6
    sprites += (beam,aim*2,warning,lift)
    # Slots 58 and 59 flash only sounding cells at the playhead.
    for slot in (13, 40):
        sprites += ([line.replace('7','5').replace('3','7') for line in sprites[slot]],)
    sprites += tuple([line[::-1] for line in frame] for frame in sprites[48:52])
    for slot, sprite in enumerate(sprites):
        for y in (0, 8):
            for x in (0, 8):
                index = (slot // 8) * 32 + (slot % 8) * 2 + (y // 8) * 16 + (x // 8)
                graphics[index * 32:(index + 1) * 32] = tile(
                    [row[x:x + 8] for row in sprite[y:y + 8]]
                )
    return graphics


def emit(label, data):
    yield f"{label}:"
    for i in range(0, len(data), 16):
        yield "    .db " + ", ".join(f"${value:02x}" for value in data[i:i + 16])
    yield f"{label}_end:"


def main():
    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    level.generate()
    story.generate(tile, palette, ROBOT, level.GLYPHS)
    sections = [
        ("room_tiles", background_tiles()),
        ("room_palette", palette(ROOM_PALETTE)),

        ("robot_tiles", robot_tiles()),
        ("robot_palette", palette(ROBOT_PALETTE)),
    ]
    output.write_text("\n".join(line for name, data in sections for line in emit(name, data))
                      + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
