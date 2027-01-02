"""The spectators' seat: a four-place lift chair under a balloon, the manul. Modelled, baked into one sheet, written out for the game, and pictured.
bash tools/hub_run.sh watch/chair.py [build|bake|shots ...]   Blender axes: x across, y ahead, z up, the floor at 0. Unity: (x, z, y)."""
import sys; ARGS = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:1] + ["--", "none"]
exec(open("R:/UNITY/Altspace/Alpspace/tools/watch/looks.py", encoding="utf-8").read().split("LOOKS = dict")[0])
sys.path.insert(0, R + "tools/watch"); import json, struct; import numpy as np; from catshape import *
W = "E:/ClaudeWork/alpspace_watch/"; GAME = R + "Assets/Alpspace/Watch/"; SHEET = 2048
ITEMS = []
def put(p, m, small=None, wave=(0, 0, 0), dup=0, dens=1., ang=40, pic=None):
    """small: where each corner is with the cat breathed out; wave: how much it stirs (cloth, ears and tail, bell); dup: a copy of the part before it, with the same place on the sheet"""
    ITEMS.append(dict(p=p, m=m, small=small or p.v, wave=wave if callable(wave) else (lambda q, w=wave: w), dup=dup, dens=dens, ang=ang, pic=pic)); return p
def twin(p, m, **k): # right, and the same mirrored to the left
    sm = k.pop("small", None); put(p, m, small=sm, **k); k["dup"] = 1; q = p.copy().x(Matrix.Scale(-1, 4, (1, 0, 0))); put(q, m, small=[Vector((-v.x, v.y, v.z)) for v in sm] if sm else None, **k)
def again(p, m, by, **k): # the same once more, moved
    put(p, m, **k); put(p.copy().mv(*by), m, dup=1, **k)
def grid(f, nu, nv, src, closed=False, flip=False):
    P = Part([Vector(f(i / nu, j / nv)) for i in range(nu + 1) for j in range(nv + 1)]); I = lambda i, j: i * (nv + 1) + j; P.src = []
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q; P.f.append([I(*a) for a in q]); P.src.append([src(a / nu, b / nv) for a, b in q]); P.uv.append([src(a / nu, b / nv) for a, b in q])
    return P
