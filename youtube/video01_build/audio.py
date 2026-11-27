"""Synthesised sound design (SFX) + ambient score bed. Writes sfx.wav and music.wav."""
import json, math, sys
import numpy as np
from scipy import signal
import wave

SR = 44100
rng = np.random.default_rng(11)
S = json.load(open('sents.json'))
st = lambda i: S[i]['start']
TOTAL = float(sys.argv[1]) if len(sys.argv) > 1 else 640.0
N = int(TOTAL * SR)

def lp(x, f, o=4): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=4): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def env(n, a, r, shape=2.0):
    t = np.linspace(0, 1, n)
    e = np.minimum(1, t / max(a, 1e-4)) * np.clip((1 - t) / max(r, 1e-4), 0, 1) ** shape
    return e
def noise(n): return rng.standard_normal(n)
def reverb(x, secs=1.6, mix=0.3):
    n = int(secs * SR)
    ir = noise(n) * np.exp(-np.linspace(0, 7, n)); ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** 0.5 * 4
    wet = signal.fftconvolve(x, ir)[:len(x) + n]
    out = np.zeros(len(x) + n); out[:len(x)] += x * (1 - mix); out[:len(wet)] += wet * mix
    return out
def norm(x, peak=0.9): return x / (np.abs(x).max() + 1e-9) * peak
def stereo(x, pan=0.0):
    l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
    return np.stack([x * l * 1.414, x * r * 1.414], 1)

# ---------------- sound sources ----------------
def whoosh(d=1.1, lo=300, hi=3500, pan_sweep=True):
    n = int(d * SR); x = noise(n)
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    # sweeping band via short blocks
    blk = 1024
    for i in range(0, n, blk):
        f = lo * (hi / lo) ** (math.sin(math.pi * i / n) ** 1.0)
        seg = x[max(0, i - 512):i + blk]
        y = bp(seg, max(60, f * 0.6), min(SR / 2 - 100, f * 1.4))
        out[i:i + blk] = y[-len(out[i:i + blk]):]
    e = np.sin(np.pi * t) ** 2.2
    s = stereo(norm(out * e, 0.6))
    if pan_sweep:
        p = np.linspace(-0.7, 0.7, n)
        s = np.stack([out * e * np.cos((p + 1) * np.pi / 4), out * e * np.sin((p + 1) * np.pi / 4)], 1)
        s = s / (np.abs(s).max() + 1e-9) * 0.6
    return s

def boom(d=3.0, f0=70, f1=32, level=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 1.6)
    click = lp(noise(n), 900) * np.exp(-t * 30) * 0.5
    y = reverb(x + click, 2.4, 0.25)
    return stereo(norm(y, level))

def hit(d=1.4, level=0.7):
    n = int(d * SR); t = np.arange(n) / SR
    f = 55 + 90 * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)
    x += bp(noise(n), 200, 2500) * np.exp(-t * 25) * 0.35
    return stereo(norm(reverb(x, 1.8, 0.3), level))

def riser(d=3.0, level=0.5):
    n = int(d * SR); t = np.linspace(0, 1, n)
    x = hp(noise(n), 1500) * t ** 3
    f = 200 + 900 * t ** 2
    x = x * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * t ** 2.5 * 0.3
    x *= np.clip((1 - t) * 30, 0, 1)
    return stereo(norm(x, level))

def drip(level=0.35, f0=1500):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = f0 * np.exp(-t * 9) + 500
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
    return stereo(norm(reverb(x, 1.8, 0.55), level), rng.uniform(-0.6, 0.6))

def drips(d, rate=1.3, level=0.25):
    n = int(d * SR); out = np.zeros((n + SR * 3, 2))
    t = 0.2
    while t < d:
        s = drip(level * rng.uniform(0.5, 1), rng.uniform(1100, 2000)); i = int(t * SR)
        out[i:i + len(s)] += s; t += rng.exponential(1 / rate)
    return out

