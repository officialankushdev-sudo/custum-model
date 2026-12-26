#!/usr/bin/env python3
"""Fixed-template product reel: 13 shots, 320 frames, 23.976 fps, 1080x1920.

  reel.py init    <folder>            make project.json and frames/
  reel.py prompts <folder>            validate project.json, write prompts.md
  reel.py build   <folder> [--draft]  write reel.mp4, contact-sheet.png, qc.json
  reel.py check   <folder>            re-run the checks on reel.mp4

Needs Python 3.9+, Pillow and ffmpeg/ffprobe.
"""
import argparse, json, subprocess, sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageStat
except ImportError:
    sys.exit("Pillow is missing. Run: pip install pillow")

T = json.loads((Path(__file__).resolve().parent.parent / "assets/template.json").read_text())
W, H, FPS, N, SHOTS = T["width"], T["height"], T["fps"], T["frames"], T["shots"]
DIS = T["dissolve"]
IDS = [s["id"] for s in SHOTS]
FPS_F = 24000 / 1001
STILL = {".png", ".jpg", ".jpeg", ".webp"}
CLIP = {".mp4", ".mov", ".webm", ".m4v"}

EMPTY = {
    "name": "", "hero_detail": "",
    "primary": {"name": "", "place": "", "lock": ""},
    "secondary": {"name": "", "place": "", "lock": ""},
    "display": "a black velvet display bust",
    "model": "", "outfit": "", "location": "",
    "music": None, "music_in": 0.0, "exposure_match": True,
    "shots": {i: {"panel": None, "action": None, "source": None, "crop": None, "in": 0.0} for i in IDS},
}


def die(msgs):
    sys.exit("STOPPED\n" + "\n".join(f"  - {m}" for m in ([msgs] if isinstance(msgs, str) else msgs)))


def load(folder):
    f = folder / "project.json"
    if not f.exists():
        die(f"{f} not found. Run init first.")
    p = json.loads(f.read_text())
    errs = [f"'{k}' is empty" for k in ("name", "hero_detail", "display", "model", "outfit", "location") if not p.get(k)]
    for k in ("primary", "secondary"):
        d = p.get(k)
        if k == "secondary" and not d:
            continue  # single-piece product
        d = d or {}
        errs += [f"'{k}.{x}' is empty" for x in ("name", "place", "lock") if not d.get(x)]
        if d.get("lock") and len(d["lock"].split()) < 25:
            errs.append(f"'{k}.lock' is too short: give shape, counts, colours, metal, setting and drops (25+ words)")
    errs += [f"unknown shot '{i}'" for i in p.get("shots", {}) if i not in IDS]
    if errs:
        die(errs)
    return p


def fill(shot, p):
    """Turn one template shot into final text for this product."""
    single = not p.get("secondary")
    pri, sec = p["primary"], p.get("secondary") or p["primary"]
    v = {"primary": pri["name"], "primary_place": pri["place"], "focus": sec["name"],
         "hero_detail": p["hero_detail"], "display": p["display"]}
    framing = shot["framing_single"] if single and "framing_single" in shot else shot["framing"]
    ov = p.get("shots", {}).get(shot["id"], {})
    pieces = "primary" if single else shot["pieces"]
    return {"framing": framing.format(**v), "action": (ov.get("action") or shot["action"]).format(**v),
            "camera": shot["camera"].format(**v),
            "locks": [d["lock"] for k, d in (("primary", pri), ("secondary", sec)) if pieces in (k, "both") and not (single and k == "secondary")],
            "panel": ov.get("panel")}


def tc(f):
    return f"{f / FPS_F:.2f}s"


def cmd_init(folder, _):
    (folder / "frames").mkdir(parents=True, exist_ok=True)
    f = folder / "project.json"
    if f.exists():
        die(f"{f} already exists; edit it instead")
    f.write_text(json.dumps(EMPTY, indent=2) + "\n")
    print(f"Created {f}. Fill it in, then run: prompts")


def cmd_prompts(folder, _):
    p = load(folder)
    out = [f"# {p['name']}: 13-shot reel prompts", "",
           "1080x1920, 23.976 fps, 320 frames (13.35 s). Make the image first, approve it, then animate that image.", "",
           "| Shot | Time | Frames | Role | Storyboard panel |", "|---|---|---|---|---|"]
    for s in SHOTS:
        pan = fill(s, p)["panel"]
        out.append(f"| {s['id']} | {tc(s['start'])} to {tc(s['end'])} | {s['end'] - s['start']} | {s['role']} | {pan if pan else 'template default'} |")
    for s in SHOTS:
        x = fill(s, p)
        img = [f"Framing: {x['framing']}", f"Action: {x['action']}"]
        if s["kind"] == "worn":
            img += [f"Model: {p['model']}", f"Outfit: {p['outfit']}", f"Location: {p['location']}"]
        img += ["Product, copy exactly from the reference photo: " + " ".join(x["locks"]), f"Look: {T['look']}"]
        refs = "product photo" + (" + approved S01 image" if s["kind"] == "worn" and s["id"] != "S01" else "")
        out += ["", f"## {s['id']} {s['role']}", "", f"References to attach: {refs}", "",
                "**Image prompt**", "", "```text", *img, "```", "", "**Motion prompt**", "", "```text",
                f"{x['action']} {x['camera']} Real-time speed, natural movement. The product keeps exactly the same shape, stone count and colour in every frame.",
                "```", "", "**Negative**", "", "```text", T["negative"], "```"]
    (folder / "prompts.md").write_text("\n".join(out) + "\n")
    print(f"Wrote {folder / 'prompts.md'}")


