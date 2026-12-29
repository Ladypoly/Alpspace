"""The pressure ridge of the Cold Baths. Run by ember_rims.py, inside slope_build.py's own names.
At the lower shore of the baths the ice is pushed against the lip of the Lavafall: it broke and stood up into one long crest, and that can be ridden like a rail.
What is drawn and what a board touches are the same corners. The drawn one is made after the light layout, so a bake made before still fits: its light is borrowed
from old ice that stands near and looks the same way."""
RIDGE = [(3122, -14.4), (3131, -12.9), (3141, -11.4), (3150, -10.4), (3158, -8.6)]  # z, metres beside the line
RIDGE_HIGH = [(0, .10), (3, .42), (9, 1.12), (15, 1.35), (23, 1.22), (30, 1.32), (34, 1.02), (36, .55)]  # metres along it, metres over the snow
RIDGE_CUT = ((-2.7, None), (-1.95, .13), (-1.02, .40), (-.34, .73), (0, 1), (.27, .76), (.86, .45), (1.7, .15), (2.5, None))  # metres beside the crest, share of its height
# where the light of its plates is borrowed: old ice near by (metres beside the middle, z, height), found in the bake as bright as open snow in the low sun, and as snow in open shade
RIDGE_SHINE = (((-60.2, 3199.8, -872.0), (-59.4, 3197.7, -854.5), (-63.8, 3201.1, -871.8), (69.4, 3205.0, -864.4), (-63.0, 3198.9, -856.1), (67.4, 3205.0, -863.7)),
               ((68.1, 3202.3, -864.9), (62.0, 3206.5, -866.6), (66.0, 3178.5, -860.0), (68.6, 3203.4, -863.9), (63.0, 3207.0, -865.2)))


