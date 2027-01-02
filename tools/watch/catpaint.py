"""Paints the cat's cloth: sewn on patches with their seams, panels, gathers. Flat pictures of half the body, an ear, the tail and a paw, in E:/ClaudeWork/alpspace_watch/cat_*.png. python catpaint.py"""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, zoom; from catshape import *
OUT = 'E:/ClaudeWork/alpspace_watch/'; rng = np.random.default_rng(7)
c3 = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
FUR, WARM, PALE, DARK, AMBER, NOSE, INK, RUST = map(c3, ("8d857b", "a48c6e", "efe5d2", "3b322f", "e9a62b", "a9615a", "1b1a20", "b9733f"))
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def noise(h, w, cells, seed): return zoom(np.random.default_rng(seed).random((max(2, int(cells[0])) + 3, max(2, int(cells[1])) + 3)), (h / (max(2, int(cells[0])) + 2), w / (max(2, int(cells[1])) + 2)), order=3)[:h, :w]
class Cloth:
    def __init__(s, h, w, base): s.c = np.broadcast_to(base, (h, w, 3)).copy(); s.h, s.w = h, w
    def over(s, m, c): m = np.clip(m, 0, 1)[..., None]; s.c = s.c * (1 - m) + np.asarray(c) * m
    def dim(s, m, k): s.c *= (1 - np.clip(m, 0, 1) * (1 - k))[..., None]
    def patch(s, d, run, col, px, thread=None, puff=.10, sew=True, soft=1.):
        """d: metres to its edge, negative inside; run: metres along the edge, for the stitches"""
        s.dim(np.exp(-np.clip(d, 0, None) / .014) * (d > 0) * .45, .55) # its thickness throws a little shadow
        s.over(ss(px * soft, -px * soft, d), col); s.dim(ss(-.05, 0, d) * (d <= 0), 1 - puff) # pulled in towards the seam
        if sew: s.stitch(np.abs(d + .020), run, thread if thread is not None else np.clip(np.asarray(col) * .55 + .25, 0, 1), px)
    def stitch(s, off, run, col, px, wide=.0042, step=.040): on = np.clip((.60 - np.abs((run / step) % 1 - .5) * 2) * step / px + .5, 0, 1); s.dim(ss(.012, .004, off) * .25, .6); s.over(ss(wide + px, wide - px * .3, off) * on, col)
    def finish(s, name, weave=.03):
        h, w = s.h, s.w; y, x = np.mgrid[0:h, 0:w]; s.c *= (1 + weave * (np.sin(x * 2.1) * np.sin(y * 2.1)))[..., None]; s.c *= (1 + .10 * (noise(h, w, (h / 190, w / 190), 3) - .5) + .07 * (noise(h, w, (h / 45, w / 45), 4) - .5))[..., None]
        Image.fromarray((np.clip(s.c, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).resize((w // 2, h // 2), Image.LANCZOS).save(OUT + f'cat_{name}.png'); print(name, w // 2, h // 2)
def line(X, Z, pts, r0, r1):
    """distance to a stripe that runs through pts and thins from r0 to r1, and how far along"""
    P = np.array(pts, float); best = np.full(X.shape, 9.); run = np.zeros(X.shape); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; e = b - a; t = np.clip(((X - a[0]) * e[0] + (Z - a[1]) * e[1]) / (e @ e), 0, 1); u = (L[i] + t * (L[i + 1] - L[i])) / L[-1]; rad = r1 + (r0 - r1) * np.sin(np.pi * np.clip(.18 + .82 * u, 0, 1)) ; d = np.hypot(X - a[0] - t * e[0], Z - a[1] - t * e[1]) - rad; m = d < best; best = np.where(m, d, best); run = np.where(m, u * L[-1], run)
    return best, run
curve = lambda pts, n=14: spline(np.array(pts, float), np.linspace(0, 1, n))
def ell(X, Z, x, z, rx, rz, tilt=0, p=2.): c, s = np.cos(tilt), np.sin(tilt); u, w = ((X - x) * c + (Z - z) * s) / rx, (-(X - x) * s + (Z - z) * c) / rz; k = (np.abs(u) ** p + np.abs(w) ** p) ** (1 / p); return (k - 1) * min(rx, rz) * .5 * (1 + 1 / np.maximum(k, .5)) ** 1, np.arctan2(w, u) * (rx + rz) / 2
def coat():
    W = H = 2800; a = (np.arange(W) + .5) / W * np.pi; v = (np.arange(H) + .5) / H; ga, gv = np.linspace(0, np.pi, 260), np.linspace(0, 1, 260); G = body(ga[None], gv[:, None]); up = lambda q: zoom(q, (H / 260, W / 260), order=1)
    X3, Y3, Z = (up(G[..., i]) for i in range(3)); A, VV = np.meshgrid(a, v); R = np.hypot(X3, Y3); S = A * np.clip(R, .05, 9) # metres round from the nose line at that height
    F = A * 1.42; px = 1.42 * np.pi / W; t = Cloth(H, W, FUR)
    n = noise(H, W, (9, 12), 1); warm = np.exp(-((Z - 3.3) / .55) ** 2) * ss(1.9, .6, A); t.over(warm * (.55 + .3 * n), WARM); t.over(ss(2.75, 2.15, Z + .25 * (n - .5)) * .55, PALE); t.over(ss(4.1, 4.6, Z) * .35, WARM); t.over(ss(2.2, 3.1, A) * .25, DARK)
    # long tabby bands round the back, sewn in
    for z0, r in ((3.02, .065), (3.38, .07), (3.74, .065), (4.06, .05)): t.patch(*line(F, Z, curve([(2.02, z0 + .03), (2.7, z0 - .05), (3.5, z0 + .02), (4.6, z0)]), r, .01), DARK * .6 + FUR * .4, px)
    # ruff: pale cheeks that stand out to the side, two dark bands across them
    t.patch(*ell(F, Z, .98, 2.96, .66, .40, .22, 2.4), PALE * .93, px)
    t.patch(*line(F, Z, curve([(.72, 3.50), (1.02, 3.30), (1.30, 3.06), (1.50, 2.78)]), .050, .010), DARK, px); t.patch(*line(F, Z, curve([(.62, 3.26), (.84, 3.06), (1.04, 2.84), (1.18, 2.60)]), .045, .010), DARK, px)
    # forehead: a mask of warmer cloth, rows of dark spots, small towards the middle
    t.patch(*ell(F, Z, 0, 3.98, .74, .36, 0, 2.5), WARM * 1.04, px)
    for x, z, r in ((.0, 4.16, .038), (.17, 4.12, .042), (.35, 4.06, .042), (.53, 3.97, .036), (.085, 3.99, .036), (.26, 3.94, .038), (.44, 3.86, .030)): t.patch(*ell(F, Z, x, z, r, r * 1.25), DARK, px, sew=False, puff=.02)
    # eyes: pale rim, amber, a round pupil, and the heavy straight lid that makes a manul look at you like that
    d, run = ell(F, Z, .47, 3.60, .245, .215); t.patch(d, run, PALE, px); d, run = ell(F, Z, .46, 3.585, .178, .168); t.patch(d, run, INK, px, sew=False); e, _ = ell(F, Z, .46, 3.585, .158, .148); rim = np.hypot(F - .46, Z - 3.585) / .15
    col = AMBER * (1.08 - .42 * ss(.55, 1., rim))[..., None] * np.array([1, 1, 1]); t.over(ss(px, -px, e), np.clip(col + .12 * ss(3.60, 3.46, Z)[..., None], 0, 1)); t.over(ss(px, -px, ell(F, Z, .445, 3.59, .070, .074)[0]), INK); t.over(ss(px, -px, ell(F, Z, .49, 3.645, .026, .026)[0]), (1, 1, 1)); t.over(ss(px, -px, ell(F, Z, .405, 3.535, .012, .012)[0]) * .8, (1, 1, 1))
    lid = (Z - (3.672 + .16 * (F - .46) * np.clip(1.2 - F, 0, 1))); inside = ell(F, Z, .47, 3.60, .245, .215)[0]; t.patch(np.maximum(-lid, inside), F, WARM * .82, px, sew=False, puff=.25); t.over(ss(.011 + px, .011 - px, np.abs(lid)) * ss(0, -px * 3, inside), INK)
    t.patch(*line(F, Z, curve([(.27, 3.50), (.20, 3.36), (.17, 3.24)], 8), .022, .008), DARK, px, sew=False)
    # muzzle: two pale pads, the nose, the mouth, whiskers of thick thread laid down on the cloth
    t.patch(*ell(F, Z, .19, 3.05, .235, .185, -.12), PALE, px); t.patch(*ell(F, Z, 0, 2.80, .15, .10), PALE * .97, px)
    tri = np.maximum(np.abs(F) * .80 + (3.285 - Z) * .62 - .088, Z - 3.285 - .018 * np.cos(F * 20)); t.patch(tri, F, NOSE, px, sew=False, puff=.25); t.over(ss(px, -px, ell(F, Z, .035, 3.262, .018, .009)[0]) * .6, (1, .9, .86))
    for pts, w in (([(0, 3.15), (0, 3.02)], .010), (curve([(0, 3.02), (.07, 2.945), (.17, 2.935), (.255, 2.985)]), .010)): d, _ = line(F, Z, pts, w, w * .8); t.over(ss(px, -px, d), INK)
    for x, z in ((.16, 3.10), (.24, 3.06), (.15, 3.03), (.25, 3.13), (.30, 3.00)): t.over(ss(px, -px, ell(F, Z, x, z, .011, .011)[0]), DARK)
    for p in (((.25, 3.13), (.55, 3.20), (.93, 3.20)), ((.24, 3.06), (.56, 3.06), (.97, 2.99)), ((.30, 3.00), (.55, 2.93), (.88, 2.79))): d, run = line(F, Z, curve(p), .0075, .003); t.dim(ss(.022, 0, d) * .35, .6); t.over(ss(px, -px, d) * (.8 + .2 * np.cos(run * 420)), (.98, .96, .92))
    # the panels' seams: a folded tape with a row of stitches on each side
    g = np.abs((A * GORES / (2 * np.pi)) % 1 - .5) * 2 * np.pi / GORES * np.clip(R, .05, 9); t.dim(np.exp(-g / .06) * .30, .6); t.dim(ss(.006, .001, g), .45); t.stitch(np.where(R > .22, np.abs(g - .016), 9), Z * 1.15, PALE * .8, px * 1.0); t.patch(R - .20, A * .2, c3('7a3b2c'), px * 1.5)
    for z0 in (2.45, 4.22): d = np.abs(Z - z0); t.dim(ss(.06, 0, d) * .2, .6); t.dim(ss(.006, .001, d), .5); t.stitch(np.abs(d - .016), S, PALE * .8, px)
    # gathers above the ring, the hem with its lacing holes, and where the ropes hold on
    t.dim(ss(2.45, 2.02, Z) * (.5 + .5 * np.cos(A * 48 + 2 * n)) * .55, .5); hem = ss(2.012, 1.998, Z); t.over(hem, c3("7a3b2c")); t.stitch(np.abs(Z - 1.997), A * .5, PALE, px)
    for k in range(6): t.over(ss(.014, .011, np.hypot((A - (k + .5) * np.pi / 6) * .46, (Z - 1.968))), c3("c9a25a")); t.over(ss(.007, .005, np.hypot((A - (k + .5) * np.pi / 6) * .46, (Z - 1.968))), INK)
    for k in range(4): x = (k + .5) * np.pi / 4; d, run = ell((A - x) * np.clip(R, .05, 9), Z, 0, 2.665, .085, .075); t.patch(d, run, c3("7a3b2c"), px)
    t.finish("coat")
def ear():
    H, W = 700, 1400; y, x = np.mgrid[0:H, 0:W]; th = (x % 700 + .5) / 700 * np.pi; rho = (y + .5) / H; front = x < 700; X = .32 * rho * np.cos(th); Z = .44 * rho * np.sin(th); px = .0012; t = Cloth(H, W, FUR * .92); t.over(ss(.7, 1, rho) * .8, DARK); m = Cloth(H, W, PALE); d, run = ell(X, Z, 0, .15, .20, .20); m.over(ss(.02, -.05, d) * .8, NOSE * .5 + PALE * .5)
    for k in range(7): a = .5 + k * .35; q = np.abs(th - a) * rho * .35; m.over(ss(.012, .002, q) * ss(.9, .3, rho), (1, .98, .94))
    m.over(ss(.80, .84, rho), DARK * .7 + FUR * .3); m.stitch(np.abs(rho - .78) * .38, th * .36, PALE * .7, px); t.c = np.where(front[..., None], m.c, t.c); t.stitch(np.abs(rho - .92) * .38, th * .36, PALE * .7, px); t.finish("ear")
def tail_():
    H, W = 400, 2400; y, x = np.mgrid[0:H, 0:W]; u = (x + .5) / W * 2.9; w = (y + .5) / H * 1.05; n = noise(H, W, (3, 10), 5); t = Cloth(H, W, FUR); t.over(.35 * n, WARM)
    for k in range(6): d = np.abs(u - .55 - k * .36) - .055 - .012 * np.sin(w * 6 + k); t.patch(d, w, DARK, .0013)
    t.patch(2.62 - u, w, DARK, .0013); t.finish("tail")
def paw():
    H = W = 500; y, x = np.mgrid[0:H, 0:W]; u, w = (x + .5) / W - .5, (y + .5) / H; t = Cloth(H, W, PALE * .97); t.over(ss(.55, .9, w), FUR); [t.over(ss(.014, .008, np.abs(u - k * .11)) * ss(.42, .30, w), DARK) for k in (-1, 0, 1)]; t.stitch(np.abs(w - .6) * .4, u, DARK, .0012); t.finish("paw")
if __name__ == "__main__": coat(); ear(); tail_(); paw()