# ---------- rendering ----------
def span(s):
    """Frames a shot must supply, including its half of the dissolve."""
    a, b = s["start"], s["end"]
    if s["id"] == DIS["from"]:
        b = DIS["last"] + 1
    if s["id"] == DIS["to"]:
        a = DIS["first"]
    return a, b


def exposure(im, target, on):
    if not on:
        return None
    m = ImageStat.Stat(im.convert("L").resize((90, 160))).mean[0]
    if m < 1:
        return None
    g = max(0.90, min(1.10, target / m)) # small, so product colour stays true
    return [min(255, round(i * g)) if g <= 1 else round(255 * (1 - (1 - i / 255) ** g)) for i in range(256)] * 3


def still_frames(path, crop, move, n, warn, sid):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    iw, ih = im.size
    cx, cy, cw = crop or (0.5, 0.5, 1.0)
    bw = min(iw * cw, iw, ih * W / H)
    bh = bw * H / W
    x0 = min(max(cx * iw - bw / 2, 0), iw - bw)
    y0 = min(max(cy * ih - bh / 2, 0), ih - bh)
    if bw < 0.6 * W:
        warn.append(f"{sid}: source area is only {bw:.0f}px wide, it will look soft; use a bigger photo or wider crop")
    z, dx, dy = move["zoom"], move["dx"], move["dy"]
    ts = [i / max(1, n - 1) for i in range(n)]
    zoom = lambda t: 1 + z * t
    # largest window that never leaves the crop area
    k = min(0.5 / (max(abs(dx), abs(dy)) * abs(t - 0.5) + 0.5 / zoom(t)) for t in ts)
    f = min(1.0, 1.25 * W / (bw * k))
    base = im.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh)))
    if f < 1:
        base = base.resize((round(base.width * f), round(base.height * f)), Image.LANCZOS)
    w, h = base.size
    for t in ts:
        hw, hh = k * w / zoom(t) / 2, k * h / zoom(t) / 2
        mx, my = w / 2 - dx * (t - 0.5) * k * w, h / 2 - dy * (t - 0.5) * k * h
        yield base.transform((W, H), Image.EXTENT, (mx - hw, my - hh, mx + hw, my + hh), Image.BICUBIC)


def clip_frames(path, start, n):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path), "-an", "-frames:v", str(n), "-vf",
                        f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True)
    size = W * H * 3
    got = len(r.stdout) // size
    if got < n:
        die(f"{path.name}: only {got} frames after {start}s, need {n} ({n / FPS_F:.2f}s). Use a longer clip or an earlier 'in'. {r.stderr.decode()[-200:]}")
    for i in range(n):
        yield Image.frombytes("RGB", (W, H), r.stdout[i * size:(i + 1) * size])


def slate(s, n):
    im = Image.new("RGB", (W, H), (28, 28, 30))
    d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 - 60), f"{s['id']} MISSING", font=ImageFont.load_default(90), fill=(240, 200, 90), anchor="mm")
    d.text((W / 2, H / 2 + 50), s["role"], font=ImageFont.load_default(44), fill=(220, 220, 220), anchor="mm")
    for _ in range(n):
        yield im


def sources(folder, p):
    found = {}
    for i in IDS:
        src = p["shots"].get(i, {}).get("source")
        if src:
            f = Path(src) if Path(src).is_absolute() else folder / src
            if not f.exists():
                die(f"{i}: source {f} not found")
            if f.suffix.lower() not in STILL | CLIP:
                die(f"{i}: {f.name} is not a supported image or video")
            found[i] = f
        else:
            hits = sorted(f for f in (folder / "frames").glob(f"{i}.*") if f.suffix.lower() in STILL | CLIP)
            hits.sort(key=lambda f: f.suffix.lower() not in CLIP)  # a clip beats a still
            if hits:
                found[i] = hits[0]
    return found


