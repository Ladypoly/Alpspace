"""Skylights with a melted rim instead of a cut one. Run at the end of ember_long_dress.py, inside slope_build.py's own names.
Towards an opening the vault's upper side sinks down to a thin lip (thin()), so nobody looks at the flat end of a wall four metres thick. rims() then rounds the
outline, bulges the lip and lays snow on it; where the vault is ice, icicles hang from it. That happens after the light layout is made and carries it along,
so a bake made before still fits: corners keep their place in the light map, new ones lie between them."""
from mathutils.kdtree import KDTree
LIP, SHIFTS, OPENINGS, SKY_ROOFS, SKY_MOUTHS = .8, [], [], [], []


def thin(inn, out, keep, ice, thick, cell, seed):
    n, m = inn.shape[:2]
    if keep.all():
        return
    pad = np.ones((n + 1, m + 1), bool)
    pad[1:-1, 1:-1] = keep  # what lies beyond the sheet counts as kept: only a hole has a rim
    rim = set()
    for i in range(n):
        for j in range(m):
            if j + 1 < m and 0 < i < n - 1 and pad[i, j + 1] != pad[i + 1, j + 1]:
                rim.add(((i, j), (i, j + 1)))
            if i + 1 < n and 0 < j < m - 1 and pad[i + 1, j] != pad[i + 1, j + 1]:
                rim.add(((i, j), (i + 1, j)))
    near = {}
    for a, b in rim:
        near.setdefault(a, []).append(b)
        near.setdefault(b, []).append(a)
    at = np.array([inn[q] for q in near])
    dist = np.min([np.linalg.norm(inn - p, axis=-1) for p in at], 0)
    span = np.linalg.norm(out - inn, axis=-1)
    share = np.clip((LIP + np.maximum(0, span - LIP) * np.clip(dist / (3.2 * thick), 0, 1) ** 1.5) / span, 0, 1)
    new = inn + (out - inn) * share[..., None]
    moved = share < .999
    SHIFTS.append((out[moved], new[moved]))
    K = np.arange(n * m).reshape(n, m)
    SKY_ROOFS.append((new.reshape(-1, 3), np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1)[keep].tolist()))
    left = set(near)
    while left:  # one opening after the other
        heap, ring = [left.pop()], set()
        while heap:
            q = heap.pop()
            ring.add(q)
            heap += [p for p in near[q] if p in left]
            left -= set(near[q])
        middle_ = np.mean([inn[q] for q in ring], 0)
        SKY_MOUTHS.append((middle_, np.array([inn[q] for q in ring])))
        for a, b in rim:
            if a not in ring:
                continue
            before = [q for q in near[a] if q != b] if len(near[a]) == 2 else []
            after = [q for q in near[b] if q != a] if len(near[b]) == 2 else []
            OPENINGS.append(dict(ice=ice, cell=cell, seed=seed, middle=middle_, rows=[[w[q] for q in (before[0] if before else a, a, b, after[0] if after else b)] for w in (inn, new)], ends=(bool(before), bool(after))))


def shift_solid():
    """What a board can touch, and what throws the shadow, sink with the vault."""
    if not SHIFTS:
        return
    old, new = (np.concatenate([s[k] for s in SHIFTS]) for k in (0, 1))
    tree = KDTree(len(old))
    for k, p in enumerate(old):
        tree.insert(p, k)
    tree.balance()
    done = 0
    for store in (solid, shade_only):
        for i in range(N):
            for j, v in enumerate(store[i][0]):
                if v[:, 2].max() < old[:, 2].min() - 1 or v[:, 2].min() > old[:, 2].max() + 1:
                    continue
                v = store[i][0][j] = np.array(v, float)  # its own copy: the picture's corners stay where they are until their light layout is made
                for k in range(len(v)):
                    _, e, d = tree.find(v[k])
                    if d < .002:
                        v[k] = new[e]
                        done += 1
    say("skylights: corners of the solid moved", done)


def sky_curve(p, t, ends):
    a0, a1, a2, a3 = (np.asarray(q, float) for q in p)
    a0 = a0 if ends[0] else 2 * a1 - a2
    a3 = a3 if ends[1] else 2 * a2 - a1
    return .5 * (2 * a1 + (a2 - a0) * t + (2 * a0 - 5 * a1 + 4 * a2 - a3) * t * t + (3 * a1 - a0 - 3 * a2 + a3) * t ** 3)


