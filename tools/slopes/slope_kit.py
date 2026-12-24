"""Shapes and surfaces for the slope pictures: meshes from arrays, snow with ridges and tracks, the Village Run's own rocks and firs (only read)."""
import math
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Assets/Alpspace/Village"
PIECE = dict(np.load(ROOT / "output/crag/pieces.npz"))
COUNT = {}  # triangles a headset would draw, by kind and 100 m piece: near version, far version


def count(kind, z, near, far=0):
    q = COUNT.setdefault(kind, {}).setdefault(int((z - 20) // 100), [0, 0])
    q[0] += near
    q[1] += far


# ---- meshes ----------------------------------------------------------------
def mesh(name, co, faces, material, smooth=False, uv=None, **attrs):
    """co in Unity metres (x right, y up, z down the mountain); faces: quads or triangles; uv: one pair per corner; attrs: values per point."""
    co, faces = np.asarray(co, np.float32).reshape(-1, 3), np.asarray(faces, np.int32)
    me = bpy.data.meshes.new(name)
    k = faces.shape[1]
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co[:, [0, 2, 1]].ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.update(calc_edges=True)
    if uv is not None:
        me.uv_layers.new(name="u").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for tag, c in attrs.items():
        if c is None:
            continue
        c = np.asarray(c, np.float32)
        if c.ndim == 1:
            me.attributes.new(tag, "FLOAT", "POINT").data.foreach_set("value", c)
        else:
            me.color_attributes.new(tag, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1), np.float32)], 1).ravel())
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def sheet(h, w):
    i = np.arange(h * w).reshape(h, w)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)


def grid_mesh(name, P, material, smooth=False, **attrs):
    h, w = P.shape[:2]
    return mesh(name, P.reshape(-1, 3), sheet(h, w), material, smooth, **{k: (v.reshape(-1, 3) if v.ndim == 3 else v.ravel()) for k, v in attrs.items() if v is not None})


class Heap:
    """Many small shapes with one material, joined into one mesh."""

    def __init__(self):
        self.v, self.f, self.n = [], [], 0

    def add(self, v, f):
        v, f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int)
        if f.shape[1] == 4:
            f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
        self.v.append(v)
        self.f.append(f + self.n)
        self.n += len(v)

    def tube(self, P, r, n=8, taper=None, flat=1.0, cap=True):
        P = np.asarray(P, float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        side = np.cross(np.tile([0, 1.0, 0], (len(P), 1)), T)
        side[np.linalg.norm(side, axis=1) < 1e-3] = [1, 0, 0]
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(T, side)
        a = np.arange(n) / n * 2 * np.pi
        rr = r * (np.ones(len(P)) if taper is None else np.asarray(taper, float))
        G = P[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * side[:, None] + flat * np.sin(a)[None, :, None] * up[:, None])
        i = np.arange(len(P) * n).reshape(len(P), n)
        q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        self.add(G, q)
        if cap:
            for e in (0, -1):
                self.add(np.concatenate([G[e], [P[e]]]), [[k, (k + 1) % n, n] for k in range(n)])

    def box(self, at, size, yaw=0.0):
        """at: middle of the foot."""
        s = np.array(size, float)
        c = np.array([[x, y, z] for y in (0, 1) for x, z in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]) * s
        k, m = math.cos(yaw), math.sin(yaw)
        c = np.stack([c[:, 0] * k + c[:, 2] * m, c[:, 1], -c[:, 0] * m + c[:, 2] * k], 1) + at
        self.add(c, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])

    def gem(self, at, r, tall=1.2):
        """A round lantern or lamp, drawn out to tall."""
        a = np.linspace(-1.35, 1.35, 7)
        self.tube(np.asarray(at, float) + np.stack([a * 0, np.sin(a) * tall * r, a * 0], 1), r, 10, np.cos(a) ** .8)

    def bell(self, at, r):
        """A bell to touch in the air: crown, waist, flared lip and clapper."""
        P = np.array([[.62, .10], [.60, .20], [.52, .42], [.30, .52], [.0, .58], [-.30, .68], [-.50, .84], [-.60, 1.0], [-.64, .96], [-.52, .70]])
        self.tube(np.asarray(at, float) + np.stack([P[:, 0] * 0, P[:, 0], P[:, 0] * 0], 1) * 1.5 * r, 1.15 * r, 16, P[:, 1], cap=False)
        self.ball(np.asarray(at, float) - [0, .95 * r, 0], .22 * r, 8)
        t = np.linspace(0, 2 * np.pi, 11)
        self.tube(np.asarray(at, float) + np.stack([np.cos(t) * .2, 1.12 + np.sin(t) * .2, t * 0], 1) * r, .055 * r, 6)

    def plate(self, pts):
        """A flat many-sided shape, as a fan."""
        p = np.asarray(pts, float)
        self.add(np.concatenate([p, [p.mean(0)]]), [[k, (k + 1) % len(p), len(p)] for k in range(len(p))])

    def ball(self, at, r, n=10, squash=1.0):
        a, b = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1))
        G = np.stack([at[0] + r * np.cos(b) * np.cos(a), at[1] + squash * r * np.sin(b), at[2] + r * np.cos(b) * np.sin(a)], -1)
        i = np.arange(G.shape[0] * n).reshape(-1, n)
        self.add(G, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4))

    def put(self, name, material, smooth=False):
        if self.v:
            return mesh(name, np.concatenate(self.v), np.concatenate(self.f), material, smooth)


