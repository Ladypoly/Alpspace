"""Village Run from afar. Blender: -b output/long_village/build/village.blend --python tools/village_far.py -- <folder to write into>
First the shared light versions of every 100 m (tools/slope_far.py), then VillageDeep.fbx for what lies further off: snow, crags, stone and buildings of a
section in one mesh with a picture of its own, FarDeep_00 and the simpler FarLast_00. The picture is no paint: VillageBuild.Paint takes it from the lit
section itself, and the firs from its real trees."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TO = Path(sys.argv[-1]) if "--" in sys.argv else ROOT / "Assets/Alpspace/Village"
if not TO.is_absolute():
    TO = ROOT / TO
src = (ROOT / "tools/slope_far.py").read_text(encoding="utf-8")
src = src.replace('PRE = sys.argv[-1] if "--" in sys.argv else "Village"', 'PRE = "Village"').replace('OUT = ROOT / "Assets/Alpspace" / PRE', "OUT = TO")
assert "OUT = TO" in src
if "deep" in sys.argv:  # ... -- deep <folder>: only the furthest steps, the light versions stay as they are
    src = src[:src.index("done, report = [], []")]
exec(compile(src, "slope_far.py", "exec"))
import math
import time
from mathutils import Vector
from mathutils.bvhtree import BVHTree

#                 snow, crags, basalt, buildings
LEVELS = {"FarDeep": (430, 640, 130, 300), "FarLast": (170, 260, 60, 110)}
UP = Vector((0, 0, 1))


def tree_of(names):
    V, F = [], []
    for name in names:
        o = bpy.data.objects.get(name)
        if o:
            k = len(V)
            V += [v.co.copy() for v in o.data.vertices]
            F += [[k + j for j in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def unbury(o, snow):
    """What lies under the snow is seen by nobody."""
    b = bmesh.new()
    b.from_mesh(o.data)
    under = {}
    for v in b.verts:
        hit = snow.ray_cast(v.co + UP * .8, UP, 90)
        under[v] = hit[0] is not None
    bmesh.ops.delete(b, geom=[f for f in b.faces if all(under[v] for v in f.verts)], context="FACES")
    b.to_mesh(o.data)
    b.free()


def islands(b):
    seen = set()
    for v0 in b.verts:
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


def crowns(o):
    """Weights for the thinning: the upper half of every crag is what stands against the sky."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.index_update()
    top = []
    for part in islands(b):
        z = np.array([v.co.z for v in part])
        if np.ptp(z) > 9:
            top += [v.index for v, q in zip(part, z) if q > z.min() + np.ptp(z) * .5]
    b.free()
    g = o.vertex_groups.new(name="crown")
    g.add(list(range(len(o.data.vertices))), .0, "REPLACE")
    if top:
        g.add(top, 1.0, "REPLACE")
    return set(top)


def thin(o, want, crown=False):
    if tris(o) <= want:
        return
    if not crown:
        return cut(o, want / tris(o))
    top = crowns(o)
    best = None
    for turn in (False, True):  # whichever way this Blender reads the weights: the one that keeps more of the crowns
        c = copy(o, "try")
        only(c)
        m = c.modifiers.new("d", "DECIMATE")
        m.ratio, m.use_collapse_triangulate, m.vertex_group, m.invert_vertex_group, m.vertex_group_factor = want / tris(o), True, "crown", turn, .6
        bpy.ops.object.modifier_apply(modifier="d")
        g = c.vertex_groups["crown"].index
        kept = sum(1 for v in c.data.vertices for q in v.groups if q.group == g and q.weight > .5)
        if best is None or kept > best[0]:
            if best:
                bpy.data.objects.remove(best[1])
            best = (kept, c)
        else:
            bpy.data.objects.remove(c)
    o.data = best[1].data
    bpy.data.objects.remove(best[1])
    o.vertex_groups.clear()


def parts_of(i):
    """Buildings as closed shapes: every part that is about as full as its hull becomes the hull. A thinned wall has slits, a hull has none.
    Closed shapes can't be thinned much: the biggest parts first, until the count is reached."""
    src = bpy.data.objects.get(f"Props_{i:02d}")
    if not src:
        return []
    k = copy(src, "part")
    b = weld(k, .004)
    found = []
    for part in list(islands(b)):
        P = np.array([v.co for v in part])
        s = np.sort(np.ptp(P, 0))
        if s[2] < 2.2 or s[1] < .9:
            continue
        faces = {f for v in part for f in v.link_faces}
        area = sum(f.calc_area() for f in faces)
        h = bmesh.new()
        for v in part:
            h.verts.new(v.co)
        bmesh.ops.convex_hull(h, input=h.verts)
        bmesh.ops.delete(h, geom=[v for v in h.verts if not v.link_faces], context="VERTS")
        full = sum(f.calc_area() for f in h.faces)
        closed = s[2] < 26 and full < area * 1.7  # arches, bridges, long walls keep their own shape
        if closed:
            bmesh.ops.dissolve_limit(h, angle_limit=math.radians(12), verts=h.verts, edges=h.edges)
            bmesh.ops.triangulate(h, faces=h.faces)
            h.verts.index_update()
            found.append((full, True, [v.co.copy() for v in h.verts], [[v.index for v in f.verts] for f in h.faces]))
        else:
            at = {v: j for j, v in enumerate(part)}
            found.append((area, False, [v.co.copy() for v in part], [[at[v] for v in f.verts] for f in faces]))
        h.free()
    b.free()
    bpy.data.objects.remove(k)
    return sorted(found, key=lambda q: -q[0])