def pt(f, *a): return Vector([float(x) for x in f(*a)])
def cat():
    nu, nv = 24, 20; rows = [0, .03, .065, .11, .165, .225, .285, .345, .405, .46, .515, .565, .615, .665, .715, .77, .825, .88, .93, .97, 1]; row = lambda t: rows[round(t * nv)]
    wob = lambda q: (min(1, max(0, (q.z - 2.1) / 1.2)), 0, 0)
    P = grid(lambda u, t: pt(body, u * np.pi, row(t)), nu, nv, lambda u, t: (u, row(t)), flip=True); S = [pt(flat, i / nu * np.pi, row(j / nv)) for i in range(nu + 1) for j in range(nv + 1)]; twin(P, "coat", small=S, wave=wob, pic=(4.4, 3.5), ang=180)
    # ears: two sheets of cloth, stuffed, sewn on at the foot
    def place(small):
        if small: z = Vector((.96, -.06, -.02)).normalized(); o = Vector((.66, .16, 2.150)); k = .46; y = Vector((.05, .30, 1)); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); return Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(k, 4)
        else: z = Vector((.60, -.06, .80)).normalized(); o = Vector((1.0, .20, 4.12)); k = 1.12
        y = Vector((.10, 1, .0)); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); return Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(k, 4)
    def ear(u, r, s): t = math.pi * u; p = Vector((.32 * r * math.cos(t), 0, .44 * r * math.sin(t))); d = max(0, 1 - r * r) ** .5; p.y = (.055 - .065 * d ** 2 if s > 0 else -.13 * d); return p
    def earsrc(s): return lambda u, r: ((u if s > 0 else 1 + u) * .5, r)
    for s in (1, -1):
        E = grid(lambda u, r: ear(u, r, s), 12, 4 if s > 0 else 3, earsrc(s), flip=s > 0); big, sm = place(False), place(True); q = E.copy(); q.v = [big @ v for v in E.v]; lay = Matrix.Diagonal((1, .45, 1, 1)); twin(q, "ear", small=[sm @ (lay @ v) for v in E.v], wave=lambda v: (1, max(0, min(1, (v.z - 4.15) / .35)), 0), pic=(.7, .5), ang=180)
    # the tail lies round its side, as when it sits
    def tl(sm):
        pa, ra = tail(sm); n = 16; c = [Vector(p) for p in spline(pa, np.linspace(0, 1, n + 1))]; rr = np.interp(np.linspace(0, 1, n + 1) ** .9, np.linspace(0, 1, len(ra)), ra); rr[-2:] = rr[-3] * .74, rr[-3] * .18; out = []
        for i in range(n + 1):
            d = (c[min(i + 1, n)] - c[max(i - 1, 0)]).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d); out += [c[i] + (s * math.cos(t) + u * math.sin(t) * (.8 if sm else 1)) * rr[i] for t in [2 * math.pi * k / 9 for k in range(10)]]
        return out
    T = grid(lambda u, w: (0, 0, 0), 16, 9, lambda u, w: (u, w)); T.v = tl(False); ids = {id(v): i // 10 / 16 for i, v in enumerate(T.v)}; put(T, "tail", small=tl(True), wave=lambda v: (.6, max(0, (v.y + .9) / 1.6) ** 1.5 if v.x > .9 else 0, 0), pic=(2.9, 1.0), ang=180)
    # two paws over the front of the ring
    def pw(u, w, sm): a = 2 * math.pi * u; b = math.pi * (w - .5); r = math.cos(b); return Vector((.245 + .125 * r * math.sin(a) * (1.05), .47 + .165 * r * -math.cos(a) * (-1), 2.035 + (.085 if sm else .115) * math.sin(b) - .03 * max(0, r * math.cos(a))))
    Q = grid(lambda u, w: pw(u, w, False), 10, 5, lambda u, w: ((u + .5) % 1 if 0 < u < 1 else (.5 if u == 0 else .5), w)); 
    Q.src = [[(.5 + i / 10 + (k in (1, 2)) / 10 - (1 if i >= 5 else 0), (j + (k in (2, 3))) / 5) for k in range(4)] for i in range(10) for j in range(5)]; twin(Q, "paw", small=[pw(i / 10, j / 5, True) for i in range(11) for j in range(6)], wave=(.15, 0, 0), pic=(.6, .35), ang=180)
    # inside the mouth: cloth with the burner's light on it
    N = lathe([(0, 2.50), (.34, 2.34), (.415, 1.95)], 24.0); N.f = [f[::-1] for f in N.f]; N.uv = [u[::-1] for u in N.uv]; put(N, "inside", small=[Vector((v.x, v.y, 1.95 + (v.z - 1.95) * .25)) for v in N.v], ang=180, dens=.5)
    # the steel ring, the lacing that holds the hem to it, and the burner that makes the cat breathe
    ring = [Vector((.45 * math.sin(t), .45 * math.cos(t), RING - .022)) for t in [2 * math.pi * k / 24 for k in range(24)]]; put(tube(ring, .017, 5, closed=True), "iron")
    lace = []
    for k in range(42): t = 2 * math.pi * k / 42; q = k % 3; r, z = ((.474, 1.875), (.474, 1.972), (.425, 1.93))[q]; lace.append(Vector((r * math.sin(t), r * math.cos(t), z)))
    put(tube(lace, .0075, 3, closed=True), "rope")
    put(lathe([(0, 0), (.075, .0), (.085, .02), (.085, .075), (.055, .10), (.030, .105)], 14).mv(0, 0, 1.90), "brass"); put(lathe([(.062, 0), (.066, .030), (.0, .035)], 12).mv(0, 0, 1.995), "lamp")
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; (put if k == 0 else lambda p, m: put(p, m, dup=1))(tube([(0, 0, 1.915), (0, .25, 1.90), (0, .45, RING - .022)], .013, 5, caps=(False, False)).rot("Z", math.degrees(a)), "iron")
    # eight ropes, knotted round the ring, sewn to the patches
    vs = np.linspace(0, 1, 2000); vk = float(vs[np.abs(body(np.full(2000, np.pi / 8), vs)[:, 2] - 2.665).argmin()])
    for k in range(4):
        a = (k + .5) * math.pi / 4; lo = Vector((.452 * math.sin(a), .452 * math.cos(a), RING - .02)); b1 = pt(body, a, vk); b2 = pt(flat, a, vk); out = Vector((math.sin(a), math.cos(a), -.5)).normalized()
        big = [lo.lerp(b1, t) + out * (.10 * math.sin(math.pi * t) + .010 * t) for t in (0, .2, .4, .6, .8, 1)] + [b1 + out * .004 + Vector((0, 0, .03))]; small = [lo.lerp(b2, t) + Vector((0, 0, -.045 * math.sin(math.pi * t) - .014 * t)) for t in (0, .2, .4, .6, .8, 1)] + [b2 + out * .01]
        A, B = tube(big, .0095, 4, caps=(False, False)), tube(small, .0095, 4, caps=(False, False)); twin(A, "rope", small=B.v, dup=0 if k == 0 else 1, wave=lambda v, l=lo: (min(1, (v - l).length / 1.0), 0, 0))
        d = Vector((math.cos(a), -math.sin(a), 0)); knot = [lo + Vector((math.sin(a) * .026 * math.cos(t), math.cos(a) * .026 * math.cos(t), .026 * math.sin(t))) + d * (.012 * (t / 3.14159 - 1.5)) for t in [math.pi * j / 2.5 for j in range(8)]]; twin(tube(knot, .010, 3, caps=(False, False)), "rope", dup=0 if k == 0 else 1)
DOWN = .02
def chair():
    # seat and back: worn slats on two curved ribs
    for k, (y, z, t) in enumerate(((.085, .405, 10), (-.005, .418, 4), (-.097, .420, -1), (-.190, .416, -3), (-.283, .408, -5), (-.376, .404, 1), (-.462, .415, 14))): put(beam((-1.255, y, z), (1.255, y, z), .084, .026, .007, 1, 0, k, up=(0, -math.sin(math.radians(t)), math.cos(math.radians(t)))), "oak", dens=1.3)
    for k in range(5): t = k / 4; put(beam((-1.255, -.565 - .135 * t, .56 + .41 * t), (1.255, -.565 - .135 * t, .56 + .41 * t), .024, .084, .007, 1, 0, k + 9, up=(0, -.31, .95)), "oak", dens=1.3)
    side = smooth_path([(1.285, .13, .365), (1.285, -.16, .378), (1.285, -.44, .385), (1.285, -.585, .50), (1.285, -.70, .86), (1.275, -.765, 1.075), (1.20, -.79, 1.155), (1.02, -.795, 1.175)], 14); twin(tube(side, .024, 7, caps=(False, False)), "iron")
    put(tube(smooth_path([(1.03, -.795, 1.175), (.5, -.80, 1.185), (0, -.80, 1.19), (-.5, -.80, 1.185), (-1.03, -.795, 1.175)], 5), .0245, 7, caps=(False, False)), "iron")
    twin(tube(smooth_path([(.62, .115, .375), (.62, -.16, .392), (.62, -.43, .385), (.62, -.60, .50), (.62, -.715, .86), (.62, -.79, 1.165)], 9), .016, 5, caps=(False, False)), "iron"); twin(lathe([(0, 0), (.021, 0), (.021, .008), (.010, .014), (0, .014)], 10).rot("X", -90).mv(1.285, .128, .365), "red")
    # a felt runner over the back, for cold shoulders
    path = smooth_path([(0, -.545, .62), (0, -.60, .80), (0, -.665, .985), (0, -.695, 1.045), (0, -.745, 1.045), (0, -.765, .98), (0, -.765, .80)], 9)
    def wrap(u, v): p = path[round(v * 8)]; x = -.56 + 1.12 * u; return (x + .012 * math.sin(6 * v), p.y + .006 * math.sin(u * 11), p.z + .007 * math.sin(u * 8 + 1))
    put(sheet(wrap, 10, 8, 0, flip=True), "plaid", dens=1.1); ITEMS[-1]["two"] = .012
    # arm rests, and the red bar that lies over the knees
    twin(tube(smooth_path([(1.285, -.665, .74), (1.30, -.40, .715), (1.305, 0, .70), (1.30, .30, .675), (1.285, .45, .625), (1.275, .505, .572)], 8), .019, 6, caps=(False, False)), "iron"); twin(rbox(.085, .46, .028, .010).rot("X", -2).mv(1.303, -.16, .722), "oak", dens=1.4)
    put(tube([(-1.30, .52, .555), (1.30, .52, .555)], .023, 10, caps=(False, False)), "red", dens=1.2); twin(lathe([(0, -.03), (.040, -.03), (.043, -.02), (.043, .02), (.040, .03), (0, .03)], 12).rot("Y", 90).mv(1.276, .52, .555), "iron")
    # foot rest
    twin(tube(smooth_path([(.62, .52, .54), (.62, .60, .30), (.62, .64, .05), (.62, .60, -.03)], 5), .014, 5, caps=(False, False)), "iron"); put(tube([(-1.12, .60, -.035), (1.12, .60, -.035)], .021, 8), "iron"); twin(lathe([(0, 0), (.025, 0), (.025, .05), (0, .05)], 8).rot("Y", 90).mv(1.09, .60, -.035), "ink")
    # the hanger: one bent box arm from the back's top bar to the middle of the ring, plates and bolts where it holds the bar
    arm = smooth_path([(0, -.805, 1.13), (0, -.835, 1.36), (0, -.80, 1.62), (0, -.60, 1.83), (0, -.30, 1.895), (0, .03, 1.90)], 10); put(sweep(arm, chamf(.062, .052, .012), up=(0, 1, 0)), "iron"); put(lathe([(0, 0), (.045, 0), (.060, .012), (.060, .030), (0, .030)], 14).mv(0, 0, 1.862), "iron")
    again(rbox(.014, .10, .22, .004).mv(.045, -.805, 1.10), "iron", (-.090, 0, 0)); [(put if k == 0 else lambda p, m: put(p, m, dup=1))(tube([(0, -.80, 1.187), (s * .18, -.80, 1.187), (s * .30, -.80, 1.187)], lambda t: .034, 8), "red") for k, s in enumerate((1, -1))]; tie = smooth_path([(.30, -.80, 1.19), (.20, -.83, 1.33), (.03, -.83, 1.46)], 4); twin(tube(tie, .012, 5, caps=(False, False)), "iron")
    # a small desk for each pair, between the two, clear of both their views: list, the two arrows, the way home
    T = Matrix.Translation((.62, .485, .600)) @ Matrix.Rotation(math.radians(24), 4, "X"); each = lambda p, m, **k: (again(p.x(T), m, (-1.24, 0, 0), **k), ITEMS[-2].update(desk=1))
    each(rbox(.290, .335, .020, .006), "dark", dens=1.6); each(rbox(.268, .158, .007, .002).mv(0, .078, .0195), "ink", dens=1.5)
    for s in (-1, 1): each(rbox(.128, .088, .016, .006).mv(s * .069, -.052, .018), "red", dens=1.8)
    each(rbox(.266, .052, .014, .005).mv(0, -.130, .018), "oak", dens=1.8); each(tube([(-.10, .02, -.008), (-.10, .035, -.030), (-.10, .05, -.008)], .012, 4, caps=(False, False)), "iron"); each(tube([(.10, .02, -.008), (.10, .035, -.030), (.10, .05, -.008)], .012, 4, caps=(False, False)), "iron")
    # the bell, on its own small bow at the right end of the bar
    put(tube(smooth_path([(1.16, .52, .56), (1.16, .56, .72), (1.155, .60, .83), (1.15, .67, .865), (1.15, .735, .84)], 9), .011, 8), "iron"); bz = .835
    put(lathe([(.0, -.155), (.088, -.158), (.098, -.150), (.082, -.118), (.064, -.070), (.050, -.032), (.020, -.018), (.010, 0), (0, 0)], 22).mv(1.15, .735, bz), "brass", wave=lambda v: (0, 0, (bz - v.z) / .2)); put(lathe([(0, 0), (.017, .01), (.018, .024), (.008, .036), (.006, .10), (0, .10)], 8).mv(1.15, .735, bz - .215), "iron", wave=lambda v: (0, 0, (bz - v.z) / .17))
def source():
    m = {}
    for n in ("coat", "ear", "tail", "paw"):
        a = bpy.data.materials.new(n); a.use_nodes = True; t = a.node_tree; p = t.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = .85; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(W + f"cat_{n}.png"); i.extension = "EXTEND"; u = t.nodes.new("ShaderNodeUVMap"); u.uv_map = "src"; t.links.new(u.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], p.inputs["Base Color"]); m[n] = a
    M["inside"] = ((.75, .30, .09), (.95, .50, .18), .9, 0, (4, 4, 1)); M["iron"] = ((.15, .165, .17), (.30, .32, .325), .42, .8, (14, 14, 1)); M["oak"] = ((.115, .060, .028), (.33, .195, .098), .6, 0, (2, 46, 1), 0, "noise", .2); M["red"] = ((.40, .022, .016), (.52, .035, .024), .35, 0, (5, 14, 1)); M["plaid"] = ((.42, .035, .03), (.52, .06, .045), .9, 0, (60, 60, 1), 0, "plaid", .2)
    for k, v in M.items(): m[k] = mat(k, *v)
    return m
