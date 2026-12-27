"""The dog by the fire: a Saint Bernard asleep, chin on the hide between its paws. The body comes from a detailed generated model (Tripo, output/dog/hut_dog.glb,
kept out of git); this script lays it on the hide, thins it out, paints a natural matt coat with single hairs from the fine model's relief, and gives it
the eyes and the weights the hut's shader moves it with. Same interface as the older tools/hub_dog.py.
Its own axes: x to the nose, z up, metres. Vertex colour is no tint: r neck (0 to .5) and head (.5 to 1) that rise when it is stroked, g tail,
b eyelids (next picture of the strip at the top of the coat), a above .5 flanks that breathe, below .5 ears that twitch.
bash tools/hub_run.sh hub_pet.py          puts it into HutFine.fbx in place of the dog there; every other piece and its place on the light map stay."""
import hashlib, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hub_dog import ss, unit, noise, hairs, raster
A = np.array; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(ROOT, 'output', 'dog', 'hut_dog.glb'); KEEP = os.path.join(ROOT, 'output', 'dog', 'cache')
TEX = 1024; TOP = 128; EYE = 96      # the strip above the unwrapped coat: two eyes shut, two half open, two open
K = 1.0; S = 1.25; AT = A((-.08, .07, -.006))      # its size, and the place where all of it lies on the hide
def own(p): return A(p, float) * S + AT      # places measured on the generated model -> its own axes
NECK = own((.085, .080, .135)); SKULL = own((.255, .074, .125)); HC = own((.36, .072, .105)); BEND = 22
def tailbend(P):
    """Generated straight out to the side; it turns a little round the hind foot. P in the model's own measures."""
    k = (P[:, 1] < .03) & (P[:, 0] < -.335) & ((P[:, 1] < -.20) | (P[:, 0] < -.355)) & ~((P[:, 0] > -.38) & (P[:, 1] > -.12)); t = np.clip((.03 - P[:, 1]) / .22, 0, 1); a = math.radians(BEND) * t * t * (3 - 2 * t) * k
    q = P[:, :2] - A((-.44, -.01)); c, s = np.cos(a), np.sin(a); P = P.copy(); P[:, :2] = A((-.44, -.01)) + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1); return P
_t = A(((-.415, .075, .060), (-.455, .030, .055), (-.462, -.030, .050), (-.450, -.090, .050), (-.435, -.150, .055), (-.420, -.210, .060), (-.412, -.270, .060), (-.412, -.340, .040)))
TAIL = own(tailbend(np.stack([np.interp(np.linspace(0, 7, 12), np.arange(8), _t[:, i]) for i in range(3)], 1)))
EY = [own((.4090, .0325, .1095)), own((.4120, .1110, .1095))]; ED = [unit(A((.7269, s * .6259, .2827))) for s in (-1, 1)]; EH = .027      # eyes: middle, the way they look, half the size of their picture

# ---------------------------------------------------------------- the fine model
def average(n, e, x, times, deg=None):
    """x smoothed over the edges e."""
    deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; x = x.reshape(n, -1).astype(np.float64)
    for _ in range(times): x = .35 * x + .65 * np.stack([np.bincount(e[:, 0], x[e[:, 1], i], n) + np.bincount(e[:, 1], x[e[:, 0], i], n) for i in range(x.shape[1])], 1) / deg
    return x
def normals(V, F): c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return unit(np.stack([sum(np.bincount(F[:, j], c[:, i], len(V)) for j in range(3)) for i in range(3)], 1))
def fine():
    """The generated model in its own axes: places, faces, uv, relief in three sizes, the lie of its hair, its colours."""
    at = os.path.join(KEEP, hashlib.md5((open(__file__, encoding='utf8').read().split('# ---------------------------------------------------------------- thinned out')[0]).encode()).hexdigest()[:10] + '.npz')
    if os.path.exists(at): d = np.load(at); return [d[f'arr_{i}'] for i in range(len(d.files))]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SRC); new = [o for o in bpy.data.objects if o not in old]; o = [o for o in new if o.type == 'MESH'][0]; m = o.data; m.calc_loop_triangles(); t = len(m.loop_triangles)
    P = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', P); W = A(o.matrix_world); P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; F = np.empty(t * 3, int); L = F.copy(); m.loop_triangles.foreach_get('vertices', F); m.loop_triangles.foreach_get('loops', L); U = np.empty(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2)[L].reshape(-1, 3, 2).astype(np.float32)
    i = bpy.data.images[-1]; im = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(im); im = im.reshape(i.size[1], i.size[0], 4)[..., :3]; im = im.reshape(i.size[1] // 2, 2, i.size[0] // 2, 2, 3).mean((1, 3)); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
    [bpy.data.objects.remove(q) for q in new]; P, inv = np.unique(np.round(P, 6), axis=0, return_inverse=True); F = inv.ravel()[F].reshape(-1, 3); V = own(tailbend(P)); n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = e[e[:, 0] < e[:, 1]]; N = normals(V, F)
    s1 = average(n, e, V, 6); s2 = average(n, e, s1, 24); s3 = average(n, e, s2, 90); H = [((a - b) * N).sum(1) for a, b in ((V, s1), (s1, s2), (s2, s3))]; H = np.stack([h / max(1e-9, np.std(h)) for h in H], 1); SN = average(n, e, normals(s3, F), 10)
    # the lie of the hair: the way along which the relief changes least
    h = H[:, 0] + H[:, 1]; g = np.zeros((n, 3))
    for a, b in ((e[:, 0], e[:, 1]), (e[:, 1], e[:, 0])): d = V[b] - V[a]; w = (h[b] - h[a]) / np.maximum((d * d).sum(1), 1e-10); g += np.stack([np.bincount(a, d[:, i] * w, n) for i in range(3)], 1)
    g = unit(g - (g * N).sum(1, keepdims=True) * N); T = average(n, e, np.stack([g[:, i] * g[:, j] for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))], 1), 60)
    out = [V.astype(np.float32), F.astype(np.int32), U, H.astype(np.float32), unit(SN).astype(np.float32), s2.astype(np.float32), T.astype(np.float32), im]; os.makedirs(KEEP, exist_ok=True); np.savez(at, *out); print('[pet] fine model', n, len(F), flush=True); return out

