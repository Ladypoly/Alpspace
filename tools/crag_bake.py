"""Turns the sculpted rock and ice into game pieces: light meshes, one shared atlas with colour, shading and normals.

blender -b --factory-startup -P tools/crag_bake.py [-- --size 4096]
Reads output/crag/*.npz, writes output/crag/pieces.npz (Unity axes) and Assets/Alpspace/Village/Crag.png + CragN.png.
"""
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
IN, OUT = ROOT / "output/crag", ROOT / "Assets/Alpspace/Village"
SIZE = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 4096
T0 = time.time()
say = lambda *a: print("[crag %4.0fs]" % (time.time() - T0), *a, flush=True)
# name: triangles near, triangles far, triangles to touch
PIECES = dict(cliff_a=(860, 250, 150), cliff_b=(800, 240, 150), cliff_c=(560, 170, 110), tower=(760, 220, 130), spire=(680, 200, 120), boulder_a=(150, 44, 40), boulder_b=(150, 44, 40),
              ice_a=(1800, 380, 260), ice_b=(1800, 380, 260), rock_arch=(1500, 400, 260))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def only(*o):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for q in o:
        q.select_set(True)
    bpy.context.view_layer.objects.active = o[-1]


def cut(o, want):
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = min(1, want / len(o.data.polygons)), True
    only(o)
    bpy.ops.object.modifier_apply(modifier="d")


def nodes():
    m = bpy.data.materials.new("Sculpt")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()

    def n(kind, inputs=None, **kw):
        q = N.new("ShaderNode" + kind)
        for k, v in kw.items():
            setattr(q, k, v)
        for k, v in (inputs or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, q.inputs[k])
            else:
                q.inputs[k].default_value = v
        return q

    def math_(op, a, b=0.0, c=0.0):
        return n("Math", {0: a, 1: b, 2: c}, operation=op).outputs[0]

    def mix(f, a, b, blend="MIX"):
        return n("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=blend).outputs[2]

    def step(v, lo, hi):
        return n("MapRange", {0: v, 1: lo, 2: hi}, interpolation_type="SMOOTHSTEP").outputs[0]

    at = lambda k: n("Attribute", attribute_name=k).outputs["Fac"]
    geo = n("NewGeometry")
    pos = n("TexCoord").outputs["Object"]
    sep = n("SeparateXYZ", {0: pos})
    noise = lambda s, d=5, r=.55, v=pos: n("TexNoise", {"Vector": v, "Scale": s, "Detail": d, "Roughness": r}).outputs[0]

    def picture(name, kind, scale, data):
        p = ROOT / f"output/tex/{name}/{name}_1K-JPG_{kind}.jpg"
        im = bpy.data.images.load(str(p))
        im.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return n("TexImage", {"Vector": n("VectorMath", {0: pos, 3: scale}, operation="SCALE").outputs[0]}, image=im, projection="BOX", projection_blend=.25).outputs[0]
    snow, ice = at("snow"), at("ice")
    big, mid, small = noise(.13), noise(.6), noise(3.5)
    # rock: photographed stone, pulled to warm grey and brown beds, dark in the cracks, pale on worn edges
    a = picture("Rock058", "Color", .21, False)
    grey = n("RGBToBW", {0: a}).outputs[0]
    tone = n("ValToRGB", {0: math_("ADD", math_("MULTIPLY", big, .75), math_("MULTIPLY", math_("SINE", math_("ADD", math_("MULTIPLY", sep.outputs[2], 1.5), math_("MULTIPLY", mid, 7.0))), .10))})
    e = tone.color_ramp.elements
    e[0].position, e[0].color = .24, (.13, .125, .125, 1)
    e[1].position, e[1].color = .60, (.40, .315, .235, 1)
    q = e.new(.42)
    q.color = (.25, .222, .20, 1)
    rock = mix(1.0, tone.outputs[0], n("CombineColor", {0: math_("MULTIPLY_ADD", grey, 2.6, .42), 1: math_("MULTIPLY_ADD", grey, 2.6, .42), 2: math_("MULTIPLY_ADD", grey, 2.6, .42)}).outputs[0], "MULTIPLY")
    pt = geo.outputs["Pointiness"]
    rock = mix(step(pt, .49, .40), rock, (.035, .032, .040, 1))
    rock = mix(math_("MULTIPLY", step(pt, .515, .60), .55), rock, (.50, .43, .36, 1))
    up = n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]
    dust = step(math_("ADD", up, math_("MULTIPLY", math_("SUBTRACT", small, .5), .9)), .74, .92)
    # ice: clear dark blue-green inside, white veins, milky ribs
    v1 = n("TexVoronoi", {"Vector": n("VectorMath", {0: pos, 1: n("VectorMath", {0: n("TexNoise", {"Vector": pos, "Scale": .5, "Detail": 4}).outputs[1], 3: 2.4}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0], "Scale": .42}, feature="DISTANCE_TO_EDGE").outputs[0]
    v2 = n("TexVoronoi", {"Vector": n("VectorMath", {0: pos, 1: n("VectorMath", {0: n("TexNoise", {"Vector": pos, "Scale": 1.1, "Detail": 4}).outputs[1], 3: 1.1}, operation="SCALE").outputs[0]}, operation="ADD").outputs[0], "Scale": 1.25}, feature="DISTANCE_TO_EDGE").outputs[0]
    vein = math_("MAXIMUM", math_("MULTIPLY", step(v1, .035, .0), .85), math_("MULTIPLY", step(v2, .03, .0), .45))
    streak = n("TexNoise", {"Vector": n("Mapping", {0: pos, 3: (1.5, 1.5, .22)}).outputs[0], "Scale": 1.0, "Detail": 6, "Roughness": .6}).outputs[0]
    depth = n("ValToRGB", {0: math_("ADD", math_("MULTIPLY", streak, .8), math_("MULTIPLY", big, .25))})
    e = depth.color_ramp.elements
    e[0].position, e[0].color = .33, (.012, .175, .245, 1)
    e[1].position, e[1].color = .70, (.33, .78, .84, 1)
    q = e.new(.50)
    q.color = (.055, .43, .52, 1)
    frozen = mix(vein, depth.outputs[0], (.74, .93, .96, 1))
    frozen = mix(math_("MULTIPLY", step(pt, .51, .58), .6), frozen, (.66, .92, .96, 1))
    base = mix(ice, rock, frozen)
    cover = math_("MAXIMUM", step(math_("ADD", snow, math_("MULTIPLY", math_("SUBTRACT", small, .5), .55)), .40, .62), math_("MULTIPLY", dust, math_("MULTIPLY_ADD", ice, -.55, .92)))
    lum = math_("MULTIPLY_ADD", noise(1.6), .10, .88)
    white = n("CombineColor", {0: lum, 1: math_("ADD", lum, .015), 2: math_("ADD", lum, .035)}).outputs[0]
    colour = mix(cover, base, white)
    hgt = math_("ADD", math_("MULTIPLY", n("RGBToBW", {0: picture("Rock058", "Displacement", .21, True)}).outputs[0], .30), math_("MULTIPLY", noise(5, 6, .65), .05))
    hgt = mix(ice, hgt, math_("MULTIPLY_ADD", streak, .16, math_("MULTIPLY", vein, -.03)))
    hgt = mix(cover, hgt, math_("MULTIPLY", noise(2.2, 4), .06))
    bump = n("Bump", {"Height": hgt, "Strength": .85, "Distance": 1.0})
    diff = n("BsdfDiffuse", {"Color": colour, "Normal": bump.outputs[0]})
    emit = n("Emission", {0: colour})
    mask = n("Emission", {0: n("CombineColor", {0: math_("MULTIPLY", ice, math_("SUBTRACT", 1.0, cover)), 1: cover, 2: 0.0}).outputs[0]})
    out = n("OutputMaterial")
    return m, lambda what: L.new(dict(colour=emit, mask=mask, shape=diff)[what].outputs[0], out.inputs[0])


def build(name, v, f):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).ravel())
    me.loops.add(len(f) * 3)
    me.loops.foreach_set("vertex_index", f[:, ::-1].ravel())  # Blender is the mirror image of Unity, so faces turn round
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    return me


