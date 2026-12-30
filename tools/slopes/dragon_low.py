"""blender -b --factory-startup --python tools/slopes/dragon_low.py : thins the sculpted bones out: output/dragon/hi/*.npz -> output/dragon/low.npz (near and far shape of every bone)."""
import bpy, sys, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "output/dragon"
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.path.insert(0, str(Path(__file__).resolve().parent)); from dragon_lane import press, lift, L, SIDE
out = dict(np.load(R / "low.npz")) if only and (R / "low.npz").exists() else {}


def thin(v, f, n):
    me = bpy.data.meshes.new("m"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(f) * 3); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3)); me.update(); me.validate()
    o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, n / len(f)); d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", a); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t)
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    a, t = a.reshape(-1, 3), t.reshape(-1, 3)
    lab = np.arange(len(a))  # crumbs of a few faces that thinning leaves beside the bone
    while len(t):
        new = lab.copy(); np.minimum.at(new, t.ravel(), np.repeat(lab[t].min(1), 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    if len(t): own = np.bincount(lab[t[:, 0]], minlength=len(a)); t = t[own[lab[t[:, 0]]] >= 12] if own.max() >= 12 else t
    k = np.unique(t); new = np.zeros(len(a), int); new[k] = np.arange(len(k))
    return a[k], new[t].astype(np.int32)


tot = [0, 0]
for p in sorted((R / "hi").glob("*.npz")):
    if only and not any(q in p.stem for q in only): continue
    z = np.load(p); c = z["v"].mean(0); n = int(z["tris"]) * (2 if p.stem.startswith("rail_") else 1)  # riders pass these at arm's length
    hv = z["v"]
    if p.stem.startswith(("neck_", "back_", "root_", "tail_")): hv, m_ = lift(hv) if p.stem in ("back_00", "back_02", "back_03") else press(hv, 12 if p.stem in ("tail_32", "tail_33", "back_01") else 4.2); m_ and print("[low] pressed", p.stem, m_)
    if p.stem.startswith("neck_"): hv, m_ = press(hv, 5.5, L); m_ and print("[low] under the line", p.stem, m_); hv, m_ = press(hv, 5.5, SIDE)
    a, t = thin(hv - c, z["f"], n); b, s = thin(a, t, max(24, int(z["tris"] * float(z["far"]))))
    if p.stem.startswith("neck_"): a, b = press(press(a + c, 5.5, L)[0], 5.5, SIDE)[0] - c, press(press(b + c, 5.5, L)[0], 5.5, SIDE)[0] - c  # thinning lifts a corner here and there
    for k, q in (("v", a + c), ("f", t), ("fv", b + c), ("ff", s)): out[f"{p.stem}/{k}"] = q
    tot[0] += len(t); tot[1] += len(s)
for k in [k for k in out if k.startswith(("neck_00/", "neck_01/", "neck_02/"))]: del out[k]  # whoever jumps off the back comes down there: these lie deep under the snow
np.savez(R / "low.npz", **out); print("[low]", tot)
