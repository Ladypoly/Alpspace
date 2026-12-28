"""The snow behind the Village Run's start: the run's own ridge carried back into a hollow with a curved wall, a cornice and rocks on it.
The run once began at the hut's terrace; since the hut moved to First Thaw (tools/hub_bowl.py) this closes its top. The run itself is not rebuilt.
Writes VillageBack.fbx (Back_00: ground to stand on; BackRocks_00) and Back_00.png. Placed by AlpBuild.Place or AlpBuild.Back.
bash tools/hub_run.sh village_back.py"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import village_course as vc
from meshkit import rot_y

OUT = Path(next((q[6:] for q in sys.argv if q.startswith("--out=")), str(ROOT / "Assets/Alpspace/Village"))).resolve()  # --out=<folder>: a draft that is not in Assets yet
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
B = lambda p: np.stack([-np.asarray(p, float)[..., 0], -np.asarray(p, float)[..., 2], np.asarray(p, float)[..., 1]], -1)

# where the run's snow really ends: the built mesh, not the formula
bpy.ops.import_scene.fbx(filepath=str(OUT / "VillageTerrain.fbx"))
t0 = next(o for o in scene.objects if o.name.startswith("Terrain_00"))
W = np.array([t0.matrix_world @ v.co for v in t0.data.vertices])
tree = BVHTree.FromPolygons(W.tolist(), [tuple(p.vertices) for p in t0.data.polygons])
print("run's first piece, blender axes", W.min(0).round(1), W.max(0).round(1))
Z0, WIDE, BACK, STEP = 20.0, 96.0, -62.0, 1.25
xs = np.arange(-WIDE, WIDE + .01, STEP)
def under(x, z):
    h = tree.ray_cast(Vector(B((x, 300.0, z))), Vector((0, 0, -1)), 900)[0]
    return h.z if h else np.nan
E = np.array([under(x, Z0 + .03) for x in xs])
print("edge", [(int(x), round(float(e), 1)) for x, e in zip(xs[::8], E[::8])])
ok = ~np.isnan(E)
E = np.interp(xs, xs[ok], E[ok])


def height(x, z):
    e = np.interp(x, xs, E)
    n = lambda s, k: vc.noise(x, z, s, k)
    # the hollow: flat where the boards wait, then a wall that bends round behind them, highest at the back
    r, turn = np.hypot(x * .92, np.minimum(z - 11, 0) * 1.12), np.arctan2(np.abs(x), np.maximum(11 - z, .01))  # 0 straight behind
    top = 10.5 * (1 - vc.smooth(.75, 1.62, turn)) + 1.2 * n(17, 41)
    crest = 25 + 2.5 * n(23, 42)
    up = np.clip((r - 13.5) / (crest - 13.5), 0, 1)
    wall = top * up ** 2.1 + .5 * np.exp(-((r - crest) / 1.6) ** 2) * (top > 4)
    out = np.clip(r - crest, 0, None)
    hollow = -.62 + wall - out * (.75 + .25 * n(30, 43)) - .006 * out ** 2 + vc.smooth(2, 14, out) * (n(19, 44) * 3 + n(8, 45) * 1.1)
    side = np.clip(np.abs(x) - 20, 0, None)
    ridge = e - .10 * np.clip(Z0 - z, 0, None) * vc.smooth(0, 12, side)
    k = vc.smooth(17.5, -1, z)
    h = ridge * (1 - k) + np.maximum(hollow, ridge * vc.smooth(0, 30, side) + hollow * (1 - vc.smooth(0, 30, side))) * k
    calm = vc.smooth(9, 14, np.hypot(x * .8, z - 11))  # level under the boards
    return h + calm * k * (n(11, 46) * .28 + n(4.5, 47) * .07)


zs = np.concatenate([np.arange(BACK, Z0 - .01, STEP), [Z0, Z0 + .5, Z0 + 1.6]])
X, Z = np.meshgrid(xs, zs)
Y = height(X, Z)
Y[-3], Y[-2], Y[-1] = E, np.array([under(x, Z0 + .5) for x in xs]) - .02, np.array([under(x, Z0 + 1.6) for x in xs]) - .16  # tucked under the run's snow
Y = np.where(np.isnan(Y), np.interp(X, xs, E) - .3, Y)
nx, nz = len(xs), len(zs)
i = np.arange(nx * nz).reshape(nz, nx)
a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
me = bpy.data.meshes.new("Back_00")
me.from_pydata(B(np.stack([X, Y, Z], -1).reshape(-1, 3)).tolist(), [], [tuple(reversed(q)) for q in np.stack([a, d, c, b], 1).tolist()])
ground = bpy.data.objects.new("Back_00", me)
scene.collection.objects.link(ground)


def only(o):
    for q in list(bpy.context.selected_objects):
        q.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


only(ground)
vg = ground.vertex_groups.new(name="cut")  # the seam and the ground under the boards stay as they are
w = np.where(Z > Z0 - .1, 0, np.where((np.abs(X) < 26) & (Z > -16), .35, 1)).ravel()
for lvl in np.unique(w):
    vg.add(np.where(w == lvl)[0].tolist(), float(lvl), "REPLACE")
m = ground.modifiers.new("d", "DECIMATE")
m.ratio, m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = .24, "cut", .05, True
bpy.ops.object.modifier_apply(modifier="d")
me = ground.data
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
co = np.array([v.co for v in me.vertices])
li = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", li)
uv = np.stack([(-co[li, 0] + WIDE) / (2 * WIDE), (-co[li, 1] - BACK) / (Z0 + 1.6 - BACK)], 1) * .98 + .01
for n in ("UVMap", "Light"):
    me.uv_layers.new(name=n).data.foreach_set("uv", uv.astype(np.float32).ravel())
# normals along the seam are the run's own, so the light does not break there
no = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("normal", no)
no = no.reshape(-1, 3)
for k in np.where(-co[:, 1] > Z0 - .1)[0]:
    at = tree.find_nearest(Vector(co[k]))
    if at[1]:
        q = np.array(at[1]) * (1 if at[1][2] > 0 else -1)
        no[k] = (no[k] + q) / np.linalg.norm(no[k] + q)
me.normals_split_custom_set_from_vertices(no.tolist())
mat = bpy.data.materials.new("Snow")
me.materials.append(mat)
print("ground", len(me.polygons), "triangles")

# rocks that break through the wall, from the same sculpted pieces as the run's
P = dict(np.load(ROOT / "output/crag/pieces.npz"))
print({k[:-2]: len(P[k]) for k in P if k.endswith("_f")})
skin = BVHTree.FromObject(ground, bpy.context.evaluated_depsgraph_get())
def top(x, z):
    h = skin.ray_cast(Vector(B((x, 300.0, z))), Vector((0, 0, -1)), 900)[0]
    return h.z if h else -60.0
rng = np.random.default_rng(14)
SPOTS = [("cliff_a", -13.5, -13.5, 20, (.75, .62, .7)), ("cliff_b", 15.5, -10.5, -48, (.7, .60, .7)), ("tower", 2.5, -21.5, 40, (.62, .60, .62)), ("boulder_a", -23, -3.5, 70, 1.9), ("boulder_b", 25.5, 1.5, 200, 1.7),
         ("boulder_b", -5.5, -13.2, 15, 1.0), ("boulder_a", 8.5, -14.6, 140, 1.25), ("boulder_a", 21, -4.8, 310, .9), ("boulder_b", -19.5, 1.2, 120, .8), ("spire", -31, -12, 90, (.6, .5, .6))]
SPOTS = [s for s in SPOTS if s[0] + "_v" in P]
parts, touch = [], []
for name, x, z, yaw, s in SPOTS:
    k, far = np.broadcast_to(np.asarray(s, float), 3), "_far" if name in ("spire",) else ""
    foot = P[name + "_v"] * k @ rot_y(yaw).T
    low = foot[foot[:, 1] < np.ptp(foot[:, 1]) * .06 + foot[:, 1].min()]
    y = min(top(x + q[0], z + q[2]) - q[1] for q in low[:: max(1, len(low) // 60)]) - .12
    y = max(y, top(x, z) - .42 * np.ptp(foot[:, 1]))
    put = lambda v: v * k @ rot_y(yaw).T + [x, y, z]
    parts.append((put(P[name + far + "_v"]), P[name + far + "_f"], P[name + far + "_uv"], math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), rng.uniform(0, 1)))
v, F, n = np.concatenate([p[0] for p in parts]), [], 0
for p in parts:
    F.append(p[1] + n)
    n += len(p[0])
F = np.concatenate(F)
rm = bpy.data.meshes.new("BackRocks_00")
rm.from_pydata(B(v).tolist(), [], [tuple(q) for q in F.tolist()])
rocks = bpy.data.objects.new("BackRocks_00", rm)
scene.collection.objects.link(rocks)
rm.polygons.foreach_set("use_smooth", [True] * len(rm.polygons))
own = np.concatenate([p[2].reshape(-1, 2) for p in parts]).astype(np.float32)
rm.uv_layers.new(name="UVMap").data.foreach_set("uv", own.ravel())
light = rm.uv_layers.new(name="Light")
light.data.foreach_set("uv", own.ravel())
rm.uv_layers.new(name="Turn").data.foreach_set("uv", np.concatenate([np.tile([p[3], p[4]], len(p[1]) * 3) for p in parts]).astype(np.float32))
col = np.ones((len(v), 4))
col[:, 1] = np.clip(1 - (v[:, 1] - np.array([top(q[0], q[2]) for q in v])) / .9, 0, 1)
col[:, 2] = np.concatenate([np.full(len(p[0]), p[5]) for p in parts])
ca = rm.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
ca.data.foreach_set("color", col[F.ravel()].astype(np.float32).ravel())
rm.color_attributes.active_color = ca
rm.materials.append(bpy.data.materials.new("Rock"))
rm.uv_layers.active = rm.uv_layers["Light"]
only(rocks)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.003, correct_aspect=False, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
rm.uv_layers.active = rm.uv_layers["UVMap"]
print("rocks", len(rm.polygons), "triangles")

# colour: white, no ice (alpha 0)
S = 64
im = bpy.data.images.new("out", S, S, alpha=True)
im.colorspace_settings.name, im.alpha_mode = "Non-Color", "CHANNEL_PACKED"
im.pixels.foreach_set(np.tile(np.array([1, 1, 1, 0], np.float32), S * S))
im.filepath_raw, im.file_format = str(OUT / "Back_00.png"), "PNG"
im.save()
bpy.data.objects.remove(t0)
for o in scene.objects:
    o.select_set(o in (ground, rocks))
bpy.context.view_layer.objects.active = ground
bpy.ops.export_scene.fbx(filepath=str(OUT / "VillageBack.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")

# a look at it from the boards, over the shoulder, and from down the run
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light, scene.display.shading.show_cavity = "STUDIO", True
scene.render.resolution_x, scene.render.resolution_y = 960, 540
bpy.ops.import_scene.fbx(filepath=str(OUT / "VillageTerrain.fbx"))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.angle, cam.data.clip_end = math.radians(80), 3000
for n, eye, to in (("a", (0, 1.2, 14), (0, 4, -10)), ("b", (45, 30, 60), (0, 0, 0)), ("c", (-6, 1.2, 30), (4, 2, 0)), ("d", (0, 60, -70), (0, 0, 10))):
    cam.location = Vector(B(eye))
    cam.rotation_euler = (Vector(B(to)) - Vector(B(eye))).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(ROOT / f"output/hutmove/back_{n}.png")
    bpy.ops.render.render(write_still=True)
