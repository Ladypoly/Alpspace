"""Packs the four board designs, race banners and a white patch into one sheet for boards, skis, flags and bells."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
S = Image.new("RGB", (2048, 2048), "white")


def edges(a):
    """Left and right rim of the board in every row, from the plain white around it."""
    ink = a.min(2) < 200
    L, R = np.full(len(a), np.nan), np.full(len(a), np.nan)
    for y in range(len(a)):
        w = np.flatnonzero(ink[y])
        if len(w) > 20:
            L[y], R[y] = w[0], w[-1]
    return L, R


rows = np.arange(1536)
shape = None
for k, n in enumerate(("free", "trick", "gold", "race")):
    a = np.asarray(Image.open(ROOT / f"output/art/board_{n}.png").convert("RGB")).astype(float)
    if n == "race":  # stray squares beside this one: take the outline of the first, moved to this board's rim
        L, R = shape
        c = (L + R) / 2
        L, R = L - c + 262, R - c + 262
        g = 194 / np.nanmax(R - 262)
        L, R = 262 + (L - 262) * g, 262 + (R - 262) * g
    else:
        L, R = edges(a)
        ok = ~np.isnan(L)
        L, R = np.interp(rows, rows[ok], L[ok]), np.interp(rows, rows[ok], R[ok])
        shape = shape or (L, R)
    w = R - L
    L, R = L + w * .05, R - w * .05
    out = np.zeros((1536, 512, 3))
    top, bot = 22, 1514
    for y in range(1536):
        sy = top + (bot - top) * y / 1535
        i = int(sy)
        x = np.interp(sy, rows, L) + (np.interp(sy, rows, R) - np.interp(sy, rows, L)) * (np.arange(512) + .5) / 512
        x0 = np.clip(x.astype(int), 0, 510)
        f = (x - x0)[:, None]
        out[y] = a[i, x0] * (1 - f) + a[i, x0 + 1] * f
    S.paste(Image.fromarray(out.clip(0, 255).astype(np.uint8)), (k * 512, 0))

d = ImageDraw.Draw(S)
font = lambda s: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", s)
for k, (bg, ink, word) in enumerate((("#e5251d", "#ffffff", "RACE"), ("#1f5fe0", "#ffffff", "RACE"), ("#ffb400", "#28104a", "TRICKS"))):
    B = Image.new("RGB", (512, 256), bg)
    e = ImageDraw.Draw(B)
    dark = tuple(int(int(bg[i:i + 2], 16) * .82) for i in (1, 3, 5))
    for q in range(-2, 7):
        x = q * 90
        e.polygon([(x, 0), (x + 34, 0), (x + 98, 128), (x + 34, 255), (x, 255), (x + 64, 128)], fill=dark)
    e.text((256, 128), word, font=font(150 if k == 2 else 170), fill=ink, anchor="mm", stroke_width=10, stroke_fill="#ffffff" if k == 2 else "#1a1030")
    S.paste(B, (k * 512, 1536))
for y in range(4):
    for x in range(16):
        d.rectangle([1536 + x * 32, 1536 + y * 64, 1536 + x * 32 + 31, 1536 + y * 64 + 63], fill="#ffffff" if (x + y) % 2 else "#15131c")
d.rectangle([0, 1792, 2047, 2047], fill="white")
rng = np.random.default_rng(3)
g = np.full((256, 512), 210.0) + rng.normal(0, 16, (256, 1)) + rng.normal(0, 7, (256, 512))  # brushed metal
S.paste(Image.fromarray(np.repeat(g.clip(0, 255).astype(np.uint8)[..., None], 3, 2)), (512, 1792))
S.save(ROOT / "Assets/Alpspace/Ride/Gear.png")
S.resize((768, 768)).save(ROOT / "output/gear/sheet.jpg")

# ---- the three mode signs: colour, picture and word each say which one it is ----
W, H = 512, 768
Q = Image.new("RGB", (2048, 1024), "#f6f2ea")
CARD = [("RACE", "#e5251d", "#8d0f14", "Beat the clock and", "three pace riders"), ("TRICKS", "#ffb400", "#d96a00", "One run for points.", "Chain them, land them"), ("FREERIDE", "#1f9bf0", "#0e3f96", "No clock. Find all", "hidden cowbells")]


def hexed(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


for k, (word, a, b, l1, l2) in enumerate(CARD):
    y = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray((hexed(a) * (1 - y) + hexed(b) * y).repeat(W, 1).astype(np.uint8)).resize((W * 2, H * 2))
    e = ImageDraw.Draw(im)
    for q in range(-6, 14):
        e.polygon([(q * 170, 1536), (q * 170 + 70, 1536), (q * 170 + 640, 0), (q * 170 + 570, 0)], fill=tuple(int(v) for v in hexed(a) * .5 + hexed(b) * .5))
    peak = [(0, 1010), (190, 700), (300, 820), (520, 470), (690, 730), (800, 640), (1024, 960), (1024, 1536), (0, 1536)]
    e.polygon(peak, fill="#ffffff")
    e.polygon([(520, 470), (690, 730), (640, 780), (590, 720), (560, 900), (500, 760), (470, 640)], fill="#b9cdf0")
    e.polygon([(190, 700), (300, 820), (250, 860), (215, 800)], fill="#b9cdf0")
    c = (512, 330)
    if k == 0:
        e.line([(330, 130), (330, 640)], fill="#1a1030", width=26)
        for yy in range(5):
            for xx in range(7):
                sway = lambda t: int(26 * np.sin(t * 1.1))
                p = [(343 + xx * 56, 140 + yy * 52 + sway(xx)), (343 + (xx + 1) * 56, 140 + yy * 52 + sway(xx + 1)), (343 + (xx + 1) * 56, 192 + yy * 52 + sway(xx + 1)), (343 + xx * 56, 192 + yy * 52 + sway(xx))]
                e.polygon(p, fill="#1a1030" if (xx + yy) % 2 else "#ffffff")
    elif k == 1:
        for r, col in ((270, "#1a1030"), (232, "#ffffff"), (196, "#ff4fa0")):
            e.polygon([(c[0] + r * (1 if q % 2 == 0 else .46) * np.sin(q * np.pi / 5), c[1] - r * (1 if q % 2 == 0 else .46) * np.cos(q * np.pi / 5)) for q in range(10)], fill=col)
    else:
        for r, col in ((1.12, "#1a1030"), (1.0, "#ffd23c")):
            pts = [(-120, -150), (120, -150), (185, 130), (-185, 130)]
            e.polygon([(c[0] + x * r, c[1] - 20 + yv * r) for x, yv in pts], fill=col)
            e.ellipse([c[0] - 60 * r, c[1] + 95 * r, c[0] + 60 * r, c[1] + 190 * r], fill=col)
        e.arc([c[0] - 80, c[1] - 280, c[0] + 80, c[1] - 110], 180, 360, fill="#1a1030", width=30)
    size = 250 if len(word) < 7 else 215
    e.text((512, 1130), word, font=font(size), fill=a, anchor="mm", stroke_width=14, stroke_fill="#1a1030")
    f2 = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 62)
    e.text((512, 1330), l1, font=f2, fill="#1a1030", anchor="mm")
    e.text((512, 1420), l2, font=f2, fill="#1a1030", anchor="mm")
    e.rectangle([0, 0, 1023, 1535], outline="#1a1030", width=22)
    Q.paste(im.resize((W, H), Image.LANCZOS), (k * W, 0))
Q.save(ROOT / "Assets/Alpspace/Ride/Signs.png")
Q.resize((1024, 512)).save(ROOT / "output/gear/signs.jpg")
