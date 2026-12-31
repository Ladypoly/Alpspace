"""The specials, to look at them before they are in the ride: pictures and short films, with the points of board and prop moved by the shader's own lines (uber_hlsl.py). A neutral figure with the
sizes of the SDK's reference robot, the real board and skis. Light and snow here are Blender's, not the world's.
blender -b --python tools/uber_film.py -- <out folder> film|key <gear> <move> [from to]     then tools/uber_join.py"""
import math, os, random, re, sys
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import uber_moves as M, uber_hlsl as H, uber_props as P
args = sys.argv[sys.argv.index("--") + 1:]; OUT = Path(args[0]); OUT.mkdir(parents=True, exist_ok=True); MODE, GEAR, NUM = args[1], args[2], int(args[3]); SKI = float(GEAR == "skis"); name, move = {**M.MOVES, **M.SLED}[NUM]; SLED = NUM > 8
MODELS = Path(os.environ.get("RIDE") or HERE.parent / "Assets/Alpspace/Ride")
spin, flip, roll, seconds = [float(k) for k in re.search(rf'name: "{name}", way: "\w+", spin: (-?\d+), flip: (-?\d+), roll: (-?\d+), seconds: ([\d.]+)', (HERE.parent / "page/src/tricks.ts").read_text(encoding="utf-8")).groups()]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; U = Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))); at = lambda v: U @ Vector(v)  # Unity's axes to Blender's
def flat(q): return U @ Quaternion((q[3], q[0], q[1], q[2])).to_matrix() @ U

def paint(name, rgb=None, rough=.75, image=None, points=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    if rgb: b.inputs["Base Color"].default_value = (*rgb, 1)
    if image: n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(str(image)); t.links.new(n.outputs[0], b.inputs["Base Color"])
    if points: n = t.nodes.new("ShaderNodeAttribute"); n.attribute_name = "Col"; t.links.new(n.outputs["Color"], b.inputs["Base Color"])
    return m
C = dict(coat=paint("coat", (.55, .13, .02)), arm=paint("arm", (.68, .20, .03)), pants=paint("pants", (.02, .06, .16)), boot=paint("boot", (.015, .017, .022)), hand=paint("hand", (.80, .58, .05)), helmet=paint("helmet", (.80, .83, .88), .3), glass=paint("glass", (.01, .10, .20), .15), skin=paint("skin", (.62, .33, .20)), snow=paint("snow", (.80, .86, .95), .9), fir=paint("fir", (.02, .07, .05)), pole=paint("pole", (.55, .04, .03)))
gearm, prop = paint("gear", image=MODELS / "Gear.png", rough=.4), paint("prop", points=True, rough=.7)
if SLED: gearm = paint("sled", image=MODELS / "Sled.png", rough=.5)
bpy.ops.import_scene.fbx(filepath=str(MODELS / ("Sled.fbx" if SLED else "Gear.fbx"))); src = bpy.data.objects["SledRide" if SLED else "Board_Free" if GEAR == "board" else "Skis_Free"]; gear = src.data.copy(); gear.transform(Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1))).to_4x4()); gear.flip_normals(); gear.materials.clear(); gear.materials.append(gearm)
REST = np.array([v.co[:] for v in gear.vertices])  # now in Unity's own axes
if SLED: np.save(HERE.parents[1] / "sled.npy", REST); spin = flip = 0.  # the sled turns in the shader, under those who sit on it
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
PM = P.MESHES[NUM]() if NUM in P.MESHES else None

def thing(mesh, mat, where=Vector(), way=Matrix.Identity(3)):
    o = bpy.data.objects.new("o", mesh); S.collection.objects.link(o); o.matrix_world = Matrix.Translation(where) @ way.to_4x4()
    if mat: mesh.materials.clear(); mesh.materials.append(mat)
    return o
