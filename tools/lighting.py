"""Generate SERVICE color windows. Each ROM block fits a single LoROM bank."""
from pathlib import Path


def window(center, radius):
    lo, hi = center-radius, center+radius-1
    if lo < 0:
        return (0, hi, lo+256, 255)
    if hi > 255:
        return (lo, 255, 0, hi-256)
    return (lo, hi, 255, 0)


def generate(asm, header):
    def store(name, data):
        Path(f'build/{name}.bin').write_bytes(data)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')

    # Two 128-position blocks. Each record contains literal WH0..WH3
    # boundaries, including the next lamp across a 256-pixel seam.
    for block in range(2):
        data = bytearray()
        for center in range(block*128,block*128+128):
            row = bytearray([63,255,0,255,0])
            for i in range(42):
                row.extend([3,*window(center,10+i)])
            row.extend([34,255,0,255,0,0])
            assert len(row) <= 224
            data.extend(row.ljust(224,b'\0'))
        store(f'cones{block}',data)

    # Write green + blue together to the fixed color register. Darken the
    # foot of the beam, leaving a faint pool just above the platform.
    fade = bytearray([63,0xc0])
    for i in range(126):
        strength = round(2+11*(1-i/126)**2.4)
        fade.extend([1,0xc0+strength])
    fade.extend([34,0xc0,0])
    store('falloff',fade)
