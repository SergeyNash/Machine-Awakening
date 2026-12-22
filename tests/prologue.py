"""Check the Snes9x capture from FILM=1 ./worlds 0 before encoding."""
import numpy as np

v = np.memmap('film0.raw', mode='r', dtype='<u2').reshape(-1,224,256)
a = np.fromfile('film0.pcm','<i2').reshape(-1,2)
black = np.where(v[:,30:170:4,::4].mean(axis=(1,2))<50)[0]
cuts = np.split(black,np.where(np.diff(black)>1)[0]+1)
# After the title, two navigation pages precede gameplay.
assert len(cuts)>=13
cuts=cuts[:13]
starts = [int(c[-1])+1 for c in cuts]
print('Cuts',starts)
assert min(np.diff(starts))>=358 and max(np.diff(starts))<366
for i,start in enumerate(starts[:-1]):
    sub = v[start:start+355,184:217].max(axis=(1,2))
    if i in (7,11):
        assert sub.max()<100
    else:
        assert len(np.unique(sub))>=25 and sub[250]==65535 and sub[-1]<100
# All four attacks coincide with the four wrench contacts, not their echoes.
peaks = np.array([abs(a[round(j*32040/60.0988):round((j+1)*32040/60.0988)]).max() for j in range(len(v)-2)])
start = starts[6]
changes = np.count_nonzero(v[start:start+250,40:144,100:170]!=v[start-1:start+249,40:144,100:170],axis=(1,2))
for k in range(4):
    j=120+30*k
    hit=j-4+np.argmax(changes[j-4:j+5])
    onset=j-4+np.argmax(peaks[start+j-4:start+j+5]>1500)
    print('Contact, audio',start+hit+140,start+onset+140)
    assert changes[hit]>400 and peaks[start+onset]>1500 and abs(hit-onset)<=1
assert peaks[start+245:start+340].max()<500
