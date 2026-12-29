"""Black Abyss: the ice is grown by abyss_ice.py and its fellows and never passes through Blender. Here only what the snow and the board need to know of it: a body to ride against, the bridges to stand on,
and no snow where nobody can see it. Run by slope_build.py inside its own names, after abyss_pack.py."""
ICE_ = np.load(ROOT / "output/abyss/solid.npz")
import abyss_parts as parts_
GL_ = [parts_.GLACIER[k] for k in "ac"]  # from where to where the two glaciers lie
FIELD = parts_.whole("F", "zz", "uu", "hh", "gnd", "cx", "by", "G")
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
covered = lambda x, z: any(f - 36 < z < b + 14 for f, b in GL_) or float(ice_at(x, z, 1.5)) > -2.5  # no tree in or under the ice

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
    ok = (a > 0) & (a < len(_z) - 1.01) & (b > 0) & (b < len(_u) - 1.01) & np.any([(z > f - 37) & (z < b_ + 18) & ~((np.abs(u) > 46 + np.maximum(z - f, 0) * .6) & (z < f + 24) | (np.abs(u) > 46) & (z > b_ - 24)) for f, b_ in GL_], 0)  # in front of the wall of ice and behind it the banks stay as they are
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
    from_, to_ = np.where(z < 2000, GL_[0][0], GL_[1][0]) + 24, np.where(z < 2000, GL_[0][1], GL_[1][1]) - 24
    sky_ = (y > top) & (z > from_) & (z < to_) & (np.abs(u) < 119)
    if sky_.any():
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(sky_[v.index] for v in f.verts)], context="FACES_ONLY")
        bm.verts.ensure_lookup_table()
        brim = np.ravel(vc.rim(np.interp(z, _z, _c) + np.sign(u) * 119, z))  # and they lean back from it, no wall of snow over the ice
        lean = top + np.maximum(brim - top, 0) * np.clip((np.abs(u) - 56) / 63, 0, 1) ** 1.1
        t_ = np.clip(np.minimum(z - from_, to_ - z) / 64, 0, 1)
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
    fall = deep & (foot < 1e8) & (p[:, 1] - foot > 4) & np.any([(p[:, 2] > f + 24) & (p[:, 2] < b_ - 24) for f, b_ in GL_], 0)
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
LIPS_ = ((150, 30), (884, 30), (1344 + vc.D, 32))
boards_ = lambda: [(l, h, l - (60.0 if l < 4000 else 34.0), (-1, 3, 7, -5, 11, -9, 15), 9) for l, h in LIPS_] + [(l, 21, l - 7.0, (0, 2, 4, 6, 8), 9) for l, _ in LIPS_]  # the second pair stands at the lip itself, beside the flight: in sight from the middle of the run a hundred metres ahead
# ---- a gap follows: boards and tall flags on both sides, closer and closer together towards the lip ---------------
def flag_(x, z, s, tall, tint=PNK):
    y, g, k_ = gy(x, z), props[chunk(z)], tall / 4.6
    g.tube([[x, y - .8, z], [x + s * .15 * k_, y + 2.4 * k_, z], [x + s * .5 * k_, y + tall, z]], [.09, .075, .05], 6, "steel", WHT)
    for k in range(5):
        a0, a1 = k / 5, (k + 1) / 5
        w0, w1 = (1.1 * k_ * math.sin(math.pi * (.16 + .84 * a)) ** .6 if a < .99 else .1 for a in (a0, a1))
        p0, p1 = (np.array([x + s * .15 * k_ * (1 + a), y + (1.4 + 3.1 * a) * k_, z]) for a in (a0, a1))
        q4 = [p0, p0 + [s * w0, 0, 0], p1 + [s * w1, 0, 0], p1]
        for w4 in (q4, q4[::-1]):  # its two sides stand 6 cm apart: in one place they would shade each other black
            out_ = np.sign(np.cross(w4[1] - w4[0], w4[2] - w4[1])[2]) * .03
            g.poly([w_ + np.array([0, 0, out_]) for w_ in w4], "steel", tint, (0, 1, 0))