# ---------------------------------------------------------------- thinned out
def model(p): return (p - AT) / S
def regions(p):
    """How much of its detail each place keeps (0 to 1)."""
    q = model(p); d = lambda c, r0, r1: ss(r1, r0, np.linalg.norm(q - A(c), axis=-1)); eyes = np.maximum(*[ss(.050, .025, np.linalg.norm(p - e, axis=-1)) for e in EY]); face = d((.43, .072, .07), .07, .13); paws = np.maximum.reduce([d((.42, -.09, .03), .04, .08), d((.42, .235, .03), .04, .08), d((-.13, -.14, .03), .04, .08) * .7, d((-.13, .30, .03), .04, .08) * .4]); ears = np.maximum(d((.31, -.045, .10), .05, .09), d((.31, .19, .10), .05, .09)) * .7
    ruff = ss(.13, .17, q[:, 0]) * ss(.33, .27, q[:, 0]) * ss(.06, .12, q[:, 2]) * .68; tail = ss(.06, .0, np.linalg.norm(p[:, None] - TAIL, axis=-1).min(-1) - .05) * ss(-.24, -.28, q[:, 0]) * .75; top = ss(.12, .22, q[:, 2]) * .22; under = ss(.03, .012, q[:, 2]) * ss(.30, .2, q[:, 0]) * .5
    return np.clip(np.maximum.reduce([eyes, face, paws, ears, ruff, tail, top]) - under, 0, 1)
def legs(V, F):
    """1 on the forelegs, 0 on head, ears and neck: spreads from sure places and stops at furrows, where one thing touches another."""
    q = model(V); x, y, z = q.T; n = len(V); mid = np.abs(y - .074); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); N = normals(V, F); d = V[e[:, 1]] - V[e[:, 0]]; L = np.maximum(np.linalg.norm(d, axis=1), 1e-7)
    hollow = -((N[e[:, 1]] - N[e[:, 0]]) * d).sum(1) / L; w = np.exp(-np.clip(hollow, 0, 1) * 14) + 1e-4
    axis = np.minimum(*[np.linalg.norm(np.stack([y - (.074 + s * np.interp(x, (.15, .30, .42), (.165, .160, .165))), z - np.interp(x, (.15, .30, .42), (.045, .040, .035))], 1), axis=1) for s in (-1, 1)]); leg = (x > .17) & ((axis < .030) | ((x > .375) & (mid > .115)) | ((mid > .165) & (z < .05))); head = (x > .17) & ((mid < .088) | (z > .115) | ((x > .25) & (mid < .125) & (z > .072)) | ((x < .33) & (z > .095))) & ~leg; fix = leg | head | (x < .02)
    u = np.where(leg, 1.0, np.where(x < .02, .5, 0.0)); u[~fix] = .5; deg = np.bincount(e[:, 0], w, n) + np.bincount(e[:, 1], w, n); mul = lambda a: deg * a - np.bincount(e[:, 0], w * a[e[:, 1]], n) - np.bincount(e[:, 1], w * a[e[:, 0]], n); r = -mul(u); r[fix] = 0; g = r / deg; k = r @ g
    for _ in range(1500):      # conjugate gradients
        h = mul(g); h[fix] = 0; a = k / max(g @ h, 1e-30); u += a * g; r -= a * h; z_ = r / deg; k2 = r @ z_; g = z_ + g * (k2 / k); k = k2
        if k < 1e-9: break
    return u
