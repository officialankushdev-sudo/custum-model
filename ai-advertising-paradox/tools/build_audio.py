"""Original score + synthesized sound design + mix for The AI Advertising Paradox.
All music and SFX are generated here from scratch (no samples, no third-party audio).
Outputs (48 kHz stereo WAV) to audio/: narration_stem, music_stem, sfx_stem, mix_premaster."""
import json, os, subprocess
import numpy as np
from scipy import signal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
DUR = 60.0
OFF = 0.15                      # narration offset inside the video
N = int(SR * DUR)
rng = np.random.default_rng(7)
T = lambda n: n + OFF           # narration time -> video time


def buf():
    return np.zeros((N, 2))


def add(dst, x, t, gain=1.0, pan=0.0):
    """Mix mono or stereo x into dst at time t (seconds)."""
    i = int(round(t * SR))
    if x.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l * 1.414, x * r * 1.414], 1)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), N - i)
    if n > 0:
        dst[i:i + n] += x[:n] * gain


def env_adsr(n, a, d, s, r, sustain_len=None):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    sl = n - a - d - r if sustain_len is None else int(sustain_len * SR)
    sl = max(sl, 0)
    e = np.concatenate([np.linspace(0, 1, max(a, 1)), np.linspace(1, s, max(d, 1)), np.full(sl, s), np.linspace(s, 0, max(r, 1))])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc / (SR / 2), 0.99), 'low'); return signal.lfilter(b, a, x, axis=0)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), 'high'); return signal.lfilter(b, a, x, axis=0)


def bp(x, f1, f2, order=2):
    b, a = signal.butter(order, [f1 / (SR / 2), min(f2 / (SR / 2), 0.99)], 'band'); return signal.lfilter(b, a, x, axis=0)


def noise(sec):
    return rng.standard_normal(int(sec * SR))


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def hz(note):
    names = {'C': -9, 'C#': -8, 'Db': -8, 'D': -7, 'D#': -6, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'Gb': -3, 'G': -2, 'G#': -1, 'Ab': -1, 'A': 0, 'A#': 1, 'Bb': 1, 'B': 2}
    nm, octv = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[nm] + (octv - 4) * 12) / 12)


def reverb(x, sec=2.2, mix=0.25, seed=3):
    """Cheap convolution reverb with a synthetic decaying-noise impulse response."""
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    ir_t = np.arange(n) / SR
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], 1) * np.exp(-ir_t * 6.9 / sec)[:, None]
    ir = lp(ir, 6000)
    ir /= np.sqrt((ir ** 2).sum(0, keepdims=True))
    wet = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - mix) + wet * mix * 0.9


# ---------------- instruments ----------------
def felt_piano(f, dur, vel=0.6):
    t = tt(dur + 1.8)
    out = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        amp = vel * (1 / k ** 1.6) * (0.9 if k > 1 else 1)
        dec = 1.2 + 2.8 / k
        out += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t * dec / (1 + f / 900))
    hammer = lp(noise(0.03), 1200) * np.exp(-tt(0.03) * 120) * 0.15 * vel
    out[:len(hammer)] += hammer
    a = int(0.006 * SR); out[:a] *= np.linspace(0, 1, a)
    rel = np.ones_like(t); r0 = int(dur * SR); rel[r0:] = np.exp(-(t[r0:] - dur) * 4)
    return lp(out * rel, 2600)


def pad(freqs, dur, a=1.5, r=2.0, bright=900, detune=0.25):
    t = tt(dur + r)
    out = np.zeros((len(t), 2))
    for f in freqs:
        for c, d in enumerate((-detune, detune)):
            ph = rng.uniform(0, 1)
            saw = 2 * ((t * f * 2 ** (d / 12 / 4) + ph) % 1) - 1
            out[:, c] += saw * 0.5 + np.sin(2 * np.pi * f * t) * 0.5
    e = env_adsr(len(t), a, 0.5, 0.85, r, sustain_len=max(dur - a - 0.5, 0))
    lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.17 * t)
    return lp(out * (e * lfo)[:, None], bright, 2) / len(freqs)


