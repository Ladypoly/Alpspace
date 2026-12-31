"""Closes the hut: every open end of a beam, brace, post, rail, leg or slat that somebody can see runs into the timber it was made for, or gets an end-grain face.
Also: both sheets of the umbrellas are cut along the same diagonal (they crossed, and the light of one sheet lay as a dark spot on the other), the snow trough gets
real end boards and snow up to its sides, the drifts at its feet lie on the light of the ground, and the jukebox loses the board over it, the paper cards and its lamp
tube (that one is the volume meter now, tools/hub_juketube.py). Light maps are mended texel by texel, nothing is baked.
Edits the delivered files in place, one per run:   bash tools/hub_run.sh hub_ends.py HutYard|HutTerrace|HutRoom|HutCorner|HutOuter|HutFine|HutShared
After a new hut build: first `bash tools/hub_run.sh hub_ends.py list` (reads all files, finds the ends), then the files one after the other."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hub_lib as B
from hub_fort import read, HUB
from hub_hq import win
from hub_lib import nz
import hub_hdr as H
WORK = os.path.join(os.path.dirname(HUB), '..', '..', 'output', 'hub_ends'); WORK = os.path.abspath(WORK); os.makedirs(WORK, exist_ok=True); NPZ = os.path.join(WORK, 'hut.npz')
LIT = ('HutYard', 'HutTerrace', 'HutRoom', 'HutFine', 'HutCorner', 'HutOuter'); MAP = dict(HutYard='HutOutside', HutOuter='HutOutside')
norm = lambda a: a / max(np.linalg.norm(a), 1e-12)


# ---------------------------------------------------------------------------------------------------------------- meshes as arrays
class M:
    def __init__(s, o):
        me = o.data; s.o = o; s.v = np.array([p.co for p in me.vertices], float); s.f = [list(p.vertices) for p in me.polygons]; N = np.array([l.vector for l in me.corner_normals], float); s.n = []; s.uv = {u.name: [] for u in me.uv_layers}; s.c = []
        U = {}; 
        for u in me.uv_layers: a = np.empty(len(me.loops) * 2); u.data.foreach_get('uv', a); U[u.name] = a.reshape(-1, 2)
        c = np.empty(len(me.loops) * 4); me.color_attributes[0].data.foreach_get('color', c); c = c.reshape(-1, 4); s.cname = me.color_attributes[0].name
        for p in me.polygons:
            k = slice(p.loop_start, p.loop_start + p.loop_total); s.n.append(N[k].copy()); s.c.append(c[k].copy())
            for n in U: s.uv[n].append(U[n][k].copy())
        s.weld()
    def weld(s):
        key = {}; s.w = np.array([key.setdefault(tuple(p), i) for i, p in enumerate(np.round(s.v, 4).tolist())])
    def add(s, pts, faces, normals, tex, lm, col):
        b = len(s.v); s.v = np.vstack([s.v, np.array(pts, float).reshape(-1, 3)]); s.w = np.r_[s.w, np.arange(b, len(s.v))]
        for f, n, t, l, c in zip(faces, normals, tex, lm, col): s.f.append([b + i for i in f]); s.n.append(np.array(n, float).reshape(-1, 3)); s.uv['tex'].append(np.array(t, float)); s.uv['lm'].append(np.array(l, float)); s.c.append(np.array(c, float))
    def keep(s, on):
        I = [i for i in range(len(s.f)) if on(i)]; s.f = [s.f[i] for i in I]; s.n = [s.n[i] for i in I]; s.c = [s.c[i] for i in I]; s.uv = {k: [q[i] for i in I] for k, q in s.uv.items()}; return s
    def pieces(s):
        par = list(range(len(s.v)))
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for f in s.f:
            a = top(s.w[f[0]])
            for i in f[1:]: par[top(s.w[i])] = a
        g = defaultdict(list)
        for k, f in enumerate(s.f): g[top(s.w[f[0]])].append(k)
        return list(g.values())
    def drop(s, test):
        gone = set()
        for g in s.pieces():
            p = s.v[[i for k in g for i in s.f[k]]]
            if test(p.min(0), p.max(0)): gone |= set(g)
        s.keep(lambda i: i not in gone); return len(gone)
    def store(s):
        used = sorted({i for f in s.f for i in f}); no = {i: k for k, i in enumerate(used)}; old = s.o.data; me = bpy.data.meshes.new(old.name); me.from_pydata([tuple(s.v[i]) for i in used], [], [[no[i] for i in f] for f in s.f]); assert len(me.polygons) == len(s.f)
        for m in old.materials: me.materials.append(m)
        for n, u in s.uv.items(): me.uv_layers.new(name=n).data.foreach_set('uv', np.concatenate(u).ravel())
        me.color_attributes.new(s.cname, 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.concatenate(s.c).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.update(); me.normals_split_custom_set([tuple(x) for q in s.n for x in q]); s.o.data = me


# ---------------------------------------------------------------------------------------------------------------- the whole hut, for rays
class World:
    def __init__(s, skip=('Snow', 'Sway', 'Wet', 'Fx')):
        D = np.load(NPZ); V, T, s.lm, s.name = [], [], [], []; b = 0
        for n in sorted({k.split('|')[0] for k in D.files}):
            if n.endswith('_Far') or any(q in n for q in skip): continue
            v, t = D[n + '|v'], D[n + '|t']; V.append(v); T.append(t + b); s.lm.append(D[n + '|lm']); s.name += [n] * len(t); b += len(v)
        s.V = np.concatenate(V); s.T = np.concatenate(T); s.lm = np.concatenate(s.lm); s.b = BVHTree.FromPolygons([tuple(p) for p in s.V], [tuple(map(int, t)) for t in s.T], epsilon=0)
    def ray(s, p, d, most): h = s.b.ray_cast(Vector(p), Vector(d), most); return None if h[0] is None else (h[3], h[1].dot(Vector(d)) > 0, h[2])
    def light(s, p, d, most=1.0):      # where on its light map lies what this ray meets
        h = s.b.ray_cast(Vector(p), Vector(d), most)
        if h[0] is None: return None
        a, b, c = s.V[s.T[h[2]]]; q = np.array(h[0]); return s.name[h[2]], bary(q, a, b, c) @ s.lm[h[2]]
def bary(q, a, b, c):
    e, f, g = b - a, c - a, q - a; d = np.array([[e @ e, e @ f], [e @ f, f @ f]]); r = np.array([g @ e, g @ f]); w = np.linalg.solve(d + np.eye(2) * 1e-14, r); return np.array([1 - w.sum(), *w])


def listing():
    """All files into one: triangles with corner values, for the rays of the files' own runs."""
    out = {}
    for f in LIT + ('HutTable',):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for n, o in read(os.path.join(HUB, f + '.fbx')).items():
            me = o.data; me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); u = np.empty(len(me.loops) * 2); (me.uv_layers.get('lm') or me.uv_layers[0]).data.foreach_get('uv', u)
            out[f'{f}/{n}|v'] = np.array([p.co for p in me.vertices], float); out[f'{f}/{n}|t'] = T; out[f'{f}/{n}|lm'] = u.reshape(-1, 2)[L]
    np.savez_compressed(NPZ, **out); print('[ends] read', len(out) // 3, 'meshes')


# ---------------------------------------------------------------------------------------------------------------- ends
def rings(m):
    e = defaultdict(list)
    for k, f in enumerate(m.f):
        w = [m.w[i] for i in f]
        for a, b in zip(w, w[1:] + w[:1]):
            if a != b: e[(min(a, b), max(a, b))].append((k, a, b))
    nxt = defaultdict(list)
    for f in e.values():
        if len(f) == 1: k, a, b = f[0]; nxt[a].append((b, k))
    seen = set(); out = []
    for s in list(nxt):
        if s in seen: continue
        r = [s]; seen.add(s); fs = [nxt[s][0][1]]; c = s
        while True:
            g = [(y, k) for y, k in nxt.get(c, []) if y not in seen]
            if not g: break
            c, k = g[0]; r.append(c); seen.add(c); fs.append(k)
        if len(r) > 2 and any(y == s for y, _ in nxt.get(r[-1], [])): out.append((r, fs))
    return out
def eyes(W):
    E = []
    for x in np.arange(-18, 14.6, 1.0):
        for y in np.arange(-13.4, 20.1, 1.0):
            h = W.b.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)), 4)
            if h[0] is None or h[1].z < .5 or h[0].z > .9: E += [(x, y, u) for u in (.6, 1.2, 1.8)] if h[0] is None and y > 0 and abs(x) < 12 else []; continue
            E += [(x, y, h[0].z + u) for u in (.5, 1.1, 1.7, 2.1)]
    return np.array(E)
