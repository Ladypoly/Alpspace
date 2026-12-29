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
ICE = paint('ice', lambda n: (n.mix(n.mix(n.ramp(n.noise(.35, 6., .6, n.at((1, 1, .5)), .8), (.25, (.05, .19, .34)), (.5, (.16, .42, .62)), (.75, (.48, .74, .90))), (.93, .96, 1.), n.math('MULTIPLY', n.edge(.12), .8)), (.90, .94, 1.), n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(1.2), .5), .8)), (.55, 0.), (.72, 1.))), .10)) # glacier ice with snow on what looks up
FROST = paint('frost', lambda n: (n.mix(n.ramp(n.noise(2.4, 6., .6, n.at((3, 3, .6)), .6), (.28, (.10, .30, .52)), (.52, (.34, .62, .86)), (.74, (.86, .95, 1.))), (1., 1., 1.), n.math('MULTIPLY', n.edge(.05), .7)), .42))
LEAF, BLOOM = paint('leaf', lambda n: (n.ramp(n.noise(4.), (.3, (.06, .20, .07)), (.7, (.24, .42, .12))), .05)), paint('bloom', lambda n: (n.ramp(n.noise(3.), (.3, (1., .56, .06)), (.7, (1., .86, .30))), .55))
def drum(k): # one storey of the leaning tower. All four are cut out of one body: what is torn at the top of one fits the foot of the next
    N_, M_, H_ = 18, 7, 8.2; q = np.random.default_rng(300); ph = q.uniform(0, 6.28, 9); tilt = q.uniform(-.13, .13, (5, 2)); tear = q.uniform(-.55, .55, (5, N_ + 1)); own = q.uniform(-.16, .16, (4 * M_ + 1, N_)); R = []
    out = lambda a, h: (4.7 - .070 * h) * (1 + .13 * math.sin(2 * a + ph[0] + h * .05) + .09 * abs(math.sin(2.5 * a + ph[1] + .06 * h)) - .10 * max(0, math.sin(h * .55 + 1.6 * math.sin(a + ph[2]))) ** 3 + .05 * math.sin(7 * a + ph[3]))
    cut = lambda c, i, x, y: 0. if c == 0 else tilt[c][0] * x + tilt[c][1] * y + tear[c][i] + (1.6 * math.cos(math.atan2(y, x) + ph[4]) if c == 4 else 0)
    def ring(c, f, s): # storey border c or c + 1, f of the way up, s of the full width
        o = []
        for i in range(N_):
            a = i * 2 * math.pi / N_; h0 = (k + f) * H_; r = (out(a, h0) + own[min(int(round((k + f) * M_)), 4 * M_)][i]) * s; x, y = r * math.cos(a), r * math.sin(a); lo, hi = k * H_ + cut(k, i, x, y), (k + 1) * H_ + cut(k + 1, i, x, y); o.append((x, y, lo + (hi - lo) * f - (k + .5) * H_))
        return o
    zc = lambda c, x, y: c * H_ + cut(c, N_, x, y) - (k + .5) * H_
    bm = bmesh.new(); L = [ring(k, 0, .5)] + [ring(k, m / M_, 1.) for m in range(M_ + 1)] + [ring(k, 1, .5)]; V = [[bm.verts.new(p_) for p_ in l] for l in L]; a0, a1 = bm.verts.new((0, 0, zc(k, 0, 0))), bm.verts.new((0, 0, zc(k + 1, 0, 0)))
    for u, w in zip(V[:-1], V[1:]):
        for i in range(N_): i2 = (i + 1) % N_; bm.faces.new((u[i], u[i2], w[i2])); bm.faces.new((u[i], w[i2], w[i]))
    for i in range(N_): i2 = (i + 1) % N_; bm.faces.new((a0, V[0][i2], V[0][i])); bm.faces.new((a1, V[-1][i], V[-1][i2]))
    return flat(obj(f'drum{k}', bm, ICE), 32)
