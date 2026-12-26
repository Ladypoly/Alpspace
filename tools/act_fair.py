"""Midnight Fair: ride through the ring by the high striker. The mallet comes down, the puck shoots up, the bell rings, and the whole fair answers: a wave of light runs down both sides of the run and fireworks climb over it, always ahead of the rider.
blender -b --factory-startup --threads 4 --python tools/act_fair.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Fair'; begin(); snow = Snow(NAME)
Z = 1230.; O = np.array([snow.mid(Z), float(snow(snow.mid(Z), Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
SU, SZ = 15.5, 1086.5; SX = snow.mid(SZ) + SU; STAND = np.array([SX, float(snow(SX, SZ)), SZ]); TRIG = np.array([SX - 6.6, 1083.]); YAW = 0.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
WOOD = paint('wood', lambda n: n.mix(n.ramp(n.noise(2., 6., .6, n.at((9, 9, 1))), (.3, (.20, .095, .035)), (.7, (.42, .22, .09))), (.62, .42, .22), n.edge(.04)))
REDW = paint('redwood', lambda n: n.mix(n.ramp(n.noise(3.), (.3, (.34, .010, .018)), (.7, (.56, .025, .030))), (.85, .62, .42), n.edge(.06)))
GOLD = paint('gold', lambda n: n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', n.up(), .5), n.math('MULTIPLY', n.noise(3.), .2)), (.1, (.34, .15, .03)), (.45, (.72, .40, .08)), (.8, (1., .74, .28))), (1., .90, .60), n.edge(.04)))
LIGHT = paint('light', lambda n: ((1., 1., 1.), 1.)); AMBER = paint('amber', lambda n: ((1., .62, .20), 1.))
def mallet():  # a giant's hammer, its grip at the origin, its head out along -y (Unity's -z)
    ring_ = lambda y, r: shift(obj('band', lathe([(r, -.10), (r + .05, -.07), (r + .05, .07), (r, .10)], 18, False), GOLD), (0, 0, y))
    head = join('head', [obj('drum', lathe([(0, -.95), (.50, -.95), (.60, -.86), (.62, -.5), (.56, 0), (.62, .5), (.60, .86), (.50, .95), (0, .95)], 18), REDW), ring_(-.62, .605), ring_(.62, .605)]); head.data.transform(Matrix.Translation((0, 0, 3.6)) @ Ry(0) @ Rx(90)); shaft = obj('shaft', tube([(0, 0, -.5), (0, 0, 1.2), (0, 0, 3.4), (0, 0, 4.3)], [.13, .10, .12, .10], 10), WOOD); return join('mallet', [shaft, head, shift(obj('knob', lathe([(0, -.22), (.16, -.16), (.19, 0), (.14, .14), (0, .16)], 12), GOLD), (0, 0, -.6))])
def puck(): return join('puck', [obj('core', lathe([(0, -.30), (.34, -.28), (.42, -.12), (.42, .12), (.34, .28), (0, .30)], 16), AMBER), obj('rim', tube([(.44 * math.cos(a), .44 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 17)], .06, 6, False), GOLD)])
def bell(): return obj('bell', lathe([(.80, -.80), (.86, -.72), (.80, -.60), (.62, -.25), (.52, .15), (.36, .42), (.12, .52), (.10, .70), (0, .72)], 20, False), GOLD)
def star(n=5, a=1., b=.42, d=.16): return obj('star', plate([((a if k % 2 == 0 else b) * math.sin(k * math.pi / n), (a if k % 2 == 0 else b) * math.cos(k * math.pi / n)) for k in range(2 * n)], d, .02), AMBER)
def streak():  # one spark of a rocket: a long thin drop along +x with its bright end at 1
    return obj('streak', rings([[(x, r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 4)[:-1]] for x, r in ((.34, .002), (.82, .009), (.955, .017), (1.0, .004))]), LIGHT)
def rings(points):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in points]
    for a, b in zip(R, R[1:]):
        for k in range(len(a)): bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
P = dict(mallet=mallet(), puck=puck(), bell=bell(), star=star(), streak=streak()); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=512, weight=dict(mallet=1., bell=.8, puck=.8, star=.4, streak=.15), ao=.6, reach=1.2)

# --- the striker: a mallet in the snow, the puck in its slot, the bell on top (the tower itself stands in the mountain's model) ---
T = Show(25, 20); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); H = 15.0; low, high = 1.35, H * .80 + .35; DING = .62
swing = 62 - 150 * smooth(0, .16, t) ** 1.6 + 150 * smooth(1.6, 3.4, t); T.put(P['mallet'], T.bones(one((2.3, 1.15, -1.9)), 1, qmul(quat((0, 1, 0), 38), quat((1, 0, 0), swing - 12))))
up = np.where(t < .16, 0, np.where(t < DING, 1 - (1 - np.clip((t - .16) / (DING - .16), 0, 1)) ** 1.7, np.maximum(0, 1 - ((t - DING) / 1.15) ** 2))); up = up + (t > DING + 1.15) * np.abs(np.sin(np.clip((t - DING - 1.15) * 7, 0, math.pi))) * .035; T.put(P['puck'], T.bones(np.stack([0 * t, low + (high - low) * up, 0 * t - .02], 1), 1, light=.55 + 1.6 * (up > .02) * up))
ding = 26 * np.exp(-np.maximum(t - DING, 0) * .85) * np.sin(np.maximum(t - DING, 0) * 9.5) * (t > DING); T.put(P['bell'], T.bones(one((0, H * .84 + .95, -.25)), 1.05, quat((0, 0, 1), ding))); trigger = T

# --- the fireworks: rockets climb from behind the stalls, burst high over the run ---
S = Show(10.4, 24); t = S.t; soft = Soft(); r = np.random.default_rng(5); at = lambda u, z, h: np.array([snow.mid(z) + u - O[0], float(np.interp(z, snow.line[:, 2], snow.line[:, 1])) - O[1] + h, z - O[2]]); sq = math.sqrt(.5)
ball = lambda n: np.stack([np.cos(a := np.arange(n) * 2.39996) * np.sqrt(1 - (y := 1 - 2 * (np.arange(n) + .5) / n) ** 2), y, np.sin(a) * np.sqrt(1 - y * y)], 1)
flat_ = lambda n, f: np.stack([(p := np.array([f(2 * math.pi * k / n) for k in range(n)]))[:, 0], p[:, 1], 0 * p[:, 0]], 1); hoop = lambda n: flat_(n, lambda a: (math.cos(a), math.sin(a))); heart = lambda n: flat_(n, lambda a: (math.sin(a) ** 3 * 1.0, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
def starry(n): c = [((1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(11)]; q = np.linspace(0, 10, n, endpoint=False); return np.stack([np.interp(q, range(11), [p[0] for p in c]), np.interp(q, range(11), [p[1] for p in c]), 0 * q], 1)
A, R_, M, V, Y, W = (1., .62, .16), (1., .13, .30), (.16, 1., .55), (.55, .28, 1.), (.20, .78, 1.), (1., .92, .78)
# second of the burst, u, z, height, size, how wide it opens, colours
LIST = [(1.75, -9, 1206, 40, ball, 66, 17, (A, W)), (2.45, 13, 1236, 47, ball, 72, 20, (R_, A)), (3.10, -13, 1262, 44, hoop, 45, 15, (Y, Y)), (3.15, -13, 1262, 44, ball, 39, 9, (W, W)), (3.75, 8, 1290, 52, starry, 60, 17, (A, A)), (4.35, -15, 1318, 46, ball, 72, 20, (V, M)), (4.95, 14, 1340, 50, ball, 66, 18, (M, W)), (5.55, -2, 1372, 56, heart, 60, 19, (R_, R_)), (6.20, -16, 1394, 48, ball, 72, 20, (Y, V)), (6.30, 17, 1398, 52, ball, 72, 20, (A, R_)), (6.95, 1, 1430, 58, ball, 90, 26, (W, A))]
for i, (tb, u, z, h, form, n, big, cols) in enumerate(LIST):
    cols = [tuple(.34 + .66 * x for x in c_) for c_ in cols]
    c = at(u, z, h); d = form(n); L = np.linalg.norm(d, axis=1); q = np.clip((t - tb) / 2.3, 0, 1); a = np.maximum(t - tb, 0); on = (t >= tb) & (q < 1); grow = big * (1 - np.exp(-a * 2.6)); lit = np.where(on, 3.2 + .8 * np.exp(-a * 1.6), .02)
    pos = c + np.stack([0 * a, -1.1 * a * a, 0 * a], 1); b = S.bones(pos, np.where(on, np.maximum(grow, .01), 0), light=lit, home=c); e_ = S.bones(pos, np.where(on, np.maximum(grow, .01), 0) * (1 + (1 / .34 - 1) * q ** 1.6), light=lit, home=c)  # the tail runs after its head and catches up: a spark ends as a point
    tail = lambda v, b=b, e_=e_: (np.full(len(v), b), np.full(len(v), e_), np.interp(np.linalg.norm(v, axis=1) / np.linalg.norm(v, axis=1).max(), [.34, .82, 1], [1, .113, 0])); turn_ = quat((0, 1, 0), 0.)
    for k in range(n):
        v = d[k] / L[k]; th = quat(np.cross([1, 0, 0], v) + 1e-6, math.degrees(math.acos(np.clip(v[0], -1, 1)))); w = 1.0 if form is ball else 1.25; S.put(P['streak'], b, cols[k % 2], scale=(L[k], w, w), turn=th, second=tail)
    if i != 3:  # its way up: a spark with a tail, and a flash
        g0 = at(u * 2.2 + np.sign(u + .1) * 9, z + 6, 2.); t0 = tb - .95; e = np.clip((t - t0) / .95, 0, 1); way = g0 + (c - g0) * (1 - (1 - e[:, None]) ** 1.6); dirn = (c - g0) / np.linalg.norm(c - g0); S.put(P['streak'], S.bones(way - dirn * 4.5, np.where((t >= t0) & (t < tb), 5.5, 0), quat(np.cross([1, 0, 0], dirn), math.degrees(math.acos(dirn[0]))), home=c, light=3.2), W, scale=(1, 1.3, 1.3)); soft.add(c, (0, 0, 0), tb - .03, .9, big * .5, big * 1.7, 1, 0, 0, 1., cols[0], .60, 3, 0)
# --- the wave of light down both sides, one lamp-burst after the other, and little stars that hop out of it ---
for k in range(17):
    z = 1096 + 19 * k; tw = DING + .12 + .17 * k; s = -1 if k % 2 else 1; p = at(s * (22 + 3 * math.sin(k * 2.1)), z, 0); p[1] = float(ground(p[0], p[2])) + 4.5 if np.isfinite(ground(p[0], p[2])) else 4.5; soft.add(p, (0, 1.5, 0), tw, 1.5, 7, 20, 1, 0, 0, 1., (A, R_, Y, A, M)[k % 5], .55, 3, 0)
    if k < 14: j = fall(S, [p + [0, .5, 0]], [(-s * r.uniform(2, 5), r.uniform(13, 17), r.uniform(4, 9))], tw, spin=r.uniform(200, 420, 1), gone=tw + 1.9, g=15., scale=.95); S.put(P['star'], j, (A, W, A, Y)[k % 4] if k % 4 else (1, 1, 1))
if 'near' in ARG:
    light((.42, .60, 1.), (.20, .28, .55), 1.6, strength=.5); studio(NAME, trigger, S, soft, IM, [('t', (-6, 3, -9), (0, 3, 0), 0, 55), ('t', (-3, 5, -20), (0, 7, 0), .5, 55), ('sc', (0, 4, -90), (0, 38, 0), 2.7, 80), ('sc', (0, 4, 10), (0, 45, 90), 4.3, 80), ('sc', (0, 4, 60), (0, 45, 140), 6.0, 85), ('sc', (0, 4, 90), (0, 45, 170), 7.4, 85)])
if 'look' in ARG:
    light((.42, .60, 1.), (.16, .24, .50), 1.6, strength=.5); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, kinds=('Terrain', 'Trees', 'Built')); R.pics((-1.2, .5, 2.2, 3.4, 5.0, 7.2), 'fair_ride.jpg', lift=16.)
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW)