def seen(W, E, p, n):
    d = E - p; L = np.linalg.norm(d, axis=1); k = (d @ n > .05 * L) & (L < 26); I = np.where(k)[0]; I = I[np.argsort(L[I])]; c = 0
    for i in I[:700:1]:
        if W.b.ray_cast(Vector(p + n * .003), Vector(d[i] / L[i]), float(L[i]) - .01)[0] is None:
            c += 1
            if c > 1: return True
    return False
def turn(a, b):
    a, b = norm(a), norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

def slope(m, k, d):
    """How the picture on face k moves along d: tex per metre."""
    f = m.f[k]; p = m.v[f]; t = m.uv['tex'][k]; A = np.c_[p - p[0], np.zeros(len(p))][:, :3]; g, *_ = np.linalg.lstsq(A, t - t[0], rcond=1e-4); return d @ g
def move(m, ring, by):
    """Moves welded corners, the picture goes on along the wood."""
    at = {r: b for r, b in zip(ring, by)}; touch = [k for k, f in enumerate(m.f) if any(m.w[i] in at for i in f)]; new = {}
    for k in touch: new[k] = np.array([t + (slope(m, k, at[m.w[i]]) if m.w[i] in at else 0) for i, t in zip(m.f[k], m.uv['tex'][k])])
    for k, t in new.items(): m.uv['tex'][k] = t
    for i in range(len(m.v)):
        if m.w[i] in at: m.v[i] = m.v[i] + at[m.w[i]]