def limb(p, q, a, b, mat):
    d = q - p; bm = bmesh.new(); long = max(d.length, 1e-4); rows = [(-a * math.cos(math.pi / 2 * i / 5), a * math.sin(math.pi / 2 * i / 5)) for i in range(6)] + [(long + b * math.sin(math.pi / 2 * i / 5), b * math.cos(math.pi / 2 * i / 5)) for i in range(6)]
    rings = [[bm.verts.new((r * math.cos(k * math.pi / 8), r * math.sin(k * math.pi / 8), z)) for k in range(16)] for z, r in rows]
    for u, v in zip(rings, rings[1:]):
        for k in range(16): bm.faces.new((u[k], u[(k + 1) % 16], v[(k + 1) % 16], v[k])).smooth = True
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); m = bpy.data.meshes.new("limb"); bm.to_mesh(m); bm.free(); return thing(m, mat, p, d.to_track_quat("Z", "Y").to_matrix())
def ball(size, mat, where, way):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1, matrix=Matrix.Diagonal((*size, 1)))
    for f in bm.faces: f.smooth = True
    m = bpy.data.meshes.new("ball"); bm.to_mesh(m); bm.free(); return thing(m, mat, where, way)
def shaped(points):  # from the deck's space to the hips', in Blender's axes
    q = points - (0, M.DECK, 0); return q[:, [0, 2, 1]]

COATS = [(C['coat'], C['arm']), (paint('coat2', (.03, .22, .24)), paint('arm2', (.05, .30, .32))), (paint('coat3', (.34, .04, .20)), paint('arm3', (.45, .07, .27)))] if SLED else [(C['coat'], C['arm'])]
def rider(s, whole, where, own=False, vr=False, wind=0.):
    down = tuple(U @ (whole.transposed() @ Vector((0, 0, -1)))); room = max(.05, where.z - M.DECK); ground_ = dict(down=down, room=1. if NUM == 4 else room)
    W = whole.to_4x4(); W.translation = where; made = []
    b = gear.copy(); b.vertices.foreach_set("co", shaped(H.board(REST, NUM, s, float(own), SKI, wind, **ground_)).ravel()); b.flip_normals(); b.update(); made.append(thing(b, None))
    if PM:
        p, t, c, a, b1, c1, n1 = PM; m = bpy.data.meshes.new("prop"); m.from_pydata(shaped(H.prop(p, a, b1, c1, NUM, s, float(own), SKI, wind, **ground_)).tolist(), [], t[:, ::-1].tolist()); k = m.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); k.data.foreach_set("color", np.c_[c[:, :3], np.ones(len(c))].ravel()); m.polygons.foreach_set("use_smooth", [True] * len(t)); m.normals_split_custom_set_from_vertices(H.shine(p, n1, a, b1, c1, NUM, s, float(own), SKI, wind, **ground_)[:, [0, 2, 1]].tolist()); made.append(thing(m, prop)); made[-1].visible_shadow = not own  # the ride has no shadow on itself
    for place in range(3 if SLED else 1): made += person(move(place if SLED else GEAR, s), place, own and place == 0, vr)
    for o in made: o.matrix_world = W @ o.matrix_world
    return made
