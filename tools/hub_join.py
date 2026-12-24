"""Joins the hut's snow to the slope's: lights the hut's snow with the slope's own rocks, sun and start gate, and fades from one to the other
towards the front edge. Blender: -b --factory-startup output/village/village.blend --python tools/hub_join.py. Reads the untouched output/hub/HubSummit_src.png."""
from pathlib import Path
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
N = 2048
scene = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=str(ROOT / "Assets/Alpspace/Hub/HubSummit.fbx"))
o = [q for q in bpy.context.selected_objects if q.type == "MESH"][0]
me = o.data


def attr_material(name, emit):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    if emit:
        g, e = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeEmission")
        l.new(g.outputs["Position"], e.inputs[0])
        l.new(e.outputs[0], out.inputs[0])
    else:
        d = n.new("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (.86, .88, .92, 1)
        l.new(d.outputs[0], out.inputs[0])
    t = n.new("ShaderNodeTexImage")
    n.active = t
    return m, t


def bake(kind, emit, samples):
    m, t = attr_material(kind, emit)
    me.materials.clear()
    me.materials.append(m)
    img = bpy.data.images.new(kind, N, N, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    t.image = img
    for q in bpy.context.selected_objects:
        q.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    scene.cycles.samples = samples
    if emit:
        bpy.ops.object.bake(type="EMIT", margin=8)
    else:
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8)
    px = np.empty(N * N * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(N, N, 4)[..., :3].astype(float)


for q in bpy.data.objects:  # only what stands near the start can shade it
    if q.type == "MESH" and q != o and not any(q.name == k + f"_{i:02d}" for k in ("Terrain", "Rocks", "Props", "Trees") for i in range(4)):
        q.hide_render = True
bpy.data.objects["Terrain_00"].hide_render = True  # it lies over the front edge and would shade it black
scene.render.engine = "CYCLES"
where = bake("where", True, 1)
light = bake("light", False, 96)
src = bpy.data.images.load(str(ROOT / "output/hub/HubSummit_src.png"))
src.colorspace_settings.name = "Non-Color"
px = np.empty(src.size[0] * src.size[1] * 4, np.float32)
src.pixels.foreach_get(px)
px = px.reshape(src.size[1], src.size[0], 4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
to = srgb(np.clip(light * .70, 0, 1)) * [1.03, 1.02, 1.0]  # the slope shader warms it a little
z = -where[..., 1]
w = np.clip((z - 9) / 11, 0, 1)
w = (w * w * (3 - 2 * w))[..., None]
# the grooming stripes fade out before the light has fully changed over
old = px[..., :3].astype(float)
# never lighter than either: the gate's shadow runs on over the groomed snow
shade = np.clip(to.mean(-1, keepdims=True) / np.percentile(to[(z > 5) & (z < 21)], 50), .6, 1)
reach = np.clip((z - 2) / 8, 0, 1)[..., None]
out = old * (1 - reach + reach * shade) * (1 - w) + to * w
px[..., :3] = np.clip(out, 0, 1)
im = bpy.data.images.new("out", src.size[0], src.size[1], alpha=True)
im.colorspace_settings.name = "Non-Color"
im.alpha_mode = "CHANNEL_PACKED"
im.pixels.foreach_set(px.ravel())
im.filepath_raw, im.file_format = str(ROOT / "Assets/Alpspace/Hub/HubSummit.png"), "PNG"
im.save()
print("[join] light at the edge", light[(z > 15) & (z < 21)].mean(0).round(3))