def sky_loose(bm):
    seen = set()
    for v0 in bm.verts:
        if v0 in seen:
            continue
        seen.add(v0)
        stack, part = [v0], []
        while stack:
            v = stack.pop()
            part.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        yield part


def over_opening(x, z, more=0.0):
    for mid, ring in SKY_MOUTHS:
        q = ring[:, [0, 2]] - mid[[0, 2]]
        q = q[np.argsort(np.arctan2(q[:, 1], q[:, 0]))]
        p, inside = np.array([x, z]) - mid[[0, 2]], False
        for a, b in zip(q, np.roll(q, -1, 0)):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
                inside = not inside
        if inside or more and np.hypot(*(q - p).T).min() < more + 2.5 and min(np.hypot(*(a + (b - a) * np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1) - p)) for a, b in zip(q, np.roll(q, -1, 0))) < more:
            return True
    return False


def break_off(part):
    """A pillar whose head would stand in an opening is a broken one: it tapers to a torn end below the roof."""
    P = np.array([v.co for v in sorted(part, key=lambda v: v.index)]).reshape(11, 14, 3)
    r = np.random.default_rng(int(abs(P[0, 0, 1])))
    mid, foot, tall = P.mean(1), P[0, :, 2].mean(), P[-1, :, 2].mean() - P[0, :, 2].mean()
    wide = np.linalg.norm(P[4, :, :2] - mid[4, :2], axis=1).mean()
    for k, w in zip(range(5, 11), (.98, .95, .89, .78, .56, .05)):
        d = P[k, :, :2] - mid[k, :2]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        P[k, :, :2] = mid[k, :2] + d * (wide * w * r.uniform(.86, 1.12, 14))[:, None]
    P[..., 2] = foot + (P[..., 2] - foot) * .72
    P[8:10, :, 2] += r.uniform(-.9, .9, (2, 14)) * tall * .02
    for v, c in zip(sorted(part, key=lambda v: v.index), P.reshape(-1, 3)):
        v.co = c


def sky_sink(bm, roofs, most=5.8, loose_ends=True):
    """What hangs from the vault or holds it up ends inside it, also where it has become thin. What would hang in an opening goes."""
    done, gone, broken, sizes = 0, [], 0, {}
    bm.verts.index_update()
    for part in list(sky_loose(bm)):
        if len(part) > 400:
            continue
        low, c = min(v.co.z for v in part), sum((v.co for v in part), Vector()) / len(part)
        any_hit = False
        for tree in roofs:
            hit = [tree.ray_cast(v.co + Vector((0, 0, 40)), Vector((0, 0, -1)))[0] for v in part]
            some = [h.z for h in hit if h]
            if not some:
                continue
            any_hit = True
            if loose_ends and len(part) == 18 and low - gy(-c.x, -c.y) > 4 and (hit.count(None) >= 9 or max(some) - .35 < low + 1):
                gone += part  # one spike of a bunch, more over the opening than under the roof
                break
            if low > min(some) - 1:
                continue
            if loose_ends and len(part) == 154:
                head = sorted(range(154), key=lambda k: part[k].index)[-14:]
                if sum(hit[k] is None for k in head) >= 3:
                    break_off(part)
                    broken += 1
                    break
            tops = [(h.z if h else min(some)) - .35 for h in hit]
            drop = max(v.co.z - t for v, t in zip(part, tops))
            if loose_ends and len(part) == 18 and drop > most and low - gy(-c.x, -c.y) > 4 and min(some) - gy(-c.x, -c.y) > 5:
                gone += part  # it would reach far out of the roof beside an opening
                break
            if drop <= 0 or drop > most or min(some) - gy(-c.x, -c.y) < 6:
                continue
            for v, t in zip(part, tops):
                if v.co.z > t:
                    v.co.z = t
                    done += 1
            sizes[len(part)] = sizes.get(len(part), 0) + 1
        if loose_ends and not any_hit and len(part) < 20 and over_opening(-c.x, -c.y, 1.2) and low - gy(-c.x, -c.y) > 4:
            gone += part
    if gone:
        bmesh.ops.delete(bm, geom=gone, context="VERTS")
    return done, len(gone), broken, sizes