SHINE = dict(coat=.10, ear=.08, tail=.08, paw=.08, inside=0, rope=.05, oak=.32, dark=.35, red=.62, iron=.60, brass=.85, plaid=.04, ink=.30, lamp=0); METAL = dict(iron=.75, brass=1.)
def joined(name, which, mats):
    """all parts as one mesh; corners that lie on each other are one, so cloth is smooth across its seams"""
    its = [i for i in ITEMS if which(i)]; vs, sm, wv, fs, src, bk, mi, an, sh, ids = [], [], [], [], [], [], [], [], [], []; names = sorted({i["m"] for i in its}); rr = rnd("x")
    for it in its:
        p, b = it["p"], len(vs); vs += [tuple(v) for v in p.v]; sm += [tuple(v) for v in it["small"]]; wv += [tuple(it["wave"](v)) for v in p.v]; off = (rr.uniform(0, 30), rr.uniform(0, 30)) if not it["pic"] else (0, 0); w, h = it["pic"] or (1, 1); d = it["dens"]
        for k, f in enumerate(p.f):
            uv = p.uv[k]; s = p.src[k] if p.src else uv; fs.append([b + i for i in f]); src += [(a + off[0], c + off[1]) for a, c in s]; bk += [(a * w * d, c * h * d) for a, c in uv]; mi.append(names.index(it["m"])); an.append(it["ang"]); ids += [(it['n'], k)]; sh += [(SHINE[it["m"]], METAL.get(it["m"], 0), 1. if it["m"] == "lamp" else 0, 1)] * len(f)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); [me.materials.append(mats[n]) for n in names]; me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", [True] * len(fs))
    for n, q in (("src", src), ("bake", bk), ("raw", bk)): me.uv_layers.new(name=n).data.foreach_set("uv", np.array(q, np.float32).ravel())
    me.attributes.new("small", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(sm, np.float32).ravel()); me.attributes.new("wave", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(wv, np.float32).ravel()); me.attributes.new("it", "INT", "FACE").data.foreach_set("value", [i[0] for i in ids]); me.attributes.new("k", "INT", "FACE").data.foreach_set("value", [i[1] for i in ids]); me.attributes.new("ang", "FLOAT", "FACE").data.foreach_set("value", an); me.color_attributes.new("shine", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(sh, np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); cloth = {i for i, n in enumerate(names) if n in ("coat", "ear", "tail", "paw")}
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if any(f.material_index in cloth for f in v.link_faces)], dist=2e-4); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-8], context="FACES_ONLY"); A = bm.faces.layers.float["ang"]
    for e in bm.edges: e.smooth = len(e.link_faces) < 2 or e.calc_face_angle(0) < math.radians(e.link_faces[0][A])
    bm.to_mesh(me); bm.free(); me.update(); return o