def cap(m, ring, fs, n, light):
    """A face over the ring: end grain on timber, the picture folded over the edge on boards; its light is that of the wood beside it."""
    P = m.v[ring]; mid = P.mean(0); A = sum(np.cross(P[i] - mid, P[(i + 1) % len(P)] - mid) for i in range(len(P)))
    if A @ n < 0: ring = ring[::-1]; P = P[::-1]
    size = np.array([np.linalg.norm(m.v[m.f[k]].max(0) - m.v[m.f[k]].min(0)) for k in fs]); k = fs[int(np.argmax(size))]; area = np.linalg.norm(A) / 2
    ref = np.array([0, 0, 1.]) if abs(n[2]) < .9 else np.array([0, 1., 0]); x = norm(np.cross(ref, n)); y = np.cross(n, x); q = np.c_[(P - mid) @ x, (P - mid) @ y]
    if 'Timber' in m.o.name: r = np.abs(q).max() * 2.06; t = [win('end_log' if len(ring) != 8 and len(ring) != 4 else 'end_beam', .5 + a / r, .5 + b / r) for a, b in q]; a4 = .3
    else:
        f = m.f[k]; e = m.v[f]; far = norm(e.mean(0) - mid); fn = norm(np.cross(e[1] - e[0], e[2] - e[0])); g = -n; side = P[np.argmin(np.linalg.norm(P - e.mean(0), axis=1))]; t0 = m.uv['tex'][k][0] + slope(m, k, side - e[0])
        along = norm(np.cross(fn, n)); t = [t0 + slope(m, k, along * ((p - side) @ along) + g * abs((p - side) @ fn)) for p in P]; a4 = float(np.mean([m.c[j][:, 3].mean() for j in fs]))
        if area > .02:      # a seat's underside: the picture of its upper side
            top = [(i, t_) for j in range(len(m.f)) if np.linalg.norm(m.v[m.f[j]].mean(0) - mid) < .5 for i, t_, nn in zip(m.f[j], m.uv['tex'][j], m.n[j]) if nn @ n < -.9 and abs((m.v[i] - mid) @ n) < .10]
            if len(top) > 2: tp = np.array([m.v[i] for i, _ in top]); t = [top[int(np.argmin(np.linalg.norm((tp - p) - ((tp - p) @ n)[:, None] * n, axis=1)))][1] for p in P]
    ls = []
    for j in fs: u = m.uv['lm'][j]; e = m.v[m.f[j]]; w = np.exp(-((e - mid) @ -n) / max(.05, .2 * np.ptp(e @ n))); w /= w.sum(); ls.append(w @ u * .9 + u.mean(0) * .1)
    lum = [light(l) for l in ls]; l = ls[int(np.argsort(lum)[len(lum) // 2])]; c = np.mean([m.c[j].mean(0) for j in fs], 0); c[3] = a4
    if 'Timber' in m.o.name: c[:3] = .5 * c[:3] + .25
    m.add(P, [list(range(len(ring)))], [[n] * len(ring)], [t], [[l] * len(ring)], [[c] * len(ring)])

FRONT = [(s * x, z) for x, z in ((2.877, 4.287), (5.44, 2.92)) for s in (-1, 1)]      # braces under the front roof whose feet hang before the cross beam
def feet(m, W):
    """These four stood in the air in front of the beam. They get a steeper foot that stands on it."""
    for g in m.pieces():
        p = m.v[[i for k in g for i in m.f[k]]]; lo, hi = p.min(0), p.max(0); c = (lo + hi) / 2
        if not (-1.35 < lo[1] < -1.05 and .4 < hi[1] < .65 and hi[0] - lo[0] < .22 and any(abs(c[0] - x) < .1 for x, _ in FRONT)): continue
        I = sorted({i for k in g for i in m.f[k]}); q = m.v[I]; mid = q.mean(0); a = norm(np.linalg.svd(q - mid, full_matrices=False)[2][0]); a = a if a[1] > 0 else -a; s = (q - mid) @ a; F = q[s < s.min() + .02].mean(0); T = q[s > s.max() - .02].mean(0); a = norm(T - F); L = np.linalg.norm(T - F)
        top = None; z = F[2] + .6
        while z > F[2] - .7 and top is None:      # the beam's upper side, straight under
            h = W.b.ray_cast(Vector((F[0] + .02, -1.17, z)), Vector((0, 0, -1)), z - F[2] + .7)
            if h[0] is None: break
            if 'Outer_Timber' in W.name[h[2]] and h[1].z > .8: top = h[0].z
            z = h[0].z - .002
        if top is None: print('[ends] !! no beam under the brace', F.round(3)); continue
        G = np.array([F[0], -1.17, top - .035]); b = norm(T - G); R = turn(a, b); 
        for i in I:
            t = (m.v[i] - F) @ a; o = R @ (m.v[i] - F - a * t); k = t / L; new = G + (T - G) * k + o
            if k < .06: new = new + b * ((G[2] - new[2]) / b[2])
            m.v[i] = new
        for k in g: m.n[k] = m.n[k] @ R.T
        print('[ends] brace', F.round(3), 'stands on the beam at', G.round(3)); 
    m.weld()
def tops(m):
    """The posts under the front roof end as steep as the roof and touch it."""
    D = np.load(NPZ); V, T, b = [], [], 0
    for n in ('HutRoom/HutRoom_Boards', 'HutOuter/HutOuter_Timber', 'HutOuter/HutOuter_Boards', 'HutYard/HutYard_Boards'):
        if n + '|v' in D.files: V.append(D[n + '|v']); T.append(D[n + '|t'] + b); b += len(V[-1])
    V = np.concatenate(V); T = np.concatenate(T); a, b_, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; nn = np.cross(b_ - a, c - a); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; k = (abs(abs(nn[:, 0]) - .4695) < .03) & (abs(nn[:, 2]) > .85) & (V[T].mean(1)[:, 2] > 2.6); roof = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(map(int, t)) for t in T[k]], epsilon=0)
    for g in m.pieces():
        p = m.v[[i for q in g for i in m.f[q]]]; lo, hi = p.min(0), p.max(0)
        if not (-1.45 < lo[1] and hi[1] < -.9 and hi[2] - lo[2] > 2.2 and hi[0] - lo[0] < .5 and hi[2] > 3.2): continue
        I = [i for i in {m.w[i] for q in g for i in m.f[q]} if m.v[i][2] > hi[2] - .30]; by = []
        for i in I: q = m.v[i]; h = roof.ray_cast(Vector((q[0], q[1], q[2] - .45)), Vector((0, 0, 1)), 1.4); by.append(np.array([0, 0, max(0, h[0].z + .015 - q[2]) if h[0] is not None else 0]))
        print('[ends] post', ((lo + hi) / 2).round(2), 'top', hi[2].round(3), 'up by', sorted({round(float(b[2]), 3) for b in by})); move(m, I, by) if by else None
def stubs(m):
    """The outermost short window posts above the cross beam: there the beam's upper side slopes down to the wall, they stopped .36 above it."""
    D = np.load(NPZ); v, t = D['HutRoom/HutRoom_Timber|v'], D['HutRoom/HutRoom_Timber|t']; beam = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(int(i) for i in q) for q in t])
    for g in m.pieces():
        p = m.v[[i for q in g for i in m.f[q]]]; lo, hi = p.min(0), p.max(0)
        if not (abs(abs(lo[0] + hi[0]) / 2 - 6.955) < .02 and abs(lo[2] - 3.02) < .01 and hi[2] < 3.4): continue
        I = [i for i in {m.w[i] for q in g for i in m.f[q]} if m.v[i][2] < lo[2] + .02]; by = []
        for i in I:
            q = m.v[i]; h = beam.ray_cast(Vector((q[0], q[1], q[2] - .01)), Vector((0, 0, -1)), .6); by.append(np.array([0, 0, h[0].z - .02 - q[2]]) if h[0] is not None else None)
        low = min(b[2] for b in by if b is not None); by = [b if b is not None else np.array([0, 0, low]) for b in by]; print('[ends] window post', ((lo + hi) / 2).round(3), 'down by', sorted({round(float(b[2]), 3) for b in by})); move(m, I, by)