def part(V, F):
    """The generated ears and ruff have grown onto the forelegs: a thin gap between them, made in a field of distances, so that the head can rise."""
    import openvdb
    from mathutils.kdtree import KDTree
    u = legs(V, F); h = .0035; X = openvdb.createLinearTransform(voxelSize=h); g = openvdb.FloatGrid.createLevelSetFromPolygons(V.astype(np.float32), triangles=F.astype(np.uint32), transform=X, halfWidth=4.0); lo = np.floor(V.min(0) / h).astype(int) - 6; N = np.ceil(V.max(0) / h).astype(int) + 6 - lo; D = np.empty(N, np.float32); g.copyToArray(D, ijk=tuple(int(i) for i in lo)); q = model(V); T = KDTree(len(V)); [T.insert(p, i) for i, p in enumerate(V)]; T.balance()
    for s in (-1, 1):
        a, b = own((.10, .074 + s * .075, -.01)), own((.46, .074 + s * .21, .15)); a, b = np.minimum(a, b), np.maximum(a, b); i0 = np.floor(a / h).astype(int) - lo; i1 = np.ceil(b / h).astype(int) - lo; i0 = np.maximum(i0, 0); i1 = np.minimum(i1, N); sl = tuple(slice(p, r) for p, r in zip(i0, i1)); I = np.stack(np.meshgrid(*[np.arange(p, r) for p, r in zip(i0, i1)], indexing='ij'), -1); P = (I + lo) * h; f = np.full(I.shape[:3], .5); near = D[sl] < 3 * h; f[near] = [u[T.find(p)[1]] for p in P[near]]
        k = near.astype(float); f = f * k
        for _ in range(3):
            for ax in range(3): f = (np.roll(f, 1, ax) + f + np.roll(f, -1, ax)) / 3; k = (np.roll(k, 1, ax) + k + np.roll(k, -1, ax)) / 3
        f = f / np.maximum(k, 1e-6) - .5; G = np.linalg.norm(np.stack(np.gradient(f, h), -1), axis=-1); away = np.abs(f) / np.maximum(G, 1e-3); wide = ss(.13, .19, model(P)[..., 0]) * .0075 - .003; D[sl] = np.maximum(D[sl], wide - away)
    g = openvdb.FloatGrid(background=float(4 * h)); g.copyFromArray(D); v, qd = g.convertToQuads(isovalue=0.0); return (v + lo) * h, qd, u
def thin(V, F, tris):
    """Fewer triangles in steps; the furrow of the shut eyes is filled first, so that open ones can be painted there."""
    me = bpy.data.meshes.new('pet'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('pet', me); bpy.context.scene.collection.objects.link(o); soft = lambda bm, vs, k: [bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(k)]
    def go(n, weigh):
        me = o.data
        if weigh: P = A([v.co for v in me.vertices]); g = o.vertex_groups.new(name='keep'); w = regions(P); [g.add([i], float(1 - .80 * x), 'REPLACE') for i, x in enumerate(w)]
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / sum(len(f.vertices) - 2 for f in me.polygons); m.use_collapse_triangulate = True
        if weigh: m.vertex_group = 'keep'
        q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.vertex_groups.clear(); o.data = q
    go(120000, False); v, f, u = part(A([v.co for v in o.data.vertices]), A([tuple(p.vertices) for p in o.data.polygons])); np.savez(os.path.join(KEEP, 'part.npz'), v=v, f=f, V=A([v.co for v in o.data.vertices]), F=A([tuple(p.vertices) for p in o.data.polygons]), u=u); me = bpy.data.meshes.new('pet'); me.from_pydata(v.tolist(), [], f.tolist()); o.data = me
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); crumbs(bm)
    for e in EY: soft(bm, [v for v in bm.verts if (v.co - Vector(e)).length < .034], 30); soft(bm, [v for v in bm.verts if (v.co - Vector(e)).length < .022], 30)
    bm.verts.index_update(); P = A([v.co for v in bm.verts]); r = regions(P); q = model(P); vs = list(bm.verts); at = legs(P, A([[l.index for l in t] for f in bm.faces for t in ((f.verts[0], f.verts[1], f.verts[2]), (f.verts[0], f.verts[2], f.verts[-1]))])) > .5; soft(bm, [v for v, a, b in zip(vs, r, q) if a < .5], 3); soft(bm, [v for v, b in zip(vs, q) if .005 < b[0] < .145 and b[2] > .075], 60); soft(bm, [v for v, b in zip(vs, q) if .02 < b[0] < .13 and b[2] > .085], 200)      # the stiff edge of the cape behind the shoulders goes
    for v, (x, y, z) in zip(vs, q):      # the throat, flat on the floor and out of sight, gets a round underside for when the head is up
        mid = abs(y - .074)
        if .10 < x < .35 and mid < .16 and z < .12 and not at[v.index]: k = float(ss(.11, .17, x) * ss(.345, .285, x)); r_ = min(1, mid / .130); v.co.z = max(v.co.z, float(own((0, 0, .080 * (1 - math.sqrt(1 - r_ * r_ * .98)) * k))[2])); v.co.y += float((.074 - y) * S * .16 * k * ss(.12, .0, z))
    bm.to_mesh(o.data); bm.free(); go(tris, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0004); bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); [bmesh.ops.delete(bm, geom=list({f for e in bm.edges if len(e.link_faces) == 1 for f in e.link_faces if any(len(q.link_faces) > 2 for q in f.edges)}), context='FACES') for _ in range(3)]; bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces); vol = bm.calc_volume(signed=True); hole = sum(len(e.link_faces) == 1 for e in bm.edges); print('[pet] thinned', len(bm.faces), 'volume', round(vol, 4), 'open edges', hole); assert vol > 0 and hole == 0
    gone = [f for f in bm.faces if f.normal.z < -.80 and max(v.co.z for v in f.verts) < .016 and max(model(A(v.co))[0] for v in f.verts) < .09 and model(A(f.calc_center_median()))[0] > -.36 and np.linalg.norm(TAIL - A(f.calc_center_median()), axis=1).min() > .11]; bmesh.ops.delete(bm, geom=gone, context='FACES'); print('[pet] under the belly', len(gone)); bm.to_mesh(o.data); bm.free(); return o
