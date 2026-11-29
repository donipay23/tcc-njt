"""Sound design v2: scene-aware ambience beds + event SFX + chapter score, full 16.5 min."""
import sys
from sfxlib import *
import edl
TOTAL = edl.END
N = int(TOTAL * SR)
S = edl.S
st = lambda i: S[i]['start']
B = edl.B

# ---------- extra sources ----------
def train_interior(d, level=0.2):
    n = int(d * SR); t = np.arange(n) / SR
    x = lp(np.cumsum(noise(n)), 160); x = hp(x, 25); x = norm(x) * 0.8
    clack = np.zeros(n); per = 0.95; tt = 0.3
    while tt < d:
        for o in (0, 0.11):
            i = int((tt + o) * SR); m = int(0.05 * SR)
            if i + m < n: clack[i:i + m] += bp(noise(m), 300, 2500) * np.exp(-np.arange(m) / SR * 80)
        tt += per
    x = x + norm(clack) * 0.35
    return stereo(norm(x * env(n, 0.4, 0.4, 1), level))

def passby(d=3.0, level=0.5):
    n = int(d * SR); t = np.linspace(0, 1, n)
    x = lp(noise(n), 2500) * np.exp(-((t - 0.5) / 0.18) ** 2) + lp(np.cumsum(noise(n)), 120) / 400 * np.exp(-((t - 0.5) / 0.3) ** 2)
    p = np.linspace(-0.9, 0.9, n)
    s = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
    return s / (np.abs(s).max() + 1e-9) * level

def machinery(d, level=0.18):
    n = int(d * SR); t = np.arange(n) / SR
    hum = sum(np.sin(2 * np.pi * f * t) / k for k, f in enumerate((50, 100, 150, 220), 1))
    x = hum * 0.4 + lp(np.cumsum(noise(n)), 200) / 300 + bp(noise(n), 800, 2400) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    out = stereo(norm(x * env(n, 0.5, 0.5, 1), level))
    tt = 1.0
    while tt < d - 1:
        c = clank(0.5 * level / 0.18 * 0.4); i = int(tt * SR); out[i:i + len(c)] += c[:len(out) - i]; tt += rng.uniform(2.5, 5)
    return out

def clank(level=0.3):
    n = int(1.2 * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((420, 6), (1130, 9), (2310, 14), (3570, 20)))
    return stereo(norm(reverb(x, 1.4, 0.4), level), rng.uniform(-0.5, 0.5))

def tunnel_bed(d, level=0.16):
    n = int(d * SR); t = np.arange(n) / SR
    x = lp(np.cumsum(noise(n)), 90); x = hp(x, 20)
    x = norm(x) + 0.15 * np.sin(2 * np.pi * 50 * t)
    return stereo(norm(x * env(n, 0.5, 0.5, 1), level))

def wind(d, level=0.14):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(noise(n), 250, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t + 1) ** 2)
    return stereo(norm(x * env(n, 0.5, 0.5, 1), level))

def projector(d, level=0.07):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(noise(n), 1500, 6000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 24 * t) > 0.6))
    x += (rng.random(n) > 0.9995) * rng.uniform(-1, 1, n) * 6
    return stereo(norm(x * env(n, 0.3, 0.3, 1), level))

def shutter(level=0.25):
    n = int(0.25 * SR); out = np.zeros(n)
    for o in (0.0, 0.09):
        i = int(o * SR); m = int(0.03 * SR)
        out[i:i + m] += bp(noise(m), 1500, 7000) * np.exp(-np.arange(m) / SR * 150)
    return stereo(norm(out, level))

def ping(level=0.16, f=1568):
    n = int(0.8 * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 7)
    return stereo(norm(reverb(x, 1.2, 0.35), level))

def clock(d, level=0.16, bpm=60):
    n = int(d * SR); out = np.zeros((n + SR, 2)); tt = 0; k = 0
    while tt < d:
        s = beep(level * (1 if k % 2 == 0 else 0.7), 2600 if k % 2 == 0 else 2200, 0.03); i = int(tt * SR); out[i:i + len(s)] += s; tt += 60 / bpm; k += 1
    return out[:n]

def crumble(d=2.0, level=0.6):
    n = int(d * SR); out = np.zeros(n)
    for i in range(160):
        p = int(rng.uniform(0, 0.75) * n * (rng.random() ** 0.5)); m = int(rng.uniform(0.01, 0.06) * SR)
        if p + m < n: out[p:p + m] += lp(noise(m), rng.uniform(600, 3000)) * np.exp(-np.arange(m) / SR * 60) * rng.uniform(0.2, 1)
    out += lp(noise(n), 200) * np.exp(-np.arange(n) / SR * 2) * 0.6
    return stereo(norm(reverb(out, 2.0, 0.35), level))

