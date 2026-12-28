"""The picture of the hologram cards at the round table (Alpspace/HoloCard), our own drawing: red the foot line with the game's name and its two cards, green a foil of ice crystals that repeats, blue the glitter in it.
python tools/card_tex.py [file]     default: output/HoloCard.png"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = Path(__file__).resolve().parents[1]; N = 512; S = 4; out = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'output/HoloCard.png'
rnd = random.Random(11)
def repeated(paint, blur):
    """draws on a sheet nine times as large, so that what leaves one side comes in on the other"""
    im = Image.new('L', (N * 2, N * 2)); d = ImageDraw.Draw(im); paint(d); a = np.asarray(im, np.float32); a = np.asarray(Image.fromarray(np.tile(a, (2, 2)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32)
    h = N; a = a[h:h + 2 * N, h:h + 2 * N]; return np.asarray(Image.fromarray(np.roll(a, (h, h), (0, 1)).astype(np.uint8)).resize((N, N), Image.LANCZOS), np.float32)
def flake(d, x, y, r, turn, wide, kind):
    for k in range(6):
        a = turn + k * math.pi / 3; e = lambda t, s=0, q=0: (x + math.cos(a) * r * t + math.cos(a + s * math.pi / 3) * r * q, y + math.sin(a) * r * t + math.sin(a + s * math.pi / 3) * r * q)
        for ox in (-2 * N, 0, 2 * N):
            for oy in (-2 * N, 0, 2 * N):
                L = lambda p, q, w: d.line([(p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy)], fill=255, width=w)
                L((x, y), e(1), wide)
                for t, q in ((.45, .30), (.68, .22), (.86, .11))[:kind]:
                    for s in (-1, 1): L(e(t), e(t, s, q), max(2, wide - 1))
def foil(d):
    put = []
    for r in [120] * 5 + [74] * 10 + [40] * 26:
        for _ in range(400):
            x, y = rnd.uniform(0, 2 * N), rnd.uniform(0, 2 * N); w = lambda v: min(v, 2 * N - v)
            if all(math.hypot(w(abs(x - a)), w(abs(y - b))) > (r + q) * .92 for a, b, q in put): put.append((x, y, r)); flake(d, x, y, r, rnd.uniform(0, 1), 5 if r > 100 else 4, 3 if r > 60 else 2); break
def dust(d):
    for _ in range(900):
        x, y, r = rnd.uniform(0, 2 * N), rnd.uniform(0, 2 * N), rnd.choice((1, 1, 2, 3))
        for ox in (-2 * N, 0, 2 * N):
            for oy in (-2 * N, 0, 2 * N): d.ellipse([x + ox - r, y + oy - r, x + ox + r, y + oy + r], fill=rnd.randint(120, 255))
g, b = repeated(foil, 1.2), repeated(dust, 1.0)
foot = Image.new('L', (N * S, 64 * S)); d = ImageDraw.Draw(foot); f = ImageFont.truetype(str(R / 'Assets/ThirdParty/Anton/Anton.ttf'), 34 * S); word = 'HOLOGRAMS AGAINST HUMANITY'; w = d.textlength(word, font=f); x0 = (N * S - w - 60 * S) / 2
def card(cx, cy, turn, fill, line):
    hw, hh = 13 * S, 18 * S; c, s = math.cos(turn), math.sin(turn); q = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]; d.polygon(q, fill=fill); d.line(q + [q[0], q[1]], fill=line, width=3 * S, joint='curve')
card(x0 + 14 * S, 33 * S, -.32, 0, 255); card(x0 + 28 * S, 32 * S, .10, 255, 255); d.line([(x0 + 21 * S, 42 * S), (x0 + 29 * S, 22 * S), (x0 + 35 * S, 43 * S)], fill=0, width=3 * S, joint='curve'); d.text((x0 + 60 * S, 32 * S), word, font=f, fill=255, anchor='lm')
r = np.zeros((N, N), np.float32); r[N - 64:] = np.asarray(foot.resize((N, 64), Image.LANCZOS), np.float32)
Image.fromarray(np.dstack([r, g, b]).clip(0, 255).astype(np.uint8)).save(out); print(out, 'foil', round(float(g.mean()), 1), 'dust', round(float(b.mean()), 1))