def crumbs(bm):
    """Only the one big piece stays."""
    seen = set(); isl = []
    for s in bm.verts:
        if s in seen: continue
        st = [s]; seen.add(s); c = [s]
        while st:
            for e in st.pop().link_edges:
                w = e.verts[0] if e.verts[0] not in seen else e.verts[1]
                if w not in seen: seen.add(w); st.append(w); c.append(w)
        isl.append(c)
    isl.sort(key=len); print('[pet] pieces', [len(c) for c in isl][-6:]); bmesh.ops.delete(bm, geom=[w for c in isl[:-1] for w in c], context='VERTS')
def lift(V, F):
    """0 to .5 along the neck, on to 1 over the back of the skull; spread evenly over the skin, the forelegs and the chest on the floor stay."""
    x = model(V)[:, 0]; limb = (legs(V, F) > .5) & (x > .13)
    s = ((V - NECK) @ (SKULL - NECK)) / ((SKULL - NECK) @ (SKULL - NECK)); w = .5 * ss(-.10, 1.02, s) + .5 * ss(.88, 1.42, s); w = w * (1 - ss(.31, .15, x) * ss(.10, .02, model(V)[:, 2])); w = np.where(limb, 0, w); fixed = limb | (s < -.10) | (s > 1.45); n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); t = w.copy(); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    for _ in range(14): a = (np.bincount(e[:, 0], w[e[:, 1]], n) + np.bincount(e[:, 1], w[e[:, 0]], n)) / deg; w = np.where(fixed, t, .5 * a + .5 * w)
    return w, limb