def sub_thump(f0=55, dec=7.0, sec=0.9):
    t = tt(sec)
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 1.6 * np.exp(-t * 30))) / SR
    return np.sin(ph) * np.exp(-t * dec)


def tick(fc=6000, sec=0.04, dec=180):
    return bp(noise(sec), fc * 0.6, fc * 1.4) * np.exp(-tt(sec) * dec)


# ---------------- SFX ----------------
def sfx_impact(scale=1.0):
    t = tt(2.5)
    body = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.4)
    crack = lp(noise(2.5), 3500) * np.exp(-t * 22) * 0.6
    tail = lp(noise(2.5), 400) * np.exp(-t * 2.0) * 0.25
    return (body + crack + tail) * scale


def sfx_snap():
    return hp(noise(0.08), 1800) * np.exp(-tt(0.08) * 90) * 0.9 + sub_thump(70, 18, 0.25)[:int(0.08 * SR)] * 0.5


def sfx_whoosh(sec=0.7, f1=300, f2=2400, peak=0.6):
    n = noise(sec); t = tt(sec)
    e = np.sin(np.pi * np.clip(t / sec, 0, 1)) ** 2
    e = np.where(t / sec < peak, np.sin(np.pi / 2 * t / sec / peak) ** 2, np.cos(np.pi / 2 * (t / sec - peak) / (1 - peak)) ** 2)
    out = np.zeros_like(n); hop = 512
    for i in range(0, len(n), hop):
        p = i / len(n); fc = f1 + (f2 - f1) * np.sin(np.pi * p)
        seg = n[max(0, i - 2048):i + hop]
        out[i:i + hop] = bp(seg, fc * 0.7, fc * 1.4, 1)[-len(out[i:i + hop]):]
    return out * e * 0.7


def sfx_click(metal=False):
    c = tick(4200 if not metal else 2600, 0.05, 140)
    if metal:
        t = tt(0.25); c = np.pad(c, (0, len(t) - len(c))) + 0.25 * np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 30) + 0.15 * np.sin(2 * np.pi * 3130 * t) * np.exp(-t * 40)
    return c


def sfx_paper_move(sec=0.45):
    n = noise(sec); t = tt(sec)
    crinkle = (rng.random(len(n)) < 0.004).astype(float) * rng.uniform(0.5, 1, len(n))
    crinkle = bp(crinkle, 2000, 7000) * 6
    return (bp(n, 1500, 6000) * 0.35 + crinkle) * np.sin(np.pi * t / sec) ** 1.5


def sfx_paper_land():
    t = tt(0.3)
    return lp(noise(0.3), 1800) * np.exp(-t * 35) * 0.8 + sub_thump(110, 28, 0.3) * 0.35


def sfx_marker():
    sec = 0.32; t = tt(sec)
    n = bp(noise(sec), 2500, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t))
    return n * np.sin(np.pi * np.clip(t / sec, 0, 1)) ** 0.6 * 0.6


def sfx_reverse_riser(sec=0.9):
    t = tt(sec)
    x = reverb(np.stack([bp(noise(sec), 500, 5000)] * 2, 1), 1.4, 0.8)[:, 0]
    return x * (t / sec) ** 2.5 * 0.9


def sfx_riser(sec=1.2, f1=200, f2=900):
    t = tt(sec)
    tone = np.sin(2 * np.pi * np.cumsum(f1 + (f2 - f1) * (t / sec) ** 2) / SR)
    return (tone * 0.3 + bp(noise(sec), 800, 5000) * 0.25) * (t / sec) ** 2


def sfx_pulse():
    t = tt(0.6)
    fm = np.sin(2 * np.pi * 880 * t + 3 * np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6))
    buzz = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.2
    return lp(fm * 0.5 + buzz, 5000) * np.exp(-t * 7) + sub_thump(60, 10, 0.6) * 0.4


def sfx_pop(f=900):
    t = tt(0.12)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.8 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * 0.6


