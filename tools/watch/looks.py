"""Three looks for the spectators' platform, each against a real view of a mountain. bash tools/hub_run.sh watch/looks.py [sleigh sofa chair seat]
Blender axes: x across, y ahead, z up, the floor at 0. Four places side by side, .62 m apart"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix
R = "R:/UNITY/Altspace/Alpspace/"; sys.path.insert(0, R + "tools"); OUT = R + "output/watch/"
from hub_lib import *
DET[0] = 1.0
SEATX = [-.93, -.31, .31, .93]
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name, a, b=None, rough=.5, metal=0, scale=(2, 40, 1), glow=0, kind="noise", bump=.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; p = n.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; b = b or a
    if glow: p.inputs["Emission Color"].default_value = (*a, 1); p.inputs["Emission Strength"].default_value = glow
    u = n.nodes.new("ShaderNodeUVMap"); u.uv_map = "src"; mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; n.links.new(u.outputs[0], mp.inputs[0])
    def ramp(src, stops):
        r = n.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for q, c in stops[1:-1]: k = e.new(q); k.color = (*c, 1)
        n.links.new(src, r.inputs[0]); return r
    def mul(c1, c2, f=1.0): x = n.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = f; n.links.new(c1, x.inputs[6]); n.links.new(c2, x.inputs[7]); return x.outputs[2]
    t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Detail"].default_value = 7; t.inputs["Roughness"].default_value = .62; t.inputs["Scale"].default_value = 1; n.links.new(mp.outputs[0], t.inputs["Vector"]); col = ramp(t.outputs[0], [(.33, a), (.67, b)]).outputs[0]
    if kind == "plaid":
        sep = n.nodes.new("ShaderNodeSeparateXYZ"); n.links.new(u.outputs[0], sep.inputs[0]); outs = []
        for ax in (0, 1):
            f = n.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = 5; n.links.new(sep.outputs[ax], f.inputs[0]); g = n.nodes.new("ShaderNodeMath"); g.operation = "FRACT"; n.links.new(f.outputs[0], g.inputs[0]); r = ramp(g.outputs[0], [(0, (1, 1, 1)), (.30, (.32, .30, .34)), (.62, (1, 1, 1)), (.70, (1, .82, .42)), (.74, (1, 1, 1))]); r.color_ramp.interpolation = "CONSTANT"; outs.append(r.outputs[0])
        col = mul(mul(col, outs[0]), outs[1])
    if glow == 0:
        ao = n.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .18; col = mul(col, ramp(ao.outputs["AO"], [(.25, (.38, .33, .34)), (.95, (1, 1, 1))]).outputs[0], .9)
        bv = n.nodes.new("ShaderNodeNewGeometry"); edge = ramp(bv.outputs["Pointiness"], [(.50, (0, 0, 0)), (.57, (1, 1, 1))]); x = n.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (*[min(1, c * 1.5 + .06) for c in b], 1); k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .45; n.links.new(edge.outputs[0], k.inputs[0]); n.links.new(k.outputs[0], x.inputs[0]); n.links.new(col, x.inputs[6]); col = x.outputs[2]
        if bump: bm_ = n.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = bump; bm_.inputs["Distance"].default_value = .01; n.links.new(t.outputs[0], bm_.inputs["Height"]); n.links.new(bm_.outputs[0], p.inputs["Normal"])
        n.links.new(col, p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value = (*a, 1)
    return m
M = dict(oak=((.20, .095, .035), (.42, .22, .09), .55, 0, (2, 38, 1), 0, "noise", .25), dark=((.06, .028, .014), (.15, .075, .035), .5, 0, (2, 38, 1), 0, "noise", .25), red=((.34, .014, .012), (.47, .026, .018), .32, 0, (3, 9, 1)), iron=((.03, .033, .04), (.075, .08, .09), .42, .8, (20, 20, 1)), brass=((.55, .33, .09), (.80, .54, .19), .26, 1, (9, 9, 1)),
    leather=((.17, .060, .026), (.30, .115, .05), .45, 0, (14, 14, 1), 0, "noise", .3), plaid=((.42, .035, .03), (.52, .06, .045), .9, 0, (60, 60, 1), 0, "plaid", .5), wool=((.60, .55, .46), (.80, .76, .68), .95, 0, (50, 50, 1), 0, "noise", .9), sofa=((.045, .12, .115), (.085, .19, .175), .92, 0, (60, 60, 1), 0, "noise", .5), rug=((.36, .045, .035), (.50, .09, .05), .95, 0, (40, 40, 1), 0, "noise", .8), cream=((.72, .64, .50), (.86, .79, .66), .7, 0, (20, 20, 1)),
    rope=((.33, .24, .13), (.55, .42, .25), .9, 0, (60, 9, 1), 0, "noise", .8), lamp=((1, .60, .22), None, .3, 0, (1, 1, 1), 9), ink=((.02, .022, .03), None, .35), glow=((1, .78, .30), None, .4, 0, (1, 1, 1), 2.2), pale=((.95, .97, 1), None, .4, 0, (1, 1, 1), 1.3), snow=((.80, .86, .95), (.95, .97, 1), .6, 0, (20, 20, 1)), balloon=((.86, .87, .90), (.94, .95, .97), .55, 0, (6, 6, 1)), orange=((.80, .25, .035), (.90, .34, .06), .55, 0, (6, 6, 1)), frost=((.35, .70, 1), None, .3, 0, (1, 1, 1), 2.5))
G = None
def add(p, m, **k): G.add(p, m, **k); return p
def both(p, m, **k): # the same thing on the left side
    add(p, m, **k); q = p.copy().x(Matrix.Scale(-1, 4, (1, 0, 0))); add(q, m, **k)
def txt(s, size, at, rot, m, depth=.004, align="CENTER"):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = align; c.align_y = "CENTER"; c.extrude = depth; f = [q for q in (R + "Assets/ThirdParty/Anton/Anton-Regular.ttf",) if os.path.exists(q)]
    if f: c.font = bpy.data.fonts.load(f[0], check_existing=True)
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]; c.materials.append(mat(m, *M[m])); return o
def bell(at, s=1.0):
    x, y, z = at; add(lathe([(.0, .0), (.055, .0), (.105, -.005), (.118, .004), (.100, .035), (.080, .085), (.070, .135), (.045, .168), (.012, .178), (.012, .205), (0, .205)], 20).sc(s).mv(x, y, z - .205 * s), "brass"); add(lathe([(0, -.04), (.018, -.032), (.022, -.012), (.014, .004), (0, .008)], 10).sc(s).mv(x, y, z - .205 * s), "iron"); add(tube([(x, y, z - .215 * s), (x + .01, y + .01, z - .32 * s), (x - .004, y, z - .43 * s)], .006 * s, 6), "rope"); add(lathe([(0, 0), (.014, .006), (.016, .02), (.009, .034), (0, .036)], 8).mv(x - .004, y, z - .46 * s), "red")
def paddle(x, y, z, word, lean=0, h=.62):
    a = Vector((0, 0, 0)); p = lathe([(0, -.011), (.118, -.011), (.126, -.004), (.126, .004), (.118, .011), (0, .011)], 28).rot("X", 90).mv(0, 0, h); q = sweep([(0, 0, 0), (0, 0, .2), (0, 0, h - .11)], chamf(.03, .018, .005), up=(0, 1, 0)); T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(lean), 4, "Y")
    add(p.x(T), "cream"); add(q.x(T), "oak"); r = lathe([(.126, -.013), (.134, -.013), (.134, .013), (.126, .013)], 28).rot("X", 90).mv(0, 0, h).x(T); add(r, "red")
    for s, rz in ((1, 180), (-1, 0)):
        o = txt(word, .15, (0, 0, 0), (90, 0, rz), "ink", .002); o.matrix_world = T @ Matrix.Translation((0, s * .013, h)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
def lantern(at):
    x, y, z = at; add(lathe([(0, 0), (.062, 0), (.066, .012), (.05, .022), (.05, .028), (0, .028)], 12).mv(x, y, z), "iron"); add(lathe([(0, .03), (.040, .03), (.046, .075), (.040, .135), (0, .135)], 12).mv(x, y, z), "lamp"); add(lathe([(.0, .134), (.058, .134), (.050, .152), (.022, .178), (.014, .195), (0, .197)], 12).mv(x, y, z), "iron")
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; add(tube([(x + .052 * math.cos(a), y + .052 * math.sin(a), z + .02), (x + .056 * math.cos(a), y + .056 * math.sin(a), z + .08), (x + .050 * math.cos(a), y + .050 * math.sin(a), z + .14)], .0045, 6), "iron")
    add(tube([(x + .03 * math.cos(t), y, z + .197 + .03 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]], .004, 6), "iron")
def seats(y, z, m="leather", back=True, lean=14, h=.50, w=.585):
    for i, x in enumerate(SEATX):
        add(cushion(w, .50, .16, i, 11, 11, .18, .6).mv(x, y, z), m)
        if back: add(cushion(w, h, .20, i + 9, 11, 11, .10, .8).mv(0, 0, 0).rot("X", 90 - lean).mv(x, y - .205, z + .10 + h / 2 + .02), m)
def board(w, at, tilt, lines, arrows=True):
    """the small list: whom one watches, and the three things to press. Faces the seats"""
    x, y, z = at; T = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-tilt), 4, "X")
    def put(p, m): add(p.x(T), m)
    put(rbox(w, .30, .022, .006), "dark"); put(rbox(w - .03, .27, .006, .002).mv(0, 0, .0185), "ink")
    for k, (s, m, size) in enumerate(lines): o = txt(s, size, (0, 0, 0), (0, 0, 0), m, .0006); o.matrix_world = T @ Matrix.Translation((0, .088 - k * .058, .0258))
    if arrows:
        for s in (-1, 1):
            put(rbox(.20, .24, .03, .012).mv(s * (w / 2 + .125), 0, 0), "red"); t = .052; tri = Part([V(s * t, 0, 0), V(-s * t * .7, t * 1.1, 0), V(-s * t * .7, -t * 1.1, 0), V(s * t, 0, .006), V(-s * t * .7, t * 1.1, .006), V(-s * t * .7, -t * 1.1, .006)], [[3, 4, 5] if s > 0 else [5, 4, 3], [0, 3, 5, 2] if s > 0 else [2, 5, 3, 0], [0, 1, 4, 3] if s > 0 else [3, 4, 1, 0], [1, 2, 5, 4] if s > 0 else [4, 5, 2, 1]]); tri.uv = [[(0, 0)] * len(f) for f in tri.f]; put(tri.mv(s * (w / 2 + .125), 0, .03), "glow")
LINES = [("1  MARA     1.9 km", "pale", .040), (">  2  TOM     2.3 km  <", "glow", .050), ("3  JULES     2.8 km", "pale", .040), ("4  NOA     3.1 km", "pale", .040)]

def sleigh():
    """the Judges' Sleigh"""
    # runners: ash, bent up in a full curl at the front, iron underneath, on turned posts
    run = smooth_path([(1.12, -1.02, -.335), (1.12, -.55, -.36), (1.12, .1, -.36), (1.12, .74, -.35), (1.12, 1.16, -.25), (1.12, 1.40, -.01), (1.12, 1.37, .24), (1.12, 1.19, .33), (1.12, 1.06, .24), (1.12, 1.11, .13)], 34)
    both(sweep(run, chamf(.06, .075, .014), up=(1, 0, 0)).copy(), "oak") if False else both(sweep(run, chamf(.075, .06, .014), up=(1, 0, 0)), "oak")
    shoe = [p + Vector((0, 0, 0)) for p in run[:21]]; off = []
    for i, p in enumerate(shoe): d = (shoe[min(i + 1, 20)] - shoe[max(i - 1, 0)]).normalized(); off.append(p + Vector((0, d.z, -d.y)) * .044)
    both(sweep(off, chamf(.014, .054, .004), up=(1, 0, 0)), "iron")
    for y in (-.72, 0, .58): both(lathe([(0, 0), (.040, 0), (.042, .03), (.026, .055), (.022, .13), (.034, .17), (.026, .20), (.038, .235), (.038, .27), (0, .27)], 12).mv(1.12, y, -.33), "dark"); add(beam((-1.2, y, -.095), (1.2, y, -.095), .075, .07, wob=.001), "dark")
    # floor
    for k in range(8): add(beam((-1.22, -.72 + k * .228, -.03), (1.22, -.72 + k * .228, -.03), .222, .05, .006, 3, .0012, k), "oak")
    # sides: one swung line from the high back over the low arm to the front
    top = smooth_path([(0, -.97, 1.02), (0, -.90, .99), (0, -.66, .74), (0, -.25, .56), (0, .2, .53), (0, .55, .60), (0, .82, .80), (0, .98, .86), (0, 1.05, .78)], 30); low = [(-.84 + 1.62 * k / 29) for k in range(30)]
    def skin(u, v): t = top[round(u * 29)]; b = Vector((0, low[round(u * 29)], -.03)); q = b.lerp(t, v); bul = math.sin(math.pi * v) * .045; return (1.235 + bul + .03 * v, q.y, q.z)
    both(sheet(skin, 30, 9, .03), "red"); rim = [(1.262, p.y, p.z + .008) for p in top]; both(tube(rim, .024, 8), "brass")
    for v, r_ in ((.14, .007), (.80, .007)): both(tube([Vector(skin(k / 29, v)) + Vector((.005, 0, 0)) for k in range(2, 28)], r_, 6), "brass")
    both(lathe([(0, -.02), (.05, -.014), (.056, .0), (.04, .014), (0, .02)], 14).rot("Y", 90).mv(1.264, 1.05, .775), "brass")
    # back wall, bench
    for k in range(5): t = (k + .5) / 5; add(beam((-1.25, -.84 - .12 * t, .02 + .98 * t), (1.25, -.84 - .12 * t, .02 + .98 * t), .035, .192, .006, 3, .001, k + 20, up=(0, -.12, .98)), "red")
    add(tube([(-1.25, -.985, 1.035), (0, -.985, 1.06), (1.25, -.985, 1.035)], .034, 10), "oak"); add(rbox(2.46, .56, .05, .01).mv(0, -.42, .315), "oak"); add(rbox(2.44, .03, .32, .006).mv(0, -.17, 0), "dark")
    seats(-.46, .36, "leather", True, 11, .52)
    # a blanket over two laps' worth of bench
    def rugf(u, v): x = -.62 + 1.16 * u + .02 * math.sin(7 * v); path = smooth_path([(0, -1.03, 1.00), (0, -.985, 1.10), (0, -.80, 1.02), (0, -.56, .80), (0, -.47, .62), (0, -.36, .565), (0, -.22, .56), (0, -.135, .48), (0, -.115, .22)], 20); p = path[round(v * 19)]; return (x, p.y + .010 * math.sin(u * 13 + v * 3), p.z + .010 * math.sin(u * 9))
    add(sheet(rugf, 18, 20, .014), "plaid")
    # the judges' desk: low, so that the view down to the rider stays free
    for k in range(3): t = (k + .5) / 3; add(beam((-1.25, .80 + .03 * t, .02 + .50 * t), (1.25, .80 + .03 * t, .02 + .50 * t), .032, .166, .006, 3, .001, k + 40), "red")
    add(rbox(2.42, .30, .035, .01).rot("X", 9).mv(0, .70, .525), "oak"); add(tube([(-1.24, .855, .545), (0, .865, .55), (1.24, .855, .545)], .020, 8), "brass"); board(.86, (0, .68, .575), -24, LINES)
    add(rbox(.44, .20, .028, .010).rot("X", 9).mv(-.92, .70, .562), "dark"); o = txt("BACK TO\nTHE HUT", .062, (-.92, .695, .594), (9, 0, 0), "glow", .002)
    # the bell in its arch on the right front corner, lanterns
    add(tube(smooth_path([(1.02, .80, .55), (1.02, .80, .80), (1.02, .79, 1.0), (.96, .78, 1.10), (.84, .77, 1.12), (.74, .77, 1.06)], 16), .016, 8), "iron"); add(tube(smooth_path([(1.02, .795, .86), (.93, .785, .93), (.88, .775, 1.03), (.90, .775, 1.10)], 8), .009, 6), "iron"); bell((.74, .77, 1.045), 1.0); both(lathe([(0, 0), (.03, 0), (.03, .012), (.012, .02), (.012, .09), (0, .09)], 10).mv(1.285, .99, .86), "iron"); lantern((1.285, .99, .94)); lantern((-1.285, .99, .94))
    # score paddles stand in a rack behind the heads; two are held up
    for i, x in enumerate(SEATX): add(rbox(.07, .05, .12, .008).mv(x + .31 if i < 3 else 0, -1.03, .90) if i < 3 else rbox(.07, .05, .12, .008).mv(-1.19, -1.03, .90), "dark")
    paddle(-.62, -1.03, .98, "9", 5); paddle(0, -1.03, 1.16, "10", -4); paddle(.62, -1.03, .98, "8", 3); paddle(-1.19, -1.03, .98, "10", -3)
    # snow lies where nobody sits