def houses(found, want):
    out, room = bmesh.new(), want
    for area, closed, V, F in found:
        cost = len(F) if closed else min(len(F), 60)  # the open ones are thinned below
        if cost > room:
            continue
        room -= cost
        new = [out.verts.new(v) for v in V]
        for f in F:
            try:
                out.faces.new([new[j] for j in f])
            except ValueError:
                pass
    bmesh.ops.triangulate(out, faces=out.faces)
    bmesh.ops.dissolve_degenerate(out, dist=.01, edges=out.edges)
    bmesh.ops.recalc_face_normals(out, faces=out.faces)
    me = bpy.data.meshes.new("part")
    out.to_mesh(me)
    out.free()
    me.validate()
    if not len(me.polygons):
        return None
    o = bpy.data.objects.new("part", me)
    scene.collection.objects.link(o)
    return o


def bare(o, snow):
    """Only the shape is kept; the snow is marked for its skirt."""
    me = o.data
    me.materials.clear()
    while len(me.uv_layers):
        me.uv_layers.remove(me.uv_layers[0])
    while len(me.color_attributes):
        me.color_attributes.remove(me.color_attributes[0])
    a = me.attributes.new("snow", "INT", "POINT")
    a.data.foreach_set("value", np.full(len(me.vertices), int(snow), np.int32))
    me.uv_layers.new(name="UVMap")
    me.shade_smooth()


def unwrap(o):
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.004, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(o.data.loops) * 2, np.float32)
    o.data.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lo, hi = uv.min(0), uv.max(0)
    uv = (uv - lo) / (hi - lo) * .984 + .008  # fills its tile, a little air at the rim
    o.data.uv_layers[0].data.foreach_set("uv", uv.ravel())
    q = 0
    for p in o.data.polygons:
        t = uv[p.loop_start:p.loop_start + p.loop_total]
        q += abs(sum(t[j][0] * t[(j + 1) % len(t)][1] - t[(j + 1) % len(t)][0] * t[j][1] for j in range(len(t)))) / 2
    return q


def skirt(o, deep=14):
    """Against cracks between sections. It repeats the picture's last row, so it takes no room there."""
    b = bmesh.new()
    b.from_mesh(o.data)
    snow, uv = b.verts.layers.int["snow"], b.loops.layers.uv[0]
    low = {}
    for e in [e for e in b.edges if e.is_boundary and e.verts[0][snow] and e.verts[1][snow]]:
        l = e.link_loops[0]
        a, c = l.vert, l.link_loop_next.vert
        ua, uc = l[uv].uv.copy(), l.link_loop_next[uv].uv.copy()
        for v in (a, c):
            if v not in low:
                low[v] = b.verts.new(v.co - UP * deep)
        f = b.faces.new((c, a, low[a], low[c]))
        for q, u in zip(f.loops, (uc, ua, ua, uc)):
            q[uv].uv = u
    b.to_mesh(o.data)
    b.free()


deep, count, fill = [], {k: [] for k in LEVELS}, []
n = sum(1 for i in range(99) if f"Terrain_{i:02d}" in bpy.data.objects)
for i in range(n):
    get = lambda k: bpy.data.objects.get(f"{k}_{i:02d}")
    ground = tree_of([f"Terrain_{j:02d}" for j in (i - 1, i, i + 1)])
    built, clock = parts_of(i), time.time()
    for level, (a, r, k, h) in LEVELS.items():
        parts = []
        t = copy(get("Terrain"), "part")
        thin(t, a)
        for v in t.data.vertices:
            v.co.z -= .8
        bare(t, True)
        parts.append(t)
        home = houses(built, h)
        for src, want, crown in ((get("FarRocks"), r, True), (get("Basalt"), k, False), (home, h, False)):
            if not src:
                continue
            d = copy(src, "part")
            unbury(d, ground)
            if not len(d.data.polygons):
                bpy.data.objects.remove(d)
                continue
            thin(d, want, crown)
            bare(d, False)
            parts.append(d)
        for q in bpy.context.selected_objects:
            q.select_set(False)
        for q in parts:
            q.select_set(True)
        bpy.context.view_layer.objects.active = t
        if len(parts) > 1:
            bpy.ops.object.join()
        t.name = t.data.name = f"{level}_{i:02d}"
        fill.append(unwrap(t))
        skirt(t)
        deep.append(t)
        count[level].append(tris(t))
    print(f"[section] {i} {len(built)} parts, {time.time() - clock:.1f} s", flush=True)
for q in bpy.context.selected_objects:
    q.select_set(False)
for o in deep:
    o.select_set(True)
bpy.context.view_layer.objects.active = deep[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "VillageDeep.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
for k, c in count.items():
    print("[deep]", k, c, sum(c))
print("[deep] pictures filled", round(min(fill), 2), round(sum(fill) / len(fill), 2))