def wedge(): # the last chock the tower leans on: a blade of clear ice in a split of the snow
    P = [shift(flat(obj('w', lathe([(1.0, -.6), (1.15, .5), (.80, 2.2), (.32, 3.5), (0, 3.9)], 5, False), CLEAR), 20), (0, 0, 0), Ry(8))]
    for k in range(7): a = k * .9; P.append(shift(flat(obj('r', chunk((1.3, 1.1, .9), 330 + k, .3, 12), ICE), 25), (1.7 * math.cos(a), 1.7 * math.sin(a), .1), Rz(k * 50)))
    return join('wedge', P)
def tap(): # where the river froze over its own edge: a sheaf of icicles standing on its head
    q = np.random.default_rng(340); P = [flat(obj('m', chunk((3.4, 3.0, 1.6), 341, .2, 16), ICE), 25)]
    for k in range(13): a = k * 2.4; r = .28 * math.sqrt(k); h = 4.4 - .27 * k + q.uniform(-.3, .3); P.append(shift(flat(obj('i', lathe([(.30, .2), (.26, h * .35), (.15, h * .7), (0, h)], 6, False), CLEAR), 25), (r * math.cos(a) * 1.4, r * math.sin(a) * 1.4, .2), Rz(math.degrees(a)) @ Ry(5 * r)))
    return join('tap', P)
def blade(): # a piece of the frozen fall, as it hung: long, fluted, broken across at the top
    P = [shift(flat(obj('b', lathe([(0, -.2), (.16, 1.4), (.40, 3.4), (.62, 5.6), (.70, 7.6), (.45, 8.2)], 7), CLEAR), 25), (x, y, z)) for x, y, z in ((0, 0, 0), (.62, .15, 1.6), (-.55, .1, 2.3), (.1, -.5, 3.0))]
    return join('blade', P)
def meadow(): # what it had been eating: a tuft with yellow flowers in a ring of ice that has sprung open
    q = np.random.default_rng(360); P = [shift(flat(obj('r', chunk((1.5, 1.2, 1.5), 361 + k, .3, 12), CLEAR), 25), (1.75 * math.cos(k * .78), 1.75 * math.sin(k * .78), .25), Rz(k * 45) @ Ry(24)) for k in range(8)]
    for k in range(26): a = q.uniform(0, 6.28); r = 1.1 * math.sqrt(q.uniform(0, 1)); h = q.uniform(.9, 1.9); lean = q.uniform(.1, .5); P.append(obj('l', tube([(r * math.cos(a) * (1 + lean * u), r * math.sin(a) * (1 + lean * u), h * u) for u in (0, .5, 1)], [.05, .035, .008], 4, False), LEAF))
    for k in range(9): a = k * 2.4; r = .30 * math.sqrt(k); h = 2.3 - .10 * k; x, y = r * math.cos(a), r * math.sin(a); P += [obj('s', tube([(x * .7, y * .7, 0), (x, y, h * .6), (x * 1.3, y * 1.3, h)], [.045, .035, .03], 4, False), LEAF)] + [shift(flat(obj('p', lathe([(0, -.10), (.30, .02), (.40, .20), (.12, .12), (0, .14)], 6, False), BLOOM), 30), (x * 1.3, y * 1.3, h), Rz(k * 40) @ Ry(14))]
    return join('meadow', P)
def skin(o, thick=.17, cell=.055): # an open, patched mesh -> one closed skin round it: its patches made thick enough to run together, and only the outer of the two sides kept
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    modify(o, 'SOLIDIFY', thickness=thick, offset=0.); modify(o, 'REMESH', mode='VOXEL', voxel_size=cell, use_smooth_shade=True); bm = bmesh.new(); bm.from_mesh(o.data); left = set(bm.verts); parts = []
    while left:
        st = [left.pop()]; one = list(st)
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w in left: left.discard(w); st.append(w); one.append(w)
        parts.append(one)
    size = lambda q: max(v.co.x for v in q) - min(v.co.x for v in q) + max(v.co.y for v in q) - min(v.co.y for v in q) + max(v.co.z for v in q) - min(v.co.z for v in q)
    parts.sort(key=size, reverse=True); print('skin parts', len(parts), [(len(q), round(size(q), 2)) for q in parts[:5]]); bmesh.ops.delete(bm, geom=[v for q in parts[1:] for v in q], context='VERTS'); bm.to_mesh(o.data); bm.free()
