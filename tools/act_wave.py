"""Frozen Wave: ring the wreck's bell and a whale of ice and sea water leaps across the run. blender -b --factory-startup --python tools/act_wave.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Wave'; SHEET = f'{ROOT}/Assets/Alpspace/{NAME}/Act/Act.png'; os.makedirs(os.path.dirname(SHEET), exist_ok=True); begin(); snow = Snow(NAME)
Z = 1572.; O = np.array([-8., float(snow(-8, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-17., 1442.]); STAND = np.array([-24.5, float(snow(-24.5, 1444)), 1444]); YAW = 52.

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
P = dict(whale=whale(), bell=bell(), clapper=clapper(), bow=bow(), **{f'slab{k}': flat(obj(f'slab{k}', chunk((3.2, 2.6, .9), 20 + k, .3, 16), ICE), 25) for k in range(3)}, **{f'shard{k}': flat(obj(f'shard{k}', chunk((.8, .7, 1.9), 30 + k, .35, 11), ICE), 25) for k in range(3)})
print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(bow=.62, whale=.55, bell=1.3, clapper=.8, **{f'slab{k}': .55 for k in range(3)}, **{f'shard{k}': .7 for k in range(3)}), ao=.7, reach=1.6)

# --- the trigger: 0 struck, 25 ready again. The bell swings out and rings down ---
def bones_of_trigger():
    T = Show(25, 10); t = T.t; still = T.bones(np.zeros((T.n, 3))); swing = 62 * np.exp(-t * .55) * np.sin(t * 3.3); lag = 62 * np.exp(-t * .5) * np.sin(t * 3.3 - .8) * smooth(0, .4, t); hang = np.array([0, 6.78, 3.45]); b = T.bones(np.tile(hang, (T.n, 1)), 1, quat((1, 0, 0), swing)); c = T.bones(np.tile(hang, (T.n, 1)), 1, quat((1, 0, 0), lag * 1.15))
    T.put(P['bow'], still); T.put(P['bell'], b, scale=1.35); T.put(P['clapper'], c, scale=1.35); return T
trigger = bones_of_trigger()

# --- the leap ---
S = Show(9.); T0, T1 = .95, 4.45; A, B = np.array([-46., -4, -9]), np.array([43., -4, 9.]); HIGH = 20.5; soft = Soft()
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
def burst(c, t0, n, power, seed, lean):
    r = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, 11)[:-1] + r.uniform(-.2, .2, 10)
    for k, q in enumerate(a): # a crown of tilted slabs
        p = c + np.array([math.cos(q) * r.uniform(4.3, 5.4), 0, math.sin(q) * r.uniform(4.3, 5.4)]); p[1] = float(ground(p[0], p[2])) - .1; up = pop(S.t, t0 + r.uniform(0, .12), .35, .35) * (1 - smooth(7.2, 8.6, S.t)); b = S.bones(p + np.array([0, 1, 0]) * (up[:, None] - 1) * 1.6, up, qmul(quat((0, 1, 0), 90 - math.degrees(q)), quat((1, 0, 0), -(38 + r.uniform(-10, 14)) * np.clip(up, 0, 1.2)))); S.put(P[f'slab{k % 3}'], b, scale=r.uniform(.8, 1.25), glow=.0)
    v = np.stack([r.normal(lean[0], 5.5, n), r.uniform(.55, 1.25, n) * power, r.normal(lean[2], 5.5, n)], -1); b = fall(S, c + np.stack([r.normal(0, 1.6, n), np.full(n, 1.5), r.normal(0, 1.6, n)], -1), v, t0 + r.uniform(0, .22, n), floor=ground, clear=lambda x, y, z: (abs(x + O[0] - snow.mid(z + O[2])) < 13) & (y - ground(x, z) < 7), lane=lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 22, gone=7.3 + r.uniform(0, .6, n), scale=1)
    for k in range(n): S.put(P[f'shard{k % 3}'] if k % 4 else P[f'slab{k % 3}'], b + k, scale=r.uniform(.6, 1.25) * (.62 if k % 4 == 0 else 1.))
HA, HB = at(np.interp(.045, way, far)), at(np.interp(.955, way, far)); HA[1], HB[1] = float(ground(HA[0], HA[2])), float(ground(HB[0], HB[2])); tA, tB = T0 + .045 * (T1 - T0) - .05, T0 + .955 * (T1 - T0)
burst(HA, tA, 15, 15., 4, (3., 0, 1.)); burst(HB, tB, 13, 13., 5, (2., 0, 0))
# water: thrown up where it breaks out, streaming off its body, and the great splash
sea = (.80, .95, .94)
for c, t0, n, p in ((HA, tA, 15, 17.), (HB, tB, 19, 21.)):
    for k in range(n): a = rng.uniform(0, 2 * math.pi); w = rng.uniform(1.5, 7.5); high = k % 3 != 0; soft.add(c + np.array([math.cos(a) * 1.8, .8, math.sin(a) * 1.8]), (math.cos(a) * w, p * rng.uniform(.6, 1.1) if high else 4.5, math.sin(a) * w), t0 + rng.uniform(0, .28), rng.uniform(1.9, 3.1), 2.4, rng.uniform(7, 11.5) if high else 13, 1.1, 5.5 if high else 1., .035 if high else 0, 0, sea, .88)
for k in range(24): f = rng.uniform(.10, .86); t = T0 + f * (T1 - T0) + rng.uniform(.15, .75); p = at(np.interp(f, way, far)); soft.add(p + rng.normal(0, .8, 3) - [0, 1.6, 0], (rng.uniform(5, 11), rng.uniform(-1, 3), rng.uniform(-1, 1)), t, 1.5, 1.4, rng.uniform(4, 6.5), .8, 9., .05, 0, sea, .62)
if 'near' in ARG:
    light((1., .86, .62), (.30, .38, .42), 3.0, strength=.8); c = at(np.interp(.48, way, far)); t = T0 + .62 * (T1 - T0)
    studio(NAME, trigger, S, soft, IM, [('t', (10, 4, -14), (0, 4.8, .8), .45, 48), ('t', (-8, 3, 16), (0, 5, 1), 0, 45), ('s', c + [-4, -9, -30], c, t, 60), ('sc', c + [26, 8, -12], c, t, 60), ('sc', HA + [18, 6, -34], HA + [6, 5, 0], T0 + .7, 60), ('sc', HB + [-22, 8, -36], HB + [0, 7, 0], T1 + .5, 60)])
if 'look' in ARG:
    light((1., .86, .62), (.30, .38, .42), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, dict(Terrain=(.62, .72, .76), Rocks=(.03, .30, .28), Solid=(.03, .30, .28))); R.pics((-3, -1.6, -.5, 1.3, 1.9, 2.5, 3.1, 3.8, 4.7), 'wave_ride.jpg')
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW)
