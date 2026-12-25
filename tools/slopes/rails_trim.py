"""Runaway Express' trim sheet. Bands of 4 x 2 m, from the foot up: 0 riveted steel plate, 1 planks, 2 cut stone, 3 old timber, 4 slates, 5 plain painted steel, 6 snow, 7 pictures
(lit window, departures, chequer, arrows; a corner of plain lamp light). Alpha: own light. python tools/slopes/rails_trim.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parents[2]
SRC = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
im = SRC.copy()
k = im.width // 1024
W, H = 1024 * k, 256 * k
PX = W / 4.0  # pixels a metre
g = np.random.default_rng(5)
lin = lambda a: (np.asarray(a, float) / 255) ** 2.2
tex = lambda n, kind="Color": lin(Image.open(ROOT / f"output/tex/{n}/{n}_1K-JPG_{kind}.jpg").convert("RGB").resize((1024, 1024), Image.LANCZOS))
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
yy, xx = np.mgrid[0:H, 0:W].astype(float)


def put(band, rgb, alpha=0.0):
    a = np.clip(rgb, 0, 1) ** (1 / 2.2)
    q = np.dstack([a, np.broadcast_to(np.asarray(alpha, float), a.shape[:2])])
    im.paste(Image.fromarray((q * 255 + .5).astype("uint8"), "RGBA"), (0, im.height - H * (band + 1)))


def shade(h, k_=1.0):
    """Light from above and a little from the left on a height map in pixels; wraps sideways."""
    p = np.pad(h, ((1, 1), (0, 0)), "edge")
    dy = (p[2:] - p[:-2]) / 2
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    return np.clip(1 + k_ * (dy * .55 + dx * .28), .35, 1.7)


blur = lambda a, s: gaussian_filter(a, s, mode=("nearest", "wrap"))
wn = lambda s: (lambda q: (q - q.mean()) / q.std())(blur(g.normal(size=(H, W)), s))

# 0: plate. Laps every 1.33 m, rivets along every seam, an edge angle at foot and head, rust that runs down from the rivets
paint = tex("PaintedMetal004").mean(-1)[:H, :]
paint = .5 + (paint - paint.mean()) / (paint.std() + 1e-6) * .045
h = np.zeros((H, W))
rust = np.zeros((H, W))
for q in range(3):
    x = (q + .5) * W / 3
    d = xx - x
    h += 2.2 * smooth(-1.2, 1.2, d) * (d < W / 6) * smooth(W / 6, W / 6 - 70, d)
for y in (0, H - 30 * k):
    h[int(y):int(y) + 30 * k] += 3.0


def rivet(cx, cy, r=5.4 * k):
    d = np.hypot((xx - cx + W / 2) % W - W / 2, yy - cy)
    dome = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    global h, rust
    h = np.maximum(h, h * 0 + (h[int(np.clip(cy, 0, H - 1)), int(cx) % W] + dome * 4.6) * (d < r))
    run = np.exp(-((((xx - cx + W / 2) % W - W / 2) / (r * .62)) ** 2)) * (yy > cy) * np.exp(-(yy - cy) / (g.uniform(12, 60) * k)) * g.uniform(0, 1) ** 2
    rust = np.maximum(rust, np.maximum(run, np.exp(-((d - r) / (r * .35)) ** 2) * .5))


for q in range(3):
    for s in (-13, 13):
        for y in np.arange(52, 215, 23):
            rivet((q + .5) * W / 3 + s * k, y * k)
for x in np.arange(12, 1024, 32):
    rivet(x * k, 14 * k), rivet(x * k, (256 - 15) * k)
rust = np.clip(rust * .8 + smooth(1.0, 2.4, wn(9 * k)) * .7, 0, 1)
ao = np.clip(1 + (h - blur(h, 5 * k)) * .055, .6, 1.1)
c = paint[..., None] * np.array([1.0, 1.0, 1.0]) * 1.25
c = c * (1 - rust[..., None] * .8) + np.array([.30, .13, .055]) * rust[..., None] * .8
put(0, c * shade(h, .75)[..., None] * ao[..., None] * (1 + .05 * wn(2 * k))[..., None])

# 1: planks, less orange than the Village's
q = lin(np.asarray(SRC.crop((0, SRC.height - H * 2, W, SRC.height - H)))[..., :3])
gr = q.mean(-1, keepdims=True)
put(1, (gr + (q - gr) * .55) * np.array([1.05, 1.0, .98]))

# 2: cut stone in four courses, each face left rough and tooled at the margin
rk = tex("Rock058")
rk2 = tex("Rock063")
hh = np.zeros((H, W))
col = np.zeros((H, W, 3))
gap = np.zeros((H, W))
stones = []  # where each stone lies: u0, u1 (of the sheet), v0, v1 (of the band, from its foot)
hr = blur(g.normal(size=(H, W)), 5 * k) * 14 + blur(g.normal(size=(H, W)), 12 * k) * 34 + blur(g.normal(size=(H, W)), 2 * k) * 3.0
for c_ in range(4):
    y0, y1 = c_ * H / 4, (c_ + 1) * H / 4
    cuts = np.sort((np.arange(5) + g.uniform(-.17, .17, 5) + (.5 if c_ % 2 else 0)) * W / 5) % W
    cuts = np.sort(cuts)
    for a, b in zip(cuts, np.append(cuts[1:], cuts[0] + W)):
        u = (xx - a) % W
        wide = b - a
        if b <= W:
            stones.append([round(float(q), 5) for q in (a / W, b / W, 1 - y1 / H, 1 - y0 / H)])
        inn = (u < wide) & (yy >= y0) & (yy < y1)
        e = np.minimum(np.minimum(u, wide - u), np.minimum(yy - y0, y1 - yy))
        body = smooth(1.2 * k, 4.5 * k, e)
        bulge = smooth(5 * k, 15 * k, e) * 3.4
        ox, oy = g.integers(0, 1024, 2)
        t = np.roll(rk if g.random() < .6 else rk2, (ox, oy), (0, 1))[:H, :]
        t = t.mean(-1)
        t = .5 + (t - t.mean()) / (t.std() + 1e-6) * .10
        tone = np.array([.335, .300, .262]) * g.uniform(.80, 1.18) * (1 + np.array([.05, 0, -.06]) * g.normal())
        hh = np.where(inn, body * 3.2 + bulge + hr * smooth(5 * k, 14 * k, e) * .42, hh)
        col = np.where(inn[..., None], tone * (t[..., None] * 1.5 + .28), col)
        gap = np.where(inn, 1 - body, gap)
(ROOT / "tools/slopes/rails_stones.json").write_text(json.dumps(stones))
soot = np.clip(.5 + .22 * wn(26 * k), 0, 1)
col = col * (.80 + .32 * soot[..., None])
col = col * (1 - gap[..., None]) + np.array([.135, .125, .125]) * gap[..., None]
ledge = np.zeros((H, W))  # snow that caught on some of the beds
for c_ in range(1, 4):
    y = c_ * H / 4
    ledge = np.maximum(ledge, smooth(.4, 1.3, wn(18 * k)) * np.exp(-((yy - y + 1.5 * k) / (2.6 * k)) ** 2))
ao = np.clip(1 + (hh - blur(hh, 6 * k)) * .05, .5, 1.12)
col = col * shade(hh, .42)[..., None] * ao[..., None]
put(2, col * (1 - ledge[..., None]) + np.array([.80, .84, .92]) * ledge[..., None])

# 3: old timber: long grain, cracks, two boards to the band
w = tex("Planks037A").mean(-1)
row = np.linspace(0, 1023, H)
w = map_coordinates(w, np.meshgrid(row, np.linspace(0, 1023, W), indexing="ij"), order=1)
grain = blur(g.normal(size=(H, W)), (.8 * k, 60 * k))
grain = grain / grain.std()
crack = smooth(1.7, 2.6, blur(g.normal(size=(H, W)), (1.1 * k, 90 * k)) / blur(g.normal(size=(H, W)), (1.1 * k, 90 * k)).std())
w = .5 + (w - w.mean()) / (w.std() + 1e-6) * .07 + grain * .075
edge = np.minimum(yy % (H / 2), H / 2 - yy % (H / 2))
t = np.array([.36, .275, .215]) * (w[..., None] * 1.55 + .18) * (.62 + .38 * smooth(0, 5 * k, edge))[..., None] * (1 - .72 * crack[..., None])
bolt = np.zeros((H, W))
put(3, t)

# 5: plain steel under paint: light, so that a tint can say what colour
s = tex("PaintedMetal004").mean(-1)[300:300 + H, :]
s = .62 + (s - s.mean()) / (s.std() + 1e-6) * .035
wear = smooth(1.5, 2.6, wn(4 * k)) * .5
c = s[..., None] * np.ones(3) * (1 + .035 * wn(20 * k))[..., None]
put(5, c * (1 - wear[..., None]) + np.array([.30, .17, .10]) * wear[..., None])

# 7: the departure board in place of the second picture
b = Image.new("RGBA", (256 * k, 256 * k), (16, 17, 20, 0))
d = ImageDraw.Draw(b)
F = lambda s: ImageFont.truetype(str(ROOT / "Assets/ThirdParty/Anton/Anton.ttf"), s * k)
d.rectangle((0, 0, 256 * k, 46 * k), fill=(150, 26, 18, 90))
d.text((128 * k, 23 * k), "DEPARTURES", font=F(31), fill=(255, 244, 220, 255), anchor="mm")
for i, (t, n, late) in enumerate((("10:04", "BLACK ABYSS", 0), ("10:12", "WHITEOUT CITY", 0), ("10:20", "EMBER BOWL", 1), ("10:27", "VILLAGE RUN", 0), ("NOW", "DOWNHILL", 0))):
    y = (68 + i * 36) * k
    d.rectangle((8 * k, y - 15 * k, 248 * k, y + 15 * k), fill=(26, 27, 32, 0))
    d.text((14 * k, y), t, font=F(22), fill=(255, 196, 60, 230), anchor="lm")
    d.text((88 * k, y), n, font=F(22), fill=(255, 92, 60, 230) if late else (255, 232, 180, 230), anchor="lm")
d.rectangle((0, 238 * k, 20 * k, 256 * k), fill=(255, 240, 214, 255))
im.paste(b, (256 * k, 0))
im.save(ROOT / "Assets/Alpspace/Rails/Trim.png")
im.convert("RGB").save(ROOT / "output/rails/trim.jpg", quality=90)