def herd(): # the mammoth again, in one skin of frost: x across, y (here) forwards, z up
    d = np.load(ROOT + '/output/abyss/mammoth.npz'); V, F = d['near_V'], d['near_T']; me = bpy.data.meshes.new('beast'); me.from_pydata([(float(v[2]), float(v[0]), float(v[1])) for v in V], [], [tuple(map(int, f)) for f in F]); me.update(); bm = bmesh.new(); bm.from_mesh(me); o = obj('beast', bm, FROST); skin(o); modify(o, 'DECIMATE', ratio=2700 / tris(o)); o.data.materials.clear(); o.data.materials.append(FROST); print('beast', [round(max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices), 2) for k in range(3)], tris(o)); return flat(o, 80)
P = dict(**{f"drum{k}": drum(k) for k in range(4)}, wedge=wedge(), tap=tap(), blade=blade(), meadow=meadow(), beast=herd(), spear=spear(), thorn=thorn(), calyx=calyx(), petal=petal(), foot=foot(), core=core(), halo=halo(), cluster1=cluster(1, 6, 5.2), cluster2=cluster(2, 5, 4.2, (ROSE, VIOLET)), cluster3=cluster(3, 7, 6.2, (VIOLET, VIOLET, ROSE)), chandelier=chandelier(), rope=rope(), **{f'bit{k}': flat(obj(f'bit{k}', chunk((.9, .7, 2.2), 70 + k, .35, 10), (CLEAR, ROSE)[k]), 25) for k in range(2)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(drum0=.42, drum1=.42, drum2=.42, drum3=.42, wedge=.6, tap=.5, blade=.45, meadow=.7, beast=.8, spear=.6, thorn=.6, calyx=.7, petal=.8, foot=.7, core=1.3, halo=1., cluster1=.55, cluster2=.55, cluster3=.55, chandelier=.55, rope=6., bit0=.6, bit1=.6), ao=.5, reach=1.2)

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
D = 3100.; on_ = lambda z, a: np.array([float(snow.mid(z)) + a, float(snow(float(snow.mid(z)) + a, z)), z]); TRIG2 = on_(1296. + D, -3.)[[0, 2]]; STAND2 = on_(1299. + D, 5.4); YAW2 = 0.; O2 = on_(1420. + D, -2.); B_ = Stage(NAME, O2, TRIG2, snow, 12., 20, mark=(1., .10, .55), lit=(1., .10, .55)); CC = B_.S; r2 = B_.r
T2 = Show(25, 10); tt = T2.t; open_ = pop(tt, 0, .4, .3) * (1 - smooth(22., 24., tt)); T2.put(P['calyx'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)), light=.8 + 1.1 * np.exp(-tt * .5) * (tt > 0)))
for k in range(6): a = k * 60.; d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); T2.put(P['petal'], T2.bones(np.tile(d * .85 + [0, 2.75, 0], (T2.n, 1)), 1., qmul(quat((0, 1, 0), a), quat((1, 0, 0), -9 + 68 * open_ + 3 * np.sin(tt * 2 + k) * open_)), light=.8 + .7 * open_))
for k in range(18): side = 1 if k % 2 else -1; z = 1318 + 9.4 * k; z = D + (z if not 1338 < z < 1374 else z + (36 if z > 1356 else -20)); B_.poke(P['thorn'], B_.line(z, side * (33 + r2.uniform(-2, 3))), z, .45 + (z - D - 1310) / 62, 7.5 - .1 * k, 3., r2.uniform(1.2, 1.7), 9.6, light=.60, tilt=0, boom=.8, fire=PINK, real=False, down=1.2, yaw=(0 if side < 0 else 180) + r2.uniform(-25, 25))
for k in range(7): # one half of the run after the other
    z = D + 1384 + 17 * k; hit = 3.7 + .82 * k; front = k in (2, 4); z, hit = (z, hit) if not front else (D + (1450 if k == 2 else 1484), 3.6 if k == 2 else 4.7); side = 1 if k % 2 else -1
    for j in range(4): B_.poke(P['thorn'], B_.line(z, side * (-3. + 7.6 * j)), z + 2.5 * j, hit + .07 * j, 2.3 if front else 1.5, 3.5, r2.uniform(.82, 1.05), 9.6, 'THORNED!', push=8., light=.66, wobble=1., boom=.7, fire=PINK, lead=1.9)
