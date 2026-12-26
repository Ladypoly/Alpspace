"""Paints the night round Midnight Fair: Milky Way, moonlit peaks standing in a sea of clouds, and the moon's face. -> Assets/Alpspace/Fair/FairSky.png (4096x1024, finer at the horizon, stored as root of light), FairMoon.png, stars.bytes"""
import math
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).resolve().parent.parent / "Assets/Alpspace/Fair"; W, H = 4096, 1024
MOON = np.array([-.5505, .4204, .7206]); MOON /= np.linalg.norm(MOON)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); G = np.random.default_rng(8).random((64, 64, 64)).astype(np.float32)
def noise(p):
    i = np.floor(p).astype(int); f = (p - i).astype(np.float32); f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + G[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o
def fbm(p, n=5, gain=.5): o, a, s = 0, 1.0, 0; return [(o := o + a * noise(p * 2 ** k + 17.3 * k), s := s + a, a := a * gain) for k in range(n)][-1][0] / s
def ridge(p, n=5): o, a, s = 0, 1.0, 0; return [(o := o + a * (1 - np.abs(2 * noise(p * 2 ** k + 9.1 * k) - 1)), s := s + a, a := a * .5) for k in range(n)][-1][0] / s
v = 1 - (np.arange(H) + .5) / H; e = np.where(v > .30, ((np.maximum(v, .3) - .30) / .70) ** 2, -((.30 - np.minimum(v, .3)) / .385) ** 2) * math.pi / 2; az = ((np.arange(W) + .5) / W - .5) * 2 * math.pi
E, A = np.meshgrid(e, az, indexing="ij"); D = np.stack([np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E)], -1); up = np.clip(D[..., 1], 0, 1)
def base(d):
    to = np.clip(d @ MOON, 0, 1); t4 = to ** 4; mix = lambda a, b, t: np.array(a) * (1 - t[..., None]) + np.array(b) * t[..., None]; c = mix((.074, .118, .250), (.024, .042, .125), sm(-.02, .30, d[..., 1])); t = sm(.18, .95, np.clip(d[..., 1], 0, 1))[..., None]; c = c * (1 - t) + np.array((.0075, .0125, .046)) * t
    return c + np.array((.060, .105, .225)) * (t4 ** 4)[..., None] + np.array((.07, .10, .14)) * (t4 ** 12)[..., None]
C = base(D)
# Milky Way: a band round a tilted pole, bright cloud with dark lanes
P = np.array([.62, .38, .68]); P /= np.linalg.norm(P); s = D @ P; wob = fbm(D * 3 + 5, 4) - .5; band = np.exp(-((s + wob * .16) / .13) ** 2); n1, n2 = fbm(D * 7 + 3, 6, .56), fbm(D * 15 + 30, 5, .55); lane = sm(.46, .62, fbm(D * np.array([6, 6, 6]) + 60, 6, .6)) * np.exp(-((s + wob * .16 - .01) / .06) ** 2); mw = band * (.35 + 1.5 * sm(.35, .75, n1)) * (1 - .75 * lane)
C += (np.array((.055, .062, .105)) * mw[..., None] + np.array((.075, .045, .055)) * (mw ** 2 * sm(.45, .75, n2))[..., None]) * sm(.02, .28, up)[..., None]
# the smallest stars, as dust
r = np.random.default_rng(3); dust = r.random((H, W)) ; C += ((dust > .9985 - .0035 * np.clip(mw, 0, 1)) * r.random((H, W)) * .16 * sm(.05, .3, up))[..., None] * np.array((.85, .92, 1.0))
# thin high cloud near the moon
veil = sm(.50, .78, fbm(np.stack([D[..., 0] / (up + .22), D[..., 2] / (up + .22), 0 * up], -1) * np.array([1.1, 2.6, 1]) + 11, 6)) * sm(.03, .2, up) * (1 - sm(.55, .9, up)); near = np.clip(D @ MOON, 0, 1) ** 8; C = C * (1 - .30 * veil[..., None]) + (veil * (.010 + .12 * near ** 3))[..., None] * np.array((.70, .85, 1.12))
# the sea of clouds: a plane far below, lit by the moon
low = np.clip(-D[..., 1], .0015, 1); q = np.stack([D[..., 0] / low, D[..., 2] / low, 0 * low], -1); fade = sm(.004, .05, low); big, mid_ = fbm(q * .22 + 4, 5), fbm(q * .75 + 9, 5); hgt = big * .65 + mid_ * .35; off = np.array([MOON[0], MOON[2], 0]) / math.hypot(MOON[0], MOON[2]); lee = fbm(q * .22 + 4 + off * .035, 5) * .65 + fbm(q * .75 + 9 + off * .06, 5) * .35; lit = np.clip(.5 + (hgt - lee) * 7, 0, 1.25); azm = np.clip((D[..., 0] * off[0] + D[..., 2] * off[1]) / np.sqrt(D[..., 0] ** 2 + D[..., 2] ** 2 + 1e-9), -1, 1); path = np.clip(azm, 0, 1) ** 14
sea = np.array((.050, .080, .175)) * (.7 + .8 * hgt)[..., None] + np.array((.135, .185, .315)) * (lit * (.55 + .9 * path) * sm(.30, .62, hgt))[..., None]; haze = base(np.stack([D[..., 0], 0 * up + .012, D[..., 2]], -1)); sea = haze * (1 - fade[..., None]) + sea * fade[..., None]; C = np.where((D[..., 1] < 0)[..., None], sea, C)
# peaks: a real range of mountains, looked at from 700 m above the clouds. Kilometres; every column of the picture walks outwards and keeps what stands higher than all before it
def land(x, z):
    p = np.stack([x, z, 0 * x + 3.7], -1); w = np.stack([fbm(p * .2 + 40, 3), fbm(p * .2 + 80, 3), 0 * x], -1) - .5; q = p + w * 2.6; where = sm(.44, .66, fbm(p * .06 + 12, 3)); o, a, k = 0, 1.0, 1.0
    for i in range(7): r_ = (1 - np.abs(2 * noise(q * .125 * 2 ** i + 13.1 * i) - 1)) ** 2; o = o + a * r_ * k; k = np.clip(r_ * 1.6, 0, 1); a *= .42
    return where * sm(13, 21, np.hypot(x, z)) * (o / 1.55) ** 1.5 * 6.0 - .30
