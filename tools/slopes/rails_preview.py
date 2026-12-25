"""Pictures of the finished .blend without Unity, to judge shapes: blender -b output/runaway_express/runaway_express.blend --python tools/slopes/rails_preview.py -- <list in output/rails without .json> <folder> [names...]
Light is Eevee's, not the game's; trains stand where they are at the picture's time."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import rails_train as rt

A = sys.argv[sys.argv.index("--") + 1:]
OUT, D = ROOT / "output/rails" / A[1], ROOT / "Assets/Alpspace/Rails"
OUT.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
U = lambda p: Vector((-p[0], -p[2], p[1]))


def mat(name, tex=None, col=None, tint=(1, 1, 1), rough=.8, how="mul"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"] if "Principled BSDF" in n else next(q for q in n if q.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = rough
    out = None
    if tex:
        im = n.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(str(tex), check_existing=True)
        im.image.alpha_mode = "CHANNEL_PACKED"
        uv = n.new("ShaderNodeUVMap")
        uv.uv_map = "UVMap"
        l.new(uv.outputs[0], im.inputs[0])
        out = im.outputs[0]
        if how == "mul":
            l.new(im.outputs[0], p.inputs["Emission Color"]), l.new(im.outputs[1], p.inputs["Emission Strength"])
    if col:
        vc = n.new("ShaderNodeVertexColor")
        vc.layer_name = col
        if how == "stone":
            s = n.new("ShaderNodeSeparateColor")
            l.new(vc.outputs[0], s.inputs[0])
            r = n.new("ShaderNodeValToRGB")
            r.color_ramp.interpolation = "CONSTANT"
            r.color_ramp.elements[0].color = (.16, .145, .15, 1)
            r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .4, (.88, .89, .93, 1)
            l.new(s.outputs[2], r.inputs[0])
            out = r.outputs[0]
        else:
            x = n.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs[0].default_value = 1
            l.new(out, x.inputs[6]), l.new(vc.outputs[0], x.inputs[7])
            out = x.outputs[2]
    if out:
        l.new(out, p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*tint, 1)
    return m


M = dict(Props=mat("P", D / "Trim.png", "Col"), Stock=mat("S", D / "Train.png", "Col", rough=.5), Rocks=mat("R", tint=(.30, .27, .27)), Basalt=mat("B", col="Col", how="stone"), Trees=mat("T", tint=(.05, .08, .05)))
for o in list(bpy.data.objects):
    k = o.name.split("_")[0]
    if k in M:
        o.data.materials.clear(), o.data.materials.append(M[k])
    elif k == "Terrain":
        o.data.materials.clear(), o.data.materials.append(mat(o.name, D / f"{o.name}.png", how="plain"))
    elif o.type == "MESH":
        o.hide_render = True
    if o.type == "LIGHT":
        bpy.data.objects.remove(o)
rolling = []
for t in json.loads((D / "trains.json").read_text()):
    g = rt.express() if t["kind"] == "express" else rt.freight()
    V = np.array(g.v)
    o = rt.mesh(bpy, t["name"], g, M["Stock"])
    rolling.append((t, o))
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.angle, sun.color = 5.5, .012, (1, .66, .36)
so = bpy.data.objects.new("Sun", sun)
so.rotation_euler = U((.4305, -.3003, -.8510)).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(so)
w = sc.world or bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.42, .50, .85, 1), .75
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in type(sc.render).bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 800, 100
sc.render.image_settings.file_format = "JPEG"
sc.view_settings.view_transform = "Standard"
sc.eevee.taa_render_samples = 16
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 3000
cam.data.sensor_fit = "VERTICAL"
for s in json.loads((ROOT / f"output/rails/{A[0]}.json").read_text())["shots"]:
    if len(A) > 2 and not any(q in s["name"] for q in A[2:]):
        continue
    for t, o in rolling:
        h = t["lo"] + (s["t"] / t["period"] + t["phase"]) % 1 * t["travel"]
        y, p = math.radians(t["yaw"]), math.radians(t["pitch"])
        f = np.array([math.cos(y) * math.cos(p), -math.sin(p), -math.sin(y) * math.cos(p)])
        c = np.array(t["at"]) + f * h
        up = np.array([math.cos(y) * math.sin(p), math.cos(p), -math.sin(y) * math.sin(p)])
        r = np.array([math.sin(y), 0, math.cos(y)])
        # local x, y, z of the train are -x, -z, y of its Blender mesh
        o.matrix_world = Matrix.Translation(U(c)) @ Matrix(((-U(f)), (-U(r)), U(up))).transposed().to_4x4()
        o.hide_render = not (t["lo"] < h < t["hi"] + t["long"])
    y, p = math.radians(s["yaw"]), math.radians(s["pitch"])
    d = (math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))
    cam.location = U(s["p"])
    cam.rotation_euler = U(d).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle_y = math.radians(s["fov"])
    sc.render.filepath = str(OUT / f"{s['name']}.jpg")
    bpy.ops.render.render(write_still=True)