def checks(o):
    """does it stay in the two balls its way was checked with; do all closed parts face outwards"""
    for it in ITEMS:
        if it["p"].closed() and it["p"].volume() < 0: print("INSIDE OUT", it["m"], [round(x, 2) for x in it["p"].v[0]])
    v = np.array([p.co[:] for p in o.data.vertices]); s = np.array([d.vector[:] for d in o.data.attributes["small"].data]); low, cat_ = np.array([0, 0, .7]), np.array([0, 0, 3.35]); a = np.linalg.norm(s - low, axis=1); b = np.minimum(np.linalg.norm(v - low, axis=1), np.linalg.norm(v - cat_, axis=1))
    print("breathed out: reaches %.3f m from its middle, at" % a.max(), s[a.argmax()].round(2), "| full: %.3f m outside neither ball, at" % b.max(), v[b.argmax()].round(2), "| height", v[:, 2].max().round(2), "/", s[:, 2].max().round(2), "width", np.ptp(v[:, 0]).round(2), "/", np.ptp(s[:, 0]).round(2))
    o.data.calc_loop_triangles(); print("triangles", len(o.data.loop_triangles)); by = {}
    for p in o.data.polygons: n = o.data.materials[p.material_index].name; by[n] = by.get(n, 0) + len(p.vertices) - 2
    print(by)
