"""Dragon's Rest: ride through the ring under the heart. It beats hard once, light runs along the neck ahead of the rider, the eyes light up, frost fire storms out of the jaws over the last jump, and the ghost of the
dragon goes with it, out over the valley. blender -b --factory-startup --python tools/act_dragon.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Dragon'; begin(); snow = Snow(NAME)
Z = 1396.; line_y = lambda z: float(np.interp(z, snow.line[:, 2], snow.line[:, 1])); O = np.array([-.2, line_y(Z), Z])
HEART = np.array(json.load(open(ROOT + '/Assets/Alpspace/Dragon/heart.json'))); TRIG = np.array([HEART[0], 850.]); STAND = np.array([HEART[0] + 10.6, float(snow(HEART[0] + 10.6, 853)), 853.]); YAW = -118.
LOW = np.load(ROOT + '/output/dragon/low.npz'); bone = lambda k: LOW[k + '/v'].astype(float) - O
r = np.random.default_rng(5); END = 24.8

# --- paints ---
BONE = paint('bone', lambda n: snowy(n, n.mix(n.mix(n.ramp(n.noise(3., 8., .65, n.at((1, 1, .22)), .6), (.28, (.10, .075, .055)), (.5, (.36, .30, .235)), (.72, (.66, .60, .50))), (.045, .030, .024), n.ramp(n.noise(16., 3., .6, n.at((1, 1, .07))), (.58, 0.), (.66, .8))), (.92, .87, .78), n.math('MULTIPLY', n.edge(.05), .8)), .68))
STONE = paint('stone', lambda n: snowy(n, n.mix(n.ramp(n.noise(2.2, 8., .65), (.3, (.028, .024, .032)), (.55, (.085, .072, .088)), (.75, (.19, .165, .185))), (.34, .31, .33), n.math('MULTIPLY', n.edge(.07), .7)), .52))
def gem(n):
    v = n.ramp(n.math('ADD', n.math('MULTIPLY', n.axis(2), .16), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.1, 4., .6, n.at((1, 1, .4)), 1.), .5), 1.)), (.0, (.004, .09, .08)), (.35, (.02, .46, .30)), (.8, (.42, 1., .66))); c = n.ramp(n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.at((1, 1, .4)), Scale=1.5), (.0, 1.), (.05, 0.)); e = n.ramp(n.edge(.05), (.12, 0.), (.75, 1.))
    return n.mix(n.mix(v, (.60, 1., .80), n.math('MULTIPLY', c, .5)), (.86, 1., .93), n.math('MULTIPLY', e, .8)), n.math('ADD', .55, n.math('MULTIPLY', c, .45))
GEM = paint('gem', gem); GOLD = paint('gold', lambda n: (n.mix(n.ramp(n.noise(5.), (.3, (.30, .13, .025)), (.7, (.70, .38, .09))), (1., .80, .42), n.edge(.04)), .06)); LIGHT = paint('light', lambda n: (n.ramp(n.noise(1.), (.3, (.34, 1., .62)), (.7, (.72, 1., .86))), 1.)); GHOST = paint('ghostly', lambda n: (n.ramp(n.noise(.35, 6., .62, None, 1.2), (.3, .12), (.5, .45), (.72, 1.)), 1.))
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

# --- a splinter of the heart, held by a claw that broke off: that is what stands at the ring ---
def claw():
    P = [shift(flat(obj('r', chunk((2.5, 2.1, 1.5), 31 + k, .3, 14), STONE), 25), (1.7 * math.cos(k * 1.05), 1.7 * math.sin(k * 1.05), .05), Rz(k * 60)) for k in range(6)] + [flat(obj('m', chunk((3.4, 3.2, 1.6), 14, .2, 18), STONE), 25)]
    for k in range(4):  # four talons round it, no two alike
        a = k * math.pi / 2 + .45; c, s = math.cos(a), math.sin(a); h = (3.9, 4.6, 3.6, 4.3)[k]; u = np.linspace(0, 1, 11); out = 1.05 + 1.05 * np.sin(u * math.pi * .80) - 1.05 * u ** 3; pts = [(c * o_ - s * .25 * math.sin(3 * q), s * o_ + c * .25 * math.sin(3 * q), .2 + h * q) for o_, q in zip(out, u)]
        rad = np.interp(u, [0, .12, .30, .38, .46, .8, 1], [.44, .36, .29, .36, .31, .17, .02]); P.append(obj('talon', tube(pts, list(rad), 9, True, 1.25), BONE))
        for q in (.30, .42): i = q * 10; j = int(i); p = np.array(pts[j]) * (1 - i + j) + np.array(pts[j + 1]) * (i - j); P.append(shift(obj('band', lathe([(.34, -.05), (.40, 0), (.34, .05)], 9, False), GOLD), p))
    return join('claw', P)
def splinter():
    bm = lathe([(0, -1.35), (.42, -.75), (.62, .10), (.50, .95), (.22, 1.45), (0, 1.75)], 7, False); q = np.random.default_rng(3)
    for v in bm.verts: v.co += Vector(q.uniform(-.09, .09, 3))
    P = [flat(obj('g', bm, GEM), 18)]
    for k in range(5): a = k * 1.257; P.append(shift(flat(obj('s', lathe([(0, 0), (.16, .22), (.13, .6), (0, .95)], 5, False), GEM), 18), (math.cos(a) * .30, math.sin(a) * .30, -.35 + .22 * (k % 3)), Rz(math.degrees(a)) @ Ry(48 + 8 * (k % 2))))
    return join('splinter', P)
def wisp():  # a splinter of light, 1 long
    return flat(obj('wisp', lathe([(0, -.62), (.030, -.35), (.060, .10), (.045, .28), (0, .38)], 5, False), LIGHT), 30)

# --- the ghost: a young dragon as it was, 96 m from nose to tail. x forward, wings along y, z up ---
NB, STEP, WIDE = 17, 6., ((-.0, .5), (-3, 1.5), (-6, 1.9), (-9, 1.5), (-15, 1.55), (-22, 2.1), (-29, 3.5), (-36, 4.5), (-44, 4.2), (-51, 3.1), (-58, 2.1), (-68, 1.35), (-80, .75), (-90, .35), (-96, .05))
def ghost():
    wx = np.array([w[0] for w in WIDE])[::-1]; ww = np.array([w[1] for w in WIDE])[::-1]; X = -96 * np.linspace(0, 1, 46) ** 1.1; seg = 14; body = []
    for x in X:
        w = float(np.interp(x, wx, ww)); chest = math.exp(-((x + 36) / 9) ** 2); a = 2 * np.pi * np.arange(seg) / seg; body.append([(x, math.cos(q) * w * .88, math.sin(q) * w * (1.02 if math.sin(q) > 0 else 1.05 + .28 * chest)) for q in a])
    P = [rings(body, GHOST, 'body')]
    P.append(rings([[(x, math.cos(q) * w, z + math.sin(q) * h) for q in 2 * np.pi * np.arange(9) / 9] for x, z, w, h in ((-4.5, -1.7, 1.3, .7), (-2, -2.5, 1.15, .55), (.4, -3.1, .8, .42), (1.5, -3.2, .25, .2))], GHOST, 'jaw'))
    P.append(rings([[(x, math.cos(q) * w, z + math.sin(q) * h) for q in 2 * np.pi * np.arange(9) / 9] for x, z, w, h in ((-4, .5, 1.7, 1.2), (0, .0, 1.25, .95), (2.6, -.4, .95, .75), (4.2, -.7, .55, .45), (4.8, -.8, .1, .1))], GHOST, 'snout'))
    for s in (-1, 1):
        P.append(obj('horn', tube([(-5, s * 1.1, 1.3), (-8, s * 2.2, 2.9), (-12.5, s * 3.1, 3.6), (-17, s * 2.9, 3.3)], [.65, .48, .28, .03], 7), GHOST)); P.append(obj('horn', tube([(-6, s * 1.6, .4), (-8.5, s * 2.9, .7), (-11, s * 3.7, 1.5)], [.40, .25, .02], 6), GHOST))
        for x0, k in ((-33, 1.), (-53, .9)): P.append(obj('leg', tube([(x0, s * 2.7, -1.5), (x0 - 4 * k, s * 4.0, -3.7), (x0 - 9 * k, s * 3.4, -4.2), (x0 - 13 * k, s * 3.2, -5.4), (x0 - 16 * k, s * 3.3, -5.2)], [1.4, .95, .6, .42, .06], 7), GHOST))
    for x in np.arange(-9, -92, -3.1):  # its comb
        w = float(np.interp(x, wx, ww)); h = 1.0 + 1.5 * math.exp(-((x + 30) / 26) ** 2); P.append(obj('spike', plate([(x + .9, w * .9), (x - 2.0, w * .9 + h), (x - 1.1, w * .9)], .18, 0), GHOST))
    P.append(obj('leaf', plate([(-90, 0), (-94, 2.6), (-101, .3), (-94.5, -2.2)], .15, 0), GHOST)); return join('ghost', P)
ELBOW, WRIST = np.array([-24., 15, 3.2]), np.array([-20., 27, 4.0]); ROOT_ = np.array([-31., 3., 2.6]); TIPS = [np.array(p, float) for p in ((-30, 66, 1.5), (-49, 59, .8), (-61, 44, .4), (-64, 27, .3), (-60, 3.4, .6))]
def wing(s):
    P = []; bow = lambda A, B, t, h: A * (1 - t) + B * t + np.array([0, 0, h * math.sin(math.pi * t)])
    P.append(obj('arm', tube([tuple(p * [1, s, 1]) for p in (ROOT_, (ROOT_ + ELBOW) / 2 + [0, 0, .5], ELBOW, (ELBOW + WRIST) / 2, WRIST)], [1.7, 1.25, 1.1, .85, .8], 8), GHOST)); P.append(obj('thumb', tube([tuple(p * [1, s, 1]) for p in (WRIST, WRIST + [4, 1.2, .8], WRIST + [6.5, 1.0, -.4])], [.5, .35, .02], 6), GHOST))
    line = [[WRIST if k < 4 else None] for k in range(5)]; F = []
    for k, T_ in enumerate(TIPS):
        A = WRIST if k < 4 else np.array([-33., 3., 2.2]); F.append([bow(A, T_, t, 2.4) + np.array([4.5 * math.sin(math.pi * t) * (k < 2), 0, 0]) for t in np.linspace(0, 1, 9)])
        if k < 4: P.append(obj('finger', tube([tuple(p * [1, s, 1]) for p in F[-1]], list(np.linspace(.55, .07, 9)), 6), GHOST))
    for A, B, n in zip(F[:-1], F[1:], (6, 5, 5, 7)):  # skin between them, hollowed at the edge and full of wind
        bm = bmesh.new(); V = []
        for i in range(9):
            t = i / 8; row = []
            for j in range(n + 1): u = j / n; dip = 1 - .20 * math.sin(math.pi * u) * t; a, b = bow(A[0], A[0], 0, 0), None; pa, pb = A[0] + (A[i] - A[0]) * dip, B[0] + (B[i] - B[0]) * dip; p = pa * (1 - u) + pb * u + np.array([0, 0, 2.0 * math.sin(math.pi * u) * math.sin(math.pi * min(t * .8 + .1, 1))]); row.append(bm.verts.new(tuple(p * [1, s, 1])))
            V.append(row)
        for i in range(8):
            for j in range(n):
                try: bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
                except ValueError: pass
        P.append(obj('skin', bm, GHOST))
    return join(f'wing{(s + 1) // 2}', P)
OLD = paint('old', lambda n: n.mix(n.mix(n.ramp(n.noise(2.4, 9., .68, n.at((1, 1, .3)), .5), (.28, (.085, .058, .036)), (.50, (.30, .235, .165)), (.74, (.56, .47, .35))), (.035, .024, .018), n.ramp(n.noise(13., 4., .65, n.at((1, 1, .09))), (.58, 0.), (.67, .75))), (.78, .70, .56), n.math('MULTIPLY', n.edge(.06), .75)))
def frostp(n): # deep at the root, white at the tip, drawn out in streaks as a flame is
    f = n.math('ADD', n.math('MULTIPLY', n.axis(2), .105), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.6, 6., .65, n.at((1.6, 1.6, .22)), 1.2), .5), 1.1)); return n.ramp(f, (.02, (.0, .055, .075)), (.30, (.0, .33, .27)), (.55, (.10, .80, .52)), (.90, (.72, 1., .84))), n.ramp(f, (.05, .25), (.6, .9))
FROST = paint('frost', frostp)
def blade(z0, z1, wide): # the horn blade at the very end: a leaf with a ridge, notched along its edges
    R = []
    for u in np.linspace(0, 1, 11): w = wide * (np.interp(u, [0, .12, .38, .75, 1], [.16, .42, 1., .55, .02]) * (1 + .10 * math.sin(u * 34)) + .01); d = .24 * wide * (1 - u) ** .7 + .02; R.append([(w * x, d * y, z0 + (z1 - z0) * u) for x, y in ((1, 0), (.45, .45), (0, 1), (-.45, .45), (-1, 0), (-.45, -.45), (0, -1), (.45, -.45))])
    return flat(rings(R, OLD, 'blade'), 32)
def tail(): # the end of a tail, 34 m: one bone after another, thinner and thinner, a comb on its back, a blade at its tip. Up along Blender's z
    P = []; L = 34.; N_ = 17; z = 0.
    for k in range(N_):
        u = k / (N_ - 1); h = L * .80 / N_; w = 2.05 * (1 - u) ** .80 + .42; z = k * h; P.append(flat(obj('v', lathe([(w * .50, z), (w * .92, z + h * .10), (w, z + h * .26), (w * .56, z + h * .50), (w * .60, z + h * .66), (w * .90, z + h * .84), (w * .48, z + h * .98)], 7, False), OLD), 48))
        P.append(flat(obj('comb', plate([(w * .5, z + h * .15), (w * (1.9 + .25 * (k % 2)), z + h * .95), (w * .55, z + h * .72)], .34 * w + .06, .02), OLD), 30))
        for s in (-1, 1): P.append(shift(obj('wing', tube([(0, s * w * .7, z + h * .3), (0, s * w * 1.35, z + h * .55), (0, s * w * 1.55, z + h * .95)], [.26 * w, .17 * w, .02], 5), OLD)))
        if k % 2 == 0: P.append(obj('glow', lathe([(w * .45, z + h * .92), (w * .66, z + h * 1.0), (w * .45, z + h * 1.08)], 7, False), LIGHT))
    P.append(blade(L * .785, L * 1.02, 2.3)); return join('tail', P)
def tip(): # what of it looks out of the snow: curled up, asleep
    pts = [(0, 0, -1.2), (.2, 0, 1.0), (.1, 0, 3.0), (-.6, 0, 4.7), (-1.9, 0, 5.8), (-3.3, 0, 5.7), (-4.1, 0, 4.7)]; q = np.linspace(0, 1, 13); c = np.stack([curve(np.linspace(0, 1, 7), [p[i] for p in pts], q) for i in range(3)], -1); P = [obj('core', tube([tuple(p) for p in c], list(np.linspace(.62, .20, 13)), 9), OLD)]
    for k in range(12): m = (c[k] + c[k + 1]) / 2; d = c[k + 1] - c[k]; a = math.degrees(math.atan2(d[0], d[2])); w = .98 - .055 * k; P += [shift(flat(obj('v', lathe([(w * .6, -.26), (w, -.14), (w, .10), (w * .6, .26)], 9, False), OLD), 40), tuple(m), Ry(a)), shift(flat(obj('comb', plate([(w * .7, -.2), (w * 1.95, .45), (w * .7, .24)], .22, .02), OLD), 30), tuple(m), Ry(a))]
    P += [shift(blade(-.1, 3.1, 1.15), (-4.1, 0, 4.9), Ry(200))]
    for k in (3, 6, 9): P.append(shift(obj('ring', lathe([(.98 - .055 * k, -.09), (1.10 - .055 * k, 0), (.98 - .055 * k, .09)], 12, False), GOLD), tuple(c[k]), Ry(math.degrees(math.atan2(*(c[k + 1] - c[k - 1])[[0, 2]])))))
    return join('tip', P)
def comb(): # three spikes of its back, as they cut up through the snow
    P = []
    for k, (y, h, w) in enumerate(((-1.5, 4.2, 1.5), (.3, 6.0, 1.9), (2.0, 3.6, 1.3))): u = np.linspace(0, 1, 7); P += [shift(flat(obj('s', plate([(-w * .8, -1.), (-w * .55, h * .45), (.35 * w, h), (.42 * w, h * .55), (w * .75, -1.)], .55, .12), OLD), 30), (0, y, 0), Rz(8 * k - 8)), shift(obj('g', lathe([(w * .62, .0), (w * .78, .14), (w * .60, .30)], 10, False), LIGHT), (0, y, .0))]
    return join('comb', P)
def flame(): # frost fire standing up out of the ground: ragged tongues twisted round each other
    P = []
    for k, (h, w, o) in enumerate(((10., 1.25, 0.), (7.2, .95, .9), (6.0, .85, 1.0), (4.6, .75, 1.25), (3.8, .7, 1.4))):
        a = k * 2.4; n = 8; q = np.linspace(0, 1, n); pts = [(o * math.cos(a) * (1 - .5 * v) + .55 * math.sin(3.6 * v + a) * v, o * math.sin(a) * (1 - .5 * v) + .55 * math.cos(3.2 * v + a) * v, h * v - .4) for v in q]; P.append(obj('t', tube(pts, [w * (.55 + .75 * v) * (1 - v) ** .75 + .015 for v in q], 6, True, 1.35), FROST))
    return join('flame', P)
P = dict(tail=tail(), tip=tip(), comb=comb(), flame=flame(), claw=claw(), splinter=splinter(), wisp=wisp(), ghost=ghost(), wing0=wing(-1), wing1=wing(1)); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(tail=.30, tip=1.1, comb=.8, flame=.45, claw=1.6, splinter=1.8, wisp=2., ghost=.05, wing0=.035, wing1=.035), ao=.6, reach=1.2)

# --- the splinter: struck, it flares and whirls, then sleeps until the ring is back ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); T.put(P['claw'], T.bones(one((0, 0, 0)), light=1.)); spin = 1440 * (1 - np.exp(-t * .4)); spin *= 1440 / spin[-1]; lit = 1 + 1.7 * smooth(0, .12, t) * (1 - smooth(.5, 2.5, t)) - .85 * smooth(1.6, 4, t) * (1 - smooth(22.6, 24.6, t)); hop = 1.5 * np.sin(np.pi * np.clip(t / 1.6, 0, 1)) ** 2; T.put(P['splinter'], T.bones(one((0, 2.95, 0)) + hop[:, None] * [0, 1, 0], 1, quat((0, 1, 0), spin), light=lit)); trigger = T

A_ = Stage(NAME, O, TRIG, snow, END, 15, mark=(.10, 1., .45)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; GREEN, PALE, BLUE = (.22, 1., .58), (.66, 1., .84), (.34, .52, 1.)
# --- the heart beats once, hard ---
h = HEART - O
for k, (s_, a) in enumerate(((34, .75), (60, .42))): soft.add(h, (0, 0, 0), .05 + .28 * k, 1.5, 6, s_, 1, 0, 0, 1., GREEN, a, 3, 0)
for k in range(8): a = k * math.pi / 4; soft.add(h + [0, -5, 0], (math.cos(a) * 16, 2, math.sin(a) * 16), .15, 1.6, 3, 9, 1.4, 0, .02, .5, PALE, .5)
# --- light runs along the bones, always a little ahead: down the back of the ribs, vertebra by vertebra up the neck, into the skull ---
def way(z, side):  # where the bones are
    if z < 985: return np.array([snow.mid(z) + side * np.interp(z, [850, 880, 960, 985], [4, 21, 21, 15]), line_y(z) + np.interp(z, [850, 880, 960, 985], [12, 17, 15, 12]), z]) - O
    return np.array([np.interp(z, NZ, NX) + side * np.interp(z, [985, 1235, 1290], [12.5, 13.0, 8]), np.interp(z, NZ, NY) + np.interp(z, [985, 1235, 1262, 1300], [2, 2, 0, 0]), z]) - O
nk = [bone(f'neck_{k:02d}') + O for k in range(14) if f'neck_{k:02d}/v' in LOW.files]; NX = [snow.mid(985.)] + [(v[:, 0].min() + v[:, 0].max()) / 2 for v in nk] + [-6.]; NY = [line_y(985.) + 10] + [v[:, 1].max() for v in nk] + [-431. + 30]; NZ = [985.] + [(v[:, 2].min() + v[:, 2].max()) / 2 for v in nk] + [1306.]
RUN = lambda q: 852 + 32 * np.maximum(q - .35, 0) + .5 * np.maximum(q - .35, 0) ** 1.35  # where the front of it is
arrive = lambda z: float(np.interp(z, RUN(np.linspace(0, 16, 400)), np.linspace(0, 16, 400)))
for side in (-1, 1):
    for k in range(9):
        z = np.clip(RUN(t - k * .16), 852, 1304); p = np.array([way(q, side) for q in z]); w = np.stack([np.zeros(S.n), .8 * np.sin(t * 7 + k * 1.3), .0 * t], -1) + np.array([side, 0, 0]) * (.9 * np.cos(t * 6 + k * 2.1))[:, None]; d = np.gradient(p, axis=0); d[np.linalg.norm(d, axis=1) < 1e-3] = [0, 0, 1]; on = smooth(.3 + k * .16, .6 + k * .16, t) * (1 - smooth(1290, 1303, z))
        S.put(P['wisp'], S.bones(p + w, on, qmul(look(d), quat((1, 0, 0), 90)), light=1.7), scale=(5.5 - .3 * k, 9.5 - .6 * k, 5.5 - .3 * k), glow=3., mat=1)
for k, z in enumerate(list(np.arange(890, 980, 22.)) + NZ[1:-1]):
    for side in (-1, 1):
        if k % 2 == (side > 0) or z > 985: soft.add(way(z, side), (0, .4, 0), arrive(z) - .1, 6.2 if z > 985 else 2.5, 3.2, 11, 1, 0, 0, 1., GREEN if (k + side) % 3 else PALE, .55, 3, 0)
T0 = arrive(1290)  # the skull has it
print('skull lit at', round(T0, 1))
eye = lambda q: np.array([-7.0 + q * 15.5, -433.0 + 26.5, 1316.5]) - O
for q in (-1, 1):
    for s_, a, life in ((11, 1., 10.), (30, .45, 9.)): soft.add(eye(q) + [q * 3, 0, 0], (0, 0, 0), T0 - .2, life, s_ * .7, s_, 1, 0, 0, 1., PALE if s_ < 20 else GREEN, a, 3, 0)
soft.add(np.array([-5, -434 + 12, 1330]) - O, (0, 0, 0), T0, 9, 20, 40, 1, 0, 0, 1., GREEN, .40, 3, 0)
# --- frost fire: it streams out over the jump, to both sides of the riders and above them ---
B0 = T0 + .9; BL = 7.4
# a throat of frost fire along the flight of whoever jumps, streaming faster than they fly (DragonGhost draws it: own light 2)
def breath(big, twist, seed):
    q = np.random.default_rng(seed); pts = []
    for k in range(19):
        u = k / 18; x = u * 132; y = 7.5 + .27 * x - .0040 * x * x; rad = (8.5 + 17 * u ** .8) * big; row = []
        for j in range(18): a = 2 * math.pi * j / 18 + twist * u; w = rad * (1 + .16 * math.sin(3 * a + 5 * u + seed) + q.uniform(-.05, .05)); row.append((x, w * math.cos(a) * 1.15, y + w * math.sin(a) * .80))
        pts.append(row)
    return rings(pts, GHOST, 'breath', False)
for k, (big, tw) in enumerate(((1., 1.4), (.62, -2.2))):
    o_ = breath(big, tw, k); ids = [S.bones(np.array([0, 0, 0.]), 1, quat((0, 1, 0), -90), home=np.array([0, 0, 22. * m]), light=np.maximum(1.0 * smooth(B0 + m * .22, B0 + .5 + m * .24, t) * (1 - smooth(B0 + BL - 1.4 + m * .12, B0 + BL + m * .14, t)), .02)) for m in range(7)]
    S.put(o_, ids[0], second=lambda v: ((lambda u, i: (ids[0] + i, ids[0] + i + 1, u - i))(np.clip(v[:, 0] / 22, 0, 5.999), np.floor(np.clip(v[:, 0] / 22, 0, 5.999)))), glow=2., mat=1)
for k in range(34):
    a = k * 2.399; q = k / 34; z0 = (k * 37 % 100) * 1.05; r0 = 10 + 13 * z0 / 105; y0 = 7.5 + .27 * z0 - .004 * z0 * z0
    soft.add(np.array([math.cos(a) * r0 * 1.1, y0 + math.sin(a) * r0 * .7, z0 - 4]), (math.cos(a) * 5, 3 + math.sin(a) * 4, 46 + r.uniform(-6, 8)), B0 + z0 / 100 + q * (BL - 2.2), r.uniform(1.7, 2.4), 7, r.uniform(17, 25), .5, 1.2, 0, .90 if k % 3 else .45, (GREEN, PALE, BLUE)[k % 3], .62)
for k in range(5): soft.add(np.array([-.2, 14, -4]), (0, 1, 9), B0 + k * 1.5, 2.1, 14, 30, 1, 0, 0, 1., GREEN if k % 2 else PALE, .5, 3, 0)

# --- the ghost goes with it: out between the teeth, low over the valley, a turn against the last light, and up into the aurora ---
G0 = B0 + 2.5; key = np.array([[0, 0, 20, -55], [1.0, 0, 18, 8], [2.0, 2, 2, 76], [3.1, 11, -30, 142], [4.3, 19, -63, 204], [5.5, 10, -68, 254], [6.7, -24, -50, 284], [7.9, -66, -14, 290], [9.4, -100, 80, 250], [12., -60, 190, 170], [14., -20, 260, 110]]); q = np.linspace(-6, 16, 900); path = np.stack([curve(key[:, 0], key[:, i], np.clip(q, 0, 14)) for i in (1, 2, 3)], -1); path[q < 0] += (q[q < 0, None]) * [0, 0, 58]
seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at = lambda s: np.stack([np.interp(s, seg, path[:, i]) for i in range(3)], -1); s0 = np.interp(np.clip(t - G0, -6, 16), q, seg); flap = 2 * np.pi * (t - G0) / 2.7; show_ = smooth(G0 + .1, G0 + 1.4, t) * (1 - smooth(END - 1.8, END - .2, t)); Bq, Bp = [], []
for k in range(NB):
    s = s0 - STEP * k; p = at(s) + np.array([0, 1, 0]) * (1.5 * np.sin(flap - .5 * k + 2) * (.35 + k / NB))[:, None]; d = at(s + 3) - at(s - 3); d[np.linalg.norm(d, axis=1) < 1e-6] = [0, 0, 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); turnrate = np.gradient(np.unwrap(np.arctan2(d[:, 0], d[:, 2])), t); bank = np.clip(turnrate * 48, -48, 48)
    x = d; z = np.cross(x, np.array([0, 1., 0])); z /= np.linalg.norm(z, axis=1, keepdims=True); m = qmat(np.stack([x, np.cross(z, x), z], -1)); m = qmul(m, quat((1, 0, 0), bank)); Bq.append(m); Bp.append(p - qrot(m, np.array([-STEP * k, 0, 0.])))
first = S.bones(np.array(Bp), 1, np.array(Bq), home=np.array(Bp) + np.array([qrot(Bq[k], np.array([-STEP * k, 0, 0.])) for k in range(NB)]), light=np.maximum(show_, .02))
def along_(v): u = np.clip(-v[:, 0] / STEP, 0, NB - 1.001); i = np.floor(u); return first + i, first + i + 1, u - i
S.put(P['ghost'], first, second=along_, mat=1)
kb = 5; f1, f2, f3 = 26 * np.sin(flap) + 7, 24 * np.sin(flap - .75) - 4, 16 * np.sin(flap - 1.4) - 3; glide = 1 - .55 * smooth(6.5, 8, t - G0) * (1 - smooth(10, 11, t - G0)); f1, f2, f3 = f1 * glide, f2 * glide, f3 * glide
for s in (-1, 1):
    U = lambda p: np.array([p[0], p[2], s * p[1]]); q0, p0 = Bq[kb], Bp[kb]; ids = []
    for piv, ang in ((U(ROOT_), f1), (U(ELBOW), f2), (U(WRIST), f3)): qn = qmul(q0, quat((1, 0, 0), -s * ang)); pn = p0 + qrot(q0, piv) - qrot(qn, piv); q0, p0 = qn, pn; ids.append(S.bones(pn, 1, qn, home=Bp[kb] + qrot(Bq[kb], np.array([-30., 0, 0])), light=np.maximum(show_, .02)))
    def reach(v, ids=ids):
        y = np.abs(v[:, 2]); w1, w2 = smooth(12, 18, y), smooth(24, 34, y); a = np.where(y < 21, ids[0], ids[1]); b = np.where(y < 21, ids[1], ids[2]); return a, b, np.where(y < 21, w1, w2)
    S.put(P[f'wing{(s + 1) // 2}'], ids[0], second=reach, mat=1)
for k in range(14): q_ = G0 + 1 + k * .5; i = min(int(q_ * S.fps), S.n - 1); p = Bp[8][i] + qrot(Bq[8][i], np.array([-48., 0, 0])); soft.add(p + r.normal(0, 5, 3), r.normal(0, 1.5, 3), q_, 2.8, 2.5, 12, .5, .6, 0, 1., (GREEN, PALE, BLUE)[k % 3], .40, 3, 0)
print('ghost from', round(G0, 1), 'to', END, 'span', np.array(Bp).reshape(-1, 3).min(0).round(), np.array(Bp).reshape(-1, 3).max(0).round())
# --- the fire does not stay in the bones: it breaks out of the snow behind who woke the heart, and at last the jaws spit it after them ---
NOW = dict(fire=GREEN, snow_=(.70, 1., .88))
for k, (zz_, hit) in enumerate(FRONT(A_.follow(15, 50, 372, 25., .5), TRIG[1], {2: (100, 2.7), 7: (228, 5.9)})): A_.poke(P['flame'], A_.line(zz_, (-9, 7, 1, 14, -15, 5, -5, -1, -12, 2, 16, -8, 4, -17, 9)[k]), zz_, max(hit, 1.9), 2., 3.6, A_.r.uniform(.95, 1.25), 10., 'FROSTBURN!', light=1.1, wobble=4, deep=.5, **NOW); soft.add(A_.on(A_.line(zz_, (-9, 7, 1, 14, -15, 5, -5, -1, -12, 2, 16, -8, 4, -17, 9)[k]), zz_, 4.), (0, 5, 0), max(hit, 1.9), 2.3, 7, 13, .6, 0, 0, 1., GREEN if k % 2 else PALE, .5, 3, 0)
MOUTH = np.array([-5., -434 + 14., 1345.]) - O
for k in range(9): hit = B0 + 2.6 + k * .56; zz_ = 1446 + (k * 37 % 100) * .98; A_.lob(P['splinter'], MOUTH, A_.line(zz_, (-9, 8, 0, 14, -14, 5, -5, 11, -12)[k]), zz_, hit, 1.7, 4.4, 1.9, say='FROSTBURN!', deep=.5, trail=GREEN, lie=1.7, boom=1.35, light=1.6, sparks=PALE, **NOW)
A_.struck(tint=GREEN); danger.report()
# --- early on the run: the tip of its tail sticks out of the snow. Whoever rings it wakes the rest, and that sweeps the run ---
TRIG2 = np.array([7., 300.]); STAND2 = np.array([-6.5, float(snow(-6.5, 306.)), 306.]); YAW2 = 200.; O2 = np.array([0., float(snow(0., 400.)), 400.]); T2 = Show(25, 10); tt = T2.t; twitch = np.exp(-tt * .45) * smooth(0, .1, tt); under = 5.5 * smooth(1.6, 2.6, tt) * (1 - smooth(21.5, 24.3, tt))
T2.put(P['tip'], T2.bones(np.stack([0 * tt, -under, 0 * tt], -1), 1., qmul(quat((0, 1, 0), 30 * np.sin(tt * 7.) * twitch), quat((0, 0, 1), 9 * np.sin(tt * 9.4) * twitch)), light=1 + 1.2 * twitch))
B_ = Stage(NAME, O2, TRIG2, snow, 14., 20, mark=(.10, 1., .45)); TALL = 34.6
for k, (d, side, hit, turned_) in enumerate(((52, 1, 2.1, 6), (104, -1, 2.7, -8), (162, 1, 4.4, -5), (186, -1, 8.6, 8))): zz_ = TRIG2[1] + d; B_.limb(P['tail'], TALL, B_.line(zz_, side * 27), zz_, max(hit - 1.95, .1), hit, 1.5, -side * (90 + turned_), 1., 2.3, 'WHIPPED!', push=8.5, n=9, sway=15., boom=1.35, fire=GREEN)
for k, (zz_, hit) in enumerate(B_.follow(11, 70, 226, 21.5, .5)): B_.poke(P['comb'], B_.line(zz_, (-13, 9, 16, -6, 12, -15, 3, -10, 14, -3, 8)[k]), zz_, hit, 1.6, 3.4, B_.r.uniform(.85, 1.15), 6., 'SPIKED!', yaw=B_.r.uniform(-15, 15), fire=GREEN)
flash(B_.soft, B_.on(STAND2[0], STAND2[2], 4.), .02, 20, GREEN, .5); B_.struck(tint=GREEN); B_.danger.report()
if 'look' in ARG:
    light((1., .6, .35), (.12, .10, .24), 2.4, (-.669, .208, .7135), .8); SECOND[0] = IM
    studio(NAME + 'B', T2, B_.S, B_.soft, IM, [('t', (5, 5, -13), (0, 3, 0), 0, 50), ('sc', B_.on(7, 322, 6), B_.on(4, 356, 6), 1.5, 75), ('sc', B_.on(7, 322, 6), B_.on(4, 356, 3), 2.4, 75), ('sc', B_.on(4, 396, 6), B_.on(0, 440, 3), 5.4, 75)])
if 'near' in ARG:
    light((1., .6, .35), (.12, .10, .24), 2.4, (-.669, .208, .7135), .8); g = int((G0 + 5.) * S.fps); C = Bp[6][g] + qrot(Bq[6][g], np.array([-34., 0, 0])); SECOND[0] = IM
    studio(NAME, trigger, S, soft, IM, [('t', (4.5, 3.6, -7), (0, 2.4, 0), 0, 55), ('t', (-6.5, 3, -4.5), (0, 2.8, 0), .3, 55), ('s', C + [-60, 60, -80], C, G0 + 5, 70), ('s', C + [80, 6, -40], C, G0 + 5.6, 70), ('sc', C + [-10, -50, -120], C, G0 + 6.2, 70), ('s', C + [30, -40, 90], C, G0 + 4.6, 75)])
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='THE DRAGON BREATHES!', sub='You woke its heart', second='Assets/Alpspace/Dragon/Act/Act.png')
save(NAME, O2, T2, B_.S, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='TAIL WHIP!', sub='You trod on its tail', radius=9)
