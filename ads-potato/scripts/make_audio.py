"""Synthesise all SFX + an original, royalty-free playful music loop, then mix
the full 42 s soundtrack: voice (per part) + SFX (cue times written by
build.py into edit/sfx_partN.json) + music bed ducked under the voice.

Outputs: audio/sfx/*.wav, audio/music/music_bed.wav, audio/mix_full.wav"""
import json, os, math
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
PART_LEN = 10.5
N_PARTS = 4
rng = np.random.default_rng(42)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=None, curve=4.0):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if r is None:
        x = np.linspace(0, 1, n - na)
        e[na:] = np.exp(-curve * x)
    return e


def noise(d):
    return rng.standard_normal(int(d * SR))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def sweep_filter(x, f0, f1, q=0.25, seg=1024):
    """Time-varying band-pass (crude STFT) for whooshes."""
    out = np.zeros_like(x)
    win = np.hanning(seg * 2)
    for i in range(0, len(x) - seg * 2, seg):
        u = i / max(1, len(x) - seg * 2)
        fc = f0 * (f1 / f0) ** u
        chunk = x[i:i + seg * 2] * win
        X = np.fft.rfft(chunk)
        f = np.fft.rfftfreq(len(chunk), 1 / SR)
        X *= np.exp(-((np.log2(np.maximum(f, 1) / fc)) ** 2) / (2 * q))
        out[i:i + seg * 2] += np.fft.irfft(X, len(chunk))
    return out


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def bell(freq, d=1.2, partials=((1, 1), (2.76, 0.4), (5.4, 0.2), (8.93, 0.08)), decay=4):
    t = t_(d)
    y = sum(a * np.sin(2 * np.pi * freq * p * t) * np.exp(-decay * p ** 0.5 * t) for p, a in partials)
    return y * env(len(t), 0.002, curve=0.5)


SFX = {}