# ---------------------------------------------------------------- the coat
RGB = lambda *c: A(c, float) / 255; mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]; WHITE = RGB(226, 216, 199)
class Coat:
    """Reads the fine model wherever a point of the thinned one lies over it."""
    def __init__(s):
        s.V, s.F, s.U, s.H, s.N, s.R, s.T, s.im = fine(); s.tree = BVHTree.FromPolygons(s.V.tolist(), s.F.tolist()); z = np.load(os.path.join(KEEP, 'part.npz')); s.sure = [BVHTree.FromPolygons(z['V'].tolist(), z['F'][k].tolist()) for k in ((lambda q: (q <= .5, q > .5))(z['u'][z['F']].mean(1)))]
    def find(s, P, N, limb=None, reach=.022):
        """Face and place on the fine model for points P that look along N; where the gap was cut, the nearest place of the same limb."""
        f = np.zeros(len(P), int); Q = P.copy(); own_ = np.ones(len(P), bool)
        for i, (p, n) in enumerate(zip(P, N)):
            p, n = Vector(p), Vector(n); h = s.tree.ray_cast(p + n * reach, -n, reach * 1.8)
            if h[0] is None or h[1].dot(n) < .1 or (h[0] - p).length > .012: h = s.tree.find_nearest(p); own_[i] = h[3] < .006 and h[1].dot(n) > -.2
            f[i] = h[2]; Q[i] = h[0]
            if limb is not None and .13 < (p[0] - AT[0]) / S < .47 and own_[i]: a, b = [s.sure[k].find_nearest(h[0])[3] for k in (int(limb[i]), 1 - int(limb[i]))]; own_[i] = a < b + .001
        if limb is not None:
            for i in np.nonzero(~own_)[0]: q = s.sure[int(limb[i])].find_nearest(Vector(P[i]))[0]; h = s.tree.find_nearest(q); f[i] = h[2]; Q[i] = h[0]
        return f, Q, own_
    def paint(s, P, N, limb=None, reach=.022):
        f, Q, sure = s.find(P, N, limb, reach); t = s.F[f]; a, b, c = [s.V[t[:, i]].astype(float) for i in range(3)]; n = np.cross(b - a, c - a); d = np.maximum((n * n).sum(1), 1e-20); u = (np.cross(c - b, Q - b) * n).sum(1) / d; v = (np.cross(a - c, Q - c) * n).sum(1) / d; w = np.clip(np.stack([u, v, 1 - u - v], 1), 0, 1); w /= w.sum(1, keepdims=True); at = lambda x: (x[t] * w[..., None]).sum(1)
        uv = (s.U[f] * w[..., None]).sum(1) * s.im.shape[0] - .5; i = np.floor(uv).astype(int); r = uv - i; g = lambda x, y: s.im[np.clip(i[:, 1] + y, 0, len(s.im) - 1), np.clip(i[:, 0] + x, 0, len(s.im) - 1)] / 255.; col = (g(0, 0) * (1 - r[:, :1]) + g(1, 0) * r[:, :1]) * (1 - r[:, 1:]) + (g(0, 1) * (1 - r[:, :1]) + g(1, 1) * r[:, :1]) * r[:, 1:]
        H = np.clip(at(s.H), -2.6, 2.6) * sure[:, None]; n = unit(at(s.N)); M = at(s.T); L = np.zeros((len(P), 3, 3))
        for k, (x, y) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))): L[:, x, y] = L[:, y, x] = M[:, k]
        lie = np.linalg.eigh(L + 9 * n[:, :, None] * n[:, None, :])[1][:, :, 0]; return s.coat(P, unit(N), col, H, lie, limb if limb is not None else np.zeros(len(P), bool), sure)
    def coat(s, p, n, c, H, v, limb, sure):
        q = model(p); x, y, z = q.T; mid = np.abs(y - .074); J = noise(p * 14, 5) - .5; lum = c @ A((.30, .59, .11)); sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), .02); red = ss(.30, .62, sat)
        c = lum[:, None] + (c - lum[:, None]) * (1 - .30 * red)[:, None]; c = c * mix(A((1., 1., 1.)), A((.93, 1.02, 1.05)), red); ear = ss(.075, .095, mid) * ss(.255, .275, x) * ~limb
        back = ss(.15, .235, z + .05 * J + .010 * H[:, 1]) * ss(.19, .13, x + .06 * J) * ss(-.43, -.36, x) * red; c = c * (1 - .42 * back)[:, None]; low = np.maximum(ss(.12, -.30, n[:, 2] + .5 * J) * ss(.115, .095, mid), ss(.31, .28, x) * ss(.15, .13, mid)) * ss(.09, .15, x) * (1 - ear) * ~limb * ss(.455, .44, x) * ss(.115, .080, z + .04 * J) * np.where(x > .33, ss(.03, .015, z), 1); c = mix(c, WHITE * .97, low * .95)
        TAN = RGB(119, 78, 52); lum = c @ A((.30, .59, .11)); tint = (.55 + .45 * lum[:, None] / .50) * TAN; hip = ss(.040, .085, z + .03 * J) * ss(-.07, -.13, x) * ss(-.150, -.125, y) * ss(-.455, -.44, x) * (1 - red); D = np.linalg.norm(p[:, None] - TAIL, axis=-1).argmin(1); root = ((x < -.44) | (y < -.15)) * ss(8.5, 2.5, D + 2 * J); c = mix(c, tint, np.maximum(hip, root * (1 - red)) * .85)
        c = mix(c, (.80 + (lum[:, None] - .80) * .45) * WHITE / .84, limb * ss(.17, .25, x + .10 * J) * .85); down = np.stack([-1 + 0 * x, 1.1 * (noise(p * 26, 61) - .5) + 3 * (y - .074), 0 * x - .25], 1); down = unit(down - (down * n).sum(1, keepdims=True) * n); v = np.where((low > .5)[:, None], down, v)
        band = np.exp(-(np.maximum(np.abs(x - .070) - .045, 0) / .028) ** 2) * ss(.06, .10, z) * ss(.22, .38, sat) * ~limb; c = mix(c, (1 - .42 * back)[:, None] * RGB(118, 74, 47) * (.85 + .4 * lum[:, None]), band * .9); c = mix(c, RGB(60, 43, 37), ear * ~sure * .95); cape = np.exp(-((x - .070) / .062) ** 2) * ss(.09, .13, z); H = H * (1 - .95 * cape)[:, None]; nose = ss(.447, .455, x) * ss(.050, .056, z) * ss(.034, .030, mid) * ss(.36, .28, c.max(-1))
        a = hairs(p, v, n, .0017, .013, 1); b = hairs(p, v, n, .0052, .026, 2, 11); g = hairs(p, v, n, .017, .050, 3, 9); soft = 1 - .82 * nose - .35 * ss(.40, .43, x) * (1 - nose); hair = 1 + soft * (.34 * (a - .5) + (.24 - .10 * low) * (b - .5) + (.18 - .12 * low) * (g - .5) + .55 * low * (hairs(p, v, n, .0075, .016, 7, 7) - .5)); deep = 1 + .065 * H[:, 0] + .085 * H[:, 1] + .045 * H[:, 2]
        tone = 1 + soft[:, None] * (b - .5)[:, None] * A((.05, 0, -.07)); return np.clip(c * tone * (hair * np.clip(deep, .45, 1.35))[:, None] * 1.06, 0, 1)
