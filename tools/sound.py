"""Generate one-shot samples in an Impulse Tracker sample bank for smconv."""
from math import exp, sin, tau, tanh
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
    phase = tau * 55 * t
    return .82*tanh(1.7*sin(phase)+.68*sin(2*phase)+.44*sin(3*phase))*exp(-6*t)


def steel(t):
    return (.53*sin(tau*86*t) + .25*sin(tau*379*t) + .2*sin(tau*937*t)) * exp(-12*t) + iron(t)*.5


def bell(t):
    return (.66*sin(tau*330*t) + .28*sin(tau*663*t)) * exp(-12*t)


def snare(t):
    return (.62*sin(tau*181*t)*exp(-24*t) +
            .76*rng.uniform(-1,1)*exp(-18*t))


def neon(t):
    phase = tau*220*t
    return (.5*sin(phase+.85*exp(-20*t)*sin(phase*3)) +
            .28*sin(phase*1.005)+.16*sin(phase*2))*exp(-9*t)


def drive(t):
    # Plucked fifth pair with a decaying pick transient and soft clipping.
    p = tau*(82.5*t + .04*(1-exp(-95*t)))
    return .78*tanh(2.6*(sin(p)+.71*sin(1.5*p)+.29*sin(3*p)))*exp(-9*t)


samples = [
    synth("heartbeat", .26, lambda t: exp(-13*t) * sin(tau*(49*t + 2*(1-exp(-85*t))))),
    synth("machinery", .09, iron),
    synth("reactor", .32, bass),
    synth("relay", .12, lambda t: exp(-15*t) * sin(tau*660*t)),
    synth("crash", .17, lambda t: rng.uniform(-1, 1) * exp(-14*t)),
    synth("steel", .21, steel),
    synth("steam", .14, lambda t: rng.uniform(-1, 1)*min(1, t*80)*exp(-11*t)),
    synth("bell", .18, bell),
    synth("spark", .10, lambda t: sin(tau*1220*t)*exp(-45*t)),
    synth("chord", .39, lambda t: (.37*sin(tau*110*t)+.3*sin(tau*165*t)
                                  +.24*sin(tau*220*t))*exp(-4*t)),
    synth("snare", .19, snare),
    synth("clap", .14, lambda t: rng.uniform(-1,1)*exp(-19*t)*(.75+.25*sin(300*t))),
    synth("hat", .09, lambda t: (.66*iron(t)+.34*sin(29000*t)*exp(-40*t))),
    synth("idle", .49, lambda t: (.38*sin(tau*110*t)+.18*sin(tau*223*t))*min(1,t*20)),
    synth("neon", .25, neon),
    synth("drive", .27, drive),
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
