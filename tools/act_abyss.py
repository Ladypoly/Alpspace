"""Black Abyss. Late: wake the crystal flower, and thorns of crystal shoot up in rows across the run, now left, now right. Early: touch the singing crystal, light runs down both walls and wakes crystals, a chandelier of ice grows over the black crack, sings, snaps and falls into the deep, and spears of ice come down from the roof on both banks. blender -b --factory-startup --python tools/act_abyss.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Abyss'; begin(); snow = Snow(NAME)
class Bridged(Snow): # along the middle a way of ice leads over the crack: the snow has a hole there, the way has not
    def __call__(self, x, z):
        y = super().__call__(x, z); x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.where(np.isfinite(y) | (np.abs(x - self.mid(z)) > 8), y, np.interp(z, self.line[:, 2], self.line[:, 1]))
snow.__class__ = Bridged
Z = 772.; line_y = lambda z: float(np.interp(z, snow.line[:, 2], snow.line[:, 1])); O = np.array([-7., line_y(Z), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([17., 594.]); STAND = np.array([24.5, float(snow(24.5, 596)), 596]); YAW = -20.
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

def gem(a, b, c, top): # crystal: dark at the foot, clear above, planes of light inside, white edges
    def f(n):
        z = n.axis(2); v = n.noise(.9, 4., .6, n.at((1, 1, .35)), 1.2); g = n.math('ADD', n.math('MULTIPLY', z, 1 / top), n.math('MULTIPLY', n.math('SUBTRACT', v, .5), .9)); col = n.ramp(g, (.05, a), (.50, b), (.98, c)); cr = n.ramp(n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.at((1, 1, .4)), Scale=.9), (.0, 1.), (.035, 0.)); e = n.ramp(n.edge(.07), (.12, 0.), (.75, 1.))
        return n.mix(n.mix(col, (1., .82, 1.), n.math('MULTIPLY', cr, .5)), (1., .90, 1.), n.math('MULTIPLY', e, .85)), n.math('MULTIPLY', n.ramp(g, (.10, .12), (.60, .62), (1., 1.)), 1.)
    return f
VIOLET, ROSE = paint('violet', gem((.035, .008, .12), (.25, .045, .62), (.80, .28, 1.), 3.)), paint('rose', gem((.09, .010, .11), (.62, .05, .50), (1., .40, .78), 3.))
CLEAR = paint('clear', lambda n: (n.mix(n.ramp(n.noise(.8, 5., .6, n.at((1, 1, .4)), 1.), (.3, (.05, .12, .36)), (.52, (.20, .34, .74)), (.72, (.60, .74, 1.))), (.96, .97, 1.), n.math('MULTIPLY', n.edge(.06), .9)), n.math('ADD', .16, n.math('MULTIPLY', n.edge(.06), .35))))
FLAME = paint('flame', lambda n: (n.ramp(n.noise(1.), (.3, (1., .42, .80)), (.7, (1., .72, .92))), 1.)); GOLD = paint('gold', lambda n: (n.mix(n.ramp(n.noise(5.), (.3, (.46, .22, .05)), (.7, (.85, .50, .14))), (1., .85, .5), n.edge(.04)), .10))
ROCK = paint('rock', lambda n: snowy(n, n.mix(n.ramp(n.noise(1.6, 8., .65), (.28, (.018, .035, .075)), (.55, (.045, .10, .20)), (.75, (.10, .24, .40))), (.35, .60, .80), n.math('MULTIPLY', n.edge(.1), .6)), .55))
def crystal(r, h, seg=6, mat=VIOLET, seed=0): # a prism with an off-centre point
    q = np.random.default_rng(seed); bm = lathe([(r * .72, 0), (r, h * .16), (r * .93, h * .70), (0, h)], seg, False); k = q.uniform(-.25, .25, 2) * r
    for v in bm.verts: v.co.x += k[0] * v.co.z / h; v.co.y += k[1] * v.co.z / h; v.co.z += (0 if v.co.z < h * .5 or v.co.z > h * .99 else q.uniform(-.10, .10) * h)
    return flat(obj('c', bm, mat), 20)
def cluster(seed, n, h, mats=(VIOLET, ROSE)):
    q = np.random.default_rng(seed); P = []
    for k in range(n): a = 2 * math.pi * k / max(n - 1, 1) + q.uniform(-.3, .3); lean = 0 if k == 0 else q.uniform(18, 46); s = 1. if k == 0 else q.uniform(.38, .78); P.append(shift(crystal(h * s * .16, h * s, 6 if k < 3 else 5, mats[k % len(mats)], seed * 9 + k), (0 if k == 0 else math.cos(a) * h * .12, 0 if k == 0 else math.sin(a) * h * .12, -.25), Rz(math.degrees(a)) @ Ry(lean)))
    return join(f'cluster{seed}', P)
def foot(): # broken floor ice, small crystals, and a gold ring the great one floats in
    P = [shift(flat(obj('r', chunk((2.6, 2.2, 1.7), 11 + k, .3, 14), ROCK), 25), (1.75 * math.cos(k * 1.05), 1.75 * math.sin(k * 1.05), .1), Rz(k * 60)) for k in range(6)] + [flat(obj('m', chunk((3.4, 3.2, 1.9), 4, .2, 18), ROCK), 25)]
    q = np.random.default_rng(6)
    for k in range(9): a = k * .698 + .2; P.append(shift(crystal(.24 + .10 * (k % 3), 1.5 + .75 * (k % 3), 6, (VIOLET, ROSE)[k % 2], 40 + k), (1.35 * math.cos(a), 1.35 * math.sin(a), .4), Rz(math.degrees(a)) @ Ry(q.uniform(22, 44))))
    return join('foot', P)
def core(): # the singing one: a double point, set in gold
    b = flat(obj('g', lathe([(0, -2.3), (.62, -1.05), (.80, -.1), (.74, .75), (0, 2.75)], 7, False), paint('singer', gem((.42, .06, .70), (.85, .20, .95), (1., .62, .96), 2.6))), 20); P = [b]
    for h, r in ((-1.0, .68), (.72, .79)): P.append(obj('band', tube([(r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, 8)], .06, 5, False), GOLD))
    return join('core', P)
def halo(): # a gold hoop with eight little stones, turning round it
    P = [obj('hoop', tube([(1.75 * math.cos(a), 1.75 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 41)], .07, 6, False, 1.6, (0, 0, 1)), GOLD)]
    for k in range(8): a = k * math.pi / 4; P.append(shift(flat(obj('s', lathe([(0, -.34), (.15, 0), (0, .34)], 5, False), FLAME), 20), (1.75 * math.cos(a), 1.75 * math.sin(a), 0)))
    return join('halo', P)
def chandelier(): # hangs from its own origin, 15 m high: a spindle of ice, three crowns of arms, candles, drops and strings
    P = [flat(obj('spindle', lathe([(0, -15.6), (.42, -13.9), (.9, -12.6), (.55, -11.8), (.62, -11.2), (1.35, -10.2), (1.1, -9.2), (.50, -8.6), (.55, -7.6), (1.05, -6.7), (.85, -6.), (.40, -5.4), (.45, -4.), (.80, -3.2), (.62, -2.6), (.30, -2.1), (.34, 0)], 9), CLEAR), 25)]
    for n, r, h, up, size in ((12, 7.4, -9.9, 2.2, 1.), (9, 5.2, -6.4, 1.9, .85), (6, 3.2, -3.0, 1.5, .7)):
        ends = []
        for k in range(n):
            a = 2 * math.pi * (k + .5 * (n == 9)) / n; c, s = math.cos(a), math.sin(a); u = np.linspace(0, 1, 8); pts = [(c * (.6 + (r - .6) * q), s * (.6 + (r - .6) * q), h - 1.5 * math.sin(q * math.pi * .95) + up * q ** 3) for q in u]; P.append(obj('arm', tube(pts, [size * w for w in (.24, .21, .18, .16, .14, .13, .12, .11)], 5), CLEAR)); e = pts[-1]; ends.append(e)
            P += [shift(flat(obj('dish', lathe([(.10, -.12), (.42 * size, .06), (.36 * size, .12), (0, .1)], 7, False), GOLD), 30), e), shift(flat(obj('flame', lathe([(.13 * size, 0), (.21 * size, .35 * size), (0, 1.75 * size)], 6, False), FLAME), 25), (e[0], e[1], e[2] + .1)), shift(flat(obj('drop', lathe([(0, -1.9 * size), (.20 * size, -1.15 * size), (0, -.2)], 5, False), (VIOLET if k % 2 else ROSE)), 25), e)]
        for k in range(n): # strings of stones from arm to arm
            A, B = Vector(ends[k]), Vector(ends[(k + 1) % n])
            for j in range(1, 4): q = j / 4; p = A.lerp(B, q); P.append(shift(flat(obj('bead', lathe([(0, -.20), (.13, 0), (0, .20)], 4, False), FLAME if j == 2 else CLEAR), 20), (p.x, p.y, p.z - .3 - 1.5 * math.sin(q * math.pi) * size)))
    return join('chandelier', P)
def rope(): # thick, frozen: from the crown up to the roof. unit length along +z
    return flat(obj('rope', tube([(.012 * math.sin(k * 2.1), .012 * math.cos(k * 1.7), k / 8) for k in range(9)], [.030, .019, .015, .013, .013, .015, .019, .028, .05], 6), CLEAR), 40)
def spear(): return join('spear', [flat(obj('s', lathe([(0, 0), (.55, 2.2), (.95, 5.2), (.80, 7.0), (.35, 7.9), (0, 8.1)], 6, False), CLEAR), 20)] + [shift(crystal(.34, 2.8 - k * .5, 5, (VIOLET, ROSE)[k % 2], 90 + k), (0, 0, 5.4), Rz(k * 125) @ Ry(140)) for k in range(3)]) # its point down, at its origin
def thorn():
    P = [shift(crystal(1.15, 9.6, 6, VIOLET, 61), (0, 0, -.8), Ry(7)), shift(crystal(.80, 6.6, 6, ROSE, 62), (.9, .2, -.6), Ry(27)), shift(crystal(.72, 5.6, 5, VIOLET, 63), (-.9, -.1, -.6), Ry(-30)), shift(crystal(.55, 4.0, 5, ROSE, 64), (.1, .9, -.4), Rx(-36)), shift(crystal(.55, 3.8, 5, CLEAR, 65), (0, -.9, -.4), Rx(36))]; return join('thorn', P)
def calyx(): # what the flower stands in
    P = [shift(flat(obj('r', chunk((2.8, 2.3, 1.7), 31 + k, .3, 14), ROCK), 25), (2.0 * math.cos(k * 1.05), 2.0 * math.sin(k * 1.05), .1), Rz(k * 60)) for k in range(6)] + [flat(obj('stalk', lathe([(1.5, -.2), (.8, .9), (.55, 2.0), (.95, 2.9), (0, 3.1)], 8, False), CLEAR), 25), flat(obj('heart', lathe([(0, 2.8), (.62, 3.5), (.70, 4.3), (.30, 5.5), (0, 6.0)], 7, False), FLAME), 25), obj('ring', tube([(1.02 * math.cos(a), 1.02 * math.sin(a), 2.75) for a in np.linspace(0, 2 * math.pi, 15)], .10, 5, False), GOLD)]
    for k in range(6): a = k * 1.05 + .5; P.append(shift(crystal(.30, 1.6 + .5 * (k % 3), 5, (VIOLET, ROSE)[k % 2], 70 + k), (1.5 * math.cos(a), 1.5 * math.sin(a), .5), Rz(math.degrees(a)) @ Ry(38)))
    return join('calyx', P)
def petal(): # hinged at its origin, closed along +z, bows to +y
    n = 7; R = []
    for k in range(n): u = k / (n - 1); h = 4.9 * u; w = 1.35 * math.sin(min(1., u * 1.05 + .10) * math.pi) ** .8 + .03; y = 1.0 * math.sin(u * math.pi * .85) + .3 * u; R.append([(-w, y - .30 * w, h), (0, y + .16 * w / 1.35 + .01, h + .1 * u), (w, y - .30 * w, h), (0, y - .24 * w / 1.35 - .01, h)])
    return flat(join('petal', [rings(R, VIOLET, 'petal')]), 20)
P = dict(spear=spear(), thorn=thorn(), calyx=calyx(), petal=petal(), foot=foot(), core=core(), halo=halo(), cluster1=cluster(1, 6, 5.2), cluster2=cluster(2, 5, 4.2, (ROSE, VIOLET)), cluster3=cluster(3, 7, 6.2, (VIOLET, VIOLET, ROSE)), chandelier=chandelier(), rope=rope(), **{f'bit{k}': flat(obj(f'bit{k}', chunk((.9, .7, 2.2), 70 + k, .35, 10), (CLEAR, ROSE)[k]), 25) for k in range(2)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(spear=.6, thorn=.6, calyx=.7, petal=.8, foot=.7, core=1.3, halo=1., cluster1=.55, cluster2=.55, cluster3=.55, chandelier=.55, rope=6., bit0=.6, bit1=.6), ao=.5, reach=1.2)

# --- the singer: struck, it whirls and goes dark; near 24 it lights again ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); spin = 1080 * (1 - np.exp(-t * .45)); spin *= 1080 / spin[-1]; lit = 1 + 1.6 * smooth(0, .15, t) * (1 - smooth(.4, 2.2, t)) - .86 * smooth(1.2, 3.5, t) * (1 - smooth(22.8, 24.6, t)); T.put(P['foot'], T.bones(one((0, 0, 0)), light=.35 + .65 * lit)); hop = 1.1 * np.exp(-t * .8) * np.sin(np.minimum(t * 4, 40)); T.put(P['core'], T.bones(one((0, 4.35, 0)) + hop[:, None] * [0, 1, 0], 1, quat((0, 1, 0), spin), light=lit)); T.put(P['halo'], T.bones(one((0, 4.3, 0)), 1, qmul(quat((0, 1, 0), -spin / 3), quat((1, 0, .4), 16 + 40 * np.exp(-t * .6) * np.sin(t * 5))), light=lit)); trigger = T

A_ = Stage(NAME, O, TRIG, snow, 11.6, 20, mark=(1., .10, .55), lit=(1., .10, .55)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; SNAP = 3.65; r = np.random.default_rng(21); base = 1 - smooth(9.4, 10.6, t); HUE = ((.72, .30, 1.), (1., .36, .78), (.45, .45, 1.))
# --- light runs down both walls and the crystals wake ---
k_ = 0; feel = caster(NAME, ('Terrain', 'Solid'), O, (-190, 60))
for i, z in enumerate(np.linspace(622, 806, 14)):
    for side in (-1, 1):
        z_ = z + side * 3.4 + r.uniform(-2, 2); m = float(snow.mid(z_)) - O[0]; ly = line_y(z_) - O[1]; h = np.array([[off, feel(m + side * off, z_ - O[2], ly + 9) - ly] for off in np.arange(8, 40, 1.)]); ok = np.isfinite(h[:, 1]) & (h[:, 1] > -3)
        if not ok.any(): continue
        h = h[ok]; rim = h[(h[:, 0] < 22)]; best = rim[rim[:, 1].argmax()] if len(rim) and rim[:, 1].max() > 2 else h[np.argmin(np.abs(h[:, 0] - 26))]; off, y = best; far_ = 1.4 if z_ > 775 and off < 11 else 0. # the pipe is narrower there
        if far_: off += far_; y = min(y, feel(m + side * (off + 1.3), z_ - O[2], ly + 9) - ly)
        print(round(z_), side, off.round(1), y.round(1))
        p = np.array([m + side * (off + 1.3), ly + y, z_ - O[2]]); t0 = .25 + (z_ - 610) / 165 * 1.9; g = pop(t, t0, .55, .5) * base; flash = .55 + 2.0 * smooth(t0, t0 + .2, t) * (1 - smooth(t0 + .2, t0 + 1.5, t)) + .9 * np.exp(-((t - SNAP - 1.1 - (775 - z_) / 260) / .30) ** 2); q = qmul(quat((0, 0, 1), -side * 16), quat((0, 1, 0), r.uniform(0, 360)))
        S.put(P[f'cluster{1 + k_ % 3}'], S.bones(p, g, q, light=flash), scale=r.uniform(.6, .95) if off < 22 else r.uniform(.95, 1.35)); k_ += 1
        if k_ % 2: soft.add(p + [-side * 1., 2.4, -1.], (0, 0, 0), t0 + .1, 2.6, 4, 13, 1, 0, 0, 1., HUE[k_ % 3], .34, 3, 0)
print('clusters', k_)
# --- the chandelier: grows down from the roof on four frozen ropes, lights up, swings, snaps ---
TOP = np.array([0, 40., 0]); grow = pop(t, 1.05, .9, .12); swing = 3.2 * np.sin((t - 2.2) * 2.6) * smooth(2.2, 3.2, t); drop = np.maximum(t - SNAP, 0); y = -.5 * 26 * drop ** 2; tilt = 15 * smooth(0, 1.6, drop); pos = TOP + np.stack([0 * t, y, 0 * t], -1); glow = np.interp(t, [0, 1.3, 2.2, 2.6, SNAP - .3, SNAP, SNAP + 1.9], [.1, .15, 1.2, 1.6, 1.3, 2.4, 1.6]); there = (y > -115)
S.put(P['chandelier'], S.bones(pos, grow * there, qmul(quat((0, 0, 1), swing + tilt), quat((0, 1, 0), t * 14)), light=glow))
for k, (dx, dy, dz, L_) in enumerate(((-13, 26, -5, 8.6), (12, 27, -7, 10.8), (-11, 25, 8, 8.1), (13, 28, 6, 8.3))): # up into the ice of the roof (how far: ActBuild.Reach); they lash back when it breaks
    d = np.array([dx, dy, dz], float); d /= np.linalg.norm(d); L_ += 1.4; d *= L_; W_ = 15.; g = np.clip((t - .75 - .05 * k) / .55, 0, 1) * (1 - .55 * smooth(SNAP, SNAP + .25, t)) * base; sag = quat((0, 0, 1), np.where(t > SNAP, -np.sign(dx) * 46 * smooth(SNAP, SNAP + .7, t) + 9 * np.sin((t - SNAP) * 4) * np.exp(-(t - SNAP).clip(0) * .7), 0.)); up_ = look(-d); S.put(P['rope'], S.bones(TOP + d, g, qmul(sag, qmul(up_, quat((1, 0, 0), 90))), light=.35), scale=(W_, W_, L_), tint=(.50, .74, .95))
n = 20; at = TOP + np.stack([r.normal(0, 1.6, n), r.uniform(-13, .5, n), r.normal(0, 1.6, n)], -1); at[6:] += r.normal(0, 3, (n - 6, 3)); b = fall(S, at, np.stack([r.normal(0, 5, n), r.uniform(-1, 6, n), r.normal(0, 5, n)], -1), SNAP + r.uniform(-.05, .15, n), g=22.)
for k in range(n): S.put(P[f'bit{k % 2}'], b + k, scale=r.uniform(.4, 1.0))
# halos of its candles, dust of light trickling, and the answer out of the deep
soft.add(TOP + [0, -8, 0], (0, 0, 0), 1.6, 2.25, 16, 38, 1, 0, 0, 1., (.95, .45, .95), .42, 3, 0); soft.add(TOP + [0, -9, 0], (0, -.1, 0), SNAP - .05, 1.9, 22, 30, .01, 26, 0, 1., (1., .50, .92), .5, 3, 0)
deep = np.array([0, -16., 0])
for k, (s_, c, a) in enumerate(((44, (.35, .45, 1.), .60), (30, (.85, .35, 1.), .55), (56, (.30, .35, 1.), .32))): soft.add(deep + [0, 4 * k, 0], (0, 5, 0), SNAP + 1.55 + .22 * k, 3.2, 10, s_, .5, 0, 0, 1., c, a, 3, 0)
for k in range(12): a = 2 * math.pi * k / 12; soft.add(deep + [math.cos(a) * 3, 2, math.sin(a) * 3], (math.cos(a) * 3.5, rng.uniform(13, 24), math.sin(a) * 4.5), SNAP + 1.75 + rng.uniform(0, .35), rng.uniform(2.2, 3.2), 4, rng.uniform(9, 14), 1.15, 0, 0, .15, (.60, .56, 1.) if k % 2 else (.80, .60, 1.), .55)
for k in range(26): a = rng.uniform(0, 2 * math.pi); f = k < 10; soft.add((TOP + [math.cos(a) * 6, -10 + rng.uniform(-2, 5), math.sin(a) * 6]) if f else deep + [math.cos(a) * 4, 6, math.sin(a) * 4], (0, 0, 0) if f else (math.cos(a) * rng.uniform(2, 9), rng.uniform(24, 42), math.sin(a) * rng.uniform(2, 9)), 2.3 + k * .16 if f else SNAP + 1.7 + rng.uniform(0, .4), 1.9 if f else rng.uniform(2., 3.4), .55, .25, .3 if f else .9, 5. if f else 11., .06, 1., HUE[k % 3], 1., 3)
# --- spears of ice out of the roof, on both banks of the crack ---
PINK = (1., .45, .95)
def bank(z, side, out): # x on this bank, out metres from where the crack ends
    m = float(snow.mid(z)); q = [d for d in np.arange(2, 30, 1.) if np.isfinite(float(snow(m + side * d, z)))]; return next(x for x in (m + side * ((q[0] if q else 12) + out + k) for k in sorted(range(-40, 40), key=abs)) if side * (x - m) > 2 and abs(x - m) < 44 and all(np.isfinite(float(snow(x + e, z))) for e in (-2, 0, 2)))
rr = np.random.default_rng(33)
for k, (z, side, out, hit) in enumerate(((684, 1, 19, 1.7), (706, -1, 17, 2.3), (730, 1, 18, 3.0), (752, -1, 18, 3.8), (778, 1, 17, 4.6), (684, 0, 1, 2.6), (650, -1, 12, 2.7), (692, 0, -4, 2.9), (676, -1, 6, 4.1), (824, 0, 2, 6.4), (704, -1, 9, 5.3), (716, 1, 6, 6.0), (730, -1, 5, 6.6), (742, 1, 11, 7.0), (758, -1, 8, 7.8), (768, 1, 6, 8.3), (784, -1, 11, 8.8), (798, 1, 8, 9.3))):
    x = bank(z, side, out) if side else A_.line(z, out); big_ = 0 if side else 1; e = A_.on(x, z); A_.lob(P['spear'], e + [rr.uniform(-3, 3), 37., -4.], x, z, hit, 1.7, 4.2, 1.15 + .45 * big_, 22., 'SPEARED!', 1.5 + 1.1 * big_, trail=None, light=1.5, sink=-.9, boom=1.1, fire=PINK, turn=qmul(quat((0, 1, 0), rr.uniform(0, 360)), quat((1, 0, .4), rr.uniform(-9, 9))), rest=1.7)
    for q in range(2): soft.add(e + [0, 37 - 9. * q, -4], (0, -16, 0), hit - 1.7 + .12 * q, 1.4, 5, 3, .05, 9., .10, 1., HUE[(k + q) % 3], .5, 3, 0)
A_.struck(tint=PINK); danger.report()
# --- late on the run: the flower, and the thorns ---
TRIG2 = np.array([19., 1296.]); STAND2 = np.array([28.5, float(snow(28.5, 1299.)), 1299.]); YAW2 = 0.; O2 = np.array([36., float(snow(36., 1420.)), 1420.]); B_ = Stage(NAME, O2, TRIG2, snow, 12., 20, mark=(1., .10, .55), lit=(1., .10, .55)); CC = B_.S; r2 = B_.r
T2 = Show(25, 10); tt = T2.t; open_ = pop(tt, 0, .4, .3) * (1 - smooth(22., 24., tt)); T2.put(P['calyx'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)), light=.8 + 1.1 * np.exp(-tt * .5) * (tt > 0)))
for k in range(6): a = k * 60.; d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); T2.put(P['petal'], T2.bones(np.tile(d * .85 + [0, 2.75, 0], (T2.n, 1)), 1., qmul(quat((0, 1, 0), a), quat((1, 0, 0), -9 + 68 * open_ + 3 * np.sin(tt * 2 + k) * open_)), light=.8 + .7 * open_))
for k in range(18): side = 1 if k % 2 else -1; z = 1318 + 9.4 * k; z = z if not 1338 < z < 1374 else z + (36 if z > 1356 else -20); B_.poke(P['thorn'], B_.line(z, side * (33 + r2.uniform(-2, 3))), z, .45 + (z - 1310) / 62, 7.5 - .1 * k, 3., r2.uniform(1.2, 1.7), 9.6, light=.60, tilt=0, boom=.8, fire=PINK, real=False, down=1.2, yaw=(0 if side < 0 else 180) + r2.uniform(-25, 25))
for k in range(7): # one half of the run after the other
    z = 1384 + 17 * k; hit = 3.7 + .82 * k; front = k in (2, 4); z, hit = (z, hit) if not front else (1450 if k == 2 else 1484, 3.6 if k == 2 else 4.7); side = 1 if k % 2 else -1
    for j in range(4): B_.poke(P['thorn'], B_.line(z, side * (-3. + 7.6 * j)), z + 2.5 * j, hit + .07 * j, 2.3 if front else 1.5, 3.5, r2.uniform(.82, 1.05), 9.6, 'THORNED!', push=8., light=.66, wobble=1., boom=.7, fire=PINK, lead=1.9)
e = STAND2 - O2 + [0, 4.5, 0]; B_.boomed(e, .03, 1.2, fire=PINK, shock=False); B_.struck(tint=PINK); B_.danger.report()
if 'near' in ARG:
    light((.75, .85, 1.), (.06, .16, .36), 1.6, strength=.9); C = TOP + [0, -8, 0]
    studio(NAME, trigger, S, soft, IM, [('t', (5.5, 4., -9), (0, 3.4, 0), 0, 55), ('t', (-4.5, 3, -7.5), (0, 3.6, 0), .3, 55), ('s', C + [-9, -7, -24], C, 3.0, 55), ('sc', C + [14, 4, -34], C, 3.4, 60), ('sc', C + [16, -12, -44], C + [0, -14, 0], SNAP + 1.0, 65), ('sc', C + [16, -22, -44], C + [0, -28, 0], SNAP + 2.6, 65)])
if 'near' in ARG:
    studio(NAME + 'B', T2, CC, B_.soft, IM, [('t', (6, 5, -11), (0, 4, 0), 0, 55), ('t', (6, 5, -11), (0, 4, 0), .6, 55), ('sc', B_.on(38, 1376, 7), B_.on(36, 1410, 2), 4.0, 75), ('sc', B_.on(38, 1400, 7), B_.on(36, 1440, 2), 5.6, 75)])
if 'look' in ARG:
    light((.75, .85, 1.), (.06, .16, .36), 1.3, strength=.9); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, dict(Terrain=(.30, .52, .72), Rocks=(.02, .10, .20), Solid=(.02, .10, .20)), span=(-240, 300)); R.pics((-1.4, .5, 1.5, 2.2, 2.9, 3.6, 4.6, 5.4, 6.4), 'abyss_ride.jpg'); R = Ride(NAME, O2, T2, STAND2, YAW2, CC, B_.soft, IM, snow.mid, dict(Terrain=(.30, .52, .72), Rocks=(.02, .10, .20), Solid=(.02, .10, .20)), z0=TRIG2[1]); R.pics((-1.2, .5, 1.5, 2.5, 3.6, 4.6), 'thorns_ride.jpg')
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='CRYSTAL FALL!', sub='You woke the singing crystal')
save(NAME, O2, T2, CC, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='CRYSTAL THORNS!', sub='You opened the crystal flower', radius=9)
