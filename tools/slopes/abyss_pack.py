"""Black Abyss, last step before Unity: every section of ice as ready vertex buffers, near and far, the inside apart from the back of the glacier (nobody inside sees that); a light body to ride against;
the glow on the snow as a picture; the shafts of light. After abyss_light.py for each of the three blocks: python tools/slopes/abyss_pack.py"""
import struct
import sys
from pathlib import Path

import numpy as np
import pymeshlab
from numba import njit, prange
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import abyss_parts as P_
import abyss_rails
import black_abyss as ab

ROOT, OUT = P_.ROOT, P_.OUT
(OUT / "bin").mkdir(exist_ok=True)
ZB, CH, N = P_.ZB, P_.CH, P_.N
LAY = np.dtype([("p", "<f4", 3), ("n", "i1", 4), ("c", "u1", 4), ("l", "u1", 4)])
root = lambda a, top: (np.sqrt(np.clip(a / top, 0, 1)) * 255 + .5).astype(np.uint8)
unit = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)


def corners(V, Nw, soak, ao, rime, down, light, sun):
    o = np.zeros(len(V), LAY)
    o["p"], o["n"][:, :3] = V, np.round(np.clip(Nw, -1, 1) * 127)
    o["c"] = np.stack([root(soak, 2), unit(ao), unit(rime), unit(down / 62)], 1)
    o["l"] = np.c_[root(light, 3), unit(sun)]
    return o


def mended(V, Nw, T):
    """No corner without a direction: it would come out black."""
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    s = np.zeros((len(V), 3))
    for k in range(3):
        np.add.at(s, T[:, k], fn)
    bad = np.linalg.norm(Nw, axis=1) < .5
    s[np.linalg.norm(s, axis=1) < 1e-6] = [0, 1, 0]
    return np.where(bad[:, None], s / np.linalg.norm(s, axis=1, keepdims=True), Nw)


def thin(V, T, n, weight=None):
    s = pymeshlab.MeshSet()
    s.add_mesh(pymeshlab.Mesh(vertex_matrix=V.astype(np.float64), face_matrix=T, **({} if weight is None else dict(v_scalar_array=weight.astype(np.float64)))))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.3, preserveboundary=True, boundaryweight=.5, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=weight is not None)
    k = s.current_mesh()
    return k.vertex_matrix(), k.face_matrix()


def farther(V, T, n):
    """The ice for a look from further off. What nobody sees was taken out of it, so it is full of open edges: kept as they are they use up nearly all the faces, and the halls become a few boards. Here they may move, at a price."""
    s = pymeshlab.MeshSet()
    s.add_mesh(pymeshlab.Mesh(vertex_matrix=V.astype(np.float64), face_matrix=T))
    s.meshing_merge_close_vertices(threshold=pymeshlab.PureValue(.02))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.3, preserveboundary=False, boundaryweight=100, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.1)
    k = s.current_mesh()
    return k.vertex_matrix(), k.face_matrix()


def cut(name, data, tri, keep, lap=0.0):
    z = data["p"][tri][:, :, 2]
    for i in range(N):
        a, b = ZB + i * CH, ZB + (i + 1) * CH
        c = z.mean(1)
        t = tri[keep & ((c >= a) & (c < b) if not lap else (z.max(1) > a - lap) & (z.min(1) < b + lap))]
        if len(t):
            u, inv = np.unique(t, return_inverse=True)
            yield i, name, data[u], inv.reshape(-1, 3)


def join(a, b):
    return np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1] + len(a[0])])


def shape_in(m, l, q, z0=747.0, side=1, size=3.0, up=2.0):
    """The first sight of the mammoth: something big and dark, deep in the clear ice of the cathedral's wall. The wall gets finer there and lets less light through where it stands behind it."""
    d = np.load(OUT / "mammoth.npz")
    f, at = d["sdf"], d["at"]
    deep = np.minimum(f.min(2), f[:, :, ::-1].min(2))  # seen from the side: along its body and up; below zero inside
    V, T = m["V"], m["T"]
    u = lambda V: (V[:, 0] - np.interp(V[:, 2], q["zz"], q["cx"])) * side
    foot = np.interp(z0, q["zz"], q["by"]) + up
    c, uc = V[T].mean(1), u(V[T].mean(1))
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    wall = (uc > 30) & (uc < 85) & (np.abs(c[:, 2] - z0) < 4.6 * size) & (c[:, 1] > foot - 3) & (c[:, 1] < foot + 5 * size) & ((n[:, 0] * side < -.25) | (m["N"][T].mean(1)[:, 0] * side < -.25))
    per = [k for k in m if k not in ("V", "T") and len(m[k]) == len(V)]
    lk = [k for k in ("ice", "sun") if len(l[k]) == len(V)]
    pick, rest = T[wall], T[~wall]
    for _ in range(3):  # split its edges longer than 70 cm; neighbours outside are split with them, so nothing tears
        tri = np.concatenate([pick, rest])
        np_ = len(pick)
        e = np.sort(np.stack([pick[:, [0, 1]], pick[:, [1, 2]], pick[:, [2, 0]]], 1).reshape(-1, 2), 1)
        e = np.unique(e, axis=0)
        e = e[np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) > .7]
        if not len(e):
            break
        new = {(int(a), int(b)): len(V) + i for i, (a, b) in enumerate(e)}
        V = np.concatenate([V, (V[e[:, 0]] + V[e[:, 1]]) / 2])
        for k in per:
            a = m[k]
            m[k] = np.concatenate([a, a[e[:, 0]] if a.dtype.kind in "iub" else ((a[e[:, 0]] + a[e[:, 1]]) / 2).astype(a.dtype)])
        for k in lk:
            l[k] = np.concatenate([l[k], (l[k][e[:, 0]] + l[k][e[:, 1]]) / 2])
        touched = np.zeros(len(V), bool)
        touched[e.ravel()] = True
        out = ([], [])
        hit = touched[tri].sum(1) >= 2
        keep_rest = rest[~hit[np_:]]
        for i in np.where(hit)[0]:
            t = [int(a) for a in tri[i]]
            mid = [new.get((min(a, b), max(a, b))) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]
            o = out[int(i >= np_)]
            s = sum(a is not None for a in mid)
            if s == 0:
                o.append(t)
            elif s == 3:
                o += [[t[0], mid[0], mid[2]], [mid[0], t[1], mid[1]], [mid[2], mid[1], t[2]], mid]
            else:
                while mid[0] is None or (s == 2 and mid[2] is not None):  # turn it until the split edges come first
                    t, mid = t[1:] + t[:1], mid[1:] + mid[:1]
                o += [[t[0], mid[0], t[2]], [mid[0], t[1], t[2]]] if s == 1 else [[mid[0], t[1], mid[1]], [t[0], mid[0], mid[1]], [t[0], mid[1], t[2]]]
        pick = np.concatenate([pick[~hit[:np_]], np.array(out[0], T.dtype).reshape(-1, 3)])
        rest = np.concatenate([keep_rest, np.array(out[1], T.dtype).reshape(-1, 3)])
    m["V"], m["T"] = V, np.concatenate([pick, rest])
    on = np.zeros(len(V), bool)
    on[np.unique(pick)] = True
    a, b = ((V[:, 2] - z0) / size - at[0]) / at[3], ((V[:, 1] - foot) / size - at[1]) / at[3]  # it looks down the run, like everyone
    a, b = a.clip(0, deep.shape[0] - 1.01), b.clip(0, deep.shape[1] - 1.01)
    i, j, s, t = a.astype(int), b.astype(int), a % 1, b % 1
    v = (deep[i, j] * (1 - s) + deep[i + 1, j] * s) * (1 - t) + (deep[i, j + 1] * (1 - s) + deep[i + 1, j + 1] * s) * t
    dark = on * (1 - np.clip((v * size + .55) / 1.1, 0, 1))
    clear = on * np.exp(-np.maximum(v * size, 0) / 5.0)  # round it the ice is clean and lets more light through: it stands out
    m["rime"] = m["rime"] * (1 - .85 * clear)
    m["soak"] = (m["soak"] + .38 * clear) * (1 - dark) + .015 * dark
    l["ice"] = l["ice"] * (1 - .72 * dark)[:, None]
    print("[pack] the shape in the wall:", int(wall.sum()), "faces became", len(pick), "dark corners", int((dark > .5).sum()))
    return m, l


