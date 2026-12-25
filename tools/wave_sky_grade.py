"""From the marched sky to the picture: more shape in the cloud, slate and green in its shade, shafts of light out of the hole. Also run alone: python tools/wave_sky_grade.py"""
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path(".").resolve()
sky = np.load(ROOT / "output/wave/sky.npy")
H, W = sky.shape[:2]
SUN = np.array([-.5505, .4204, .7206])
SUN /= np.linalg.norm(SUN)
through, sky = sky[..., 3].astype(float), sky[..., :3].astype(float)
az, el = (np.arange(W) + .5) / W * 2 * math.pi - math.pi, ((np.arange(H) + .5) / H) ** 2 * math.pi / 2
AZ, EL = np.meshgrid(az, el)
D = np.stack([np.sin(AZ) * np.cos(EL), np.sin(EL), np.cos(AZ) * np.cos(EL)], -1)
mu = D @ SUN


def blur(a, k):
    """Soft copy, round the ring without a seam."""
    p = int(k * 3)
    b = np.pad(np.pad(a, ((0, 0), (p, p)), "wrap"), ((p, p), (0, 0)), "edge")
    for _ in range(3):
        n = max(1, int(k)) | 1
        for ax in (0, 1):
            c = np.cumsum(np.insert(b, 0, 0, ax), ax)
            b = (np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - n), ax)) / n
            b = np.pad(b, [(n // 2, n // 2) if q == ax else (0, 0) for q in (0, 1)], "edge")
    return b[p:-p, p:-p]


def look_up(a, d):
    e = np.sqrt(np.clip(np.arcsin(np.clip(d[..., 1], -1, 1)) / (math.pi / 2), 0, 1)) * H - .5
    x = (np.arctan2(d[..., 0], d[..., 2]) / 2 / math.pi + .5) * W - .5
    i, j = np.clip(np.floor(e).astype(int), 0, H - 2), np.floor(x).astype(int)
    f, g = np.clip(e - i, 0, 1), x - j
    return (a[i, j % W] * (1 - g) + a[i, (j + 1) % W] * g) * (1 - f) + (a[i + 1, j % W] * (1 - g) + a[i + 1, (j + 1) % W] * g) * f


sky = np.stack([blur(sky[..., k], 1.0 * W / 4096) for k in range(3)], -1)  # takes out the grain of the marching
lum = sky @ [.3, .55, .15]
big, mid = blur(lum, W / 34), blur(lum, W / 150)
form = np.clip((lum / mid) ** 1.0 * (mid / big) ** 1.35, .25, 3)
cloud = big * form
warm = np.clip(sky / (lum[..., None] + 1e-6), 0, 3)
tint = np.array([.78, 1.03, 1.18])
k = np.clip((lum - .16) / .5, 0, 1)[..., None]  # shade is slate, light keeps its own colour
sky = cloud[..., None] * (warm * k + tint * (1 - k))
sky *= (1 - .42 * np.clip(1 - mu, 0, 1) * np.clip(EL / .6, .25, 1))[..., None]  # heavier overhead and behind
sky /= (1 + 3.4 * np.clip(mu, 0, 1) ** 4 + 5 * np.clip(mu, 0, 1) ** 30)[..., None]  # the eye closes a little towards the sun


def billow(x, y, seed, oct_=7, rough=.55):
    """Heaped cloud, 0 to 1: folded noise, so it is round below and torn above."""
    g = np.random.default_rng(seed).uniform(0, 1, (256, 256))
    a, w, o = 1.0, 0.0, 0.0
    for k in range(oct_):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        f = lambda p, q: g[(p + k * 37) % 256, (q + k * 91) % 256]
        n = (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v
        o, w, a = o + a * (1 - np.abs(n * 2 - 1)), w + a, a * rough
        x, y = x * 1.93 + y * .52 + 3.1, y * 1.93 - x * .52 + 1.7
    return o / w


# the underside of the deck, torn by the wind: laid on a plane overhead, so it runs together at the horizon like a real one
px, py = D[..., 0] / (D[..., 1] + .085), D[..., 2] / (D[..., 1] + .085)
wx, wy = billow(px * .35 + 9, py * .35, 5, 4) - .5, billow(px * .35, py * .35 + 7, 6, 4) - .5
heap = billow(px * .95 + wx * 1.25, py * .62 + wy * 1.25, 7)
heap = np.clip((heap - np.percentile(heap, 4)) / np.ptp(np.percentile(heap, (4, 96))), 0, 1)
fade = np.clip(EL / .10, 0, 1)
sky *= (1 + (heap - .5) * 1.05 * fade)[..., None]
rim_ = np.clip(heap - .55, 0, 1) ** 1.5 * 1.9 * fade  # torn edges catch the sun
sky += (rim_ * np.clip(mu, 0, 1) ** 5)[..., None] * np.array([.55, .40, .22])
# the hole: crisp and ragged, washed gold inside, its rim on fire
near = np.clip((mu - .945) / .035, 0, 1)
t_ = blur(through, W / 260) * near + (heap - .55) * .62 * near - .13 + .34 * np.clip((mu - .982) / .013, 0, 1)
hole = np.clip((t_ - .36) / .20, 0, 1)
hole = hole * hole * (3 - 2 * hole)
glow = np.clip((t_ - .12) / .34, 0, 1) * (1 - hole)
inside = np.array([.62, .66, .58]) + np.clip((mu - .955) / .045, 0, 1)[..., None] ** 1.6 * np.array([1.0, .72, .34]) + np.clip((mu - .990) / .0095, 0, 1)[..., None] ** 3 * np.array([1.6, 1.3, .8]) + np.clip((mu - .9993) / .0003, 0, 1)[..., None] * 6
sky = sky * (1 - hole[..., None]) + inside * hole[..., None] + (glow ** 2)[..., None] * np.array([.95, .62, .27]) * .55
# shafts: how much open sky lies between a place and the sun, seen from here
small = blur(hole, W / 900)
s2, n2 = 4, 90
d = D[::s2, ::s2]
ray, w = np.zeros(d.shape[:2]), 0.0
ang = np.arccos(np.clip(d @ SUN, -1, 1))
for i in range(n2):
    t = i / n2
    q = d * (1 - t)[..., None] + SUN * t if np.ndim(t) else d * (1 - t) + SUN * t
    q /= np.linalg.norm(q, axis=-1, keepdims=True)
    ray += look_up(small, q) * (1 - t) ** .4
    w += (1 - t) ** .4
ray = ray / w * np.exp(-ang / .50) * 2.4
ray = np.asarray(Image.fromarray(ray.astype(np.float32)).resize((W, H), Image.BICUBIC), float)
sky += ray[..., None] * np.array([1.0, .80, .48]) * .8 * (1 - hole[..., None])
low = np.exp(-EL / .05)[..., None]  # the band over the sea: a pale green gap under the storm, gold towards the sun
to = np.clip(mu, 0, 1)[..., None] ** 3
sky = sky * (1 - low * .75) + low * .75 * (np.array([.17, .27, .30]) + to * np.array([.62, .42, .20]))
tone = lambda c: np.where(c < .45, c, .45 + .55 * (1 - np.exp(-np.maximum(c - .45, 0) / .80)))
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
im = (np.clip(srgb(tone(sky)), 0, 1) * 255 + np.random.default_rng(1).random(sky.shape)).clip(0, 255).astype(np.uint8)
Image.fromarray(im[::-1]).save(Path(os.environ.get("WAVE_OUT") or ROOT / "Assets/Alpspace/Wave") / "WaveSky.png" if W == 4096 else ROOT / "output/wave/sky_small.png")
rows = []
for yaw, pit in ((0, 8), (-37, 18), (90, 10), (180, 12)):
    w, h = 960, 600
    f = .5 * w / math.tan(math.radians(48))
    X, Y = np.meshgrid(np.arange(w) - w / 2, h / 2 - np.arange(h))
    d = np.stack([X / f, Y / f, np.ones_like(X, float)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    a, b = math.radians(yaw), math.radians(pit)
    y, z = d[..., 1] * math.cos(b) + d[..., 2] * math.sin(b), d[..., 2] * math.cos(b) - d[..., 1] * math.sin(b)
    x, z = d[..., 0] * math.cos(a) + z * math.sin(a), z * math.cos(a) - d[..., 0] * math.sin(a)
    p = np.stack([look_up(im[..., k].astype(float), np.stack([x, y, z], -1)) for k in range(3)], -1).astype(np.uint8)
    p[y < 0] = (40, 66, 74)
    rows.append(p)
Image.fromarray(np.vstack([np.hstack(rows[:2]), np.hstack(rows[2:])])).save(ROOT / "output/wave/sky_look.jpg", quality=88)
