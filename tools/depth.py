"""Generate BG3 scenes and their palette tables."""
from pathlib import Path
import skyline
import districts
import worlds

RAMPS = [skyline.COLORS] + [worlds.rgb(z)[:9] for z in range(1,8)]


def generate(asm,header):
    districts.generate(asm,header)
    for name,fn in [('cityLight',worlds.lighting),('cityMotion',worlds.motion)]:
        Path(f'build/{name}.bin').write_bytes(b''.join(fn(i) for i in range(1,8)))
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
    header.append('static void backdrop(u16 zone) { switch (zone) {')
    animation=bytearray()
    for zone,colors in enumerate(RAMPS):
        if zone:
            tiles,grid,frames=worlds.panorama(zone)
            animation.extend(frames)
        else:
            tiles,grid=skyline.panorama()
        for name,data in [('far',tiles),('sky',grid)]:
            label=f'{name}{zone}'
            Path(f'build/{label}.bin').write_bytes(data)
            asm.append(f'.section "{label}" superfree\n{label}:\n.incbin "build/{label}.bin"\n.ends')
            header.insert(0,f'extern u8 {label};')
        header += [f'case {zone}:', f'dmaCopyVram(&far{zone}, 0x1000, {len(tiles)});',
                   f'dmaCopyVram(&sky{zone}, 0x7400, {len(grid)});']
        for k,(r,g,b) in enumerate(colors):
            header.append(f'setPaletteColor({21+k+k//3}, RGB5({r},{g},{b}));')
        if zone:
            for k,(r,g,b) in enumerate(worlds.rgb(zone)[9:]):
                header.append(f'setPaletteColor({2+2*k}, RGB5({r},{g},{b}));')
        header.append('break;')
    Path('build/cityFrames.bin').write_bytes(animation)
    asm.append('.section "cityFrames" superfree\ncityFrames:\n.incbin "build/cityFrames.bin"\n.ends')
    header.insert(0,'extern u8 cityFrames;')
    header.append('} }')
    header.append('static u16 glow[32] = {')
    for colors in RAMPS:
        for amp in (16,14,12,10):
            r,g,b = [v*amp//16 for v in colors[5]]
            header.append(f'RGB5({r},{g},{b}),')
    header.append('};')