def ends(ms, W, light, log):
    E = eyes(W); far = 0
    for m in ms:
        if not m.o.name.endswith(('Timber', 'Boards')): continue
        body = {}; 
        for g in m.pieces():
            p = m.v[[i for k in g for i in m.f[k]]]; b = (p.min(0), p.max(0), p.mean(0))
            for k in g: body[k] = b
        todo = []
        for r, fs in rings(m):
            P = m.v[r]; mid = P.mean(0); A = sum((np.cross(P[i] - mid, P[(i + 1) % len(P)] - mid) for i in range(len(P))), np.zeros(3)) / 2; area = np.linalg.norm(A)
            if not 2.5e-4 < area < .40: continue
            n = A / area; lo, hi, c = body[fs[0]]; n = n if (mid - c) @ n > 0 else -n
            if np.abs((P - mid) @ n).max() > .035 or abs((c - mid) @ n) < .002: continue      # crooked, or a sheet's own rim
            if (hi - lo) @ abs(n) < .03: continue      # flat things laid on the wood: rosettes, plates
            if n[2] < -.9 and (h := W.ray(mid + n * .001, n, .03)) and not h[1]: continue      # stands on something
            if any(seen(W, E, p, n) for p in [mid] + [mid + (p - mid) * .75 for p in P[::max(1, len(P) // 6)]]): todo.append((r, fs, n, area, hi - lo))
        for r, fs, n, area, size in todo:
            P = m.v[r]; mid = P.mean(0); most = .46 if m.o.name == 'HutOuter_Timber' and mid[1] > -1.45 and (abs(n[2] + 1) < .02 or n[1] > .5) else .13; by = []; miss = 0
            for p in P:
                q = p + (mid - p) * .06; h = W.ray(q - n * .004, n, most + .004) 
                while h and h[2] is not None and W.name[h[2]].endswith(m.o.name) and h[0] < .0045 and not h[1]: h = None
                if h is None: miss += 1; by.append(0)
                else: by.append(0 if h[1] else max(0, h[0] - .004) + .012)
            h = W.ray(mid + n * .001, n, most) if miss else None
            if h and not h[1] and h[0] > .004:      # its middle meets the other timber, a corner goes past: up to it and closed
                d = h[0] + .012; by = [b if b > 0 else d for b in by]; move(m, r, [n * b for b in by]); cap(m, r, fs, n, light); log.append((m.o.name, 'joined and closed', mid, n, d)); continue
            if miss == 0 and max(by) > 0: move(m, r, [n * b for b in by]); log.append((m.o.name, 'joined', mid, n, max(by)))
            elif miss == 0: log.append((m.o.name, 'inside', mid, n, 0))
            else: cap(m, r, fs, n, light); log.append((m.o.name, 'closed', mid, n, area * 1e4))


# ---------------------------------------------------------------------------------------------------------------- light maps
class Light:
    def __init__(s, f): s.path = os.path.join(HUB, 'Light', MAP.get(f, f) + '_final.hdr'); s.head, s.raw, _ = H.read(s.path); s.a = H.dec(s.raw); s.h, s.w = s.a.shape[:2]; s.new = np.zeros((s.h, s.w), bool)
    def px(s, u): return np.array(u) * [s.w, -s.h] + [0, s.h]
    def at(s, u):
        x, y = s.px(u) - .5; x = min(max(x, 0), s.w - 1.001); y = min(max(y, 0), s.h - 1.001); i, j = int(x), int(y); a, b = x - i, y - j; q = s.a; return q[j, i] * (1 - a) * (1 - b) + q[j, i + 1] * a * (1 - b) + q[j + 1, i] * (1 - a) * b + q[j + 1, i + 1] * a * b
    def lum(s, u): return float(s.at(u).mean())
    def texels(s, u, grow=.9):
        """Texels of a triangle and the ones the filter takes beside it, with their (outside: stretched) weights."""
        p = s.px(u); a = np.floor(p.min(0) - grow - .5).astype(int); b = np.ceil(p.max(0) + grow + .5).astype(int); d = np.linalg.det([p[1] - p[0], p[2] - p[0]])
        if abs(d) < 1e-9: return
        for y in range(max(a[1], 0), min(b[1], s.h)):
            for x in range(max(a[0], 0), min(b[0], s.w)):
                q = np.array([x + .5, y + .5]) - p[0]; e, f = p[1] - p[0], p[2] - p[0]; w1 = (q[0] * f[1] - q[1] * f[0]) / d; w2 = (e[0] * q[1] - e[1] * q[0]) / d; w = np.array([1 - w1 - w2, w1, w2]); out = 0
                if w.min() < 0:      # how far outside
                    c = np.clip(w, 0, None); c /= c.sum(); out = np.linalg.norm((c - w) @ p)
                if out <= grow: yield y, x, w, out
    def put(s, y, x, v): s.a[y, x] = v; s.new[y, x] = True
    def save(s):
        if s.new.any(): s.raw[s.new] = H.enc(s.a[s.new][None])[0]; H.write(s.path, s.head, s.raw); print('[ends] light', os.path.basename(s.path), int(s.new.sum()), 'texels mended')

INNS = ((-12.8, 2.45, 11.), (-12.8, 7.95, 20.)); STEP = 22.5
def umbrellas(m, L):
    """Two sheets of cloth in one place. Their quads were cut along crossing diagonals, so the sagging panels' lower sheet lay on top of the upper one near the rim: no light got there.
    Both are cut alike now. The dark texels take the light of the taut panels beside them."""
    out = 0; swapped = 0
    for bx, by, tr in INNS:
        c = np.array([m.v[f].mean(0) for f in m.f]); r = np.hypot(c[:, 0] - bx, c[:, 1] - by); n = np.array([norm(np.cross(m.v[f[1]] - m.v[f[0]], m.v[f[2]] - m.v[f[0]])) for f in m.f]); ar = np.array([np.linalg.norm(np.cross(m.v[f[1]] - m.v[f[0]], m.v[f[2]] - m.v[f[0]])) / 2 for f in m.f])
        S = [i for i in np.where((r < 1.3) & (r > .1) & (c[:, 2] > 2.1) & (c[:, 2] < 2.8) & (abs(n[:, 2]) > .3) & (ar > .004))[0] if len(m.f[i]) == 3 and m.c[i][0, 3] < .1]
        pan = lambda p: ((math.degrees(math.atan2(p[1] - by, p[0] - bx)) - tr) / STEP) % 16; cell = defaultdict(list)
        for i in S: cell[(int(pan(c[i])), n[i, 2] > 0, 0 if r[i] < .38 else 1 if r[i] < .78 else 2)].append(i)
        def quad(I):      # corners by ray (0 or 1) and row
            Q = {}
            for i in I:
                k0 = int(pan(c[i]))
                for j, v in enumerate(m.f[i]): p = m.v[v]; side = 0 if min((pan(p) - k0) % 16, (k0 - pan(p)) % 16) < .5 else 1; ro = round(math.hypot(p[0] - bx, p[1] - by) / (1.22 / 3) - .02 + .03); Q[(side, ro)] = (i, j)
            return Q
        for (k, up, row), I in cell.items():
            if up or len(I) != 2: continue
            J = cell.get((k, True, row), []); 
            if len(J) != 2: continue
            q, t = quad(I), quad(J)
            if len(q) != 4 or len(t) != 4: print('[ends] !! umbrella cell', k, row, len(q), len(t)); continue
            diag = lambda Q, I: frozenset(a for a in Q if all(any(np.linalg.norm(m.v[v] - m.v[m.f[Q[a][0]][Q[a][1]]]) < 1e-4 for v in m.f[i]) for i in I))
            dq, dt = diag(q, I), diag(t, J)
            if dq == dt or len(dq) != 2 or len(dt) != 2: continue
            get = {a: (m.f[i][j], m.n[i][j].copy(), {u: m.uv[u][i][j].copy() for u in m.uv}, m.c[i][j].copy()) for a, (i, j) in q.items()}; rest = [a for a in q if a not in dt]
            for i, a in zip(I, rest):
                tri = [a, *sorted(dt)]; p = [m.v[get[z][0]] for z in tri]
                if np.cross(p[1] - p[0], p[2] - p[0])[2] > 0: tri = [tri[0], tri[2], tri[1]]
                m.f[i] = [get[z][0] for z in tri]; m.n[i] = np.array([get[z][1] for z in tri]); m.c[i] = np.array([get[z][3] for z in tri]); [m.uv[u].__setitem__(i, np.array([get[z][2][u] for z in tri])) for u in m.uv]
            swapped += 1
        # light: same place on the taut panels left and right
        ref = L.a.copy(); tri = {}
        for up in (True, False):
            I = [i for i in S if (n[i, 2] > 0) == up]
            tri[up] = [(m.v[m.f[i]][:, :2], m.uv['lm'][i]) for i in I]
        def look(p, up):
            best = None
            for q, u in tri[up]:
                a, b, d = np.c_[q, np.zeros(3)]; w = bary(np.array([p[0], p[1], 0.]), a, b, d); e = w.min()
                if best is None or e > best[0]: best = (e, w, u)
            w = np.clip(best[1], .06, None); keep, L.a = L.a, ref; v = L.at(w / w.sum() @ best[2]); L.a = keep; return v
        for i in S:
            up = n[i, 2] > 0; k = int(pan(c[i]))
            if k % 2 == 0: continue
            for y, x, w, far in L.texels(m.uv['lm'][i]):
                if L.new[y, x]: continue
                p = w @ m.v[m.f[i]]; rr = min(math.hypot(p[0] - bx, p[1] - by), 1.13); f = min(max(pan(p) - k, .08), .92) if pan(p) - k > -8 else .08; vals = []
                for e in (k - 1, k + 1): a = math.radians(tr + STEP * (e + f)); vals.append(look((bx + rr * math.cos(a), by + rr * math.sin(a)), up))
                want = (vals[0] * (1 - f) + vals[1] * f); old = L.a[y, x]
                if old.mean() < want.mean() * .97: L.put(y, x, want); out += 1
    print('[ends] umbrellas: quads turned', swapped, 'texels', out)

def wall(ms, L, W):
    """The wall behind the jukebox's board and its desk under the paper cards were in the dark; they take the light from beside them, on the same height of the same log."""
    k = 0; ya, yb = -3.36, -1.98
    for m in ms:
        if m.o.name not in ('HutRoom_Timber', 'HutRoom_Boards'): continue
        for i, f in enumerate(m.f):
            P = m.v[f]
            if P[:, 0].max() < -7.95 or P[:, 0].min() > -7.55 or P[:, 1].max() < -3.3 or P[:, 1].min() > -2.0 or P[:, 2].max() < 1.5 or P[:, 2].min() > 2.1 or np.mean(m.n[i], 0)[0] < .05: continue
            for j in range(1, len(f) - 1):
                T = [0, j, j + 1]
                for y, x, w, out in L.texels(m.uv['lm'][i][T], .5):
                    p = w @ P[T]
                    if not (ya < p[1] < yb and 1.56 < p[2] < 2.12): continue
                    a, b = (W.light((p[0] + .10, q, p[2]), (-1, 0, 0), .3) for q in (ya, yb))
                    if not a or not b: continue
                    t = (p[1] - ya) / (yb - ya); want = L.at(a[1]) * (1 - t) + L.at(b[1]) * t; e = min(1, max(0, (p[2] - 1.56) / .08)); old = L.a[y, x]
                    if old.mean() < want.mean(): L.put(y, x, old * (1 - e) + want * e); k += 1
    M_ = B.Matrix.Translation((-7.63 + 0, -2.66, 0)) if False else None; q = 0
    for m in ms:
        if m.o.name != 'HutRoom_Stone': continue
        for i, f in enumerate(m.f):
            P = m.v[f]; n = np.mean(m.n[i], 0)
            if P[:, 0].min() < -7.25 or P[:, 0].max() > -6.90 or P[:, 1].min() < -3.0 or P[:, 1].max() > -2.32 or P[:, 2].min() < .79 or P[:, 2].max() > .98 or abs(n[2] - .808) > .06 or np.ptp(P[:, 1]) < .3: continue
            for j in range(1, len(f) - 1):
                T = [0, j, j + 1]
                for y, x, w, out in L.texels(m.uv['lm'][i][T], .5):
                    p = w @ P[T]; Y = p[1] + 2.66
                    if not (-7.165 < p[0] < -7.05 and abs(Y) < .305): continue
                    G = (-.30, -.10, .10, .30); g = min(2, max(0, int((Y + .3) / .2))); t = (Y - G[g]) / .2; v = []
                    for a in (G[g], G[g + 1]): h = W.light((p[0] + .02, a - 2.66, p[2] + .03), norm(np.array([-.02, 0, -.03])), .1); v.append(L.at(h[1]) if h and h[0].endswith('HutRoom_Stone') else None)
                    if any(z is None for z in v): continue
                    want = v[0] * (1 - t) + v[1] * t
                    if L.a[y, x].mean() < want.mean() * .98: L.put(y, x, want); q += 1
    print('[ends] texels behind the board', k, 'under the cards', q)


# ---------------------------------------------------------------------------------------------------------------- trough
TX, TY = -2.9, 5.3
def lightof(m, I):
    """Light map place of a point seen from above on the faces I (nearest inside)."""
    T = [(m.v[m.f[i]][[0, j, j + 1]], m.uv['lm'][i][[0, j, j + 1]], m.uv['tex'][i][[0, j, j + 1]]) for i in I for j in range(1, len(m.f[i]) - 1)]
    def at(x, y, inner=.02, tex=False):
        best = None
        for p, u, t in T:
            q = p.copy(); q[:, 2] = 0; w = bary(np.array([x, y, 0.]), *q)
            if best is None or w.min() > best[0]: best = (w.min(), w, u, t)
        w = best[1] if tex else np.clip(best[1], inner, None); w = w / w.sum(); return w @ (best[3] if tex else best[2])
    return at
def trough(ms, L):
    name = {m.o.name: m for m in ms}
    for far in ('', '_Far'):
        t, s = name['HutYard_Timber' + far], name['HutYard_Snow' + far]; near = lambda lo, hi: abs((lo[0] + hi[0]) / 2 - TX) < .7 and abs((lo[1] + hi[1]) / 2 - TY) < 1.0 and hi[2] < .8
        snow = [k for g in s.pieces() for k in g if near(s.v[[i for q in g for i in s.f[q]]].min(0), s.v[[i for q in g for i in s.f[q]]].max(0)) and s.v[[i for q in g for i in s.f[q]]].min(0)[2] > .3]; lit = lightof(s, snow); col = np.mean([s.c[k].mean(0) for k in snow], 0); tx0 = np.mean([s.uv['tex'][k].mean(0) for k in snow], 0)
        ground = [k for k, f in enumerate(s.f) if k not in snow and s.v[f][:, 2].max() < .035 and s.v[f][:, 0].min() < TX + 1.3 and s.v[f][:, 0].max() > TX - 1.3 and s.v[f][:, 1].min() < TY + 1.6 and s.v[f][:, 1].max() > TY - 1.6]
        heaps = [k for g in s.pieces() if (lambda p: near(p.min(0), p.max(0)) and p.max(0)[2] < .3 and p.min(0)[2] < -.02)(s.v[[i for q in g for i in s.f[q]]]) for k in g]; ground = [k for k in ground if k not in heaps]
        heapP = s.v[sorted({i for k in heaps for i in s.f[k]})]; print('[ends] trough', far or 'near', 'snow', len(snow), 'heaps', len(heaps), 'ground', len(ground)); G = lightof(s, ground)
        # the ground under the two heaps lay in the dark: its light grows in from around
        if not far: mend_ground(s, ground, [heapP[heapP[:, 1] < TY], heapP[heapP[:, 1] >= TY]], L)
        gz = float(np.mean([s.v[s.f[k]][:, 2].mean() for k in ground])); gc = np.mean([s.c[k].mean(0) for k in ground], 0); dead = set(snow) | set(heaps); s.keep(lambda i: i not in dead)
        # snow in the trough: from wall to wall and from end board to end board
        nu, nv = (6, 3) if far else (18, 8); X, Y = .1925, .785
        def h(u, v):
            a = math.sin(math.pi * v) ** .55 * min(1, math.sin(math.pi * u) * 2.6) ** .6 if 0 < u < 1 and 0 < v < 1 else 0; return .500 + a * (.052 + .022 * nz((u * 5, v * 2, 3), 1, 3)) + (0 if a else .006 * nz((u * 9, v * 9, 1), 1))
        grid(s, nu, nv, lambda u, v: np.array([TX + (v - .5) * 2 * X, TY + (u - .5) * 2 * Y, h(u, v)]), lambda p: lit(TX + (p[0] - TX) * .93, TY + (p[1] - TY) * .93, .05), lambda p: tx0, col)
        # low drifts the wind left against the cross logs: on the ground's own light and picture, so that no edge shows
        if not far:
            for cx, cy, rx, ry, hh, q in ((TX - .30, TY - .52, .30, .42, .075, 1), (TX + .32, TY + .50, .28, .44, .080, 2)):
                def z(x, y): e = math.hypot((x - cx) / rx, (y - cy) / ry); e *= 1 + .16 * nz((math.atan2(y - cy, x - cx) * 1.1, q, 0), 1); return gz + (hh * (1 + .3 * nz((x * 6, y * 6, q), 1)) * max(0, 1 - e * e) ** 2 - .0015 if e < 1 else -.004)
                disc(s, 24, 6, lambda a, r: np.array([(x := cx + rx * 1.12 * r * math.cos(a)), (y := cy + ry * 1.12 * r * math.sin(a)), z(x, y)]), lambda p: G(p[0], p[1], 0, False), lambda p: G(p[0], p[1], 0, True), gc)
        boards(t, far)
def grid(m, nu, nv, f, lm, tex, col):
    P = np.array([[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]); surf(m, P, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], lm, tex, col)
def disc(m, na, nr, f, lm, tex, col):
    P = [f(0, 0)] + [f(2 * math.pi * a / na, r / nr) for r in range(1, nr + 1) for a in range(na)]; F = [(0, 1 + a, 1 + (a + 1) % na) for a in range(na)] + [(1 + (r - 1) * na + a, 1 + r * na + a, 1 + r * na + (a + 1) % na, 1 + (r - 1) * na + (a + 1) % na) for r in range(1, nr) for a in range(na)]; surf(m, np.array(P), F, lm, tex, col)
def surf(m, P, F, lm, tex, col):
    P = P.reshape(-1, 3); F = [list(f) for f in F]; N = np.zeros_like(P)
    for f in F:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        if n[2] < 0: f.reverse(); n = -n
        for i in f: N[i] += n
    N /= np.linalg.norm(N, axis=1)[:, None]; A = [lm(p) for p in P]; T = [tex(p) for p in P]; m.add(P, F, [[N[i] for i in f] for f in F], [[T[i] for i in f] for f in F], [[A[i] for i in f] for f in F], [[col] * len(f) for f in F])
def mend_ground(m, I, heaps, L):
    k = 0; T = {}
    for i in I:
        for j in range(1, len(m.f[i]) - 1):
            q = [0, j, j + 1]
            for y, x, w, out in L.texels(m.uv['lm'][i][q], .9): T.setdefault((y, x), w @ m.v[m.f[i]][q])
    hole = set()
    for (y, x), p in T.items():
        for h in heaps:
            c = (h.min(0) + h.max(0)) / 2; r = np.ptp(h, axis=0) / 2 + .10
            if ((p[0] - c[0]) / r[0]) ** 2 + ((p[1] - c[1]) / r[1]) ** 2 < 1: hole.add((y, x))
    for (y, x), p in T.items():      # and what else lay in the dark there, or shone through beside it, with the texels the filter takes along
        if abs(p[0] - TX) < .85 and abs(p[1] - TY) < 1.05 and not .165 < L.a[y, x].mean() < .80: hole |= {(y + b, x + c) for b in (-1, 0, 1) for c in (-1, 0, 1) if (y + b, x + c) in T}
    if not hole: print('[ends] no ground texels'); return
    rim = {(y + a, x + b) for y, x in hole for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))} - hole; rim = {q for q in rim if q in T}; mean = np.mean([L.a[q] for q in rim], 0); V = {q: mean.copy() for q in hole}
    for _ in range(400):
        for q in hole:
            n = [V[z] if z in V else L.a[z] for z in ((q[0], q[1] + 1), (q[0] + 1, q[1]), (q[0], q[1] - 1), (q[0] - 1, q[1])) if z in V or z in rim]
            if n: V[q] = sum(n) / len(n)
    for q, v in V.items(): L.put(*q, v)
    print('[ends] ground texels under the heaps', len(hole))
def boards(t, far):
    """End boards of the trough: 50 mm thick, half round below like the trunk, a little higher than its rim."""
    old = [k for k, f in enumerate(t.f) if len(f) >= 3 and np.ptp(t.v[f][:, 1]) < .01 and abs(abs(t.v[f][:, 1] - TY) - .82).max() < .002 and abs(t.v[f][:, 0] - TX).max() < .27 and .2 < t.v[f][:, 2].min()]; lum = {}
    for s in (-1, 1): I = [k for k in old if (t.v[t.f[k]][0, 1] - TY) * s > 0]; lum[s] = (np.concatenate([t.v[t.f[k]] for k in I]), np.concatenate([t.uv['lm'][k] for k in I]))
    rimk = [k for k, f in enumerate(t.f) if abs(t.v[f][:, 0] - TX).max() < .27 and abs(t.v[f][:, 1] - TY).max() < .83 and t.v[f][:, 2].min() > .515 and np.mean(t.n[k], 0)[2] > .7]; topl = np.mean([t.uv['lm'][k].mean(0) for k in rimk], 0); t.keep(lambda i: i not in set(old))
    n = 6 if far else 14; r = .268; top = .548; prof = [(-r + .012, top), (-r, top - .014)] + [(-r * math.cos(math.pi * i / n), .52 - r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(r, top - .014), (r - .012, top)]
    for s in (-1, 1):
        P0, U0 = lum[s]; A = np.c_[P0[:, 0] - TX, P0[:, 2] - .52, np.ones(len(P0))]; K, *_ = np.linalg.lstsq(A, U0, rcond=1e-6); c0 = np.array([0, -.10, 1.])
        def l(x, z, k=.86): q = np.array([x, z - .52, 1.]); q = c0 + (q - c0) * k; q[1] = min(q[1], -.008); return q @ K
        ya, yb, bv = TY + s * .772, TY + s * .838, .007; c = [.5, .5, .5, .4]
        def loop(y, k): return [np.array([TX + x * k, y, .42 + (z - .42) * k]) for x, z in prof]
        R = [loop(ya, 1 - bv / r), loop(ya + s * bv, 1), loop(yb - s * bv, 1), loop(yb, 1 - bv / r)]; m = len(prof); P = np.array([p for q in R for p in q]); N = []
        out = [norm(np.array([p[0] - TX, 0, p[2] - .45])) if 1 < i < m - 2 else norm(np.array([0, 0, 1.]) + np.array([.6 * np.sign(p[0] - TX), 0, 0]) * (1 if i in (1, m - 2) else 0)) for i, p in enumerate(R[1])]; F, NN, TT, LL, CC = [], [], [], [], []; per = np.cumsum([0] + [np.linalg.norm(R[1][(i + 1) % m] - R[1][i]) for i in range(m)])
        for b in range(3):
            for i in range(m):
                j = (i + 1) % m; f = [b * m + i, b * m + j, (b + 1) * m + j, (b + 1) * m + i]; g = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); w = (out[i] + out[j]) / 2 if i != m - 1 else np.array([0, 0, 1.]); u = [per[i], per[i + 1], per[i + 1], per[i]]; v = [b * .02, b * .02, (b + 1) * .02, (b + 1) * .02]; f_ = [0, 1, 2, 3]
                if g @ w < 0: f_ = f_[::-1]
                e = [f[z] for z in f_]; F.append(e); nn = []
                for z in f_:
                    q = i if z in (0, 3) else j; o = out[q] if i != m - 1 else np.array([0, 0, 1.]); ring = b + (z > 1); nn.append(norm(o + (np.array([0, -s * .8, 0]) if ring == 0 else np.array([0, s * .8, 0]) if ring == 3 else 0)))
                NN.append(nn); TT.append([win('beam_c', u[z] / .9, .2 + v[z] * 6) for z in f_]); LL.append([topl if i in (0, m - 1, m - 2) else l(P[f[z]][0] - TX, P[f[z]][2]) for z in f_]); CC.append([[.56, .54, .52, .5]] * 4)
        for q, ring in ((0, -s), (3, s)):
            e = [q * m + i for i in range(m)]; g = sum(np.cross(P[e[i]] - P[e[0]], P[e[i + 1]] - P[e[0]]) for i in range(1, m - 1)); e = e if g[1] * ring > 0 else e[::-1]; F.append(e); NN.append([[0, ring, 0]] * m); TT.append([win('end_log', .5 + (P[i][0] - TX) / .58, .5 + (P[i][2] - .42) / .58) for i in e]); LL.append([topl if q == 0 else l(P[i][0] - TX, P[i][2]) for i in e]); CC.append([c] * m)
        t.add(P, F, NN, TT, LL, CC)


def main(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); path = os.path.join(HUB, f + '.fbx'); ob = read(path); ms = [M(o) for o in ob.values()]; name = {m.o.name: m for m in ms}
    if f == 'HutShared':      # the lamp tube goes round the jukebox's arch: one piece from z .18 to 1.48 in front of it
        for m in ms: 
            k = m.drop(lambda lo, hi: hi[0] < -7.10 and lo[0] > -7.30 and lo[1] > -3.10 and hi[1] < -2.20 and lo[2] < .25 and hi[2] > 1.40)
            if k: print('[ends] tube out of', m.o.name, k); m.store()
        B.export_fbx(sorted(ob.values(), key=lambda o: o.name), path); return
    L = Light(f); log = []
    if f == 'HutRoom':
        for m in ms:
            k = m.drop(lambda lo, hi: lo[0] > -7.72 and hi[0] < -7.65 and lo[1] > -3.17 and hi[1] < -2.15 and lo[2] > 1.62 and hi[2] < 1.98) if 'Boards' in m.o.name or 'Stone' in m.o.name or 'Props' in m.o.name else 0
            k += m.drop(lambda lo, hi: lo[0] > -7.15 and hi[0] < -7.06 and lo[1] > -2.95 and hi[1] < -2.37 and lo[2] > .905 and hi[2] < .962) if 'Props' in m.o.name else 0
            if k: print('[ends] board and cards out of', m.o.name, k)
        wall(ms, L, World(('Snow', 'Sway', 'Wet', 'Fx', 'Props')))
    W = World(('Snow', 'Sway', 'Wet', 'Fx'))
    if f == 'HutYard': trough(ms, L)
    if f == 'HutTerrace': umbrellas(name['HutTerrace_Props'], L)
    for m in ms: m.weld()
    if f == 'HutOuter': feet(name['HutOuter_Timber'], W); tops(name['HutOuter_Timber']); stubs(name['HutOuter_Timber'])
    ends(ms, W, L.lum, log); json.dump([(a, b, [round(float(x), 3) for x in c], [round(float(x), 2) for x in d], round(float(e), 3)) for a, b, c, d, e in log], open(os.path.join(WORK, f + '.json'), 'w'), indent=0)
    for a, b, c, d, e in log: print('[ends]', a, b, np.round(c, 3).tolist(), 'n', np.round(d, 2).tolist(), round(float(e), 3))
    print('[ends]', f, {k: sum(q[1] == k for q in log) for k in ('joined', 'closed', 'inside')}); [m.store() for m in ms]; B.export_fbx(sorted(ob.values(), key=lambda o: o.name), path); L.save()


if __name__ == '__main__': a = sys.argv[-1]; listing() if a == 'list' else main(a)
