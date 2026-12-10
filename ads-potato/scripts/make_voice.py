"""Generate the Ads Potato voice-over (one WAV per part) + timings.json.

TTS: Kokoro v1.0 (free, offline, Apache-2.0) via kokoro-onnx, voice af_heart,
pitched up with ffmpeg rubberband for a brighter cartoon character.

Each sentence is synthesised separately so we control the pauses (a short
beat before each punchline) and know exactly when every line is spoken.
Caption chunks (2-4 words) are timed inside a sentence by syllable weight.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_DIR = os.path.join(ROOT, "audio", "vo")
EDIT_DIR = os.path.join(ROOT, "edit")
MODEL = "/opt/tools/kokoro/kokoro-v1.0.onnx"
VOICES = "/opt/tools/kokoro/voices-v1.0.bin"

VOICE = os.environ.get("POTATO_VOICE", "af_heart")
SPEED = float(os.environ.get("POTATO_SPEED", "1.12"))
PITCH_SEMITONES = float(os.environ.get("POTATO_PITCH", "2.5"))
SR = 48000
PART_LEN = 10.5  # seconds

# Each line: say = text sent to TTS, chunks = on-screen caption chunks
# ("*word*" = coral key word), pre = silence before the line (seconds).
SCRIPT = {
    1: {"start": 5.05, "lines": [
        {"say": "Wait!", "chunks": ["*WAIT!*"], "pre": 0.0},
        {"say": "Why do AI ads feel so", "chunks": ["Why do AI ads", "feel so"], "pre": 0.18},
        {"say": "empty?", "chunks": ["*EMPTY?*"], "pre": 0.30},
    ]},
    2: {"start": 0.25, "speed": 1.2, "lines": [
        {"say": "Christmas, twenty twenty-four.", "chunks": ["Christmas *2024*"], "pre": 0.0},
        {"say": "Coca-Cola remade its most famous ad with AI.",
         "chunks": ["Coca-Cola remade", "its most famous ad", "with *AI*"], "pre": 0.12},
        {"say": "People called it creepy.", "chunks": ["People called it", "*creepy.*"], "pre": 0.12},
        {"say": "Fake.", "chunks": ["*Fake.*"], "pre": 0.10},
        {"say": "Soulless.", "chunks": ["*Soulless.*"], "pre": 0.10},
        {"say": "Then came better AI.", "chunks": ["Then came", "better AI."], "pre": 0.18},
        {"say": "People still felt nothing.", "chunks": ["People still felt", "*nothing.*"], "pre": 0.30},
    ]},
    3: {"start": 0.25, "lines": [
        {"say": "Scientists found AI ads leave a weaker memory.",
         "chunks": ["Scientists found", "AI ads leave a", "*weaker memory.*"], "pre": 0.0},
        {"say": "Because ads work when they remind you of something real.",
         "chunks": ["Because ads work", "when they remind you", "of something *real.*"], "pre": 0.14},
        {"say": "So this Christmas, Coke went back to real people.",
         "chunks": ["So this Christmas,", "Coke went back", "to *real people.*"], "pre": 0.30},
    ]},
    4: {"start": 0.25, "lines": [
        {"say": "Cadbury used AI too, for thousands of local shops.",
         "chunks": ["Cadbury used AI too,", "for thousands of", "*local shops.*"], "pre": 0.0},
        {"say": "It won at Can.", "chunks": ["It won at *Cannes.*"], "pre": 0.10},
        {"say": "The difference?", "chunks": ["The difference?"], "pre": 0.14},
        {"say": "Coke replaced people.", "chunks": ["Coke *replaced*", "people."], "pre": 0.28},
        {"say": "Cadbury helped them.", "chunks": ["Cadbury *helped*", "them."], "pre": 0.10},
        {"say": "Coke or Cadbury: who got it right?",
         "chunks": ["Coke or Cadbury:", "who got it *right?*"], "pre": 0.28},
    ]},
}


def syllables(word):
    w = re.sub(r"[^a-z0-9]", "", word.lower())
    if w.isdigit():
        return 4  # "twenty twenty-four"
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def trim(a, thresh=0.01):
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        return a
    s = max(0, idx[0] - int(0.02 * SR))
    e = min(len(a), idx[-1] + int(0.06 * SR))
    return a[s:e]


def synth(k, text, speed=SPEED):
    a, sr = k.create(text, voice=VOICE, speed=speed, lang="en-us")
    tmp_in, tmp_out = "/tmp/_kin.wav", "/tmp/_kout.wav"
    sf.write(tmp_in, a, sr)
    ratio = 2 ** (PITCH_SEMITONES / 12)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_in, "-af",
                    f"aresample={SR},rubberband=pitch={ratio:.5f}:formant=shifted,"
                    f"highpass=f=90,acompressor=threshold=-18dB:ratio=3:attack=5:release=80",
                    "-ac", "1", "-ar", str(SR), tmp_out], check=True)
    b, _ = sf.read(tmp_out)
    return trim(b)


def main():
    os.makedirs(VO_DIR, exist_ok=True)
    k = Kokoro(MODEL, VOICES)
    timings = {"part_len": PART_LEN, "voice": VOICE, "parts": {}}
    for part, spec in SCRIPT.items():
        buf = np.zeros(int(PART_LEN * SR))
        t = spec["start"]
        lines_out = []
        for ln in spec["lines"]:
            t += ln["pre"]
            audio = synth(k, ln["say"], spec.get("speed", SPEED))
            dur = len(audio) / SR
            s = int(t * SR)
            if s + len(audio) > len(buf):
                print(f"!! part {part} overflows at '{ln['say']}' ({t+dur:.2f}s)", file=sys.stderr)
                buf = np.concatenate([buf, np.zeros(s + len(audio) - len(buf))])
            buf[s:s + len(audio)] += audio
            # caption chunk timing by syllable weight
            weights = [sum(syllables(w) for w in c.replace("*", "").split()) for c in ln["chunks"]]
            tot = sum(weights)
            ct, chunks = t, []
            for c, w in zip(ln["chunks"], weights):
                cd = dur * w / tot
                chunks.append({"text": c, "start": round(ct, 3), "end": round(ct + cd, 3)})
                ct += cd
            lines_out.append({"say": ln["say"], "start": round(t, 3), "end": round(t + dur, 3),
                              "chunks": chunks})
            t += dur
        peak = np.max(np.abs(buf))
        buf = buf / peak * 0.89  # ~ -1 dBFS peak
        path = os.path.join(VO_DIR, f"vo_part{part}.wav")
        sf.write(path, buf.astype(np.float32), SR, subtype="PCM_16")
        timings["parts"][str(part)] = {"lines": lines_out, "vo_end": round(t, 3),
                                       "length": round(len(buf) / SR, 3)}
        print(f"part {part}: voice ends at {t:.2f}s of {PART_LEN}s -> {path}")
    with open(os.path.join(EDIT_DIR, "timings.json"), "w") as f:
        json.dump(timings, f, indent=1)


if __name__ == "__main__":
    main()