e = STAND2 - O2 + [0, 4.5, 0]; B_.boomed(e, .03, 1.2, fire=PINK, shock=False); B_.struck(tint=PINK); B_.danger.report()
# --- in the icefall: the last chock breaks, and the tower that leaned on it comes down across the run ---
bent = View(NAME, (0., 0., 0.)).bend; at_ = lambda z, a: np.array([float(snow.mid(z)) + a, float(snow(float(snow.mid(z)) + a, z)), z])
def near(p, stand, yaw): # a place of the straight mountain as the thing at the side sees it: that one is turned but not bent
    h = np.array(bent(*stand)).ravel(); q = np.array(bent(*p)).ravel() - h; y = yaw + float(np.ravel(bent.yaw(np.array([stand[0]]), np.array([stand[2]])))[0]); return qrot(quat((0, 1, 0), -y), q)
BLUE, COLD = (.42, .82, 1.), (.55, .80, 1.)
def tower_act():
    TR = at_(1414., -6.)[[0, 2]]; ST = at_(1417., 4.6); O = at_(1520., 0.); G_ = Stage(NAME, O, TR, snow, 11.6, 20, seed=51, mark=BLUE, lit=BLUE); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r; FOOT, FALL, HIT = at_(1520., 27.), 1.35, 3.1; H = 8.2
    T = Show(25, 20); q = T.t; go = smooth(.05, .5, q); T.put(P['wedge'], T.bones(np.tile([0., 0, 0], (T.n, 1)), 1 - go * (1 - smooth(22, 24, q)), quat((0, 1, 0), 30 * go), light=1 + 1.4 * np.exp(-q * 3) * (q > 0)))
    # it stands beside the run all day (that belongs to the thing at the side), leans, and falls: turned about its toe, faster and faster
    def pose(q, k): # storey k: place and turn, seen from the act
        lean = 7 + 1.6 * np.sin(np.maximum(q - .3, 0) * 9) * smooth(.3, .6, q) * (1 - smooth(FALL - .1, FALL, q)) + 83 * np.clip((q - FALL) / (HIT - FALL), 0, 1) ** 2.4; a = np.radians(lean); s = (k + .5) * H; side = np.array([-1., 0, 0]) # it falls to the left, across the run
        base = FOOT - O; land = base + side * s + [0, 0, 5. * (k - 1.5) * .25]; g_ = float(G_.ground(land[0], land[2])); up = np.array([0, 1., 0]); p = base + side * (np.sin(a) * s)[:, None] + up * (np.cos(a) * s)[:, None]; w = smooth(FALL + .4, HIT, q)[:, None]; p[:, 1] = p[:, 1] * (1 - w[:, 0]) + np.maximum(p[:, 1], 0) * 0 + w[:, 0] * (g_ + 2.0 + (p[:, 1] - base[1]) * (1 - np.clip((q - FALL) / (HIT - FALL), 0, 1)) ** .5); p[:, 2] += 5. * (k - 1.5) * .25 * w[:, 0]
        return p, quat((0, 0, 1), lean), land, g_
    hide = 1 - smooth(HIT + .02, HIT + .10, q)
    for k in range(4):
        p, turn, land, g_ = pose(q, k); back = smooth(21.5, 24.2, q); p2, turn2, _, _ = pose(np.zeros(1), k); p = np.where((q > 12)[:, None], p2 + np.array([0, -40, 0]) * (1 - back)[:, None], p); turn = np.where((q > 12)[:, None], turn2, turn); loc = np.array([near(e + O, ST, 0.) for e in p]); yaw_ = float(np.ravel(bent.yaw(np.array([FOOT[0]]), np.array([FOOT[2]])) - bent.yaw(np.array([ST[0]]), np.array([ST[2]])))[0]); T.put(P[f'drum{k}'], T.bones(loc, np.where(q > 12, 1., hide), qmul(quat((0, 1, 0), yaw_), turn)))
        p, turn, land, g_ = pose(t, k); d = np.maximum(t - HIT, 0); on = smooth(HIT, HIT + .06, t); lie = HIT + 3.4 + .25 * k; p = np.where((t >= HIT)[:, None], np.array([land[0], g_ + 1.0, land[2]]) + np.stack([-1.6 * (1 - np.exp(-d * 2)), 1.5 * np.abs(np.sin(d * 5)) * np.exp(-d * 3), 3.5 * (1 - np.exp(-d * 1.6))], -1), p); p[:, 1] -= 7 * smooth(lie, lie + 1.2, t); S.put(P[f'drum{k}'], S.bones(p, on * (t < lie + 1.2) * .62, quat((.3, .2, 1), 90 + 30 * (1 - np.exp(-d * 2)) * (k - 1.5))))
    X = lambda s: FOOT + np.array([-s, 0, 0]) - O; a_, b_ = X(3.), X(4 * H + 1); soft.lay('track', ((a_[0] + b_[0]) / 2, 0.), 4 * H - 2, .35, HIT, G_.ground, after=.05, wide=9., yaw=-90., tint=BLUE, alpha=.92, n=4)
    for k in range(6): s = 3 + k * 5.6; e = X(s); e[1] = float(G_.ground(e[0], e[2])); G_.danger.add(t, e, 3.4, HIT, HIT + .3, 'TIMBER!', .35, high=5.5, push=8.5, drain=.12); G_.danger.add(t, e, 1.9, HIT + .31, HIT + 3.3, 'ICE BLOCK!', .35, high=2.4, push=6., drain=.08); burst(soft, e, HIT + .015 * k, 2, 4.5, 13, 12, 8, 1.9)
    soft.lay('shock', X(16.), 26, HIT, HIT + .7, G_.ground, tint=COLD)
    # dust runs out of its joints while it groans, and pieces break off the row behind it, one after the other down the street
    for k in range(5): soft.add(FOOT - O + [r.uniform(-2, 2), 7 + 6 * k, r.uniform(-3, 3)], (0, -2, 0), .35 + .16 * k, 1.8, 1.6, 6, .7, 3., .02, .05, (.90, .95, 1.), .7)
    for k, (z, hit) in enumerate(G_.follow(7, 128., 236., 27., .8)):
        side = 1 if k % 2 else -1; f = (4., 11., -9.)[k % 3] * 1.; e = G_.on(G_.line(z, side * 27), z, 20.); G_.lob(P[f'drum{k % 4}'], e, G_.line(z, side * abs(f)), z, hit, 1.35, 3.8, .30, 16., 'ICE BLOCK!', 1.6, trail=None, light=1., sink=.6, fire=COLD, boom=.8)
    G_.struck(tint=BLUE); G_.danger.report(); return O, T, G_, TR, ST
