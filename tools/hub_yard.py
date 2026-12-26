"""The hut from outside: log walls, roof with deep snow, terrace, gates, campfire, bell, gong, trough, cable car, the summit's snow.
Used by hub_hut.py. Cells Yard, Outer and Summit share one lightmap square (space Yard), lit by the slope's own sun and sky."""
import math
import hub_corner as K, hub_layout as L, hub_sheets as SH, hub_room as RM
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_corner import add, quad
from hub_room import put, I, H, Z, planks, pic, crate, place, twig, flip, WHITE, RED, NAVY, YEL, BLK, S180
C = RM.CELL; ry = L.roof_y; CR, LR = K.CR, K.LR; SKY = (.16, .52, .86); PINK = (.90, .22, .52); Z3 = Vector((0, 0, 1))
TROUGH, BELL, GONG = (3.05, 5.5), (-3.05, 10.05), (3.05, 10.05)            # also used by the toys and the README
def SN(P, s=1, ld=.5, reg='plain', cell=None): return put(to(P, reg, 'window', s, ld=ld, ang=80, k=30 if reg == 'plain' else 1), cell=cell)      # white snow, lit only by the lightmap
def heap(x, y, z, rx, r2, h, s, n=9, rings=1, a=0, ld=.5): SN(dome(rx, r2, h, n, rings, s, .14, .25).rot('Z', a).mv(x, y, z), s, ld)
def PT(P, T, s=1, a=.45, k=0, ld=.7, ang=25): q = to(P, 'white', 'window', s, k=40, ld=ld, ang=ang); return put(q.tint(*(T if isinstance(T, tuple) else (T,) * 3), a=a), cell='Yard')      # paint
E = PT
def rod(pts, r, s=1, n=4, T=1.0, up=(0, 0, 1), caps=(False, False), ld=.5, **k): return I(tube(pts, r, n, caps, up=up), s, T, ld=ld, **k)
# ---------------------------------------------------------------------------------------------------------------- terrace
def edge(x): return .55 + 1.75 * math.exp(-(x / 3.0) ** 2) + .55 * math.exp(-((abs(x) - 6.4) / 1.6) ** 2) + .30 * nz((x * .9, 1, 0), 1, 4) + .12 * nz((x * 2.6, 3, 0), 1, 8)
def deck():
    C[0] = 'Yard'; R = rnd('deck'); y = L.DZ0 - .02; X = L.DX
    while y < 3.0:                                   # swept boards by the door, wet and worn, running across
        w = R.choice((.17, .19, .21)); x = -X + R.uniform(-3, 0)
        while x < X:
            ln = R.uniform(2.6, 4.6); a, b = max(x, -X), min(x + ln, X); x += ln
            if b - a < .05 or y > max(edge(a), edge(b), edge((a + b) / 2)) + .25: continue
            z = R.uniform(-.004, -.001); P = Part([V(a, y, z), V(b, y, z), V(b, y + w, z), V(a, y + w, z)], [[0, 1, 2, 3]], [[(a, y), (b, y), (b, y + w), (a, y + w)]]); T = R.uniform(.66, .98); u0 = R.random(); reg = R.choice(('fl_a', 'fl_c', 'fl_d', 'fl_e')); q = P3(P.v, P.f, P.uv, sheet='HutBoards', ang=5); q.t = [[win(reg, u0 + a / 2.2, .0), win(reg, u0 + b / 2.2, 0), win(reg, u0 + b / 2.2, 1), win(reg, u0 + a / 2.2, 1)]]
            q.c = [[(.5 * T * k, .49 * T * k, .50 * T * k, .5) for px, py in q.uv[0] for k in (1 - .30 * clamp((py - edge(px) + .7) / .7),)]]; put(q)
        y += w
    # packed snow with boot tracks: an uneven rim towards the boards, then a grid of four-metre pictures that fade out at their borders
    nx = 30; xs = [-X + 2 * X * i / nx for i in range(nx + 1)]; ys = [3, 4.333, 5.667, 7, 8.333, 9.667, 11]; q = P3(sheet='HutSnow', ang=80, ld=1.0); rows = [lambda x: edge(x), lambda x: edge(x) + .07, lambda x: edge(x) + .32] + [lambda x, v=v: v for v in ys]
    hz = lambda x, y, k: (-.012, .010, .019)[k] if k < 3 else .017 + .006 * nz((x, y, 0), .8, 2) if y < 10.9 else .0
    q.v = [V(x, r(x), hz(x, r(x), k)) for k, r in enumerate(rows) for x in xs]; B = {}
    for k in range(len(rows) - 1):
        for i in range(nx):
            f = [k * (nx + 1) + i, k * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i]; bx_, by_ = i // 6, (max(0, (k - 3) // 3 + 1) if k >= 3 else 0); rr = B.setdefault((bx_, by_), (R.randrange(4), R.random() < .5)); t = []
            for j in f:
                p = q.v[j]; u, v = (p.x + X) / 4 - bx_, (p.y + 1 - by_ * 4) / 4
                if rr[1]: u = 1 - u
                for _ in range(rr[0]): u, v = v, 1 - u
                t.append(win('tracks', clamp(u), clamp(v)))
            q.f.append(f); q.uv.append([(q.v[j].x, q.v[j].y) for j in f]); q.t.append(t); q.c.append([(.5, .5, .5, .5)] * 4)
    put(q)
    for sg in (-1, 1): H([(sg * (X + .035), L.DZ0, -.16), (sg * (X + .035), 11.0, -.16)], .07, .32, f'dk{sg}', 'beam_b', seg=4, ld=.5, tint=.9)
    # snow blown along the rails and into the corners
    def bank(p0, p1, wd, h, s, n=9):
        a, b = V(*p0, 0), V(*p1, 0); d = (b - a).normalized(); o = V(-d.y, d.x, 0)
        def f(u, v): p = a.lerp(b, u) + o * (v - .5) * wd * (1 + .5 * nz((u * 5, v, 1), 1, s)); e = math.sin(math.pi * u) ** .5; return (p.x, p.y, -.02 + (h * (1 + .7 * nz((u * 6, 2, 0), 1, s)) * math.sin(math.pi * v) ** .8 * e if 0 < v < 1 else 0))
        P = sheet(f, n, 3); f0 = P.f[4]; P = P if (P.v[f0[1]] - P.v[f0[0]]).cross(P.v[f0[2]] - P.v[f0[0]]).z > 0 else sheet(f, n, 3, flip=True); SN(P, s, .7)
    bank((-9.75, .3), (-9.75, 10.8), .8, .19, 1); bank((9.75, 3.8), (9.75, 10.8), .8, .20, 2); bank((-9.2, -1.0), (-4.3, -1.03), .55, .17, 4, 6); bank((9.3, -1.0), (4.6, -1.03), .5, .15, 5, 6)
    # groomed run-out: from every gate a carved lane leads over the edge
    xs = [-10, -8.4, -6.935, -5.065, -3, -.935, .935, 3, 5.065, 6.935, 8.4, 10]; zs = APRON; q = P3(sheet='HutSnow', ang=80, ld=.8); n = len(xs); q.v = [V(x, z, 0.0 if z == 11 else HH(x, z)) for z in zs for x in xs]
    for k in range(len(zs) - 1):
        for i in range(n - 1):
            f = [k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i]; lane = i in (2, 5, 8); v0 = (k % 3) / 3; uv = ((0, v0), (1, v0), (1, v0 + 1 / 3), (0, v0 + 1 / 3)); uv = [(1 - u, v) for u, v in uv] if i == 5 else uv; q.f.append(f); q.uv.append([(q.v[j].x, q.v[j].y) for j in f]); q.t.append([win('carve' if lane else 'plain', *w) for w in uv]); q.c.append([(.5, .5, .5, .5)] * 4)
    put(q)
APRON = [11, 12.4, 13.8, 15.2, 16.6, 18, 19.4, 20.8, 22]
def HH(x, z):
    y = L.snow_y(x, z); d = max(abs(x) - (10.1 if z > -1.2 else 9.5), -15.2 - z, 0) if z < 10.9 or abs(x) > 10 else 0; y += .34 * math.exp(-(d / .9) ** 2) * (1 if z < -1.4 else .14 if z < 10.9 else 0) + (0 if z > 21.5 else .05 * nz((x, z, 0), .9, 3) * L.sstep(9.9, 12, abs(x) + max(0, -z - 8)))
    out = max(0, L.r_eff(x, z) - 23); return y - (.35 * out * (.5 + nz((x, z, 5), .25, 8)) if out and z < 20 else 0)
def summit():
    """The snow round hut and terrace in one sheet, running outwards from their outline; its front edge meets the slope at z 22."""
    C[0] = 'Outer'; inn = [(10, z) for z in APRON[::-1]] + [(9.9, 11 - 12.2 * i / 7) for i in range(1, 8)] + [(9.3, -1.2 - 13.7 * i / 7) for i in range(0, 8)]; half = inn; back = [(9.3 - 18.6 * i / 10, -14.9) for i in range(1, 10)]; pts = half + back + [(-x, z) for x, z in half[::-1]]; fr = [0, .055, .13, .217, .30, .435, .53, .70, 1.0]; P = Part(); n = len(pts); m = len(fr); cz = -2
    for x, z in pts:
        d = V(x, z - cz, 0).normalized(); dz = .518 * (22 - z) / 18; d = V(math.copysign(math.sqrt(1 - dz * dz), x), dz, 0) if z > 4 else V(x, -.35, 0).normalized() if z == -1.2 and abs(x) < 9.5 else d; t = 0
        while L.r_eff(x + d.x * t, z + d.y * t) < 33: t += .1
        t = 23.0 if z > 21.9 else t
        for j, f in enumerate(fr):
            f = (0, 2, 4, 6, 8, 10, 12, 16, 23)[j] / 23 if z > 21.9 else f; px, pz = x + d.x * t * f, min(22.0, z + d.y * t * f); low = j == 0 and z < 10.9; P.v.append(V(px, pz, (-.16 if z > -1.3 else HH(px, pz) + .02) if low else HH(px, pz)))
    for i in range(n - 1):
        for j in range(m - 1): P.f.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]); P.uv.append([(P.v[a].x, P.v[a].y) for a in P.f[-1]])
    f0 = P.f[0]; 
    if (P.v[f0[1]] - P.v[f0[0]]).cross(P.v[f0[2]] - P.v[f0[0]]).z < 0: P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]
    q = to(P, 'plain', 'window', 1, ld=.22, ang=80, k=30); put(q)
