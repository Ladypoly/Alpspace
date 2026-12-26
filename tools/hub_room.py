"""The rest of the hut's inside: bar, long table, mountain table, boards, gear wall, nook, coats, jukebox. Used by hub_hut.py.
Cell 'Room' is the left and middle of the room, 'Bar' its right side; both share one lightmap square."""
import math
import numpy as np
import hub_corner as K, hub_layout as L, hub_sheets as SH
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_corner import add, fine, pillow, soft_piece, plain, quad, WC, WIN, WZ0, WZ1
import hub_ware as W
S180 = Matrix.Rotation(math.pi, 4, 'Z'); CELL = ['Room']
WHITE, RED, NAVY, GREEN, GREY, YEL, BLK = (.98, .96, .92), (.80, .12, .10), (.12, .18, .36), (.14, .30, .22), (.42, .42, .42), (.95, .66, .16), (.10, .10, .11)
COP = (1.26, .70, .47)      # copper as a tint of the neutral polished metal
def T3_(t): return t if isinstance(t, tuple) else (t, t, t)
def put(p, name=None, cell=None): return add(cell or CELL[0], p, name)
def I(P, s=1, T=1.2, k=1.0, reg='iron', a=1.0, ld=.8, ang=40, cell=None): return put(to(P, reg, 'window', s, k=k, ld=ld, ang=ang).tint(*T3_(T), a=a), cell=cell)       # metal
def E(P, T, s=1, a=.5, k=60, ld=.8, ang=45, cell=None): return put(to(P, 'enamel', 'window', s, k=k, ld=ld, ang=ang).tint(*T3_(T), a=a), cell=cell)                         # paint and glaze
def H(p, w, h, s, reg='plank', cell=None, **k): k.setdefault('wane', (.004, .012)); k.setdefault('wob', .002); k.setdefault('seg', 1.7); return put(hewn(p, w, h, reg, s, **k), cell=cell)
def Z(x, y, z0, z1, w, d, s, reg='plank', **k): k.setdefault('caps', (False, True)); return H([(x, y, z0), (x, y, z1)], w, d, s, reg, up=(0, 1, 0), **k)       # an upright: w along x, d along y
def planks(p0, p1, width, n, th, s, across, reg='plank', cell=None, **k):
    """Boards side by side: p0 to p1 is the middle line, across the direction they lie next to each other."""
    a = Vector(across).normalized(); R = rnd(('pk', s).__repr__()); w = width / n
    for i in range(n): o = a * ((i + .5) * w - width / 2); H([Vector(p0) + o, Vector(p1) + o], w - .004, th, (s, i), reg, cell=cell, tint=k.get('tint', 1.0) * R.uniform(.88, 1.10), **{q: v for q, v in k.items() if q != 'tint'})
def pic(pts, reg, r=(0, 0, 1, 1), T=.5, a=.5, ld=1.0, cell=None):
    """A printed quad: corners from the picture's lower left, against the clock as seen."""
    q0 = quad(pts); q = P3(q0.v, q0.f, q0.uv, sheet=SH.R[reg]['sheet'], ang=5, ld=ld); q.t = [[win(reg, u, v) for u, v in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]]; q.c = [[(*T3_(T), a)] * 4]; return put(q, cell=cell)
def wallpic(c, face, w, h, reg, s, r=(0, 0, 1, 1), b=.035, tint=.6, frame=True, d=.03, ld=1.2):
    """Framed picture on a wall. c its middle on the wall, face the way it looks (unit x or y)."""
    f = Vector(face); u = V(0, 0, 1).cross(f); c = Vector(c) + f * d; z = V(0, 0, 1); pic([c - u * w / 2 - z * h / 2, c + u * w / 2 - z * h / 2, c + u * w / 2 + z * h / 2, c - u * w / 2 + z * h / 2], reg, r, ld=ld); c = c - f * (d * .5 - .006)
    if frame:
        for s2 in (-1, 1): H([c - u * (w / 2 + b) + z * s2 * (h + b) / 2, c + u * (w / 2 + b) + z * s2 * (h + b) / 2], d + .012, b, (s, s2), tint=tint, seg=9, wob=.001); H([c + u * s2 * (w + b) / 2 - z * h / 2, c + u * s2 * (w + b) / 2 + z * h / 2], b, d + .009, (s, s2, 'v'), up=tuple(f), tint=tint, seg=9, caps=(False, False), wob=.001)
def slab(w, d, h, r=.01, n=3, top=None, foot=None):
    """Block on z = 0 with round upright corners (n steps) and rounded edges above and below: top, foot = their radius."""
    top = min(r * .6, h * .45) if top is None else top; foot = min(r * .4, h * .3) if foot is None else foot; r = min(r, w / 2, d / 2); P = Part(); m = 4 * (n + 1); ns = 3 if top > .02 else 2
    rows = [(foot * .7, 0), (0, foot)] + [(top * (1 - math.cos(math.pi / 2 * i / ns)), h - top + top * math.sin(math.pi / 2 * i / ns)) for i in range(ns + 1)]
    for e, z in rows:
        for q in range(4):
            cx, cy = (1, -1, -1, 1)[q] * (w / 2 - r), (1, 1, -1, -1)[q] * (d / 2 - r)
            for i in range(n + 1): t = math.pi / 2 * (q + i / n); P.v.append(V(cx + (r - min(e, r * .98)) * math.cos(t) - max(0, e - r * .98) * (1 if cx > 0 else -1), cy + (r - min(e, r * .98)) * math.sin(t) - max(0, e - r * .98) * (1 if cy > 0 else -1), z))
    l = [0]; [l.append(l[-1] + (P.v[m + (j + 1) % m] - P.v[m + j]).length) for j in range(m)]
    for k in range(len(rows) - 1):
        for j in range(m): P.f.append([k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j]); z0, z1 = k * .0 + rows[k][1] + rows[k][0], rows[k + 1][1] + rows[k + 1][0]; P.uv.append([(l[j], z0), (l[j + 1], z0), (l[j + 1], z1), (l[j], z1)])
    f = [(len(rows) - 1) * m + j for j in range(m)]; P.f += [f, list(range(m))[::-1]]; P.uv += [[(P.v[i].x + 5, P.v[i].y) for i in f], [(P.v[i].x + 9, P.v[i].y) for i in P.f[-1]]]; return P
CRUST = (.80, .36, .10)
def ell(P, sx, sy): return P.sc(sx, sy, 1)
@fine
def at(qs, x=0, y=0, z=0, a=0):
    """Finished pieces to their place, turned by a."""
    M = place(x, y, z, a); [put(q.x(M)) for q in qs]
def bottle(x, y, z, h, r, T, s, label=None, a=.62):
    at(W.bottle(h, r, T, s, a, s[-1] in '01358'), x, y, z, 11)
    if label is not None: wrap(x, y, z + h * .14, r * 1.02, r * 1.2, label, 120, n=5)
@fine
def wrap(x, y, z, r, h, label, arc=90, face=180, n=5):
    """Paper label round a jar, looking towards -x. Its folds lie on the jar's own edges."""
    r = max(r, r / 1.02 + .0025); q = P3(sheet='HutProps', ang=60); c0, r0 = label % 4 / 4, .5 - (label // 4) * .5
    for i in range(n + 1): a = math.radians(face - arc / 2 + arc * i / n); q.v += [V(x + r * math.cos(a), y + r * math.sin(a), z), V(x + r * math.cos(a), y + r * math.sin(a), z + h)]
    for i in range(n): u0, u1 = c0 + .003 + .244 * i / n, c0 + .003 + .244 * (i + 1) / n; q.f.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1]); l = math.radians(arc) * r; q.uv.append([(l * i / n, 0), (l * (i + 1) / n, 0), (l * (i + 1) / n, h), (l * i / n, h)]); q.t.append([win('labels', u0, r0 + .01), win('labels', u1, r0 + .01), win('labels', u1, r0 + .49), win('labels', u0, r0 + .49)]); q.c.append([(.5, .5, .5, .5)] * 4)
    put(q)
def jar(x, y, z, h, r, T, s, label=None, lid='brass'):
    at(W.jar(h, r, T, s, lid), x, y, z, 9)
    if label is not None: wrap(x, y, z + (h * .84 - min(h * .6, r * .95)) / 2, r * 1.02, min(h * .6, r * .95), label)