# --- at the foot of the well: for a few seconds the river falls again; the ice it hung in comes down ahead of it ---
def river_act():
    TR = at_(3112., -4.)[[0, 2]]; ST = at_(3115., 6.4); O = at_(3240., -10.); G_ = Stage(NAME, O, TR, snow, 12.2, 20, seed=61, mark=BLUE, lit=BLUE); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r
    T = Show(25, 10); q = T.t; T.put(P['tap'], T.bones(np.tile([0., 0, 0], (T.n, 1)), 1 + .06 * np.sin(q * 30) * np.exp(-q * 2) * (q > 0), light=1 + 1.5 * np.exp(-q * .8) * (q > 0) - .3 * smooth(6, 10, q) * (1 - smooth(20, 24, q))))
    # it cracks from the top, one long blade after the other lets go: along the fall (its face stands about 24 m to the right), then over the run
    for k in range(9): z = 3204 + 11 * k; e = G_.on(G_.line(z, -18.5), z); hit = 2.1 + .33 * k; g = 15.; h = 27.; t0 = hit - math.sqrt(2 * h / g); y = h - .5 * g * np.maximum(t - t0, 0) ** 2; down = smooth(hit, hit + .1, t); S.put(P['blade'], S.bones(e + np.stack([0 * t, np.maximum(y, -1.0), 0 * t], -1), (t > t0 - .9) * (1 - smooth(hit + .05, hit + .3, t)) * smooth(t0 - .9, t0 - .5, t), quat((1, 0, .4), 3 * np.sin(t * 20) * smooth(t0 - .4, t0 - .1, t) * (t < t0)), light=1.3), scale=1.15); burst(soft, e, hit, 1, 2.6, 8, 7, 5, 1.5, COLD)
    for k, (z, a, hit) in enumerate(((3218, 4, 2.9), (3236, -8, 3.4), (3250, 11, 3.9), (3268, -3, 4.4), (3284, 8, 4.9), (3300, -9, 5.4), (3316, 3, 6.0), (3334, -6, 6.7), (3352, 7, 7.4), (3372, -2, 8.1))): G_.lob(P['blade'], G_.on(G_.line(z, a), z) + [0, 30, 0], G_.line(z, a), z, hit, 1.75, 3.9, .95, 13., 'FROZEN SOLID!', 1.5, trail=None, light=1.2, sink=-.25, turn=quat((1, 0, .3), 4 + 0 * t), fire=COLD, boom=.9, rest=1.5)
    # and the water: long pale streaks down the face, spray at its foot, until it freezes again
    for k in range(34): a = 2.6 + .19 * k; z = 3202 + (k * 37 % 98); e = G_.on(G_.line(z, -20 + r.uniform(-1, 1)), z, 30); soft.add(e, (0, -9, 0), a, 1.5, 2.2, 3.2, .02, 9., .16, .25, (.70, .88, 1.), .75, 3, 0)
    for k in range(12): a = 3.6 + .5 * k; z = 3206 + (k * 43 % 90); burst(soft, G_.on(G_.line(z, -19), z), a, 1, 3.5, 10, 5, 4, 2.2, (.82, .92, 1.), .6)
    G_.struck(tint=BLUE); G_.danger.report(); return O, T, G_, TR, ST
