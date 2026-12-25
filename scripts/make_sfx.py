"""Synthesises the film's soft sound effects into public/sfx/*.mp3.

Every sound is built from sines and filtered noise, with a small room
reverb, so nothing is sampled and nothing is loud. Run:
    python3 scripts/make_sfx.py
"""
import json
import os
import subprocess
import wave

import numpy as np

SR = 48000
OUT = "public/sfx"
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def env_ad(n, attack, decay_tau):
    """Linear attack, exponential decay."""
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(x - attack, 0) / decay_tau)


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    # soft-edged band
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def room(x, mix=0.18, tail=0.9):
    """Small, dark room: exponentially decaying filtered noise impulse."""
    n = int(tail * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (tail / 5))
    ir = onepole_lp(ir, 3500)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.convolve(x, ir)
    dry = np.concatenate([x, np.zeros(len(wet) - len(x))])
    return (1 - mix) * dry + mix * wet


def fade_edges(x, fin=0.002, fout=0.03):
    a, b = int(fin * SR), int(fout * SR)
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def save(name, x, peak_db=-3.0):
    x = fade_edges(x)
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    os.makedirs(OUT, exist_ok=True)
    wav = f"/tmp/sfx_{name}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", f"{OUT}/{name}.mp3"], check=True)
    os.remove(wav)
    print(f"{name:10s} {len(x) / SR:4.2f}s")


# 1. Rim light: an airy shimmer that swells in and settles.
def rim():
    d = 1.7
    x = t(d)
    noise = bandpass(rng.standard_normal(len(x)), 2500, 9000)
    sw = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2
    tone = 0.25 * (np.sin(2 * np.pi * 1318.5 * x) + 0.6 * np.sin(2 * np.pi * 1975.5 * x)) * (0.75 + 0.25 * np.sin(2 * np.pi * 3 * x))
    return room((0.6 * noise / np.std(noise) * 0.12 + tone * 0.35) * sw, mix=0.3, tail=1.0)


# 3. "A lie.": one deep, soft low hit.
def low_hit():
    d = 1.4
    x = t(d)
    f = 38 + 52 * np.exp(-x / 0.06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(x), 0.004, 0.35)
    knock = onepole_lp(rng.standard_normal(len(x)), 900) * env_ad(len(x), 0.001, 0.02) * 1.5
    return room(body + knock, mix=0.15, tail=0.8)


# 4. "1984.": a clean, small tick.
def tick():
    d = 0.25
    x = t(d)
    s = np.sin(2 * np.pi * 2900 * x) * env_ad(len(x), 0.0008, 0.012)
    c = bandpass(rng.standard_normal(len(x)), 1500, 7000) * env_ad(len(x), 0.0005, 0.004) * 0.4
    return room(s + c, mix=0.2, tail=0.4)


# 5. Slot lifts: a short, soft swish rising in pitch.
def lift():
    d = 0.45
    x = t(d)
    k = x / d
    # three noise bands crossfaded low -> high: a smooth rising swish, no clicks
    layers = [(500, 1500, (1 - k) ** 2), (1000, 3000, 2 * k * (1 - k)), (2000, 6000, k ** 2)]
    out = sum(bandpass(rng.standard_normal(len(x)), lo, hi) * g for lo, hi, g in layers)
    shape = np.sin(np.pi * k) ** 1.5
    return room(out * shape, mix=0.2, tail=0.5)


# 6. Spotlight on: a big, soft stage-light thunk with a little air after it.
def light_on():
    d = 1.2
    x = t(d)
    thunk = np.sin(2 * np.pi * (120 + 60 * np.exp(-x / 0.02)) * x) * env_ad(len(x), 0.002, 0.07)
    click = bandpass(rng.standard_normal(len(x)), 1200, 6000) * env_ad(len(x), 0.0005, 0.006) * 0.5
    air = bandpass(rng.standard_normal(len(x)), 300, 3000) * env_ad(len(x), 0.08, 0.35) * 0.06
    return room(thunk + click + air, mix=0.25, tail=0.9)