far = (12 * 1.0021 ** np.arange(800)).astype(np.float32); R, AZ = np.meshgrid(far, az, indexing="ij"); X, Z = R * np.sin(AZ), R * np.cos(AZ); Y = land(X, Z); dl = .07; gx, gz = (land(X + dl, Z) - Y) / dl, (land(X, Z + dl) - Y) / dl; nn = np.sqrt(1 + gx * gx + gz * gz)
ang = np.arctan2(np.maximum(Y, 0) - .7, R); top = np.maximum.accumulate(ang, 0); lam = np.clip((-gx * MOON[0] + MOON[1] - gz * MOON[2]) / nn, 0, 1); steep = 1 / nn; rocky = sm(.74, .58, steep + (fbm(np.stack([X, Z, Y * 2], -1) * 3.1, 4) - .5) * .5); foggy = 1 - np.exp(-R / 55); lowmist = np.exp(-np.maximum(Y, 0) / .22)
snow_ = np.array((.050, .080, .185)) * .7 + np.array((.44, .54, .76)) * lam[..., None]; stone = np.array((.014, .022, .055)) + np.array((.060, .080, .135)) * lam[..., None]; col = snow_ * (1 - rocky[..., None]) + stone * rocky[..., None]
for i in range(W):
    k = np.searchsorted(top[:, i], e); ok = (k < len(far)); rows = np.nonzero(ok)[0]; kk = k[rows]; up_ = Y[kk, i] > 0; rows, kk = rows[up_], kk[up_]
    if len(rows) == 0: continue
    hz = haze[rows, i]; m = np.clip(foggy[kk, i] + lowmist[kk, i] * .9, 0, 1)[:, None]; C[rows, i] = col[kk, i] * (1 - m) + hz * m
soft = (np.roll(C, 1, 1) + np.roll(C, -1, 1) + np.roll(C, 1, 0) + np.roll(C, -1, 0)) * .125 + C * .5; sel = ((E > -.02) & (E < .2))[..., None]; C = np.where(sel, soft, C); C = np.clip(C, 0, .549); r2 = np.random.default_rng(1).random((H, W, 1)) - .5; Image.fromarray(np.clip(np.sqrt(C / .55) * 255 + .5 + r2 * .9, 0, 255).astype(np.uint8)).save(OUT / "FairSky.png")
# the moon's face
n = 512; x, y = np.meshgrid(np.linspace(-1, 1, n) * 1.02, np.linspace(1, -1, n) * 1.02); rr = np.hypot(x, y); z = np.sqrt(np.clip(1 - rr * rr, 0, 1)); p = np.stack([x, y, z], -1); sea_ = sm(.47, .62, fbm(p * 1.55 + 21, 5)) * .42; m = 1 - sea_ + (fbm(p * 9 + 2, 4) - .5) * .28; rg = np.random.default_rng(4)
for _ in range(70):
    c = rg.normal(size=3); c[2] = abs(c[2]); c /= np.linalg.norm(c); w = rg.uniform(.012, .05) * (2.2 if rg.random() < .1 else 1); d = np.linalg.norm(p - c, axis=-1) / w; m += np.exp(-((d - 1) / .25) ** 2) * .10 - np.exp(-(d / .8) ** 2) * .09 + np.exp(-d / 3) * .05
m = np.clip(m * (.80 + .20 * z ** .5), 0, 1.1) / 1.1; Image.fromarray((np.stack([m, m * .985, m * .94], -1) ** (1 / 2.2) * 255).astype(np.uint8)).save(OUT / "FairMoon.png")
# the stars one can count: direction, size as an angle, own number, colour
k = 1100; d = rg.normal(size=(k * 3, 3)); d[:, 1] = np.abs(d[:, 1]); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d[(d[:, 1] > .03) & (d @ MOON < .985)][:k]; mag = rg.random(len(d)) ** 5; size = .0011 + .0024 * mag; t = rg.random(len(d))[:, None]; col = ((1 - t) * np.array([.72, .84, 1.0]) + t * np.array([1.0, .90, .74])) * (.30 + .95 * mag)[:, None]
np.column_stack([d, size, rg.random(len(d)), col]).astype("<f4").tofile(OUT / "stars.bytes"); print("sky, moon,", len(d), "stars")