SCULPT, show = nodes()
his, lows, fars, touch, at_x = [], [], [], [], 0.0
for name, (near, far, hit) in PIECES.items():
    d = np.load(IN / f"{name}.npz")
    v, f, s = d["v"], d["f"], d["snow"]
    wide = np.ptp(v[:, 0])
    off = at_x - v[:, 0].min()
    at_x += wide + 14
    me = build(name + "_hi", v, f)
    for k, val in (("snow", s), ("ice", np.full(len(v), float(name.startswith("ice")), np.float32))):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", val.astype(np.float32))
    me.materials.append(SCULPT)
    hi = bpy.data.objects.new(me.name, me)
    scene.collection.objects.link(hi)
    low = bpy.data.objects.new(name, build(name, d["lv"], d["lf"]))
    scene.collection.objects.link(low)
    tc = low.copy()
    tc.data = low.data.copy()
    tc.name = name + "_touch"
    scene.collection.objects.link(tc)
    cut(tc, hit)
    cut(low, near)
    # the foot below the snow goes. Backs and sides stay: the start line and the bends see behind the cliffs. Only now, for a cut edge never collapses
    lo3, hi3 = v.min(0), v.max(0)
    foot = -1.2 if name.startswith("boulder") else -3.2
    for o in (low, tc):
        b = bmesh.new()
        b.from_mesh(o.data)
        bad = []
        for q in b.faces:
            c = q.calc_center_median()
            if c.z < foot:
                bad.append(q)
        bmesh.ops.delete(b, geom=bad, context="FACES")
        b.to_mesh(o.data)
        b.free()
    low.data.materials.clear()
    for o in (hi, low, tc):
        o.location.x = -off
    his.append(hi)
    lows.append(low)
    touch.append(tc)
    say(name, len(f), "->", len(low.data.polygons), len(tc.data.polygons))