def rails():
    C[0] = 'Yard'; x = 9.9; R = rnd('rail')
    def run(sg, y0, y1):
        n = max(1, round((y1 - y0) / 1.75)); ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
        for y in ys: Z(sg * x, y, -.05, .99, .13, .13, f'{sg}{y}', 'beam_b', seg=2, ld=.7, tint=.95, caps=(False, False))
        put(roundlog((sg * x, y0 - .16, 1.02), (sg * x, y1 + .16, 1.02), .075, 'log_b', f'tr{sg}{y0}', 8, 2.2, caps=(True, True), ld=.8, bow=.02))
        for a, b in zip(ys, ys[1:]):
            for s, za, zb in ((0, .16, .88), (.05, .88, .16)): H([(sg * (x - .025 + s), a + .05, za), (sg * (x - .025 + s), b - .05, zb)], .044, .085, (sg, a, s), 'beam_c', seg=9, caps=(False, False), ld=.7)
            w = (b - a) * R.uniform(.6, .9); heap(sg * x, (a + b) / 2 + R.uniform(-.1, .1), 1.075, .09, w / 2, R.uniform(.06, .11), f's{a}{sg}', 8)
    run(-1, -.95, 10.85); run(1, -.95, 1.45); run(1, 3.75, 10.85)
    for sg in (-1, 1):
        for y in (5.2, 10.7): put(roundlog((sg * 9.75, y, -.05), (sg * 9.75, y, 3.12), .08, 'log_b', f'sp{sg}{y}', 7, 1.6, up=(0, 1, 0), taper=.8, ld=.6)); heap(sg * 9.75, y, 3.08, .078, .078, .12, y, 7)
        # step to the gondola on the right, lanterns beside the door
        p = V(sg * 2.12, -1.08, 2.30); rod([p + V(0, -.10, .10), p + V(0, .10, .33), p + V(0, .14, .33)], .011, 1, 4); I(bx(.05, .03, .30).mv(p.x, p.y - .06, p.z + .08), 2, 1.0); RM.lantern(p.x, p.y + .14, p.z - .08, 1.25)
    cy = L.CABLE[1]; planks((10.08, cy, -.03), (11.36, cy, -.03), 1.8, 7, .06, 'gs', (0, 1, 0), tint=.8, ld=.6, seg=9)
    for s in (-1, 1): PT(rbox(1.25, .06, .06, .012).mv(10.68, cy + s * .86, .99), NAVY, s); rod([(11.25, cy + s * .86, -.6), (11.25, cy + s * .86, 1.0)], .035, s, 5, up=(0, 1, 0)); rod([(10.1, cy + s * .86, .52), (11.25, cy + s * .86, .52)], .018, s, 4)
    # string lights: warm bulbs on a black cable, post to post
    for a, b, sg, n in L.STRINGS_OUT:
        P = [V(p[0], p[2], p[1]) for p in L.catenary(a, b, sg, n + 2)]; put(to(tube(P, .007, 3, (False, False)), 'black', 'window', 1, k=40, ld=.2).tint(1.0, a=.3))
        for p in P[1:-1]: put(to(tube([p + V(0, 0, .01), p - V(0, 0, .05)], .018, 3, (False, False), up=(0, 1, 0)), 'black', 'window', 1, k=40, ld=.3)); put(to(lathe([(0, -.140), (.032, -.10), (.014, -.045)], 4).mv(*p), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs', 'All')
# ------------------------------------------------------------------------------------------------------------------ walls
def outer():
    C[0] = 'Outer'; R = rnd('outer'); OX, OZ0 = L.OX, L.OZ0
    def course(p, q, z, s, ld=.5, sg_=3.2): a, b = V(*p, z), V(*q, z); d = (b - a).normalized(); sd = d.cross(Z3); put(roundlog(a, b, LR, rnd(s).choice(('log_a', 'log_b')), s, 4, sg_, -62, 62, ld=ld, wob=.03, bow=.004)); c = quad([a + sd * .095 + V(0, 0, CR / 2 - .06), b + sd * .095 + V(0, 0, CR / 2 - .06), b + sd * .095 + V(0, 0, CR / 2 + .06), a + sd * .095 + V(0, 0, CR / 2 + .06)]); put(to(c, 'chink', 'strip', s, ld=ld * .6, ang=5).tint(1.0))
    W = [(K.WC[0], K.WC[1] / 2), (K.WIN[1][0], 1.0)]
    for c in range(1, 10):
        z = c * CR + CR / 2; course((-9.2, OZ0 + LR), (9.2, OZ0 + LR), z, f'ob{c}', .4, 6.5); course((OX - LR, OZ0 + .1), (OX - LR, -1.4), z, f'or{c}'); sp = [(OZ0 + .1, -1.4)]
        if K.WZ0 - .01 < z < K.WZ1: sp = [(OZ0 + .1, W[0][0] - W[0][1]), (W[0][0] + W[0][1], W[1][0] - W[1][1]), (W[1][0] + W[1][1], -1.4)]
        for i, (a, b) in enumerate(sp): course((-OX + LR, b), (-OX + LR, a), z, f'ol{c}{i}')
        for sg in (-1, 1):                           # log ends cross at the corners
            e = R.uniform(-.06, .06); kw = dict(ld=.7, caps=(False, True), wob=.04)
            if c % 2: put(roundlog((sg * 9.2, -1.35, z), (sg * 9.2, -.74 + e, z), LR, 'log_a', f'e{sg}{c}', 9, 9, **kw)); put(roundlog((sg * 9.1, -14.8, z), (sg * 9.76, -14.8, z), LR, 'log_a', f'f{sg}{c}', 7, 9, **kw))
            else: put(roundlog((sg * 9.2, -14.9, z), (sg * 9.2, -15.46 + e, z), LR, 'log_b', f'g{sg}{c}', 7, 9, **kw))
    x = -9.3
    while x < 9.3:                                   # boards in the back gable
        w = min(R.uniform(.20, .28), 9.3 - x); x1 = x + w; y = OZ0 + .06; P = Part([V(x, y, 3.2), V(x1, y, 3.2), V(x1, y, ry(x1) + .06), V(x, y, ry(x) + .06)], [[0, 1, 2, 3]], [[(3.2, x), (3.2, x1), (ry(x1), x1), (ry(x), x)]]); q = to(P, R.choice(('beam_b', 'beam_c')), 'strip', x, ld=.35, ang=5).tint(R.uniform(.8, 1.05)); put(q); x = x1
    # split stone under the logs, bigger blocks along sides and back
    def stones(p, q, h, avg, dep, s, z0, ld, tris):
        a, b = V(*p, 0), V(*q, 0); ln = (b - a).length; r = rnd(s); ws = []; d = (b - a).normalized(); o = d.cross(Z3); u = 0
        while sum(ws) < ln - avg * .5: ws.append(avg * r.uniform(.7, 1.35))
        for i, w in enumerate(ws): w *= ln / sum(ws); put(rock(w * 1.03, dep * r.uniform(.9, 1.2), h * r.uniform(.95, 1.08), f'{s}{i}', tris, 7, .05, ld=ld).rot('Z', math.degrees(math.atan2(d.y, d.x))).mv(*(a + d * (u + w / 2)).xy, z0)); u += w
        pts = [a + o * .02 + V(0, 0, z0), b + o * .02 + V(0, 0, z0), b + o * .02 + V(0, 0, z0 + h), a + o * .02 + V(0, 0, z0 + h)]; put(to(quad(pts), 'mortar', 'window', s, ld=.3).tint(.8))
    stones((9.28, OZ0), (9.28, -1.3), .60, 1.35, .34, 'sr', -.14, .5, 14); stones((-9.28, -1.3), (-9.28, OZ0), .60, 1.35, .34, 'sl', -.14, .5, 14); stones((-9.3, OZ0 + .12), (9.3, OZ0 + .12), .60, 1.7, .34, 'sb', -.14, .4, 12)
    for sg in (-1, 1):
        for x0, x1 in ((1.94, 4.18), (4.52, 6.78), (7.12, 9.05)):
            p, q = (sg * x0, -1.235), (sg * x1, -1.235); p, q = (q, p) if sg > 0 else (p, q); stones(p, q, .28, .74, .20, f'st{sg}{x0}a', -.02, .9, 18); stones(p, q, .27, .64, .19, f'st{sg}{x0}b', .245, .9, 18)
    # the front as seen from the terrace: weathered timbers that cover the inner ones, which carry the light of the room
    h = lambda p, w, hh, s, reg='beam_a', **k: H(p, w, hh, s, reg, **{**dict(wane=(.015, .05), wob=.006, ld=.8, caps=(False, False)), **k}); y = -1.17
    for sg in (-1, 1):
        for x in (1.77, 4.35, 6.95): h([(sg * x, y, -.03), (sg * x, y, ry(x) - .30)], .40, .15, f'p{x}{sg}', up=(0, 1, 0), seg=1.6)
        h([(sg * 9.05, y - .01, 2.84), (0, y - .01, 2.84)], .13, .43, f'hd{sg}', seg=2.2); h([(sg * 6.35, y - .02, 4.72), (0, y - .02, 4.72)], .11, .28, f'h2{sg}', 'beam_b', seg=3)
        for x0, x1 in ((1.96, 4.16), (4.54, 6.76), (7.14, 9.05)): h([(sg * x0, -1.13, .555), (sg * x1, -1.13, .555)], .17, .12, f'si{x0}{sg}', 'beam_c', worn=1.3); 
        for x in (3.1, 6.2, 9.05): h([(sg * x, -1.16, ry(x) - 1.25), (sg * x, .45, ry(x) - .28)], .15, .17, f'br{x}{sg}', 'beam_c')
        h([(sg * 1.60, y + .02, 2.02), (sg * 1.10, y + .02, 2.66)], .12, .15, f'kb{sg}', 'beam_a')
    h([(0, y - .01, 4.86), (0, y - .01, ry(0) - .35)], .26, .13, 'cp', up=(0, 1, 0))
    for (cy, w2) in W:                               # window casings with a carved head board
        x = -9.44
        for s in (-1, 1): h([(x, cy + s * (w2 + .07), K.WZ0 - .02), (x, cy + s * (w2 + .07), K.WZ1 + .04)], .07, .17, f'wc{cy}{s}', 'beam_c', up=(0, 1, 0), seg=9)
        h([(x - .01, cy - w2 - .28, K.WZ1 + .10), (x - .01, cy + w2 + .28, K.WZ1 + .10)], .10, .22, f'wh{cy}', 'beam_c', caps=(True, True)); h([(x - .03, cy - w2 - .24, K.WZ0 - .06), (x - .03, cy + w2 + .24, K.WZ0 - .06)], .20, .10, f'ws{cy}', 'beam_c', caps=(True, True)); heap(x - .04, cy, K.WZ0 - .015, .10, w2 + .1, .10, f'wsn{cy}', 10); heap(x - .03, cy, K.WZ1 + .205, .06, w2 + .15, .07, f'wsm{cy}', 9)
    # the wind has packed a drift against the back wall
    def drift(u, v): x = -10.1 + 20.2 * u; k = .55 + .30 * nz((x * .35, 2, 0), 1, 7); yy = -14.72 - 1.75 * v * (1 + .25 * nz((x * .4, 5, 0), 1, 3)); return (x, yy, HH(x, yy) - .06 * v + k * (1 - v) ** 1.7 * (1 - abs(2 * u - 1) ** 9))
    q = sheet(drift, 11, 3); f0 = q.f[4]; q = q if (q.v[f0[1]] - q.v[f0[0]]).cross(q.v[f0[2]] - q.v[f0[0]]).z > 0 else sheet(drift, 11, 3, flip=True); SN(q, 'dr', .35)
def oroof():
    C[0] = 'Outer'; y0, y1, e = L.ROOF_Z0, L.ROOF_Z1, L.EAVE_X; TAN = math.tan(L.PITCH); R = rnd('oroof'); h = lambda p, w, hh, s, reg='beam_b', **k: H(p, w, hh, s, reg, **{**dict(wane=(.006, .02), wob=.004, ld=.6, caps=(False, False), seg=4), **k})
    for y in (y0 - .03, y1 + .03):
        for sg in (-1, 1): h([(0, y, ry(0) - .02), (sg * (e + .1), y, ry(e + .1) - .02)], .08, .38, f'bb{y}{sg}', caps=(False, True))
    for sg in (-1, 1):
        h([(sg * (e + .02), y0, ry(e) + .02), (sg * (e + .02), y1, ry(e) + .02)], .07, .26, f'eb{sg}', seg=6)
        for k in range(6):                           # eaves from below: boards beyond the inner roof, rafter tails
            a, b = 9.30 + 1.6 * k / 6, 9.30 + 1.6 * (k + 1) / 6; pts = [V(sg * a, y0, ry(a)), V(sg * a, y1, ry(a)), V(sg * b, y1, ry(b)), V(sg * b, y0, ry(b))]; pts = pts if sg < 0 else pts[::-1]; P = Part(pts, [[0, 1, 2, 3]], [[(p.y, abs(p.x)) for p in pts]]); P.f, P.uv = ([[0, 1, 2, 3]], P.uv) if (pts[1] - pts[0]).cross(pts[2] - pts[0]).z < 0 else ([[3, 2, 1, 0]], [P.uv[0][::-1]]); put(to(P, 'beam_c', 'strip', (k, sg), ld=.3, ang=5).tint(R.uniform(.7, .9)))
        for k in range(10): y = -15.2 + k * 1.68; put(to(sweep([(sg * 9.15, y, ry(9.15) - .07), (sg * (e - .02), y, ry(e) - .07)], rect(.12, .14), caps=(False, False)), 'beam_c', 'window', (k, sg), ld=.5, ang=20).tint(.85))
    # one closed soft slab of snow over both slopes, with rounded, uneven, drooping lips
    xs = [0, 1.1, 2.9, 4.9, 6.9, 8.7, 10, 10.75]; X = [-x for x in xs[:0:-1]] + xs; ys = [y0 + .05 + (y1 - y0 - .1) * t for t in (0, .04, .13, .25, .38, .51, .64, .77, .88, .96, 1)]; o = 17.3; P = Part(); Ix = {}; nxs = list(range(-3, len(X) + 3)); nys = list(range(-3, len(ys) + 3)); lip = {1: (.16, .8), 2: (.2, .32), 3: (.02, .0)}
    for i in nxs:
        for j in nys:
            ci, cj = min(max(i, 0), len(X) - 1), min(max(j, 0), len(ys) - 1); ei, ej = abs(i - ci), abs(j - cj); k = max(ei, ej); x, y = X[ci], ys[cj]; th = .50 + .20 * nz((x, y, 0), .33, o) + .12 * nz((x, y, 3), .9, o); sx = (1 if i > ci else -1) if ei else 0; sy = (1 if j > cj else -1) if ej else 0; out, share = lip[k] if k else (0, 1); m = 1 + .9 * nz((x * (sx == 0), y * (sy == 0), 7), .8, o); q = math.sqrt(.5) if sx and sy else 1
            X2, Y2 = x + sx * (out * m + .1) * q, y + sy * (out * m + .1) * q; z = ry(0) + .14 - math.sqrt(X2 * X2 + .35) * TAN + th * share - ((.16 * m if k == 2 else .02 if k == 3 else 0) if sx or sy else 0); Ix[(i, j)] = len(P.v); P.v.append(V(X2, Y2, z))
    SL = math.cos(L.PITCH); ext = [0, .32, .7, .95]
    def uv(i, j): p = P.v[Ix[(i, j)]]; ex, ey = max(0, -i, i - len(X) + 1), max(0, -j, j - len(ys) + 1); return ((p.x / SL if not ex else (abs(X[0]) / SL + ext[ex]) * (1 if p.x > 0 else -1)), (p.y if not ey else (ys[0] - ext[ey] if j < 0 else ys[-1] + ext[ey])))
    for i, i2 in zip(nxs, nxs[1:]):
        for j, j2 in zip(nys, nys[1:]): c = ((i, j), (i2, j), (i2, j2), (i, j2)); P.f.append([Ix[k] for k in c]); P.uv.append([uv(*k) for k in c])
    SN(P, 1, .36)
    ice = lambda x, y, z, l: SN(icicle(l, .035 + l * .05, 4 if l > .35 else 3, r.random()).mv(x, y, z), l, 1.2, 'ice'); r = rnd('ice')
    for sg in (-1, 1):
        y = -14.5
        while y < .7: ice(sg * (e + .06), y, ry(e) - .04, r.choice((.22, .3, .42, .6, .8)) * r.uniform(.8, 1.1)); y += r.choice((.3, .5, .9, 2.2, 3.2)) if y < -3 else r.choice((.2, .3, .4, 1.0))
    x = -7.8
    while x < 7.9: ice(x, y1 + .12, ry(x) - .13, r.choice((.2, .3, .45, .7)) * r.uniform(.8, 1.15)); x += r.choice((.22, .34, .55, 1.3, 1.9))
    # chimney of split stone with a slab on feet
    cx, cy = L.FIRE; z = 5.0; i = 0
    while z < 8.6:
        hh = R.uniform(.62, .80); w = 1.14 - .012 * i
        for k in range(4): f = .5 + .12 * (1 if (i + k) % 2 else -1); ln = w * f; a = 90 * k; q = rock(ln * 1.02, .42, hh * 1.05, f'ch{i}{k}', 18, 7, .05, ld=.6); put(q.mv(-w / 2 + ln / 2 if (i % 2) else w / 2 - ln / 2, -w / 2 + .18, 0).rot('Z', a).mv(cx, cy, z)); ln2 = w - ln; q = rock(ln2 * 1.02, .42, hh * 1.05, f'cj{i}{k}', 16, 7, .05, ld=.6); put(q.mv(w / 2 - ln2 / 2 if (i % 2) else -w / 2 + ln2 / 2, -w / 2 + .18, 0).rot('Z', a).mv(cx, cy, z))
        z += hh; i += 1
    put(rock(1.46, 1.46, .17, 'cs1', 26, 5, .04, ld=.6).mv(cx, cy, z)); [put(to(bx(.17, .17, .36).mv(cx + a * .45, cy + b * .45, z + .13), 'stone_a', 'window', 2, ld=.5).tint(.8)) for a in (-1, 1) for b in (-1, 1)]; put(rock(1.40, 1.40, .12, 'cs2', 22, 5, .04, ld=.6).mv(cx, cy, z + .46)); heap(cx, cy, z + .56, .74, .72, .32, 'chs', 12, 2); SN(dome(1.3, 1.05, .55, 12, 2, 'cs3', .14).rot('Y', -28).mv(cx - .1, cy, ry(cx) + .46), 3, .4)
def tri_back(o, y=.16):
    from mathutils.geometry import tessellate_polygon
    p = [V(a, b, 0) for a, b in o]; P = Part([V(a, y, b) for a, b in o])
    for t in tessellate_polygon([p]): a, b, c = (p[i] for i in t); P.f.append(list(t)[::-1] if (b - a).cross(c - a).z > 0 else list(t)); P.uv.append([(o[i][0], o[i][1]) for i in P.f[-1]])
    return P
def sign():
    """ALPSPACE over the door: painted letters on a mountain of weathered boards, hung in a steel frame."""
    C[0] = 'Outer'; yb = 1.30; h = 1.36; W = text_width('ALPSPACE', .09) * h; T = lambda P, y: P.x(Matrix.Translation((0, y, 3.95)) @ S180); bend = lambda x, z: (x * (1 + .03 * z / h), z * (1 + .26 * (1 - (x / (W / 2)) ** 2)) - .055 * (x / 2) ** 2 + .1)
    pk = [(-4.9, .95), (-3.5, 2.05), (-2.95, 1.75), (-1.75, 2.85), (-1.25, 2.5), (.15, 3.75), (1.05, 2.85), (1.5, 3.05), (2.6, 2.0), (3.15, 2.3), (4.9, .95), (4.55, .35), (-4.55, .35)][::-1]; f, s = solid2d([pk], 0, .16, .02); f.uv = [[(u, v) for u, v in t] for t in f.uv]
    k_ = tri_back(pk); put(to(T(k_, yb - .2), 'plank', 'window', 4, ld=.5, k=1).tint(.42), cell='Yard')      # boards on the back: seen from inside the room
    PT(T(f, yb - .2), (.075, .13, .29), 3); PT(T(s, yb - .2), (.05, .085, .19), 1, ld=.4)
    caps = [[(.15, 3.66), (-.62, 2.98), (-.42, 2.86), (-.2, 3.05), (.1, 2.72), (.36, 3.02), (.62, 2.86), (.84, 2.98)], [(-1.75, 2.77), (-2.38, 2.17), (-2.1, 2.1), (-1.88, 2.3), (-1.62, 2.12), (-1.32, 2.44)], [(1.5, 2.97), (1.18, 2.84), (1.42, 2.62), (1.66, 2.78), (1.98, 2.52)], [(-3.5, 1.98), (-4.0, 1.58), (-3.7, 1.5), (-3.45, 1.66), (-3.1, 1.72)], [(3.15, 2.22), (2.78, 2.04), (3.0, 1.82), (3.3, 1.94), (3.62, 1.8)]]
    ccw = lambda c: c if sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))) > 0 else c[::-1]
    for c in caps: f, s = solid2d([ccw(c)], 0, .06, 0); PT(T(f + s, yb - .14), WHITE)
    x0 = -text_width('ALPSPACE', .09) / 2
    for ch in 'ALPSPACE':
        w, o, ho = GL[ch]; m = lambda p: bend((p[0] + x0 + .1 * (p[1] - .5)) * h, p[1] * h); f, s = solid2d([[m(p) for p in inset(o, -.055)]], 0, .205, 0, True); PT(T(f, yb), (.96, .94, .90)); PT(T(s, yb), (.45, .08, .24), ld=.5); f, s = solid2d([[m(p) for p in l] for l in [o] + ho], 0, .16, .03); PT(T(f, yb + .15), PINK, 5); PT(T(s, yb + .15), (.98, .50, .72), 2, ld=.5); x0 += w + .09
    for z in (4.45, 5.35): rod([(-4.5 + (z > 5) * .6, yb - .43, z), (4.5 - (z > 5) * .6, yb - .43, z)], .045, 1, 5, .9)
    for x in (-3.1, 3.1): PT(beam((x, .55, ry(3.1) - .5), (x, yb - .3, ry(3.1) - .95), .08, .1, .0, 1, 0, 1, caps=(False, False)), BLK); PT(beam((x, yb - .43, 4.35), (x, yb - .43, 6.0), .08, .08, .0, 1, 0, 1, up=(0, 1, 0)), BLK)
    for x, z, w in ((-3.3, 5.75, .3), (.15, 7.6, .22), (3.25, 6.0, .3)): heap(x, yb - .28, z, w, .16, .15, x, 9)
