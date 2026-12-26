"""Brings the sculpted forms (tools/fair_sculpt.py) down to what a headset can draw: three grades, unwrapped, and the fine sculpture's colour, hollows and relief baked into one picture. -> output/fair/<name>_low.npz, Assets/Alpspace/Fair/<Name>.png (2 to 1: near left, middle and far right).
blender -b --factory-startup --threads 4 --python tools/slopes/midnight_fair_forms.py -- yeti 9000 2600 700"""
import bpy, sys, math, numpy as np
from mathutils.bvhtree import BVHTree
R = __file__.replace("\\", "/").split("/tools/")[0]; name, *want = sys.argv[sys.argv.index("--") + 1:]; d = np.load(f"{R}/output/fair/{name}.npz"); out = {}; S = 1024; IMG = np.zeros((S, 2 * S, 3)); SET = np.zeros((S, 2 * S), bool)
fv, ff, fcol = d["v"], d["f"], d["c"]; fine = BVHTree.FromPolygons(fv.tolist(), ff.tolist()); e1, e2 = fv[ff[:, 1]] - fv[ff[:, 0]], fv[ff[:, 2]] - fv[ff[:, 0]]; fn = np.cross(e1, e2); hn = np.zeros_like(fv); [np.add.at(hn, ff[:, k], fn) for k in range(3)]; hn /= np.linalg.norm(hn, axis=1, keepdims=True) + 1e-9
c0 = fv.mean(0); hn *= np.sign((hn * (fv - c0)).sum()); L = np.array([.25, .72, -.62]); L /= np.linalg.norm(L); relief = .50 + .62 * np.clip(hn @ L, -.25, 1); fcol = np.clip(fcol, 0, 1.3) * relief[:, None]
def tri_grid(n): i, j = np.meshgrid(np.arange(n), np.arange(n)); return i, j
for grade, n in enumerate(want):
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new("m"); m.from_pydata(fv.tolist(), [], ff.tolist()); o = bpy.data.objects.new("m", m); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    vg = o.vertex_groups.new(name="k"); face = np.clip((fv[:, 2] < 1.5) * .8 + (d["g"] > .2) * 1., .25, 1)
    for w in np.unique(np.round(1.05 - face * .75, 2)): vg.add(np.nonzero(np.round(1.05 - face * .75, 2) == w)[0].tolist(), float(w), "REPLACE")
    k = o.modifiers.new("d", "DECIMATE"); k.ratio = int(n) / len(m.polygons); k.vertex_group = "k"; k.vertex_group_factor = .03 if grade < 2 else 0; k.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d"); m = o.data
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=.3, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); px = (S, S // 2, S // 4)[grade]; bpy.ops.uv.pack_islands(margin=3 / px, rotate=True, scale=True); bpy.ops.object.mode_set(mode="OBJECT")
    v = np.array([q.co for q in m.vertices]); f = np.array([p.vertices for p in m.polygons]); uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2).astype(float); at = np.array([(0, 0), (S, 0), (S, S // 2)][grade])
    near = [fine.find_nearest(q) for q in v]; nn = np.array([hn[ff[q[2]]].mean(0) for q in near]); glow = np.array([d["g"][ff[q[2]]].mean() for q in near])
    for i, t in enumerate(f):  # every texel under a triangle asks the sculpture
        P = uv[i] * px; lo = np.maximum(np.floor(P.min(0) - 2).astype(int), 0); hi = np.minimum(np.ceil(P.max(0) + 2).astype(int), px - 1); X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); a, b, c = P; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-9: continue
        x, y = X.ravel() + .5, Y.ravel() + .5; w0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / D; w1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / D; w = np.stack([w0, w1, 1 - w0 - w1], 1); inside = (w > -1e-4).all(1); soft = w.min(1) > -2.2 / max(np.ptp(P, axis=0).max(), 1); iy, ix = Y.ravel() + at[1], X.ravel() + at[0]; use = inside | (soft & ~SET[iy, ix])
        for q in np.nonzero(use)[0]:
            ww = np.clip(w[q], 0, 1); ww /= ww.sum(); hit = fine.find_nearest((ww[:, None] * v[t]).sum(0)); tri = ff[hit[2]]; h = np.array(hit[0]); r = np.array([1 / (np.linalg.norm(h - fv[z]) + 1e-3) for z in tri]); IMG[iy[q], ix[q]] = (fcol[tri] * r[:, None]).sum(0) / r.sum()
        SET[iy[inside], ix[inside]] = True
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum(); e = uv[:, 1] - uv[:, 0]; g = uv[:, 2] - uv[:, 0]; metre = math.sqrt(area / max(np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]).sum(), 1e-9)); key, par = {}, list(range(len(f)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(f)):
        for j in range(3):
            a, b = (f[i, j], *np.round(uv[i, j], 4)), (f[i, (j + 1) % 3], *np.round(uv[i, (j + 1) % 3], 4)); q = (min(a, b), max(a, b))
            if q in key: par[root(i)] = root(key[q])
            else: key[q] = i
    isl = np.array([root(i) for i in range(len(f))]); pic = (uv * px + at) / [2 * S, S]; out |= {f"n{grade}": nn, f"v{grade}": v, f"f{grade}": f, f"g{grade}": glow, f"u{grade}": uv * metre, f"p{grade}": pic, f"i{grade}": isl}; print(name, grade, len(f), "islands", len(set(isl.tolist())), flush=True)
np.savez(f"{R}/output/fair/{name}_low.npz", **out)
IMG = np.where(SET[..., None] | (IMG.sum(2, keepdims=True) > 0), IMG, (.45, .55, .68)); c = np.clip(IMG, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); im = bpy.data.images.new("o", 2 * S, S, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.dstack([c, np.ones((S, 2 * S))]).astype(np.float32).ravel()); im.filepath_raw = f"{R}/Assets/Alpspace/Fair/{name.title()}.png"; im.file_format = "PNG"; im.save()