def sky_lean(bm):
    """Lava that would fall beside the edge of an opening leans back to the roof it comes from."""
    done = []
    for x, z in sorted({(q[0], q[2]) for q in POURS}):
        rows = sorted(q[1] for q in POURS if (q[0], q[2]) == (x, z))
        a, b = (.12, .86) if len(rows) == 3 else (.2, .75)
        tall = (rows[-1] - rows[0]) / (b - a)
        foot, c = rows[0] - a * tall, np.array([x, z])
        for mid, ring in SKY_MOUTHS:
            out = c - mid[[0, 2]]
            far = np.linalg.norm(out)
            if far > 40:
                continue
            out = out / (far + 1e-6)
            edge = ((ring[:, [0, 2]] - mid[[0, 2]]) @ out).max()  # how far the opening reaches towards the lava
            want = edge + 3.2 - far
            if want <= 0:
                continue
            n = 0
            for part in sky_loose(bm):
                q = np.array([(-v.co.x, v.co.z, -v.co.y) for v in part])
                if q[:, 1].min() > foot + 3 or q[:, 1].max() < foot + tall * .6 or np.hypot(q[:, 0] - x, q[:, 2] - z).max() > 9:
                    continue
                for v, w in zip(part, q):
                    v.co = B(w + np.array([out[0], 0, out[1]]) * min(want, 6) * np.clip((w[1] - foot) / tall, 0, 1))
                    n += 1
            if n:
                done.append((round(x), round(z), round(float(want), 1), n))
    return done


exec(compile((ROOT / "tools/ember_ridge.py").read_text(encoding="utf-8"), "ember_ridge.py", "exec"))


def rims(made):
    ridge_ice(made)
    openings(made)
    ridge_normals(made)