# ------------------------------------------------------------------------------------------------------------------ gates
def truss(a, b, side, w, d, n, T=.9, r=.022, ld=.4):
    """Square lattice of steel tube between two points; side: the way its width runs."""
    a, b, side = Vector(a), Vector(b), Vector(side).normalized(); y = V(0, 1, 0); c = [(s, t) for s in (-1, 1) for t in (-1, 1)]; at = lambda k, s, t: a.lerp(b, k) + side * s * w / 2 + y * t * d / 2; up = tuple(y)
    for s, t in c: rod([at(0, s, t), at(1, s, t)], r, s + 2 * t, 3, T, up=up, ld=ld)
    for i in range(n):
        s = 1 if i % 2 else -1; k0, k1 = i / n, (i + 1) / n
        for t in (-1, 1): w > .05 and rod([at(k0, s, t), at(k1, -s, t)], r * .55, i, 3, T, up=up, ld=ld); rod([at(k0, t, s), at(k1, t, -s)], r * .55, i, 3, T, up=tuple(side), ld=ld)
def banner(fn, reg, s, nx=10, sw=.06, back=True):
    """Printed cloth: fn(u, v, side) gives the place, u along the words. Only its middle moves in the wind."""
    for sd in ((-1, 1) if back else (-1,)):
        P = sheet(lambda u, v: fn(u, v, sd), nx, 2); q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=80, ld=1.0); uvs = [(i / nx, j / 2) for i in range(nx + 1) for j in range(3)]; q.t = [[win(reg, uvs[i][0] if sd < 0 else 1 - uvs[i][0], uvs[i][1]) for i in f] for f in q.f]; q.c = [[(.5, .5, .5, sw * math.sin(math.pi * uvs[i][0]) * math.sin(math.pi * uvs[i][1])) for i in f] for f in q.f]
        f = q.f[nx]; n = (q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]); (n.y * sd < 0) and flip(q); put(q, 'Sway')
