"""Ember Bowl. Early: beat the fire gong in the bowl and jets of lava shoot up out of the snow all the way down. Late: burst the lava bubble in the basalt crown and the bank outside the bend tears open: a glowing vein runs along it, a volcano pushes up through the snow, throws a fountain and drops bombs on the run, one after another down the hill. blender -b --factory-startup --python tools/act_ember.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Ember'; begin(); snow = Snow(NAME)
K = 2400.; O = np.array([-32., float(snow(-32., 1884. + K)), 1884. + K]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([48., 1690. + K]); STAND = np.array([39., float(snow(39., 1692 + K)), 1692 + K]); YAW = -12.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

HOT = lambda n, f: n.ramp(f, (.0, (.34, .012, .002)), (.35, (.95, .10, .006)), (.7, (1., .38, .03)), (1., (1., .78, .28)))
def lava(n): v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at(), n.node('TexNoise', 1, Vector=n.at(), Scale=1.6, Detail=4.), .3), Scale=1.1); m = n.ramp(n.math('ADD', v, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(6.), .5), .10)), (.10, 1.), (.30, 0.)); return n.mix((.035, .012, .010), HOT(n, n.noise(1.4, 5.)), m), n.math('ADD', .10, n.math('MULTIPLY', m, .9))
def basalt(n): c = n.ramp(n.noise(2.2, 8., .65, n.at((1, 1, .25))), (.28, (.010, .008, .010)), (.55, (.034, .026, .029)), (.78, (.095, .070, .066))); c = n.mix(c, (.40, .24, .19), n.math('MULTIPLY', n.edge(.06), .7)); return snowy(n, c, .86)
def cone_paint(n):
    c = n.ramp(n.noise(.8, 9., .68), (.28, (.009, .007, .009)), (.55, (.032, .024, .026)), (.78, (.090, .062, .056))); c = n.mix(c, (.30, .16, .12), n.math('MULTIPLY', n.edge(.2), .5)); z = n.math('MULTIPLY', n.axis(2), 1 / 15.)
    v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at((.30, .30, .085)), n.node('TexNoise', 1, Vector=n.at((.3, .3, .2)), Scale=1.4, Detail=5.), .22), Scale=1.); m = n.ramp(n.math('SUBTRACT', v, n.math('MULTIPLY', n.math('SUBTRACT', z, .35), .085)), (.012, 1.), (.050, 0.)); return n.mix(c, HOT(n, n.math('ADD', n.math('MULTIPLY', z, .7), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(2.), .5), .7))), m), m
LAVA, BASALT, CONE = paint('lava', lava), paint('basalt', basalt), paint('cone', cone_paint); MELT = paint('melt', lambda n: (HOT(n, n.math('ADD', .30, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.3, 5., .6, None, 1.), .5), 1.7))), .95)); ASH = paint('ash', lambda n: n.mix(n.ramp(n.noise(3., 7.), (.3, (.012, .009, .010)), (.7, (.060, .042, .040))), (.30, .15, .10), n.math('MULTIPLY', n.edge(.08), .7)))

def crusted(n): # black rind, cracked open: the glow is only in the cracks, and dies away towards their edges
    v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at(), n.node('TexNoise', 1, Vector=n.at(), Scale=2.6, Detail=5.), .20), Scale=1.15); m = n.ramp(n.math('ADD', v, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(9., 6.), .5), .07)), (.020, 1.), (.050, .45), (.115, 0.)); c = n.mix(n.ramp(n.noise(5., 9., .72), (.28, (.010, .007, .008)), (.55, (.042, .030, .030)), (.78, (.115, .082, .076))), (.26, .15, .12), n.math('MULTIPLY', n.edge(.06), .8)); return n.mix(c, HOT(n, n.math('ADD', .25, n.math('MULTIPLY', m, .75))), m), n.math('MULTIPLY', m, .95)
CRUST = paint('crust', crusted)
def rock(seed): # a round lump, dented and split, as lava is that cooled in flight
    q = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); c = q.normal(size=(15, 3)); c /= np.linalg.norm(c, axis=1)[:, None]; w = q.uniform(.45, .85, 15); up = np.where(np.arange(15) < 9, 1, -.8) * q.uniform(.10, .24, 15)
    for v in bm.verts: n = np.array(v.co); d = np.linalg.norm(c - n, axis=1) / w; k = .92 + float(np.sum(np.clip(1 - d * d, 0, 1) * up)) + .025 * math.sin(9 * n[0] + 7 * n[1]) * math.cos(8 * n[2]); v.co = Vector(n * k * [1.18, 1.0, .96])
    return modify(obj(f'bomb{seed - 60}', bm, CRUST), 'DECIMATE', ratio=.68)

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
def gong(): # two basalt pillars, a beam, and between them (its own piece) a disc of bronze with a fire painted in light
    r = np.random.default_rng(21); P = []
    for s_ in (1, -1):
        for k in range(5): a = 2 * math.pi * k / 5; P.append(shift(column(.55, (5.6, 3.9, 4.9, 2.6, 3.4)[k] * (1.18 if k == 0 else 1), 200 + k + 9 * (s_ > 0)), (s_ * 3.15 + .62 * math.cos(a), .62 * math.sin(a), 0), None))
    P.append(flat(obj('beam', tube([(-4.1, 0, 6.5), (-1.5, 0, 6.85), (1.5, 0, 6.85), (4.1, 0, 6.5)], [.40, .46, .46, .40], 6), ASH), 30)); P += [shift(obj('horn', lathe([(.34, 0), (.24, .7), (0, 1.5)], 6, False), BASALT), (s_ * 4.0, 0, 6.5), Ry(s_ * 42)) for s_ in (1, -1)]; return join('gong', P)
BRONZE = paint('bronze', lambda n: n.mix(n.ramp(n.noise(3., 7.), (.3, (.22, .070, .018)), (.7, (.62, .27, .075))), (1., .72, .35), n.math('MULTIPLY', n.edge(.06), .8)))
def disc():
    P = [shift(obj('d', lathe([(0, -.10), (1.9, -.10), (2.1, .06), (1.95, .18), (1.75, .06), (.75, .10), (.62, .30), (0, .36)], 30, False), BRONZE), (0, 0, -2.35), Rx(90))]
    for k in range(8): a = k * 45; P.append(shift(obj('f', tube([(0, 0, .85), (.16, 0, 1.12), (-.06, 0, 1.36), (0, 0, 1.68)], [.10, .12, .08, .02], 5), MELT), (0, -.12, -2.35), Ry(a)))
    P += [obj('chain', tube([(s_ * 1.1, 0, -.55), (s_ * 1.3, 0, .15)], .08, 5), ASH) for s_ in (1, -1)]; return join('disc', P)
def jet(): # a stem of lava that bursts open at the top
    r = np.random.default_rng(5); P = [obj('stem', lathe([(1.7, 0), (.95, .6), (.62, 1.8), (.50, 3.4), (.50, 5.2), (.62, 6.6), (.55, 7.6), (.25, 8.6), (0, 9.2)], 9, False), MELT)]
    for v in P[0].data.vertices: a = math.atan2(v.co.y, v.co.x); v.co.x += .28 * math.sin(v.co.z * 1.3); v.co.y += .28 * math.cos(v.co.z * 1.1); k = 1 + .22 * math.sin(3 * a + v.co.z * 1.7); v.co.x *= k; v.co.y *= k
    for k in range(17): a = 2.4 * k; o = r.uniform(.8, 3.4); h = 9.6 - .42 * o * o + r.uniform(-1.6, 1.); s = r.uniform(.20, .46); bm = lathe([(0, -.9), (1., .0), (.5, 1.1), (0, 2.6)], 4, False); P.append(shift(obj('drop', bm, MELT), (o * math.cos(a), o * math.sin(a), h), Rz(math.degrees(a)) @ Ry(-min(165, 30 + 42 * o)), s))
    for k in range(6): a = 2 * math.pi * k / 6 + .3; P.append(shift(flat(obj('crust', chunk((1.3, 1.1, .8), 300 + k, .3, 11), ASH), 25), (2.0 * math.cos(a), 2.0 * math.sin(a), .1)))
    return join('jet', P)
# --- the three of the middle: rolling cinders, the steam organ, the glass bell ---
GLASS = paint('glass', lambda n: n.mix(n.ramp(n.noise(1.4, 6., .6, n.at((1, 1, .35))), (.25, (.05, .20, .30)), (.6, (.22, .48, .60)), (.9, (.62, .82, .90))), (.90, .97, 1.), n.math('MULTIPLY', n.edge(.10), .9)))
SINT = paint('sinter', lambda n: n.mix(n.ramp(n.noise(2.4, 8., .62, n.at((1, 1, 2.4))), (.25, (.30, .22, .15)), (.6, (.58, .46, .34)), (.9, (.80, .72, .60))), (.94, .90, .82), n.math('MULTIPLY', n.edge(.07), .7)))
def pipe(r, h, seed): # one organ pipe grown out of stone: a waist, a lip, a dark mouth
    q = np.random.default_rng(seed); w = lambda: q.uniform(.94, 1.06); return shift(obj('pipe', lathe([(r * 1.7, -1.), (r * 1.45, .15), (r * 1.05 * w(), .6), (r * .95 * w(), h * .5), (r * .92 * w(), h * .86), (r * 1.16, h * .93), (r * 1.12, h), (r * .74, h), (r * .66, h - .5)], 11, False), SINT), (0, 0, 0), Rx(q.uniform(-2.5, 2.5)) @ Ry(q.uniform(-2.5, 2.5)))
def organ(): return join('organ', [shift(pipe(.42 - .03 * k, 5.6 - .62 * k, 400 + k), ((k - 3) * 1.12, .35 * math.cos(k * 1.4), 0)) for k in range(7)] + [shift(obj('foot', lathe([(1.35, -1.), (1.2, .10), (.95, .28), (0, .30)], 13, False), SINT), ((k - 1.5) * 2.0, 0, 0)) for k in range(4)])
def pipes(): return join('pipes', [shift(pipe(r_, h, 420 + k), (x, y, 0), Ry(8 * x) @ Rx(-8 * y)) for k, (r_, h, x, y) in enumerate(((.40, 3.6, 0, 0), (.32, 2.7, .82, .2), (.30, 2.3, -.74, .34), (.28, 1.9, .1, -.80)))])
def lance(): # a long tear of glass, broken off at its root
    q = np.random.default_rng(77); bm = lathe([(0, -2.9), (.14, -2.1), (.30, -.9), (.44, .3), (.50, 1.2), (.40, 1.5), (0, 1.35)], 7, False)
    for v in bm.verts: v.co.x += .10 * math.sin(v.co.z * 1.6); v.co.y += .08 * math.cos(v.co.z * 1.3); v.co *= 1 + q.uniform(-.05, .05)
    return flat(obj('lance', bm, GLASS), 32)
def gallows(): # a bow of old ice that carries the bell
    P = [flat(obj('bow', tube([(-2.6, 0, -1.2), (-2.5, .1, 1.6), (-2.0, 0, 3.6), (-.9, -.05, 4.9), (.5, 0, 5.2), (1.7, .05, 4.4), (2.4, 0, 2.6), (2.7, 0, -1.2)], [.72, .58, .50, .44, .44, .48, .56, .74], 8), GLASS), 34)]
    for k in range(7): a = 2 * math.pi * k / 7; P.append(shift(flat(obj('foot', lathe([(.34, -.8), (.30, .5), (0, 1.1 + .5 * (k % 3))], 6, False), GLASS), 30), ((-2.6 if k % 2 else 2.7) + .7 * math.cos(a), .7 * math.sin(a), 0), Rz(k * 40) @ Ry(14)))
    return join('gallows', P)
def bell(): return join('bell', [obj('b', lathe([(1.02, -2.2), (.98, -2.05), (.76, -1.5), (.66, -.9), (.52, -.45), (.22, -.22), (.12, 0), (0, .02)], 18, False), GLASS), obj('in', lathe([(0, -.5), (.44, -.6), (.60, -1.2), (.84, -2.0), (1.02, -2.2)], 18, False), GLASS), obj('clapper', lathe([(0, -2.55), (.20, -2.42), (.22, -2.2), (.07, -1.9), (.05, -.6), (0, -.5)], 9, False), MELT)])
def kiln(): # a cinder cone as high as a rider, a shoulder of it kicked open
    q = np.random.default_rng(31); bm = lathe([(2.5, -1.), (2.15, .1), (1.70, .8), (1.22, 1.7), (.94, 2.4), (.84, 2.7), (.62, 2.6), (.52, 2.1)], 15, False)
    for v in bm.verts: a = math.atan2(v.co.y, v.co.x); k = 1 + .10 * math.sin(3 * a + 1) + .07 * math.sin(5 * a + v.co.z * 2) + q.uniform(-.03, .03); v.co.x *= k; v.co.y *= k
    return join('kiln', [flat(obj('k', bm, CRUST), 40), obj('m', lathe([(.60, 2.2), (.3, 2.3), (0, 2.28)], 11, False), MELT)] + [shift(flat(obj('lump', chunk((.8, .7, .6), 340 + k, .3, 11), ASH), 25), (2.5 * math.cos(k * 1.3), 2.5 * math.sin(k * 1.3), .1)) for k in range(5)])
P = dict(organ=organ(), pipes=pipes(), lance=lance(), gallows=gallows(), bell=bell(), kiln=kiln(), gong=gong(), disc=disc(), jet=jet(), crown=crown(), bubble=bubble(), volcano=volcano(), vein=vein(), drop=drop(), **{f'bomb{k}': rock(60 + k) for k in range(2)}, **{f'clod{k}': flat(obj(f'clod{k}', chunk((1.9, 1.5, 1.2), 80 + k, .35, 13), ASH), 25) for k in range(2)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(organ=.7, pipes=.7, lance=.8, gallows=.55, bell=.9, kiln=.9, gong=.6, disc=.9, jet=.6, crown=.85, bubble=1.2, volcano=.32, vein=2.6, drop=.7, bomb0=1.5, bomb1=1.5, clod0=.6, clod1=.6), ao=.6, reach=1.4)

# --- the crown: its bubble swells and bursts, a new one grows ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); T.put(P['crown'], T.bones(one((0, 0, 0)), light=1 + 1.0 * smooth(0, .2, t) * (1 - smooth(.8, 3., t)) - .55 * smooth(2.5, 5, t) * (1 - smooth(20, 24.5, t)))); T.put(P['bubble'], T.bones(one((0, .85, 0)), np.interp(t, [0, .1, .2, 16, 19, 22, 24.5, 25], [1, 1.35, 0, 0, .35, .62, 1.04, 1]))); trigger = T

A_ = Stage(NAME, O, TRIG, snow, 14., 20, mark=(1., .10, .0)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t + 1.05; r = np.random.default_rng(8); gone = 1 - smooth(12.6, 14.2, t); lift = lambda x, z, h=0.: np.array([x, float(ground(x, z)) + h, z]); H0 = lift(0, 0); FIRE, EMBER, SMOKE = (1., .42, .07), (1., .22, .03), (.12, .085, .09)
# --- the vein runs down the bank to the mountain ---
zz = np.linspace(-132, -13, 14); xx = np.interp(zz, [-132, -84, -44, -13], [38., 27., 15., 6.]) + 1.8 * np.sin(np.arange(14) * 2.3)
tv = 1.05 + .05 * np.arange(14)[:, None]; weld(S, P['vein'], [lift(a, b) for a, b in zip(xx, zz)], np.linspace(1.9, 2.8, 14), 1.0, ground, smooth(tv, tv + .28, t) * gone, 1.1 + .8 * np.exp(-((t - tv - .2) / .25) ** 2) - .75 * smooth(9.5, 12.5, t), over=.06) # one stream from end to end
# --- the mountain pushes up, two little ones beside it ---
BIG = .88; SPOTS = ((0, 0, BIG, 1.45), (17., -62., .26, 1.15), (-15, 42., .36, 2.0)) # twelve metres: a mountain beside the run, not over it
for x, z, s, t0 in SPOTS: h = pop(t, t0, .95, .16); p = lift(x, z); S.put(P['volcano'], S.bones(p + np.stack([0 * t, (h - 1) * 21 * s - 21 * s * (1 - gone), 0 * t], -1), (h > .01) * 1., quat((0, 1, 0), 0), light=.35 + 1.1 * smooth(t0 + .5, t0 + 1.2, t) + .25 * np.sin(t * 3.1 + x) * (t > t0) - .9 * smooth(10, 12.6, t)), scale=s)
n = 16; a = r.uniform(0, 2 * np.pi, n); at = np.stack([9 * np.cos(a), 0 * a, 9 * np.sin(a)], -1); at[:, 1] = ground(at[:, 0], at[:, 2]) + .5; b = fall(S, at, np.stack([r.uniform(5, 11, n) * np.cos(a), r.uniform(9, 17, n), r.uniform(5, 11, n) * np.sin(a)], -1), 0.45 + r.uniform(0, .35, n), floor=ground, lane=lambda x, z: x + O[0] > snow.mid(z + O[2]) - 30, gone=9.3 + r.uniform(0, .8, n), g=13.)
for k in range(n): S.put(P[f'clod{k % 2}'], b + k, scale=r.uniform(.5, 1.1))
# --- the fountain: drops of fire, one wave after another ---
TOP = H0 + [0, 13.6 * BIG, 0]; n = 44; a = r.uniform(0, 2 * np.pi, n); w = r.uniform(1.5, 8.5, n); t0 = 2.25 + np.sort(r.uniform(0, 6.2, n)); v = np.stack([w * np.cos(a), r.uniform(14, 24, n), w * np.sin(a)], -1); G_ = 15.; b = len(S.pos)
for k in range(n):
    q = np.maximum(t - t0[k], 0); p = TOP + v[k] * q[:, None] - [0, 1, 0] * (.5 * G_ * q * q)[:, None]; u = v[k] - [0, 1, 0] * (G_ * q)[:, None]; low = ground(p[:, 0], p[:, 2]); alive = (t > t0[k]) & (p[:, 1] > low - 1); m = qmul(look(-u, (1, 0, .01)), quat((1, 0, 0), 90)); S.put(P['drop'], S.bones(p, alive * smooth(0, .12, q) * (1 - .35 * smooth(.8, 2.6, q)), m, light=1.15 - .30 * smooth(.5, 2.6, q)), scale=np.array([1, 1.35, 1]) * r.uniform(.8, 1.7))
# --- bombs: down on the run, one after another, after who burst the bubble; two or three come down beside them, to be seen
for k, (z, hit) in enumerate(FRONT(A_.follow(12, 58, 226, 21.5, .6), TRIG[1], {3: (252, 5.9), 5: (300, 6.6)})): A_.lob(P[f'bomb{k % 2}'], TOP, A_.line(z, (-9, 7, -3, 1, -14, -2, 10, -7, 4, -12, 8, -2)[k]), z, hit, min(2.3, hit - .95), 4.6, r.uniform(1.7, 2.2), say='BLASTED!', trail=EMBER, lie=min(3.2, 12.9 - hit), boom=1.25, snow_=(.62, .40, .36), smoke=SMOKE, sparks=FIRE, light=1.25)
for k, (aside, d, hit) in enumerate(((-21, 96, 2.5), (19, 150, 3.7), (-22, 205, 5.2), (21, 262, 7.))): A_.lob(P[f'bomb{k % 2}'], TOP, A_.line(TRIG[1] + d, aside), TRIG[1] + d, hit, min(2.1, hit - .95), 4.6, 2.3, say='BLASTED!', trail=EMBER, lie=1.5, boom=1.5, snow_=(.62, .40, .36), smoke=SMOKE, sparks=FIRE, light=1.25)
A_.struck(tint=FIRE); danger.report()
# --- fire in the column, light on everything, smoke that drifts off ---
for k in range(15): soft.add(TOP + [r.uniform(-1, 1), -1, r.uniform(-1, 1)], (r.uniform(-2.5, 2.5), r.uniform(18, 27), r.uniform(-2.5, 2.5)), 1.15 + k * .42, r.uniform(1.1, 1.6), 4.0, r.uniform(7, 10), .25, 14, .10, .92, FIRE if k % 2 else EMBER, .72)
soft.add(TOP + [0, 2, 0], (0, 0, 0), 1.0, 8.0, 14, 34, 1, 0, 0, 1., EMBER, .50, 3, 0); soft.add(TOP + [0, 9, 0], (0, 0, 0), 1.3, 7.2, 12, 26, 1, 0, 0, 1., FIRE, .38, 3, 0)
for k in range(13): soft.add(TOP + [r.uniform(-2, 2), 5, r.uniform(-2, 2)], (r.uniform(-7, -1), r.uniform(10, 15), r.uniform(-2, 5)), 1.3 + k * .55, r.uniform(3.6, 4.8), 6, r.uniform(17, 26), .55, -.6, 0, .02, SMOKE, .74, None, None, .75)
for x, z, s, t0 in SPOTS[1:]:
    for k in range(5): soft.add(lift(x, z, 13.8 * s), (r.uniform(-1.5, 1.5), r.uniform(11, 15), r.uniform(-1.5, 1.5)), t0 - .2 + k * .9, 1.3, 1.5, 3.6, .3, 13, .10, .92, FIRE, .75)
for k in range(6): soft.add(lift(12 * math.cos(k * 1.05), 12 * math.sin(k * 1.05), 1), (7 * math.cos(k * 1.05), 5, 7 * math.sin(k * 1.05)), 0.40 + .05 * k, 2.2, 4, 14, 1.4, 0, 0, 0, (.90, .74, .72), .8)
if 'near' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7); studio(NAME, trigger, S, soft, IM, [('t', (3.5, 5.0, -10), (0, 2.2, 0), 0, 50), ('t', (-6, 6, -6), (0, 1.6, 0), .3, 50), ('sc', (52, 9, -52), (0, 12, 0), 1.9, 70), ('sc', (52, 9, -52), (0, 14, 0), 3.4, 70), ('sc', (52, 9, -52), (0, 14, 0), 5.0, 70), ('sc', (24, 9, -24), (0, 13, 0), 4.2, 70)])
if 'look' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-2., -.5, .7, 1.6, 2.4, 3.2, 4.1, 5.0, 6.0), 'ember_ride.jpg')

# --- early on the run: the gong ---
TRIG2 = np.array([-7., 186.]); STAND2 = np.array([-19., float(snow(-19., 192.)), 192.]); YAW2 = 12.; O2 = np.array([-20., float(snow(-20., 330.)), 330.])
T2 = Show(25, 10); tt = T2.t; T2.put(P['gong'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)))); T2.put(P['disc'], T2.bones(np.tile([0., 6.75, 0], (T2.n, 1)), 1., quat((1, 0, 0), 34 * np.sin(tt * 4.6) * np.exp(-tt * .30) * smooth(0, .08, tt)), light=1 + 1.1 * np.exp(-tt * .5) * (tt > 0)))
B_ = Stage(NAME, O2, TRIG2, snow, 14., 20, mark=(1., .10, .0)); jets = [P['jet']]
wayx = lambda z, w: B_.line(z) if w < 0 or z < 345 else float(np.interp(z, (345, 400, 440, 480, 520), ((-46, -68, -73, -62, -34), (0, 0, 2, 7, 14), (48, 74, 83, 88, 94))[w]))
def spray(x, z, hit, stay, s): # fire that is thrown up and falls round the stem
    e = B_.on(x, z)
    for q in range(3): B_.soft.add(e + [0, 1.5, 0], (B_.r.uniform(-1.6, 1.6), 15 * s ** .5, B_.r.uniform(-1.6, 1.6)), hit - .05 + q * stay / 3, 1.05, 2.2 * s, 5.2 * s, .5, 15, .06, .92, FIRE if q else EMBER, .72)
    for q in range(8): a = q * .785 + x; B_.soft.add(e + [0, 7.5 * s, 0], (5.5 * math.cos(a), B_.r.uniform(3, 8), 5.5 * math.sin(a)), hit + .05 + q * stay / 9, 1.15, .75, .25, .4, 17, .08, 1., FIRE, 1., 3)
    B_.soft.add(e + [0, 5 * s, 0], (0, 0, 0), hit - .05, stay + .5, 9 * s, 12 * s, 1, 0, 0, 1., EMBER, .5, 3, 0); B_.soft.add(e + [0, 7 * s, 0], (-2, 6, 1), hit + .4, 2.6, 4 * s, 10 * s, .6, -.6, 0, .02, SMOKE, .6, None, None, .7)
_jet = B_.poke
def jet_(o, x, z, hit, stay, rr, s, *a, **kw): spray(x, z, hit, stay, s * B_.BY); return _jet(o, x, z, hit, stay, rr, s, *a, **kw)
B_.poke = jet_
for k, (z, hit) in enumerate(FRONT(B_.follow(17, 44, 238, 22., .3), TRIG2[1], {3: (104, 2.7), 7: (188, 4.7)})): w = (0, 1, 0, 2, 1)[k % 5]; B_.poke(jets, (B_.line(z, 2 if k == 3 else -1) if k in (3, 7) else wayx(z, w) + ((-8, 6, 15, -16, 2, 11, -4)[k % 7] if z < 345 else (-3, 4, 1)[k % 3])), z, max(hit, 1.9), 2.2, 3.6, B_.r.uniform(.76, .94), 9.8, 'SCORCHED!', light=1.3, wobble=3, boom=.9, snow_=(.72, .48, .42))
for k, (aside, d, hit) in enumerate(((-24, 62, 1.3), (25, 88, 1.9), (-27, 118, 2.7), (28, 142, 3.3), (-30, 160, 4.))): B_.poke(jets, B_.line(TRIG2[1] + d, aside), TRIG2[1] + d, hit, 1.6, 3.6, 1.1, 9.8, 'SCORCHED!', light=1.3, wobble=3, boom=1.2, snow_=(.72, .48, .42))
g2 = B_.on(STAND2[0], STAND2[2], 4.4); flash(B_.soft, g2, .02, 24, FIRE, .5); B_.struck(tint=FIRE); B_.danger.report()
if 'look' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7); studio(NAME + 'B', T2, B_.S, B_.soft, IM, [('t', (3, 5, -13), (0, 3.6, 0), 0, 50), ('sc', B_.on(-7, 215, 6), B_.on(-20, 260, 3), 2.6, 70)])
FEW = lambda A: setattr(A.soft, 'many', 34)
def still(T_, *q): return T_.bones(np.tile(np.array(q, float), (T_.n, 1)))
def spot(z, aside, off=0.): x = float(snow.mid(z)) + aside; return np.array([x, float(z)]), np.array([x + off, float(snow(x + off, z + 2)), z + 2.])

# --- the cinder apron: kick the little cone, and its bigger brothers let go of what they were cooking: glowing balls bound down beside you ---
TRIG3, STAND3 = spot(2532., 0., 12.); T3 = Show(25, 10); tt = T3.t; T3.put(P['kiln'], T3.bones(np.tile([0., 0, 0], (T3.n, 1)) + np.stack([.10 * np.sin(tt * 31) * np.exp(-tt * 1.6), 0 * tt, 0 * tt], -1), 1 + .10 * np.sin(np.clip(tt / .4, 0, 1) * np.pi), light=1 + .9 * np.exp(-tt * .9)))
O3 = np.array([float(snow.mid(2660.)), float(snow(snow.mid(2660.), 2660.)), 2660.]); C_ = Stage(NAME, O3, TRIG3, snow, 13., 20, mark=(1., .10, .0), seed=12); FEW(C_)
for k, (side, zc, lane, t0, z0, pace, z1) in enumerate(((-72, 2536, -20, .45, 2606, 27, 2772), (74, 2544, 21, .95, 2612, 26, 2778), (-86, 2640, -9, 2.2, 2702, 25, 2818), (84, 2636, 11, 3.0, 2706, 24, 2818), (-72, 2536, -27, 3.6, 2604, 24, 2760), (74, 2544, 28, 4.3, 2612, 24, 2764), (-86, 2640, 1, 5.4, 2710, 23, 2812))):
    s = (1.25, 1.0, 1.4, 1.1)[k % 4]; out = C_.on(snow.mid(zc) + side, zc, 4.); C_.roller(P[f'bomb{k % 2}'], 1.05 * s, lane, t0, out, z0, pace, z1, 11.5, say='ROLLED OVER!', scale=s, light=1.35, hop=.9, puffs_=k % 2 == 0)
    for q in range(4): C_.soft.add(out, (C_.r.uniform(-3, 3) - side * .05, C_.r.uniform(7, 11), C_.r.uniform(0, 5)), t0 + .04 * q, .9, .5, .18, .5, 15, .08, 1., FIRE, 1., 3)
C_.struck(tint=FIRE); C_.danger.report()

# --- the terraces: strike the organ of sinter, and its pipes come up through the snow one chord after another, each with a breath of steam ---
TRIG4, STAND4 = spot(2824., 4., 12.); T4 = Show(25, 10); tt = T4.t; T4.put(P['organ'], still(T4, 0, 0, 0))
O4 = np.array([float(snow.mid(3000.)), float(snow(snow.mid(3000.), 3000.)), 3000.]); D_ = Stage(NAME, O4, TRIG4, snow, 14., 20, mark=(.10, .62, 1.), seed=14); FEW(D_); STEAM = (.90, .95, 1.)
def breath(x, z, hit, stay):
    e = D_.on(x, z, 2.6)
    for q in range(2): D_.soft.add(e, (D_.r.uniform(-.8, .8), 11 - 3 * q, D_.r.uniform(-.8, .8)), hit + .02 + q * .32, 1.25, 1.0, 3.6, 1.1, -.4, 0, 0, STEAM, .7)
SIDE = (-13, 0, 13, -5, 7, -15, 15, 2, -9, 10)
for k, (z, hit) in enumerate(FRONT(D_.follow(20, 40, 260, 22., .35), TRIG4[1], {4: (128, 3.0), 9: (214, 5.0)})):
    x = D_.line(z, SIDE[k % 10]); D_.poke(P['pipes'], x, z, hit, .95, 2.7, 1., 3.7, 'STEAMED!', push=(0, 7), light=1.1, wobble=1.2, boom=.45, fire=(.45, .8, 1.), lead=1.7); breath(x, z, hit, .95)
for k in range(7): D_.soft.add([STAND4[0] - O4[0] + (k - 3) * 1.12, STAND4[1] - O4[1] + 5.6 - .62 * k, STAND4[2] - O4[2]], (0, 5, 0), .08 + .11 * k, 1.1, .5, 2.0, 1.2, -.3, 0, 0, STEAM, .7)
D_.struck(tint=(.35, .8, 1.)); D_.danger.report()

# --- the frozen lavafall: ring the glass bell, and the ribs over the pipe let go of their long tears of glass ---
TRIG5, STAND5 = spot(3266., 0., 13.); T5 = Show(25, 10); tt = T5.t; T5.put(P['gallows'], still(T5, 0, 0, 0)); T5.put(P['bell'], T5.bones(np.tile([.2, 4.85, 0.], (T5.n, 1)), 1., quat((0, 0, 1), 26 * np.sin(tt * 5.2) * np.exp(-tt * .28) * smooth(0, .08, tt)), light=1 + .8 * np.exp(-tt * .5)))
O5 = np.array([float(snow.mid(3440.)), float(snow(snow.mid(3440.), 3440.)), 3440.]); E_ = Stage(NAME, O5, TRIG5, snow, 14., 20, mark=(.10, .62, 1.), seed=15); FEW(E_); RIB = (3310.5, 3429.5, 3536.5, 3681.)
for k, (z, hit) in enumerate(FRONT(E_.follow(17, 46, 280, 24., .5), TRIG5[1], {3: (118, 2.9), 7: (232, 5.6)})):
    aside = (-6, 5, -16, 9, 0, 15, -10, 3, 18, -4, 11, -14, 6)[k % 13]; up = [q for q in RIB if 4 < z - q < 130] or [RIB[0]]; q = up[-1]; fly = min(1.5, hit - .7); src = E_.on(E_.line(q), q) + [aside * 1.5, 33., 0]; E_.lob(P['lance'], src, E_.line(z, aside), z, hit, fly, 2.9, 1.25, 11., 'SHARDS!', lie=1.5, push=6., light=1.25, sink=1.6, boom=.5, fire=(.45, .85, 1.), lead=1.8, turn=None)
    for w in range(3): a = w * 2.1 + k; E_.soft.add(E_.on(E_.line(z, aside), z, 1.), (6 * math.cos(a), E_.r.uniform(5, 9), 6 * math.sin(a)), hit, .8, .4, .15, .5, 16, .07, 1., (.55, .9, 1.), 1., 3)
E_.struck(tint=(.35, .8, 1.)); E_.danger.report()
if 'look' in ARG:
    light((1., .52, .28), (.50, .30, .42), 2.4, strength=.7)
    for nm, Q, TT, ST in (('C', C_, T3, STAND3), ('D', D_, T4, STAND4), ('E', E_, T5, STAND5)): Ride(NAME, Q.o, TT, ST, 0., Q.S, Q.soft, IM, snow.mid).pics((-1., .6, 1.8, 3., 4.4, 6.), f'ember_ride{nm}.jpg'); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.type == 'MESH' and o.name not in P]
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='ERUPTION!', sub='You burst the lava bubble')
save(NAME, O2, T2, B_.S, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='FIRE GEYSERS!', sub='You beat the fire gong', radius=9)
save(NAME, O3, T3, C_.S, C_.soft, C_.danger, 'C', ring=[TRIG3[0], float(snow(*TRIG3)), TRIG3[1]], at=list(STAND3), yaw=float(0), word='ROLLING FIRE!', sub='You kicked the cinder cone', radius=9)
save(NAME, O4, T4, D_.S, D_.soft, D_.danger, 'D', ring=[TRIG4[0], float(snow(*TRIG4)), TRIG4[1]], at=list(STAND4), yaw=float(-10), word='STEAM ORGAN!', sub='You struck the first note', radius=9)
save(NAME, O5, T5, E_.S, E_.soft, E_.danger, 'E', ring=[TRIG5[0], float(snow(*TRIG5)), TRIG5[1]], at=list(STAND5), yaw=float(0), word='GLASS RAIN!', sub='You rang the glass bell', radius=9)
