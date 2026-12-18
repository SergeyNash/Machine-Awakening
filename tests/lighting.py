"""Run after a ROM build with python3 -B tests/lighting.py."""
from pathlib import Path

# Check both hardware windows at every scroll offset, including wraparound.
for block in range(2):
    data = Path(f'build/cones{block}.bin').read_bytes()
    assert len(data) == 128*224
    for index in range(128):
        center = block*128 + index
        record = data[index*224:(index+1)*224]
        assert record[:5] == bytes([63,255,0,255,0])
        for i in range(42):
            lines,a,b,c,d = record[5+5*i:10+5*i]
            assert lines == 3
            lit = set(range(a,b+1)) | set(range(c,d+1))
            radius = 10+i
            assert lit == {(center+x)%256 for x in range(-radius,radius)}
        assert record[215:221] == bytes([34,255,0,255,0,0])

fade = Path('build/falloff.bin').read_bytes()
assert fade[-1] == 0 and sum(fade[:-1:2]) == 223
assert all(a>=b for a,b in zip(fade[3::2],fade[5::2]))
print('PASS: 256 scroll positions, 42 beam widths, falloff')
