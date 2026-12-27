"""The controls on the hut's map table: a hewn board that follows the round rim and grows out of it, with a red arrow at each end and a
dark plate between them for the mountain's name (tools/table_map.py paints it). Made with the hut's own pieces and sheets.
blender -b --factory-startup --python-exit-code 1 --python tools/hub_table.py      writes Assets/Alpspace/Hub/HutTable.fbx, output/hub/table_keys.png"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L  # noqa: E402
import hub_sheets as SH  # noqa: E402
from hub_lib import *  # noqa: E402,F403
from hub_hq import *  # noqa: E402,F403
from hub_hq import to  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
RED, NIGHT = (.86, .10, .08), (.055, .075, .13)
LEAN, ROUND = math.radians(45), 1.335  # the board leans back this far; the circle it was cut straight for
EDGE, HIGH = 1.236, .8455  # where its upper edge meets the rim: distance from the table's middle, height
MID = (0, L.TABLE[1] - 1.315, .766)
parts = []
OUT = sys.argv[sys.argv.index("--") + 1] if sys.argv[-1] != "--" else os.path.join(L.ROOT, "Assets/Alpspace/Hub/HutTable.fbx")


def metal(p, seed, tint=1.0, reg="brass", a=.95, k=1.0, ang=40):
    return to(p, reg, "window", seed, k=k, ang=ang).tint(*(tint if isinstance(tint, tuple) else (tint,) * 3), a=a)


def paint(p, tint, seed=1, a=.9, ang=40):
    return to(p, "enamel", "window", seed, k=60, ang=ang).tint(*tint, a=a)


def rounded(corners, r, n=5):
    """A closed outline with each corner turned in an arc; inward corners too."""
    out, m = [], len(corners)
    for i, (x, y) in enumerate(corners):
        a, b = np.subtract(corners[i - 1], (x, y)), np.subtract(corners[(i + 1) % m], (x, y))
        a, b = a / np.hypot(*a), b / np.hypot(*b)
        half = math.acos(max(-1, min(1, float(a @ b)))) / 2
        rr = r[i] if isinstance(r, (list, tuple)) else r
        t, mid = rr / math.tan(half), (a + b) / np.hypot(*(a + b))
        c = np.array([x, y]) + mid * rr / math.sin(half)
        p, q = np.array([x, y]) + a * t - c, np.array([x, y]) + b * t - c
        g, h = math.atan2(p[1], p[0]), math.atan2(q[1], q[0])
        d = (h - g + math.pi) % (2 * math.pi) - math.pi
        out += [tuple(c + rr * np.array([math.cos(g + d * k / n), math.sin(g + d * k / n)])) for k in range(n + 1)]
    return out


def box(w, h, r):
    return rounded([(w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)], r)


def both(loops, y0, y1, bevel, dress):
    parts.extend(dress(q) for q in solid2d(loops, y0, y1, bevel))


# the board, its two brackets, and what is screwed to it; front looks along -y, the board's face lies at y 0
board = hewn([V(-.70, .027, 0), V(.70, .027, 0)], .054, .225, "beam_b", 5, wane=(.006, .018), wob=.003, seg=.4, tint=.90)
parts.append(board)
for s in (-1, 1):
    arrow = [(.080, 0), (-.052, .080), (-.022, 0), (-.052, -.080)]
    arrow = arrow if s > 0 else [(-x, z) for x, z in arrow][::-1]
    order = [.016, .013, .02, .013] if s > 0 else [.013, .02, .013, .016]
    at = lambda q: q.mv(s * .455, 0, 0)  # noqa: E731
    rim, cap = rounded([(x * 1.0, z) for x, z in arrow], order), None
    wide = offset_poly(rim, .016)
    both([wide], -.012, .004, .005, lambda q: at(metal(q, 2 + s, (1.15, .92, .66), k=.8)))
    both([rim], -.036, -.008, .011, lambda q: at(paint(q, RED, 3 + s)))
    for z in (-1, 1):
        parts.append(metal(lathe([(.011, 0), (.010, .004), (.005, .007), (0, .0075)], 10).rot("X", 90).mv(s * .575, 0, z * .083), 4, .9, "iron"))
outer, inner = box(.60, .150, .022), box(.566, .116, .012)
both([outer, inner[::-1]], -.013, .004, .004, lambda q: metal(q, 6, (1.15, .92, .66), k=.6))
both([box(.572, .122, .013)], -.004, .003, 0, lambda q: paint(q, NIGHT, 7, .55))
for x in (-1, 1):
    parts.append(metal(lathe([(.0065, 0), (.006, .003), (0, .0045)], 8).rot("X", 90).mv(x * .2915, -.013, 0), 8, .8))


def sliced(p, step=.045):
    """The part cut at every `step` along x, so that it can be bent."""
    v, f, t, c, uv, ix = [], [], [], [], [], {}

    def corner(q):
        k = tuple(round(x, 5) for x in q)
        if k not in ix:
            ix[k] = len(v)
            v.append(Vector(q))
        return ix[k]

    for face, tt, cc, uu in zip(p.f, p.t, p.c, p.uv):
        rows = [np.array([*p.v[i], *a, *b, *w], float) for i, a, b, w in zip(face, tt, cc, uu)]
        lo, hi = min(q[0] for q in rows), max(q[0] for q in rows)
        for n in range(math.floor(lo / step + 1e-6), math.ceil(hi / step - 1e-6) or 1):
            piece = rows
            for side, x in ((1, n * step), (-1, (n + 1) * step)):
                out = []
                for a, b in zip(piece, piece[1:] + piece[:1]):
                    da, db = side * (a[0] - x), side * (b[0] - x)
                    if da >= -1e-7:
                        out.append(a)
                    if da * db < -1e-13:
                        out.append(a + (b - a) * da / (da - db))
                piece = out
            ids = [corner(q[:3]) for q in piece]
            keep = [k for k in range(len(ids)) if ids[k] != ids[k - 1]]
            if len({ids[k] for k in keep}) < 3:
                continue
            f.append([ids[k] for k in keep])
            t.append([tuple(piece[k][3:5]) for k in keep])
            c.append([tuple(piece[k][5:9]) for k in keep])
            uv.append([tuple(piece[k][9:11]) for k in keep])
    p.v, p.f, p.t, p.c, p.uv, p.n = v, f, t, c, uv, None
    return p


def bent(q):
    """From the flat board (x along it, -y out of its face, z up its face) to its place round the table; its ends run out into the rim."""
    e = 1 - max(0.0, min(1.0, (abs(q.x) - .54) / .16))
    e = .10 + .90 * e * e * (3 - 2 * e)
    down, out, a = (.1125 - q.z) * e, -q.y * e, q.x / ROUND
    r = EDGE + out * math.cos(LEAN) + down * math.sin(LEAN)
    return V(L.TABLE[0] + r * math.sin(a), L.TABLE[1] - r * math.cos(a), HIGH + out * math.sin(LEAN) - down * math.cos(LEAN))


for q in parts:
    sliced(q)
    q.v = [bent(p) for p in q.v]
for a in (-.27, .27):  # brackets under it, out from the table's body
    d = V(math.sin(a), -math.cos(a), 0)
    c = V(L.TABLE[0], L.TABLE[1], 0)
    parts.append(hewn([c + d * 1.375 + V(0, 0, .672), c + d * 1.09 + V(0, 0, .640)], .080, .075, "beam_a", 9 + int(a * 10), wane=(.004, .012), wob=.002, caps=(True, False)))

# to the right of it a plaque for a switch (tools/hub_fort.py keeps its place in snowfight.json): flat face to write on, on a board that follows the rim
AT, PW, PH = .88, .75, .32
first = len(parts)
back = sliced(hewn([V(-.43, .027, 0), V(.43, .027, 0)], .054, .235, "beam_b", 8, wane=(.006, .018), wob=.003, seg=.3, tint=.90))


def round_on(q):
    e = 1 - max(0.0, min(1.0, (abs(q.x) - .33) / .10))
    e = .10 + .90 * e * e * (3 - 2 * e)
    down, out, a = (.1125 - q.z) * e, -q.y * e, q.x / ROUND + AT
    r = EDGE + out * math.cos(LEAN) + down * math.sin(LEAN)
    return V(L.TABLE[0] + r * math.sin(a), L.TABLE[1] - r * math.cos(a), HIGH + out * math.sin(LEAN) - down * math.cos(LEAN))


back.v = [round_on(p) for p in back.v]
flat = [hewn([V(-PW / 2 - .045, .030, 0), V(PW / 2 + .045, .030, 0)], .075, PH + .085, "beam_b", 11, wane=(.006, .014), wob=.002, seg=.3, tint=.96)]
outer, inner = box(PW + .034, PH + .034, .024), box(PW, PH, .014)
flat += [metal(q, 9, (1.15, .92, .66), k=.6) for q in solid2d([outer, inner[::-1]], -.021, -.006, .004)]
flat += [paint(q, NIGHT, 10, .55) for q in solid2d([box(PW + .006, PH + .006, .015)], -.012, -.006, 0)]
for x in (-1, 1):
    for z in (-1, 1):
        flat.append(metal(lathe([(.0065, 0), (.006, .003), (0, .0045)], 8).rot("X", 90).mv(x * (PW / 2 - .012 + .021), -.020, z * (PH / 2 - .012 + .021)), 8, .8))
d = V(math.sin(AT), -math.cos(AT), 0)
low = V(0, 0, 1) * -math.cos(LEAN) + d * math.sin(LEAN)  # down along the face
face = d * math.cos(LEAN) + V(0, 0, 1) * math.sin(LEAN)  # out of it
mid = V(L.TABLE[0], L.TABLE[1], HIGH) + d * EDGE + low * (PH / 2 + .052) + face * .030
turn = Matrix((V(0, 0, 1).cross(d) * 1.0, -face, -low)).transposed().to_4x4()
for q in flat:
    q.x(Matrix.Translation(mid) @ turn)
parts += [back] + flat
c = V(L.TABLE[0], L.TABLE[1], 0)
for a in (AT - .20, AT + .20):
    d_ = V(math.sin(a), -math.cos(a), 0)
    parts.append(hewn([c + d_ * 1.40 + V(0, 0, .628), c + d_ * 1.09 + V(0, 0, .640)], .070, .065, "beam_a", 9 + int(a * 10), wane=(.004, .012), wob=.002, caps=(True, False)))
text = mid + face * (.012 + .010)
j = os.path.join(L.ROOT, "Assets/Alpspace/Hub/snowfight.json")
if os.path.exists(j) and sys.argv[-1] == "--":
    note = json.load(open(j))
    note["switch"] = dict(at=[round(text.x, 3), round(text.z, 3), round(text.y, 3)], yaw=round(-math.degrees(AT), 1), pitch=round(math.degrees(LEAN), 1), w=PW, h=PH)
    json.dump(note, open(j, "w"), indent=1)

obs, mats = [], {}
for sheet in sorted({p.sheet for p in parts}):
    m = bpy.data.materials.new(sheet + "Toy")
    m.use_nodes = True
    nt = m.node_tree
    tex, col, mul, two = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeVectorMath")
    tex.image = bpy.data.images.load(os.path.join(L.ROOT, "Assets/Alpspace/Hub/Textures", sheet + ".png"))
    tex.image.alpha_mode = "CHANNEL_PACKED"
    col.layer_name = "tint"
    mul.operation, two.operation = "MULTIPLY", "SCALE"
    two.inputs["Scale"].default_value = 2
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = .35
    nt.links.new(tex.outputs[0], mul.inputs[0]); nt.links.new(col.outputs[0], mul.inputs[1]); nt.links.new(mul.outputs[0], two.inputs[0]); nt.links.new(two.outputs[0], bs.inputs["Base Color"])  # noqa: E702
    o = finish("HutTableKeys_" + sheet[3:], [p for p in parts if p.sheet == sheet], bpy.context.scene.collection, m)
    o.data.uv_layers.remove(o.data.uv_layers["lm"])
    o.data.calc_loop_triangles()
    print(o.name, len(o.data.loop_triangles), "triangles", [round(q, 2) for q in np.array([v.co for v in o.data.vertices]).min(0)], [round(q, 2) for q in np.array([v.co for v in o.data.vertices]).max(0)])
    obs.append(o)
# the name's own strip, just over the dark plate, with the picture running along it
n = 14
at = lambda k: min(max(k / n, .0086), .9914)      # the picture's rim stays clear of the frame's round edge
strip = [bent(V((at(k) - .5) * .560, -.0080, z)) for k in range(n + 1) for z in (-.0512, .0512)]
name = mesh_ob("HutTableName", strip, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(n)], [[(at(k), .035), (at(k + 1), .035), (at(k + 1), .965), (at(k), .965)] for k in range(n)])
m = bpy.data.materials.new("HutTableName")
m.use_nodes = True
tex = m.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(os.path.join(L.ROOT, "output/hub/map/TableName.png"))
half = m.node_tree.nodes.new("ShaderNodeMapping")
half.inputs["Scale"].default_value = (1, .5, 1)
half.inputs["Location"].default_value = (0, .5, 0)
uvs = m.node_tree.nodes.new("ShaderNodeUVMap")
for a, b in ((uvs.outputs[0], half.inputs[0]), (half.outputs[0], tex.inputs[0]), (tex.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])):
    m.node_tree.links.new(a, b)
name.data.materials.append(m)
obs.append(name)
export_fbx(obs, OUT)

sc = bpy.context.scene
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .36, .3, 1)
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
sun.data.energy = 3
sun.rotation_euler = (.5, .5, 0)
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (.35, MID[1] - .95, 1.5)
cam.rotation_euler = (Vector(MID) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1100, 620
sc.view_settings.view_transform = "Standard"
sc.render.filepath = os.path.join(L.ROOT, "output/hub/table_keys.png")
bpy.ops.render.render(write_still=True)
