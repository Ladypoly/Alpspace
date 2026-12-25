"""What lies in the ice under the riders of The Frozen Wave: Assets/Alpspace/Wave/WaveCrack.png, 1024 square, tiles.
r: cracks, thin and bright, long ones with side shoots; g: bubbles that froze as they rose, in strings and clouds; b: the pale flaw that stands in the ice beside a crack."""
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("WAVE_OUT") or ROOT / "Assets/Alpspace/Wave")
N, K = 1024, 2
S = N * K
g = np.random.default_rng(11)


def draw(im, pts, wide, light):
    """A line that goes on at the other side of the tile."""
    d = ImageDraw.Draw(im)
    for ox in (-S, 0, S):
        for oy in (-S, 0, S):
            q = [(x + ox, y + oy) for x, y in pts]
            xs, ys = [p[0] for p in q], [p[1] for p in q]
            if max(xs) < 0 or min(xs) > S or max(ys) < 0 or min(ys) > S:
                continue
            for i in range(len(q) - 1):
                w = wide * (1 - .75 * i / len(q))
                d.line([q[i], q[i + 1]], fill=int(light), width=max(1, int(round(w))))


def crack(im, fl, x, y, a, L, wide, light, depth=0):
    pts, step = [(x, y)], 22 * K / 2
    turn = 0
    for i in range(int(L / step)):
        turn = turn * .6 + g.normal(0, .045)
        a += turn + (g.normal(0, .50) if g.random() < .13 else 0)
        x, y = x + math.cos(a) * step, y + math.sin(a) * step
        pts.append((x, y))
        if depth < 2 and g.random() < (.13 if depth == 0 else .08):
            crack(im, fl, x, y, a + g.choice([-1, 1]) * g.uniform(.5, 1.2), L * g.uniform(.12, .38), wide * .6, light * .8, depth + 1)
    draw(im, pts, wide, light)
    if depth == 0:
        side = g.uniform(14, 50) * K / 2
        o = [(px - math.sin(a) * side, py + math.cos(a) * side) for px, py in pts]
        d = ImageDraw.Draw(fl)
        for i in range(len(pts) - 1):
            for ox in (-S, 0, S):
                for oy in (-S, 0, S):
                    d.polygon([(p[0] + ox, p[1] + oy) for p in (pts[i], pts[i + 1], o[i + 1], o[i])], fill=int(90 + 60 * math.sin(i * .7)))


cr, fl, bu = (Image.new("L", (S, S)) for _ in range(3))
for _ in range(13):
    crack(cr, fl, g.uniform(0, S), g.uniform(0, S), g.uniform(0, 2 * math.pi), g.uniform(.5, 1.5) * S, g.uniform(2.5, 6.5), g.uniform(170, 255))
for _ in range(26):
    crack(cr, fl, g.uniform(0, S), g.uniform(0, S), g.uniform(0, 2 * math.pi), g.uniform(.08, .25) * S, 2, g.uniform(70, 150), 1)
d = ImageDraw.Draw(bu)
for _ in range(46):  # strings and clouds of bubbles
    x, y, spread, n = g.uniform(0, S), g.uniform(0, S), g.uniform(20, 120) * K / 2, int(g.integers(8, 60))
    a = g.uniform(0, 6.28)
    for _ in range(n):
        t = g.normal(0, 1)
        px, py = x + math.cos(a) * t * spread * 1.7 + g.normal(0, spread * .3), y + math.sin(a) * t * spread * 1.7 + g.normal(0, spread * .3)
        r = min(13, g.exponential(3.0) + 1.6) * K / 2
        v = int(g.uniform(110, 255))
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                b = [px + ox - r, py + oy - r, px + ox + r, py + oy + r]
                d.ellipse(b, outline=v, width=max(1, int(r * .35)), fill=int(v * .35))


def soft(im, r):
    """Blur that knows the tile goes on."""
    a = np.tile(np.asarray(im), (3, 3))[S - 64:2 * S + 64, S - 64:2 * S + 64]
    return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)))[64:-64, 64:-64].astype(float)


R = np.clip(soft(cr, .9) * 1.15 + soft(cr, 7) * .55, 0, 255)
out = np.stack([R, np.clip(soft(bu, .9) * 1.2, 0, 255), np.clip(soft(fl, 6), 0, 255)], -1).astype(np.uint8)
Image.fromarray(out).resize((N, N), Image.LANCZOS).save(OUT / "WaveCrack.png")
print("crack", out.reshape(-1, 3).mean(0))