def scraps(m, l):
    """Bits of the glacier's floor that were left lying a metre under the snow: nobody sees them, but for the corners that come through it as flat splinters."""
    V, T = m["V"].astype(float), m["T"]
    W, w = np.unique(V.round(3), axis=0, return_inverse=True)
    tw = w.ravel()[T]
    lab = connected_components(coo_matrix((np.ones(2 * len(tw)), (np.r_[tw[:, 0], tw[:, 1]], np.r_[tw[:, 1], tw[:, 2]])), (len(W), len(W))), directed=False)[1][tw[:, 0]]
    over = V[:, 1] - np.ravel(ab.rim(V[:, 0], V[:, 2]))
    gone = np.zeros(len(T), bool)
    n, points = 0, [np.zeros((0, 3))]
    for c in np.unique(lab):
        f = lab == c
        i = np.unique(T[f])
        if (m["kind"][i] == 1).mean() > .6 and over[i].max() < 1.2 and m["deep"][i].max() < .5:
            gone |= f
            n += 1
            points.append(V[i])
    m["T"] = T[~gone]
    print("[pack] scraps of the floor under the snow taken away:", n, "faces", int(gone.sum()))
    return m, l, np.concatenate(points)


def without(sv, st, points):
    """The body without the same scraps. It is thinned out with them and loses them afterwards, so all the rest of it stays as it was, corner for corner."""
    if not len(points):
        return sv, st
    t = np.unique(sv.astype(np.float32).round(3), axis=0, return_inverse=True)[1].ravel()[st]
    k = int(t.max()) + 1
    lab = connected_components(coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (k, k)), directed=False)[1][t[:, 0]]
    over = sv[:, 1] - np.ravel(ab.rim(sv[:, 0], sv[:, 2]))
    near = cKDTree(points).query(sv)[0] < 1.6
    gone = np.zeros(len(st), bool)
    n = 0
    for c in np.unique(lab):
        f = lab == c
        i = np.unique(st[f])
        if f.sum() < 1500 and over[i].max() < 2 and near[i].mean() > .9:
            gone |= f
            n += 1
    print("[pack] and out of the body:", n, "pieces,", int(gone.sum()), "faces")
    return sv, st[~gone]


@njit(parallel=True, cache=True, fastmath=True)
def look(F, g):
    """The field between its points, positive in the ice."""
    o = np.empty(len(g), np.float32)
    a, b, c = F.shape
    for n in prange(len(g)):
        x, y, z = min(max(g[n, 0], 0), a - 1.001), min(max(g[n, 1], 0), b - 1.001), min(max(g[n, 2], 0), c - 1.001)
        i, j, k = int(x), int(y), int(z)
        f, e, d = x - i, y - j, z - k
        o[n] = (((F[i, j, k] * (1 - f) + F[i + 1, j, k] * f) * (1 - e) + (F[i, j + 1, k] * (1 - f) + F[i + 1, j + 1, k] * f) * e) * (1 - d)
                + ((F[i, j, k + 1] * (1 - f) + F[i + 1, j, k + 1] * f) * (1 - e) + (F[i, j + 1, k + 1] * (1 - f) + F[i + 1, j + 1, k + 1] * f) * e) * d)
    return o


def split(T, new):
    """Every face with a corner given on one of its edges becomes two, three or four; both sides of an edge see the same corner, so nothing tears."""
    out, keep = [], []
    for i, t in enumerate(T.tolist()):
        mid = [new.get((min(a, b), max(a, b))) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]
        s = sum(a is not None for a in mid)
        if s == 0:
            keep.append(i)
        elif s == 3:
            out += [[t[0], mid[0], mid[2]], [mid[0], t[1], mid[1]], [mid[2], mid[1], t[2]], mid]
        else:
            while mid[0] is None or (s == 2 and mid[2] is not None):
                t, mid = t[1:] + t[:1], mid[1:] + mid[:1]
            out += [[t[0], mid[0], t[2]], [mid[0], t[1], t[2]]] if s == 1 else [[mid[0], t[1], mid[1]], [t[0], mid[0], mid[1]], [t[0], mid[1], t[2]]]
    return np.concatenate([T[keep], np.array(out, T.dtype).reshape(-1, 3)])


def folds(T, V, back=-.55):
    """The corners of every two neighbours that lie nearly back to back, and of faces with next to no area."""
    p = V[T]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    a = np.linalg.norm(n, axis=1)
    n /= a[:, None] + 1e-12
    e = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1).astype(np.int64)
    k = e[:, 0] * (len(V) + 1) + e[:, 1]
    o = np.argsort(k, kind="stable")
    f = np.repeat(np.arange(len(T)), 3)[o]
    s = np.flatnonzero(k[o][1:] == k[o][:-1])
    s = s[(n[f[s]] * n[f[s + 1]]).sum(1) < back]
    return np.unique(T[np.unique(np.concatenate([f[s], f[s + 1], np.flatnonzero(a < 2e-3)]))])