def applause(d=4.0, level=0.3):
    n = int(d * SR); out = np.zeros((n, 2))
    for i in range(int(d * 220)):
        p = int(rng.uniform(0, n - 3000)); m = int(0.012 * SR)
        c = bp(noise(m), rng.uniform(800, 1600), rng.uniform(2500, 5000)) * np.exp(-np.arange(m) / SR * 300)
        pan = rng.uniform(-1, 1)
        out[p:p + m, 0] += c * (1 - pan) / 2; out[p:p + m, 1] += c * (1 + pan) / 2
    out *= env(n, 0.25, 0.45, 1.3)[:, None]
    l = reverb(out[:, 0], 1.6, 0.4)[:n]; r = reverb(out[:, 1], 1.6, 0.4)[:n]
    s = np.stack([l, r], 1)
    return s / (np.abs(s).max() + 1e-9) * level

def reverse_swell(d=2.5, level=0.4):
    x = boom(d, 60, 30, 1.0)[:int(d * SR)][::-1] * 0.6 + riser(d, 0.6)[:int(d * SR)]
    return x / (np.abs(x).max() + 1e-9) * level

def water_flow(d, level=0.12):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(noise(n), 400, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t) * np.sin(2 * np.pi * 0.7 * t))
    return stereo(norm(x * env(n, 0.4, 0.4, 1), level))

def hiss(d, level=0.15):
    n = int(d * SR)
    return stereo(norm(hp(noise(n), 3500) * env(n, 0.2, 0.4, 1), level))

def groan(d=3.0, level=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    f = 70 + 25 * np.sin(2 * np.pi * 0.4 * t)
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(n), 200, 900) * 0.3
    return stereo(norm(reverb(lp(x, 900) * env(n, 0.3, 0.4, 1), 2.5, 0.4), level))

def bubbles(d=3.0, level=0.18):
    n = int(d * SR); out = np.zeros(n)
    for i in range(int(d * 9)):
        p = int(rng.uniform(0, n - 4000)); m = int(0.06 * SR); tt = np.arange(m) / SR
        f = rng.uniform(300, 900) * (1 + tt * 8)
        out[p:p + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40)
    return stereo(norm(reverb(out, 1.5, 0.4), level))

def pop(level=0.25):
    n = int(0.2 * SR); t = np.arange(n) / SR
    return stereo(norm(np.sin(2 * np.pi * (900 - 2000 * t) * t) * np.exp(-t * 35), level))

# ---------- timeline ----------
sfx = np.zeros((N + SR * 6, 2))
def put(t, s, g=1.0):
    i = int(t * SR); j = min(len(sfx), i + len(s)); sfx[i:j] += s[:j - i] * g

# 1) ambience beds from the edit (crossfaded by their own envelopes)
SEA = ('storm', 'waves', 'telmo', 'container', 'fog', 'cliffs', 'samphire', 'blancnez', 'shakes_modern', 'ferry')
for s in edl.SHOTS:
    if s.kind == 'mg' or not s.src: continue
    k = s.src.split('.')[0]; d = s.dur + 0.6; a = s.start - 0.2
    if k == 'storm': put(a, storm(d, 0.22))
    elif k.startswith(SEA): put(a, waves_amb(d, 0.16)); put(a, wind(d, 0.08))
    elif k.startswith('shuttle'): put(a, tunnel_bed(d, 0.16)); put(a, train_interior(d, 0.07))
    elif k.startswith('es_'): put(a, train_interior(d, 0.15))
    elif k.startswith('tbm') or k in ('contractor_train',): put(a, machinery(d, 0.13))
    elif s.grade == 'archive': put(a, projector(d, 0.06)); put(s.start, shutter(0.16))
    elif k in ('service_mid', 'portal_coq', 'tgv_portal'): put(a, tunnel_bed(d, 0.12))

# 2) events — part one (kept from v1, refined)
put(0.0, boom(3.2, 60, 30, 0.75)); put(0.05, typing(1.15))
put(3.0, drips(7.5, 1.1, 0.22))
put(14.6, horn(3.0, 0.32))
put(68.6, drill(st(19) - 68.6 + 0.05, 0.5))
put(st(19) - 0.05, crumble(1.6, 0.5)); put(st(19) - 0.05, hit(1.6, 0.5)); put(st(19), shimmer(3.2, 0.3))
put(st(20) + 0.2, passby(3.0, 0.35))
put(86.6, boom(3.5, 65, 30, 0.8))
for i in (25, 36, 69, 82, 98, 120, 143, 166, 177, 195):   # chapter whooshes
    put(B(i) - 0.45, whoosh(1.2))
put(B(26) + 0.4, ping(0.14)); put(B(26) + 0.7, ping(0.14, 1760))
put(B(32) + 0.3, horn(3.2, 0.25))
put(148.45, whoosh(0.9, 2500, 200)); put(148.95, boom(2.4, 55, 28, 0.7))
for tt, g in ((208.1, 0.35), (210.12, 0.35), (211.5, 0.42), (212.7, 0.75)): put(tt, hit(1.3, g))
put(st(63) + 2.4, stamp(0.6))
put(279.8, hit(1.5, 0.55))
put(382.4, drips(10.0, 1.4, 0.2))
put(429.6, hit(1.2, 0.45)); put(495.8, hit(1.4, 0.5))
put(505.0, drips(14.0, 1.6, 0.2)); put(505.0, rumble(14.0, 0.16, 100, 1.0, 1.0))
put(st(129) - 0.05, hit(1.5, 0.6))
put(594.8, riser(st(143) - 594.8, 0.4)); put(st(143), hit(1.4, 0.45))
put(st(144), clock(B(154) - st(144), 0.13, 60))
put(st(148) + 0.3, laser(0.22))
for k in range(4): put(st(149) + 0.5 + k * 0.45, beep(0.1, 1760 if k % 2 else 1320))

