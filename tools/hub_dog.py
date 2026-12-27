"""The dog by the fire: a Saint Bernard asleep with its chin on its forelegs, hips rolled to the side. Modelled as a field of distances (bones with flesh,
grown into one another), meshed, thinned; its coat is painted hair by hair along the lie of the fur, in space, so no seam of the unwrapping shows.
Its own axes: x to the nose, y to the side that shows the folded hind leg, z up, metres. Vertex colour is no tint: r neck (0 to .5) and head (.5 to 1)
that rise when it is stroked, g tail, b eyelids (next picture of the strip), a above .5 flanks that breathe, below .5 ears that twitch."""
import math, os
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
A = np.array; TEX = 1024; TOP = 128; EYE = 96      # the strip above the unwrapped coat: two eyes shut, half open, open, then three locks of hair
K = .86; NECK = A((.215, 0, .205)); SKULL = A((.415, .030, .205))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / np.maximum(k, 1e-6); return np.minimum(a, b) - h * h * k * .25
def rot(rx=0, ry=0, rz=0): return np.array((Matrix.Rotation(math.radians(rz), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X')))
def ell(c, r, **a):
    R = rot(**a); c = A(c, float); r = A(r, float)
    def f(p): q = (p - c) @ R; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    return f
def rc(a, b, r0, r1, flat=1.0):
    a, b = A(a, float), A(b, float); d = b - a; L = d @ d
    def f(p): t = np.clip(((p - a) @ d) / L, 0, 1); q = p - (a + t[..., None] * d); q = q * A((1, 1, 1 / flat)); return (np.linalg.norm(q, axis=-1) - (r0 + (r1 - r0) * t)) * min(1, flat)
    return f
def join(fs, k):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]: d = smin(d, g(p), k)
        return d
    return f
# ---- noise
def h3(i, s): n = (i[..., 0] * 73856093) ^ (i[..., 1] * 19349663) ^ (i[..., 2] * 83492791) ^ (s * 2654435); n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def noise(p, s=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h3(i + A((a, b, c)), s) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o
# ---- the body
HF = unit(A((.985, .150, -.085))); HL = unit(np.cross(A((0, 0, 1.0)), HF)); HU = np.cross(HF, HL); HC = A((.500, .045, .172))
def hd(f, l, u): return HC + HF * f + HL * l + HU * u
HA = dict(rz=math.degrees(math.atan2(HF[1], HF[0])), ry=math.degrees(math.asin(-HF[2])))
def tailpath(n=12):
    P = [Vector(q) for q in ((-.555, -.02, .135), (-.650, .045, .085), (-.690, .165, .058), (-.670, .300, .052), (-.590, .408, .050), (-.470, .466, .046), (-.350, .486, .040))]; out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 1); k = min(int(t), len(P) - 2); u = t - k; g = lambda j: P[max(0, min(len(P) - 1, j))]; a, b, c, d = g(k - 1), g(k), g(k + 1), g(k + 2)
        out.append(A(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out
TAIL = tailpath(); TR = lambda t: .036 + .024 * math.sin(math.pi * min(1, t * 1.05)) ** .8 * (1 - .35 * t) - .016 * max(0, t - .75) * 4 * .5
def paw(c, yaw, s=1.0):
    """Pad with four toes, the middle two in front."""
    R = rot(rz=yaw); g = lambda x, y, z: A(c) + R @ (A((x, y, z)) * s)
    return join([ell(g(0, 0, .002), A((.052, .043, .034)) * s, rz=yaw)] + [ell(g(x, y, -.004), A((.030, .0135, .025)) * s, rz=yaw + r) for x, y, r in ((.040, .0325, 14), (.054, .0115, 4), (.054, -.0115, -4), (.040, -.0325, -14))], .010 * s)
trunk = join([ell((-.440, .020, .150), (.165, .150, .150)), ell((-.270, -.005, .160), (.200, .155, .158)), ell((-.060, -.020, .172), (.235, .168, .176)), ell((.130, -.010, .182), (.200, .160, .182)), ell((.275, .005, .172), (.140, .135, .150))], .075)
spine = join([rc((-.50, .02, .255), (-.24, -.005, .292), .022, .024), rc((-.24, -.005, .292), (.02, -.02, .318), .024, .026), rc((.02, -.02, .318), (.20, -.005, .325), .026, .034), rc((.20, -.005, .325), (.30, .005, .275), .034, .040)], .03)
hip = join([ell((-.395, .085, .225), (.095, .070, .070), rz=-12), ell((-.395, -.085, .220), (.100, .070, .070), rz=12)], .02)
thigh = join([ell((-.315, .170, .146), (.178, .078, .134), rx=-14, ry=24, rz=-9), ell((-.205, .215, .100), (.105, .062, .082), ry=20, rz=-8)], .05)
shank = rc((-.135, .252, .066), (-.420, .290, .056), .056, .033)
hock = join([rc((-.425, .296, .052), (-.235, .345, .038), .034, .031), paw((-.185, .352, .036), 10, .96)], .02)
thigh2 = ell((-.300, -.150, .118), (.200, .088, .120), ry=18, rz=6); foot2 = join([rc((-.34, -.185, .042), (-.17, -.212, .038), .040, .032), paw((-.125, -.214, .034), -4, .94)], .02)
def fore(s):
    sh = join([ell((.165, s * .128, .200), (.075, .046, .135), rx=s * 12, ry=-28), rc((.262, s * .118, .140), (.105, s * .178, .070), .064, .050)], .05)
    w = (.440, .105, .046) if s > 0 else (.450, -.040, .046); e = (.095, s * .182, .056); p = (.512, .112, .038) if s > 0 else (.524, -.034, .038)
    return sh, join([rc(e, w, .052, .037), rc(w, p, .037, .032), paw(p, 5 if s > 0 else 3, 1.06)], .022)
shA, armA = fore(1); shB, armB = fore(-1)
tail = join([rc(TAIL[i], TAIL[i + 1], TR(i / (len(TAIL) - 1)), TR((i + 1) / (len(TAIL) - 1))) for i in range(len(TAIL) - 1)], .02)
neck = join([rc((.205, 0, .222), (.335, .015, .222), .118, .102), rc((.335, .015, .222), (.440, .034, .196), .102, .084), ell((.315, .010, .135), (.100, .098, .070))], .06)      # nape, ruff
def _skull():
    e = lambda f, l, u, r, **a: ell(hd(f, l, u), r, **{**HA, **{k: HA.get(k, 0) + v for k, v in a.items()}}); two = lambda f, l, u, r, rz=0, rx=0: [e(f, s * l, u, r, rz=s * rz, rx=s * rx) for s in (1, -1)]
    skull = join([e(-.005, 0, .010, (.090, .081, .070)), e(.035, 0, .012, (.050, .058, .052))] + two(-.005, .050, -.022, (.058, .036, .046)) + two(.050, .031, .040, (.024, .021, .013), 15), .028)      # dome, brow, cheeks, ridges over the eyes
    muz = join([rc(hd(.070, 0, -.014), hd(.165, 0, -.022), .043, .036), rc(hd(.080, 0, .008), hd(.168, 0, .000), .026, .022)], .02); lips = join(two(.126, .027, -.038, (.055, .021, .036), 5, -10) + two(.080, .037, -.045, (.042, .019, .032), 8, -12), .014); jaw = rc(hd(.030, 0, -.056), hd(.140, 0, -.062), .032, .017)
    nose = join([e(.193, 0, .003, (.015, .0195, .0145))] + two(.190, .012, -.001, (.014, .012, .012)), .008); lids = join([ell(EY[i], (.0150,) * 3) for i in (0, 1)], .001)
    a = join([skull, muz], .040); b = join([a, lips], .012)
    return lambda p: smin(smin(smin(b(p), jaw(p), .010), nose(p), .005), lids(p), .006)
EY = [hd(.064, s * .0415, .0200) for s in (1, -1)]; ED = [unit(HF * .62 + HL * s * .72 + HU * .32) for s in (1, -1)]
head = _skull()
def crease(p):
    """Where the head lies on the forelegs a finger's width stays free, so that it can rise."""
    return ss(.375, .400, p[..., 0])
def parts(p):
    body = smin(smin(trunk(p), spine(p), .055), hip(p), .06); body = smin(body, thigh2(p), .05); body = smin(body, foot2(p), .012); body = smin(body, smin(shA(p), shB(p), .01), .045); body = smin(body, thigh(p), .020); body = smin(body, smin(shank(p), hock(p), .012), .012); arms = np.minimum(armA(p), armB(p)); body = smin(body, arms, .022); body = smin(body, tail(p), .018)
    top = smin(neck(p), head(p), .055); return body, top
def lumps(p): return .0050 * (noise(p * A((7, 11, 11)), 5) - .5) + .0030 * (noise(p * A((16, 26, 26)), 6) - .5)
def field(p):
    b, t = parts(p); k = ss(.40, .34, p[..., 0]); x = crease(p); b = np.where(x > 0, np.maximum(b, -(t - .011 * x)), b); d = np.where(k > 0, smin(b, t, .060 * np.maximum(k, .02)), np.minimum(b, t)); far = ss(.10, .17, np.linalg.norm(p - hd(.09, 0, 0), axis=-1)); d = d - lumps(p) * far
    z = .004 - p[..., 2]; return -smin(-d, -z, .012)
def grad(p, f=None, e=.0015):
    f = f or field; return unit(np.stack([f(p + A(d) * e) - f(p - A(d) * e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1))
def lift(p):
    """0 to .5 along the neck, on to 1 over the back of the skull; the forelegs under the chin stay."""
    b, t = parts(p); s = ((p - NECK) @ (SKULL - NECK)) / ((SKULL - NECK) @ (SKULL - NECK)); w = .5 * ss(-.10, 1.02, s) + .5 * ss(.88, 1.42, s); own = ss(-.030, .035, b - t); own = np.where(p[..., 0] > .40, (t < b) * 1.0, own); return w * own * ss(.02, .10, p[..., 2] + .5 * (s > 1.0))
# ---- the lie of the coat
def flow(p, n):
    sg = np.where(p[..., 1:2] >= .0, 1.0, -1.0); o = lambda *v: np.broadcast_to(A(v, float), p.shape); T = A(TAIL); i = np.clip(np.argmin(np.linalg.norm(p[..., None, :] - T, axis=-1), axis=-1), 0, len(T) - 2); L = [(trunk, o(-1, 0, 0) + sg * o(0, .28, 0) + o(0, 0, -.42)), (thigh, o(-.35, .2, -.75)), (shank, o(-1, .1, 0)), (hock, o(1, .2, -.2)), (thigh2, o(-.4, -.2, -.7)), (armA, o(1, 0, -.15)), (armB, o(1, .05, -.15)), (shA, o(-.25, .25, -.9)), (shB, o(-.25, -.25, -.9)), (neck, o(-1, 0, 0) + sg * o(0, .35, 0) + o(0, 0, -.55)), (head, -HF + o(0, 0, .10)), (tail, unit(T[i + 1] - T[i]) + o(0, 0, -.15))]
    d = np.stack([f(p) for f, _ in L], -1); w = np.exp(-np.clip(d - d.min(-1, keepdims=True), 0, .3) / .016); v = sum(w[..., i, None] * unit(g) for i, (_, g) in enumerate(L)); q = p * 9; v = v + .55 * np.stack([noise(q, 21) - .5, noise(q, 22) - .5, noise(q, 23) - .5], -1); return unit(v - (v * n).sum(-1, keepdims=True) * n)
def hairs(p, v, n, size, long, seed, m=13):
    s = np.cross(n, v); o = 0; W = 0
    for t in np.linspace(-1, 1, m): w = 1 - .75 * abs(t); o = o + w * noise((p + v * t * long + s * (.10 * long * t * t)) / size, seed); W += w
    return np.clip((o / W - .5) * math.sqrt(m) * .62 + .5, 0, 1)
RGB = lambda *c: A(c, float) / 255
WHITE, TAN, BACK, MASK = RGB(236, 227, 210), RGB(158, 104, 64), RGB(80, 50, 35), RGB(50, 34, 29)
mix = lambda a, b, t: a + (b - a) * t[..., None]
def pelt(p, n, eye=0, only=False):
    """Colour of the coat at places on it. eye: 0 shut, 1 half, 2 open."""
    v = flow(p, n); fine = hairs(p, v, n, .0019, .015, 1); lock = hairs(p, v, n, .0062, .030, 2, 11); big = hairs(p, v, n, .021, .060, 3, 9); j = (fine - .5) * .35 + (lock - .5) * .75 + (big - .5) * .55; x, y, z = [p[..., i] for i in range(3)]; b, t = parts(p); onhead = (head(p) < np.minimum(.009, neck(p) - .004)) & (x > .40); q = p - HC; f, l, u = q @ HF, np.abs(q @ HL), q @ HU; T = np.clip(((p - A(TAIL)[i]) ** 2).sum(-1) for i in ()) if 0 else None
    # body: dark saddle, tan flanks, white belly, chest, collar, feet and tail tip
    c = mix(TAN * np.ones(p.shape), BACK, ss(.205, .315, z + .045 * j + .04 * (big - .5)) * ss(.36, .22, x + .05 * j)); c = mix(c, TAN * 1.22, ss(.16, .06, z + .03 * j) * .7)
    white = np.maximum.reduce([ss(.085, .045, z + .030 * j + .03 * (np.abs(y) > .22)) * ss(-.30, -.10, x), ss(.330, .372, x + .030 * j + .10 * (noise(p * 9, 9) - .5)) * (x < .47), ss(.080, .050, armA(p) * 0 + np.abs(x - .30) * 0 + z + .02 * j) * ss(.22, .28, x + .05 * j)]); feet = np.minimum.reduce([hock(p) + .010 * j + ss(-.30, -.36, x) * .2, np.minimum(armA(p), armB(p)) + ss(.30, .22, x + .05 * j) * .2, foot2(p) + .010 * j + ss(-.13, -.19, x) * .2]); white = np.maximum(white, ss(.012, .004, feet)); dt = np.linalg.norm(p[..., None, :] - A(TAIL), axis=-1).argmin(-1); white = np.maximum(white, ss(8.2, 9.4, dt + 1.4 * j) * (tail(p) < .012)); c = mix(c, WHITE, white)
    # head: blaze from the nose over the crown, muzzle, dark mask round the eyes, tan cheeks
    bl = ss(.024, .013, l - .020 * ss(.02, .10, f) - .034 * ss(.01, -.06, f) + .010 * j) * (u > -.02); mz = ss(.066, .092, f + .022 * j - .35 * np.maximum(0, .02 - u) * 0); mk = ss(.056, .026, np.hypot(f - .050, l - .056) + .012 * j); h = mix(TAN * 1.05 * np.ones(p.shape), BACK * .95, ss(.030, .065, u + .02 * j) * .75); h = mix(h, MASK * 1.1, mk * .92); h = mix(h, WHITE, np.maximum(np.maximum(bl, mz), ss(-.050, -.075, u + .012 * j) * .8))
    c = np.where(onhead[..., None], h, c); shade = .60 + .50 * fine + .26 * (lock - .5) + .30 * (big - .5); dark = 1 - c.mean(-1); hair = shade * (.94 + .10 * (1 - dark)); c = c * hair[..., None] * (1 + A((.02, 0, -.03)) * (lock - .5)[..., None] * 2)
    ao = 1
    for r, g in ((.010, .34), (.028, .30), (.060, .24)): ao = ao * (1 - g * np.clip(1 - field(p + n * r) / r, 0, 1))
    c = c * (.30 + .70 * ao)[..., None]
    # flews: the line of the mouth; nose leather; claws; whisker spots
    s = q @ HL; line = u - (-.052 - .22 * np.clip(f - .02, 0, .2) * 0 + .020 * ss(.06, .02, f) - .010 * np.sin(np.clip(f / .17, 0, 1) * math.pi)); m = np.exp(-(line / .0030) ** 2) * (f > .030) * (f < .178) * onhead; c = c * (1 - .72 * m)[..., None]; m = np.exp(-(l / .0016) ** 2) * (f > .165) * (u < -.004) * (u > -.05) * onhead; c = c * (1 - .55 * m)[..., None]
    nose = ss(.1785, .1825, f - .06 * np.maximum(0, u - .010) - .10 * np.maximum(0, -.010 - u)) * (u > -.016) * onhead; grain = .8 + .4 * noise(p / .0016, 31); leather = RGB(38, 32, 33) * np.ones(p.shape) * grain[..., None]; hole = np.exp(-(np.hypot((l - .0125) / .0062, (u + .001) / .0042)) ** 2 * 1.2); leather = leather * (1 - .9 * hole)[..., None] + RGB(120, 118, 124) * (np.exp(-(np.hypot(l - .006, (u - .014) * 1.4) / .0065) ** 2) * .55)[..., None]; c = mix(c, leather, nose)
    spots = (noise(A((f, u, s)).transpose(tuple(range(1, p.ndim)) + (0,)) / A((.0075, .0065, .5)), 41) > .80) * (f > .09) * (f < .150) * (u < -.012) * (u > -.045) * onhead; c = c * (1 - .28 * spots)[..., None]
    # eyes
    for e, d in zip(EY, ED):
        r = p - e; X = r @ unit(np.cross(A((0, 0, 1.0)), d)); Y = r @ unit(np.cross(d, np.cross(A((0, 0, 1.0)), d))); near = np.linalg.norm(r, axis=-1) < .030; X = X / .0150; Y = Y / .0150; low = -.30 - .22 * (1 - X * X); up_ = (low + .10, -.05 + .28 * (1 - X * X), .10 + .56 * (1 - X * X))[eye]; inside = near & (np.abs(X) < 1.02) & (Y > low) & (Y < up_); rim = near * np.exp(-(np.minimum(np.abs(Y - low), np.abs(Y - up_)) / (.10 if eye else .11)) ** 2) * ss(1.25, .95, np.abs(X)); c = c * (1 - .86 * rim)[..., None]
        if eye: R = np.hypot(X, Y - .02); ball = mix(RGB(96, 70, 56) * np.ones(p.shape), RGB(78, 44, 22), ss(.86, .78, R)); ball = mix(ball, RGB(116, 70, 32), ss(.74, .52, R) * ss(.30, .48, R) * ss(.3, -.5, Y)); ball = mix(ball, RGB(10, 8, 9), ss(.42, .36, R)); ball = ball * (1 - .55 * ss(up_ - .30, up_, Y))[..., None]; ball = mix(ball, RGB(255, 252, 244), ss(.13, .08, np.hypot(X + .20, Y - .22))); c = np.where(inside[..., None], ball, c)
    return np.clip(c, 0, 1)
# ---- mesh
def mesh(tris):
    import openvdb
    h = .005; lo = A((-.80, -.38, -.02)); hi = A((.76, .52, .42)); N = np.ceil((hi - lo) / h).astype(int); arr = np.empty(N, np.float32); y, z = np.meshgrid(np.arange(N[1]), np.arange(N[2]), indexing='ij')
    for i in range(0, N[0], 24): x = np.arange(i, min(N[0], i + 24)); p = np.empty((len(x), N[1], N[2], 3)); p[..., 0] = x[:, None, None]; p[..., 1] = y; p[..., 2] = z; arr[i:i + 24] = field(p * h + lo)
    g = openvdb.FloatGrid(background=1.0); g.copyFromArray(arr); v, q = g.convertToQuads(isovalue=0.0); v = v * h + lo; me = bpy.data.meshes.new('dog'); me.from_pydata([tuple(p) for p in v], [], [tuple(int(k) for k in f) for f in q]); o = bpy.data.objects.new('dog', me); bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set(); isl = []      # crumbs of the field away
    for s in bm.verts:
        if s in seen: continue
        st = [s]; seen.add(s); c = [s]
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w not in seen: seen.add(w); st.append(w); c.append(w)
        isl.append(c)
    isl.sort(key=len); print('[dog] pieces', [len(c) for c in isl][-5:]); bmesh.ops.delete(bm, geom=[w for c in isl[:-1] if len(c) < 400 for w in c], context='VERTS')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .0062 and abs(f.normal.z) > .9], context='FACES'); bm.to_mesh(me); bm.free()
    P = A([w.co for w in me.vertices]); vg = o.vertex_groups.new(name='keep'); fine = np.maximum.reduce([ss(.13, .06, np.linalg.norm(P - hd(.09, 0, 0), axis=-1) * .72), ss(.10, .05, np.linalg.norm(P - A((.55, .04, .04)), axis=-1) * .7), ss(.09, .05, np.linalg.norm(P - A((-.16, .352, .036)), axis=-1)), .35 * ss(.02, .06, lift(P))])
    for i, w in enumerate(fine): vg.add([i], float(1 - .62 * w), 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / sum(len(f.vertices) - 2 for f in me.polygons); m.vertex_group = 'keep'; m.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.vertex_groups.clear(); P = A([w.co for w in me.vertices])
    for _ in range(3): P = P - (field(P)[:, None] * grad(P)) * .7
    me.vertices.foreach_set('co', P.ravel()); me.update(); return o
def unwrap(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; me.calc_loop_triangles(); F = [tuple(t.vertices) for t in me.loop_triangles]; U = A([w.uv for w in me.uv_layers.active.data]); return A([w.co for w in me.vertices]), F, A([[U[l] for l in t.loops] for t in me.loop_triangles])
def flap(s, n=6, m=9):
    """Ear: folded velvet that hangs from the side of the skull over the cheek, closed slab."""
    e0 = hd(-.022, s * .056, .050); down = unit(-HU * .95 + HL * s * .20 + HF * .22); w = lambda t: .043 * max(.12, math.sin(math.pi * min(1, .07 + .87 * t)) ** .62); v = []; side = HF - down * (HF @ down); side = unit(side); out = unit(np.cross(side, down)); out = out * (1 if out @ (HL * s) > 0 else -1)
    for sh in (0, 1):
        for i in range(m):
            for j in range(n):
                t = i / (m - 1); u = j / (n - 1); edge = 1 - abs(2 * u - 1) ** 3; q = e0 + down * (.122 * t) + side * ((u - .46) * 2 * w(t)) + out * (.018 * math.sin(math.pi * min(1, t * 1.15)) - .012 * (1 - t) ** 4 + .010 * math.cos(3.4 * (u - .45)) * (1 - t) + .007 * (u - .5) * t); d = field(q[None])[0]; g = grad(q[None])[0]
                if d < .008 * ss(.0, .3, t): q = q + g * (.008 * ss(.0, .3, t) - d) * ss(0, .2, t)      # over the cheek, never in it
                v.append(q + out * (.0035 * (1 if sh else -1) * edge * (1 - .5 * t)))
    f = [];
    for sh in (0, 1):
        for i in range(m - 1):
            for j in range(n - 1): a = sh * n * m + i * n + j; g = [a, a + 1, a + n + 1, a + n]; f.append(g if sh else g[::-1])
    k = n * m; ring = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]
    for a, b in zip(ring, ring[1:] + ring[:1]): f.append([a, b, b + k, a + k])
    v = A(v); tri = [t for g in f for t in ((g[0], g[1], g[2]), (g[0], g[2], g[3]))]; vol = sum(v[a] @ np.cross(v[b], v[c]) for a, b, c in tri) if 0 else sum((v[a] - e0) @ np.cross(v[b] - e0, v[c] - e0) for a, b, c in tri); tri = tri if vol > 0 else [t[::-1] for t in tri]; T = [0.0] * len(v)
    for i in range(len(v)): T[i] = (i % k) // n / (m - 1)
    N = np.zeros(v.shape)
    for a, b, c in tri: g = np.cross(v[b] - v[a], v[c] - v[a]); N[a] += g; N[b] += g; N[c] += g
    return v, tri, unit(N), A(T), down
def raster(uv, S):
    """Which triangle and where in it every texel lies: index and weights."""
    idx = -np.ones((S, S), int); W = np.zeros((S, S, 3))
    for t, q in enumerate(uv * S - .5):
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, S); X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); a, b, c = q; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-9: continue
        u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / D; v = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / D; w = A((u, v, 1 - u - v)).transpose(1, 2, 0); inn = w.min(-1) >= -1e-6; o = idx[y0:y1, x0:x1]; pad = ~inn & (o < 0) & (w.min(-1) * abs(D) / max(np.linalg.norm(a - b), np.linalg.norm(b - c), np.linalg.norm(c - a)) > -2.2); k = inn | pad; o[k] = np.where(inn[k], t, t); W[y0:y1, x0:x1][k] = w[k]
    return idx, W
def build(tris=2500, path=None):
    """Returns v, faces, uv per corner, light uv (metres), colour per corner, normals, and writes the coat."""
    o = mesh(tris); v, F, uv = unwrap(o); N = grad(v); bpy.data.objects.remove(o); H = 1 - TOP / TEX; uv = uv * A((1, 1)); hi = uv.reshape(-1, 2).max(0); uv = uv / hi * A((.998, H - .004)) + A((.001, .001)); L = lift(v); tw = np.full(len(v), .5); dt = np.linalg.norm(v[:, None] - A(TAIL), axis=-1).argmin(-1) / (len(TAIL) - 1); tl = ss(.10, .95, dt) * (tail(v) < .012); br = .5 + .5 * np.exp(-((v[:, 0] + .02) / .20) ** 2) * ss(.06, .20, v[:, 2]) * (1 - np.minimum(1, L * 4)); V, G, UV, NN = [v], list(F), [uv], [N]; C = [np.stack([L, tl, L * 0, br], -1)[A(F)]]
    # eyes: the faces over the eyeballs take their picture from the strip, straight from the front
    ce = v[A(F)].mean(1); lm = []
    for i, (e, d) in enumerate(zip(EY, ED)):
        r = ce - e; k = np.where((np.linalg.norm(r, axis=-1) < .0245) & ((N[A(F)].mean(1) @ d) > .35))[0]; ax = unit(np.cross(A((0, 0, 1.0)), d)); ay = unit(np.cross(d, ax)); q = v[A(F)[k]] - e; s = np.stack([q @ ax, q @ ay], -1); half = max(.028, np.abs(s).max() * 1.03); uv[k] = (s / half * .5 + .5) * A((EYE / TEX, EYE / TEX)) * .96 + A((i * EYE + 2, TEX - TOP + 16)) / TEX; C[0][k, :, 2] = 1; lm.append((i, e, d, ax, ay, half)); print('[dog] eye', i, len(k), 'faces', round(half, 4))
    img = np.zeros((TEX, TEX, 4)); img[..., 3] = 1; ears = []
    # ears share a free patch: laid flat, both the same
    room = None; idx, W = raster(np.where((C[0][..., 2:3] > .5), -9, uv), TEX); ks = 0
    for s in (1, -1): ears.append(flap(s))
    b = len(v); n, m = 6, 9; E = A([[(j / (n - 1), i / (m - 1)) for i in range(m) for j in range(n)] * 2])[0]; cell = A((60, 74)); org = A((6 * EYE + 3 * 118 + 6, TEX - TOP + 30))
    for (q, tri, no, T, down), s in zip(ears, (1, -1)):
        V.append(q); NN.append(no); G += [(a + b, c + b, d + b) for a, c, d in tri]; b += len(q); UV.append(((E * cell + org) / TEX)[A(tri)]); w = .5 - (.5 if s > 0 else .40) * ss(.15, 1, T); C.append(np.stack([np.ones(len(q)), 0 * T, 0 * T, w], -1)[A(tri)])
    X, Y = np.meshgrid(np.arange(-6, 72), np.arange(-6, 84)); st = noise(np.stack([X / 2.2, Y / 16, 0 * X], -1), 51) * .55 + noise(np.stack([X / 6, Y / 34, 0 * X], -1), 52) * .45; ec = mix(MASK * 1.55 * np.ones(X.shape + (3,)), BACK * 1.05, ss(50, 5, Y) * .6) * (.80 + .40 * st)[..., None]; yy, xx = (Y + org[1]).astype(int), (X + org[0]).astype(int); ok = (yy < TEX) & (xx < TEX); img[yy[ok], xx[ok], :3] = ec[ok]
    # paint the coat
    k = idx >= 0; t = A(F)[idx[k]]; w = W[k][:, :, None]; p = (v[t] * w).sum(1); n_ = unit((N[t] * w).sum(1)); 
    for _ in range(2): p = p - field(p)[:, None] * n_ * .8
    col = np.empty((len(p), 3)); print('[dog] texels', len(p), flush=True)
    for i in range(0, len(p), 60000): q = p[i:i + 60000]; col[i:i + 60000] = pelt(q, grad(q))
    img[k, :3] = col
    for i, e, d, ax, ay, half in lm:
        X, Y = np.meshgrid(np.arange(EYE), np.arange(EYE)); a = ((X + .5 - 2) / (EYE * .96) - .5) * 2 * half; c = ((Y + .5) / (EYE * .96) - .5) * 2 * half; p = e + ax * a[..., None] + ay * c[..., None] + d * .02
        for _ in range(12): p = p - d * field(p)[..., None] * .8
        for z in range(3): q = pelt(p, grad(p), z); y0 = TEX - TOP + 16; x0 = (i + 2 * z) * EYE; img[y0:y0 + EYE, x0:x0 + EYE, :3] = q
    # locks: hairs that run up from a root and part towards the tip, in white, tan and dark
    g = np.random.default_rng(3)
    for z, T_ in enumerate((WHITE, TAN, BACK)):
        a = np.zeros((TOP - 4, 112)); s = np.zeros((TOP - 4, 112))
        for _ in range(150):
            x = g.uniform(14, 98); ln = g.uniform(62, 118) * (1 - .35 * abs(x - 56) / 42); bend = g.normal(0, 13) + (x - 56) * .12; b0 = g.uniform(.62, 1.12); r0 = g.uniform(1.1, 2.4)
            for t in np.linspace(0, 1, 150): cx = x + bend * t * t; cy = t * ln; r = r0 * (1 - t) ** .6 + .35; xs = np.arange(max(0, int(cx - r)), min(112, int(cx + r) + 2)); yi = int(cy); hit = xs[np.abs(xs - cx) <= r]; a[yi, hit] = 1; s[yi, hit] = b0 * (.80 + .3 * t)
        x0 = 6 * EYE + z * 118 + 3; img[TEX - TOP + 2:TEX - 2, x0:x0 + 112, :3] = np.clip(T_ * np.where(a > 0, s, .9)[..., None], 0, 1); img[TEX - TOP + 2:TEX - 2, x0:x0 + 112, 3] = a
    R = np.random.default_rng(8); tri = A(F); a3 = np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=-1); c = v[tri].mean(1); want = np.maximum.reduce([(tail(c) < .012) * ss(.15, .4, np.linalg.norm(c[:, None] - A(TAIL), axis=-1).argmin(-1) / 11) * 3.2, ss(-.47, -.55, c[:, 0]) * ss(.20, .14, c[:, 2]), (thigh(c) < .01) * ss(-.38, -.47, c[:, 0]) * 1.6, ss(.10, .06, c[:, 2]) * (trunk(c) < .02) * (c[:, 0] < .2) * .5]) * (c[:, 2] > .03) * (np.minimum(armA(c), armB(c)) > .01); pr = a3 * want; pr /= pr.sum(); nt = 96; pick = R.choice(len(tri), nt, p=pr); base = pelt(c[pick], grad(c[pick])); fl = flow(c[pick], grad(c[pick])); gn = grad(c[pick]); tuv, tf, tc, tn, tv = [], [], [], [], []
    for i, ti in enumerate(pick):
        r = R.dirichlet((1, 1, 1)); q = (v[tri[ti]] * r[:, None]).sum(0); u = unit(fl[i] + gn[i] * R.uniform(.05, .20) + R.normal(0, .16, 3)); s = unit(np.cross(u, gn[i])); ln = R.uniform(.045, .070); wd = ln * .36; root = q - gn[i] * .004; tip = q + u * ln; tip[2] = max(tip[2], .006); lum = base[i].mean(); z = 0 if base[i][2] > .40 else 1; x0 = (6 * EYE + z * 118 + 3) / TEX; x1 = x0 + 112 / TEX; y0, y1 = 1 - (TOP - 3) / TEX, 1 - 5 / TEX; j = len(tv) ; tv += [root - s * wd, root + s * wd, tip + s * wd, tip - s * wd]; tn += [gn[i]] * 4; Q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; w4 = [(v[tri[ti]] * 0).sum()] and A([L[tri[ti]] @ r, tl[tri[ti]] @ r, 0, br[tri[ti]] @ r])
        for f in ((0, 1, 2), (0, 2, 3)): tf.append(tuple(b + j + h for h in f)); tuv.append([Q[h] for h in f]); tc.append([w4] * 3)
    V.append(A(tv)); NN.append(A(tn)); G += tf; UV.append(A(tuv)); C.append(A(tc)); V, UV, C, NN = [np.concatenate(q) for q in (V, UV, C, NN)]; G = A(G)
    LM = UV.copy(); e = V[G]; ar3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=-1); d1, d2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]; aru = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); own = {}; body = len(F); eyes = C[:, 0, 2] > .5
    for sel in (np.arange(len(G)) < body) & ~eyes, eyes, (np.arange(len(G)) >= body) & (np.arange(len(G)) < len(G) - 2 * nt), np.arange(len(G)) >= len(G) - 2 * nt: LM[sel] *= math.sqrt(ar3[sel].sum() / aru[sel].sum())
    for i in range(2): k = eyes & (((V[G].mean(1) - HC) @ HL > 0) == (i == 0)); LM[k] += A((3 * i, 5))
    for i in range(len(ears)): a0 = body + i * len(ears[0][1]); LM[a0:a0 + len(ears[0][1])] += A((7 + 2 * i, 5)); h = len(ears[0][1]) // 2; q = (6 - 1) * (9 - 1) * 2; LM[a0 + q:a0 + 2 * q] += A((0, 1.5)); LM[a0 + 2 * q:a0 + len(ears[0][1])] += A((0, 3))
    for i in range(nt): LM[len(G) - 2 * nt + 2 * i:len(G) - 2 * nt + 2 * i + 2] += A((.5 * i, 20))
    if path: import cv2; cv2.imwrite(path, (np.clip(img[::-1, :, [2, 1, 0, 3]], 0, 1) * 255 + .5).astype(np.uint8)); print('[dog] coat', path)
    print('[dog] triangles', len(G), 'coat', body, 'light patch', round(float(ar3.sum() / 2), 2), 'm2'); return V, G, UV, LM, C, NN
def rise(v, c, up=1.0, turn=0.0, wag=0.0):
    """The same movement as in AlpHut.shader, for a look at it here."""
    r = c[:, 0]; wn = np.clip(r * 2, 0, 1); wh = np.clip(r * 2 - 1, 0, 1); f = A((1.0, 0, 0)); u = A((0, 0, 1.0)); s = np.cross(u, f)
    def tw(p, a, yaw): q = p; x, y, z = q @ f, q @ s, q @ u; x, z = x * np.cos(a) - z * np.sin(a), x * np.sin(a) + z * np.cos(a); x, y = x * np.cos(yaw) - y * np.sin(yaw), x * np.sin(yaw) + y * np.cos(yaw); return x[:, None] * f + y[:, None] * s + z[:, None] * u
    p = SKULL + tw(v - SKULL, -.50 * up * wh, turn * .6 * up * wh); p = NECK + tw(p - NECK, .92 * up * wn, turn * .4 * up * wn); p[:, 2] += c[:, 1] ** 1.5 * wag; return p