def ridge():
    """Corners, triangles that look up and out, the side of the crest and the plate each belongs to, and the colour of every corner (tone, snow, ice)."""
    zs, us = np.array(RIDGE, float).T
    g = np.random.default_rng(3122)
    cracks = [[], []]  # the flanks are broken plates, each pushed out and tipped its own way, with a crack between two
    for k in (0, 1):
        q = zs[0] + 2.2
        while q < zs[-1] - 1.2:
            cracks[k].append(q)
            q += g.uniform(1.5, 4.2)
    every_ = np.array(sorted(cracks[0] + cracks[1]))
    z = np.arange(zs[0], zs[-1] + .01, .75)
    z = np.array(sorted([q for q in z if q in (z[0], z[-1]) or abs(every_ - q).min() > .25] + [q + d for q in every_ for d in (-.05, .05)]))
    z = z[np.r_[True, np.diff(z) > .06]]
    s, n, m = z - zs[0], len(z), len(RIDGE_CUT)
    bend_ = lambda q: np.interp(q, zs, us) * .5 + .25 * (np.interp(q - 2.2, zs, us) + np.interp(q + 2.2, zs, us)) + .12 * np.sin((q - zs[0]) * .52 + .8)
    x = vc.centre(z) + bend_(z)
    side = np.stack([np.ones(n), -(vc.centre(z + .5) + bend_(z + .5) - vc.centre(z - .5) - bend_(z - .5))], 1)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    h = np.interp(s, *np.array(RIDGE_HIGH, float).T) + .04 * np.sin(s * .7)
    out, tip = np.zeros((2, n)), np.zeros((2, n))
    for k in (0, 1):
        which = np.searchsorted(cracks[k], z)
        for q in range(len(cracks[k]) + 1):
            on = which == q
            t = z[on] - z[on].mean()
            out[k, on] = g.uniform(-.18, .46) + g.uniform(-.09, .09) * t
            tip[k, on] = g.uniform(-.13, .13) + g.uniform(-.03, .03) * t
    line = np.arange(zs[0] - 6, zs[-1] + 6.1, .75)  # the crest runs evenly, whatever the snow under it does
    under = np.array([snow_at(a, b) for a, b in zip(vc.centre(line) + bend_(line), line)])
    for _ in range(6):
        under[1:-1] = (under[:-2] + 2 * under[1:-1] + under[2:]) / 4
    snow = np.interp(z, line, under)
    rows = []
    for off, share in RIDGE_CUT:
        k, free = int(off > 0), share is not None and off != 0
        w = (off + np.sign(off) * out[k] * min(1, abs(off) / .8) * np.clip(h, .3, 1) if free else np.full(n, float(off))) * np.clip(.45 + .55 * h / 1.2, .5, 1.1)
        X, Z = x + side[:, 0] * w, z + side[:, 1] * w
        under = np.array([snow_at(a, b) for a, b in zip(X, Z)])
        Y = snow + h if off == 0 else under - .55 if share is None else under * (1 - share) + snow * share + h * (share + tip[k] * (.6 if abs(off) < .5 else 1))
        rows.append(np.stack([X, Y, Z], 1))
    P = np.stack(rows, 1)
    for e, deep in ((0, .15), (-1, .35)):  # it grows out of the snow and ends in it
        P[e, :, 1] = np.minimum(P[e, :, 1], [snow_at(a, b) - deep for a, _, b in P[e]])
    f = []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            f += [[a, c, b], [a, d, c]]
    v = P.reshape(-1, 3)
    f = toward(v, f, UP)
    own = [(int(j >= m // 2), int(np.searchsorted(cracks[int(j >= m // 2)], (z[i] + z[i + 1]) / 2))) for i in range(n - 1) for j in range(m - 1) for _ in (0, 1)]
    tones = g.uniform(.35, 1, (2, 40))
    col = [(tones[int(j > m // 2), np.searchsorted(cracks[int(j > m // 2)], z[i])], (1, .8, .22, .05, 0, .05, .18, .75, 1)[j], 1, 1) for i in range(n) for j in range(m)]  # snow has drifted against its foot
    V, F = [v], list(f)
    for k in range(22):  # slabs that broke off and lean on it
        sg, i = (-1, 1)[k % 2], int(np.argmin(abs(z - (zs[0] + 5.5 + 28.5 * (k + g.uniform(.1, .9)) / 22))))
        along, away = np.array([-side[i, 1], 0, side[i, 0]]), np.array([side[i, 0], 0, side[i, 1]]) * sg
        th, lean = g.uniform(-.45, .45), g.uniform(.5, 1.05)
        a_ = along * math.cos(th) + away * math.sin(th)
        up_ = -(away * math.cos(th) - along * math.sin(th)) * math.cos(lean) + np.array([0, math.sin(lean), 0])
        thick = np.cross(a_, up_)
        thick *= np.sign(thick[1]) * g.uniform(.12, .26)
        long, tall = g.uniform(.45, 1.0), g.uniform(.55, 1.05) * h[i]
        c = np.array([x[i], 0, z[i]]) + away * (g.uniform(1.8, 2.5) * np.clip(.45 + .55 * h[i] / 1.2, .5, 1.1))
        c[1] = snow_at(c[0], c[2])
        ring = np.array([c + a_ * (p * long * g.uniform(.85, 1.15)) + up_ * (q * tall) for p, q in ((-.9, -.5), (.95, -.5), (1.0, .35), (.45, g.uniform(.75, 1)), (-.35, g.uniform(.6, 1)), (-1.0, .25))])
        far, face_ = np.linalg.norm(P[i][:, [0, 2]] - [x[i], z[i]], axis=1) * np.sign(np.arange(m) - m // 2), P[i][:, 1]
        proud = [p[1] - np.interp(np.dot(p - [x[i], p[1], z[i]], away) * sg, far, face_) for p in ring[2:]]
        if ring[:, 1].max() > snow[i] + h[i] - .3 or np.sum(np.array(proud) > .1) < 3:  # never as high as the crest, never buried in the plates
            continue
        w = np.concatenate([ring - thick * .5, ring * .94 + ring.mean(0) * .06 + thick * .5])
        e = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]
        e = [q[::-1] for q in e] + [[a + 6 for a in q] for q in e] + [t for a in range(6) for t in ([a, (a + 1) % 6, (a + 1) % 6 + 6], [a, (a + 1) % 6 + 6, a + 6])]
        e = toward(w, e, lambda q: q - w.mean(0))
        base = sum(len(q) for q in V)
        for q in e:
            nn = np.cross(w[q[1]] - w[q[0]], w[q[2]] - w[q[0]])
            own.append((int(nn[0] * side[i, 0] + nn[2] * side[i, 1] > 0), k))
            F.append([a + base for a in q])
        tone = g.uniform(.3, 1)
        col += [(tone, float(np.clip(1 - (p[1] - c[1]) / .45, .1, .9)), 1, 1) for p in w]
        V.append(w)
    return np.concatenate(V), F, own, col


def ridge_solid():
    v, f, _, _ = ridge()
    mid = np.array([v[q, 2].mean() for q in f])
    for i in sorted({chunk(q) for q in mid}):
        add(solid, ZB + i * CH + 50, v, np.array([q for q, z in zip(f, mid) if chunk(z) == i]))


def ridge_ice(made):
    v, f, own, tint = ridge()
    mid = np.array([v[q, 2].mean() for q in f])
    for i in sorted({chunk(q) for q in mid}):
        mine = [k for k in range(len(f)) if chunk(mid[k]) == i]
        ob = dict(made["Basalt"])[i]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        light, col = bm.loops.layers.uv["Light"], bm.loops.layers.color["Col"]
        ice = [q for q in bm.faces if q.calc_area() > .3 and min(l[col][2] for l in q.loops) > .9]
        shine, off = ([], []), 0
        for k in (0, 1):
            for u, z, y in RIDGE_SHINE[k]:
                at = Vector(B(np.array([float(vc.centre(z)) + u, y, z])))
                best = min(ice, key=lambda q: (q.calc_center_median() - at).length)
                off = max(off, (best.calc_center_median() - at).length)
                shine[k].append(sum((l[light].uv for l in best.loops), Vector((0, 0))) / len(best.loops))
        new = {q: bm.verts.new(B(v[q])) for q in sorted({q for k in mine for q in f[k]})}
        for k in mine:
            face = bm.faces.new([new[q] for q in f[k][::-1]])
            face.smooth = True
            for l, q in zip(face.loops, f[k][::-1]):
                l[light].uv, l[col] = shine[own[k][0]][own[k][1] % len(shine[own[k][0]])], tint[q]
        bm.normal_update()
        for e in {e for q in new.values() for e in q.link_edges}:
            if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > math.radians(34):
                e.smooth = False
        bm.to_mesh(ob.data)
        bm.free()
        say("pressure ridge: section", i, "faces", len(mine), "light from old ice at most so far from where it was looked for:", round(off, 2))


def ridge_normals(made):
    """Last of all: fresh breaks look steeper than they are. Laid flat as they are, the flanks would only show rime; leaned out by plate they show old ice with rime along the crest and
    at the foot. What a board feels does not change."""
    v, f, own, tint = ridge()
    mid = np.array([v[q, 2].mean() for q in f])
    for i in sorted({chunk(q) for q in mid}):
        me = dict(made["Basalt"])[i].data
        n = len(me.loops)
        co, no, at = np.zeros(len(me.vertices) * 3), np.zeros(n * 3), np.zeros(n, int)
        me.vertices.foreach_get("co", co)
        me.corner_normals.foreach_get("vector", no)
        me.loops.foreach_get("vertex_index", at)
        co, no = co.reshape(-1, 3), no.reshape(-1, 3)
        tree = KDTree(len(v))
        for k, p in enumerate(v):
            tree.insert(B(p), k)
        tree.balance()
        hit = [tree.find(p) for p in co]
        mine = np.array([h[2] < 2e-3 for h in hit])
        snowy = np.array([tint[h[1]][1] for h in hit])
        lean = np.where(mine, np.clip(1 - snowy * 1.25, 0, 1), 0)[at]
        flat = np.maximum(np.hypot(no[:, 0], no[:, 1]), 1e-4)
        up = no[:, 2]
        want = np.where(up > .35, up + (np.clip(up * .62, .30, .56) - up) * lean, up)
        k = np.sqrt(np.clip(1 - want ** 2, 0, 1)) / flat
        new = np.where((lean > 0)[:, None], np.stack([no[:, 0] * k, no[:, 1] * k, want], 1), no)
        me.normals_split_custom_set(new.tolist())
        say("pressure ridge: section", i, "corners leaned out", int((lean > 0).sum()), "of", n)