def model():
    reset(); random.seed(1); ITEMS.clear(); cat(); chair(); first = {}
    for n, i in enumerate(ITEMS):
        key = i["m"], len(i["p"].f)
        if not i["dup"]: first[key] = n
        i["n"], i["base"] = n, first[key]
    return source()
def bake():
    mats = model(); U = joined("U", lambda i: not i["dup"], mats); D = joined("D", lambda i: i["dup"], mats); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 48; s.render.threads_mode = "FIXED"; s.render.threads = 6; s.world = bpy.data.worlds.new("w")
    me = U.data; me.uv_layers.active = me.uv_layers["bake"]; bpy.ops.object.select_all(action="DESELECT"); U.select_set(True); bpy.context.view_layer.objects.active = U; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(margin=.0022, rotate=True, rotate_method="CARDINAL", scale=True); bpy.ops.object.mode_set(mode="OBJECT"); im = {}
    for kind in ("DIFFUSE", "AO"):
        i = im[kind] = bpy.data.images.new(kind, SHEET, SHEET, float_buffer=True); i.colorspace_settings.name = "Non-Color"
        for m in me.materials: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = i; m.node_tree.nodes.active = t; t.select = True
        s.cycles.samples = 24 if kind == "DIFFUSE" else 96; bpy.ops.object.bake(type=kind, margin=8, use_clear=True, **(dict(pass_filter={"COLOR"}) if kind == "DIFFUSE" else {}))
    a, b = (np.array(im[k].pixels[:], np.float32).reshape(SHEET, SHEET, 4)[..., :3] for k in ("DIFFUSE", "AO")); b = b.mean(-1, keepdims=True); np.savez(W + "sheet.npz", a=a.astype(np.float16), b=b.astype(np.float16))
    book = {}; raw = {(i["n"], k): [(x * (i["pic"] or (1, 1))[0] * i["dens"], y * (i["pic"] or (1, 1))[1] * i["dens"]) for x, y in i["p"].uv[k]] for i in ITEMS if not i["dup"] for k in range(len(i["p"].f))}
    L = me.uv_layers["bake"].data; R_ = me.uv_layers["raw"].data
    for p in me.polygons: book[(me.attributes["it"].data[p.index].value, me.attributes["k"].data[p.index].value)] = [(tuple(R_[l].uv), tuple(L[l].uv)) for l in p.loop_indices]
    import pickle; pickle.dump(book, open(W + "uv.pkl", "wb")); print("sheet used", round(float((a.sum(-1) > 0).mean()), 2)); finish(a, b)