# 9. Card lands: a soft, felt-like thud.
def card_land():
    d = 0.5
    x = t(d)
    body = np.sin(2 * np.pi * (95 + 40 * np.exp(-x / 0.015)) * x) * env_ad(len(x), 0.002, 0.06)
    slap = onepole_lp(rng.standard_normal(len(x)), 2500) * env_ad(len(x), 0.001, 0.012) * 0.6
    return room(body + slap, mix=0.15, tail=0.5)


# 10. Message arrives: one soft, rounded pop.
def message():
    d = 0.35
    x = t(d)
    f = 520 + 520 * (1 - np.exp(-x / 0.03))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(x), 0.003, 0.05)
    return room(s, mix=0.2, tail=0.5)


# 12. Screen lights up: a warm electrical bloom.
def screen_on():
    d = 1.3
    x = t(d)
    chord = sum(a * np.sin(2 * np.pi * f * x) for f, a in [(220, 1), (330, 0.6), (440, 0.45), (660, 0.2), (880, 0.12)])
    shape = env_ad(len(x), 0.12, 0.45)
    hum = bandpass(rng.standard_normal(len(x)), 2000, 8000) * env_ad(len(x), 0.02, 0.25) * 0.05
    return room(onepole_lp(chord * shape, 2500) * 0.4 + hum, mix=0.3, tail=1.0)


# 13. Counter: a gentle rising tone that resolves into a soft bell on "million".
def counter(rise):
    d = rise + 1.1
    x = t(d)
    k = np.clip(x / rise, 0, 1)
    f = 260 * 2 ** (1.6 * k ** 1.3)
    sweep = np.sin(2 * np.pi * np.cumsum(f) / SR) * (k ** 1.5) * (x < rise) * 0.35
    shimmer = bandpass(rng.standard_normal(len(x)), 3000, 9000) * (k ** 2) * (x < rise) * 0.03
    xb = np.maximum(x - rise, 0)
    bell = sum(a * np.sin(2 * np.pi * f0 * xb) * np.exp(-xb / tau) for f0, a, tau in [(1046.5, 1, 0.6), (1568, 0.5, 0.4), (2093, 0.25, 0.25)])
    bell *= (x >= rise) * np.clip(xb / 0.003, 0, 1) * 0.6
    return room(sweep + shimmer + bell, mix=0.28, tail=1.0)


# 15. Card tipping: a low, quiet tension swell.
def tip():
    d = 1.1
    x = t(d)
    s = np.sin(2 * np.pi * 55 * x) + np.sin(2 * np.pi * 55.7 * x) + 0.3 * np.sin(2 * np.pi * 110.4 * x)
    shape = np.clip(x / 0.6, 0, 1) ** 2 * np.clip((d - x) / 0.3, 0, 1)
    return room(s * shape, mix=0.2, tail=0.6)


# 16. One idea: a single soft bell.
def glow():
    d = 1.6
    x = t(d)
    s = sum(a * np.sin(2 * np.pi * f0 * x) * np.exp(-x / tau) for f0, a, tau in [(784, 1, 0.9), (1176, 0.35, 0.6), (1568, 0.2, 0.4), (2352, 0.08, 0.25)])
    return room(s * np.clip(x / 0.006, 0, 1), mix=0.35, tail=1.2)


if __name__ == "__main__":
    cuts = json.load(open("src/cuts.json"))
    land = cuts["cues"]["s13_land"]
    save("rim", rim())
    save("low-hit", low_hit())
    save("tick", tick())
    save("lift", lift())
    save("light-on", light_on())
    save("card-land", card_land())
    save("message", message())
    save("screen-on", screen_on())
    save("counter", counter((land - 4) / 30))
    save("tip", tip())
    save("glow", glow())