def eyeball(c, X, Y, state):
    """Paints an eye that is half (1) or wide open (2) over the shut one; X, Y: 1 is half its width."""
    if not state: return c
    low = -.30 - .22 * (1 - X * X); up = (-.05 + .28 * (1 - X * X), .10 + .56 * (1 - X * X))[state - 1]; inside = (np.abs(X) < 1.02) & (Y > low) & (Y < up); rim = np.exp(-(np.minimum(np.abs(Y - low), np.abs(Y - up)) / .11) ** 2) * ss(1.25, .95, np.abs(X)); c = c * (1 - .86 * rim)[:, None]
    R = np.hypot(X, Y - .02); b = mix(RGB(96, 70, 56) * np.ones(c.shape), RGB(78, 44, 22), ss(.86, .78, R)); b = mix(b, RGB(116, 70, 32), ss(.74, .52, R) * ss(.30, .48, R) * ss(.3, -.5, Y)); b = mix(b, RGB(10, 8, 9), ss(.42, .36, R)); b = b * (1 - .55 * ss(up - .30, up, Y))[:, None]; b = mix(b, RGB(255, 252, 244), ss(.13, .08, np.hypot(X + .20, Y - .22))); return np.where(inside[:, None], b, c)
def axes(d): ax = unit(np.cross(A((0, 0, 1.)), d)); return ax, unit(np.cross(d, ax))
def islands(F, uv):
    """Number of the island each triangle belongs to."""
    par = np.arange(len(F)); seen = {}
    def top(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i, (f, u) in enumerate(zip(F, np.round(uv, 6))):
        for v, q in zip(f, u):
            k = (v, *q)
            if k in seen: par[top(i)] = top(seen[k])
            else: seen[k] = i
    return np.unique([top(i) for i in range(len(F))], return_inverse=True)[1]
def charts(V, F, eye, n=46):
    """Patches of skin that each look roughly one way and hang together, grown from seeds; the eyes are patches of their own."""
    import heapq
    N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(N, axis=1); N = unit(N); c = V[F].mean(1); own_ = {}; nb = [[] for _ in F]
    for i, f in enumerate(F):
        for a, b in zip(f, np.roll(f, -1)):
            k = (min(a, b), max(a, b)); [(nb[i].append(j), nb[j].append(i)) for j in own_.get(k, [])]; own_.setdefault(k, []).append(i)
    free = np.nonzero(eye < 0)[0]; seeds = [free[0]]; d = np.full(len(F), 9.0)
    for _ in range(n - 1): d = np.minimum(d, np.linalg.norm(c - c[seeds[-1]], axis=1) + .16 * (1 - N @ N[seeds[-1]])); seeds.append(free[d[free].argmax()])
    A_ = N[seeds].copy(); M = c[seeds].copy()
    for turn in range(14):
        lab = np.where(eye >= 0, n + eye, -1); heap = [(0.0, int(s), k) for k, s in enumerate(seeds)]
        while heap:
            _, i, k = heapq.heappop(heap)
            if lab[i] >= 0: continue
            lab[i] = k; [heapq.heappush(heap, (float((1 - N[j] @ A_[k]) + .8 * np.linalg.norm(c[j] - M[k]) ** 2 * 8), j, k)) for j in nb[i] if lab[j] < 0]
        for k in range(n):
            q = lab == k; w = ar[q][:, None]; A_[k] = unit((N[q] * w).sum(0)); M[k] = (c[q] * w).sum(0) / w.sum(); j = np.nonzero(q)[0]; seeds[k] = j[((1 - N[q] @ A_[k]) + 6 * np.linalg.norm(c[q] - M[k], axis=1) ** 2).argmin()]
    return lab
def unwrap(o, eye):
    """Coat without the eyes: larger pictures for the face and the paws, small ones for what lies below."""
    me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; edit = lambda *f: (bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT'), [g() for g in f], bpy.ops.object.mode_set(mode='OBJECT')); me.uv_layers.new(name='UVMap'); F = A([tuple(f.vertices) for f in me.polygons]); V = A([v.co for v in me.vertices]); lab = charts(V, F, eye); fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    for turn in range(14):      # a patch that folds over itself is cut in two, across the way in which it bends most
        by = {}; [by.setdefault(k, set()).add(int(lab[f.index])) for f in me.polygons for k in f.edge_keys]; [setattr(e, 'use_seam', len(by[e.key]) > 1) for e in me.edges]; edit(lambda: bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002)); uv = A([[me.uv_layers.active.data[l].uv[:] for l in f.loop_indices] for f in me.polygons]); idx, W = raster(uv, 3000); got = np.bincount(idx[(idx >= 0) & (W.min(-1) >= 0)], minlength=len(F)); e = uv[:, 1:] - uv[:, :1]; a = (e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]) / 2 * 3000 ** 2; bad = ((a < 0) | (got < .88 * a - 3)) & (eye < 0); print('[pet] folded', int(bad.sum()), 'in', len(set(lab[bad])), 'of', lab.max() + 1)
        if not bad.any() or turn == 13: break
        for k in set(lab[bad]):
            q = np.nonzero(lab == k)[0]
            if len(q) < 3: continue
            x = np.concatenate([fn[q] * .10, V[F[q]].mean(1)], 1); x = x - x.mean(0); u = np.linalg.svd(x, full_matrices=False)[2][0]; h = x @ u > 0
            if bad[q].sum() <= 2: h = bad[q]
            lab[q[h]] = lab.max() + 1
    edit(lambda: bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002), lambda: bpy.ops.uv.average_islands_scale()); get = lambda: A([[me.uv_layers.active.data[l].uv[:] for l in f.loop_indices] for f in me.polygons]); uv = get(); isl = islands(F, uv); c = model(V[F].mean(1)); N = normals(V, F)[F].mean(1); d = lambda q, r0, r1: ss(r1, r0, np.linalg.norm(c - A(q), axis=1)); ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    e = uv[:, 1:] - uv[:, :1]; au = e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]; r = np.sqrt(np.abs(au) / ar); r = r / np.median(r); print('[pet] islands', isl.max() + 1, 'turned over', int((au < 0).sum()), 'density', np.percentile(r, [1, 10, 90, 99]).round(2))
    want = 1 + .75 * d((.42, .072, .09), .09, .16) + .30 * np.maximum(d((.42, -.09, .03), .05, .10), d((.42, .235, .03), .05, .10)) - .55 * ss(-.5, -.8, N[:, 2]) * ss(.03, .01, c[:, 2]) * (c[:, 0] < .33)
    for i in range(isl.max() + 1): k = isl == i; m = uv[k].reshape(-1, 2).mean(0); uv[k] = m + (uv[k] - m) * ((want[k] * ar[k]).sum() / max(ar[k].sum(), 1e-12))
    uv[eye >= 0] = 0
    for f, q in zip(me.polygons, uv):
        for l, u in zip(f.loop_indices, q): me.uv_layers.active.data[l].uv = u
    edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.004, shape_method='CONCAVE')); return get(), isl
