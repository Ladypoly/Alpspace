"""The rest of the hut's inside: bar, long table, mountain table, boards, gear wall, nook, coats, jukebox. Used by hub_hut.py.
Cell 'Room' is the left and middle of the room, 'Bar' its right side; both share one lightmap square."""
import math
import numpy as np
import hub_corner as K, hub_layout as L, hub_sheets as SH
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_corner import add, pillow, soft_piece, plain, quad, WC, WIN, WZ0, WZ1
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
def ell(P, sx, sy): return P.sc(sx, sy, 1)
def bottle(x, y, z, h, r, T, s, label=None, a=.5):
    E(lathe([(r, 0), (r, h * .56), (r * .42, h * .74), (r * .36, h * .97)], 6.0).mv(x, y, z), T, s, a, ang=50); I(lathe([(r * .42, h * .95), (r * .40, h * 1.04), (0, h * 1.05)], 5).mv(x, y, z), s, .9, reg='brass', a=.9)
    if label is not None: wrap(x, y, z + h * .14, r * 1.02, r * 1.2, label, 120)
def wrap(x, y, z, r, h, label, arc=90, face=180, n=2):
    """Paper label round a jar, looking towards -x. Its folds lie on the jar's own edges."""
    r = max(r, r / 1.02 + .0025); q = P3(sheet='HutProps', ang=60); c0, r0 = label % 4 / 4, .5 - (label // 4) * .5
    for i in range(n + 1): a = math.radians(face - arc / 2 + arc * i / n); q.v += [V(x + r * math.cos(a), y + r * math.sin(a), z), V(x + r * math.cos(a), y + r * math.sin(a), z + h)]
    for i in range(n): u0, u1 = c0 + .003 + .244 * i / n, c0 + .003 + .244 * (i + 1) / n; q.f.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1]); l = math.radians(arc) * r; q.uv.append([(l * i / n, 0), (l * (i + 1) / n, 0), (l * (i + 1) / n, h), (l * i / n, h)]); q.t.append([win('labels', u0, r0 + .01), win('labels', u1, r0 + .01), win('labels', u1, r0 + .49), win('labels', u0, r0 + .49)]); q.c.append([(.5, .5, .5, .5)] * 4)
    put(q)
def jar(x, y, z, h, r, T, s, label=None, lid='brass'):
    E(lathe([(r, 0), (r, h * .84), (r * .86, h * .92)], 8.0).mv(x, y, z), T, s, ang=50, ld=1.5); I(lathe([(r * .92, h * .90), (r * .92, h), (0, h * 1.02)], 7).mv(x, y, z), s, 1.0, reg=lid, a=.95 if lid == 'brass' else .5)
    if label is not None: wrap(x, y, z + (h * .84 - min(h * .6, r * .95)) / 2, r * 1.02, min(h * .6, r * .95), label)
def mug(M, T, cocoa=False, n=10):
    P = [to(lathe([(.034, 0), (.041, .008), (.0445, .088), (.0455, .092), (.0400, .092), (.0385, .02), (0, .02)] if not cocoa else [(.034, 0), (.041, .008), (.0445, .088), (.0455, .092), (.0400, .092), (.0393, .066)], n), 'enamel', 'window', 3, k=200, ang=50, ld=1.4).tint(*T), to(tube(smooth_path([(.042, 0, .076), (.072, 0, .078), (.077, 0, .046), (.042, 0, .022)], 5), .0055, 4, (False, False), up=(0, 1, 0)), 'enamel', 'window', 4, k=200, ld=1.4).tint(*T)]
    if cocoa: P.append(to(lathe([(.0397, .066), (0, .066)], n), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8))
    return [q.x(M) for q in P]
