"""Village. Late: blow the giant alphorn and the left wall of the landing comes down after you, piece by piece: a crack runs ahead, slabs slide, a wall of snow rolls over the left half of the run. Early: open the gate of the cheese rack and eight wheels of cheese bound down the run. blender -b --factory-startup --python tools/act_village.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act_lib
for q in sys.argv: # --root=<folder>: a mountain that is not in Assets yet
    if q.startswith('--root='): act_lib.ROOT = os.path.abspath(q[7:]); act_lib.OUT = act_lib.ROOT + '/output/acts/'
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Village'; begin(); snow = Snow(NAME)
MORE = 2400 # the last wall and its landing lie so much further down since the run became longer
O = np.array([-76., float(snow(-76., 2362. + MORE)), 2362. + MORE]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-9., 2076. + MORE]); STAND = np.array([-28., float(snow(-28., 2078 + MORE)), 2078 + MORE]); YAW = -28.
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
def billow(seed): # snow that boils: a heap of broken lumps, no two alike
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.); c = r.normal(size=(14, 3)); c /= np.linalg.norm(c, axis=1)[:, None]; w = r.uniform(.34, .74, 14); from mathutils import noise
    for v in bm.verts: n = np.array(v.co); d = np.linalg.norm(c - n, axis=1); v.co *= .74 + .34 * float(np.max(np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * w)) + .30 * noise.fractal(Vector(n * 1.5 + 7 * seed), .9, 2., 5) - .16 * abs(noise.noise(Vector(n * 3.1 - 5 * seed)))
    o = obj(f'billow{seed}', bm, WHITE); return modify(o, 'DECIMATE', ratio=.26)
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
# --- the cheese rack: rails on trestles, an arch with a gate, a cowbell, and wheels as tall as three riders ---
RIND = paint('rind', lambda n: n.mix(n.mix(n.ramp(n.noise(2.2, 6.), (.3, (.80, .40, .035)), (.7, (1., .62, .10))), (1., .86, .42), n.math('MULTIPLY', n.edge(.12), .8)), (.50, .20, .015), n.ramp(n.node('TexVoronoi', 0, None, Vector=n.at(), Scale=1.15), (.24, 1.), (.29, 0.))))
WAX = paint('wax', lambda n: n.mix(n.ramp(n.noise(2.5), (.3, (.46, .012, .012)), (.7, (.78, .040, .030))), (1., .50, .30), n.math('MULTIPLY', n.edge(.10), .8))); CUT = paint('cut', lambda n: n.mix(n.ramp(n.noise(2.), (.3, (.95, .66, .20)), (.7, (1., .82, .38))), (.62, .30, .04), n.ramp(n.node('TexVoronoi', 0, None, Vector=n.at(), Scale=1.6), (.22, 1.), (.27, 0.))))
CR = 2.3 # how tall a wheel is, from its middle
def wheel(): # its axle is x
    a = obj('w', lathe([(CR * .93, -.72), (CR, -.52), (CR, .52), (CR * .93, .72)], 26, False), WAX); b = [shift(obj('s', lathe([(CR * .93, .70), (CR * .80, .80), (CR * .30, .72), (0, .70)], 26, False), RIND), (0, 0, 0), None if s_ > 0 else Rx(180)) for s_ in (1, -1)]
    b.append(obj('l', lathe([(.62, .735), (.62, .775), (0, .79)], 12, False), GOLD)); b.append(shift(edelweiss((0, 0, 0), (0, 0, 1), .56), (0, 0, .76))); return shift(join('wheel', [a] + b), (0, 0, 0), Ry(90))
def wedge(): q = np.radians(np.linspace(-34, 34, 6)); return shift(flat(obj('wedge', plate([(0, 0)] + [(CR * math.sin(a), CR * math.cos(a)) for a in q], 1.4, .05), CUT), 30), (0, 0, -CR * .6))
def rack():
    parts = []; rail = lambda y: 3.75 - .20 * y
    for s_ in (1, -1):
        parts.append(flat(obj('rail', tube([(s_ * .95, y, rail(y)) for y in (-7.4, -2, 3.4, 5.6)], [.24, .26, .26, .22], 7), HONEY), 30))
        for y in (-6.4, -1.4, 3.4): parts.append(flat(obj('leg', tube([(s_ * 1.75, y, -1.4), (s_ * .95, y, rail(y))], [.26, .20], 6), DARK), 30))
        parts.append(flat(obj('brace', tube([(s_ * 1.6, -6.3, .6), (s_ * 1.1, -1.5, rail(-1.5) - .5)], .13, 5), DARK), 30)); parts.append(flat(obj('post', tube([(s_ * 2.35, 4.6, -1.4), (s_ * 2.25, 4.6, 4), (s_ * 2.15, 4.6, 8.6)], [.34, .28, .30], 7), DARK), 30)); parts.append(shift(obj('ball', lathe([(0, -.05), (.32, .02), (.40, .32), (.27, .60), (.09, .80), (0, 1.05)], 10, False), RED), (s_ * 2.15, 4.6, 8.55)))
        for h in (1.6, 7.3): parts.append(shift(obj('b', lathe([(.27, -.17), (.37, -.12), (.37, .12), (.27, .17)], 9, False), GOLD), (s_ * 2.22, 4.6, h)))
    for y in (-6.4, -1.4, 3.4): parts.append(flat(obj('tie', tube([(-1.35, y, rail(y) - .42), (1.35, y, rail(y) - .42)], .19, 6), DARK), 30))
    parts.append(flat(obj('beam', tube([(-3., 4.6, 7.75), (0, 4.6, 8.1), (3., 4.6, 7.75)], [.25, .30, .25], 7), DARK), 30)); q = np.radians(np.linspace(20, 160, 13)); parts.append(shift(flat(obj('sign', plate([(2.5 * math.cos(a), 2.5 * math.sin(a) - .95) for a in q], .34, .06), CUT), 30), (0, 4.55, 8.35))); parts.append(shift(flat(obj('rim', tube([(2.55 * math.cos(a), 0, 2.55 * math.sin(a) - .95) for a in q], .17, 6), WAX), 30), (0, 4.55, 8.35)))
    m = obj('drift', lathe([(6.2, -.9), (5., -.1), (3.4, .22), (1.6, .42), (0, .5)], 20), WHITE); [setattr(v, 'co', Vector((v.co.x * .72, v.co.y * 1.25 - 1., v.co.z * (1 + .4 * math.sin(v.co.x) * math.cos(v.co.y))))) for v in m.data.vertices]; parts.append(m); return join('rack', parts)
def gate(): # turns round its hinge: x along the bar
    parts = [obj('bar', tube([(-.5, 0, 0), (4.7, 0, 0)], .17, 8), PETAL)] + [obj('s', tube([(x, 0, 0), (x + .5, 0, 0)], .185, 8), RED) for x in (.1, 1.1, 2.1, 3.1, 4.1)]; parts.append(shift(obj('w', lathe([(0, -.36), (.36, -.30), (.42, 0), (.36, .30), (0, .36)], 10, False), GOLD), (-.6, 0, 0), Ry(90))); return join('gate', parts)
def cow(): return join('cow', [obj('bell', lathe([(0, 0), (.30, -.06), (.44, -.35), (.60, -1.15), (.68, -1.25), (.56, -1.22), (.30, -.3)], 12, False), GOLD), obj('strap', tube([(0, 0, -.05), (0, 0, .55)], .10, 6), RED), obj('cl', lathe([(0, -1.42), (.15, -1.32), (.05, -.9), (0, -.4)], 7, False), DARK)])
# --- the mill: a sack hoist with a lever. the alm: a ringer's post. the quarry: a plunger box; and what they send down the run ---
CLOTH = paint('cloth', lambda n: n.mix(n.ramp(n.noise(5., 6.), (.3, (.62, .52, .36)), (.7, (.86, .77, .60))), (.98, .96, .90), n.math('MULTIPLY', n.edge(.12), .8)))
STONE = paint('stone', lambda n: n.mix(n.ramp(n.noise(1.1, 9., .7, None, .8), (.3, (.56, .54, .52)), (.5, (.80, .78, .74)), (.7, (.93, .91, .87))), (.99, .98, .95), n.math('MULTIPLY', n.edge(.10), .8)))
def sack(): # stands on its bottom, tied with a red cord
    a = obj('b', lathe([(0, -1.5), (.78, -1.48), (1.08, -1.15), (1.16, -.4), (1.10, .4), (.84, 1.02), (.34, 1.34), (.26, 1.46), (.42, 1.74), (.50, 1.98), (.30, 1.90), (0, 1.80)], 18, False), CLOTH); bm = bmesh.new(); bm.from_mesh(a.data)
    for v in bm.verts: q = math.atan2(v.co.y, v.co.x); k = 1 + .07 * math.cos(4 * q) + .05 * math.sin(3 * q + v.co.z * 2); v.co.x *= k; v.co.y *= k * .86
    bm.to_mesh(a.data); bm.free(); return join('sack', [a, obj('c', tube([(.29 * math.cos(q), .26 * math.sin(q), 1.44) for q in np.linspace(0, 2 * math.pi, 15)], .075, 6, False), RED), shift(edelweiss((0, 0, 0), (0, -1, 0), .55), (0, -.98, -.25))])
def ball(): # a snowball that has rolled down half a mountain: lumps in its skin, larch twigs and a torn red ribbon rolled in
    from mathutils import noise; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.9)
    for v in bm.verts: n = v.co.normalized(); v.co *= 1 + .10 * noise.fractal(n * 2.1 + Vector((3, 1, 7)), .9, 2., 4) + .05 * abs(noise.noise(n * 5.))
    parts = [modify(obj('b', bm, WHITE), 'DECIMATE', ratio=.30)]; r = np.random.default_rng(8)
    for k in range(9): d = Vector(r.normal(size=3)).normalized(); e = d.cross(Vector((.3, .5, .8))).normalized(); parts.append(obj('t', tube([d * 1.80 - e * .55, d * 2.02, d * 1.98 + e * .60], [.085, .06, .03], 5, False), DARK if k % 3 else HONEY))
    a = np.linspace(.2, 2.5, 9); parts.append(obj('r', tube([(1.99 * math.cos(q), .35 * math.sin(q * 3), 1.99 * math.sin(q)) for q in a], [.05, .13, .13, .13, .13, .13, .13, .13, .04], 5, False), RED)); return join('ball', parts)
def lump(): return obj('lump', chunk((1.6, 1.4, 1.1), 5, .34, 16), WHITE)
def block(seed): # as the wedges left it: sawn sides, broken corners, a row of half drill holes
    r = np.random.default_rng(seed); o = obj(f'block{seed}', box((2.7, 1.9, 1.8), (0, 0, 0), .16, 1), STONE); [setattr(v, 'co', Vector((v.co.x + r.uniform(-.13, .13), v.co.y + r.uniform(-.13, .13), v.co.z + r.uniform(-.13, .13)))) for v in o.data.vertices]; q = [o]
    for x in np.linspace(-1.05, 1.05, 6): q.append(obj('h', tube([(x, -.985, -.05), (x, -.985, .80)], .07, 6), DARK))
    return flat(join(f'block{seed}', q), 30)
def hoist(): # a post with an arm, a wheel for the rope, a drift at its foot
    parts = [flat(obj('post', tube([(0, 0, -1.4), (.05, 0, 3), (.10, 0, 7.2)], [.42, .34, .32], 7, True, 1., (0, 1, 0)), DARK), 30), flat(obj('arm', tube([(-1.2, 0, 6.6), (3.6, 0, 6.9)], [.26, .22], 7), DARK), 30), flat(obj('brace', tube([(.1, 0, 4.4), (2.3, 0, 6.7)], .17, 6), HONEY), 30), shift(obj('ball', lathe([(0, -.05), (.36, .02), (.44, .3), (.30, .6), (0, .72)], 12, False), GOLD), (0, 0, 7.2))]
    for h in (1.7, 5.6): parts.append(shift(obj('b', lathe([(.34, -.17), (.44, -.12), (.44, .12), (.34, .17)], 9, False), GOLD), (.03, 0, h)))
    parts.append(shift(obj('w', lathe([(0, -.16), (.62, -.16), (.50, 0), (.62, .16), (0, .16)], 16, False), RED), (3.2, 0, 6.35), Rx(90))); parts.append(flat(obj('box', box((1.0, .9, 1.5), (0, -.1, 1.1), .07, 1), HONEY), 30))
    m = obj('drift', lathe([(4.0, -.7), (3.1, -.02), (2., .26), (.9, .42), (0, .5)], 18), WHITE); [setattr(v, 'co', Vector((v.co.x, v.co.y, v.co.z * (1 + .4 * math.sin(v.co.x * 1.3))))) for v in m.data.vertices]; parts.append(m); return join('hoist', parts)
def lever(): return join('lever', [flat(obj('a', tube([(0, 0, 0), (0, 0, 2.5)], [.13, .10], 7), DARK), 30), shift(obj('k', lathe([(0, -.36), (.30, -.24), (.38, 0), (.30, .24), (0, .36)], 12, False), RED), (0, 0, 2.6))])
def rope(): return obj('rope', tube([(0, 0, 0), (0, 0, 1)], .07, 5), CANE)
def ringer(): # two carved posts with a little roof: a brass bell hangs between them
    parts = []
    for s_ in (1, -1): parts.append(flat(obj('p', tube([(s_ * 2.1, 0, -1.4), (s_ * 1.95, 0, 3), (s_ * 1.8, 0, 7.3)], [.36, .30, .30], 7), DARK), 30)); parts.append(flat(obj('r', plate([(-.1, -.12), (3.1, -1.75), (3.1, -1.45), (-.1, .18)], 2.6, .04), HONEY), 30)); (s_ < 0) and shift(parts[-1], (0, 0, 0), Rz(180)); shift(parts[-1], (0, 0, 9.2)); [parts.append(shift(obj('b', lathe([(.29, -.17), (.39, -.12), (.39, .12), (.29, .17)], 9, False), GOLD), (s_ * 1.95, 0, h))) for h in (1.8, 6.2)]
    parts.append(flat(obj('beam', tube([(-2.4, 0, 7.1), (0, 0, 7.4), (2.4, 0, 7.1)], .27, 7), DARK), 30)); parts.append(shift(edelweiss((0, 0, 0), (0, -1, 0), .75), (0, -.30, 7.45)))
    m = obj('drift', lathe([(4.6, -.8), (3.6, -.02), (2.3, .26), (1., .42), (0, .5)], 18), WHITE); parts.append(m); return join('ringer', parts)
def charge(): # the box the quarrymen press: as tall as a rider, brass at its corners, a drum of cable beside it
    parts = [flat(obj('b', box((2.6, 2.0, 2.3), (0, 0, 1.2), .10, 2), RED), 30)] + [obj('c', box((.34, .34, 2.4), (x, y, 1.2), .05, 1), GOLD) for x in (-1.25, 1.25) for y in (-.95, .95)]; parts.append(shift(obj('col', lathe([(.46, 0), (.40, .30), (.26, .36), (0, .36)], 12, False), GOLD), (0, 0, 2.35)))
    for h in (-.75, .75): parts.append(shift(obj('rim', lathe([(0, -.08), (1.15, -.08), (1.15, .08), (0, .08)], 16, False), HONEY), (3.1, h, 1.0), Rx(90)))
    parts.append(shift(obj('wire', lathe([(.80, -.68), (.84, 0), (.80, .68)], 14, False), CANE), (3.1, 0, 1.0), Rx(90))); parts.append(shift(edelweiss((0, 0, 0), (0, -1, 0), .8), (0, -1.04, 1.25))); m = obj('drift', lathe([(5.0, -.8), (3.9, -.04), (2.6, .22), (1.1, .34), (0, .4)], 18), WHITE); parts.append(m); return join('charge', parts)
def handle(): return join('handle', [obj('s', tube([(0, 0, -1.8), (0, 0, 1.5)], .12, 8), GOLD), flat(obj('t', tube([(-1.15, 0, 1.5), (0, 0, 1.58), (1.15, 0, 1.5)], [.20, .17, .20], 8), DARK), 30)])
P = dict(sack=sack(), ball=ball(), lump=lump(), **{f'block{k}': block(k) for k in range(3)}, hoist=hoist(), lever=lever(), rope=rope(), ringer=ringer(), charge=charge(), handle=handle(), horn=horn(), cradle=cradle(), ring=ring_(), crack=crack(), fir=fir(), **{f'billow{k}': billow(k) for k in range(3)}, **{f'slab{k}': slab(k) for k in range(3)}, wheel=wheel(), wedge=wedge(), rack=rack(), gate=gate(), cow=cow()); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(horn=.62, cradle=.55, ring=.5, crack=2.2, fir=.35, billow0=1.3, billow1=1.3, billow2=1.3, slab0=2.6, slab1=2.6, slab2=2.6, wheel=1.1, wedge=1.0, rack=.5, gate=.5, cow=.6, sack=1.2, ball=1.1, lump=1., block0=1., block1=1., block2=1., hoist=.5, lever=.6, rope=.4, ringer=.5, charge=.8, handle=.6), ao=.6, reach=.9)

# --- the horn: rears up as somebody blows it, trembles, settles ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); T.put(P['cradle'], T.bones(one((0, 0, 0)))); up = smooth(0, .25, t) * (1 - smooth(1.7, 3.4, t)); T.put(P['horn'], T.bones(one((0, 3.55, 0)), 1 + .05 * up * np.sin(t * 11), quat((1, 0, 0), 17 * up + 2.2 * np.sin(t * 5) * np.exp(-t * .5)))); trigger = T

S = Show(13., 20); t = S.t; soft = Soft(); soft.many, soft.give, soft.near = 58, .72, 9.; r = np.random.default_rng(5); gone = 1 - smooth(11.2, 12.6, t); danger = Danger(NAME, O, TRIG, snow); SAY = 'BURIED!'
START = -212.; zone = lambda f: START + 176. * f; behind = lambda z: z + O[2] - TRIG[1] # the avalanche follows who set it off down the hill: how far below the ring it is says when it comes
crack_at = lambda z: .08 + behind(z) / 260; go_at = lambda z: .20 + behind(z) / 88
# --- rings of golden sound fly to the wall ---
A = STAND + np.array([1.8, 3.4, -3.4]) - O; B = np.array([-22., 0, -190.]); B[1] = float(ground(B[0], B[2])) + 6
for k in range(4): a = np.clip((t - .02 - .22 * k) / 1.1, 0, 1); p = A + (B - A) * a[:, None] + np.stack([0 * a, 9 * np.sin(a * math.pi), 0 * a], -1); d = np.gradient(p, axis=0) + 1e-6 * (B - A); S.put(P['ring'], S.bones(p, (1.2 + 10.5 * a ** 1.2) * ((a > 0) & (a < 1)) * (1 - smooth(.72, 1., a)), look(np.where(np.linalg.norm(d, axis=1, keepdims=True) > 1e-4, d, B - A)), light=1.), turn=quat((1, 0, 0), 90))
# --- the crack runs along the wall, ahead of everybody ---
N_ = 14; zz = np.linspace(START - 8, -28, N_ + 1); xx = -24 + 3.5 * np.sin(np.arange(N_ + 1) * 1.9); lift = lambda x, z, h=.0: np.array([x, float(ground(x, z)) + h, z])
for k in range(N_): c = crack_at(zz[k]); soft.add(lift(float(xx[k]) + 3, zz[k], 1.5), (9, 17, 3), c, 2.1, 5, 21, 1.1, 5., 0, 0, (.93, .96, 1.), .94)
weld(S, P['crack'], [lift(a, b, .1) for a, b in zip(xx, zz)], 15., 8., ground, np.stack([smooth(crack_at(b), crack_at(b) + .15, t) * gone for b in zz]), over=.1, flip=True) # one cut from end to end
def down(x0, z0, t0, stop, v=44., acc=32., slant=.20): # down the wall and out over the run, until it has no way left
    a = np.maximum(t - t0, 0); s = np.where(a < v / acc, .5 * acc * a * a, v * a - v * v / (2 * acc)); L = stop - x0; s = L * (1 - np.exp(-(s / L) ** 1.8 * 1.55)); x = x0 + s; z = z0 + s * slant; return np.stack([x, ground(x, z), z], -1), np.gradient(s, t), s / L
# slabs: the sheet breaks into plates that ride down, tip and drown in the cloud
for k in range(18):
    z0 = zone(((k % 9) + .5 * (k // 9)) / 9) - 6; j = k // 9; p, v, s = down(-22 + j * 9 + r.uniform(-1, 1), z0, go_at(z0) - .15 * j, r.uniform(46, 58)); slope = -np.degrees(np.arctan2(ground(p[:, 0] + 3, p[:, 2]) - ground(p[:, 0] - 3, p[:, 2]), 6)); wob = smooth(.03, .5, s); fallen = np.degrees(np.arctan2(ground(p[:, 0], p[:, 2] - 3) - ground(p[:, 0], p[:, 2] + 3), 6)); q = qmul(qmul(quat((1, 0, 0), fallen), quat((0, 0, 1), -slope + wob * r.uniform(-16, 16))), qmul(quat((1, 0, 0), wob * r.uniform(-20, 20)), quat((0, 1, 0), r.uniform(-14, 14) + 40 * wob * r.uniform(-1, 1)))); p[:, 1] += .35 + 1.3 * wob
    c = crack_at(z0); S.put(P[f'slab{k % 3}'], S.bones(p, smooth(c, c + .2, t) * (1 - .74 * smooth(.25, .80, s)) * gone, q), scale=(8.5, 8.5, 7.), turn=quat((1, 0, 0), 90), glow=-1.)
snowy_ = (.93, .96, 1.)
# the wall of snow: billows that boil and roll over each other, and get in the way
F = 18 # lumps in front, no taller than two riders; ten more behind close the gaps
for k in range(28):
    back = k >= F; z0 = zone((k + .5) / F) - 14 + r.uniform(-2, 2) if not back else zone((k - F + .7) / (28 - F)) - 14; go = go_at(z0) + (.55 if back else 0); p, v, s = down(-18 + r.uniform(-3, 3), z0, go, r.uniform(43, 51) if back else r.uniform(48, 57)); size = r.uniform(3.7, 4.7) * (1.30 if back else 1.); rest = float(t[np.argmax(s > .97)]); g = smooth(0, .20, s) ** .7 * (1 + .10 * np.sin(t * 5 + k)) * (1 - .55 * smooth(rest + 2., rest + 4., t)) * gone; feet = p.copy(); p[:, 1] += size * g * (.52 + .20 * np.sin(np.pi * np.clip(s, 0, 1))) - size * .45 * smooth(rest + 2., rest + 4., t); turn = np.cumsum(v) / S.fps / size * 38; S.put(P[f'billow{k % 3}'], S.bones(p, g, qmul(quat((0, 0, 1), -turn), quat(r.normal(size=3), r.uniform(0, 360)))), scale=size * np.array([1.05, .92, 1.2]), glow=-2.)
    if not back: # it throws powder and broken slabs ahead of its edge
        for q in (.10, .28, .50, .72, .9): i = int(np.argmax(s > q)); soft.add(feet[i] + np.array([size * .9, size * .75, r.uniform(-4, 4)]), (13 + 9 * (1 - q), r.uniform(7, 11), r.uniform(1, 5)), t[i], r.uniform(1.4, 2.1), 4.2, r.uniform(11, 16), 1.3, 7., 0, 0, snowy_, .92)
        for q, up in ((.16, 1.30), (.34, 1.25), (.52, 1.2), (.70, 1.1), (.20, .22), (.46, .22)): i = int(np.argmax(s > q)); vx = float(np.gradient(feet[:, 0], t)[i]); soft.add(feet[i] + np.array([size * (.25 if up > 1 else 1.), size * up, r.uniform(-3, 3)]), (vx * .92, r.uniform(1, 4) if up > 1 else 1.5, r.uniform(-2, 2)), t[i], .75, size * .8, size * r.uniform(1.5, 1.9), .35, 2., .0, 0, snowy_, .85) # powder goes along on its crest and at its foot, so that nothing ends in a line
        for q in range(2): i = int(np.argmax(s > .10 + .3 * q)); pp, vv, ss = down(-18 + r.uniform(4, 8), z0 + r.uniform(-6, 6), go - .10 + .12 * q, r.uniform(44, 52)); hop = np.abs(np.sin(ss * math.pi * (3 + q))) * (1 - ss) * 5.5; pp[:, 1] += .5 + hop; S.put(P[f'slab{(k + q) % 3}'], S.bones(pp, smooth(0, .08, ss) * gone, quat(r.normal(size=3), 620 * ss + 90 * k)), scale=r.uniform(1.5, 3.0) * np.array([1., 1., 2.6]), glow=-1.)
    if not back:
        t0 = float(t[np.argmax(p[:, 0] > 14)]); danger.add(t, p, size * .92, max(t0, crack_at(z0) + 1.2), rest + 2.6, SAY, crack_at(z0), high=size * .8, push=(6.5, -3.), deep=1.1, drain=.12); a0, a1 = 18., float(p[-1, 0]) + size * .8
        if k % 2 == 0: zc = float(p[np.argmax(s > .7), 2]) + 4; soft.lay('track', ((a0 + a1) / 2, zc), a1 - a0, crack_at(z0) + .1, go + 1.9, ground, wide=14.5, yaw=90, tint=(1., .16, .0), alpha=.92, n=8)
        for q in range(2): soft.add(feet[int(np.argmax(s > .93))] + np.array([size * (.5 + .5 * q), 1.5 + 2 * q, r.uniform(-5, 5)]), (5 + 3 * q, 3.5, 2), rest - .3 + .25 * q, r.uniform(2.6, 3.4), 6, r.uniform(12, 15), 1.5, 1., 0, 0, snowy_, .90)
        for q in range(2): soft.add(p[-1] * [1, 0, 1] + [0, float(feet[-1][1]) + (.3, 1.05)[q] * size * .8, 0] + r.uniform(-1, 1, 3) * [size * .8, 0, size * .8], (r.uniform(-.6, 1.4), .5, r.uniform(-.6, .6)), rest - .1 + .3 * q, r.uniform(3.4, 4.6), size * 1.1, size * r.uniform(1.6, 2.1), .4, 0, 0, 0, snowy_, .62) # and it goes on smoking where it lies
        burst(soft, p[np.argmax(s > .93)] + np.array([size * .7, 0, 0]), rest - .15, 2, 6, 17, 9, 9, 1.8)
for k in range(5): # firs it takes along
    z0 = zone((k + .5) / 5); p, v, s = down(-12 + r.uniform(-4, 6), z0, go_at(z0) + .5, r.uniform(58, 70)); p[:, 1] += 3.6 * np.sin(np.pi * np.clip(s, 0, 1)) + 3.4 * smooth(.02, .3, s); S.put(P['fir'], S.bones(p, smooth(.0, .4, t) * gone, qmul(quat((0, 1, 0), 40 * s * r.uniform(-1, 1)), quat((.25, 0, -1), 78 * smooth(.0, .22, s) + 150 * s * (k % 2)))), scale=r.uniform(.8, 1.2))
# the cloud over it: thrown forward and up, light behind it, glitter that hangs in the air
snowy_ = (.93, .96, 1.)
for k in range(16): z0 = zone(((k * 7) % 16 + .5) / 16); w = k % 2; soft.add(lift((8, 34)[w] + r.uniform(-4, 4), z0, 3), (r.uniform(12, 20), r.uniform(8, 13) + 2 * w, r.uniform(0, 5)), go_at(z0) + (1.0, 1.7)[w] + r.uniform(0, .3), r.uniform(2.8, 4.2), 9, r.uniform(20, 30), .8, .6, 0, 0, snowy_, .82)
for k in range(16): z0 = zone(k / 16); soft.add(lift(r.uniform(70, 96), z0, r.uniform(5, 14)), (r.uniform(-1, 1), -.9, r.uniform(-1, 1)), go_at(z0) + 2.2 + r.uniform(0, 1), r.uniform(2, 3.4), .34, .12, .3, .1, .03, 1., (1., .86, .55), 1., 3)
soft.add(A, (0, 0, 0), 0., 1.0, 5, 18, 1, 0, 0, 1., (1., .68, .25), .65, 3, 0); soft.lay('shock', (TRIG[0] - O[0], TRIG[1] - O[2] + 6), 17, 0., .8, ground, tint=(1., .72, .28)); danger.report()

# --- early on the run: the cheese ---
TRIG2 = np.array([20., 607.]); STAND2 = np.array([49., float(snow(49., 627.)), 627.]); YAW2 = -52.; O2 = np.array([-45., float(snow(-45., 720.)), 720.]); ground2 = lambda x, z: snow(np.asarray(x) + O2[0], np.asarray(z) + O2[2]) - O2[1]
T2 = Show(25, 10); tt = T2.t; one = lambda p: np.tile(np.array(p, float), (T2.n, 1)); T2.put(P['rack'], T2.bones(one((0, 0, 0)))); op = pop(tt, 0, .35, .25) * (1 - smooth(22.5, 23.5, tt)); T2.put(P['gate'], T2.bones(one((-2.3, 4.6, 5.0)) , 1., quat((0, 0, 1), 82 * op))); T2.put(P['cow'], T2.bones(one((0, 7.75, 4.6)), 1., quat((1, 0, 0), 38 * np.sin(tt * 9) * np.exp(-tt * .55) * smooth(0, .1, tt))))
for k in range(3): z_ = 2.0 - 4.55 * k; roll = 26 * np.maximum(tt - .16 * k, 0) ** 1.4; q = np.minimum(z_ + roll, 6.); T2.put(P['wheel'], T2.bones(np.stack([0 * tt, 3.75 - .20 * q + CR * .93, q], -1), np.where(z_ + roll < 6, 1., 0) + pop(tt, 20.5 + .5 * k, .6), quat((1, 0, 0), np.degrees(roll / CR) + 40 * k)))
trigger2 = T2
y_ = math.radians(YAW2); out = STAND2 + np.array([math.sin(y_) * 5.8, 2.6 + CR, math.cos(y_) * 5.8]) - O2 # where they leave the rails
B2 = Stage(NAME, O2, TRIG2, snow, 11.5, lit=(1., .36, .0)); C, soft2, danger2 = B2.S, B2.soft, B2.danger
# the first ones bound ahead of who opened the gate, the slow ones meet those who come after
for k, (lane, t0, pace) in enumerate(zip((-17, 15, -9, 6, 0, -12, 9, -3), (.08, .30, .52, 1.05, 1.7, 2.4, 3.1, 3.9), (27, 26, 24.5, 20, 19, 18.5, 18, 18.5))): B2.roller(P['wheel'], CR, lane, t0, out, 657 + 3 * (k % 3), pace, 842 - 5 * (k % 4), 9.6 + .12 * k, 'CHEESED!', puffs_=k % 2 == 0, shatter=[P['wedge']])
flash(soft2, out, .05, 22, (1., .75, .3), .5); burst(soft2, out - np.array([0, 3, 0]), .05, 5, 4, 13, 8, 8, 1.6); B2.struck(); danger2.report()
soft.keep = lambda p: 1.2 * float(np.clip((p[0] + 25) / 60, 0, 1)) # the powder at the avalanche's front edge stays, behind it one cloud does for two

# --- after the gorge: the mill runs wild and throws its flour down the valley ---
mid = lambda z: float(snow.mid(z)); spot = lambda x, z: np.array([x, float(snow(x, z)), z]); bump = lambda tt, a, b: smooth(a, a + .22, tt) * (1 - smooth(b, b + 1.2, tt)); still = lambda T_: (lambda p: np.tile(np.array(p, float), (T_.n, 1)))
MARK = json.load(open(f'{act_lib.ROOT}/Assets/Alpspace/{NAME}/course.json')); cx = lambda z: float(np.interp(z, [p[2] for p in MARK['line']], [p[0] for p in MARK['line']]))
TRIG3 = np.array([mid(2614.), 2614.]); STAND3 = spot(TRIG3[0] - 12.5, 2616.); YAW3 = -14.; O3 = spot(mid(2800.), 2800.); T3 = Show(25, 10); tt = T3.t; one = still(T3); T3.put(P['hoist'], T3.bones(one((0, 0, 0)))); T3.put(P['lever'], T3.bones(one((-.75, 1.5, -.1)), 1., quat((0, 0, 1), 38 - 82 * bump(tt, 0, 22)))); drop = bump(tt, .05, 21.5); T3.put(P['rope'], T3.bones(np.stack([3.2 + 0 * tt, 6.3 - 2.0 + 1.3 * drop, 0 * tt], -1), 2.0 - 1.3 * drop)); T3.put(P['sack'], T3.bones(np.stack([3.2 + .15 * np.sin(tt * 1.7), 2.5 + 1.3 * drop, 0 * tt], -1), .85, quat((0, 1, 0), 25 * np.sin(tt * .9))))
B3 = Stage(NAME, O3, TRIG3, snow, 11.5, seed=31, lit=(1., .36, .0)); C3, soft3, danger3 = B3.S, B3.soft, B3.danger; mill = spot(cx(2652.) - 43., 2652.) + [0, 13., 0] - O3; FLOUR = (1., .98, .93)
for k, ((z_, hit), aside) in enumerate(zip(FRONT(B3.follow(9, 158, 290, 32., .4), TRIG3[1], {0: (150, 4.6), 1: (184, 5.6)}), (-7, 7, 0, -10, 10, -3, 6, -8, 3))): B3.lob(P['sack'], mill + [2. * (k % 3), 0, 3], B3.line(z_, aside), z_, hit, 1.55 + .12 * (k % 4), 3.9, 1.25, 12., 'FLOURED!', 1.5, snow_=FLOUR, fire=(1., .86, .55), smoke=FLOUR, deep=.4, light=1.2)
for k in range(4): soft3.add(mill + [0, 2, 0], (2 - k, 5 + k, 4 + 2 * k), .1 + .9 * k, 2.2, 3, 9, .9, -.3, 0, 0, FLOUR, .8)
B3.struck(); danger3.report()

# --- the high alm: whoever rides under the great bell rings it, and at every toll the slopes let go of a snowball ---
TRIG4 = np.array([mid(2868.), 2868.]); STAND4 = spot(TRIG4[0] + 14.5, 2871.); YAW4 = 12.; O4 = spot(mid(3000.), 3000.); T4 = Show(25, 10); tt = T4.t; one = still(T4); T4.put(P['ringer'], T4.bones(one((0, 0, 0)))); T4.put(P['cow'], T4.bones(one((0, 7.0, 0)), 2.1, quat((1, 0, 0), 46 * np.sin(tt * 5.2) * np.exp(-tt * .33) * smooth(0, .12, tt))))
B4 = Stage(NAME, O4, TRIG4, snow, 11.5, seed=37, lit=(1., .36, .0)); C4, soft4, danger4 = B4.S, B4.soft, B4.danger; barns = [spot(cx(2890.) + u_, 2890.) + [0, 6., 0] - O4 for u_ in (-46., 46.)]
for k, (lane, t0, pace) in enumerate(zip((-13, 12, -5, 7, -10, 2, 13), (.15, .75, 1.35, 1.95, 2.55, 3.3, 4.05), (26, 25, 22, 20, 19, 18.5, 18.5))): B4.roller(P['ball'], 1.95, lane, t0, barns[k % 2], 2920 + 4 * (k % 3), pace, 3100 - 6 * (k % 4), 9.6 + .12 * k, 'SNOWBALLED!', puffs_=k % 2 == 0, shatter=[P['lump']], fly=1.0)
soft4.lay('shock', (TRIG4[0] - O4[0], TRIG4[1] - O4[2] + 6), 19, 0., .9, B4.ground, tint=(1., .72, .28)); danger4.report()

# --- the quarry: the plunger goes down, and the wall comes across ---
TRIG5 = np.array([mid(3588.), 3588.]); STAND5 = spot(TRIG5[0] - 15.5, 3590.); YAW5 = -10.; O5 = spot(mid(3730.), 3730.); T5 = Show(25, 10); tt = T5.t; one = still(T5); T5.put(P['charge'], T5.bones(one((0, 0, 0)))); T5.put(P['handle'], T5.bones(np.stack([0 * tt, 3.9 - 1.25 * bump(tt, 0, 22), 0 * tt], -1)))
B5 = Stage(NAME, O5, TRIG5, snow, 11.5, seed=41, lit=(1., .36, .0)); C5, soft5, danger5 = B5.S, B5.soft, B5.danger; DUST = (.96, .92, .85)
for k, ((z_, hit), aside) in enumerate(zip(FRONT(B5.follow(10, 60, 235, 28., .9), TRIG5[1], {0: (58, 1.9), 1: (92, 2.8)}), (5, -6, 9, -2, -10, 6, 0, 11, -8, 3))):
    s_ = 1 if k % 2 else -1; w_ = spot(cx(z_ - 6) + s_ * 47., z_ - 6) + [0, 9., 0] - O5; B5.lob(P[f'block{k % 3}'], w_, B5.line(z_, aside), z_, hit, 1.25 + .1 * (k % 3), 4.2, 1.15, 14., 'FLATTENED!', 1.6, snow_=DUST, fire=(1., .80, .50), smoke=DUST if k % 3 == 0 else None); burst(soft5, w_, hit - 1.3, 3, 3.5, 10, 6, 7, 1.7, DUST)
B5.struck(); danger5.report()
if 'near' in ARG:
    light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); studio(NAME, trigger, S, soft, IM, [('t', (4.5, 3.6, -13), (0, 3.6, 0), 0, 50), ('t', (-9, 3.5, -7), (0, 3.6, 0), .5, 50), ('t', (1.5, 3., -7.5), (0, 2.7, -2), 0, 45), ('sc', (75, 14, -50), (0, 8, 0), 2.6, 75), ('sc', (75, 14, -50), (0, 8, 0), 3.8, 75), ('sc', (75, 14, -50), (0, 8, 0), 5.2, 75)])
if 'look' in ARG:
    light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-2.4, -.7, .6, 1.7, 2.6, 3.5, 4.4, 5.3, 6.4), 'village_ride.jpg')
if 'cheese' in ARG:
    light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); studio(NAME + 'B', trigger2, C, soft2, IM, [('t', (9, 7, 17), (0, 4, 0), 0, 50), ('t', (-13, 5, 9), (0, 4, 0), 0, 50)]); R = Ride(NAME, O2, trigger2, STAND2, YAW2, C, soft2, IM, snow.mid, z0=TRIG2[1]); R.pics((-1.6, -.5, .5, 1.2, 2.2, 3.4, 4.6, 6., 7.6), 'cheese_ride.jpg')
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='AVALANCHE!', sub='You blew the giant horn', radius=11)
save(NAME, O2, trigger2, C, soft2, danger2, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='CHEESE ROLL!', sub='You opened the gate of the cheese rack', radius=11)
for b_, o_, T_, S_, F_, D_, R_, A_, Y_, W_, U_ in (('C', O3, T3, C3, soft3, danger3, TRIG3, STAND3, YAW3, 'FLOUR POWER!', 'You let the old mill run wild'), ('D', O4, T4, C4, soft4, danger4, TRIG4, STAND4, YAW4, 'DING DONG!', 'You rang the bell and woke the snow'), ('E', O5, T5, C5, soft5, danger5, TRIG5, STAND5, YAW5, 'FIRE IN THE HOLE!', 'You pressed the plunger')):
    if 'new' in ARG: light((1., .80, .52), (.45, .53, .80), 3.0, strength=.7); studio(NAME + b_, T_, S_, F_, IM, [('t', (6, 6, -14), (0, 3.5, 0), 0, 50), ('t', (-9, 4, -10), (0, 3.5, 0), 1., 50)]); q_ = Ride(NAME, o_, T_, A_, Y_, S_, F_, IM, snow.mid, z0=R_[1]); q_.pics((-1.6, -.5, .6, 1.6, 2.6, 3.8, 5., 6.4, 8.), 'new' + b_ + '.jpg'); [bpy.data.objects.remove(z) for z in list(bpy.data.objects) if z.type in ('LIGHT', 'MESH') and z.name not in P]
    save(NAME, o_, T_, S_, F_, D_, b_, ring=[R_[0], float(snow(*R_)), R_[1]], at=list(A_), yaw=Y_, word=W_, sub=U_, radius=11)
