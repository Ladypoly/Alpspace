"""Paints Assets/Alpspace/Fair/Signs.png, the sign writer's work of Midnight Fair: twelve fascia boards of 4 to 1 and four big round pictures. Cells: board n (0-7) left column from the top, 8-11 right column from the top; pictures 0-3 the lower right quarter. python tools/fair_signs.py"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy.ndimage import gaussian_filter, zoom
ROOT = Path(__file__).resolve().parents[1]; F = 'C:/Windows/Fonts/'; S = 2; rng = np.random.default_rng(2); GOLD, CREAM = (236, 176, 70), (246, 232, 200)
def noise(w, h, s, seed): r = np.random.default_rng(seed); g = r.random((h // s + 3, w // s + 3)); return zoom(g, s, order=1)[:h, :w] - .5
def ground(w, h, top, low, seed, rays=None):
    y = np.linspace(0, 1, h)[:, None, None]; a = np.array(top, float) * (1 - y) + np.array(low, float) * y; a = np.broadcast_to(a, (h, w, 3)).copy()
    if rays is not None: Y, X = np.mgrid[0:h, 0:w]; t = np.arctan2(Y - h * .9, X - w / 2); m = (np.sin(t * 34) > 0)[..., None] * np.clip(np.hypot(X - w / 2, Y - h * .9) / 500, 0, 1)[..., None]; a = a * (1 - .55 * m) + np.array(rays, float) * .55 * m
    return Image.fromarray((a * (1 + .12 * noise(w, h, 60 * S, seed) + .10 * noise(w, h, 7, seed + 1))[..., None]).clip(0, 255).astype(np.uint8)).convert('RGB')
def border(im, inset, w, colour):  # a line with scooped corners
    d = ImageDraw.Draw(im); W, H = im.size; r = inset * 1.5
    for a, b in (((inset + r, inset), (W - inset - r, inset)), ((inset + r, H - inset), (W - inset - r, H - inset)), ((inset, inset + r), (inset, H - inset - r)), ((W - inset, inset + r), (W - inset, H - inset - r))): d.line([a, b], fill=colour, width=w)
    for x, y, a in ((inset, inset, 0), (W - inset, inset, 90), (W - inset, H - inset, 180), (inset, H - inset, 270)): d.arc((x - r, y - r, x + r, y + r), a - 2, a + 92, fill=colour, width=w)
def lettering(im, text, font, fill, edge, deep, box, arch=0.):
    W, H = im.size; x0, y0, x1, y1 = box; k = 400
    while True:
        f = ImageFont.truetype(F + font, k); b = f.getbbox(text)
        if (b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= (y1 - y0) * (1 - abs(arch))) or k < 20: break
        k -= 6
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); tw = b[2] - b[0]; x = (x0 + x1 - tw) / 2 - b[0]; yy = (y0 + y1 - (b[3] - b[1])) / 2 - b[1]
    if arch:  # letters climb towards the middle
        for i, c in enumerate(text): cx = x + f.getlength(text[:i]); mid = (cx + f.getlength(c) / 2 - (x0 + x1) / 2) / (tw / 2); d.text((cx, yy - arch * (y1 - y0) * (.5 - mid * mid)), c, font=f, fill=255)
    else: d.text((x, yy), text, font=f, fill=255)
    fat = m.filter(ImageFilter.MaxFilter(4 * S + 1)); sh = Image.new('L', (W, H))
    for i in range(7 * S): sh = ImageChops.lighter(sh, ImageChops.offset(fat, i, i))
    im.paste(Image.new('RGB', (W, H), deep), (0, 0), sh); im.paste(Image.new('RGB', (W, H), edge), (0, 0), fat)
    g = np.linspace(1.12, .72, H)[:, None, None] * np.array(fill, float); rows = np.nonzero(np.asarray(m).max(1))[0]; t = np.clip((np.arange(H) - rows[0]) / max(rows[-1] - rows[0], 1), 0, 1)[:, None, None]; g = np.where(t < .5, 1.14 - .25 * t, 1.0 - .5 * (t - .5)) * np.array(fill, float); im.paste(Image.fromarray(np.broadcast_to(g, (H, W, 3)).clip(0, 255).astype(np.uint8)), (0, 0), m)
def flourish(d, x, y, s, side, colour):
    pts = [(x + side * (1 - t) * 74 * s * math.cos(t * 7.4), y + (1 - t) * 40 * s * math.sin(t * 7.4)) for t in np.linspace(0, .93, 90)]
    for i, p in enumerate(pts): r = (3 + 7 * math.sin(math.pi * i / 90)) * s * .75; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=colour)
def board(text, font, top, low, rays, fill, seed, arch=0., small=None):
    W, H = 1024 * S, 256 * S; im = ground(W, H, top, low, seed, rays); border(im, 15 * S, 7 * S, (90, 50, 14)); border(im, 14 * S, 5 * S, GOLD); border(im, 26 * S, 2 * S, CREAM); d = ImageDraw.Draw(im); wide = 900 if len(text) > 11 else 740
    if wide == 740:
        for s in (-1, 1): flourish(d, W / 2 + s * 430 * S, H / 2, S * .8, -s, GOLD)
    lettering(im, text, font, fill, (40, 14, 10), (24, 8, 12), (W / 2 - wide / 2 * S, 40 * S, W / 2 + wide / 2 * S, (212 if not small else 176) * S), arch)
    if small: lettering(im, small, 'ROCKEB.TTF', CREAM, (40, 14, 10), (24, 8, 12), (W / 2 - 330 * S, 184 * S, W / 2 + 330 * S, 222 * S))
    return worn(im, seed).resize((1024, 256), Image.LANCZOS)
def worn(im, seed):  # years of frost: the paint thins, chips along the boards
    W, H = im.size; a = np.asarray(im, float); n = noise(W, H, 46, seed + 9) + .8 * noise(W, H, 13, seed + 10); k = np.clip((n - .56) * 5, 0, 1)[..., None] * .75; a = a * (1 - k) + np.array((120, 96, 74.)) * k; y = np.arange(H) % (H // 4); a *= np.where(y < 3, .62, 1.)[:, None, None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
RED, TEAL, BLUE, PLUM, GREEN = ((166, 20, 26), (104, 8, 20)), ((14, 112, 118), (6, 62, 76)), ((30, 60, 138), (14, 26, 78)), ((104, 28, 104), (52, 12, 62)), ((30, 104, 62), (10, 56, 40))
B = [board('TICKETS', 'SHOWG.TTF', *RED, (206, 60, 30), GOLD, 1), board('GHOST TRAIN', 'RAVIE.TTF', *PLUM, (40, 96, 110), (196, 240, 190), 2, .16), board('POPCORN', 'SHOWG.TTF', *BLUE, (60, 110, 180), (255, 226, 130), 3, .2), board('TOFFEE APPLES', 'SNAP____.TTF', *GREEN, (70, 140, 60), (255, 120, 90), 4),
     board('HELTER SKELTER', 'SHOWG.TTF', *RED, (214, 90, 40), CREAM, 5), board('DODGEMS', 'BROADW.TTF', *BLUE, (90, 40, 140), (120, 232, 255), 6), board('HIGH STRIKER', 'GOUDYSTO.TTF', *TEAL, (190, 130, 40), GOLD, 7), board('LOG FLUME', 'SNAP____.TTF', *TEAL, (40, 150, 170), (222, 246, 255), 8, .16),
     board('PRIZES EVERY TIME', 'SHOWG.TTF', *RED, (226, 120, 40), (255, 226, 130), 9), board('HOT COCOA', 'COOPBL.TTF', (96, 48, 26), (52, 24, 16), (150, 90, 40), CREAM, 10), board('HOOK A DUCK', 'SNAP____.TTF', *TEAL, (50, 160, 160), (255, 214, 60), 11, .12), board('MOONLIGHT SWING', 'GOUDYSTO.TTF', *BLUE, (60, 70, 170), (250, 236, 180), 12)]
def disc(seed, top, low, rays=None):
    n = 512 * S; im = ground(n, n, top, low, seed, None); d = ImageDraw.Draw(im); c = n / 2
    if rays:
        for k in range(24): a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + .5) / 24; d.polygon([(c, c), (c + n * math.cos(a0), c + n * math.sin(a0)), (c + n * math.cos(a1), c + n * math.sin(a1))], fill=rays)
    return im, d, c
def ring(im, d, c, colour=GOLD): d.ellipse((c - 248 * S, c - 248 * S, c + 248 * S, c + 248 * S), outline=(80, 44, 14), width=18 * S); d.ellipse((c - 246 * S, c - 246 * S, c + 246 * S, c + 246 * S), outline=colour, width=11 * S)
def el(d, c, x, y, rx, ry, f, **k): d.ellipse((c + (x - rx) * S, c + (y - ry) * S, c + (x + rx) * S, c + (y + ry) * S), fill=f, **k)
def soft(im, c, x, y, r, colour, much):  # a blush of the brush
    n = im.size[0]; Y, X = np.mgrid[0:n, 0:n]; k = (np.exp(-(((X - c) / S - x) ** 2 + ((Y - c) / S - y) ** 2) / r ** 2) * much)[..., None]; a = np.asarray(im, float); return Image.fromarray((a * (1 - k) + np.array(colour, float) * k).clip(0, 255).astype(np.uint8))
def moonface():
    im, d, c = disc(21, (22, 36, 96), (10, 16, 54), (30, 50, 120)); el(d, c, 0, 6, 176, 176, (120, 84, 30)); el(d, c, 0, 0, 176, 176, (250, 224, 150))
    for x, y, r, k, m in ((-60, -80, 110, (255, 246, 206), .8), (70, 100, 120, (226, 166, 84), .7), (-86, 46, 40, (240, 120, 84), .6), (86, 46, 40, (240, 120, 84), .6)): im = soft(im, c, x, y, r, k, m)
    d = ImageDraw.Draw(im)
    for s in (-1, 1): d.arc((c + (s * 62 - 34) * S, c - 60 * S, c + (s * 62 + 34) * S, c + 12 * S), 195, 345, fill=(70, 34, 26), width=9 * S); d.arc((c + (s * 64 - 42) * S, c - 104 * S, c + (s * 64 + 42) * S, c - 30 * S), 215, 325, fill=(120, 74, 36), width=8 * S)
    d.arc((c - 24 * S, c - 26 * S, c + 24 * S, c + 42 * S), 20, 160, fill=(190, 124, 60), width=8 * S); d.chord((c - 82 * S, c - 10 * S, c + 82 * S, c + 122 * S), 12, 168, fill=(130, 22, 30)); d.chord((c - 74 * S, c - 6 * S, c + 74 * S, c + 92 * S), 20, 160, fill=(252, 246, 230)); ring(im, d, c); return im
def ghost():
    im, d, c = disc(22, (62, 26, 92), (18, 14, 50), (72, 36, 110)); body = [(-120, 190)] + [(-120 + 8 * math.sin(t * 5), 190 - 210 * t) for t in np.linspace(.1, 1, 12)] + [(116 * -math.cos(t), -20 - 160 * math.sin(t)) for t in np.linspace(0, math.pi, 30)] + [(116, 190)]; hem = [(116 - k * 14.75, 190 + (22 if k % 4 in (1, 2) else -14)) for k in range(17)]; d.polygon([(c + x * S, c + y * S) for x, y in body + hem], fill=(222, 240, 238))
    for x, y, r, k, m in ((-50, -100, 70, (255, 255, 255), .9), (80, 90, 90, (130, 170, 200), .7), (-62, 6, 30, (255, 150, 160), .7), (62, 6, 30, (255, 150, 160), .7)): im = soft(im, c, x, y, r, k, m)
    d = ImageDraw.Draw(im)
    for s in (-1, 1): el(d, c, s * 42, -48, 20, 30, (24, 18, 46)); el(d, c, s * 42 - 6, -60, 7, 9, (255, 255, 255))
    d.chord((c - 46 * S, c - 40 * S, c + 46 * S, c + 62 * S), 8, 172, fill=(60, 20, 60)); d.chord((c - 26 * S, c + 22 * S, c + 26 * S, c + 66 * S), 190, 350, fill=(230, 100, 120)); ring(im, d, c, (150, 226, 200)); return im
def owl():
    im, d, c = disc(23, (18, 92, 96), (8, 44, 60), (26, 112, 108)); el(d, c, 0, 40, 130, 160, (112, 70, 42)); el(d, c, 0, 90, 84, 100, (206, 164, 110))
    for j in range(5):
        for k in range(-3, 4): el(d, c, k * 26 + (13 if j % 2 else 0), 40 + j * 28, 13, 13, (150, 104, 62) if j % 2 else (176, 130, 82))
    for s in (-1, 1): d.polygon([(c + s * 128 * S, c - 176 * S), (c + s * 34 * S, c - 116 * S), (c + s * 122 * S, c - 60 * S)], fill=(92, 54, 34)); el(d, c, s * 56, -52, 62, 62, (240, 214, 150)); el(d, c, s * 54, -52, 46, 46, (255, 178, 40)); el(d, c, s * 50, -52, 28, 30, (22, 14, 20)); el(d, c, s * 50 - 10, -64, 9, 10, (255, 255, 255)); el(d, c, s * 142, 50, 34, 116, (86, 50, 34))
    d.polygon([(c - 18 * S, c - 28 * S), (c + 18 * S, c - 28 * S), (c, c + 22 * S)], fill=(240, 130, 36)); ring(im, d, c); return im
def fox():  # the ringmaster
    im, d, c = disc(24, (178, 30, 30), (110, 10, 24), (214, 66, 34)); d.polygon([(c - 150 * S, c + 256 * S), (c - 70 * S, c + 112 * S), (c + 70 * S, c + 112 * S), (c + 150 * S, c + 256 * S)], fill=(24, 40, 96)); d.polygon([(c - 40 * S, c + 112 * S), (c + 40 * S, c + 112 * S), (c, c + 230 * S)], fill=(246, 240, 226))
    for s in (-1, 1): d.polygon([(c + s * 128 * S, c - 116 * S), (c + s * 30 * S, c - 70 * S), (c + s * 112 * S, c + 6 * S)], fill=(206, 92, 28)); d.polygon([(c + s * 112 * S, c - 92 * S), (c + s * 62 * S, c - 62 * S), (c + s * 100 * S, c - 24 * S)], fill=(70, 28, 24)); d.polygon([(c, c + 130 * S), (c + s * 124 * S, c + 8 * S), (c + s * 100 * S, c - 66 * S), (c, c - 78 * S)], fill=(226, 112, 36)); d.polygon([(c, c + 130 * S), (c + s * 122 * S, c + 10 * S), (c + s * 40 * S, c + 14 * S)], fill=(250, 240, 220)); d.arc((c + (s * 52 - 24) * S, c - 30 * S, c + (s * 52 + 24) * S, c + 18 * S), 195, 345, fill=(30, 16, 20), width=9 * S); d.polygon([(c, c + 146 * S), (c + s * 58 * S, c + 124 * S), (c + s * 58 * S, c + 174 * S)], fill=(250, 200, 60))
    el(d, c, 0, 122, 18, 14, (26, 14, 18)); el(d, c, 0, -80, 104, 22, (20, 18, 30)); d.rectangle((c - 66 * S, c - 206 * S, c + 66 * S, c - 80 * S), fill=(26, 24, 40)); d.rectangle((c - 66 * S, c - 112 * S, c + 66 * S, c - 88 * S), fill=(206, 34, 34)); el(d, c, 0, -206, 66, 13, (44, 42, 62)); ring(im, d, c); return im
P = [worn(f(), 30 + k).resize((512, 512), Image.LANCZOS) for k, f in enumerate((moonface, ghost, owl, fox))]
A = Image.new('RGB', (2048, 2048), (60, 10, 14))
for k, b in enumerate(B): A.paste(b, ((k // 8) * 1024, (k % 8) * 256))
for k, p in enumerate(P): A.paste(p, (1024 + (k % 2) * 512, 1024 + (k // 2) * 512))
A.save(ROOT / 'Assets/Alpspace/Fair/Signs.png'); A.resize((1200, 1200), Image.LANCZOS).save(ROOT / 'output/fair/signs.jpg')