def rumble(d, level=0.45, cut=120, a=0.3, r=0.4):
    n = int(d * SR)
    b = np.cumsum(noise(n)); b = hp(b, 20); x = lp(b, cut)
    x = norm(x) * env(n, a, r, 1.0)
    return stereo(x * level)

def drill(d=2.8, level=0.55):
    n = int(d * SR); t = np.arange(n) / SR
    base = rumble(d, 1.0, 200, 0.2, 0.1)[:, 0]
    grind = bp(noise(n), 300, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 32 * t))
    e = np.linspace(0.2, 1, n) ** 1.5
    x = (base * 0.8 + grind * 0.5) * e
    x[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return stereo(norm(x, level))

def shimmer(d=3.0, level=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (1318.5, 1760, 1975.5, 2637)) / 4
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * 6 * t)) * env(n, 0.05, 0.9, 1.5)
    return stereo(norm(reverb(x, 2.5, 0.5), level))

def horn(d=3.5, level=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(signal.sawtooth(2 * np.pi * f * t) for f in (73.4, 73.9, 110.2)) / 3
    x = lp(x, 500) * env(n, 0.25, 0.35, 1.2)
    return stereo(norm(reverb(x, 3.0, 0.45), level))

def storm(d=5.0, level=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    x = lp(noise(n), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))
    x += lp(hp(noise(n), 3000), 7000) * 0.15
    return stereo(norm(x * env(n, 0.25, 0.3, 1), level))

def waves_amb(d=6.0, level=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    x = lp(noise(n), 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.18 * t) ** 2)
    return stereo(norm(x * env(n, 0.3, 0.3, 1), level))

def tick(level=0.25):
    n = int(0.06 * SR); t = np.arange(n) / SR
    x = bp(noise(n), 2000, 7000) * np.exp(-t * 120)
    return stereo(norm(x, level))

def typing(d, level=0.18, rate=13):
    n = int(d * SR); out = np.zeros((n + SR, 2)); t = 0
    while t < d:
        s = tick(level * rng.uniform(0.6, 1)); i = int(t * SR); out[i:i + len(s)] += s; t += 1 / rate * rng.uniform(0.7, 1.3)
    return out

def stamp(level=0.7):
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = lp(noise(n), 600) * np.exp(-t * 22) + np.sin(2 * np.pi * 80 * t) * np.exp(-t * 14)
    return stereo(norm(reverb(x, 1.0, 0.25), level))

def beep(level=0.18, f=1320, d=0.18):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * env(n, 0.02, 0.4, 1)
    return stereo(norm(reverb(x, 1.0, 0.3), level))

def laser(level=0.22):
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 2400 * np.exp(-t * 3) + 400
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.5 + hp(noise(n), 4000) * np.exp(-t * 10) * 0.1
    return stereo(norm(reverb(x, 1.2, 0.35), level))

def heartbeat_pulse(d, bpm=64, level=0.25):
    n = int(d * SR); out = np.zeros(n + SR)
    per = 60 / bpm; t = 0
    while t < d:
        for off, g in ((0, 1.0), (0.24, 0.6)):
            i = int((t + off) * SR); m = int(0.35 * SR); tt = np.arange(m) / SR
            out[i:i + m] += np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12) * g
        t += per
    out = out[:n] * env(n, 0.15, 0.15, 1)
    return stereo(norm(out, level))

# ---------------- SFX timeline ----------------
sfx = np.zeros((N + SR * 5, 2))
def put(t, s, g=1.0):
    i = int(t * SR); j = min(len(sfx), i + len(s)); sfx[i:j] += s[:j - i] * g

