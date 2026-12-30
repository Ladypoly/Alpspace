"""Dragon's Rest: the fillings of dragon_mend.py as wind-blown snow: the ground itself is raised to them, so that what is ridden is what is seen. Run by dragon_mend.py inside its names.
DRIFTS: one list of triangles (Unity metres, straight course) for each drift; CAP: triangles of snow that lies on top of a bone.
Corner colour "Drift" of a raised piece: r how much of the baked sun, g how much of the baked shade is left there; b how much old ice shows; the shader takes r and g until a bake has seen the drifts (DRIFTS_BAKED in DragonKit.hlsl)."""
import os
STEP_, FINE_, FALL_ = .25, .95, 1.45  # raster; longest edge in a drift; how steeply its open ends run out


def raster_(tris_):
    """What a drift adds to the ground, on a raster: x0, z0, heights."""
    P = np.array(tris_)
    x0, z0 = P[..., 0].min() - 7, P[..., 2].min() - 7
    X, Z = np.arange(x0, P[..., 0].max() + 7, STEP_), np.arange(z0, P[..., 2].max() + 7, STEP_)
    T = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), [(i, i + 1, i + 2) for i in range(0, len(P) * 3, 3)])
    top, A, C = P[..., 1].max() + 5, *np.meshgrid(X, Z)
    base, H = vc.terrain(A, C), np.zeros(A.shape)
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            h = T.ray_cast(Vector((A[i, j], top, C[i, j])), Vector((0, -1, 0)))[0]
            H[i, j] = 0 if h is None else max(0, h.y - base[i, j])
    for _ in range(40):  # open ends run out like loose snow
        was = H
        for a, b_ in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            H = np.maximum(H, np.roll(was, (a, b_), (0, 1)) - FALL_ * STEP_ * math.hypot(a, b_))
    k = np.array([1, 4, 6, 4, 1.0]) / 16
    for _ in range(2):  # a soft crest and a soft foot
        H = sum(w * np.roll(H, i - 2, 0) for i, w in enumerate(k))
        H = sum(w * np.roll(H, i - 2, 1) for i, w in enumerate(k))
    H[[0, 1, -1, -2]] = 0
    H[:, [0, 1, -1, -2]] = 0
    return x0, z0, np.where(H < .02, 0, H)


R_ = [raster_(t) for t in DRIFTS]


def rise_(x, z):
    out = np.zeros(len(x))
    for x0, z0, H in R_:
        a, b_ = (z - z0) / STEP_, (x - x0) / STEP_
        ok = (a > 0) & (b_ > 0) & (a < H.shape[0] - 1.001) & (b_ < H.shape[1] - 1.001)
        i, j = a[ok].astype(int), b_[ok].astype(int)
        s, t = a[ok] - i, b_[ok] - j
        out[ok] = np.maximum(out[ok], (H[i, j] * (1 - s) + H[i + 1, j] * s) * (1 - t) + (H[i, j + 1] * (1 - s) + H[i + 1, j + 1] * s) * t)
    return out


def geo_(me):
    v, n, f = np.empty(len(me.vertices) * 3), np.empty(len(me.corner_normals) * 3), np.empty(len(me.loops), int)
    me.vertices.foreach_get("co", v)
    me.corner_normals.foreach_get("vector", n)
    me.loops.foreach_get("vertex_index", f)
    v, n = v.reshape(-1, 3), n.reshape(-1, 3)
    vn = np.zeros_like(v)
    vn[f] = n
    return v, vn, f.reshape(-1, 3)


def fresh_(v, f):
    """Smooth normals, corners weighted by their angle."""
    out = np.zeros_like(v)
    p = v[f]
    fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9
    for k in range(3):
        a, b_ = p[:, (k + 1) % 3] - p[:, k], p[:, (k + 2) % 3] - p[:, k]
        c_ = np.arccos(np.clip((a * b_).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b_, axis=1) + 1e-9), -1, 1))
        np.add.at(out, f[:, k], fn * c_[:, None])
    return out