def hidden(V, F, fn, L, limb):
    """Faces that lie in the dark while it sleeps and come to light when the head is up: throat, chin, the inside of ears and legs."""
    T = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = np.random.default_rng(4); D = unit(g.normal(size=(48, 3))); c = V[F].mean(1); x = model(c)[:, 0]; todo = (x > .12) & (x < .47) & ((L[F].max(1) > .05) | limb[F].any(1)); out = np.zeros(len(F), bool)
    for i in np.nonzero(todo)[0]:
        d = D * np.sign(D @ fn[i])[:, None]; o = Vector(c[i] + fn[i] * .002); see = 0
        for q in d:
            if q[2] < 0 and o.z - .004 < -q[2] * .5: continue      # the floor
            see += T.ray_cast(o, Vector(q), .5)[0] is None
        out[i] = see < 5
    print('[pet] hidden while asleep', int(out.sum())); return out
def relight(o):
    """Hidden faces (blue .25) would keep the dark of the floor under the raised head: on the light map all their corners go to one spot of the lit coat, so they take no room there. After the places on the light map are given."""
    me = o.data; C = me.color_attributes[0].data; U = me.uv_layers['lm'].data; hid, lit = [], []
    [(hid if .1 < C[f.loop_start].color[2] < .4 else lit if C[f.loop_start].color[2] < .1 else []).append(f) for f in me.polygons]
    if not hid: return
    co = lambda f: A(f.center); mid = np.mean([co(f) for f in hid], 0); near = [f for f in lit if .25 < C[f.loop_start].color[0] < .8 and .05 < f.normal.z < .45 and f.area > 2e-5]; f = min(near, key=lambda f: np.linalg.norm(co(f) - mid)); u = np.mean([U[l].uv[:] for l in f.loop_indices], 0); [setattr(U[l], 'uv', u) for h in hid for l in h.loop_indices]; print('[pet] lit from', np.round(co(f), 2), len(hid))