def lips(m, l, q, F, block, most):
    """Where the roof breaks off into a hole or a hollow its edge is one sharp crease, and thinned out it runs straight from corner to corner. Each such crease is drawn round through its neighbours, as water would
    melt it, and broken a little up and down on the way: three times over, the ones that look longest from the way first."""
    zz, uu, hh, cx, by = q["zz"], q["uu"], q["hh"], q["cx"], q["by"]
    st = zz[1] - zz[0]
    grid = lambda v: np.stack([(v[:, 2] - zz[0]) / st, (v[:, 0] - np.interp(v[:, 2], zz, cx) - uu[0]) / st, (v[:, 1] - np.interp(v[:, 2], zz, by) - hh[0]) / st], 1)
    slopes = np.gradient(by, zz), np.gradient(cx, zz)
    rides = cKDTree(np.concatenate([np.stack([ab.S.centre(z) + ab.way(k)(z), np.interp(z, zz, by) + 2, z], 1) for k in ab.WAYS for z in [np.arange(zz[0], zz[-1], 4.0)]]))
    beast = np.load(OUT / "beast_at.npz")["at"][:3]
    spent, dice = np.zeros(N, int), np.random.default_rng(77)
    where = lambda z: np.clip((z - ZB) // CH, 0, N - 1).astype(int)
    for turn in range(3):
        V, T = m["V"].astype(float), m["T"]
        p = V[T]
        fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        e = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1).astype(np.int64)
        k = e[:, 0] * (len(V) + 1) + e[:, 1]
        o = np.argsort(k, kind="stable")
        f = np.repeat(np.arange(len(T)), 3)[o]
        s = np.flatnonzero(k[o][1:] == k[o][:-1])
        n0_, n1_ = fn[f[s]], fn[f[s + 1]]
        third = lambda f_, e_: V[(T[f_] * ((T[f_] != e_[:, :1]) & (T[f_] != e_[:, 1:]))).sum(1)]
        e = e[o][s]
        out = ((third(f[s + 1], e) - V[e[:, 0]]) * n0_).sum(1) < 0  # sticks out; a corner that goes in is no rim
        bend_ = (n0_ * n1_).sum(1)
        sharp = out & (bend_ < .74)
        e, n, bend_ = e[sharp], n0_[sharp] + n1_[sharp], bend_[sharp]
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        # the crease goes on at each end into the one that bends least
        a, b = V[e[:, 0]], V[e[:, 1]]
        d = (b - a) / (np.linalg.norm(b - a, axis=1, keepdims=True) + 1e-9)
        at = {}
        for i, (x, y) in enumerate(e.tolist()):
            at.setdefault(x, []).append((i, y, 1.0))
            at.setdefault(y, []).append((i, x, -1.0))

        def on(i, v, way):  # the corner after v
            best, to = .25, None
            for j, w, sg in at[v]:
                c = float(d[j] @ d[i]) * sg * way
                if j != i and c > best:
                    best, to = c, w
            return to

        far = rides.query((a + b) / 2)[0]
        L = np.linalg.norm(b - a, axis=1)
        over = np.minimum(a[:, 1] - np.ravel(ab.rim(a[:, 0], a[:, 2])), b[:, 1] - np.ravel(ab.rim(b[:, 0], b[:, 2])))
        ok = (L > .8) & (far < 110) & (L / np.maximum(far, 20) > .022) & (over > np.where(far < 18, 7, 2.5)) & (m["deep"][e].max(1) < .3) & (np.linalg.norm(a - beast, axis=1) > 13)
        ok &= ~((m["kind"][e] == 2).all(1) & (over > 40))
        seen = L / np.maximum(far, 20) * np.where((n[:, 1] < .35) & (over > 7), 2.4, 1.0) * np.where(bend_ < .62, 1.0, .6) * np.where((m["kind"][e] == 2).any(1), .4, 1.0)  # the edges of the roof overhead come first
        order = np.flatnonzero(ok)
        order = order[np.argsort(-seen[order])]
        sec = where((a[:, 2] + b[:, 2]) / 2)
        take = np.concatenate([order[sec[order] == s_][:max(0, int((most - spent[s_]) / 2.2))] for s_ in np.unique(sec[order])] or [np.zeros(0, int)]).astype(int)
        if not len(take):
            break
        mid, wob = np.empty((len(take), 3)), dice.normal(0, 1, (len(take), 2)).clip(-1.6, 1.6)
        for q_, i in enumerate(take):
            x, y = int(e[i, 0]), int(e[i, 1])
            u, w = on(i, x, -1.0), on(i, y, 1.0)
            pu, pw = V[u] if u is not None else 2 * a[i] - b[i], V[w] if w is not None else 2 * b[i] - a[i]
            c = (9 * (a[i] + b[i]) - pu - pw) / 16
            lim = .30 * L[i]
            v_ = c - (a[i] + b[i]) / 2
            c = (a[i] + b[i]) / 2 + v_ * min(1, lim / (np.linalg.norm(v_) + 1e-9))
            side = np.cross(d[i], n[i])
            mid[q_] = c + (side * wob[q_, 0] * .085 - n[i] * abs(wob[q_, 1]) * .07) * L[i]
        e_, sec_ = e[take], sec[take]
        n0 = len(V)
        if turn < 2:  # the old corners themselves give way too, or a hole with five of them keeps five kinks; only up in the roof, where nobody rides
            i_ = np.flatnonzero(ok & (over > 7))
            to, many = np.zeros_like(V), np.zeros(n0)
            for x, y in ((e[i_, 0], e[i_, 1]), (e[i_, 1], e[i_, 0])):
                np.add.at(to, x, V[y])
                np.add.at(many, x, 1)
            c_ = np.flatnonzero(many == 2)
            step = .42 * (to[c_] / 2 - V[c_])
            size = np.linalg.norm(step, axis=1, keepdims=True)
            step *= np.minimum(1, 1.1 / (size + 1e-9))
            was = folds(T, V, -.93)
            for _ in range(6):
                W = V.copy()
                W[c_] += step
                worse = np.isin(c_, np.setdiff1d(folds(T, W, -.93), was))
                if not worse.any():
                    break
                c_, step = c_[~worse], step[~worse]
            V = V.copy()
            V[c_] += step
            m["V"] = V.astype(m["V"].dtype)
            print(f"[pack] {block} lips: {len(c_)} corners of the roof's rims moved by {np.median(np.linalg.norm(step, axis=1)) if len(c_) else 0:.2f} m, at most {np.linalg.norm(step, axis=1).max() if len(c_) else 0:.2f}")
        for _ in range(8):
            T_ = split(T, {(int(i), int(j)): n0 + k_ for k_, (i, j) in enumerate(e_)})
            bad_ = folds(T_, np.concatenate([V, mid]), -.93)
            bad_ = np.unique(bad_[bad_ >= n0]) - n0
            if not len(bad_):
                break
            hold = np.ones(len(e_), bool)
            hold[bad_] = False
            e_, mid, sec_ = e_[hold], mid[hold], sec_[hold]
        if not len(e_):
            break
        g = grid(mid)
        gn = np.stack([look(F, g - np.eye(3)[k_] * .9) - look(F, g + np.eye(3)[k_] * .9) for k_ in range(3)], 1).astype(float)
        gn /= np.linalg.norm(gn, axis=1, keepdims=True) + 1e-9
        nw = np.stack([gn[:, 1], gn[:, 2], gn[:, 0] - gn[:, 1] * np.interp(mid[:, 2], zz, slopes[1]) - gn[:, 2] * np.interp(mid[:, 2], zz, slopes[0])], 1)
        nw /= np.linalg.norm(nw, axis=1, keepdims=True) + 1e-9
        for k_ in m:
            c = m[k_]
            if k_ not in ("V", "T") and len(c) == n0:
                m[k_] = np.concatenate([c, c[e_[:, 0]] if c.dtype.kind in "iub" else ((c[e_[:, 0]] + c[e_[:, 1]]) / 2).astype(c.dtype)])
        for k_ in ("ice", "sun"):
            l[k_] = np.concatenate([l[k_], (l[k_][e_[:, 0]] + l[k_][e_[:, 1]]) / 2])
        m["N"][n0:], m["Ng"][n0:], m["g"][n0:] = nw, gn, g
        m["V"], m["T"] = np.concatenate([m["V"], mid.astype(m["V"].dtype)]), split(T, {(int(i), int(j)): n0 + k_ for k_, (i, j) in enumerate(e_)})
        spent += np.bincount(sec_, minlength=N) * 2
        print(f"[pack] {block} lips, round {turn}: {int(ok.sum())} creases seen, {len(e_)} of {len(take)} drawn round, faces {len(T)} -> {len(m['T'])}")
    return m, l, spent