# --- in its hall: the flowers thaw, the frost bursts off the giant, and what it dreamt runs away down the hall: its herd ---
def herd_act():
    TR = at_(3496., -7.)[[0, 2]]; ST = at_(3499., 3.6); BE = np.load(ROOT + '/output/abyss/beast_at.npz'); O = at_(3600., 0.); G_ = Stage(NAME, O, TR, snow, 11.8, 20, seed=71, mark=BLUE, lit=BLUE); S, soft, t, r = G_.S, G_.soft, G_.t, G_.r
    T = Show(25, 10); q = T.t; T.put(P['meadow'], T.bones(np.tile([0., 0, 0], (T.n, 1)), 1 + .12 * pop(q, 0, .4) * np.exp(-q), quat((0, 1, 0), 6 * np.sin(q * 5) * np.exp(-q)), light=1 + .9 * np.exp(-q * .7) * (q > 0)))
    M = at_(3582., 0.) - O; M[0] = float(vcentre(3582.)) - 25.5 - O[0]; M[1] = float(G_.ground(M[0] + 6, M[2]))
    for k in range(16): a = k * .39; h = 3 + (k * 7 % 12); e = M + [5.5 * math.cos(a), h, 8 * math.sin(a)]; soft.add(e, (5 * math.cos(a), 2, 5 * math.sin(a)), .7 + .03 * (k % 5), 1.9, 2.5, 8.5, 1.5, 3., 0, .08, (.92, .96, 1.), .8)
    n = 22; a = r.uniform(0, 6.28, n); e = M + np.stack([5 * np.cos(a), r.uniform(3, 13, n), 7.5 * np.sin(a)], -1); b = fall(S, e, np.stack([7 * np.cos(a), r.uniform(1, 6, n), 7 * np.sin(a)], -1), .7 + r.uniform(0, .25, n), floor=lambda x, z: G_.ground(x, z) + .2, gone=5.5, clear=lambda x, y, z: (np.abs(x + O[0] - snow.mid(z + O[2])) < 9) & (y < 9)); [S.put(P[f'bit{k % 2}'], b + k, scale=r.uniform(.5, 1.1)) for k in range(n)]
    hips = [np.array([s * .50, 1.75, f]) for f in (1.05, -1.25) for s in (1, -1)] # legs of the model: fore and hind
    for k, (t0, lane, pace, size, src) in enumerate(((1.0, 0., 27., 1.55, (0, 0)), (1.7, 11., 25., 1.25, (3, -5)), (2.5, -11., 26., 1.35, (2, 4)), (3.6, 5., 24., 1.1, (4, 0)), (4.7, -6., 25., 1.45, (0, -3)))):
        out = M + [3. + src[0], 1.5, 4 + src[1]]; pos, end = G_.roller([], 2.2 * size, lane, t0, out, 3548. + 4 * k, pace, 3776., 11.2, 'TRAMPLED!', fly=.9, roll=False, hop=.55, weave=2.2, wide=5.4 * size, r=1.9 * size, high=3.6 * size, scale=size, light=1.2, puffs_=True, arc=7., rush=5., lift=.15, drain=.12); i = len(S.pos) - 1; B, Q = S.pos[i][:, :3], S.turn[i]; Q = Q / np.linalg.norm(Q, axis=1, keepdims=True); sc = S.pos[i][:, 3]; gait = t * 11 + k; body = qmul(Q, quat((1, 0, 0), 5 * np.sin(gait))); first = S.bones(B, sc, body, light=1.25)
        for j, hip in enumerate(hips): ph = (0, .9, math.pi, math.pi + .9)[j]; w = qmul(body, quat((1, 0, 0), 34 * np.sin(gait + ph))); p = B + qrot(body, np.tile(hip * size, (S.n, 1))) - qrot(w, np.tile(hip * size, (S.n, 1))); S.bones(p, sc, w, home=B, light=1.25)
        def limbs(v, first=first, size=size): u = v / size; j = np.where(u[:, 2] > -.1, 0, 2) + np.where(u[:, 0] > 0, 0, 1); leg = (np.abs(u[:, 2] - np.where(u[:, 2] > -.1, 1.05, -1.25)) < .75) * (1 - smooth(1.2, 1.9, u[:, 1])) * (u[:, 2] < 1.9); return first + 0 * j, first + 1 + j, leg
        S.put(P['beast'], first, scale=size, second=limbs)
        for u in np.arange(t0 + 1.2, min(end, 10.5), .55): i_ = int(u * S.fps); soft.add(pos[i_] + [0, .8, -1.5], (0, 1.5, -2), u, 1.1, 1.6, 5.5, 1.2, 0, 0, .10, (.86, .94, 1.), .65)
    G_.struck(tint=BLUE); G_.danger.report(); return O, T, G_, TR, ST
