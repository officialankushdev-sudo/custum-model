"""Extract each excerpt in clips.json as a 30 fps JPEG sequence (full size + small grid thumbnails)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, "tools", "clips.json")))


def run(cid):
    c = cfg["clips"][cid]
    src = os.path.join(ROOT, cfg["sources"][c["src"]]["file"])
    crop = cfg["sources"][c["src"]].get("crop")
    pre = f"crop={crop}," if crop else ""
    for kind, vf in (("full", pre + "fps=30,scale=1280:-2:flags=lanczos"), ("thumb", pre + "fps=30,scale=384:-2:flags=lanczos")):
        out = os.path.join(ROOT, "render", "frames", kind, cid)
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out): os.remove(os.path.join(out, f))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["in"]), "-i", src, "-t", str(c["dur"]),
                        "-vf", vf, "-q:v", "2" if kind == "full" else "4", "-start_number", "0",
                        os.path.join(out, "%04d.jpg")], check=True)
    n = len(os.listdir(os.path.join(ROOT, "render", "frames", "full", cid)))
    return cid, n


with ThreadPoolExecutor(4) as ex:
    counts = dict(ex.map(run, sys.argv[1:] or list(cfg["clips"])))
cp = os.path.join(ROOT, "render", "frames", "counts.json")
if os.path.exists(cp): counts = {**json.load(open(cp)), **counts}
json.dump(counts, open(os.path.join(ROOT, "render", "frames", "counts.json"), "w"), indent=1)
print(counts)