def regrown(m, l, q, F, block, most, spent):
    """The rims of the holes in the roof, the edges of the pillars: thinned out they had five or six corners and stood against the light like cut out of card. Where an edge leaves the ice as it was grown, it gets a corner
    there, on the grown surface itself, the worst first and not more than `most` for one hundred metres."""
    zz, uu, hh, cx, by = q["zz"], q["uu"], q["hh"], q["cx"], q["by"]
    st = zz[1] - zz[0]
    base = np.gradient(by, zz), np.gradient(cx, zz)
    grid = lambda v: np.stack([(v[:, 2] - zz[0]) / st, (v[:, 0] - np.interp(v[:, 2], zz, cx) - uu[0]) / st, (v[:, 1] - np.interp(v[:, 2], zz, by) - hh[0]) / st], 1)
    world = lambda g: np.stack([np.interp(zz[0] + g[:, 0] * st, zz, cx) + uu[0] + g[:, 1] * st, np.interp(zz[0] + g[:, 0] * st, zz, by) + hh[0] + g[:, 2] * st, zz[0] + g[:, 0] * st], 1)

    def slope(g, e=.9):
        n = np.stack([look(F, g - np.eye(3)[k] * e) - look(F, g + np.eye(3)[k] * e) for k in range(3)], 1).astype(float)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)

    rides = cKDTree(np.concatenate([np.stack([ab.S.centre(z) + ab.way(k)(z), np.interp(z, zz, by) + 2, z], 1) for k in ab.WAYS for z in [np.arange(zz[0], zz[-1], 4.0)]]))
    beast = np.load(OUT / "beast_at.npz")["at"][:3]  # it sleeps in the wall: round it the ice keeps the shape of its hollow
    for turn in range(4):
        V, T = m["V"].astype(float), m["T"]
        e = np.unique(np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0)
        a, b = e.T
        far = rides.query((V[a] + V[b]) / 2)[0]
        over = V[:, 1] - np.ravel(ab.rim(V[:, 0], V[:, 2]))
        long_ = np.linalg.norm(V[a] - V[b], axis=1)
        ok = (long_ > .9) & (far < 95) & (m["kind"][a] != 2) & (m["kind"][b] != 2) & (over[a] > -.5) & (over[b] > -.5) & (m["deep"][a] < .3) & (m["deep"][b] < .3) & (np.linalg.norm(V[a] - beast, axis=1) > 13)
        e, far, long_ = e[ok], far[ok], long_[ok]
        g = (grid(V[e[:, 0]]) + grid(V[e[:, 1]])) / 2
        n = m["Ng"][e[:, 0]].astype(float) + m["Ng"][e[:, 1]]
        n = np.where((np.linalg.norm(n, axis=1) < .5)[:, None], slope(g), n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9))
        reach = np.arange(-15, 16) * .2  # in cells
        f = np.stack([look(F, g + n * s) for s in reach], 1)
        cross = (f[:, :-1] > 0) & (f[:, 1:] <= 0)  # from ice into air, going outwards
        at = np.where(cross, reach[:-1] + .2 * f[:, :-1] / np.where(cross, f[:, :-1] - f[:, 1:], 1), 99)
        off = at[np.arange(len(at)), np.abs(at).argmin(1)]
        off = np.where(np.abs(off) > np.maximum(.45 * long_ / st, .5), 99, off)
        bad = np.where(np.abs(off) < 50, np.abs(off) * st, 0) * 60 / np.maximum(far, 22)  # how far it is off, as it looks from the way
        mid = world(g + n * off[:, None])
        low = (mid[:, 1] - np.ravel(ab.rim(mid[:, 0], mid[:, 2])) < 7) & (far < 16)
        bad[low & (np.abs(off) * st > .3)] = 0  # what a rider can touch stays where its body is
        sec = np.clip((mid[:, 2] - ZB) // CH, 0, N - 1).astype(int)
        order = np.argsort(-bad)
        order = order[bad[order] > .30]
        take = np.zeros(len(e), bool)
        for s in np.unique(sec[order]):
            o = order[sec[order] == s][:max(0, int((most - spent[s]) / 2.2))]  # one more corner is two more faces
            take[o] = True
        if not take.any():
            break
        e, g, n, off, mid = e[take], g[take], n[take], off[take], mid[take]
        n0 = len(V)
        gn = slope(g + n * off[:, None])
        s_ = np.interp(mid[:, 2], zz, base[0]), np.interp(mid[:, 2], zz, base[1])
        nw = np.stack([gn[:, 1], gn[:, 2], gn[:, 0] - gn[:, 1] * s_[1] - gn[:, 2] * s_[0]], 1)
        nw /= np.linalg.norm(nw, axis=1, keepdims=True) + 1e-9
        for _ in range(8):  # a corner that would fold the ice over on itself is not put
            T_ = split(T, {(int(i), int(j)): n0 + k for k, (i, j) in enumerate(e)})
            bad_ = folds(T_, np.concatenate([V, mid]))
            bad_ = np.unique(bad_[bad_ >= n0]) - n0
            if not len(bad_):
                break
            hold = np.ones(len(e), bool)
            hold[bad_] = False
            e, g, n, off, mid, gn, nw = (a[hold] for a in (e, g, n, off, mid, gn, nw))
        if not len(e):
            break
        new = {(int(i), int(j)): n0 + k for k, (i, j) in enumerate(e)}
        for k in m:
            c = m[k]
            if k in ("V", "T") or len(c) != n0:
                continue
            m[k] = np.concatenate([c, c[e[:, 0]] if c.dtype.kind in "iub" else ((c[e[:, 0]] + c[e[:, 1]]) / 2).astype(c.dtype)])
        for k in ("ice", "sun"):
            l[k] = np.concatenate([l[k], (l[k][e[:, 0]] + l[k][e[:, 1]]) / 2])
        m["N"][n0:], m["Ng"][n0:], m["g"][n0:] = nw, gn, g + n * off[:, None]
        m["V"] = np.concatenate([m["V"], mid.astype(m["V"].dtype)])
        was = len(T)
        m["T"] = split(T, new)
        spent += np.bincount(np.clip((m["V"][m["T"]][:, :, 2].mean(1) - ZB) // CH, 0, N - 1).astype(int), minlength=N) - np.bincount(np.clip((V[T][:, :, 2].mean(1) - ZB) // CH, 0, N - 1).astype(int), minlength=N)
        print(f"[pack] {block} rims, round {turn}: {len(e)} corners put (of {int(take.sum())}, the rest would fold it) on the grown ice, off by {np.percentile(np.abs(off) * st, 50):.2f} m, at most {np.abs(off).max() * st:.1f}; faces {was} -> {len(m['T'])}")
    print("[pack]", block, "more faces by section", spent[spent > 0].tolist())
    return m, l


def drifts(x, l, q):
    """The ice rails: each stands on a drift that goes down into the snow on both sides, however the bank leans, and comes out of the snow and goes back into it at its ends."""
    x, l = {k: x[k] for k in x.files}, dict(l)
    old = x["kind"] == 8
    if not old.any():
        return x, l
    keep = ~(x["kind"][x["T"][:, 0]] == 8)
    P, Nn, A, T, n0 = [], [], [], [], len(x["V"])
    count = 0
    for r in ab.S.rails():
        p = np.asarray(r["points"], float)
        if not q["zz"][0] < p[0, 2] < q["zz"][-1]:
            continue
        R, nn, white, c, air = abyss_rails.rows(r)
        k = R.shape[1]
        i = np.arange(len(c) * k).reshape(len(c), k) + n0 + count
        T += [np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]
        glow = np.array([.05, .08, .16, .34, .55, .78, .95, .78, .55, .34, .16, .08, .05])
        P.append(R.reshape(-1, 3)), Nn.append(nn.reshape(-1, 3)), A.append(np.stack([np.tile(glow, len(c)), np.ones(len(c) * k), white.ravel(), np.zeros(len(c) * k)], 1))
        count += len(c) * k
        print("[pack] rail", r["id"], "stands on a drift, its hem", air.min().round(2), "to", air.max().round(2), "m over the snow, the crest off its line by at most", round(float(np.abs(R[4:-4, 6] - c[4:-4]).max()), 3))
    P = np.concatenate(P)
    was = np.flatnonzero(old)
    near = was[cKDTree(x["V"][was]).query(P)[1]]
    x["V"], x["N"], x["A"] = np.concatenate([x["V"], P.astype(np.float32)]), np.concatenate([x["N"], np.concatenate(Nn).astype(np.float32)]), np.concatenate([x["A"], np.concatenate(A).astype(np.float32)])
    x["T"], x["kind"] = np.concatenate([x["T"][keep], np.concatenate(T).astype(x["T"].dtype)]), np.concatenate([x["kind"], np.full(len(P), 8, x["kind"].dtype)])
    for k in ("extra", "extra_sun"):
        l[k] = np.concatenate([l[k], l[k][near]])
    return x, l


def ball(n):
    """a sphere of 20 * 4 ** n even faces"""
    g = (1 + 5 ** .5) / 2
    v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float)
    f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    for _ in range(n):
        e, k = np.unique(np.sort(f[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0, return_inverse=True)
        k = k.reshape(-1, 3) + len(v)
        q = v[e].sum(1)
        v = np.concatenate([v, q / np.linalg.norm(q, axis=1, keepdims=True)])
        f = np.concatenate([np.stack(c, 1) for c in ((f[:, 0], k[:, 0], k[:, 2]), (k[:, 0], f[:, 1], k[:, 1]), (k[:, 2], k[:, 1], f[:, 2]), (k[:, 0], k[:, 1], k[:, 2]))])
    return v, f


def boulder(lo, hi, seed):
    """a block of ice as it breaks off: a dozen planes with worn edges, ledges along its layers; fills the box from lo to hi"""
    r, size = np.random.default_rng(seed), hi - lo
    d, f = ball(3 if size.max() > 5 else 2)
    n = r.normal(size=(13, 3)) * (1, .8, 1)
    n = np.concatenate([n, [(0, 1, .18), (.15, 1, -.2), (0, -1, 0)]])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    k = np.maximum(d @ n.T, 0) / r.uniform(.74, 1.0, len(n))
    v = d / (k ** 11).sum(1)[:, None] ** (1 / 11)  # the nearest plane, with a worn edge where two meet
    v = (v - v.min(0)) / np.ptp(v, axis=0) * size + lo
    out = v - (lo + hi) / 2
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    layer = v[:, 1] * 2.1 + .5 * np.sin(v[:, 0] * .7 + seed) + .4 * np.sin(v[:, 2] * .8)
    step = .13 * np.tanh(3 * np.sin(layer * 1.7)) + .10 * np.sin(v @ (1.9, 2.7, -1.3) + seed) + .07 * np.sin(v @ (-3.1, 1.2, 3.4)) + .22 * np.sin(v @ (.8, .5, -.9) + 2 * seed)
    return v + out * (step * min(1, size.min() / 5))[:, None] * (1, .4, 1), f


SHARDS = [(295, 60)]  # z and u of pieces that only look right from afar


def tidy(m, l):
    """Splinters the thinning left hanging in the air go; small blocks near a way, cut to a few flat faces by it, get broken, rounded faces again (each face becomes four)."""
    m, l = {k: m[k] for k in m.files}, {k: l[k] for k in l.files}
    V, T = m["V"].astype(float), m["T"]
    per = [k for k in m if k not in ("V", "T") and len(m[k]) == len(V)]
    lk = [k for k in ("ice", "sun") if len(l[k]) == len(V)]
    W, w = np.unique(V.round(3), axis=0, return_inverse=True)  # one corner per place, whatever its creases
    w = w.ravel()
    tw = w[T]
    lab = connected_components(coo_matrix((np.ones(2 * len(tw)), (np.r_[tw[:, 0], tw[:, 1]], np.r_[tw[:, 1], tw[:, 2]])), (len(W), len(W))), directed=False)[1][tw[:, 0]]
    area = np.linalg.norm(np.cross(W[tw[:, 1]] - W[tw[:, 0]], W[tw[:, 2]] - W[tw[:, 0]]), axis=1) / 2
    gone, fine = np.zeros(len(T), bool), np.zeros(len(T), bool)
    fresh = []
    for c in np.where(np.bincount(lab) <= 600)[0]:
        f = lab == c
        if not f.any():
            continue
        v = W[np.unique(tw[f])]
        u = v[:, 0] - ab.S.centre(v[:, 2])
        foot = (v[:, 1] - np.ravel(ab.rim(v[:, 0], v[:, 2]))).min()
        e = np.unique(np.sort(tw[f][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0, return_counts=True)[1]
        if any(abs(v[:, 2].mean() - z) < 8 and abs(u.mean() - x) < 8 for z, x in SHARDS):
            gone |= f
            print("[pack] a shard on one thin leg taken away:", int(f.sum()), "faces at z", round(v[:, 2].mean()), "u", round(float(u.mean())))
            continue
        if f.sum() > 330:
            continue
        gap = min((np.maximum(u.min() - ab.way(k)(q), ab.way(k)(q) - u.max())).min() for k in ab.WAYS for q in [np.linspace(v[:, 2].min() - 2, v[:, 2].max() + 2, 9)])
        if f.sum() <= 40 and not (e == 1).any():
            gone |= f
            print("[pack] a splinter taken away:", int(f.sum()), "faces at z", round(v[:, 2].mean()), "u", round(float(u.mean())), "over the snow", round(float(foot), 1))
        elif gap < 3:  # a way leads over it or close by: it stays as the rides know it
            print("[pack] left alone, on a way: z", round(v[:, 2].mean()), "u", round(float(u.mean())), "faces", int(f.sum()))
        elif np.ptp(v[:, 1]) > 2.5 and min(np.abs(u - ab.way(k)(v[:, 2])).min() for k in ab.WAYS) < 18 and (area[f].mean() > 1.5 or f.sum() <= 130) and not any(a < v[:, 2].mean() < b for a, b in P_.GLACIER.values()):
            if f.sum() <= 130 and v[:, 1].max() - np.ravel(ab.rim(v[:, 0], v[:, 2])).mean() > 1.5:
                fresh.append((np.unique(T[f]), v, foot))
                gone |= f
            else:
                fine |= f
    pick, rest = T[fine], T[~fine & ~gone]
    pw = w[pick]
    fn = np.cross(W[pw[:, 1]] - W[pw[:, 0]], W[pw[:, 2]] - W[pw[:, 0]])
    N = np.zeros_like(W)
    for k in range(3):
        np.add.at(N, pw[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    e = np.unique(np.sort(pick[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0)
    a, b = w[e[:, 0]], w[e[:, 1]]
    d = W[b] - W[a]  # the middle of the curve that leaves both corners the way their faces lie
    mid = (W[a] + W[b]) / 2 - ((d * N[a]).sum(1)[:, None] * N[a] - (d * N[b]).sum(1)[:, None] * N[b]) / 8
    nn = N[a] + N[b]
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    n0 = len(V)
    new = {(int(i), int(j)): n0 + k for k, (i, j) in enumerate(e)}
    P, Q = np.concatenate([V, mid]), np.concatenate([N[w], nn])
    on = np.r_[np.isin(np.arange(n0), pick), np.ones(len(e), bool)]
    s = P[on]
    wave = sum(h * np.sin(s @ np.array(k) + o) for h, k, o in ((.16, (1.9, 1.1, 2.3), 0), (.13, (-2.7, 2.2, 1.4), 1.3), (.10, (3.1, -3.7, 2.9), 2.1), (.07, (5.3, 4.1, -4.7), .4)))
    P[on] = s + Q[on] * wave[:, None]
    for k in per:
        q = m[k]
        m[k] = np.concatenate([q, q[e[:, 0]] if q.dtype.kind in "iub" else ((q[e[:, 0]] + q[e[:, 1]]) / 2).astype(q.dtype)])
    for k in lk:
        l[k] = np.concatenate([l[k], (l[k][e[:, 0]] + l[k][e[:, 1]]) / 2])
    g = lambda i, j: np.array([new[min(a, b), max(a, b)] for a, b in zip(i.tolist(), j.tolist())], T.dtype)
    x, y, z = pick.T
    if len(pick):
        xy, yz, zx = g(x, y), g(y, z), g(z, x)
        four = np.concatenate([np.stack(k, 1) for k in ((x, xy, zx), (xy, y, yz), (zx, yz, z), (xy, yz, zx))])
        key = np.unique(P[four].reshape(-1, 3).round(3), axis=0, return_inverse=True)[1].reshape(-1, 3)
        fn = np.cross(P[four[:, 1]] - P[four[:, 0]], P[four[:, 2]] - P[four[:, 0]])
        S_ = np.zeros((key.max() + 1, 3))
        for k in range(3):
            np.add.at(S_, key[:, k], fn)
        S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9
        m["N"][four.ravel()] = S_[key.ravel()]
        rest = np.concatenate([rest, four])
    for old, v, foot in fresh:  # too coarse to mend: a new block in its place, a little deeper in the snow
        lo, hi = v.min(0), v.max(0)
        lo[1] -= .28 * (hi - lo)[1]  # it is widest a little above its foot: that far down it stands in the snow
        q, f = boulder(lo, hi, int(v[:, 2].mean()))
        fn = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]])
        nq = np.zeros_like(q)
        for k in range(3):
            np.add.at(nq, f[:, k], fn)
        nq /= np.linalg.norm(nq, axis=1, keepdims=True) + 1e-9
        far, near = cKDTree(np.c_[P[old], m["N"][old] * 4]).query(np.c_[q, nq * 4], k=min(5, len(old)))
        far = 1 / (far + .5)
        far /= far.sum(1, keepdims=True)
        mix = lambda c: (c[old][near] * far.reshape(far.shape + (1,) * (c.ndim - 1))).sum(1).astype(c.dtype)
        n0 = len(P)
        for k in per:
            c = m[k]
            m[k] = np.concatenate([c, np.repeat(np.array([np.bincount(c[old]).argmax()], c.dtype), len(q)) if c.dtype.kind in "iu" and c.ndim == 1 else c[old][near[:, 0]] if c.dtype.kind in "iub" else mix(c)])
        for k in lk:
            l[k] = np.concatenate([l[k], mix(l[k])])
        m["N"][n0:] = nq
        m["rime"][n0:] = np.clip((nq[:, 1] - .55) / .35, 0, 1) * .8  # snow lies on top only
        P, rest = np.concatenate([P, q]), np.concatenate([rest, f + n0])
        print("[pack] a new block at z", round(float(v[:, 2].mean())), "u", round(float((v[:, 0] - ab.S.centre(v[:, 2])).mean())), "size", (hi - lo).round(1), "faces", len(f), "foot was", round(float(foot), 1))
    m["V"], m["T"] = P.astype(np.float32), rest.astype(T.dtype)
    print("[pack] blocks made round again:", len(np.unique(lab[fine])), "faces", len(pick), "became", 4 * len(pick), "splinters gone:", int(gone.sum()))
    return m, l


parts, SOLID, GLOW, sv_, st_ = {}, [], [], [], []
# ---- mist that rises out of the cracks, lit from below: seen over the lip long before the crack itself is -----------------
MV, MT = [], []


def sheet(xz, y0, seed, tall=1.0):
    """An upright sheet along a line, hanging into the crack and standing over it."""
    prof = [(-8, 0), (-3, .04), (-.5, .35), (2.5, 1.0), (7, .62), (14, 0)]
    n = len(xz)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xz, axis=0).T))]
    k0 = sum(map(len, MV))
    v = np.zeros((n, len(prof), 8), np.float32)
    for j, (h, a) in enumerate(prof):
        v[:, j, 0], v[:, j, 2] = xz[:, 0], xz[:, 1]
        v[:, j, 1] = y0 + h * (tall if h > 0 else 1) * (1 + .3 * np.sin(s * .13 + seed) * (h > 0))
        v[:, j, 6] = a * np.clip(np.minimum(s, s[-1] - s) / 12, 0, 1)
        v[:, j, 7] = s
    i = np.arange(n * len(prof)).reshape(n, -1) + k0
    MV.append(v.reshape(-1, 8))
    MT.append(np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]))


for B in P_.NAMES:
    FRONT, BACK = P_.GLACIER[B]
    m, x, l = (np.load(OUT / f"{k}_{B}.npz") for k in ("ice", "extras", "light"))
    with np.load(P_.field(B)) as f_:
        q = {k: f_[k] for k in ("zz", "uu", "hh", "cx", "by", "gnd", "wells", "sun_wells")}
        F_ = f_["F"].astype(np.float32)
    m, l = tidy(m, l)
    body = dict(m)  # what a rider runs into is made of this
    m, l, bits = scraps(m, l)
    m, l, spent = lips(m, l, q, F_, B, dict(a=2200, b=2200, c=3600)[B])
    print("[pack]", B, "faces for the lips by section", spent[spent > 0].tolist())
    m, l = regrown(m, l, q, F_, B, dict(a=2600, b=2600, c=4200)[B], spent)
    del F_
    x, l = drifts(x, l, q)
    if B == "a":
        m, l = shape_in(m, l, q)
    ice = corners(m["V"], mended(m["V"], m["N"], m["T"]), m["soak"], m["ao"], m["rime"], m["deep"], l["ice"], l["sun"])
    el, zq_, uq_ = l["extra"].copy(), x["V"][:, 2], x["V"][:, 0] - np.interp(x["V"][:, 2], q["zz"], q["cx"])
    for d in ab.S.DECKS:  # where a bridge begins and ends its snow is as light as the ground's
        on = (x["kind"][:] == 7) if len(x["kind"]) == len(x["V"]) else np.zeros(len(x["V"]), bool)
        edge = np.clip(1 - np.minimum(zq_ - d["z0"], d["z1"] - zq_) / 16, 0, 1) * on * (zq_ > d["z0"] - 1) * (zq_ < d["z1"] + 1)
        a_ = np.clip(np.round((zq_ - q["zz"][l["iz"][0]]) / (q["zz"][l["iz"][1]] - q["zz"][l["iz"][0]])).astype(int), 0, len(l["iz"]) - 1)
        b_ = np.clip(np.round((uq_ - q["uu"][l["iu"][0]]) / (q["uu"][l["iu"][1]] - q["uu"][l["iu"][0]])).astype(int), 0, len(l["iu"]) - 1)
        el = el * (1 - edge[:, None]) + l["snow"][a_, b_] * edge[:, None]
    more = corners(x["V"], x["N"], *x["A"].T, el, l["extra_sun"])
    T, X = m["T"], x["T"]
    outer = (m["kind"][T] == 2).sum(1) >= 2
    zz, by, gnd = q["zz"], q["by"], q["gnd"]
    outer &= (m["V"][T][:, :, 2].mean(1) > FRONT + 24) | (m["above"][T].mean(1) > 40)  # the wall in front belongs to the inside: both are seen from the mouths
    used = np.unique(T)
    fv, ft = farther(m["V"], T, dict(a=36000, b=24000, c=64000)[B])
    near = cKDTree(m["V"]).query(fv)[1]
    far = ice[near].copy()
    far["p"] = fv
    vv_, vt = farther(m["V"], T, dict(a=15000, b=9000, c=26000)[B])  # a headset shows this one from 235 m on, twice as near as the editor: thinned like the other, corners put together in boxes made shards and holes
    vnear = cKDTree(m["V"]).query(vv_)[1]
    very = ice[vnear].copy()
    very["p"] = vv_
    vout = (m["kind"][vnear][vt] == 2).sum(1) >= 2
    vout &= (vv_[vt][:, :, 2].mean(1) > FRONT + 24) | (m["above"][vnear][vt].mean(1) > 40)
    fout = (m["kind"][near][ft] == 2).sum(1) >= 2
    fout &= (fv[ft][:, :, 2].mean(1) > FRONT + 24) | (m["above"][near][ft].mean(1) > 40)
    kx = x["kind"][X[:, 0]]
    beast_ = kx > 8
    road_ = (kx == 7) & (x["A"][:, 2][X] > .9).all(1)  # the snow on the bridges wears the ground's own snow
    for name, data, tri, keep, lap in (("Ice", ice, T, ~outer, 0), ("Ice", more, X, ~road_ & ~beast_, 0), ("Bridge", more, X, road_, 0), ("IceFar", far, ft, ~fout, 3.0), ("IceFar", more, X, (kx != 6) & ~road_ & ~beast_, 0), ("IceVery", very, vt, ~vout, 3.0), ("IceVery", more, X, np.isin(kx, (7, 8)) & ~road_, 0), ("Back", ice, T, outer, 0), ("BackFar", far, ft, fout, 3.0), ("Mammoth", more, X, np.isin(kx, (9, 11)), 0), ("MammothFar", more, X, np.isin(kx, (10, 12)), 0)):
        for i, n, v, t in cut(name, data, tri, keep, lap):
            parts[n, i] = join(parts[n, i], (v, t)) if (n, i) in parts else (v, t)
    for word, v_, t_ in (("far", fv, ft), ("very far", vv_, vt)):  # how far the near ice lies from the thinner one
        c_ = np.concatenate([v_[t_].mean(1)] + [(v_[t_] * w_[None, :, None]).sum(1) for w_ in np.array([(.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)])])
        d_ = cKDTree(c_).query(m["V"])[0]
        print("[pack]", B, word, len(t_), "triangles, off by at most", np.round(np.percentile(d_, [50, 95, 99]), 1), "m for 50, 95, 99 %")
    # ---- what a rider runs into: near the ways, and not the floor of the cracks
    off_ = (body["kind"][body["T"]] == 2).sum(1) >= 2
    off_ &= (body["V"][body["T"]][:, :, 2].mean(1) > FRONT + 24) | (body["above"][body["T"]].mean(1) > 40)
    near_way = np.min([np.abs(body["V"][:, 0] - np.interp(body["V"][:, 2], zz, q["cx"]) - ab.way(k)(body["V"][:, 2])) for k in ab.WAYS], 0)
    want = ((near_way < 46) & (body["deep"] < 14) & (body["above"] < 45) & ~((body["V"][:, 2] > 3186) & (body["V"][:, 2] < 3314) & (body["above"] > 20)))[body["T"]].any(1) & ~off_
    sv, st = thin(body["V"], body["T"][want], dict(a=42000, b=22000, c=56000)[B])
    sv, st = without(sv, st, bits)
    stand = np.isin(kx, (5, 9, 11))
    u, inv = np.unique(X[stand], return_inverse=True)
    sv, st = np.concatenate([sv, x["V"][u]]), np.concatenate([st, inv.reshape(-1, 3) + len(sv)])
    SOLID.append((sv, st))

    GLOW.append((zz[l["iz"]], q["uu"][l["iu"]], np.clip(l["glow"], 0, 2)))
    # ---- light that falls through the wells
    for w in q["wells"][q["sun_wells"].astype(bool)]:
        p, d, r, lo = w[:3], w[3:6], w[6], w[7]
        s = np.cross(d, [0, 0, 1.0])
        s /= np.linalg.norm(s)
        e = np.cross(d, s)
        k0, K = len(sv_), 12
        for y, a, big in ((-1, 0, 1.15), (lo * .35, .55, 1.08), (lo * .9, 1.0, 1.0), (lo * 1.5, .8, .95), (lo * 2.2, 0, .9)):
            for b in np.arange(K) * 2 * np.pi / K:
                o = s * np.cos(b) + e * np.sin(b)
                sv_.append((*(p + d * y + o * r * big * .92), *o, a, 0))
        for i in range(4):
            for b in range(K):
                a0, a1 = k0 + i * K + b, k0 + i * K + (b + 1) % K
                st_ += [(a0, a1, a1 + K), (a0, a1 + K, a0 + K)]
    for c in ab.S.CRACKS:
        if not zz[0] < (c["z0"] if "path" in c else c["z"]) < zz[-1] or c.get("crystals"):
            continue
        if "path" in c:
            z = np.arange(c["z0"] + 6, c["z1"] - 6, 6.0)
            for off, sd in ((-4.5, 1.0), (4.5, 4.0)) if not c.get("well") else ((-12.0, 1.0), (0.0, 4.0), (12.0, 2.0)):
                u = c["u"](z) + off
                sheet(np.stack([np.interp(z, zz, q["cx"]) + u, z], 1), np.interp(z, zz, by) + np.array([np.interp(a, q["uu"], gnd[int((b - zz[0]) / (zz[1] - zz[0]))]) for a, b in zip(u, z)]) - 1.0, sd)
        else:
            u = np.arange(c["a"] + 6, c["b"] - 5, 6.0)
            for t_, sd in ((.32, 0.0), (.72, 3.0)):
                z = np.ravel(ab.S.lip(c["step"], u)) + .9 + c["w"] * t_
                x = np.interp(z, zz, q["cx"]) + u
                land = np.ravel(ab.rim(np.interp(z + c["w"], zz, q["cx"]) + u, z + c["w"]))  # as high as the far side
                sheet(np.stack([x, z], 1), np.maximum(land + 1.2, np.ravel(ab.rim(np.interp(z - c["w"] * t_ - 2.5, zz, q["cx"]) + u, z - c["w"] * t_ - 2.5)) - 1.5), sd, .32 if 340 < float(z.mean()) < 1270 else 1.0)  # in the hall a thin veil only: what lies behind it is the sight of the mountain
report = {}
with open(OUT / "bin/ice.bin", "wb") as f:
    f.write(struct.pack("<i", len(parts)))
    for (n, i), (v, t) in sorted(parts.items()):
        s = f"{n}_{i:02d}".encode()
        f.write(bytes([len(s)]) + s + struct.pack("<ii", len(v), t.size) + v.tobytes() + t.astype("<i4").tobytes())
        report.setdefault(n, []).append(len(t))
print("[pack] triangles by section", {k: v for k, v in report.items()}, "MB", round((OUT / "bin/ice.bin").stat().st_size / 1e6, 1))

k_ = np.cumsum([0] + [len(v) for v, _ in SOLID])
np.savez(OUT / "solid.npz", V=np.concatenate([v for v, _ in SOLID]).astype(np.float32), T=np.concatenate([t + k for (_, t), k in zip(SOLID, k_)]).astype(np.int32))
print("[pack] body to ride against", [len(t) for _, t in SOLID])
# ---- the ice's glow on the snow, seen from above: across is the way across the canyon, up is down the mountain. One picture for the whole mountain, 2048 long
za, zb, U_ = GLOW[0][0][0], GLOW[-1][0][-1], GLOW[0][1]
rows = np.linspace(za, zb, 2048)
pic = np.zeros((2048, len(U_), 3))
for z_, _, g in GLOW:
    on = (rows >= z_[0] - 1) & (rows <= z_[-1] + 1)
    i = np.clip(np.searchsorted(z_, rows[on]) - 1, 0, len(z_) - 2)
    f = np.clip((rows[on] - z_[i]) / (z_[i + 1] - z_[i]), 0, 1)[:, None, None]
    pic[on] = g[i] * (1 - f) + g[i + 1] * f
Image.fromarray(root(pic, 2)).resize((128, 2048), Image.BILINEAR).save(OUT / "AbyssGlow.png")
print("[pack] glow picture 128 x 2048, _GlowAt", za, zb - za, "u", U_[0], U_[-1])
np.array(sv_, "<f4").tofile(OUT / "bin/shafts_v.bin")
np.array(st_, "<i4").tofile(OUT / "bin/shafts_t.bin")
np.concatenate(MV).astype("<f4").tofile(OUT / "bin/mist_v.bin")
np.concatenate(MT).astype("<i4").tofile(OUT / "bin/mist_t.bin")
print("[pack] mist triangles", sum(map(len, MT)))