def make_sfx():
    d = 0.45; x = sweep_filter(noise(d), 300, 2600, 0.4); SFX["toss_swoosh"] = norm(x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2, 0.7)
    d = 1.1; x = sweep_filter(noise(d), 2400, 350, 0.35) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.5
    ring = np.sin(2 * np.pi * 2950 * t_(d)) * np.exp(-3 * t_(d)) * 0.25
    SFX["knife_whoosh"] = norm(x + ring, 0.8)
    # record scratch: scrubbed saw with wild pitch
    d = 0.55; t = t_(d)
    pitch = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.2 * t)) * np.exp(-1.5 * t)
    ph = np.cumsum(pitch) / SR
    saw = 2 * (ph % 1) - 1
    x = bandpass(saw * 0.6 + noise(d) * 0.3, 200, 5000) * env(len(t), 0.003, curve=2.5)
    SFX["record_scratch"] = norm(x, 0.85)
    d = 0.14; t = t_(d); f = 900 * np.exp(-14 * t) + 260
    SFX["pop"] = norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, curve=7), 0.8)
    d = 0.18; t = t_(d); f = 1200 * np.exp(-12 * t) + 420
    SFX["button_pop"] = norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, curve=6) + 0.2 * bell(1760, d), 0.8)
    d = 0.7; x = sweep_filter(noise(d), 500, 4200, 0.5); SFX["title_whoosh"] = norm(x * np.sin(np.pi * np.linspace(0, 1, len(x))), 0.6)
    d = 0.4; t = t_(d); f = 120 * np.exp(-6 * t) + 55
    SFX["land_thump"] = norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, curve=8) + bandpass(noise(d), 100, 900) * env(len(t), 0.001, curve=25) * 0.4, 0.9)
    d = 0.22; x = bandpass(noise(d), 800, 6000) * env(int(d * SR), 0.001, curve=18)
    x[int(0.09 * SR):] += bandpass(noise(d - 0.09), 600, 4000) * env(int((d - 0.09) * SR), 0.001, curve=20) * 0.7
    SFX["card_flip"] = norm(x, 0.7)
    d = 0.6; t = t_(d); f = 220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-4 * t) + 120 * t
    SFX["shrug_boing"] = norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.005, curve=4), 0.7)
    d = 1.6; x = np.zeros(int(d * SR))
    for k in range(9):
        s0 = int(k * 0.17 * SR); n = int(0.13 * SR)
        x[s0:s0 + n] += bandpass(noise(0.13), 1500, 7000) * np.hanning(n)
    SFX["scribble"] = norm(x, 0.5)
    d = 1.6; x = np.zeros(int(d * SR))
    for k, fr in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        s0 = int(k * 0.12 * SR); b = bell(fr, d - k * 0.12, decay=3)
        x[s0:s0 + len(b)] += b * 0.5
    SFX["warm_shimmer"] = norm(x, 0.6)
    d = 0.7; t = t_(d); f = 90 * np.exp(-5 * t) + 45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, curve=7)
    x += bandpass(noise(d), 200, 3500) * env(len(t), 0.0005, curve=30) * 0.9
    SFX["stamp_slam"] = norm(x, 0.95)
    SFX["ding"] = norm(bell(1568, 1.8, decay=2.2) + 0.5 * bell(2349.3, 1.8, decay=2.6), 0.7)
    x = np.zeros(int(1.0 * SR))
    for k, fr in enumerate((2093, 2637, 3136, 4186)):
        s0 = int(k * 0.06 * SR); b = bell(fr, 0.9 - k * 0.06, decay=6)
        x[s0:s0 + len(b)] += b * 0.4
    SFX["sparkle"] = norm(x, 0.5)
    SFX["twinkle"] = norm(bell(3520 * rng.uniform(0.9, 1.15), 0.35, decay=12), 0.5)
    SFX["wink_ding"] = norm(bell(2637, 0.8, decay=5) + 0.4 * bell(3951, 0.8, decay=6), 0.6)
    d = 10.5; t = t_(d)
    SFX["tv_hum"] = norm(0.6 * np.sin(2 * np.pi * 60 * t) + 0.3 * np.sin(2 * np.pi * 120 * t) + 0.08 * bandpass(noise(d), 3000, 9000), 0.3)
    os.makedirs(os.path.join(ROOT, "audio", "sfx"), exist_ok=True)
    for k, v in SFX.items():
        sf.write(os.path.join(ROOT, "audio", "sfx", f"{k}.wav"), v.astype(np.float32), SR)


# ------------------------------------------------------------------ music
def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


def marimba(freq, d=0.6, vel=1.0):
    t = t_(d)
    y = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-30 * t)
         + 0.12 * np.sin(2 * np.pi * freq * 9.2 * t) * np.exp(-60 * t))
    return y * np.exp(-6 * t) * env(len(t), 0.002, curve=0.1) * vel