# ---- surfaces --------------------------------------------------------------
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def plain(name, col, rough=.7, emit=0.0, alpha=1.0, metal=0.0):
    m, n, l, b = _nodes(name)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = .3
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def _math(n, l, op, a, b=0.0, c=None):
    q = n.new("ShaderNodeMath")
    q.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if hasattr(v, "links"):
            l.new(v, q.inputs[i])
        else:
            q.inputs[i].default_value = v
    return q.outputs[0]


def _noise(n, l, scale, stretch=(1, 1, 1), detail=2.0):
    t, mp, q = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = stretch
    q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = scale, detail
    l.new(t.outputs["Object"], mp.inputs[0])
    l.new(mp.outputs[0], q.inputs["Vector"])
    return q.outputs[0]


def _attr(n, tag):
    a = n.new("ShaderNodeAttribute")
    a.attribute_name = tag
    return a


def _bump(n, l, height, distance, before=None, strength=1.0):
    q = n.new("ShaderNodeBump")
    q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = strength, distance
    l.new(height, q.inputs["Height"])
    if before is not None:
        l.new(before, q.inputs["Normal"])
    return q.outputs["Normal"]


def snow(name, glow=False, track=.80):
    """Points carry col, lane (metres to the side of the nearest route), groom (0 to 1) and, with lava, glow. The ridges, tracks and drifts are what a tiled detail texture does in the headset."""
    m, n, l, b = _nodes(name)
    M = lambda *a: _math(n, l, *a)
    lane, groom, col = _attr(n, "lane").outputs["Fac"], _attr(n, "groom").outputs["Fac"], _attr(n, "col").outputs["Color"]
    pos = n.new("ShaderNodeSeparateXYZ")
    l.new(n.new("ShaderNodeTexCoord").outputs["Object"], pos.inputs[0])
    z = pos.outputs["Y"]
    ridge = M("MULTIPLY", M("SINE", M("MULTIPLY", lane, 2 * math.pi / .34)), groom)  # the ribs the snow groomer leaves
    worn = None
    for amp, wave, at, turn in ((2.2, 23, -1.6, 0.0), (1.7, 31, 1.3, 2.0), (3.1, 41, .3, 4.1), (1.2, 19, 3.0, 1.0)):  # riders before you
        path = M("ADD", M("MULTIPLY", M("SINE", M("ADD", M("DIVIDE", z, wave / 6.283), turn)), amp), at)
        d = M("DIVIDE", M("ABSOLUTE", M("SUBTRACT", lane, path)), .17)
        g = M("SUBTRACT", 1.0, M("MINIMUM", d, 1.0))
        worn = g if worn is None else M("MAXIMUM", worn, g)
    worn = M("MULTIPLY", worn, M("MINIMUM", M("MULTIPLY", groom, 2.0), 1.0))
    drift = _noise(n, l, .16, (1, .45, 1), 3)
    ripple = _noise(n, l, 1.1, (.45, 2.2, 1), 2)
    rough = M("SUBTRACT", 1.0, groom)
    nm = _bump(n, l, drift, .9)
    nm = _bump(n, l, M("MULTIPLY", ripple, rough), .16, nm)
    nm = _bump(n, l, _noise(n, l, 9, (1, 1, 1), 2), .018, nm)
    nm = _bump(n, l, ridge, .010, nm)
    nm = _bump(n, l, M("SUBTRACT", 0.0, worn), .07, nm)
    bw = n.new("ShaderNodeRGBToBW")  # bare rock: broken layers and cracks instead of smooth snow
    l.new(col, bw.inputs[0])
    bare = M("MINIMUM", M("MAXIMUM", M("MULTIPLY", M("SUBTRACT", .42, bw.outputs[0]), 5.5), 0.0), 1.0)
    layer, chip = _noise(n, l, .20, (.45, .45, 2.6), 6), _noise(n, l, .9, (1, 1, 1.6), 4)
    nm = _bump(n, l, M("MULTIPLY", M("ADD", M("MULTIPLY", layer, 3.0), chip), bare), 1.1, nm)
    l.new(nm, b.inputs["Normal"])
    shade = n.new("ShaderNodeMix")
    shade.data_type, shade.blend_type = "RGBA", "MULTIPLY"
    shade.inputs["Factor"].default_value = 1
    tone = M("ADD", M("SUBTRACT", 1.0, bare), M("MULTIPLY", bare, M("MAXIMUM", M("ADD", M("MULTIPLY", M("SUBTRACT", layer, .5), 4.2), 1.0), .25)))
    grey = n.new("ShaderNodeCombineColor")
    for k in range(3):
        l.new(tone, grey.inputs[k])
    l.new(col, shade.inputs[6])
    l.new(grey.outputs[0], shade.inputs[7])
    col = shade.outputs[2]
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    l.new(M("MULTIPLY", worn, .9), mix.inputs["Factor"])
    l.new(col, mix.inputs[6])
    mix.inputs[7].default_value = (track * .92, track * .97, track * 1.08, 1)
    l.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .62
    b.inputs["Specular IOR Level"].default_value = .35
    if glow:
        l.new(_attr(n, "glow").outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.8
    return m


def skin(name, col, dark=.6, scale=.5, stretch=(1, 1, 1), depth=.25, rough=.85, emit=0.0):
    """Bark, concrete, rock or ice: one colour, broken up by noise, with relief."""
    m, n, l, b = _nodes(name)
    q = _noise(n, l, scale, stretch, 5)
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .35, .65
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*[c * dark for c in col], 1), (*col, 1)
    l.new(q, ramp.inputs[0])
    l.new(ramp.outputs[0], b.inputs["Base Color"])
    l.new(_bump(n, l, q, depth), b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        l.new(ramp.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def lava(name, power=2.6):
    """Glowing rock with a dark crust that breaks into plates."""
    m, n, l, b = _nodes(name)
    t, mp, v = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = .38
    mp.inputs["Scale"].default_value = (1, .55, 1)
    l.new(t.outputs["Object"], mp.inputs[0])
    warp = n.new("ShaderNodeVectorMath")
    q = n.new("ShaderNodeTexNoise")
    q.inputs["Scale"].default_value = .5
    l.new(mp.outputs[0], q.inputs["Vector"])
    l.new(mp.outputs[0], warp.inputs[0])
    l.new(q.outputs["Color"], warp.inputs[1])
    l.new(warp.outputs[0], v.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, .30, .02, 1)
    e[1].position, e[1].color = .30, (.012, .004, .003, 1)
    k = e.new(.12)
    k.color = (.85, .07, .003, 1)
    l.new(v.outputs["Distance"], ramp.inputs[0])
    l.new(ramp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = power
    b.inputs["Base Color"].default_value = (.03, .02, .02, 1)
    return m


def crag(name, tint=(1, 1, 1), lift=0.0):
    """The Village Run's rock and ice picture. tint only reaches the bare rock, the snow on it stays white."""
    m, n, l, b = _nodes(name)
    im, nm = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage")
    im.image, nm.image = bpy.data.images.load(str(ART / "Crag.png"), check_existing=True), bpy.data.images.load(str(ART / "CragN.png"), check_existing=True)
    nm.image.colorspace_settings.name = "Non-Color"
    bw, k = n.new("ShaderNodeRGBToBW"), n.new("ShaderNodeMapRange")
    k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = .28, .55
    l.new(im.outputs[0], bw.inputs[0])
    l.new(bw.outputs[0], k.inputs[0])
    mix, mul = n.new("ShaderNodeMix"), n.new("ShaderNodeMix")
    mix.data_type = mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1
    l.new(im.outputs[0], mul.inputs[6])
    mul.inputs[7].default_value = (*tint, 1)
    l.new(k.outputs[0], mix.inputs["Factor"])
    l.new(mul.outputs[2], mix.inputs[6])
    l.new(im.outputs[0], mix.inputs[7])
    l.new(mix.outputs[2], b.inputs["Base Color"])
    q = n.new("ShaderNodeNormalMap")
    l.new(nm.outputs[0], q.inputs["Color"])
    l.new(q.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .75
    if lift:  # light that comes through the ice
        l.new(mix.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = lift
    return m


def cards(name, file, tint=(1, 1, 1), emit=0.0, soft=False):
    """A picture with holes: firs, far mountains."""
    m, n, l, b = _nodes(name)
    im = n.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(ART / file), check_existing=True)
    mul = n.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1
    l.new(im.outputs[0], mul.inputs[6])
    mul.inputs[7].default_value = (*tint, 1)
    l.new(mul.outputs[2], b.inputs["Base Color"])
    alpha = im.outputs["Alpha"]
    if soft:  # the picture fades out at its sides and at its foot, so no card shows its edge
        uv = n.new("ShaderNodeSeparateXYZ")
        l.new(n.new("ShaderNodeUVMap").outputs[0], uv.inputs[0])
        M = lambda *q: _math(n, l, *q)
        side = M("MINIMUM", M("MULTIPLY", M("SUBTRACT", .5, M("ABSOLUTE", M("SUBTRACT", uv.outputs[0], .5))), 6.0), 1.0)
        foot = M("MINIMUM", M("MAXIMUM", M("MULTIPLY", M("SUBTRACT", M("FRACT", M("MULTIPLY", uv.outputs[1], 3.0)), .05), 5.0), 0.0), 1.0)
        alpha = M("MULTIPLY", M("MULTIPLY", alpha, side), foot)
    l.new(alpha, b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = .9
    b.inputs["Specular IOR Level"].default_value = .05
    if emit:
        l.new(mul.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ---- the Village Run's pieces ----------------------------------------------
class Rocks:
    def __init__(self, s, seed=12):
        self.s, self.rng = s, np.random.default_rng(seed)
        self.v, self.f, self.uv, self.n, self.busy = [], [], [], 0, []
        self.thin = False  # on while loose rocks are scattered; landmarks are always placed

    def put(self, name, x, z, yaw, size, sink=0.0, y=None):
        """Past 6,000 triangles of rock in a 100 m piece the middle version is used, past 10,000 loose rocks are left out: the Village Run has 6,000 to 8,600.
        yaw in degrees: 0 looks down the mountain. The foot sinks until it is under the snow all round."""
        used = COUNT.get("rocks", {}).get(int((z - 20) // 100), [0, 0])[0]
        if self.thin and used > 10000:
            return
        k = np.broadcast_to(np.asarray(size, float), 3)
        a = math.radians(yaw)
        R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        v = PIECE[name + "_v"] * k @ R.T
        if y is None:
            foot = PIECE[name + "_v"][:, 1] < PIECE[name + "_v"][:, 1].min() + .8
            gx, gz = v[foot, 0] + x, np.clip(v[foot, 2] + z, self.s.Z0, self.s.Z1 + 30)
            y = min(float(np.min(self.s.terrain(gx, gz) - v[foot, 1])) + .3 * k[1], float(self.s.terrain(x, z)) + 1.0)
        full, small = name, float(k[0]) < (.3 if name.startswith("boulder") else .5)
        name += "_far" if small or self.thin and used > 6000 else ""  # small stones wear the lighter version at every distance
        if name != full:
            v = PIECE[name + "_v"] * k @ R.T
        f = PIECE[name + "_f"]
        self.v.append(v + [x, y - sink, z])
        self.f.append(f + self.n)
        self.uv.append(PIECE[name + "_uv"].reshape(-1, 2))
        self.n += len(v)
        self.busy.append((x, z, 6 * float(k[0])))
        count("rocks", z, len(f), len(PIECE[full + "_dist_f"]))

    def done(self, name, material):
        if self.v:
            mesh(name, np.concatenate(self.v), np.concatenate(self.f), material, True, np.concatenate(self.uv))


def firs(name, at, high, material, rng):
    """Two crossed cards each, one of four firs from the picture's four columns."""
    at, high = np.asarray(at, float).reshape(-1, 3), np.asarray(high, float)
    if not len(at):
        return
    V, U = [], []
    for (x, y, z), h in zip(at, high):
        k, a = rng.integers(0, 4), rng.uniform(0, math.pi)
        w = h * .5 * rng.uniform(.9, 1.1)
        for t in (a, a + math.pi / 2):
            c, q = math.cos(t) * w / 2, math.sin(t) * w / 2
            V.append([[x - c, y, z - q], [x + c, y, z + q], [x + c, y + h, z + q], [x - c, y + h, z - q]])
            u = k / 4
            U.append([[u + .003, .01], [u + .247, .01], [u + .247, .995], [u + .003, .995]])
        count("trees", z, 12, 4)
    mesh(name, np.reshape(V, (-1, 3)), np.arange(len(V) * 4).reshape(-1, 4), material, uv=np.reshape(U, (-1, 2)))


# ---- arches and signs, each one continuous form ----------------------------
def trim(lit):
    """The Village Run's picture sheet times the tint of each face, as its own arches use it. lit: how much a sign shines at night."""
    m, n, l, b = _nodes("trim")
    t, c, x = n.new("ShaderNodeTexImage"), _attr(n, "tint"), n.new("ShaderNodeMix")
    t.image = bpy.data.images.load(str(ART / "Trim.png"), check_existing=True)
    t.image.alpha_mode = "NONE"
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs["Factor"].default_value = 1
    l.new(t.outputs[0], x.inputs[6])
    l.new(c.outputs["Color"], x.inputs[7])
    l.new(x.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .55
    if lit:
        l.new(x.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = lit
    return m


def geo(name, g, material):
    """A meshkit.Geo as one mesh."""
    for k in sorted({len(f) for f in g.f}):  # one mesh per number of corners
        F = [i for i, f in enumerate(g.f) if len(f) == k]
        v = np.array([g.v[q] for i in F for q in g.f[i][::-1]])
        uv = np.array([q for i in F for q in g.uv[i][::-1]])
        mesh(name, v, np.arange(len(v)).reshape(-1, k), material, False, uv, tint=np.repeat(np.array([g.tint[i] for i in F]), k, 0))


def _loop(n, m):
    """Faces of a closed tube: n stations of m points."""
    i = np.arange(n * m).reshape(n, m)
    return np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)


def _outline(k, r, n=32):
    """Disc, diamond or square with rounded corners, as n points."""
    a = np.arange(n) / n * 2 * np.pi
    if k == 0:
        return np.stack([np.cos(a), np.sin(a)], 1) * r
    p = 5.0  # a superellipse: a square whose corners are round
    q = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / p), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / p)], 1) * r * .92
    if k == 1:
        c = math.sqrt(.5)
        q = q @ np.array([[c, c], [-c, c]])
    return q


class Signs:
    """Route signs: one turned form each, a raised rim round a sunken coloured face, a bracket that grows out of the post, snow on the upper edge."""

    def __init__(self):
        self.rim, self.face, self.cap = Heap(), [Heap(), Heap(), Heap()], Heap()

    def put(self, at, k, r, post=None, n=None):
        at = np.asarray(at, float)
        n = n or (36 if r > .8 else 20)
        o = _outline(k, r, n)
        ring = lambda s, z: np.concatenate([o * s, np.full((n, 1), z)], 1) + at
        t = r * .16
        prof = [(1.0, t), (1.13, t * .8), (1.19, t * .2), (1.19, -t * .4), (1.13, -t * .95), (1.05, -t), (.99, -t * .7), (.97, -t * .35)]  # back, round over the edge, into the sunken face
        V = [ring(s, z) for s, z in prof]
        self.rim.add(np.concatenate(V), _loop(len(V), n))
        self.rim.add(np.concatenate([V[0], [at + [0, 0, t]]]), [[(j + 1) % n, j, n] for j in range(n)])
        F = [ring(.975, -t * .35), ring(.6, -t * .55), np.repeat([at + [0, 0, -t * .62]], n, 0)]
        self.face[k].add(np.concatenate(F), _loop(3, n))
        up = o[:, 1] > r * (.30 if k != 2 else .62)
        i = np.flatnonzero(up)
        i = i[np.argsort(-o[i, 0])]
        c = np.stack([np.interp(np.linspace(0, len(i) - 1, 12), np.arange(len(i)), o[i, q]) for q in (0, 1)], 1) * 1.17
        e = np.sin(np.linspace(0, np.pi, 12)) ** .6
        self.cap.tube(np.concatenate([c, np.zeros((12, 1))], 1) + at + [0, .02 * r, 0], r * .20, 8, np.maximum(e, .08), .8)
        if post is not None:  # the post runs up behind and splits into a short curved neck
            low = np.asarray(post, float)
            neck = at + [0, 0, t * 1.6]
            q = np.linspace(0, 1, 9)[:, None]
            bow = low + (neck - low) * q + np.array([0, 0, 1.0]) * r * .35 * np.sin(np.pi * q ** 4)
            w = max(.045, r * .09)
            self.rim.tube(np.concatenate([bow, [neck - [0, 0, t]]]), w, 8, np.concatenate([1.4 - .4 * q[:, 0], [1.5]]))

    def done(self, mats, back, snow_mat):
        self.rim.put("sign rims", back, True)
        self.cap.put("sign snow", snow_mat, True)
        for h, m in zip(self.face, mats):
            h.put("sign face", m, True)