def mug(M, T, cocoa=False, far=False, **k): return [q.x(M) for q in W.mug(T, cocoa, far, **k)]
def place(x, y, z, a=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
def plate(x, y, z, r=.10, T=WHITE, rim=(.16, .26, .46)): at(W.plate(r, T, rim), x, y, z)
@fine
def stool(x, y, s, h=.66, pad=None):
    """Milking stool: a slice of trunk, sanded and waxed, three legs wedged into it, a buttoned cushion on some."""
    R = rnd(('st', s).__repr__()); a0 = R.uniform(0, 90)
    top = lathe([(0, h - .046), (.158, h - .046), (.176, h - .032), (.178, h - .014), (.170, h - .003), (.156, h), (0, h - .004)], 20.0).fn(lambda p: V(p.x * (1 + .035 * nz(p, 7, a0)), p.y * (1 + .035 * nz(p, 7, a0)), p.z)).mv(x, y); q = P3(top.v, top.f, top.uv, sheet='HutBoards', ang=50, ld=1); T = R.uniform(.44, .56); q.t = []; q.c = []
    for f in top.f:
        c = sum((top.v[i] for i in f), Vector()) / len(f); flat = c.z > h - .003 or c.z < h - .043; a = math.atan2(c.y - y, c.x - x); k = T * (1 if flat else .86)
        ca, sa = math.cos(a0), math.sin(a0); q.t.append([win('plank', a0 + ((top.v[i].x - x) * ca - (top.v[i].y - y) * sa) / SH.R['plank']['mu'], .5 + ((top.v[i].x - x) * sa + (top.v[i].y - y) * ca) / .40) if flat else win('plank', a0 + (a + math.remainder(math.atan2(top.v[i].y - y, top.v[i].x - x) - a, 2 * math.pi)) * .178 / SH.R['plank']['mu'], .30 + (top.v[i].z - h) * 2.5) for i in f]); q.c.append([(k, k * .95, k * .88, .7)] * len(f))
    put(q)
    for k in range(3): a = math.radians(a0 + 120 * k); d = V(math.cos(a), math.sin(a), 0); put(roundlog(V(x, y, -.004) + d * .205, V(x, y, h - .03) + d * .095, .021, 'log_b', (s, k), 9, 9, ld=.8, wob=.03, tint=.72))
    ring = [V(x, y, .20) + V(math.cos(math.radians(a0 + 120 * k)), math.sin(math.radians(a0 + 120 * k)), 0) * .172 for k in range(3)]; [I(tube([ring[k], ring[(k + 1) % 3]], .009, 6.0, (False, False)), k, 1.2, ang=70) for k in range(3)]
    if pad:
        P = lathe([(.146, h - .003), (.166, h + .002), (.177, h + .014), (.174, h + .029), (.156, h + .041), (.100, h + .049), (.030, h + .038), (0, h + .032)], 18.0); P.fn(lambda p: (lambda r, a: V(p.x * (1 + .012 * math.sin(a * 5 + a0)), p.y * (1 + .012 * math.sin(a * 5 + a0)), p.z + .004 * math.sin(a * 6 + a0) * clamp((r - .03) / .06) * clamp((.17 - r) / .04)))(math.hypot(p.x, p.y), math.atan2(p.y, p.x))); C = cavity(P.v, P.f); q = to(P, pad, 'window', s, ang=180, ld=1.1).tint(.95); q.c = [[tuple(clamp(c[i] * (1 + clamp(2.2 * C[j], -.35, .2))) for i in range(3)) + (.5,) for j, c in zip(f, fc)] for f, fc in zip(q.f, q.c)]; put(q.mv(x, y))
        put(to(lathe([(.0165, h + .030), (.013, h + .0385), (0, h + .041)], 12.0), pad, 'window', s, ang=80, k=.8).tint(.72).mv(x, y))
def lamp(x, y, z, top, T, s, r=.17):
    """Enamelled pendant on a cloth cable."""
    shade(x, y, z, T, s, r); I(tube([(x, y, z + .21), (x, y, top)], .005, 3, (False, False), up=(0, 1, 0)), s, .4, a=.3)
    put(to(lathe([(0, -.012), (.030, .010), (.034, .042), (.018, .10)], 8).mv(x, y, z + .01), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs', 'All')
@fine
def shade(x, y, z, T, s, r):
    E(lathe([(r * 1.012, -.002), (r * 1.028, .005), (r * 1.0, .018), (r * .87, .058), (r * .64, .100), (r * .37, .134), (r * .22, .150)], 20.0).mv(x, y, z), T, s, .62, ang=62); E(lathe([(r * .30, .135), (r * .74, .078), (r * .985, .004), (r * 1.012, -.002)], 20.0).mv(x, y, z), (1.0, .95, .84), s, ang=62)
    I(lathe([(.040, .146), (.041, .176), (.034, .200), (.016, .212), (.007, .226)], 10.0).mv(x, y, z), s, 1.0, reg='brass', ang=55); I(lathe([(.019, .100), (.021, .106), (.021, .138), (.039, .150)], 8.0).mv(x, y, z), s, 1.0, reg='brass')      # the bulb's holder, up to the shade
# ------------------------------------------------------------------------------------------------------------------ bar
def bar():
    CELL[0] = 'Bar'; x0, x1, y0, y1 = 5.66, 6.34, -13.6, -8.6; R = rnd('bar')
    planks((6.0, y0 - .03, .915), (6.0, y1 + .10, .915), .86, 3, .07, 'bt', (1, 0, 0), wane=(.010, .022), worn=1.5, tint=.92, wob=.004, seg=1.2)
    n = 26; yy = y0; i = 0
    while yy < y1 - .01:
        w = min(R.uniform(.15, .24), y1 - yy); w = y1 - yy if y1 - yy - w < .08 else w; H([(x0 + .02, yy + w / 2, .10), (x0 + .02, yy + w / 2, .80)], .040, w - .004, ('bf', i), up=(0, 1, 0), tint=R.uniform(.50, .66), seg=9, caps=(False, False), ld=.9); yy += w; i += 1
    H([(x0 + .01, y0, .06), (x0 + .01, y1, .06)], .09, .13, 'bk', tint=.5); H([(x0 - .005, y0, .82), (x0 - .005, y1, .82)], .07, .10, 'bl', tint=.72, wane=(.01, .02))
    for k in range(5): Z(x0 - .012, y0 + .06 + k * (y1 - y0 - .12) / 4, -.01, .88, .11, .13, f'bp{k}', 'beam_a', caps=(False, False), wane=(.010, .025))
    for yy, s in ((y0 + .02, 1), (y1 - .02, 2)): planks((6.02, yy, .0), (6.02, yy, .88), .60, 3, .04, f'be{s}', (1, 0, 0), tint=.62, up=(0, 1, 0), caps=(False, False))
    planks((x1 - .06, y0 + .05, .45), (x1 - .06, y1 - .05, .45), .80, 3, .03, 'bb', (0, 0, 1), tint=.4, caps=(False, False), up=(1, 0, 0), ld=.4, seg=3)
    I(tube([(x0 - .16, y0 + .15, .19), (x0 - .16, y1 - .1, .19)], .019, 7), 1, 1.0, reg='brass')
    for k in range(5): yy = y0 + .2 + k * (y1 - y0 - .35) / 4; I(tube([(x0 - .16, yy, .19), (x0 - .06, yy, .15), (x0 - .03, yy, .15)], .010, 5), k, 1.1)
    # return, closing the bar to the back wall
    planks((6.36, -13.35, .915), (8.44, -13.35, .915), .54, 2, .07, 'rt', (0, 1, 0), tint=.9, worn=1.4); planks((6.35, -13.12, .43), (8.44, -13.12, .43), .84, 4, .04, 'rf', (0, 0, 1), up=(0, 1, 0), tint=.55, caps=(False, False), ld=.6)
    stools = [(5.12, -8.98), (5.06, -9.86), (5.14, -10.98), (5.02, -11.72), (5.20, -12.62)]
    for i, (x, y) in enumerate(stools): stool(x, y, f'b{i}', pad=(None, 'felt', None, 'felt_red', 'tweed')[i])
    # cocoa machine: copper boiler on an iron foot, tap towards the guests
    x, y, z = 6.10, -12.72, .950; I(rbox(.42, .40, .035, .008).mv(x, y, z), 1, .9); I(lathe([(.165, .05), (.172, .06), (.168, .075), (.165, .30), (.172, .315), (.165, .33), (.150, .375), (.10, .415), (.04, .43)], 26.0).mv(x, y, z), 2, COP, reg='metal', a=.96, k=1.2, ang=50)
    for zz in (.055, .315): I(lathe([(.176, zz - .012), (.180, zz), (.176, zz + .012)], 26.0).mv(x, y, z), 3, 1.1, reg='brass')
    I(lathe([(.045, .425), (.052, .44), (.030, .455), (.012, .47), (.022, .49), (0, .505)], 10).mv(x, y, z), 4, 1.1, reg='brass')
    for s in (-1, 1): I(tube(smooth_path([(x, y + s * .165, z + .26), (x, y + s * .225, z + .27), (x, y + s * .225, z + .17), (x, y + s * .165, z + .16)], 11), .010, 5), 5, 1.0, reg='brass')
    I(tube(smooth_path([(x - .15, y, z + .14), (x - .235, y, z + .145), (x - .255, y, z + .115)], 9), lambda t: .016 - .004 * t, 8.0), 6, 1.1, reg='brass'); I(tube([(x - .205, y, z + .15), (x - .205, y, z + .20)], .008, 5, up=(0, 1, 0)), 7, 1.1, reg='brass'); E(lathe([(0, 0), (.016, .008), (.016, .022), (0, .030)], 7).mv(x - .205, y, z + .195), BLK, 1)
    I(rbox(.14, .22, .018, .005).mv(x - .245, y, z + .0), 8, .8); pic([(x - .169, y - .062, z + .20), (x - .169, y - .062, z + .20), (x - .169, y - .062, z + .27), (x - .169, y - .062, z + .27)], 'labels') if 0 else wrap(x, y, z + .195, .172, .080, 0, 45)
    # small stuff on the top, each once
    plate(5.95, -10.42, .951, .125); pretzel(5.95, -10.42, .965, 20, 1.0); plate(6.12, -9.28, .951, .11, (.55, .66, .80)); strudel(6.12, -9.28, .965)
    at(W.bowl(.104, .086, NAVY, WHITE), 6.02, -12.18, .95)
    for i, (a, r_, z_, t) in enumerate(((0, 0, .034, 70), (10, .050, .046, 58), (75, .052, .048, 100), (140, .050, .045, 35), (205, .052, .049, 118), (270, .049, .046, 62), (330, .053, .049, 25), (40, .022, .072, 80), (165, .030, .074, 48), (285, .026, .073, 105))):      # marshmallows for the cocoa
        p = lathe([(0, -.0185), (.0150, -.0180), (.0197, -.0125), (.0200, .0125), (.0150, .0180), (0, .0186)], 11.0).fn(lambda v: v * (1 + .10 * nz(v, 38, i * 3.7))); at([to(p.rot('X', t).rot('Z', a + 40 * i), 'enamel', 'window', i, k=80, ang=80, ld=.6).tint(1.22, 1.17, 1.10, a=.12)], 6.02 + r_ * math.cos(math.radians(a)), -12.18 + r_ * math.sin(math.radians(a)), .95 + z_)
    jar(6.22, -11.62, .95, .20, .062, (.55, .30, .14), 6, 2); [E(tube([(6.16 + .015 * i, -12.98 + .05 * i, .95), (6.16 + .015 * i, -12.98 + .05 * i, 1.0)], .004, 3), (.7, .7, .7), 1) for i in ()]
    at(W.mug(GREEN, True, inner=WHITE), 5.86, -11.32, .950, 160)
    folded(6.17, -10.92, .951, 12, 'plaid')
    backbar(); CELL[0] = 'Bar'
    for i, y in enumerate((-12.9, -11.1, -9.3)): lamp(7.6, y, 2.62, K.ry(7.6) + .02, (RED, (.20, .30, .36), RED)[i] if 0 else (.16, .24, .22), f'pl{i}')
@fine
def pretzel(x, y, z, a, k=1.0):
    """One rope of dough: thick at the bottom of the bow, thin at the ends, which cross twice and are pressed onto it; salt on top."""
    h = [(-.034, -.040, .024), (-.020, -.012, .015), (-.004, .012, .011), (.010, .026, .019), (.034, .050, .012), (.060, .040, .010), (.064, .006, .011), (.040, -.032, .012), (0, -.048, .013)]; h = h + [(-px, py, pz + (.006 if i == 6 else -.006 if i == 5 else 0)) for i, (px, py, pz) in list(enumerate(h[:-1]))[::-1] for i in (len(h) - 2 - i,)]
    p = [V(q.x * 1.15 * k, q.y * 1.15 * k, q.z) for q in W.path(h, 27)]; q = to(tube(p, lambda t: .0062 + .0062 * math.sin(math.pi * t) ** 1.5, 8.0, up=(0, 0, 1)), 'enamel', 'window', 1, k=4, ld=1.4, ang=80).tint(*CRUST, a=.62); q.c = [[(c[0] * j, c[1] * j ** 1.5, c[2] * j ** 2, c[3]) for i, c in zip(f, g) for j in (.80 + .45 * nz(q.v[i], 26, 3),)] for f, g in zip(q.f, q.c)]; put(q.rot('Z', a).mv(x, y, z)); R = rnd(('salt', a).__repr__())
    for i in range(16): c = p[R.randrange(7, 20)]; put(to(bx(.0032, .0026, .0022).rot('Z', R.uniform(0, 90)).mv(c.x + R.uniform(-.004, .004), c.y + R.uniform(-.004, .004), c.z + .0110), 'enamel', 'window', i, ld=.3).tint(1.1).rot('Z', a).mv(x, y, z))
@fine
def strudel(x, y, z):
    """A slice of strudel: rolled pastry with its spiral at the cut, powdered sugar, a dollop of cream beside it."""
    n = 14; P = sweep([(-.066 + .132 * k / 5, .003 * math.sin(k * 2.1), 0) for k in range(6)], lambda i, t: [((.034 + .002 * math.sin(5 * j + 3 * i)) * math.cos(2 * math.pi * j / n), max(.002, .021 + .022 * math.sin(2 * math.pi * j / n) + .0015 * math.sin(3 * j + i))) for j in range(n)], up=(0, 0, 1), caps=(True, True)); q = to(P, 'enamel', 'window', 4, k=4, ld=1.3, ang=60).tint(*CRUST, a=.35)
    q.c = [[(clamp(c[0] + .16 * k), clamp(c[1] + .30 * k), clamp(c[2] + .40 * k), c[3] - .2 * k) for i_, c in zip(f, h) for k in ((clamp((q.v[i_].z - .034) / .007) * (.45 + .55 * math.sin(q.v[i_].x * 160 + q.v[i_].y * 90) ** 2)) if abs(q.v[i_].x) < .066 else .25,)] for f, h in zip(q.f, q.c)]; put(q.rot('Z', 25).mv(x, y, z))
    E(lathe([(.030, 0), (.032, .008), (.026, .016), (.019, .019), (.020, .024), (.011, .031), (0, .037)], 14.0).fn(lambda p: V(p.x * (1 + .05 * math.cos(5 * math.atan2(p.y, p.x) + p.z * 160)), p.y * (1 + .05 * math.cos(5 * math.atan2(p.y, p.x) + p.z * 160)), p.z)).mv(x + .055, y - .050, z), (1.0, .97, .90), 1, .3, ang=80)
@fine
def folded(x, y, z, a, reg, w=.26, d=.18, n=3):
    """Folded cloth: every layer is a soft slab whose front edge is a round fold, a little out of line with the one below."""
    R = rnd(('fo', x, reg).__repr__()); t = .0165; zz = z
    for i in range(n):
        ww, dd = w - .010 * i, d - .008 * i; o = R.uniform(0, 30); m = 7; hf = t / 2; pr = [(-dd / 2 + .001, 0)] + [(-dd / 2 + hf - hf * math.cos(b), hf - hf * math.sin(b)) for b in (-math.pi / 2, -math.pi / 4, 0, math.pi / 4, math.pi / 2)][::1]
        pr = [(dd / 2 - .004, 0), (-dd / 2 + hf, 0), (-dd / 2, hf * .8), (-dd / 2 + hf * .25, t - hf * .35), (-dd / 2 + hf, t), (0, t), (dd / 2 - hf, t), (dd / 2, hf), (dd / 2 - .004, 0)]
        v = [V(ww * (k / m - .5) + (.004 * nz((j * .8, i, o), 1) if k in (0, m) else 0), p[0] + .003 * nz((k * .5, i, o), 1), p[1] + (.0035 * nz((k * .45, p[0] * 14, o), 1) if p[1] > t * .6 else 0)) for k in range(m + 1) for j, p in enumerate(pr)]; N = len(pr); f = []; uv = []; l = [0]
        for p, q in zip(pr, pr[1:]): l.append(l[-1] + math.dist(p, q))
        for k in range(m):
            for j in range(N - 1): f.append([k * N + j, k * N + j + 1, (k + 1) * N + j + 1, (k + 1) * N + j]); uv.append([(ww * k / m, l[j]), (ww * k / m, l[j + 1]), (ww * (k + 1) / m, l[j + 1]), (ww * (k + 1) / m, l[j])])
        for k, sg in ((0, 1), (m, -1)): g = [k * N + j for j in range(N - 1)]; f.append(g[::sg]); uv.append([(ww + .1 + sg * .06 + v[i_].z, v[i_].y) for i_ in g[::sg]])
        P = Part(v, f, uv); c = sum(v, Vector()) / len(v); k0 = f[3 * (N - 1) + 4]; up = (v[k0[1]] - v[k0[0]]).cross(v[k0[2]] - v[k0[0]]).z
        if up < 0: P.f = [q[::-1] for q in P.f]; P.uv = [q[::-1] for q in P.uv]
        q = to(P, reg, 'window', (x, i), ld=1.1, ang=66, k=1.0).tint(.95 - .05 * (n - 1 - i)); put(q.rot('Z', a + R.uniform(-2.5, 2.5)).mv(x + R.uniform(-.004, .004), y + R.uniform(-.004, .004), zz)); zz += t - .0015
def backbar():
    x, y0, y1 = 8.72, -13.55, -8.62; R = rnd('bk'); D = .44; Lm = y1 - y0
    # low cupboard: four different fronts
    planks((x - .02, y0, .885), (x - .02, y1, .885), .50, 2, .05, 'kt', (1, 0, 0), tint=.86, worn=1.35, seg=1.6); H([(x - .20, y0, .05), (x - .20, y1, .05)], .05, .10, 'kk', tint=.42); H([(x - .21, y0, .83), (x - .21, y1, .83)], .05, .065, 'ku', tint=.66)
    B = [y0, -12.35, -11.15, -9.85, y1]
    for i, yy in enumerate(B): Z(x - .20, min(max(yy, y0 + .035), y1 - .035), .0, .86, .07, .07, f'kp{i}', caps=(False, False), tint=.62)
    for yy, s in ((y0 + .015, 1), (y1 - .015, 2)): planks((x, yy, 0), (x, yy, .86), .40, 2, .03, f'ks{s}', (1, 0, 0), up=(0, 1, 0), tint=.58, caps=(False, False), ld=.6)
    for i, (a, b) in enumerate(zip(B, B[1:])):
        a, b = a + .04, b - .04; m = (a + b) / 2
        if i in (0, 2):
            for c, d in ((a, m), (m, b)): planks((x - .195, (c + d) / 2, .11), (x - .195, (c + d) / 2, .795), d - c - .008, 3, .026, f'kd{i}{c:.2f}', (0, 1, 0), up=(0, 1, 0), tint=.70 if i else .56, ld=.7, caps=(False, False)) if 0 else door(x - .195, c + .004, d - .004, .11, .795, (i, c), (.66, GREEN)[0]); I(lathe([(0, 0), (.010, .006), (.014, .02), (0, .028)], 6).rot('Y', -90).mv(x - .208, (d if c == a else c) + (-.05 if c == a else .05), .50), 2, 1.2, reg='brass')
        elif i == 1:
            for q in range(3): z0 = .115 + q * .228; planks((x - .195, a + .006, z0 + .108), (x - .195, b - .006, z0 + .108), .214, 1, .026, f'kr{q}', (0, 0, 1), up=(1, 0, 0), tint=.74, ld=.8) if 0 else H([(x - .195, a + .006, z0 + .108), (x - .195, b - .006, z0 + .108)], .028, .214, f'kr{q}', tint=.74, seg=9); [I(tube(smooth_path([(x - .208, m + s * .3 - .045, z0 + .11), (x - .235, m + s * .3, z0 + .10), (x - .208, m + s * .3 + .045, z0 + .11)], 5), .006, 4), q, 1.1) for s in (-1, 1)]
        else:      # open: crate, copper pot, stacked wood boxes
            quad_back(x + .16, a, b, .1, .8); H([(x - .02, a, .11), (x - .02, b, .11)], .36, .024, 'ko', tint=.5); crate(x - .04, a + .29, .124, .30, .40, .27, 4, 'co'); pot(x - .02, b - .30, .124, .145, .20); jar(x - .05, m + .03, .124, .26, .075, (.80, .72, .55), 7, 7)
    # shelves above, posts uneven, no two boards filled alike
    for i, yy in enumerate((y0 + .03, -12.0, -10.3, y1 - .03)): Z(x + .10, yy, .90, 2.34, .22, .045, f'sp{i}', tint=.68)
    SHV = [(1.27, .25), (1.64, .24), (1.99, .22)]
    for k, (z, d) in enumerate(SHV): H([(x + .10, y0 + .01, z), (x + .10, y1 - .01, z)], d, .036, f'sh{k}', worn=1.4, tint=.82, wane=(.005, .014), seg=1.7)
    H([(x + .08, y0 - .04, 2.355), (x + .08, y1 + .04, 2.355)], .32, .05, 'shT', worn=1.3, tint=.8, wane=(.008, .02), seg=1.7)
    X = x + .08
    # shelf 1: bottles in groups, a gap where one was taken
    y = y0 + .14; cols = [(.10, .22, .14), (.30, .12, .06), (.62, .60, .52), (.10, .22, .14), (.42, .22, .06), (.14, .10, .10)]
    for i, (dy, h, r, c, lb) in enumerate(((0, .27, .038, 0, 4), (.10, .27, .038, 0, 4), (.20, .27, .038, 0, 4), (.33, .31, .034, 2, 5), (.43, .22, .046, 1, 1), (.56, .29, .036, 4, None), (.66, .29, .036, 4, 2), (.97, .25, .044, 3, 3), (1.08, .31, .035, 5, 6), (1.18, .23, .042, 1, None))): bottle(X + R.uniform(-.02, .02), y + dy, 1.288, h, r, cols[c], f'bo{i}', lb)
    # its middle: cutting boards leaning, a radio, spice tins
    for i, (yy, w, h) in enumerate(((-11.76, .22, .30), (-11.66, .17, .24))): put(to(rbox(.018, w, h, .006), 'plank', 'window', i, ld=1.1).tint(1.25 - .3 * i).rot('Y', 13).mv(X + .02 - .035 * i, yy, 1.288))
    radio(X - .01, -11.22, 1.288); [at(W.tin(.033, .078, ((.75, .16, .12), (.90, .62, .18), (.16, .34, .30), (.86, .80, .66), (.20, .26, .42))[i], i), X + .02 * (i % 2), -10.86 + i * .085, 1.288) for i in range(5)]
    # right end: jars with labels
    for i, (yy, h, r, T, lb) in enumerate(((-10.12, .22, .070, (.36, .18, .09), 0), (-9.93, .22, .070, (.93, .60, .14), 1), (-9.72, .17, .058, (.60, .32, .16), 2), (-9.56, .19, .060, (.34, .42, .22), 3), (-9.34, .24, .074, (.93, .92, .90), 7), (-9.12, .20, .064, (.20, .11, .07), 6), (-8.86, .16, .056, (.72, .22, .12), None))): jar(X, yy, 1.288, h, r, T, f'ja{i}', lb, 'brass' if i % 3 else 'iron')
    # shelf 2: cups hanging under it, plates standing, bowls, books, an old camera
    for i in range(7): yy = y0 + .17 + i * .165; at(W.mug((WHITE, RED, WHITE, NAVY, (.82, .72, .52), WHITE, GREEN)[i], far=True), X - .02, yy, 1.658, 95 + 23 * i) if i not in (3,) else None
    for i in (0, 2, 4): at([q.rot('Y', -76) for q in W.plate(.122, (WHITE, WHITE, (.62, .72, .84), WHITE, WHITE)[i], (.16, .26, .46) if i != 2 else (.95, .95, .92), 26.0)], X + .096 - .013 * i, -11.80 + i * .066, 1.777)
    for i in range(3): at(W.bowl(.086 - .002 * i, .050, ((.76, .42, .22), WHITE, (.76, .42, .22))[i], n=22.0, foot=.52), X, -11.36, 1.658 + i * .019)
    books(X + .01, -11.12, 1.658, 6, 'bk1'); pot(X, -10.52, 1.658, .092, .13); books(X + .01, -10.18, 1.658, 5, 'bk2', lean=True)
    sled = place(X, -9.62, 1.658); at(W.jar(.170, .060, (.88, .84, .74), 9, 'cork'), X, -9.60, 1.658); wrap(X, -9.60, 1.71, .0615, .058, 7); clock(X - .02, -9.22, 1.658); jar(X, -8.92, 1.658, .15, .055, (.45, .26, .12), 'jx', 0, 'iron')
    # shelf 3: baskets, a trophy cup nobody claims, jugs, tins
    basket(X, y0 + .34, 2.008, .13, .17, 'ba1'); basket(X, y0 + .66, 2.008, .11, .13, 'ba2'); [jug(X, yy, 2.008, h, T, i) for i, (yy, h, T) in enumerate(((-12.28, .24, (.62, .66, .70)), (-11.74, .20, (.80, .46, .26)), (-11.50, .27, (.86, .82, .74))))]; cupT(X, -11.05, 2.008, .8, 'brass'); crate(X, -10.68, 2.008, .20, .34, .17, 3, 'cs'); at(W.tin(.10, .19, RED, 3, 24.0), X, -10.02, 2.008); wrap(X, -10.02, 2.045, .102, .105, 6, 120, 180, 4); lantern(X, -9.62, 2.008); folded(X, -9.18, 2.008, 90, 'nordic', .30, .19); folded(X, -9.18, 2.055, 88, 'felt', .28, .18, 2)
    # on top and on the counter
    planter(X, -12.9, 2.38, 'p1'); skisbox(X, -11.2, 2.38); planter(X, -9.3, 2.38, 'p2'); c = .912
    crock(x - .06, -13.18, c); scale(x - .04, -12.62, c); planks((x - .02, -11.82, c + .013), (x - .02, -11.34, c + .013), .27, 1, .024, 'cb', (1, 0, 0), tint=1.05); bread(x - .02, -11.56, c + .026); pot(x + .0, -10.90, c, .12, .15); jar(x + .04, -10.42, c, .28, .085, (.93, .91, .86), 'jc', 7); jar(x + .05, -10.20, c, .22, .075, (.32, .17, .09), 'jd', 0); toaster(x - .02, -9.62, c); [at(W.tin(.050, .11, (.86, .82, .74) if i else (.24, .34, .46), i, 20.0), x + .06, -9.16 + i * .13, c) for i in range(3)]
def door(x, a, b, z0, z1, s, T):
    """Framed cupboard door looking to -x."""
    m = .06; H([(x, a + m / 2, z0), (x, a + m / 2, z1)], .028, m, (s, 1), up=(0, 1, 0), tint=T, seg=9, caps=(False, False)); H([(x, b - m / 2, z0), (x, b - m / 2, z1)], .028, m, (s, 2), up=(0, 1, 0), tint=T, seg=9, caps=(False, False))
    for z in (z0 + m / 2, z1 - m / 2): H([(x, a + m, z), (x, b - m, z)], .028, m, (s, z), tint=T, seg=9, caps=(False, False))
    p = quad([(x - .004, b - m, z0 + m), (x - .004, a + m, z0 + m), (x - .004, a + m, z1 - m), (x - .004, b - m, z1 - m)]); p.uv = [[(v, u) for u, v in q] for q in p.uv]; put(to(p, 'plank', 'window', s, ld=.8).tint(T * .9))
def quad_back(x, a, b, z0, z1): put(to(quad([(x, b, z0), (x, a, z0), (x, a, z1), (x, b, z1)]), 'black', 'window', 1, ld=.3, k=20).tint(1.0, a=0))
def slat(a, b, w, h, reg, s, T, caps=(True, True), ld=.9): return to(sweep([a, b], rect(w, h), caps=caps), reg, 'window', s, ld=ld).tint(T)
def crate(x, y, z, w, d, h, a, s, st=None, tint=.8, reg='plank', cell=None, slat_h=.10):
    """Open slatted crate."""
    M = place(x, y, z, a); R = rnd(('cr', s).__repr__()); n = max(2, round(h / slat_h)); g = h / n
    for i in range(n):
        for sg in (-1, 1):
            zz = (i + .5) * g; put(slat((-w / 2, sg * (d / 2 - .007), zz), (w / 2, sg * (d / 2 - .007), zz), .014, g - .010, reg, (s, i, sg), tint * R.uniform(.85, 1.12)).x(M), cell=cell); put(slat((sg * (w / 2 - .007), -d / 2 + .014, zz), (sg * (w / 2 - .007), d / 2 - .014, zz), .014, g - .010, reg, (s, i, sg, 1), tint * R.uniform(.85, 1.12), (False, False)).x(M), cell=cell)
    for sx in (-1, 1):
        for sy in (-1, 1): put(to(bx(.028, .028, h - .01).mv(sx * (w / 2 - .028), sy * (d / 2 - .028), .0), reg, 'window', (s, sx, sy), ld=.6).tint(tint * .8).x(M), cell=cell)
    put(to(bx(w - .03, d - .03, .012), reg, 'window', s, ld=.5).tint(tint * .6).x(M), cell=cell)
def pot(x, y, z, r, h): at(W.pot(r, h, COP), x, y, z, 14)
def books(x, y, z, n, s, lean=False):
    R = rnd(s); yy = y
    for i in range(n):
        w, h, d = R.uniform(.018, .042), R.uniform(.18, .25), R.uniform(.13, .17); T = R.choice(((.62, .16, .13), (.16, .22, .40), (.80, .72, .56), (.18, .32, .24), (.36, .20, .12), (.86, .60, .22))); M = bx(d, w - .002, h); q = to(M, 'felt', 'window', (s, i), ld=.9, k=1).tint(*(t * 1.6 for t in T), a=.3) if 0 else to(M, 'enamel', 'window', (s, i), k=8, ld=.9).tint(*T, a=.18); a = (11 if lean and i == n - 1 else 0); put(q.rot('X', a).mv(x, yy + w / 2 + (.02 if a else 0), z + (.003 if a else 0))); yy += w
@fine
def radio(x, y, z):
    q = to(slab(.13, .34, .20, .024, 4), 'plank', 'window', 11, ld=1, ang=60).tint(.62); put(q.mv(x, y, z + .008)); [I(lathe([(.010, 0), (.012, .009)], 8.0).mv(x + a * .045, y + b * .14, z), 1, .5) for a in (-1, 1) for b in (-1, 1)]
    q = quad([(x - .0665, y + .06, z + .038), (x - .0665, y - .14, z + .038), (x - .0665, y - .14, z + .178), (x - .0665, y + .06, z + .178)]); put(to(q, 'tweed', 'window', 2, ld=1).tint(1.0)); [H([(x - .068, y - .147 if s else y + .067, z + .031), (x - .068, y - .147 if s else y + .067, z + .185)], .010, .012, ('rf', s), up=(1, 0, 0), tint=.5) if s < 2 else H([(x - .068, y - .152, z + (.034 if s == 2 else .182)), (x - .068, y + .072, z + (.034 if s == 2 else .182))], .010, .012, ('rf', s), tint=.5) for s in range(4)]
    E(slab(.010, .085, .05, .004, 2).mv(x - .066, y + .115, z + .118), (1.0, .90, .62), 1); [I(lathe([(.0170, 0), (.0170, .010), (.0145, .0155), (0, .017)], 16.0).rot('Y', -90).mv(x - .065, y + .115 + s * .022, z + .072), 1, 1.2, reg='brass') for s in (-1, 1)]
@fine
def clock(x, y, z):
    k = lambda P: P.rot('Y', -90).mv(x + .03, y, z + .10); I(k(lathe([(.060, 0), (.074, .004), (.0785, .014), (.0785, .046), (.0745, .054), (.0700, .0515)], 26.0)), 1, 1.0, reg='brass', ang=50); E(k(lathe([(.071, .050), (0, .050)], 26.0)), WHITE, 1)
    [E(bx(.0015, w, l).rot('X', a).mv(x - .0215 - .001 * i, y, z + .10), BLK, 1) for i, (a, l, w) in enumerate(((60, .036, .006), (-120, .056, .004)))]; [E(bx(.0012, .0045 if j % 3 else .007, .009).mv(0, 0, .055).rot('X', 30 * j).mv(x - .0206, y, z + .10), BLK, 1) for j in range(12)]; I(k(lathe([(.006, .054), (0, .056)], 8.0)), 1, 1.0, reg='brass')
    [I(tube([(x + .005, y + s * .045, z + .036), (x + .005, y + s * .062, z)], .0065, 8.0), 1, 1.0, reg='brass', ang=60) for s in (-1, 1)]; [I(ell(lathe([(.024, 0), (.022, .009), (.013, .017), (0, .020)], 12.0), 1, 1).rot('X', -s * 32).mv(x + .004, y + s * .046, z + .172), 1, 1.0, reg='brass', ang=60) for s in (-1, 1)]
@fine
def basket(x, y, z, rx, ry_, s):
    """Woven basket: the rows of cane stand out, a plaited rim closes it."""
    pr = [(.78, 0)]
    for i in range(4): a = i / 4; r0 = lerp(.80, 1.0, a ** .7); pr += [(r0 + .012, .012 + a * .118), (r0 - .008, .012 + (a + .16) * .118)]
    pr += [(1.02, .134), (1.055, .143), (1.03, .153), (.975, .150), (.93, .05), (0, .03)]; q = to(ell(lathe(pr, 22.0).fn(lambda p: V(p.x * (1 + .012 * math.cos(11 * math.atan2(p.y, p.x) + p.z * 170)), p.y * (1 + .012 * math.cos(11 * math.atan2(p.y, p.x) + p.z * 170)), p.z)), rx, ry_), 'tweed', 'window', s, ld=1, k=1.0, ang=30).tint(1.5, 1.05, .62); put(q.shade(lambda p: .62 if p.z < .06 and (p.x / rx) ** 2 + (p.y / ry_) ** 2 < .72 else 1.0).mv(x, y, z))
def jug(x, y, z, h, T, s): at(W.jug(h, T, s), x, y, z, 60 + 35 * s)
@fine
def cupT(x, y, z, k=1.0, reg='brass', T=1.0, cell=None):
    q = [lathe([(.060, 0), (.063, .004), (.061, .018), (.050, .025), (.022, .042), (.0135, .066), (.017, .080), (.013, .092), (.030, .112), (.057, .142), (.070, .185), (.0785, .238), (.082, .2445), (.0800, .248), (.0745, .243), (.060, .165), (0, .125)], 18.0)] + [tube(W.path([(0, s * .075, .222), (0, s * .108, .238), (0, s * .124, .214), (0, s * .110, .172), (0, s * .060, .146)], 9), lambda t: .0050 + .0022 * abs(2 * t - 1), 5.0, (False, False)) for s in (-1, 1)]; [I(p.sc(k).mv(x, y, z), i, T, reg=reg, a=.98, ang=50 if not i else 75, cell=cell) for i, p in enumerate(q)]
def lantern(x, y, z, s=1.0, glow=True, lite=False):
    if not lite: return lantern_(x, y, z, s)
    k = lambda P: P.sc(s).mv(x, y, z); I(k(bx(.13, .13, .02)), 1, 1.0); I(k(lathe([(.080, .212), (.034, .262), (0, .27)], 4).rot('Z', 45)), 3, 1.0, ang=20); I(k(bx(.12, .12, .012).mv(0, 0, .20)), 2, 1.0)
    for a in (-1, 1):
        for b in (-1, 1): I(k(tube([(a * .055, b * .055, .015), (a * .055, b * .055, .205)], .007, 3, (False, False), up=(0, 1, 0))), 4, 1.0)
    if not lite: I(k(tube([(0, .032 * math.cos(t), .295 + .032 * math.sin(t)) for t in [2 * math.pi * j / 6 for j in range(6)]], .0035, 3, closed=True, up=(1, 0, 0))), 5)
    E(k(lathe([(.024, .02), (.024, .105), (0, .108)], 6)), (1.15, 1.08, .92), 5)
    if glow: put(to(k(lathe([(0, .108), (.007, .118), (.006, .132), (0, .152)], 5)), 'bulb', 'window', 1), 'Bulbs', 'All')
@fine
def lantern_(x, y, z, s=1.0):
    """The lantern where it can be picked up with the eyes: iron plate, four rods, a hipped roof with a cowl, a candle that has run."""
    k = lambda P: P.sc(s).mv(x, y, z); I(k(rbox(.134, .134, .014, .003)), 1, 1.0, ang=30); I(k(lathe([(.042, .014), (.042, .021), (.033, .024), (0, .022)], 12.0)), 1, .9); I(k(rbox(.124, .124, .012, .003).mv(0, 0, .200)), 2, 1.0, ang=30)
    I(k(lathe([(.094, .212), (.086, .216), (.058, .238), (.030, .264)], 4.0).rot('Z', 45)), 3, 1.0, ang=20); I(k(lathe([(.020, .258), (.020, .274), (.027, .277), (.022, .286), (.008, .291), (0, .292)], 10.0)), 3, 1.0)
    for a in (-1, 1):
        for b in (-1, 1): I(k(tube([(a * .055, b * .055, .012), (a * .055, b * .055, .205)], .0045, 4.0, (False, False), up=(0, 1, 0))), 4, 1.0, ang=30)
    I(k(tube([(0, .030 * math.cos(t), .314 + .030 * math.sin(t)) for t in [2 * math.pi * j / 14 for j in range(14)]], .0032, 4.0, closed=True, up=(1, 0, 0))), 5, ang=70)
    E(k(lathe([(.0265, .022), (.0240, .034), (.0240, .101), (.0215, .1055), (.0170, .1030), (0, .1015)], 14.0).fn(lambda p: V(p.x, p.y, p.z + (.004 * nz(p, 60) if p.z > .095 else 0)))), (1.15, 1.08, .92), 5, ang=62)
    put(to(k(lathe([(0, .108), (.007, .118), (.006, .132), (0, .152)], 5)), 'bulb', 'window', 1), 'Bulbs', 'All')
def planter(x, y, z, s):
    """Fir twigs and cones in a wooden trough."""
    crate(x, y, z, .18, .62, .11, 0, s, tint=.6); R = rnd(s)
    for i in range(9): twig(V(x + R.uniform(-.04, .04), y - .25 + i * .062, z + .018), V(R.uniform(-.9, .1), R.uniform(-.5, .5), .75), R.uniform(.16, .27), (s, i))
def twig(p, d, l, s, w=.55, T=(.20, .36, .22), sheetname='Fur', cell=None, n=1):
    """Two crossed cards of cut-out needles."""
    d = Vector(d).normalized(); a = d.cross(V(0, 0, 1)); a = a.normalized() if a.length > .1 else V(1, 0, 0); b = d.cross(a)
    for i, o in enumerate((a, b) if n == 1 else (a,)):
        q = P3([p - o * l * w * .2, p + o * l * w * .2, p + d * l + o * l * w * .5, p + d * l - o * l * w * .5], [[0, 1, 2, 3]], [[(0, 0), (l * w * .4, 0), (l * w * .7, l), (-l * w * .3, l)]], sheet='HutSoft', ang=80, ld=.5); q.t = [[win('tuft', *u) for u in ((.05, .99), (.95, .99), (.95, .35), (.05, .35))]]; q.c = [[(T[0] * .6, T[1] * .6, T[2] * .6, .5)] * 2 + [(*T, .5)] * 2]; put(q, sheetname, cell)
def skisbox(x, y, z): crate(x, y, z, .24, .46, .22, 0, 'xb', tint=.74); pic([(x - .122, y + .10, z + .05), (x - .122, y - .10, z + .05), (x - .122, y - .10, z + .17), (x - .122, y + .10, z + .17)], 'sticker', (0, 0, .333, 1))
@fine
def crock(x, y, z):
    at([W.band(W.glaze(lathe([(.056, 0), (.063, .004), (.0665, .018), (.0665, .128), (.063, .138), (.067, .144), (.067, .152), (.063, .156), (.058, .150), (.056, .030), (0, .026)], 18.0), (.66, .52, .40), 1), lambda r, zz: (.30, .22, .17) if .100 < zz < .1285 and r > .06 else None)], x, y, z)
    for i, (a, b, l) in enumerate(((.02, .015, .15), (-.02, .02, .17), (.0, -.025, .13), (.03, -.01, .16))):
        p = V(x + a * .6, y + b * .6, z + .03); q = V(x + a * 1.5, y + b * 1.5, z + .09 + l); d = (q - p).normalized(); put(to(tube([p, p.lerp(q, .6), q], lambda t: .0065 - .0015 * math.sin(math.pi * t), 5.0), 'plank', 'window', i, ld=.8, ang=70).tint(1.2))
        P = ell(lathe([(.006, -.012), (.014, .000), (.0235, .020), (.0250, .036), (.0185, .054), (0, .061)], 8.0), 1, .36).x(Matrix.Rotation(1.1 * i, 4, 'Z')); put(to(P.x(V(0, 0, 1).rotation_difference(d).to_matrix().to_4x4()).mv(*q), 'plank', 'window', i, ld=.8, ang=70).tint(1.2))
@fine
def scale(x, y, z):
    """Kitchen scale: cast foot, round dial, brass pan."""
    I(slab(.16, .24, .034, .012, 2).mv(x, y, z + .006), 1, .9, ang=60); I(slab(.075, .11, .085, .018, 2).mv(x + .012, y, z + .036), 1, .9, ang=60); k = lambda P: P.rot('Y', -90).mv(x + .008, y, z + .150); I(k(lathe([(.074, 0), (.084, .006), (.0855, .014), (.0855, .034), (.081, .040), (.0765, .0375)], 24.0)), 1, 1.0, reg='brass'); E(k(lathe([(.077, .036), (0, .036)], 24.0)), WHITE, 1)
    [E(quad([(x - .0290, y + math.sin(a_) * r_ + math.cos(a_) * w_, z + .150 + math.cos(a_) * r_ - math.sin(a_) * w_) for r_, w_ in ((.052, .0012), (.052, -.0012), (.064, -.0012), (.064, .0012))]), BLK, 1) for j in range(20) for a_ in (math.radians(18 * j),)]; E(bx(.0014, .0045, .052).rot('X', 38).mv(x - .0296, y, z + .150), RED, 1); I(k(lathe([(.0075, .037), (.006, .041), (0, .042)], 10.0)), 1, 1.0, reg='brass')
    I(lathe([(.030, .234), (.020, .246), (.016, .262), (.034, .272)], 14.0).mv(x + .014, y, z), 1, .9); I(lathe([(.030, .268), (.092, .279), (.128, .300), (.1345, .309), (.1325, .312), (.126, .3055), (.090, .286), (0, .277)], 22.0).mv(x + .014, y, z), 2, 1.0, reg='brass', ang=60)
@fine
def bread(x, y, z):
    """Round loaf with three cuts across the crust, a knife beside it."""
    def f(p):
        a = p.x; k = max((clamp(1 - abs(a - c - .10 * p.y) / .085)) for c in (-.42, 0, .42)) * clamp((p.z - .045) / .04); return V(p.x * (1 + .05 * nz(p, 2.2, 3)), p.y * (1 + .05 * nz(p, 2.2, 5)), p.z * (1 + .06 * nz(p, 2.0, 1)) - .010 * k)
    P = lathe([(.66, 0), (.88, .006), (1.0, .024), (1.0, .044), (.91, .068), (.72, .088), (.46, .101), (.20, .106), (0, .107)], 26.0).fn(f); C = cavity(P.v, P.f); q = to(ell(P, .078, .138).rot('Z', 8), 'enamel', 'window', 3, k=2, ld=1.1, ang=80).tint(*CRUST, a=.15); q.c = [[(clamp(c[0] * (1 - 1.0 * min(0, 3 * C[i]))), clamp(c[1] * (1 - 2.6 * min(0, 3 * C[i]))), clamp(c[2] * (1 - 5 * min(0, 3 * C[i]))), .2) for i, c in zip(g, h)] for g, h in zip(q.f, q.c)]; put(q.mv(x, y, z))
    I(sheet(lambda u, v: ((u - .5) * .030 * (1 - .55 * v ** 4) + .004 * v ** 3, v * .20, .003 + .001 * u), 2, 7, .0016).rot('Z', -30).mv(x - .10, y + .05, z), 1, 1.8, ang=30); put(to(ell(lathe([(.0085, 0), (.0105, .006), (.0095, .050), (.0115, .098), (.0080, .110), (0, .112)], 10.0), 1, .72).rot('X', 90).mv(0, .115, .0078), 'plank', 'window', 4, ang=60).tint(.4).rot('Z', -30).mv(x - .070, y - .0, z))
@fine
def toaster(x, y, z):
    E(slab(.165, .30, .185, .050, 4, top=.050, foot=.012).mv(x, y, z + .014), (.80, .13, .10), 1, .7, k=100, ang=60); I(slab(.172, .306, .022, .010, 1).mv(x, y, z + .004), 1, 1.1, reg='metal', ang=60)
    for s in (-1, 1): I(slab(.036, .225, .004, .012, 2).mv(x + s * .036, y, z + .1972), 1, 1.1, reg='metal', ang=30); E(slab(.022, .210, .0022, .008, 1).mv(x + s * .036, y, z + .2002), BLK, 1, .2)
    put(to(slab(.015, .115, .070, .006, 2, top=.006).mv(x - .036, y + .03, z + .168), 'enamel', 'window', 7, k=2, ang=60).tint(.92, .52, .20, a=.1)); E(slab(.030, .040, .012, .005, 2).mv(x - .096, y + .10, z + .140), BLK, 1); I(lathe([(.017, 0), (.017, .008), (.0145, .013), (0, .014)], 16.0).rot('Y', -90).mv(x - .080, y + .10, z + .070), 1, 1.1, reg='metal'); I(bx(.002, .012, .10).mv(x - .083, y + .10, z + .085), 1, .5, a=.2)
# ------------------------------------------------------------------------------------------------------- long curling table
LT = dict(x0=3.0, x1=6.4, y=-6.9, h=.80, w=.66)          # also used by the toys
def longtable():
    CELL[0] = 'Bar'; x0, x1, y, h, w = LT['x0'], LT['x1'], LT['y'], LT['h'], LT['w']; planks((x0, y, h - .035), (x1, y, h - .035), w, 3, .07, 'lt', (0, 1, 0), tint=1.05, worn=1.2, wane=(.002, .004), wob=0, seg=1.2)
    for q in G_last(3): q.c = [[(*c[:3], .5) for c in f] for f in q.c]
    for s in (-1, 1): H([(x0 - .02, y + s * (w / 2 + .022), h - .012), (x1 + .02, y + s * (w / 2 + .022), h - .012)], .044, .105, ('lr', s), tint=.66, worn=1.5, wane=(.006, .012)); H([(x0 + .3, y + s * .22, h - .11), (x1 - .3, y + s * .22, h - .11)], .06, .09, ('la', s), tint=.5, caps=(False, False))
    H([(x1 + .022, y - w / 2 - .04, h - .005), (x1 + .022, y + w / 2 + .04, h - .005)], .044, .12, 'le', tint=.66, worn=1.4)
    for x in (x0 + .38, x1 - .38):
        for s in (-1, 1): H([(x - .0, y + s * .30, -.005), (x, y + s * .16, h - .08)], .09, .12, ('ll', x, s), 'beam_a', up=(1, 0, 0), caps=(False, False), wane=(.012, .03))
        H([(x, y - .30, .20), (x, y + .30, .20)], .07, .09, ('lc', x), tint=.6)
    H([(x0 + .38, y, .20), (x1 - .38, y, .20)], .10, .05, 'ls', tint=.62, worn=1.4)
    # painted house of rings, two lines and the start mark: thin paint, worn
    cx = x1 - .52; Rn = [(.27, .195, NAVY), (.195, .12, WHITE), (.12, .055, RED), (.055, 0, WHITE)]
    for i, (a, b, T) in enumerate(Rn): E(lathe([(a, 0), (b, 0)], 36.0).mv(cx, y, h + .0012), T, i, k=30, ang=5)
    for x, d in ((cx, .006), (cx - .62, .010), (x0 + .55, .010)): 
        for a, b in (((-w / 2 + .01, -.272), (.272, w / 2 - .01)) if x == cx else ((-w / 2 + .01, w / 2 - .01),)): E(quad([(x - d, y + a, h + .0012), (x + d, y + a, h + .0012), (x + d, y + b, h + .0012), (x - d, y + b, h + .0012)]), (.16, .22, .42) if x != cx else BLK, 1, ang=5)
    # slate at the far end: the score, written by the page. It leans back a little and stands on two iron arms screwed to the end rail
    S = Matrix.Translation((x1 + .055, y, 1.235)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Rotation(math.radians(-8), 4, 'X')      # local x to the reader's right, y away from the reader
    put(to(rbox(.72, .024, .40, .006).mv(0, 0, -.20).x(S), 'plank', 'window', 6, k=1).tint(.5, a=.4)); E(quad([S @ V(a, -.0135, b) for a, b in ((-.33, -.17), (.33, -.17), (.33, .17), (-.33, .17))]), (.050, .058, .062), 1, .25)
    for s in (-1, 1): H([S @ V(-.375, -.014, s * .185), S @ V(.375, -.014, s * .185)], .034, .032, ('sl', s), tint=1.15, wane=(.004, .008)); H([S @ V(s * .347, -.014, -.168), S @ V(s * .347, -.014, .168)], .032, .034, ('sm', s), tint=1.15, up=(0, 1, 0), wane=(.004, .008))
    for s in (-1, 1): I(tube([(x1 + .047, y + s * .22, h - .04), (x1 + .052, y + s * .22, h + .06), S @ V(-s * .22, .016, -.10), S @ V(-s * .22, .016, .02)], .008, 5, up=(0, 1, 0)), 1, .8); I(rbox(.008, .05, .07, .002).mv(x1 + .047, y + s * .22, h - .02), 2, .8)
    I(rbox(.64, .035, .010, .003).mv(0, -.034, -.196).x(S), 1, .9); put(to(rbox(.055, .012, .012, .003).mv(.20, -.036, -.185).x(S), 'white', 'window', 3, k=40).tint(1.1))
    # score rail with pegs on the far side
    for i in range(8): I(lathe([(.009, 0), (.009, .022), (0, .026)], 6).mv(x0 + 1.05 + i * .05, y + w / 2 + .022, h + .040), i, 1.0, reg='brass')
    for s in (-1, 1):
        by = y + s * .70; planks((x0 + .15, by, .43), (x1 - .15, by, .43), .30, 2, .045, ('bn', s), (0, 1, 0), tint=.86, worn=1.4, wane=(.006, .016))
        for x in (x0 + .5, x1 - .5): planks((x, by, 0), (x, by, .41), .26, 1, .05, ('bg', s, x), (0, 1, 0), up=(0, 1, 0), tint=.62, caps=(False, False)) if 0 else H([(x, by, -.004), (x, by, .41)], .05, .25, ('bg', s, x), up=(0, 1, 0), tint=.62, caps=(False, False))
        H([(x0 + .5, by, .24), (x1 - .5, by, .24)], .04, .08, ('bs', s), tint=.55, caps=(False, False))
    folded(x1 - .75, y - .70, .455, 5, 'plaid', .34, .24)
    for i, x in enumerate((x0 + .75, x1 - .75)): lamp(x, y, 2.05, K.ry(x) + .02, (.62, .10, .09), f'lt{i}', .19)
def G_last(n): return K.G[(CELL[0], 'HutBoards')][-n:]
# ------------------------------------------------------------------------------------------------------------ mountain table
def mountain():
    CELL[0] = 'Room'; tx, ty = L.TABLE; h = L.TABLE_H; z = np.load(L.WORK + '/corner/table_model.npz'); Hh = z['h']; N = Hh.shape[0]; MR = SH.MR; n = 150; g = np.linspace(-MR, MR, n + 1); at = lambda x, y: float(Hh[min(N - 1, max(0, int((y + MR) / (2 * MR) * N))), min(N - 1, max(0, int((x + MR) / (2 * MR) * N)))])
    v = []; ix = {}; f = []
    for j in range(n + 1):
        for i in range(n + 1):
            if math.hypot(g[i], g[j]) <= MR - .004: ix[(i, j)] = len(v); v.append(V(g[i], g[j], at(g[i], g[j])))
    for j in range(n):
        for i in range(n):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(c in ix for c in q): f.append([ix[c] for c in q])
    ob = mesh_ob('mt', v, f, [[(v[i].x, v[i].y) for i in q] for q in f]); vv, ff, uv, NN, C = thin(ob, 900); kill(ob); q = P3([p + V(tx, ty, h - .012) for p in vv], ff, [list(u) for u in uv], sheet='HutProps', ld=1.5, ang=180, n=NN); q.t = [[win('mount', .5 + p[0] / (2 * MR), .5 + p[1] / (2 * MR)) for p in u] for u in uv]; q.c = [[(.5, .5, .5, .5)] * 3 for _ in ff]; put(q); print('mountain', len(ff), 'triangles, top', max(p.z for p in q.v))
    # houses at the finish and the hut at the start, brass flag pins at the gates
    top = float(z['top']); sc = float(z['scale']); hp = lambda wx, wz: V(tx - wx / sc, ty + top - wz / sc, h - .012 + at(-wx / sc, top - wz / sc)); import json, os
    cj = json.load(open(os.path.join(L.ROOT, 'Assets/Alpspace/Village/course.json'))); line = cj['line']; near = lambda w: min(line, key=lambda p: abs(p[2] - w))
    def house(p, a, s, T): b = Part([V(x * .5 * s, y * .7 * s, q * s) for q in (-.2, .55) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]).boxuv(); put(to(b, 'plank', 'window', a, ld=1.5).tint(T).rot('Z', a).mv(*p)); r = Part([V(x * s, y * s, q * s) for x, y, q in ((-.65, -.85, .45), (0, -.85, 1.05), (.65, -.85, .45), (-.65, .85, .45), (0, .85, 1.05), (.65, .85, .45))], [[0, 1, 4, 3], [1, 2, 5, 4], [0, 2, 1], [3, 4, 5]]); r.f = [q[::-1] for q in r.f[:2]] + r.f[2:]; r.boxuv(); E(r.rot('Z', a).mv(*p), (1.2, 1.24, 1.32), 1, .1, ang=20)
    house(hp(0, 0) + V(0, .012, .004), 0, .030, .55)
    for i, h_ in enumerate(cj['houses'][:12]): c = near(h_[0]); house(hp(c[0] + h_[1], h_[0]) , h_[2], .0135, .7 + .3 * (i % 3))
    for i, gt in enumerate(cj['gates'][::3]): p = hp(gt['position'][0], gt['position'][2]); I(tube([p, p + V(0, 0, .035)], .0012, 3, up=(0, 1, 0)), 1, 1.0, reg='brass'); E(quad([p + V(0, 0, .024), p + V(.014, 0, .027), p + V(.014, 0, .032), p + V(0, 0, .035)]), RED, 1); E(quad([p + V(0, 0, .035), p + V(.014, 0, .032), p + V(.014, 0, .027), p + V(0, 0, .024)]), RED, 1)
    # hewn rim, round top, trunk foot with braces
    arc = lambda r, zz, m, a0=0: [V(tx + r * math.cos(2 * math.pi * i / m + a0), ty + r * math.sin(2 * math.pi * i / m + a0), zz) for i in range(m + 1)]
    for k in range(8):
        a = math.pi / 4 * k + .2; pts = [V(tx + 1.175 * math.cos(a + .772 * i / 3), ty + 1.175 * math.sin(a + .772 * i / 3), h - .020) for i in range(4)]; H(pts, .165, .085, f'rm{k}', wane=(.010, .024), worn=1.5, tint=.86, caps=(True, True)); m = a + .772; I(bx(.03, .165, .004).rot('Z', math.degrees(m) + 90).mv(tx + 1.175 * math.cos(m + .006), ty + 1.175 * math.sin(m + .006), h + .0235), k, 1.1, reg='brass')
    put(to(lathe([(1.06, h - .11), (1.10, h - .10), (1.10, h - .04)], 24).mv(tx, ty), 'plank', 'window', 3, ld=.4).tint(.5)); put(to(lathe([(0, h - .11), (1.06, h - .11)][::1], 24).mv(tx, ty), 'plank', 'window', 4, ld=.15).tint(.35))
    put(roundlog((tx, ty, -.01), (tx + .01, ty, h - .10), .34, 'bark', 'mtf', 18, .3, up=(0, 1, 0), taper=.86, wob=.06, ld=.9).tint(.85))
    for k in range(6):
        a = math.radians(60 * k + 12); d = V(math.cos(a), math.sin(a), 0); c = V(tx, ty, 0); H([c + d * .40 + V(0, 0, .10), c + d * .98 + V(0, 0, h - .13)], .10, .13, ('br', k), 'beam_a', up=tuple(d.cross(V(0, 0, 1))), caps=(False, False), wane=(.012, .03)); H([c + d * .30 + V(0, 0, .055), c + d * .72 + V(0, 0, .055)], .13, .12, ('bf', k), 'beam_a', wane=(.015, .04))
    a = -90; pl = quad([(tx - .16, ty - 1.262, h - .052), (tx + .16, ty - 1.262, h - .052), (tx + .16, ty - 1.255, h + .008), (tx - .16, ty - 1.255, h + .008)]); I(pl, 1, 1.0, reg='brass')
def chandelier():
    CELL[0] = 'Room'; tx, ty = L.TABLE; z = 3.12; n = 24; ring = lambda r, zz, w, hh, s, n=18: I(sweep([(tx + r * math.cos(2 * math.pi * i / n), ty + r * math.sin(2 * math.pi * i / n), zz) for i in range(n)], rect(w, hh), closed=True), s, 1.0, ld=.5)
    ring(.82, z, .014, .075, 1); ring(.30, z + .42, .012, .05, 2, 10); top = K.ry(0) - .4
    for k in range(6):
        a = math.radians(60 * k + 15); d = V(math.cos(a), math.sin(a), 0); c = V(tx, ty, 0); I(tube([c + d * .82 + V(0, 0, z + .03), c + d * .30 + V(0, 0, z + .42)], .008, 4, (False, False)), k, 1.1); I(tube([c + d * .30 + V(0, 0, z + .44), c + V(0, 0, z + .95)], .007, 4, (False, False)), k, 1.1); p = c + d * .82
        I(tube([p + V(0, 0, z - .03), p + V(0, 0, z - .065)], .005, 3, (False, False), up=(0, 1, 0)), k, 1.0); lantern(p.x, p.y, z - .337, 1.0, lite=True)
    I(tube([(tx, ty, z + .93), (tx, ty, top)], .016, 5, (False, False), up=(0, 1, 0)), 3, 1.0); I(lathe([(.0, z + .90), (.045, z + .93), (.045, z + .97), (.0, z + 1.0)], 8).mv(tx, ty), 4, 1.0); H([(tx, ty - .9, top + .02), (tx, ty + 1.1, top + .02)], .16, .16, 'chb', 'beam_b', tint=.8)
def rugs():
    CELL[0] = 'Room'
    def ringrug(c, rs, regs, m=34):
        """Braided wool rug: strips wound round, each ring its own cloth, mirrored every step so nothing smears."""
        o = 0
        for k, (a, b, reg) in enumerate(zip(rs[1:], rs, regs)):
            q = P3(sheet='HutSoft', ang=60, ld=.6); r = SH.R[reg]
            for i in range(m): t = 2 * math.pi * i / m; q.v += [V(c[0] + a * math.cos(t), c[1] + a * math.sin(t), .013), V(c[0] + b * math.cos(t), c[1] + b * math.sin(t), .013)]
            for i in range(m):
                j = (i + 1) % m; q.f.append([2 * i, 2 * i + 1, 2 * j + 1, 2 * j] if a < b else [2 * i, 2 * j, 2 * j + 1, 2 * i + 1]); q.uv.append([(q.v[x].x + 50 * k, q.v[x].y) for x in q.f[-1]]); l = 2 * math.pi * (a + b) / 2 / m / r['mu']; pp = lambda s: abs((s + 1) % 2 - 1); u0, u1 = pp(i * l), pp((i + 1) * l); h = min(abs(b - a) / r['mv'], .98); v0 = .01 if reg == 'nordic' else .01 + (.98 - h) * .4; q.t.append([win(reg, *u) for u in ((u0, v0 + h), (u0, v0), (u1, v0), (u1, v0 + h))][:: 1]); T = .5 * (1 - .10 * (k % 2)); q.c.append([(T, T, T, .5)] * 4)
            put(q)
        a = rs[0]; e = lathe([(a + .012, .001), (a, .013)], m).mv(*c); put(to(e, regs[0], 'window', 1, ld=.4).tint(.7)); q = None
    ringrug(L.TABLE, [2.02, 1.93, 1.62, 1.55, 1.05, .95, .55], ['felt_red', 'tweed', 'felt', 'nordic', 'felt', 'tweed'])
    def rug(cx, cy, w, d, parts, a=0, s=0):
        """Woven mat: parts = (y0, y1, region, repeat) along its length, with threads at both ends."""
        for k, (y0, y1, reg, m) in enumerate(parts):
            r = SH.R[reg]; nx = max(1, math.ceil(w / r['mu'])); ny = max(1, math.ceil((y1 - y0) / r['mv']))
            for i in range(nx):
                for j in range(ny): xa, xb, ya, yb = w * i / nx - w / 2, w * (i + 1) / nx - w / 2, lerp(y0, y1, j / ny), lerp(y0, y1, (j + 1) / ny); z = .009; P = Part([V(xa, ya, z), V(xb, ya, z), V(xb, yb, z), V(xa, yb, z)], [[0, 1, 2, 3]], [[(xa + 9 * k, ya), (xb + 9 * k, ya), (xb + 9 * k, yb), (xa + 9 * k, yb)]]); q = P3(P.v, P.f, P.uv, sheet='HutSoft', ang=5, ld=.6); uu = (0, w / nx / r['mu']) if i % 2 == 0 else (w / nx / r['mu'], 0); vv = (0, (yb - ya) / r['mv']) if j % 2 == 0 else ((yb - ya) / r['mv'], 0); q.t = [[win(reg, uu[0], vv[0]), win(reg, uu[1], vv[0]), win(reg, uu[1], vv[1]), win(reg, uu[0], vv[1])]]; q.c = [[(.47, .47, .47, .5)] * 4]; put(q.rot('Z', a).mv(cx, cy, 0))
        lo, hi = parts[0][0], parts[-1][1]
        for sg in (-1, 1): put(to(quad([(sg * w / 2, sg * lo if sg > 0 else hi, .009), (sg * (w / 2 + .008), sg * lo if sg > 0 else hi, .0005), (sg * (w / 2 + .008), hi if sg > 0 else lo, .0005), (sg * w / 2, hi if sg > 0 else lo, .009)]), 'felt', 'window', 1, ld=.3).tint(.5).rot('Z', a).mv(cx, cy, 0))
        for yy, sg in ((lo, -1), (hi, 1)): q = K.fringe([V(-w / 2 + w * i / 6, yy, .008) for i in range(7)], lambda i: V(0, sg * .07, -.006), .07, None, sg * 1 if sg < 0 else 1, .5, seed=s); fz = q.v[q.f[0][1]] - q.v[q.f[0][0]]; up = fz.cross(q.v[q.f[0][2]] - q.v[q.f[0][0]]).z; (up < 0) and flip(q); put(q.rot('Z', a).mv(cx, cy, 0), 'Fur')
    rug(0, -12.2, 1.86, 1.36, [(-.68, -.50, 'felt_red', 1), (-.50, .50, 'nordic', 1), (.50, .68, 'felt_red', 1)], 0, 1)
    rug(0, -4.35, 1.24, 2.3, [(-1.15, -1.0, 'felt', 1), (-1.0, -.62, 'nordic', 1), (-.62, .62, 'felt_red', 1), (.62, 1.0, 'nordic', 1), (1.0, 1.15, 'felt', 1)], 1.5, 2)
    rug(0, -2.12, 1.7, .72, [(-.36, .36, 'tweed', 1)], -1, 3); [q.tint(.42) for q in K.G[('Room', 'HutSoft')][-4:-2]]
def flip(q): q.f = [f[::-1] for f in q.f]; q.uv = [f[::-1] for f in q.uv]; q.t = [f[::-1] for f in q.t]; q.c = [f[::-1] for f in q.c]; return q
# ------------------------------------------------------------------------------------------------------------- back wall
def boards():
    CELL[0] = 'Room'
    for cx, w, wd in ((-2.75, 3.0, 'SPECIALS'), (2.45, 2.4, 'LEADERS')):
        h = 1.7; y = -14.455; z = 1.85; put(to(quad([(cx + w / 2, y, z - h / 2), (cx - w / 2, y, z - h / 2), (cx - w / 2, y, z + h / 2), (cx + w / 2, y, z + h / 2)]), 'black', 'window', 1, ld=.5, k=4).tint(.9, 1.0, 1.02, a=.15))
        for s in (-1, 1): H([(cx - w / 2 - .10, y - .02, z + s * (h / 2 + .045)), (cx + w / 2 + .10, y - .02, z + s * (h / 2 + .045))], .10, .10, ('bf', cx, s), 'beam_a', wane=(.008, .02), wob=.003, tint=.95); H([(cx + s * (w / 2 + .045), y - .025, z - h / 2), (cx + s * (w / 2 + .045), y - .025, z + h / 2)], .09, .085, ('bv', cx, s), 'beam_a', up=(0, 1, 0), wane=(.008, .02), wob=.003, caps=(False, False))
        for s in (-1, 1):
            for t in (-1, 1): I(bx(.13, .012, .10).mv(cx + s * (w / 2 + .03), y + .032, z + t * (h / 2 + .045) - .05), 1, 1.0)
        for s in (-1, 1): Z(cx + s * w * .36, -14.572, z - h / 2 - .06, z + h / 2 + .06, .09, .10, ('bs', cx, s), tint=.6, caps=(True, True)); I(tube([(cx + s * .62, -14.53, z + h / 2 + .24), (cx + s * .62, -14.655, z + h / 2 + .24)], .008, 4, (False, False)), 3, .9)      # battens and pins that hold it off the round logs
        H([(cx - w / 2, y + .055, z - h / 2 - .005), (cx + w / 2, y + .055, z - h / 2 - .005)], .07, .022, ('ch', cx), tint=.8); E(bx(.012, .05, .010).rot('Z', 70).mv(cx + .7, y + .06, z - h / 2 + .006), WHITE, 1); E(bx(.012, .06, .010).rot('Z', 95).mv(cx + .82, y + .06, z - h / 2 + .006), (.98, .80, .35), 1); E(bx(.12, .045, .035).mv(cx - .8, y + .062, z - h / 2 + .006), (.20, .16, .14), 1)
        f, b = word(wd, .20, .035, 0, .14, .08); 
        for q, T in ((f, (.96, .88, .70)), (b, (.60, .10, .09))): E(q.x(S180).mv(cx, -14.52, z + h / 2 + .16), T, 1, .4, ang=20)
        I(tube([(cx - .75, -14.53, z + h / 2 + .24), (cx + .75, -14.53, z + h / 2 + .24)], .010, 5), 2, .9)
    # trophy cabinet: three uneven boards, an old lamp, cups; the medal hooks stay free for the toys
    x, z0 = 0, .98; D = .30; yb = -14.44; planks((0, -14.585, z0 + .03), (0, -14.585, z0 + 1.36), 1.86, 8, .02, 'tb', (1, 0, 0), up=(0, 1, 0), tint=.42, caps=(False, False), ld=.6)
    for s in (-1, 1): Z(s * .945, yb, z0, z0 + 1.38, .055, D, f'tp{s}', tint=.76)
    for z, d, s in ((z0 + .03, D + .02, 1), (z0 + .56, D - .02, 2), (z0 + .98, D - .04, 3), (z0 + 1.39, D + .07, 4)): H([(-.97 if s in (1, 4) else -.92, yb, z), (.97 if s in (1, 4) else .92, yb, z)], d, .045, f'th{s}', tint=.86, worn=1.45, wane=(.006, .016))
    H([(-.92, yb + .02, z0 + .485), (.92, yb + .02, z0 + .485)], .05, .055, 'tm', tint=.7, caps=(False, False))
    cupT(-.62, yb + .02, z0 + 1.004, 1.15); cupT(-.10, yb, z0 + 1.004, .8, 'iron', 2.2); cupT(.30, yb + .03, z0 + 1.004, .95, 'metal', COP); snowman_fig(.70, yb + .02, z0 + 1.004); 
    # middle: photograph, goggles from the first race, model ski
    wallpic((-.52, -14.574, z0 + .77), (0, 1, 0), .30, .195, 'photo2', 'ph2', b=.022); goggles(.05, yb + .03, z0 + .5835, 180); plaque(.52, yb - .03, z0 + .690); pins(yb + .045, z0 + .467)
@fine
def pins(y, z):
    """Brass nails in the rail, one through every medal's ribbon."""
    [I(lathe([(.0022, -.006), (.0022, .017), (.0062, .0185), (.0056, .0225), (0, .0245)], 10.0).rot('X', -90).mv(x, y, z), 1, 1.0, reg='brass') for x in (-.32, 0, .32)]
@fine
def plaque(x, y, z):
    """Round shield with a brass rim and star, leaning on the wall behind it."""
    k = lambda P: P.rot('X', -78).mv(x, y, z); E(k(lathe([(.098, 0), (.104, .004), (.104, .012), (.096, .0165), (0, .0165)], 30.0)), (.70, .16, .12), 1, .62); I(k(lathe([(.1045, .009), (.1065, .013), (.1035, .0180), (.0955, .0175)], 30.0)), 1, 1.0, reg='brass')
    f, b = solid2d([[(.066 * (1 if i % 2 == 0 else .45) * math.cos(math.radians(90 + 36 * i)), .066 * (1 if i % 2 == 0 else .45) * math.sin(math.radians(90 + 36 * i))) for i in range(10)]], 0, .007, .002); I((f + b).x(S180).rot('X', 12).mv(x, y + .0172, z + .0035), 1, 1.0, reg='brass', ang=20)
def star(x, y, z, r):
    f, b = solid2d([[(r * (1 if i % 2 == 0 else .45) * math.cos(math.radians(90 + 36 * i)), r * (1 if i % 2 == 0 else .45) * math.sin(math.radians(90 + 36 * i))) for i in range(10)]], 0, .012, .003); I((f + b).x(S180).mv(x, y, z), 1, 1.0, reg='brass', ang=20)
@fine
def snowman_fig(x, y, z):
    [E(lathe([(r * .62, 0), (r * .90, r * .32), (r, r * .85), (r * .88, r * 1.38), (r * .55, r * 1.76), (0, r * 1.92)], 18.0).mv(x, y, z + q), (1.1, 1.12, 1.16), 1, .4, ang=80) for r, q in ((.048, 0), (.034, .076), (.024, .132))]; E(lathe([(.031, .170), (.031, .1735), (.0185, .175), (.0175, .204), (.015, .2065), (0, .2065)], 18.0).mv(x, y, z), BLK, 1); E(lathe([(.0045, 0), (0, .024)], 8.0).rot('X', -90).mv(x, y + .022, z + .154), (.95, .42, .10), 1); [E(lathe([(.0032, 0), (0, .002)], 8.0).rot('X', -90).mv(x + a, y + b, z + c), BLK, 1) for a, b, c in ((-.008, .0215, .162), (.008, .0215, .162), (0, .0335, .118), (0, .0338, .104))]
@fine
def goggles(x, y, z, a, T=(.95, .50, .12)):
    """Snow goggles lying on their strap: a padded frame bent to a face, a mirrored lens set into it."""
    visor(lambda P: P.rot('Z', a).mv(x, y, z), .098, .042, 0, T, .80); q = sheet(lambda u, v: (lambda t: ((.092 - .004 * abs(2 * v - 1)) * math.cos(t), .80 * (.092 - .004 * abs(2 * v - 1)) * math.sin(t), .022 + .038 * v + .003 * math.sin(6 * t)))(math.radians(-24 + 228 * u)), 18, 1, .003); put(to(q.rot('Z', a).mv(x, y, z), 'felt_red', 'window', 1, ang=60))
def visor(k, R, hh, z0, T, sy, a0=-56, a1=56, n=8):
    """Frame and lens on a drum of radius R round the head, looking to -y; k puts them in place."""
    def at_(u, v, r): t = math.radians(270 + lerp(a0, a1, (u + 1) / 2)); e = (1 - abs(u) ** 3.2) ** .5 if abs(u) < 1 else 0; h = hh * (.42 + .58 * e); nose = .30 * math.exp(-(u / .16) ** 2) * (v < 0); return V(r * math.cos(t), sy * r * math.sin(t), z0 + hh + v * h * (1 - nose))
    rows = [(-1.0, R - .012), (-1.0, R + .002), (-.92, R + .009), (-.80, R + .0085), (-.76, R + .005)]; rows = rows + [(-v, r) for v, r in rows[::-1]]; us = [-1 + 2 * i / n for i in range(n + 1)]
    for lo, hi, C, s in ((0, 5, BLK, 1), (5, 10, BLK, 1), (4, 6, T, 2)):
        rr = rows[lo:hi] if C is BLK else [(-.80, R + .0055), (-.42, R + .0098), (.42, R + .0098), (.80, R + .0055)]; N = len(rr); P = Part([at_(u * (1 if C is BLK else .985), v, r) for u in us for v, r in rr], [[i * N + j, (i + 1) * N + j, (i + 1) * N + j + 1, i * N + j + 1] for i in range(n) for j in range(N - 1)]); P.uv = [[(q // N * .02, q % N * .02) for q in f] for f in P.f]; E(k(P), C, s, .5 if C is BLK else .85, k=60 if C is BLK else 200, ang=60)
    for u in (-1, 1):      # the padded ends
        P = Part([at_(u, v, r) for v, r in rows] + [at_(u, 0, R - .012)], [[j, j + 1, len(rows)][::-u] for j in range(len(rows) - 1)]); P.uv = [[(q % 3 * .01, q // 3 * .01) for q in f] for f in P.f]; E(k(P), BLK, 1)
@fine
def helmet(x, y, z, a, T, gT=(.95, .50, .12), s=1):
    """Ski helmet: shell drawn down over the ears and open at the brow, dark lining, vents, goggles pushed up on their strap."""
    k = lambda P: P.sc(1.0, 1.18, 1).rot('Z', a).mv(x, y, z); H_ = .216; n = 18; m = 5; R0 = .128
    rad = lambda h: R0 * (1 - clamp((h - .045) / (H_ - .045)) ** 2.5) ** (1 / 2.3) if h > .045 else R0 * (1 - .07 * ((.045 - h) / .045) ** 1.6)
    def low(t): f = abs(math.remainder(t - 1.5 * math.pi, 2 * math.pi)); return .074 * clamp((1.05 - f) / .34) ** .8 if f < 1.05 else .012 * clamp((f - 2.0) / .8)
    P = Part(); C = Part()
    for j in range(m + 1):
        for i in range(n): t = 2 * math.pi * i / n; h = lerp(low(t), H_, 1 - (1 - j / m) ** 1.35); r = max(rad(h), .0) * (1 - .014 * math.exp(-((math.cos(t) * r_ if (r_ := 1) else 0) / .16) ** 2) * (h > .10)); P.v.append(V(r * math.cos(t), r * math.sin(t), h))
    for j in range(m):
        for i in range(n): f = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]; f = f[:3] if j == m - 1 else f; P.f.append(f); P.uv.append([(.034 * (i + (q % n != i) * 1), .033 * (q // n)) for q in f])
    top = V(0, 0, H_); P.v = [p if q < m * n else top for q, p in enumerate(P.v)]; E(k(P), T, s, .7, ang=80, k=80)
    for j, (dr, dh) in enumerate(((0, 0), (-.004, -.003), (-.012, .002), (-.016, .050))):
        for i in range(n): t = 2 * math.pi * i / n; h = low(t); r = rad(h) + dr; C.v.append(V(r * math.cos(t), r * math.sin(t), h + dh))
    for j in range(3):
        for i in range(n): f = [j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n]; C.f.append(f); C.uv.append([(.034 * (i + (q % n != i)), .3 + .012 * (q // n)) for q in f])
    C.v.append(V(0, 0, .055)); C.f += [[3 * n + i, len(C.v) - 1, 3 * n + (i + 1) % n] for i in range(n)]; C.uv += [[(C.v[q].x, 1 + C.v[q].y) for q in f] for f in C.f[-n:]]; E(k(C), BLK, 1, .2, ang=60)
    for sg in (-1, 1):
        for y0 in (-.045, .020): h = lambda yy, xx: V(xx, yy, .045 + (H_ - .045) * max(0, 1 - (math.hypot(xx, yy) / R0) ** 2.3) ** .4 + .0008); q = [h(y0 + dy, sg * xx) for dy, xx in ((-.022, .040), (.022, .034), (.022, .046), (-.022, .052))][::sg]; E(k(quad(q)), BLK, 1, .1)
    visor(k, .127, .038, .048, gT, 1.0, -52, 52); q = sheet(lambda u, v: (lambda t, h: V((rad(h) + .003) * math.cos(t), (rad(h) + .003) * math.sin(t), h))(math.radians(-36 + 252 * u), .072 + .028 * v), 12, 1, .002); put(to(k(q), 'felt_red', 'window', 1, ang=60).tint(.5))
def walls():
    CELL[0] = 'Bar'; wallpic((4.62, -14.637, 1.80), (0, 1, 0), .68, .915, 'poster4', 'lift'); wallpic((7.42, -14.605, 1.78), (0, 1, 0), 1.24, .795, 'menu', 'menu', b=.05, tint=.78)
    for i, (x, z, w) in enumerate(((5.38, 2.02, .36), (5.84, 1.96, .33), (5.42, 1.62, .33), (5.88, 1.55, .38))): wallpic((x, -14.585 - (.014, .014, .020, .034)[i], z), (0, 1, 0), w, w * .652, f'photo{i}', f'ph{i}', b=.024, tint=(.4, .9, .7, .5)[i])
    CELL[0] = 'Room'; pic([(-8.955 + .012, -2.12, 1.32), (-8.955 + .012, -2.12, 1.32), (0, 0, 0), (0, 0, 0)], 'map') if 0 else None
    wallpic((-8.99, -7.62, 2.72), (1, 0, 0), .98, .14, 'white', 'sg', b=.03, frame=False, d=.0) if 0 else None
# -------------------------------------------------------------------------------------------------------------- right wall
@fine
def boot(x, y, z, a, T, s, h=.27):
    """Ski boot: hard lower shell with toe lug and sole, hinged cuff, three buckles, soft liner looking out."""
    M = place(x, y, z, a); n = 12
    def hull(rows, cap=None):      # rows: (middle y, z, half width, half length), a ring each
        P = Part()
        for cy, zz, w, l in rows:
            for j in range(n): t = 2 * math.pi * j / n; c_, s_ = math.cos(t), math.sin(t); P.v.append(V(w * abs(c_) ** .85 * (1 if c_ > 0 else -1), cy + l * abs(s_) ** .85 * (1 if s_ > 0 else -1), zz))
        for i in range(len(rows) - 1):
            for j in range(n): f = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]; P.f.append(f); P.uv.append([(.03 * (j + (q % n != j)), .03 * (q // n)) for q in f])
        if cap: f = [(len(rows) - 1) * n + j for j in range(n)]; P.f.append(f); P.uv.append([(P.v[q].x, 2 + P.v[q].y) for q in f])
        return P
    E(hull([(.075, .0, .044, .148), (.075, .018, .046, .150)], 1).x(M), BLK, s, .3, ang=40)
    E(hull([(.076, .016, .048, .147), (.075, .040, .0535, .149), (.060, .068, .0520, .130), (.026, .102, .0490, .088), (.004, .140, .0495, .069)]).x(M), T, s, .62, ang=62, k=20)
    E(hull([(.004, .118, .0520, .071), (.004, .122, .0560, .0745), (.010, .185, .0580, .0730), (.024, h - .010, .0600, .0725), (.026, h - .004, .0550, .0670)]).x(M), tuple(c * .86 for c in T), s + 3, .62, ang=62, k=20)
    E(hull([(.026, h - .012, .0540, .0660), (.029, h + .022, .0510, .0620), (.028, h + .018, .0400, .0500), (.024, h - .04, .0360, .0460)], 1).x(M), BLK, s, .15, ang=70)
    for zz, yy, w in ((.078, .105, .072), (.150, .052, .086), (.205, .062, .088)): I(rbox(w, .020, .012, .003).mv(0, yy + .022, zz + .0).x(M), s, 1.1, reg='metal', ang=50); I(rbox(.030, .012, .020, .003).mv(.016, yy + .034, zz - .004).x(M), s, 1.1, reg='metal', ang=50)
def rightwall():
    import hub_more as X
    CELL[0] = 'Bar'
    H([(8.985, -8.45, 1.80), (8.985, -7.08, 1.80)], .045, .15, 'hk', tint=.85, worn=1.3); X.jacket(-8.215, 1.70, .41, .66, 8, (.74, .10, .08), 'c1'); X.jacket(-7.76, 1.69, .42, .80, 6, (.13, .24, .30), 'c2', fur=True); X.jacket(-7.31, 1.70, .41, .68, 9, (.90, .56, .10), 'c3')
    # scarf over the last hook, map above
    for k, dx in enumerate((0, .03)): P = sheet(lambda u, v: (8.90 - dx - .012 * math.sin(v * 7 + k), -7.05 + (u - .5) * .15 + .02 * math.sin(v * 5) + k * .03, 1.80 - v * (.72 + .12 * k)), 2, 6); q = to(P, 'nordic', 'window', k, ang=80); n = (q.v[q.f[0][1]] - q.v[q.f[0][0]]).cross(q.v[q.f[0][2]] - q.v[q.f[0][0]]); (n.x > 0) and flip(q); put(q)
    wallpic((9.006, -7.76, 2.42), (-1, 0, 0), 1.02, .717, 'map', 'tm', b=.04, tint=.72)
    planks((8.76, -8.48, .43), (8.76, -7.04, .43), .36, 2, .045, 'cb', (1, 0, 0), tint=.86, worn=1.4); [H([(8.78, y, 0), (8.78, y, .41)], .32, .05, ('cl', y), up=(0, 1, 0), tint=.6, caps=(False, False)) for y in (-8.40, -7.12)]; H([(8.76, -8.40, .13), (8.76, -7.12, .13)], .30, .03, 'cr', tint=.6, caps=(False, False))
    for i, (y, a, T, z) in enumerate(((-8.24, 92, (.20, .22, .26), .146), (-8.08, 86, (.20, .22, .26), .146), (-7.74, 90, (.62, .12, .10), .146), (-7.58, 84, (.62, .12, .10), .146), (-7.34, 97, (.80, .74, .60), .146))): boot(8.79, y, z, a, T, i, .245)
    helmet(8.74, -8.24, .456, 250, (.86, .84, .78)); gloves(8.72, -7.86, .456, 30, 'felt'); 
@fine
def gloves(x, y, z, a, reg, k=1.0):
    for i, (dx, dy, b) in enumerate(((0, 0, 0), (.05, .12, 35))): [put(q.x(place(x + dx, y + dy, z, a + b))) for q in mitten(reg, (x, i), k)]
def mitten(reg, s, k=1.0):
    """A felted mitten lying on its palm: hand to +y, thumb to +x, ribbed knitted cuff."""
    n = 12; path_ = [(-.082, .036, .021), (-.05, .044, .024), (0, .054, .027), (.045, .056, .026), (.080, .046, .023), (.100, .027, .016), (.108, .0, .0)]; P = Part()
    for y_, w, h in path_:
        for j in range(n): t = 2 * math.pi * j / n; P.v.append(V(w * math.cos(t) + .004 * nz((y_ * 30, j, 1), 1), y_, .026 + h * math.sin(t) * (1.0 if math.sin(t) > 0 else .85) + .003 * nz((y_ * 40, j, 5), 1)))
    for i in range(len(path_) - 1):
        for j in range(n): f = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1]; P.f.append(f); P.uv.append([(.021 * (j + (q % n != j)), .03 * (q // n)) for q in f])
    P.sc(k); out = [to(P, reg, 'window', s, ang=100, k=.7)]; T = ell(lathe([(.017, 0), (.0195, .025), (.0195, .050), (.0145, .066), (0, .074)], 10.0), 1, .92).rot('X', -90).rot('Z', -38).mv(.034, -.030, .024).sc(k); out.append(to(T, reg, 'window', (s, 1), ang=80, k=.7))
    C = tube([(0, -.072, .025), (0, -.095, .026), (0, -.125, .027), (0, -.150, .028)], lambda t: (.034, .0385, .0405, .042)[round(t * 3)], 14.0); C.fn(lambda p: V(p.x * 1.18, p.y, .026 + (p.z - .026) * .66)); out.append(to(C.sc(k), 'knit', 'window', s, ang=60, k=.6)); return out
@fine
def rack():
    """Posts, ledge, shelf, twelve brass rods. Between ledge and shelf nothing stands out further than x 8.90: the boards turn there."""
    z0, z1 = L.RACK_Z[0], L.RACK_Z[2]; a, b = z0 - .06, z1 + .06; x = L.GEAR_X; h = L.LEDGE; WD = dict(ld=.42, caps=(True, True))
    for y in L.RACK_Z: Z(8.938, y, h, 2.11, .070, .13, f'gp{y}', 'plank', caps=(False, False), wane=(.006, .016), wob=.0015, tint=.78, ld=.42)
    for k, (cx, w, T) in enumerate(((8.679, .194, .92), (8.877, .194, .80))): H([(cx, a, h - .018), (cx, b, h - .018)], w, .036, ('gl', k), tint=T, worn=1.4, wane=(.005, .013), wob=.0008, **WD)
    H([(8.612, a + .03, .042), (8.612, b - .03, .042)], .026, .086, 'gf', tint=.62, wob=.001, **WD); H([(8.945, a + .02, .212), (8.945, b - .02, .212)], .030, .185, 'gk', tint=.60, wob=.001, **WD); H([(8.945, a + .02, 2.085), (8.945, b - .02, 2.085)], .030, .060, 'gt', tint=.60, wob=.001, **WD)
    for k, (cx, w, T) in enumerate(((8.686, .208, .92), (8.888, .192, .84))): H([(cx, a - .02, 2.13), (cx, b + .02, 2.13)], w, .040, ('gs', k), tint=T, worn=1.4, wane=(.005, .013), wob=.0008, **WD)
    foot = [(.0300, 0), (.0310, .0060), (.0200, .0140), (.0120, .0300), (.0165, .0390), (.0115, .0480), (.0080, .0540)]; head = [(.0080, -.0440), (.0125, -.0370), (.0120, -.0200), (.0250, -.0070), (.0250, 0)]
    for g in L.GEAR:
        y = g[2]
        for q in (lathe(foot, 10.0).mv(x, y, h), lathe(head, 10.0).mv(x, y, 2.11), tube([(x, y, h + .050), (x, y, 2.075)], .008, 8.0, (False, False), up=(0, 1, 0))): I(q, y, 1.0, reg='brass', ld=.5, ang=60)
    for k, y in enumerate(L.RACK_LAMPS): racklamp(y, k)
def racklamp(y, k):
    """Shop lamp over the shelf: enamelled shade on a long brass arm, turned towards the wall."""
    M = Matrix.Translation(L.RACK_LAMP(y)) @ Matrix.Rotation(math.radians(-25), 4, 'Y'); r = .135; T = (.15, .30, .23)
    Z(8.955, y, 2.50, 2.76, .05, .13, f'glb{k}', caps=(True, True), tint=.72, ld=.5); I(lathe([(.042, 0), (.044, .006), (.032, .013), (.016, .024), (0, .025)], 14.0).rot('Y', -90).mv(8.93, y, 2.63), k, 1.0, reg='brass')
    top = M @ V(0, 0, .215); up = M @ V(0, 0, .275); I(tube(W.path([(8.93, y, 2.63), (8.78, y, 2.70), (8.50, y, 2.86), (8.16, y, 2.945), tuple(up + V(.05, 0, .012)), tuple(up + V(.004, 0, -.008)), tuple(top)], 13), .0095, 8.0, (False, False), up=(0, 1, 0)), k, 1.0, reg='brass', ang=70)
    I(tube([(8.93, y, 2.56), (8.50, y, 2.852)], .005, 6.0, (False, False), up=(0, 1, 0)), k, .9, reg='brass')
    for q in (W.glaze(lathe([(r * 1.012, -.002), (r * 1.028, .005), (r * 1.0, .018), (r * .87, .058), (r * .64, .100), (r * .37, .134), (r * .22, .150)], 20.0), T, k, .62), W.glaze(lathe([(r * .30, .135), (r * .74, .078), (r * .985, .004), (r * 1.012, -.002)], 20.0), (1.0, .95, .84), k), W.metal(lathe([(.030, .146), (.031, .176), (.024, .200), (.010, .222)], 12.0), 1.0, k)): put(q.x(M))
    q = to(lathe([(0, -.012), (.030, .010), (.034, .042), (.018, .10)], 10.0), 'bulb', 'window', 3, ld=.4, ang=80).x(M); q.new = True; put(q, 'Bulbs', 'All')
def carved(rows, x, s, T, reg='plank'):
    """Upright with cut edges: rows (height, half width, cut corner, tint)."""
    P = Part(); P.v = [V(x + p, q, z) for z, w, c, _ in rows for p, q in chamf(2 * w, 2 * w, c)]; n = 8; l = 0; col = []
    for i, (r0, r1) in enumerate(zip(rows, rows[1:])):
        d = math.hypot(r1[0] - r0[0], r1[1] - r0[1])
        for k in range(n): j = (k + 1) % n; w = rows[0][1]; P.f.append([i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k]); P.uv.append([(l, k / n), (l, (k + 1) / n), (l + d, (k + 1) / n), (l + d, k / n)]); col.append(r0[3] * (1.18 if k % 2 else 1))
        l += d
    P.f.append([(len(rows) - 1) * n + k for k in range(n)]); P.uv.append([(l + p, .5 + q) for p, q in chamf(.02, .02, .004)]); col.append(1); q = to(P, reg, 'strip', s, ang=26, ld=.8); q.c = [[(.5 * T * k, .5 * T * k * .97, .5 * T * k * .92, .55)] * len(f) for f, k in zip(q.f, col)]; return q
def cutout(P2, h, e=.0018):
    """Flat shape standing h above z = 0 with a small round on its edge: P2 its outline, against the clock."""
    n = len(P2); c = [sum(p[i] for p in P2) / n for i in (0, 1)]; P = Part()
    for k, z in ((0, -.002), (0, h - e), (1, h)):
        for i, (x, y) in enumerate(P2): a, b = P2[i - 1], P2[(i + 1) % n]; d = Vector((b[1] - a[1], a[0] - b[0])).normalized(); P.v.append(V(x - d.x * e * k, y - d.y * e * k, z))
    for k in range(2):
        for i in range(n): j = (i + 1) % n; P.f.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i]); P.uv.append([(i * .01, 3 + k * .01), (i * .01 + .01, 3 + k * .01), (i * .01 + .01, 3.01 + k * .01), (i * .01, 3.01 + k * .01)])
    P.f.append([2 * n + i for i in range(n)]); P.uv.append([(P.v[i].x, P.v[i].y) for i in P.f[-1]]); return P
def plank2(L_, w, cut=.12, round_=.34, n=5):
    """Outline of a board or ski from above: L_ half length, w half width, narrower in the middle, round ends."""
    e = L_ * round_ if w < L_ * .15 else w; side = [(w * (1 - cut * (1 - (2 * i / n - 1) ** 2)), -(L_ - e) + 2 * (L_ - e) * i / n) for i in range(n + 1)]; cap = [(w * math.cos(math.pi * i / 6), (L_ - e) + e * math.sin(math.pi * i / 6)) for i in range(1, 6)]
    r = side + cap; return r + [(-x, -y) for x, y in r]
@fine
def showframe():
    """Stands left of the rack, like a small lift gate: the game turns the chosen board between its posts and writes on the slate."""
    G_ = []; w = .0525; c, o = .005, .024; A = G_.append
    rows = lambda: [(0, .058, .006, .9), (.185, .058, .006, .9), (.205, w, c, 1), (.40, w, c, 1), (.47, w, o, 1.05), (.80, w, o, 1.05), (.87, w, c, 1), (1.17, w, c, 1), (1.24, w, o, 1.05), (1.80, w, o, 1.05), (1.87, w, c, 1), (1.925, w, c, 1), (1.931, w - .009, c, .62), (1.951, w - .009, c, .62), (1.957, w, c, 1), (1.985, w, c, 1), (1.991, w - .009, c, .62), (2.011, w - .009, c, .62), (2.017, w, c, 1), (2.552, w, c, 1), (2.560, .063, c, 1.1), (2.582, .063, c, 1.1), (2.620, .014, .003, 1)]
    for s in (-1, 1):
        A(carved(rows(), s * L.SHOW_POST, ('sp', s), .84)); k = [(s * (.60 - .055 - .150 * math.sin(t)), 0, 2.115 - .185 * math.cos(t)) for t in (0, .4, .8, 1.2, 1.57)]; A(hewn(k, .042, .046, 'plank', ('sb', s), up=(0, 1, 0), wane=(.004, .010), wob=0, caps=(False, False), tint=.74, ld=.6))
    # header: two boards at the back, slate in front, a moulded frame mitred round it, turned rosettes on the corners
    W_, H_, zc, f = L.SHOW_HEAD; X, Y_ = .65, .23
    for i in (-1, 1): A(hewn([(-X + .012, -.045, zc + i * .108), (X - .012, -.045, zc + i * .108)], .030, .210, 'plank', ('sh', i), wane=(.003, .007), wob=0, caps=(True, True), tint=.70, ld=.6, seg=9))
    q = to(quad([(-W_ / 2 - .008, -f, zc - H_ / 2 - .008), (W_ / 2 + .008, -f, zc - H_ / 2 - .008), (W_ / 2 + .008, -f, zc + H_ / 2 + .008), (-W_ / 2 - .008, -f, zc + H_ / 2 + .008)]), 'black', 'window', 1, ld=.8, k=4).tint(.9, 1.0, 1.02, a=.15); A(q)
    P = Part(); prof = [(0, .032), (0, .090), (.10, .098), (.26, .106), (.40, .100), (.56, .100), (.70, .107), (.86, .101), (1, f - .003)]; m = len(prof); bx_, by_ = X - W_ / 2, Y_ - H_ / 2; ac = [0]; [ac.append(ac[-1] + math.hypot((p[0] - q_[0]) * .05, p[1] - q_[1])) for p, q_ in zip(prof[1:], prof)]
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.v += [V(sx * (X - d * bx_), -g, zc + sz * (Y_ - d * by_)) for d, g in prof]
    for e in range(4):
        j = (e + 1) % 4; al = lambda i: P.v[i].x if e % 2 == 0 else P.v[i].z
        for k in range(m - 1): fc = [e * m + k, j * m + k, j * m + k + 1, e * m + k + 1]; P.f.append(fc); P.uv.append([(e * 3 + al(i), ac[i % m]) for i in fc])
    A(to(P, 'plank', 'strip', 'sf', ang=30, ld=.8).tint(.96, a=.6))
    for sx in (-1, 1):
        for sz in (-1, 1): A(W.wood(lathe([(.027, 0), (.027, .006), (.021, .009), (.018, .006), (.011, .012), (0, .014)], 14.0).rot('X', 90).mv(sx * (X - .030), -.101, zc + sz * (Y_ - .020 - .008)), .80, (sx, sz), .6))
    # paddles: front face at SHOW_PAD, what is cut out of them stands 8 mm higher
    zp, fp = L.SHOW_PAD
    for s in (-1, 1):
        D = W.wood(lathe([(.120, 0), (.130, .006), (.130, .026), (.1235, .033), (0, .033)], 28.0), 1.08, ('pd', s), .6, ld=1.6); D = W.band(D, lambda r, z: (.62, .56, .48) if r > .115 else None); A(D.rot('X', 90).mv(s * .6, -fp + .033, zp))
        for x, L_, w2, T in (((0, .094, .0265, (.78, .14, .10)),) if s < 0 else ((-.0165, .100, .0092, (.16, .36, .62)), (.0165, .100, .0092, (.16, .36, .62)))):
            q = W.glaze(cutout([(a + x, b) for a, b in plank2(L_, w2)], .008), T, 2, .6, ld=1.4); A(q.rot('Z', -24).rot('X', 90).mv(s * .6, -fp, zp))
        if s < 0:
            for b in (-.036, .036): A(W.metal(cutout([(-.017, b - .007), (.017, b - .007), (.017, b + .007), (-.017, b + .007)], .0035, .001), .5, 1, 'iron').mv(0, 0, .0078).rot('Z', -24).rot('X', 90).mv(s * .6, -fp, zp))
    # foot: a low drum of staves in two iron hoops, a turning plate let into its lid
    A(W.wood(lathe([(.292, 0), (.299, .008), (.299, .138), (.290, .152), (.284, .156)], 32.0), .72, 'dr', .55, ld=.7)); [A(W.metal(lathe([(.2985, z), (.3025, z + .002), (.3025, z + .022), (.2985, z + .024)], 32.0), 1.0, 1, 'iron', .9, ld=.5)) for z in (.018, .100)]
    A(W.wood(lathe([(.284, .156), (.222, .156)], 32.0), 1.0, 'dl', .62, ld=.9)); A(W.metal(lathe([(.222, .156), (.220, .160), (.206, .160), (.204, .1575)], 32.0), 1.0, 2, 'brass', ld=.9)); A(W.wood(lathe([(.204, .1575), (0, .1575)], 32.0), .62, 'dp', .66, ld=.9))
    st = [((.150 if i % 2 == 0 else .042) * math.cos(math.pi * i / 6), (.150 if i % 2 == 0 else .042) * math.sin(math.pi * i / 6)) for i in range(12)]; A(W.metal(cutout(st, .0012, .0008), 1.0, 3, 'brass', ld=.9).mv(0, 0, .1575))
    at(G_, L.SHOW[0], L.SHOW[1], 0, math.degrees(math.atan2(L.SHOW_R[1], L.SHOW_R[0])))
def gearwall():
    """Rack for the real gear, which the game hangs on its rods: foot ledge, plain boards behind, a shelf above, three lamps on arms."""
    CELL[0] = 'Bar'; y0, y1 = -6.95, -1.98; planks((8.955, y0 + .08, 1.18), (8.955, y1 - .08, 1.18), 1.76, 8, .022, 'gb', (0, 0, 1), up=(1, 0, 0), tint=.40, caps=(False, False), ld=.55, seg=2.6)
    rack()
    for i, (y, a, T, g) in enumerate(((-6.62, 262, (.86, .84, .78), (.95, .50, .12)), (-6.18, 280, (.62, .10, .09), (.18, .34, .62)), (-5.02, 270, (.13, .19, .34), (.95, .60, .16)), (-3.10, 255, (.12, .13, .14), (.80, .20, .14)))): helmet(8.80, y, 2.152, a, T, g, i)
    goggles(8.80, -5.60, 2.152, 270); crate(8.82, -4.30, 2.152, .26, .50, .20, 2, 'gc', tint=.7); folded(8.83, -2.52, 2.152, 88, 'plaid', .34, .22); gloves(8.80, -3.62, 2.152, 80, 'felt_red'); at([W.glaze(lathe([(.043, 0), (.0465, .004), (.0475, .125), (.043, .142), (.030, .152)], 22.0), (.18, .30, .28), 1), W.metal(lathe([(.031, .150), (.032, .170), (.028, .176), (0, .177)], 18.0), 1.0, 1)], 8.80, -2.12, 2.152)
    showframe()
# ------------------------------------------------------------------------------------------------------ front and left side
def frontside():
    CELL[0] = 'Room'
    # drying rack left of the door: wet skis, a board, gloves on the rail
    x0, x1, y = -3.95, -2.35, -1.98
    for x in (x0, x1): Z(x, y, -.005, 1.52, .07, .07, f'dr{x}', wane=(.006, .014), tint=.78); H([(x, y - .25, .035), (x, y + .22, .035)], .08, .07, ('df', x), tint=.7); H([(x, y - .20, .06), (x, y - .02, .52)], .045, .05, ('ds', x), up=(1, 0, 0), tint=.7, caps=(False, False))
    H([(x0 - .10, y, 1.42), (x1 + .10, y, 1.42)], .05, .06, 'd1', tint=.9, worn=1.5); H([(x0, y, .34), (x1, y, .34)], .04, .05, 'd2', tint=.75, caps=(False, False)); H([(x0, y - .13, .055), (x1, y - .13, .055)], .16, .025, 'd3', tint=.6, caps=(False, False))
    from hub_more import deck as board
    def lean(x, reg, ln, w, ski, s, tilt=7.0, r=0, up=False, dy=0):
        b = board(ln, w, .016, ski); q = to(b, 'enamel', 'window', s, k=60, ang=50, ld=1.0).tint(.16, .16, .18); lo = P3(b.v, b.f, b.uv, sheet='HutProps', ang=50); z = [min(p.z for p in b.v), 0]; sg = -1 if up else 1; lo.t = [[win(reg, clamp(.5 + sg * b.v[i].y / ln * .985), clamp(.5 + b.v[i].x / w * .9)) for i in f] for f in b.f]; lo.c = [[(.47, .47, .47, .5)] * len(f) for f in b.f]; put(lo.rot('X', 90).rot('Y', r).rot('X', -tilt).mv(x, y - .150 + dy, .066 + ln / 2 * math.cos(math.radians(tilt))))
    lean = fine(lean); lean(-3.62, 'ski', 1.76, .085, True, 1, 5, 1); lean(-3.50, 'ski', 1.76, .085, True, 2, 5, -1.5); lean(-3.10, 'board_a', 1.56, .29, False, 3, 7, 2, up=True, dy=.052)
    for i, xx in enumerate((-2.78, -2.60)): at([q.x(Matrix.Translation((0, -.006, -.02)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(180 + 8 * i), 4, 'Z') @ Matrix.Translation((0, .15, -.026))) for q in mitten('felt_red', ('dr', i))], xx, y - .036, 1.405)
    P = sheet(lambda u, v: (-3.92 + .0 + .22 * u + .01 * math.sin(v * 9), y + (.034 if v < .5 else -.034) * (1 if abs(v - .5) > .04 else 0) + .006 * math.sin(u * 9), 1.456 - abs(v - .5) * 1.1), 3, 12); q = to(P, 'nordic', 'window', 9, ang=80); put(q); put(flip(to(P.copy(), 'nordic', 'window', 9, ang=80)))
    # broom and snow shovel by the other post
    put(to(tube([(2.32, -1.70, .02), (2.18, -1.66, 1.35)], .013, 6), 'plank', 'window', 3).tint(1.2)); put(to(sheet(lambda u, v: (2.33 - .02 * v + (u - .5) * (.30 - .16 * v), -1.70 + .03 * math.sin(math.pi * u), .012 + .30 * v), 4, 2, .03), 'fur', 'window', 3, ang=60).tint(.9, .62, .30)) if 0 else E(sheet(lambda u, v: (2.33 - .02 * v + (u - .5) * (.32 - .10 * v), -1.71 - .02 * math.sin(math.pi * u), .012 + .34 * v), 4, 2, .008), (.62, .12, .10), 3)
    CELL[0] = 'Bar'      # window bench with two cushions
    planks((4.62, -1.98, .43), (6.72, -1.98, .43), .44, 3, .045, 'wb', (0, 1, 0), tint=.88, worn=1.4)
    for x in (4.75, 5.67, 6.59): H([(x, -1.98, 0), (x, -1.98, .41)], .05, .38, ('wl', x), up=(0, 1, 0), tint=.62, caps=(False, False))
    H([(4.75, -2.14, .30), (6.59, -2.14, .30)], .03, .18, 'wf', tint=.62, caps=(False, False)); 
    K.leaning([(V(4.95, -1.83, .680), 0, 'plaid', .44, 6, 22), (V(6.40, -1.83, .680), 0, 'nordic', .44, -7, 22)], [p for (c, n), ps in K.G.items() if n in ('HutBoards', 'HutTimber') for p in ps if any(4.3 < v.x < 7.0 and -2.3 < v.y < -1.2 and .3 < v.z < 1.6 for v in p.v)], 'wb', .06)
    folded(5.75, -1.98, .455, 4, 'knit', .42, .30)
@fine
def barrel(x, y):
    """Oak barrel: sixteen staves, each in a wood of its own, hollowed at the joints, four iron hoops drawn over them with their rivets."""
    prof = [(.288, .0), (.306, .055), (.326, .16), (.340, .28), (.346, .42), (.340, .56), (.326, .68), (.306, .80), (.292, .862)]; N = 32; R = rnd('staves'); P = Part([V(x + (r - (.0035 if j % 2 == 0 else 0)) * math.cos(2 * math.pi * j / N), y + (r - (.0035 if j % 2 == 0 else 0)) * math.sin(2 * math.pi * j / N), z) for r, z in prof for j in range(N)]); c = []; t = []; l = [0]
    for a, b in zip(prof, prof[1:]): l.append(l[-1] + math.dist(a, b))
    st = [(R.random(), R.uniform(.04, .80), R.uniform(.62, .95), R.uniform(-.03, .03)) for _ in range(N // 2)]
    for i in range(len(prof) - 1):
        for j in range(N):
            f = [i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j]; u0, v0, T, h = st[j // 2]; P.f.append(f); P.uv.append([(l[q // N], (j + ((q % N) != j)) * .07) for q in f]); t.append([win('plank', u0 + l[q // N] / 2.2, v0 + .075 * (j % 2 + ((q % N) != j))) for q in f]); c.append([(.5 * T * (1 + h) * k, .5 * T * .94 * k, .5 * T * (.86 - h) * k, .5) for q in f for k in ((.62 if q % 2 == 0 else 1.0) * (.80 + .20 * min(1, prof[q // N][1] / .12)),)])
    q = P3(P.v, P.f, P.uv, t, c, 'HutBoards', 1.0, 80); put(q); rz = lambda z: next(lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(prof, prof[1:]) if a[1] <= z <= b[1])
    for z, w in ((.045, .040), (.235, .034), (.615, .034), (.812, .040)):
        I(lathe([(rz(z - w / 2) - .002, z - w / 2), (rz(z - w / 2) + .0042, z - w / 2 + .001), (rz(z + w / 2) + .0042, z + w / 2 - .001), (rz(z + w / 2) - .002, z + w / 2)], 32.0).mv(x, y), z, 1.15, k=2, ang=35); a = 40 + 97 * z
        for d in (-4, 4): I(lathe([(.0062, 0), (.0052, .0030), (0, .0042)], 7.0).rot('Y', 90).rot('Z', a + d).mv(x + (rz(z) + .0040) * math.cos(math.radians(a + d)), y + (rz(z) + .0040) * math.sin(math.radians(a + d)), z), d, 1.5)
def nook():
    CELL[0] = 'Room'; x, y = -6.9, -3.9; barrel(x, y)
    put(to(lathe([(.30, .862), (.36, .872)], 20).mv(x, y), 'plank', 'window', 1, ld=.3).tint(.4)); K.roundtop(x, y, .872, .053, .385, 6, 'bt', 24)
    stool(-6.18, -4.42, 'n1', .60, 'felt_red'); stool(-7.55, -4.35, 'n2', .60); plate(x - .10, y + .10, .926, .115, (.62, .72, .84)); pretzel(x - .10, y + .10, .940, 200); at(W.mug(WHITE, True), x + .15, y - .10, .925, 300); at(W.mug(NAVY, True, inner=WHITE), x - .17, y - .15, .925, 100); lantern(x + .10, y + .17, .926, .8)
    # playing cards left in the middle of a round
    R = rnd('cards'); [pic([Vector(p) for p in card(x + .02 + R.uniform(-.05, .05), y - .22 + R.uniform(-.03, .03), .9265 + i * .0012, R.uniform(-60, 60))], 'white', ld=2) for i in range(4)]
    # window two: same curtains and latch as in the corner
    old = K.WC, K.add; K.WC = WIN[1]; K.add = lambda c, p, name=None: old[1]('Room', p, name); K.curtains(); K.WC, K.add = old; jukebox()
def card(x, y, z, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x + u * c - v * s, y + u * s + v * c, z) for u, v in ((-.029, -.044), (.029, -.044), (.029, .044), (-.029, .044))]
JB = dict(x=-8.93, y=-2.66, z=.93)
JBX = (-.20, 0, .20)       # next, quieter, louder, from left to right
def jb_desk(x, s):
    """On the jukebox's desk: x to the right, s up the slope from its front edge; z of the result stands out of the desk."""
    return Matrix.Translation((x, -.70 + .808 * s, .80 + .589 * s)) @ Matrix.Rotation(math.radians(36.1), 4, 'X')
def jukebox():
    """Cream and red lacquer, chrome bands, warm light tubes; the three buttons are toys of their own."""
    CELL[0] = 'Room'; x, y = JB['x'], JB['y']; M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')      # built facing -y
    arch = lambda w, h, n=12: [(w, 0), *[(w * math.cos(math.pi * i / n), h - w + w * math.sin(math.pi * i / n)) for i in range(n + 1)], (-w, 0)]
    def S2(o, y0, y1, b, T, s, z=0, reg='enamel', a=.5, face=True, **k):
        f, sd = solid2d(o if isinstance(o[0], list) else [o], y0, y1, b); (face and put(to(f.mv(0, 0, z).x(M), reg, 'window', s, ang=20, ld=.8, **k).tint(*T, a=a))); put(to(sd.mv(0, 0, z).x(M), reg, 'window', s, ang=35, ld=.8, **k).tint(*T, a=a))
    S2(arch(.43, 1.50, 20), -.42, -.0, .03, (.80, .10, .09), 1, .04, k=80, a=.8); E(bx(.80, .40, .05).mv(0, -.20, 0).x(M), BLK, 1)
    ring = [arch(.385, 1.42, 20), [(a, b + .10) for a, b in arch(.30, 1.30, 20)[::-1]]]; S2(ring, -.450, -.415, .012, (1.05, .96, .80), 2, .06, k=80, a=.8)
    r, hh = .345, 1.40; pts = [(-r, -.452, .20)] + [(-r * math.cos(math.pi * i / 18), -.452, .06 + hh - r + r * math.sin(math.pi * i / 18)) for i in range(19)] + [(r, -.452, .20)]; put(to(tube(pts, .015, 5.0).x(M), 'bulb', 'window', 1, ang=80).tint(1.0, .72, .42), 'Bulbs', 'All')
    # window: sun rays lit from behind, record with real grooves and a printed label, tone arm
    o = arch(.285, .46, 20); n = len(o); o = [(a, b + .985) for a, b in o]; cz = 1.20; c = V(0, -.424, cz)
    for k in (0, 1):
        P = Part()
        for i in range(n):
            if (i // 2) % 2 == k: a, b = o[i], o[(i + 1) % n]; m = len(P.v); P.v += [c, V(a[0], -.424, a[1]), V(b[0], -.424, b[1])]; P.f.append([m, m + 1, m + 2]); P.uv.append([(0, cz), a, b])
        put(to(P.x(M), 'bulb', 'window', 2 + k, ang=5, k=9).tint(*((.80, .50, .16), (.62, .20, .08))[k]), 'Bulbs', 'All')
    def disc(prof, sides, reg, y, fn, T, a, ang=30):
        P = lathe(prof, sides); q = P3(P.v, P.f, P.uv, sheet=SH.R[reg]['sheet'], ang=ang, ld=1.2); q.t = [[win(reg, *fn(P.v[i], i)) for i in f] for f in P.f]; q.c = [[(T, T, T, a)] * len(f) for f in P.f]; put(q.x(M @ Matrix.Translation((0, y, cz)) @ Matrix.Rotation(math.radians(90), 4, 'X')))
    disc([(.17, 0), (.17, .006), (.058, .007)], 36.0, 'groove', -.430, lambda p, i: (.5 + .4 * math.sin(i), clamp((math.hypot(p.x, p.y) - .058) / .112)), .75, .8); disc([(.060, .0076), (0, .0076)], 24.0, 'vlabel', -.430, lambda p, i: (.5 + p.x / .122, .5 + p.y / .122), .5, .5)
    I(tube([(.225, -.436, 1.315), (.205, -.448, 1.22), (.150, -.449, 1.125), (.118, -.446, 1.098)], .0055, 5.0).x(M), 1, 1.2, reg='metal'); I(lathe([(.026, 0), (.024, .018), (0, .020)], 12.0).rot('X', 90).mv(.225, -.424, 1.315).x(M), 1, 1.1, reg='metal'); I(rbox(.022, .012, .036, .003).mv(.112, -.446, 1.072).x(M), 2, .9)
    # a desk that leans towards whoever stands or sits in front, with room for a whole hand; the three buttons on it are pressed, so they are in the game (tools/hub_play.py)
    desk = [(-.42, .70), (-.655, .735), (-.70, .765), (-.70, .800), (-.46, .975), (-.42, .975)]; f, sd = solid2d([[(a, b) for a, b in desk[::-1]]], -.33, .33, .010, back=True)
    for q in (f, sd): put(to(q.rot('Z', 90).x(M), 'enamel', 'window', 2, k=80, ang=25, ld=1.1).tint(1.05, .96, .80, a=.8))
    for s in (-1, 1): I(tube([(s * .333, a, b) for a, b in ((-.655, .735), (-.70, .765), (-.70, .800), (-.46, .975))], .007, 4).x(M), 3, 1.15, reg='metal', ld=.6)
    I(tube([(-.333, -.703, .800), (.333, -.703, .800)], .009, 5).x(M), 4, 1.15, reg='metal')
    for i, x0 in enumerate(JBX): I(lathe([(.078, 0), (.078, .006), (.073, .011), (.0655, .011), (.0655, -.002)], 20).x(M @ jb_desk(x0, .095)), i, 1.1, reg='brass'); q = M @ jb_desk(x0, .222); j = (0, 2, 1)[i]; pic([q @ V(a, b, .0015) for a, b in ((-.080, -.040), (.080, -.040), (.080, .040), (-.080, .040))], 'song', (.01, (2 - j) / 3 + .01, .99, (3 - j) / 3 - .01), a=.3, ld=2)
    # the board over it names the song: the words come from the page
    bx_, bz = x - .061, 1.80; put(to(rbox(.030, .98, .32, .008).mv(bx_, y, bz - .16), 'plank', 'window', 7, k=1).tint(.55, .50, .46, a=.4)); E(quad([(bx_ + .0165, y - .455, bz - .125), (bx_ + .0165, y + .455, bz - .125), (bx_ + .0165, y + .455, bz + .125), (bx_ + .0165, y - .455, bz + .125)]), (.045, .05, .06), 1, .3)
    for s in (-1, 1): H([(bx_ + .018, y - .49, bz + s * .143), (bx_ + .018, y + .49, bz + s * .143)], .036, .036, ('jt', s), tint=1.1, wane=(.004, .008)); H([(bx_ + .018, y + s * .473, bz - .126), (bx_ + .018, y + s * .473, bz + .126)], .036, .034, ('ju', s), tint=1.1, up=(0, 1, 0), wane=(.004, .008))
    # speaker cloth behind bars, name plate
    f, _ = solid2d([[(.28, 0), (.28, .52), (-.28, .52), (-.28, 0)]], -.425, -.42, 0); put(to(f.mv(0, 0, .20).x(M), 'tweed', 'window', 5, ang=5).tint(.75, .62, .42))
    for i in range(5): I(bx(.018, .02, .52).mv(-.22 + .11 * i, -.436, .20).x(M), i, 1.15, reg='metal')
    for z in (.175,): I(rbox(.62, .03, .03, .008).mv(0, -.437, z).x(M), 1, 1.15, reg='metal')
    pic([M @ V(a, -.4495, b) for a, b in ((-.135, .40), (.135, .40), (.135, .525), (-.135, .525))], 'name', a=.75, ld=1.5)
def coarse(fn, k=.74):
    """Small things on shelves and walls, seen from a metre or more, are a little less round."""
    def w(): q = DET[0]; DET[0] = q * k if q < 1 else q; fn(); DET[0] = q
    w.__name__ = fn.__name__; return w
backbar = coarse(backbar)
ALL = (bar, longtable, mountain, chandelier, rugs, coarse(boards), walls, coarse(rightwall), coarse(gearwall), frontside, nook)