DIRS = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)


def seams(o):
    """Few, large charts: faces are grouped by the way the rock as a whole faces there, and cut only between the groups."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.faces.ensure_lookup_table()
    b.normal_update()
    near = [[(w.index, e.calc_length()) for e in q.edges for w in e.link_faces if w != q] for q in b.faces]
    area = np.array([q.calc_area() for q in b.faces])
    n = np.array([tuple(q.normal) for q in b.faces]) * area[:, None]
    m = n.copy()
    for _ in range(4):
        m = np.array([m[i] + sum((m[j] for j, _ in near[i]), np.zeros(3)) for i in range(len(m))]) * .4
    lab = np.argmax(m @ DIRS.T + n @ DIRS.T * .8, 1)
    for _ in range(40):
        seen, small = -np.ones(len(lab), int), 0
        parts = []
        for i in range(len(lab)):
            if seen[i] >= 0:
                continue
            seen[i] = len(parts)
            stack, part = [i], []
            while stack:
                t = stack.pop()
                part.append(t)
                for j, _ in near[t]:
                    if seen[j] < 0 and lab[j] == lab[t]:
                        seen[j] = len(parts)
                        stack.append(j)
            parts.append(part)
        for part in sorted(parts, key=len):
            if len(part) >= max(7, len(lab) // 60):
                break
            pull = np.zeros(6)
            for i in part:
                for j, l in near[i]:
                    if lab[j] != lab[i]:
                        pull[lab[j]] += l
            if pull.sum() > 0:
                lab[part] = int(np.argmax(pull))
                small += 1
        if not small:
            break
    for e in b.edges:
        f = [q.index for q in e.link_faces]
        e.seam = len(f) != 2 or bool(lab[f[0]] != lab[f[1]])
    b.to_mesh(o.data)
    b.free()
    return len(parts)


for o in lows:
    k = seams(o)
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="CONFORMAL", margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    say(o.name, "charts", k)
only(*lows)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=.0016, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
say("unwrapped")

scene.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for q in p.devices:
    q.use = q.type == "OPTIX"
cy = scene.cycles
cy.device = "GPU"
scene.world = bpy.data.worlds.new("W")
scene.world.light_settings.distance = 5
bm_ = bpy.data.materials.new("Target")
bm_.use_nodes = True
tn = bm_.node_tree.nodes.new("ShaderNodeTexImage")
bm_.node_tree.nodes.active = tn
for o in lows:
    o.data.materials.append(bm_)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))


def bake(kind, what, samples):
    im = bpy.data.images.new(kind + what, SIZE, SIZE, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    tn.image = im
    show(what)
    cy.samples = samples
    for i, (h, l) in enumerate(zip(his, lows)):
        for q in his + lows + touch:
            q.hide_render = q not in (h, l)
        only(h, l)
        kw = dict(normal_space="OBJECT") if kind == "NORMAL" else {}
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=.9, max_ray_distance=2.2, margin=10, use_clear=i == 0, **kw)
    a = np.empty(SIZE * SIZE * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    say("baked", kind, what)
    return a.reshape(SIZE, SIZE, 4)


def save(path, rgba, size):
    k = rgba.shape[0] // size
    if k > 1:
        rgba = rgba.reshape(size, k, size, k, 4).mean((1, 3))
    im = bpy.data.images.new("out", size, size, alpha=True)
    im.colorspace_settings.name, im.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    im.pixels.foreach_set(np.clip(rgba, 0, 1).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()


col = bake("EMIT", "colour", 4)[..., :3]
msk = bake("EMIT", "mask", 4)
ao = bake("AO", "shape", 48)[..., :1]
no = bake("NORMAL", "shape", 4)[..., :3]
s = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055)
save(OUT / "Crag.png", np.concatenate([s, ao], 2), SIZE)
save(OUT / "CragN.png", np.dstack([1 - no[..., 0], no[..., 2], 1 - no[..., 1], msk[..., 0]]), SIZE // 2)
out = {}


def keep(tag, o, uv=True):
    me = o.data
    vi = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    out[tag + "_v"] = np.stack([-co[:, 0], co[:, 2], -co[:, 1]], 1)
    out[tag + "_f"] = vi.reshape(-1, 3)  # winding as in Blender
    if uv:
        q = np.empty(len(vi) * 2)
        me.uv_layers[0].data.foreach_get("uv", q)
        out[tag + "_uv"] = q.reshape(-1, 3, 2)


for (name, (near, far, hit)), l, t in zip(PIECES.items(), lows, touch):
    keep(name, l)
    keep(name + "_touch", t, False)
    cut(l, far)
    keep(name + "_far", l)
    cut(l, far * .45)  # past 260 m
    keep(name + "_dist", l)
np.savez(IN / "pieces.npz", **out)
say("done", {k: len(v) for k, v in out.items() if k.endswith("_f")})