def finish(a, b):
    c = a * (.38 + .62 * np.clip(b * 1.1, 0, 1)) * np.array([1.08, 1.04, 1.02]); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.clip(c, 1e-6, 1), 1 / 2.4) - .055)
    f = bpy.data.images.new("WatchChair", SHEET, SHEET); f.pixels = np.dstack([np.clip(c, 0, 1), np.ones((SHEET, SHEET))]).astype(np.float32).ravel(); f.filepath_raw = GAME + "WatchChair.png"; f.file_format = "PNG"; f.save()
def final(name="WatchChair", which=lambda i: True):
    """the game's mesh: every part; a copy lies on the same place of the sheet as what it copies"""
    import pickle; mats = model(); o = joined(name, which, mats); book = pickle.load(open(W + "uv.pkl", "rb")); me = o.data; L, R_ = me.uv_layers["bake"].data, me.uv_layers["raw"].data; it, kk = me.attributes["it"].data, me.attributes["k"].data
    for p in me.polygons:
        own = it[p.index].value; c = book[(ITEMS[own]["base"], kk[p.index].value)]; ls = list(p.loop_indices); q = [R_[l].uv for l in ls]; m0 = Vector((sum(x[0][0] for x in c) / len(c), sum(x[0][1] for x in c) / len(c))); m1 = sum(q, Vector((0, 0))) / len(q)
        for l, u in zip(ls, q): L[l].uv = min(c, key=lambda x: (Vector(x[0]) - m0 - u + m1).length)[1]
    me.uv_layers.remove(me.uv_layers["src"]); me.uv_layers.remove(me.uv_layers["raw"]); name == "WatchChair" and checks(o); one = bpy.data.materials.new("WatchChair"); me.materials.clear(); me.materials.append(one); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); return o
def shrink(o, ratio):
    """thinned for far away. The long thin parts (slats, bars, the rail for the feet) would break into dots, so they keep every corner"""
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); me = q.data; root = list(range(len(me.vertices)))
    def top(a):
        while root[a] != a: root[a] = root[root[a]]; a = root[a]
        return a
    for e in me.edges: a, b = top(e.vertices[0]), top(e.vertices[1]); root[a] = b
    parts = {}; [parts.setdefault(top(i), []).append(i) for i in range(len(root))]; co = [v.co for v in me.vertices]; keep = [i for p in parts.values() if max(co[i].x for i in p) - min(co[i].x for i in p) > 1.4 and max(co[i].z for i in p) < 1.5 for i in p]
    only = set(keep); long_ = q.copy(); long_.data = me.copy(); bpy.context.scene.collection.objects.link(long_); import bmesh
    for x, out in ((q, only), (long_, set(range(len(root))) - only)): b = bmesh.new(); b.from_mesh(x.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in out], context="VERTS"); b.to_mesh(x.data); b.free()
    m = q.modifiers.new("d", "DECIMATE"); m.ratio = ratio; m.use_collapse_triangulate = True; e = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); n = bpy.data.meshes.new_from_object(e); q.modifiers.clear(); q.data = n
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); long_.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.join(); print("kept", len(keep), "of", len(root)); return q
def shape(o, full):
    """the same with the cat at some breath: 1 full, 0 breathed out"""
    sm = np.array([d.vector[:] for d in o.data.attributes["small"].data]); v = np.array([p.co[:] for p in o.data.vertices]); q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.data.vertices.foreach_set("co", (sm + (v - sm) * full).astype(np.float32).ravel()); q.data.update(); return q
