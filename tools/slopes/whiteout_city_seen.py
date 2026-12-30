"""Which faces of the town no rider can ever see: outer walls, what lies under the snow, what stands behind something else on every bend. seen(objects, ground) -> {object name: mask, true for what stays}.
Rays go from every face to eyes all over the run, on the bent mountain, as it is ridden. Run by whiteout_city_kit.py in the names of slope_build.py."""
FAR_EYE = 340.0  # the full and the middle grade are drawn no further than this


def eyes_():
    """Where a rider's head can be: across the whole floor and on every way with its roofs, standing, in a jump and high over a lip."""
    out = []
    for z in np.arange(-20.0, vc.FINISH + 90, 12.0):
        c, w = float(vc.centre(z)), float(vc.floor_w(z))
        for u in (-1.05, -.55, 0, .55, 1.05):
            y = gy(c + u * w, z)
            out += [(c + u * w, y + h, z) for h in (1.5, 8.0, 22.0)]
        for name in vc.WAYS:
            u = float(vc.way(name)(z))
            y = float(np.nanmax(vc.S.surface(np.array([c + u]), np.array([z]), name)))
            out += [(c + u, y + h, z) for h in (1.6, 6.0, 16.0)]
    e = np.array(out)
    return e[np.isfinite(e).all(1)]


def seen(objects, ground, few=40, many=140, far=FAR_EYE):
    src = (ROOT / "tools/bend.py").read_text(encoding="utf-8").replace("from scipy.spatial import cKDTree", "")
    ns = {"__name__": "bend_"}
    exec(compile(src, "bend.py", "exec"), ns)
    j = json.loads(next(p for p in (OUT / "bend.json", ROOT / "Assets/Alpspace/City/bend.json") if p.exists()).read_text())
    bend = ns["Bend"](j["turns"], j.get("hold", ()))

    def lay(o):  # corners on the bent mountain, y up
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        x, y, z = bend(-v[:, 0], v[:, 2], -v[:, 1])
        return np.stack([x, y, z], 1)
    V, F, at = [], [], 0
    laid = {o.name: lay(o) for o in list(objects) + list(ground)}
    for n, v in laid.items():
        V.append(v)
        F += [tuple(q + at for q in p.vertices) for p in bpy.data.objects[n].data.polygons]
        at += len(v)
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), F)
    e = eyes_()
    ex, ey, ez = bend(e[:, 0], e[:, 1], e[:, 2])
    E_ = np.stack([ex, ey, ez], 1)
    rr, out, lost = np.random.default_rng(3), {}, [0, 0]
    for o in objects:
        me, v = o.data, laid[o.name]
        mid_z = -np.mean([q.co[1] for q in me.vertices])
        near = E_[np.abs(e[:, 2] - mid_z) < far + 50]
        keep = np.zeros(len(me.polygons), bool)
        for k, p in enumerate(me.polygons):
            q = v[list(p.vertices)]
            c = q.mean(0)
            n = -np.cross(q, q[np.r_[1:len(q), 0]]).sum(0)  # corners run the other way round once x and z are both turned
            a = np.linalg.norm(n)
            if a < 1e-9:
                continue
            n = n / a
            d = near - c
            r2 = (d * d).sum(1)
            ok = np.nonzero((d @ n > .01 * np.sqrt(r2)) & (r2 < far ** 2))[0]
            if not len(ok):
                continue
            big = p.area > 3
            m = many if big else few
            if len(ok) > m:  # half of them the nearest, the rest from anywhere
                h = m // 2
                close = ok[np.argpartition(r2[ok], h)[:h * 3]] if len(ok) > h * 3 else ok
                ok = np.concatenate([rr.choice(close, min(h, len(close)), False), rr.choice(ok, m - h, False)])
            w = rr.dirichlet(np.ones(len(q)) * .7, len(ok)) * .92 + .08 / len(q)  # places all over the face
            pts = w @ q + n * .03
            for a_, b_ in zip(pts, near[ok]):
                s = b_ - a_
                l = math.sqrt(s @ s)
                if tree.ray_cast(a_.tolist(), (s / l).tolist(), l - .05)[0] is None:
                    keep[k] = True
                    break
        smooth = np.array([p.use_smooth for p in me.polygons])
        if (smooth & keep).any():  # round things keep the ring beside what is seen, or their shading would break at the cut
            held = {q for k in np.nonzero(smooth & keep)[0] for q in me.polygons[k].vertices}
            keep |= np.array([smooth[k] and any(q in held for q in p.vertices) for k, p in enumerate(me.polygons)])
        out[o.name] = keep
        size = np.array([len(p.vertices) - 2 for p in me.polygons])
        lost[0] += int(size[~keep].sum())
        lost[1] += int(size.sum())
    say("never seen:", lost[0], "of", lost[1], "triangles")
    return out


def part(objects, ground):
    """Takes what nobody sees out of the objects. -> objects of only those faces: they throw their shadow in the bake and stay out of the game."""
    keep, dark = seen(objects, ground), []
    for o in objects:
        k = keep[o.name]
        if k.all():
            continue
        if not k.any():  # it must not be empty: the light needs its name
            k = k.copy()
            k[0] = True
        c = o.copy()
        c.data = o.data.copy()
        c.name = c.data.name = "Shade_" + o.name
        scene.collection.objects.link(c)
        for me, off in ((o.data, ~k), (c.data, k)):
            b = bmesh.new()
            b.from_mesh(me)
            b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.faces[f] for f in np.nonzero(off)[0]], context="FACES")
            bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
            b.to_mesh(me)
            b.free()
        dark.append(c)
    return dark
