"""Leaves out what no player can ever see: undersides, backs against walls, faces inside other pieces. Used by hub_hut.py.
Every face is looked at from places where a head can be (inside, terrace, round the hut); hidden ones go. The look does not change."""
import math, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hub_layout as L
def heads():
    """Seated, standing, tall, and standing on a table; inside also above furniture, because people lean and climb."""
    P = []; R = np.random.default_rng(3); j = lambda: R.uniform(-.25, .25, 2)
    for x in np.arange(-8.7, 8.8, 1.05):
        for y in np.arange(-14.2, -1.7, 1.05):
            for z in (.75, 1.25, 1.7, 2.6): a, b = j(); P.append((min(8.8, max(-8.8, x + a)), min(-1.8, max(-14.3, y + b)), z))
    for x in np.arange(-9.5, 9.6, 1.6):
        for y in np.arange(-.8, 22, 1.6):
            for z in (.8, 1.65, 2.3): a, b = j(); P.append((x + a, max(-.95, y + b), z + min(0, L.snow_y(x, y))))
    for d in (.9, 2.6, 5.2):          # round the hut on the snow
        for x in np.arange(-9.4 - d, 9.5 + d, 1.9): P += [(x, -15.0 - d, L.snow_y(x, -15 - d) + z) for z in (.8, 1.7)]
        for y in np.arange(-15 - d, 12, 1.9): P += [(s * (10.2 + d), y, L.snow_y(s * (10.2 + d), y) + z) for z in (.8, 1.7) for s in (-1, 1)]
    for x in (-9, -5, 0, 5, 9): P += [(x, y, L.snow_y(x, 22) - (y - 22) * .25 + 1.6) for y in (24, 29, 36)]
    return np.array(P)
def trim(G, skip=('Fx', 'Bulbs', 'Glass', 'Sway', 'Fur'), cells_off=('Skin',)):
    t0 = time.time(); H = heads(); V_, F_, base = [], [], 0; todo = []
    for (cell, name), ps in G.items():
        if name in skip or cell in cells_off: continue
        for p in ps: V_ += p.v; F_ += [[i + base for i in f] for f in p.f]; base += len(p.v); todo.append(p)
    T = BVHTree.FromPolygons(V_, F_, epsilon=0.0); cast = T.ray_cast; rng = np.random.default_rng(1); out = 0; tot = 0; m = 0
    def free(p, e):
        d = e - p; l = d.length; d /= l; o = p; left = l - .02
        for _ in range(12):
            h, n, i, k = cast(o, d, left)
            if h is None: return True
            if n.dot(d) < 0: return False      # a front stops the eye, a back is not drawn
            o = h + d * .0008; left -= k + .0008
            if left <= 0: return True
        return False
    def second(v, d, n): o = np.nonzero(v @ np.array(n) > .015 * d)[0]; return rng.permutation(o)[:260]      # a longer look before anything goes
    KEEP = []; base = 0
    for q in todo:
        base += len(q.f)
        if getattr(q, 'keep', False): KEEP.append([True] * len(q.f)); continue
        keep = []
        for f in q.f:
            P = [q.v[i] for i in f]; c = sum(P, Vector()) / len(P); n = Vector()
            for i in range(1, len(P) - 1): n += (P[i] - P[0]).cross(P[i + 1] - P[0])
            tot += len(f) - 2
            if n.length < 1e-12: keep.append(False); out += len(f) - 2; continue
            n.normalize(); pts = [c] + [c.lerp(p, .86) for p in P] + [c.lerp((a + b) / 2, .9) for a, b in zip(P, P[1:] + P[:1])]
            if len(P) == 4:
                e0, e1 = (P[1] - P[0]).length + (P[2] - P[3]).length, (P[2] - P[1]).length + (P[3] - P[0]).length; a, b = min(12, int(e0 / .5) + 1), min(12, int(e1 / .5) + 1)
                if a * b > 1: pts += [P[0].lerp(P[1], (i + .5) / a).lerp(P[3].lerp(P[2], (i + .5) / a), (k + .5) / b) for i in range(a) for k in range(b)]
            v = H - np.array(c); d = np.linalg.norm(v, axis=1); ok = np.nonzero(v @ np.array(n) > .015 * d)[0]; ok = ok[np.argsort(d[ok])]; ok = np.concatenate([ok[:46], rng.permutation(ok[46:])[:46]]) if len(ok) > 92 else ok; E = [Vector(H[i]) for i in ok]; pts = [p + n * .002 for p in pts]; seen = any(free(p, e) for e in E for p in pts[:1]) or any(free(p, e) for p in pts[1:] for e in E); seen = seen or any(free(p, Vector(H[i])) for i in second(v, d, n) for p in pts[:4]); keep.append(seen); out += 0 if seen else len(f) - 2
        KEEP.append(keep)
    # then the test the other way round: looks in all directions, and whatever they do meet comes back
    own = [(a, b) for a, ks in enumerate(KEEP) for b in range(len(ks))]; back = 0
    for e, d in zip(H[rng.integers(0, len(H), 600000)], rng.normal(size=(600000, 3))):
        o, d = Vector(e), Vector(d).normalized()
        for _ in range(12):
            h, n, i, k = cast(o, d)
            if h is None: break
            if n.dot(d) < 0:
                a, b = own[i]
                if not KEEP[a][b]: KEEP[a][b] = True; back += 1; out -= len(todo[a].f[b]) - 2
                break
            o = h + d * .0008
    for q, keep in zip(todo, KEEP):
        k = [i for i, s in enumerate(keep) if s]
        if len(k) < len(q.f): q.f = [q.f[i] for i in k]; q.uv = [q.uv[i] for i in k]; q.t = [q.t[i] for i in k]; q.c = [q.c[i] for i in k]; use = sorted({i for f in q.f for i in f}); mp = {a: b for b, a in enumerate(use)}; q.v = [q.v[i] for i in use]; q.f = [[mp[i] for i in f] for f in q.f]; q.n = q.n and [q.n[i] for i in use]
    for k in list(G): G[k] = [p for p in G[k] if p.f]
    print(f'SEEN: {tot} triangles, {out} never visible and left out ({back} faces fetched back), {len(H)} places, {time.time() - t0:.0f}s', flush=True)
