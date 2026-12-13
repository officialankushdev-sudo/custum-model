"""Builds narration captions from the word timings: burned-in ASS (kinetic word reveal) and a full SRT."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFF = 0.15
words = json.load(open(os.path.join(ROOT, 'docs/narration_words.json')))
merged = []
for w in words:
    if w['w'].startswith('-') and merged:
        merged[-1] = {'w': merged[-1]['w'] + w['w'], 's': merged[-1]['s'], 'e': w['e']}
    else:
        merged.append(dict(w))

# (display text with "|" line breaks, burned-in?) — display text follows the recording, in British spelling
CHUNKS = [
    ("I've analysed AI-generated ads|from two brands", True),
    ("and found something unusual|that every brand should know.", True),
    ("The first brand is Coca-Cola.", True),
    ("They tried twice,|and guess what?", True),
    ("Both ads faced criticism.", True),
    ("But why?", False),
    ("Just because of AI slop?", False),
    ("No, there was something|more to it.", True),
    ("There was another brand that also|used AI to create an ad,", True),
    ("but it was extremely successful.", True),
    ("That brand was Cadbury.", True),
    ("They created personalised ads|featuring Shah Rukh Khan", True),
    ("for local kirana stores,", True),
    ("and people loved it.", True),
    ("But wait, wasn't this|also made using AI?", True),
    ("So, what was the difference?", False),
    ("Coca-Cola tried to recreate an emotion|that people already connected with,", True),
    ("but people saw it as|a way of cutting costs.", True),
    ("At the same time,|Cadbury used AI", True),
    ("to do something that would have been|nearly impossible without it.", True),
    ("And that's the difference.", True),
    ("Don't use AI to replace|what people love.", False),
    ("Use AI to create something|that wasn't possible before.", False),
]
KEY = re.compile(r"^(ai\b|ai-|criticism|difference|emotion|personalis|replace|create|nostalgia)", re.I)
IV, GOLD = '&HE7EFF2&', '&H6AB6D8&'

i = 0
events = []
for text, burn in CHUNKS:
    toks = text.replace('|', ' | ').split()
    n = sum(1 for t in toks if t != '|')
    ws = merged[i:i + n]
    assert len(ws) == n, text
    for t, w in zip([t for t in toks if t != '|'], ws):
        a, b = re.sub(r'\W', '', t).lower(), re.sub(r'\W', '', w['w']).lower()
        assert a[:3] == b[:3] or (a, b) in {('analysed', 'analyzed'), ('personalised', 'personalized')}, (t, w['w'])
    i += n
    events.append({'text': text, 'toks': toks, 'ws': ws, 'burn': burn, 's': ws[0]['s'] + OFF, 'e': ws[-1]['e'] + OFF})
assert i == len(merged), (i, len(merged))
for k, ev in enumerate(events):
    nxt = events[k + 1]['s'] if k + 1 < len(events) else ev['e'] + 1.5
    ev['end'] = min(ev['e'] + 0.45, nxt - 0.03)
    ev['start'] = ev['s'] - 0.05


def ts_srt(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def ts_ass(t):
    cs = int(round(t * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


os.makedirs(os.path.join(ROOT, 'deliverables'), exist_ok=True)
with open(os.path.join(ROOT, 'deliverables/the_ai_advertising_paradox.srt'), 'w') as f:
    for k, ev in enumerate(events, 1):
        f.write(f"{k}\n{ts_srt(ev['start'])} --> {ts_srt(ev['end'])}\n{ev['text'].replace('|', chr(10))}\n\n")

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter SemiBold,58,&H00E7EFF2,&H00E7EFF2,&H70100E0C,&H90000000,0,0,0,0,100,100,0,0,1,3.2,2,2,90,90,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for ev in events:
    if not ev['burn']:
        continue
    parts, wi = [], 0
    for t in ev['toks']:
        if t == '|':
            parts.append('\\N'); continue
        w = ev['ws'][wi]; wi += 1
        t0 = max(0, int((w['s'] + OFF - ev['start']) * 1000) - 40)
        col = GOLD if KEY.match(t) else IV
        parts.append(f"{{\\alpha&HFF&\\1c{col}\\t({t0},{t0 + 140},\\alpha&H00&)}}{t} ")
    fade = "{\\fad(0,140)\\pos(540,1500)}"
    lines.append(f"Dialogue: 0,{ts_ass(ev['start'])},{ts_ass(ev['end'])},Cap,,0,0,0,,{fade}{''.join(parts).replace(' \\N', '\\N').strip()}")
open(os.path.join(ROOT, 'render/captions.ass'), 'w').write(head + '\n'.join(lines) + '\n')
print(f"{len(events)} caption events, {len(lines)} burned in")
