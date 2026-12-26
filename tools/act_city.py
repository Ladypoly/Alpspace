"""Whiteout City: bump the big neon bowling pin, a giant ball drops off a roof, thunders down the kerb and knocks ten house-high pins flying. blender -b --factory-startup --python tools/act_city.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'City'; begin(); snow = Snow(NAME)
Z = 941.; O = np.array([17., float(snow(17, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([15., 742.]); STAND = np.array([22.3, float(snow(22.3, 744)), 744]); YAW = 0.
lane = lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 24
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

def ivory(n): return n.mix(n.mix(n.ramp(n.noise(1.2, 5.), (.3, (.74, .69, .60)), (.7, (.90, .87, .80))), (.42, .34, .27), n.ramp(n.noise(9., 9., .75), (.66, 0.), (.73, .55))), (.86, .90, .96), n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.noise(4.), .35)), (.98, 0.), (1.06, 1.)))
def lacquer(n): return n.mix(n.ramp(n.noise(2.), (.3, (.44, .010, .018)), (.7, (.66, .022, .030))), (.95, .45, .40), n.edge(.05))
def chrome(n): g = n.node('SeparateXYZ', 2, _0=n.node('NewGeometry', 1)); return n.ramp(n.math('ADD', n.math('MULTIPLY', g, .5), n.math('MULTIPLY', n.noise(3.), .16)), (.10, (.16, .15, .20)), (.46, (.30, .30, .38)), (.56, (.80, .80, .86)), (.80, (.58, .66, .82)), (1., (.92, .95, 1.)))
def marble(n): # the ball: night blue and violet, with veins of light
    v = n.noise(.30, 3.5, .5, n.at((1, 1, 1.4)), 2.2); c = n.ramp(v, (.28, (.006, .008, .060)), (.44, (.030, .020, .30)), (.54, (.24, .035, .52)), (.62, (.035, .10, .48)), (.76, (.008, .012, .10))); g = n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', v, .515)), (.0, 1.), (.011, .6), (.024, 0.)); return n.mix(c, (.22, .92, 1.), g), g
IVORY, RED, CHROME, MARBLE = [paint(*a) for a in (('ivory', ivory), ('lacquer', lacquer), ('chrome', chrome), ('marble', marble))]
PINK, CYAN, GOLD, HOLE, DARK = paint('pink', lambda n: ((1., .13, .46), 1.)), paint('cyan', lambda n: ((.12, .86, 1.), 1.)), paint('gold', lambda n: ((1., .66, .20), 1.)), paint('hole', lambda n: (.004, .004, .012)), paint('darkiron', lambda n: snowy(n, n.mix((.030, .030, .040), (.30, .30, .36), n.edge(.05)), .85))
PIN = [(0, 0), (.50, 0), (.56, .04), (.62, .30), (.80, .80), (.985, 1.45), (1.03, 1.78), (.99, 2.15), (.84, 2.72), (.63, 3.30), (.485, 3.72), (.43, 4.05), (.45, 4.38), (.545, 4.75), (.63, 5.08), (.635, 5.35), (.565, 5.62), (.42, 5.84), (.22, 5.97), (0, 6.01)]  # a real pin's outline, six metres high
def ring(r, h, w=.05, m=PINK, seg=22): return obj('ring', tube([(r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, seg + 1)], w, 6, False), m)
def pin(seg, neon): # neon: glass tubes; else painted stripes
    P = [obj('body', lathe(PIN, seg), IVORY)]; w = lambda h: float(np.interp(h, [p[1] for p in PIN[1:-1]], [p[0] for p in PIN[1:-1]]))
    for h, m in ((3.83, PINK), (4.27, PINK)) + (((1.78, CYAN),) if neon else ()): P.append(ring(w(h) + .05, h, .055 if neon else .075, m if neon else RED, 22 if neon else seg))
    P.append(obj('band', lathe([(w(h) + .012, h) for h in np.linspace(3.88, 4.22, 4)], seg, False), RED))
    if neon: # a star in light on its belly, towards the rider and the other way
        for s in (1, -1): P.append(obj('star', tube([(.40 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5) , 0, 0) for k in range(1)] + [((a := .46 * (1 if k % 2 == 0 else .43)) * math.sin(k * math.pi / 5), -s * (w(2.62 + a * math.cos(k * math.pi / 5)) * math.sqrt(max(0, 1 - (a * math.sin(k * math.pi / 5) / .85) ** 2)) + .05), 2.62 + a * math.cos(k * math.pi / 5)) for k in range(11)][0:11], .035, 5, False), GOLD) if False else star(s, w))
    return join('neonpin' if neon else 'pin', P)
def star(s, w):
    q = []
    for k in range(11): a = .50 * (1 if k % 2 == 0 else .43); x, z = a * math.sin(k * math.pi / 5), 2.55 + a * math.cos(k * math.pi / 5); q.append((x, -s * (math.sqrt(max(.01, w(z) ** 2 - x * x)) + .045), z))
    return obj('star', tube(q, .036, 5, False), GOLD)
def base(): # like the front of an old cinema: a drum with running bulbs, chrome, and the machine's box with its lever
    P = [obj('drum', lathe([(2.0, -.6), (2.0, .12), (1.86, .18), (1.86, .78), (2.0, .84), (2.0, 1.0), (1.55, 1.06), (1.2, 1.16), (0, 1.18)], 30, False), RED)] + [ring(r, h, .05, CHROME, 30) for r, h in ((2.0, .12), (2.0, .92), (1.24, 1.16))]
    for k in range(20): a = 2 * math.pi * (k + .5) / 20; P.append(shift(obj('bulb', lathe([(0, .13), (.07, .10), (.085, .05), (.06, 0)][::-1], 7, False), GOLD), (1.87 * math.cos(a), 1.87 * math.sin(a), .48), Rz(math.degrees(a)) @ Ry(90)))
    P += [flat(obj('box', box((.62, .9, 1.35), (-1.86, 0, .95), .09, 2), CHROME), 40), flat(obj('door', box((.06, .56, .62), (-2.17, 0, 1.1), .03, 1), RED), 40), shift(obj('pivot', lathe([(0, -.34), (.20, -.33), (.22, -.28), (.22, .28), (.20, .33), (0, .34)], 14, False), CHROME), (-1.86, 0, 1.55), Rx(90))]
    m = obj('drift', lathe([(3.6, -.6), (3.2, .02), (2.6, .20), (2.0, .30)], 26, False), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.64, .70, .84)), (.7, (.87, .90, .97))))); [setattr(v.co, 'z', v.co.z * (1 + .5 * math.sin(v.co.x * 1.3) * math.cos(v.co.y))) for v in m.data.vertices]; return join('base', P + [m])
def lever(): return join('lever', [obj('rod', tube([(0, -.42, 0), (0, -.42, .5), (0, -.42, 1.9)], [.075, .065, .05], 10), CHROME), obj('knob', lathe([(0, 1.78), (.16, 1.84), (.26, 1.98), (.28, 2.12), (.22, 2.28), (.10, 2.37), (0, 2.38)], 14), RED), shift(obj('hub', lathe([(0, -.08), (.17, -.07), (.17, .07), (0, .08)], 12, False), CHROME), (0, -.42, 0), Rx(90))][:1] + [shift(obj('knob', lathe([(0, 1.78), (.16, 1.84), (.26, 1.98), (.28, 2.12), (.22, 2.28), (.10, 2.37), (0, 2.38)], 14), RED), (0, -.42, 0)), shift(obj('hub', lathe([(0, -.08), (.17, -.07), (.17, .07), (0, .08)], 12, False), CHROME), (0, -.42, 0), Rx(90))])
BR = 3.7
def ball():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=BR); P = [obj('sphere', bm, MARBLE)]
    for x, y in ((-.62, .5), (.62, .5), (0, -.95)): d = Vector((x, y, 3.55)).normalized(); P.append(shift(obj('hole', lathe([(.50, -.03), (.44, .035), (.0, .02)][::-1], 14, False), HOLE), d * BR, d.to_track_quat('Z', 'Y').to_matrix().to_4x4())); P.append(shift(obj('rim', tube([(.50 * math.cos(a), .50 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 15)], .05, 5, False), CHROME), d * BR, d.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for p in P: p.data.transform(Matrix.Rotation(math.radians(70), 4, 'X'))
    return join('ball', P)
arc = lambda cx, cz, r, a0, a1, n, sx=1.: [(cx + sx * r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
LETTERS = dict(S=[arc(.75, 2.25, .72, 20, 270, 9, 1.) + arc(.75, .78, .75, 90, -160, 9)], T=[[(0, 3), (1.6, 3)], [(.8, 3), (.8, 0)]], R=[[(0, 0), (0, 3), (.8, 3)] + arc(.8, 2.2, .8, 80, -80, 6) + [(.8, 1.4), (0, 1.4)], [(.75, 1.4), (1.6, 0)]], I=[[(.2, 0), (.2, 3)]], K=[[(0, 0), (0, 3)], [(1.55, 3), (.05, 1.25)], [(.55, 1.75), (1.6, 0)]], E=[[(1.4, 3), (0, 3), (0, 0), (1.4, 0)], [(0, 1.55), (1.15, 1.55)]]); LETTERS['!'] = [[(.25, 3), (.25, 1.0)], [(.25, .30), (.25, 0)]]
WIDTH = dict(S=1.5, T=1.6, R=1.6, I=.4, K=1.6, E=1.4); WIDTH['!'] = .5
def letter(c): # a tin letter with light round it: glass before a dark tin back
    P = []
    for l in LETTERS[c]: P += [obj('glass', tube([(x * 1.5, -.22, z * 1.5) for x, z in l], .19, 6, True, 1., (0, 1, 0)), PINK if c != '!' else GOLD), flat(obj('tin', tube([(x * 1.5, .08, z * 1.5) for x, z in l], .33, 4, True, .5, (0, 1, 0)), DARK), 30)]
    return join('L' + c, P)
def frame(): # the scaffold that carries the word, with a border of blue light
    P = []; W = 23.6
    for z in (-.8, 5.3): P.append(flat(obj('rail', box((W, .22, .26), (W / 2 - .8, .42, z), .03, 1), DARK), 30))
    for k in range(9): x = -.8 + W * k / 8; P.append(flat(obj('post', box((.16, .16, 6.3), (x, .42, 2.25), .02, 1), DARK), 30)) if k % 2 == 0 else None; P.append(obj('lace', tube([(x, .42, -.8 if k % 2 else 5.3), (x + W / 8, .42, 5.3 if k % 2 else -.8)], .05, 4, False), DARK)) if k < 8 else None
    for x in (1.6, W / 2 - .8, W - 3.2): P.append(flat(obj('leg', tube([(x, .55, -14), (x, .5, 4.9)], .22, 4), DARK), 30)); P.append(obj('brace', tube([(x - 1.4, .55, -.8), (x, .55, -4.2), (x + 1.4, .55, -.8)], .09, 4, False), DARK))
    P.append(flat(obj('board', box((W - .2, .08, 5.7), (W / 2 - .8, .50, 2.33), .02, 1), DARK), 30)) # dark behind the light, so that it reads by day
    b = [(-1.0, .25, -.55), (-1.25, .25, -.3), (-1.25, .25, 5.0), (-1.0, .25, 5.25), (W - .6, .25, 5.25), (W - .35, .25, 5.0), (W - .35, .25, -.3), (W - .6, .25, -.55), (-1.0, .25, -.55)]; P.append(obj('border', tube(b, .09, 6, False, 1., (0, 1, 0)), CYAN)); return join('frame', P)
P = dict(neonpin=pin(26, True), base=base(), lever=lever(), pin=pin(12, False), ball=ball(), frame=frame(), **{'L' + c: letter(c) for c in LETTERS}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(neonpin=1., base=.8, lever=1.2, pin=.55, ball=.7, frame=.22, **{'L' + c: .30 for c in LETTERS}), ao=.7, reach=1.4)

# --- the machine: bumped, the pin reels like a tumbler and the lever is pulled ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); reel = 19 * np.exp(-t * .5) * np.sin(t * 3.4) * smooth(0, .15, t); reel2 = 11 * np.exp(-t * .5) * np.sin(t * 3.4 + 1.3) * smooth(0, .15, t); T.put(P['base'], T.bones(one((0, 0, 0)))); T.put(P['neonpin'], T.bones(one((0, 1.12, 0)), 1, qmul(quat((0, 0, 1), -reel), qmul(quat((1, 0, 0), reel2), quat((0, 1, 0), 360 * smooth(0, 5, t)))))); T.put(P['lever'], T.bones(one((-1.86, 1.55, 0)), 1, quat((1, 0, 0), -108 * smooth(0, .35, t) + 108 * smooth(.9, 1.8, t)))); trigger = T

# --- the ball ---
S = Show(10., 24); t = S.t; soft = Soft(); OFF, LAND, HIT = .60, 1.80, 3.45; w0 = lambda x, z: np.array([x - O[0], 0, z - O[2]])
roof, edge, land, hit, gone = w0(63, 848), w0(53, 850), w0(37, 864), w0(17.5, 936), w0(14, 978); top = 35 + float(np.interp(850, snow.line[:, 2], snow.line[:, 1])) - O[1]; fl = lambda p: float(ground(p[0], p[2])) + BR
k_ = [(0, [roof[0], top + BR, roof[2]]), (OFF, [edge[0], top + BR, edge[2]])]; pos = np.zeros((S.n, 3))
for i, q in enumerate(t):
    if q < OFF: a = (q / OFF) ** 2; pos[i] = np.array(k_[0][1]) * (1 - a) + np.array(k_[1][1]) * a
    elif q < LAND: a = (q - OFF) / (LAND - OFF); y0, y1 = top + BR, fl(land); h = LAND - OFF; g_ = 26.; v0 = (y1 - y0 + .5 * g_ * h * h) / h; pos[i] = edge * (1 - a) + land * a; pos[i, 1] = y0 + v0 * a * h - .5 * g_ * (a * h) ** 2
    else:
        a = (q - LAND) / (HIT - LAND); p = land * (1 - a) + hit * a if a < 1 else hit + (gone - hit) * (1 - math.exp(-(a - 1) * 1.5)); p = p + [math.sin(min(a, 1) * math.pi) * 1.5, 0, 0]; pos[i] = p; b1 = q - LAND; hop = max(0, 7.5 * b1 - 13 * b1 * b1) if b1 < .58 else max(0, 3.2 * (b1 - .58) - 13 * (b1 - .58) ** 2) if b1 < .83 else 0; pos[i, 1] = fl(p) + hop
q = np.zeros((S.n, 4)); q[0] = [0, 0, 0, 1]
for i in range(1, S.n): d = pos[i] - pos[i - 1]; d[1] = 0; l = np.linalg.norm(d); q[i] = qmul(quat(np.cross([0, 1, 0], d) if l > 1e-6 else (1, 0, 0), math.degrees(min(l / BR, 1.1))), q[i - 1])
S.put(P['ball'], S.bones(pos, pop(t, .05, .4, .2) * (1 - smooth(7.4, 8.2, t)), q))
# --- ten pins: up out of the snow, and away ---
PH = 1.45; at, vel, when, axis = [], [], [], []; r = np.random.default_rng(12)
for row in range(4):
    for k in range(row + 1):
        p = w0(17.5 + (k - row / 2) * 5.0, 941 + row * 4.2); d = p - hit; d[1] = 0; side = (k - row / 2) * 5 + r.uniform(-1.2, 1.2) + .4; p[1] = float(ground(p[0], p[2])) + 3 * PH - .1; at.append(p); v = np.array([side * 2.3 + r.uniform(-2, 2), r.uniform(13, 21) - row * 1.6, r.uniform(11, 20)]); vel.append(v); when.append(HIT - .06 + row * .10 + r.uniform(0, .05)); ax_ = np.cross([0, 1, 0], v); axis.append(ax_ / np.linalg.norm(ax_))
at, vel, when, axis = map(np.array, (at, vel, when, axis)); up = np.stack([pop(t, .35 + .09 * i, .45, .3) for i in range(10)]); b = fall(S, at, vel, when, spin=r.uniform(260, 560, 10), floor=lambda x, z: ground(x, z) + 1.3 * PH * .7, gone=7.6 + r.uniform(0, .5, 10), g=20., lane=lane, start=0, seen=up, axis=axis, bounce=.42)
for k in range(10): S.put(P['pin'], b + k, scale=PH, at=(0, -3 * PH, 0))
# --- the word ---
sx, sz = 3., 969.; sy = 15.5; turn = quat((0, 1, 0), -4); home = w0(sx, sz) + [0, sy, 0]; SC = .92; rise = pop(t, HIT - .15, .55, .16) * (1 - smooth(8.4, 9.2, t)); b = S.bones(home + np.array([0, -20, 0]) * (1 - rise[:, None]), (rise > .02).astype(float), turn, home); S.put(P['frame'], b, scale=SC); x = 0.
for k, c in enumerate('STRIKE!'): g_ = pop(t, HIT + .34 + k * .07, .28, .5) * (1 - smooth(8.4, 8.8, t)); off = np.array([x * SC + .5, 0, 0]); mid = off + [WIDTH[c] * .75 * SC, 2.25 * SC, 0]; S.put(P['L' + c], S.bones(home + qrot(turn, mid) + np.array([0, -20, 0]) * (1 - rise[:, None]), g_, turn, home), scale=SC, at=off - mid); x += (WIDTH[c] + .85) * 1.5 - (.25 if c in 'T' else 0)
print('word width', round(x, 1))
# snow, glitter in neon colours, and halos
for c, t0, n, v in ((pos[int(LAND * 24)] - [0, BR - .4, 0], LAND, 9, 7.), (hit + [0, float(ground(hit[0], hit[2])) + 1, 0], HIT, 13, 11.)):
    for k in range(n): a = 2 * math.pi * k / n; soft.add(c + np.array([math.cos(a) * 2.5, 0, math.sin(a) * 2.5]), (math.cos(a) * v, rng.uniform(1.5, v * .8), math.sin(a) * v), t0 + rng.uniform(0, .1), rng.uniform(1.4, 2.2), 1.8, rng.uniform(5, 9), 1.8, 2., 0, 0, (.90, .93, 1.), .8)
for k in range(11): q0 = LAND + .7 + k * .09; p = np.array([np.interp(q0, t, pos[:, j]) for j in range(3)]) - [0, BR - .6, 0]; soft.add(p, (rng.uniform(-3, 3), rng.uniform(2, 4), 5), q0, 1.3, 1.6, rng.uniform(4, 6), 1.5, 2, 0, 0, (.90, .93, 1.), .7)
for k in range(24): a = rng.uniform(0, 2 * math.pi); soft.add(hit + [rng.uniform(-6, 6), 7 + float(ground(hit[0], hit[2])), 6 + rng.uniform(-5, 5)], (math.cos(a) * rng.uniform(3, 14), rng.uniform(9, 24), math.sin(a) * 9 + 5), HIT + rng.uniform(.02, .3), rng.uniform(1.6, 2.7), .75, .35, .9, 13., .05, 1., ((1., .2, .55), (.2, .85, 1.), (1., .72, .25))[k % 3], .95, 3)
for k, (c, s_, x_) in enumerate((((1., .16, .48), 15., .22), ((1., .16, .48), 17., .55), ((1., .22, .42), 14., .84))): soft.add(home + qrot(turn, np.array([x_ * 20, 2.2, .9])), (0, 0, 0), HIT + .45 + .15 * k, 4.6 - .15 * k, s_ * .6, s_, 1, 0, 0, 1., c, .42, 3, 0)
if 'near' in ARG:
    light((1., .80, .62), (.40, .50, .80), 3.2, strength=.8); g = home + [8, 0, 0]
    studio(NAME, trigger, S, soft, IM, [('t', (-5.5, 3.2, -9.5), (0, 3.4, 0), 0, 50), ('t', (4.5, 3, -7.5), (0, 3.6, 0), .5, 50), ('s', pos[int(3.0 * 24)] + [-9, 2, -9], pos[int(3.0 * 24)], 3.0, 55), ('sc', hit + [-24, 12, -30], hit + [0, 5, 8], HIT + .25, 60), ('sc', hit + [-24, 9, -34], hit + [-2, 9, 14], HIT + .8, 65), ('sc', g + [-6, -4, -30], g + [0, 1, 0], 6., 60)])
if 'look' in ARG:
    light((1., .80, .62), (.40, .50, .80), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-1.6, .8, 1.4, 2.2, 3.0, 3.6, 4.0, 4.5, 5.1), 'city_ride.jpg')
save(NAME, O, trigger, S, soft, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW)