def write(o, name):
    """for WatchBuild.cs: little-endian; corners, triangles, then for each corner place, normal, place on the sheet, place and normal when breathed out, stir, shine. Unity's axes"""
    me = o.data; me.calc_loop_triangles(); flat_ = shape(o, 0.); flat_.data.calc_loop_triangles(); n0, n1 = (np.array([c.vector[:] for c in m.corner_normals], np.float32) for m in (me, flat_.data)); sm, wv = (np.array([d.vector[:] for d in me.attributes[k].data], np.float32) for k in ("small", "wave")); co = np.array([p.co[:] for p in me.vertices], np.float32); uv = np.array([d.uv[:] for d in me.uv_layers["bake"].data], np.float32); sh = np.array([d.color[:] for d in me.color_attributes["shine"].data], np.float32); vi = np.array([l.vertex_index for l in me.loops]); ax = [0, 2, 1]
    rows = np.hstack([co[vi][:, ax], n0[:, ax], uv, sm[vi][:, ax], n1[:, ax], wv[vi], sh[:, :3]]).astype(np.float32); u, inv = np.unique(np.round(rows, 4), axis=0, return_inverse=True); tri = inv.ravel()[np.array([t.loops[:] for t in me.loop_triangles])][:, [0, 2, 1]]; bpy.data.objects.remove(flat_)
    with open(GAME + name + ".bytes", "wb") as f: f.write(struct.pack("<ii", len(u), len(tri))); f.write(tri.astype("<i4").tobytes()); f.write(u.astype("<f4").tobytes())
    print(name, len(u), "corners", len(tri), "triangles"); return len(tri)
def paint(o):
    m = bpy.data.materials["WatchChair"]; m.use_nodes = True; n = m.node_tree; p = n.nodes["Principled BSDF"]; i = n.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(GAME + "WatchChair.png", check_existing=True); u = n.nodes.new("ShaderNodeUVMap"); u.uv_map = "bake"; n.links.new(u.outputs[0], i.inputs[0]); n.links.new(i.outputs[0], p.inputs["Base Color"]); a = n.nodes.new("ShaderNodeVertexColor"); a.layer_name = "shine"; s = n.nodes.new("ShaderNodeSeparateColor"); n.links.new(a.outputs[0], s.inputs[0])
    r = n.nodes.new("ShaderNodeMath"); r.operation = "SUBTRACT"; r.inputs[0].default_value = .95; k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .75; n.links.new(s.outputs[0], k.inputs[0]); n.links.new(k.outputs[0], r.inputs[1]); n.links.new(r.outputs[0], p.inputs["Roughness"]); n.links.new(s.outputs[1], p.inputs["Metallic"]); n.links.new(i.outputs[0], p.inputs["Emission Color"]); e = n.nodes.new("ShaderNodeMath"); e.operation = "MULTIPLY"; e.inputs[1].default_value = 6; n.links.new(s.outputs[2], e.inputs[0]); n.links.new(e.outputs[0], p.inputs["Emission Strength"])
def words(lines):
    for x in (-.62, .62):
        T = Matrix.Translation((x, .485, .600)) @ Matrix.Rotation(math.radians(24), 4, "X")
        for k, (s, m, z) in enumerate(lines): o = txt(s, z, (0, 0, 0), (0, 0, 0), m, .0004); o.matrix_world = T @ Matrix.Translation((0, .135 - k * .038, .0275))
        for s in (-1, 1): o = txt("<" if s < 0 else ">", .075, (0, 0, 0), (0, 0, 0), "pale", .0004); o.matrix_world = T @ Matrix.Translation((s * .069, -.052, .0345))
        o = txt("BACK TO THE HUT", .030, (0, 0, 0), (0, 0, 0), "glow", .0004); o.matrix_world = T @ Matrix.Translation((0, -.130, .0325))
SAY = [("1  MARA   1.9 km", "pale", .025), (">  2  TOM   2.3 km  <", "glow", .027), ("3  JULES   2.8 km", "pale", .025), ("4  NOA   3.1 km", "pale", .025)]
def light(sun, size, threads=6, samples=48):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.threads_mode = "FIXED"; s.render.threads = threads; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.60, .71, 1, 1); b.inputs[1].default_value = .75
    l = bpy.data.lights.new("s", "SUN"); l.energy = 4.2; l.color = (1, .87, .72); l.angle = .02; q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1])); s.collection.objects.link(q); b = bpy.data.lights.new("b", "AREA"); b.energy = 120; b.size = 9; b.color = (.85, .91, 1); bo = bpy.data.objects.new("b", b); bo.location = (0, 1.5, -5); bo.rotation_euler = (math.pi, 0, 0); s.collection.objects.link(bo)
def camera(at, aim, lens, name):
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_start = .02; c.clip_end = 2000; o = bpy.data.objects.new("c", c); o.location = at; o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o; s.render.filepath = W + name + ".png"; s.render.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True)
if "build" in ARGS: mats = model(); o = joined("All", lambda i: True, mats); checks(o)
if "bake" in ARGS: bake()
if "game" in ARGS:
    sign = final("WatchSign", lambda i: i.get("desk")); at = (Matrix.Translation((.62, .485, .600)) @ Matrix.Rotation(math.radians(24), 4, "X")).inverted(); [setattr(v, "co", at @ v.co) for v in sign.data.vertices]; [setattr(d, "vector", at @ d.vector) for d in sign.data.attributes["small"].data]; sign.data.update(); write(sign, "Sign") # the same desk stands beside the table in the hut
    o = final(); write(o, "Chair"); far = shrink(o, .18); far.name = "ChairFar"; write(far, "ChairFar"); bpy.ops.wm.save_as_mainfile(filepath=W + "chair.blend")
