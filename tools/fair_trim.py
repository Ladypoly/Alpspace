"""Paints Assets/Alpspace/Fair/Trim.png: sixteen strips of 4 x 2 m, 256 pixels to the metre along and 128 up, that everything built on Midnight Fair wears. Strip n sits at v n/16. All of it painted here.
Relief (carving, planks, folds) is worked out as heights and lit once from above, softly, so it holds under any lamp. python tools/fair_trim.py"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'Assets/Alpspace/Fair'; W, H = 1024, 256; rng = np.random.default_rng(4)
X, Y = np.meshgrid(np.arange(W), np.arange(H))  # Y counts from the top of a strip
wrap = lambda a, s: gaussian_filter(a, s, mode=('nearest', 'wrap'))
def noise(sx, sy, seed, octaves=4):  # tiles along
    r = np.random.default_rng(seed); out = np.zeros((H, W)); amp = 1.
    for o in range(octaves):
        nx, ny = max(2, int(W / sx * 2 ** o)), max(2, int(H / sy * 2 ** o)); g = r.random((ny + 3, nx)); fx, fy = X / W * nx, Y / H * ny; i, j = fx.astype(int) % nx, fy.astype(int); a, b = fx % 1, fy % 1; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); k = (i + 1) % nx
        out += amp * ((g[j, i] * (1 - a) + g[j, k] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, k] * a) * b - .5); amp *= .5
    return out
def light(h, strength=1., ao=5):  # heights in pixels -> how bright
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = np.gradient(h, axis=0); n = 1 / np.sqrt(1 + (gx * strength) ** 2 + (gy * strength) ** 2); s = (gy * strength * .62 - gx * strength * .22 + .75) * n / .75; dark = np.clip((wrap(h, ao) - h) / 7, 0, .75); return np.clip(s, .25, 1.6) * (1 - dark)
col = lambda *c: np.array(c, float)[None, None]
mixc = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
def wood(n, seed, along=True, gap=3, paint=.0, bare=(.43, .33, .25), coat=(.90, .88, .84)):
    """n boards lying along the strip, with ends, nails, grain; paint: how much of the coat still holds."""
    r = np.random.default_rng(seed); hb = H / n; k = (Y / hb).astype(int); f = Y % hb; grain = noise(420, 5, seed + 1, 3) + .5 * noise(90, 2.6, seed + 2, 2); tone = r.uniform(.80, 1.08, n + 1)[k]; h = np.minimum(np.minimum(f, hb - f) / gap, 1) * 3 + grain * .9
    for b in range(n):
        for x in r.integers(0, W, 2): d = np.abs((X - x + W // 2) % W - W // 2); h = np.where(k == b, np.minimum(h, d * 1.3), h)
    base = col(*bare) * (tone * (1 + grain * .55))[..., None]
    if paint: worn = np.clip((noise(70, 34, seed + 5) + grain * .8 + paint - .32) * 6, 0, 1) * np.clip(np.minimum(f, hb - f) / 5 + .25, 0, 1); base = mixc(base, col(*coat) * (.93 + .07 * tone + .05 * grain)[..., None], worn); h = h + worn * .7
    a = base * light(h, .6)[..., None]
    for b in range(n):
        for x in r.integers(0, W, 5):
            for e in (.24, .76): d = np.hypot((X - x + W // 2) % W - W // 2, Y - (b + e) * hb); a = a * (1 - .6 * np.exp(-(d / 2.2) ** 2))[..., None]
    return a
def drawn(fn, soft=1.2):  # a shape drawn four times too large, repeated at the seam
    s = 3; im = Image.new('L', (W * s, H * s)); d = ImageDraw.Draw(im); fn(d, s); return np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255
def dome(mask, wide=14, high=9): d = distance_transform_edt(np.tile(mask > .5, (1, 3)))[:, W:2 * W]; q = np.clip(d / wide, 0, 1); return np.sqrt(1 - (1 - q) ** 2) * high
GOLD = (.93, .62, .20)
def gilded(h, ground, mask, tone=GOLD):
    s = light(h, .85, 6); g = col(*tone) * s[..., None]; g = g + col(1., .86, .55) * (np.clip(s - 1.12, 0, 1) * 1.6)[..., None]; g *= (1 + .22 * noise(60, 40, 77))[..., None]; return mixc(ground * np.clip(s, .4, 1.1)[..., None], g, mask)
def stroke(d, pts, w, s):
    for o in (-W, 0, W):
        q = [((x + o) * s, y * s) for x, y in pts]
        for i, p in enumerate(q): r = (w(i / (len(q) - 1)) if callable(w) else w) * s; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=255)
def scrolls(d, s):  # acanthus: a running wave with a curl and leaves on every swing
    for k in range(4):
        x0 = k * 256; up = 1 if k % 2 == 0 else -1; stroke(d, [(x0 + t * 256, 128 + up * 62 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 700)], lambda t: 9 + 3 * math.sin(math.pi * t), s)
        cx, cy = x0 + 128, 128 - up * 6
        stroke(d, [(cx + (54 - 44 * t) * math.cos(-up * (1.4 + t * 9.6)), cy + up * 8 + (54 - 44 * t) * math.sin(-up * (1.4 + t * 9.6))) for t in np.linspace(0, 1, 900)], lambda t: 9 - 3.5 * t, s); stroke(d, [(cx, cy + up * 8)] * 2, 13, s)
        for a, l in ((.16, 52), (.34, 44), (.62, 44), (.84, 52)):
            px, py = x0 + a * 256, 128 + up * 62 * math.sin(math.pi * a); dr = math.atan2(up * 1., (a - .5) * 2.2); stroke(d, [(px + math.cos(dr + .7 * (t - .3)) * l * t, py + math.sin(dr + .7 * (t - .3)) * l * t) for t in np.linspace(0, 1, 160)], lambda t: 11 * (1 - t) ** .7 + 1.5, s)
def star(d, x, y, r, s, k=5, inner=.42, turn=0., fill=255): d.polygon([((x + (r if i % 2 == 0 else r * inner) * math.sin(turn + i * math.pi / k)) * s, (y - (r if i % 2 == 0 else r * inner) * math.cos(turn + i * math.pi / k)) * s) for i in range(2 * k)], fill=fill)
def folds(n, seed, deep=1.): w = noise(200, 400, seed, 2) * 26; q = ((X + w) / W * n) % 1; return (np.abs(q - .5) * 2) ** 1.6 * 9 * deep
def canvas(a, b, seed, n=8):  # stripes that hang in folds
    q = ((X + noise(300, 300, seed, 2) * 7) / W * n) % 1; t = np.clip((np.abs(q - .5) - .25) * W / n / 1.6 + .5, 0, 1); c = mixc(np.broadcast_to(col(*a), (H, W, 3)), col(*b), t); weave = 1 + .05 * (((X // 2 + Y // 2) % 2) - .5) + .10 * noise(24, 24, seed + 3) + .16 * noise(300, 160, seed + 4); seam = np.exp(-((np.abs(q - .5) - .25) * W / n / 2.2) ** 2) * .22
    return c * (weave * light(folds(n, seed) + noise(140, 90, seed + 8) * 5, .55, 12) * (1 - seam))[..., None]
S = {}
S[0] = wood(9, 11, paint=.84)                                                        # siding: painted boards, takes a tint
S[1] = wood(6, 21, bare=(.47, .37, .29))                                             # planks: bare, old
def bricks():
    r = np.random.default_rng(3); n = 9; k = (Y / (H / n)).astype(int); q = (X + (k % 2) * 42.7) % W; i = (q // 85.33).astype(int); f = np.minimum(np.minimum(q % 85.33, 85.33 - q % 85.33), np.minimum(Y % (H / n), H / n - Y % (H / n))); return col(.62, .60, .62) * (r.uniform(.7, 1.1, (n + 1, 13))[k, i] * light(np.clip(f / 3, 0, 1) * 4 + noise(14, 14, 5) * 2.4, .6))[..., None]
S[2] = bricks()                                                                      # stone
S[3] = wood(4, 31, paint=.70, bare=(.40, .31, .25), coat=(.88, .87, .85))            # beam: white paint coming off
S[4] = canvas((.56, .022, .022), (.88, .78, .62), 41)                                # roof: red and cream canvas
rv = np.minimum(np.abs(Y - 22), np.abs(Y - 234)); rx = np.abs((X % 64) - 32); rivets = np.sqrt(np.clip(1 - (np.hypot(rx, rv) / 6.5) ** 2, 0, 1)) * 5; seams = np.minimum(np.minimum(X % 512, 512 - X % 512) / 3, 1) * 2
S[5] = col(.80, .80, .82) * ((1 + .20 * noise(90, 60, 51)) * light(rivets + seams + noise(40, 40, 52) * .8, .7))[..., None]; rust = np.clip((noise(80, 60, 55) - .28) * 5, 0, 1) * .7; S[5] = mixc(S[5], col(.42, .23, .13), rust)  # steel: painted plate with rivets
S[6] = col(.90, .93, .98) * (1 + .07 * noise(120, 90, 61) + .03 * noise(6, 6, 62))[..., None]  # snow
def pictures():
    a = np.zeros((H, W, 3)); x = X % 256; gx, gy = (x - 128) / 128, (Y - 128) / 128; bars = (np.minimum(np.abs(gx), np.abs(gy)) < .045) | (np.maximum(np.abs(gx), np.abs(gy)) > .88); warm = col(1., .80, .42) * np.clip(1.15 - .55 * np.hypot(gx, gy - .2), .3, 1.2)[..., None]; a = np.where((X < 256)[..., None], warm, a); a = np.where(((X >= 256) & (X < 512))[..., None], col(.05, .07, .12) * (1.4 - gy)[..., None], a); a = np.where(((X < 512) & bars)[..., None], col(.55, .20, .14), a)
    ch = ((x // 43 + Y // 43) % 2)[..., None]; a = np.where(((X >= 512) & (X < 768))[..., None], ch * col(.93, .88, .80) + (1 - ch) * col(.60, .05, .06), a); arrow = (np.abs(((x + np.abs(Y - 128)) % 128) - 64) < 24)[..., None]; return np.where((X >= 768)[..., None], np.where(arrow, col(.98, .75, .20), col(.45, .04, .06)), a)
S[7] = pictures()
m = drawn(scrolls); S[8] = gilded(dome(m), np.broadcast_to(col(.40, .030, .045), (H, W, 3)) * (1 + .2 * noise(80, 60, 81))[..., None], m)  # carve: gilded scrolls on dark red
def egg():  # rows: bead, egg and dart, leaf, plain cove
    h = np.zeros((H, W)); q = X % 32 - 16; h = np.maximum(h, np.sqrt(np.clip(13. ** 2 - q ** 2 - (Y - 20) ** 2, 0, None)) * .8); p = X % 64 - 32; e = np.clip(1 - (p / 21) ** 2 - ((Y - 82) / 34) ** 2, 0, 1); h = np.maximum(h, np.sqrt(e) * 15); h = np.maximum(h, np.where((np.abs(np.abs(p) - 27) < 3) & (np.abs(Y - 82) < 36), 8, 0)); l = X % 128 - 64; leaf = np.clip(1 - np.abs(l) / (54 * np.sqrt(np.clip((Y - 128) / 70, 1e-3, 1))), 0, 1) * ((Y > 128) & (Y < 200)); h = np.maximum(h, np.sqrt(leaf) * 12 + np.where(leaf > 0, 2.5 * np.cos(l * .42), 0)); return h + np.where(Y > 205, 10 * np.sin((Y - 205) / 50 * math.pi), 0)
h = egg(); g = np.clip(h / 6, 0, 1); S[9] = gilded(h, np.broadcast_to(col(.82, .80, .76), (H, W, 3)), g * 0 + np.where((Y < 38) | (Y > 205), 1., 0) * g); S[9] = S[9] * (1 + .12 * noise(70, 50, 91))[..., None]  # bead: a cornice, ivory with gold beads
def panel():
    r = np.random.default_rng(8); q = X % 256; bx, by = np.abs(q - 128), np.abs(Y - 128); box = np.maximum(bx, by); frame = ((box > 96) & (box < 112)).astype(float); st = drawn(lambda d, s: [star(d, 128 + 256 * k, 128, 62, s, 8, .45, 0) for k in range(4)]); dots = sum(np.exp(-((np.hypot(bx - 76, by - 76)) / 7) ** 2) for _ in range(1)); ground = np.where((box < 97)[..., None], np.where(((X // 256) % 2 == 0)[..., None], col(.030, .22, .26), col(.045, .10, .30)), col(.86, .80, .68)); ground = ground * (1 + .30 * noise(90, 70, 101) - .10 * (box / 96)[..., None][..., 0])[..., None]; m = np.maximum(np.maximum(frame, st), np.clip(dots, 0, 1)); worn = np.clip((noise(40, 40, 104) + .55) * 5, 0, 1); return gilded(dome(m, 9, 7) + np.where(box > 118, -4, 0), ground, m * worn)
S[10] = panel()                                                                      # panel: painted fields with gold stars
S[11] = canvas((.014, .15, .20), (.88, .79, .62), 111)                               # stripeb: teal and cream canvas
S[12] = col(*GOLD) * (light(6 * np.cos(X / 64 * math.pi) + noise(50, 50, 121) * 4, .5) * (1 + .3 * noise(120, 30, 122)))[..., None]  # gold: twisted brass
def fur():  # soft locks lying over each other
    h = np.zeros((H, W)); shade = np.ones((H, W)); r = np.random.default_rng(13)
    for row in range(13):
        y0 = row * 22. - 40
        for k in range(26):
            x = (k + r.uniform(-.3, .3) + .5 * (row % 2)) * W / 26; l, w = r.uniform(62, 88), r.uniform(20, 27); bend = r.uniform(-.35, .35); t = np.clip((Y - y0) / l, 0, 1); dx = (X - x + W / 2) % W - W / 2 - bend * t * t * l; half = w * np.sqrt(np.clip(t * 5, 0, 1)) * np.clip(1 - t, 1e-3, 1) ** .55
            q = np.clip(1 - np.abs(dx) / half, 0, 1) * ((Y > y0) & (Y < y0 + l)); on = q > 0; h = np.where(on, np.sqrt(q) * 7 + 1.1 * np.cos(dx / half * 7), h); shade = np.where(on, .74 + .34 * t + .05 * np.cos(dx / half * 9), shade)
    return h, shade
FUR = fur()
S[13] = col(.88, .90, .94) * (light(FUR[0], .30, 5) * FUR[1] * (1 + .12 * noise(90, 60, 131)))[..., None]  # fur
S[14] = col(.92, .91, .88) * ((1 + .06 * noise(5, 5, 141, 2) + .16 * noise(260, 150, 142)) * light(folds(4, 143, 1.2) + noise(150, 80, 144) * 8, .5, 14))[..., None]  # canvas, plain: takes a tint
def night():
    a = col(.020, .032, .095) * (1 + .5 * noise(200, 120, 151))[..., None]; b = np.minimum(X % 128, 128 - X % 128); a = np.broadcast_to(a, (H, W, 3)) * light(np.minimum(b / 3, 1) * 3 + noise(5, 260, 152, 3) * 1.4, .6)[..., None]; r = np.random.default_rng(15); m = drawn(lambda d, s: [star(d, r.uniform(20, W - 20), r.uniform(16, H - 16), r.choice([5, 7, 10, 17], p=[.4, .3, .2, .1]), s, r.choice([4, 5]), .36, r.uniform(0, 1)) for _ in range(54)]); return mixc(a, col(.95, .80, .42) * (1 + .3 * noise(40, 40, 153))[..., None], m * .92)
S[15] = night()                                                                      # night: blue boards with painted stars
a = np.concatenate([S[k] for k in range(15, -1, -1)]); im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8))
# the colours above are meant as seen on screen except the deep ones, which were written linear: lift those strips
def lift(k): y = (15 - k) * H; q = np.asarray(im.crop((0, y, W, y + H)), float) / 255; im.paste(Image.fromarray((np.where(q <= .0031308, q * 12.92, 1.055 * np.maximum(q, 1e-6) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8)), (0, y))
for k in (4, 8, 10, 11, 15): lift(k)
im.save(OUT / 'Trim.png'); im.resize((768, 3072), Image.LANCZOS).crop((0, 0, 768, 1536)).save(ROOT / 'output/fair/trim_a.jpg'); im.resize((768, 3072), Image.LANCZOS).crop((0, 1536, 768, 3072)).save(ROOT / 'output/fair/trim_b.jpg')