def build(tris=5900, path=None):
    """Returns v, faces, uv per corner, light uv (metres), colour per corner, normals, and writes the coat."""
    f = fine(); o = thin(f[0], f[1], tris); V = A([v.co for v in o.data.vertices]); F = A([tuple(p.vertices) for p in o.data.polygons]); N = normals(V, F); c = V[F].mean(1); fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); eye = np.full(len(F), -1)
    for i, (e, d) in enumerate(zip(EY, ED)): ax, ay = axes(d); q = V[F] - e; r = np.maximum(np.abs(q @ ax), np.abs(q @ ay)).max(1); eye[(np.linalg.norm(c - e, axis=1) < .030) & (fn @ d > .30) & (r < EH * .97)] = i
    uv, isl = unwrap(o, eye); bpy.data.objects.remove(o); L, limb = lift(V, F); q = model(V); x, y, z = q.T; mid = np.abs(y - .074)
    e = uv[:, 1:] - uv[:, :1]; au = np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]); e = V[F]; ar = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); LM = np.zeros(uv.shape)
    H = 1 - TOP / TEX; ink = uv[eye < 0].reshape(-1, 2); lo, hi = ink.min(0), ink.max(0); print('[pet] coat uses', round(float(au[eye < 0].sum() / 2 / np.prod(hi - lo)), 2), 'of its picture'); uv = (uv - lo) / (hi - lo) * A((1 - 4 / TEX, H - 4 / TEX)) + 2 / TEX
    for i in range(isl.max() + 1):
        k = (isl == i) & (eye < 0)
        if k.any(): u = uv[k] * A((hi - lo)) / A((1 - 4 / TEX, H - 4 / TEX)); u = u - u.reshape(-1, 2).min(0); LM[k] = u * math.sqrt(ar[k].sum() / max(au[k].sum(), 1e-12)) + A((3 * (i % 40), 3 * (i // 40)))
    for i, (e, d) in enumerate(zip(EY, ED)): ax, ay = axes(d); k = eye == i; g = V[F[k]] - e; g = np.stack([g @ ax, g @ ay], -1); uv[k] = ((g / EH * .5 + .5) * .96 * EYE + A((i * EYE + 2, TEX - TOP + 16))) / TEX; LM[k] = g + A((3 * i + 1, -4)); print('[pet] eye', i, k.sum(), 'faces')
    # weights
    D = np.linalg.norm(V[:, None] - TAIL, axis=-1); t = D.argmin(1) / (len(TAIL) - 1); tl = ss(.10, .95, t) * (D.min(1) < .15) * ((x < -.42) | ((x < -.17) & (y < -.13 - .3 * (x + .3)))); br = .5 + .5 * np.exp(-((x + .05) / .20) ** 2) * ss(.05, .16, z) * (1 - np.minimum(1, L * 4)); ear = ss(.078, .10, mid) * ss(.255, .285, x) * ss(.40, .37, x) * ss(.15, .06, z) * ~limb; br = np.where(ear > 0, .5 - .5 * ear * np.where(y > .074, 1, .8), br); C = np.stack([L, tl, 0 * L, br], -1)[F]; C[eye >= 0, :, 2] = 1; C[hidden(V, F, fn, L, limb) & (eye < 0), :, 2] = .25
    if path:
        import cv2
        K_ = Coat(); img = np.zeros((TEX, TEX, 3)); flat = uv.copy(); flat[eye >= 0] = -9; idx, W = raster(flat, TEX); k = idx >= 0; t = F[idx[k]]; w = np.clip(W[k], 0, 1)[:, :, None]; w = w / w.sum(1, keepdims=True); p = (V[t] * w).sum(1); n = unit((N[t] * w).sum(1)); print('[pet] texels', len(p), flush=True); m = (limb[t] * w[..., 0]).sum(1) > .5; img[k] = K_.paint(p, n, m)
        for _ in range(6):      # the coat runs on past the edges of its islands
            s_ = [np.roll(a, r, ax) for ax in (0, 1) for r in (1, -1) for a in (img * k[..., None], k[..., None] * 1.)]; full = sum(s_[1::2])[..., 0]; g = ~k & (full > 0); img[g] = (sum(s_[0::2])[g] / full[g][:, None]); k = k | g
        img[~k] = img[k].mean(0)
        X, Y = [a.ravel() for a in np.meshgrid(np.arange(EYE), np.arange(EYE))]; a = ((X + .5 - 2) / (EYE * .96) - .5) * 2 * EH; b = ((Y + .5) / (EYE * .96) - .5) * 2 * EH
        for i, (e, d) in enumerate(zip(EY, ED)):
            ax, ay = axes(d); p = e + ax * a[:, None] + ay * b[:, None]; hit = [K_.tree.ray_cast(Vector(r + d * .05), Vector(-d)) for r in p]; p = A([h[0][:] if h[0] else r for h, r in zip(hit, p)]); sh = K_.paint(p, np.broadcast_to(d, p.shape).copy(), None, .004)
            for s_ in range(3): x0 = (i + 2 * s_) * EYE; y0 = TEX - TOP + 16; img[y0:y0 + EYE, x0:x0 + EYE] = eyeball(sh, a / .0150, b / .0150, s_).reshape(EYE, EYE, 3)
        cv2.imwrite(path, (np.concatenate([np.clip(img, 0, 1)[::-1, :, ::-1], np.ones((TEX, TEX, 1))], -1) * 255 + .5).astype(np.uint8)); print('[pet] coat', path)
    print('[pet] triangles', len(F), 'light patch', round(float(ar.sum() / 2), 2), 'm2', flush=True); return V, F, uv, LM, C, N

def main():
    import json, hub_cosy as Y
    from hub_fort import read
    from hub_hq import finish
    hut = os.path.join(Y.HUB, 'HutFine.fbx'); bpy.ops.wm.read_factory_settings(use_empty=True); fine_ = read(hut); coll = bpy.context.scene.collection; [bpy.data.objects.remove(fine_.pop(n)) for n in ('HutFineCorner_Pet', 'HutFineCorner_Pet_Far')]
    Y.dog(); pet = finish('HutFineCorner_Pet', Y.new.pop(('Corner', 'Pet')), coll, bpy.data.materials.new('HutPet')); Y.WR.DENS = 85 / 2048; Y.place(fine_, {}, pet); relight(pet); fine_['HutFineCorner_Pet'] = pet; fine_['HutFineCorner_Pet_Far'] = Y.farpet(pet)
    Y.B.export_fbx(sorted(fine_.values(), key=lambda o: o.name), hut); p = os.path.join(Y.HUB, 'cosy.json'); d = json.load(open(p)); d['dog'] = Y.dogplace(pet); json.dump(d, open(p, 'w'), indent=1); print('[pet]', d['dog'], {n: len(o.data.polygons) for n, o in fine_.items() if '_Pet' in n})
if __name__ == '__main__': main()
