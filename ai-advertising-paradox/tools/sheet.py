import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(os.path.join(d, 't_*.jpg')), key=lambda f: float(os.path.basename(f)[2:-4]))
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
w, h = 360, 640
rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * (w + 6), rows * (h + 6)), (40, 40, 40))
for i, f in enumerate(fs):
    im = Image.open(f).resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 6), os.path.basename(f)[2:-4], fill=(255, 255, 0))
    S.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
S.save(out, quality=90)