def openings(made):
    if not OPENINGS:
        return
    old, new = (np.concatenate([s[k] for s in SHIFTS]) for k in (0, 1))
    tree = KDTree(len(old))
    for k, p in enumerate(B(old)):
        tree.insert(p, k)
    tree.balance()
    new = B(new)
    table = []
    for e, o in enumerate(OPENINGS):
        (_, a, b, _), (_, c, d, _) = o["rows"]
        up = np.mean([c, d], 0) - np.mean([a, b], 0)
        up /= np.linalg.norm(up)
        CUT = o["cut"] = 3 if o["cell"] < 4 else 2
        o["at"] = len(table)
        for t in np.arange(CUT + 1) / CUT:
            low, high = sky_curve(o["rows"][0], t, o["ends"]), sky_curve(o["rows"][1], t, o["ends"])
            for s in (0, .5, 1):
                plain = (a + (b - a) * t) * (1 - s) + (c + (d - c) * t) * s
                p = low * (1 - s) + high * s
                into = o["middle"] - p
                into -= up * (into @ up)
                into /= np.linalg.norm(into) + 1e-9
                q = low + s * 9  # each edge wanders on its own, so the lip is thick here and thin there
                w = float(noise(q[0] + q[1] * .7, q[2] - q[1] * .5, o["cell"] * .55, o["seed"] + 60)) * .11 + float(noise(q[0] - q[1], q[2] + q[1], o["cell"] * .25, o["seed"] + 61)) * .05
                table.append((plain, p + into * (w * o["cell"] + (.24 if s == .5 else 0)), e, t, s))
    spots = KDTree(len(table))
    for k, q in enumerate(table):
        spots.insert(B(q[0]), k)
    spots.balance()

    def spot(v):
        _, k, d = spots.find(v.co)
        return table[k] if d < .02 else None
    g, log = np.random.default_rng(77), []
    roofs, sunk = [BVHTree.FromPolygons([tuple(q) for q in B(v)], f) for v, f in SKY_ROOFS], []
    for i, ob in made.get("Lava", ()):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        q = sky_lean(bm), sky_sink(bm, roofs, 12, False)
        ends = [v for part in list(sky_loose(bm)) if len(part) <= 90 for v in part if over_opening(-v.co.x, -v.co.y, 1.6) and v.co.z - gy(-v.co.x, -v.co.y) > 3.5]
        if ends:  # a glowing vein ends where the vault ends
            bmesh.ops.delete(bm, geom=ends, context="VERTS")
            say("lava veins cut at an opening: section, corners", i, len(ends))
        if q[0] or q[1][0] or ends:
            bm.to_mesh(ob.data)
            say("lava (leans back to its roof: x, z, metres, corners; sunk into it)", i, q)
        bm.free()
    for i, ob in made.get("Basalt", ()):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        shifted = 0
        for v in bm.verts:
            _, k, d = tree.find(v.co)
            if d < .003:
                v.co = new[k]
                shifted += 1
        k = sky_sink(bm, roofs)
        shifted += sum(k[:3])
        if sum(k[:3]):
            sunk.append((i, *k))
        wall = []
        for f in bm.faces:
            if len(f.verts) == 4:
                q = [spot(v) for v in f.verts]
                if all(q) and sorted(r[4] for r in q) == [0, 0, 1, 1]:
                    wall.append(f)
        if not wall:
            if shifted:
                bm.to_mesh(ob.data)
            bm.free()
            continue
        side = lambda e: [spot(v) for v in e.verts]
        along = {e for f in wall for e in f.edges if (lambda q: q[0][4] == q[1][4])(side(e))}
        corner = {v for f in wall for v in f.verts}
        for cuts in (2, 1):
            part = [e for e in along if e.is_valid and OPENINGS[side(e)[0][2]]["cut"] == cuts + 1]
            if part:
                bmesh.ops.subdivide_edges(bm, edges=part, cuts=cuts)
        rung = []
        for e in bm.edges:
            q = side(e)
            if all(q) and {q[0][4], q[1][4]} == {0, 1} and (e.verts[0].co - e.verts[1].co).length < 3.5:
                rung.append(e)
        bmesh.ops.subdivide_edges(bm, edges=rung, cuts=1)
        light, col, hold = bm.loops.layers.uv["Light"], bm.loops.layers.color["Col"], {}
        for v in bm.verts:
            q = spot(v)
            if q:
                hold[v] = q
        lip = [f for f in bm.faces if len({hold[v][4] for v in f.verts if v in hold}) == 2 and all(v in hold for v in f.verts)]
        ice = {e for e, o in enumerate(OPENINGS) if o["ice"]}
        shine = {}
        for f in lip:
            for l in f.loops:
                _, _, e, t, s = hold[l.vert]
                if s == .5:
                    shine[e, round(t * OPENINGS[e]["cut"])] = tuple(l[light].uv)
                c = l[col]
                l[col] = (c[0], (0, .85, 1)[int(s * 2)], (1, .88, .38)[int(s * 2)] if e in ice else 0, 1)  # snow lies on the lip
            for e in f.edges:
                e.smooth = True
        for v, q in hold.items():
            v.co = B(q[1])
        ring = {f for v in hold for f in v.link_faces}
        bmesh.ops.triangulate(bm, faces=[f for f in ring if f.is_valid and len(f.verts) > 3])
        spikes = 0
        for e in sorted({hold[v][2] for v in hold if hold[v][2] in ice}):
            CUT, big = OPENINGS[e]["cut"], OPENINGS[e]["cell"] > 4
            for k in range(CUT):
                uv = shine.get((e, k)) or shine.get((e, k + 1))
                if uv is None or g.uniform() < (.45 if big else .34):
                    continue
                here = {(t, s): p for _, p, e_, t, s in table[OPENINGS[e]["at"]:OPENINGS[e]["at"] + (CUT + 1) * 3]}
                t = k / CUT
                p = here[t, 0] * .7 + here[t, .5] * .3
                p = p + (here[(k + 1) / CUT, 0] - here[t, 0]) * g.uniform(.1, .9)
                long = g.uniform(.35, 1) ** 2 * (3.4 if big else 1.9)
                r = .06 + .055 * long
                turn = g.uniform(0, 6)
                rows = []
                for y, w in ((.28, 1.25), (-long * .38, .55)):
                    rows.append([bm.verts.new(B(p + [math.cos(a) * r * w, y, math.sin(a) * r * w])) for a in np.arange(4) * np.pi / 2 + turn])
                tip = bm.verts.new(B(p + [g.normal(0, .03), -long, g.normal(0, .03)]))
                tone = g.uniform(.3, 1)
                for a in range(4):
                    b = (a + 1) % 4
                    for face in ((rows[0][a], rows[0][b], rows[1][b], rows[1][a]), (rows[1][a], rows[1][b], tip)):
                        f = bm.faces.new(face)
                        f.normal_update()
                        if f.normal.dot(f.calc_center_median() - Vector(B(p + [0, -long * .3, 0]))) * 1.0 < 0:
                            f.normal_flip()
                        f.smooth = True
                        for l in f.loops:
                            l[light].uv, l[col] = uv, (tone, 0, 1, 1)
                spikes += 1
        was = len(ob.data.polygons)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.validate()
        log.append((i, len(wall), spikes, shifted, len(ob.data.polygons) - was))
    say("hanging things (section, corners sunk, corners that hung in an opening, broken pillars, things by size)", sunk)
    say("skylights (section, pieces of rim, icicles, corners sunk, more faces)", log)