def place(x, y, z, a=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
def plate(x, y, z, r=.10, T=WHITE): E(lathe([(r * .55, 0), (r, .014), (r * .97, .018), (r * .58, .006), (0, .006)], 14.0).mv(x, y, z), T, 2)
def stool(x, y, s, h=.66, pad=None):
    R = rnd(('st', s).__repr__()); a0 = R.uniform(0, 90)
    top = lathe([(0, h - .044), (.150, h - .045), (.175, h - .036), (.178, h - .010), (.165, h), (0, h - .006)], 12, .015, s).mv(x, y); q = P3(top.v, top.f, top.uv, sheet='HutTimber', ang=40, ld=1); q.t = [[win('end_log', .5 + (top.v[i].x - x) / .39, .5 + (top.v[i].y - y) / .39) for i in f] for f in top.f]; T = R.uniform(.42, .56); q.c = [[(T, T * .95, T * .88, .7)] * len(f) for f in top.f]; put(q)
    for k in range(3): a = math.radians(a0 + 120 * k); d = V(math.cos(a), math.sin(a), 0); put(roundlog(V(x, y, -.004) + d * .205, V(x, y, h - .03) + d * .095, .021, 'log_b', (s, k), 5, 9, ld=.8, wob=.05, tint=.72))
    ring = [V(x, y, .20) + V(math.cos(math.radians(a0 + 120 * k)), math.sin(math.radians(a0 + 120 * k)), 0) * .172 for k in range(3)]; [I(tube([ring[k], ring[(k + 1) % 3]], .009, 4, (False, False)), k, 1.2) for k in range(3)]
    if pad: P = lathe([(.140, h - .004), (.168, h + .018), (.150, h + .042), (.080, h + .048), (0, h + .040)], 14, .03, s).mv(x, y); put(to(P, pad, 'window', s, ang=80, ld=1.1).tint(.95))
def lamp(x, y, z, top, T, s, r=.17):
    """Enamelled pendant on a cloth cable."""
    E(lathe([(r, 0), (r * 1.02, .008), (r * .80, .075), (r * .34, .135), (r * .22, .150)], 16).mv(x, y, z), T, s, ang=60); q = lathe([(r * .30, .135), (r * .985, .004)], 16).mv(x, y, z); E(q, (1.0, .95, .84), s, ang=60); I(lathe([(.040, .146), (.036, .20), (.012, .215)], 8).mv(x, y, z), s, 1.0, reg='brass'); I(tube([(x, y, z + .21), (x, y, top)], .005, 3, (False, False), up=(0, 1, 0)), s, .4, a=.3)
    put(to(lathe([(0, -.012), (.030, .010), (.034, .042), (.018, .10)], 8).mv(x, y, z + .01), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs', 'All'); I(lathe([(.019, .100), (.021, .106), (.021, .138), (.039, .150)], 7).mv(x, y, z), s, 1.0, reg='brass')      # the bulb's holder, up to the shade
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
    E(lathe([(.05, 0), (.095, .05), (.10, .085), (.093, .085), (.085, .05), (0, .03)], 12).mv(6.02, -12.18, .95), NAVY, 5);
    for i, (a, r_, z_) in enumerate(((0, 0, .052), (10, .052, .060), (75, .050, .064), (140, .054, .060), (205, .050, .066), (270, .053, .060), (330, .050, .064), (40, .020, .092), (200, .024, .090))): put(to(lathe([(.016, -.018), (.0195, -.012), (.0195, .012), (.016, .018), (0, .0185)], 9).rot('X', 25 + 50 * (i % 3)).rot('Z', a), 'enamel', 'window', i, k=80, ang=70, ld=.5).tint(1.22, 1.17, 1.10, a=.15).mv(6.02 + r_ * math.cos(math.radians(a)), -12.18 + r_ * math.sin(math.radians(a)), .95 + z_))      # marshmallows for the cocoa
    jar(6.22, -11.62, .95, .20, .062, (.55, .30, .14), 6, 2); [E(tube([(6.16 + .015 * i, -12.98 + .05 * i, .95), (6.16 + .015 * i, -12.98 + .05 * i, 1.0)], .004, 3), (.7, .7, .7), 1) for i in ()]
    M = place(5.86, -11.32, .951, 160); [put(q) for q in mug(M, GREEN, True)]
    folded(6.17, -10.92, .951, 12, 'plaid')
    backbar(); CELL[0] = 'Bar'
    for i, y in enumerate((-12.9, -11.1, -9.3)): lamp(7.6, y, 2.62, K.ry(7.6) + .02, (RED, (.20, .30, .36), RED)[i] if 0 else (.16, .24, .22), f'pl{i}')
def pretzel(x, y, z, a, k=1.0):
    p = [(-.02, -.045), (.045, -.02), (.065, .03), (.035, .055), (0, .02), (-.03, -.02), (-.045, -.06)]; q = [(.02, -.045), (-.045, -.02), (-.062, .022)]      # one arm is bitten off
    for pts, h, sd in ((p, .012, 1), (q, .026, 2)): put(to(tube([(u * 1.25, v * 1.25, h + .012 * math.sin(3 * i / 4)) for i, (u, v) in enumerate([(w.x, w.y) for w in smooth_path([(*c, 0) for c in pts], 11 if sd == 1 else 6)])], lambda t: .013 * (.62 + .5 * math.sin(math.pi * min(1, t + .15))), 7), 'bark', 'window', sd, k=2.5, ld=1.4, ang=70).tint(1.9, 1.05, .55, a=.7).rot('Z', a).mv(x, y, z))
def strudel(x, y, z): put(to(rbox(.13, .06, .040, .012, 3, .003), 'bark', 'window', 4, k=2, ld=1.3).tint(2.4, 1.6, .9, a=.3).rot('Z', 25).mv(x, y, z)); E(rbox(.045, .05, .018, .008).rot('Z', 10).mv(x + .05, y - .05, z), WHITE, 1)
def folded(x, y, z, a, reg, w=.26, d=.18, n=3):
    for i in range(n): q = to(rbox(w - .012 * i, d - .008 * i, .016, .006, i, .002) if i == n - 1 else bx(w - .012 * i, d - .008 * i, .016), reg, 'window', (x, i), ld=1.1, ang=60).tint(.95); put(q.rot('Z', a + i * 3).mv(x, y, z + i * .015))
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
    radio(X - .01, -11.22, 1.288); [E(lathe([(.033, 0), (.034, .07), (.030, .078), (0, .078)], 8).mv(X + .02 * (i % 2), -10.86 + i * .085, 1.288), ((.75, .16, .12), (.90, .62, .18), (.16, .34, .30), (.86, .80, .66), (.20, .26, .42))[i], i, ang=30) for i in range(5)]
    # right end: jars with labels
    for i, (yy, h, r, T, lb) in enumerate(((-10.12, .22, .070, (.36, .18, .09), 0), (-9.93, .22, .070, (.93, .60, .14), 1), (-9.72, .17, .058, (.60, .32, .16), 2), (-9.56, .19, .060, (.34, .42, .22), 3), (-9.34, .24, .074, (.93, .92, .90), 7), (-9.12, .20, .064, (.20, .11, .07), 6), (-8.86, .16, .056, (.72, .22, .12), None))): jar(X, yy, 1.288, h, r, T, f'ja{i}', lb, 'brass' if i % 3 else 'iron')
    # shelf 2: cups hanging under it, plates standing, bowls, books, an old camera
    for i in range(7): yy = y0 + .17 + i * .165; [put(q) for q in mug(place(X - .02, yy, 1.658 + (0 if i % 3 else 0), 95 + 23 * i), (WHITE, RED, WHITE, NAVY, (.82, .72, .52), WHITE, GREEN)[i], n=8)] if i not in (3,) else None
    for i in range(5): E(lathe([(.02, .010), (.085, .004), (.125, .018), (.120, .024), (.08, .012), (0, .012)], 12.0).rot('Y', -74).mv(X + .075 - .001 * i, -11.80 + i * .062 + .0, 1.785), (WHITE, WHITE, (.62, .72, .84), WHITE, WHITE)[i], i, ang=50) if i % 2 == 0 else None
    for i in range(3): E(lathe([(.045, 0), (.085 - .003 * i, .05), (.081, .05), (.04, .012), (0, .012)], 10).mv(X, -11.36, 1.658 + i * .020), ((.76, .42, .22), WHITE, (.76, .42, .22))[i], i, ang=50)
    books(X + .01, -11.12, 1.658, 6, 'bk1'); pot(X, -10.52, 1.658, .092, .13); books(X + .01, -10.18, 1.658, 5, 'bk2', lean=True)
    sled = place(X, -9.62, 1.658); E(lathe([(.052, 0), (.060, .02), (.060, .15), (.050, .165), (0, .17)], 8.0).mv(X, -9.60, 1.658), (.88, .84, .74), 9); wrap(X, -9.60, 1.71, .0615, .058, 7); clock(X - .02, -9.22, 1.658); jar(X, -8.92, 1.658, .15, .055, (.45, .26, .12), 'jx', 0, 'iron')
    # shelf 3: baskets, a trophy cup nobody claims, jugs, tins
    basket(X, y0 + .34, 2.008, .13, .17, 'ba1'); basket(X, y0 + .66, 2.008, .11, .13, 'ba2'); [jug(X, yy, 2.008, h, T, i) for i, (yy, h, T) in enumerate(((-12.28, .24, (.62, .66, .70)), (-11.74, .20, (.80, .46, .26)), (-11.50, .27, (.86, .82, .74))))]; cupT(X, -11.05, 2.008, .8, 'brass'); crate(X, -10.68, 2.008, .20, .34, .17, 3, 'cs'); E(lathe([(.09, 0), (.10, .02), (.10, .17), (.092, .185), (0, .19)], 12.0).mv(X, -10.02, 2.008), RED, 3); wrap(X, -10.02, 2.045, .102, .105, 6, 120, 180, 4); lantern(X, -9.62, 2.008); folded(X, -9.18, 2.008, 90, 'nordic', .30, .19); folded(X, -9.18, 2.055, 88, 'felt', .28, .18, 2)
    # on top and on the counter
    planter(X, -12.9, 2.38, 'p1'); skisbox(X, -11.2, 2.38); planter(X, -9.3, 2.38, 'p2'); c = .912
    crock(x - .06, -13.18, c); scale(x - .04, -12.62, c); planks((x - .02, -11.82, c + .013), (x - .02, -11.34, c + .013), .27, 1, .024, 'cb', (1, 0, 0), tint=1.05); bread(x - .02, -11.56, c + .026); pot(x + .0, -10.90, c, .12, .15); jar(x + .04, -10.42, c, .28, .085, (.93, .91, .86), 'jc', 7); jar(x + .05, -10.20, c, .22, .075, (.32, .17, .09), 'jd', 0); toaster(x - .02, -9.62, c); [E(lathe([(.045, 0), (.052, .02), (.052, .10), (.046, .11), (0, .11)], 9).mv(x + .06, -9.16 + i * .13, c), (.86, .82, .74) if i else (.24, .34, .46), i) for i in range(3)]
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
def pot(x, y, z, r, h): I(lathe([(r * .9, 0), (r, .012), (r, h - .008), (r * 1.05, h), (r * .97, h), (r * .95, .02), (0, .02)], 14.0).mv(x, y, z), x, COP, reg='metal', a=.94); [I(tube(smooth_path([(x, y + s * r, z + h * .72), (x, y + s * (r + .04), z + h * .78), (x - .05, y + s * (r + .035), z + h * .78), (x - .055, y + s * r * .85, z + h * .72)], 5), .006, 4), 1, 1.1, reg='brass') for s in (-1, 1)]
def books(x, y, z, n, s, lean=False):
    R = rnd(s); yy = y
    for i in range(n):
        w, h, d = R.uniform(.018, .042), R.uniform(.18, .25), R.uniform(.13, .17); T = R.choice(((.62, .16, .13), (.16, .22, .40), (.80, .72, .56), (.18, .32, .24), (.36, .20, .12), (.86, .60, .22))); M = bx(d, w - .002, h); q = to(M, 'felt', 'window', (s, i), ld=.9, k=1).tint(*(t * 1.6 for t in T), a=.3) if 0 else to(M, 'enamel', 'window', (s, i), k=8, ld=.9).tint(*T, a=.18); a = (11 if lean and i == n - 1 else 0); put(q.rot('X', a).mv(x, yy + w / 2 + (.02 if a else 0), z + (.003 if a else 0))); yy += w
def radio(x, y, z):
    put(to(rbox(.13, .34, .20, .02), 'plank', 'window', 11, ld=1).tint(.62).mv(x, y, z)); q = quad([(x - .067, y + .06, z + .03), (x - .067, y - .14, z + .03), (x - .067, y - .14, z + .17), (x - .067, y + .06, z + .17)]); put(to(q, 'tweed', 'window', 2, ld=1).tint(1.0)); E(rbox(.008, .085, .05, .003).mv(x - .066, y + .115, z + .115), (1.0, .90, .62), 1); [I(lathe([(.016, 0), (.014, .016), (0, .018)], 8).rot('Y', -90).mv(x - .065, y + .115 + s * .022, z + .065), 1, 1.2, reg='brass') for s in (-1, 1)]
def clock(x, y, z): I(lathe([(.075, 0), (.078, .01), (.078, .05), (.070, .055)], 14).rot('Y', -90).mv(x + .03, y, z + .10), 1, 1.0, reg='brass'); E(lathe([(.071, .050), (0, .050)], 14).rot('Y', -90).mv(x + .03, y, z + .10), WHITE, 1); [E(bx(.002, w, l).mv(0, 0, 0).rot('X', a).mv(x - .022, y, z + .10), BLK, 1) for a, l, w in ((60, .036, .006), (-120, .056, .004))]; [I(tube([(x + .005, y + s * .045, z + .035), (x + .005, y + s * .06, z)], .006, 4), 1, 1.0, reg='brass') for s in (-1, 1)]
def basket(x, y, z, rx, ry_, s): put(to(ell(lathe([(.80, 0), (.95, .05), (1.0, .13), (1.05, .15), (.97, .15), (.90, .04), (0, .03)], 14), rx, ry_), 'tweed', 'window', s, ld=1, k=1.0).tint(1.5, 1.05, .62).mv(x, y, z))
def jug(x, y, z, h, T, s): E(lathe([(h * .26, 0), (h * .33, h * .12), (h * .34, h * .4), (h * .20, h * .75), (h * .24, h), (h * .20, h), (h * .15, h * .7)], 10).mv(x, y, z), T, s, ang=60); E(tube(smooth_path([(x - .0, y + h * .20, z + h * .88), (x, y + h * .48, z + h * .8), (x, y + h * .46, z + h * .45), (x, y + h * .32, z + h * .32)], 6), .009, 5, (False, False)), T, s)
def cupT(x, y, z, k=1.0, reg='brass', T=1.0, cell=None):
    q = [lathe([(.062, 0), (.060, .020), (.018, .045), (.014, .090), (.062, .14), (.082, .245), (.074, .243), (0, .14)], 12)] + [tube(smooth_path([(0, s * .078, .225), (0, s * .125, .235), (0, s * .118, .165), (0, s * .062, .145)], 6), .0065, 4, (False, False)) for s in (-1, 1)]; [I(p.sc(k).mv(x, y, z), i, T, reg=reg, a=.98, ang=50, cell=cell) for i, p in enumerate(q)]
def lantern(x, y, z, s=1.0, glow=True, lite=False):
    k = lambda P: P.sc(s).mv(x, y, z); I(k(bx(.13, .13, .02)), 1, 1.0); I(k(lathe([(.080, .212), (.034, .262), (0, .27)], 4).rot('Z', 45)), 3, 1.0, ang=20); I(k(bx(.12, .12, .012).mv(0, 0, .20)), 2, 1.0)
    for a in (-1, 1):
        for b in (-1, 1): I(k(tube([(a * .055, b * .055, .015), (a * .055, b * .055, .205)], .007, 3, (False, False), up=(0, 1, 0))), 4, 1.0)
    if not lite: I(k(tube([(0, .032 * math.cos(t), .295 + .032 * math.sin(t)) for t in [2 * math.pi * j / 6 for j in range(6)]], .0035, 3, closed=True, up=(1, 0, 0))), 5)
    E(k(lathe([(.024, .02), (.024, .105), (0, .108)], 6)), (1.15, 1.08, .92), 5)
    if glow: put(to(k(lathe([(0, .108), (.007, .118), (.006, .132), (0, .152)], 5)), 'bulb', 'window', 1), 'Bulbs', 'All')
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
def crock(x, y, z):
    E(lathe([(.060, 0), (.066, .02), (.066, .15), (.060, .155), (.056, .10), (0, .10)], 10).mv(x, y, z), (.66, .52, .40), 1)
    for i, (a, b, l) in enumerate(((.02, .015, .15), (-.02, .02, .17), (.0, -.025, .13), (.03, -.01, .16))): p = V(x + a, y + b, z + .09); q = p + V(a * 1.6, b * 1.6, l); put(to(tube([p, q], .006, 4), 'plank', 'window', i, ld=.8).tint(1.2)); put(to(ell(lathe([(0, -.005), (.022, .012), (.024, .035), (0, .06)], 6), 1, .35).mv(*q), 'plank', 'window', i, ld=.8).tint(1.2))
def scale(x, y, z): I(rbox(.16, .26, .05, .01).mv(x, y, z), 1, .9); E(lathe([(.075, 0), (.08, .01), (.08, .03), (0, .03)], 14).rot('Y', -90).mv(x - .02, y, z + .16), WHITE, 1); I(tube([(x, y, z + .05), (x, y, z + .25)], .018, 6, up=(0, 1, 0)), 1, .9); I(lathe([(.02, .25), (.13, .285), (.135, .29), (.02, .262), (0, .262)], 14).mv(x, y, z), 2, 1.0, reg='brass')
def bread(x, y, z): put(to(ell(lathe([(.72, 0), (1.0, .03), (.95, .07), (.6, .105), (0, .115)], 10, .03, 2), .075, .14).rot('Z', 8), 'bark', 'window', 3, k=2, ld=1.1, ang=70).tint(2.3, 1.35, .72, a=.2).mv(x, y, z)); I(sheet(lambda u, v: ((u - .5) * .03, v * .20, .002 + .001 * u), 1, 1, .0015).rot('Z', -30).mv(x - .10, y + .05, z), 1, 1.8); put(to(rbox(.022, .11, .018, .005), 'plank', 'window', 4).tint(.4).rot('Z', -30).mv(x - .075, y - .0, z))
def toaster(x, y, z): E(rbox(.17, .30, .19, .03).mv(x, y, z + .012), (.80, .13, .10), 1, k=100); I(rbox(.175, .305, .02, .006).mv(x, y, z), 1, 1.0); [E(bx(.03, .22, .004).mv(x + s * .04, y, z + .2015), BLK, 1) for s in (-1, 1)]; put(to(rbox(.018, .11, .06, .004).mv(x - .04, y + .03, z + .175), 'bark', 'window', 7, k=2).tint(2.2, 1.35, .7, a=.2)); I(rbox(.02, .035, .014, .003).mv(x - .09, y + .10, z + .14), 1, 1.0)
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
    wallpic((-.52, -14.574, z0 + .77), (0, 1, 0), .30, .195, 'photo2', 'ph2', b=.022); goggles(.05, yb + .03, z0 + .60, 180); E(lathe([(.10, 0), (.105, .008), (.10, .016), (0, .016)], 14).rot('X', -78).mv(.52, yb - .03, z0 + .682), (.70, .16, .12), 1); star(.52, yb - .006, z0 + .687, .062)
def star(x, y, z, r):
    f, b = solid2d([[(r * (1 if i % 2 == 0 else .45) * math.cos(math.radians(90 + 36 * i)), r * (1 if i % 2 == 0 else .45) * math.sin(math.radians(90 + 36 * i))) for i in range(10)]], 0, .012, .003); I((f + b).x(S180).mv(x, y, z), 1, 1.0, reg='brass', ang=20)
def snowman_fig(x, y, z): [E(lathe([(r * .7, 0), (r, r * .7), (r * .75, r * 1.5), (0, r * 1.85)], 9).mv(x, y, z + q), (1.1, 1.12, 1.16), 1, .4, ang=80) for r, q in ((.048, 0), (.034, .078), (.024, .134))]; E(lathe([(.030, .168), (.030, .172), (.018, .173), (.018, .20), (0, .20)], 8).mv(x, y, z), BLK, 1)
def goggles(x, y, z, a, T=(.95, .50, .12)):
    k = lambda P: P.rot('Z', a).mv(x, y, z); E(k(lathe([(.090, .0), (.098, .012), (.098, .066), (.088, .078)], 10, arc=(200, 340)).sc(1, .8, 1)), BLK, 1); E(k(lathe([(.099, .014), (.106, .024), (.106, .056), (.099, .064)], 10, arc=(206, 334)).sc(1, .8, 1)), T, 1, k=200); q = lathe([(.088, .020), (.090, .056)], 10, arc=(-15, 195)).sc(1, .8, 1); put(to(k(q), 'felt_red', 'window', 1, ang=80)); 
def helmet(x, y, z, a, T, gT=(.95, .50, .12), s=1):
    k = lambda P: P.sc(1.0, 1.18, 1).rot('Z', a).mv(x, y, z); E(k(lathe([(.122, 0), (.130, .10), (.110, .165), (.066, .205), (0, .218)], 12)), T, s, ang=65, k=80); E(k(lathe([(.112, .004), (.118, 0)], 12)), BLK, 1); q = lathe([(.133, .074), (.133, .108)], 12, arc=(-20, 200)); put(to(k(q), 'felt_red', 'window', 1, ang=80).tint(.5)); E(k(lathe([(.128, .050), (.140, .052), (.140, .132), (.128, .134)], 8, arc=(215, 325))), BLK, 1); E(k(lathe([(.1405, .058), (.146, .070), (.146, .114), (.1405, .126)], 8, arc=(220, 320))), gT, 1, k=200)
    [I(k(bx(.10, .012, .008).mv(0, -.02 + i * .05, .213 - .012 * i * i)), i, .5, a=.3) for i in ()]
def walls():
    CELL[0] = 'Bar'; wallpic((4.62, -14.637, 1.80), (0, 1, 0), .68, .915, 'poster4', 'lift'); wallpic((7.42, -14.605, 1.78), (0, 1, 0), 1.24, .795, 'menu', 'menu', b=.05, tint=.78)
    for i, (x, z, w) in enumerate(((5.38, 2.02, .36), (5.84, 1.96, .33), (5.42, 1.62, .33), (5.88, 1.55, .38))): wallpic((x, -14.585 - (.014, .014, .020, .034)[i], z), (0, 1, 0), w, w * .652, f'photo{i}', f'ph{i}', b=.024, tint=(.4, .9, .7, .5)[i])
    CELL[0] = 'Room'; pic([(-8.955 + .012, -2.12, 1.32), (-8.955 + .012, -2.12, 1.32), (0, 0, 0), (0, 0, 0)], 'map') if 0 else None
    wallpic((-8.99, -7.62, 2.72), (1, 0, 0), .98, .14, 'white', 'sg', b=.03, frame=False, d=.0) if 0 else None
# -------------------------------------------------------------------------------------------------------------- right wall
def coat(y, reg, s, z=1.72, w=.44, h=.78, sleeves=True, T=1.0):
    """A jacket on its hook: shoulders narrow at the collar, folds falling from them, empty sleeves."""
    o = rnd(s).uniform(0, 40); x = 8.93
    def f(u, v):
        a = lerp(-1, 1, u); sh = min(1, .30 + 1.7 * v ** .7) if v < .28 else 1; ww = w / 2 * sh * (1 + .10 * v); fold = .020 * v ** .6 * math.sin(a * 9 + 1.2 * nz((v * 2, o, 0), 1) + o) + .016 * nz((a * 2, v * 3, o), 1); d = (.055 + .075 * math.sin(math.pi * min(1, v * 1.2 + .1))) * math.sqrt(max(0, 1 - a * a * .96)); return (x - .012 - d - fold * (1 - a * a), y + a * ww, z - h * v + .02 * abs(a) * (v > .95))
    P = sheet(f, 11, 5); n = (P.v[P.f[40][1]] - P.v[P.f[40][0]]).cross(P.v[P.f[40][3]] - P.v[P.f[40][0]])
    if n.x > 0: P = sheet(f, 11, 5, flip=True)
    C = cavity(P.v, P.f); q = to(P, reg, 'window', s, ang=80, ld=1.0); q.c = [[(clamp(.5 * T * (1 + 2.4 * C[i])),) * 3 + (.5,) for i in fc] for fc in q.f]; q.keep = True; put(q)
    if sleeves:
        for sg in (-1, 1): p = smooth_path([(x - .05, y + sg * w * .42, z - .13), (x - .09, y + sg * w * .56, z - .30), (x - .075, y + sg * w * .60, z - .52), (x - .085, y + sg * w * .56, z - .66)], 6); put(to(tube(p, lambda t: .062 - .016 * t, 8), reg, 'window', (s, sg), ang=70).tint(T * .92))
    k = to(sheet(lambda u, v: (x - .020 - .095 * math.sin(math.pi * u) * (1 + .5 * v), y + lerp(-.10, .10, u) * (1 + .5 * v), z + .050 - .15 * v), 5, 2), reg, 'window', (s, 'h'), ang=80); m = k.v[k.f[9][1]] - k.v[k.f[9][0]]; (m.cross(k.v[k.f[9][2]] - k.v[k.f[9][0]]).x > 0) and flip(k); put(k.tint(T * .8))
    I(tube(smooth_path([(8.98, y, z + .07), (8.90, y, z + .05), (8.88, y, z + .09)], 5), .008, 5), 1, 1.0)
def boot(x, y, z, a, T, s, h=.27):
    M = place(x, y, z, a); L_ = [V(0, 0, h), V(0, -.005, h * .7), V(0, .0, h * .42), V(0, .045, .085), V(0, .12, .062), V(0, .185, .050), V(0, .215, .045)]; r = (.062, .058, .056, .058, .050, .044, .026)
    q = sweep(L_, lambda i, t: circ(r[i], 7, .92, 1.0), up=(0, 1, 0) if 0 else (0, .6, 1)); E(q.x(M), T, s, ang=70, k=20); E(bx(.104, .30, .035).mv(0, .075, 0).x(M), BLK, s, .3); [E(bx(.128, .05, .022).mv(0, .012 + .03 * i, h * (.72 - .26 * i)).x(M), (.75, .75, .72), s) for i in range(2)]; E(lathe([(.055, h + .001), (0, h - .03)], 9).x(M), BLK, s)
def rightwall():
    CELL[0] = 'Bar'
    H([(8.985, -8.45, 1.80), (8.985, -7.08, 1.80)], .045, .15, 'hk', tint=.85, worn=1.3); [coat(*a) for a in ((-8.22, 'felt_red', 'c1', 1.76, .42, .74), (-7.78, 'tweed', 'c2', 1.74, .46, .86), (-7.34, 'felt', 'c3', 1.76, .44, .80))]
    # scarf over the last hook, map above
    for k, dx in enumerate((0, .03)): P = sheet(lambda u, v: (8.90 - dx - .012 * math.sin(v * 7 + k), -7.05 + (u - .5) * .15 + .02 * math.sin(v * 5) + k * .03, 1.80 - v * (.72 + .12 * k)), 2, 6); q = to(P, 'nordic', 'window', k, ang=80); n = (q.v[q.f[0][1]] - q.v[q.f[0][0]]).cross(q.v[q.f[0][2]] - q.v[q.f[0][0]]); (n.x > 0) and flip(q); put(q)
    wallpic((9.006, -7.76, 2.42), (-1, 0, 0), 1.02, .717, 'map', 'tm', b=.04, tint=.72)
    planks((8.76, -8.48, .43), (8.76, -7.04, .43), .36, 2, .045, 'cb', (1, 0, 0), tint=.86, worn=1.4); [H([(8.78, y, 0), (8.78, y, .41)], .32, .05, ('cl', y), up=(0, 1, 0), tint=.6, caps=(False, False)) for y in (-8.40, -7.12)]; H([(8.76, -8.40, .13), (8.76, -7.12, .13)], .30, .03, 'cr', tint=.6, caps=(False, False))
    for i, (y, a, T, z) in enumerate(((-8.24, 92, (.20, .22, .26), .146), (-8.08, 86, (.20, .22, .26), .146), (-7.74, 90, (.62, .12, .10), .146), (-7.58, 84, (.62, .12, .10), .146), (-7.34, 97, (.80, .74, .60), .146))): boot(8.79, y, z, a, T, i, .245)
    helmet(8.74, -8.24, .456, 250, (.86, .84, .78)); gloves(8.72, -7.86, .456, 30, 'felt'); 
def gloves(x, y, z, a, reg, k=1.0):
    for i, (dx, dy, b) in enumerate(((0, 0, 0), (.05, .12, 35))): M = place(x + dx, y + dy, z, a + b); P = ell(lathe([(.0, .0), (.55, .004), (1.0, .022), (.8, .042), (0, .052)], 9), .058 * k, .10 * k); put(to(P, reg, 'window', (x, i), ang=80, k=.7).x(M)); put(to(ell(lathe([(.0, .0), (.6, .003), (1.0, .018), (0, .034)], 6), .022 * k, .05 * k).rot('Z', 35).mv(.062 * k, -.01, 0), reg, 'window', (x, i, 1), ang=80, k=.7).x(M)); put(to(tube([(0, -.075 * k, .024), (0, -.15 * k, .026)], lambda t: (.034 + .010 * t) * k, 8).sc(1.25, 1, .62).mv(0, 0, .009), 'knit', 'window', i, ang=60, k=.6).x(M))
def gearwall():
    """Rack for the real gear, which the game hangs in front of it: foot ledge with the label strip, two padded rails, a shelf above."""
    CELL[0] = 'Bar'; y0, y1 = -6.95, -1.98; planks((8.955, y0 + .08, 1.18), (8.955, y1 - .08, 1.18), 1.76, 8, .022, 'gb', (0, 0, 1), up=(1, 0, 0), tint=.40, caps=(False, False), ld=.55, seg=2.6)
    for y in (y0 + .05, -4.245, y1 - .05): Z(8.90, y, 0, 2.32, .16, .10, f'gp{y}', 'beam_a', caps=(False, True), wane=(.010, .028))
    for a, b in ((y0 + .10, -4.295), (-4.195, y1 - .10)): H([(8.83, a, .252), (8.83, b, .252)], .33, .035, ('gl', a), tint=.85, worn=1.45, caps=(False, False)); H([(8.685, a, .20), (8.685, b, .20)], .045, .165, ('gf', a), tint=.72, caps=(False, False)); H([(8.92, a, 1.52), (8.92, b, 1.52)], .045, .09, ('gr', a), tint=.75, caps=(False, False)); H([(8.92, a, .80), (8.92, b, .80)], .045, .09, ('gq', a), tint=.75, caps=(False, False))
    for n, z_, y, s_ in [(g[0], g[1], g[2], g[5]) for g in L.GEAR]:
        for zz in (1.52, .80): I(bx(.012, .20, .06).mv(8.9025, y, zz - .03), 1, 1.0)
        for s in (-1, 1): put(to(tube([(8.90, y + s * .205, 1.545), (8.70, y + s * .205, 1.575)], .013, 6), 'plank', 'window', y, ld=.9).tint(1.1)); I(rbox(.0, .0, .0, .0), 1) if 0 else None
    planks((8.82, y0 - .02, 2.13), (8.82, y1 + .02, 2.13), .34, 2, .04, 'gs', (1, 0, 0), tint=.86, worn=1.4)
    for i, (y, a, T, g) in enumerate(((-6.62, 262, (.86, .84, .78), (.95, .50, .12)), (-6.18, 280, (.62, .10, .09), (.18, .34, .62)), (-5.02, 270, (.13, .19, .34), (.95, .60, .16)), (-3.10, 255, (.12, .13, .14), (.80, .20, .14)))): helmet(8.80, y, 2.152, a, T, g, i)
    goggles(8.80, -5.60, 2.152, 270); crate(8.82, -4.30, 2.152, .26, .50, .20, 2, 'gc', tint=.7); folded(8.83, -2.52, 2.152, 88, 'plaid', .34, .22); gloves(8.80, -3.62, 2.152, 80, 'felt_red'); E(lathe([(.045, 0), (.047, .14), (.030, .165), (0, .17)], 9).mv(8.80, -2.12, 2.152), (.18, .30, .28), 1)
    for i, (y, z) in enumerate(((-6.88, 1.32), (-4.245, 1.62), (-2.05, 1.30))): pic([(8.8185, y + .042, z), (8.8185, y - .042, z), (8.8185, y - .042, z + .105), (8.8185, y + .042, z + .105)], 'sticker', (i / 3, 0, (i + 1) / 3, 1), ld=2)
# ------------------------------------------------------------------------------------------------------ front and left side
def frontside():
    CELL[0] = 'Room'
    # drying rack left of the door: wet skis, a board, gloves on the rail
    x0, x1, y = -3.95, -2.35, -1.98
    for x in (x0, x1): Z(x, y, -.005, 1.52, .07, .07, f'dr{x}', wane=(.006, .014), tint=.78); H([(x, y - .25, .035), (x, y + .22, .035)], .08, .07, ('df', x), tint=.7); H([(x, y - .20, .06), (x, y - .02, .52)], .045, .05, ('ds', x), up=(1, 0, 0), tint=.7, caps=(False, False))
    H([(x0 - .10, y, 1.42), (x1 + .10, y, 1.42)], .05, .06, 'd1', tint=.9, worn=1.5); H([(x0, y, .34), (x1, y, .34)], .04, .05, 'd2', tint=.75, caps=(False, False)); H([(x0, y - .13, .055), (x1, y - .13, .055)], .16, .025, 'd3', tint=.6, caps=(False, False))
    from hub_props import board
    def lean(x, reg, ln, w, ski, s, tilt=7.0, r=0, up=False, dy=0):
        b = board(ln, w, .016, ski); q = to(b, 'enamel', 'window', s, k=60, ang=50, ld=1.0).tint(.16, .16, .18); lo = P3(b.v, b.f, b.uv, sheet='HutProps', ang=50); z = [min(p.z for p in b.v), 0]; sg = -1 if up else 1; lo.t = [[win(reg, clamp(.5 + sg * b.v[i].y / ln * .985), clamp(.5 + b.v[i].x / w * .9)) for i in f] for f in b.f]; lo.c = [[(.47, .47, .47, .5)] * len(f) for f in b.f]; put(lo.rot('X', 90).rot('Y', r).rot('X', -tilt).mv(x, y - .150 + dy, .066 + ln / 2 * math.cos(math.radians(tilt))))
    lean(-3.62, 'ski', 1.76, .085, True, 1, 5, 1); lean(-3.50, 'ski', 1.76, .085, True, 2, 5, -1.5); lean(-3.10, 'board_a', 1.56, .29, False, 3, 7, 2, up=True, dy=.052)
    for i, xx in enumerate((-2.78, -2.60)): M = Matrix.Translation((xx, y - .034, 1.40)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(180 + 8 * i), 4, 'Z'); P = ell(lathe([(.0, .0), (.55, .004), (1.0, .022), (.8, .042), (0, .052)], 9), .055, .10); put(to(P.mv(0, .14, 0), 'felt_red', 'window', i, ang=80, k=.7).x(M)); put(to(tube([(0, -.02, .024), (0, .07, .026)], lambda t: .042 - .008 * t, 8).sc(1.25, 1, .62).mv(0, 0, .009), 'knit', 'window', i, ang=60, k=.6).x(M))
    P = sheet(lambda u, v: (-3.92 + .0 + .22 * u + .01 * math.sin(v * 9), y + (.034 if v < .5 else -.034) * (1 if abs(v - .5) > .04 else 0) + .006 * math.sin(u * 9), 1.456 - abs(v - .5) * 1.1), 3, 12); q = to(P, 'nordic', 'window', 9, ang=80); put(q); put(flip(to(P.copy(), 'nordic', 'window', 9, ang=80)))
    # snow blown in
    R = rnd('snow')
    for i, (x, yy, rx, ry_, h) in enumerate(((-1.30, -1.62, .36, .30, .06), (1.36, -1.66, .28, .24, .045), (-.35, -1.50, .55, .16, .018))): d = dome(rx, ry_, h, 12, 2, f'sn{i}', .16, .08).mv(x, yy, .0); E(d, (1.25, 1.3, 1.4), i, .1, ang=80, k=2)
    # broom and snow shovel by the other post
    put(to(tube([(2.32, -1.70, .02), (2.18, -1.66, 1.35)], .013, 6), 'plank', 'window', 3).tint(1.2)); put(to(sheet(lambda u, v: (2.33 - .02 * v + (u - .5) * (.30 - .16 * v), -1.70 + .03 * math.sin(math.pi * u), .012 + .30 * v), 4, 2, .03), 'fur', 'window', 3, ang=60).tint(.9, .62, .30)) if 0 else E(sheet(lambda u, v: (2.33 - .02 * v + (u - .5) * (.32 - .10 * v), -1.71 - .02 * math.sin(math.pi * u), .012 + .34 * v), 4, 2, .008), (.62, .12, .10), 3)
    CELL[0] = 'Bar'      # window bench with two cushions
    planks((4.62, -1.98, .43), (6.72, -1.98, .43), .44, 3, .045, 'wb', (0, 1, 0), tint=.88, worn=1.4)
    for x in (4.75, 5.67, 6.59): H([(x, -1.98, 0), (x, -1.98, .41)], .05, .38, ('wl', x), up=(0, 1, 0), tint=.62, caps=(False, False))
    H([(4.75, -2.14, .30), (6.59, -2.14, .30)], .03, .18, 'wf', tint=.62, caps=(False, False)); d = pillow('tp0', .46, .46, .20, 250, 1.6, 0, 22, 7, .08, 36, 1.14)
    for i, (x, reg, a) in enumerate(((4.92, 'plaid', 8), (6.44, 'nordic', -12))): M = Matrix.Translation((x, -1.895, .455 + .222)) @ Matrix.Rotation(math.radians(180), 4, 'Z') @ Matrix.Rotation(math.radians(74), 4, 'X') @ Matrix.Rotation(math.radians(180 + a), 4, 'Z'); put(soft_piece(d, reg, lambda p: M @ p, 60 + i, i == 1, 1.0))
    folded(5.75, -1.98, .455, 4, 'knit', .42, .30)
def nook():
    CELL[0] = 'Room'; x, y = -6.9, -3.9; q_ = DET[0]; DET[0] = 1.0; prof = [(.29, 0), (.335, .20), (.355, .42), (.345, .62), (.300, .86)]; n = 16; b = lathe(prof, n).mv(x, y); q = to(b, 'plank', 'window', 5, ld=.9, ang=60); q.t = [[win('plank', .13 * (k // 1 % 7) + b.v[i].z / 2.2, .06 + .11 * (k % n % 8) + .10 * ((i % n) != (k % n))) for i in f] for k, f in enumerate(b.f)]; q.c = [[(.5 * T, .47 * T, .42 * T, .5)] * len(f) for k, f in enumerate(b.f) for T in (rnd((3, k % n).__repr__()).uniform(.66, .92),)]; put(q)
    DET[0] = q_
    for z, r in ((.05, .306), (.24, .345), (.60, .350), (.80, .318)): I(lathe([(r + .001, z - .021), (r + .005, z), (r + .001, z + .021)], n).mv(x, y), z, 1.1)
    tp = lathe([(.0, .86)][::-1] + [], 3) if 0 else None; top = lathe([(.36, .872), (.385, .885), (.385, .91), (.37, .925), (0, .925)], 20, .008, 7).mv(x, y); q = P3(top.v, top.f, top.uv, sheet='HutTimber', ang=40); q.t = [[win('end_log', .5 + (top.v[i].x - x) / .80, .5 + (top.v[i].y - y) / .80) for i in f] for f in top.f]; q.c = [[(.50, .46, .42, .62)] * len(f) for f in top.f]; put(q); put(to(lathe([(.30, .862), (.36, .872)], 20).mv(x, y), 'plank', 'window', 1, ld=.3).tint(.4))
    stool(-6.18, -4.42, 'n1', .60, 'felt_red'); stool(-7.55, -4.35, 'n2', .60); plate(x - .10, y + .10, .926, .115, (.62, .72, .84)); pretzel(x - .10, y + .10, .940, 200); [put(q) for q in mug(place(x + .15, y - .10, .926, 300), WHITE, True)]; [put(q) for q in mug(place(x - .17, y - .15, .926, 100), NAVY, True)]; lantern(x + .10, y + .17, .926, .8)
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