_c = json.load(open(f'{ROOT}/Assets/Alpspace/{NAME}/centre.json')); vcentre = lambda z: np.interp(z, _c[0], _c[1])
MORE = {'C': (tower_act, 'TIMBER!', 'The last tower of the icefall comes down'), 'D': (river_act, 'THE RIVER WAKES!', 'For a moment the frozen fall lets go'), 'E': (herd_act, 'IT WAKES!', 'The herd runs once more')}
DONE = {k: v[0]() for k, v in MORE.items()}
if 'near' in ARG:
    light((.75, .85, 1.), (.06, .16, .36), 1.6, strength=.9); C = TOP + [0, -8, 0]
    studio(NAME, trigger, S, soft, IM, [('t', (5.5, 4., -9), (0, 3.4, 0), 0, 55), ('t', (-4.5, 3, -7.5), (0, 3.6, 0), .3, 55), ('s', C + [-9, -7, -24], C, 3.0, 55), ('sc', C + [14, 4, -34], C, 3.4, 60), ('sc', C + [16, -12, -44], C + [0, -14, 0], SNAP + 1.0, 65), ('sc', C + [16, -22, -44], C + [0, -28, 0], SNAP + 2.6, 65)])
if 'near' in ARG:
    studio(NAME + 'B', T2, CC, B_.soft, IM, [('t', (6, 5, -11), (0, 4, 0), 0, 55), ('t', (6, 5, -11), (0, 4, 0), .6, 55), ('sc', B_.on(O2[0], D + 1376, 7), B_.on(O2[0], D + 1410, 2), 4.0, 75), ('sc', B_.on(O2[0], D + 1400, 7), B_.on(O2[0], D + 1440, 2), 5.6, 75)])
