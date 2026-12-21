"""Run after CAPTURE=1 with tests/beatway.c, before transcoding."""
import numpy as np

video = np.memmap('course.raw', mode='r', dtype='<u2').reshape(-1,224,256)
sound = np.fromfile('course.pcm','<i2').astype(float).reshape(-1,2)
lit = (video[:,20,179:243:16] == 0xfca3).any(axis=1)
edges = np.flatnonzero(lit & ~np.roll(lit,1))
periods = np.diff(edges)
assert set(periods) == {16,20,26} and len(edges)>35
assert np.all(np.diff(periods)<=0)
def peak(i):
    start,end = [round(f*32040/60.0988) for f in (i,i+1)]
    return abs(sound[start:end]).max()
bad = [(i+140,peak(i-1),peak(i)) for i in edges if peak(i)<2000 or peak(i)<=peak(i-1)]
print(len(edges),'attacks',bad)
assert not bad
