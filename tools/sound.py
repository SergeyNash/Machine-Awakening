"""Generate one-shot samples in an Impulse Tracker sample bank for smconv."""
from math import exp, sin, tau
from pathlib import Path
import random
import struct

RATE = 16000
rng = random.Random(140)


def synth(name, duration, wave):
    pcm = bytearray()
    for i in range(int(RATE * duration)):
        t = i / RATE
        value = wave(t) * min(1, (duration - t) * 100)
        pcm.extend(struct.pack("<h", int(26000 * max(-1, min(1, value)))))
    return name, pcm


def iron(t):
    return (0.6 * rng.uniform(-1, 1) + 0.4 * sin(tau * 1780 * t)) * exp(-32 * t)


def bass(t):
    return (sin(tau * 55 * t) + .36 * sin(tau * 110 * t) +
            .22 * sin(tau * 165 * t)) * exp(-7 * t)


def steel(t):
    return (.53*sin(tau*86*t) + .25*sin(tau*379*t) + .2*sin(tau*937*t)) * exp(-12*t) + iron(t)*.5


def bell(t):
    return (.66*sin(tau*330*t) + .28*sin(tau*663*t)) * exp(-12*t)


samples = [
    synth("heartbeat", .26, lambda t: exp(-13*t) * sin(tau*(49*t + 2*(1-exp(-85*t))))),
    synth("machinery", .09, iron),
    synth("reactor", .32, bass),
    synth("relay", .21, lambda t: exp(-15*t) * sin(tau*660*t)),
    synth("crash", .25, lambda t: rng.uniform(-1, 1) * exp(-14*t)),
    synth("steel", .31, steel),
    synth("steam", .24, lambda t: rng.uniform(-1, 1)*min(1, t*80)*exp(-11*t)),
    synth("bell", .23, bell),
    synth("spark", .10, lambda t: sin(tau*1220*t)*exp(-45*t)),
    synth("chord", .64, lambda t: (.37*sin(tau*110*t)+.3*sin(tau*165*t)
                                  +.24*sin(tau*220*t))*exp(-4*t)),
]
header = bytearray(192)
struct.pack_into("<4s26s2x8H6B", header, 0, b"IMPM", b"pulse", 2, 0, len(samples),
                 1, 0x214, 0x214, 1, 0, 128, 48, 6, 140, 128, 0)
header[64:128] = bytes([32]*64)
header[128:192] = bytes([64]*64)
start = 194 + 4*(len(samples)+1)
bank = header + bytes([0, 255])
for i in range(len(samples)):
    bank += struct.pack("<I", start + i*80)
bank += bytes(4)
offset = start + len(samples)*80
for name, data in samples:
    bank += struct.pack("<4s13xBBB26sBB7I4x", b"IMPS", 64, 3, 64, name.encode(),
                        1, 32, len(data)//2, 0, 0, RATE, 0, 0, offset)
    offset += len(data)
Path("build").mkdir(exist_ok=True)
Path("build/pulse.it").write_bytes(bank + b"".join(data for _, data in samples))
