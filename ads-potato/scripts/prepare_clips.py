"""Cut the real ad footage to the TV-screen windows of each shot.

Each source segment is centre-cropped to 4:3 (the CRT screen), resampled to
30 fps and written to clips/<name>.mp4 (with its audio, used quietly under the
voice). Blender's TV screen starts playing it on the first frame of the shot.
Edit SEGMENTS to choose different moments of each ad."""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT, EDIT = (os.path.join(ROOT, d) for d in ("clips_src", "clips", "edit"))

# name -> (part, shot ids the TV is visible in, [(source file, start s, length s or None=fill)])
SEGMENTS = {
    "coke_ai_2024.mp4": (2, ["shot2a", "shot2b"], [
        ("coke_2024_secret_santa_ai.mp4", 37.3, 7.1),             # deer -> AI face on "creepy", until the flip
        ("coke_2025_holidays_are_coming_ai.mp4", 12.0, None)]),   # polar bears onwards, after "2025"
    "coke_2026_live_action.mp4": (3, ["shot3c"], [("coke_2026_joyful_sound.mp4", 5.5, None)]),
    "cadbury_srk_my_ad.mp4": (4, ["shot4b"], [("cadbury_not_just_a_cadbury_ad.mp4", 9.6, None)]),
}


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    manifest = {}
    for name, (part, shots, segs) in SEGMENTS.items():
        if only and name not in only:
            continue
        sh = [s for s in json.load(open(os.path.join(EDIT, f"shots_part{part}.json"))) if s["id"] in shots]
        f0, f1 = min(s["f0"] for s in sh), max(s["f1"] for s in sh)
        need = (f1 - f0 + 1) / 30 + 0.3
        missing = [s for s, _, _ in segs if not os.path.exists(os.path.join(SRC, s))]
        if missing:
            print(f"skip {name}: missing {missing}")
            continue
        parts, left = [], need
        for i, (src, st, ln) in enumerate(segs):
            ln = left if ln is None else min(ln, left)
            tmp = os.path.join(OUT, f"_seg{i}.mp4")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(st), "-t", f"{ln:.3f}", "-i", os.path.join(SRC, src),
                            "-vf", "crop=ih*4/3:ih,scale=1024:768,fps=30,setsar=1", "-af", "aresample=48000",
                            "-ac", "2", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", tmp], check=True)
            parts.append(tmp)
            left -= ln
        lst = os.path.join(OUT, "_list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(OUT, name)], check=True)
        for p in parts + [lst]:
            os.remove(p)
        manifest[name] = {"part": part, "start_frame": f0, "end_frame": f1,
                          "part_t0": round((f0 - 1) / 30, 3), "sources": segs}
        print(f"{name}: part {part} frames {f0}-{f1}")
    path = os.path.join(EDIT, "clips.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(manifest)
    json.dump(old, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