def person(f, place, own, vr):
    f = M.headset(f) if vr else f; j = M.figure(f); P_ = lambda v: at(v); made = []; coat, arm = COATS[place]
    up, right, ahead = P_(j["up"]), P_(j["right"]), P_(j["ahead"]); body = Matrix((right, ahead, up)).transposed(); hips, neck = P_(j["hips"]), P_(j["neck"]); made += [limb(hips + up * .02, neck - up * .16, .125, .15, coat)]
    if not own: head = P_(j["head"]); made += [limb(neck - up * .1, head, .06, .05, C["skin"]), ball((.115, .13, .14), C["helmet"], head + up * .02, body), ball((.095, .05, .05), C["glass"], head + ahead * .10 + up * .02, body), ball((.05, .03, .02), C["skin"], head + ahead * .105 - up * .065, body)]
    for i, _ in M.SIDES:
        q = j[i]; ankle, toes = P_(q["ankle"]), flat(q["toes"]); made += [limb(P_(q["hip"]), P_(q["knee"]), .092, .066, C["pants"]), limb(P_(q["knee"]), ankle, .066, .055, C["pants"]), ball((.055, .15, .055), C["boot"], ankle + toes @ Vector((0, .05, -.03)), toes), ball((.06, .07, .09), C["boot"], ankle, toes)]
        made += [limb(P_(q["shoulder"]), P_(q["elbow"]), .058, .048, arm), limb(P_(q["elbow"]), P_(q["hand"]), .048, .040, arm), ball((.05, .05, .05), C["hand"], P_(q["hand"]) + (P_(q["hand"]) - P_(q["elbow"])).normalized() * .04, Matrix.Identity(3))]
    if SLED: go = Matrix.Translation(at(f.at)); [setattr(o, 'matrix_world', go @ o.matrix_world) for o in made]
    return made
def clear(made):
    for o in made:
        m = o.data; bpy.data.objects.remove(o)
        if m.users == 0: bpy.data.meshes.remove(m)

# --- light, snow, a kicker, firs that go by ---
S.render.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = 12; S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; g = t.nodes.new("ShaderNodeValToRGB"); k = t.nodes.new("ShaderNodeSeparateXYZ"); c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Generated"], k.inputs[0]); t.links.new(k.outputs["Z"], g.inputs[0]); t.links.new(g.outputs[0], bg.inputs[0]); g.color_ramp.elements[0].color = (.62, .78, .95, 1); g.color_ramp.elements[1].color = (.10, .28, .68, 1); g.color_ramp.elements[1].position = .6; bg.inputs[1].default_value = .62
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); S.collection.objects.link(sun); sun.data.energy = 3.3; sun.data.color = (1, .90, .74); sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(35))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens_unit = "FOV"; cam.data.clip_end = 900
def look(where, to, up=Vector((0, 0, 1))): z = (where - to).normalized(); x = up.cross(z).normalized(); m = Matrix((x, z.cross(x), z)).transposed().to_4x4(); m.translation = where; cam.matrix_world = m
def shot(name, w, h): S.render.resolution_x, S.render.resolution_y = w, h; S.render.filepath = str(OUT / name); bpy.ops.render.render(write_still=True)
def ground(y): return 1.3 * max(0, min(1, (y + 6) / 6)) ** 2 if y < 0 else (0 if y > .02 else 1.3)
def slope():
    bm = bmesh.new(); rnd = random.Random(2); ys = [-40, -20, -10] + [-6 + i * .5 for i in range(13)] + [.021] + [2 + i * 3 for i in range(30)] + [130, 300]; xs = [-300, -80, -30, -14, -9, -6, -3.01, -3, -1.5, 0, 1.5, 3, 3.01, 6, 12, 30, 80]; rows = []
    for y in ys: rows.append([bm.verts.new((x, y, (ground(y) if abs(x) <= 3 else 0) + (.25 * math.sin(x * .3) * math.cos(y * .17) - .2 if abs(x) > 5 else 0) + (max(0, -x - 20) * .45 if x < -20 else 0))) for x in xs])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(xs) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).smooth = abs(xs[i]) > 3.5
    m = bpy.data.meshes.new("slope"); bm.to_mesh(m); bm.free(); thing(m, C["snow"])
    for i in range(26):
        x, y, h = -rnd.uniform(11, 34), rnd.uniform(-30, 60), rnd.uniform(4, 9); base = max(0, -x - 20) * .45 - .3
        for k in range(5):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=h * .24 * (1 - k * .17), radius2=h * (.05 if k < 4 else .004), depth=h * .27, matrix=Matrix.Translation((x, y, base + h * (.20 + k * .165))) @ Matrix.Rotation(k + i, 4, "Z")); m = bpy.data.meshes.new("fir"); bm.to_mesh(m); bm.free(); thing(m, C["fir"])
    for i in range(16): thing_ = limb(Vector((-4.2, -28 + i * 4, -.2)), Vector((-4.2, -28 + i * 4, 1.5)), .03, .03, C["pole"])