def gates():
    C[0] = 'Yard'; y = L.GATE_Z; G = L.GATES; h = lambda p, w, hh, s, reg='beam_a', **k: H(p, w, hh, s, reg, **{**dict(wane=(.012, .035), wob=.005, ld=.9, seg=1.6), **k})
    def foot(x, s, w=.95): h([(x, y - .44, .06), (x, y + .44, .06)], w * .55, .16, f'ft{s}', 'beam_b', wane=(.02, .05)); heap(x + .08, y + .42, -.01, .50, .30, .17, f'fh{s}', 10); heap(x - .12, y - .44, -.01, .38, .22, .11, f'fi{s}', 9)
    lace = lambda pts: [rod([a, b], .008, i, 3, 1.6, reg='brass') for i, (a, b) in enumerate(pts)]
    # RACE: two leaning lattice masts between red-banded posts, a box beam wrapped in the race banner, crossed chequered flags
    cx = G['gateRace']; rk = .07
    for s in (-1, 1):
        x = lambda z, o=0: cx + s * 1.86 + rk * z + o
        for d in (-.20, .20): h([(x(0), y + d, .0), (x(3.95), y + d, 3.95)], .20, .15, f'r{s}{d}', up=(0, 1, 0))
        truss((x(.1), y, .1), (x(2.85), y, 2.85), (1, 0, 0), .02, .30, 6, .9, .012); foot(cx + s * 1.86, f'r{s}')
        for z, w in ((.62, .16), (1.45, .16), (2.28, .16)): PT(rbox(.235, .58, w, .02).mv(x(z + w / 2), y, z), RED, s)
    dx = rk * 3.35; truss((cx - 2.45 + dx, y, 3.38), (cx + 2.45 + dx, y, 3.38), (0, 0, 1), .84, .42, 6); banner(lambda u, v, sd: (cx + dx + (u - .5) * 3.4, y + sd * (.235 + .035 * math.sin(math.pi * v) * math.sin(math.pi * u)), 2.945 + .87 * v), 'cloth_race', 1)
    lace([(V(cx + dx + s * 1.70, y - .235, z), V(cx + dx + s * 1.93, y - .21, z + (.05 if z > 3.4 else -.05))) for s in (-1, 1) for z in (3.0, 3.38, 3.76)])
    heap(cx + dx - .9, y, 3.80, 1.0, .26, .15, 'rt', 11); heap(cx + dx + 1.3, y, 3.80, .8, .25, .12, 'rt2', 10)
    for s in (-1, 1):
        M = Matrix.Translation((cx + dx - s * .42, y - .05 * s, 3.72)) @ Matrix.Rotation(math.radians(s * 24), 4, 'Y'); put(to(tube([(0, 0, 0), (0, 0, 2.2)], .03, 6, up=(0, 1, 0)).x(M), 'plank', 'window', s, ld=.6).tint(1.3)); I(lathe([(0, 2.18), (.05, 2.21), (0, 2.28)], 6).x(M), 1, 1.1, reg='brass'); I(bx(.12, .46, .03).mv(cx + dx - s * .42, y, 3.79), s, .9)      # the plate that holds it on the box beam
        for sd in (-1, 1):
            P = sheet(lambda u, v: (s * (.03 + 1.2 * u), .09 * math.sin(u * 5.2 + v * .8) * (.25 + u), 1.25 + .82 * v + .05 * math.sin(u * 4)), 6, 2).mv(0, sd * .006); q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=80, ld=.6); q.t = [[win('checker4', p.x * s / 1.25, (p.z - 1.2) / .93) for i in f for p in (P.v[i],)] for f in P.f]; q.c = [[(.5, .5, .5, .55 * clamp(P.v[i].x * s / 1.23)) for i in f] for f in P.f]; f = q.f[3]; n = (q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]); (n.y * sd < 0) and flip(q); put(q.x(M), 'Sway')
    # TRICKS: a loop of bent timber, black hoops, a steel ring outside it, the banner along the crown and a leaping star
    cx = G['gateTricks']; zc = 1.35; P_ = lambda r, a, yy=0: V(cx + r * math.cos(math.radians(a)), y + yy, zc + r * math.sin(math.radians(a)))
    def radial(rm, a0, a1, n, w, d, yy=0, caps=True):
        P = Part(); pr = chamf(d, w, min(w, d) * .14); M = len(pr); per = [0]
        for j in range(M): a, b = pr[j], pr[(j + 1) % M]; per.append(per[-1] + math.dist(a, b))
        for i in range(n + 1): a = a0 + (a1 - a0) * i / n; o = P_(1, a) - P_(0, a); P.v += [P_(rm, a, yy) + V(0, u, 0) + o * v for u, v in pr]
        l = math.radians(a1 - a0) * rm / n
        for i in range(n):
            for j in range(M): a, b = i * M + j, i * M + (j + 1) % M; P.f.append([a, a + M, b + M, b]); P.uv.append([(l * i, per[j]), (l * i + l, per[j]), (l * i + l, per[j + 1]), (l * i, per[j + 1])])
        if caps: P.f += [list(range(M)), [n * M + j for j in range(M)][::-1]]; P.uv += [[(50 + u, v) for u, v in pr], [(60 - u, v) for u, v in pr][::-1]]
        if P.volume() < 0: P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]
        return P
    put(to(radial(1.985, -39, 219, 20, .19, .34), 'plank', 'strip', 7, ld=.9, ang=30, k=1.0).tint(2.6, 1.95, .42, a=.5))
    for k in (-24, -6, 14, 166, 186, 204): PT(radial(1.985, k - 3.2, k + 3.2, 1, .225, .375, caps=True), BLK, k, ld=.8)
    n = 16; A = [-33 + 246 * i / n for i in range(n + 1)]
    for t in (-1, 1): rod([P_(2.34, a, t * .15) for a in A], .024, t, 4, .9, up=(0, 1, .01), ld=.4); [rod([P_(2.08 if i % 2 else 2.34, a, t * .15), P_(2.34 if i % 2 else 2.08, b, t * .15)], .012, i, 3, .9, up=(0, 1, .01), ld=.4) for i, (a, b) in enumerate(zip(A, A[1:]))]; rod([P_(3.10, 57 + 66 * i / 8, t * .15) for i in range(9)], .022, t, 4, .9, up=(0, 1, .01), ld=.4)
    for a in (57, 79, 101, 123): [rod([P_(2.34, a, t * .15), P_(3.10, a, t * .15)], .018, t, 3, .9, up=(0, 1, .01), ld=.4) for t in (-1, 1)]; rod([P_(3.10, a, -.15), P_(3.10, a, .15)], .014, a, 3, .9, ld=.4)
    banner(lambda u, v, sd: tuple(P_(2.385 + .68 * v, 119.5 - 59 * u, sd * (.18 + .025 * math.sin(math.pi * v) * math.sin(math.pi * u)))), 'cloth_tricks', 2, 12, .04); lace([(P_(r0, a, sd * .18), P_(r1, a + (1.4 if a > 90 else -1.4), sd * .15)) for a in (119.5, 60.5) for r0, r1 in ((2.385, 2.34), (3.065, 3.10)) for sd in (-1, 1)]); [foot(cx + s * 1.86, f't{s}', 1.0) for s in (-1, 1)]
    def star(R_, d, x, z, rot, T):
        P = Part([V(0, -d, 0), V(0, d, 0)]); m = 10
        for i in range(m): r = R_ if i % 2 == 0 else R_ * .47; a = math.radians(90 + rot + 36 * i); P.v += [V(r * math.cos(a), -.05, r * math.sin(a)), V(r * math.cos(a), .05, r * math.sin(a))]
        for i in range(m): a, b = 2 + 2 * i, 2 + 2 * ((i + 1) % m); P.f += [[0, b, a], [1, a + 1, b + 1], [a, b, b + 1, a + 1]]
        if P.volume() < 0: P.f = [f[::-1] for f in P.f]
        E(P.boxuv().mv(cx + x, y, z), T, 1, .5, 6, .7, 10)
    star(.80, .20, .05, 4.98, -12, (.98, .40, .09)); star(.93, .045, .05, 4.98, -12, WHITE); star(.30, .11, -1.36, 4.12, 14, PINK); star(.24, .10, 1.42, 4.10, 30, WHITE); rod([P_(3.08, 96), P_(3.6, 92)], .03, 1, 4, .9, up=(0, 1, .01)); [rod([P_(3.10, 57 if x > 0 else 123), V(cx + x, y, 4.1)], .016, 1, 3, .9, up=(0, 1, .01)) for x in (-1.36, 1.42)]
    heap(cx - .5, y, zc + 3.06, .5, .20, .12, 'tt', 9)
    # FREERIDE: hewn timbers form two peaks you walk through, blue boards and white caps between them
    cx = G['gateFreeride']
    for s in (-1, 1):
        for d in (-.19, .19): h([(cx + s * 2.02, y + d, 0), (cx + s * 1.84, y + d, 3.0)], .19, .17, f'f{s}{d}', up=(0, 1, 0)); 
        h([(cx + s * 2.40, y, .05), (cx + s * 1.96, y, 1.95)], .13, .15, f'g{s}', 'beam_c', up=(0, 1, 0), caps=(False, False)); foot(cx + s * 2.05, f'f{s}', 1.1); truss((cx + s * 2.0, y, .15), (cx + s * 1.85, y, 2.6), (1, 0, 0), .02, .28, 6, .9, .012)
    ap, a2 = V(cx + .20, y, 5.25), V(cx + 1.32, y, 4.28)
    for d in (-.13, .13): o = V(0, d, 0); h([V(cx - 2.32, y, 2.62) + o, ap + (ap - V(cx - 2.32, y, 2.62)).normalized() * .22 + o], .17, .20, f'h{d}a', up=(0, 1, 0)); h([V(cx + .92, y, 3.94) + o, ap + (ap - V(cx + .92, y, 3.94)).normalized() * .22 + o], .17, .20, f'h{d}b', up=(0, 1, 0)); h([V(cx + 2.40, y, 2.62) + o, a2 + (a2 - V(cx + 2.40, y, 2.62)).normalized() * .2 + o], .17, .20, f'h{d}c', up=(0, 1, 0)); h([V(cx + .80, y, 3.80) + o, a2 + (a2 - V(cx + .80, y, 3.80)).normalized() * .2 + o], .15, .18, f'h{d}d', up=(0, 1, 0))
    for poly, T, d in (([(-1.62, 3.42), (1.72, 3.42), (1.32, 4.10), (.90, 3.84), (.20, 5.02)], SKY, .050), ([(.20, 5.06), (-.42, 4.42), (-.22, 4.24), (.0, 4.46), (.2, 4.14), (.38, 4.42), (.56, 4.30)][::-1], WHITE, .066), ([(1.32, 4.14), (.98, 3.92), (1.18, 3.72), (1.34, 3.88), (1.58, 3.70)][::-1], WHITE, .066), ([(.20, 4.14), (.38, 4.42), (.56, 4.30), (.90, 3.84), (1.18, 3.72), (1.2, 3.42), (.4, 3.42)], (.09, .27, .58), .058)):
        a = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))); poly = poly if a > 0 else poly[::-1]
        for sd in (-1, 1): p2 = poly if sd < 0 else [(-x, z) for x, z in poly][::-1]; f, s_ = solid2d([p2], -d, 0, 0); f = f if sd < 0 else f.x(S180); PT(f.mv(cx, y, 0), T, 1, ld=.8)
    truss((cx - 1.95, y, 3.15), (cx + 1.95, y, 3.15), (0, 0, 1), .84, .30, 6); banner(lambda u, v, sd: (cx + (u - .5) * 3.4, y + sd * (.265 + .035 * math.sin(math.pi * v) * math.sin(math.pi * u)), 2.72 + .87 * v), 'cloth_free', 3); lace([(V(cx + s * 1.70, y + sd * .265, z), V(cx + s * 1.92, y + sd * .20, z)) for s in (-1, 1) for z in (2.78, 3.5) for sd in (-1, 1)])
    heap(cx + .20, y, 5.40, .24, .26, .14, 'ft', 9); heap(cx + 1.32, y, 4.42, .22, .24, .11, 'ft2', 8)
    # pads: printed boards let into the snow
    r = 1.3; pads = ((G['gateRace'], 'pad_race', [(-r + .06, -r), (r - .06, -r), (r, -r + .06), (r, r - .06), (r - .06, r), (-r + .06, r), (-r, r - .06), (-r, -r + .06)]), (0, 'pad_tricks', [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 12)]), (G['gateFreeride'], 'pad_freeride', [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)]))
    for cx, reg, poly in pads: q = P3([V(cx + a, y + b, .030) for a, b in poly], [list(range(len(poly)))], [[tuple(p) for p in poly]], sheet='HutProps', ang=5, ld=1.2); q.t = [[win(reg, .5 + a / (2 * r), .5 + b / (2 * r)) for a, b in poly]]; q.c = [[(.5, .5, .5, .35)] * len(poly)]; put(q); rim = Part(); m = len(poly); rim.v = [V(cx + a, y + b, .030) for a, b in poly] + [V(cx + a * 1.018, y + b * 1.018, -.01) for a, b in poly]; rim.f = [[i, m + i, m + (i + 1) % m, (i + 1) % m] for i in range(m)]; PT(rim.boxuv(), BLK, ld=.5)
