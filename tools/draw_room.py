"""Draw the calibration bay and encode its graphics as SNES assets."""

import struct
import sys
from pathlib import Path


ROOM_PALETTE = [
    (1, 2, 4), (3, 5, 8), (4, 7, 11), (6, 9, 13), (8, 12, 16),
    (11, 16, 20), (17, 22, 24), (3, 4, 6), (29, 13, 3), (10, 4, 2),
    (24, 17, 5), (18, 8, 2), (3, 14, 14),
]
ROBOT_PALETTE = [
    (0, 0, 0), (3, 5, 8), (6, 12, 16), (11, 20, 23), (20, 27, 28),
    (30, 30, 26), (24, 17, 4), (4, 29, 24),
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
        ["11111111", "22222222", "22222222", "22222222"] * 2,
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
        ["34334343", "34334343", "34334343", "34334343"] * 2,
        ["55555555", "44444444", "33333333", "33333333",
         "33333333", "33333333", "33333333", "77777777"],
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
    for y in range(9, 24):
        cells[y][13:19] = [COLUMN, *([DOOR] * 4), COLUMN]
    cells[8][13:19] = [RIM] * 6
    cells[10][15:17] = [LIGHT, LIGHT]
    cells[21][5:11] = [GRATE] * 6
    cells[21][21:26] = [GRATE] * 5
    cells[24] = [FLOOR] * 32
    cells[25] = [STRIPES] * 32
    cells[26] = cells[27] = [GRATE] * 32
    return struct.pack("<1024H", *(index for row in cells for index in row))


def robot_tiles():
    # A 16x16 SNES sprite reads the bottom pair one 16-tile row later.
    pixels = [row.replace(".", "0") for row in ROBOT]
    graphics = bytearray(18 * 32)
    for y in (0, 8):
        for x in (0, 8):
            index = (y // 8) * 16 + (x // 8)
            graphics[index * 32:(index + 1) * 32] = tile(
                [row[x:x + 8] for row in pixels[y:y + 8]]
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