put(0.0, boom(3.2, 60, 30, 0.75))
put(0.05, typing(1.15))
put(3.0, drips(7.5, 1.1, 0.22))
put(3.0, rumble(7.5, 0.18, 90, 0.4, 0.3))
put(10.7, waves_amb(4.2, 0.22))
put(14.6, horn(3.0, 0.3))
put(16.7, storm(5.0, 0.28))
put(68.6, drill(st(19) - 68.6 + 0.05, 0.5))
put(st(19) - 0.05, hit(1.6, 0.55)); put(st(19), shimmer(3.2, 0.3))
put(86.6, boom(3.5, 65, 30, 0.8))
put(94.4, whoosh(1.2))                      # ch1
put(100.4, whoosh(0.9, 400, 2500))          # map in
put(118.1, storm(4.0, 0.22))
put(148.45, whoosh(0.9, 2500, 200)); put(148.95, boom(2.4, 55, 28, 0.7))   # "Down."
put(149.7, whoosh(1.2))                     # ch2
for tt, g in ((208.1, 0.35), (210.12, 0.35), (211.5, 0.42), (212.7, 0.75)):
    put(tt, hit(1.3, g))
put(st(63) + 2.4, stamp(0.6))               # cancelled
put(266.5, whoosh(1.2))                     # ch3
put(279.8, hit(1.5, 0.55))                  # £0
put(324.3, whoosh(1.2))                     # ch4
put(382.4, drips(10.0, 1.4, 0.2))
put(392.4, whoosh(1.2))                     # ch5
put(429.6, hit(1.2, 0.45))                  # 11 TBMs
put(495.8, hit(1.4, 0.5))                   # calculated risk
put(499.6, whoosh(1.2))                     # ch6
put(505.0, drips(14.0, 1.6, 0.2)); put(505.0, rumble(14.0, 0.16, 100, 1.0, 1.0))
put(st(129) - 0.05, hit(1.5, 0.6))          # "Money."
put(594.8, riser(st(143) - 594.8, 0.4))
put(st(143) - 0.2, whoosh(1.2))             # ch7
put(st(143) + 0.0, hit(1.4, 0.45))
put(st(148) + 0.3, laser(0.22))
for k in range(4): put(st(149) + 0.5 + k * 0.45, beep(0.1, 1760 if k % 2 else 1320))
sfx = sfx[:N]

# ---------------- score bed ----------------
def pad(freqs, d, level=0.18, cut=900):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.0025, 0.0, 0.0031):
            x += signal.sawtooth(2 * np.pi * f * (1 + det) * t + rng.uniform(0, 6)) * 0.33
    x = lp(x, cut, 2)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t + rng.uniform(0, 6))
    return norm(x, level)

NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
# chapter cue points (start, chord midi notes)
CH = [0.0, 94.4, 149.7, 266.5, 324.3, 392.4, 499.6, st(143) - 0.2, TOTAL]
CHORDS = [[38, 45, 50, 53, 57], [41, 48, 53, 57, 60], [36, 43, 48, 52, 55], [43, 50, 55, 58, 62], [38, 45, 50, 53, 57],
          [46, 53, 58, 62, 65], [37, 44, 49, 52, 56], [38, 45, 50, 53, 57]]
music = np.zeros(N + SR * 8)
for i in range(len(CH) - 1):
    a, b = CH[i], CH[i + 1]
    d = b - a + 3.0
    x = pad([NOTE(m) for m in CHORDS[i]], d, 0.16, 700 if i not in (6, 7) else 520)
    x *= env(len(x), 2.5 / d, 3.0 / d, 1.0)
    s = int(a * SR); music[s:s + len(x)] += x[:len(music) - s]
# hook: quieter & darker start; tension pulses in crisis + approach
music = music[:N]
tension = np.zeros(N)
for a, b in ((505.0, 520.0), (st(143), TOTAL - 1)):
    hb = heartbeat_pulse(b - a, 62, 0.22)[:, 0]; i = int(a * SR); tension[i:i + len(hb)] += hb[:N - i]
mus = stereo(music) + np.stack([tension, tension], 1)
# overall fade in/out
fi = int(2.0 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(3.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]

def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
write('sfx.wav', sfx * 0.9)
write('music.wav', mus * 0.9)
print('ok', sfx.shape, mus.shape)