def sofa():
    """the sofa from beside the hut's fire, off on its rug"""
    def rg(u, v): x = (u - .5) * 3.1; y = (v - .5) * 2.25 + .05; e = max(0, abs(y - .05) - .72); w = .055 * math.sin(x * 2.3 + y * 1.7) + .03 * math.sin(y * 4.1 - x); k = max(0, abs(x) - 1.2); return (x, y, -.16 + w * (.3 + e * 1.3 + k * 1.6) + e * e * .9 * (1 if y > 0 else .2) + k * .28)
    add(sheet(rg, 30, 22, .035), "rug")
    for o_, w_ in ((.05, .035), (.11, .012)): add(tube([Vector(rg(*q)) + Vector((0, 0, .037)) for q in [(o_ + (1 - 2 * o_) * k / 24, o_) for k in range(25)] + [(1 - o_, o_ + (1 - 2 * o_) * k / 18) for k in range(1, 19)] + [(1 - o_ - (1 - 2 * o_) * k / 24, 1 - o_) for k in range(1, 25)] + [(o_, 1 - o_ - (1 - 2 * o_) * k / 18) for k in range(1, 18)]], w_ * .4, 5, closed=True).sc(1, 1, 1), "cream")
    for k in range(34):
        for s in (-1, 1): y = (k + .5) / 34; p = Vector(rg(0 if s < 0 else 1, y)); add(tube([p, p + Vector((s * .05, .004, -.018)), p + Vector((s * .10, .01 * math.sin(k), -.055))], lambda t: .010 * (1 - .4 * t), 5), "cream")
    for x in (-1.28, 1.28):
        for y in (-.62, .12): add(lathe([(0, 0), (.022, 0), (.036, .05), (.045, .12), (.05, .15), (0, .15)], 12).mv(x, y, -.115), "dark")
    add(rbox(2.72, .86, .20, .05).mv(0, -.24, .03), "sofa"); seats(-.16, .20, "sofa", True, 15, .54, .605)
    add(rbox(2.70, .18, .72, .07).rot("X", 12).mv(0, -.50, .14), "sofa"); add(tube([(-1.34, -.66, .86), (0, -.67, .875), (1.34, -.66, .86)], .085, 14), "sofa")
    both(rbox(.20, .84, .44, .05).mv(1.40, -.24, .03), "sofa"); both(tube([(1.42, -.66, .50), (1.42, -.2, .50), (1.42, .19, .50)], .118, 16), "sofa"); both(lathe([(0, 0), (.075, 0), (.085, .008), (.05, .018), (0, .02)], 16).rot("X", -90).mv(1.42, .19, .50), "brass")
    def rugf(u, v): path = smooth_path([(0, -.80, .55), (0, -.775, .86), (0, -.67, .975), (0, -.55, .88), (0, -.40, .56), (0, -.26, .375), (0, .0, .37), (0, .135, .32), (0, .16, .12)], 26); p = path[round(v * 25)]; return (.14 + 1.12 * u + .02 * math.sin(5 * v), p.y + .012 * math.sin(u * 12 + v * 4), p.z + .012 * math.sin(u * 9))
    add(sheet(rugf, 18, 26, .016), "plaid"); add(cushion(.42, .42, .16, 3, 9, 9, .1, .6).rot("X", 62).rot("Z", -14).mv(-.98, -.17, .55), "wool")
    # a low table in front, with the list and the bell
    add(rbox(1.66, .34, .045, .014).mv(0, .74, .335), "oak"); [add(beam((x, .74, -.12), (x, .74, .335), .05, .05, wob=.001), "dark") for x in (-.72, .72)]; board(.80, (0, .74, .44), -24, LINES); add(tube(smooth_path([(.74, .76, .37), (.76, .76, .58), (.72, .76, .74), (.64, .76, .78), (.58, .76, .74)], 12), .012, 8), "iron"); bell((.58, .76, .735), .85); lantern((-.70, .74, .38))
