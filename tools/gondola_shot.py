"""Pictures of the cable car straight from Blender. blender -b output/gondola/gondola.blend --python tools/gondola_shot.py -- <prefix> <view> [view ...] [size=960x640] [samples=48]"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Assets", "Alpspace", "Cabin")
args = sys.argv[sys.argv.index("--") + 1:]
opt = dict(a.split("=") for a in args if "=" in a)
args = [a for a in args if "=" not in a]
VIEWS = {  # eye, look at, angle, inside, doors open
    "front": ((4.2, 1.7, 5.4), (0, 1.35, 0), 52, 0, 0), "side": ((6.4, 1.6, .2), (0, 1.75, 0), 50, 0, 0), "door": ((1.5, 1.75, -7.6), (-.35, 1.45, -2), 56, 0, 1), "shut": ((-2.4, 1.7, -6.6), (0, 1.35, -2), 52, 0, 0),
    "sign": ((-.4, 1.7, -6.4), (-1.6, 1.55, -3), 52, 0, 0), "roof": ((5, 5.2, 4.6), (0, 2.8, 0), 44, 0, 0), "close": ((2.75, 1.35, 1.6), (1.6, 1.15, .4), 58, 0, 0), "corner": ((2.6, 1.6, 3.6), (1.2, .9, 2.0), 50, 0, 0),
    "ahead": ((0, 1.62, -1.35), (0, 1.35, 3), 88, 1, 0), "back": ((0, 1.62, 1.35), (0, 1.15, -3), 88, 1, 0), "bench": ((.15, 1.35, .75), (1.4, .45, -.35), 66, 1, 0), "seat": ((-.35, 1.3, -.6), (-1.35, .5, .55), 62, 1, 0), "up": ((0, 1.6, -.6), (.5, 2.5, 1.0), 74, 1, 0), "in": ((.25, 1.65, -3.6), (0, 1.25, 1), 60, 0, 1), "mast": ((6.6, 1.7, -8.4), (0, 2.3, 0), 58, 3, 1), "rope": ((-7.5, 3.2, 7.5), (0, 2.9, 0), 60, 3, 0), "head": ((2.6, 3.7, -3.4), (0, 4.6, 0), 50, 3, 0), "far": ((9, 1.7, 9), (0, 1.6, 0), 34, 2, 0)}
sc, D = bpy.context.scene, bpy.data


def material(name, seenboth=False):
    m = D.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    a, s = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage")
    a.image = D.images.load(os.path.join(OUT, "Cabin.png"), check_existing=True)
    s.image = D.images.load(os.path.join(OUT, "CabinSurface.png"), check_existing=True)
    s.image.colorspace_settings.name, s.image.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    vc = n.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    k = n.new("ShaderNodeVectorMath")
    k.operation = "MULTIPLY"
    k2 = n.new("ShaderNodeVectorMath")
    k2.operation, k2.inputs[1].default_value = "MULTIPLY", (1.35,) * 3
    l.new(a.outputs[0], k.inputs[0]); l.new(vc.outputs[0], k.inputs[1]); l.new(k.outputs[0], k2.inputs[0])
    p = n["Principled BSDF"]
    l.new(k2.outputs[0], p.inputs["Base Color"])
    sep, com, nm = n.new("ShaderNodeSeparateColor"), n.new("ShaderNodeCombineColor"), n.new("ShaderNodeNormalMap")
    l.new(s.outputs[0], sep.inputs[0])
    l.new(s.outputs[1], com.inputs[0]); l.new(sep.outputs[1], com.inputs[1])
    com.inputs[2].default_value = .98
    nm.uv_map = "UVMap"
    l.new(com.outputs[0], nm.inputs[1]); l.new(nm.outputs[0], p.inputs["Normal"])
    l.new(sep.outputs[0], p.inputs["Roughness"]); l.new(sep.outputs[2], p.inputs["Metallic"])
    uv, xyz, gt = n.new("ShaderNodeUVMap"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMath")
    uv.uv_map = "UVMap"
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 1 - 24 / 2048
    l.new(uv.outputs[0], xyz.inputs[0]); l.new(xyz.outputs[1], gt.inputs[0])
    st = n.new("ShaderNodeMath")
    st.operation, st.inputs[1].default_value = "MULTIPLY", 2.2
    l.new(gt.outputs[0], st.inputs[0]); l.new(st.outputs[0], p.inputs["Emission Strength"]); l.new(k2.outputs[0], p.inputs["Emission Color"])
    g_, t_, x_ = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    l.new(g_.outputs["Backfacing"], x_.inputs[0]); l.new(p.outputs[0], x_.inputs[1]); l.new(t_.outputs[0], x_.inputs[2]); l.new(x_.outputs[0], n["Material Output"].inputs[0])
    return m


mat = material("sheet")
for o in D.objects:
    if o.type == "MESH" and (o.name.startswith("Gondola") or o.name == "Cabin_Room"):
        o.data.materials.clear()
        o.data.materials.append(mat)
sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"
pr.get_devices()
for dv in pr.devices:
    dv.use = dv.type == "OPTIX"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", int(opt.get("samples", 48)), True
sc.view_settings.view_transform = "Standard"
w = D.worlds.new("w")
sc.world = w
w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links
co, sx, rp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
l.new(co.outputs[0], sx.inputs[0]); l.new(sx.outputs[2], rp.inputs[0])
e = rp.color_ramp.elements
e[0].position, e[0].color = .0, (.62, .76, .93, 1)
e[1].position, e[1].color = .75, (.06, .19, .56, 1)
q = e.new(.25); q.color = (.215, .455, .84, 1)
bg = n["Background"]
l.new(rp.outputs[0], bg.inputs[0])
su = D.objects.new("sun", D.lights.new("sun", "SUN"))
su.data.energy, su.data.angle, su.data.color = 3.4, .02, (1, .9, .75)
sc.collection.objects.link(su)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.42))
ground = bpy.context.object
gm = D.materials.new("snow")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.82, .86, .93, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
ground.data.materials.append(gm)
lamps = []
for x, y, z, p, r in [(0, 2.36, -.75, 14, .12), (0, 2.36, .75, 14, .12)] + [(sx_ * 1.34, 1.86, zz, 3, .05) for sx_ in (-1, 1) for zz in (-.567, .567)] + [(sx_ * 1.06, .22, .12, 1.2, .05) for sx_ in (-1, 1)]:
    o = D.objects.new("l", D.lights.new("l", "POINT"))
    o.data.energy, o.data.color, o.data.shadow_soft_size = p, (1, .66, .36), r
    o.location = (-x, -z, y)
    sc.collection.objects.link(o)
    lamps.append(o)
cam = D.objects.new("c", D.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens_unit, cam.data.clip_start = "FOV", .03
sc.render.resolution_x, sc.render.resolution_y = map(int, opt.get("size", "960x640").split("x"))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
U = lambda p: Vector((-p[0], -p[2], p[1]))
for v in args[1:]:
    eye, look, fov, inside, opened = VIEWS[v]
    for o in D.objects:
        if o.type == "MESH" and o != ground:
            o.hide_render = (o.name == "Gondola_Mast" and inside != 3) or not ((o.name.startswith("Gondola") and o.name not in ("Gondola_Far", "Gondola_Mist")) or o.name == "Cabin_Room") if inside != 2 else o.name not in ("Gondola_Far", "Gondola_Stand")
    D.objects["Gondola_Door"].location.x, D.objects["Gondola_DoorL"].location.x = (-.86, .86) if opened else (0, 0)
    ground.hide_render = inside == 1
    bg.inputs[1].default_value = .95 if inside == 1 else .62
    if inside == 1:  # in the storm: pale light from everywhere, no sun
        su.hide_render = True
        rp.color_ramp.elements[0].color = (.62, .72, .86, 1)
    else:
        su.hide_render = False
    su.rotation_euler = Vector((.6219, -.5015, .6019)).to_track_quat("Z", "Y").to_euler()
    cam.data.angle = math.radians(fov)
    cam.location = U(eye)
    cam.rotation_euler = (U(look) - U(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.exposure = .35 if inside == 1 else 0
    sc.render.filepath = os.path.join(ROOT, "output", "gondola", f"{args[0]}_{v}.jpg")
    bpy.ops.render.render(write_still=True)
    print("shot", v, flush=True)