def cmd_build(folder, a):
    p = load(folder)
    src = sources(folder, p)
    missing = [i for i in IDS if i not in src]
    if missing and not a.draft:
        die(f"no image or clip for {', '.join(missing)}. Put them in {folder / 'frames'} (S04.png or S04.mp4), or use --draft")
    warn = []

    def shot(s):
        first, last = span(s)
        n, o = last - first, p["shots"].get(s["id"], {})
        f = src.get(s["id"])
        if f is None:
            yield from slate(s, n)
            return
        if f.suffix.lower() in CLIP:
            if o.get("crop"):
                warn.append(f"{s['id']}: 'crop' is ignored for clips")
            it = clip_frames(f, o.get("in") or 0, n)
        else:
            it = still_frames(f, o.get("crop"), s["still"], n, warn, s["id"])
        lut = "unset"
        for im in it:
            if lut == "unset":
                lut = exposure(im, s["luma"], p.get("exposure_match", True))
            yield im.point(lut) if lut else im

    out = folder / "reel.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-"]
    dur = N / FPS_F
    if p.get("music"):
        m = Path(p["music"]) if Path(p["music"]).is_absolute() else folder / p["music"]
        if not m.exists():
            die(f"music file {m} not found")
        cmd += ["-ss", str(p.get("music_in") or 0), "-i", str(m), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:{dur:.4f},afade=t=out:st={dur - 0.15:.3f}:d=0.15"]
    else:
        cmd += ["-f", "lavfi", "-t", f"{dur:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += ["-map", "0:v", "-map", "1:a", "-frames:v", str(N), "-vf", "scale=out_color_matrix=bt709:out_range=tv",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-map_metadata", "-1", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    held = {}
    try:
        for s in SHOTS:
            first, _ = span(s)
            for i, im in enumerate(shot(s), first):
                if DIS["first"] <= i <= DIS["last"]:
                    if s["id"] == DIS["from"]:
                        held[i] = im
                        continue
                    t = (i - DIS["first"] + 1) / (DIS["last"] - DIS["first"] + 2)
                    im = Image.blend(held.pop(i), im, t * t * (3 - 2 * t))
                enc.stdin.write(im.tobytes())
        enc.stdin.close()
    except BrokenPipeError:
        pass
    if enc.wait():
        die("ffmpeg could not write reel.mp4 (see the message above)")
    check(folder, p, src, missing, warn)


def check(folder, p, src, missing, warn):
    out = folder / "reel.mp4"
    if not out.exists():
        die(f"{out} not found. Run build first.")
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate,nb_read_frames", "-of", "json", str(out)], capture_output=True, check=True).stdout)["streams"]
    v = next(s for s in q if s["codec_type"] == "video")
    w, h = 270, 480
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-vf", f"scale={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    fr = [Image.frombytes("RGB", (w, h), raw[i:i + w * h * 3]) for i in range(0, len(raw), w * h * 3)]
    diff = [0.0] + [ImageStat.Stat(ImageChops.difference(a.convert("L"), b.convert("L"))).mean[0] for a, b in zip(fr, fr[1:])]
    weak = []
    for s in SHOTS[1:]:
        c = s["start"]
        if s["id"] not in missing and s["id"] != DIS["to"] and c < len(diff) and diff[c] < 3 * max(diff[c - 1], diff[min(c + 1, len(diff) - 1)], 1):
            weak.append(f"{s['id']}: looks almost the same as the shot before it, so the cut will not be felt")
    checks = {"size_1080x1920": (v["width"], v["height"]) == (W, H), "fps_23.976": v["r_frame_rate"] == FPS,
              "frames_320": int(v["nb_read_frames"]) == N, "audio_track": any(s["codec_type"] == "audio" for s in q),
              "all_13_shots_supplied": not missing,
              "no_black_frames": all(ImageStat.Stat(f.convert("L")).stddev[0] > 1.5 for f in fr)}
    res = {"status": "DRAFT" if missing else ("PASS" if all(checks.values()) else "FAIL"), "checks": checks,
           "missing_shots": missing, "stills": [i for i in src if src[i].suffix.lower() in STILL],
           "clips": [i for i in src if src[i].suffix.lower() in CLIP], "music": bool(p.get("music")), "warnings": warn + weak}
    (folder / "qc.json").write_text(json.dumps(res, indent=2) + "\n")
    sheet = Image.new("RGB", (w * 7, (h + 26) * 2), "black")
    d = ImageDraw.Draw(sheet)
    for i, s in enumerate(SHOTS):
        x, y = i % 7 * w, i // 7 * (h + 26)
        a, b = s["start"], s["end"]
        mid = {DIS["from"]: (a + DIS["first"]) // 2, DIS["to"]: (DIS["last"] + b) // 2}.get(s["id"], (a + b) // 2)
        if mid < len(fr):
            sheet.paste(fr[mid], (x, y + 26))
        d.text((x + 6, y + 5), f"{s['id']}  {tc(a)}  {s['kind']}", font=ImageFont.load_default(15), fill="white")
    sheet.save(folder / "contact-sheet.png")
    print(json.dumps(res, indent=2))
    if res["status"] == "FAIL":
        sys.exit(1)


def cmd_check(folder, _):
    p = load(folder)
    src = sources(folder, p)
    check(folder, p, src, [i for i in IDS if i not in src], [])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["init", "prompts", "build", "check"])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--draft", action="store_true", help="fill missing shots with labelled slates")
    a = ap.parse_args()
    {"init": cmd_init, "prompts": cmd_prompts, "build": cmd_build, "check": cmd_check}[a.command](a.folder, a)