def pluck(freq, d=0.5, vel=1.0):
    """Karplus-Strong ukulele-ish pluck."""
    n = int(d * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * vel


def make_music(total=42.0, bpm=112):
    beat = 60 / bpm
    x = np.zeros(int((total + 2) * SR))
    chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]  # C G Am F
    melody = [72, 76, 79, 76, 74, 71, 74, 79, 72, 76, 81, 79, 77, 76, 74, 72]
    bar = 4 * beat
    nbars = int(total / bar) + 1
    pl_cache = {}
    for b in range(nbars):
        ch = chords[b % 4]
        t0 = b * bar
        # bass on 1 and 3
        for k, off in enumerate((0, 2 * beat)):
            s = int((t0 + off) * SR)
            note = marimba(midi(ch[0] - 24), 0.5, 0.8)
            x[s:s + len(note)] += note
        # ukulele strums on off-beats
        for off in (0.5, 1.5, 2.5, 3.0, 3.5):
            for j, n in enumerate(ch):
                key = (n + 12)
                if key not in pl_cache:
                    pl_cache[key] = pluck(midi(key), 0.45)
                s = int((t0 + off * beat + j * 0.012) * SR)
                x[s:s + len(pl_cache[key])] += pl_cache[key] * 0.22
        # marimba melody (every other bar, so it breathes)
        if b % 2 == 0:
            for k in range(8):
                n = melody[(b * 4 + k) % len(melody)]
                s = int((t0 + k * 0.5 * beat) * SR)
                note = marimba(midi(n), 0.4, 0.35 if k % 2 else 0.45)
                x[s:s + len(note)] += note
        # shaker on 8ths
        for k in range(8):
            s = int((t0 + k * 0.5 * beat) * SR)
            n = int(0.06 * SR)
            x[s:s + n] += bandpass(noise(0.06), 5000, 12000) * np.hanning(n) * (0.10 if k % 2 else 0.05)
    x = x[:int(total * SR)]
    # fade in/out edges a touch
    f = int(0.3 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    x = norm(x, 0.9)
    path = os.path.join(ROOT, "audio", "music", "music_bed.wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sf.write(path, x.astype(np.float32), SR)
    return x


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def mix(music):
    total = PART_LEN * N_PARTS
    n = int(total * SR)
    vo = np.zeros(n); fx = np.zeros(n)
    for p in range(1, N_PARTS + 1):
        a, sr = sf.read(os.path.join(ROOT, "audio", "vo", f"vo_part{p}.wav"))
        s = int((p - 1) * PART_LEN * SR)
        a = a[: n - s]
        vo[s:s + len(a)] += a
        cues = json.load(open(os.path.join(ROOT, "edit", f"sfx_part{p}.json")))
        for c in cues:
            snd = SFX[c["sfx"]] * 10 ** (c["gain_db"] / 20)
            i = s + int(c["t"] * SR)
            snd = snd[: max(0, n - i)]
            fx[i:i + len(snd)] += snd
    # music sits 24 dB under the voice while she talks, and swells +6 dB in the gaps
    act = np.abs(vo) > 0.02
    speech = vo[act]
    vo_db = rms_db(speech)
    m = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
    m = m / (10 ** (rms_db(m) / 20)) * 10 ** ((vo_db - 24) / 20)
    m_ref = m.copy()
    # ducking envelope (smoothed voice activity)
    k = int(0.25 * SR)
    a = np.convolve(act.astype(float), np.ones(k) / k, mode="same")
    duck = 10 ** (6 * (1 - np.clip(a * 3, 0, 1)) / 20)
    m *= duck
    fx *= 10 ** (-6 / 20)  # SFX sit under the voice
    # real ad audio: quiet bed (~18 dB under the voice) while the clip is on the TV
    ad = np.zeros(n)
    man = os.path.join(ROOT, "edit", "clips.json")
    for name, c in (json.load(open(man)).items() if os.path.exists(man) else []):
        path = os.path.join(ROOT, "clips", name)
        if not os.path.exists(path):
            continue
        tmp = "/tmp/_clipaudio.wav"
        import subprocess
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), tmp], check=True)
        a, _ = sf.read(tmp)
        L = int(((c["end_frame"] - c["start_frame"] + 1) / 30) * SR)
        a = a[:L]
        fd = int(0.25 * SR)
        a[:fd] *= np.linspace(0, 1, fd); a[-fd:] *= np.linspace(1, 0, fd)
        a = a / (10 ** (rms_db(a) / 20)) * 10 ** ((vo_db - 18) / 20)
        i = int(((c["part"] - 1) * PART_LEN + c["part_t0"]) * SR)
        a = a[: n - i]
        ad[i:i + len(a)] += a
    out = vo + fx + m + ad
    out = out / max(1e-9, np.max(np.abs(out))) * 0.93
    st = np.stack([out, out], 1).astype(np.float32)
    sf.write(os.path.join(ROOT, "audio", "mix_full.wav"), st, SR)
    print(f"voice speech RMS {vo_db:.1f} dB, music bed {rms_db(m):.1f} dB (~24 dB under), mix written")
    sf.write(os.path.join(ROOT, "audio", "vo_full.wav"), vo.astype(np.float32), SR)


if __name__ == "__main__":
    make_sfx()
    mus = make_music()
    mix(mus)
