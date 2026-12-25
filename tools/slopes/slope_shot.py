"""Quick look at a built mountain without Unity: blender -b output/<name>/<name>.blend --python tools/slopes/slope_shot.py -- <name> out.jpg "way,z,up,yaw,pitch;..." [width height fov]
way: one of the course's ways, or a number: metres from the centre line. yaw is measured from the way down. Sun and sky only; Bakery's light looks better."""
import importlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]
name, out, shots = A[0], (ROOT / A[1]).resolve(), A[2].split(";")
W, H, FOV = (int(q) for q in (A[3:6] if len(A) > 5 else (960, 600, 90)))
vc = importlib.import_module(name)
D = ROOT / "Assets/Alpspace" / vc.BUILD["folder"]
sc = bpy.context.scene


def mat(key, build):
    m = bpy.data.materials.new("shot_" + key)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = .75
    l.new(b.outputs[0], o.inputs[0])
    build(n, l, b)
    return m


def picture(n, l, path, uv="UVMap"):
    t, u = n.new("ShaderNodeTexImage"), n.new("ShaderNodeUVMap")
    t.image, u.uv_map = bpy.data.images.load(str(path), check_existing=True), uv
    t.image.alpha_mode = "CHANNEL_PACKED"
    l.new(u.outputs[0], t.inputs[0])
    return t


def times(n, l, a, b):
    m = n.new("ShaderNodeMix")
    m.data_type, m.blend_type = "RGBA", "MULTIPLY"
    m.inputs[0].default_value = 1
    l.new(a, m.inputs[6]), l.new(b, m.inputs[7])
    return m.outputs[2]


def props(n, l, b):
    t, c = picture(n, l, ROOT / "Assets/Alpspace" / vc.BUILD.get("trim", "Village/Trim.png")), n.new("ShaderNodeVertexColor")
    t.image.alpha_mode = "CHANNEL_PACKED"
    c.layer_name = "Col"
    m = times(n, l, t.outputs[0], c.outputs[0])
    l.new(m, b.inputs["Base Color"]), l.new(m, b.inputs["Emission Color"]), l.new(t.outputs[1], b.inputs["Emission Strength"])


def basalt(n, l, b):
    c, s, r = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeSeparateColor"), n.new("ShaderNodeMix")
    c.layer_name, r.data_type = "Col", "RGBA"
    r.inputs[6].default_value, r.inputs[7].default_value = (.09, .085, .09, 1), (.16, .46, .64, 1)
    l.new(c.outputs[0], s.inputs[0]), l.new(s.outputs[2], r.inputs[0]), l.new(r.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .4


def lava(n, l, b):
    c, s, r = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeSeparateColor"), n.new("ShaderNodeMix")
    c.layer_name, r.data_type = "Col", "RGBA"
    r.inputs[6].default_value, r.inputs[7].default_value = (1, .2, .03, 1), (.10, .75, 1, 1)
    l.new(c.outputs[0], s.inputs[0]), l.new(s.outputs[2], r.inputs[0]), l.new(r.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 3


def trees(n, l, b):
    t = picture(n, l, ROOT / "Assets/Alpspace/Village/Trees.png")
    l.new(t.outputs[0], b.inputs["Base Color"]), l.new(t.outputs[1], b.inputs["Alpha"])


P, BA, LA, TR = mat("props", props), mat("basalt", basalt), mat("lava", lava), mat("trees", trees)
RO = mat("rock", lambda n, l, b: l.new(picture(n, l, ROOT / "Assets/Alpspace/Village/Crag.png").outputs[0], b.inputs["Base Color"]))
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    k = o.name.split("_")[0]
    if k in ("Solid", "FarRocks", "ForestShadow", "Steam"):
        o.hide_render = True
        continue
    if k == "Terrain":
        m = mat(o.name, lambda n, l, b, f=D / (o.name + ".png"): l.new(picture(n, l, f).outputs[0], b.inputs["Base Color"]))
    else:
        m = dict(Props=P, Basalt=BA, Lava=LA, Trees=TR, Rocks=RO).get(k, P)
    o.data.materials.clear()
    o.data.materials.append(m)
import json
from mathutils import Matrix
C = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
for m in json.loads((D / "movers.json").read_text()) if (D / "movers.json").exists() else []:  # what moves stands where it is halfway
    o = bpy.data.objects.get(m["name"])
    if o:
        R = Matrix.Rotation(math.radians(m["yaw"]), 4, "Y") @ Matrix.Rotation(math.radians(-m.get("pitch", 0)), 4, "Z")
        o.matrix_world = C @ Matrix.Translation(m["at"]) @ R @ Matrix.Translation((m["lo"] * .35 + m["hi"] * .65, 0, 0)) @ C.inverted()
for x, y, z, power, reach, kind in json.loads((D / "lamps.json").read_text()) if (D / "lamps.json").exists() else []:
    q = bpy.data.lights.new("l", "POINT")
    q.energy, q.shadow_soft_size, q.color = power * 90, 2.0, ((.24, .62, 1), (1, .2, .045), (1, .74, .46))[int(kind)]
    o = bpy.data.objects.new("l", q)
    o.location = (-x, -z, y)
    sc.collection.objects.link(o)
sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 32, True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", .9
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.36, .52, .90, 1)
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for dv in pr.devices:
        dv.use = dv.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e:
    print("cpu", e)
cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
cam.data.angle, cam.data.clip_end = math.radians(FOV), 3000
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = "PNG"
cols = 2 if len(shots) > 1 else 1
rows = (len(shots) + cols - 1) // cols
big = np.zeros((rows * H, cols * W, 4), np.float32)
for k, s in enumerate(shots):
    way, z, up, yaw, pitch = s.split(",")
    z, yaw, pitch = float(z), float(yaw), float(pitch)
    f = vc.way(way) if way in vc.WAYS else (lambda q, u=way: float(u))
    at = lambda q: float(vc.centre(q)) + float(f(q))
    x = at(z)
    y = float(vc.S.surface(x, z)) if way in vc.WAYS and "!" not in up else float(vc.rim(x, z))
    a = math.atan2(at(z + 10) - at(z), 10) + math.radians(yaw)
    d = Vector((-math.sin(a) * math.cos(math.radians(pitch)), -math.cos(a) * math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))))
    cam.location = (-x, -z, y + float(up.strip("!")))
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(out.with_suffix(f".{k}.png"))
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath)
    px = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(px)
    r, c = k // cols, k % cols
    big[(rows - 1 - r) * H:(rows - r) * H, c * W:(c + 1) * W] = px.reshape(H, W, 4)
    Path(sc.render.filepath).unlink()
im = bpy.data.images.new("sheet", cols * W, rows * H)
im.pixels.foreach_set(big.ravel())
im.filepath_raw, im.file_format = str(out), "JPEG"
im.save()
print("[shot]", out)