def sfx_construct():
    t = tt(0.12)
    k = np.pad(tick(3500, 0.03, 200), (0, len(t) - int(0.03 * SR)))
    return (np.sin(2 * np.pi * 1450 * t) * 0.5 + np.sin(2 * np.pi * 2370 * t) * 0.3) * np.exp(-t * 55) + k * 0.4


def sfx_bell(f, sec=1.4):
    t = tt(sec)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)) * np.exp(-t * 3.2) * 0.4


def sfx_projector(sec):
    t = tt(sec)
    clicks = (np.sin(2 * np.pi * 24 * t) > 0.97).astype(float)
    clicks = bp(clicks, 800, 4000) * 3
    hum = np.sin(2 * np.pi * 50 * t) * 0.05 + bp(noise(sec), 2000, 8000) * 0.04
    crackle = (rng.random(len(t)) < 0.0006) * rng.uniform(-1, 1, len(t))
    return (clicks * 0.3 + hum + lp(crackle, 5000) * 1.5) * env_adsr(len(t), 0.4, 0.1, 1, 0.6)


def sfx_tone(f=55, sec=1.8):
    t = tt(sec)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)) * env_adsr(len(t), 0.6, 0.2, 0.8, 0.8) * 0.6


# ---------------- SCORE ----------------
def build_music():
    m = buf()
    # Phase 1 — investigation (0 - 18.1): D minor drone + documentary pulse
    add(m, pad([hz('D2'), hz('A2'), hz('D3'), hz('F3')], 12.4, a=0.3, r=0.25, bright=700), 0.0, 0.55)
    add(m, pad([hz('D2'), hz('A2'), hz('C3'), hz('F3')], 3.6, a=0.4, r=1.2, bright=520), T(13.55), 0.45)
    beat = 60 / 92
    t = 0.0
    while t < T(12.62):
        k = int(round(t / beat))
        add(m, sub_thump(52, 8, 0.7), t, 0.55 if k % 4 == 0 else 0.33)
        add(m, tick(7000, 0.03, 220), t + beat / 2, 0.05)
        if k % 2 == 1: add(m, tick(9000, 0.02, 300), t + beat * 0.75, 0.03)
        t += beat
    # low tension rising under the timeline (9.2-10.9)
    add(m, sfx_riser(1.8, 90, 180), T(9.1), 0.25)
    # Phase 2 — human warmth (18.1 - 32.0): felt piano + soft strings in F major
    prog = [('F', ['F3', 'A3', 'C4', 'E4'], ['F2']), ('C', ['E3', 'G3', 'C4', 'D4'], ['C2']),
            ('Dm', ['D3', 'F3', 'A3', 'C4'], ['D2']), ('Bb', ['D3', 'F3', 'Bb3', 'C4'], ['Bb1'])]
    bar = 60 / 76 * 4
    start = T(17.95)
    stop = T(31.85)
    i = 0; t = start
    while t < stop - 0.1:
        name, ch, bass = prog[i % 4]
        add(m, pad([hz(n) for n in ch[:3]], min(bar, stop - t), a=0.9, r=1.4, bright=1500), t, 0.42)
        add(m, felt_piano(hz(bass[0]), 2.4, 0.55), t, 0.45)
        arp = [ch[0], ch[2], ch[1], ch[3], ch[2], ch[1], ch[3], ch[2]]
        for j, n in enumerate(arp):
            tj = t + j * bar / 8
            if tj < stop - 0.05:
                add(m, felt_piano(hz(n) * 2, 0.5, 0.32 + 0.05 * (j % 2 == 0)), tj, 0.42, pan=-0.3 + 0.6 * (j / 7))
        t += bar; i += 1
    # "So, what was the difference?" low atmospheric tone (near silence before)
    add(m, sfx_tone(55, 1.8), T(36.3), 0.35)
    # Phase 3 — revelation (37.25 - end)
    bar3 = 60 / 84 * 4
    prog3 = [(['D3', 'F3', 'A3'], 'D2'), (['D3', 'F3', 'Bb3'], 'Bb1'), (['C3', 'F3', 'A3'], 'F2'), (['C3', 'E3', 'G3'], 'C2')]
    t = T(37.2); i = 0
    while t < T(50.45):
        ch, bass = prog3[i % 4]
        build = np.clip((t - T(44.2)) / (T(50.4) - T(44.2)), 0, 1)
        seg = min(bar3, T(50.55) - t)
        add(m, pad([hz(n) for n in ch], seg, a=0.8, r=0.3, bright=1100 + 2200 * build), t, 0.40 + 0.25 * build)
        add(m, felt_piano(hz(bass), 2.0, 0.5), t, 0.42 + 0.2 * build)
        for j in range(8):
            tj = t + j * bar3 / 8
            if tj < T(50.5):
                add(m, felt_piano(hz(ch[j % 3]) * 2 * (2 if j in (3, 7) else 1), 0.45, 0.28), tj, 0.38, pan=0.25 * np.sin(j))
        if t > T(41.4):   # refined rhythmic pulse returns
            for b in range(4):
                tb = t + b * bar3 / 4
                if tb < T(50.45):
                    add(m, sub_thump(50, 7, 0.6), tb, 0.30 + 0.35 * build)
                    add(m, tick(7500, 0.03, 220), tb + bar3 / 8, 0.035 + 0.05 * build)
                    if build > 0.3: add(m, tick(7500, 0.03, 220), tb + 3 * bar3 / 16, 0.03 * build)
        t += bar3; i += 1
    # crescendo swell into the payoff
    add(m, sfx_riser(2.2, 150, 600), T(48.3), 0.28)
    # final message: Dm (replace) -> Bb -> F/C -> resolved F major add9
    add(m, pad([hz('D3'), hz('F3'), hz('A3')], 2.3, a=0.6, r=0.6, bright=900), T(51.45), 0.42)
    add(m, felt_piano(hz('D2'), 2.0, 0.5), T(51.5), 0.5)
    add(m, felt_piano(hz('A4'), 1.2, 0.3), T(52.5), 0.35)
    add(m, felt_piano(hz('F4'), 1.2, 0.3), T(53.15), 0.35)
    add(m, pad([hz('Bb2'), hz('D3'), hz('F3'), hz('C4')], 2.6, a=0.5, r=0.8, bright=1300), T(53.9), 0.42)
    add(m, felt_piano(hz('Bb1'), 2.4, 0.5), T(53.95), 0.5)
    for j, n in enumerate(['D4', 'F4', 'C5', 'D5']):
        add(m, felt_piano(hz(n), 0.9, 0.28), T(54.0) + j * 0.32, 0.36)
    add(m, pad([hz('F2'), hz('C3'), hz('F3'), hz('A3'), hz('G4')], 3.0, a=0.35, r=2.6, bright=1800), T(56.6), 0.55)
    for j, n in enumerate(['F2', 'C3', 'A3', 'C4', 'G4', 'A4']):
        add(m, felt_piano(hz(n), 2.6, 0.45 - 0.03 * j), T(56.62) + j * 0.045, 0.5)
    m = reverb(m, 2.6, 0.28)
    # intentional silences / reductions (video time)
    g = np.ones(N)
    def dip(t0, t1, depth, fade=0.12):
        tv = np.arange(N) / SR
        a = np.clip((tv - t0) / fade, 0, 1) * np.clip((t1 - tv) / fade, 0, 1)
        g[:] = np.minimum(g, 1 - depth * a)
    dip(T(12.66), T(13.85), 1.0, 0.08)     # But why?
    dip(T(31.95), T(34.75), 0.97, 0.10)    # But wait...
    dip(T(35.05), T(36.3), 0.9, 0.15)      # So, what was the difference?
    dip(T(50.75), T(51.42), 0.85, 0.06)    # brief musical pause after the payoff impact
    m *= g[:, None]
    tail = np.arange(N) / SR
    m *= np.clip((DUR - 0.1 - tail) / 2.2, 0, 1)[:, None]
    return m


