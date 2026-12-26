"""Things of the hut's second round: old skis and the pictures of the seven mountains on the back wall, a cuckoo clock, a yeti on the sofa, the inside of
the fire's hood, snow at the door and on the sills. Everything belongs to cell Fine (tools/hub_fine.py). Used by hub_hut.py, hub_room.py, hub_yard.py."""
import math
import bpy
from mathutils.bvhtree import BVHTree
import hub_corner as K, hub_layout as L, hub_room as RM, hub_sheets as SH, hub_ware as W
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_corner import add, fine, FC, pol
from hub_room import put, I, E, H, pic, wallpic, flip, WHITE, RED, NAVY, YEL, BLK, S180
SNOW = (1.25, 1.3, 1.42); SEVEN = ('Village Run', 'Ember Bowl', 'Whiteout City', 'Runaway Express', 'Frozen Wave', 'Black Abyss', 'First Thaw')
def deck(ln, w, th, ski=False, n=20, nose=None):
    """Snowboard or ski lying flat along y, base down at z = 0: sidecut, round raised ends, a crown on top."""
    ts = [-1, -.985, -.95, -.90, -.83, -.74, -.62, -.42, -.18, .05, .28, .48, .64, .76, .85, .91, .955, .985, 1] if not ski else [-1, -.995, -.97, -.90, -.70, -.45, -.2, .05, .3, .52, .70, .80, .87, .92, .955, .98, .994, 1]
    nose = nose or (.075 if ski else .050); P = Part(); M_ = 6; l = 0; old = None
    for t in ts:
        a = abs(t); e = (.10 if t < 0 else .22) if ski else .20; hw = w / 2 * ((.80 if ski else .84) + (.20 if ski else .16) * min(1, a / (1 - e)) ** 2) * math.sqrt(max(.0009, 1 - (max(0, a - (1 - e)) / e) ** 2)); k = max(0, a - (.80 if ski else .74)) / (.20 if ski else .26); z = k * k * ln * (nose if t > 0 or not ski else .012); q = th * (1 if a < .97 else .7)
        P.v += [V(x, t * ln / 2, z + h) for x, h in ((-hw, 0), (hw, 0), (hw, q * .55), (hw * .82, q), (-hw * .82, q), (-hw, q * .55))]; y = t * ln / 2; l += 0 if old is None else math.hypot(y - old[0], z - old[1]); old = (y, z); P.uv0 = getattr(P, 'uv0', []) + [l]
    for i in range(len(ts) - 1):
        for j in range(M_): a, b = i * M_ + j, i * M_ + (j + 1) % M_; P.f.append([a, a + M_, b + M_, b]); o = (0, 3, 6, 6, 6, 9)[j]; g = (lambda q: (P.v[q].x + o, P.uv0[q // M_])) if j in (0, 2, 3, 4) else (lambda q: (P.v[q].z - P.v[q - q % M_].z + o, P.uv0[q // M_])); P.uv.append([g(q) for q in (a, a + M_, b + M_, b)])
    for i, s in ((0, 1), (len(ts) - 1, -1)): f = [i * M_ + j for j in range(M_)][::s]; P.f.append(f); P.uv.append([(P.v[q].x + 12, P.v[q].z) for q in f])
    return P
@fine
def oldskis(x, y, z):
    """A pair of ash skis from grandfather's time crossed on the wall, red once, with cable bindings; two bamboo poles behind them."""
    for s in (-1, 1):
        k = lambda P, d=0: P.rot('X', 90).rot('Z', 180).rot('Y', s * 27).mv(x, y + d, z); lay = .004 + .026 * (s > 0); b = deck(2.02, .088, .015, True, nose=.085)
        b.uv = [[(v, u) for u, v in q] for q in b.uv]; q = to(b, 'plank', 'window', s, ang=45, ld=1.1).tint(.92, .27, .21, a=.60); q.shade(lambda p: (lambda w: (1 + .55 * w, 1 + 1.7 * w, 1 + 1.5 * w))(clamp(1.4 * nz((p.x * 30, p.y * 3.2, s), 1) + .9 * clamp((abs(p.x) - .030) / .012) - .35))); put(k(q, lay))      # worn to the wood along the edges
        top = lambda P: k(P.mv(0, -.30, 0), lay); I(top(rbox(.078, .11, .004, .0015).mv(0, .02, .014)), s, 1.0, reg='metal'); I(top(rbox(.066, .20, .003, .001).mv(0, -.16, .014)), s + 3, .55, reg='iron', a=.5)
        I(top(tube(W.path([(-.040, .06, .016), (-.047, .02, .036), (-.034, .085, .040), (0, .105, .040), (.034, .085, .040), (.047, .02, .036), (.040, .06, .016)], 13), .0035, 5.0, (True, True))), s, 1.0, reg='metal')      # toe iron
        I(top(tube(W.path([(-.044, .03, .022), (-.050, -.10, .024), (-.040, -.235, .030), (0, -.268, .034), (.040, -.235, .030), (.050, -.10, .024), (.044, .03, .022)], 17), .0034, 5.0, (False, False))), s + 1, 1.0, reg='metal'); I(top(rbox(.020, .055, .014, .003).mv(0, .135, .016)), s, 1.0, reg='brass')
        put(top(to(sheet(lambda u, v: (.049 * math.cos(math.pi * u), .045 + .030 * (v - .5), .012 + .046 * math.sin(math.pi * u) ** .7), 9, 1, .0025), 'felt_red', 'window', s, ang=60).tint(.55, .8, .6)))      # leather strap
        p = lambda P: P.rot('Y', -s * 13).mv(x + s * .10, y - .016 + .010 * (s > 0), z - .05); put(p(to(tube([(0, 0, -.82), (0, 0, -.2), (0, 0, .45), (0, 0, .78)], .0105, 8.0), 'plank', 'window', s, ld=.8, ang=70).tint(1.5, 1.25, .75, a=.6)))
        for zz in (-.50, -.21, .09, .37, .62): put(p(to(lathe([(.0106, -.005), (.0128, 0), (.0106, .005)], 8.0).mv(0, 0, zz), 'plank', 'window', zz, ang=80).tint(.95, .75, .42)))
        put(p(to(lathe([(.0125, 0), (.0145, .02), (.0135, .11), (.017, .122), (.012, .132), (0, .134)], 9.0).mv(0, 0, .70), 'felt_red', 'window', s, ang=60).tint(.45, .7, .5))); I(p(lathe([(.009, 0), (.004, -.03), (0, -.055)][::-1], 7.0).mv(0, 0, -.82)), s, 1.0, reg='metal')
        put(p(to(tube([(.062 * math.cos(t), .012 * math.sin(t), -.735 + .010 * math.sin(t)) for t in [2 * math.pi * j / 16 for j in range(16)]], .0048, 5.0, closed=True, up=(0, 1, 0)), 'plank', 'window', s, ang=80).tint(1.2, .95, .55))); [put(p(to(tube([(-.06 * a, 0, -.735), (.06 * a, .004, -.728)], .0028, 4.0, (False, False), up=(0, 1, 0)), 'felt_red', 'window', a).tint(.4, .6, .45))) for a in (-1, 1)]
def pictures():
    """The ten mountains, each in a frame of its own (hub_tex.py tracks())."""
    # the night pictures hang right under the lamps
    at = ((-8.40, 2.27, .58), (-7.65, 1.97, .56), (-8.36, 1.94, .60), (-7.69, 1.64, .60), (-5.46, 2.00, .60), (-5.52, 1.67, .58), (-5.47, 1.34, .56), (-7.68, 2.30, .60), (-8.42, 1.61, .56), (-5.50, 2.33, .56)); TT = (.62, .40, .85, .55, .72, .45, .95, .50, .78, .60)
    for i, (x, z, w) in enumerate(at): framed(i, x, z, w, TT[i])
@fine
def framed(i, x, z, w, T):
    h = w * SH.R['track0']['h'] / SH.R['track0']['w']; roll = (-.5, .4, .3, -.6, .5, -.3, .4, .5, -.4, -.5)[i]; y = -14.562 + (.006, 0, .003, .008, 0, .005, .002, .004, .001, .006)[i]; k = lambda P: P.rot('Y', roll).rot('X', 1.6).mv(x, y, z); b = .034; W_, H_ = w / 2, h / 2
    q0 = K.quad([(W_, 0, -H_), (-W_, 0, -H_), (-W_, 0, H_), (W_, 0, H_)]); q = P3(q0.v, q0.f, q0.uv, sheet='HutProps', ang=5, ld=1.4); q.t = [[win(f'track{i}', *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))]]; q.c = [[(.5, .5, .5, .72)] * 4]; put(k(q))
    pr = [(0, -.012), (0, .004), (.004, .011), (.010, .013), (.021, .010), (.027, .016), (b - .003, .016), (b, .012), (b, -.018)]; c = [(W_, -H_), (-W_, -H_), (-W_, H_), (W_, H_)]; P = Part(); n = len(pr)      # moulding with a step, mitred corners
    for s in range(4):
        (x0, z0), (x1, z1) = c[s], c[(s + 1) % 4]; m = len(P.v); d = Vector((x1 - x0, z1 - z0)).normalized(); o = Vector((-d.y, d.x)); o = o if o.dot(Vector((x0 + x1, z0 + z1))) > 0 else -o; l = math.hypot(x1 - x0, z1 - z0); a = 0
        for j, (e, dy) in enumerate(pr): P.v += [V(x0 + (o.x - d.x) * e, dy, z0 + (o.y - d.y) * e), V(x1 + (o.x + d.x) * e, dy, z1 + (o.y + d.y) * e)]
        for j in range(n - 1): r = math.dist(pr[j], pr[j + 1]); P.f.append([m + 2 * j, m + 2 * j + 2, m + 2 * j + 3, m + 2 * j + 1]); P.uv.append([(-pr[j][0], a + s), (-pr[j + 1][0], a + r + s), (l + pr[j + 1][0], a + r + s), (l + pr[j][0], a + s)]); a += r
    f = P.f[2]; nn = (P.v[f[1]] - P.v[f[0]]).cross(P.v[f[2]] - P.v[f[0]])
    if nn.y < 0: P.f = [g[::-1] for g in P.f]; P.uv = [g[::-1] for g in P.uv]
    put(k(to(P, 'plank', 'window', ('fr', i), ang=35, ld=.9).tint(T * 1.05, T, T * .92, a=.6)))
@fine
def piclamp(x):
    """Brass picture lamp: a curved arm from the wall, a long shade that throws its light down the pictures."""
    y, z = L.PIC_LAMP; I(lathe([(.030, 0), (.032, .005), (.022, .012), (0, .014)], 14.0).rot('X', -90).mv(x, -14.572, z - .03), 1, 1.0, reg='brass'); I(tube(W.path([(x, -14.57, z - .03), (x, -14.46, z + .035), (x, y - .03, z + .050), (x, y, z + .026)], 9), .0075, 7.0, (False, False), up=(1, 0, 0)), 1, 1.0, reg='brass', ang=70)
    w = .17; pr = [(.034 * math.cos(math.radians(t)), .034 * math.sin(math.radians(t))) for t in range(-10, 191, 20)]; n = len(pr)
    for r, s, T in ((1.0, 1, None), (.93, -1, (1.0, .92, .76))):
        P = Part([V(x + sx * w, y + a * r, z + b * r) for sx in (-1, 1) for a, b in pr], [[j, n + j, n + j + 1, j + 1][::-s] for j in range(n - 1)]); P.uv = [[(.34 * (q // n), .011 * (q % n)) for q in f] for f in P.f]; put(W.metal(P, 1.0, 1, ang=80) if T is None else W.glaze(P, T, 1))
    for sx in (-1, 1): I(Part([V(x + sx * w, y + a, z + b) for a, b in pr], [list(range(n))[::sx]], [[(a, b) for a, b in pr][::sx]]), 2, 1.0, reg='brass')
    q = to(tube([(x - .12, y, z + .004), (x + .12, y, z + .004)], .011, 8.0), 'bulb', 'window', 3, ld=.4, ang=80); q.new = True; put(q, 'Bulbs', 'All')
@fine
def caselamp(z, y):
    """Brass strip under a board of the trophy cabinet: a channel with a lip to the room, a warm glass rod in it."""
    w = .74; pr = [(.017, .012), (.017, -.012), (.014, -.012), (.014, .008), (-.014, .008), (-.014, -.004), (-.017, -.004), (-.017, .012)]; n = len(pr); P = Part([V(sx * w, y + a, z + b) for sx in (-1, 1) for a, b in pr], [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)] + [list(range(n))[::-1], [n + j for j in range(n)]]); P.uv = [[(P.v[i].x, P.v[i].y + P.v[i].z) for i in f] for f in P.f]
    c = sum(((P.v[f[1]] - P.v[f[0]]).cross(P.v[f[2]] - P.v[f[0]]).dot(P.v[f[0]] - V(0, y, z)) for f in P.f[:1]), 0.0)
    if c < 0: P.f = [f[::-1] for f in P.f]; P.uv = [f[::-1] for f in P.uv]
    I(P, 1, 1.0, reg='brass', ang=30); q = to(tube([(-w + .02, y, z - .001), (w - .02, y, z - .001)], .0065, 8.0), 'bulb', 'window', 3, ld=.4, ang=80); q.new = True; put(q, 'Bulbs', 'All')
CK = (-4.78, -14.56, 1.98)      # cuckoo clock: middle of the dial on the wall; the bird, its door and the pendulum move (tools/hub_play.py)
def boxat(w, d, h, x, y, z, r=.003): return rbox(w, d, h, r).mv(x, y, z)
@fine
def clock():
    """Black Forest cuckoo clock: a small log house with a steep roof, carved leaves, a dial with bone hands, two weights like fir cones."""
    x, y, z = CK; WD = lambda P, T, s=1, **k: put(to(P.mv(x, y, z), 'plank', 'window', s, ang=k.get('ang', 40), ld=1.2).tint(T, T * .93, T * .85, a=.62)); w, h = .125, .15
    b = [(-w, -h), (w, -h), (w, .10), (0, .245), (-w, .10)]; door = [(-.030, .098), (.030, .098), (.030, .150), (0, .172), (-.030, .150)]
    P = Part([V(a, .10, c) for a, c in b] + [V(a, -.02, c) for a, c in b] + [V(a, .10, c) for a, c in door] + [V(a * .96, .035, c) for a, c in door], [[i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5] for i in range(5)]); P.f += [[10 + i, 10 + (i + 1) % 5, 15 + (i + 1) % 5, 15 + i] for i in range(5)] + [[15 + i for i in range(5)]]
    P.f += [[0, 1, 11, 10], [1, 2, 12, 11], [2, 3, 13, 12], [3, 4, 14, 13], [4, 0, 10, 14]]; P.boxuv(); c = V(0, .04, .05); fx = []
    for i, f in enumerate(P.f): n = (P.v[f[1]] - P.v[f[0]]).cross(P.v[f[2]] - P.v[f[0]]); m = sum((P.v[j] for j in f), Vector()) / len(f); out = V(m.x, 0, m.z - .02) if i < 5 else V(-m.x, 0, .125 - m.z) if i < 10 else V(0, 1, 0); fx.append(n.dot(out) > 0)
    P.f = [f if k else f[::-1] for f, k in zip(P.f, fx)]; P.uv = [u if k else u[::-1] for u, k in zip(P.uv, fx)]; WD(P, .62, 1, ang=25)
    for s in (-1, 1): WD(boxat(.215, .165, .014, 0, .045, 0).rot('Y', s * 49.2).mv(s * .073, 0, .183), .42, s); [WD(tube([(s * (w - .006), .094, zz), (s * (w - .006), .110, zz)], .010, 9.0), .8, zz) for zz in (-.125, -.08, -.035)]
    for s in (-1, 1): put(to(sheet(lambda u, v: (s * (.004 + .146 * u), .1275 + .007 * math.sin(math.pi * v), .264 - .1695 * u - (.013 + .007 * math.sin(u * 17 + s) + .004 * math.sin(u * 41)) * v), 26, 3, .004, flip=s < 0), 'enamel', 'window', s, k=2, ang=80, ld=.8).tint(*SNOW, a=.1).mv(x, y, z))      # snow left on the gable, as a painted edge
    WD(boxat(.27, .125, .016, 0, .045, -.166), .5, 7); k = lambda P, dy: P.rot('X', -90).mv(0, dy, -.012); WD(k(lathe([(.074, 0), (.078, .006), (.074, .012), (.064, .013)], 28.0), .10), .42, 8); E(k(lathe([(.064, .009), (0, .009)], 28.0), .10).mv(x, y, z), (1.0, .95, .82), 1, .5)
    for i in range(12): a = math.radians(30 * i); E(boxat(.0045 if i % 3 else .0065, .002, .012 if i % 3 else .016, 0, 0, .046, .0006).rot('Y', 30 * i).mv(x, y + .110, z - .012), BLK, i, .4)
    for a, l, t in ((308, .032, .0065), (62, .047, .0045)): E(boxat(t, .002, l, 0, 0, -.004, .0006).rot('Y', a).mv(x, y + .1135, z - .012), (.55, .10, .08), 1, .5)
    I(lathe([(.006, 0), (.005, .004), (0, .005)], 10.0).rot('X', -90).mv(x, y + .113, z - .012), 1, 1.0, reg='brass')
    leaf = [(0, 0), (.018, .012), (.030, .008), (.034, .024), (.050, .030), (.044, .046), (.052, .064), (.034, .060), (.020, .066), (.010, .050), (-.002, .034)]      # carved leaves round the dial and on the ridge
    for a, sx, px, pz, s in ((0, 1, .062, .040, 1.0), (0, -1, -.062, .040, 1.0), (180, -1, .066, -.080, .9), (180, 1, -.066, -.080, .9), (45, 1, .0, .235, .85), (-45, -1, .0, .235, .85)):
        q = [(p * sx * s, r * s) for p, r in leaf]; q = q if sx > 0 else q[::-1]; f, bk = solid2d([q], 0, .012, .003); WD((f + bk).x(S180).rot('Y', a).mv(px, .111 if pz < .2 else .134, pz), .82, (a, sx), ang=30)
    for i, (dx, dz) in enumerate(((-.045, -.52), (.045, -.66))):
        I(tube([(x + dx, y + .045, z - .17), (x + dx, y + .045, z + dz)], .0022, 4.0, (False, False), up=(0, 1, 0)), i, 1.0, reg='brass')
        n = 9; rr = [(.004, .10), (.013, .088), (.022, .060), (.0245, .035), (.018, .012), (.0, .0)][::-1]; c = lathe(rr, 11.0); c.fn(lambda p: p * 1); q = to(c.mv(x + dx, y + .045, z + dz - .10), 'bark', 'window', i, k=.5, ang=45).tint(1.6, 1.0, .6); put(q)
        for r_ in range(5):
            zz = .014 + .017 * r_; R0_ = .012 + .014 * math.sin(math.pi * clamp((zz + .012) / .115))
            for j in range(7): a = 2 * math.pi * (j + .5 * (r_ % 2)) / 7; p = V(math.cos(a), math.sin(a), 0); o = V(-math.sin(a), math.cos(a), 0); b0 = V(x + dx, y + .045, z + dz - .10 + zz); s_ = Part([b0 + p * R0_ - o * .007 + V(0, 0, .008), b0 + p * (R0_ + .006) + V(0, 0, -.004), b0 + p * R0_ + o * .007 + V(0, 0, .008)], [[0, 1, 2]], [[(0, 0), (.007, .012), (.014, 0)]]); put(to(s_, 'bark', 'window', (i, r_, j), ld=.3).tint(1.9, 1.25, .75))
@fine
def yeti(a, r, z0, turn=0):
    """Stuffed yeti, sits on the sofa with goggles on its head and a scarf: a crocheted body, a coat of cut-out locks over it."""
    M = Matrix.Translation(pol(r, a, z0)) @ Matrix.Rotation(math.radians(a - 90 + turn), 4, 'Z') @ Matrix.Rotation(math.radians(-9), 4, 'X'); T_ = lambda c, s, rx=0, ry_=0: Matrix.Translation(c) @ Matrix.Rotation(math.radians(ry_), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Diagonal((*s, 1))
    B = [T_((0, .02, .150), (.128, .106, .160)), T_((0, -.030, .115), (.106, .085, .105)), T_((0, 0, .352), (.112, .100, .108)), T_((0, -.01, .40), (.075, .075, .075)), T_((0, -.045, .325), (.078, .070, .060))]
    for s in (-1, 1): B += [T_((s * .080, -.125, .058), (.052, .115, .053), 0, 0), T_((s * .092, -.225, .078), (.050, .040, .076), 10), T_((s * .138, -.020, .205), (.043, .045, .105), 14, -s * 28), T_((s * .172, -.055, .120), (.042, .044, .044))]
    def blob(parts, seed, amp, tris):
        v0, f0 = cubesphere(8); v = []; f = []
        for m in parts: n = len(v); v += [m @ p.normalized() for p in v0]; f += [[i + n for i in q] for q in f0]
        o = mesh_ob('ye', v, f, [[(0, 0)] * 4 for _ in f]); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .008; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 7; m.factor = .6; me = evaluated(o); o.modifiers.clear(); o.data = me; me.uv_layers.new(name='m') if not me.uv_layers else 0
        for p in me.vertices: q = p.co; p.co = q + p.normal * (amp * (nz((q.x * 26, q.y * 26, q.z * 13 + seed), 1) + .5 * nz((q.x * 60, q.y * 60, q.z * 26), 1)))
        d = thin(o, tris); kill(o); return d
    v, f, uv, N, C = blob(B, 3, .0035, 1500); T = BVHTree.FromPolygons([tuple(p) for p in v], f)
    P = Part([p.copy() for p in v], f).boxuv(); q = to(P, 'knit', 'window', 1, ang=180, ld=1.2, k=.62); q.n = [n.copy() for n in N]; q.c = [[tuple(.5 * t * (1 + clamp(C[i] * 2, -.35, .15)) for t in (1.30, 1.36, 1.52)) + (.5,) for i in g] for g in f]; put(q.x(M))
    def on(px, pz, h=.0):      # the place on the body's front, seen from ahead
        c = T.ray_cast(V(px, -.6, pz), V(0, 1, 0)); return (c[0] if c[0] else V(px, -.08, pz)) + V(0, -h, 0)
    bare = lambda p: p.y < -.04 and (p.x / .074) ** 2 + ((p.z - .335) / .066) ** 2 < 1 or p.y < -.235 or p.z < .012 or p.z > .41 and p.y < .02 or .23 < p.z < .30 and p.y < 0
    R = rnd('locks'); fs = [(i, (v[g[1]] - v[g[0]]).cross(v[g[2]] - v[g[0]]).length) for i, g in enumerate(f)]; tot = sum(a for _, a in fs); n = 420
    for i, a in fs:      # locks of wool, combed down
        e = a / tot * n; cnt = int(e) + (R.random() < e % 1); g = f[i]
        for _ in range(cnt):
            a0, b0 = sorted((R.random(), R.random())); p = v[g[0]] * a0 + v[g[1]] * (b0 - a0) + v[g[2]] * (1 - b0); m_ = (v[g[1]] - v[g[0]]).cross(v[g[2]] - v[g[0]]).normalized()
            if bare(p): continue
            d = (m_ * .75 + V(R.uniform(-.35, .35), R.uniform(-.35, .35), -.75)).normalized(); s_ = d.cross(m_).normalized(); l = R.uniform(.030, .046); w_ = l * .55; q = P3([p - s_ * w_ * .4 - m_ * .002, p + s_ * w_ * .4 - m_ * .002, p + d * l + s_ * w_, p + d * l - s_ * w_], [[0, 1, 2, 3]], [[(0, 0), (w_, 0), (w_ * 1.4, l), (-w_ * .4, l)]], sheet='HutSoft', ang=180, ld=.4, n=[m_.copy()] * 4); q.t = [[win('tuft', *u) for u in ((.05, .99), (.95, .99), (.95, .35), (.05, .35))]]; k = R.uniform(.9, 1.1); q.c = [[(.72 * k, .76 * k, .84 * k, .5)] * 2 + [(.95 * k, .98 * k, 1.0, .5)] * 2]; put(q.x(M), 'Fur')
    def patch(cx, cz, rx, rz, h, reg, tint, nu, nv, seed):
        q = Part([on(cx, cz, h)] + [on(cx + rx * r * math.cos(2 * math.pi * i / nu), cz + rz * r * math.sin(2 * math.pi * i / nu), h if k < nv - 1 else -.002) for k, r in enumerate([(k + 1) / (nv - 1) for k in range(nv - 1)] + [1.02]) for i in range(nu)]); q.f = [[0, 1 + i, 1 + (i + 1) % nu] for i in range(nu)] + [[1 + k * nu + i, 1 + (k + 1) * nu + i, 1 + (k + 1) * nu + (i + 1) % nu, 1 + k * nu + (i + 1) % nu] for k in range(nv - 1) for i in range(nu)]; q.uv = [[(q.v[i].x, q.v[i].z) for i in g] for g in q.f]; put(to(q, reg, 'window', seed, ang=100, ld=1.4, k=.7).tint(*tint).x(M))
    patch(0, .334, .064, .056, .005, 'felt', (.95, 1.45, 1.55), 24, 5, 2)
    E(lathe([(0, -.010), (.013, -.006), (.017, 0), (.013, .007), (0, .010)], 14.0).sc(1.15, 1, 1).rot('X', 90).mv(*on(0, .343, .009)).x(M), (.10, .12, .20), 1, .6)
    for s in (-1, 1): E(lathe([(.0088, 0), (.0082, .004), (.0045, .0066), (0, .0072)], 12.0).rot('X', 90).mv(*on(s * .030, .358, .004)).x(M), BLK, 1, .9, k=200); E(lathe([(.0024, 0), (0, .0016)], 6.0).rot('X', 90).mv(*on(s * .030 - .0025, .3615, .0106)).x(M), (2, 2, 2), 1, .5)
    E(tube([on(px, .318 - .012 * (1 - (px / .034) ** 2), .006) for px in [-.034 + .068 * i / 10 for i in range(11)]], .0022, 5.0).x(M), (.12, .10, .14), 1, .3); [E(Part([on(s * .014 - .005, .3085, .0075), on(s * .014 + .005, .3085, .0075), on(s * .014, .299, .0085)], [[0, 2, 1]], [[(0, 0), (.005, .01), (.01, 0)]]).x(M), WHITE, 1, .4) for s in (-1, 1)]
    for s in (-1, 1):
        put(to(tube(W.path([(s * .058, .010, .435), (s * .082, .008, .463), (s * .088, .002, .492)], 6), lambda t: .017 * (1 - t) ** .75 + .003, 9.0, (False, True), up=(0, 1, 0)), 'knit', 'window', s, ang=90, k=.5).tint(1.0, .82, .55).x(M))      # horns
        patch(s * .092, .080, .036, .052, .004, 'felt', (.95, 1.45, 1.55), 16, 3, 4)
    RM.visor(lambda P: P.rot('X', -14).mv(0, -.004, .372).x(M), .116, .033, 0, (.95, .50, .12), .92, -52, 52); st = sheet(lambda u, w: (lambda t: V(.121 * math.cos(t), .112 * math.sin(t), .026 * w))(math.radians(-34 + 248 * u)), 16, 1, .002); put(to(st.rot('X', -14).mv(0, -.004, .392).x(M), 'nordic', 'window', 1, ang=60))
    sc = sheet(lambda u, w: (lambda t, r: V(r * math.cos(t), .010 + r * .92 * math.sin(t), .245 + .052 * w + .006 * math.sin(3 * t)))(2 * math.pi * u, .100 + .020 * math.sin(math.pi * w)), 20, 3, closed_u=False); q = to(sc, 'felt_red', 'window', 1, ang=100, k=.7); nn = (q.v[q.f[4][1]] - q.v[q.f[4][0]]).cross(q.v[q.f[4][2]] - q.v[q.f[4][0]]).dot(q.v[q.f[4][0]] - V(0, 0, .27)); (nn < 0) and flip(q); put(q.x(M))
    for dx, l, k in ((.045, .13, 0), (.075, .10, 1)): q = to(sheet(lambda u, w: V(dx + .046 * (u - .5), -.110 - .014 * math.sin(math.pi * min(1, w * 1.3)) - .010 * w - .004 * k, .262 - l * w), 3, 5, .004), 'nordic', 'window', 3 + k, ang=60, k=.55); put(q.x(M))
@fine
def hoodinside():
    """What is seen of the hood from the fire: a rolled iron rim, copper sheets with ribs that go black towards the flue."""
    pr = [(.982, 1.986), (.955, 2.085), (.815, 2.262), (.635, 2.49), (.475, 2.71), (.36, 2.91), (.302, 3.05)]; n = 40.0; q = lathe(pr, n).mv(*FC); q.f = [f[::-1] for f in q.f]; q.uv = [u[::-1] for u in q.uv]; q = to(q, 'copper', 'window', 3, ld=.8, ang=80, k=2.0).tint(1, a=.55)
    def smoke(p): h = clamp((p.z - 1.98) / .95); k = clamp(.95 - 1.55 * h ** .75 + .10 * nz(p, 4)) ; return (.10 + .62 * k, .10 + .44 * k, .10 + .36 * k)
    add('Corner', q.shade(smoke))
    for i in range(8):
        a = 45 * i + 6; P = [pol(r - .010, a, z - .004) for r, z in pr]; add('Corner', to(sweep(P, rect(.026, .012), up=pol(1, a + 90, 0, (0, 0)), caps=(False, False)), 'iron', 'window', i, ld=.4, ang=30).tint(.55, a=.7))
        for r, z in ((.93, 2.115), (.72, 2.375), (.53, 2.625)): add('Corner', to(lathe([(.009, 0), (.007, .005), (0, .007)], 7.0).rot('Y', 180 + 48).rot('Z', a).mv(*pol(r - .012, a, z - .008)), 'iron', 'window', i).tint(.9, a=1))
    add('Corner', to(lathe([(.968, 1.990), (.966, 1.974), (.976, 1.960), (.992, 1.953), (1.012, 1.955), (1.027, 1.965), (1.033, 1.982), (1.031, 2.026), (1.022, 2.040), (.99, 2.042)], 48.0).mv(*FC), 'iron', 'window', 4, k=6, ang=60).tint(1.15, a=1))
    for i in range(24): a = 15 * i + 4; add('Corner', to(lathe([(.010, 0), (.008, .006), (0, .0085)], 7.0).rot('Y', 90).rot('Z', a).mv(*pol(1.030, a, 2.004)), 'iron', 'window', i).tint(1.5, a=1))
def melt(x, y, rx, ry_, h, s, n=16, m=5):
    """Snow that fell off boots and shovels: an uneven heap, thin and ragged at its edge."""
    o = rnd(s).uniform(0, 60); P = Part([V(x, y, h * (.95 + .2 * nz((o, 0, 0), 1)))])
    for k in range(1, m + 1):
        t = k / m
        for i in range(n): a = 2 * math.pi * i / n; g = 1 + .30 * nz((math.cos(a) * 1.4 + o, math.sin(a) * 1.4, 0), 1) + .16 * nz((math.cos(a) * 4 + o, math.sin(a) * 4, 3), 1); px, py = rx * t * g * math.cos(a), ry_ * t * g * math.sin(a); P.v.append(V(x + px, y + py, -.004 if k == m else max(.003, h * (1 - t ** 2.2) ** .8 * (1 + .55 * nz((px * 9 + o, py * 9, 1), 1)) + .010 * nz((px * 26, py * 26, o), 1))))
    P.f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n] for k in range(m - 1) for i in range(n)]; P.uv = [[(P.v[i].x, P.v[i].y) for i in f] for f in P.f]; return E(P, SNOW, s, .12, ang=85, k=2)
@fine
def doorsnow():
    """Somebody just came in: lumps of snow by the threshold. The wet prints: wet(), once the baked floor is there."""
    for a in ((-1.36, -1.66, .26, .13, .055, 'a'), (-1.02, -1.74, .10, .07, .022, 'b'), (1.40, -1.68, .22, .12, .045, 'c'), (1.16, -1.86, .08, .06, .018, 'd'), (-.42, -1.60, .30, .06, .016, 'e'), (.55, -1.62, .16, .05, .012, 'f')): melt(*a)
def wet(floor):
    """Wet boot prints from the door towards the table, and the damp rim round the melting lumps: the floor's own boards once more, dark, 1.5 mm higher and fading into the dry wood. floor: the baked mesh; the spots use its own places in the lightmap, so they must stay out of every bake."""
    T = []; box = (-1.9, 2.1, -5.3, -1.6); out = []
    me = floor.data; me.calc_loop_triangles(); uv, lm, col = me.uv_layers['tex'].data, me.uv_layers['lm'].data, me.color_attributes['tint'].data
    for t in me.loop_triangles:
        P = [floor.matrix_world @ me.vertices[i].co for i in t.vertices]
        if max(abs(p.z) for p in P) > .02 or (P[1] - P[0]).cross(P[2] - P[0]).z <= 1e-9 or max(p.x for p in P) < box[0] or min(p.x for p in P) > box[1] or max(p.y for p in P) < box[2] or min(p.y for p in P) > box[3]: continue
        T.append((P, [tuple(uv[l].uv) + tuple(lm[l].uv) for l in t.loops], [tuple(col[l].color) for l in t.loops]))
    def bary(p, a, b, c): d = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y); u = ((p[0] - a.x) * (c.y - a.y) - (c.x - a.x) * (p[1] - a.y)) / d; v = ((b.x - a.x) * (p[1] - a.y) - (p[0] - a.x) * (b.y - a.y)) / d; return 1 - u - v, u, v
    def clip(S_, C):
        for i in range(3):
            a, b = C[i], C[(i + 1) % 3]; side = lambda p: (b.x - a.x) * (p[1] - a.y) - (b.y - a.y) * (p[0] - a.x); O = []
            for k in range(len(S_)):
                p, q = S_[k], S_[(k + 1) % len(S_)]; s, t = side(p), side(q)
                if s >= 0: O.append(p)
                if (s > 0 > t) or (s < 0 < t): f = s / (s - t); O.append(tuple(x + (y - x) * f for x, y in zip(p, q)))
            S_ = O
            if len(S_) < 3: return []
        return S_
    def blot(x, y, a, cx, cy, rx, ry, k, s, n=12, core=.80, rag=.05, bars=0):
        """An oval that is dark to core and dry at its rim; corners carry (x, y, darkness)."""
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); R = rnd(('wet', s).__repr__()); q = P3(sheet='HutBoards', ang=30, ld=1); at = lambda u, v, w: (x + (cx + u) * c - (cy + v) * d, y + (cx + u) * d + (cy + v) * c, w); g = [R.uniform(1 - rag, 1 + rag) for _ in range(n)]
        ring = lambda f, w: [at(rx * f * g[i] * math.cos(2 * math.pi * i / n), ry * f * g[i] * math.sin(2 * math.pi * i / n), w) for i in range(n)]; A, B = ring(core, k), ring(1, 0); F_ = [A] if not bars else []
        for b in range(bars):      # the sole's pattern: every other bar has pressed less water into the wood
            lo, hi = (-1 + 2 * b / bars) * ry, (-1 + 2 * (b + 1) / bars) * ry; f = [((p[0] - x) * -d + (p[1] - y) * c - cy, p) for p in A]
            for lim, sg in ((lo, 1), (hi, -1)):
                O = []
                for (u, p), (w, r) in zip(f, f[1:] + f[:1]):
                    g0, g1 = sg * (u - lim), sg * (w - lim)
                    if g0 >= 0: O.append((u, p))
                    if g0 * g1 < 0: h = g0 / (g0 - g1); O.append((u + (w - u) * h, tuple(e + (o - e) * h for e, o in zip(p, r))))
                f = O
            if len(f) > 2: F_.append([(p[0], p[1], k * (1 if b % 2 == 0 else .55)) for u, p in f])
        F_ += [[A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]] for i in range(n)]
        for f in F_:
            for P, U, C in T:
                z = clip(f, P)
                if len(z) < 3 or abs(sum(z[i][0] * z[(i + 1) % len(z)][1] - z[(i + 1) % len(z)][0] * z[i][1] for i in range(len(z)))) < 2e-7: continue
                b = len(q.v); q.f.append(list(range(b, b + len(z)))); t, e = [], []
                for p in z:
                    w = bary(p, *P); q.v.append(V(p[0], p[1], sum(i * r.z for i, r in zip(w, P)) + .0015)); t.append(tuple(sum(i * r[j] for i, r in zip(w, U)) for j in range(4))); h = [sum(i * r[j] for i, r in zip(w, C)) for j in range(4)]; e.append(tuple(h[j] * (1 - p[2] * (.66, .64, .60)[j]) for j in range(3)) + (h[3] + (.5 - h[3]) * min(1, p[2] * 1.4) if h[3] < .5 else h[3],))
                q.t.append([a[:2] for a in t]); q.uv.append([a[2:] for a in t]); q.c.append(e)
        if q.f: out.append(q)
    for i, (x, y, a) in enumerate(((1.18, -2.02, 184), (1.44, -2.44, 190), (1.25, -2.92, 183), (1.52, -3.38, 191), (1.36, -3.88, 184), (1.66, -4.34, 192), (1.52, -4.86, 185))):
        k = 1 - .115 * i; m = 1 if i % 2 else -1; blot(x, y, a, .004 * m, .052, .050, .092, k, (i, 0), bars=9); blot(x, y, a, 0, -.104, .038, .045, k, (i, 1), 10, bars=5)
    for i, (x, y, rx, ry) in enumerate(((1.40, -1.76, .31, .17), (1.15, -1.92, .15, .12), (-1.38, -1.75, .33, .17))): blot(x, y, 0, 0, 0, rx, ry, .85, ('lump', i), 18, .78, .13)
    print('FINE wet', len(out), 'spots', sum(p.tris() for p in out), 'triangles on', len(T), 'of the floor'); return out
@fine
def skirt():
    """Board along the foot of the front wall; it closes the dark gap behind the floor."""
    for s, (a, b) in enumerate(((-8.93, -1.60), (1.60, 8.93))): H([(a, -1.588, .046), (b, -1.588, .046)], .046, .112, ('sk', s), 'plank', wane=(.006, .012), wob=.001, seg=9, tint=.70, ld=.5)
@fine
def sillsnow():
    """Snow the wind left on the outer half of the open front's sills, and pots on the inner one."""
    for i, (x0, x1) in enumerate(((1.98, 4.14), (4.56, 6.74), (7.16, 8.92))):
        for sg in (-1, 1):
            o = 7.7 * i + 40 * (sg > 0); hh = lambda t: .034 + .020 * nz((t * 5 + o, 0, 0), 1) + .036 * (math.exp(-(t / .10) ** 2) + math.exp(-((1 - t) / .10) ** 2))
            def f(u, v): e = abs(2 * v - 1); wv = .040 * nz((u * 6 + o, 1, 0), 1) + .018 * nz((u * 19 + o, 2, 0), 1); return V(sg * lerp(x0, x1, u), lerp(-1.325 + wv, -1.160 + .012 * nz((u * 9, 3, o), 1), v), .611 + hh(u) * (1 - e ** 2.6) * (1 + .5 * nz((u * 8, v * 1.5, o + 5), 1)) + .006 * nz((u * 30, v * 5, o), 1) * (e < .9) - .010 * (e > .97))
            q = sheet(f, 20, 5); g = q.f[len(q.f) // 2]
            if (q.v[g[1]] - q.v[g[0]]).cross(q.v[g[2]] - q.v[g[0]]).z < 0: q = sheet(f, 20, 5, flip=True)
            E(q, SNOW, (i, sg), .12, ang=85, k=2)
@fine
def sprig(x, y, z, r, h, s, T=(.78, .40, .26)):
    """Clay pot with a small fir in it."""
    for q in [W.glaze(lathe([(r * .66, 0), (r * .70, .003), (r * .92, h * .74), (r * 1.06, h * .76), (r * 1.09, h * .98), (r * 1.04, h), (r * .96, h * .985), (r * .93, h * .86)], 22.0), T, s, .2), to(lathe([(r * .95, h * .87), (r * .5, h * .91), (0, h * .92)], 14.0), 'ash', 'window', s, ang=90).tint(.35, .26, .2)]: put(q.mv(x, y, z))
    R = rnd(s); K_ = 5; put(to(tube([(x, y, z + h * .8), (x, y, z + h + .24)], lambda t: .006 * (1 - t) + .0015, 5.0), 'bark', 'window', s).tint(.8))
    for k in range(K_):
        zz = z + h + .035 + .205 * k / K_; l = .115 * (1 - k / (K_ + .4)); n = 7 - k
        for i in range(n): a = 2 * math.pi * (i + .37 * k) / n + R.uniform(-.2, .2); RM.twig(V(x, y, zz), V(math.cos(a), math.sin(a), .10 + .12 * k), l * R.uniform(.9, 1.15), (s, k, i), w=.62, T=(.22, .40, .24), n=1 if k == 0 else 2)
    RM.twig(V(x, y, z + h + .22), V(0, 0, 1), .075, (s, 't'), w=.5)
@fine
def jacket(y, z, w, h, nc, T, s, lining=(.16, .15, .15), fur=False):
    """Down jacket on its hook: quilted in channels, zip with a pull, welt pockets, sleeves that hang beside it, the hood fallen back."""
    x = 8.945; o = rnd(s).uniform(0, 40); sub = (0, .30, .70); rows = [(k + q) / nc for k in range(nc) for q in sub] + [1.0]; nu = 14
    puff = lambda v, n: abs(math.sin(math.pi * v * n)) ** .55
    def at(a, v, r=0.0):
        e = max(0.0, 1 - abs(a) ** 2.7) ** .5; sl = max(0, abs(a) - .24) / .76; ww = w / 2 * (.93 + .09 * v + .015 * math.sin(v * 7 + o)); d = (.046 + .050 * math.sin(math.pi * min(1, .20 + .66 * v))) * e; d += (.0165 * puff(v, nc) * (1 - math.exp(-(a / .10) ** 2)) + .006 * nz((a * 3, v * 5, o), 1) + .010 * math.sin(a * 5 + o) * v) * min(1, e * 1.6)
        return V(x - .006 - d - r, y + a * ww, z - .012 - .105 * sl ** 1.15 * (1 - v) ** 1.2 - h * v + .010 * math.sin(a * 5 + o) * v)
    P = Part([at(-1 + 2 * i / nu, v) for v in rows for i in range(nu + 1)]); n = nu + 1; P.f = [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(len(rows) - 1) for i in range(nu)]; g = P.f[len(P.f) // 2]
    if (P.v[g[1]] - P.v[g[0]]).cross(P.v[g[2]] - P.v[g[0]]).x > 0: P.f = [f[::-1] for f in P.f]
    P.uv = [[(q % n / nu * w * 1.2, rows[q // n] * h) for q in f] for f in P.f]; q = W.glaze(P, T, s, .34, k=6, ld=1.0, ang=100); q.c = [[tuple(c * (.62 + .38 * puff(rows[p // n], nc)) for c in col[:3]) + (col[3],) for p, col in zip(f, cs)] for f, cs in zip(q.f, q.c)]; put(q)
    z_ = [at(0, v, .0035) for v in (.0, .12, .3, .5, .7, .85, .985)]; put(W.glaze(sweep(z_, rect(.020, .006), up=(0, 1, 0), caps=(False, False)), (.13, .13, .14), s, .3, ang=30)); I(sweep(z_, rect(.0065, .0095), up=(0, 1, 0), caps=(False, True)), s, 1.0, reg='metal', ang=30); I(rbox(.004, .010, .030, .0015).mv(z_[1].x - .009, y, z_[1].z - .030), s, 1.0, reg='metal')
    for sg in (-1, 1):
        a, b = at(sg * .42, .60, .003), at(sg * .62, .74, .003); put(W.glaze(sweep([a, a.lerp(b, .5) - V(.002, 0, 0), b], rect(.018, .007), up=(1, 0, 0), caps=(True, True)), tuple(c * .55 for c in T), (s, sg), .3, ang=40))
        m = 6; R_ = [(k + q) / m for k in range(m) for q in sub] + [1.0]; key = [V(x - .050, y + sg * w * .41, z - .115), V(x - .070, y + sg * w * .475, z - .20), V(x - .080, y + sg * w * .485, z - .36), V(x - .092, y + sg * w * .47, z - .50), V(x - .112, y + sg * w * .43, z - .635)]; pt = W.path(key, len(R_)); M_ = 9
        pr = lambda i, t: [(lerp(.046, .034, R_[i]) * (.86 + .20 * puff(R_[i], m)) * math.cos(2 * math.pi * j / M_), lerp(.052, .038, R_[i]) * (.86 + .20 * puff(R_[i], m)) * math.sin(2 * math.pi * j / M_)) for j in range(M_)]
        q = W.glaze(sweep(pt, pr, up=(0, 1, 0), caps=(True, False)), T, (s, sg, 1), .34, k=6, ang=100); q.c = [[tuple(c * (.66 + .34 * puff(R_[min(p // M_, len(R_) - 1)], m)) for c in col[:3]) + (col[3],) for p, col in zip(f, cs)] for f, cs in zip(q.f, q.c)]; put(q)
        e, d = pt[-1], (pt[-1] - pt[-2]).normalized(); put(to(tube([e - d * .012, e + d * .030, e + d * .034, e - d * .004], lambda t: (.0345, .0335, .0285, .0270)[round(t * 3)], 10.0, (False, True), up=(0, 1, 0)), 'knit', 'window', (s, sg, 2), ang=70, k=.6).tint(*[.25 + .5 * c for c in T]))
    hem = [at(-1 + 2 * i / 10, 1.0, -.004) + V(0, 0, .006) for i in range(11)]; put(W.glaze(tube(hem, .0085, 6.0, (True, True), up=(1, 0, 0)), tuple(c * .8 for c in T), s, .3, ang=80))
    # hood: a soft shell open to the front, its rim rolled, the lining dark inside
    c = V(x - .098, y, z + .014); rim = lambda t, r=1.0: V(c.x - .020 * math.sin(t) * r, c.y + (.086 + .012 * abs(math.cos(t))) * r * math.cos(t), c.z + (.098 if math.sin(t) > 0 else .070) * r * math.sin(t)); N = 18; ts = [2 * math.pi * i / N for i in range(N)]
    q = Part([rim(t) + V(.092 * u ** .8, 0, -.020 * u) - (rim(t) - c) * (1 - math.sqrt(max(.02, 1 - (u * .97) ** 2.4))) * .85 for u in (0, .3, .6, .85, 1) for t in ts], [[k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i] for k in range(4) for i in range(N)]); q.uv = [[(p % N * .03, p // N * .03) for p in f] for f in q.f]; g = q.f[N + N // 4]
    if (q.v[g[1]] - q.v[g[0]]).cross(q.v[g[2]] - q.v[g[0]]).z < 0: q.f = [f[::-1] for f in q.f]; q.uv = [f[::-1] for f in q.uv]
    put(W.glaze(q, T, (s, 'h'), .34, k=6, ang=100)); q = Part([rim(t, r) + V(d, 0, 0) for r, d in ((.98, .004), (.80, .040), (.45, .062)) for t in ts] + [c + V(.066, 0, 0)], [[k * N + i, (k + 1) * N + i, (k + 1) * N + (i + 1) % N, k * N + (i + 1) % N] for k in range(2) for i in range(N)] + [[2 * N + i, 3 * N, 2 * N + (i + 1) % N] for i in range(N)]); q.uv = [[(q.v[p].y, q.v[p].z) for p in f] for f in q.f]; g = q.f[-1]
    if (q.v[g[1]] - q.v[g[0]]).cross(q.v[g[2]] - q.v[g[0]]).x > 0: q.f = [f[::-1] for f in q.f]; q.uv = [f[::-1] for f in q.uv]
    put(W.glaze(q, lining, s, .1, ang=100))
    r_ = tube([rim(t) for t in ts], lambda t: .017 if fur else .0115, 7.0, closed=True, up=(1, 0, 0)); put(to(r_, 'tweed', 'window', s, ang=100, k=.5).tint(1.5, 1.35, 1.1) if fur else W.glaze(r_, tuple(k * .82 for k in T), (s, 'r'), .34, k=6, ang=100))
    if fur:
        for i in range(30): t = 2 * math.pi * i / 30; p = rim(t); d = (p - c); d.x = -.035; RM.twig(p, d, .042, (s, 'f', i), w=1.1, T=(.95, .84, .66), n=2)
    I(tube(W.path([(8.985, y, z + .055), (8.915, y, z + .035), (8.895, y, z + .075)], 7), .007, 7.0), 1, 1.0, ang=70); put(W.glaze(tube([(8.915, y - .010, z - .004), (8.906, y - .006, z + .040), (8.906, y + .006, z + .040), (8.915, y + .010, z - .004)], .003, 4.0), BLK, 1))
def build():
    RM.CELL[0] = 'Corner'; oldskis(-6.56, -14.560, 1.80); pictures(); [piclamp(x) for x in L.PIC_X]; [caselamp(*q) for q in L.CASE_LAMPS]; clock(); yeti(161, 2.80, .452, 6); hoodinside()
    RM.CELL[0] = 'Room'; doorsnow(); skirt(); sillsnow(); sprig(-5.05, -1.49, .612, .070, .12, 'p1'); sprig(-8.35, -1.50, .612, .062, .11, 'p2', (.30, .42, .56)); RM.CELL[0] = 'Bar'; sprig(3.02, -1.49, .612, .070, .12, 'p3'); sprig(2.66, -1.50, .612, .055, .095, 'p4', (.86, .82, .72))