# 3) events — part two
put(B(151) + 0.3, whoosh(0.8, 500, 2000))
put(B(153), drill(B(154) - B(153), 0.45))
put(B(154) + 1.5, crumble(2.2, 0.6)); put(B(154) + 1.6, boom(3.0, 70, 30, 0.7)); put(B(154) + 1.7, shimmer(3.5, 0.3))
put(st(156), pop(0.12)); put(st(157), pop(0.12))
put(st(158) - 2.0, riser(2.0, 0.25)); put(673.2, hit(1.6, 0.45)); put(673.2, shimmer(4.0, 0.32))
put(B(160) - 0.6, reverse_swell(1.2, 0.35)); put(st(160) + 6.0, ping(0.15))
put(st(163), hit(1.4, 0.55)); put(st(161) + 6.2, ping(0.16, 2093))
put(B(169) + 0.6, groan(4.5, 0.32)); put(st(170), boom(2.8, 55, 28, 0.6))
put(B(175), crumble(3.0, 0.25))
put(B(182) + 0.5, rumble(9.0, 0.1, 140, 1.0, 1.0))
put(st(184), water_flow(5.0, 0.14))
put(B(186) + 0.3, passby(3.5, 0.45)); put(B(188) + 0.2, hiss(5.0, 0.1))
put(B(190) + 0.3, hiss(3.0, 0.08))
put(B(195) + 1.0, ping(0.14))
put(st(198) + 1.0, applause(5.0, 0.28))
put(B(200) + 0.4, typing(1.6, 0.14, 16)); put(st(201) + 0.2, typing(1.6, 0.14, 16))
put(st(203), hit(1.3, 0.4))
put(st(209), passby(3.0, 0.3))
put(st(210) + 2.6, boom(3.5, 60, 30, 0.6)); put(st(210) + 2.8, shimmer(3.5, 0.28))
put(B(211), boom(3.0, 60, 30, 0.6)); put(B(211) + 0.1, typing(1.15))
put(B(214), shimmer(3.5, 0.3))
for tt, g in ((940.0, 0.35), (940.95, 0.38), (941.9, 0.42), (943.35, 0.55)): put(tt, hit(1.2, g))
put(B(220) - 1.2, riser(1.2, 0.3)); put(967.55, boom(3.5, 65, 30, 0.75))
put(B(222) + 0.2, whoosh(1.1)); put(st(224), bubbles(3.0, 0.2))
put(st(225), pop(0.18))
sfx = sfx[:N]

# ---------- score ----------
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [0.0, B(25) - 0.4, B(36) - 0.4, B(69) - 0.4, B(82) - 0.4, B(98) - 0.4, B(120) - 0.4, B(143) - 0.4,
      B(154) + 1.6, B(166) - 0.4, B(177) - 0.4, B(195) - 0.4, B(211) - 0.4, B(222) - 0.3, TOTAL]
CHORDS = [[38, 45, 50, 53, 57], [41, 48, 53, 57, 60], [36, 43, 48, 52, 55], [43, 50, 55, 58, 62], [38, 45, 50, 53, 57],
          [46, 53, 58, 62, 65], [37, 44, 49, 52, 56], [38, 45, 50, 53, 57],
          [38, 45, 50, 54, 57, 62], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [36, 43, 48, 52, 55, 60], [38, 45, 50, 53, 57], [41, 48, 53, 57, 60, 65]]
music = np.zeros(N + SR * 8)
for i in range(len(CH) - 1):
    a, b = CH[i], CH[i + 1]; d = b - a + 3.0
    lvl = 0.16 if i not in (8, 11, 13) else 0.2
    x = pad([NOTE(m) for m in CHORDS[i]], d, lvl, 700 if i not in (6, 7) else 520)
    x *= env(len(x), 2.5 / d, 3.0 / d, 1.0)
    s0 = int(a * SR); music[s0:s0 + len(x)] += x[:len(music) - s0]
music = music[:N]
tension = np.zeros(N)
for a, b in ((505.0, 520.0), (st(143), B(154) + 1.5)):
    hb = heartbeat_pulse(b - a, 62, 0.22)[:, 0]; i = int(a * SR); tension[i:i + len(hb)] += hb[:N - i]
mus = stereo(music) + np.stack([tension, tension], 1)
fi = int(2.0 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(4.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
write('sfx2.wav', sfx * 0.9); write('music2.wav', mus * 0.9)
print('ok', N / SR)
