"""Village: blow the giant alphorn and the whole slope outside the bend comes down: a crack runs along it, slabs slide, a wall of snow rolls to the edge of the run and stays there. blender -b --factory-startup --python tools/act_village.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Village'; begin(); snow = Snow(NAME)
O = np.array([-76., float(snow(-76., 2362.)), 2362.]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-9., 2076.]); STAND = np.array([-28., float(snow(-28., 2078)), 2078]); YAW = -28.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

def timber(a, b, c, long_=(1., 1., .10), white=.60): return lambda n: snowy(n, n.mix(n.ramp(n.noise(3.2, 8., .65, n.at(long_), .7), (.25, a), (.52, b), (.75, c)), (.80, .52, .26), n.math('MULTIPLY', n.edge(.05), .7)), white)
HONEY = paint('honey', timber((.20, .075, .018), (.46, .20, .055), (.70, .38, .13), (1., .22, .30), .93)); DARK = paint('dark', timber((.030, .013, .006), (.105, .046, .018), (.22, .11, .045)))
CANE = paint('cane', lambda n: n.ramp(n.node('TexWave', 0, dict(bands_direction='DIAGONAL'), Scale=9., Distortion=.6), (.2, (.10, .035, .010)), (.8, (.40, .19, .06)))); RED = paint('red', lambda n: n.mix(n.ramp(n.noise(4.), (.3, (.42, .010, .014)), (.7, (.74, .030, .030))), (1., .78, .30), n.math('MULTIPLY', n.edge(.05), .9))); GOLD = paint('gold', lambda n: (n.mix(n.ramp(n.noise(5.), (.3, (.55, .27, .05)), (.7, (.95, .58, .15))), (1., .9, .6), n.edge(.04)), .16))
INNER = paint('inner', lambda n: (n.ramp(n.noise(2.), (.3, (.80, .30, .05)), (.7, (1., .52, .12))), .38)); PETAL = paint('petal', lambda n: n.ramp(n.noise(5.), (.3, (.74, .76, .74)), (.7, (.98, .97, .92)))); LIGHT = paint('light', lambda n: ((1., .66, .20), 1.))
WHITE = paint('white', lambda n: n.mix(n.ramp(n.noise(1.0, 9., .68, None, .5), (.25, (.42, .53, .75)), (.52, (.72, .79, .92)), (.75, (.93, .95, 1.))), (.97, .98, 1.), n.math('MULTIPLY', n.edge(.25), .9)))
SLAB = paint('slab', lambda n: n.mix(n.ramp(n.up(), (.45, (.34, .47, .72)), (.75, (.84, .89, .97))), n.ramp(n.noise(.8, 8., .7, n.at((1, 1, 5.))), (.3, (.30, .42, .68)), (.7, (.78, .85, .96))), n.ramp(n.up(), (.5, .85), (.8, .15)))); NIGHT = paint('night', lambda n: n.ramp(n.noise(.6, 6.), (.3, (.030, .060, .150)), (.7, (.11, .20, .40))))
NEEDLE = paint('needle', lambda n: snowy(n, n.ramp(n.noise(4., 8., .7), (.3, (.008, .030, .022)), (.7, (.040, .105, .065))), .50))

def way_in(o, axis): # the skin of something hollow: faces looking at its own line
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        c = f.calc_center_median(); k = min(axis, key=lambda p: (Vector(p) - c).length)
        if f.normal.dot(Vector(k) - c) < 0: f.normal_flip()
    bm.to_mesh(o.data); bm.free(); return o
def horn(): # 9 m, laid over its cradle: the origin is where it rests. the bell looks at who comes down
    u = np.linspace(0, 1, 26); Y = curve([0, .30, .60, .78, .88, .95, 1.], [4.0, 1.35, -1.25, -2.75, -3.45, -3.78, -3.95], u); Z_ = curve([0, .30, .60, .78, .88, .95, 1.], [2.75, .95, -.85, -1.62, -1.45, -.86, -.25], u); R = curve([0, .02, .05, .3, .6, .8, .9, .96, 1.], [.10, .16, .09, .17, .32, .50, .70, .95, 1.32], u); P_ = [(0, y, z) for y, z in zip(Y, Z_)]; parts = [obj('horn', tube(P_, R, 14, False), HONEY)]
    k = 17; parts.append(way_in(obj('in', tube(P_[k:], [r * .93 for r in R[k:]], 14, False), INNER), P_[k:])); e = Vector(P_[-1]); d = (e - Vector(P_[-2])).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    parts.append(shift(obj('lip', lathe([(1.20, -.02), (1.34, -.10), (1.44, 0.), (1.34, .08), (1.20, .02)], 18, False), GOLD), e, q)); parts.append(shift(obj('deep', lathe([(0, 0), (.44, 0)], 12, False), DARK), P_[k + 1], (Vector(P_[k + 2]) - Vector(P_[k])).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for i in (4, 7, 10, 13, 16, 18): t = (Vector(P_[i + 1]) - Vector(P_[i - 1])).to_track_quat('Z', 'Y').to_matrix().to_4x4(); r = R[i]; parts.append(shift(obj('wrap', lathe([(r * .98, -.24), (r + .055, -.20), (r + .055, .20), (r * .98, .24)], 12, False), CANE if i < 16 else RED), P_[i], t))
    parts.append(shift(obj('mouth', lathe([(.09, -.28), (.17, -.12), (.24, .14), (.19, .20), (0, .12)], 10), GOLD), P_[0], (Vector(P_[0]) - Vector(P_[1])).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for a in range(0, 360, 60): parts.append(edelweiss(e + q @ Vector((1.02 * math.cos(math.radians(a)), 1.02 * math.sin(math.radians(a)), -.52)) + q @ Rz(a) @ Vector((.10, 0, -.02)), (q @ Rz(a) @ Vector((1., 0, -.62))), .27)) # flowers round the bell
    return join('horn', parts)
def edelweiss(at_, to, s):
    parts = [obj('m', lathe([(.0, -.02), (.30, .0), (.26, .13), (0, .20)], 7, False), GOLD)]
    for k in range(7): bm = plate([(-.07, .16), (-.17, .62), (0, 1.0), (.17, .62), (.07, .16)], .05, 0); parts.append(shift(obj('p', bm, PETAL), (0, 0, .03), Rz(k * 360 / 7) @ Rx(-90 + 12)))
    return shift(join('flower', parts), at_, Vector(to).to_track_quat('Z', 'Y').to_matrix().to_4x4(), s)
def cradle(): # two carved posts, a yoke, a great flower on the board between them, drifted in
    parts = []
    for s in (1, -1):
        parts.append(flat(obj('post', tube([(s * 1.45, .30, -.7), (s * 1.22, .18, 1.6), (s * .92, .05, 3.9), (s * 1.02, 0, 5.2)], [.34, .29, .25, .30], 7, True), DARK), 30)); parts.append(flat(obj('foot', tube([(s * 1.25, 2.3, -.5), (s * 1.12, .2, 2.7)], [.22, .17], 6), DARK), 30)); parts.append(shift(obj('ball', lathe([(.0, -.05), (.30, .02), (.37, .30), (.25, .56), (.09, .74), (0, .98)], 10, False), RED), (s * 1.04, 0, 5.15)))
        for h in (1.0, 4.35): parts.append(shift(obj('b', lathe([(.27, -.16), (.36, -.11), (.36, .11), (.27, .16)], 9, False), GOLD), (s * (1.30 if h < 2 else .94), .10, h)))
    parts.append(flat(obj('yoke', tube([(-1.35, .05, 3.55), (-.55, .05, 2.98), (0, .05, 2.85), (.55, .05, 2.98), (1.35, .05, 3.55)], [.22, .27, .29, .27, .22], 7, True), DARK), 30)); a = np.linspace(0, 2 * math.pi, 25)[:-1]; parts.append(flat(obj('board', plate([(1.30 * math.cos(q) * (1 + .06 * math.cos(6 * q)), 1.62 + 1.02 * math.sin(q) * (1 + .06 * math.cos(6 * q))) for q in a], .20, .05), RED), 30)); parts.append(edelweiss((0, -.13, 1.62), (0, -1, 0), .84))
    m = obj('drift', lathe([(4.2, -.5), (3.6, .02), (2.5, .28), (1.2, .46), (0, .52)], 20), WHITE); [setattr(v, 'co', Vector((v.co.x, v.co.y * .8 + .5, v.co.z * (1 + .5 * math.sin(v.co.x * 1.4) * math.cos(v.co.y))))) for v in m.data.vertices]; parts.append(m); return join('cradle', parts)
def billow(seed): # snow that boils: a heap of round heads
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.); c = r.normal(size=(17, 3)); c /= np.linalg.norm(c, axis=1)[:, None]; w = r.uniform(.30, .62, 17)
    for v in bm.verts: n = np.array(v.co); d = np.linalg.norm(c - n, axis=1); v.co *= .72 + .46 * float(np.max(np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * w)) * 1.5
    o = obj(f'billow{seed}', bm, WHITE); return modify(o, 'DECIMATE', ratio=.19)
def slab(seed): r = np.random.default_rng(seed); a = np.sort(r.uniform(0, 2 * np.pi, 9)); return flat(obj(f'slab{seed}', plate([((.5 + r.uniform(-.09, .06)) * math.cos(q) * 1.15, (.5 + r.uniform(-.09, .06)) * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 9)[:-1] + r.uniform(-.2, .2, 8)], .16, .02), SLAB), 30)
def fir():
    q = [obj('trunk', lathe([(.20, -.8), (.14, 2), (.03, 7.4)], 6, False), DARK)]
    for k in range(5): h = 1.1 + k * 1.25; r = 2.05 - k * .37; bm = lathe([(r, 0), (r * .55, .85), (0, 2.1)], 10, False); [setattr(v, 'co', Vector((v.co.x * (1.12 if i % 2 else .82), v.co.y * (1.12 if i % 2 else .82), v.co.z - (.28 if i % 2 else 0)))) for i, v in enumerate(bm.verts) if v.co.z < .1]; q.append(shift(flat(obj('n', bm, NEEDLE), 30), (0, 0, h), Rz(k * 21)))
    return join('fir', q)
def ring_(): return obj('ring', tube([(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 37)], .055, 5, False, 1., (0, 0, 1)), LIGHT)
def crack(): # a dark cut in the snow, 1 long, its upper lip standing
    q = np.linspace(-.5, .5, 9); r = np.random.default_rng(2); j = r.uniform(-.05, .05, 9); j[0] = j[-1] = 0; bm = bmesh.new(); A = [[bm.verts.new((x, y + k, z)) for x, k in zip(q, j)] for y, z in ((.0, .02), (.075, .02), (.080, .15), (.16, .11))]
    for a, b in zip(A, A[1:]): [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(8)]
    o = obj('crack', bm, [NIGHT, SLAB]); [setattr(p, 'material_index', int(p.index >= 8)) for p in o.data.polygons]; return flat(o, 30)
P = dict(horn=horn(), cradle=cradle(), ring=ring_(), crack=crack(), fir=fir(), **{f'billow{k}': billow(k) for k in range(3)}, **{f'slab{k}': slab(k) for k in range(3)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(horn=.62, cradle=.55, ring=.5, crack=2.2, fir=.35, billow0=1.5, billow1=1.5, billow2=1.5, slab0=2.6, slab1=2.6, slab2=2.6), ao=.6, reach=.9)

# --- the horn: rears up as somebody blows it, trembles, settles ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); T.put(P['cradle'], T.bones(one((0, 0, 0)))); up = smooth(0, .25, t) * (1 - smooth(1.7, 3.4, t)); T.put(P['horn'], T.bones(one((0, 3.55, 0)), 1 + .05 * up * np.sin(t * 11), quat((1, 0, 0), 17 * up + 2.2 * np.sin(t * 5) * np.exp(-t * .5)))); trigger = T

S = Show(12., 20); t = S.t; soft = Soft(); r = np.random.default_rng(5); GO = 1.55; gone = 1 - smooth(10.2, 11.7, t)
# --- three rings of golden sound fly to the mountain ---
A = STAND + np.array([1.8, 3.4, -3.4]) - O; B = np.array([-46., 0, -28.]); B[1] = float(ground(B[0], B[2])) + 6
for k in range(4): a = np.clip((t - .05 - .30 * k) / 1.55, 0, 1); p = A + (B - A) * a[:, None] + np.stack([0 * a, 13 * np.sin(a * math.pi), 0 * a], -1); d = np.gradient(p, axis=0) + 1e-6 * (B - A); S.put(P['ring'], S.bones(p, (1.0 + 10.5 * a ** 1.2) * ((a > 0) & (a < 1)) * (1 - smooth(.72, 1., a)), look(np.where(np.linalg.norm(d, axis=1, keepdims=True) > 1e-4, d, B - A)), light=1.), turn=quat((1, 0, 0), 90))
# --- the crack runs along the slope ---
D = 1.2; t = S.t - D # it waits until who set it off flies over the lip and looks down on it
N_ = 11; zz = np.linspace(-62, 64, N_ + 1); xx = -47 + 4.5 * np.sin(np.arange(N_ + 1) * 1.9); lift = lambda x, z, h=.0: np.array([x, float(ground(x, z)) + h, z])
for k in range(N_): a, b = lift(xx[k], zz[k], .25), lift(xx[k + 1], zz[k + 1], .25); d = b - a; L = np.linalg.norm(d); x = float(xx[k]); nrm = np.array([-(float(ground(x + 2, zz[k])) - float(ground(x - 2, zz[k]))) / 4, 1, 0]); m = qmul(along(d, nrm), quat((0, 1, 0), 180)); g = smooth(.75 + k * .06, .90 + k * .06, t) * gone; S.put(P['crack'], S.bones((a + b) / 2, g, m), scale=(L * 1.06, 9 * 1., 16.))
# --- how far down the slope something is: starts slow, runs, and lies still before the run ---
FAR = 72.
def down(x0, z0, t0, pace, stop, lag=0.): # -> places, how fast
    a = np.maximum(t - t0, 0); pace = pace * 1.12; s = np.minimum(.5 * 11.5 * pace * a * a, 1e9); v = 26. * pace; s = np.where(s > v * v / (2 * 11.5 * pace), v * a - v * v / (2 * 11.5 * pace), s); L = stop - x0; s = L * (1 - np.exp(-(s / L) ** 1.7 * 1.6)) ; x = x0 + s; z = z0 + s * .16; return np.stack([x, ground(x, z), z], -1), np.gradient(s, t), s / L
# slabs: the whole sheet breaks into plates that ride down, tip and drown in the cloud
for k in range(20):
    i, j = k % 10, k // 10; z0 = -56 + i * 12.4 + r.uniform(-2, 2) + 6 * j; x0 = -40 + j * 11.5 + r.uniform(-1, 1); p, v, s = down(x0, z0, GO + .035 * abs(i - 2) + r.uniform(0, .12) - .12 * j, r.uniform(.85, 1.1), r.uniform(12, 20)); slope = -np.degrees(np.arctan2(ground(p[:, 0] + 3, p[:, 2]) - ground(p[:, 0] - 3, p[:, 2]), 6)); wob = smooth(.03, .5, s); fallen = np.degrees(np.arctan2(ground(p[:, 0], p[:, 2] - 3) - ground(p[:, 0], p[:, 2] + 3), 6)); q = qmul(qmul(quat((1, 0, 0), fallen), quat((0, 0, 1), -slope + wob * r.uniform(-16, 16))), qmul(quat((1, 0, 0), wob * r.uniform(-20, 20)), quat((0, 1, 0), r.uniform(-14, 14) + 40 * wob * r.uniform(-1, 1)))); p[:, 1] += .35 + 1.1 * wob
    g = smooth(1.2, 1.45, t) * (1 - .45 * smooth(.35, 1., s)) * gone; S.put(P[f'slab{k % 3}'], S.bones(p, g, q), scale=(13., 13., 13.), turn=quat((1, 0, 0), 90))
# the wall of snow: billows that boil and roll over each other
for k in range(23):
    z0 = -60 + (k % 12) * 10.8 + r.uniform(-3, 3); back = k >= 12; p, v, s = down(-37 + r.uniform(-3, 3), z0, GO + .22 + .035 * abs(k % 12 - 3) + (.55 if back else 0) + r.uniform(0, .15), r.uniform(.92, 1.12), r.uniform(9, 19) if back else r.uniform(23, 32)); size = r.uniform(6.6, 9.4) * (1.30 if back else 1.); g = smooth(0, .20, s) ** .7 * (1 + .10 * np.sin(t * 5 + k)) * (1 - .45 * smooth(6.6, 9.5, t)) * gone; p[:, 1] += size * g * (.52 + .20 * np.sin(np.pi * np.clip(s, 0, 1))) - size * .45 * smooth(6.4, 10., t); turn = np.cumsum(v) / S.fps / size * 38; S.put(P[f'billow{k % 3}'], S.bones(p, g, qmul(quat((0, 0, 1), -turn), quat(r.normal(size=3), r.uniform(0, 360)))), scale=size * np.array([1.05, .92, 1.15]))
for k in range(5): # firs it takes along
    z0 = -48 + k * 24 + r.uniform(-4, 4); p, v, s = down(-30 + r.uniform(-4, 6), z0, GO + .75 + .1 * k, 1., r.uniform(20, 26)); p[:, 1] += 3.6 * np.sin(np.pi * np.clip(s, 0, 1)) + 2.4 * smooth(.02, .3, s); S.put(P['fir'], S.bones(p, np.where(t > GO, 1., 0) * smooth(GO - .4, GO, t) * gone, qmul(quat((0, 1, 0), 40 * s * r.uniform(-1, 1)), quat((.25, 0, -1), 78 * smooth(.0, .22, s) + 150 * s * (k % 2))), None), scale=r.uniform(.75, 1.1))
# the cloud over it: thrown forward and up, light behind it, glitter that hangs in the air
snowy_ = (.93, .96, 1.)
for k in range(12): p = lift(-46, -58 + k * 10.6, 1.); soft.add(p, (5, 5, 1), D + 0.8 + k * .06, 2.2, 3, 14, 1., 1., 0, 0, snowy_, .7)
for k in range(30): wave = k % 3; z0 = -58 + (k * 37 % 120); x0 = (-30, -14, 2)[wave] + r.uniform(-4, 4); t0 = D + GO + (.55, 1.15, 1.85)[wave] + r.uniform(0, .5); soft.add(lift(x0, z0, 2.5), (r.uniform(9, 16), r.uniform(8, 14) + 3 * wave, r.uniform(0, 5)), t0, r.uniform(3.6, 5.2), 10, r.uniform(25, 38), .75, .6, 0, 0, snowy_, .86)
for k in range(16): soft.add(lift(r.uniform(4, 22), r.uniform(-55, 62), r.uniform(8, 20)), (r.uniform(-1, 1), -.9, r.uniform(-1, 1)), 4.8 + r.uniform(0, 2.8), r.uniform(2, 3.4), .34, .12, .3, .1, .03, 1., (1., .86, .55), 1., 3)
soft.add(A, (0, 0, 0), 0., 1.3, 4, 15, 1, 0, 0, 1., (1., .68, .25), .55, 3, 0)
if 'near' in ARG:
    light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); studio(NAME, trigger, S, soft, IM, [('t', (4.5, 3.6, -13), (0, 3.6, 0), 0, 50), ('t', (-9, 3.5, -7), (0, 3.6, 0), .5, 50), ('t', (1.5, 3., -7.5), (0, 2.7, -2), 0, 45), ('sc', (75, 14, -50), (0, 8, 0), 2.6, 75), ('sc', (75, 14, -50), (0, 8, 0), 3.8, 75), ('sc', (75, 14, -50), (0, 8, 0), 5.2, 75)])
if 'look' in ARG:
    light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-2.4, -.7, .6, 1.7, 2.6, 3.5, 4.4, 5.3, 6.4), 'village_ride.jpg')
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW)