if "far" in ARGS: # only the far version again, from the finished chair
    bpy.ops.wm.open_mainfile(filepath=W + "chair.blend"); bpy.data.objects.remove(bpy.data.objects["ChairFar"]); far = shrink(bpy.data.objects["WatchChair"], .18); far.name = "ChairFar"; write(far, "ChairFar"); bpy.ops.wm.save_as_mainfile(filepath=W + "chair.blend")
SHOTS = dict(big=(1., (4.6, 7.6, 1.6), (.1, 0, 2.35), 38, (52, 150)), small=(0., (3.6, 6.2, 1.5), (.0, 0, 1.15), 42, (52, 150)), back=(1., (-4.4, -7.6, 2.6), (0, 0, 2.3), 38, (52, 150)), below=(1., (1.9, 3.3, .2), (.1, 0, 2.5), 24, (52, 150)), half=(.45, (4.6, 7.6, 1.6), (.1, 0, 2.0), 42, (52, 150)), desk=(1., (.95, -.25, 1.15), (.72, .6, .62), 30, (52, 150)), topsmall=(0., (2.6, 3.4, 3.4), (.0, 0, 1.9), 42, (52, 150)),
    outer=(1., (.93, -.20, 1.16), (.93, 3, -.35), 16, (55, 60)), middle=(1., (-.31, -.20, 1.16), (-.31, 3, -.35), 16, (55, 60)), tunnel=(0., (-.31, -.20, 1.16), (-.31, 3, .35), 16, (55, 60)), cave=(0., (3.6, 6.2, 1.5), (.0, 0, 1.15), 42, (20, 150)))
for n in [a[5:] for a in ARGS if a.startswith("shot:")]:
    far = n.endswith("_far"); key = n.split("_")[0]; full, at, aim, lens, sun = SHOTS[key]; bpy.ops.wm.open_mainfile(filepath=W + "chair.blend"); o = bpy.data.objects["ChairFar" if far else "WatchChair"]; paint(o); q = shape(o, full); [setattr(x, "hide_render", True) for x in (bpy.data.objects["ChairFar"], bpy.data.objects["WatchChair"])]; words(SAY); dark = key in ("tunnel", "cave"); light(sun, (1600, 1067) if "fine" in ARGS else (1200, 800))
    if dark: bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.16, .42, .75, 1); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .55; bpy.data.objects["s"].data.energy = .5; bpy.data.objects["s"].data.color = (.6, .85, 1); bpy.data.objects["b"].data.color = (.5, .8, 1)
    camera(at, aim, lens, "chair_" + n)
if "views" in ARGS: # from each of the four seats to the friend, along every test ride: what of the chair is in between
    import glob; from mathutils.bvhtree import BVHTree; bpy.ops.wm.open_mainfile(filepath=W + "chair.blend"); o = bpy.data.objects["WatchChair"]; trees = {}
    for b in (0., .5, 1.): q = shape(o, b).data; trees[b] = BVHTree.FromPolygons([v.co[:] for v in q.vertices], [p.vertices[:] for p in q.polygons])
    tot = {}; part = {}
    for f in sorted(glob.glob(W + "see_*.npy")):
        a = np.load(f)[::3]; a = a[a[:, 4] > 0]
        for x in SEATX:
            eye = Vector((x, -.20, 1.16))
            for l in a:
                d = Vector(l[:3]) + Vector((0, 0, .9)) - eye; hit = trees[0. if l[3] < .25 else 1. if l[3] > .75 else .5].ray_cast(eye, d.normalized(), d.length); k = tot.setdefault(x, [0, 0, 0]); k[0] += 1
                if hit[0] is not None: k[1] += 1; k[2] += hit[0].z > 1.5; w_ = "cat and ring" if hit[0].z > 1.5 else "desk" if abs(abs(hit[0].x) - .62) < .16 and hit[0].z > .5 else "bar or bell" if hit[0].y > .45 else "arm rest" if abs(hit[0].x) > 1.2 else "seat or back"; part[w_] = part.get(w_, 0) + 1
    for x, k in tot.items(): print("seat at %.2f: friend free of the chair %.1f %%, hidden by the cat or its ring %.2f %%" % (x, 100 - 100 * k[1] / k[0], 100 * k[2] / k[0]))
    print({k: "%.1f %%" % (100 * v / sum(t[0] for t in tot.values())) for k, v in part.items()})