# --------------------------------------------------------------------------------------------------- things to play with
@K.fine
def firebowl(bx_, by, at):
    """Forged bowl on a ring of field stones: thick rolled rim, two ring handles, charred logs over a bed of coals that still glows."""
    r = rnd('fb')
    for i in range(9): put(rock(.40, .27, .38, f'fb{i}', 64, 8, .06, ld=.9, tint=r.uniform(.46, .66)).mv(0, 0, 0).rot('Z', 90).mv(.42, 0, -.02).rot('Z', i * 40 + r.uniform(-3, 3)).mv(bx_, by))
    I(lathe([(.14, .235), (.26, .262), (.37, .318), (.46, .395), (.520, .490), (.548, .585), (.556, .598), (.557, .612), (.549, .622), (.536, .621), (.529, .610), (.520, .560), (.470, .470), (.38, .43)], 40.0).mv(bx_, by), 1, .95, k=2, ang=62)
    for a in (28, 208):
        p = at(.553, a, .560); d = at(1, a, 0) - at(0, a, 0); s = V(-d.y, d.x, 0); I(tube([p + d * (.012 + .012 * (1 - math.sin(t))) + s * .062 * math.cos(t) + V(0, 0, -.050 + .055 * math.sin(t)) for t in [2 * math.pi * k / 16 for k in range(16)]], .0085, 6.0, closed=True, up=tuple(d)), a, 1.1, ang=70); [I(rbox(.030, .030, .036, .004).rot('Z', a).mv(*(p + s * q - d * .004 + V(0, 0, -.018))), (a, q), 1.0) for q in (-.040, .040)]
    n = 20; rr = (0, .15, .28, .39, .478); P = Part([V(bx_, by, .492)] + [V(bx_ + q * math.cos(2 * math.pi * i / n), by + q * math.sin(2 * math.pi * i / n), .492 - .022 * (q / .478) ** 2 + .016 * nz((q * 6 * math.cos(i * 6.283 / n), q * 6 * math.sin(i * 6.283 / n), 2), 1.6)) for q in rr[1:] for i in range(n)]); P.f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n] for k in range(3) for i in range(n)]; P.uv = [[(P.v[i].x, P.v[i].y) for i in f] for f in P.f]; q = to(P, 'ash', 'window', 1, ang=90).tint(.42, .40, .40, a=.1); put(q.shade(lambda p: (lambda g: (1 + 3.2 * g, 1 + .7 * g, 1 - .4 * g))(clamp(1 - math.hypot(p.x - bx_, p.y - by) / .34 + .5 * nz(p, 9)))))
    for i in range(22): a, d = r.uniform(0, 360), .44 * r.random() ** .6; g = d < .30 and i % 3 == 0; q = rock(r.uniform(.06, .11), r.uniform(.05, .08), r.uniform(.045, .07), f'bc{i}', 26, 6, .1, reg='char', k=.8, tint=.75); q = q.tint(2.6, .75, .22) if g else q; put(q.rot('Z', a).mv(*at(d, a, .470)))
    for i, (a, d0, d1, z0, z1, rd) in enumerate(((10, .34, -.05, .50, .73, .046), (130, .33, -.04, .50, .74, .042), (250, .34, -.05, .50, .72, .048), (70, .36, -.10, .53, .66, .036))): put(roundlog(at(d0, a, z0), at(d1, a + 14, z1), rd, 'char', f'bl{i}', 14, .16, caps=(True, True), end='char', wob=.09, taper=.85).tint(.62, .60, .60), 'HutStone')
