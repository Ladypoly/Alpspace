"""Frozen Wave, five acts. A, on the last crest: ring the wreck's bell and a whale of ice and sea water leaps right over the run; ice rains down and its wash rolls across. Early: open the captain's chest, and the kraken's arms come up and beat down on the snow. blender -b --factory-startup --python tools/act_wave.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Wave'; K_ = 3600. # how much further down the last crest lies than on the first mountain
if os.environ.get('WAVE_ACT'): import act_lib; ROOT = act_lib.ROOT = os.environ['WAVE_ACT']; OUT = act_lib.OUT = ROOT + '/output/acts/' # a trial that leaves Assets alone
SHEET = f'{ROOT}/Assets/Alpspace/{NAME}/Act/Act.png'; os.makedirs(os.path.dirname(SHEET), exist_ok=True); begin(); snow = Snow(NAME)
Z = 1464. + K_; O = np.array([-14., float(snow(-14, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-19., 1345. + K_]); STAND = np.array([-28., float(snow(-28., 1347 + K_)), 1347 + K_]); YAW = 52.

# --- paints ---
def icy(n):
    a = n.at((.16, 1, 1)); big = n.noise(1.1, 6., .6, a, .8); deep = n.ramp(big, (.30, (.004, .050, .066)), (.48, (.010, .165, .170)), (.62, (.040, .400, .360)), (.78, (.30, .78, .70)))
    lace = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.mix(n.at((.35, .8, .8)), n.node('TexNoise', 1, Vector=n.at((.4, 1, 1)), Scale=1.2, Detail=3.), .28), Scale=1.5); foam = n.ramp(n.math('ADD', lace, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(9.), .5), .16)), (.0, 1.), (.045, .55), (.10, 0.)); c = n.mix(deep, (.72, .90, .88), n.math('MULTIPLY', foam, .75)); return c, big, foam
def whale_paint(n):
    c, big, foam = icy(n); z = n.axis(2); y = n.node('SeparateXYZ', 1, _0=n.node('TexCoord', 3)); x = n.axis(0); belly = n.ramp(n.math('ADD', n.math('MULTIPLY', z, -.30), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.3), .5), .8)), (.10, 0.), (.42, 1.)); front = n.ramp(n.math('MULTIPLY', x, -1 / 27.), (.50, 1.), (.62, 0.))
    c = n.mix(c, n.ramp(n.noise(3.5, at=n.at((.3, 1, 1))), (.35, (.42, .70, .70)), (.65, (.80, .93, .92))), belly); pleat = n.ramp(n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', y, 9.5))), (.0, 1.), (.32, 0.)); c = n.mix(c, (.010, .13, .15), n.math('MULTIPLY', n.math('MULTIPLY', pleat, belly), n.math('MULTIPLY', front, .85)))
    back = n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.6, 7.), .5), 1.3)), (.72, 0.), (.88, 1.)); c = n.mix(c, (.86, .93, .95), back); return c, n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(big, (.56, 0.), (.80, 1.)), n.math('SUBTRACT', 1., belly)), .34)
def ice_paint(n): c, big, foam = icy(n); return n.mix(c, (.80, .94, .94), n.math('MULTIPLY', n.edge(.12), .9)), n.math('MULTIPLY', n.ramp(big, (.5, 0.), (.8, 1.)), .22)
def wood(n):
    g = n.noise(4., 7., .65, n.at((1., 1., .10)), .6); c = n.ramp(g, (.25, (.020, .012, .008)), (.5, (.085, .048, .026)), (.72, (.21, .125, .07))); c = n.mix(c, (.42, .29, .17), n.math('MULTIPLY', n.edge(.06), .8)); return snowy(n, n.mix(c, (.010, .008, .008), n.ramp(n.noise(26., 2., .5, n.at((1, 1, .04))), (.60, 0.), (.68, .9))), .62)
def bronze(n):
    c = n.ramp(n.noise(5.), (.3, (.26, .115, .022)), (.7, (.62, .34, .075))); c = n.mix(c, (.06, .24, .19), n.ramp(n.noise(2.2, 7., .7), (.55, 0.), (.70, .85))); return n.mix(c, (1., .74, .30), n.math('MULTIPLY', n.edge(.05), 1.))
def iron(n): return snowy(n, n.mix(n.ramp(n.noise(8.), (.35, (.018, .019, .022)), (.7, (.075, .062, .055))), (.32, .30, .28), n.edge(.03)), .75)
def rope(n): return n.ramp(n.node('TexWave', 0, dict(bands_direction='DIAGONAL'), Scale=7., Distortion=1.), (.2, (.16, .10, .05)), (.8, (.58, .43, .25)))
glass = lambda n: ((1., .62, .20), 1.)
IRON, WOOD, BRONZE, ROPE, GLASS, ICE, WHALE = [paint(*a) for a in (('iron', iron), ('wood', wood), ('bronze', bronze), ('rope', rope), ('glass', glass), ('ice', ice_paint), ('whale', whale_paint))]

# --- the whale: 27 m, nose at x 0, tail at x -27 (Blender: along x, back up +z) ---
L = 27.; NB = 14
U = [0, .012, .04, .09, .16, .24, .33, .42, .52, .62, .71, .79, .86, .92, .965, 1.]
WIDE = [.05, .55, 1.18, 1.80, 2.30, 2.62, 2.72, 2.60, 2.26, 1.78, 1.30, .90, .60, .38, .26, .16]; BACK = [.04, .26, .52, .84, 1.30, 1.74, 1.98, 2.04, 1.90, 1.60, 1.26, .96, .74, .56, .40, .16]; BELLY = [.05, .62, 1.30, 1.92, 2.44, 2.66, 2.56, 2.20, 1.72, 1.26, .92, .70, .54, .42, .30, .14]
def whale():
    n, seg = 44, 30; us = np.linspace(0, 1, n) ** 1.15; w, b, d = [curve(U, a, us) for a in (WIDE, BACK, BELLY)]; pts = []
    for u, ww, bb, dd in zip(us, w, b, d):
        r = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; y, z = math.cos(a), math.sin(a); throat = math.exp(-((u - .20) / .20) ** 2) * max(0, -z); e = .86 if z > 0 else .92; y_ = math.copysign(abs(y) ** e, y) * ww * (1 + .10 * throat); z_ = z * (bb if z > 0 else dd * (1 + .16 * throat)); lip = math.exp(-((z + .10) / .14) ** 2) * smooth(.16, .10, u) if u < .16 else 0; ridge = .16 * math.exp(-(y / .20) ** 2) * (z > 0) * float(smooth(.66, .74, u) - smooth(.90, .97, u)); r.append((-u * L, y_ * (1 + .07 * lip), z_ + ridge))
        pts.append(r)
    body = rings(pts, WHALE, 'whale'); parts = [body]
    s = np.linspace(0, 1, 11)
    for side in (1, -1): # long wings, as humpbacks have them, with knobs along the front
        line = np.stack([-6.6 - 5.2 * s ** 1.3, side * (2.1 + 7.2 * s - 1.0 * s * s), -1.15 - .9 * s + 1.5 * s * s], -1); c = np.interp(s, [0, .15, .5, .8, .95, 1], [2.1, 2.35, 1.95, 1.35, .75, .18]) * (1 + .07 * np.sin(s * 34)); parts.append(fin(line, c, c * .17, None, WHALE, f'wing{side}', 10))
        line = np.stack([-26.0 - 2.3 * s ** 1.6 + .9 * np.sin(s * 3.14) * .3, side * (.05 + 4.5 * s), .12 + .55 * s * s], -1); c = np.interp(s, [0, .2, .5, .8, .95, 1], [1.5, 2.15, 1.75, 1.05, .50, .10]); parts.append(fin(line, c, c * .13 + .04, None, WHALE, f'fluke{side}', 8))
        e = obj('eye', lathe([(0, -.17), (.13, -.11), (.18, 0), (.13, .11), (0, .17)], 10), GLASS); shift(e, (-4.55, side * 2.28, -.42)); parts.append(e)
    d = np.linspace(0, 1, 6); parts.append(fin(np.stack([-17.2 - 1.1 * d, 0 * d, 1.55 + 1.35 * d], -1), np.interp(d, [0, .5, 1], [2.6, 1.35, .16]), np.interp(d, [0, 1], [.34, .05]), None, WHALE, 'dorsal', 8))
    r = np.random.default_rng(3)
    for k in range(17): # ice grown on its back
        u = r.uniform(.10, .66); y = r.uniform(-.62, .62); ww, bb = np.interp(u, U, WIDE), np.interp(u, U, BACK); h = r.uniform(.55, 1.5) * (1 - .5 * abs(y)); q = obj('spike', lathe([(.30 * h, 0), (.26 * h, .35 * h), (0, 1.25 * h)], 5), ICE); shift(q, (-u * L, y * ww, bb * math.sqrt(1 - y * y) - .16), Matrix.Rotation(-y * .9, 4, 'X') @ Matrix.Rotation(-.55 + r.uniform(-.2, .2), 4, 'Y')); parts.append(q)
    return join('whale', parts)

# --- the bell in what is left of a bow ---
def bell():
    prof = [(.0, 0), (.78, .0), (.80, .04), (.72, .10), (.60, .26), (.50, .52), (.45, .82), (.42, .98), (.34, 1.10), (.18, 1.17), (0, 1.19)]; b = obj('bell', lathe(prof[1:], 28, False), BRONZE); inner = obj('inner', lathe([(.70, .02), (.52, .24), (.42, .55), (.36, .95), (0, 1.02)][::-1], 20, False), BRONZE)
    parts = [b, inner] + [obj('band', tube([(r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, 29)[:-1]] + [(r, 0, h)], .022, 6, False), BRONZE) for r, h in ((.665, .17), (.475, .68), (.44, .90))] + [obj('crown', tube([(-.15, 0, 1.14), (-.17, 0, 1.36), (0, 0, 1.47), (.17, 0, 1.36), (.15, 0, 1.14)], .05, 8), BRONZE)]
    return shift(join('bell', parts), (0, 0, -1.47))  # hangs from its own origin
def clapper(): return join('clapper', [obj('c', tube([(0, 0, -.35), (0, 0, -1.30)], .03, 8), IRON), obj('d', lathe([(0, -1.52), (.10, -1.49), (.135, -1.40), (.09, -1.29), (.03, -1.24)], 12), IRON), obj('r', tube([(0, 0, -1.48), (.03, .01, -1.9), (0, .02, -2.5)], .032, 6), ROPE), obj('k', lathe([(0, -2.72), (.10, -2.66), (.12, -2.56), (.06, -2.46), (0, -2.44)], 8), ROPE)])
def bow():
    r = np.random.default_rng(8); parts = []; s = np.linspace(0, 1, 13); keel = lambda h: float(np.interp(h, [-1.2, .5, 2.5, 4.5, 6.5, 8.], [-1.9, -1.5, -.75, .25, 1.45, 2.5]))
    parts.append(flat(obj('stem', tube([(0, keel(-1.2 + 9.2 * q), -1.2 + 9.2 * q) for q in s], [.40 - .12 * q for q in s], 4, True, 1.3, (1, 0, 0)), WOOD), 30))
    def hull(side, u, h, out=0.): w = (1.15 + .50 * max(h, 0) ** .8) * math.sin(min(u, 1.) * 1.45) ** .8; return (side * (w + .10 + out), keel(h) - .25 - 4.6 * u ** 1.15, h + .35 * u)  # the shape of a ship's cheek
    for side in (1, -1):
        for u in (.22, .50, .80): top = r.uniform(4.6, 6.3) - 2.4 * u * (side > 0); parts.append(flat(obj('rib', tube([hull(side, u, h, -.17) for h in np.linspace(-1.2, top, 8)], .15, 4, True, 1.2, (0, 1, 0)), WOOD), 30))
        for k in range(9): # planking, torn off at different lengths, some missing
            h = -.45 + k * .60; end = r.uniform(.55, 1.05) * (1 - .055 * k) * (.8 if side > 0 else 1.); start = 0. if r.random() > .16 else .30
            if (side, k) in ((1, 4), (-1, 6)): continue
            bm = bmesh.new(); us = np.linspace(start, end, 7); R = []
            for u in us: jag = r.uniform(-.05, .05); R.append([bm.verts.new(hull(side, u, h + jag * (u == us[-1]), .0)), bm.verts.new(hull(side, u, h + .55, .0)), bm.verts.new(hull(side, u, h + .55, .13)), bm.verts.new(hull(side, u, h, .13))])
            for A_, B_2 in zip(R, R[1:]):
                for q in range(4): bm.faces.new((A_[q], A_[(q + 1) % 4], B_2[(q + 1) % 4], B_2[q]))
            bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); parts.append(flat(obj('plank', bm, WOOD), 30))
            for _ in range(2 if k in (3, 5, 7) else 0): u = r.uniform(.15, end - .03); p = hull(side, u, h + .03, .07); parts.append(shift(obj('icicle', lathe([(0, -r.uniform(.5, 1.3)), (.045, -.3), (.075, .05)], 5, False), ICE), p))
        parts.append(flat(obj('wale', tube([hull(side, u, 5.05, .16) for u in np.linspace(0, .62 if side > 0 else .8, 6)], .14, 4, True, 1., (0, 0, 1)), BRONZE), 30))
    parts.append(flat(obj('arm', tube([(0, 1.0, 6.65), (0, 2.3, 7.0), (0, 3.9, 7.35)], [.20, .18, .14], 4, True, 1.2, (1, 0, 0)), WOOD), 30)); parts.append(obj('knee', tube([(0, .75, 5.0), (0, 1.35, 6.05), (0, 2.5, 6.85)], [.13, .13, .11], 6), IRON)); parts.append(obj('hook', tube([(0, 3.45, 7.2), (0, 3.45, 6.78)], .05, 8), IRON))
    q = np.linspace(0, 1, 34); a = -.75 + q * 9.6; rad = 1.02 * (1 - q) ** .85 + .10; parts.append(obj('scroll', tube([(0, 2.55 - 1.0 * math.cos(-.75) * 0 + (rad[i] * math.sin(a[i]) + .72), 9.0 - rad[i] * math.cos(a[i])) for i in range(34)], np.interp(q, [0, .1, .6, 1], [.30, .30, .17, .13]), 8, True, .8, (1, 0, 0)), BRONZE)) # the gilded scroll on the prow
    parts.append(shift(obj('boss', lathe([(.0, -.26), (.17, -.22), (.21, 0), (.17, .22), (0, .26)], 10), BRONZE), (0, 3.22, 9.0), Matrix.Rotation(math.pi / 2, 4, 'Y')))
    for side in (1, -1): # ship's lanterns
        x = side * 1.75; y = -.25; z = 5.75; parts += [obj('l', tube([(side * .2, .9, 6.5), (side * 1.1, .4, 6.75), (x, y, 6.62)], .045, 6), IRON), obj('g', lathe([(.17, z), (.22, z + .28), (.17, z + .55)], 6), GLASS), obj('t', lathe([(.27, z + .55), (.24, z + .62), (.05, z + .80), (0, z + .86)], 6), IRON), obj('b', lathe([(.0, z - .08), (.22, z - .05), (.20, z + .02)], 6), IRON)]; [shift(p, (x, y, 0)) for p in parts[-3:]]
    m = obj('drift', lathe([(0, .62), (1.5, .55), (3.0, .32), (4.3, .02), (4.9, -.5)][::-1], 26), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.60, .74, .82)), (.7, (.86, .92, .96))))); [setattr(v, 'co', Vector((v.co.x, v.co.y * .8 - 1.4, v.co.z * (1 + .5 * math.sin(v.co.x * 1.3) * math.cos(v.co.y))))) for v in m.data.vertices]; parts.append(m)
    return join('bow', parts)
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
def skin_paint(n):
    b = n.noise(1.5, 7., .65, n.at((1, 1, .55)), .7); c = n.ramp(b, (.28, (.050, .010, .060)), (.48, (.20, .030, .115)), (.64, (.46, .085, .16)), (.80, (.72, .26, .24))); c = n.mix(c, (.012, .10, .13), n.ramp(n.noise(5., 4., .6), (.56, 0.), (.66, .75))); y = n.node('SeparateXYZ', 1, _0=n.node('TexCoord', 3)); return n.mix(c, (.80, .52, .42), n.ramp(y, (.25, 0.), (.60, .85)))
SKIN = paint('skin', skin_paint); CUP = paint('cup', lambda n: n.mix((.92, .72, .58), (.42, .13, .14), n.edge(.05))); EYE = paint('eye', lambda n: ((1., .74, .10), 1.)); SLIT = paint('slit', lambda n: (.004, .003, .006))
GOLD = paint('gold', lambda n: (n.mix(n.ramp(n.noise(7., 3.), (.3, (.70, .34, .03)), (.7, (1., .66, .12))), (1., .92, .50), n.math('MULTIPLY', n.edge(.04), .9)), .45)); FOAM = paint('foam', lambda n: n.mix(n.ramp(n.node('SeparateXYZ', 2, _0=n.node('TexCoord', 3)), (.8, (.010, .16, .20)), (2.4, (.05, .44, .44)), (3.7, (.35, .82, .78))), (.90, .98, .98), n.ramp(n.math('ADD', n.noise(1.3, 8., .7, n.at((1.4, .6, .6)), 1.), n.math('MULTIPLY', n.node('SeparateXYZ', 2, _0=n.node('TexCoord', 3)), .10)), (.62, 0.), (.80, 1.))))
ARM = 13.
def arm(): # one of the kraken's: thick below, its cups on the side it strikes with (blender +y), the tip a paddle
    h = np.linspace(0, ARM, 15); R_ = np.interp(h / ARM, [0, .15, .5, .8, .88, .95, 1.], [1.55, 1.25, .88, .50, .62, .46, .05]); P = [obj('arm', tube([(.10 * math.sin(q * 1.1), 0, q) for q in h], R_, 11, True, 1., (0, 1, 0)), SKIN)]
    for k in range(9): q = 2.3 + k * 1.16; w = float(np.interp(q, h, R_)); [P.append(shift(obj('cup', lathe([(.36 * w ** .7, -.06), (.33 * w ** .7, .16), (.15 * w ** .7, .05)], 7, False), CUP), (s_ * w * .42, w * .88, q), Rz(-s_ * 22) @ Rx(-90))) for s_ in (1, -1)]
    return join('arm', P)
def head(): # what they belong to: a great bag with two burning eyes
    P = []; n, seg = 15, 18; R = []
    for k in range(n):
        u = k / (n - 1); h = -1 + 13.5 * u; w = float(np.interp(u, [0, .15, .32, .5, .7, .88, .97, 1.], [4.6, 4.2, 3.7, 4.5, 4.7, 3.1, 1.3, .1])); R.append([(w * math.cos(a) * (1 + .05 * math.sin(5 * a + h)), w * .86 * math.sin(a) + .9 * u * u * 3, h) for a in np.linspace(0, 2 * math.pi, seg, False)])
    P.append(rings(R, SKIN, 'bag'))
    for s_ in (1, -1):
        P += [shift(obj('eye', lathe([(0, -.55), (.85, -.35), (1.15, 0), (.85, .35), (0, .55)], 14, False), EYE), (s_ * 2.35, -2.75, 4.4), Rz(s_ * 34) @ Rx(90)), shift(obj('slit', lathe([(0, -.1), (.8, 0), (0, .1)], 4, False), SLIT), (s_ * 2.62, -3.22, 4.4), Rz(s_ * 34) @ Rx(90) @ Matrix.Diagonal((.30, 1.1, 1, 1)))]
        P.append(obj('brow', tube([(s_ * .7, -3.6, 5.0), (s_ * 2.2, -3.65, 5.9), (s_ * 3.8, -2.2, 6.1)], [.45, .62, .35], 7), SKIN)); P.append(fin(np.array([(s_ * 3.6, .8, 9.6), (s_ * 5.2, 1.5, 10.8), (s_ * 6.2, 2.0, 11.6)]), np.array([4.2, 2.8, .4]), np.array([.7, .4, .1]), None, SKIN, f'f{s_}', 8))
    for k in range(5): a = math.pi * (1.1 + .2 * k); P.append(obj('curl', tube([(3.2 * math.cos(a), 3. * math.sin(a), -.4), (5.6 * math.cos(a), 5.4 * math.sin(a), 1.4), (7.4 * math.cos(a), 7.2 * math.sin(a), .5), (7.8 * math.cos(a) + .8, 7.8 * math.sin(a), -.7)], [1.1, .85, .5, .2], 7), SKIN))
    return join('head', P)
def chest():
    P = [flat(obj('box', box((4.6, 2.9, 2.1), (0, 0, 1.35), .10, 1), WOOD), 30), flat(obj('in', box((4.1, 2.4, .1), (0, 0, 2.36), .02, 1), SLIT), 30)] + [flat(obj('band', box((.34, 3.04, 2.2), (x, 0, 1.35), .04, 1), BRONZE), 30) for x in (-1.7, 0, 1.7)] + [flat(obj('rim', box((4.74, 3.04, .22), (0, 0, 2.32), .04, 1), BRONZE), 30)]
    r = np.random.default_rng(4); P.append(obj('heap', lathe([(2.0, 0), (1.5, .42), (.7, .82), (0, .95)], 14, False), GOLD)); [setattr(v, 'co', Vector((v.co.x, v.co.y * .58, v.co.z + 2.2))) for v in P[-1].data.vertices]
    for k in range(26): a, w = r.uniform(0, 6.28), r.uniform(.2, 1.7); P.append(shift(obj('coin', lathe([(.24, -.035), (.24, .035), (0, .05)], 8, False), GOLD), (w * math.cos(a), .58 * w * math.sin(a), 2.32 + .92 * (1 - (w / 2.) ** 1.6)), Rx(r.uniform(-50, 50)) @ Ry(r.uniform(-50, 50))))
    for k in range(6): a = r.uniform(3.6, 5.8); P.append(shift(obj('coin', lathe([(.26, -.035), (.26, .035), (0, .05)], 8, False), GOLD), (3.1 * math.cos(a), 2.6 * math.sin(a), .55), Rx(r.uniform(-30, 30))))
    m = obj('drift', lathe([(0, .62), (2.6, .5), (4.2, .22), (5.2, -.5)][::-1], 20), bpy.data.materials['snowdrift']); P.append(m); return join('chest', P)
def lid(): # hinged at its origin, reaching to -y
    bm = bmesh.new(); A_ = np.linspace(0, math.pi, 9); R = [[bm.verts.new((x, -1.45 - 1.45 * math.cos(a), 1.15 * math.sin(a))) for a in A_] for x in (-2.3, 2.3)]
    for k in range(8): bm.faces.new((R[0][k], R[1][k], R[1][k + 1], R[0][k + 1]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[1]); bm.faces.new((R[0][0], R[0][-1], R[1][-1], R[1][0])); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P = [flat(obj('lid', bm, WOOD), 40)]
    P += [obj('band', tube([(x, -1.45 - 1.5 * math.cos(a), 1.2 * math.sin(a)) for a in A_], .17, 4), BRONZE) for x in (-1.7, 0, 1.7)] + [flat(obj('lock', box((.8, .3, .95), (0, -3.0, -.12), .06, 1), GOLD), 30), shift(obj('hole', lathe([(.0, -.02), (.14, 0), (0, .02)], 8, False), SLIT), (0, -3.17, -.12), Rx(90))]; return join('lid', P)
def crest(): # a breaker that rolls: its lip hangs over to +y
    prof = [(-5.2, -.6), (-3.4, .7), (-1.7, 2.3), (-.3, 3.7), (.9, 4.15), (2.1, 3.75), (2.7, 2.9), (2.5, 2.35), (1.9, 2.95), (1.0, 2.9), (.45, 2.0), (.6, .8), (1.4, -.6)]; P = []; R = []
    for x in np.linspace(-6.2, 6.2, 13): e = max(0., 1 - abs(x / 6.2) ** 2.6); w = .72 + .28 * math.sin(x * 1.1 + 1); R.append([(x, y * (.55 + .45 * e) + .5 * math.sin(x * .8), (z + .6) * (.10 + .90 * e) * (.86 + .14 * w) - .6) for y, z in prof])
    return join('crest', [rings(R, FOAM, 'crest')])
def tooth(): # a fang of the reef: thick below, bent, its edge torn
    h = np.linspace(0, 1, 11); P_ = [(1.9 * q ** 2.1 - .25 * math.sin(q * 6), .22 * math.sin(q * 4 + 1), -1.2 + 10.2 * q) for q in h]; o = [obj('tooth', tube(P_, np.interp(h, [0, .12, .4, .75, .93, 1.], [1.75, 1.62, 1.12, .58, .24, .04]), 9, True, 1., (0, 1, 0)), ICE)]; r_ = np.random.default_rng(41)
    for k in range(7): a = r_.uniform(0, 2 * math.pi); w = r_.uniform(.35, .75); o.append(shift(obj('foot', chunk((1.5 * w, 1.2 * w, 2.4 * w), 60 + k, .3, 11), ICE), (1.6 * math.cos(a), 1.6 * math.sin(a), .1), Matrix.Rotation(r_.uniform(-.5, .5), 4, 'X')))
    return flat(join('tooth', o), 28)
def fish(): # of ice, 2.3 m, nose at +y of the model's Blender space so that it flies nose first (z in Unity)
    y = np.linspace(1.15, -.86, 12); u = (1.15 - y) / 2.01; R = [[(w * math.cos(a), q, b * math.sin(a) * (1.08 if math.sin(a) > 0 else 1.)) for a in np.linspace(0, 2 * math.pi, 9, False)] for q, w, b in zip(y, np.interp(u, [0, .12, .35, .7, 1.], [.03, .15, .22, .12, .04]), np.interp(u, [0, .12, .35, .7, 1.], [.04, .22, .40, .22, .09]))]
    o = [rings(R, WHALE, 'body')]
    for up_ in (1, -1): o.append(fin(np.array([(0, -.80, 0), (0, -1.02, up_ * .28), (0, -1.28, up_ * .62)]), np.array([.30, .30, .07]), np.array([.05, .04, .02]), None, ICE, 'tail', 6)); o.append(fin(np.array([(up_ * .18, .35, -.10), (up_ * .55, .12, -.22), (up_ * .88, -.16, -.26)]), np.array([.34, .24, .06]), np.array([.05, .04, .02]), None, ICE, 'wing', 6))
    o.append(fin(np.array([(0, .25, .36), (0, .02, .62), (0, -.25, .74)]), np.array([.55, .34, .08]), np.array([.05, .04, .02]), None, ICE, 'back', 6)); o += [shift(obj('eye', lathe([(0, -.05), (.06, 0), (0, .05)], 8), GLASS), (e_ * .15, .84, .06), Matrix.Rotation(math.pi / 2, 4, 'Y')) for e_ in (1, -1)]
    return join('fish', o)
def spear(): # an icicle off the edge, its point at the origin, 6.5 m up from there
    r_ = np.random.default_rng(47); h = np.linspace(0, 6.5, 12); w = np.interp(h, [0, .7, 2.4, 4.6, 6.0, 6.5], [.03, .15, .36, .66, .82, .70]) * (1 + .10 * np.sin(h * 5.1)); o = [obj('spear', tube([(.07 * math.sin(q * 1.7), .06 * math.cos(q * 1.3), q) for q in h], w, 9, True, 1., (0, 1, 0)), ICE)]
    for k in range(4): a = k * 1.7 + .4; q = r_.uniform(2.2, 3.4); o.append(obj('twin', tube([(.50 * math.cos(a), .50 * math.sin(a), 6.1 - q * j / 4) for j in range(5)], [.32, .25, .17, .09, .02], 6, True, 1., (0, 1, 0)), ICE))
    return flat(join('spear', o), 32)
def valve(name, up_): # half of the pearl's shell: a ribbed bowl 3.6 m wide, its hinge at the origin, opening towards -y of Blender
    n, m = 9, 19; g = []
    for lay in (0, 1):
        g.append([[(math.sin(a) * w * 1.85, -(1 - .06 * math.cos(9 * a)) * w * 3.25 * (.55 + .45 * math.cos(a)), up_ * ((.01 if lay else .10) + (.63 if lay else .70) * max(4 * w * (1 - w), 0) ** .75 + (.05 * math.cos(18 * a) * w if not lay else 0))) for a in np.linspace(-1.5, 1.5, m)] for w in np.linspace(.06, 1, n)])
    bm = bmesh.new(); A_, B_v = [[[bm.verts.new(p) for p in r_] for r_ in q] for q in g]
    for q, rev in ((A_, up_ < 0), (B_v, up_ > 0)):
        for i in range(n - 1):
            for j in range(m - 1): f_ = [q[i][j], q[i][j + 1], q[i + 1][j + 1], q[i + 1][j]]; bm.faces.new(f_[::-1] if rev else f_).material_index = int(q is B_v)
    rim_ = [(A_[-1][j], A_[-1][j + 1], B_v[-1][j + 1], B_v[-1][j]) for j in range(m - 1)] + [(A_[i][e_], A_[i + 1][e_], B_v[i + 1][e_], B_v[i][e_]) for i in range(n - 1) for e_ in (0, m - 1)] + [(A_[0][j], A_[0][j + 1], B_v[0][j + 1], B_v[0][j]) for j in range(m - 1)]
    [bm.faces.new(q) for q in rim_]; bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); half = obj(name, bm, [SHELL, NACRE]); return half if up_ > 0 else join(name, [half, obj('hinge', tube([(x, -.10 + .05 * abs(x), 0) for x in (-.62, -.4, 0, .4, .62)], [.10, .24, .34, .24, .10], 9, True, 1., (0, 1, 0)), SHELL)])  # the lower half carries the hinge
def pearl(): return obj('pearl', lathe([(.55 * math.sin(a), -.55 * math.cos(a)) for a in np.linspace(0, math.pi, 13)], 18), PEARL)
def shellbed(): # the rock it sits on
    o = [obj('drift', lathe([(0, .30), (1.8, .26), (3.1, .02), (4.0, -.55)][::-1], 20), bpy.data.materials['snowdrift'])] + [flat(shift(obj('stone', chunk((1.5, 1.2, 1.0), 70 + k, .3, 12), ICE), (2.3 * math.cos(k * 1.3 + .5), 2.3 * math.sin(k * 1.3 + .5) - .6, .12)), 28) for k in range(4)]; return join('shellbed', o)
def davit(): # what is left of the topmast: a leaning spar with a hook, wreck wood and rope
    o = [flat(obj('spar', tube([(0, .5 * q, -.8 + 7.2 * q) for q in np.linspace(0, 1, 6)], [.30, .28, .26, .23, .20, .16], 7, True, 1., (1, 0, 0)), WOOD), 40), obj('arm', tube([(0, .42, 5.6), (0, -.6, 6.35), (0, -1.7, 6.55)], [.13, .12, .10], 6), WOOD), obj('band', tube([(.29 * math.cos(a), .42 + .29 * math.sin(a), 5.6) for a in np.linspace(0, 2 * math.pi, 13)], .045, 6, False), IRON), obj('stay', tube([(0, .46, 6.3), (.9, 2.1, 3.1), (1.7, 3.5, -.2)], .035, 5), ROPE), obj('hook', tube([(0, -1.7, 6.55), (0, -1.7, 6.32), (.09, -1.7, 6.24), (.02, -1.7, 6.16)], .035, 6), IRON)]
    o += [shift(obj('drift', lathe([(0, .50), (1.0, .42), (2.1, .10), (2.8, -.5)][::-1], 18), bpy.data.materials['snowdrift']), (0, 0, 0))]; return join('davit', o)
def lamp(): # the last of her lanterns, hanging from its own origin
    o = [obj('rope', tube([(0, 0, 0), (0, 0, -.9)], .028, 6), ROPE), obj('g', lathe([(.24, -1.75), (.31, -1.40), (.24, -1.10)], 8), GLASS), obj('top', lathe([(.38, -1.10), (.33, -1.0), (.08, -.84), (0, -.82)], 8), IRON), obj('foot', lathe([(0, -1.92), (.30, -1.88), (.32, -1.75), (.24, -1.74)], 8), IRON)] + [obj('bar', tube([(.31 * math.cos(a), .31 * math.sin(a), -1.76), (.37 * math.cos(a), .37 * math.sin(a), -1.42), (.31 * math.cos(a), .31 * math.sin(a), -1.08)], .022, 5), IRON) for a in (0, 1.57, 3.14, 4.71)]; return join('lamp', o)
SHELL = paint('shell', lambda n: snowy(n, n.mix(n.ramp(n.noise(2.4, 6., .6), (.3, (.10, .055, .06)), (.55, (.36, .22, .20)), (.75, (.66, .50, .42))), (.90, .80, .70), n.math('MULTIPLY', n.edge(.05), .8)), .7)); NACRE = paint('nacre', lambda n: (n.ramp(n.noise(1.6, 4., .6, warp=1.2), (.3, (.55, .62, .74)), (.5, (.86, .78, .80)), (.7, (.72, .86, .80))), .16)); PEARL = paint('pearl', lambda n: (n.ramp(n.noise(1.2, 2.), (.3, (.86, .80, .92)), (.7, (1., .95, .86))), .85))
BOW = bow(); P = dict(tooth=tooth(), fish=fish(), spear=spear(), low=valve('low', -1), high=valve('high', 1), pearl=pearl(), shellbed=shellbed(), davit=davit(), lamp=lamp(), arm=arm(), head=head(), chest=chest(), lid=lid(), crest=crest(), whale=whale(), bell=bell(), clapper=clapper(), bow=BOW, **{f'slab{k}': flat(obj(f'slab{k}', chunk((3.2, 2.6, .9), 20 + k, .3, 16), ICE), 25) for k in range(3)}, **{f'shard{k}': flat(obj(f'shard{k}', chunk((.8, .7, 1.9), 30 + k, .35, 11), ICE), 25) for k in range(3)})
print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(tooth=.6, fish=1., spear=.6, low=.7, high=.7, pearl=.9, shellbed=.4, davit=.55, lamp=1.1, arm=.8, head=.55, chest=.8, lid=.8, crest=.45, bow=.62, whale=.55, bell=1.3, clapper=.8, **{f'slab{k}': .55 for k in range(3)}, **{f'shard{k}': .7 for k in range(3)}), ao=.7, reach=1.6)

# --- the trigger: 0 struck, 25 ready again. The bell swings out and rings down ---
def bones_of_trigger():
    T = Show(25, 10); t = T.t; still = T.bones(np.zeros((T.n, 3))); swing = 62 * np.exp(-t * .55) * np.sin(t * 3.3); lag = 62 * np.exp(-t * .5) * np.sin(t * 3.3 - .8) * smooth(0, .4, t); hang = np.array([0, 6.78, 3.45]); b = T.bones(np.tile(hang, (T.n, 1)), 1, quat((1, 0, 0), swing)); c = T.bones(np.tile(hang, (T.n, 1)), 1, quat((1, 0, 0), lag * 1.15))
    T.put(P['bow'], still); T.put(P['bell'], b, scale=1.35); T.put(P['clapper'], c, scale=1.35); return T
trigger = bones_of_trigger()

# --- the leap ---
A_2 = Stage(NAME, O, TRIG, snow, 11., 20, mark=(1., .22, .0), lit=(1., .30, .0)); S = A_2.S; T0, T1 = .95, 4.45; A, B = np.array([-46., -4, -9]), np.array([43., -4, 9.]); HIGH = 19.5; soft, danger = A_2.soft, A_2.danger
A[1], B[1] = float(ground(A[0], A[2])) - 3, float(ground(B[0], B[2])) - 3
way = np.linspace(-.35, 1.45, 721); path = A + (B - A) * way[:, None]; path[:, 1] = A[1] + (B[1] - A[1]) * way + 4 * HIGH * way * (1 - way); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at = lambda d: np.stack([np.interp(d, far, path[:, k]) for k in range(3)], -1); s0 = np.interp(0, way, far); s1 = np.interp(1, way, far)
nose = s0 + (S.t - T0) / (T1 - T0) * (s1 - s0) * 1.0 + 0 * S.t; out = (S.t > T0 - .3) & (S.t < T1 + 1.7); B_ = []
for k in range(NB):
    d = nose - L * k / (NB - 1); p = at(d); tan = at(d + .6) - at(d - .6); q = look(tan); q = qmul(q, quat((0, 0, 1), 34 * smooth(T0 + .3, T0 + 1.9, S.t) - 10 * smooth(3, 4.4, S.t))); q = qmul(q, quat((1, 0, 0), (5 + 9 * (k / (NB - 1)) ** 2) * np.sin(S.t * 4.2 - k * .42)))
    B_.append(S.bones(p, out.astype(float), q, p))
# the model lies along -x with its back up: turned so that its nose looks along z, and every slice sits on its own bone
def spine(v): f = np.clip(-v[:, 2] / L * (NB - 1), 0, NB - 1 - 1e-6); i = f.astype(int); return B_[0] + i, B_[0] + i + 1, smooth(0, 1, f - i)
S.put(P['whale'], B_[0], turn=quat((0, 1, 0), -90), second=spine)
PIV = np.zeros((NB, 3)); PIV[:, 2] = -L * np.arange(NB) / (NB - 1)  # where each bone sits in the model
for k in range(NB): Q = np.array(S.turn[B_[k]]); S.pos[B_[k]][:, :3] -= qrot(Q, np.tile(PIV[k], (S.n, 1)))
# the ice breaks open, slabs stand up round the hole, pieces fly
def breakout(c, t0, n, power, seed, lean):
    r = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, 11)[:-1] + r.uniform(-.2, .2, 10)
    for k, q in enumerate(a): # a crown of tilted slabs
        p = c + np.array([math.cos(q) * r.uniform(4.3, 5.4), 0, math.sin(q) * r.uniform(4.3, 5.4)]); p[1] = float(ground(p[0], p[2])) - .1; up = pop(S.t, t0 + r.uniform(0, .12), .35, .35) * (1 - smooth(9., 10.2, S.t)); b = S.bones(p + np.array([0, 1, 0]) * (up[:, None] - 1) * 1.6, up, qmul(quat((0, 1, 0), 90 - math.degrees(q)), quat((1, 0, 0), -(38 + r.uniform(-10, 14)) * np.clip(up, 0, 1.2)))); S.put(P[f'slab{k % 3}'], b, scale=r.uniform(.8, 1.25), glow=.0)
    v = np.stack([r.normal(lean[0], 5.5, n), r.uniform(.55, 1.25, n) * power, r.normal(lean[2], 5.5, n)], -1); b = fall(S, c + np.stack([r.normal(0, 1.6, n), np.full(n, 1.5), r.normal(0, 1.6, n)], -1), v, t0 + r.uniform(0, .22, n), floor=ground, clear=lambda x, y, z: (abs(x + O[0] - snow.mid(z + O[2])) < 13) & (y - ground(x, z) < 7), lane=lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 22, gone=9. + r.uniform(0, .6, n), scale=1)
    for k in range(n): S.put(P[f'shard{k % 3}'] if k % 4 else P[f'slab{k % 3}'], b + k, scale=r.uniform(.6, 1.25) * (.62 if k % 4 == 0 else 1.))
HA, HB = at(np.interp(.045, way, far)), at(np.interp(.955, way, far)); HA[1], HB[1] = float(ground(HA[0], HA[2])), float(ground(HB[0], HB[2])); tA, tB = T0 + .045 * (T1 - T0) - .05, T0 + .955 * (T1 - T0)
breakout(HA, tA, 15, 15., 4, (3., 0, 1.)); breakout(HB, tB, 13, 13., 5, (2., 0, 0))
# water: thrown up where it breaks out, streaming off its body, and the great splash
sea = (.80, .95, .94)
for c, t0, n, p in ((HA, tA, 15, 17.), (HB, tB, 19, 21.)):
    for k in range(n): a = rng.uniform(0, 2 * math.pi); w = rng.uniform(1.5, 7.5); high = k % 3 != 0; soft.add(c + np.array([math.cos(a) * 1.8, .8, math.sin(a) * 1.8]), (math.cos(a) * w, p * rng.uniform(.6, 1.1) if high else 4.5, math.sin(a) * w), t0 + rng.uniform(0, .28), rng.uniform(1.9, 3.1), 2.4, rng.uniform(7, 11.5) if high else 13, 1.1, 5.5 if high else 1., .035 if high else 0, 0, sea, .88)
for k in range(24): f = rng.uniform(.10, .86); t = T0 + f * (T1 - T0) + rng.uniform(.15, .75); p = at(np.interp(f, way, far)); soft.add(p + rng.normal(0, .8, 3) - [0, 1.6, 0], (rng.uniform(5, 11), rng.uniform(-1, 3), rng.uniform(-1, 1)), t, 1.5, 1.4, rng.uniform(4, 6.5), .8, 9., .05, 0, sea, .62)
# --- in the way: ice thrown up comes down on the run; the wash of its dive rolls over it from the right, and back from the left ---
ICE_ = (.55, .95, 1.); r = np.random.default_rng(21)
for k, (z, aside, hit, src) in enumerate(((1426, -17, 2.6, HA), (1448, -6, 3.2, HA), (1412, 3, 3.6, HA), (1484, -3, 3.9, HA), (1462, 12, 5.7, HB), (1476, -21, 4.0, HB), (1490, -12, 4.6, HB), (1418, -3, 7.2, HB), (1454, 0, 7.9, HB))): A_2.lob(P[f'slab{k % 3}'], src + [0, 2, 0], A_2.line(z + K_, aside), z + K_, hit, 1.5 if src is HA else 1.4, 4.4, 2.6 if k in (3, 5, 6) else r.uniform(1.25, 1.6), say='ICED!', lie=2.4 if k in (3, 5, 6) else 1.7, trail=(.55, .95, 1.), light=1., boom=1.1, snow_=sea, fire=ICE_, lead=1.7)
t = S.t
for x0, x1, z0, z1, g0, g1, sc in ((HB[0] + O[0] - 6, A_2.line(5070, 2), 5070, 5052, 4.75, 7.5, 1.), (HB[0] + O[0] - 6, A_2.line(5025, 6), 5052, 5014, 5.0, 7.9, .9), (HA[0] + O[0] + 6, A_2.line(5068, -13), 5080, 5066, 6.4, 8.9, .95), (HA[0] + O[0] + 6, A_2.line(5030, -15), 5056, 5024, 6.7, 9.2, .85)):
    u = np.clip((t - g0) / (g1 - g0), 0, 1); u = u * (1.35 - .35 * u); x, z = x0 + (x1 - x0) * u - O[0], z0 + (z1 - z0) * u - O[2]; g_ = np.asarray(ground(x, z), float); g_ = np.convolve(np.pad(np.where(np.isfinite(g_), g_, np.nanmean(g_)), 4, 'edge'), np.ones(9) / 9, 'valid'); d = np.array([x1 - x0, 0, z1 - z0]); L_ = float(np.linalg.norm(d)); d /= L_; s_ = np.array([d[2], 0, -d[0]]); rise = smooth(g0 - .25, g0 + .35, t) * (1 - smooth(g1 - .35, g1 + .35, t)); pos = np.stack([x, g_ + .25 * np.sin(t * 7) - 2.2 * (1 - rise), z], -1); yaw = math.degrees(math.atan2(d[0], d[2]))
    S.put(P['crest'], S.bones(pos, (rise > .01) * (.35 + .65 * rise), qmul(quat((0, 1, 0), yaw), quat((1, 0, 0), 5 * np.sin(t * 5 + x0)))), scale=sc)
    m = (t >= g0) & (t <= g1); soft.path(x[m], z[m], t[m], A_2.ground, 11. * sc, tint=A_2.lit, alpha=.9)
    for a in (-3.9, 0, 3.9): danger.add(t, pos + s_ * a * sc, 2.7 * sc, g0 + .15, g1 - .1, 'WASHED AWAY!', g0 - 1.6, high=4. * sc, push=(8.5 * d[0], 8.5 * d[2] - 1.), deep=.8, every=.3)
    for k in range(5): q = g0 + .2 + k * (g1 - g0) / 5; i = int(q * S.fps); soft.add(pos[i] + s_ * rng.uniform(-4, 4) + [0, 3.6, 0], d * 9 + [0, 4.5, 0], q, 1.2, 2.2, 6.5, 1.2, 7., .03, 0, sea, .8)
A_2.struck(tint=ICE_); danger.report()

# --- early on the run: the captain's chest ---
TRIG2 = np.array([-28., 644.]); STAND2 = np.array([-16.5, float(snow(-16.5, 651.)), 651.]); YAW2 = 22.; O2 = np.array([-28., float(snow(-28., 740.)), 740.]); B2 = Stage(NAME, O2, TRIG2, snow, 12.5, 20, mark=(1., .22, .0), lit=(1., .26, .0)); C = B2.S; t = C.t
T2 = Show(25, 10); tt = T2.t; T2.put(P['chest'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)), light=1 + 1.2 * np.exp(-tt * .4) * (tt > 0))); op = pop(tt, 0, .30, .35) * (1 - smooth(22.8, 23.4, tt)); T2.put(P['lid'], T2.bones(np.tile([0., 2.42, 1.5], (T2.n, 1)), 1., quat((1, 0, 0), 14 + 98 * op)))
HX, HZ = -63., 752.; h_ = B2.on(HX, HZ); up = smooth(.35, 1.5, t) * (1 - smooth(10.2, 11.6, t)); look_ = np.degrees(np.arctan2(TRIG2[0] + 6 - HX, TRIG2[1] + 26 * t - HZ - 14)); C.put(P['head'], C.bones(h_ + np.stack([0 * t, (up - 1) * 15.5 + .5 * np.sin(t * 1.9) * up, 0 * t], -1), (up > .01) * 1.35, qmul(quat((0, 1, 0), look_ + 180), quat((1, 0, .3), 5 * np.sin(t * 1.5))), light=.9 + .35 * np.sin(t * 5))); burst(B2.soft, h_, .4, 7, 6, 18, 13, 11, 2.2)
for k, (z, side, hit) in enumerate(((690, -1, 1.95), (724, 1, 2.75), (704, -1, 4.3), (735, 1, 3.8), (789, -1, 4.7), (728, 1, 6.0), (780, 1, 5.9), (750, -1, 7.1), (772, 1, 8.0), (792, -1, 8.6))):
    size = (1.05, 1.15, .95)[k % 3]; aside = side * (17 if k % 2 else 13); x = B2.line(z, aside); B2.limb(P['arm'], ARM, x, z, max(hit - 1.9, .12), hit, 1.5 if k in (1, 4) else 1.0, -side * (90 + (12, -10, 5, -16)[k % 4]), size, 1.45 * size, 'SLAPPED!', push=8.5, fire=ICE_, snow_=sea)
for x, z, t0, s_ in ((-52, 742, .8, 1.5), (-75, 760, 1.0, 1.4), (-66, 735, 1.2, 1.2)): B2.limb(P['arm'], ARM, x, z, t0, 9.8, .2, -40., s_, 1.6, 'SLAPPED!', real=False, fire=ICE_, snow_=sea)
flash(B2.soft, B2.on(STAND2[0], STAND2[2], 3.), .02, 22, (1., .72, .2), .5); B2.struck(tint=(1., .72, .2)); B2.danger.report()
# --- the needle's eye: the reef bites. Pairs of fangs shoot up left and right of a gap; ride through between them ---
def small(ringz, ringu, su, sz, seconds, seed, tint=ICE_, r9=7):
    """A little act: its ring ringu beside the middle line at ringz, its trigger su, sz further on, its show 110 m down the run"""
    tr = np.array([float(snow.mid(ringz)) + ringu, ringz]); st = np.array([tr[0] + su, 0, ringz + sz]); st[1] = float(snow(st[0], st[2])); oz = ringz + 110; o = np.array([float(snow.mid(oz)), float(snow(float(snow.mid(oz)), oz)), oz]); return tr, st, o, Stage(NAME, o, tr, snow, seconds, 20, seed=seed, mark=(1., .22, .0), lit=(1., .26, .0))
TRIG3, STAND3, O3, B3 = small(1936., -4., 13., 5., 10.5, 31); T3 = Show(25, 10); tt = T3.t; back = 1 - smooth(22., 24.2, tt); tip = smooth(.05, .9, tt) ** 2 * back
T3.put(P['tooth'], T3.bones(np.tile([0., -.2, 0], (T3.n, 1)), 1., qmul(quat((0, 1, 0), 90.), quat((0, 0, 1), -74 * tip + 5 * np.sin(tt * 14) * np.exp(-tt * 3) * (tt > .9)))), scale=.72)
for k, (z, aside, hit, gap) in enumerate(((1994, -3, 2.0, 8.4), (2030, -36, 2.7, 9.), (2040, 6, 3.3, 8.4), (2072, 33, 3.9, 9.), (2086, -2, 4.7, 8.0), (2118, -34, 5.4, 9.), (2136, 2, 6.2, 8.0), (2168, 30, 6.8, 9.), (2182, -6, 7.6, 8.4))):
    x = B3.line(z, aside)
    for s_ in (1, -1): B3.poke(P['tooth'], x + s_ * gap, z + s_ * 1.5, hit + .12 * (s_ > 0), 1.9 if k % 2 else 2.6, 3.0, (1.05, .92, 1.15)[k % 3], 9., 'BITTEN!', yaw=0. if s_ > 0 else 180., tilt=0., boom=.7, snow_=sea, fire=ICE_, lead=1.75, push=7.5)
B3.struck(tint=ICE_); burst(B3.soft, B3.on(STAND3[0], STAND3[2]), .85, 4, 2.4, 6., 6, 5, 1.3, sea); B3.danger.report()

# --- the parted sea: the pearl goes back, its shell shuts, and a shoal of ice fish leaps from wall to wall ---
TRIG4, STAND4, O4, B4 = small(3196., 3., -13., 6., 11., 37); T4 = Show(25, 10); tt = T4.t; S4 = B4.S; t = S4.t; rr = np.random.default_rng(53)
shut = smooth(.35, .75, tt) * (1 - smooth(21.5, 23.5, tt)); T4.put(P['shellbed'], T4.bones(np.zeros((T4.n, 3)))); T4.put(P['low'], T4.bones(np.tile([0., .95, .9], (T4.n, 1)), 1., quat((1, 0, 0), 8.)), scale=1.1); T4.put(P['high'], T4.bones(np.tile([0., .95, .9], (T4.n, 1)), 1., quat((1, 0, 0), 62 - 54 * shut + 3 * np.sin(tt * 20) * np.exp(-np.maximum(tt - .75, 0) * 5) * (tt > .7)), light=1 + .8 * shut), scale=1.1)
T4.put(P['pearl'], T4.bones(np.stack([0 * tt, 1.35 + 2.2 * (1 - smooth(0, .4, tt)) * (tt > 0) * 1., -.55 + 0 * tt], -1), ((tt > 0) & (tt < .8)) + .0, light=1.6), scale=.9)
for school, (z0, t0, n, side) in enumerate(((3262, 1.3, 11, 1), (3318, 3.4, 13, -1), (3368, 5.6, 11, 1), (3300, 8.0, 9, -1))): # out of one wall, over the riders, into the other
    for k in range(n):
        a = t0 + .10 * k + rr.uniform(0, .12); d = rr.uniform(1.5, 1.8); z = z0 + rr.uniform(-9, 9) + .8 * k; u = np.clip((t - a) / d, 0, 1); xw = 38 + rr.uniform(-1, 2); x0 = B4.line(z, -side * xw); x1 = B4.line(z + 7, side * xw); y0 = float(snow(B4.line(z, 0), z)) + rr.uniform(9, 14); y1 = y0 - rr.uniform(1, 5); top = rr.uniform(6, 9.5)
        p = np.stack([x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 4 * top * u * (1 - u), z + 7 * u], -1) - O4; vel = np.stack([0 * u + (x1 - x0), (y1 - y0) + 4 * top * (1 - 2 * u), 0 * u + 7.], -1); q = qmul(look(vel), quat((0, 1, 0), 11 * np.sin(t * 21 + k))); S4.put(P['fish'], S4.bones(p, ((t > a) & (t < a + d)) * smooth(0, .06, u) * (1 - smooth(.95, 1., u)), q, light=1.3), scale=rr.uniform(1.1, 1.75))
    for w_, a in ((-side, t0), (side, t0 + 1.9)):
        c = np.array([B4.line(z0 + 4, w_ * 37), float(snow(B4.line(z0, 0), z0)) + 11, z0 + 4]) - O4
        for k in range(4): B4.soft.add(c + rr.normal(0, 1.5, 3), (-w_ * rr.uniform(3, 7), rr.uniform(2, 6), rr.uniform(-3, 3)), a + .22 * k, 1.5, 1.8, 5.5, 1.1, 8., .03, 0, sea, .75)
for k, (z, aside, hit) in enumerate(((3258, 2, 2.35), (3276, -22, 2.8), (3290, 23, 3.3), (3314, 0, 4.4), (3330, -23, 4.9), (3344, 25, 5.3), (3362, -1, 6.4), (3382, 21, 6.9), (3300, -23, 7.5), (3372, -24, 9.0))): # some fall short
    side = 1 if k % 2 else -1; src = np.array([B4.line(z - 8, side * 37), float(snow(B4.line(z, 0), z)) + 13, z - 8]) - O4; B4.lob(P['fish'], src, B4.line(z, aside), z, hit, 1.35, 3.9, 2.4, say='FISH SLAPPED!', lie=1.3, trail=(.55, .95, 1.), light=1.2, boom=.75, snow_=sea, fire=ICE_, lead=1.7, push=7.5, drain=.08)
eye_ = json.load(open(EYES))['eye'] if os.path.exists(EYES := os.path.join(os.environ.get('WAVE_OUT') or f'{ROOT}/Assets/Alpspace/Wave', 'spout.json')) else None
if eye_:
    e_ = np.array(eye_) - O4
    for k in range(5): B4.soft.add(e_ + [1.2, 0, 0], (0, 0, 0), 2.0 + 1.5 * k, 2.1, 3.4, 4.6, 1, 0, 0, 1., (1., .72, .28), .8, 3, 0) # the whale in the wall looks at you
B4.struck(tint=ICE_); flash(B4.soft, B4.on(STAND4[0], STAND4[2], 1.6), .05, 12, (1., .92, .80), .6); B4.danger.report()

# --- the edge of the sea: her last lantern falls, and the curtain drops its icicles; they stand in the snow like spears ---
TRIG5, STAND5, O5, B5 = small(4372., 6., 13., 4., 10.5, 43); T5 = Show(25, 10); tt = T5.t; T5.put(P['davit'], T5.bones(np.zeros((T5.n, 3)))); drop = np.clip(tt - .5, 0, None); there = (tt > 23.5) | (tt < .1); y_ = np.where(there, 6.16, np.maximum(6.16 - 4.9 * drop ** 2, 2.35)); lean = np.where(there, 0, 82 * smooth(.95, 1.35, tt))
T5.put(P['lamp'], T5.bones(np.stack([0 * tt, np.where(lean > 40, .55, y_), -1.7 + 0 * tt], -1), 1., quat((1, 0, .2), 30 * np.exp(-tt * .9) * np.sin(tt * 7) * (tt < .5) + lean), light=np.where(there, 1.2, 1.2 * np.exp(-np.maximum(tt - 1., 0) * .5) + .05)))
for k, (z, aside, hit) in enumerate(((4428, 4, 1.9), (4446, -28, 2.5), (4452, 38, 2.9), (4470, -2, 3.4), (4488, -24, 4.0), (4494, 36, 4.4), (4506, 8, 4.9), (4528, -6, 5.5), (4536, -21, 5.9), (4548, 36, 6.4), (4566, 3, 6.9), (4590, -29, 7.4), (4598, 33, 7.9), (4612, 6, 8.3))):
    high_ = 34. + 4 * (k % 3); fly = 1.25; lean_ = (10 if aside > 12 else 14 if aside > -12 else 20); x = B5.line(z, aside); src = B5.on(x, z) + [high_ * math.tan(math.radians(lean_)), high_, -5.]; d_ = B5.on(x, z) - src; vend = d_ / fly - [0, 6.5 * fly, 0]; vend /= np.linalg.norm(vend); up_ = -vend; ax = np.cross([0, 1., 0], up_); an = math.degrees(math.acos(up_[1])); tq = qmul(quat(ax / max(np.linalg.norm(ax), 1e-6), an), quat((0, 1, 0), 57. * k))
    B5.lob(P['spear'], src, x, z, hit, fly, 3.7, rr.uniform(1.0, 1.35), say='SPEARED!', lie=2.0, trail=None, light=1.1, sink=-.55, boom=.8, snow_=sea, fire=ICE_, lead=1.75, turn=tq, rest=1.5, push=7.5)
    for j in range(2): B5.soft.add(src + rr.normal(0, 1, 3), (rr.uniform(-2, 2), -4, rr.uniform(-2, 2)), hit - fly - .1 + .1 * j, 1.1, 1.4, 3.6, .8, 7., .03, 0, sea, .7)
B5.struck(tint=(1., .72, .28)); flash(B5.soft, B5.on(STAND5[0], STAND5[2], 1.), 1.0, 9, (1., .68, .25), .5); B5.danger.report()
if 'near' in ARG:
    light((1., .86, .62), (.30, .38, .42), 3.0, strength=.8); c = at(np.interp(.48, way, far)); t = T0 + .62 * (T1 - T0)
    studio(NAME, trigger, S, soft, IM, [('t', (10, 4, -14), (0, 4.8, .8), .45, 48), ('t', (-8, 3, 16), (0, 5, 1), 0, 45), ('s', c + [-4, -9, -30], c, t, 60), ('sc', c + [26, 8, -12], c, t, 60), ('sc', HA + [18, 6, -34], HA + [6, 5, 0], T0 + .7, 60), ('sc', HB + [-22, 8, -36], HB + [0, 7, 0], T1 + .5, 60)])
if 'near' in ARG:
    studio(NAME + 'B', T2, C, B2.soft, IM, [('t', (5, 5, -12), (0, 2.2, 0), 0, 50), ('t', (5, 5, -12), (0, 2.2, 0), .6, 50), ('sc', h_ + [16, 9, -30], h_ + [0, 7, 0], 2.2, 60), ('sc', B2.on(-30, 672, 5), B2.on(-30, 712, 5), 1.7, 80), ('sc', B2.on(-30, 672, 5), B2.on(-30, 712, 3), 2.72, 80), ('sc', HB + [-42, 8, -40], HB + [-12, 2, -8], 5.6, 60)])
    studio(NAME + 'C', T3, B3.S, B3.soft, IM, [('t', (6, 5, -11), (0, 2.5, 0), 0, 50), ('t', (6, 5, -11), (0, 2.5, 0), 1.2, 50), ('sc', B3.on(B3.line(1990, -3), 1974, 4), B3.on(B3.line(2030, 2), 2030, 3), 2.3, 75), ('sc', B3.on(B3.line(2060, -3), 2062, 5), B3.on(B3.line(2090, -2), 2090, 3), 4.95, 75)])
    studio(NAME + 'D', T4, B4.S, B4.soft, IM, [('t', (4, 4, -8), (0, 1.4, 0), 0, 50), ('t', (4, 4, -8), (0, 1.4, 0), .35, 50), ('t', (4, 4, -8), (0, 1.4, 0), 1.5, 50), ('sc', B4.on(B4.line(3222, 3), 3222, 4), B4.on(B4.line(3270, 0), 3270, 9), 2.2, 80), ('sc', B4.on(B4.line(3290, 3), 3286, 5), B4.on(B4.line(3330, 0), 3330, 9), 4.6, 80)])
    studio(NAME + 'E', T5, B5.S, B5.soft, IM, [('t', (6, 5, -11), (0, 3, 0), 0, 50), ('t', (6, 5, -11), (0, 3, 0), 1.6, 50), ('sc', B5.on(B5.line(4440, 4), 4440, 5), B5.on(B5.line(4480, 0), 4480, 6), 3.2, 80), ('sc', B5.on(B5.line(4500, 4), 4500, 5), B5.on(B5.line(4540, 0), 4540, 6), 6.2, 80)])
if 'look' in ARG:
    light((1., .86, .62), (.30, .38, .42), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, dict(Terrain=(.62, .72, .76), Rocks=(.03, .30, .28), Solid=(.03, .30, .28))); R.pics((-1.6, .4, 1.3, 1.9, 2.5, 3.1, 4.2, 5.4, 6.6), 'wave_ride.jpg'); R = Ride(NAME, O2, T2, STAND2, YAW2, C, B2.soft, IM, snow.mid, dict(Terrain=(.62, .72, .76), Rocks=(.03, .30, .28), Solid=(.03, .30, .28)), z0=TRIG2[1]); R.pics((-1.2, .5, 1.3, 1.9, 2.6, 3.6), 'kraken_ride.jpg')
keep_ = save
def save(name, o, trigger, show, soft, danger=None, *a, **k):
    """What lies still on the snow stops being a danger with the show, not a blink after it."""
    for h in danger.hits if danger else []:
        n = len(h['p']) - 1; late = h['from'] + h['every'] * n - (show.seconds - .35)
        if late > 0: assert np.allclose(h['p'][0], h['p'][-1]), (h['say'], late); h['every'] = round(h['every'] - late / n - .005, 2)
    keep_(name, o, trigger, show, soft, danger, *a, **k)
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='THAR SHE BLOWS!', sub="You rang the ship's bell")
save(NAME, O2, T2, C, B2.soft, B2.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='KRAKEN!', sub="You opened the captain's chest", radius=9)
for b_, (tr, st, o, st_, sh, w, sub, yaw) in dict(C=(TRIG3, STAND3, O3, B3, T3, 'THE REEF BITES!', 'You knocked its tooth out', 0.), D=(TRIG4, STAND4, O4, B4, T4, 'FLYING FISH!', 'You gave the pearl back', -115.), E=(TRIG5, STAND5, O5, B5, T5, 'LOOK UP!', 'Her last lantern fell', 0.)).items(): save(NAME, o, sh, st_.S, st_.soft, st_.danger, b_, ring=[tr[0], float(snow(*tr)), tr[1]], at=list(st), yaw=yaw, word=w, sub=sub, radius=7)
