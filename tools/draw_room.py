"""Draw the calibration bay and encode its graphics as SNES assets."""

import struct
import sys
from pathlib import Path


ROOM_PALETTE = [
    (1, 2, 4), (3, 5, 8), (4, 7, 11), (6, 9, 13), (8, 12, 16),
    (11, 16, 20), (17, 22, 24), (3, 4, 6), (29, 13, 3), (10, 4, 2),
    (24, 17, 5), (18, 8, 2), (3, 14, 14), (7, 28, 17), (10, 15, 19), (1, 2, 4),
]
ROBOT_PALETTE = [
    (0, 0, 0), (3, 5, 8), (6, 12, 16), (11, 20, 23), (20, 27, 28),
    (30, 30, 26), (24, 17, 4), (4, 29, 24), (31, 18, 3), (18, 8, 1), (31, 6, 2),
]
ROBOT = [
    "................", ".....111111.....", "....14444331....", "...1444333321...",
    "...1431777121...", "...1431777121...", "...1443333221...", "....13322111....",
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
    return b"".join(tile(rows) for rows in [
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
    ]) + b"".join(tile(["00000000"] + ["0" + row.replace("#", "f") + "00"
                   for row in glyph] + ["00000000", "00000000"]) for glyph in [
        ["0####", "#0000", "#0000", "#0000", "0####"],
        ["#0000", "#0000", "#0000", "#0000", "#####"],
        ["#####", "#0000", "####0", "#0000", "#####"],
        ["0###0", "#000#", "#####", "#000#", "#000#"],
        ["####0", "#000#", "####0", "#00#0", "#000#"],
    ])


def room_map():
    cells = [[WALL] * 32 for _ in range(32)]
    for y in range(1, 24):
        row = cells[y]
        for x in range(1, 31):
            row[x] = PANEL
        row[0] = row[-1] = COLUMN
        for x in (4, 11, 19, 26):
            row[x] = COLUMN
        if y in (4, 5, 12, 17):
            row[1:31] = [PIPE] * 30
    for y in range(6, 24):
        cells[y][10:22] = [COLUMN] + [WALL] * 10 + [COLUMN]
    for y in range(6, 14):
        cells[y][13:19] = [GRATE] * 6
        cells[y][15:17] = [12, 13]
    cells[5][12:20] = [RIM] * 8
    for y in (14, 15, 22):
        for x in (11, 12, 19, 20):
            cells[y][x] = 10
    cells[21][5:10] = [GRATE] * 5
    cells[21][25:28] = [15] * 3
    cells[24] = [FLOOR] * 32
    cells[25] = [RIM] * 32
    cells[25][13:19] = [STRIPES] * 6
    cells[26] = cells[27] = [GRATE] * 32
    # The second 32-column page starts at world x=256.
    bay = [[WALL] * 32 for _ in range(32)]
    for y in range(1, 24):
        bay[y] = [PANEL] * 32
        for x in (0, 6, 14, 20, 31):
            bay[y][x] = COLUMN
        if y in (4, 5, 12):
            bay[y] = [PIPE] * 32
    for y in range(16, 28):
        bay[y][1:20] = [WALL] * 19
    for y in range(24, 28):
        bay[y][0] = bay[y][20] = STRIPES
        bay[y][21:] = [FLOOR if y == 24 else GRATE] * 11
    for y in range(15, 24):
        bay[y][25:31] = [COLUMN] + [DOOR] * 4 + [COLUMN]
    bay[14][25:31] = [RIM] * 6
    bay[13][27:29] = [LIGHT, LIGHT]
    bay[18][22] = 14
    bay[21][22] = LIGHT
    bay[22][22] = bay[23][22] = COLUMN
    bay[9][25:30] = range(16, 21)
    return struct.pack("<2048H", *(index for row in cells + bay for index in row))


def robot_tiles():
    # A 16x16 SNES sprite reads the bottom pair one 16-tile row later.
    pixels = [row.replace(".", "0") for row in ROBOT]
    head = ["1111111111111111", "4444444444444444", "3333333333333333",
            "3151222222221513", "3111222222221113", "1111111111111111"]
    for row in range(6):
        head.append("".join("8" if (x + row) % 8 < 4 else "1" for x in range(16)))
    head.extend(["1111111111111111", "4444444444444444",
                 "3333333333333333", "1111111111111111"])
    shaft = ["1123443223443211"] * 14 + ["1222222222222221", "1333333333333331"]
    sparks = ["".join("8" if abs(x - 8) == abs(y - 8) else "0"
                      for x in range(16)) for y in range(16)]
    platform = ["7777777777777777", "5555555555555555", "3333333333333333",
                "1221221221221221", "1111111111111111", "2222222222222222",
                "1777111111117771", "1111111111111111"] + ["0" * 16] * 8
    graphics = bytearray(32 * 32)
    for slot, sprite in enumerate((pixels, head, shaft, sparks, platform)):
        for y in (0, 8):
            for x in (0, 8):
                index = slot * 2 + (y // 8) * 16 + (x // 8)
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
    sections = [
        ("room_tiles", background_tiles()),
        ("room_palette", palette(ROOM_PALETTE)),
        ("room_map", room_map()),
        ("robot_tiles", robot_tiles()),
        ("robot_palette", palette(ROBOT_PALETTE)),
    ]
    output.write_text("\n".join(line for name, data in sections for line in emit(name, data))
                      + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