def campfire():
    C[0] = 'Yard'; bx_, by = L.BOWL; at = lambda r, a, z=0: K.pol(r, a, z, (bx_, by)); R = rnd('cf'); [R.uniform(-3, 3) for _ in range(9)]; firebowl(bx_, by, at)
    for k in range(3):
        a = 143.5 + k * 36.5
        for j, (rr, w) in enumerate(((1.87, .19), (2.08, .20))): H([at(rr, a - 16.8 + 33.6 * i / 3, .435) for i in range(4)], w, .055, f'cb{k}{j}', worn=1.4, tint=.95, wane=(.008, .02))
        for t in (-10, 10): p = at(1.975, a + t); put(roundlog((p.x, p.y, -.01), (p.x, p.y, .41), .13, 'bark', f'{k}{t}', 9, 9, up=(0, 1, 0), ld=.6))
        if k != 1: heap(*at(2.02, a + (-6 if k else 7), .455), .16, .34, .06, f'cs{k}', 9, 1, a + (90 if 0 else 0))
    # forked stand for the marshmallow sticks, firewood stacked beside the bench
    x, y = at(1.05, 62).xy; put(roundlog((x, y, -.02), (x + .02, y, .62), .022, 'bark', 'fk', 6, .4, up=(0, 1, 0))); [put(roundlog((x + .02, y, .58), (x + .02 + s * .06, y + s * .02, .72), .014, 'bark', f'fk{s}', 5, 9, up=(0, 1, 0), caps=(False, True))) for s in (-1, 1)]
    # flames, glow and sparks go into the shared effects mesh
    Q = P3([], [], [], [], [], sheet='HutFire', ang=5)
    def card(c, w, h, kind, ph, st, cell=None, foot=False): n = len(Q.v); of = [(-w / 2, 0 if foot else -h / 2), (w / 2, 0 if foot else -h / 2), (w / 2, h if foot else h / 2), (-w / 2, h if foot else h / 2)]; Q.v += [V(c[0] + a, c[1], c[2] + b) for a, b in of]; Q.f.append([n, n + 1, n + 2, n + 3]); Q.uv.append(of); Q.c.append([(kind, ph, st, 1)] * 4); u0, u1 = (0, 1) if cell is None else (cell / 4, cell / 4 + .25); Q.t.append([(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
    card((bx_, by, .95), 1.7, 1.7, .5, 0, .22); card((bx_ + .06, by - .06, .44), .40, .58, 0, .45, 1, 3, True); card((bx_ - .08, by + .07, .44), .46, .74, 0, .1, 1, 1, True); [card((bx_ + R.uniform(-.2, .2), by + R.uniform(-.2, .2), R.uniform(.9, 1.5)), .010, .016, .25, i / 7, 1) for i in range(7)]
    [card((5.83, -12.72, 1.09 + .05 * i), .10 + .03 * i, .16, 1.0, i / 3 + .1, .30) for i in range(3)]; [card((sg * 2.12, -.94, 2.37), .42, .42, .5, .2, .30) for sg in (-1, 1)]; add('Yard', Q, 'Fx')
def frame(x, y, w, h, s, T=1.0):
    """Two posts with braces and a beam with a little snow; it stands across x."""
    for sg in (-1, 1): H([(x + sg * w / 2, y, -.03), (x + sg * w / 2, y, h)], .13, .13, (s, sg), 'beam_a', up=(0, 1, 0), wane=(.012, .03), tint=T, seg=1.2, caps=(False, False)); H([(x + sg * w / 2, y - .34, .05), (x + sg * w / 2, y + .34, .05)], .12, .12, (s, sg, 'f'), 'beam_b', wane=(.012, .03)); H([(x + sg * w / 2, y, h - .36), (x + sg * (w / 2 - .30), y, h - .02)], .07, .09, (s, sg, 'b'), 'beam_c', caps=(False, False)); heap(x + sg * w / 2, y + .30, -.01, .24, .20, .10, (s, sg).__repr__(), 8)
    H([(x - w / 2 - .20, y, h + .05), (x + w / 2 + .20, y, h + .05)], .16, .15, (s, 'top'), 'beam_a', wane=(.015, .04)); heap(x, y, h + .12, w / 2 + .16, .08, .10, f'{s}', 10)
def ringers():
    C[0] = 'Yard'; x, y = TROUGH; frame(*BELL, .92, 2.05, 'bell'); frame(*GONG, 1.02, 1.95, 'gong')
    I(bx(.10, .18, .02).mv(BELL[0], BELL[1], 2.005), 1, 1.0); I(bx(.40, .05, .02).mv(GONG[0], GONG[1], 1.905), 1, 1.0)
    # trough: a hollowed trunk on two cross logs, full of snow for snowballs
    N, l, r = 9, .82, .25; P = Part(); pr = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [0, -30, -60, -90, -120, -150, -180]] + [(-r + .055, .005), (-r + .075, -.06), (r - .075, -.06), (r - .055, .005)]; q = sweep([(x, y - l, .52), (x, y - .3, .52), (x, y + .3, .52), (x, y + l, .52)], pr[::-1], caps=(False, False)); put(to(q, 'log_a', 'window', 3, ld=.9, ang=40, k=1).tint(.86)); 
    for s in (-1, 1): e = Part([V(x + a, y + s * l, .52 + b) for a, b in [p for p in pr[:7]]], [list(range(7)) if s < 0 else list(range(7))[::-1]]); n = (e.v[e.f[0][1]] - e.v[e.f[0][0]]).cross(e.v[e.f[0][2]] - e.v[e.f[0][0]]).y * s; e.f = [e.f[0] if n > 0 else e.f[0][::-1]]; e.uv = [[(e.v[i].x, e.v[i].z) for i in e.f[0]]]; q = P3(e.v, e.f, e.uv, sheet='HutTimber', ang=5); q.t = [[win('end_log', .5 + (e.v[i].x - x) / .56, .5 + (e.v[i].z - .52) / .56) for i in e.f[0]]]; q.c = [[(.5, .5, .5, .4)] * 7]; put(q); H([(x - .34, y + s * .5, .14), (x + .34, y + s * .5, .14)], .17, .30, f'tr{s}', 'beam_b', wane=(.02, .05))
    SN(sheet(lambda u, v: (x + (v - .5) * .40, y + (u - .5) * 1.60, .47 + (.10 + .05 * nz((u * 5, v * 2, 0), 1, 3)) * (math.sin(math.pi * v) * math.sin(math.pi * u)) ** .5 if 0 < u < 1 and 0 < v < 1 else .465), 8, 4, flip=True), 'ts', 1.0); sc = (x + .33, y + .3)
    for s in (-1, 1): heap(x + s * .30, y + s * .35, -.01, .26, .55, .15, f'th{s}', 9)
def wallside():
    C[0] = 'Yard'; R = rnd('ws')
    planks((4.6, .05, .435), (6.6, .05, .435), .44, 3, .05, 'bn', (0, 1, 0), worn=1.4, tint=.95)
    for x in (4.88, 6.32): [H([(x, yy, -.01), (x, yy * .8 + .01, .41)], .09, .08, (x, yy), up=(0, 1, 0), tint=.7, caps=(False, False)) for yy in (-.12, .22)]; H([(x, -.18, .38), (x, .27, .38)], .05, .07, (x, 'c'), tint=.7)
    heap(4.95, -.05, .455, .28, .14, .07, 'bh', 9); q = to(rbox(.62, .42, .035, .012, 1, .004).rot('Z', 6).mv(6.0, .05, .46), 'white', 'window', 1, ld=.9)
    q.t = [[win('checker4', clamp(.1 + .8 * (q.v[i].x - 5.6) / .8), clamp(.1 + .8 * (q.v[i].y + .2) / .5)) for i in f] for f in q.f]; put(q.tint(1.0, a=.2))
    crate(-3.4, -.55, 0, .92, .62, .50, 8, 'c1', tint=.9, slat_h=.16); crate(-3.32, -.58, .50, .60, .46, .40, -9, 'c2', tint=.7, slat_h=.13); crate(8.62, -.42, 0, .80, .66, .54, -6, 'c3', tint=.8, slat_h=.18); crate(8.80, -.45, .54, .54, .48, .36, 12, 'c4', tint=1.0, slat_h=.18); heap(8.80, -.45, .86, .26, .22, .12, 'crs', 9); heap(-3.62, -.42, .48, .22, .18, .10, 'crt', 8); heap(-3.32, -.58, .83, .285, .215, .075, 'crv', 9); [put(to(q.mv(-3.35 + dx, -.60, .88), 'bark', 'window', 1, ld=.6).tint(2.2, 1.5, .8)) for dx, q in ((-.10, lathe([(.05, 0), (.07, .05), (.04, .10), (0, .12)], 7)), (.09, lathe([(.05, 0), (.065, .05), (.04, .09), (0, .11)], 7)))]
    for i, (x, T) in enumerate(((3.05, RED), (3.45, SKY))):       # snow shovels
        k = lambda P: P.rot('X', 18.2 + i).rot('Y', (-3, 4)[i]).mv(x, -.735, -.022); put(to(k(tube([(0, 0, .30), (0, 0, 1.36)], .017, 6, (False, False), up=(0, 1, 0))), 'plank', 'window', i, ld=.8).tint(1.1)); E(k(tube([(-.07, 0, 1.37), (.07, 0, 1.37)], .018, 5)), BLK, 1); E(k(sheet(lambda u, v: ((u - .5) * (.36 - .06 * v), -.055 * (1 - (2 * u - 1) ** 2) * (.4 + v) + .055, .02 + .42 * v), 4, 2, .012)), T, 1)
    k = lambda P: P.rot('X', 76).mv(7.55, -.60, .06)                # sled
    for s in (-1, 1): put(to(k(sweep(smooth_path([(s * .2, -.02, .0), (s * .2, .5, .0), (s * .2, .92, .02), (s * .2, 1.12, .12), (s * .2, 1.1, .26)], 7), rect(.035, .045))), 'plank', 'window', s, ld=.8, ang=30).tint(1.0)); [put(to(k(sweep([(s * .2, yy, .02), (s * .2, yy, .19)], rect(.035, .03), up=(0, 1, 0), caps=(False, False))), 'plank', 'window', yy, ld=.5).tint(.8)) for yy in (.15, .5, .85)]
    for i in range(5): P = k(bx(.082, 1.0, .02).mv((i - 2) * .095, .52, .19)); PT(P, RED, i) if i % 2 == 0 else put(to(P, 'plank', 'window', i, ld=.8).tint(1.1))
    # skis and boards stuck in the drift beside the terrace
    def plank_(w, h, reg, x, y, r1, r2, tip=.16):
        n = 5; pf = lambda t: (w / 2 * (1 - (max(0, t - .86) / .14) ** 2 * .75), .07 * max(0, (t - .84) / .16) ** 2); z0 = HH(x, y) - .20
        for sd in (-1, 1):
            q = P3(sheet='HutProps', ang=60, ld=.8); T = [0, .5, .84, .93, 1.0]
            for t in T: a, b = pf(t); q.v += [V(-a, sd * .006 - b, t * h), V(a, sd * .006 - b, t * h)]
            for i in range(len(T) - 1): q.f.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2]); q.uv.append([(q.v[j].x, q.v[j].z) for j in q.f[-1]]); q.t.append([win(reg, q.v[j].z / h * .98 + .01, .5 + q.v[j].x / w * .94) for j in q.f[-1]]); q.c.append([(.5, .5, .5, .6)] * 4)
            f = q.f[0]; ((q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]).y * sd < 0) and flip(q); put(q.rot('X', r1).rot('Y', r2).mv(x, y, z0))
        heap(x, y, HH(x, y) - .02, .22, .20, .10, f'sk{x}', 8)
    for a in ((.10, 1.7, 'ski', -10.75, 8.8, 4, 3), (.10, 1.7, 'ski', -10.58, 8.86, 2, -5), (.28, 1.5, 'board_a', -11.1, 9.5, -6, 4), (.28, 1.5, 'board_b', 10.95, 9.6, 5, -4), (.10, 1.7, 'ski', 10.62, 8.7, 3, 5), (.10, 1.7, 'ski', 10.78, 8.76, 1, -3)): plank_(*a)
    # snowman with goggles, beanie, scarf
    sx, sy = -13.0, 7.2; g = HH(sx, sy); k = lambda P: P.rot('Z', 65).mv(sx, sy, g)
    for r_, z, s in ((.52, .36, 1), (.38, .98, 2), (.27, 1.44, 3)): SN(lathe([(r_ * math.cos(math.radians(a)), r_ * math.sin(math.radians(a)) * .92) for a in (-50, -20, 10, 40, 65)] + [(0, r_ * .92)], 12.0, .03, s).mv(sx, sy, g + z), s, .6)
    E(k(lathe([(.28, 1.41), (.315, 1.43), (.315, 1.53), (.27, 1.54)], 6, arc=(215, 325))), (.95, .50, .12), 1); E(k(lathe([(.275, 1.45), (.288, 1.46), (.288, 1.51), (.27, 1.515)], 10)), BLK, 1); E(k(lathe([(.27, 1.555), (.29, 1.60), (.24, 1.74), (.13, 1.83), (0, 1.86)], 10, .02)), PINK, 1, .1, ang=70); E(k(lathe([(.23, 1.18), (.32, 1.20), (.29, 1.29), (.2, 1.29)], 10, .03, 5)), RED, 1, .1, ang=70); E(k(sheet(lambda u, v: (.10 + .13 * u + .03 * v, -math.sqrt((.312 + .075 * min(1, v * 2)) ** 2 - (.10 + .13 * u + .03 * v) ** 2), 1.22 - .42 * v), 1, 2, .02)), RED, 1, .1); E(k(lathe([(.035, 0), (0, .24)], 6).rot('X', 95).mv(0, -.25, 1.38)), (.98, .40, .08), 1)
    for s in (-1, 1): put(to(k(tube([(s * .33, 0, 1.05), (s * .62, -.05, 1.25), (s * .82, -.12, 1.52)], .018, 4)), 'bark', 'window', s, ld=.5))
    # flags
    for x, y, h, w, fh in ((-10.35, 11.35, 5.6, 1.9, 1.11), (10.35, 11.35, 5.6, 1.9, 1.11), (11.2, 20.6, 3.4, 1.2, .70), (-11.2, 20.6, 3.4, 1.2, .70)):
        z0 = HH(x, y) - .3; top = z0 + h + .3; put(to(tube([(x, y, z0), (x, y, z0 + h * .5), (x, y, top)], lambda t: .055 - .02 * t, 7, (False, False), up=(0, 1, 0)), 'log_b', 'strip', x, ld=.4, ang=60).tint(1.1)); I(lathe([(.03, 0), (.06, .05), (0, .12)], 7).mv(x, y, top), 1, 1.0, reg='brass', ld=.4); heap(x, y, HH(x, y) - .02, .40, .36, .20, f'fp{x}{y}', 9)
        for sd in (-1, 1):
            P = sheet(lambda u, v: (x + .05 + w * u, y + .09 * math.sin(u * 6.5 + v * .7) * u ** .6 - .22 * u * u, top - .12 - fh + fh * v - .10 * u * u), 7, 2).mv(0, sd * .006); q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=80, ld=.4); uvs = [(i / 7, j / 2) for i in range(8) for j in range(3)]; q.t = [[win('flag', uvs[i][0] if sd < 0 else 1 - uvs[i][0], uvs[i][1]) for i in f] for f in q.f]; q.c = [[(.5, .5, .5, uvs[i][0]) for i in f] for f in q.f]; f = q.f[0]; ((q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]).y * sd < 0) and flip(q); put(q, 'Sway')
