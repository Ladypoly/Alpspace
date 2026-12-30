"""Midnight Fair. Early: throw the big switch, and the dodgems break out of their rink and race down the run. Late: ride through the ring by the high striker. The mallet comes down, the puck shoots up, the bell rings, and the whole fair answers: a wave of light runs down both sides of the run and fireworks climb over it, always ahead of the rider; some rockets come down on the snow.
blender -b --factory-startup --threads 4 --python tools/act_fair.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act_lib
for q in sys.argv: # --root=<folder>: a mountain that is not in Assets yet
    if q.startswith('--root='): act_lib.ROOT = os.path.abspath(q[7:]); act_lib.OUT = act_lib.ROOT + '/output/acts/'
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
BLACK = paint('black', lambda n: n.mix((.012, .012, .018), (.10, .10, .13), n.edge(.04))); CREAM = paint('cream', lambda n: n.mix(n.ramp(n.noise(3.), (.3, (.70, .60, .44)), (.7, (.92, .84, .66))), (.40, .24, .12), n.ramp(n.noise(7., 6., .7), (.62, 0.), (.72, .6)))); CHROME = paint('chrome', lambda n: n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', n.up(), .5), n.math('MULTIPLY', n.noise(2.), .3)), (.1, (.10, .12, .18)), (.5, (.48, .54, .64)), (.8, (.95, .97, 1.))), (1., 1., 1.), n.edge(.04)))
def lacquer(name, a, b): return paint(name, lambda n: n.mix(n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', n.up(), .55), n.math('MULTIPLY', n.noise(1.5), .3)), (.1, tuple(.35 * x for x in a)), (.6, a), (.95, b)), CREAM_, n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', n.axis(2), .78)), (.075, 1.), (.09, 0.))), (1., .92, .80), n.math('MULTIPLY', n.edge(.05), .7)))
CREAM_ = (.90, .78, .55); LACQ = [lacquer('red_car', (.62, .012, .035), (1., .16, .14)), lacquer('blue_car', (.010, .16, .55), (.10, .55, 1.)), lacquer('gold_car', (.80, .32, .01), (1., .68, .10))]
def dodgem(m, name): # 3.6 m long, looks along +y, its wheels at 0
    n, seg = 9, 18; R = []
    for k, (h, a, b) in enumerate(((.18, 1.06, 1.52), (.30, 1.12, 1.62), (.62, 1.14, 1.66), (.92, 1.06, 1.54), (1.12, .92, 1.36), (1.16, .74, 1.05), (1.00, .66, .92), (.55, .58, .80), (.50, .02, .02))):
        ring_ = []
        for q in range(seg): w = 2 * math.pi * q / seg; c, s_ = math.cos(w), math.sin(w); nose = max(0., s_); ring_.append((a * math.copysign(abs(c) ** .72, c), b * math.copysign(abs(s_) ** .80, s_) - (.12 if k > 4 else 0), h + (.10 * nose ** 2 * (k in (3, 4, 5))) + (.20 * max(0., -s_) ** 2 * (k in (3, 4, 5, 6)))))
        R.append(ring_)
    P = [obj('tub', rings(R[:5]), m), obj('well', rings(R[4:]), BLACK), obj('bump', tube([(1.24 * math.copysign(abs(math.cos(w)) ** .72, math.cos(w)), 1.78 * math.copysign(abs(math.sin(w)) ** .80, math.sin(w)), .40) for w in np.linspace(0, 2 * math.pi, 23)], .20, 6, False), BLACK)]
    P += [flat(obj('seat', box((1.1, .34, .85), (0, -.72, 1.02), .12, 2, Rx(-14)), CREAM), 40), flat(obj('cushion', box((1.1, .72, .26), (0, -.32, .64), .10, 2), CREAM), 40), obj('column', tube([(0, .72, .72), (0, .28, 1.22)], .05, 5, False), CHROME), shift(obj('wheel', tube([(.27 * math.cos(w), .27 * math.sin(w), 0) for w in np.linspace(0, 2 * math.pi, 13)], .045, 5, False), BLACK), (0, .27, 1.24), Rx(42)), obj('trim', tube([(0, .72, 1.18), (0, 1.25, 1.12), (0, 1.58, .78)], [.05, .06, .03], 5), CHROME)]
    P += [shift(obj('lamp', lathe([(0, -.05), (.20, -.03), (.17, .10), (0, .16)], 10, False), AMBER), (x * .62, 1.42, .80), Rx(-80)) for x in (-1, 1)]
    P += [obj('pole', tube([(0, -1.35, 1.0), (0, -1.42, 2.6), (0, -1.62, 4.0)], [.055, .045, .03], 6), CHROME), obj('tip', tube([(0, -1.62, 4.0), (0, -1.95, 4.05)], [.05, .02], 5), CHROME), flat(obj('flag', plate([(0, 0), (.95, .22), (0, .50)], .03, 0), m), 30)]; shift(P[-1], (0, -1.45, 2.9), Rz(-90)); return join(name, P)
def switchboard(): # the rink's main switch, as a fair has it: far too big
    P = [flat(obj('post', tube([(x, .1, -.5), (x, .1, 6.6)], .17, 6), WOOD), 30) for x in (-1.75, 1.75)] + [flat(obj('board', box((3.5, .22, 4.2), (0, 0, 3.7), .05, 1), REDW), 30), flat(obj('plate', box((2.4, .1, 3.1), (0, -.14, 3.5), .04, 1), BLACK), 30)]
    for z, m in ((4.75, AMBER), (2.25, CHROME)): P += [flat(obj('jaw', box((.10, .55, .55), (x, -.42, z), .02, 1), GOLD), 30) for x in (-.62, -.34, .34, .62)] + [flat(obj('base', box((1.6, .16, .5), (0, -.2, z), .03, 1), GOLD), 30)]
    P += [obj('bulb', lathe([(0, -.16), (.14, -.05), (.13, .10), (0, .18)], 7, False), AMBER) for _ in range(16)]
    for k, b in enumerate(P[-16:]): u = k / 16 * 4; e = u - int(u); x, z = ((-1.6 + 3.2 * e, 5.7), (1.6, 5.7 - 3.9 * e), (1.6 - 3.2 * e, 1.8), (-1.6, 1.8 + 3.9 * e))[int(u)]; shift(b, (x, -.16, z), Rx(90))
    for k in range(6): x = -2.3 + k * .92; P.append(flat(obj('awn', rings([[(x, .9, 6.9), (x + .92, .9, 6.9), (x + .92, .9, 6.82), (x, .9, 6.82)], [(x, -1.5, 6.2), (x + .92, -1.5, 6.2), (x + .92, -1.5, 6.12), (x, -1.5, 6.12)], [(x + .06, -1.52, 5.75), (x + .86, -1.52, 5.75), (x + .86, -1.5, 5.72), (x + .06, -1.5, 5.72)]]), CREAM if k % 2 else REDW), 30))
    P.append(obj('drift', lathe([(3.3, -.5), (2.7, .06), (1.6, .34), (0, .46)], 18), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.50, .60, .84)), (.7, (.80, .87, 1.)))))); return join('switchboard', P)
def knife(): # the switch's arm: hinged at its origin, stands along +z
    return join('knife', [flat(obj('blade', box((.12, .16, 1.75), (x, 0, .8), .02, 1), GOLD), 30) for x in (-.48, .48)] + [flat(obj('cross', box((1.3, .2, .24), (0, 0, 1.62), .03, 1), BLACK), 30), obj('shank', tube([(0, 0, 1.6), (0, -.25, 2.2)], .08, 6), GOLD), shift(obj('grip', lathe([(0, 0), (.17, .06), (.21, .5), (.17, .95), (0, 1.02)], 10), REDW), (0, -.2, 2.1), Rx(16))])
def rocket(): # one that comes down again: its nose at the origin, down
    P = [obj('nose', lathe([(0, 0), (.30, .55), (.46, 1.1), (.50, 1.15)], 7, False), REDW), obj('tube', lathe([(.40, 1.12), (.42, 3.4), (.34, 3.55), (0, 3.5)], 7, False), CREAM)] + [obj('band', lathe([(.43, z), (.445, z + .05), (.43, z + .42)], 7, False), LACQ[1]) for z in (1.5, 2.6)] + [flat(obj('fin', plate([(.35, 2.9), (1.0, 3.7), (1.0, 4.2), (.3, 3.6)], .07, 0), GOLD), 30) for _ in range(3)]
    for k, f in enumerate(P[-3:]): shift(f, (0, 0, 0), Rz(120 * k))
    P.append(obj('stick', tube([(.44, 0, 1.4), (.44, 0, 6.6)], .06, 4), WOOD)); return join('rocket', P)
def rings(points):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in points]
    for a, b in zip(R, R[1:]):
        for k in range(len(a)): bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
INKY = paint('inky', lambda n: n.mix((.030, .022, .060), (.16, .13, .26), n.edge(.04))); HEART = paint('heartred', lambda n: n.mix((.62, .012, .035), (1., .20, .16), n.edge(.05)))
MOON = paint('moon', lambda n: (n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', n.up(), .30), n.math('MULTIPLY', n.noise(2.2, 5.), .55)), (.10, (.62, .30, .06)), (.42, (.96, .60, .16)), (.75, (1., .82, .42))), (1., .92, .66), n.edge(.05)), .35))
CARD = paint('cardface', lambda n: n.mix(n.ramp(n.noise(2.5), (.3, (.86, .80, .68)), (.7, (.97, .93, .84))), (.70, .42, .12), n.edge(.05)))
def moonball(): # the fair's moon as it rolls: a gilded ball with a sleeping face to either side, a seam of rivets round it
    P = [obj('ball', lathe([(math.cos(a), math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)], 26), MOON), shift(obj('seam', tube([(1.01 * math.cos(a), 1.01 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 33)], .045, 6, False), GOLD), (0, 0, 0), Ry(90))]
    on = lambda x, z, s, k=1.012: (x * k, s * k * math.sqrt(max(0., 1 - x * x - z * z)), z * k)
    for s in (-1, 1):
        for e in (-1, 1): P += [obj('lid', tube([on(e * (.36 + q), .18 - .09 * (1 - (q / .17) ** 2), s) for q in np.linspace(-.17, .17, 8)], [.012, .026, .034, .036, .036, .034, .026, .012], 6), INKY)]
        P += [obj('mouth', tube([on(q, -.36 - .10 * (1 - (q / .26) ** 2), s) for q in np.linspace(-.26, .26, 9)], [.010, .022, .030, .034, .036, .034, .030, .022, .010], 6), INKY), shift(obj('nose', lathe([(0, -.09), (.08, -.05), (.10, 0), (.07, .07), (0, .10)], 10), MOON), on(0, -.06, s, .99))]
    return join('moonball', P)
def pip_(kind, r, n=26): # outlines of the four signs, in x and z
    if kind == 'heart': return [(r * .062 * 16 * math.sin(a) ** 3, r * .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, n)[:-1]]
    q = [(x, -z + .1 * r) for x, z in pip_('heart', r * .92, n)][::-1]; return q
def card_(name, kind, m, back): # a playing card as big as a barn door, its middle at the origin
    w, h, c = 3.0, 4.4, .42; o = [(sx * (w - c) + c * math.cos(a), sz * (h - c) + c * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 5))]
    P = [flat(obj('leaf', plate(o, .16, .03), CARD), 35), flat(obj('back', plate([(x * .88, z * .92) for x, z in o], .03, 0), back), 35), flat(obj('sign', plate(pip_(kind, 1.75), .03, 0), m), 35)]; shift(P[1], (0, .092, 0)); shift(P[2], (0, -.092, 0))
    for s in (-1, 1): P.append(flat(obj('corner', plate([(x * s, z * s) for x, z in pip_(kind, .52, 13)], .03, 0), m), 35)); shift(P[-1], (-s * 2.25, -.092, s * 3.35))
    for k in range(3): P.append(obj('ring', tube([((1.9 - .55 * k) * math.cos(a), .115, (3.0 - .8 * k) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)], .05, 3, False), GOLD))
    if kind != 'heart': P.append(flat(obj('stalk', plate([(-.10, .1), (.10, .1), (.42, -1.75), (-.42, -1.75)], .03, 0), m), 35)); shift(P[-1], (0, -.094, 0))
    return join(name, P)
def plunger(): # the pinball table's: a spring as thick as an arm, a red knob to pull
    L = 3.2; P = [obj('spring', tube([(.62 * math.cos(a), .62 * math.sin(a), .5 + L * a / (18 * math.pi)) for a in np.linspace(0, 18 * math.pi, 150)], .10, 6, False), CHROME), obj('rod', tube([(0, 0, 0), (0, 0, L + 1.3)], .20, 10), CHROME), shift(obj('knob', lathe([(0, -.75), (.45, -.68), (.85, -.3), (.95, .05), (.80, .45), (.4, .70), (0, .75)], 20), REDW), (0, 0, L + 1.8))]; return join('plunger', P)
def socket(): return join('socket', [obj('cup', lathe([(1.5, -.8), (1.35, .1), (1.0, .32), (.98, .62), (.74, .66), (.72, .3)], 20, False), GOLD), flat(obj('plate', box((3.2, 3.2, .5), (0, 0, -.1), .10, 2), REDW), 35)] + [obj('bulb', lathe([(0, -.14), (.13, -.05), (.12, .09), (0, .16)], 7, False), AMBER) for _ in range(12)])
def linstock(): # a gunner's match: a long staff with an iron fork, the burning rope wound round it
    P = [obj('staff', tube([(0, 0, -.8), (0, 0, 2.2), (.05, 0, 4.6)], [.13, .11, .09], 8), WOOD), obj('collar', lathe([(.15, 4.3), (.22, 4.4), (.22, 4.7), (.13, 4.85)], 10), GOLD), obj('rope', tube([(.17 * math.cos(a), .17 * math.sin(a), 2.4 + .16 * a / 2) for a in np.linspace(0, 8 * math.pi, 60)], .065, 6), CREAM)]
    P += [obj('horn', tube([(.05, 0, 4.7), (s * .42, 0, 5.05), (s * .52, 0, 5.6), (s * .30, 0, 6.0)], [.10, .09, .07, .02], 7), CHROME) for s in (-1, 1)]; P.append(obj('ember', lathe([(0, 4.9), (.16, 5.05), (.22, 5.35), (.12, 5.75), (0, 5.95)], 9), LIGHT)); return join('linstock', P)
def sweet(): # what the cannon is loaded with: a wrapped toffee as big as a car
    P = [obj('toffee', lathe([(0, -.95), (.55, -.90), (.78, -.6), (.84, 0), (.78, .6), (.55, .90), (0, .95)], 14), LACQ[0]), obj('band', lathe([(.85, -.22), (.87, 0), (.85, .22)], 14, False), CREAM)]
    for s in (-1, 1): P.append(obj('frill', lathe([(.16, s * .86), (.22, s * 1.05), (.78, s * 1.62), (.70, s * 1.66), (.12, s * 1.18)][::s], 12, False), CREAM))
    return join('sweet', P)
P = dict(moonball=moonball(), hearts=card_('hearts', 'heart', HEART, LACQ[1]), spades=card_('spades', 'spade', INKY, HEART), plunger=plunger(), socket=socket(), linstock=linstock(), sweet=sweet(), **{f'car{k}': dodgem(LACQ[k], f'car{k}') for k in range(3)}, switchboard=switchboard(), knife=knife(), rocket=rocket(), mallet=mallet(), puck=puck(), bell=bell(), star=star(), streak=streak()); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(car0=1., car1=1., car2=1., switchboard=.6, knife=.8, rocket=.8, mallet=1., bell=.8, puck=.8, star=.4, streak=.7, moonball=1.1, hearts=1., spades=1., plunger=.7, socket=.6, linstock=.7, sweet=.6), ao=.6, reach=1.2)

# --- the striker: a mallet in the snow, the puck in its slot, the bell on top (the tower itself stands in the mountain's model) ---
T = Show(25, 20); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); H = 15.0; low, high = 1.35, H * .80 + .35; DING = .62
swing = 62 - 150 * smooth(0, .16, t) ** 1.6 + 150 * smooth(1.6, 3.4, t); T.put(P['mallet'], T.bones(one((2.3, 1.15, -1.9)), 1, qmul(quat((0, 1, 0), 38), quat((1, 0, 0), swing - 12))))
up = np.where(t < .16, 0, np.where(t < DING, 1 - (1 - np.clip((t - .16) / (DING - .16), 0, 1)) ** 1.7, np.maximum(0, 1 - ((t - DING) / 1.15) ** 2))); up = up + (t > DING + 1.15) * np.abs(np.sin(np.clip((t - DING - 1.15) * 7, 0, math.pi))) * .035; T.put(P['puck'], T.bones(np.stack([0 * t, low + (high - low) * up, 0 * t - .02], 1), 1, light=.55 + 1.6 * (up > .02) * up))
ding = 26 * np.exp(-np.maximum(t - DING, 0) * .85) * np.sin(np.maximum(t - DING, 0) * 9.5) * (t > DING); T.put(P['bell'], T.bones(one((0, H * .84 + .95, -.25)), 1.05, quat((0, 0, 1), ding))); trigger = T

# --- the fireworks: rockets climb from behind the stalls, burst high over the run ---
A_ = Stage(NAME, O, TRIG, snow, 12.2, 24, mark=(1., .08, .22), lit=(1., .08, .22)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; r = np.random.default_rng(5); at = lambda u, z, h: np.array([snow.mid(z) + u - O[0], float(np.interp(z, snow.line[:, 2], snow.line[:, 1])) - O[1] + h, z - O[2]]); sq = math.sqrt(.5)
ball = lambda n: np.stack([np.cos(a := np.arange(n) * 2.39996) * np.sqrt(1 - (y := 1 - 2 * (np.arange(n) + .5) / n) ** 2), y, np.sin(a) * np.sqrt(1 - y * y)], 1)
flat_ = lambda n, f: np.stack([(p := np.array([f(2 * math.pi * k / n) for k in range(n)]))[:, 0], p[:, 1], 0 * p[:, 0]], 1); hoop = lambda n: flat_(n, lambda a: (math.cos(a), math.sin(a))); heart = lambda n: flat_(n, lambda a: (math.sin(a) ** 3 * 1.0, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
def starry(n): c = [((1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(11)]; q = np.linspace(0, 10, n, endpoint=False); return np.stack([np.interp(q, range(11), [p[0] for p in c]), np.interp(q, range(11), [p[1] for p in c]), 0 * q], 1)
A, R_, M, V, Y, W = (1., .62, .16), (1., .13, .30), (.16, 1., .55), (.55, .28, 1.), (.20, .78, 1.), (1., .92, .78)
# second of the burst, u, z, height, size, how wide it opens, colours
LIST = [(1.75, -9, 1206, 40, ball, 66, 17, (A, W)), (2.45, 13, 1236, 47, ball, 72, 20, (R_, A)), (3.10, -13, 1262, 44, hoop, 45, 15, (Y, Y)), (3.15, -13, 1262, 44, ball, 39, 9, (W, W)), (3.75, 8, 1290, 52, starry, 60, 17, (A, A)), (4.35, -15, 1318, 46, ball, 72, 20, (V, M)), (4.95, 14, 1340, 50, ball, 66, 18, (M, W)), (5.55, -2, 1372, 56, heart, 60, 19, (R_, R_)), (6.20, -16, 1394, 48, ball, 72, 20, (Y, V)), (6.30, 17, 1398, 52, ball, 72, 20, (A, R_)), (6.95, 1, 1430, 58, ball, 90, 26, (W, A))]
for i, (tb, u, z, h, form, n, big, cols) in enumerate(LIST):
    n = {66: 40, 72: 40, 90: 54}.get(n, int(n * .78)) # broad sparks, fewer of them
    cols = [tuple(.34 + .66 * x for x in c_) for c_ in cols]
    c = at(u, z, h); d = form(n); L = np.linalg.norm(d, axis=1); q = np.clip((t - tb) / 2.3, 0, 1); a = np.maximum(t - tb, 0); on = (t >= tb) & (q < 1); grow = big * (1 - np.exp(-a * 2.6)); lit = np.where(on, 3.2 + .8 * np.exp(-a * 1.6), .02)
    pos = c + np.stack([0 * a, -1.1 * a * a, 0 * a], 1); b = S.bones(pos, np.where(on, np.maximum(grow, .01), 0), light=lit, home=c); e_ = S.bones(pos, np.where(on, np.maximum(grow, .01), 0) * (1 + (1 / .34 - 1) * q ** 1.6), light=lit, home=c)  # the tail runs after its head and catches up: a spark ends as a point
    tail = lambda v, b=b, e_=e_: (np.full(len(v), b), np.full(len(v), e_), np.interp(np.linalg.norm(v, axis=1) / np.linalg.norm(v, axis=1).max(), [.34, .82, 1], [1, .113, 0])); turn_ = quat((0, 1, 0), 0.)
    for k in range(n):
        v = d[k] / L[k]; th = quat(np.cross([1, 0, 0], v) + 1e-6, math.degrees(math.acos(np.clip(v[0], -1, 1)))); w = 1.45 if form is ball else 1.45; S.put(P['streak'], b, cols[k % 2], scale=(L[k], w, w), turn=th, second=tail)
    if i != 3:  # its way up: a spark with a tail, and a flash
        g0 = at(u * 2.2 + np.sign(u + .1) * 9, z + 6, 2.); t0 = tb - .95; e = np.clip((t - t0) / .95, 0, 1); way = g0 + (c - g0) * (1 - (1 - e[:, None]) ** 1.6); dirn = (c - g0) / np.linalg.norm(c - g0); S.put(P['streak'], S.bones(way - dirn * 4.5, np.where((t >= t0) & (t < tb), 5.5, 0), quat(np.cross([1, 0, 0], dirn), math.degrees(math.acos(dirn[0]))), home=c, light=3.2), W, scale=(1, 1.3, 1.3)); soft.add(c, (0, 0, 0), tb - .03, .9, big * .5, big * 1.7, 1, 0, 0, 1., cols[0], .60, 3, 0)
# --- the wave of light down both sides, one lamp-burst after the other, and little stars that hop out of it ---
for k in range(17):
    z = 1096 + 19 * k; tw = DING + .12 + .17 * k; s = -1 if k % 2 else 1; p = at(s * (22 + 3 * math.sin(k * 2.1)), z, 0); p[1] = float(ground(p[0], p[2])) + 4.5 if np.isfinite(ground(p[0], p[2])) else 4.5; soft.add(p, (0, 1.5, 0), tw, 1.5, 7, 20, 1, 0, 0, 1., (A, R_, Y, A, M)[k % 5], .55, 3, 0)
    if k < 11: j = fall(S, [p + [0, .5, 0]], [(-s * r.uniform(2, 5), r.uniform(13, 17), r.uniform(4, 9))], tw, spin=r.uniform(200, 420, 1), gone=tw + 1.9, g=15., scale=.95); S.put(P['star'], j, (A, W, A, Y)[k % 4] if k % 4 else (1, 1, 1))
# --- some come down again: on the snow, where a red mark is, and go off there ---
r = np.random.default_rng(17); HUES = ((1., .55, .12), (1., .16, .34), (.20, .78, 1.), (.55, .28, 1.), (.16, 1., .55))
def down(k, z, aside, hit, fly=1.7):
    x = A_.line(z, aside); e = A_.on(x, z); src = e + [r.uniform(-9, 9), 46, 14 + r.uniform(-5, 5)]; v = e - src; v = v + [0, -.5 * 13 * fly * fly * .8, 0]; hue = HUES[k % 5]
    A_.lob(P['rocket'], src, x, z, hit, fly, 4.6, 1.25, 13., 'FIREWORKED!', .7, trail=hue, light=1.2, sink=-.5, boom=1.2, fire=hue, turn=qmul(look(v), qmul(quat((1, 0, 0), 90), quat((0, 1, 0), 300 * t))), rest=1.4); flash(soft, e + [0, 3, 0], hit + .72, 26, hue, .5); burst(soft, e, hit + .72, 5, 3, 12, 13, 11, 1.7, tuple(.5 + .5 * c for c in hue), .8)
    d = ball(11) * [1, .8, 1] + [0, .55, 0]; a = np.maximum(t - hit - .72, 0); on = (a > 0) & (a < 1.1); c = e + [0, 2.2, 0]; b = S.bones(c, np.where(on, 6.5 * (1 - np.exp(-a * 3.4)) + .01, 0), light=np.where(on, 3.4 * (1 - a / 1.2), .02)); [S.put(P['streak'], b, tuple(.34 + .66 * q for q in hue), scale=(1, 2.1, 2.1), turn=quat(np.cross([1, 0, 0], w / np.linalg.norm(w)) + 1e-6, math.degrees(math.acos(np.clip(w[0] / np.linalg.norm(w), -1, 1))))) for w in d]
for k, (z, hit) in enumerate(FRONT(A_.follow(10, 56, 212, 22., .5), TRIG[1], {2: (150, 4.9), 4: (168, 4.9), 5: (186, 4.9), 7: (204, 5.0)})): down(k, z, (-8, 9, -2, 3, 2, -2, -13, 2, 0, -9)[k], hit) # four in a row down the usual way, for who is in front: a volley with room on both sides
for k, (d, aside, hit) in enumerate(((98, 23, 1.9), (128, -24, 2.7), (168, 25, 3.8), (206, -25, 5.))): down(k + 2, TRIG[1] + d, aside, hit)
A_.struck(tint=(1., .62, .16)); danger.report()
# --- early on the run: the dodgems ---
TRIG2 = np.array([-3., 262.]); STAND2 = np.array([6.5, float(snow(6.5, 268.)), 268.]); YAW2 = -14.; O2 = np.array([-16., float(snow(-16., 370.)), 370.]); B_ = Stage(NAME, O2, TRIG2, snow, 12., 20, mark=(1., .08, .22), lit=(.10, .55, 1.)); C = B_.S; r2 = B_.r
T2 = Show(25, 10); tt = T2.t; T2.put(P['switchboard'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)), light=.55 + 1.3 * smooth(0, .15, tt) * (1 - smooth(21., 23., tt)) * (1 + .3 * np.sin(tt * 14)))); T2.put(P['knife'], T2.bones(np.tile([0., 3.35, -.42], (T2.n, 1)), 1., quat((1, 0, 0), 4 + 172 * (1 - pop(tt, 0, .16, .06) * (1 - smooth(22.4, 23.6, tt))))))
for k, (lane, t0, pace, x0) in enumerate(zip((-14, 11, -4, 18, -20, 4, 13, -10, 0), (.06, .22, .42, .95, 1.55, 2.2, 2.9, 3.6, 4.3), (28, 26.5, 25, 20.5, 19.5, 19, 18.5, 18.5, 18), (-30, 28, -22, 30, -30, 26, 28, -28, 24))):
    out = B_.on(B_.line(294, x0), 294, 2.); pos, end = B_.roller(P[f'car{k % 3}'], .9, lane, t0, out, 312 + 3 * (k % 3), pace, 506 - 6 * (k % 4), 10.2 + .1 * k, 'BUMPED!', fly=.8, roll=False, hop=.45, weave=5.5, wide=4.4, r=2.35, high=2.3, lift=.25, push=9., drain=.10, scale=1.25, light=1., puffs_=k % 2 == 0, arc=5., rush=8.)
    burst(B_.soft, out - np.array([0, 1.5, 0]), t0, 3, 3.5, 11, 8, 7, 1.5); flash(B_.soft, out, t0, 14, HUES[k % 5], .4)
    for q in np.arange(t0 + .5, end - .2, .55): i = int(q * C.fps); B_.soft.add(pos[i] + [0, 5.0, 0], (r2.uniform(-4, 4), 5, r2.uniform(-2, 8)), q, .45, 2.2, .6, 1., 12., .07, 1., (.55, .85, 1.), 1., 3) # sparks at the pole
e = B_.on(STAND2[0], STAND2[2], 5.); flash(B_.soft, e, .04, 22, (.45, .80, 1.), .45); B_.struck(tint=(.30, .75, 1.)); B_.danger.report()
# --- the three acts of the long fair ---------------------------------------------------------------------------------------------------
bent = View(NAME, (0., 0., 0.)).bend; PLACES = json.load(open(f'{ROOT}/Assets/Alpspace/{NAME}/places.json')); at_ = lambda z, a: np.array([float(snow.mid(z)) + a, float(snow(float(snow.mid(z)) + a, z)), z])
turn_at = lambda p: float(np.ravel(bent.yaw(np.array([p[0]]), np.array([p[2]])))[0])
def near_(p, stand): h = np.array(bent(*stand)).ravel(); return qrot(quat((0, 1, 0), -turn_at(stand)), np.array(bent(*p)).ravel() - h) # a place of the straight mountain as the thing at the side sees it: that one is turned, not bent
AMB, AQ, RS = (1., .62, .16), (.20, .78, 1.), (1., .16, .34)
def tilt_act(): # pull the plunger: the runaway moon is the ball, and goes from bumper to bumper down the table
    TR = at_(1846., 0.)[[0, 2]]; ST = at_(1850., 7.6); O = at_(2010., 0.); G_ = Stage(NAME, O, TR, snow, 12.4, 20, seed=81, mark=AMB, lit=AMB); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r; R = 2.3
    T = Show(25, 20); q = T.t; pull = smooth(0, .22, q) * (1 - smooth(.22, .27, q)); kick = np.exp(-np.maximum(q - .27, 0) * 5) * np.sin(np.maximum(q - .27, 0) * 40) * (q > .27); T.put(P['socket'], T.bones(np.zeros((T.n, 3)), 1.)); T.put(P['plunger'], T.bones(np.stack([0 * q, .5 - .5 * pull + .22 * kick, 0 * q], 1), 1., light=.7 + 1.2 * np.exp(-q) * (q > 0)))
    caps = sorted(PLACES['bumpers']); pts = [(.55, float(snow.mid(1916.)) + 60., 1916.)]; hitat = []; tb = .55
    way_ = [c for c in caps]; way_ = [c for i, c in enumerate(way_) if i == 0 or c[0] - way_[i - 1][0] > 9 or abs(c[1] - way_[i - 1][1]) > 14]
    for i, (z, u, rad) in enumerate(way_):
        x = float(snow.mid(z)) + u; s_ = -1. if u > 0 else 1.; g = np.array([x + s_ * (rad + R) * .92, z - (rad + R) * .38]); d = math.hypot(g[0] - pts[-1][1], g[1] - pts[-1][2]); tb = tb + max(.80, d / 36.); pts.append((tb, g[0], g[1])); hitat.append((tb, x, z, rad))
    for z, a in ((2150., 7.), (2196., -2.), (2262., 5.)): x = float(snow.mid(z)) + a; d = math.hypot(x - pts[-1][1], z - pts[-1][2]); tb += d / 34.; pts.append((tb, x, z))
    p = np.array(pts); end = min(p[-1, 0], 11.9); x, z = np.interp(t, p[:, 0], p[:, 1]), np.interp(t, p[:, 0], p[:, 2]); g_ = np.asarray(snow(x, z), float); g_ = np.where(np.isfinite(g_), g_, np.interp(z, snow.line[:, 2], snow.line[:, 1])); k_ = np.ones(5) / 5; g_ = np.convolve(np.pad(g_, 2, 'edge'), k_, 'valid')
    y = g_ + R * .93 + hops(t, list(p[:, 0]), [1.0 + .5 * (i % 2) for i in range(len(p) - 1)]); pos = np.stack([x, y, z], -1) - O; pos[:, 1] += -30 * (t < .5); S.put(P['moonball'], S.bones(pos, smooth(.5, .62, t) * (t < end), rolling(pos, R, S.fps), light=1.35), scale=R)
    G_.danger.add(t, pos, R + .5, 1.25, end, 'TILT!', 0., high=2 * R, push=9., drain=.12); m = (t >= .6) & (t <= end); soft.path(x[m] - O[0], z[m] - O[2], t[m], G_.ground, 2 * R, tint=AMB, alpha=.85)
    for i, (tb, bx, bz, rad) in enumerate(hitat):
        if tb > end: break
        c = G_.on(bx, bz, 2.6); hue = (AQ, AMB, RS)[i % 3]; flash(soft, c + [0, 2, 0], tb, 15, hue, .5); burst(soft, c - [0, 2, 0], tb, 2, 2.4, 8, 8, 6, 1.3); soft.lay('shock', (c[0], c[2]), 11, tb, tb + .5, G_.ground, tint=hue)
        for j in range(3): a = j * 2.1 + i; S.put(P['star'], fall(S, [c + [0, 1, 0]], [(8 * math.cos(a), r.uniform(9, 14), 8 * math.sin(a) + 5)], tb, spin=r.uniform(200, 420, 1), gone=tb + 1.5, g=16., scale=.7), (AQ, AMB, RS)[(i + j) % 3])
    json.dump([round(float(h[0]), 3) for h in hitat if h[0] <= end] + [round(float(end), 3)], open(f'{ROOT}/output/acts/fair_tilt.json', 'w'))  # for tools/act_sound_fair.py
    e = pos[min(int(end * S.fps) - 1, S.n - 1)]; burst(soft, e, end, 3, 5, 13, 11, 7, 1.7); flash(soft, e, end, 16, AMB, .4); burst(soft, G_.on(p[0, 1], 1916., 2), .5, 3, 3, 9, 8, 6, 1.4)
    G_.struck(tint=AMB); G_.danger.report(); return O, T, G_, TR, ST
def cards_act(): # the tower beside the run comes down, and its cards sweep over the snow
    X, Y, Z_, YAW_ = PLACES['cards']; TR = at_(3612., 19.)[[0, 2]]; ST = at_(3616., 14.3); O = at_(3770., 0.); G_ = Stage(NAME, O, TR, snow, 12.2, 20, seed=91, mark=RS, lit=(1., .20, .42)); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r; TOWER = np.array([X, Y, Z_]); GO = 1.35
    lean = 19.; h = 8.8; H = h * math.cos(math.radians(lean)); step = 2 * h * math.sin(math.radians(lean)) + .8; leaf = []
    for f in range(3):
        for k in range(3 - f):
            for s_ in (-1, 1): leaf.append((np.array([((k - (2 - f) / 2) * step) + s_ * step / 4, f * (H + .25) + H / 2, 0.]), qmul(quat((0, 1, 0), 90.), quat((1, 0, 0), s_ * lean)), f))
        for k in range(2 - f): leaf.append((np.array([(k - (1 - f) / 2) * step, (f + 1) * (H + .25) - .13, 0.]), qmul(quat((0, 0, 1), 90.), quat((0, 1, 0), 90.)), f + .5))
    T = Show(25, 20); q = T.t; base = quat((0, 1, 0), YAW_); dyaw = turn_at(TOWER) - turn_at(ST); back = smooth(22.4, 24.4, q); toss = np.random.default_rng(4)
    for i, (c, tn, f) in enumerate(leaf):
        t0 = GO + .16 * (3 - f) + toss.uniform(0, .10); a = np.clip(q - t0, 0, 3.); out = qrot(base, c); v = qrot(base, np.array([toss.uniform(-3, 3), 1.5 + 1.2 * f, 0])) + np.array([7. + 2 * f, 0, 6.]) # away from the bank, down to the run
        w = TOWER + out + v * a[:, None] + np.stack([.18 * np.sin(q * 11 + f) * smooth(0, .5, q) * (q < t0) * (1 + f), -.5 * 9. * a * a, 0 * q], -1); w = np.where((q > 12)[:, None], TOWER + out + np.array([0, -34., 0]) * (1 - back)[:, None], w); loc = np.array([near_(e, ST) for e in w])
        spin = qmul(quat(toss.normal(size=3), 160 * np.where(q > 12, 0, a)), qmul(base, tn)); T.put(P[('hearts', 'spades')[i % 2]], T.bones(loc, 1. * ((q < t0 + 1.5) | (q > 12)), qmul(quat((0, 1, 0), dyaw), spin), light=.75 + .35 * smooth(0, .4, q) * (q < 12)))
    key = P['hearts']; T.put(key, T.bones(np.stack([0 * q, 1.9 + 0 * q, 0 * q], 1), 1., quat((0, 1, 0), 8 + 720 * smooth(0, 1.6, q)), light=1 + 1.2 * np.exp(-q * 1.5) * (q > 0)), scale=.62) # the ace at the side of the ring: it turns on its corner
    src = TOWER - O
    for k in range(8): soft.add(src + [r.uniform(-4, 9), 1 + 3 * (k % 4), r.uniform(-4, 5)], (5, 2, 4), GO + .3 + .07 * k, 1.7, 2.2, 8, 1.5, 2., 0, .05, (.95, .92, .96), .7)
    for k, (t0, lane, pace, z0) in enumerate(((GO + .5, -9., 30., 3740.), (GO + 1.0, 4., 28., 3752.), (GO + 1.8, -2., 27., 3746.), (GO + 2.7, 11., 27., 3756.), (GO + 3.7, -13., 26., 3750.))): # these come down flat and sledge down the run, one corner up
        pos, end = G_.roller([], .55, lane, t0, src + [6., 9 - k, 4.], z0, pace, 3872., 10.8, 'SHUFFLED!', fly=.95, roll=False, hop=.35, weave=4., wide=6.4, r=3.0, high=2.2, lift=.55, arc=8., rush=7., drain=.10, puffs_=True, boom=False, light=1.2); i = len(S.pos) - 1; Q = S.turn[i]; Q = Q / np.linalg.norm(Q, axis=1, keepdims=True); S.turn[i] = qmul(Q, quat((1, 0, 0), 82.)) * 1.2; S.put(P[('hearts', 'spades')[k % 2]], i, scale=.85); burst(soft, pos[int(end * S.fps) - 1], end, 2, 3, 9, 8, 6, 1.4)
    for k, (z, hit) in enumerate(G_.follow(8, 116., 232., 25., .9)): # and these come down on their edge and stay in the snow like doors
        a = (6., -11., 14., -3., 10., -14., 3., -8.)[k]; x = G_.line(z, a); G_.lob(P[('spades', 'hearts')[k % 2]], G_.on(x, z) + [r.uniform(-4, 4), 34., -10.], x, z, hit, 1.8, 3.9, .95, 10., 'DEALT!', 1.6, trail=None, light=1.2, sink=2.4, boom=.8, fire=(RS, AMB)[k % 2], turn=qmul(quat((0, 1, 0), 30 * (k % 3 - 1) + 540 * (1 - smooth(hit - 1.8, hit, t))), quat((1, 0, 0), 8.)), rest=1.9)
    G_.struck(tint=RS); G_.danger.report(); return O, T, G_, TR, ST
def fire_act(): # light the fuse, race the spark through the barrel, and be there when it goes off
    TR = at_(5194., 0.)[[0, 2]]; ST = at_(5198., 6.6); O = at_(5440., 0.); G_ = Stage(NAME, O, TR, snow, 12.2, 20, seed=101, mark=AMB, lit=AMB); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r; BOOM = 6.6
    T = Show(25, 20); q = T.t; dip = smooth(0, .18, q) * (1 - smooth(.7, 1.5, q)); T.put(P['linstock'], T.bones(np.zeros((T.n, 3)), 1., qmul(quat((0, 0, 1), 10 + 34 * dip), quat((1, 0, 0), 4 * np.sin(q * 3) * dip)), light=.9 + 1.4 * np.exp(-q * .9) * (q > 0)))
    f = np.array([(5204., .9), (5220., 1.2), (5270., 1.9), (5318., 1.5), (5332., 2.6)]); zq = np.interp(t, [.15, 1.0, 4.6], [5204., 5226., 5332.]); up = np.interp(zq, f[:, 0], f[:, 1]); c = np.array([G_.on(G_.line(a), a, b) for a, b in zip(zq, up)]); on = (t > .15) & (t < 4.6)
    S.put(P['star'], S.bones(c, on * (.55 + .12 * np.sin(t * 9)), quat((0, 0, 1), t * 260), light=3.), (1., .86, .6))
    for u in np.arange(.2, 4.55, .16): i = int(u * S.fps); soft.add(c[i], (r.uniform(-3, 3), r.uniform(3, 7), r.uniform(-5, 0)), u, .7, .42, .12, .8, 10., .08, 1., (1., .74, .34), 1., 3)
    for u in np.arange(.4, 4.5, .45): i = int(u * S.fps); soft.add(c[i], (0, 1.6, 0), u, 1.7, .8, 3.2, 1., -.4, 0, .06, (.72, .72, .80), .55)
    M = G_.on(G_.line(5394.), 5396., 7.5); flash(soft, M + [0, 0, 5], BOOM, 40, (1., .78, .42), .55); soft.lay('shock', (M[0], M[2] + 8), 34, BOOM, BOOM + .7, G_.ground, tint=AMB)
    for k in range(9): a = 2 * math.pi * k / 9; soft.add(M + [4 * math.cos(a), 3.5 * math.sin(a), 2], (9 * math.cos(a), 8 * abs(math.sin(a)) + 2, 13), BOOM + .02 * k, 2.4, 4, 13, 1.1, -.4, 0, .10, (.93, .90, .96), .75)
    for k in range(4): soft.add(M + [0, 0, -46 + 10 * k], (0, 3, 9), BOOM + .1 * k, 1.8, 2.5, 7, 1., -.3, 0, .06, (.80, .80, .88), .5) # smoke along the barrel
    n = 44; v = np.stack([r.normal(0, 9, n), r.uniform(9, 23, n), r.uniform(10, 40, n)], -1); b = fall(S, np.tile(M, (n, 1)) + r.normal(0, 2, (n, 3)), v, BOOM + r.uniform(0, .12, n), g=13., spin=r.uniform(200, 500, n), gone=BOOM + r.uniform(2.6, 3.8, n), clear=lambda x, y, z: (np.abs(x + O[0] - snow.mid(z + O[2])) < 10) & (y - np.nan_to_num(np.asarray(G_.ground(x, z), float)) < 5))
    for k in range(n): S.put(P['star'], b + k, tuple(.3 + .7 * w for w in HUES[k % 5]), scale=r.uniform(.45, 1.0) * np.array((1, 1, .8)))
    for k, (z, a, wait) in enumerate(((5440., -9., .9), (5454., 9., 1.3), (5478., -4., 1.7), (5500., 10., 2.1), (5522., -10., 2.5), (5544., 3., 2.9))): # what it was loaded with
        x = G_.line(z, a); fly = min(1.7, .9 + wait * .3); hit = BOOM + wait + .5; G_.lob(P['sweet'], M + [0, 1, 0], x, z, hit, hit - BOOM, 3.8, 1.5, 9., 'SUGAR SHOT!', 1.4, trail=HUES[k % 5], light=1.2, sink=.4, boom=.9, fire=HUES[k % 5], rest=1.5)
    e = ST - O + [0, 5.2, 0]; flash(soft, e, .03, 14, AMB, .45); G_.struck(tint=AMB); G_.danger.report(); return O, T, G_, TR, ST
MORE = {'C': (tilt_act, 'TILT!', 'The runaway moon is in play'), 'D': (cards_act, 'HOUSE OF CARDS!', 'It was never going to stand'), 'E': (fire_act, 'FIRE!', 'The fuse is lit')}
DONE = {k: v[0]() for k, v in MORE.items()}
if 'more' in ARG:
    light((.62, .74, 1.), (.30, .38, .60), 2.2, strength=1.)
    def away(): [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type == 'MESH' and q.data.materials and q.data.materials[0] and q.data.materials[0].name.startswith(('wTerrain', 'wTrees', 'wBuilt'))]
    for k, name, span, times in (('C', 'tilt', (-260, 320), (-1., .6, 1.8, 3.2, 5.0, 7.4)), ('D', 'cards', (-260, 320), (-1., 1.2, 2.0, 2.8, 4.0, 6.0)), ('E', 'fire', (-300, 260), (.6, 2.2, 3.8, 6.8, 7.5, 9.0))): away(); o, tr, g, ring, st = DONE[k]; R = Ride(NAME, o, tr, st, 0., g.S, g.soft, IM, snow.mid, kinds=('Terrain', 'Trees', 'Built'), span=span, z0=ring[1]); R.pics(times, f'{name}_ride.jpg')
if 'near' in ARG:
    light((.62, .72, 1.), (.26, .32, .55), 2.2, strength=.7); studio(NAME + 'B', T2, C, B_.soft, IM, [('t', (3.5, 5, -11), (0, 3.6, 0), 0, 50), ('t', (-3.5, 5, -11), (0, 3.6, 0), .5, 50), ('sc', B_.on(-14, 292, 4), B_.on(-16, 312, 1), 1.6, 70), ('sc', B_.on(-14, 330, 4), B_.on(-14, 350, 1), 3.4, 70)])
if 'near' in ARG:
    light((.42, .60, 1.), (.20, .28, .55), 1.6, strength=.5); studio(NAME, trigger, S, soft, IM, [('t', (-6, 3, -9), (0, 3, 0), 0, 55), ('t', (-3, 5, -20), (0, 7, 0), .5, 55), ('sc', (0, 4, -90), (0, 38, 0), 2.7, 80), ('sc', (0, 4, 10), (0, 45, 90), 4.3, 80), ('sc', (0, 4, 60), (0, 45, 140), 6.0, 85), ('sc', (0, 4, 90), (0, 45, 170), 7.4, 85)])
if 'look' in ARG:
    light((.42, .60, 1.), (.16, .24, .50), 1.6, strength=.5); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, kinds=('Terrain', 'Trees', 'Built')); R.pics((-1.2, .5, 1.8, 2.7, 3.8, 5.0), 'fair_ride.jpg', lift=16.); R = Ride(NAME, O2, T2, STAND2, YAW2, C, B_.soft, IM, snow.mid, kinds=('Terrain', 'Trees', 'Built'), z0=TRIG2[1]); R.pics((-1.2, .6, 1.4, 2.4, 3.4, 4.8), 'dodgem_ride.jpg')
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='MIDNIGHT!', sub='You rang the bell')
save(NAME, O2, T2, C, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='DODGEMS LOOSE!', sub='You threw the big switch', radius=9)
for k, (o, tr, g, ring, st) in DONE.items(): save(NAME, o, tr, g.S, g.soft, g.danger, k, ring=[float(ring[0]), float(snow(*ring)), float(ring[1])], at=list(map(float, st)), yaw=0., word=MORE[k][1], sub=MORE[k][2], radius=8)