turned = lambda s: flat(M.times(M.euler(flip * s, 0, roll * s), M.euler(0, spin * s, 0)))
wind = lambda s: (-spin * s / 360) % 1  # which way the ride goes, as seen from the board
if MODE == "film":  # 48 pictures a second of the ride: every other one is real speed, all of them half
    slope(); FPS, PACE, RUN, OUTRO, PRE = 48, 11., .5, .6, .12; T = seconds + .27; HIGH = min(3.4, 1.71 * T * T); a, b = (int(args[4]), int(args[5])) if len(args) > 5 else (0, 9999)
    for i in range(int((RUN + T + OUTRO) * FPS)):
        if not a <= i < b: continue
        now = i / FPS - RUN; y = now * PACE; f = min(1, max(0, now / T)); h = 1.3 * (1 - f) + 4 * HIGH * f * (1 - f) if 0 < now < T else ground(y) if now <= 0 else 0.; s = min(1, max(0, (now - PRE) / seconds)); where = Vector((0, y, h + M.DECK + .02))
        made = rider(s, turned(s), where, wind=wind(s)); eye = Vector((8.2, y + 2.6, .9 + h * .75)); look(eye, Vector((0, y + (.5 if NUM == 7 else 0), h * .92 + (.95 if NUM != 4 else 1.4)))); cam.data.angle = math.radians({7: 74, 4: 56, 9: 52, 10: 78}.get(NUM, 48)); shot(f"f{NUM}_{GEAR}/{i:04}.png", 960, 540); clear(made)
else:
    slope(); KEY = {1: (.13, .27, .60, .92), 4: (.12, .36, .56, .84), 2: (.12, .34, .65, .91), 3: (.14, .38, .62, .78), 5: (.12, .36, .58, .84), 6: (.14, .30, .52, .84), 7: (.12, .41, .53, .74), 8: (.12, .34, .56, .84), 9: (.13, .34, .52, .72), 10: (.12, .32, .50, .72)}.get(NUM, (.12, .36, .6, .9)); T = seconds + .27; HIGH = 2.6
    for i, s in enumerate(KEY):
        f = (.12 + s * seconds) / T; where = Vector((0, 14, .2 + 4 * HIGH * f * (1 - f) + M.DECK))
        for vr in (False, True):
            made = rider(s, turned(s), where, vr=vr, wind=wind(s)); mid = where + (turned(s) @ Vector((0, 1.7, .1)) if NUM == 7 else Vector((0, 0, .1 if NUM == 1 else .3))); look(mid + Vector((6.9, 4.0 if NUM != 7 else 2.0, .6)), mid); cam.data.angle = math.radians({1: 26, 2: 38, 3: 32, 4: 36, 5: 40, 6: 28, 7: 46, 8: 32, 9: 38, 10: 62}.get(NUM, 34)); shot(f"k{NUM}_{GEAR}_{'vr' if vr else 'side'}{i}.png", 760, 620); clear(made)
        made = rider(s, Matrix.Identity(3), where, True, wind=wind(s)); eye = where + (at(M.add(M.PLACES[0], M.shift(NUM, 0, s))) if SLED else at(M.RIDE[GEAR]["pelvis"])) + Vector((0, .07, .68)); look(eye, eye + Vector((0, 1, -.30))); cam.data.angle = math.radians(95); cam.data.clip_start = .06; shot(f"k{NUM}_{GEAR}_own{i}.png", 760, 620); clear(made); cam.data.clip_start = .1
print("done", NUM, GEAR)
