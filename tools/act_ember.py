"""Ember Bowl: burst the lava bubble in the basalt crown and the bank outside the bend tears open: a glowing vein runs along it, a volcano pushes up through the snow, throws a fountain and sends bombs high over the run. blender -b --factory-startup --python tools/act_ember.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Ember'; begin(); snow = Snow(NAME)
O = np.array([-32., float(snow(-32., 1884.)), 1884.]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([48., 1690.]); STAND = np.array([39., float(snow(39., 1692)), 1692]); YAW = -12.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

HOT = lambda n, f: n.ramp(f, (.0, (.34, .012, .002)), (.35, (.95, .10, .006)), (.7, (1., .38, .03)), (1., (1., .78, .28)))
def lava(n): v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at(), n.node('TexNoise', 1, Vector=n.at(), Scale=1.6, Detail=4.), .3), Scale=1.1); m = n.ramp(n.math('ADD', v, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(6.), .5), .10)), (.10, 1.), (.30, 0.)); return n.mix((.035, .012, .010), HOT(n, n.noise(1.4, 5.)), m), n.math('ADD', .10, n.math('MULTIPLY', m, .9))
def basalt(n): c = n.ramp(n.noise(2.2, 8., .65, n.at((1, 1, .25))), (.28, (.010, .008, .010)), (.55, (.034, .026, .029)), (.78, (.095, .070, .066))); c = n.mix(c, (.40, .24, .19), n.math('MULTIPLY', n.edge(.06), .7)); return snowy(n, c, .86)
def cone_paint(n):
    c = n.ramp(n.noise(.8, 9., .68), (.28, (.009, .007, .009)), (.55, (.032, .024, .026)), (.78, (.090, .062, .056))); c = n.mix(c, (.30, .16, .12), n.math('MULTIPLY', n.edge(.2), .5)); z = n.math('MULTIPLY', n.axis(2), 1 / 15.)
    v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at((.30, .30, .085)), n.node('TexNoise', 1, Vector=n.at((.3, .3, .2)), Scale=1.4, Detail=5.), .22), Scale=1.); m = n.ramp(n.math('SUBTRACT', v, n.math('MULTIPLY', n.math('SUBTRACT', z, .35), .085)), (.012, 1.), (.050, 0.)); return n.mix(c, HOT(n, n.math('ADD', n.math('MULTIPLY', z, .7), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(2.), .5), .7))), m), m
LAVA, BASALT, CONE = paint('lava', lava), paint('basalt', basalt), paint('cone', cone_paint); MELT = paint('melt', lambda n: (HOT(n, n.math('ADD', .30, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.3, 5., .6, None, 1.), .5), 1.7))), .95)); ASH = paint('ash', lambda n: n.mix(n.ramp(n.noise(3., 7.), (.3, (.012, .009, .010)), (.7, (.060, .042, .040))), (.30, .15, .10), n.math('MULTIPLY', n.edge(.08), .7)))

def column(r, h, seed): # six sides, a broken head
    q = np.random.default_rng(seed); bm = lathe([(r * 1.02, -1.2), (r, h * .5), (r * .985, h - .10), (r * .86, h)], 6, True); k = q.uniform(-.13, .13, 2)
    for v in bm.verts: v.co.z += (k[0] * v.co.x + k[1] * v.co.y) * 1.6 if v.co.z > h * .8 else 0
    return shift(flat(obj('column', bm, BASALT), 25), (0, 0, 0), Rz(q.uniform(0, 60)))
def crown():
    q = np.random.default_rng(4); P = []
    for k in range(16): a = 2 * math.pi * k / 16; high = (3.9, 2.2, 3.0, 1.9)[k % 4] * q.uniform(.9, 1.1) * (.72 if math.cos(a + math.pi / 2) > .6 else 1.); P.append(shift(column(.52 + .05 * (k % 3), high, k), (2.25 * math.cos(a), 2.25 * math.sin(a), 0), Rz(math.degrees(a)) @ Ry(9)))
    for k in range(13): a = 2 * math.pi * k / 13 + .2; P.append(shift(column(.44, q.uniform(.45, 1.25), 40 + k), (3.15 * math.cos(a), 3.15 * math.sin(a), 0), Rz(math.degrees(a)) @ Ry(13)))
    P.append(obj('pool', lathe([(1.95, 1.05), (1.2, 1.16), (0, 1.12)], 14, False), LAVA)); return join('crown', P)
def bubble(): o = obj('bubble', lathe([(1.35, 0), (1.62, .45), (1.60, 1.0), (1.30, 1.65), (.72, 2.12), (0, 2.28)], 16, False), LAVA); return o
def volcano(): # a cone of layered rock, open at the top, columns standing round its foot
    r = np.random.default_rng(9); seg = 26; prof = [(14.9, -13.), (15.0, -7.5), (14.2, -3.4), (12.6, -.8), (10.2, 2.4), (8.1, 5.6), (6.3, 8.8), (4.9, 11.7), (3.9, 13.9), (3.2, 14.6), (2.5, 13.9), (1.9, 12.4)]; w = r.uniform(-1, 1, (4, 2)); pts = []
    for i, (R_, h) in enumerate(prof):
        ring = []
        for k in range(seg): a = 2 * math.pi * k / seg; j = 1 + .10 * math.sin(3 * a + w[0, 0] * 3 + h * .13) + .07 * math.sin(7 * a + w[1, 0] * 3 - h * .22) + r.uniform(-.045, .045) * (3.2 if i < 3 else 1); lip = 1.5 * math.sin(2 * a + 1.) * (i in (8, 9)) + r.uniform(-.35, .35) * (i in (7, 8, 9)); ring.append((R_ * j * math.cos(a), R_ * j * math.sin(a), h + lip))
        pts.append(ring)
    o = rings(pts, CONE, 'cone', False); bm = bmesh.new(); bm.from_mesh(o.data)
    if sum(f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) for f in bm.faces if f.calc_center_median().z < 10) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); P = [flat(o, 38), obj('melt', lathe([(2.9, 12.5), (1.4, 12.9), (0, 12.8)], 14, False), MELT)]
    for k in range(15): a = 2 * math.pi * k / 15 + r.uniform(-.1, .1); c = column(r.uniform(.85, 1.35), r.uniform(2.4, 6.4), 70 + k); P.append(shift(c, (11.4 * math.cos(a), 11.4 * math.sin(a), 0), Rz(math.degrees(a)) @ Ry(r.uniform(10, 24))))
    for k in range(11): a = math.pi / 2 + (k - 5) * .27 + r.uniform(-.08, .08); d = 14.2 + 1.6 * (k % 2); P.append(shift(column(r.uniform(.8, 1.5), r.uniform(1.6, 4.4), 90 + k), (d * math.cos(a), d * math.sin(a), -2.6 - 3.4 * max(0, math.sin(a))), Rz(math.degrees(a)) @ Ry(r.uniform(12, 30))))
    return join('volcano', P)
def vein(): # one long along x: black crust thrown up on both sides, fire between
    q = np.linspace(-.5, .5, 9); r = np.random.default_rng(3); bm = bmesh.new(); mid = .10 * np.sin(q * 6.28); wide = (1 + r.uniform(-.25, .25, 9)); A = [[bm.verts.new((x, m + y * w, z * (1 + r.uniform(-.35, .35)) if z > .1 else z)) for x, m, w in zip(q, mid, wide)] for y, z in ((-.62, -.10), (-.40, .32), (-.20, .06), (.20, .06), (.40, .32), (.62, -.10))]
    for a, b in zip(A, A[1:]): [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(8)]
    o = obj('vein', bm, [ASH, MELT]); [setattr(p, 'material_index', int(16 <= p.index < 24)) for p in o.data.polygons]; return flat(o, 40)
def drop(): return obj('drop', lathe([(0, -.55), (.30, -.36), (.40, -.02), (.26, .45), (.10, 1.0), (0, 1.5)], 7, False), MELT)
P = dict(crown=crown(), bubble=bubble(), volcano=volcano(), vein=vein(), drop=drop(), **{f'bomb{k}': flat(obj(f'bomb{k}', chunk((2.3, 1.9, 1.9), 60 + k, .28, 20), LAVA), 25) for k in range(2)}, **{f'clod{k}': flat(obj(f'clod{k}', chunk((1.9, 1.5, 1.2), 80 + k, .35, 13), ASH), 25) for k in range(2)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(crown=.85, bubble=1.2, volcano=.32, vein=2.6, drop=.7, bomb0=.7, bomb1=.7, clod0=.6, clod1=.6), ao=.6, reach=1.4)

# --- the crown: its bubble swells and bursts, a new one grows ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); T.put(P['crown'], T.bones(one((0, 0, 0)), light=1 + 1.0 * smooth(0, .2, t) * (1 - smooth(.8, 3., t)) - .55 * smooth(2.5, 5, t) * (1 - smooth(20, 24.5, t)))); T.put(P['bubble'], T.bones(one((0, .85, 0)), np.interp(t, [0, .1, .2, 16, 19, 22, 24.5, 25], [1, 1.35, 0, 0, .35, .62, 1.04, 1]))); trigger = T

S = Show(11.5, 24); t = S.t; soft = Soft(); r = np.random.default_rng(8); gone = 1 - smooth(9.6, 11.2, t); lift = lambda x, z, h=0.: np.array([x, float(ground(x, z)) + h, z]); H0 = lift(0, 0); FIRE, EMBER, SMOKE = (1., .42, .07), (1., .22, .03), (.12, .085, .09)
# --- the vein runs down the bank to the mountain ---
zz = np.linspace(-132, -13, 14); xx = np.interp(zz, [-132, -84, -44, -13], [38., 27., 15., 6.]) + 1.8 * np.sin(np.arange(14) * 2.3)
for k in range(13): a, b = lift(xx[k], zz[k], .05), lift(xx[k + 1], zz[k + 1], .05); d = b - a; L = np.linalg.norm(d); m = along(d); t0 = .55 + k * .085; S.put(P['vein'], S.bones((a + b) / 2, smooth(t0, t0 + .28, t) * gone, m, light=1.1 + .8 * np.exp(-((t - t0 - .2) / .25) ** 2) - .75 * smooth(6.5, 9.5, t)), scale=(L * 1.08, 1.5, 3.1 + 1.5 * k / 12))
# --- the mountain pushes up, two little ones beside it ---
BIG = 1.32; SPOTS = ((0, 0, BIG, 1.45), (17., -62., .34, 1.15), (-15, 42., .50, 2.0))
for x, z, s, t0 in SPOTS: h = pop(t, t0, .95, .16); p = lift(x, z); S.put(P['volcano'], S.bones(p + np.stack([0 * t, (h - 1) * 21 * s - 21 * s * (1 - gone), 0 * t], -1), (h > .01) * 1., quat((0, 1, 0), 0), light=.35 + 1.1 * smooth(t0 + .5, t0 + 1.2, t) + .25 * np.sin(t * 3.1 + x) * (t > t0) - .9 * smooth(7, 9.6, t)), scale=s)
n = 16; a = r.uniform(0, 2 * np.pi, n); at = np.stack([13 * np.cos(a), 0 * a, 13 * np.sin(a)], -1); at[:, 1] = ground(at[:, 0], at[:, 2]) + .5; b = fall(S, at, np.stack([r.uniform(5, 11, n) * np.cos(a), r.uniform(9, 17, n), r.uniform(5, 11, n) * np.sin(a)], -1), 1.5 + r.uniform(0, .35, n), floor=ground, lane=lambda x, z: x + O[0] > snow.mid(z + O[2]) - 30, gone=8.3 + r.uniform(0, .8, n), g=13.)
for k in range(n): S.put(P[f'clod{k % 2}'], b + k, scale=r.uniform(.7, 1.6))
# --- the fountain: drops of fire, one wave after another ---
TOP = H0 + [0, 13.6 * BIG, 0]; n = 44; a = r.uniform(0, 2 * np.pi, n); w = r.uniform(1.5, 8.5, n); t0 = 2.35 + np.sort(r.uniform(0, 3.9, n)); v = np.stack([w * np.cos(a), r.uniform(18, 31, n), w * np.sin(a)], -1); G_ = 15.; b = len(S.pos)
for k in range(n):
    q = np.maximum(t - t0[k], 0); p = TOP + v[k] * q[:, None] - [0, 1, 0] * (.5 * G_ * q * q)[:, None]; u = v[k] - [0, 1, 0] * (G_ * q)[:, None]; low = ground(p[:, 0], p[:, 2]); alive = (t > t0[k]) & (p[:, 1] > low - 1); m = qmul(look(-u, (1, 0, .01)), quat((1, 0, 0), 90)); S.put(P['drop'], S.bones(p, alive * smooth(0, .12, q) * (1 - .35 * smooth(.8, 2.6, q)), m, light=1.15 - .30 * smooth(.5, 2.6, q)), scale=np.array([1, 1.35, 1]) * r.uniform(1.2, 2.6))
# --- bombs: high over the run to the other side, and up the bank ---
for k, (x, z, t0, fly) in enumerate(((140, -34, 2.7, 3.5), (133, 6, 3.3, 3.3), (138, 32, 4.0, 3.5), (146, -12, 4.7, 3.4), (-40, -46, 2.5, 2.6), (-48, 14, 3.6, 2.7), (-12, 70, 3.0, 3.0))):
    to = lift(x, z, .2); g = 13.; d = to - TOP; v = np.array([d[0] / fly, d[1] / fly + .5 * g * fly, d[2] / fly]); q = np.clip(t - t0, 0, fly); p = TOP + v * q[:, None] - [0, 1, 0] * (.5 * g * q * q)[:, None]; S.put(P[f'bomb{k % 2}'], S.bones(p, smooth(0, .15, t - t0) * gone, quat(r.normal(size=3), 210 * q), light=1.5 - .9 * smooth(fly, fly + 2.5, t - t0)), scale=r.uniform(1.4, 2.1)); soft.add(TOP, v, t0 + .05, fly * 1.12, 4.6, 3.2, .002, g, .10, .95, FIRE, .8, 3, 0); soft.add(to + [0, 1, 0], (0, 5, 0), t0 + fly, 2.4, 4, 11, 1.2, 0, 0, .1, (.62, .40, .36), .7, None, None, .6)
# --- fire in the column, light on everything, smoke that drifts off ---
for k in range(15): soft.add(TOP + [r.uniform(-1, 1), -1, r.uniform(-1, 1)], (r.uniform(-2.5, 2.5), r.uniform(18, 27), r.uniform(-2.5, 2.5)), 2.25 + k * .27, r.uniform(1.1, 1.6), 4.0, r.uniform(7, 10), .25, 14, .10, .92, FIRE if k % 2 else EMBER, .72)
soft.add(TOP + [0, 2, 0], (0, 0, 0), 2.1, 5.6, 14, 34, 1, 0, 0, 1., EMBER, .50, 3, 0); soft.add(TOP + [0, 9, 0], (0, 0, 0), 2.5, 4.6, 12, 26, 1, 0, 0, 1., FIRE, .38, 3, 0)
for k in range(13): soft.add(TOP + [r.uniform(-2, 2), 5, r.uniform(-2, 2)], (r.uniform(-7, -1), r.uniform(10, 15), r.uniform(-2, 5)), 2.4 + k * .30, r.uniform(3.6, 4.8), 6, r.uniform(17, 26), .55, -.6, 0, .02, SMOKE, .74, None, None, .75)
for x, z, s, t0 in SPOTS[1:]:
    for k in range(5): soft.add(lift(x, z, 13.8 * s), (r.uniform(-1.5, 1.5), r.uniform(11, 15), r.uniform(-1.5, 1.5)), t0 + .8 + k * .75, 1.3, 1.5, 3.6, .3, 13, .10, .92, FIRE, .75)
for k in range(6): soft.add(lift(17 * math.cos(k * 1.05), 17 * math.sin(k * 1.05), 1), (7 * math.cos(k * 1.05), 5, 7 * math.sin(k * 1.05)), 1.45 + .05 * k, 2.2, 4, 14, 1.4, 0, 0, 0, (.90, .74, .72), .8)
if 'near' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7); studio(NAME, trigger, S, soft, IM, [('t', (3.5, 5.0, -10), (0, 2.2, 0), 0, 50), ('t', (-6, 6, -6), (0, 1.6, 0), .3, 50), ('sc', (52, 9, -52), (0, 12, 0), 1.9, 70), ('sc', (52, 9, -52), (0, 14, 0), 3.4, 70), ('sc', (52, 9, -52), (0, 14, 0), 5.0, 70), ('sc', (24, 9, -24), (0, 13, 0), 4.2, 70)])
if 'look' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-2., -.5, .7, 1.6, 2.4, 3.2, 4.1, 5.0, 6.0), 'ember_ride.jpg')
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW)
