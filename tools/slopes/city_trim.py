"""The buried city's own pictures, painted here from nothing: the trim sheet (on top of the Village's: sheet metal, concrete, painted metal, a billboard, a clock), Walls.png (four house
walls in one picture: r brick, g cut stone, b cast concrete, a metal panels) and Pictures.png (the rooms of whiteout_city_rooms.py over the signs of invented shops). python tools/slopes/city_trim.py"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
g = np.random.default_rng(5)


def grain(w, h, soft, s):
    return np.asarray(Image.fromarray((g.random((max(2, h // soft), max(2, w // soft))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 * s - s / 2


def put(px, lit, x, y):
    im.paste(Image.fromarray(np.dstack([np.clip(px, 0, 255), np.clip(lit, 0, 255)]).astype(np.uint8), "RGBA"), (x, y))


W = 1024
strip = lambda n: 2048 - 256 * (n + 1)
yy, xx = np.mgrid[0:256, 0:W].astype(float)


def wrap(w, h, soft, s):
    """Grain that repeats along u."""
    a = grain(w, h, soft, s)
    k = np.clip((np.arange(w) - (w - 128)) / 128, 0, 1)[None]
    return a * (1 - k) + np.concatenate([a[:, :0], a[:, 128:0:-1]], 1).repeat(1, 1)[:, np.clip(np.arange(w) - (w - 128), 0, 127)] * k


# 0: corrugated sheet, for shutters, containers and the boxes on roofs
r = .5 + .5 * np.cos(yy * 2 * np.pi / 16)
c = 150 + 74 * r ** .7 - 46 * (np.cos(yy * 2 * np.pi / 16 + 1.1) > .86) + wrap(W, 256, 30, 30) + wrap(W, 256, 3, 10)
streak = np.asarray(Image.fromarray((g.random((1, 200)) ** 3 * 255).astype(np.uint8)).resize((W, 256), Image.BICUBIC), float) / 255
c = c * (1 - .28 * streak * (yy / 256))
put(np.dstack([c, c * .985, c * .97]), np.zeros((256, W)), 0, strip(0))
# 4: concrete, cast in boards, with its tie holes and water stains
c = 186 + wrap(W, 256, 60, 16) + wrap(W, 256, 14, 9) + wrap(W, 256, 1, 9)
for x in range(0, W, 256):
    c[:, x:x + 3] *= .74
for y in (0, 128):
    c[y:y + 3] *= .76
for x in range(64, W, 128):
    for y in (32, 96, 160, 224):
        d = np.hypot(xx - x, yy - y)
        c *= 1 - .22 * np.clip(3 - d, 0, 1)
# 1: glazed tiles, sixteen across four metres
put(np.dstack([c * .985, c * .995, c]), np.zeros((256, W)), 0, strip(4))
tn = g.normal(0, 7, (8, 32)).repeat(32, 0).repeat(32, 1)
ex, ey = np.minimum(xx % 32, 31 - xx % 32), np.minimum(yy % 32, 31 - yy % 32)
c = 222 + tn + 10 * np.clip(1 - np.abs(ey - 5) / 3, 0, 1) * (yy % 32 < 16) + wrap(W, 256, 40, 8)
c = np.where(np.minimum(ex, ey) < 1.5, 128, c)
put(np.dstack([c * .98, c, c]), np.zeros((256, W)), 0, strip(1))
# 5: painted metal: smooth, lighter towards its edges, a few chips
c = 214 + wrap(W, 256, 60, 16) + wrap(W, 256, 4, 8) + 14 * np.clip(1 - np.minimum(yy, 255 - yy) / 20, 0, 1)
for _ in range(9):
    x, y, q = g.integers(0, W), g.integers(0, 256), g.uniform(2, 6)
    c -= 22 * np.clip(q - np.hypot((xx - x) * g.uniform(.4, 1), yy - y), 0, 1)
put(np.dstack([c, c, c]), np.zeros((256, W)), 0, strip(5))

S = 4
b = Image.new("RGB", (256 * S, 256 * S), (18, 30, 66))  # the billboard
d = ImageDraw.Draw(b)
for k in range(256 * S):
    t = k / (256 * S)
    d.line([(0, k), (256 * S, k)], fill=(int(24 + 230 * t ** 1.6), int(38 + 96 * t), int(104 - 10 * t)))
d.polygon([(0, 760), (180, 520), (300, 640), (520, 330), (700, 590), (830, 470), (1024, 700), (1024, 1024), (0, 1024)], fill=(236, 242, 252))
d.polygon([(520, 330), (560, 470), (610, 520), (560, 640), (700, 590)], fill=(150, 174, 214))
d.polygon([(180, 520), (200, 600), (250, 650), (300, 640)], fill=(150, 174, 214))
ink = (16, 16, 26)
d.line([(560, 250), (800, 190)], fill=(255, 70, 40), width=26)  # a rider in the air
for p in ([(640, 215), (610, 150), (660, 110), (640, 60)], [(740, 195), (690, 150), (660, 110)], [(640, 70), (560, 90), (520, 60)], [(645, 72), (720, 100), (770, 180)]):
    d.line(p, fill=ink, width=26, joint="curve")
d.ellipse([612, 8, 676, 72], fill=ink)
try:
    f1, f2 = ImageFont.truetype("bahnschrift.ttf", 176), ImageFont.truetype("bahnschrift.ttf", 74)
except OSError:
    f1 = f2 = ImageFont.load_default()
d.text((512, 846), "ALPSPACE", font=f1, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(210, 40, 30))
d.text((512, 962), "NO SCHOOL TODAY", font=f2, fill=ink, anchor="mm")
b = b.resize((256, 256), Image.LANCZOS)
put(np.asarray(b, float), np.full((256, 256), 96.0), 0, 0)
k = Image.new("RGB", (256 * S, 256 * S), (255, 226, 170))  # the clock; its corners are plain light, for lamps
d = ImageDraw.Draw(k)
d.ellipse([20, 20, 1004, 1004], fill=(34, 32, 38))
d.ellipse([64, 64, 960, 960], fill=(250, 238, 212))
for q in range(60):
    a = q * np.pi / 30
    r0 = 372 if q % 5 == 0 else 408
    d.line([(512 + np.sin(a) * r0, 512 - np.cos(a) * r0), (512 + np.sin(a) * 430, 512 - np.cos(a) * 430)], fill=ink, width=26 if q % 5 == 0 else 8)
for a, r, w in ((np.radians(238), 230, 40), (np.radians(276), 350, 24)):
    d.line([(512 - np.sin(a) * 60, 512 + np.cos(a) * 60), (512 + np.sin(a) * r, 512 - np.cos(a) * r)], fill=ink, width=w)
d.ellipse([478, 478, 546, 546], fill=(200, 40, 30))
k = k.resize((256, 256), Image.LANCZOS)
yy, xx = np.mgrid[0:256, 0:256]
r = np.hypot(xx - 127.5, yy - 127.5)
put(np.asarray(k, float), np.where(r > 124, 255.0, np.where(r < 112, 150.0, 0)), 256, 0)
(ROOT / "Assets/Alpspace/City").mkdir(exist_ok=True)
im.save(ROOT / "Assets/Alpspace/City/Trim.png")
im.convert("RGB").resize((512, 1024)).save(ROOT / "output/city/trim.jpg")

# ---- walls: 4 x 4 m, repeats both ways ------------------------------------
M = 1024
y, x = np.mgrid[0:M, 0:M].astype(float)


def tile(soft, seed, s=1.0):
    """Noise that repeats: -1 to 1."""
    n = max(2, M // soft)
    a = np.random.default_rng(seed).random((n, n))
    a = np.asarray(Image.fromarray((np.pad(a, 2, "wrap") * 255).astype(np.uint8)).resize(((n + 4) * M // n,) * 2, Image.BICUBIC), float)
    o = 2 * M // n
    return (a[o:o + M, o:o + M] / 127.5 - 1) * s


def blocks(rows, per, joint, seed, spread, bevel):
    """Courses of blocks, every other one shifted by half: brightness 0 to 1."""
    h, w = M / rows, M / per
    row = np.floor(y / h)
    sx = (x + (row % 2) * w / 2) % M
    col = np.floor(sx / w)
    own = np.random.default_rng(seed).random((rows, per))[row.astype(int) % rows, col.astype(int) % per]
    dx, dy = np.minimum(sx % w, w - sx % w), np.minimum(y % h, h - y % h)
    e = np.minimum(dx, dy)
    face = np.clip((e - joint) / max(bevel, .5), 0, 1)
    lit = .10 * (np.clip(1 - (y % h - joint) / (bevel * 2 + 1), 0, 1) - np.clip(1 - (h - y % h - joint) / (bevel * 2 + 1), 0, 1))
    return np.where(e < joint, .60, .5 + (own - .5) * spread + lit) * (.72 + .28 * face), own


b1, own = blocks(52, 16, 1.6, 1, .22, 1.5)
brick = b1 + tile(3, 2, .035) + tile(60, 3, .05)
b2, own = blocks(8, 4, 3, 4, .12, 7)
ashlar = b2 + tile(4, 5, .04) + tile(24, 6, .05) + tile(110, 7, .05)
cast = .52 + tile(2, 8, .025) + tile(14, 9, .045) + tile(90, 10, .07)
for k in range(0, M, 256):
    cast[:, k:k + 3] *= .72
    cast[k:k + 3] *= .72
panel = .56 + tile(3, 11, .012) + tile(100, 12, .035)
for k in range(0, M, 128):
    panel[:, k:k + 2] *= .6
    panel[:, k + 2:k + 5] += .05
for k in range(0, M, 256):
    panel[k:k + 3] *= .6
walls_ = np.dstack([brick, ashlar, cast, panel])
Image.fromarray((np.clip(walls_, 0, 1) * 255).astype(np.uint8), "RGBA").save(ROOT / "Assets/Alpspace/City/Walls.png")
Image.fromarray(np.concatenate([(np.clip(walls_[:512, :512, k], 0, 1) * 255).astype(np.uint8) for k in range(4)], 1)).save(ROOT / "output/city/walls.jpg")

# ---- pictures: rooms above, signs below ------------------------------------
P = Image.new("RGB", (2048, 2048), (20, 22, 28))
for k in range(8):
    P.paste(Image.open(ROOT / f"output/city/rooms/{k}.png").convert("RGB"), ((k % 4) * 512, (k // 4) * 512))
Q = 2  # drawn twice as large
font = lambda n, s: ImageFont.truetype(n + ".ttf", int(s * Q))


def sheet(w, h, top, low=None):
    a, b_ = np.array(top, float), np.array(low or top, float)
    t = np.linspace(0, 1, h * Q)[:, None, None]
    return Image.fromarray(np.broadcast_to(a * (1 - t) + b_ * t, (h * Q, w * Q, 3)).astype(np.uint8).copy())


def words(d, at, s, f, size, fill, edge=None, wide=0, anchor="mm", space=0):
    d.text((at[0] * Q, at[1] * Q), s, font=font(f, size), fill=fill, anchor=anchor, stroke_width=int(wide * Q), stroke_fill=edge)


def poly(d, pts, fill):
    d.polygon([(a * Q, b_ * Q) for a, b_ in pts], fill=fill)


def ring(d, x, y, r, fill, w=None):
    d.ellipse([(x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q], fill=None if w else fill, outline=fill if w else None, width=int((w or 0) * Q))


def peak(d, pts, snow, dark):
    """A mountain with a lit and a shaded side."""
    poly(d, pts, snow)


def paste(i, x, y, w, h):
    P.paste(i.resize((w, h), Image.LANCZOS), (x, 1024 + y))


# six billboards, 2 : 1
i = sheet(640, 320, (255, 120, 40), (255, 205, 90)); d = ImageDraw.Draw(i)  # soup
ring(d, 478, 190, 140, (255, 232, 170)); poly(d, [(330, 190), (610, 190), (580, 270), (530, 305), (410, 305), (360, 270)], (190, 30, 40)); d.ellipse([330 * Q, 165 * Q, 610 * Q, 215 * Q], fill=(235, 236, 240)); d.ellipse([348 * Q, 171 * Q, 592 * Q, 209 * Q], fill=(226, 110, 30))
for k in range(3):
    pts = [(410 + k * 60 + 10 * np.sin(t * 6 + k), 160 - t * 90) for t in np.linspace(0, 1, 20)]
    d.line([(a * Q, b_ * Q) for a, b_ in pts], fill=(255, 255, 255), width=9 * Q, joint="curve")
words(d, (160, 110), "BROTHY", "impact", 88, (255, 255, 255), (150, 20, 30), 6); words(d, (165, 200), "HOT SOUP", "ariblk", 44, (150, 20, 30)); words(d, (165, 252), "thaws anybody", "segoescb", 32, (110, 20, 30))
paste(i, 0, 0, 640, 320)
i = sheet(640, 320, (20, 26, 74), (70, 40, 120)); d = ImageDraw.Draw(i)  # radio
for r in range(5):
    ring(d, 110, 170, 40 + r * 34, (255, 90 + r * 20, 120 - r * 12), 9)
poly(d, [(102, 170), (118, 170), (140, 320), (80, 320)], (240, 240, 250)); ring(d, 110, 168, 24, (255, 236, 90))
words(d, (452, 105), "RADIO ZOOP", "impact", 74, (255, 236, 90)); words(d, (452, 195), "88.8 above the snow", "bahnschrift", 34, (255, 255, 255)); words(d, (452, 250), "all day, all night, all white", "bahnschrift", 24, (190, 180, 255))
paste(i, 640, 0, 640, 320)
i = sheet(640, 320, (0, 150, 150), (120, 220, 200)); d = ImageDraw.Draw(i)  # mittens
for s_, cx, col in ((-1, 455, (230, 60, 50)), (1, 545, (245, 180, 50))):
    d.rounded_rectangle([(cx - 40) * Q, 60 * Q, (cx + 40) * Q, 230 * Q], 40 * Q, fill=col); d.rounded_rectangle([(cx - 44) * Q, 218 * Q, (cx + 44) * Q, 262 * Q], 10 * Q, fill=(250, 246, 235)); ring(d, cx + s_ * 46, 160, 24, col)
    for k in range(4):
        poly(d, [(cx - 30, 110 + k * 24), (cx, 94 + k * 24), (cx + 30, 110 + k * 24), (cx + 30, 118 + k * 24), (cx, 102 + k * 24), (cx - 30, 118 + k * 24)], (250, 246, 235))
words(d, (200, 125), "SNUGGO", "impact", 104, (255, 255, 255), (0, 80, 90), 5); words(d, (200, 215), "Mittens for grown-ups", "georgiab", 32, (0, 60, 70)); words(d, (200, 258), "size: huge", "georgiai", 28, (0, 60, 70))
paste(i, 1280, 0, 640, 320)
i = sheet(640, 320, (246, 238, 220), (240, 214, 180)); d = ImageDraw.Draw(i)  # hotel
poly(d, [(0, 320), (0, 230), (120, 120), (210, 210), (330, 70), (450, 230), (540, 150), (640, 240), (640, 320)], (120, 140, 180)); poly(d, [(330, 70), (292, 116), (320, 128), (340, 112), (365, 130), (366, 118)], (255, 255, 255)); poly(d, [(0, 320), (0, 270), (160, 240), (330, 268), (500, 240), (640, 272), (640, 320)], (255, 255, 255))
words(d, (320, 62), "HOTEL TOPFLOOR", "georgiab", 62, (150, 40, 40)); words(d, (320, 292), "Every room is a ground floor now", "georgiai", 32, (90, 40, 50))
paste(i, 0, 320, 640, 320)
i = sheet(640, 320, (30, 34, 40), (60, 66, 76)); d = ImageDraw.Draw(i)  # shovels
poly(d, [(70, 40), (190, 40), (200, 170), (130, 220), (60, 170)], (235, 70, 40)); poly(d, [(84, 52), (100, 52), (104, 165), (80, 158)], (255, 150, 110)); d.rounded_rectangle([118 * Q, 200 * Q, 142 * Q, 320 * Q], 8 * Q, fill=(226, 180, 110))
words(d, (415, 95), "DIGGLY", "impact", 112, (255, 210, 60)); words(d, (425, 190), "SNOW SHOVELS", "ariblk", 41, (255, 255, 255)); words(d, (415, 252), "you will need a bigger one", "bahnschrift", 32, (190, 200, 215))
paste(i, 640, 320, 640, 320)
i = sheet(640, 320, (60, 20, 90), (240, 60, 120)); d = ImageDraw.Draw(i)  # boards
poly(d, [(330, 260), (600, 60), (630, 70), (634, 96), (366, 292), (336, 288)], (255, 230, 70)); poly(d, [(400, 222), (540, 118), (560, 138), (420, 244)], (30, 200, 210))
for k in range(7):
    ring(d, 320 - k * 38, 292 - (k % 3) * 14, 26 - k * 2.5, (255, 255, 255))
words(d, (205, 95), "WHOMP!", "ariblk", 74, (255, 255, 255), (60, 10, 70), 6); words(d, (190, 170), "ROOF BOARDS", "bahnschrift", 46, (255, 230, 70)); words(d, (190, 214), "mind the edge", "segoescb", 32, (255, 255, 255))
paste(i, 1280, 320, 640, 320)
# four shop signs, 6 : 1
for k, (s_, f_, top, low, ink_) in enumerate((("GRAND BAKERY", "georgiab", (70, 26, 20), (110, 40, 26), (255, 214, 140)), ("NOODLE CLOUD", "ariblk", (200, 30, 40), (150, 16, 34), (255, 255, 255)), ("Records & Tea", "segoescb", (16, 70, 74), (10, 48, 56), (255, 236, 190)), ("CINEMA YETI", "impact", (24, 22, 60), (52, 24, 90), (255, 230, 90)))):
    i = sheet(768, 128, top, low); d = ImageDraw.Draw(i)
    d.rectangle([5 * Q, 5 * Q, 763 * Q, 123 * Q], outline=ink_, width=3 * Q); words(d, (384, 64), s_, f_, 78, ink_)
    paste(i, (k % 2) * 768, 640 + (k // 2) * 128, 768, 128)
# three signs over the road, 4 : 1, and the station's name
for k, (a_, b2_, arrow) in enumerate((("Old Town", "9 floors down", 0), ("Clock Plaza", "straight on, by air", 1), ("Tenth Floor St", "next exit: roof", 2))):
    i = sheet(512, 128, (8, 84, 60)); d = ImageDraw.Draw(i)
    d.rounded_rectangle([5 * Q, 5 * Q, 507 * Q, 123 * Q], 12 * Q, outline=(240, 245, 245), width=4 * Q)
    words(d, (120, 44), a_, "bahnschrift", 52, (245, 250, 250), anchor="lm"); words(d, (120, 92), b2_, "bahnschrift", 34, (245, 250, 250), anchor="lm")
    A = [(0, -34), (26, 0), (10, 0), (10, 34), (-10, 34), (-10, 0), (-26, 0)]
    t_ = (np.pi, 0, .8)[k]
    poly(d, [(62 + a * np.cos(t_) - b_ * np.sin(t_), 64 + a * np.sin(t_) + b_ * np.cos(t_)) for a, b_ in A], (245, 250, 250))
    paste(i, k * 512, 896, 512, 128)
# four tall signs, 1 : 3
for k, (s_, top, low, ink_) in enumerate((("HOTEL", (150, 20, 30), (90, 10, 30), (255, 226, 150)), ("BOWL", (14, 30, 90), (20, 90, 150), (255, 255, 255)), ("SAUNA", (180, 70, 14), (110, 30, 10), (255, 240, 210)), ("ARCADE", (60, 10, 90), (190, 20, 120), (120, 255, 240)))):
    i = sheet(128, 384, top, low); d = ImageDraw.Draw(i)
    d.rectangle([4 * Q, 4 * Q, 124 * Q, 380 * Q], outline=ink_, width=3 * Q)
    for j, ch in enumerate(s_):
        words(d, (64, 384 * (j + .5) / len(s_)), ch, "impact" if k != 0 else "georgiab", min(66, 330 / len(s_)), ink_)
    paste(i, 1536 + k * 128, 640, 128, 384)
# five small ones, 1 : 1: the line's own sign, its map, two posters, a lost cat found again
i = sheet(128, 128, (12, 60, 130)); d = ImageDraw.Draw(i)
for a in (30, 64, 98):
    d.rounded_rectangle([(a - 11) * Q, (24 + abs(a - 64) * .5) * Q, (a + 11) * Q, (104 - abs(a - 64) * .5) * Q], 8 * Q, fill=(255, 206, 60))
paste(i, 1920, 0, 128, 128)
i = sheet(128, 128, (238, 240, 242)); d = ImageDraw.Draw(i)
for col, pts in (((220, 40, 50), [(8, 30), (50, 30), (80, 60), (120, 60)]), ((20, 110, 200), [(20, 120), (20, 76), (64, 40), (64, 8)]), ((30, 160, 90), [(8, 100), (60, 100), (96, 64), (96, 10)])):
    d.line([(a * Q, b_ * Q) for a, b_ in pts], fill=col, width=7 * Q, joint="curve")
    for a, b_ in pts:
        ring(d, a, b_, 6, (20, 20, 24)), ring(d, a, b_, 3.4, (255, 255, 255))
paste(i, 1920, 128, 128, 128)
i = sheet(128, 128, (250, 200, 60), (240, 90, 60)); d = ImageDraw.Draw(i)
ring(d, 64, 54, 34, (255, 250, 230)), words(d, (64, 106), "FONDUE NIGHT", "impact", 21, (90, 20, 20)), poly(d, [(40, 46), (88, 46), (78, 78), (50, 78)], (180, 40, 30)), poly(d, [(44, 44), (84, 44), (80, 52), (48, 52)], (255, 220, 90))
paste(i, 1920, 256, 128, 128)
i = sheet(128, 128, (30, 40, 70), (90, 150, 200)); d = ImageDraw.Draw(i)
poly(d, [(8, 96), (46, 36), (66, 66), (84, 46), (120, 96)], (245, 248, 255)), words(d, (64, 112), "GO OUTSIDE", "impact", 24, (255, 230, 90))
paste(i, 1920, 384, 128, 128)
i = sheet(128, 128, (250, 248, 240)); d = ImageDraw.Draw(i)
words(d, (64, 18), "FOUND: CAT", "impact", 24, (30, 30, 30)); ring(d, 64, 74, 27, (235, 140, 50)); poly(d, [(40, 62), (42, 32), (60, 50)], (235, 140, 50)); poly(d, [(88, 62), (86, 32), (68, 50)], (235, 140, 50))
for a in (54, 74):
    ring(d, a, 70, 4.5, (30, 60, 30))
poly(d, [(60, 80), (68, 80), (64, 85)], (200, 80, 90)); words(d, (64, 114), "12th floor", "bahnschrift", 18, (30, 30, 30))
paste(i, 1920, 512, 128, 128)
# inside a bus or a train, seen through its frosted window: two panes, beside the first two shop signs, which move closer together
two = P.crop((0, 1024 + 640, 1536, 1024 + 768))
for k in range(2):
    P.paste(two.crop((768 * k, 0, 768 * k + 768, 128)).resize((576, 128), Image.LANCZOS), (576 * k, 1024 + 640))
from PIL import ImageFilter
Q, gw = 4, np.random.default_rng(12)
for k in range(2):
    i = sheet(192, 128, (255, 226, 176), (150, 104, 66)); d = ImageDraw.Draw(i)
    d.rectangle([0, 0, 192 * Q, 17 * Q], fill=(214, 196, 168)); d.rectangle([14 * Q, 6 * Q, 178 * Q, 12 * Q], fill=(255, 250, 232))  # the ceiling and its strip of light
    for x in range(-20 + 30 * k, 200, 74):  # the windows on the far side, evening blue, and small posters over them
        d.rounded_rectangle([x * Q, 36 * Q, (x + 62) * Q, 80 * Q], 5 * Q, fill=(74, 92, 132), outline=(120, 92, 66), width=2 * Q)
        poly(d, [(x + 3, 78), (x + 20, 60), (x + 34, 70), (x + 48, 58), (x + 60, 78)], (128, 146, 184))
        d.rectangle([(x + 6) * Q, 21 * Q, (x + 56) * Q, 32 * Q], fill=((206, 84, 52), (58, 128, 132), (226, 168, 62))[(x // 37 + k) % 3])
    d.line([(0, 24 * Q), (192 * Q, 24 * Q)], fill=(176, 180, 184), width=2 * Q)
    for x in range(16 + 9 * k, 192, 29):  # straps to hold
        d.line([(x * Q, 24 * Q), (x * Q, 36 * Q)], fill=(70, 52, 44), width=2 * Q); d.polygon([(x * Q, 35 * Q), ((x - 5) * Q, 44 * Q), ((x + 5) * Q, 44 * Q)], outline=(236, 224, 200), width=Q)
    for x, col in ((8 + 22 * k, (150, 48, 36)), (56 + 22 * k, (158, 52, 38)), (104 + 22 * k, (150, 48, 36)), (152 + 22 * k, (158, 52, 38))):  # rows of seats from the side: back, cushion, the bar on top
        poly(d, [(x, 74), (x + 9, 71), (x + 15, 104), (x + 35, 105), (x + 36, 114), (x + 8, 114)], tuple(int(v * .62) for v in col)); poly(d, [(x + 2, 72), (x + 8, 70), (x + 14, 102), (x + 9, 104)], col)
        d.line([((x + 1) * Q, 72 * Q), ((x + 10) * Q, 69 * Q)], fill=(226, 208, 170), width=2 * Q)
    for x in (48 + 60 * k, 150 - 80 * k):
        d.line([(x * Q, 16 * Q), (x * Q, 118 * Q)], fill=(238, 190, 70), width=3 * Q)
    d.rectangle([0, 116 * Q, 192 * Q, 128 * Q], fill=(70, 50, 44))
    a = np.asarray(i.resize((192, 128), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7)), float)
    yy, xx = np.mgrid[0:128, 0:192]
    edge = np.minimum(np.minimum(xx, 191 - xx) / 24, np.minimum((yy + 14) / 30, (127 - yy) / 40))  # frost creeps in from the frame, most from below
    ns = np.asarray(Image.fromarray((gw.random((16, 24)) * 255).astype(np.uint8)).resize((192, 128), Image.BICUBIC), float) / 255 + (gw.random((128, 192)) - .5) * .12
    f = np.clip(1.15 - edge - .75 * (ns - .5) * 2 * .8, 0, 1)[..., None] * .86
    a = a * (1 - f) + np.array([222, 232, 246]) * (.86 + .14 * ns[..., None]) * f
    P.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (1152 + 192 * k, 1024 + 640))
P.save(ROOT / "Assets/Alpspace/City/Pictures.png")
P.crop((0, 1024, 2048, 2048)).resize((1536, 768)).save(ROOT / "output/city/signs.jpg", quality=90)