# the small flags on every lip, set here and not by slope_build: their two sides stand apart, and each stands where the snow is even; on the very edge of a step it would hang in the air
bpy.context.view_layer.update()


def off_(x, z):
    """how far the snow that is really there lies from where a pole would be set; none there: far"""
    y = gy(x, z)
    hits = [h[1][2] for _, o in tiles for h in [o.ray_cast((-x, -z, y + 3), (0, 0, -1), distance=12)] if h[0]]
    return abs(max(hits) - y) if hits else 99.0


for q_ in COURSE["lips"]:
    (x, _, z), s = q_["position"], q_["side"]
    even_ = lambda x: max(abs(gy(x + a, z + b) - gy(x, z)) for a in (-2.2, 0, 2.2) for b in (-2.2, 0, 2.2))
    d_ = min((0, 1, 2, 3, 4, 5, 6, -1, -2, 7, 8), key=lambda d: (max(off_(x + s * d, z) - .12, 0), max(even_(x + s * d) - 1.6, 0), abs(d)))
    if off_(x + s * d_, z) > .4:
        say("NO SNOW for a lip flag at", round(z), s)
        continue
    if d_:
        say("lip flag at", round(z), "steps aside by", d_)
    flag_(x + s * d_, z, s, 4.6)
COURSE["lips"] = []  # already written into course.json
for lip_, half_ in LIPS_:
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
            for t in (.14, .86):
                x = x0 + s * (t - .5) * 7.0
                props[chunk(z)].tube([[x, gy(x, z) - .8, z + .7], [x, foot[0, 1] + 1.5, z + .6]], [.10, .09], 6, "steel", WHT)
        else:
            say("no room for a board at", z, s)

lamps_ += [[round(float(vc.centre(z)) + u * .94, 2), round(gy(float(vc.centre(z)) + u, z) + up, 2), round(z - 4.5, 2), .6, 7.5, 2] for z, u, up in SIGNS_ if any(f + 18 < z < b - 22 for f, b in GL_)]  # in the ice they need light of their own, and a warm one: red cloth is black in blue light
(OUT / "lamps.json").write_text(json.dumps(lamps_), encoding="utf-8")

# ---- crags along both edges of the glacier: the mountain it has eaten its way into ---------------------------
frng = np.random.default_rng(77)
for sgn in (-1, 1):
    for z in np.arange(278, 4440, 74.0):
        z = float(z + frng.uniform(-9, 9))
        roofed_ = any(f - 40 < z < b + 40 for f, b in GL_)
        u = sgn * (frng.uniform(112, 121) if roofed_ else frng.uniform(96, 112))
        x = float(vc.centre(z)) + u
        k = frng.uniform(1.6, 2.5)
        put_rock(("cliff_a", "cliff_b", "cliff_c")[frng.integers(0, 3)], x, ground(x - sgn * 7, z) - 4, z, float(vc.yaw(z)) - sgn * 90 + frng.uniform(-24, 24), (k * 1.3, k * frng.uniform(.9, 1.3), k), hard=False, plain=True)
        if any(f + 8 < z < b - 12 for f, b in GL_):  # nobody rides past these, they are only ever seen from far away
            rocks[chunk(z)].pop()

# a crag that lies almost whole under the snow shows a thin dark blade and no rock: out with it, near and far
for i_ in range(N):
    for q_ in list(farrocks[i_]):
        v_, f_ = q_[0], q_[1]
        over_ = v_[:, 1] - np.ravel(vc.rim(v_[:, 0], np.minimum(v_[:, 2], vc.Z1 - 1)) if hasattr(vc, "rim") else vc.terrain(v_[:, 0], np.minimum(v_[:, 2], vc.Z1 - 1)))
        long_ = max(np.ptp(v_[:, 0]), np.ptp(v_[:, 2]))
        area_ = np.linalg.norm(np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]]), axis=1)
        seen_ = float(area_[(over_[f_] > .3).all(1)].sum() / area_.sum())
        off_mid = abs(float(v_[:, 0].mean() - vc.centre(v_[:, 2].mean())))
        if long_ < 9 or off_mid < 95 or seen_ > (.10 if over_.max() < 8 else .066):  # nearer ones are also something to ride against: they stay
            continue
        say("a buried crag taken out at", round(float(v_[:, 2].mean())), "u", round(float(v_[:, 0].mean() - vc.centre(v_[:, 2].mean()))), "seen", round(seen_, 2), "high", round(float(over_.max()), 1), "long", round(float(long_)))
        farrocks[i_] = [r_ for r_ in farrocks[i_] if r_ is not q_]
        rocks[i_] = [r_ for r_ in rocks[i_] if r_[5] != q_[5]]