def beside_(x, z):
    """Under the old snow against a pier the light map is dark: what lies there now is lit like the ground just beside it, drawn in without a jump."""
    x, z = x.copy(), z.copy()
    for _, _, _, a, b_, o in PIER_SNOW:
        f, l_ = (b_ - a) * [1, 0, 1], np.linalg.norm((b_ - a) * [1, 0, 1])
        f = f / l_
        t, d_ = (x - a[0]) * f[0] + (z - a[2]) * f[2], (x - a[0]) * o[0] + (z - a[2]) * o[2]
        w = np.clip((np.minimum(t, l_ - t) + 3.2) / 2.2, 0, 1) * ((d_ > -1.2) & (d_ < 3.6))
        go = (np.maximum(d_, 3.0 + .16 * np.maximum(d_, 0)) - d_) * w
        x, z = x + go * o[0], z + go * o[2]
    return x, z


tile_ = dict(tiles)
hit_ = sorted({i for x0, z0, H in R_ for i in range(chunk(z0 + 5), chunk(z0 + H.shape[0] * STEP_ - 5) + 1)} | {chunk(np.mean([q[1][2] for q in CAP]))} if CAP else set())
work_, was_ = {}, sum(len(tile_[i].data.polygons) for i in hit_)
for i in hit_:
    bm = bmesh.new()
    bm.from_mesh(tile_[i].data)
    for lay in list(bm.loops.layers.float_vector.values()):
        pass
    for _ in range(5):  # halved until they are fine enough; the same edge of two neighbours is always cut alike
        E_ = [e for e in bm.edges if e.calc_length() > FINE_]
        M_ = np.array([[-(e.verts[0].co.x * (1 - t) + e.verts[1].co.x * t), -(e.verts[0].co.y * (1 - t) + e.verts[1].co.y * t)] for e in E_ for t in (.1, .3, .5, .7, .9)])
        on_ = (rise_(M_[:, 0], M_[:, 1]) > 0).reshape(-1, 5).any(1)
        if not on_.any():
            break
        bmesh.ops.subdivide_edges(bm, edges=[e for e, q in zip(E_, on_) if q], cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    me = bpy.data.meshes.new("raw")
    bm.to_mesh(me)
    bm.free()
    work_[i] = me
key_ = lambda v: [tuple(q) for q in np.round(v * [1, 1, 0] / .004).astype(int)[:, :2].tolist()]
data_, total_, touched_ = {}, {}, set()
for i, me in work_.items():
    v, vn, f = geo_(me)
    v2 = v.copy()
    h = rise_(-v[:, 0], -v[:, 1])
    v2[:, 2] += h
    n0, n1 = fresh_(v, f), fresh_(v2, f)
    data_[i] = [v, vn, f, v2, h, key_(v)]
    for k, a, b_ in zip(data_[i][5], n0, n1):
        q = total_.setdefault(k, [np.zeros(3), np.zeros(3)])
        q[0] += a
        q[1] += b_
    touched_ |= {data_[i][5][k] for t in f[(h[f] > 0).any(1)] for k in t}
near_ = BVHTree.FromPolygons(np.concatenate([d[3] for d in data_.values()]).tolist(), np.concatenate([d[2] + o for d, o in zip(data_.values(), np.cumsum([0] + [len(d[3]) for d in data_.values()][:-1]))]).tolist())
flat_ = BVHTree.FromPolygons(np.concatenate([d[0] for d in data_.values()]).tolist(), np.concatenate([d[2] + o for d, o in zip(data_.values(), np.cumsum([0] + [len(d[0]) for d in data_.values()][:-1]))]).tolist())
S0_ = np.array(TO_SUN)
rays_ = [Vector(S0_ + np.array(q)) for q in ((0, 0, 0), (.05, .04, .02), (-.05, -.04, .02), (0, 0, .06), (0, 0, -.03))]
sees_ = lambda T, p: np.mean([T.ray_cast(p + r * .06 + Vector((0, 0, .05)), r, 60)[0] is None for r in rays_])
unit_ = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
for i, (v, vn, f, v2, h, ks) in data_.items():
    N1, N0 = vn.copy(), unit_(vn)
    C = np.ones((len(v), 4))
    zone = rise_near = np.zeros(len(v), bool)
    for x0, z0, H in R_:
        zone = zone | ((-v[:, 0] > x0 - 14) & (-v[:, 0] < x0 + H.shape[1] * STEP_ + 14) & (-v[:, 1] > z0 - 14) & (-v[:, 1] < z0 + H.shape[0] * STEP_ + 6))
    for k in np.where(zone)[0]:
        if ks[k] in touched_:
            a, b_ = unit_(total_[ks[k]][0]), unit_(total_[ks[k]][1])
            N1[k] = unit_(N0[k] + b_ - a)
            if h[k] > .3:
                N1[k] = b_
        old, new = max(N0[k] @ S0_, .05), max(N1[k] @ S0_, 0)
        s0, s1 = sees_(flat_, Vector(v[k])), sees_(near_, Vector(v2[k]))
        C[k, 0] = np.clip(new / old * (1 if s0 < .2 else min(1, s1 / s0)), 0, 1)
        C[k, 2] = np.clip(1 - h[k] * 2.5, 0, 1)  # new snow lies on old ice
        C[k, 1] = np.clip((.75 + .35 * N1[k][2]) / (.75 + .35 * N0[k][2]) * (1 - .10 * min(1, h[k])), .5, 1)
    o = tile_[i]
    me = work_[i]
    lx, lz = beside_(-v[:, 0], -v[:, 1])
    gone_ = np.hypot(lx + v[:, 0], lz + v[:, 1]) > .001
    if gone_.any() and not os.environ.get("DRAGON_BAKE"):  # before the next light bake: DRAGON_BAKE=1, then every spot has a place of its own again
        q = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers["Light"].data.foreach_get("uv", q)
        q, li = q.reshape(-1, 2), f.ravel()
        new_ = np.stack([warp(lx - vc.centre(lz)), .01 + .98 * np.clip((lz - ZB - i * CH + 1.5) / (CH + 3), 0, 1)], 1)
        q[gone_[li]] = new_[li][gone_[li]]
        me.uv_layers["Light"].data.foreach_set("uv", q.ravel())
    me.vertices.foreach_set("co", v2.ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices(unit_(N1).tolist())
    me.color_attributes.new("Drift", "FLOAT_COLOR", "CORNER").data.foreach_set("color", C[f.ravel()].astype(np.float32).ravel())
    for m_i in range(len(o.data.materials)):
        me.materials.append(o.data.materials[m_i]) if len(me.materials) <= m_i else None
    name_ = o.data.name
    o.data.name = name_ + "_was"
    me.name = name_
    o.data = me
if CAP:  # snow on top of a bone: a piece of its own in the same mesh, coloured and lit like a clean sunny patch of snow near it
    P = np.array(CAP)
    i = chunk(P[..., 2].mean())
    im = bpy.data.images.load(str(ROOT / f"Assets/Alpspace/Dragon/Light/Ground_{i:02d}_final.hdr"))
    A = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], -1)[..., :3]
    uv_ = lambda x, z: np.stack([warp(x - vc.centre(z)), .01 + .98 * np.clip((z - ZB - i * CH + 1.5) / (CH + 3), 0, 1)], -1)
    w, d = np.ptp(P[..., 0]), np.ptp(P[..., 2])
    best = None
    for z in np.arange(ZB + i * CH + 3, ZB + i * CH + CH - d - 3, 2.0):
        for x in np.arange(-70, 70 - w, 2.0) + float(vc.centre(z)):
            X, Z = np.meshgrid(np.linspace(x, x + w, 9), np.linspace(z, z + d, 9))
            q = uv_(X, Z)
            a = A[np.clip((q[..., 1] * A.shape[0]).astype(int), 0, A.shape[0] - 1), np.clip((q[..., 0] * A.shape[1]).astype(int), 0, A.shape[1] - 1)]
            bad = a.std((0, 1)).sum() / a.mean() + np.asarray(vc.ice(X, Z)).mean() * 3 + np.asarray(vc.paint(X, Z)).mean() * 3 + (rise_(X.ravel(), Z.ravel()) > 0).mean() * 9 + max(0, 1.1 - a[..., 0].mean())
            if best is None or bad < best[0]:
                best = (bad, x, z, a.mean((0, 1)).round(2).tolist())
    say("snow on the bone lit like", best)
    off = np.array([best[1] - P[..., 0].min(), 0, best[2] - P[..., 2].min()])
    V_, inv = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True)
    F_ = inv.reshape(-1, 3)
    n = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]])
    F_ = np.where((n[:, 1] > 0)[:, None], F_, F_[:, ::-1])
    e_ = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]])  # as the faces run round
    have = {tuple(q) for q in e_.tolist()}
    rim_ = [q for q in e_.tolist() if (q[1], q[0]) not in have]
    ring = {}
    for a, b_ in rim_:
        ring.setdefault(a, []).append(b_)
        ring.setdefault(b_, []).append(a)
    for _ in range(6):  # no steps along its edge
        was = V_.copy()
        for k, q in ring.items():
            V_[k] = was[k] * .5 + was[q].mean(0) * .5
    down, mid = {}, {k: [] for k in ring}
    for t in F_:
        for k in t:
            if k in mid:
                mid[k] += [V_[q] for q in t]
    more = []
    for k in ring:  # and it hangs over the edge like snow does, down into the bone or round its own thickness
        d = (np.mean(mid[k], 0) - V_[k]) * [1, 0, 1]
        d = d / (np.linalg.norm(d) + 1e-6)
        down[k] = [len(V_) + len(more), len(V_) + len(more) + 1]
        more += [V_[k] - d * .22 - [0, .45, 0], V_[k] + d * .5 - [0, 2.4, 0]]
    V_ = np.concatenate([V_, more])
    F_ = np.concatenate([F_] + [[[b_, a, down[a][0]], [b_, down[a][0], down[b_][0]], [down[b_][0], down[a][0], down[a][1]], [down[b_][0], down[a][1], down[b_][1]]] for a, b_ in rim_])
    b_co = B(V_)
    Nn = unit_(fresh_(b_co, F_[:, ::-1]))
    src = np.array([unit_(np.array([-(vc.terrain(x + .5, z) - vc.terrain(x - .5, z)), 1, -(vc.terrain(x, z + .5) - vc.terrain(x, z - .5))], float).ravel()) for x, z in (V_ + off)[:, [0, 2]]])
    C = np.ones((len(V_), 4))
    C[:, 2] = 0
    C[:, 0] = np.clip((Nn @ S0_).clip(0) / np.clip(B(src) @ S0_, .05, 9), 0, 1)
    me = bpy.data.meshes.new("cap")
    me.from_pydata(b_co.tolist(), [], F_[:, ::-1].tolist())
    li = F_[:, ::-1].ravel()
    q = uv_((V_ + off)[:, 0], (V_ + off)[:, 2])[li].astype(np.float32).ravel()
    for u_ in ("UVMap", "Light"):
        me.uv_layers.new(name=u_).data.foreach_set("uv", q)
    me.color_attributes.new("Drift", "FLOAT_COLOR", "CORNER").data.foreach_set("color", C[li].astype(np.float32).ravel())
    o = tile_[i]
    v, vn, f = geo_(o.data)
    p = bpy.data.objects.new("cap", me)
    scene.collection.objects.link(p)
    name_ = o.data.name
    only(p)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.normals_split_custom_set_from_vertices(np.concatenate([unit_(vn), Nn]).tolist())
    assert len(o.data.vertices) == len(v) + len(Nn), "the snow on the bone lost points"
say("drifts", len(DRIFTS), "in pieces", hit_, "triangles", was_, "->", sum(len(tile_[i].data.polygons) for i in hit_), "highest", [round(float(H.max()), 1) for _, _, H in R_])
if os.environ.get("DRAGON_OUT"):  # where the piers stand, for the pictures: middle of the snow, way out of the wall, half its length
    (OUT.parent / "piers.txt").write_text("".join("%.2f %.2f %.3f %.3f %.2f\n" % (*((e0 + e1) / 2)[[0, 2]], o_[0], o_[2], np.linalg.norm((e1 - e0)[[0, 2]]) / 2) for _, _, _, e0, e1, o_ in PIER_SNOW), encoding="utf-8")