if 'look' in ARG:
    light((.75, .85, 1.), (.06, .16, .36), 1.3, strength=.9); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid, dict(Terrain=(.30, .52, .72), Rocks=(.02, .10, .20), Solid=(.02, .10, .20)), span=(-240, 300)); R.pics((-1.4, .5, 1.5, 2.2, 2.9, 3.6, 4.6, 5.4, 6.4), 'abyss_ride.jpg'); R = Ride(NAME, O2, T2, STAND2, YAW2, CC, B_.soft, IM, snow.mid, dict(Terrain=(.30, .52, .72), Rocks=(.02, .10, .20), Solid=(.02, .10, .20)), z0=TRIG2[1]); R.pics((-1.2, .5, 1.5, 2.5, 3.6, 4.6), 'thorns_ride.jpg')
if 'more' in ARG: # the three acts of the long mountain, from a rider's eye
    empty = lambda: [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(('wTerrain', 'wSolid', 'wProps', 'wRocks', 'wTrees'))]
    for k, times in (('C', (-1.2, .5, 1.4, 2.2, 2.9, 3.6, 4.6, 5.6, 7.)), ('D', (-1.2, .5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.6)), ('E', (-1.2, .6, 1.6, 2.6, 3.6, 4.8, 6., 7.2, 8.4))):
        empty(); o_, t_, g_, tr_, st_ = DONE[k]; light((1., .95, .85), (.25, .40, .62), 1.8, strength=.9) if k == 'C' else light((.75, .85, 1.), (.12, .24, .42), 1.5, strength=.9)
        R = Ride(NAME, o_, t_, st_, 0., g_.S, g_.soft, IM, snow.mid, dict(Terrain=(.62, .74, .86), Rocks=(.10, .16, .24), Solid=(.16, .34, .50)), z0=tr_[1], speed=26.); R.pics(times, f'more{k}_ride.jpg', size=(800, 500))
        if k == 'D': m = lambda z, u, up: np.array([snow.mid(z) + u, float(snow(snow.mid(z) + u, z)) + up, z]) - o_; strip([R.from_(m(3176, 14, 5), m(3252, -20, 14), q_, OUT + f'_fall{i}.jpg', fov=75) for i, q_ in enumerate((1.5, 2.6, 3.4, 4.4, 5.5, 7.))], OUT + 'moreD_fall.jpg', 3)
        if k == 'C': m = lambda z, u, up: np.array([snow.mid(z) + u, float(snow(snow.mid(z) + u, z)) + up, z]) - o_; strip([R.from_(m(1486, -4, 4), m(1520, 20, 14), q_, OUT + f'_tow{i}.jpg', fov=75) for i, q_ in enumerate((-.5, 1.2, 2., 2.5, 2.9, 3.4))], OUT + 'moreC_tower.jpg', 3)
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='CRYSTAL FALL!', sub='You woke the singing crystal')
save(NAME, O2, T2, CC, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='CRYSTAL THORNS!', sub='You opened the crystal flower', radius=9)
for k, (o_, t_, g_, tr_, st_) in DONE.items(): save(NAME, o_, t_, g_.S, g_.soft, g_.danger, k, ring=[float(tr_[0]), float(snow(*tr_)), float(tr_[1])], at=list(map(float, st_)), yaw=0., word=MORE[k][1], sub=MORE[k][2], radius=9)