# ---- what is painted on the snow: where the lake ran to, how high it stood, and who went on ahead of us -------------------
PRINTS_ = []
for z_, k_ in zip(np.arange(3612.0, 4652.0, 3.4), range(10 ** 6)):  # round feet, left and right, from its hall to where it stands now; none where it leapt the last crack
    if 4418 < z_ < 4482:
        continue
    u_ = np.interp(z_, (3612, 3680, 3790, 3900, 4000, 4120, 4300, 4418, 4482, 4560, 4640), (-11, -3, 1, -2, 2, 0, 1, 0, 0, 9, 27))
    PRINTS_.append((z_ + .5 * math.sin(k_ * 2.3), u_ + (1.5 if k_ % 2 else -1.5) + .25 * math.sin(k_ * 1.7), .95 + .10 * math.sin(k_ * 5.1)))
PRINTS_ = np.array(PRINTS_)
WELL_Z, WELL_R = 2435.0, 50.0


def ground_colour(x, z, u, col, ic):
    m = lambda c, a: col * (1 - a[..., None]) + np.array(c) * a[..., None]
    z0, z1 = float(z.min()), float(z.max())
    near = PRINTS_[(PRINTS_[:, 0] > z0 - 2) & (PRINTS_[:, 0] < z1 + 2)]
    if len(near):
        d = np.full(z.shape, 9.0)
        for a, b, r in near:
            on = np.abs(z[:, 0] - a) < 2.2
            d[on] = np.minimum(d[on], np.hypot(z[on] - a, u[on] - b) / r)
        col = m((.60, .73, .92), .85 * (1 - vc.smooth(.62, .92, d)))  # a round hollow, blue in its shade
        col = m((1.12, 1.12, 1.12), .8 * vc.smooth(.86, 1.0, d) * (1 - vc.smooth(1.08, 1.30, d)))
    if z1 > 2060 and z0 < 2600:  # rills: they come together from all over the lake's bed and run over the rim
        a_ = np.zeros(z.shape)
        for k in range(18):
            far_, side = 90 + (k * 53 % 230), (k * 37 % 18) / 17 * 2 - 1
            t = np.clip((WELL_Z - 48 - z) / far_, 0, 1.2)  # 0 at the rim, 1 where it starts
            uk = side * (14 + 34 * np.clip(t, 0, 1) ** .7) + (5.5 * np.sin(z / 17 + k * 2.1) + 2.2 * np.sin(z / 6.3 + k)) * np.clip(t * 3, 0, 1)
            wide = .75 * (1.25 - np.clip(t, 0, 1))
            a_ = np.maximum(a_, (1 - vc.smooth(wide, wide + .45, np.abs(u - uk))) * (1 - vc.smooth(.85, 1.0, t)) * (z < WELL_Z - 40))
        col = m((.46, .72, .90), .62 * a_)
    if z1 > 1770 and z0 < 2300:  # and how the lake sank: one pale line under the other along both shores
        s = np.abs(u) + 3.0 * vc.noise(x, z, 14.0, 61)
        ring = np.exp(-((s % 3.6 - 1.8) / .42) ** 2) * vc.smooth(24, 32, s) * (1 - vc.smooth(52, 60, s)) * vc.smooth(1770, 1830, z) * (1 - vc.smooth(2180, 2290, z))
        col = m((.66, .80, .93), .38 * ring)
    return col
