"""Generate 2D texture assets: paper grain, pencil hatching, TV placeholder
screens and the sketch-style family photo. All procedural, no external art."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
F = os.path.join(A, "fonts")
rng = np.random.default_rng(7)
random.seed(7)


def blur_noise(h, w, sigma):
    img = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(sigma)), dtype=np.float32) / 255.0


def paper_grain():
    h, w = 1920, 1080
    g = 0.55 * blur_noise(h, w, 0.7) + 0.30 * blur_noise(h, w, 2.5) + 0.15 * blur_noise(h, w, 9)
    # fibres: short random strokes
    fib = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(fib)
    for _ in range(9000):
        x, y = random.uniform(0, w), random.uniform(0, h)
        a = random.uniform(0, math.pi)
        L = random.uniform(4, 16)
        c = random.choice([112, 118, 138, 144])
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=c, width=1)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0
    g = (g - g.mean()) / g.std()
    v = 0.5 + 0.10 * g + (fib - 0.5) * 0.9
    Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).save(os.path.join(A, "paper_grain.png"))


def hatch():
    """White paper with dark diagonal pencil strokes (multiply layer)."""
    h, w = 1920, 1080
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    spacing = 9
    for k in range(-h, w + h, spacing):
        x0 = k + random.uniform(-2, 2)
        y = -10
        # broken pencil stroke along a 55-degree diagonal
        while y < h + 10:
            seg = random.uniform(60, 240)
            gap = random.uniform(0, 26)
            ang = math.radians(55 + random.uniform(-2.5, 2.5))
            x1, y1 = x0 + (y) / math.tan(ang), y
            x2, y2 = x0 + (y + seg) / math.tan(ang), y + seg
            c = random.randint(40, 120)
            d.line([(x1, y1), (x2, y2)], fill=c, width=random.choice([1, 1, 2]))
            y += seg + gap
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    im.save(os.path.join(A, "hatch.png"))


def tv_placeholder(name, label, sub, w=1200, h=900):
    im = Image.new("RGB", (w, h), (34, 38, 46))
    d = ImageDraw.Draw(im)
    # diagonal "placeholder" stripes
    for k in range(-h, w, 60):
        d.line([(k, h), (k + h, 0)], fill=(44, 49, 58), width=22)
    # scanlines
    for y in range(0, h, 6):
        d.line([(0, y), (w, y)], fill=(28, 31, 38), width=2)
    fb = ImageFont.truetype(os.path.join(F, "MPLUSRounded1c-Black.ttf"), 92)
    fs = ImageFont.truetype(os.path.join(F, "MPLUSRounded1c-ExtraBold.ttf"), 46)
    # dashed frame
    m = 40
    for x in range(m, w - m, 40):
        d.line([(x, m), (x + 22, m)], fill=(240, 90, 79), width=6)
        d.line([(x, h - m), (x + 22, h - m)], fill=(240, 90, 79), width=6)
    for y in range(m, h - m, 40):
        d.line([(m, y), (m, y + 22)], fill=(240, 90, 79), width=6)
        d.line([(w - m, y), (w - m, y + 22)], fill=(240, 90, 79), width=6)
    # play icon
    cx, cy = w // 2, int(h * 0.30)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], outline=(245, 192, 74), width=10)
    d.polygon([(cx - 22, cy - 38), (cx - 22, cy + 38), (cx + 40, cy)], fill=(245, 192, 74))
    lines = label.split("\n")
    y = int(h * 0.47)
    for ln in lines:
        tw = d.textlength(ln, font=fb)
        d.text(((w - tw) / 2, y), ln, font=fb, fill=(255, 255, 255))
        y += 110
    tw = d.textlength(sub, font=fs)
    d.text(((w - tw) / 2, y + 14), sub, font=fs, fill=(158, 211, 240))
    im.save(os.path.join(A, name))


def family_photo():
    """Warm sepia, hand-sketched family around a dinner table (generic figures)."""
    w, h = 900, 680
    im = Image.new("RGB", (w, h), (247, 226, 188))
    d = ImageDraw.Draw(im)

    def wob(pts, width=5, fill=(92, 62, 40)):
        for k in range(2):
            jp = [(x + random.uniform(-2.2, 2.2), y + random.uniform(-2.2, 2.2)) for x, y in pts]
            d.line(jp, fill=fill, width=width - 2 * k, joint="curve")

    def circle(cx, cy, r, n=40):
        return [(cx + r * math.cos(2 * math.pi * i / n) * random.uniform(0.97, 1.03),
                 cy + r * math.sin(2 * math.pi * i / n) * random.uniform(0.97, 1.03)) for i in range(n + 1)]

    # warm lamp glow
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse([w * 0.25, -h * 0.25, w * 0.75, h * 0.45], fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    im = Image.composite(Image.new("RGB", (w, h), (255, 205, 120)), im, glow)
    d = ImageDraw.Draw(im)
    # hanging lamp
    wob([(w / 2, 0), (w / 2, 120)], 4)
    wob([(w / 2 - 70, 170), (w / 2 - 40, 120), (w / 2 + 40, 120), (w / 2 + 70, 170), (w / 2 - 70, 170)], 5)
    # people: (x, head y, head r, body width, colour)
    people = [(170, 300, 46, 120, (240, 90, 79)), (330, 270, 52, 140, (158, 211, 240)),
              (560, 275, 50, 140, (245, 192, 74)), (735, 320, 38, 100, (124, 190, 120))]
    for x, hy, r, bw, col in people:
        body = [(x - bw / 2, 520), (x - bw / 2 + 10, hy + r + 40), (x, hy + r + 18),
                (x + bw / 2 - 10, hy + r + 40), (x + bw / 2, 520)]
        d.polygon(body, fill=tuple(int(c * 0.85 + 30) for c in col))
        wob(body + [body[0]], 5)
        d.ellipse([x - r, hy - r, x + r, hy + r], fill=(236, 190, 150))
        wob(circle(x, hy, r), 5)
        # closed happy eyes + smile
        wob([(x - r * 0.45, hy - 4), (x - r * 0.3, hy - 10), (x - r * 0.15, hy - 4)], 4)
        wob([(x + r * 0.15, hy - 4), (x + r * 0.3, hy - 10), (x + r * 0.45, hy - 4)], 4)
        wob([(x - r * 0.35, hy + r * 0.3), (x, hy + r * 0.52), (x + r * 0.35, hy + r * 0.3)], 4)
    # table
    table = [(40, 500), (860, 500), (900, 600), (0, 600)]
    d.polygon(table, fill=(196, 132, 82))
    wob(table + [table[0]], 6)
    wob([(90, 600), (90, 680)], 6)
    wob([(810, 600), (810, 680)], 6)
    # dishes
    for cx in (210, 380, 520, 700):
        d.ellipse([cx - 55, 520, cx + 55, 552], fill=(255, 250, 236))
        wob(circle(cx, 536, 55, 30)[:], 3)
    d.ellipse([400, 470, 500, 530], fill=(240, 90, 79))  # centre dish
    wob(circle(450, 500, 50, 30), 4)
    # sepia + grain + vignette
    arr = np.asarray(im, dtype=np.float32) / 255
    arr = arr * 0.85 + np.array([0.12, 0.08, 0.02])
    gy, gx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.35 * (((gx - w / 2) / (w / 2)) ** 2 + ((gy - h / 2) / (h / 2)) ** 2)
    arr *= vig[..., None]
    arr += (rng.random((h, w, 1)) - 0.5) * 0.05
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(os.path.join(A, "family_photo.png"))


if __name__ == "__main__":
    paper_grain()
    hatch()
    tv_placeholder("tv_coke_2024.png", "COKE AI AD\n2024 CLIP", "PLACEHOLDER - drop real clip here")
    tv_placeholder("tv_coke_2026.png", "COKE 2026\nLIVE-ACTION CLIP", "PLACEHOLDER - drop real clip here")
    tv_placeholder("tv_cadbury.png", "CADBURY\nSRK-MY-AD CLIP", "PLACEHOLDER - drop real clip here")
    family_photo()
    print("assets done")
