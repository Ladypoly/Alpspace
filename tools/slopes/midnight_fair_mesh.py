"""From a Kit to Blender meshes: one object per grade, all with the same place on the lightmap. UVMap: paint. Light: lightmap. Cell: (1 = a board of Signs.png, own light). Hang: what a gondola hangs from. Col: tint, alpha = how far it sways."""
import math
import bpy
import numpy as np
from midnight_fair_kit import NEAR, MID, FAR


def B(p): p = np.asarray(p, float); return np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)


def to_mesh(name, g, keep=None, scene=None):
    """All faces of a kit as one mesh. Faces of one sheet share their corners and are shaded as one surface."""
    sel = np.arange(len(g.f)) if keep is None else np.asarray(keep); at, F, used = {}, [], []; V = np.asarray(g.v, float)
    for k in sel:
        s = g.light.get(int(k)); q = []
        for i in g.f[k]:
            key = (s[2] if len(s) > 2 else s[0], *np.round(V[i], 4)) if s else ("f", i)
            if key not in at: at[key] = len(used); used.append(i)
            q.append(at[key])
        q = [a for j, a in enumerate(q) if a != q[j - 1]]; F.append(q[::-1])
    m = bpy.data.meshes.new(name); ok = [j for j, q in enumerate(F) if len(set(q)) == len(q) >= 3 and len(q) == len(g.f[sel[j]])]; sel = sel[ok]; F = [F[j] for j in ok]; m.from_pydata(B(V[used]).tolist() if used else [], [], F); o = bpy.data.objects.new(name, m); (scene or bpy.context.scene).collection.objects.link(o)
    uv = np.concatenate([np.asarray(g.uv[k], float)[::-1] for k in sel]); n = np.array([len(g.f[k]) for k in sel]); kind = np.array(g.kind, float)[sel]; glow = np.array(g.glow, float)[sel]; uv[:, 1] = np.where(np.repeat(kind, n) == 0, uv[:, 1] * .5, uv[:, 1])
    m.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel()); L = m.uv_layers.new(name="Light"); lm = getattr(g, "lm", None); lm and L.data.foreach_set("uv", np.concatenate([lm[int(k)][::-1] for k in sel]).astype(np.float32).ravel()); m.uv_layers.new(name="Cell").data.foreach_set("uv", np.stack([np.repeat(kind, n), np.repeat(glow, n)], 1).astype(np.float32).ravel())
    if getattr(g, "hang", None): m.uv_layers.new(name="Hang").data.foreach_set("uv", np.repeat(np.array([g.hang.get(int(k), (0, 0)) for k in sel], float), n, 0).astype(np.float32).ravel())
    t = np.clip(np.concatenate([np.asarray(g.tint[k], float)[::-1] if np.ndim(g.tint[k]) == 2 else np.tile(np.asarray(g.tint[k], float), (len(g.f[k]), 1)) for k in sel]), 0, 2) / 2; sw = np.concatenate([g.sway[k][::-1] for k in sel]); m.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.column_stack([np.sqrt(t), sw]).astype(np.float32).ravel())
    m.polygons.foreach_set("use_smooth", [int(k) in g.light for k in sel]); m.set_sharp_from_angle(angle=math.radians(66 if name.startswith(("Mid_", "Far_", "Vast_")) or name.endswith(("Mid", "Far")) else 61))  # with fewer sides round things must still be shaded round
    if any(int(k) in g.norm for k in sel):  # sculpted forms keep the normals of the fine sculpture
        q = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", q); q = q.reshape(-1, 3); at = np.concatenate([[0], np.cumsum(n)])
        for j, k in enumerate(sel):
            if int(k) in g.norm: w = B(g.norm[int(k)])[::-1]; q[at[j]:at[j + 1]] = w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-9)
        m.normals_split_custom_set(q.tolist())
    return o, sel