CABR, CREAM = (.74, .07, .07), (1.02, .90, .72)      # the arrival cabin's red frames and cream walls
def cablecar():
    C[0] = 'Yard'; gx, gy = 12.35, L.CABLE[1]; mx, my = 11.4, -.1; g = HH(mx, my); ld = .6
    put(rock(1.45, 1.25, 1.0, 'cf', 60, 6, .04, reg='stone_b', ld=.6).mv(mx, my, g - .55)); I(rbox(.95, .8, .06, .015).mv(mx, my, g + .43), 1, .8)
    zf = g + .46; top = V(gx, gy - .25, 5.45); el = V(mx + .10, my + .05, 4.15); truss((mx, my, zf), el, (1, 0, 0), .52, .46, 5, .95, .034, .5); truss(el, top, (1, 0, 0), .36, .34, 3, .95, .030, .5); PT(rbox(.62, 1.9, .16, .03).mv(gx, gy + .50, 5.40), CABR, 1); heap(gx, gy + .5, 5.55, .24, .85, .15, 'arm', 10); [PT(rbox(.62, .56, .10, .02).mv(p.x, p.y, p.z - .05), CABR, 1) for p in (el,)]
    zc = 4.72; I(lathe([(.52, -.03), (.70, -.07), (.645, 0), (.70, .07), (.52, .03)], 14).mv(gx, gy + .55, zc), 1, .9, ang=35); PT(lathe([(.0, -.03), (.53, -.03)][::-1], 14).mv(gx, gy + .55, zc).x(Matrix.Identity(4)), YEL); q = lathe([(.53, .035), (0, .035)], 14).mv(gx, gy + .55, zc); PT(q, YEL); P = lathe([(0, -.036), (.53, -.036)], 14).mv(gx, gy + .55, zc); PT(P, YEL); rod([(gx, gy + .55, zc), (gx, gy + .55, 5.42)], .07, 1, 7, up=(0, 1, 0))
    for y0 in (-.13, 1.23): a, b = V(gx - .1 * 0, gy + y0, zc), V(78, gy + y0 - 16, -34); rod([a.lerp(b, t) - V(0, 0, 9 * t * (1 - t)) for t in (0, .02, .1, .3, .6, 1)], .026, y0, 3, .8, ld=.08)
    # cabin: rounded lacquered shell, dark glass band, white roof
    W, Dp, n = 1.9, 1.86, 16; rr = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(4): a = math.radians(a0 + 30 * k); rr.append((sx * (W / 2 - .42) + .42 * math.cos(a), sy * (Dp / 2 - .42) + .42 * math.sin(a)))
    prof = [(.04, .66, .72), (.10, .84, .86), (.42, .98, .97), (.95, 1.02, 1.0), (1.02, 1.02, 1.0), (1.86, .95, .94), (1.93, .93, .92), (2.12, .80, .82), (2.20, .60, .62)]
    def shell(rows, T, a=.6, off=0, cap=0, wood=False):
        P = Part(); l = [0]; per = [0]; [per.append(per[-1] + math.dist(rr[j], rr[(j + 1) % n])) for j in range(n)]
        for k, (z, sx, sy) in enumerate(rows): P.v += [V(gx + x * sx + math.copysign(off, x), gy + y * sy + math.copysign(off, y), z) for x, y in rr]; k and l.append(l[-1] + math.hypot(z - rows[k - 1][0], (sx - rows[k - 1][1])))
        for k in range(len(rows) - 1):
            for j in range(n): c, b = k * n + j, k * n + (j + 1) % n; P.f.append([c, b, b + n, c + n]); P.uv.append([(per[j], l[k]), (per[j + 1], l[k]), (per[j + 1], l[k + 1]), (per[j], l[k + 1])])
        if cap: i = [(len(rows) - 1) * n + j for j in range(n)] if cap > 0 else list(range(n))[::-1]; P.f.append(i); P.uv.append([(P.v[j].x + 20, P.v[j].y * cap) for j in i])
        if not wood: E(P, T, 1, a, 60, ld, 40); return
        q = to(P, 'plank', 'window', 6, ld=ld, ang=40, k=1); q.t = [[win('plank', b * .5, (a * 3.2) % 1 if 0 else clamp(a / per[-1])) for a, b in f] for f in P.uv]; q.t = [[win('plank', b * .45 + (i % n) * .37, .02 + .96 * (0 if e in (0, 3) else 1)) for e, (a, b) in enumerate(f)] if len(f) == 4 else [win('plank', a * .3, .1 + .8 * clamp(.5 + b * .4)) for a, b in f] for i, f in enumerate(P.uv)]; put(q.tint(.62, .50, .42))      # upright boards round the lower wall
    shell(prof[:4], (.42, .20, .09), wood=True, cap=-1); shell(prof[4:6], (.10, .14, .19), .95); shell(prof[5:], CREAM, cap=1); shell([(.60, .995, .985), (.66, 1.0, .99)], YEL, off=.010)
    shell([(.93, 1.02, 1.0), (.95, 1.045, 1.025), (1.07, 1.04, 1.02), (1.08, 1.015, .995)], CABR); shell([(1.76, .965, .955), (1.77, .99, .98), (1.89, .97, .96), (1.90, .945, .935)], CABR); q0 = lambda z: next(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if a[0] <= z <= b[0])
    for j, (x, y) in enumerate(rr):      # window posts: at both ends of every rounded corner; door posts in the middle
        if j % 4 in (0, 3): u = V(x, y, 0).normalized(); PT(sweep([(gx + x * q0(z) * 1.01, gy + y * q0(z) * 1.01, z) for z in (1.04, 1.80)], rect(.10, .05), up=tuple(u), caps=(False, False)), CABR, 1)
    for s in (-1, 1): [PT(sweep([(gx + s * (q0(z) * W / 2 + .008), gy + yy, z) for z in (.14, .42, .95, 1.86)], rect(.07, .035), up=(s, 0, 0), caps=(False, False)), CABR, 1) for yy in (-.46, 0, .46)]
    for s in (-1, 1): rod([(gx - .97, gy + s * .16, 1.18), (gx - 1.03, gy + s * .16, 1.22), (gx - 1.02, gy + s * .16, 1.5), (gx - .96, gy + s * .16, 1.54)], .014, s, 4, 1.4)
    rod(smooth_path([(gx, gy, 2.16), (gx, gy, 2.5), (gx, gy - .10, 3.2), (gx, gy - .13, 4.2), (gx, gy - .13, 4.70)], 6), .05, 1, 5, .9, up=(1, 0, 0)); PT(rbox(.16, .5, .18, .03).mv(gx, gy - .13, 4.62), YEL, 1); heap(gx + .05, gy + .05, 2.19, .54, .48, .15, 'gr', 11)
