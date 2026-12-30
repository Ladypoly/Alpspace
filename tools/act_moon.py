"""Moon Drop: hit the red button and the rocket beside the run lifts off next to the riders in the air. Its first stage lets go, tumbles over the run in slow motion, opens its red petals and sets down on them beside the finish;
later it hops back to its pad and the ship comes down on top of it, so that it stands there again. blender -b --factory-startup --python tools/act_moon.py -- [bake] [look] [near] [more]
The last three (NEXT CHAIR!, GOOD MORNING!, CHEESE!) need output/moon/lift.json and sunflowers.json from the build."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Moon'; begin(); snow = Snow(NAME); W = json.load(open(ROOT + '/output/moon/rocket.json'))
PAD = np.array(W['pad']); O = PAD.copy(); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([W['ring'][0], W['ring'][2]]); STAND = np.array([W['desk'][0], float(snow(W['desk'][0], W['desk'][2])), W['desk'][2]]); YAW = -14.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
UP = (0, 1, 0); one = lambda S, p: np.tile(np.array(p, float), (S.n, 1)); G_ = 5.4

# --- paints ---
def seams(n, every=.37):  # plates riveted together: thin dark lines round and along
    z = n.math('FRACT', n.math('MULTIPLY', n.axis(2), every)); return n.ramp(z, (.0, 1.), (.018, 0.))
def coat(a, b, frost=.30):
    def f(n):
        c = n.mix(a, b, n.ramp(n.noise(1.3, 6., .6, n.at((1, 1, .22))), (.40, 0.), (.72, 1.))); c = n.mix(c, (.10, .10, .12), n.math('MULTIPLY', seams(n), .7)); c = n.mix(c, (.75, .72, .68), n.math('MULTIPLY', n.edge(.05), .55))
        return n.mix(c, (.80, .88, .97), n.math('MULTIPLY', n.ramp(n.noise(2.6, 7., .7), (.56, 0.), (.70, 1.)), frost))
    return f
def soot(n): c = n.ramp(n.noise(3., 7.), (.3, (.030, .028, .032)), (.7, (.105, .100, .105))); return n.mix(c, (.50, .47, .44), n.math('MULTIPLY', n.edge(.03), .9))
def bellm(n): z = n.math('MULTIPLY', n.axis(2), .38); c = n.ramp(n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(3.), .5), .25)), (.0, (.10, .08, .10)), (.35, (.32, .20, .24)), (.7, (.55, .40, .24)), (1., (.50, .48, .48))); return n.mix(c, (.03, .03, .035), n.math('MULTIPLY', n.ramp(n.math('FRACT', n.math('MULTIPLY', n.axis(2), 4.)), (.0, 1.), (.16, 0.)), .7))
def stripes(n): x = n.node('SeparateXYZ', 0, _0=n.node('TexCoord', 3)); f = n.math('FRACT', n.math('MULTIPLY', n.math('ADD', x, n.axis(2)), 1.25)); c = n.ramp(f, (.47, (.86, .50, .02)), (.53, (.025, .025, .03))); return n.mix(snowy(n, c, .80), (.55, .52, .48), n.math('MULTIPLY', n.edge(.03), .7))
WHITE, RED, DARK, BELL = paint('white', coat((.80, .81, .84), (.62, .64, .68))), paint('red', coat((.62, .030, .018), (.42, .018, .014), .22)), paint('dark', soot), paint('bellm', bellm); STRIPE = paint('stripe', stripes)
STEEL = paint('steel', lambda n: snowy(n, n.mix(n.ramp(n.noise(6., 6.), (.35, (.16, .165, .18)), (.7, (.34, .34, .36))), (.75, .74, .72), n.edge(.03)), .84)); WOOD = paint('wood', lambda n: snowy(n, n.mix(n.ramp(n.noise(3., 8., .62, n.at((.35, 3, 3)), .5), (.3, (.090, .040, .016)), (.7, (.33, .165, .070))), (.52, .32, .17), n.math('MULTIPLY', n.edge(.04), .8)), .78))
FIRE_ = paint('fire', lambda n: (n.ramp(n.math('ADD', n.math('MULTIPLY', n.axis(2), .075), 1.), (.0, (1., .16, .02)), (.45, (1., .46, .08)), (.85, (1., .84, .50)), (1., (.92, .96, 1.))), 1.)); BUTTON = paint('button', lambda n: (n.mix((.85, .020, .012), (1., .30, .20), n.math('MULTIPLY', n.edge(.12), .8)), .55))
WARM = paint('warm', lambda n: ((1., .66, .28), .95)); LAMPR = paint('lampr', lambda n: ((1., .06, .03), 1.)); LAMPG = paint('lampg', lambda n: ((.10, 1., .32), 1.)); PETAL = paint('petal', lambda n: ((.92, .93, .90), .12)); GOLD = paint('gold', lambda n: n.mix(n.ramp(n.noise(4.), (.3, (.55, .30, .045)), (.7, (.86, .56, .13))), (1., .85, .5), n.math('MULTIPLY', n.edge(.05), .9)))

# --- the rocket: foot at 0, up along Blender's z ---
def flower(r, at, turn):  # an edelweiss: nine narrow leaves, a golden heart
    P = []
    for k in range(9): L = r * (1. if k % 2 else .80); q = [(0, 0), (.16 * L, .28 * L), (.13 * L, .62 * L), (0, L), (-.13 * L, .62 * L), (-.16 * L, .28 * L)]; P.append(shift(obj('leaf', plate(q, .10, 0), PETAL), (0, 0, 0), Ry(k * 40)))
    P += [shift(obj('h', lathe([(.09 * r, 0), (.07 * r, .10), (0, .13)], 8), GOLD), (.13 * r * math.cos(a), -.05, .13 * r * math.sin(a)), Rx(90)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]; return shift(join('flower', P), at, turn)
def first():
    seg = 26; P = [obj('t0', lathe([(2.35, 2.9), (2.66, 3.3), (2.74, 4.2), (2.74, 9.4)], seg), RED), obj('t1', lathe([(2.80, 9.4), (2.86, 9.6), (2.86, 10.0), (2.80, 10.2)], seg), DARK), obj('t2', lathe([(2.74, 10.2), (2.74, 15.4), (2.74, 20.6)], seg, False), WHITE), obj('t3', lathe([(2.80, 20.6), (2.86, 20.8), (2.86, 21.2), (2.74, 21.4), (2.62, 22.3), (2.30, 22.3), (2.2, 21.2), (0, 21.0)], seg, False), DARK)]
    for k in range(4):
        a = math.pi / 2 * k; P += [obj('duct', tube([(2.86 * math.cos(a), 2.86 * math.sin(a), h) for h in (4.4, 10., 16., 20.4)], .17, 7), DARK), obj('gimbal', tube([(1.25 * math.cos(a), 1.25 * math.sin(a), 3.2), (1.25 * math.cos(a), 1.25 * math.sin(a), 2.5)], .36, 8), STEEL), shift(obj('bell', lathe([(.34, 2.55), (.56, 2.05), (.84, 1.30), (1.02, .55), (.96, .55), (.78, 1.25), (.50, 1.95), (.2, 2.3)], 16, False), BELL), (1.25 * math.cos(a), 1.25 * math.sin(a), 0))]
    for k, h in enumerate((12.1, 13.0, 18.7)): P.append(obj('band', lathe([(2.755, h), (2.79, h + .05), (2.79, h + (.45 if k < 2 else .9)), (2.755, h + (.5 if k < 2 else .95))], seg, False), RED))
    P.append(flower(1.65, (0, -2.80, 15.8), Matrix())); P.append(flower(1.65, (0, 2.80, 15.8), Rz(180))); P.append(flower(1.65, (-2.80, 0, 15.8), Rz(-90))); return flat(join('first', P), 40)
def second():
    seg = 26; P = [obj('s0', lathe([(1.5, 22.5), (2.40, 23.0), (2.60, 23.7), (2.62, 28.0)], seg), WHITE), obj('s1', lathe([(2.68, 28.0), (2.74, 28.2), (2.74, 28.6), (2.68, 28.8)], seg), RED), obj('s2', lathe([(2.62, 28.8), (2.56, 31.4), (2.38, 33.4)], seg, False), WHITE), obj('s3', lathe([(2.38, 33.4), (2.05, 35.2), (1.45, 37.2), (.72, 39.0), (.16, 40.2), (.10, 40.4)], seg), RED), obj('s4', tube([(0, 0, 40.2), (0, 0, 42.6)], [.09, .03], 6), STEEL), shift(obj('bell2', lathe([(.34, 2.55), (.56, 2.05), (.90, 1.20), (1.2, .30), (1.1, .30), (.78, 1.25), (.50, 1.95), (.2, 2.3)], 16, False), BELL), (0, 0, 20.4))]
    for k in range(8):
        a = k * math.pi / 4 + .39; m = Rz(math.degrees(a)) @ Ry(90 - 6); at = (2.49 * math.cos(a), 2.49 * math.sin(a), 30.9); P += [shift(obj('rim', lathe([(.74, -.06), (.74, .10), (.56, .13), (.52, .02)], 14, False), GOLD), at, m), shift(obj('pane', lathe([(.55, .03), (0, .06)], 14, False), WARM), at, m)]
    for k in range(3): a = k * 2 * math.pi / 3 + .3; line = np.array([(2.5, 24.0), (3.6, 23.4), (4.6, 22.2)]); P.append(shift(flat(obj('fin', plate([(2.4, 27.2), (4.7, 23.2), (4.7, 21.9), (2.4, 23.6)], .22, .06), RED), 30), (0, 0, 0), Rz(math.degrees(a))))
    return flat(join('second', P), 40)
def leg():  # one petal: hinge at 0, hanging down along -z and outwards along x
    o = [(.05, 0., .30), (.65, -4.2, 1.22), (1.45, -8.2, 1.20), (2.35, -10.9, .72), (2.75, -11.35, .50)]; bm = bmesh.new(); R = []
    for x, z, w in o: R.append([bm.verts.new(q) for q in ((x + .05, 0, z), (x - .10, w, z), (x - .34, w * .92, z), (x - .30, 0, z), (x - .34, -w * .92, z), (x - .10, -w, z))])
    for a, b in zip(R, R[1:]): [bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i])) for i in range(6)]
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p = flat(obj('p', bm, RED), 30); return join('leg', [p, shift(obj('pad', lathe([(.72, -.16), (.80, -.04), (.45, .22), (.2, .3)], 12), DARK), (2.55, 0, -11.35)), obj('strut', tube([(-.2, 0, -5.6), (1.05, 0, -7.6)], .12, 6), STEEL)])
def plume(): return obj('plume', lathe([(0, -15.), (.45, -12.2), (.95, -8.4), (1.25, -4.4), (1.15, -1.6), (.85, 0), (0, .25)], 12, False), FIRE_)

# --- the desk: a carved mountain desk with one very big button ---
def desk():
    P = [obj('foot', lathe([(1.95, -1.2), (1.95, .10), (1.75, .28), (1.55, .30)], 8), STEEL), flat(obj('post', lathe([(1.10, .28), (.92, .6), (.86, 1.25), (1.05, 1.7)], 8), WOOD), 25)]
    for k in range(8): a = math.pi / 8 + k * math.pi / 4; P.append(shift(flat(obj('st', box((.16, .10, 1.35), (0, 0, 1.0), .03, 1), RED), 30), (.98 * math.cos(a), .98 * math.sin(a), 0), Rz(math.degrees(a) + 90)))
    top = Matrix.Translation((0, 0, 2.25)) @ Rx(38); T = lambda o: shift(o, turn=top); P += [T(flat(obj('case', box((3.5, 2.9, .75), (0, 0, 0), .14, 2), WOOD), 30)), T(flat(obj('face', box((3.2, 2.6, .10), (0, 0, .40), .04, 1), STRIPE), 30)), T(flat(obj('plate', lathe([(1.18, .44), (1.18, .55), (1.02, .62), (.94, .50)], 24, False), STEEL), 30))]
    for x, y in ((-1.4, 1.1), (1.4, 1.1), (-1.4, -1.1), (1.4, -1.1)): P.append(shift(obj('bolt', lathe([(.12, .44), (.12, .52), (.05, .56)], 6), STEEL), turn=top @ Matrix.Translation((x, y, 0))))
    P.append(obj('mast', tube([(0, 1.35, 1.6), (0, 1.55, 3.4), (0, 1.55, 7.3)], .13, 8), STEEL)); P.append(flat(obj('board', box((1.15, .32, 3.1), (0, 1.40, 5.7), .10, 2), DARK), 30))
    for h in (6.65, 5.7, 4.75): P.append(shift(obj('hood', lathe([(.44, 0), (.44, .30), (.37, .30), (.37, .02)], 14, False), STEEL), (0, 1.24, h), Rx(90)))
    P.append(shift(flat(obj('roof', plate([(-1.0, 0), (0, .62), (1.0, 0), (1.0, .13), (0, .78), (-1.0, .13)], .95, .02), RED), 30), (0, 1.40, 7.28))); return join('desk', P)
def knob(): return obj('knob', lathe([(.90, 0), (.92, .30), (.86, .48), (.62, .62), (.30, .68), (0, .70)], 24, False), BUTTON)
lens = lambda name, m: obj(name, lathe([(.36, 0), (.30, .10), (.16, .17), (0, .19)], 12, False), m)
def rime(k): return flat(obj(f'rime{k}', chunk((1.6, .30, 1.3), 40 + k, .35, 12), PETAL), 25)
def meteor(seed): # a lump of moon and iron, pitted by where it has been, glowing where it is broken
    q = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); c = q.normal(size=(17, 3)); c /= np.linalg.norm(c, axis=1)[:, None]; w = q.uniform(.40, .85, 17); up = np.where(np.arange(17) < 7, .8, -1.1) * q.uniform(.12, .27, 17)
    for v in bm.verts: n = np.array(v.co); d = np.linalg.norm(c - n, axis=1) / w; k = .94 + float(np.sum(np.clip(1 - d * d, 0, 1) * up)) + .03 * math.sin(8 * n[0] + 7 * n[1]) * math.cos(9 * n[2]); v.co = Vector(n * k * [1.22, 1.0, .92])
    return modify(obj(f'meteor{seed}', bm, METEOR), 'DECIMATE', ratio=.62)
def meteorp(n): # a black crust burnt on the way down; it has split in a few places, and there it glows
    big = n.ramp(n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.node('VectorMath', 0, dict(operation='ADD'), _0=n.at(), _1=n.node('VectorMath', 0, dict(operation='SCALE'), _0=n.node('TexNoise', 1, Scale=2.6, Detail=5.), Scale=.55)), Scale=1.25), (.0, 1.), (.028, .8), (.07, .12), (.13, 0.)); some = n.ramp(n.noise(1.4, 3.), (.44, 0.), (.60, 1.)); c = n.math('MULTIPLY', big, some)
    b = n.mix(n.ramp(n.noise(3.4, 9., .72), (.28, (.020, .016, .018)), (.55, (.085, .064, .058)), (.78, (.23, .18, .155))), (.42, .30, .22), n.math('MULTIPLY', n.edge(.06), .55)); return n.mix(b, n.ramp(c, (.0, (.8, .05, .0)), (.45, (1., .22, .02)), (1., (1., .62, .20))), n.ramp(c, (.05, 0.), (.35, 1.))), n.math('ADD', .04, n.math('MULTIPLY', c, .96))
METEOR = paint('meteor', meteorp)
def ice(seed): # a slab of ice that broke off, with sharp edges, bubbles and cracks in it
    q = np.random.default_rng(seed); bm = chunk((1.25, .95, .78), seed, .22, 34); return flat(modify(obj(f'ice{seed}', bm, ICE), 'BEVEL', width=.045, segments=1, limit_method='ANGLE', angle_limit=.5), 30)
def icep(n): c = n.ramp(n.noise(1.5, 7., .62, None, .8), (.30, (.10, .30, .48)), (.52, (.34, .62, .80)), (.74, (.80, .92, .98))); k = n.ramp(n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.at(), Scale=1.4), (.0, 1.), (.03, 0.)); return n.mix(n.mix(c, (.90, .97, 1.), n.math('MULTIPLY', k, .7)), (.95, .99, 1.), n.math('MULTIPLY', n.edge(.07), .9)), .22
ICE = paint('ice', icep)
def mount(): # what the big dish turns on: three feet, a drum, a fork
    P = [flat(obj('drum', lathe([(1.15, .9), (1.25, 1.1), (1.25, 1.9), (1.05, 2.1), (.7, 2.2), (.62, 2.9)], 18), STEEL), 35), flat(obj('band', lathe([(1.28, 1.35), (1.31, 1.4), (1.31, 1.6), (1.28, 1.65)], 18, False), RED), 35)]
    for k in range(3): a = 2.094 * k + .5; c, s = math.cos(a), math.sin(a); P += [obj('leg', tube([(1. * c, 1. * s, 1.6), (2.2 * c, 2.2 * s, .75), (2.7 * c, 2.7 * s, -.6)], [.24, .20, .17], 8), STEEL), shift(flat(obj('pad', lathe([(.75, -.1), (.80, .06), (.5, .22), (.2, .28)], 12), DARK), 35), (2.62 * c, 2.62 * s, 0)), obj('brace', tube([(.3 * c, .3 * s, .75), (2.1 * c, 2.1 * s, .55)], .08, 6), STEEL)]
    for s in (-1, 1): P.append(flat(obj('arm', plate([(s * .55, 2.7), (s * 1.0, 3.1), (s * 1.0, 4.7), (s * .72, 4.9), (s * .72, 3.3), (s * .3, 2.9)], .55, .05), WHITE), 30))
    return join('mount', P)
def dish(): # looks along -y (towards who comes), its pivot at 0
    n = 26; pro = [(.0, .0), (.9, .10), (1.8, .40), (2.7, .92), (3.35, 1.45), (3.42, 1.42), (3.42, 1.32), (2.7, .74), (1.8, .22), (.9, -.10), (.45, -.35), (.45, -.8), (0, -.85)]
    P = [flat(obj('bowl', lathe(pro, n, False), WHITE), 40)]
    for k in range(13): a = k * 2 * math.pi / 13; P.append(shift(flat(obj('rib', plate([(.5, -.42), (3.2, 1.20), (3.2, 1.05), (1.7, -.10), (.5, -.75)], .07, 0), STEEL), 30), turn=Rz(math.degrees(a))))
    P.append(flat(obj('rim', lathe([(3.36, 1.40), (3.50, 1.42), (3.52, 1.52), (3.38, 1.54)], n, False), RED), 35))
    for k in range(3): a = k * 2.094 + .4; P.append(obj('strut', tube([(2.5 * math.cos(a), 2.5 * math.sin(a), .85), (.22 * math.cos(a), .22 * math.sin(a), 3.1)], .06, 6), DARK))
    P += [flat(obj('horn', lathe([(.34, 2.75), (.40, 2.9), (.24, 3.2), (.24, 3.6), (.12, 3.75), (0, 3.78)], 14), RED), 35), obj('eye', lathe([(0, 2.70), (.26, 2.74), (.33, 2.80)], 14, False), WARM)]
    P.append(flat(obj('hinge', lathe([(.42, -1.25), (.55, -1.05), (.55, -.75), (.42, -.6)], 14), DARK), 35)); o = shift(join('dish', P), (0, 0, 1.15)); return shift(o, turn=Rx(90))
# --- further down (since the run is long): the chair lift to the planet, the field of sunflowers, the cheese ---
def seat(near):  # hangs from its rope at 0, looks along +y
    if not near: return flat(join('seatf', [obj('r', tube([(0, 0, 0), (0, -.3, -2.2)], .07, 4), RED), obj('s', box((1.5, .55, .12), (0, .1, -3.2), .0, 1), WOOD), obj('b', box((1.5, .09, .7), (0, -.31, -2.75), .0, 1), WOOD)]), 30)
    P = [flat(obj('grip', box((.16, .55, .22), (0, 0, .02), .03, 1), DARK), 30), obj('rod', tube([(0, 0, 0), (0, -.05, -.5), (0, -.32, -1.6), (0, -.32, -2.2)], .055, 7), RED)]
    for s in (-1, 1): P += [obj('side', tube([(0, -.32, -2.2), (s * .55, -.32, -2.22), (s * .72, -.32, -2.36), (s * .74, -.26, -3.0), (s * .74, .05, -3.28), (s * .74, .52, -3.26)], .045, 6), RED), obj('arm', tube([(s * .74, -.28, -2.72), (s * .76, .46, -2.70), (s * .60, .56, -2.74)], .032, 5), STEEL)]
    P += [flat(obj('slat', box((1.46, .095, .05), (0, .02 + k * .115, -3.20), .012, 1), WOOD), 30) for k in range(5)] + [flat(obj('back', box((1.46, .045, .12), (0, -.31, -3.0 + k * .16), .012, 1), WOOD), 30) for k in range(4)]
    return join('seat', P)
def gate():  # a ticket gate of the chair lift: whoever rides through the ring sets its arms turning
    P = [flat(obj('foot', lathe([(.85, -1.4), (.85, .08), (.70, .20), (.42, .24)], 14), STEEL), 35), flat(obj('case', box((.95, .75, 1.7), (0, 0, 1.05), .10, 2), RED), 30), flat(obj('cap', box((1.12, .92, .16), (0, 0, 1.98), .05, 2), DARK), 30), flat(obj('slot', box((.42, .06, .10), (0, -.38, 1.55), .02, 1), STEEL), 30), obj('mast', tube([(0, .1, 2.0), (0, .1, 3.5)], .07, 8), STEEL), flat(obj('sign', box((1.7, .14, .95), (0, .1, 3.85), .06, 2), WOOD), 30), flat(obj('rim', box((1.5, .16, .10), (0, .1, 4.36), .03, 1), RED), 30), flower(.40, (0, .02, 3.85), Matrix())]
    return join('gate', P)
def arms(): return flat(join('arms', [obj('hub', lathe([(0, -.22), (.24, -.20), (.27, 0), (.24, .20), (0, .22)], 12), DARK)] + [obj('arm', tube([(0, 0, 0), (1.15 * math.cos(a), 1.15 * math.sin(a), .55)], .065, 8), STEEL) for a in (0, 2.094, 4.189)]), 40)
def lump(k): return flat(obj(f'lump{k}', chunk((1.35, 1.15, 1.0), 60 + k, .30, 26), PETAL), 45)
def clock():  # an old alarm clock as high as two riders, standing in the snow
    R_ = 1.75; P = [shift(flat(obj('body', lathe([(R_ * .90, -.62), (R_, -.50), (R_ + .03, .42), (R_ + .12, .50), (R_ + .12, .66), (R_ - .10, .70), (R_ - .14, .52), (0, .52)], 32, False), RED), 35), (0, 0, 2.55), Rx(90)), shift(obj('back', lathe([(0, .74), (R_ * .6, .70), (R_ * .90, .62)], 28, False), DARK), (0, 0, 2.55), Rx(-90)), shift(obj('dial', lathe([(R_ - .13, .54), (0, .56)], 28, False), PETAL), (0, 0, 2.55), Rx(90))]
    for k in range(12): a = k * math.pi / 6; b = .26 if k % 3 else .40; P.append(shift(obj('tick', box((.09 if k % 3 else .14, .05, b), (0, -.585, R_ - .22 - b / 2), .0, 1), DARK), (0, 0, 2.55), Ry(math.degrees(a))))
    for s in (-1, 1): P += [obj('leg', tube([(s * .9, 0, 1.25), (s * 1.35, 0, .2), (s * 1.45, 0, -.7)], [.13, .11, .09], 8), GOLD), shift(flat(obj('bell', lathe([(.78, 0), (.80, .08), (.77, .24), (.70, .42), (.58, .57), (.42, .68), (.22, .75), (0, .78)], 32), GOLD), 60), (s * 1.02, 0, 4.12), Ry(s * 33)), obj('stem', tube([(s * .80, 0, 3.8), (s * 1.02, 0, 4.15)], .09, 6), DARK)]
    P.append(obj('grip', tube([(-.95 * math.cos(q * math.pi / 14), 0, 4.75 + .83 * math.sin(q * math.pi / 14)) for q in range(15)], .08, 10), STEEL)); return join('clock', P)
def beater(): return join('beater', [obj('rod', tube([(0, 0, 0), (0, 0, .95)], .05, 6), STEEL), obj('head', lathe([(0, .72), (.17, .76), (.21, .92), (.17, 1.08), (0, 1.12)], 12), DARK)])
def hand(L, w): return flat(obj('hand' + str(int(L * 10)), plate([(-w, -.18), (w, -.18), (w * 1.3, L * .72), (0, L), (-w * 1.3, L * .72)], .05, 0), DARK), 30)
def bloom():  # a young sunflower, as high as a rider: it comes up out of the snow
    P = [obj('stem', tube([(0, .1, -1.2), (.12, .05, .4), (-.05, 0, 1.5), (0, -.12, 2.5)], [.13, .11, .09, .08], 8), GREEN_)]
    for s, h in ((1, .7), (-1, 1.3)): P.append(shift(obj('lf', plate([(0, 0), (.35, .30), (.95, .42), (1.35, .18), (.85, .02)], .06, 0), GREEN_), (0, 0, h), Rz(0 if s > 0 else 180)))
    head = [shift(obj('heart', lathe([(0, -.16), (.42, -.12), (.50, .04), (.40, .16), (0, .20)], 16), SEEDS), turn=Rx(90))]
    for k in range(13): head.append(shift(obj('pt', plate([(-.10, .42), (.10, .42), (.20, .95), (0, 1.32), (-.20, .95)], .05, 0), GOLD), (0, .02 * (k % 2), 0), Ry(k * 360 / 13)))
    return join('bloom', P + [shift(join('hd', head), (0, -.2, 2.75), Rx(-12))])
def crumb(k):  # a piece of the cheese, bitten out: hollows where its holes were
    q = np.random.default_rng(80 + k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); c = q.normal(size=(8, 3)); c /= np.linalg.norm(c, axis=1)[:, None]; w = q.uniform(.38, .72, 8); pl = q.normal(size=(6, 3)); pl /= np.linalg.norm(pl, axis=1)[:, None]
    for v in bm.verts:
        n = np.array(v.co); r_ = min([1.] + [.74 / max(float(n @ p), 1e-6) for p in pl if n @ p > .3]); d = np.linalg.norm(c - n, axis=1) / w; v.co = Vector(n * r_ * (1 - .42 * float(np.sqrt(np.clip(1 - d * d, 0, 1)).max())) * [1.25, 1., .85])
    return flat(modify(obj(f'crumb{k}', bm, CHEESE_), 'DECIMATE', ratio=.55), 38)
def camera_():  # an old box camera on its three legs, looking up the run at who comes
    P = [flat(obj('box', box((1.7, 1.1, 1.5), (0, .5, 3.1), .06, 2), WOOD), 30), flat(obj('front', box((1.35, .16, 1.25), (0, -.95, 3.1), .05, 2), WOOD), 30), flat(obj('edge', box((1.8, .12, 1.6), (0, 1.0, 3.1), .05, 1), DARK), 30)]
    P += [flat(obj('fold', box((1.25 - .10 * (k % 2), .13, 1.12 - .10 * (k % 2)), (0, -.80 + k * .125, 3.1), .02, 1), DARK), 30) for k in range(7)]
    P += [shift(flat(obj('lens', lathe([(.50, 0), (.52, .10), (.42, .14), (.42, .46), (.48, .50), (.48, .60), (.36, .60), (.33, .42), (0, .40)], 22, False), GOLD), 35), (0, -1.02, 3.1), Rx(90)), flat(obj('plate', lathe([(.55, 2.1), (.60, 2.18), (.60, 2.30), (.3, 2.36)], 14), STEEL), 35)]
    for k in range(3): a = 2.094 * k + .52; P.append(obj('leg', tube([(.3 * math.cos(a), .3 + .3 * math.sin(a), 2.2), (1.05 * math.cos(a), .3 + 1.05 * math.sin(a), .6), (1.45 * math.cos(a), .3 + 1.45 * math.sin(a), -.8)], [.10, .085, .07], 7), WOOD))
    P += [shift(flat(obj('dish', lathe([(.12, 0), (.62, .22), (.80, .55), (.76, .56), (.58, .28), (0, .10)], 20, False), STEEL), 35), (1.35, -.1, 4.45), Rx(90)), obj('pole', tube([(1.05, .3, 3.5), (1.35, .15, 3.9), (1.35, .05, 4.4)], .06, 6), DARK)]; return join('camera', P)
GREEN_ = paint('green', lambda n: n.mix(n.ramp(n.noise(5., 5.), (.35, (.055, .13, .028)), (.7, (.13, .27, .06))), (.34, .46, .16), n.math('MULTIPLY', n.edge(.04), .7)))
SEEDS = paint('seeds', lambda n: n.mix(n.ramp(n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.at(), Scale=9.), (.0, (.018, .010, .006)), (.10, (.11, .058, .026))), (.42, .22, .07), n.math('MULTIPLY', n.edge(.05), .8)))
CHEESE_ = paint('cheese', lambda n: n.mix(n.ramp(n.noise(1.8, 6., .6), (.3, (.70, .36, .045)), (.7, (.93, .60, .13))), (1., .82, .42), n.math('MULTIPLY', n.edge(.06), .8)))
PANEL = paint('panel', lambda n: n.mix(n.mix((.012, .035, .13), (.03, .10, .30), n.ramp(n.noise(3.), (.3, 0.), (.7, 1.))), (.62, .72, .86), n.math('MAXIMUM', n.ramp(n.math('FRACT', n.math('MULTIPLY', n.axis(0), 3.1)), (.0, 1.), (.06, 0.)), n.ramp(n.math('FRACT', n.math('MULTIPLY', n.axis(2), 3.1)), (.0, 1.), (.06, 0.)))))
def head():  # a grown flower's face, its hinge at 0, looks along +y
    P = [shift(obj('cup', lathe([(0, -.62), (.75, -.55), (1.25, -.25), (1.42, .05), (1.36, .24)], 20, False), GREEN_), turn=Rx(-90)), shift(obj('face', lathe([(1.36, .22), (1.16, .34), (.80, .30), (.42, .20), (0, .16)], 20, False), SEEDS), turn=Rx(-90))]
    for k in range(13):
        a = Ry(k * 360 / 13); b = Ry((k + .5) * 360 / 13); P += [shift(obj('f', plate([(-.30, 1.25), (.30, 1.25), (.56, 2.62), (0, 3.08), (-.56, 2.62)], .06, 0), GOLD), (0, -.02, 0), a), shift(obj('p', plate([(-.23, 1.32), (.23, 1.32), (.47, 2.56), (-.47, 2.56)], .03, 0), PANEL), (0, .035, 0), a), shift(obj('q', plate([(-.24, 1.25), (.24, 1.25), (.48, 2.40), (0, 2.82), (-.48, 2.40)], .05, 0), GOLD), (0, -.16, 0), b)]
    return flat(join('head', P), 35)
P = dict(ice0=ice(0), ice1=ice(1), meteor1=meteor(1), meteor2=meteor(2), mount=mount(), dish=dish(), first=first(), second=second(), leg=leg(), plume=plume(), desk=desk(), knob=knob(), lensr=lens('lensr', LAMPR), lensg=lens('lensg', LAMPG), rime0=rime(0), rime1=rime(1), seat=seat(True), seatf=seat(False), gate=gate(), arms=arms(), lump0=lump(0), lump1=lump(1), clock=clock(), beater=beater(), hand7=hand(.72, .09), hand12=hand(1.15, .07), bloom=bloom(), head=head(), crumb0=crumb(0), crumb1=crumb(1), camera=camera_()); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(first=.52, second=.52, leg=.62, plume=.22, desk=1.15, knob=1.2, ice0=1.4, ice1=1.4, meteor1=1.1, meteor2=1.1, mount=.8, dish=.8, lensr=.9, lensg=.9, rime0=.45, rime1=.45, seat=.7, seatf=.3, gate=1., arms=.8, lump0=.6, lump1=.6, clock=1., beater=.7, hand7=.7, hand12=.7, bloom=.9, head=.6, crumb0=1., crumb1=1., camera=.9), ao=.6, reach=1.5)
ROPEUV = np.array(P['hand12'].data.uv_layers[0].data[0].uv) * .5 + np.array(P['hand12'].data.uv_layers[0].data[2].uv) * .5  # one dark spot of the sheet

# --- the rocket on bones: anywhere, tilted anyhow, its petals more or less folded ---
HINGE, FOLD = np.array([2.72, 11.45, 0.]), 12.5
def body(S, at, turn, seen, fold, home, light=1.):
    b = S.bones(at, seen, turn, home, light); S.put(P['first'], b)
    for k in range(4):
        a = quat(UP, 45. + 90 * k); arm = qmul(turn, a); S.put(P['leg'], S.bones(at + qrot(arm, HINGE), seen, qmul(arm, quat((0, 0, 1), -FOLD * np.asarray(fold))), home))
def ship(S, at, turn, seen, home, light=1.): S.put(P['second'], S.bones(at, seen, turn, home, light))

# --- the trigger: 0 struck, 25 ready again. The rocket that stands and waits belongs to it, for the show is not there while nothing happens ---
V_ = View(NAME, STAND)
def from_desk(p):  # a point of the straight mountain as the desk sees it on the bent one
    rel = V_.at(np.asarray(p, float) - STAND); return qrot(quat(UP, -(YAW + float(V_.yaw(np.zeros(3))))), rel)
T = Show(25, 10); t = T.t; still = one(T, (0, 0, 0)); T.put(P['desk'], T.bones(still)); tilt = quat((1, 0, 0), -38.); ax = qrot(tilt, np.array([0, 1., 0])); push = .34 * smooth(0, .1, t) * (1 - smooth(21.5, 24.5, t)); T.put(P['knob'], T.bones(np.array([0, 2.25, 0]) + ax * (.50 - push)[:, None], 1, tilt, still, light=1.25 - .95 * smooth(0, .3, t) * (1 - smooth(23.5, 24.6, t))))
face = quat((1, 0, 0), -90.)
for k, h in enumerate((6.65, 5.7, 4.75)):  # three, two, one: red lamps; all green while it flies
    on = np.where((t >= .1 + .5 * k) & (t < 1.7), 1.6, np.where(t < 1.7, .12, 0)); red = T.bones(one(T, (0, h, 1.22)), ((t < 1.7) | (t > 24.)) * 1., face, still, light=np.maximum(on, .12)); T.put(P['lensr'], red); T.put(P['lensg'], T.bones(one(T, (0, h, 1.22)), ((t >= 1.7) & (t <= 24.)) * 1., face, still, light=1.4))
there = one(T, from_desk(PAD)); turned = quat(UP, float(V_.yaw(PAD - STAND) - V_.yaw(np.zeros(3))) - YAW); here = ((t < .05) | (t > 24.55)) * 1.; body(T, there, np.tile(turned, (T.n, 1)), here, 0, there); ship(T, there, np.tile(turned, (T.n, 1)), here, there); trigger = T

# --- the flight ---
A_ = Stage(NAME, O, TRIG, snow, 24.8, 20, mark=(.35, .75, 1.)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; r = np.random.default_rng(6); GO, SEP, DOWN, HOP, BACK = 1.7, 5.2, 10.6, 15.6, 21.2; CR = np.array([0, 11.5, 0.]); AC = np.array([-1.7, 6.6, 3.5]); LAND = np.array(W['land']) - O; LAND[1] = max(float(ground(LAND[0] + a, LAND[2] + b)) for a in (-5, 0, 5) for b in (-5, 0, 5)) + .25
def herm(p0, v0, p1, v1, a, b, t): d = b - a; u = np.clip((np.asarray(t, float) - a) / d, 0, 1)[..., None]; return (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * d * v0 + (3 * u ** 2 - 2 * u ** 3) * p1 + (u ** 3 - u ** 2) * d * v1
def climb(t): q = np.maximum(np.asarray(t, float) - GO, 0); shake = .05 * np.sin(t * 47) * (t > .9) * (t < 2.4); return AC * (.5 * q ** 2 * smooth(0, .8, q) ** .5)[..., None] + np.stack([shake, 0 * q, .7 * shake], -1)
lean = quat(np.cross(UP, AC), np.degrees(np.arccos(AC[1] / np.linalg.norm(AC))) * smooth(GO + .4, SEP - .6, t)); P0, V0 = climb(np.array([SEP]))[0], (climb(np.array([SEP]))[0] - climb(np.array([SEP - .02]))[0]) / .02
HIGH = LAND + [0, 11., 0]; one_ = np.where((t < SEP)[:, None], climb(t), np.where((t < 9.1)[:, None], herm(P0, V0 * .82, HIGH, np.array([-2., -10., 1.]), SEP, 9.1, t), herm(HIGH, np.array([-2., -10., 1.]), LAND, np.array([0, -.6, 0]), 9.1, DOWN, t)))
hop0, hop1 = LAND + [0, 34, 0], np.array([0, 26., 0]); hop = np.where((t < 17.2)[:, None], herm(LAND, np.zeros(3), hop0, np.array([12., 24, -22]), HOP, 17.2, t), np.where((t < 19.8)[:, None], herm(hop0, np.array([12., 24, -22]), hop1, np.array([0, -15., 0]), 17.2, 19.8, t), herm(hop1, np.array([0, -15., 0]), np.zeros(3), np.array([0, -.5, 0]), 19.8, BACK, t))); pos1 = np.where((t < HOP)[:, None], one_, hop)
spin = quat((-.42, 0, .91), 360 * smooth(SEP + .15, 9.0, t)); nod = quat((.75, 0, .66), 13 * smooth(HOP + .3, 17., t) * (1 - smooth(17., 18.2, t)) - 11 * smooth(18., 19., t) * (1 - smooth(19., 20.3, t)))
fade = 1 - smooth(SEP, 8.6, t); lean1 = quat(np.cross(UP, AC), np.degrees(np.arccos(AC[1] / np.linalg.norm(AC))) * smooth(GO + .4, SEP - .6, t) * fade); turn1 = qmul(nod, qmul(spin, lean1))
def about(at, turn): return at + (CR - qrot(turn, np.broadcast_to(CR, at.shape))) * (smooth(SEP, SEP + 1., t) * 1.)[:, None]  # it tumbles round its middle, not round its foot
at1 = about(pos1, turn1); mid1 = at1 + qrot(turn1, np.broadcast_to(CR, at1.shape)); fold = smooth(2.9, 3.8, t) * (1 - smooth(7.9, 8.9, t)) + smooth(16.2, 17., t) * (1 - smooth(18.6, 19.5, t)); body(S, at1, turn1, 1., fold, mid1)
# the ship: on by itself, over towards the great planet; hours later (for us: seconds) it comes home
OUT_ = np.array([.62, .55, .56]); q = np.maximum(t - SEP, 0); w = smooth(0, 3.5, q)[:, None]; far = P0 + V0 * q[:, None] + (np.array([0, 9., 3.]) * (1 - w * .6) + OUT_ * 22 * w) * (.5 * np.maximum(q - .5, 0) ** 2)[:, None]; home0 = np.array([26., 175., 40.]); homec = np.where((t < 22.2)[:, None], herm(home0, np.array([-6., -46, -9]), np.array([0, 13., 0]), np.array([0, -11., 0]), 18.4, 22.2, t), herm(np.array([0, 13., 0]), np.array([0, -11., 0]), np.zeros(3), np.zeros(3), 22.2, 24.2, t))
pos2 = np.where((t < SEP)[:, None], climb(t), np.where((t < 15.)[:, None], far, homec)); d2 = np.gradient(far, 1 / S.fps, axis=0); d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-6); ang = np.degrees(np.arccos(np.clip(d2[:, 1], -1, 1))) * smooth(0, 2., q); axis = np.cross(np.broadcast_to(UP, d2.shape), d2); axis = np.where(np.linalg.norm(axis, axis=1, keepdims=True) > 1e-6, axis, [1., 0, 0]); tl = np.array([quat(a, b) for a, b in zip(axis, ang)])
turn2 = np.where((t < SEP + .05)[:, None], lean, np.where((t < 15.)[:, None], tl, np.array([0, 0, 0, 1.]))); gone2 = np.where(t < 14., 1 - smooth(11.5, 13., t), smooth(18.4, 19., t)); mid2 = pos2 + qrot(turn2, np.broadcast_to([0, 30., 0], pos2.shape)); ship(S, pos2, turn2, gone2, mid2, light=1.3)
# fire under both
flick = lambda k: 1 + .10 * np.sin(t * 61 + k) + .07 * np.sin(t * 93 + 2 * k)
burn1 = np.clip(smooth(1.25, 1.9, t) * (1 - smooth(SEP - .15, SEP, t)) + smooth(8.2, 8.7, t) * (1 - smooth(DOWN - .15, DOWN, t)) * .75 + smooth(HOP - .3, HOP + .3, t) * (1 - smooth(17.4, 17.7, t)) * .8 + smooth(19., 19.5, t) * (1 - smooth(BACK - .15, BACK, t)) * .75, 0, 1)
for k in range(4): c, s_ = 1.25 * math.cos(k * math.pi / 2), 1.25 * math.sin(k * math.pi / 2); S.put(P['plume'], S.bones(at1 + qrot(turn1, np.broadcast_to([c, .8, s_], at1.shape)), burn1 * flick(k * 2.1), turn1, mid1, light=1.6))
burn2 = np.clip(smooth(SEP + .5, SEP + .9, t) * (t < 14) * 1.5 + smooth(19.6, 20.2, t) * (1 - smooth(24.0, 24.2, t)) * .8, 0, 2) * np.minimum(gone2 * 1.5, 1); S.put(P['plume'], S.bones(pos2 + qrot(turn2, np.broadcast_to([0, 21., 0], pos2.shape)), burn2 * flick(1.3), turn2, mid2, light=1.7))
# rime breaks off the cold tanks as it shakes
n = 16; a = r.uniform(0, 2 * np.pi, n); h = r.uniform(9, 33, n); b = fall(S, np.stack([2.9 * np.cos(a), h, 2.9 * np.sin(a)], -1), np.stack([r.uniform(.6, 2.6, n) * np.cos(a), r.uniform(-1, .5, n), r.uniform(.6, 2.6, n) * np.sin(a)], -1), GO - .35 + r.uniform(0, 1.0, n), floor=lambda x, z: np.where(np.hypot(x, z) < 10, .1, ground(x, z)), gone=7 + r.uniform(0, 1, n), g=G_, grow=.05)
for k in range(n): S.put(P[f'rime{k % 2}'], b + k, scale=r.uniform(.6, 1.5))

# --- fire, snow that is blown away, light ---
HOT, AMB, SNOWC, STEAM = (1., .80, .50), (1., .46, .12), (.90, .92, 1.), (.80, .82, .92); at_ = lambda A, s: np.array([np.interp(s, t, A[:, k]) for k in range(3)])
for k in range(20): a = k * 2.4; s = r.uniform(.8, 1.2); v = 19 * s if k % 3 else 27 * s; soft.add((9 * math.cos(a), float(ground(9 * math.cos(a), 9 * math.sin(a))) + 1.5, 9 * math.sin(a)), (v * math.cos(a), r.uniform(1.5, 5), v * math.sin(a)), 1.35 + .055 * k, r.uniform(4.0, 5.6), 5, r.uniform(15, 23), .75, .3, 0, .02, SNOWC, .88, hot=.45)
for k in range(5): soft.add((-10 - 2 * k, float(ground(-10 - 2 * k, 2)) + 2, 2 + r.uniform(-3, 3)), (-34 + 3 * k, 4, r.uniform(-4, 9)), 1.45 + .12 * k, 4.6, 6, 19, .85, .4, 0, .04, SNOWC, .85, hot=.6)  # the duct blows towards the run
for k in range(15): s = GO + .15 + k * .235; p = at_(climb(t), s); soft.add(p + [0, -9, 0], (r.uniform(-3, 3), -13, r.uniform(-3, 3)), s, r.uniform(2.6, 3.6), 5, r.uniform(10, 15), 1.3, 0, 0, .25, STEAM, .72, hot=.8)
for k in range(9): s = 1.35 + k * .43; soft.add(at_(climb(t), s) + [0, -7, 0], AC * max(s - GO, 0) * .9, s, .85, 15, 20, .02, 0, 0, 1., HOT if k % 2 else AMB, .55, 3, 0)
soft.add((0, 3, 0), (0, 2, 0), 1.3, 3.8, 34, 80, .5, 0, 0, 1., AMB, .42, 3, 0); soft.add((-30, 8, 14), (-14, 6, 20), 1.9, 4.2, 50, 120, .3, 0, 0, 1., HOT, .20, 3, 0)  # its light runs over the valley
for k in range(8): a = k * .785; soft.add(at_(mid2, SEP + .05) - [0, 7, 0], (12 * math.cos(a), r.uniform(-3, 3), 12 * math.sin(a)), SEP - .02, 1.5, 2, 9, 1.4, 0, 0, .5, STEAM, .8)
soft.add(at_(mid2, SEP) - [0, 7, 0], V0 * .8, SEP - .02, .9, 8, 26, .1, 0, 0, 1., HOT, .9, 3, 0)
for k in range(11): s = SEP + .6 + k * .5; soft.add(at_(pos2, s) + qrot(turn2[int(s * S.fps)], np.array([0, 12., 0])), at_(d2, s) * -9, s, 2.6, 4, 12, .8, 0, 0, .55, STEAM, .55)
for k in range(5): s = 8.6 + k * .42; soft.add(at_(at1, s) - [0, 5, 0], (0, -6, 0), s, .8, 9, 13, .5, 0, 0, 1., AMB, .55, 3, 0)
for k in range(13): a = k * .52; soft.add(LAND + [3 * math.cos(a), 1.2, 3 * math.sin(a)], (r.uniform(12, 20) * math.cos(a), r.uniform(2, 5), r.uniform(12, 20) * math.sin(a)), 9.55 + .06 * k, r.uniform(2.6, 3.8), 3, r.uniform(9, 14), 1., .6, 0, .02, SNOWC, .85, hot=.4)
for k in range(9): a = k * .7; soft.add(LAND + [3 * math.cos(a), 1.2, 3 * math.sin(a)], (15 * math.cos(a), 3, 15 * math.sin(a)), HOP + .08 * k, 2.8, 3, 11, 1., .6, 0, .02, SNOWC, .8, hot=.4)
for k in range(9): a = k * .7; soft.add((8 * math.cos(a), 1.5, 8 * math.sin(a)), (14 * math.cos(a), 3, 14 * math.sin(a)), 20.1 + .09 * k, 2.8, 4, 12, 1., .6, 0, .02, SNOWC, .8, hot=.4)
# --- ice as big as doors breaks off the cold tanks and comes down on the run, behind who pushed the button ---
for k, (z, hit) in enumerate(FRONT(A_.follow(12, 92, 240, 24., .5), TRIG[1], {2: (170, 4.4), 6: (226, 6.)})): u = max(hit - 1.7, GO + .1); A_.lob(P[f'ice{k % 2}'], at_(at1, u) + [-2.6, 24, 0], A_.line(z, (-6, 8, 1, 3, 13, -3, -2, 9, -8, 16, 1, -11)[k]), z, hit, hit - u, 4.4, 3.6 if k in (2, 6) else r.uniform(2.1, 2.7), g=G_, say='ICED!', deep=.6, trail=(.60, .85, 1.), lie=2.2, boom=1.25, fire=(.55, .85, 1.), light=1.25, sink=.12)
for k, (aside, d, hit) in enumerate(((-24, 104, 3.6), (22, 140, 4.8), (-26, 190, 6.6))): u = max(hit - 1.9, GO + .1); A_.lob(P[f'ice{k % 2}'], at_(at1, u) + [-2.6, 27, 0], A_.line(TRIG[1] + d, aside), TRIG[1] + d, hit, hit - u, 4.4, 2.9, g=G_, say='ICED!', deep=.6, trail=(.60, .85, 1.), lie=2., boom=1.5, fire=(.55, .85, 1.), light=1.25, sink=.12)
A_.struck(tint=AMB); danger.report()
run = [float(np.min(np.linalg.norm(mid1[(t > a) & (t < b)] - np.stack([snow.mid(4452 + 30 * t[(t > a) & (t < b)]) - O[0], ground(snow.mid(4452 + 30 * t[(t > a) & (t < b)]) - O[0], 4452 + 30 * t[(t > a) & (t < b)] - O[2]) + 2, 4452 + 30 * t[(t > a) & (t < b)] - O[2]], -1), axis=1))) for a, b in ((0, 5.2), (5.2, 9), (9, 11))]
over = mid1[(np.abs(mid1[:, 0] + O[0] - snow.mid(mid1[:, 2] + O[2])) < 25)]; low = over[:, 1] - ground(over[:, 0], over[:, 2]); print('nearest to a rider at 30 m/s: rise, tumble, landing', np.round(run), '; over the run its middle is', np.round(low.min()), 'to', np.round(low.max()), 'm high; stage lands at', np.round(LAND + O, 1), 'snow there within', np.round([float(ground(LAND[0] + a, LAND[2] + b)) - LAND[1] for a in (-5, 5) for b in (-5, 5)], 1))
SUN, SKY = (1., .96, .90), (.22, .20, .36)
if 'near' in ARG:
    light(SUN, SKY, 4.2, strength=.5); studio(NAME, trigger, S, soft, IM, [('t', (2.5, 4.4, -8.5), (0, 3.4, 0), 0, 55), ('t', (-3.4, 4.4, -8), (0, 3.8, 0), 1.3, 55), ('s', (-34, 12, -34), (0, 20, 0), 0, 60), ('s', (-13, 9, -13), (0, 5, 0), 0, 60), ('sc', (-60, 6, -50), (0, 24, 0), 2.6, 60), ('sc', (-70, 6, -40), (-10, 45, 20), 4.2, 70), ('s', mid1[int(7 * 20)] + [-30, -12, -26], mid1[int(7 * 20)], 7.0, 60), ('sc', LAND + [30, 6, -36], LAND + [0, 13, 0], 9.9, 60)])
if 'look' in ARG:
    light(SUN, SKY, 4.2, strength=.5); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, dict(Terrain=(.80, .81, .86), Rocks=(.24, .22, .24), Props=(.45, .42, .42))); R.pics((-2.2, .2, 1.6, 2.6, 3.6, 4.6, 5.8, 6.8, 7.8, 8.8, 9.8, 11), 'moon_ride.jpg', fov=95, lift=26)
# --- early on the run: the big dish. Knocked round, it calls down what flies past up there; it strikes among the three craters ---
TRIG2 = np.array([-5., 300.]); STAND2 = np.array([-17.5, float(snow(-17.5, 306.)), 306.]); YAW2 = 14.; O2 = np.array([-10., float(snow(-10., 390.)), 390.]); T2 = Show(25, 10); tt = T2.t; still2 = np.tile([0., 0, 0], (T2.n, 1))
T2.put(P['mount'], T2.bones(still2)); whirl = 720 * (1 - np.exp(-tt * .55)) / (1 - np.exp(-25 * .55)); nod2 = -28 - 34 * smooth(0, .5, tt) * (1 - smooth(20, 24, tt)) + 7 * np.sin(tt * 9) * np.exp(-tt * .9); T2.put(P['dish'], T2.bones(np.tile([0., 4.45, 0], (T2.n, 1)), 1., qmul(quat((0, 1, 0), whirl), quat((1, 0, 0), -nod2)), still2, light=1 + .8 * np.exp(-tt * .6)))
B_ = Stage(NAME, O2, TRIG2, snow, 14., 20, mark=(1., .30, .04)); rb = B_.r; SKYF = np.array([60., 92., 74.])
def meteor_(k, x, z, hit, s, r_=4.6, boom=1.4, **kw):
    fly = min(1.55, hit - .12); src = B_.on(x, z) + SKYF * [rb.uniform(.7, 1.2), rb.uniform(.9, 1.1), rb.uniform(.6, 1.2)] * (fly / 1.55); B_.lob(P[f'meteor{1 + k % 2}'], src, x, z, hit, fly, r_, s, g=4., say='METEOR!', trail=(1., .50, .12), lie=min(3., 12.9 - hit), boom=boom, smoke=(.42, .40, .44), sparks=(1., .62, .20), light=1.25, sink=.05, **kw)
    v_ = (B_.on(x, z) - src) / fly
    for q, (sz, col) in enumerate(((7.5, (1., .34, .06)), (4.6, (1., .74, .34)))): B_.soft.add(src - v_ * (.035 + .02 * q), v_ + [0, 2, 0], hit - fly + .02, fly, sz * s / 2, sz * s / 1.6, .002, 4., .16, 1., col, .85, 3, 0) # it drags its fire behind it
    B_.soft.add(B_.on(x, z, 1.), (0, 0, 0), hit, 2.6, 13, 17, 1, 0, 0, 1., AMB, .5, 3, 0)
for k, (z, hit) in enumerate(FRONT(B_.follow(13, 46, 186, 21.5, .3), TRIG2[1], {2: (98, 2.6), 6: (156, 4.2)})): meteor_(k, B_.line(z, (-8, 6, 7.5, -6.5, -14, 6, -7.5, -10, 6.5, 15, -6.5, 8, -13)[k]), z, hit, 3.6 if k in (2, 6) else rb.uniform(1.9, 2.5))
for k, (aside, d, hit) in enumerate(((22, 58, 1.35), (-23, 84, 2.1), (25, 118, 3.3), (-24, 150, 4.6))): meteor_(k, B_.line(TRIG2[1] + d, aside), TRIG2[1] + d, hit, 3., 5., 1.8)
for k in range(9): a, b = rb.uniform(-160, 160), rb.uniform(120, 330); B_.soft.add(np.array([a + 90, 120 + rb.uniform(-20, 50), b + 60]), (-75, -52, -60), .15 + k * .55, 1.3, 2.6, 1.2, .02, 0, .22, 1., (1., .72, .40), .95, 3, 0) # the ones that only pass by
flash(B_.soft, B_.on(STAND2[0], STAND2[2], 5.), .02, 20, HOT, .4); B_.struck(tint=AMB); B_.danger.report()
if 'look' in ARG:
    studio(NAME + 'B', T2, B_.S, B_.soft, IM, [('t', (4, 5.5, -13), (0, 3.6, 0), 0, 50), ('sc', B_.on(-7, 322, 6), B_.on(-10, 380, 6), 2.6, 75)])
# --- three small ones further down (since the run is long). They stand on the bent mountain themselves: T is one with its STAND and does not bend ---
VX = {}
def from_(stand, yaw, p, way=False):  # a point (or a way) of the straight mountain as the trigger standing there has it
    k = tuple(stand); V = VX.setdefault(k, View(NAME, np.array(stand, float))); q = quat(UP, -(yaw + float(V.yaw(np.zeros(3)))))
    if way: a, d = p; return qrot(q, V.at(np.asarray(a, float) - stand + np.asarray(d, float) * .01) - V.at(np.asarray(a, float) - stand)) * 100
    return qrot(q, V.at(np.asarray(p, float) - stand))
place = lambda u, z: np.array([float(snow.mid(z)) + u, float(snow(snow.mid(z) + u, z)), z])
DIR = lambda d: np.asarray(d, float) / np.linalg.norm(d)
EXTRA = {}

def next_chair():
    """The gate of the chair lift turns: the lift starts, chair after chair leaves for the great planet, and what lay on them comes down on the run"""
    ring = place(9., 2190.); stand = place(15.8, 2194.); yaw = -20.; L_ = json.load(open(ROOT + '/output/moon/lift.json')); T = Show(25, 10); t = T.t; still = np.zeros((T.n, 3))
    T.put(P['gate'], T.bones(still)); T.put(P['arms'], T.bones(np.tile([-.62, 1.15, 0], (T.n, 1)), 1., qmul(quat((0, 0, 1), 90), quat((0, 1, 0), 1200 * (1 - np.exp(-t * .5)) / (1 - np.exp(-12.5)))), still))
    q0 = quat(UP, -(yaw + float(View(NAME, stand).yaw(np.zeros(3))))); planet = qrot(q0, DIR([.6556, .3746, .6556])); go = 2 * 36. * smooth(.2, 25., t) * .25 + 2 * 36. * .75 * np.clip((t - .2) / 24.8, 0, 1); tr = 0
    for side in (1, -1):  # up on the right, home on the left: from the wheel over two masts, then a long bow into the sky
        s_ = np.array(L_['side']) * side; a = np.array([from_(stand, yaw, np.array(p) + s_) for p in L_['rope'][str(side)]]); d0 = DIR(a[-1] - a[-3]); w = np.linspace(0, 1, 40)[1:, None]; bow = a[-1] + d0 * 260 * w * (1 - w) + planet * 1000 * w ** 1.6; way = np.concatenate([a, bow]); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]; N_ = int(c[-1] // 36.); W_ = N_ * 36.
        far = np.linalg.norm(bow, axis=1); r_ = .05 + .00062 * far; r_[-14:] *= np.linspace(1, .05, 14)  # a thread, but never thinner than the glasses can draw
        rope_ = obj('sky', tube([(p[0], p[2], p[1]) for p in np.concatenate([a[-1:], bow])], np.r_[.05, r_], 4, False), DARK); rope_.data.uv_layers.new(name='uv').data.foreach_set('uv', np.tile(ROPEUV, len(rope_.data.loops)).astype('f')); T.put(rope_, T.bones(still)); tr += tris(rope_); rope_.hide_render = True
        for k in range(N_):
            s = (k * 36. + 9. + side * go) % W_; p = np.stack([np.interp(s, c, way[:, i]) for i in range(3)], -1); e = np.stack([np.interp(np.minimum(s + 2, c[-1]), c, way[:, i]) for i in range(3)], -1) - p; e[:, 1] = 0; jump = np.r_[False, np.abs(np.diff(s)) > 100]; on = (smooth(3, 9, s) * (1 - smooth(W_ - 120, W_ - 20, s))) * ~(jump | np.r_[jump[1:], False]); near = k * 36. + 9 < 260
            T.put(P['seat' if near else 'seatf'], T.bones(p, on, qmul(look(e * side), quat((1, 0, 0), 7 * np.sin(t * 1.7 + k * 1.3) * smooth(0, 1.5, t) * (1 - smooth(20, 24.8, t)))), still)); tr += tris(P['seat' if near else 'seatf'])
    o = place(0., 2300.); B = Stage(NAME, o, ring[[0, 2]], snow, 13., 20, seed=21, mark=(.35, .75, 1.)); rb = B.r
    for k, (z, hit) in enumerate(FRONT(B.follow(9, 60, 235, 22., .4), ring[2], {})): x = B.line(z, (15, -20, 6, 18, -27, 20, -6, -24, 13)[k]); B.lob(P[f'lump{k % 2}'], B.on(x, z) + [rb.uniform(2, 5), 15, rb.uniform(-6, 0)], x, z, hit, min(1.15, hit - .1), 3.6, rb.uniform(2., 2.6), g=G_, say='SNOWED!', lie=1.6, boom=1., fire=(.55, .85, 1.), light=1.1, sink=.1)
    B.struck(tint=AMB); B.danger.report(); print('next chair: trigger', tr, 'tris'); return o, T, B, ring, stand, yaw, 'NEXT CHAIR!', 'You turned the gate of the lift', 9

def good_morning():
    """The alarm clock rings: the flowers hang their heads, then lift them to the sun one after the other, down the field ahead of whoever rang it, and young ones come up"""
    ring = place(0., 3384.); stand = place(5.4, 3389.); yaw = 0.; T = Show(25, 10); t = T.t; still = np.zeros((T.n, 3)); rat = np.exp(-t * .45) * (t < 9); shake = quat((0, 0, 1), 3.2 * np.sin(t * 31) * rat); T.put(P['clock'], T.bones(still, 1., shake)); at = lambda p: qrot(shake, np.tile(p, (T.n, 1)))
    T.put(P['beater'], T.bones(at([0., 3.75, 0.]), 1., qmul(shake, quat((0, 0, 1), 26 * np.sin(t * 27 + 1.) * rat)), still)); T.put(P['hand7'], T.bones(at([0., 2.55, -.62]), 1., qmul(shake, quat((0, 0, 1), -150.)), still)); T.put(P['hand12'], T.bones(at([0., 2.55, -.66]), 1., qmul(shake, quat((0, 0, 1), 360 * smooth(0, 24.5, t))), still))
    o = place(0., 3480.); B = Stage(NAME, o, ring[[0, 2]], snow, 14., 20, seed=22, mark=(1., .72, .16)); rb = B.r
    for k, f in enumerate(json.load(open(ROOT + '/output/moon/sunflowers.json'))):
        p, d, s = np.array(f[:3]), np.array(f[3:6]), f[6]; up = 1.2 + max(0., p[2] - ring[2]) / 24.; nod = 62 * smooth(0, .8, t) * (1 - smooth(up, up + .9, t)) - 15 * np.sin(np.clip((t - up - .5) / 2.6, 0, 1) * 2 * math.pi) * np.exp(-np.maximum(t - up, 0) * .7) * (t > up); T.put(P['head'], T.bones(np.tile(from_(stand, yaw, p), (T.n, 1)), 1., qmul(look(from_(stand, yaw, (p, d), True)), quat((1, 0, 0), nod)), still), scale=s)
        for q in range(2): B.soft.add(p - o + d * 1.2, d * 5 + rb.normal(0, 1.6, 3) + [0, 2.5, 0], up + .35 + .15 * q, 2.6, .9, 3.4, 1.2, 1.2, 0, .25, (1., .80, .34), .7)
        for q in range(4): B.soft.add(p - o + d, d * 6 + rb.normal(0, 3., 3) + [0, 3, 0], up + .4, 1.6, .30, .12, .9, 5., .05, 1., (1., .76, .30), .9, 3)
    for k, (z, hit) in enumerate(FRONT(B.follow(9, 58, 215, 22., .4), ring[2], {})): B.poke(P['bloom'], B.line(z, (-9, 14, 2, -20, 24, 12, -15, 27, -5)[k]), z, hit, 1.7, 2.6, 1.35, 3.6, 'BLOOMED!', 7., yaw=rb.uniform(-25, 25), boom=.6, fire=(1., .78, .30), wobble=5.)
    B.struck(tint=HOT); B.danger.report(); return o, T, B, ring, stand, yaw, 'GOOD MORNING!', 'You rang the alarm clock', 9

def say_cheese():
    """The old camera clicks, and crumbs pop out of one hole of the cheese after another"""
    ring = place(1., 4078.); stand = place(6.2, 4085.); yaw = 0.; T = Show(25, 10); t = T.t; still = np.zeros((T.n, 3)); hop = .16 * np.abs(np.sin(t * 9)) * np.exp(-t * 2.2); T.put(P['camera'], T.bones(np.stack([0 * t, hop, 0 * t], -1), 1., quat((1, 0, 0), -5 * np.exp(-t * 1.6) * np.sin(t * 11)), still)); T.put(P['lensg'], T.bones(np.tile([1.35, 4.45, -.30], (T.n, 1)), 1., quat((1, 0, 0), -90.), still, light=.35 + 1.0 * smooth(0, .3, t) * (1 - smooth(2., 4., t))))
    o = place(0., 4200.); B = Stage(NAME, o, ring[[0, 2]], snow, 13., 20, seed=23, mark=(1., .66, .10)); rb = B.r; H_ = [(4133, .72), (4141, .52), (4166, .80), (4172, .44), (4160, .24), (4205, .26), (4212, .62), (4218, .86), (4244, .42), (4250, .78), (4290, .30), (4296, .66)]
    for k, (z, hit) in enumerate(FRONT(B.follow(11, 56, 250, 22., .4), ring[2], {})):
        hz, a = min(H_, key=lambda q: abs(q[0] - z + 6) + 9 * (k % 2 == (q[1] > .5))); x = B.line(z, (-5, 6, -1, 8, -7, 3, -8, 7, 0, -6, 5)[k] + float(np.interp(z, (4080, 4118, 4164, 4214, 4264, 4312, 4356), (0, -6, 5, -8, 6, -4, 0)))); m = B.on(float(snow.mid(hz)), hz); fly = min(1.05, hit - .1)
        B.lob(P[f'crumb{k % 2}'], m + [-math.cos(math.pi * a) * 14.5, 2.5 + math.sin(math.pi * a) * 13, 0], x, z, hit, fly, 3.6, rb.uniform(1.5, 2.1), g=9., say='CHEESED!', lie=1.6, boom=.9, snow_=(1., .86, .52), fire=(1., .74, .26), light=1.1, sink=.15)
    B.struck(tint=HOT); B.danger.report(); return o, T, B, ring, stand, yaw, 'CHEESE!', 'You smiled for the old camera', 9
EXTRA = {b: f() for b, f in (('C', next_chair), ('D', good_morning), ('E', say_cheese))}
if 'more' in ARG:
    light(SUN, SKY, 4.2, strength=.5)
    for b, (o, T, B, ring, stand, yaw, *_) in EXTRA.items(): studio(NAME + b, T, B.S, B.soft, IM, [('t', (3.5, 4.2, -10.5), (0, 2.6, 0), .4, 55), ('t', (-9, 3.0, -9), (0, 2.8, 0), 2.2, 60), ('sc', B.on(float(ring[0]) - 3, ring[2] + 40, 4), B.on(float(snow.mid(ring[2] + 110)), ring[2] + 110, 5), 3.2, 85), ('sc', B.on(float(snow.mid(ring[2] + 90)), ring[2] + 90, 4), B.on(float(snow.mid(ring[2] + 170)), ring[2] + 170, 4), 6., 85)])
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='LIFT-OFF!', sub='You pressed the red button')
save(NAME, O2, T2, B_.S, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='METEOR SHOWER!', sub='You spun the big dish', radius=9)
for b, (o, T, B, ring, stand, yaw, word, sub, wide) in EXTRA.items(): save(NAME, o, T, B.S, B.soft, B.danger, b, ring=list(map(float, ring)), at=list(map(float, stand)), yaw=yaw, word=word, sub=sub, radius=wide)
