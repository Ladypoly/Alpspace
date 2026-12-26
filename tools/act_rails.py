"""Runaway Express: throw the old signal to clear, and a lost train breaks out of one mountainside, flies over the run and dives into the other. blender -b --factory-startup --python tools/act_rails.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Rails'; begin(); snow = Snow(NAME)
Z = 1590.; O = np.array([0., float(snow(0, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-29., 1412.]); STAND = np.array([-37.5, float(snow(-37.5, 1414)), 1414]); YAW = 0.

def iron(n): return n.mix(n.ramp(n.noise(7., 7., .65), (.32, (.030, .032, .038)), (.56, (.075, .070, .068)), (.70, (.20, .085, .035))), (.42, .40, .38), n.edge(.04))
def lattice(n): return snowy(n, iron(n), .80)
def red(n): return n.mix(n.mix(n.ramp(n.noise(3.), (.3, (.42, .018, .012)), (.7, (.62, .035, .022))), (.16, .05, .03), n.ramp(n.noise(6., 8., .7), (.62, 0.), (.70, .8))), (.80, .35, .28), n.edge(.04))
def white(n): return n.mix(n.ramp(n.noise(3.), (.3, (.66, .64, .58)), (.7, (.84, .82, .76))), (.22, .11, .05), n.ramp(n.noise(6., 8., .7), (.62, 0.), (.72, .8)))
def brass(n): return n.mix(n.ramp(n.noise(5.), (.3, (.42, .22, .05)), (.7, (.78, .48, .13))), (1., .80, .42), n.edge(.04))
def stone(n):
    a = n.at((1, 1, 1)); v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=a, Scale=1.7); return snowy(n, n.mix(n.ramp(n.noise(4.), (.3, (.12, .115, .12)), (.7, (.32, .29, .27))), (.045, .04, .04), n.ramp(v, (.02, 1.), (.07, 0.))), .66)
def rock(n): return snowy(n, n.mix(n.ramp(n.noise(1.6, 8., .65), (.28, (.050, .046, .050)), (.55, (.16, .135, .125)), (.75, (.33, .27, .23))), (.50, .44, .40), n.math('MULTIPLY', n.edge(.12), .6)), .60)
IRON, LATT, RED, WHITE, BRASS, STONE, ROCK = [paint(*a) for a in (('iron', iron), ('lattice', lattice), ('red', red), ('white', white), ('brass', brass), ('stone', stone), ('rock', rock))]
LRED, LGREEN, LAMP, DARK = paint('lred', lambda n: ((1., .10, .05), 1.)), paint('lgreen', lambda n: ((.12, 1., .42), 1.)), paint('lamp', lambda n: ((1., .72, .34), 1.)), paint('dark', lambda n: (.004, .004, .006))

H = 8.6
def mast(): # a lattice mast with its lamp, a ladder and the lever frame
    P = []; w = lambda h: .62 - .034 * h
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.append(flat(obj('leg', tube([(a * w(0) / 2, b * w(0) / 2, .3), (a * w(H) / 2, b * w(H) / 2, H)], .055, 4, True), LATT), 30))
    n = 11
    for k in range(n):
        h0, h1 = .5 + (H - .7) * k / n, .5 + (H - .7) * (k + 1) / n
        for f in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; a, b = c[f], c[(f + 1) % 4]; a, b = (a, b) if (k + f) % 2 else (b, a); P.append(obj('lace', tube([(a[0] * w(h0) / 2, a[1] * w(h0) / 2, h0), (b[0] * w(h1) / 2, b[1] * w(h1) / 2, h1)], .024, 3, False), LATT))
    P += [flat(obj('cap', box((.60, .60, .12), (0, 0, H + .02), .02), LATT), 30), obj('fin', lathe([(.16, H + .08), (.20, H + .2), (.09, H + .34), (.13, H + .46), (.17, H + .60), (.10, H + .76), (0, H + 1.05)], 12), BRASS)]
    P += [flat(obj('foot', box((1.9, 1.9, .9), (0, 0, .1), .10, 2), STONE), 30), flat(obj('foot2', box((1.35, 1.35, .5), (0, 0, .7), .08, 2), STONE), 30)]
    for s in (-.17, .17): P.append(obj('rail', tube([(s, .52, .6), (s, .36, H - .8)], .022, 4, False), IRON))
    for k in range(15): h = 1. + k * .48; y = np.interp(h, [.6, H - .8], [.52, .36]); P.append(obj('rung', tube([(-.17, y, h), (.17, y, h)], .016, 4, False), IRON))
    P += [flat(obj('house', box((.34, .30, .46), (.62, -.02, 7.15), .03), IRON), 30), obj('hood', lathe([(.27, 7.38), (.20, 7.46), (.07, 7.58), (.07, 7.68), (0, 7.70)], 10), IRON), obj('lens', lathe([(0, -.05), (.10, -.03), (.125, .0)], 12, False), LAMP)]; shift(P[-1], (.62, -.19, 7.15), Matrix.Rotation(math.pi / 2, 4, 'X')); shift(P[-2], (.62, -.02, 0))
    P += [flat(obj('frame', box((.16, .9, .95), (-.95 + q, -.75, 1.05), .03), IRON), 30) for q in (0, .46)] + [obj('quad', tube([(-.72, -.75 + .62 * math.sin(a), 1.35 + .62 * math.cos(a)) for a in np.linspace(-1.25, 1.25, 11)], .05, 6), BRASS), obj('wire', tube([(-.45, -.3, 1.2), (-.32, .0, 7.2), (.1, -.33, 7.55)], .016, 4, False), IRON)]
    for q in (.5, 1.): P.append(flat(obj('plate', box((.46, .05, .22), (-.72, -1.22, .65 + q * .42), .02), WHITE if q < 1 else BRASS), 30))
    m = obj('drift', lathe([(2.9, -.5), (2.5, .02), (1.8, .26), (.9, .42), (0, .5)], 22), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.62, .70, .82)), (.7, (.86, .90, .96)))))
    for v in m.data.vertices: v.co.z *= 1 + .5 * math.sin(v.co.x * 1.7) * math.cos(v.co.y * 1.3)
    return join('mast', P + [m])
def arm(): # red with a white band, a round end, and the two glasses that slide before the lamp. Turns about its own origin; reaches to +x
    P = []; bar = [(.15, -.19), (3.1, -.21)] + [(3.52 + .44 * math.cos(a), .0 + .44 * math.sin(a)) for a in np.linspace(-2.6, 2.6, 17)] + [(3.1, .21), (.15, .19)]; P.append(flat(obj('bar', plate(bar, .07, .022), RED), 30)); P.append(flat(obj('band', plate([(1.1, -.13), (2.9, -.14), (2.9, .14), (1.1, .13)], .10, .02), WHITE), 30)); P.append(obj('eye', shift(obj('e', lathe([(.27, -.052), (.27, .052)], 18), WHITE), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X')).data, None) if False else shift(obj('eye', lathe([(.0, -.055), (.25, -.055), (.25, .055), (0, .055)], 18, False), WHITE), (3.52, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X')))
    for x, z, m in ((.52, -.40, LRED), (.18, -.66, LGREEN)):
        P.append(shift(obj('rim', lathe([(.17, -.05), (.215, -.05), (.215, .05), (.17, .05)], 16, False), IRON), (x, 0, z), Matrix.Rotation(math.pi / 2, 4, 'X'))); P.append(shift(obj('glass', lathe([(.0, -.045), (.12, -.03), (.175, .0), (.12, .03), (0, .045)], 16, False), m), (x, 0, z), Matrix.Rotation(math.pi / 2, 4, 'X')))
    P += [flat(obj('spec', plate([(-.16, -.16), (.16, -.16), (.40, -.30), (.34, -.62), (.10, -.52), (-.10, -.55)], .05, .015), IRON), 30), shift(obj('hub', lathe([(0, -.17), (.10, -.16), (.13, -.08), (.13, .08), (.10, .16), (0, .17)], 12, False), BRASS), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X'))]
    return join('arm', P)
def lever(): # one man high, with the round weight, half red and half white
    P = [obj('bar', tube([(0, 0, 0), (0, 0, 1.2), (0, 0, 2.25)], [.055, .05, .042], 8), IRON), obj('grip', lathe([(.0, 2.2), (.055, 2.22), (.07, 2.45), (.055, 2.68), (0, 2.72)], 10), BRASS)]
    for s, m in ((1, RED), (-1, WHITE)):
        bm = lathe([(0, -.12), (.33, -.12), (.36, -.08), (.36, .08), (.33, .12), (0, .12)], 22, False); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * s < 0], context='FACES'); P.append(flat(shift(obj('weight', bm, m), (0, 0, 1.25), Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z')), 40))
    return join('lever', P)
def mouth(): # a hole torn into the mountain: black inside, broken rock all round. Looks along +x
    P = [shift(obj('hole', lathe([(3.3, 0), (2.4, .10), (0, .18)], 14, False), DARK), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'Y'))]; r = np.random.default_rng(5); n = 11
    for k in range(n): a = 2 * math.pi * k / n; s = r.uniform(1.5, 2.6); P.append(shift(flat(obj('r', chunk((s * 1.5, s * 1.15, s), 60 + k, .3, 13), ROCK), 25), (r.uniform(-.5, .5), 3.75 * math.cos(a), 3.75 * math.sin(a)), Matrix.Rotation(-a, 4, 'X') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'Y')))
    for y in (-.75, .75): P.append(obj('rail', tube([(-2, y, -1.75), (1.6, y, -1.8), (3.4, y * 1.05, -2.3 + .3 * y), (4.6, y * 1.4, -3.5 + .8 * y)], .085, 5), IRON))
    for x in (.4, 1.6, 2.8): P.append(flat(obj('sleeper', box((.28, 2.5, .2), (x, 0, -2.02 - .10 * max(0, x - 1.6) ** 2), .03, 1, Matrix.Rotation(r.uniform(-.2, .2), 4, 'Z')), paint(f'w{x}', lambda n: snowy(n, n.ramp(n.noise(5., 6., .6, n.at((1, .1, 1))), (.3, (.03, .02, .014)), (.7, (.14, .09, .055))), .7))), 30))
    return join('mouth', P)
P = dict(mast=mast(), arm=arm(), lever=lever(), mouth=mouth(), **{f'rock{k}': flat(obj(f'rock{k}', chunk((2.2, 1.8, 1.6), 80 + k, .3, 15), ROCK), 25) for k in range(4)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(mast=.75, arm=1.3, lever=1., mouth=.55, **{f'rock{k}': .7 for k in range(4)}), ao=.75, reach=1.2); im2 = bpy.data.images.load(f'{ROOT}/Assets/Alpspace/Rails/Train.png'); im2.alpha_mode = 'CHANNEL_PACKED'; SECOND[0] = im2

# --- the signal: 0 the lever goes over, the arm jumps up to clear; near 24 it falls back ---
trigger = Show(25, 10); t = trigger.t; go = np.where(t < 20, 1 - np.exp(-t * 5.5) * np.cos(t * 13), np.exp(-(t - 23.3).clip(0) * 6) * np.cos((t - 23.3).clip(0) * 15)); still = trigger.bones(np.zeros((trigger.n, 3))); one = lambda p: np.tile(np.array(p, float), (trigger.n, 1))
trigger.put(P['mast'], still); trigger.put(P['arm'], trigger.bones(one((.10, 7.55, -.42)), 1, quat((0, 0, 1), 45 * go))); trigger.put(P['lever'], trigger.bones(one((-.72, 1.05, -.75)), 1, quat((1, 0, 0), 38 - 76 * np.clip(go, 0, 1.03))))

# --- the train ---
S = Show(10., 24); t = S.t; soft = Soft(); T0, T1 = 2.0, 5.7; ax, bx = -79., 77.; A, B = np.array([ax, float(ground(ax, -7)) + 2.6, -7.]), np.array([bx, float(ground(bx, 7)) + 2.6, 7.]); HIGH = 8.
u = np.linspace(-.6, 1.8, 961); c = np.clip(u, 0, 1); path = A + (B - A) * u[:, None]; slope = (B[1] - A[1]) + 4 * HIGH * (1 - 2 * c); path[:, 1] = A[1] + (B[1] - A[1]) * c + 4 * HIGH * c * (1 - c) + (u - c) * slope; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at = lambda d: np.stack([np.interp(d, far, path[:, k]) for k in range(3)], -1); s0, s1 = np.interp(0, u, far), np.interp(1, u, far); speed = (s1 - s0) / (T1 - T0); nose = s0 + (t - T0) * speed
print('train', round(speed, 1), 'm/s, lowest over the run', round(float((at(s0 + np.linspace(.15, .85, 60) * (s1 - s0))[:, 1] - ground(*at(s0 + np.linspace(.15, .85, 60) * (s1 - s0))[:, [0, 2]].T)).min()), 1))
def rolling():
    was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{ROOT}/Assets/Alpspace/Rails/RailsTrain_express_mid.fbx'); o = next(q for q in bpy.data.objects if q not in was and q.type == 'MESH'); me = o.data; k = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['Kind'].data.foreach_get('uv', k); vi = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); x = np.abs(co.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T)[:, 0]; g = o.vertex_groups.new(name='thin'); still = np.ones(len(me.vertices), bool); still[vi[np.round(k[::2]) > 0]] = False; g.add(np.where(still & (x < 13.75))[0].tolist(), 1., 'REPLACE'); modify(o, 'DECIMATE', ratio=.80, vertex_group='thin'); me = o.data  # never seen from nearer than 17 m
    me.calc_loop_triangles(); L = len(me.loops)
    def get(what, name, n, m=L): a = np.empty(m * n, 'f'); what.foreach_get(name, a); return a.reshape(m, n).astype(float)
    W = np.array(o.matrix_world); co = get(me.vertices, 'co', 3, len(me.vertices)) @ W[:3, :3].T + W[:3, 3]; vi = np.empty(L, 'i'); me.loops.foreach_get('vertex_index', vi); nn = get(me.corner_normals, 'vector', 3) @ np.linalg.inv(W[:3, :3]); nn /= np.linalg.norm(nn, axis=1, keepdims=True); uv, turn, kind = [get(me.uv_layers[k].data, 'uv', 2) for k in ('UVMap', 'Turn', 'Kind')]; ca = me.color_attributes['Col']; col = get(ca.data, 'color', 4)[vi] if ca.domain == 'POINT' else get(ca.data, 'color', 4); tt = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tt); v = co[vi]; bpy.data.objects.remove(o)
    return v[:, [0, 2, 1]] * [-1, 1, -1], nn[:, [0, 2, 1]] * [-1, 1, -1], uv, col[:, :3], turn, kind, tt.reshape(-1, 3)[:, ::-1]  # as Unity has it: x ahead, y up, z across
v, n, uv, col, turn, kind, tri = rolling(); hid = np.round(np.unique(kind[:, 0])); mid = -v[tri].mean(1)[:, 0];  # nobody comes nearer than 17 m: the smallest faces go
cars = [(-1., 13.75), (13.75, 21.1), (21.1, 36.4), (36.4, 51.7)]
print('kinds', hid, 'kind.y', {int(k): np.unique(np.round(kind[np.round(kind[:, 0]) == k, 1], 2))[:6].tolist() for k in hid})
here = ((nose > s0 - 60) & (nose < s1 + 75)).astype(float)
for ci, (a, b) in enumerate(cars):
    m = (mid >= a) & (mid < b); use, inv = np.unique(tri[m], return_inverse=True); V, N_, K, C = v[use], n[use], kind[use], turn[use]; half = (a + b) / 2; front, back = at(nose - max(a, 0) - 2), at(nose - b + 2); q = look(front - back); sway = quat((0, 0, 1), (3.5 * np.sin(t * 5 + ci * 1.4) + (0, -5, 7, -8)[ci] * smooth(T0, T1, nose * 0 + t))); q = qmul(q, sway); p = (front + back) / 2; Q = qmul(q, quat((0, 1, 0), -90))  # ahead is z on the path
    print('car', ci, int(m.sum()), 'tris', (-V[:, 0]).min().round(2), (-V[:, 0]).max().round(2)); pivot = np.array([-half, 0, 0]); body = S.bones(p - qrot(Q, np.tile(pivot, (S.n, 1))), here, Q, p); bone = np.zeros((len(V), 4)); bone[:, 0] = bone[:, 1] = body; base = np.array(S.pos[body])[:, :3]; roll = lambda r: -(nose * .5) / r
    kk = np.round(K[:, 0]).astype(int); wheels = {}
    for i in np.where((kk == 1) | (kk == 4))[0]: wheels.setdefault((kk[i] == 4 and V[i, 2] < 0, round(C[i, 0], 1), round(C[i, 1], 1), round(max(K[i, 1], .05), 2)), []).append(i)
    if len(wheels) > 14: print('wheels', len(wheels), list(wheels)[:20])
    for (side, x, y, r), ids in wheels.items():
        w = quat((0, 0, 1), np.degrees(roll(r) + (math.pi / 2 if side else 0))); c0 = np.array([C[ids, 0].mean(), C[ids, 1].mean(), 0]);  QQ = qmul(Q, w); k = S.bones(base + qrot(Q, np.tile(c0, (S.n, 1))), here, QQ, p); V[ids] -= c0;  # it spins fast: its own middle must be the bone's
        bone[ids, 0] = bone[ids, 1] = k
    for side in (0, 1):
        for y in np.unique(np.round(K[kk > 1][:, 1], 2)) if (kk > 1).any() else ():
            ids = np.where((kk > 1) & (kk != 4) & ((V[:, 2] < 0) == bool(side)) & (np.abs(K[:, 1] - y) < .006))[0]
            if not len(ids): continue
            an = roll(.92) + (math.pi / 2 if side else 0); off = np.stack([np.cos(an) * y, np.sin(an) * y, 0 * an], -1); flat_ = off * [1, 0, 0]; k2, k3 = S.bones(base + qrot(Q, off), here, Q, p), S.bones(base + qrot(Q, flat_), here, Q, p); g = kk[ids]; wgt = np.where(g == 2, 0., np.where(g == 5, 1 - np.clip((C[ids, 0] + 3.27 - V[ids, 0]) / 3.27, 0, 1), 1.)); bone[ids, 0] = k2; bone[ids, 1] = k3; bone[ids, 2] = wgt
    S.raw(V, N_, uv[use], col[use], inv.reshape(-1, 3), bone, 1)
# the mountains open, and close again
def tear(p, side, t0, end, seed, n, power):
    r = np.random.default_rng(seed); g = pop(t, t0, .28, .25) * (1 - smooth(end, end + 1.2, t)); S.put(P['mouth'], S.bones(p + np.array([side * .9, 0, 0]), g * 1.12, quat((0, 1, 0), 0 if side > 0 else 180)))
    v = np.stack([side * r.uniform(3, 17, n) * power, r.uniform(1, 12, n) * power, r.normal(0, 6, n)], -1); b = fall(S, p + np.stack([np.full(n, side * 1.), r.uniform(-2.5, 3, n), r.uniform(-3, 3, n)], -1), v, t0 + r.uniform(0, .2, n), floor=ground, gone=end - .4 + r.uniform(0, .8, n), lane=lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 26)
    for k in range(n): S.put(P[f'rock{k % 4}'], b + k, scale=r.uniform(.35, 1.05) if k > 3 else 1.3)
tear(A, 1, T0 - .15, 7.8, 3, 20, 1.); tear(B, -1, T1 - .12, 8.4, 4, 16, .85)
for p, side, t0, n_ in ((A, 1, T0 - .15, 15), (B, -1, T1 - .1, 15)):
    for k in range(n_): a = rng.uniform(0, 2 * math.pi); far_ = k % 3; soft.add(p + [side * 1.5, 1.8 * math.sin(a), 2.4 * math.cos(a)], (side * rng.uniform(4, 17) * (1.2 if far_ == 0 else .6), rng.uniform(1, 9) + 3 * math.sin(a), rng.uniform(-8, 8)), t0 + rng.uniform(0, .3), rng.uniform(2.2, 3.6), 2.8, rng.uniform(9, 15), 1.3, 2.2, 0, 0, (.93, .92, .95) if k % 4 else (.62, .55, .52), .9)
stack = lambda tt, along, up: at(np.interp(tt, t, nose) - along) + [0, up, 0]
for k in range(26): tt = T0 + .15 + k * .135; p = stack(tt, 3.1, 4.9); d = (at(np.interp(tt, t, nose) + 1) - at(np.interp(tt, t, nose) - 1)) / 2; soft.add(p, d * speed * .30 + [0, 5.5, rng.uniform(-1, 1)], tt, rng.uniform(1.7, 2.4), 1.5, rng.uniform(6, 8.5), 1.6, -1.5, 0, 0, (.97, .93, .90) if k % 3 else (.60, .56, .56), .85)
if 'near' in ARG:
    light((1., .72, .42), (.42, .50, .78), 3.4, strength=.8); tm = 3.8; c = at(np.interp(tm, t, nose) - 14)
    studio(NAME, trigger, S, soft, IM, [('t', (-4, 3.2, -11), (.9, 5, 0), 0, 55), ('t', (-3.6, 5.4, -13.6), (.5, 5, 0), 6, 50), ('s', c + [6, -2, -30], c, tm, 60), ('sc', c + [34, 4, -20], c, tm, 60), ('sc', A + [24, 5, -30], A + [6, 1, 0], T0 + .45, 60), ('sc', B + [-32, 9, -32], B + [-4, 2, 0], T1 + .45, 60)])
if 'look' in ARG:
    light((1., .72, .42), (.42, .50, .78), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-1., 2.4, 3.2, 3.9, 4.5, 6.), 'rails_ride.jpg')
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, second='Assets/Alpspace/Rails/Train.png')