def rim():
    """Rope fence round the summit, firs and rocks on its flanks."""
    C[0] = 'Outer'; prev = None
    for i, (x, y) in enumerate(L.fence_path()):
        z = HH(x, y); put(to(tube([(x, y, z - .3), (x, y, z + 1.08)], .040, 4, (False, True), up=(0, 1, 0)), 'log_b', 'strip', i, ld=.4).tint(1.0)); 
        if prev: a, b = V(*prev), V(x, y, z); [put(to(tube([a + V(0, 0, hh), b + V(0, 0, hh)], .012, 3, (False, False)), 'bark', 'window', i, ld=.12, k=3).tint(1.9, 1.5, 1.1)) for hh in (.55, .98)]
        prev = (x, y, z)
    R = rnd('oc')
    for i, (a, re, s) in enumerate(((150, 22.8, 1.5), (163, 24.5, 2.2), (200, 23.5, 1.8), (232, 24, 2.4), (262, 22.8, 1.6), (300, 24, 2.3), (338, 23.3, 1.7), (12, 24.2, 2.2))):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a)); r = 5
        while L.r_eff(r * dx, -2 + r * dz) < re: r += .05
        x, y = r * dx, -2 + r * dz; z = HH(x, y); q = rock(s * 1.3, s, s * 1.05, f'o{i}', 36, 12, .16, ld=.3, tint=.8, k=2.5, square=2.6, cut_in=(.62, .95)).rot('Z', R.uniform(0, 360)).mv(x, y, z - s * .42); put(q, cell='Outer'); hi = max(p.z for p in q.v); T_ = [p for p in q.v if p.z > hi - s * .22]; mx, my = sum(p.x for p in T_) / len(T_), sum(p.y for p in T_) / len(T_); heap(mx, my, hi - s * .13, s * .36, s * .30, s * .20, f'oh{i}', 9)
    for i, (x, y, h) in enumerate(((-17.0, -9.5, 4.6), (-15.2, -13.2, 3.4), (-18.6, -5.2, 3.0), (15.6, -11.5, 4.4), (18.2, -7.0, 3.2), (-17.2, 5.6, 3.6), (17.6, 7.2, 3.9))): fir(x, y, h, i)
def fir(x, y, h, s):
    """The slope's own snowy trees: three crossed cut-out cards. They hang in the cloth mesh: same sheet, same cut-out, a little wind."""
    R = rnd(('fir', s).__repr__()); z = HH(x, y) - .12; reg = 'fir%d' % (s % 2); yw = R.uniform(0, 180); T = R.uniform(1.0, 1.2); rows = [(0, .12), (.115, .16), (.125, 1.0), (.42, .80), (.74, .40), (1, .07)]; tx = lambda u, v: win(reg, u, v) if reg == 'fir0' else win(reg, v, 1 - u)
    for c in range(3):
        a = math.radians(yw + 60 * c); d = V(math.cos(a), math.sin(a), 0) * (h * .30); q = P3(sheet='HutProps', ang=180, ld=.35); q.n = []
        for t, w in rows:
            for sg in (-1, 1): q.v.append(V(x, y, z + h * t) + d * (sg * w)); q.n.append((d.normalized() * (sg * .75 * w ** .5) + V(0, 0, .8)).normalized())
        for k in range(len(rows) - 1): f = [2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2]; q.f.append(f); uv = [(sg * w, t) for sg, (t, w) in ((-1, rows[k]), (1, rows[k]), (1, rows[k + 1]), (-1, rows[k + 1]))]; q.uv.append([(u * h * .3, v * h) for u, v in uv]); q.t.append([tx(.5 + u * .476, .008 + v * .98) for u, v in uv]); q.c.append([(.5 * T * g, .5 * T * g, .5 * T * g, .16 * v * v) for u, v in uv for g in (.55 + .45 * v ** .6,)])
        put(q, 'Sway', cell='Yard')
ALL = (deck, summit, rails, outer, oroof, sign, gates, campfire, ringers, wallside, cablecar, rim)
