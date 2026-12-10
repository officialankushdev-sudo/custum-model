"""Build captions from edit/timings.json:
  - ads_potato.srt        (plain SRT, for upload / accessibility)
  - edit/captions.ass     (burn-in: bold rounded sans, white, soft dark shadow,
                           key words in coral, small pop-in; sits at ~74% height,
                           clear of the bottom 20% Instagram UI zone)"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "edit", "timings.json")))
PL = T["part_len"]
CORAL_BGR = "&H004F5AF0&"  # #F05A4F
HOLD = 0.35


def events():
    ev = []
    for p in sorted(T["parts"], key=int):
        off = (int(p) - 1) * PL
        for ln in T["parts"][p]["lines"]:
            for c in ln["chunks"]:
                ev.append([off + c["start"], off + c["end"], c["text"]])
    for i, e in enumerate(ev):
        nxt = ev[i + 1][0] if i + 1 < len(ev) else e[1] + 1
        e[1] = min(e[1] + HOLD, nxt - 0.02)
        e[1] = max(e[1], e[0] + 0.45) if (i + 1 == len(ev) or nxt - e[0] > 0.47) else e[1]
    return ev


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def ass_time(t):
    cs = int(round(t * 100))
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


def main():
    ev = events()
    with open(os.path.join(ROOT, "ads_potato.srt"), "w") as f:
        for i, (a, b, txt) in enumerate(ev, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt.replace('*', '')}\n\n")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Rounded Mplus 1c ExtraBold,90,&H00FFFFFF,&H00FFFFFF,&H00241A12,&H78241A12,0,0,0,0,100,100,1,0,1,3.2,5,5,60,60,0

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for a, b, txt in ev:
        body = re.sub(r"\*([^*]+)\*", lambda m: "{\\c" + CORAL_BGR + "}" + m.group(1) + "{\\c&H00FFFFFF&}", txt)
        # soft shadow layer (blurred) + crisp text layer, both positioned at 74% height
        pos = "\\pos(540,1420)\\an5"
        pop = "\\fscx82\\fscy82\\t(0,90,\\fscx104\\fscy104)\\t(90,150,\\fscx100\\fscy100)"
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{{{pos}{pop}\\bord8\\blur7\\1a&HFF&\\3c&H241A12&\\3a&H60&\\shad0}}{txt.replace('*', '')}")
        lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{{{pos}{pop}}}{body}")
    with open(os.path.join(ROOT, "edit", "captions.ass"), "w") as f:
        f.write(head + "\n".join(lines) + "\n")
    print(f"{len(ev)} caption chunks")


if __name__ == "__main__":
    main()
