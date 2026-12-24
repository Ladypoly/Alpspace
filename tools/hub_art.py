"""Original 2D art for the hub (posters, boards, rugs, pads, flag, menu), drawn with numpy. Run in Blender; writes output/hub/art/*.png."""
import bpy, sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
D = os.path.join(L.WORK, 'art'); os.makedirs(D, exist_ok=True)
def hx(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
RED, YEL, BLU, MAG = hx('FF3D2E'), hx('FFC21A'), hx('1FB6FF'), hx('FF4FA0')
NAVY, INK, CREAM, WHITE, ORG, TEAL, PURP = hx('1B2F6B'), hx('151A33'), hx('FFF1DC'), hx('FBFAF5'), hx('FF8A2A'), hx('18C7B5'), hx('6A3FB5')
SS = 2
class C:
    """Canvas in unit coordinates: x 0..w, y 0..h, y up."""
    def __init__(s, w, h, px, bg):
        s.w, s.h = w, h; s.W, s.H = int(w * px * SS), int(h * px * SS); s.k = px * SS
        y, x = np.mgrid[0:s.H, 0:s.W].astype(np.float32); s.X = (x + .5) / s.k; s.Y = (y + .5) / s.k
        s.a = np.zeros((s.H, s.W, 3), np.float32); s.a[:] = s.col(bg)
    def col(s, c, b=(slice(None), slice(None))): return c(s.X[b], s.Y[b]) if callable(c) else c
    def paint(s, m, c, b, al=1.0):
        m = (m * al)[..., None]; s.a[b] = s.a[b] * (1 - m) + s.col(c, b) * m
    def poly(s, loops, c, al=1.0):
        if not isinstance(loops[0][0], (tuple, list)): loops = [loops]
        P = [p for l in loops for p in l]; x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
        b = (slice(max(0, int(y0 * s.k)), max(0, min(s.H, int(y1 * s.k) + 2))), slice(max(0, int(x0 * s.k)), max(0, min(s.W, int(x1 * s.k) + 2))))
        X, Y = s.X[b], s.Y[b]; m = np.zeros(X.shape, bool)
        if not m.size: return
        for l in loops:
            for (ax, ay), (bx, by) in zip(l, l[1:] + l[:1]):
                if ay == by: continue
                m ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        s.paint(m.astype(np.float32), c, b, al)
    def circ(s, x, y, r, c, r2=0, al=1.0, sx=1):
        d = np.hypot((s.X - x) / sx, s.Y - y); s.paint(((d < r) & (d >= r2)).astype(np.float32), c, (slice(None), slice(None)), al)
    def line(s, pts, w, c, al=1.0):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            l = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / l * w / 2, (bx - ax) / l * w / 2
            s.poly([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], c, al)
        for x, y in pts: s.poly([(x + w / 2 * math.cos(t * math.pi / 6), y + w / 2 * math.sin(t * math.pi / 6)) for t in range(12)], c, al)
    def text(s, t, x, y, h, c, sp=.1, shear=.12, out=None, oc=None, width=None):
        W = B.text_width(t, sp); 
        if width: h = width / W
        for pas in ((1, 0) if out else (0,)):
            p = x - W * h / 2
            for ch in t:
                w, o, ho = B.GL[ch]; m = lambda q: (p + (q[0] + shear * (q[1] - .5)) * h, y + q[1] * h)
                if pas: s.poly([m(q) for q in B.inset(o, -out)], oc)
                else: s.poly([[m(q) for q in l] for l in [o] + ho], c)
                p += (w + sp) * h
    def star(s, x, y, r, c, rot=90, k=.45, n=5, al=1.0):
        s.poly([(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(rot + i * 180 / n)), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)], c, al)
    def grain(s, a=.04, seed=1):
        r = np.random.default_rng(seed); g = r.normal(0, a, (s.H // 4, s.W // 4)); s.a *= 1 + np.repeat(np.repeat(g, 4, 0), 4, 1)[:s.H, :s.W, None] if (s.H % 4 == 0 and s.W % 4 == 0) else 1
    def save(s, n):
        a = np.clip(s.a[:s.H // SS * SS, :s.W // SS * SS].reshape(s.H // SS, SS, s.W // SS, SS, 3).mean((1, 3)), 0, 1); h, w = a.shape[:2]
        o = np.ones((h, w, 4), np.float32); o[..., :3] = a; im = bpy.data.images.new(n, w, h); im.pixels.foreach_set(o.ravel()); im.filepath_raw = os.path.join(D, n + '.png'); im.file_format = 'PNG'; im.save(); print('art', n, w, h)
def grad(c0, c1, y0, y1, ax=1):
    return lambda X, Y: c0 + (c1 - c0) * np.clip(((Y if ax else X) - y0) / (y1 - y0), 0, 1)[..., None]
def peaks(c, seed, y, amp, col, snow=None, n=7, w=None):
    """A mountain range with snow caps."""
    R = random.Random(seed); w = w or c.w; xs = [w * (i + R.uniform(-.25, .25)) / n for i in range(-1, n + 2)]; 
    for x in xs:
        h = amp * R.uniform(.55, 1); b = h * R.uniform(.75, 1.05); px = x + R.uniform(-.1, .1) * b
        c.poly([(x - b, y), (px, y + h), (x + b, y)], col)
        c.poly([(px, y + h), (x + b, y), (x + b * .1, y), (px + b * .1, y + h * .5)], col * .78)
        if snow is not None:
            f = .42; a = lambda t: (px + (x - b - px) * t, y + h * (1 - t)); d = lambda t: (px + (x + b - px) * t, y + h * (1 - t))
            c.poly([(px, y + h), a(f), (a(f)[0] + b * .12, a(f)[1] + h * .1), (px - b * .08, y + h * .52), (px + b * .04, y + h * .66), (px + b * .16, y + h * .5), (d(f)[0] - b * .1, d(f)[1] + h * .08), d(f)], snow)
            c.poly([(px, y + h), (px + b * .04, y + h * .66), (px + b * .16, y + h * .5), (d(f)[0] - b * .1, d(f)[1] + h * .08), d(f)], snow * np.array([.72, .8, .95], np.float32))
def rider(c, x, y, s, rot, suit, board, skin=CREAM):
    """A snowboarder in the air, grabbing the board."""
    r = math.radians(rot); m = lambda p: (x + s * (p[0] * math.cos(r) - p[1] * math.sin(r)), y + s * (p[0] * math.sin(r) + p[1] * math.cos(r)))
    def l(pts, w, col): c.line([m(p) for p in pts], w * s, col)
    l([(-1.05, .1), (-.85, 0), (.85, 0), (1.05, .1)], .13, board)
    l([(-.42, .1), (-.5, .5), (-.12, .72)], .24, INK); l([(.42, .1), (.55, .5), (.1, .72)], .24, INK)
    l([(0, .72), (-.18, 1.3)], .38, suit); l([(-.16, 1.25), (-.6, 1.05), (-.55, .2)], .17, suit); l([(-.2, 1.3), (.3, 1.55), (.75, 1.9)], .17, suit)
    l([(-.55, .2), (-.55, .15)], .2, WHITE); l([(.75, 1.9), (.78, 1.93)], .2, WHITE)
    hx_, hy = m((-.32, 1.68)); c.circ(hx_, hy, .24 * s, INK); l([(-.5, 1.68), (-.2, 1.7)], .15, ORG)
def emblem(c, x, y, s, col, col2):
    c.poly([(x - s, y - .55 * s), (x - .1 * s, y + .75 * s), (x + .22 * s, y + .3 * s), (x + .42 * s, y + .5 * s), (x + s, y - .55 * s)], col)
    c.poly([(x - .1 * s, y + .75 * s), (x - .42 * s, y + .29 * s), (x - .22 * s, y + .16 * s), (x - .1 * s, y + .32 * s), (x + .05 * s, y + .1 * s), (x + .22 * s, y + .3 * s)], col2)
    c.star(x + .72 * s, y + .78 * s, .24 * s, col2)

def main():
    W, H = 1, 1.42
    c = C(W, H, 420, grad(ORG, PURP * .8, .35, 1.42)); c.circ(.62, .86, .24, grad(YEL, MAG, .62, 1.1)); peaks(c, 3, .25, .62, NAVY, WHITE, 3); c.poly([(0, .0), (0, .33), (.4, .38), (1, .22), (1, 0)], CREAM); c.poly([(0, 0), (0, .2), (.5, .3), (1, .1), (1, 0)], hx('B7CDF5'))
    rider(c, .36, .74, .19, -28, MAG, YEL); c.text('ALPSPACE', .5, .06, .15, MAG, width=.84, out=.1, oc=INK); c.grain(); c.save('poster0')
    c = C(W, H, 420, YEL); 
    for i in range(12): c.poly([(.5, .78), (.5 + 2 * math.cos(math.radians(i * 30)), .78 + 2 * math.sin(math.radians(i * 30))), (.5 + 2 * math.cos(math.radians(i * 30 + 15)), .78 + 2 * math.sin(math.radians(i * 30 + 15)))], ORG)
    c.star(.5, .8, .5, INK); c.star(.5, .8, .43, MAG); rider(c, .5, .62, .2, 24, TEAL, WHITE); c.poly([(0, 0), (1, 0), (1, .3), (0, .24)], INK); c.text('TRICKS', .5, .06, .16, YEL, width=.8); c.grain(); c.save('poster1')
    c = C(W, H, 420, grad(hx('0E8FD8'), hx('0B1D4E'), .3, 1.3)); c.circ(.3, 1.12, .12, CREAM); c.circ(.35, 1.15, .11, hx('0B2A66')); R = random.Random(4)
    for i in range(40): c.circ(R.random(), .7 + .7 * R.random(), .003 + .003 * R.random(), WHITE)
    peaks(c, 9, .3, .75, hx('16469A'), WHITE, 2); c.poly([(0, 0), (0, .36), (.6, .3), (1, .38), (1, 0)], WHITE); c.line([(.62, .92), (.5, .74), (.62, .6), (.44, .47), (.58, .34)], .02, MAG); c.text('RIDE', .5, .07, .2, BLU, width=.72, out=.09, oc=INK); c.grain(); c.save('poster2')
    c = C(W, H, 420, RED)
    for i in range(10):
        for j in range(5):
            if (i + j) % 2 == 0: c.poly([(i * .1 + .02 * j, 1.42 - j * .1), (i * .1 + .1 + .02 * j, 1.42 - j * .1), (i * .1 + .12 + .02 * j, 1.32 - j * .1), (i * .1 + .02 + .02 * j, 1.32 - j * .1)], WHITE if j < 4 else CREAM)
    for k in range(5): c.poly([(-.1, .3 + k * .13), (1.1, .52 + k * .13), (1.1, .56 + k * .13), (-.1, .33 + k * .13)], INK if k % 2 else ORG)
    rider(c, .52, .52, .22, -14, WHITE, INK); c.poly([(0, 0), (1, 0), (1, .34), (0, .26)], INK); c.text('RACE', .5, .06, .2, WHITE, width=.72); c.grain(); c.save('poster3')
    c = C(W, H, 420, grad(CREAM, TEAL, .4, 1.3)); peaks(c, 21, .28, .5, hx('2B7F8E'), WHITE, 3); c.line([(-.05, 1.1), (1.05, 1.32)], .012, INK); c.line([(.5, 1.21), (.5, 1.05)], .025, INK)
    c.poly([(.27, .72), (.73, .72), (.77, .8), (.75, 1.0), (.68, 1.05), (.32, 1.05), (.25, 1.0), (.23, .8)], MAG); c.poly([(.29, .84), (.485, .84), (.485, 1.0), (.31, 1.0)], INK); c.poly([(.515, .84), (.71, .84), (.69, 1.0), (.515, 1.0)], INK); c.poly([(0, 0), (1, 0), (1, .28), (0, .28)], MAG); c.text('LIFT', .5, .06, .16, CREAM, width=.5); c.grain(); c.save('poster4')
    # menu board
    c = C(1.3, 1, 400, hx('1E2422')); r = np.random.default_rng(3); g = np.repeat(np.repeat(r.normal(0, .02, (c.H // 8, c.W // 8)), 8, 0), 8, 1); c.a[:g.shape[0], :g.shape[1]] += g[..., None]
    ch = CREAM * .92; c.text('CAFE', .42, .72, .16, YEL); c.text('ICE TEA'.replace(' ', 'T')[:3], .36, .5, .1, ch); c.text('SPICED', .43, .33, .1, ch); c.text('PIE', .33, .16, .1, ch)
    for y in (.55, .38, .21): c.line([(.72, y), (.86, y)], .008, ch, .6); c.star(.94, y, .035, MAG)
    c.poly([(1.02, .5), (1.2, .5), (1.18, .28), (1.04, .28)], ch); c.circ(1.22, .4, .055, ch, .035); [c.line([(1.07 + .04 * i + .012 * math.sin(k), .55 + .03 * k) for k in range(6)], .01, ch, .8) for i in range(3)]; c.save('menu')
    # snowboards: x across 0..1, y along 0..5
    def bd(n, bg, f): c = C(1, 5, 100, bg); f(c); c.grain(.02); c.save('board' + str(n))
    def b0(c): peaks(c, 5, 1.2, 1.9, PURP, WHITE, 2); c.circ(.5, 3.6, .33, YEL); c.poly([(0, 0), (0, 1.3), (1, 1.05), (1, 0)], WHITE); c.star(.5, .62, .3, MAG); c.text('ALP', .5, 4.2, .3, WHITE, width=.7)
    bd(0, grad(ORG, MAG, .5, 4), b0)
    def b1(c):
        for k in range(9): c.poly([(0, k * .55), (.25, k * .55 + .28), (.5, k * .55), (.75, k * .55 + .28), (1, k * .55), (1, k * .55 + .22), (.75, k * .55 + .5), (.5, k * .55 + .22), (.25, k * .55 + .5), (0, k * .55 + .22)], [WHITE, BLU, TEAL][k % 3])
        c.circ(.5, 2.5, .42, INK); c.star(.5, 2.5, .33, YEL)
    bd(1, NAVY, b1)
    def b2(c): c.poly([(.62, 5), (.1, 2.3), (.45, 2.45), (.25, 0), (.95, 3.0), (.58, 2.8), (1, 5)], INK); c.poly([(.0, 4.4), (.3, 4.9), (.0, 5)], INK); c.poly([(1, 0), (1, .8), (.65, 0)], INK)
    bd(2, YEL, b2)
    def b3(c):
        for k in range(26): c.circ((k * .618) % 1, (k * .37 % 1) * 5, .02 + .02 * (k % 3), WHITE)
        c.circ(.5, 3.2, .36, MAG); c.circ(.4, 3.3, .1, PURP); c.line([(-.05, 2.95), (.5, 3.1), (1.05, 3.5)], .07, YEL); peaks(c, 2, 0, 1.5, TEAL, WHITE, 2)
    bd(3, INK, b3)
    def b4(c):
        for i in range(5):
            for j in range(25):
                if (i + j) % 2 and j not in range(9, 16): c.poly([(i * .2, j * .2), (i * .2 + .2, j * .2), (i * .2 + .2, j * .2 + .2), (i * .2, j * .2 + .2)], INK if j < 9 else RED)
        c.poly([(0, 1.9), (1, 2.1), (1, 3.1), (0, 2.9)], RED); c.text('RACE', .5, 2.35, .2, WHITE, width=.78)
    bd(4, WHITE, b4)
    for n, (bg, a, b) in enumerate([(RED, WHITE, INK), (TEAL, YEL, INK), (WHITE, MAG, NAVY), (hx('C98B4A'), hx('7A4522'), CREAM)]):
        c = C(1, 12, 48, bg)
        for k in range(5): c.poly([(0, 1.2 + k * .5), (1, 1.7 + k * .5), (1, 1.95 + k * .5), (0, 1.45 + k * .5)], a if k % 2 == 0 else b)
        c.poly([(0, 7), (1, 8), (1, 10.2), (0, 9.2)], b); c.poly([(0, 7.5), (1, 8.5), (1, 8.9), (0, 7.9)], a); c.star(.5, 11, .3, a); c.save('ski' + str(n))
    # flag and emblem
    c = C(1.7, 1, 420, MAG); c.poly([(0, 0), (1.7, 0), (1.7, .3), (0, .2)], INK); c.poly([(0, .2), (1.7, .3), (1.7, .34), (0, .24)], YEL); emblem(c, .82, .66, .36, WHITE, INK); c.text('ALPSPACE', .85, .055, .1, WHITE, width=1.1); c.save('flag')
    c = C(1.5, 1, 300, WHITE)
    for i in range(6):
        for j in range(4):
            if (i + j) % 2: c.poly([(i * .25, j * .25), (i * .25 + .25, j * .25), (i * .25 + .25, j * .25 + .25), (i * .25, j * .25 + .25)], INK)
    c.save('checker')
    # pads, 1 = 2.6 m
    def ring(c, col): c.circ(.5, .5, .5, col, .455); c.circ(.5, .5, .43, col, .42)
    c = C(1, 1, 512, INK * .9 + .04)
    for i in range(20):
        for j in range(20):
            if (i + j) % 2 and (i in (0, 1, 18, 19) or j in (0, 1, 18, 19)): c.poly([(i * .05, j * .05), (i * .05 + .05, j * .05), (i * .05 + .05, j * .05 + .05), (i * .05, j * .05 + .05)], WHITE)
    c.poly([(.13, .13), (.87, .13), (.87, .87), (.13, .87)], RED); c.line([(.36, .24), (.3, .78)], .025, WHITE)
    for i in range(5):
        for j in range(4): 
            q = lambda a, b: (.31 + a * .082 - b * .009, .76 - b * .075 + .02 * math.sin(a * 1.3)); c.poly([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], WHITE if (i + j) % 2 else INK)
    c.save('pad_race')
    c = C(1, 1, 512, INK); ring(c, YEL); c.circ(.5, .5, .41, YEL)
    for i in range(5): c.star(.5, .5, .40 - i * .0, INK) if i == 0 else None
    c.star(.5, .5, .33, WHITE); c.star(.5, .5, .27, ORG); c.save('pad_tricks')
    c = C(1, 1, 512, INK); c.poly([(.5 + .5 * math.cos(math.radians(60 * i)), .5 + .5 * math.sin(math.radians(60 * i))) for i in range(6)], WHITE); c.poly([(.5 + .465 * math.cos(math.radians(60 * i)), .5 + .465 * math.sin(math.radians(60 * i))) for i in range(6)], BLU)
    c.poly([(.17, .33), (.43, .72), (.53, .58), (.61, .66), (.83, .33)], NAVY); c.poly([(.43, .72), (.33, .57), (.39, .54), (.43, .6), (.48, .52), (.53, .58)], WHITE); c.poly([(.61, .66), (.555, .61), (.6, .56), (.64, .61)], WHITE); c.save('pad_freeride')
    # rugs
    c = C(2.2, 2.9, 260, hx('7E1F26'))
    def band(y, h, col): c.poly([(0, y), (2.2, y), (2.2, y + h), (0, y + h)], col)
    for y0 in (.12, 2.38):
        band(y0, .4, CREAM * .92); 
        for i in range(11): x = .1 + i * .2; c.poly([(x, y0 + .04), (x + .1, y0 + .2), (x, y0 + .36), (x - .1, y0 + .2)], NAVY); c.poly([(x, y0 + .12), (x + .05, y0 + .2), (x, y0 + .28), (x - .05, y0 + .2)], hx('D9912E'))
    for y0 in (.62, 2.2): band(y0, .05, hx('D9912E'))
    for i in range(6):
        for j in range(5):
            x, y = .2 + i * .36, .9 + j * .28
            c.star(x, y, .12, [CREAM * .92, hx('D9912E')][(i + j) % 2], 90, .4, 8); c.circ(x, y, .03, NAVY)
    c.poly([(0, 0), (.05, 0), (.05, 2.9), (0, 2.9)], NAVY); c.poly([(2.15, 0), (2.2, 0), (2.2, 2.9), (2.15, 2.9)], NAVY); c.save('rug_runner')
    c = C(1, 1, 700, hx('23365F')); 
    for r, col in ((.5, hx('7E1F26')), (.46, CREAM * .92), (.44, hx('23365F')), (.33, hx('D9912E')), (.32, hx('7E1F26')), (.2, CREAM * .92)): c.circ(.5, .5, r, col)
    for i in range(24): a = math.radians(i * 15); x, y = .5 + .385 * math.cos(a), .5 + .385 * math.sin(a); c.star(x, y, .042, CREAM * .92 if i % 2 else hx('D9912E'), i * 15, .4, 4)
    for i in range(16): a = math.radians(i * 22.5); c.star(.5 + .26 * math.cos(a), .5 + .26 * math.sin(a), .035, CREAM * .92, i * 22.5, .4, 3)
    c.save('rug_round')
    c = C(1, 1, 600, hx('2A2340')); c.circ(.5, .5, .5, MAG * .8, .455); c.circ(.5, .5, .44, CREAM * .9, .425); emblem(c, .48, .5, .3, CREAM * .92, MAG * .85); 
    for i in range(36): a = math.radians(i * 10); c.star(.5 + .392 * math.cos(a), .5 + .392 * math.sin(a), .016, hx('D9912E'), i * 10, .4, 4)
    c.save('rug_spawn')
main()