def chair():
    """a four-seat lift chair under a balloon in the shape of a snow cat"""
    for z_, n in ((.40, 6),):
        for k in range(n): add(beam((-1.27, -.46 + k * .092, z_ + .012 * abs(k - 3)), (1.27, -.46 + k * .092, z_ + .012 * abs(k - 3)), .082, .028, .006, 3, .0008, k), "oak")
    for k in range(6): t = k / 5; add(beam((-1.27, -.56 - .15 * t, .54 + .46 * t), (1.27, -.56 - .15 * t, .54 + .46 * t), .026, .082, .006, 3, .0008, k + 9, up=(0, -.3, .95)), "oak")
    frame = smooth_path([(1.20, .09, .36), (1.20, -.2, .375), (1.20, -.46, .40), (1.20, -.60, .55), (1.20, -.74, 1.04), (1.17, -.77, 1.14), (1.05, -.78, 1.20), (.6, -.78, 1.24), (0, -.78, 1.25)], 30); both(tube(frame, .025, 10), "iron"); both(tube([(.40, .07, .37), (.40, -.44, .385), (.40, -.60, .55), (.40, -.75, 1.03), (.40, -.78, 1.235)], .018, 8), "iron")
    both(tube(smooth_path([(1.24, -.66, .78), (1.26, -.3, .74), (1.27, .1, .72), (1.25, .42, .66), (1.18, .52, .62)], 14), .022, 8), "iron"); add(tube([(-1.18, .52, .62), (0, .53, .62), (1.18, .52, .62)], .026, 10), "red"); both(tube(smooth_path([(.62, .52, .61), (.62, .62, .30), (.62, .66, 0), (.62, .62, -.06)], 10), .016, 8), "iron"); add(tube([(-1.1, .62, -.06), (0, .62, -.06), (1.1, .62, -.06)], .022, 8), "iron"); board(.72, (0, .55, .66), -28, LINES); both(rbox(.10, .5, .03, .01).mv(1.26, -.1, .745), "dark")
    add(tube(smooth_path([(0, -.78, 1.25), (0, -.82, 1.6), (0, -.70, 1.95), (0, -.38, 2.18), (0, -.16, 2.34)], 20), .036, 12), "iron"); add(lathe([(0, 0), (.16, 0), (.19, .02), (.17, .07), (.10, .11), (0, .11)], 20).mv(0, -.16, 2.33), "brass")
    def cat(u, v): a = 2 * math.pi * u; b = math.pi * (v - .5); r = 1.30 * (1 + .03 * math.cos(8 * a) * math.cos(b)); tap = 1 - .20 * max(0, -math.sin(b)) ** 2; return (r * 1.08 * math.cos(b) * math.cos(a) * tap, -.16 + r * .98 * math.cos(b) * math.sin(a) * tap, 3.74 + 1.16 * math.sin(b))
    add(sheet(cat, 49, 20, 0), "balloon", flat=False)
    for s in (-1, 1):
        add(lathe([(0, 0), (.36, -.06), (.30, .12), (.17, .33), (.05, .47), (0, .49)], 14).rot("Y", s * 24).mv(s * .72, -.16, 4.66), "balloon"); add(lathe([(0, 0), (.20, 0), (.12, .2), (.03, .31), (0, .32)], 12).sc(1, .4, 1).rot("Y", s * 24).mv(s * .74, .14, 4.74), "orange"); add(lathe([(0, 0), (.13, .0), (.12, .03), (0, .045)], 18).sc(.8, 1.15, 1).rot("X", -80).mv(s * .42, 1.06, 3.98), "ink"); add(lathe([(0, 0), (.035, 0), (.02, .02), (0, .022)], 10).rot("X", -80).mv(s * .42 + .04, 1.095, 4.04), "pale")
        for k in range(3): add(tube(smooth_path([(s * .30, 1.14, 3.62 - k * .07), (s * .62, 1.14, 3.66 - k * .12), (s * .98, 1.0, 3.72 - k * .18)], 8), .010, 5), "ink")
        for k in range(3): add(tube(smooth_path([(s * (1.38 - .02 * k), .25 - .1 * k, 3.95 - .3 * k), (s * (1.25 - .02 * k), .68 - .1 * k, 3.98 - .3 * k), (s * 1.02, .93 - .1 * k, 3.96 - .3 * k)], 10), lambda t: .05 * math.sin(math.pi * (.08 + .84 * t)), 8), "orange")
    add(lathe([(0, 0), (.09, .0), (.08, .05), (0, .075)], 14).rot("X", -88).mv(0, 1.14, 3.74), "orange"); [add(tube([(a, b, 2.40), (a * 3.4, b * 3 + .32, 2.86)], .010, 5), "rope") for a, b in ((-.14, -.24), (.14, -.24), (-.14, -.06), (.14, -.06))]
    bell((1.02, .50, .60), .8)