def build_sfx():
    s = buf()
    add(s, sfx_impact(0.8), 0.0, 0.55)
    add(s, sfx_snap(), T(1.2) - 0.01, 0.7)
    add(s, sfx_impact(0.5), T(1.2), 0.35)
    add(s, sfx_whoosh(0.75, 250, 1800), T(1.85), 0.35)
    for k, tk in enumerate([3.47, 3.67, 3.9, 4.1, 4.15]):
        add(s, sfx_click(), T(tk), 0.35, pan=0.4)
    add(s, sfx_riser(0.8, 300, 700), T(3.6), 0.18)
    add(s, sfx_whoosh(0.9, 200, 1500), T(5.7), 0.4)
    add(s, sfx_click(), T(6.8), 0.3)
    add(s, sfx_whoosh(0.5, 400, 2000), T(8.45), 0.22)
    add(s, sfx_click(True), T(8.98), 0.6, pan=0.3)
    add(s, sfx_click(True), T(9.8), 0.6, pan=-0.3)
    add(s, sfx_whoosh(0.5, 500, 2500), T(9.25), 0.2, pan=0.5)
    add(s, sfx_paper_move(0.5), T(10.85), 0.45)
    add(s, sfx_paper_land(), T(11.22), 0.55, pan=-0.2)
    for sl, p in zip([11.0, 11.22, 11.44], [-0.5, 0.5, -0.1]):
        add(s, sfx_paper_move(0.35), T(sl) - 0.02, 0.3, pan=p)
        add(s, sfx_paper_land(), T(sl + 0.33), 0.6, pan=p)
    add(s, sub_thump(45, 4, 1.4), T(11.84), 0.55)
    add(s, sfx_tone(73, 1.0), T(11.9), 0.15)
    add(s, sub_thump(40, 5, 1.0), T(13.0), 0.18)      # restrained, no loud transition on WHY
    add(s, sfx_marker(), T(15.68), 0.7)
    add(s, sfx_reverse_riser(0.85), T(17.5) - 0.85 + 0.25, 0.45)
    add(s, sfx_whoosh(0.8, 300, 2200), T(17.5), 0.35)
    add(s, sfx_bell(hz('F4')), T(18.1), 0.2)
    add(s, sub_thump(48, 6, 1.0), T(24.65), 0.4)
    add(s, sfx_bell(hz('C5')), T(24.65), 0.28)
    add(s, sfx_bell(hz('F5')), T(24.72), 0.18)
    add(s, sfx_whoosh(0.5, 300, 1500), T(25.3), 0.15)
    for k, si in enumerate([0, 1, 2, 3, 4]):
        t0 = 28.3 + k * 0.22 + (0.3 if si == 4 else 0)
        add(s, sfx_construct(), T(t0 + 0.4), 0.45, pan=[-0.5, 0.5, -0.6, 0.6, 0][k])
    add(s, sfx_bell(hz('A5'), 1.0), T(29.15), 0.18)
    # subtle market ambience under the local-store sequence
    amb = bp(noise(4.2), 300, 3000) * 0.08
    amb *= env_adsr(len(amb), 0.8, 0.1, 1, 1.2)
    add(s, np.stack([amb, np.roll(amb, 2400)], 1), T(27.8), 0.5)
    add(s, sub_thump(70, 20, 0.4), T(31.92), 0.35)         # freeze
    add(s, sfx_whoosh(0.7, 250, 1800), T(32.15), 0.3)
    add(s, sfx_pulse(), T(34.28), 0.6)
    add(s, sfx_whoosh(0.8, 200, 1200), T(35.12), 0.18)
    pj = sfx_projector(4.4)
    add(s, np.stack([pj, pj], 1), T(37.15), 0.5)
    add(s, sfx_riser(0.4, 400, 900), T(38.4), 0.12)
    for i in range(24):
        st = 41.6 + i * 0.034 * (1 - i / 60) + 0.25
        add(s, sfx_click(True), T(st), 0.16, pan=-0.6 + 1.2 * (i % 6) / 5)
    for k, ti in enumerate([42.25, 42.5, 42.75]):
        add(s, sfx_click(), T(ti), 0.35, pan=-0.5 + 0.5 * k)
    add(s, sub_thump(42, 6, 0.8), T(42.9), 0.3)
    add(s, sfx_whoosh(0.6, 250, 1600), T(43.85), 0.3)
    for k in range(4):
        add(s, sfx_pop(700 + 120 * k), T(46.05 + 0.08 * k), 0.4, pan=[-0.5, 0.5, -0.5, 0.5][k])
    # accelerating replication pops (follow card appearance times)
    dmax = max(np.hypot(i + 0.5, j + 0.5) for i in range(-6, 6) for j in range(-8, 8))
    ds = sorted(np.hypot(i + 0.5, j + 0.5) for i in range(-6, 6) for j in range(-8, 8))[4:]
    last = -1
    for d in ds:
        ta = 46.95 + 1.15 * (d / dmax) ** 0.62
        if ta - last > 0.028:
            add(s, sfx_pop(900 + rng.uniform(-150, 350)), T(ta), 0.16, pan=rng.uniform(-0.7, 0.7)); last = ta
    scale = [hz(n) for n in ['F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5', 'C6']]
    nodes = 30
    for k in range(0, nodes, 3):
        t0 = 48.6 + 0.85 * (k / (nodes - 1))
        add(s, sfx_bell(scale[min(k // 3, len(scale) - 1)], 0.9), T(t0), 0.16, pan=rng.uniform(-0.5, 0.5))
        add(s, sfx_construct(), T(t0), 0.08)
    add(s, sfx_impact(1.0), T(50.58), 0.6)
    add(s, sub_thump(60, 10, 0.6), T(52.55), 0.2)
    add(s, sfx_whoosh(0.6, 400, 2400), T(53.85), 0.18)
    add(s, sfx_bell(hz('D5'), 1.6), T(55.3), 0.16)
    add(s, sub_thump(44, 3.5, 2.5), T(56.62), 0.42)
    add(s, sfx_bell(hz('F5'), 2.4), T(56.62), 0.14)
    return reverb(s, 1.2, 0.12, seed=9)


def load_narration():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, 'source/narration.mp3'),
                          '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2',
                          '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    v = buf(); add(v, x, OFF, 1.0)
    return v


def duck_env(v):
    mono = np.abs(v[:, 0])
    win = int(0.05 * SR)
    rms = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, 'same'))
    on = (rms > 0.02).astype(float)
    # attack 40 ms, release 350 ms smoothing
    out = np.zeros_like(on); a, r = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.35 * SR)); y = 0
    for i in range(0, len(on), 64):
        tgt = on[i]; c = a if tgt > y else r
        y = tgt + (y - tgt) * c ** 64
        out[i:i + 64] = y
    return out


def write(path, x):
    x = np.clip(x, -1, 1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', path],
                   input=x.astype(np.float32).tobytes(), check=True)


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
    voice = load_narration()
    music = build_music()
    sfx = build_sfx()
    d = duck_env(voice)
    music *= (1 - 0.5 * d)[:, None]          # ~-6 dB under the voice
    sfx *= (1 - 0.25 * d)[:, None]
    # gain staging (relative); final loudness is set by loudnorm in the master step
    def peak_norm(x, db):
        return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
    voice = peak_norm(voice, -3.0)
    music = peak_norm(music, -15.0)
    sfx = peak_norm(sfx, -9.0)
    write(os.path.join(ROOT, 'audio/narration_stem.wav'), voice)
    write(os.path.join(ROOT, 'audio/music_stem.wav'), music)
    write(os.path.join(ROOT, 'audio/sfx_stem.wav'), sfx)
    write(os.path.join(ROOT, 'audio/mix_premaster.wav'), voice + music + sfx)
    print('stems written')
