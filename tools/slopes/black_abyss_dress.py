"""Black Abyss: the ice is grown by abyss_ice.py and its fellows and never passes through Blender. Here only what the snow and the board need to know of it: a body to ride against, the bridges to stand on,
and no snow where nobody can see it. Run by slope_build.py inside its own names, after abyss_pack.py."""
ICE_ = np.load(ROOT / "output/abyss/solid.npz")
FIELD = np.load(ROOT / "output/abyss/field.npz")
_F, _z, _u, _h, _g, _c, _b = (FIELD[k] for k in ("F", "zz", "uu", "hh", "gnd", "cx", "by"))


def ice_at(x, z, up, y=None):
    """How deep in the ice a place lies, metres; below zero in the open. up: over the snow a rider sees there."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    st = _z[1] - _z[0]
    i, j = np.round((z - _z[0]) / st).astype(int), np.round((x - np.interp(z, _z, _c) - _u[0]) / st).astype(int)
    ok = (i >= 0) & (i < len(_z)) & (j >= 0) & (j < len(_u))
    i, j = np.clip(i, 0, len(_z) - 1), np.clip(j, 0, len(_u) - 1)
    h = _g[i, j] + up if y is None else np.asarray(y, float) - np.interp(z, _z, _b) + up
    k = np.clip(np.round((h - _h[0]) / st).astype(int), 0, len(_h) - 1)
    return np.where(ok, _F[i, j, k].astype(float), -9.0)


WAYS = [vc.S.way(k) for k in vc.WAYS]
covered = lambda x, z: 286 < z < 1306 or float(ice_at(x, z, 1.5)) > -2.5  # no tree in or under the ice

# ---- the body of the ice, cut into the same sections as the snow -----------------
V_, T_ = ICE_["V"].astype(float), ICE_["T"]
mid = V_[T_][:, :, 2].mean(1)
for i in range(N):
    t = T_[np.clip((mid - ZB) // CH, 0, N - 1).astype(int) == i]
    if len(t):
        used, inv = np.unique(t, return_inverse=True)
        solid[i][0].append(V_[used])
        solid[i][1].append(inv.reshape(-1, 3) + solid[i][2])
        solid[i][2] += len(used)

# ---- the bridges to stand on: the same rows as their snow ------------------------------
for d in vc.S.DECKS:
    zz_ = np.arange(d["z0"], d["z1"] + .01, 3.0)
    k = 2.2 / d["w"]
    cols = (-1, -1 + k * .5, -1 + k, 0, 1 - k, 1 - k * .5, 1)
    e = lambda z, q: [float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) - d.get("crown", 0) * q * q + float(vc.S.deck_bank(d, q, z)), z]
    for a, b in zip(zz_[:-1], zz_[1:]):
        for q0, q1 in zip(cols[:-1], cols[1:]):
            f = np.array([e(a, q0), e(b, q0), e(b, q1), e(a, q1)])
            nn = np.cross(f[1] - f[0], f[2] - f[0])
            walls[chunk(a)].poly(f if nn[1] > 0 else f[::-1], "stone", (1, 1, 1), None, (0, 0))

# ---- under the ice the snow stops at the foot of the walls: the steep banks of the course's numbers would stand in front of the ice -------------
low_, sides_, away_ = 0, [], []  # away: the floor does not climb out to the sides of the valley
GX, GZ = np.gradient(_g, _z[1] - _z[0])[::-1]
for i, o in tiles:
    me = o.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    x, y, z = -co[:, 0], co[:, 2], -co[:, 1]
    u = x - np.interp(z, _z, _c)
    st = _z[1] - _z[0]
    a, b = (z - _z[0]) / st, (u - _u[0]) / st
    ok = (a > 0) & (a < len(_z) - 1.01) & (b > 0) & (b < len(_u) - 1.01) & (z > 285) & (z < 1310) & ~((np.abs(u) > 46 + np.maximum(z - 322, 0) * .6) & (z < 346) | (np.abs(u) > 46) & (z > 1268))  # in front of the wall of ice and behind it the banks stay as they are
    a, b = np.clip(a, 0, len(_z) - 1.02), np.clip(b, 0, len(_u) - 1.02)
    p, q, s, t = a.astype(int), b.astype(int), a % 1, b % 1
    mix = lambda f: (f[p, q] * (1 - s) + f[p + 1, q] * s) * (1 - t) + (f[p, q + 1] * (1 - s) + f[p + 1, q + 1] * s) * t
    base_ = np.interp(z, _z, _b)
    want = mix(_g) + base_
    top = mix(FIELD["G"]) + base_ - 5.0  # just under the back of the glacier
    for d in vc.S.DECKS:  # and it keeps clear of the snow on the bridges, or the two would show through each other
        on = (z > d["z0"] - .5) & (z < d["z1"] + .5)
        zq = np.clip(z, d["z0"], d["z1"])
        q_ = (u - d["u"](zq)) / d["w"]
        dy = d["y"](zq) - d.get("crown", 0) * q_ ** 2 + np.array([float(vc.S.deck_bank(d, float(np.clip(a_, -1, 1)), float(b_))) for a_, b_ in zip(q_, zq)])
        hit = on & (np.abs(q_) < .97) & (want > dy - .45) & (want < dy + 2.5)
        want = np.where(hit, dy - .10 - .35 * np.clip(np.minimum(z - d["z0"], d["z1"] - z) / 12, 0, 1), want)
    # the sides of the valley go on over the ice: a second skin from the glacier's back upward
    sky_ = (y > top) & (z > 346) & (z < 1268) & (np.abs(u) < 119)
    if sky_.any():
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(sky_[v.index] for v in f.verts)], context="FACES_ONLY")
        bm.verts.ensure_lookup_table()
        brim = np.ravel(vc.rim(np.interp(z, _z, _c) + np.sign(u) * 119, z))  # and they lean back from it, no wall of snow over the ice
        lean = top + np.maximum(brim - top, 0) * np.clip((np.abs(u) - 56) / 63, 0, 1) ** 1.1
        t_ = np.clip(np.minimum(z - 346, 1268 - z) / 64, 0, 1)
        lean = np.where(np.abs(u) < 119, np.minimum(y, y + (lean - y) * t_ * t_ * (3 - 2 * t_)), y)
        for v in bm.verts:
            if v.link_faces and ok[v.index]:
                v.co.z = float(max(top[v.index] + 4.2, lean[v.index]))  # its hem lies on the edge of the glacier, not deep in it where no light is
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        me2 = bpy.data.meshes.new(me.name + "_side")
        bm.to_mesh(me2)
        bm.free()
        o2 = bpy.data.objects.new(me2.name, me2)
        me2.materials.clear()
        for m_ in me.materials:
            me2.materials.append(m_)
        bpy.context.scene.collection.objects.link(o2)
        bpy.context.view_layer.objects.active = o2
        md = o2.modifiers.new("d", "DECIMATE")
        md.ratio, md.use_collapse_triangulate = .34, True
        bpy.ops.object.modifier_apply(modifier="d")
        me2.normals_split_custom_set_from_vertices([v.normal[:] for v in me2.vertices])
        sides_.append((o, o2))
        gone_ = {tuple(sorted(f.vertices)) for f in me.polygons if any(sky_[v] for v in f.vertices) and not all(ok[v] for v in f.vertices)}
        away_.append((o, gone_))
    dn = ok & (y - want > .25)
    if not dn.any():
        continue
    low_ += int(dn.sum())
    no = np.empty(len(me.loops) * 3)
    me.loops.foreach_get("normal", no) if hasattr(me.loops[0], "normal") else None
    no = np.array([q_.vector for q_ in me.corner_normals]).reshape(-1, 3)
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    slope = np.gradient(_b, _z)[p] + mix(GZ)
    cxs = np.gradient(_c, _z)[p]
    n_ = np.stack([-mix(GX), np.ones(len(x)), -(slope - mix(GX) * cxs)], 1)
    n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    nb = np.stack([-n_[:, 0], -n_[:, 2], n_[:, 1]], 1)
    vn = np.zeros((len(x), 3))
    vn[li] = no
    vn[dn] = nb[dn]
    co[dn, 2] = want[dn]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    me.normals_split_custom_set_from_vertices(vn.tolist())
say("snow brought down to the foot of the ice:", low_)

# ---- snow that lies inside the ice is never seen ----------------------------------------
gone_ = 0
for i, o in tiles:
    me = o.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    p = np.stack([-co[:, 0], co[:, 2], -co[:, 1]], 1)  # back from Blender's axes
    deep = np.minimum(ice_at(p[:, 0], p[:, 2], 0, p[:, 1]), ice_at(p[:, 0], p[:, 2], 1.6, p[:, 1])) > 1.7
    # a curtain of snow inside the ice: its top comes down to its foot
    link = np.array([e_.vertices[:] for e_ in me.edges])
    foot = np.full(len(p), 1e9)
    for a_, b_ in (link.T, link.T[::-1]):
        np.minimum.at(foot, a_, np.where(deep[b_], 1e9, p[b_, 1]))
    fall = deep & (foot < 1e8) & (p[:, 1] - foot > 4) & (p[:, 2] > 346) & (p[:, 2] < 1268)
    co[fall, 2] = foot[fall] + 2
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    pit_ = np.asarray(vc.pit(p[:, 0], p[:, 2])) > 2.5  # the cracks have walls of ice: the snow ends at their lips
    # high banks the ice's own shape has replaced
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    never = next((s_ for a_, s_ in away_ if a_ is o), set())
    kill = [f for f in bm.faces if all(deep[v.index] for v in f.verts) or all(pit_[v.index] for v in f.verts) or never and tuple(sorted(v.index for v in f.verts)) in never]
    gone_ += len(kill)
    bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
    bm.to_mesh(me)
    bm.free()
say("snow inside the ice taken away:", gone_)
for o, o2 in sides_:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    o2.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
(OUT / "movers.json").write_text("[]", encoding="utf-8")
lamps_ = [[round(float(vc.centre(882)) + u, 2), round(float(vc.terrain(float(vc.centre(882)) + u, 880.0)) + 4, 2), 879.0, .55, 9, 0] for u in (-48, 48)]  # the flags at the lip: what is built in there gets its light from the lightmap

SIGNS_ = []
boards_ = lambda: [(l, h, l - 60.0, (-1, 3, 7, -5, 11), 9) for l, h in ((150, 30), (884, 30), (1344, 32))] + [(l, 21, l - 7.0, (0, 2, 4, 6, 8), 9) for l in (150, 884, 1344)]  # the second pair stands at the lip itself, beside the flight: in sight from the middle of the run a hundred metres ahead
# ---- a gap follows: boards and tall flags on both sides, closer and closer together towards the lip ---------------
def flag_(x, z, s, tall, tint=PNK):
    y, g, k_ = gy(x, z), props[chunk(z)], tall / 4.6
    g.tube([[x, y - .8, z], [x + s * .15 * k_, y + 2.4 * k_, z], [x + s * .5 * k_, y + tall, z]], [.09, .075, .05], 6, "steel", WHT)
    for k in range(5):
        a0, a1 = k / 5, (k + 1) / 5
        w0, w1 = (1.1 * k_ * math.sin(math.pi * (.16 + .84 * a)) ** .6 if a < .99 else .1 for a in (a0, a1))
        p0, p1 = (np.array([x + s * .15 * k_ * (1 + a), y + (1.4 + 3.1 * a) * k_, z]) for a in (a0, a1))
        q4 = [p0, p0 + [s * w0, 0, 0], p1 + [s * w1, 0, 0], p1]
        for w4 in (q4, q4[::-1]):
            g.poly(w4, "steel", tint, (0, 1, 0))


for lip_, half_ in ((150, 30), (884, 30), (1344, 32)):
    for s in (-1, 1):
        for back_, tall in ((74, 6.4), (46, 6.0), (30, 5.6), (18, 5.2)):
            z = lip_ - back_
            for u in (s * (half_ + k) for k in (0, 4, -4, 8, -8, 12)):  # beside the ways and never in the ice
                if all(abs(u - float(w(z))) > 6.5 for w in WAYS) and float(ice_at(vc.centre(z) + u, z, 2.0)) < -2 and float(vc.pit(float(vc.centre(z)) + u, z)) < .1:
                    flag_(float(vc.centre(z)) + u, z, s, tall)
                    SIGNS_.append((z, u, 3.4))
                    break
            else:
                say("no room for a flag at", z, s)
for lip_, half_, z, tries_, room_ in boards_():
    for s in (-1, 1):
        u = next((q for q in (s * (half_ + k) for k in tries_) if all(abs(q - float(w(z))) > room_ for w in WAYS) and float(ice_at(vc.centre(z) + q, z, 2.0)) < -3), 0.0)
        if u and all(abs(u - float(w(z))) > 9 for w in WAYS) and float(ice_at(vc.centre(z) + u, z, 2.0)) < -3:
            x0 = float(vc.centre(z)) + u
            foot = np.array([[x0 + s * (t - .5) * 7.0, 0, z + abs(t - .5) * 1.2] for t in np.linspace(0, 1, 9)])
            foot[:, 1] = max(gy(q[0], q[2]) for q in foot) + 1.5
            banner(props[chunk(z)], foot if s < 0 else foot[::-1], np.tile([0, 1.0, 0], (9, 1)), np.tile([0, 0, -1.0], (9, 1)), 1.7, 3, RED, depth=.18, lip=.08, snow=.2, seed=int(z) + s, turn=np.full(9, float(s)))
            SIGNS_.append((z, u, 3.0))
            flag_(x0 + s * 4.6, z, s, 6.4)
        else:
            say("no room for a board at", z, s)
            for t in (.14, .86):
                x = x0 + s * (t - .5) * 7.0
                props[chunk(z)].tube([[x, gy(x, z) - .8, z + .7], [x, foot[0, 1] + 1.5, z + .6]], [.10, .09], 6, "steel", WHT)

lamps_ += [[round(float(vc.centre(z)) + u * .94, 2), round(gy(float(vc.centre(z)) + u, z) + up, 2), round(z - 4.5, 2), .6, 7.5, 2] for z, u, up in SIGNS_ if 340 < z < 1270]  # in the ice they need light of their own, and a warm one: red cloth is black in blue light
(OUT / "lamps.json").write_text(json.dumps(lamps_), encoding="utf-8")

# ---- crags along both edges of the glacier: the mountain it has eaten its way into ---------------------------
frng = np.random.default_rng(77)
for sgn in (-1, 1):
    for z in np.arange(278, 1330, 74.0):
        z = float(z + frng.uniform(-9, 9))
        u = sgn * frng.uniform(112, 121)
        x = float(vc.centre(z)) + u
        k = frng.uniform(1.6, 2.5)
        put_rock(("cliff_a", "cliff_b", "cliff_c")[frng.integers(0, 3)], x, ground(x - sgn * 7, z) - 4, z, float(vc.yaw(z)) - sgn * 90 + frng.uniform(-24, 24), (k * 1.3, k * frng.uniform(.9, 1.3), k), hard=False, plain=True)
        if 330 < z < 1280:  # nobody rides past these, they are only ever seen from far away
            rocks[chunk(z)].pop()