LOOKS = dict(sleigh=sleigh, sofa=sofa, chair=chair)
def stage(name, cam, aim, lens, tile, sun=(50, 20), shift=0.0, size=(1600, 1067)):
    global G
    reset(); random.seed(1); G = Group(name, None); LOOKS[name.split("_")[0]](); o = build(G, {k: mat(k, *v) for k, v in M.items()}); print(name, "triangles", G.tris())
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 64; s.cycles.use_denoising = True; s.render.threads_mode = "FIXED"; s.render.threads = 5; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - High Contrast"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    l = bpy.data.lights.new("s", "SUN"); l.energy = 4.6; l.color = (1, .86, .70); l.angle = .02; q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1])); s.collection.objects.link(q)
    b = bpy.data.lights.new("b", "AREA"); b.energy = 26; b.size = 6; b.color = (.8, .88, 1); bo = bpy.data.objects.new("b", b); bo.location = (0, 1.5, -4); bo.rotation_euler = (math.pi, 0, 0); s.collection.objects.link(bo) # light from the snow below
    c = bpy.data.cameras.new("c"); c.lens = lens; c.shift_y = shift; co = bpy.data.objects.new("c", c); co.location = cam; co.rotation_euler = (Vector(aim) - Vector(cam)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(co); s.camera = co; c.clip_start = .02
    s.render.filepath = f"E:/ClaudeWork/alpspace_watch/{name}.png"; s.render.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True)
VIEWS = dict(sleigh=((3.1, 4.6, 1.15), (0, .05, .42), 47, 0, (52, 150)), sofa=((3.0, 4.7, 1.25), (0, .1, .34), 45, 0, (52, 150)), chair=((4.4, 8.4, 1.9), (0, 0, 2.55), 36, 0, (52, 150)), sleigh_seat=((.31, -.34, 1.25), (.05, 3, .0), 17, 1, (55, 60)))
for n in [a for a in sys.argv[sys.argv.index("--") + 1:]] or VIEWS: stage(n, *VIEWS[n][:3], *VIEWS[n][3:5])