def count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def pack(g, size=1024, most=22.0, gap=2.0):
    """One lightmap for a whole kit. Sheets of near faces lie in it at one scale, as large as fits; what stands only in the grades further off takes the light of the near face beside it. Leaves g.lm: face -> corners in 0..1."""
    from mathutils.kdtree import KDTree
    V = np.asarray(g.v, float); sheets, cen, nor = {}, np.zeros((len(g.f), 3)), np.zeros((len(g.f), 3))
    for k, f in enumerate(g.f):
        p = V[list(f)]; cen[k] = p.mean(0); n = np.zeros(3)
        for i in range(1, len(p) - 1): n += np.cross(p[i] - p[0], p[i + 1] - p[0])
        n /= np.linalg.norm(n) + 1e-12; nor[k] = n
        if not g.grade[k] & NEAR: continue
        s = g.light.get(k)
        if s: sheets.setdefault((1, s[0]), []).append((k, np.asarray(s[1], float)))
        else:
            e = p[1] - p[0]; L = [np.linalg.norm(p[(i + 1) % len(p)] - p[i]) for i in range(len(p))]; i = int(np.argmax(L)); e = (p[(i + 1) % len(p)] - p[i]) / (L[i] + 1e-9); b = np.cross(n, e); sheets.setdefault((0, k), []).append((k, np.stack([p @ e, p @ b], 1)))
    keys = list(sheets); lo, wh, turn = [], [], []
    for s in keys:
        a = np.concatenate([c for _, c in sheets[s]]); l, w = a.min(0), np.ptp(a, axis=0); t = w[1] > w[0]; lo.append(l); wh.append(w[::-1] if t else w); turn.append(t)
    lo, wh = np.array(lo), np.array(wh); order = np.argsort(-wh[:, 1]); at = None
    def lay(d):
        s = np.maximum(wh * d, 1.0) + gap; s = np.minimum(s, size); x = y = row = 0.0; o = np.zeros_like(s)
        for i in order:
            if x + s[i, 0] > size: x, y, row = 0.0, y + row, 0.0
            o[i] = x, y; x += s[i, 0]; row = max(row, s[i, 1])
            if y + row > size: return None
        return o
    a, b = 0.0, most; at = lay(b); d = b
    if at is None:
        for _ in range(16):
            m = (a + b) / 2; t = lay(m)
            if t is None: b = m
            else: a, at, d = m, t, m
    if at is None: raise SystemExit(f"{len(keys)} sheets do not fit into {size}")
    g.lm = {}
    for i, s in enumerate(keys):
        for k, c in sheets[s]:
            q = (c - lo[i]) * 1.0; q = q[:, ::-1] if turn[i] else q; z = np.maximum(wh[i], 1e-9); g.lm[k] = np.clip((at[i] + gap / 2 + .5 * (np.maximum(wh[i] * d, 1) <= 1) + np.minimum(q * d, size - gap)) / size, 0, 1)
    where = {s[1]: i for i, s in enumerate(keys) if s[0] == 1}
    for k in range(len(g.f)):  # the same surface in fewer triangles lies on the same sheet
        s = g.light.get(k)
        if k not in g.lm and s and s[0] in where:
            i = where[s[0]]; q = np.asarray(s[1], float) - lo[i]; q = q[:, ::-1] if turn[i] else q; g.lm[k] = np.clip((at[i] + gap / 2 + .5 * (np.maximum(wh[i] * d, 1) <= 1) + np.minimum(q * d, size - gap)) / size, 0, 1)
    near = [k for k in range(len(g.f)) if k in g.lm]; rest = [k for k in range(len(g.f)) if k not in g.lm]
    if rest and near:
        t = KDTree(len(near)); [t.insert(cen[k], k) for k in near]; t.balance()
        for k in rest:
            q = t.find_n(cen[k], 12); j = max(q, key=lambda r: (nor[r[1]] @ nor[k] > .3) * 100 - r[2])[1]; g.lm[k] = np.tile(g.lm[j].mean(0), (len(g.f[k]), 1))
    g.density = d; return d
