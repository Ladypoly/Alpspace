"""What the acts share (the big things riders set off on their way down): modelling helpers, one texture per mountain, motion worked out frame by frame,
the file tools/ActBuild.cs reads, and pictures from the rider's eye. Runs in Blender. Every act is a script of its own: tools/act_<map>.py.

Space: Unity's, in straight metres of the mountain (x right, y up, z down the run), seen from the act's own origin. Models are made in Blender's (x, z, y).
A bone is one stiff piece: place, scale and turn per frame. A vertex hangs on one bone, or between two (the whale). ActBuild bends the bones' places, so an act follows the winding mountain."""
import bpy, bmesh, json, math, os, struct, sys
import numpy as np
from mathutils import Matrix, Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/output/acts/'
sys.path.insert(0, ROOT + '/tools')
try: import scipy.spatial
except ImportError: import types; sys.modules['scipy'] = types.ModuleType('scipy'); sys.modules['scipy.spatial'] = m_ = types.ModuleType('scipy.spatial'); m_.cKDTree = None  # Blender has none; only bend.py's way back needs it
import bend as bending
rng = np.random.default_rng(11)

# --- sums ---
def quat(axis, deg):
    a = np.asarray(axis, float); a = a / max(np.linalg.norm(a), 1e-9); h = np.radians(np.asarray(deg, float)) / 2; return np.concatenate([a * np.sin(h)[..., None], np.cos(h)[..., None]], -1)
def qmul(a, b):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); v = a[..., 3:] * b[..., :3] + b[..., 3:] * a[..., :3] + np.cross(a[..., :3], b[..., :3]); return np.concatenate([v, a[..., 3:] * b[..., 3:] - (a[..., :3] * b[..., :3]).sum(-1, keepdims=True)], -1)
def qrot(q, v): u = q[..., :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:] * v)
def qmat(m):  # from a turn matrix whose columns are x, y, z; m: (...,3,3)
    m = np.asarray(m, float); out = np.zeros(m.shape[:-2] + (4,))
    for i in np.ndindex(m.shape[:-2]):
        M = m[i]; t = [1 + M[0, 0] - M[1, 1] - M[2, 2], 1 - M[0, 0] + M[1, 1] - M[2, 2], 1 - M[0, 0] - M[1, 1] + M[2, 2], 1 + M[0, 0] + M[1, 1] + M[2, 2]]; j = int(np.argmax(t)); s = math.sqrt(max(t[j], 1e-12)) / 2; f = .25 / s; a, b, c = M[1, 0] + M[0, 1], M[0, 2] + M[2, 0], M[2, 1] + M[1, 2]; x, y, z = M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]
        out[i] = [(s, a * f, b * f, x * f), (a * f, s, c * f, y * f), (b * f, c * f, s, z * f), (x * f, y * f, z * f, s)][j]
    return out
def look(ahead, up=(0, 1, 0)):  # z along ahead
    z = np.asarray(ahead, float); z = z / np.maximum(np.linalg.norm(z, axis=-1, keepdims=True), 1e-9); x = np.cross(np.broadcast_to(np.asarray(up, float), z.shape), z); x /= np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); return qmat(np.stack([x, np.cross(z, x), z], -1))
def along(d, up=(0, 1, 0)):  # x along d, y as near to up as that lets it
    x = np.asarray(d, float) / np.linalg.norm(d); z = np.cross(x, up); z /= np.linalg.norm(z); return qmat(np.stack([x, np.cross(z, x), z], -1))
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pop(t, t0, dur=.5, over=.18): a = np.clip((np.asarray(t, float) - t0) / dur, 0, 1); return a * a * (3 - 2 * a) + over * np.sin(a * math.pi) * a  # grows from nothing, a little too far, and back
G = 9.81

# the snow of a mountain, straight metres
class Snow:
    def __init__(self, name):
        d = np.load(OUT + name + '.npz'); self.x, self.z, self.h, self.top, self.roof, self.line = [d[k] for k in ('x', 'z', 'ground', 'top', 'roof', 'line')]
    def __call__(self, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); u = np.clip((x - self.x[0]) / 2, 0, len(self.x) - 1.001); v = np.clip((z - self.z[0]) / 2, 0, len(self.z) - 1.001); i, j = v.astype(int), u.astype(int); a, b = v - i, u - j; h = self.h
        return (h[i, j] * (1 - b) + h[i, j + 1] * b) * (1 - a) + (h[i + 1, j] * (1 - b) + h[i + 1, j + 1] * b) * a
    def mid(self, z): return np.interp(z, self.line[:, 2], self.line[:, 0])

# --- models: everything by script, in Blender's space ---
def obj(name, bm=None, mat=None, smooth_=True):
    me = bpy.data.meshes.new(name)
    if bm: bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in (mat if isinstance(mat, (list, tuple)) else [mat] if mat else []): me.materials.append(m)
    if smooth_: me.shade_smooth()
    return o
def lathe(profile, seg=24, caps=True):  # profile: (radius, height) from the bottom up, round z
    bm = bmesh.new(); rings = []
    for r, h in profile:
        if r < 1e-5: rings.append([bm.verts.new((0, 0, h))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]; q = [v for k, v in enumerate(q) if v not in q[:k]]
            if len(q) > 2: bm.faces.new(q)
    if caps:
        for r, f in ((rings[0], True), (rings[-1], False)):
            if len(r) > 1: bm.faces.new(r[::-1] if f else r)
    return bm
def tube(points, radii, seg=12, caps=True, flat=1., up=(0, 0, 1)):  # a skin round a line of points
    P = [Vector(p) for p in points]; bm = bmesh.new(); rings = []; u = Vector(up); last = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = t.cross(u); s = s.normalized() if s.length > 1e-3 else (last or Vector((1, 0, 0))); last = s; n = s.cross(t); r = radii[i] if hasattr(radii, '__len__') else radii
        rings.append([bm.verts.new(p + s * (r * math.cos(2 * math.pi * k / seg)) + n * (r * flat * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if caps: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def box(size, at=(0, 0, 0), bevel=.03, seg=2, turn=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.6, affect='EDGES')
    m = Matrix.Translation(at) @ (turn.to_4x4() if turn else Matrix()); bmesh.ops.transform(bm, matrix=m, verts=bm.verts); return bm
def plate(outline, depth, bevel=.02, seg=1):  # an outline in x and z, given a depth along y
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in outline]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-5], offset=bevel, segments=seg, affect='EDGES')
    return bm
def chunk(size, seed, rough=.25, cuts=14):  # a broken piece: a hull with real flat breaks
    r = np.random.default_rng(seed); p = r.normal(size=(cuts, 3)); p = p / np.linalg.norm(p, axis=1)[:, None] * (1 - rough * r.random(cuts))[:, None] * np.asarray(size) / 2; bm = bmesh.new()
    for q in p: bm.verts.new(q)
    h = bmesh.ops.convex_hull(bm, input=bm.verts); gone = [v for v in set(h['geom_interior'] + h['geom_unused']) if isinstance(v, bmesh.types.BMVert)]
    if gone: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(8), verts=bm.verts, edges=bm.edges); return bm
def shift(o, at=(0, 0, 0), turn=None, scale=1.):
    m = Matrix.Translation(at) @ (turn.to_4x4() if turn else Matrix()) @ Matrix.Diagonal((*((scale,) * 3 if np.isscalar(scale) else scale), 1)); o.data.transform(m); return o
def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; return o
def join(name, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); parts[0].name = parts[0].data.name = name; return parts[0]
def modify(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items(): setattr(m, k, v)
    pick(o); bpy.ops.object.modifier_apply(modifier=m.name); return o
def flat(o, angle=35):  # hard where it is an edge
    pick(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle)); [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(o.modifiers)]; return o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

# --- materials that are only there to be baked: colour, and how much light of its own (alpha of the sheet) ---
def paint(name, build):  # build(helper) returns the colour, or (colour, glow)
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = N(t); r = build(n); c, g = r if isinstance(r, tuple) and len(r) == 2 else (r, 0.)
    for what, v in (('colour', c), ('glow', n.grey(g))): e = t.nodes.new('ShaderNodeEmission'); e.name = what; n.put(e.inputs[0], v)
    out = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(t.nodes['colour'].outputs[0], out.inputs[0]); return m
class N:
    def __init__(s, t): s.t = t
    def put(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if hasattr(v, '__len__') and len(v) == 3 and len(i.default_value) == 4 else v
    def node(s, kind, out=0, props=None, **ins):
        n = s.t.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in ins.items(): s.put(n.inputs[int(k[1:]) if k[0] == '_' and k[1:].isdigit() else k], v)
        return n.outputs[out]
    def grey(s, v): return s.node('CombineColor', _0=v, _1=v, _2=v)
    def at(s, scale=(1, 1, 1), turn=(0, 0, 0)): return s.node('Mapping', _0=s.node('TexCoord', 3), _2=turn, _3=scale)
    def axis(s, k): return s.node('SeparateXYZ', k, _0=s.node('TexCoord', 3))
    def noise(s, scale=5., detail=5., rough=.55, at=None, warp=0.): return s.node('TexNoise', Vector=at if at is not None else s.at(), Scale=scale, Detail=detail, Roughness=rough, Distortion=warp)
    def ramp(s, f, *stops):
        n = s.t.nodes.new('ShaderNodeValToRGB'); s.put(n.inputs[0], f); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for k, (p, c) in zip(e, stops): k.position = p; k.color = (*c, 1) if hasattr(c, '__len__') else (c, c, c, 1)
        return n.outputs[0]
    def mix(s, a, b, f, how='MIX'): return s.node('Mix', 2, dict(data_type='RGBA', blend_type=how), _0=f, _6=a, _7=b)
    def math(s, op, a, b=0.): return s.node('Math', 0, dict(operation=op), _0=a, _1=b)
    def edge(s, r=.05): return s.math('MULTIPLY', s.math('SUBTRACT', 1., s.node('VectorMath', 1, dict(operation='DOT_PRODUCT'), _0=s.node('Bevel', Radius=r), _1=s.node('NewGeometry', 1))), 6.)  # 1 on edges that wear: how far a rounded normal is from the flat one
    def up(s): return s.node('SeparateXYZ', 2, _0=s.node('NewGeometry', 1))
def snowy(n, base, much=.55): return n.mix(base, (.84, .89, .96), n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(3.), .5), .9)), (much, 0.), (min(1, much + .12), 1.)))  # snow lies on what looks up

def sheet(protos, path, size=1024, weight=None, ao=.75, reach=2., samples=48):
    """One picture for all models: colour with the dark of corners in it, own light in alpha. Leaves the UVs on the models."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; bpy.ops.object.select_all(action='DESELECT'); hidden = [o for o in sc.objects if o not in protos]
    for o in hidden: o.hide_render = True
    for o in protos:
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
        o.data.uv_layers.new(name='uv'); o.select_set(True)
    bpy.context.view_layer.objects.active = protos[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=.2, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in protos:
        w = (weight or {}).get(o.name, 1.)
        if w != 1: u = o.data.uv_layers[0].data; a = np.empty(len(u) * 2, 'f'); u.foreach_get('uv', a); u.foreach_set('uv', a * w)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=3 / size, rotate=True, scale=True); bpy.ops.object.mode_set(mode='OBJECT')
    far = 0; homes = []
    for o in protos: homes.append(o.location.copy()); o.location = (far, 0, 0); far += 60  # none may darken another
    bpy.context.view_layer.update(); got = {}; sc.world.light_settings.distance = reach
    for what in ('colour', 'glow', 'ao'):
        im = bpy.data.images.new(what, size, size, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
        for m in {m for o in protos for m in o.data.materials}:
            t = m.node_tree; k = t.nodes.get('bake') or t.nodes.new('ShaderNodeTexImage'); k.name = 'bake'; k.image = im; t.nodes.active = k
            if what != 'ao': t.links.new(t.nodes[what].outputs[0], next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0])
        sc.cycles.samples = 6 if what != 'ao' else samples; bpy.ops.object.bake(type='EMIT' if what != 'ao' else 'AO', margin=6, use_clear=True); a = np.empty(size * size * 4, 'f'); im.pixels.foreach_get(a); got[what] = a.reshape(size, size, 4)
    for o, h in zip(protos, homes): o.location = h
    for o in hidden: o.hide_render = False
    c = np.clip(got['colour'][..., :3], 0, 1); g = np.clip(got['glow'][..., :1], 0, 1); d = 1 - ao * (1 - np.clip(got['ao'][..., :1], 0, 1)); c = c * (d + (1 - d) * g); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
    im = bpy.data.images.new('sheet', size, size, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([c, g], -1).astype('f').ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im

# --- a show: pieces on bones, and soft cards ---
class Show:
    def __init__(self, seconds, fps=20): self.fps, self.n = fps, int(round(seconds * fps)) + 1; self.t = np.arange(self.n) / fps; self.seconds = seconds; self.pos, self.turn, self.home, self.v, self.nor, self.uv, self.col, self.bone, self.tri, self.count, self.mat = [], [], [], [], [], [], [], [], [], 0, []
    def bones(self, pos, scale=1., turn=(0, 0, 0, 1), home=None, light=None):  # one or many: (frames, 3) or (bones, frames, 3); home: the point where the mountain's bend is taken (parts of one thing share it); light: how bright its own light is, 1 as painted (kept as the length of the turn); returns the first one's number
        pos = np.asarray(pos, float); pos = pos[None] if pos.ndim < 3 else pos; b = len(pos); pos = np.broadcast_to(pos, (b, self.n, 3)); s = np.asarray(scale, float); s = np.broadcast_to(s, (b, self.n)); q = np.asarray(turn, float); q = np.broadcast_to(q, (b, self.n, 4)).copy()
        for k in range(1, self.n): f = (q[:, k] * q[:, k - 1]).sum(-1) < 0; q[f, k] *= -1  # the short way round between frames
        if light is not None: q = q * np.maximum(np.broadcast_to(np.asarray(light, float), (b, self.n)), .02)[..., None]
        at = len(self.pos); self.pos += list(np.concatenate([pos, s[..., None]], -1)); self.turn += list(q); self.home += list(pos if home is None else np.broadcast_to(np.asarray(home, float), pos.shape)); return at
    def put(self, o, bone, tint=(1, 1, 1), scale=1., at=(0, 0, 0), turn=(0, 0, 0, 1), second=None, glow=0., mat=0):  # second(v) -> bone a, bone b, how much b, for every vertex
        key = o.data
        if key.name not in CACHE:
            key.calc_loop_triangles(); L = len(key.loops); co = np.empty(len(key.vertices) * 3, 'f'); key.vertices.foreach_get('co', co); vi = np.empty(L, 'i'); key.loops.foreach_get('vertex_index', vi); nn = np.empty(L * 3, 'f'); key.corner_normals.foreach_get('vector', nn); uv = np.zeros(L * 2, 'f')
            if key.uv_layers: key.uv_layers[0].data.foreach_get('uv', uv)
            tt = np.empty(len(key.loop_triangles) * 3, 'i'); key.loop_triangles.foreach_get('loops', tt); co, nn, uv = co.reshape(-1, 3)[vi][:, [0, 2, 1]].astype(float), nn.reshape(-1, 3)[:, [0, 2, 1]].astype(float), uv.reshape(-1, 2).astype(float); full = np.round(np.concatenate([co * 2000, nn * 60, uv * 8000], 1)).astype(np.int64); _, i, inv = np.unique(full, axis=0, return_index=True, return_inverse=True); t = inv.ravel()[tt].reshape(-1, 3)[:, ::-1]
            CACHE[key.name] = dict(v=co[i], n=nn[i], uv=uv[i], t=t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])])
        c = CACHE[key.name]; s = np.asarray(scale, float) * np.ones(3); q = np.asarray(turn, float); v = qrot(q, c['v'] * s) + np.asarray(at, float); n = qrot(q, c['n'] / s); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); k = len(v); b = np.zeros((k, 4)); b[:, 0] = b[:, 1] = bone; b[:, 3] = glow
        if second is not None: b[:, 0], b[:, 1], b[:, 2] = second(v)
        self.v.append(v); self.nor.append(n); self.uv.append(c['uv']); self.col.append(tint(v) if callable(tint) else np.broadcast_to(np.asarray(tint, float), (k, 3))); self.bone.append(b); self.tri.append(c['t'] + self.count); self.mat.append(np.full(len(c['t']), mat)); self.count += k; return len(c['t'])
    def raw(self, v, n, uv, col, tri, bone, mat=0):
        _, i, inv = np.unique(np.round(np.concatenate([v * 1000, n * 30, uv * 4000, col * 200, bone * 100], 1)).astype(np.int64), axis=0, return_index=True, return_inverse=True); v, n, uv, col, bone, tri = v[i], n[i], uv[i], col[i], bone[i], inv.ravel()[tri]; self.v.append(v); self.nor.append(n); self.uv.append(uv); self.col.append(col); self.bone.append(bone); self.tri.append(tri + self.count); self.mat.append(np.full(len(tri), mat)); self.count += len(v)
    def arrays(self): return [np.concatenate(a) if a else np.zeros((0, w)) for a, w in ((self.v, 3), (self.nor, 3), (self.uv, 2), (self.col, 3), (self.bone, 4), (self.tri, 3))]
    def mats(self): return np.concatenate(self.mat)
    def posed(self, t):
        v, n, uv, col, b, tri = self.arrays(); f = min(max(t * self.fps, 0), self.n - 1.001); i = int(f); w = f - i; P, Q = np.array(self.pos), np.array(self.turn); p = P[:, i] * (1 - w) + P[:, i + 1] * w; q = Q[:, i] * (1 - w) + Q[:, i + 1] * w; self.shine = np.linalg.norm(q, axis=1); q = q / self.shine[:, None]; a, c = b[:, 0].astype(int), b[:, 1].astype(int)
        go = lambda k: p[k, :3] + qrot(q[k], v) * p[k, 3:]; return go(a) * (1 - b[:, 2:3]) + go(c) * b[:, 2:3], qrot(q[a], n), uv, col, b, tri.astype(int)
CACHE = {}
class Soft:
    """Cards that look at the rider: snow, steam, fire, light. glow: 0 a cloud in the sun, 1 pure light. hot: lit from below by lava. cell 3 is a soft round light."""
    def __init__(self): self.c = []; self.keep = None; self.many, self.give, self.near = 48, .48, 6.5 # cards at once; what is left of a cloud over 4 m; how big one may be where riders are
    def add(self, at, v=(0, 0, 0), t0=0., life=2., size=2., grow=6., drag=1.2, fall=0., stretch=0., glow=0., tint=(1, 1, 1), alpha=.9, cell=None, spin=None, hot=0.):
        k = len(self.c); self.c.append(dict(at=list(map(float, at)), v=list(map(float, v)), drag=float(max(drag, .01)), t0=float(t0), life=float(life), size=float(size), grow=float(grow), fall=float(fall), stretch=float(stretch), glow=float(glow), tint=list(map(float, tint)), alpha=float(alpha), cell=int(k % 3 if cell is None else cell), spin=float(rng.uniform(-.35, .35) if spin is None else spin), hot=float(hot)))
    LIES = dict(shadow=1, mark=2, shock=3, track=4); FIRST = {2: 0, 4: 1, 3: 2} # where two meet, the first of them stays and the other one fades out before it
    def lay(self, kind, at, size, t0, hit, ground, after=.5, tint=(1., .16, .01), alpha=.95, wide=None, yaw=0., n=6):
        """Laid on the snow (AlpActFlat.hlsl), no draw of its own. shadow: grows until hit; mark: strokes and a ring that closes in until hit; track: arrows down a straight strip, yaw degrees to the right, that something falls on at once; shock: runs outwards from t0 to hit. ground(x, z): heights as at has them"""
        a = math.radians(yaw)
        if kind == 'track': d = np.array([math.sin(a), math.cos(a)]) * size / 2; return self.path([at[0] - d[0], at[0] + d[0]], [at[-1] - d[1], at[-1] + d[1]], [hit, hit], ground, wide, None, after, tint, alpha, t0)
        k = int(np.clip(round(size / 1.6), 4, 14)); ex, ey = np.meshgrid(np.linspace(-1, 1, k + 1), np.linspace(-1, 1, k + 1)); one = np.ones(ex.shape); life = hit - t0 + (after if kind != 'shock' else 0)
        self.sheet(kind, at[0] + ex * size / 2, at[-1] + ey * size / 2, ex, ey, t0 * one, life * one, (hit - t0) / life * one, 0 * one, one, ground, size / 2, tint, alpha, n, (float(at[0]), float(at[-1])))
    def path(self, x, z, when, ground, wide, lead=1.4, after=.55, tint=(1., .16, .01), alpha=.9, t0=None):
        """The track of something that comes down the way x, z and is there at these seconds: one sheet from end to end, however it bends. It lights up lead seconds before (or all at once at t0) and stays as a groove for after seconds"""
        x, z, when = (np.asarray(q, float) for q in (x, z, when)); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; ok = np.r_[True, np.diff(s) > 1e-4]; x, z, when, s = x[ok], z[ok], when[ok], s[ok]; L = float(s[-1]); k = max(3, int(math.ceil(L / 1.8))); q = np.linspace(0, L, k + 1); hw = wide / 2; m = max(3, int(round(wide / 1.5)))
        soft = lambda a: np.interp(q[:, None] + np.linspace(-3, 3, 9), s, a).mean(1) if L > 40 else np.interp(q, s, a); cx, cz, w = soft(x), soft(z), np.interp(q, s, when); dx, dz = np.gradient(cx, q), np.gradient(cz, q); l = np.hypot(dx, dz); dx, dz = dx / l, dz / l; bend = np.abs(np.gradient(np.unwrap(np.arctan2(dx, dz)), q)); hw = min(hw, .85 / max(float(bend.max()), 1e-6)) # never as wide as the bend is tight: it cannot fold over itself
        ex = np.tile(np.linspace(-1, 1, m + 1), (k + 1, 1)); X, Z = cx[:, None] + ex * hw * dz[:, None], cz[:, None] - ex * hw * dx[:, None]; one = np.ones(ex.shape); W = w[:, None] * one; T = np.maximum(W - lead, 0) if t0 is None else t0 * one; end = min(4., L * .25); fade = smooth(0, end, q) * (1 - smooth(L - end, L, q)); life = W - T + after
        self.sheet('track', X, Z, ex, q[:, None] * one, T, life, (W - T) / life, np.arctan2(dx, dz)[:, None] * one, fade[:, None] * one, ground, hw, tint, alpha, 5, (cx, cz, T[:, 0], (T + life)[:, 0]))
    def sheet(self, kind, x, z, ex, ey, t0, life, hit, yaw, much, ground, hw, tint, alpha, n, mid):
        y = np.asarray(ground(x, z), float); m = np.nanmean(y); y = np.where(np.isfinite(y), y, m); f = lambda a: np.asarray(a, float).ravel()
        self.c.append(dict(lies=self.LIES[kind], at=[float(x.mean()), float(m), float(z.mean())], v=[0, 0, 0], nx=x.shape[1] - 1, ny=x.shape[0] - 1, x=f(x), z=f(z), ys=f(y), ex=f(ex), ey=f(ey), T=f(t0), L=f(life), H=f(hit), yaw=f(yaw), much=f(much), hw=float(hw), size=1., grow=1., t0=float(t0.min()), life=float((t0 + life).max() - t0.min()), spin=float(n), tint=list(map(float, tint)), alpha=float(alpha), drag=1., fall=0., stretch=0., glow=1., cell=3, hot=0., mid=mid))
    def within(self, c, x, z, a, b): # how far inside this sheet points are, where it is seen at the same time as they are (from a to b)
        if len(c['mid']) == 2: d = c['hw'] - np.hypot(x - c['mid'][0], z - c['mid'][1]); return np.where((a < c['t0'] + c['life'] - .05) & (b > c['t0'] + .05), d, -99.)
        X, Z, A, B = c['mid']; d = np.hypot(x[:, None] - X, z[:, None] - Z); i = d.argmin(1); k = np.arange(len(x)); return np.where((a < B[i] - .05) & (b > A[i] + .05), c['hw'] - d[k, i], -99.)
    def part(self):
        """Never two sheets on one another: the lesser one (FIRST; of two alike the one that strikes later) fades out over a metre before the other begins"""
        lies = [c for c in self.c if 'lies' in c and c['lies'] > 1]; rank = lambda c: (self.FIRST[c['lies']], c['t0'] + c['life'], c['at'][0]); lies.sort(key=rank); cut = 0
        for i, c in enumerate(lies):
            if 'whole' in c: continue
            c['whole'] = True; keep = np.ones(len(c['x'])); a, b = c['T'], c['T'] + c['L']
            for o in lies[:i]:
                if math.hypot(o['at'][0] - c['at'][0], o['at'][2] - c['at'][2]) > np.ptp(o['x']) + np.ptp(o['z']) + np.ptp(c['x']) + np.ptp(c['z']): continue
                keep = np.minimum(keep, 1 - smooth(-1.4, 0., self.within(o, c['x'], c['z'], a, b)))
            c['much'] = c['much'] * keep; cut += int((keep < .5).sum())
        return cut
    def flat(self, t): return [(c, np.clip((t - c['T']) / c['L'], 0, 1)) for c in self.c if 'lies' in c and 0 < t - c['t0'] < c['life']]
    def tame(self, snow, o):
        """What is thrown up stays a sight beside or ahead of the riders. The bigger a cloud or a light was meant, the more it gives way: a cloud of 14 m becomes 9, of 26 m 14.5; a light of 20 m 9, of 60 m 21. Then none may be more than about 30 degrees of the view of someone riding within nine metres of the line (the floor under it, 5 m, has the shader's near fade). Once per card."""
        o = np.asarray(o, float); was = now = 0.
        for c in self.c:
            if 'lies' in c or 'tame' in c: continue
            big = max(c['size'], c['grow']); light = c['glow'] > .5; k = 1. if big <= 4 else (4 + (big - 4) * (.30 if light else self.give)) / big; was = max(was, big)
            a = np.linspace(.03, .75, 6) * c['life']; e = (1 - np.exp(-c['drag'] * a)) / c['drag']; v = np.array(c['v']) * k ** .5; p = np.array(c['at']) + o + v * e[:, None] - np.array([0, .5, 0]) * (c['fall'] * a * a)[:, None]
            y = np.interp(p[:, 2], snow.line[:, 2], snow.line[:, 1]); gap = float(np.hypot(np.maximum(np.abs(p[:, 0] - snow.mid(p[:, 2])) - 9, 0), np.maximum(p[:, 1] - y - 4, 0)).min()); most = c.get('most', max(5. if light else self.near, .55 * gap))
            if big * k > most: k = most / big
            c['size'], c['grow'], c['v'], c['tame'] = c['size'] * k, c['grow'] * k, list(map(float, v)), True; c['stretch'] *= .9; now = max(now, big * k)
            if light and big > 6: c['alpha'] *= .80
        return was, now
    def ready(self, name, o): # before it is saved or pictured, once
        snow = Snow(name); was, now = self.tame(snow, o); less = self.thin(self.many); cut = self.part()
        if was: print(f'{name}: biggest card {was:.0f} m, now {now:.0f} m; {less} fewer, for never more than {self.many} at once; {cut} points of the sheets on the snow give way to another sheet')
    def thin(self, most=48, seconds=26., step=.1):
        """Never more than most cards at once: where they crowd, the one with the nearest companion of its own kind goes, and that one grows for both. The same for everybody, and no other random number changes."""
        def at(c, t): a = t - c['t0']; e = math.exp(-c['drag'] * a); return np.array(c['at']) + np.array(c['v']) * (1 - e) / c['drag'] - np.array([0, .5 * c['fall'] * a * a, 0])
        kind = lambda c: (round(c['glow'], 1), tuple(round(q, 1) for q in c['tint']), c.get('cell'), c['size'] < 1.2)
        out = 0
        while True:
            on = [(sum('lies' not in c and 0 < t - c['t0'] < c['life'] for c in self.c), t) for t in np.arange(0, seconds, step)]; n, t = max(on, key=lambda q: q[0])
            if n <= most: return out
            here = [c for c in self.c if 'lies' not in c and 0 < t - c['t0'] < c['life']]; pos = [at(c, t) for c in here]; best = None
            for i, a in enumerate(here):
                for j, b in enumerate(here):
                    if i == j or kind(a) != kind(b): continue
                    d = np.linalg.norm(pos[i] - pos[j]) / (a['grow'] + b['grow'] + 1) + abs(a['t0'] - b['t0']) * .5 + (.15 * (a['size'] + a['grow']) / 20) + (self.keep(pos[i]) if self.keep else 0) # small ones close to each other first, those at the front last
                    if best is None or d < best[0]: best = (d, a, b)
            if best is None: return out
            _, a, b = best; b['at'] = [float(q) for q in (np.array(a['at']) + np.array(b['at'])) / 2] if abs(a['t0'] - b['t0']) < .25 else b['at']
            if b['size'] >= 1.2: b['size'] = min(b['size'] * 1.06, b['grow'] if b['grow'] > b['size'] else 1e9); b['grow'] = min(b['grow'] * 1.06, 16.) if b['grow'] < 16 else b['grow']; b['alpha'] = min(.95, b['alpha'] * 1.04)
            self.c = [c for c in self.c if c is not a]; out += 1
    def alive(self, t):
        out = []
        for c in self.c:
            if 'lies' in c: continue
            a = t - c['t0']; u = a / c['life']
            if not 0 < u < 1: continue
            e = math.exp(-c['drag'] * a); p = np.array(c['at']) + np.array(c['v']) * (1 - e) / c['drag'] - np.array([0, .5 * c['fall'] * a * a, 0]); w = np.array(c['v']) * e - np.array([0, c['fall'] * a, 0]); s = c['size'] + (c['grow'] - c['size']) * (1 - (1 - u) ** 2.2); out.append((c, p, w, s, float(min(1, a / min(.25, c['life'] * .2)) * (1 - smooth(.35, 1, u))), u))
        return out

def save(name, origin, trigger, show, soft, danger=None, b='', **more):
    """-> Assets/Alpspace/<name>/Act/Act.bytes (a mountain's second act: b='B', ActB.bytes): a line of JSON, then the numbers it speaks of"""
    more.setdefault('seconds', show.seconds - .3); more['hits'] = danger.hits if danger else []
    d = f'{ROOT}/Assets/Alpspace/{name}/Act/'; os.makedirs(d, exist_ok=True); blob, head, at = [], dict(origin=list(map(float, origin)), **more), [0]
    def push(a, t): b = np.ascontiguousarray(a).astype(t).tobytes(); blob.append(b); r = [at[0], int(np.asarray(a).size)]; at[0] += len(b); return r
    for key, s in (('trigger', trigger), ('show', show)):
        v, n, uv, col, bo, tri = s.arrays(); m = s.mats(); tri = tri[np.argsort(m, kind='stable')]; head[key] = dict(cuts=[int((m == k).sum()) for k in range(int(m.max()) + 1)], fps=s.fps, frames=s.n, bones=len(s.pos), verts=len(v), tris=len(tri), v=push(v, '<f4'), n=push(n, '<f4'), uv=push(uv, '<f4'), col=push(col, '<f4'), bone=push(bo, '<f4'), tri=push(tri, '<i4'), pos=push(np.array(s.pos), '<f4'), turn=push(np.array(s.turn), '<f4'), home=push(np.array(s.home), '<f4'))
    soft.ready(name, origin)
    head['soft'] = [{k: push(v, '<f4') if isinstance(v, np.ndarray) else v for k, v in c.items() if k not in ('mid', 'whole', 'tame', 'most')} for c in soft.c]; j = json.dumps(head).encode(); open(d + f'Act{b}.bytes', 'wb').write(struct.pack('<i', len(j)) + j + b''.join(blob)); most = max(len(soft.alive(t)) for t in np.arange(0, show.seconds, .1)) if soft.c else 0
    print(f'{name}{b}: {len(more["hits"])} hits, {sum(2 * c["nx"] * c["ny"] for c in soft.c if "lies" in c)} tris on the snow; trigger {head["trigger"]["tris"]} tris, {head["trigger"]["bones"]} bones; show {head["show"]["tris"]} tris, {head["show"]["verts"]} verts, {head["show"]["bones"]} bones, {head["show"]["frames"]} frames; cards {len(soft.c)}, at most {most} at once'); return head

# --- pictures: on the bent mountain, as riders see it ---
class View:
    def __init__(self, name, origin):
        self.name, self.o = name, np.asarray(origin, float); self.bend = bending.load(f'{ROOT}/Assets/Alpspace/{name}') or None; self.home = np.array(self.bend(*self.o)).ravel(); self.snow = Snow(name)
    def at(self, p):  # points seen from the act's origin -> the same on the bent mountain, seen from its bent origin
        p = np.asarray(p, float); q = p.reshape(-1, 3) + self.o; return (np.stack(self.bend(q[:, 0], q[:, 1], q[:, 2]), -1) - self.home).reshape(p.shape)
    def yaw(self, p): p = np.asarray(p, float); q = p.reshape(-1, 3) + self.o; return self.bend.yaw(q[:, 0], q[:, 2]).reshape(p.shape[:-1])
    def bent(self, show):  # what ActBuild does
        P, Q, H = np.array(show.pos), np.array(show.turn), np.array(show.home); s = Show(show.seconds, show.fps); [setattr(s, k, getattr(show, k)) for k in ('v', 'nor', 'uv', 'col', 'bone', 'tri', 'count', 'mat')]; a = np.radians(self.yaw(H)) / 2; y = np.stack([0 * a, np.sin(a), 0 * a, np.cos(a)], -1); s.pos, s.turn = list(np.concatenate([self.at(H) + qrot(y, P[..., :3] - H), P[..., 3:]], -1)), list(qmul(y, Q)); return s
    def soft(self, soft):
        s = Soft()
        for c in soft.c:
            d = dict(c)
            if 'lies' in c: d['pts'] = self.at(np.stack([c['x'], c['ys'], c['z']], -1)); s.c.append(d); continue
            d['at'] = list(self.at(c['at'])); d['v'] = list(qrot(quat((0, 1, 0), float(self.yaw(np.array(c['at'])))), np.array(c['v']))); s.c.append(d)
        return s
    def world(self, kinds=('Terrain', 'Solid', 'Props', 'Rocks', 'Trees', 'Basalt', 'Mass', 'Mid'), tint=None, span=(-120, 420)):
        for k in kinds:
            p = f'{ROOT}/Assets/Alpspace/{self.name}/{self.name}{k}.fbx'
            if not os.path.exists(p): continue
            was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); new = [q for q in bpy.data.objects if q not in was]; m = bpy.data.materials.new('w' + k); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*(tint or {}).get(k, dict(Terrain=(.78, .84, .93), Trees=(.10, .16, .14), Rocks=(.32, .32, .36), Basalt=(.12, .11, .12)).get(k, (.36, .27, .22))), 1); bs.inputs['Roughness'].default_value = .85
            for q in new:
                if q.type != 'MESH': continue
                me = q.data; a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', a); w = np.array(q.matrix_world); a = a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; u = np.stack([-a[:, 0], a[:, 2], -a[:, 1]], -1) - self.o
                if u[:, 2].max() < span[0] or u[:, 2].min() > span[1]: bpy.data.objects.remove(q); continue
                me.vertices.foreach_set('co', self.at(u)[:, [0, 2, 1]].astype('f').ravel()); me.update(); q.parent = None; q.matrix_world = Matrix(); me.materials.clear(); me.materials.append(m)
                if me.has_custom_normals: pick(q); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    def eye(self, x, z, up=1.7): y = float(self.snow(x, z)); y = y if np.isfinite(y) else float(np.interp(z, self.snow.line[:, 2], self.snow.line[:, 1])); return self.at(np.array([x, y + up, z]) - self.o)
def light(sun=(1., .84, .62), sky=(.42, .52, .74), power=3.2, towards=(-0.5505, 0.4204, 0.7206), strength=.7):
    sc = bpy.context.scene; sc.world.use_nodes = True; b = sc.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = strength
    if 'sun' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['sun'])
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = power; l.data.color = sun; l.data.angle = .02; sc.collection.objects.link(l); l.rotation_euler = Vector((towards[0], towards[2], towards[1])).to_track_quat('Z', 'Y').to_euler()
SECOND = [None]  # picture of material slot 1
def shot(path, eye, at, show, soft, t, im, puffs=None, fov=80, size=(960, 540), trigger=None, tt=0., second=None):
    """What a rider at eye sees at second t."""
    sc = bpy.context.scene; made = []; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    B = lambda p: Vector((float(p[0]), float(p[2]), float(p[1]))); cam.location = B(eye); cam.rotation_euler = (B(at) - B(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); cam.data.clip_end = 3000; cam.data.clip_start = .3; sc.camera = cam
    def mesh(v, tri, uv, col, n=None, mat=None, name='x', alpha=None):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v)[:, [0, 2, 1]].tolist(), [], np.asarray(tri)[:, ::-1].tolist()); li = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv)[li].astype('f').ravel()); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((len(v), 1)) if alpha is None else np.asarray(alpha)[:, None]], 1).astype('f').ravel())
        if n is not None: me.shade_smooth(); me.normals_split_custom_set_from_vertices(np.asarray(n)[:, [0, 2, 1]].tolist())
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); made.append(o); return o
    def solid(im, key):
        m = bpy.data.materials.get(key)
        if m: m.node_tree.nodes['img'].image = im; return m
        m = bpy.data.materials.new(key); m.use_nodes = True; t_ = m.node_tree; bs = t_.nodes['Principled BSDF']; i = t_.nodes.new('ShaderNodeTexImage'); i.name = 'img'; i.image = im; a = t_.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; x = t_.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t_.links.new(i.outputs[0], x.inputs[6]); t_.links.new(a.outputs[0], x.inputs[7]); t_.links.new(x.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .38; t_.links.new(x.outputs[2], bs.inputs['Emission Color']); g = t_.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = 2.; t_.links.new(i.outputs[1], g.inputs[0]); g2 = t_.nodes.new('ShaderNodeMath'); g2.operation = 'MULTIPLY'; t_.links.new(g.outputs[0], g2.inputs[0]); t_.links.new(a.outputs[1], g2.inputs[1]); t_.links.new(g2.outputs[0], bs.inputs['Emission Strength']); return m
    for s, q in ((show, t), (trigger, tt)):
        if s is None: continue
        v, n, uv, col, b, tri = s.posed(q); ms = s.mats(); keep = np.ptp(v[tri], axis=1).max(1) > 1e-3
        for k in np.unique(ms):
            f = tri[keep & (ms == k)]
            if len(f): use, inv = np.unique(f, return_inverse=True); mesh(v[use], inv.reshape(-1, 3), uv[use], col[use], n[use], solid(im if k == 0 else SECOND[0], 'solid' if k == 0 else 'solid2'), 'show', s.shine[b[use, 0].astype(int)])
    if soft is not None:
        e = np.array(eye, float); live = sorted(soft.alive(t), key=lambda q: -np.linalg.norm(q[1] - e)); V, T, U, C, A = [], [], [], [], []
        for c, p, w, s, fade, u in live:
            d = p - e; l = np.linalg.norm(d); d = d / l; r = np.cross([0, 1, 0], d); r /= max(np.linalg.norm(r), 1e-6); up = np.cross(d, r); a = c['spin'] * u * 3; m_ = 0
            if c['stretch'] > 0: along = w - d * (w @ d); m_ = np.linalg.norm(along); up = along / max(m_, 1e-6); r = np.cross(up, d); a = 0
            x, y = r * math.cos(a) + up * math.sin(a), up * math.cos(a) - r * math.sin(a); k = len(V); hx, hy = s / 2, s / 2 + c['stretch'] * m_ / 2; cx, cy = c['cell'] % 2, c['cell'] // 2
            for q0, q1 in ((-1, -1), (-1, 1), (1, 1), (1, -1)): V.append(p + x * hx * q0 + y * hy * q1); U.append(((cx + .5 + q0 * .49) / 2, (cy + .5 + q1 * .49) / 2)); C.append(np.array(c['tint']) * (1 + 2.5 * c['glow'])); A.append(c['alpha'] * fade * float(smooth(3, 9, l) * smooth(.8 * s, 2 * s, l)))
            T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        for c, u in soft.flat(t): # only roughly: Unity draws them right
            if 'pts' not in c: continue
            k, w_, h_ = len(V), c['nx'], c['ny']; V += [p + np.array([0, .3, 0]) for p in c['pts']]; r_ = np.hypot(c['ex'], c['ey']) if c['lies'] < 4 else np.abs(c['ex']); U += [(.75, .75)] * len(r_); C += [np.array(c['tint']) * (0. if c['lies'] == 1 else 1.6)] * len(r_); A += list(np.where(c['lies'] == 4, .30 + .45 * (np.modf(c['ey'] / 6.5 + r_ * .42)[0] < .5), np.clip(1.15 - r_, 0, 1)) * c['much'] * (r_ < .97) * ((u > 0) & (u < 1)) * np.where(u < c['H'], 1, .3)); T += [q for j in range(h_) for i in range(w_) for a_ in [k + j * (w_ + 1) + i] for q in ((a_, a_ + w_ + 1, a_ + w_ + 2), (a_, a_ + w_ + 2, a_ + 1))]
        if V:
            m = bpy.data.materials.get('softm')
            if not m:
                m = bpy.data.materials.new('softm'); m.use_nodes = True; t_ = m.node_tree; t_.nodes.clear(); i = t_.nodes.new('ShaderNodeTexImage'); i.image = puffs; a = t_.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; sp = t_.nodes.new('ShaderNodeSeparateColor'); t_.links.new(i.outputs[0], sp.inputs[0]); L = t_.nodes.new('ShaderNodeMath'); L.operation = 'MULTIPLY_ADD'; L.inputs[1].default_value = .85; L.inputs[2].default_value = .30; t_.links.new(sp.outputs[1], L.inputs[0]); mu = t_.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; t_.links.new(a.outputs[0], mu.inputs[0]); t_.links.new(L.outputs[0], mu.inputs['Scale']); em = t_.nodes.new('ShaderNodeEmission'); t_.links.new(mu.outputs[0], em.inputs[0]); tr = t_.nodes.new('ShaderNodeBsdfTransparent'); mx = t_.nodes.new('ShaderNodeMixShader'); al = t_.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; t_.links.new(i.outputs[1], al.inputs[0]); t_.links.new(a.outputs[1], al.inputs[1]); t_.links.new(al.outputs[0], mx.inputs[0]); t_.links.new(tr.outputs[0], mx.inputs[1]); t_.links.new(em.outputs[0], mx.inputs[2]); o_ = t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(mx.outputs[0], o_.inputs[0]); m.surface_render_method = 'BLENDED'
            mesh(V, T, U, np.array(C), None, m, 'soft', A)
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    for o in made: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return path
def strip(paths, out, wide=3):  # several pictures in one
    ims = [bpy.data.images.load(p) for p in paths]; w, h = ims[0].size; rows = (len(ims) + wide - 1) // wide; big = np.zeros((rows * h, wide * w, 4), 'f')
    for k, i in enumerate(ims): a = np.empty(w * h * 4, 'f'); i.pixels.foreach_get(a); r = rows - 1 - k // wide; big[r * h:(r + 1) * h, (k % wide) * w:(k % wide + 1) * w] = a.reshape(h, w, 4)
    o = bpy.data.images.new('strip', wide * w, rows * h); o.pixels.foreach_set(big.ravel()); o.filepath_raw = out; o.file_format = 'JPEG'; o.save()
    for i in ims: bpy.data.images.remove(i)
    [os.remove(p) for p in paths]
def begin(): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new('w')
def puffs(): i = bpy.data.images.load(ROOT + '/Assets/Alpspace/Shaders/ActPuffs.png'); i.alpha_mode = 'CHANNEL_PACKED'; i.colorspace_settings.name = 'Non-Color'; return i
def curve(xs, ys, x):  # a smooth line through points
    xs, ys, x = map(lambda a: np.asarray(a, float), (xs, ys, x)); d = np.gradient(ys, xs); i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); h = xs[i + 1] - xs[i]; t = np.clip((x - xs[i]) / h, 0, 1); return (2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * d[i] + (3 * t ** 2 - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t ** 2) * h * d[i + 1]
def weld(S, o, pts, wide, high, ground, scale, light=None, over=0., flip=False):
    """A long thing out of one model that is 1 long in x: bent along the points (seen from the act) and lying on the ground, one skin from end to end. Each point is a bone; scale, light: per point and frame"""
    D = Show(.1); D.put(o, 0); v, n, uv, col, _, tri = D.arrays(); P = np.array(pts, float); K = len(P); up = np.array([0, 1., 0])
    if flip: v, n = v * [-1, 1, -1], n * [-1, 1, -1]
    a, b = v[:, 0] < -.499, v[:, 0] > .499; key = lambda m: np.unique(np.round(v[m][:, [2, 1]], 4), axis=0); A, B = key(a), key(b); assert len(A) == len(B), 'its two ends differ'
    for i in np.where(b)[0]: j = int(np.abs(B - v[i, [2, 1]]).sum(1).argmin()); v[i, 2], v[i, 1] = A[j]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.cross(T, up); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); wide = np.broadcast_to(np.asarray(wide, float), (K,)); first = S.bones(np.repeat(P[:, None], S.n, 1), scale, light=light); s = np.clip(v[:, 0] + .5, 0, 1)[:, None]
    for k in range(K - 1):
        mix = lambda q: q[k] * (1 - s) + q[k + 1] * s; mid = mix(P); side = mix(N_); w = wide[k] * (1 - s) + wide[k + 1] * s; p = mid + side * v[:, 2:3] * w; p[:, 1] = np.asarray(ground(p[:, 0], p[:, 2]), float) + over + v[:, 1] * high; m = mix(T) * n[:, :1] + up * n[:, 1:2] + side * n[:, 2:]; m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-6)
        bone = np.zeros((len(v), 4)); bone[:, 0], bone[:, 1], bone[:, 2] = first + k, first + k + 1, s[:, 0]; S.raw(p - mid, m, uv, col, tri.astype(int), bone)
def rings(points, mat=None, name='x', caps=True):  # points[ring][around] -> a skin
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in points]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if caps: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(name, bm, mat)
def fin(line, chord, thick, sweep=None, mat=None, name='fin', seg=10):  # a wing along a line of points; chord along x, thin along the side given by the line's own turn
    P = np.asarray(line, float); out = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); x = np.array([1., 0, 0]); x = x - t * (x @ t); x /= np.linalg.norm(x); n = np.cross(t, x); c, h = chord[i], thick[i]; a = 2 * np.pi * np.arange(seg) / seg; ex = np.cos(a); out.append([p + x * (c * (.5 * e - .0)) + n * (h * .5 * np.sin(q) * (.55 + .45 * e)) for e, q in zip(ex, a)])
    return rings(out, mat, name)
def fall(show, at, v, t0, spin=None, floor=None, gone=None, g=G, scale=1., grow=.12, bounce=.25, sink=1., lane=None, start=None, seen=None, axis=None, clear=None):
    """Pieces that fly: at, v (n,3), from second t0 (n). floor(x, z): where they come to lie, a hop or two first; there they lie until gone, then sink away. What comes down on the run, lane(x, z) true, is gone at once. start: the angle they stand at before; seen: their size until they fly. clear(x, y, z): where riders are; what would fly through there is gone just before. -> first bone"""
    n = len(at); at, v = np.asarray(at, float), np.asarray(v, float); t0 = np.broadcast_to(np.asarray(t0, float), (n,)); scale = np.broadcast_to(np.asarray(scale, float), (n,)); T, dt = show.t, 1 / show.fps; sub = 4; pos = np.zeros((n, show.n, 3)); q = np.zeros((n, show.n, 4)); s = np.zeros((n, show.n)); p, w = at.copy(), v.copy(); ax = rng.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); rate = np.asarray(spin if spin is not None else rng.uniform(120, 420, n), float) * np.ones(n); ang = rng.uniform(0, 360, n) if start is None else np.full(n, float(start)); ax = ax if axis is None else np.asarray(axis, float); down = np.full(n, 1e9)
    for k, t in enumerate(T):
        pos[:, k] = p; h = np.radians(ang) / 2; q[:, k] = np.concatenate([ax * np.sin(h)[:, None], np.cos(h)[:, None]], 1); s[:, k] = scale * (np.clip((t - t0) / grow, 0, 1) if seen is None else np.asarray(seen)[:, k])
        for _ in range(sub):
            on = (t + dt * _ / sub >= t0); w[on, 1] -= g * dt / sub; p[on] += w[on] * dt / sub; ang[on] += rate[on] * dt / sub
            if floor is not None:
                f = floor(p[:, 0], p[:, 2]); hit = on & np.isfinite(f) & (p[:, 1] < f) & (w[:, 1] < 0); down = np.where(hit, np.minimum(down, t), down); p[hit, 1] = f[hit]; w[hit, 1] *= -bounce; w[hit, 0] *= .55; w[hit, 2] *= .55; rate[hit] *= .4; low = hit & (np.abs(w[:, 1]) < 1.2); w[low] = 0; rate[low] = 0
    if lane is not None: f = smooth(0, .45, T[None] - np.where(lane(p[:, 0], p[:, 2]), down, 1e9)[:, None]); s = s * (1 - f)
    if clear is not None: c = clear(pos[..., 0], pos[..., 1], pos[..., 2]) & (T[None] > t0[:, None]); into = np.where(c.any(1), T[c.argmax(1)], 1e9)[:, None]; s = s * (1 - smooth(into - .4, into - dt, T[None]))
    if gone is not None: gone = np.broadcast_to(np.asarray(gone, float), (n,))[:, None]; f = smooth(gone, gone + 1.2, T[None]); pos[..., 1] -= f * sink * 1.5; s = s * (1 - f)
    return show.bones(pos, s, q)
def cached(P, name, bake, **kw):  # models with their UVs and the picture: baked once, then taken from the .blend
    path = f'{ROOT}/Assets/Alpspace/{name}/Act/Act.png'; os.makedirs(os.path.dirname(path), exist_ok=True)
    if bake or not os.path.exists(OUT + name + '.blend'): sheet(list(P.values()), path, **kw); bpy.ops.wm.save_as_mainfile(filepath=OUT + name + '.blend')
    else:
        keys = list(P); [bpy.data.objects.remove(o) for o in P.values()]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]
        with bpy.data.libraries.load(OUT + name + '.blend') as (a, b): b.objects = [n for n in a.objects if n in keys]
        P = {o.name: o for o in b.objects}
    for o in P.values(): o.hide_render = True
    im = bpy.data.images.load(path); im.alpha_mode = 'CHANNEL_PACKED'; return P, im
class Ride:
    """The act as it will be seen: the trigger where it stands, the rider coming down their line at a steady speed; second 0 is the moment they pass the trigger."""
    def __init__(self, name, origin, trigger, place, yaw, show, soft, im, line, tint=None, kinds=None, speed=30., span=(-160, 420), z0=None):
        soft.ready(name, origin)
        self.V = V = View(name, origin); self.im, self.line, self.speed, self.name = im, line, speed, name; self.z0 = place[2] if z0 is None else z0; V.world(tint=tint, span=span, **(dict(kinds=kinds) if kinds else {})); self.show, self.soft, self.pf = V.bent(show), V.soft(soft), puffs(); self.raw = (show, soft, trigger)
        rel = np.array(place, float) - V.o; h = V.at(rel); y = yaw + float(V.yaw(rel)); t = Show(trigger.seconds, trigger.fps); [setattr(t, k, getattr(trigger, k)) for k in ('v', 'nor', 'uv', 'col', 'bone', 'tri', 'count', 'mat')]; q = quat((0, 1, 0), y); P = np.array(trigger.pos); t.pos = list(np.concatenate([qrot(q, P[..., :3]) + h, P[..., 3:]], -1)); t.turn = list(qmul(q, np.array(trigger.turn))); self.trigger, self.home, self.yaw = t, h, y
    def x(self, z): return self.line(z) if callable(self.line) else self.line
    def pics(self, times, out, up=2.2, fov=90, ahead=45, wide=3, size=(960, 600), lift=11.):
        a = []
        for i, t in enumerate(times): z = self.z0 + self.speed * t; a.append(shot(OUT + f'_{self.name}{i}.jpg', self.V.eye(self.x(z), z, up), self.V.eye(self.x(z + ahead), z + ahead, lift), self.show, self.soft, t, self.im, self.pf, fov, size, self.trigger, max(t, 0)))
        strip(a, OUT + out, wide)
    def from_(self, eye, at, t, path, fov=60, size=(960, 540)): return shot(path, self.V.at(np.array(eye, float)), self.V.at(np.array(at, float)), self.show, self.soft, t, self.im, self.pf, fov, size, self.trigger, max(t, 0))
def studio(name, trigger, show, soft, im, views, wide=2):  # pieces by themselves: (which, eye, at, second, fov)
    hid = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render]; pf = puffs(); a = []
    for o in hid: o.hide_render = True
    for i, (which, eye, at, t, fov) in enumerate(views): a.append(shot(OUT + f'_s{name}{i}.jpg', eye, at, show if 's' in which else None, soft if 'c' in which else None, t, im, pf, fov, (960, 540), trigger if 't' in which else None, t))
    strip(a, OUT + f'{name}_near.jpg', wide)
    for o in hid: o.hide_render = False

def caster(name, kinds, o, span):  # what lies below a point of the straight mountain: feel(x, z, from height) -> y, all seen from o
    from mathutils.bvhtree import BVHTree
    V, F, n = [], [], 0
    for k in kinds:
        was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{ROOT}/Assets/Alpspace/{name}/{name}{k}.fbx')
        for q in [q for q in bpy.data.objects if q not in was]:
            if q.type == 'MESH':
                me = q.data; a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', a); w = np.array(q.matrix_world); a = a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; u = np.stack([-a[:, 0], a[:, 2], -a[:, 1]], -1) - o
                if u[:, 2].max() > span[0] and u[:, 2].min() < span[1]: V += u.tolist(); F += [[i + n for i in f.vertices] for f in me.polygons]; n += len(u)
            bpy.data.objects.remove(q)
    t = BVHTree.FromPolygons(V, F)
    def feel(x, z, top): h = t.ray_cast(Vector((x, top, z)), Vector((0, -1, 0)), 60); return h[0].y if h[0] else float('nan')
    return feel

# --- what gets in the way ---
class Danger:
    """Where the show strikes, for page/src/hazard.ts: round things that move, sampled out of the same places as the picture. at: the act's origin; ring: x, z of the trigger's ring."""
    GRACE, SLACK, HEAD, STILL = 3., 3.5, 2., 4.
    def __init__(self, name, origin, ring, snow):
        self.name, self.o, self.ring, self.snow, self.hits, self.warn = name, np.asarray(origin, float), ring, snow, [], []; c = json.load(open(f'{ROOT}/Assets/Alpspace/{name}/course.json')); self.half = np.array(c['halfWidth'], float); self.finish, self.start = c['finish'], c['start']
    def add(self, t, pos, r, t0, t1, say, warned, high=None, push=7.5, deep=0., drain=0., every=.2):
        """pos: (len(t), 3) or one place, seen from the origin; counts from t0 to t1. warned: the second its place is first shown. push: m/s away from it, or (across, down the run)"""
        pos = np.asarray(pos, float); pos = np.broadcast_to(pos, (len(t), 3)) if pos.ndim == 1 else pos; still = np.ptp(pos, axis=0).max() < .05; k = max(2, int(math.ceil((t1 - t0) / every - 1e-6)) + 1) if not still else 2; q = np.linspace(t0, t1, k); p = np.stack([np.interp(q, t, pos[:, i]) for i in range(3)], -1) + self.o
        assert np.isfinite(p).all(), f'{say} at {t0}: no ground there {p[0]}'
        assert t0 - warned >= 1.2 - 1e-6, f'{say} at {t0}: only {t0 - warned:.2f} s before'; h = dict(every=round((t1 - t0) / (k - 1), 4), r=round(float(r), 2), high=round(float(r + .5 if high is None else high), 2), p=np.round(p, 1).tolist(), push=push if np.isscalar(push) else list(push), say=say); h['from'] = round(float(t0), 3)
        if deep: h['deep'] = deep
        if drain: h['drain'] = drain
        self.hits.append(h); self.warn.append(t0 - warned)
    def at(self, h, t):
        k = (t - h['from']) / h['every']; n = len(h['p']) - 1
        if k < 0 or k > n: return None
        i = min(int(k), n - 1); a, b = np.array(h['p'][i]), np.array(h['p'][i + 1]); return a + (b - a) * (k - i)
    def free(self): # the widest way past, at every moment and every metre of the run something is on
        L = self.snow.line; worst = (999., 0, 0); end = max(h['from'] + h['every'] * (len(h['p']) - 1) for h in self.hits)
        for t in np.arange(0, end, .1):
            on = [(self.at(h, t), h['r'] + .6) for h in self.hits]; on = [(p, r) for p, r in on if p is not None]
            for z in {round(p[2] + d * r) for p, r in on for d in (-.7, 0, .7)}:
                m, w = np.interp(z, L[:, 2], L[:, 0]), np.interp(z, L[:, 2], self.half); lo, best = m - w, 0.
                for a, b in sorted((p[0] - math.sqrt(r * r - (z - p[2]) ** 2), p[0] + math.sqrt(r * r - (z - p[2]) ** 2)) for p, r in on if abs(z - p[2]) < r): best = max(best, a - lo); lo = max(lo, b)
                worst = min(worst, (max(best, m + w - lo), round(float(t), 1), z))
        return worst
    def ride(self, speed, late, aside): # one who never dodges, on the line: how often they are hit, how often it was close
        L = self.snow.line; z0 = self.ring[1]; hits = close = 0; last = -9.; near = {}; dt = .1
        for k in range(400):
            t = k * dt; z = z0 + (t - late) * speed; seen = set()
            if z > self.finish - 100: break
            if z < self.start + 80: continue
            f = float(smooth(0, 60, abs(z - z0))); x = self.ring[0] * (1 - f) + (np.interp(z, L[:, 2], L[:, 0]) + (aside if z > z0 else 0)) * f; y = float(self.snow(x, z)); got = False
            for i, h in enumerate(self.hits):
                p = self.at(h, t)
                if p is None: continue
                gap = math.hypot(x - p[0], z - p[2]) - h['r']; dy = y - p[1]
                if gap > self.SLACK or not -h['r'] - 5 <= dy <= h['high'] + 12: continue
                if gap <= 0 and -h['r'] - self.HEAD <= dy <= h['high']:
                    if t - last > self.GRACE: hits += 1; last = t; got = True; near = {}
                    continue
                seen.add(i); near[i] = 1
            for i in [i for i in near if i not in seen]:
                del near[i]
                if t - last > self.GRACE: close += 1
        return hits, close
    def report(self):
        w = self.free(); lanes = (-14, -10, -6, -3, 0, 3, 6, 10, 14); own = [self.ride(v, 0, a) for v in (22, 27, 32, 37) for a in lanes]; after = [self.ride(v, d, a) for v in (22, 27, 32) for d in (1., 1.5, 2, 2.5, 3, 4, 5, 6) for a in lanes]
        print(f'{self.name}: {len(self.hits)} hazards, announced {min(self.warn):.1f} s or more before; narrowest way past {w[0]:.1f} m (second {w[1]}, z {w[2]}); who set it off and never dodges: {100 * np.mean([h > 0 for h, _ in own]):.0f}% hit, {np.mean([c for _, c in own]):.1f} close calls; 1 to 6 s behind: {100 * np.mean([h > 0 for h, _ in after]):.0f}% hit, {np.mean([c for _, c in after]):.1f} close'); assert w[0] >= 8, 'no way past'

def reach(o): # how far a model goes from its middle
    v = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', v); return float(np.percentile(np.linalg.norm(v.reshape(-1, 3), axis=1), 90))
def FRONT(places, z0, put): return [(z0 + put[k][0], put[k][1]) if k in put else p for k, p in enumerate(places)] # some of the follow() places come down in front of who set it off instead: metres after the ring, second. At 28 to 42 m/s it lies there when they come

# --- ways to move ---
def hops(t, times, heights): # the air under something that bounces: from times[i] to times[i + 1] it flies heights[i] high
    h = np.zeros(len(t))
    for a, b, k in zip(times, times[1:], heights): u = np.clip((t - a) / (b - a), 0, 1); h = h + 4 * k * u * (1 - u)
    return h
def rolling(pos, r, fps, axis=None, start=0.): # turns of something round that rolls along pos: its own axle is x, forwards z. -> quaternions
    v = np.gradient(pos, axis=0) * fps; g = np.stack([v[:, 0], 0 * v[:, 0], v[:, 2]], -1); s = np.linalg.norm(g, axis=1); ok = s > .5
    if ok.any(): i = np.where(ok, np.arange(len(s)), 0); i = np.maximum.accumulate(i); i = np.where(i == 0, int(np.argmax(ok)), i); g = g[i]
    else: g = np.tile([0., 0, 1], (len(s), 1))
    return qmul(look(g), quat((1, 0, 0), start + np.degrees(np.cumsum(s) / fps / r)))
def way(t, *pts): # x and z through (second, x, z), smooth, straight on at both ends
    p = np.array(pts, float); return curve(p[:, 0], p[:, 1], t), curve(p[:, 0], p[:, 2], t)
def burst(soft, at, t0, n=6, size=5., grow=14., up=9., out=7., life=1.8, tint=(.93, .96, 1.), alpha=.85, **kw): # snow or smoke thrown up all round
    for k in range(n): a = 2 * math.pi * (k + rng.uniform(-.3, .3)) / n; soft.add(at, (math.cos(a) * out * rng.uniform(.6, 1.1), up * rng.uniform(.6, 1.15), math.sin(a) * out * rng.uniform(.6, 1.1)), t0 + rng.uniform(0, .08), life * rng.uniform(.8, 1.15), size, grow, 1.5, 3., 0, 0, tint, alpha, **kw)
def flash(soft, at, t0, size=16., tint=(1., .8, .4), life=.45): soft.add(at, (0, 0, 0), t0, life, size * .4, size, 1, 0, 0, 1., tint, .85, 3, 0)

class Stage:
    """One act's show with what it needs: S, soft, danger, ground. The three ways its things get in the way: lob (thrown, falls on a mark), poke (shoots up out of the snow on a mark), roller (bounds down the run on a lit track). All announced on the snow, all counted for the page out of the same places."""
    def __init__(self, name, origin, ring, snow, seconds, fps=20, seed=9, mark=(1., .16, .01), lit=None):
        self.S, self.soft, self.o, self.ring, self.snow, self.mark, self.lit = Show(seconds, fps), Soft(), np.asarray(origin, float), ring, snow, mark, lit or mark; self.danger = Danger(name, self.o, ring, snow); self.r = np.random.default_rng(seed); self.t = self.S.t
    def ground(self, x, z): return self.snow(np.asarray(x) + self.o[0], np.asarray(z) + self.o[2]) - self.o[1]
    def on(self, x, z, h=0.): return np.array([x - self.o[0], float(self.snow(x, z)) + h - self.o[1], z - self.o[2]]) # x, z of the mountain -> a place on its snow, seen from the act
    def line(self, z, aside=0.): return float(self.snow.mid(z)) + aside
    def struck(self, size=17, tint=(1., .72, .28)): self.soft.lay('shock', (self.ring[0] - self.o[0], self.ring[1] - self.o[2] + 6), size, 0., .8, self.ground, tint=tint) # the ring answers
    def boomed(self, at, t, size=1., snow_=(.93, .96, 1.), fire=(1., .55, .12), n=4, shock=True):
        burst(self.soft, at, t, n, 3.4 * size, 10 * size, 11 * size ** .5, 8 * size ** .5, 1.6, snow_); flash(self.soft, np.asarray(at) + [0, 1.5, 0], t, 15 * size, fire, .38)
        if shock: self.soft.lay('shock', at, 9.5 * size, t, t + .55, self.ground, tint=fire)
    BY = .78 # how big things are that fall on the run or come up out of it, against how big the scripts have them: the blow (page) and the mark go with it
    def lob(self, o, src, x, z, hit, fly, r=4.2, size=1., g=13., say='HIT!', lie=1.6, push=8., deep=.0, drain=.12, trail=None, light=1.5, sink=.25, boom=1., snow_=(.93, .96, 1.), fire=(1., .55, .12), real=True, turn=None, lead=1.9, rest=None, smoke=None, sparks=None):
        """o flies from src (seen from the act) and comes down at x, z of the mountain at second hit. The blow reaches r; then it lies there, half as wide, for lie seconds: what tumbled has dug itself in by then, no higher than a rider's chest"""
        size *= self.BY; r *= .82; boom *= .9; rest = None if rest is None else rest * .82; S, t = self.S, self.t; to = self.on(x, z); end = to + [0, size * sink, 0]; v = (end - src) / fly + [0, .5 * g * fly, 0]; t0 = hit - fly; q = np.clip(t - t0, 0, fly); p = np.asarray(src) + v * q[:, None] - [0, 1, 0] * (.5 * g * q * q)[:, None]; gone = hit + lie; p[:, 1] -= size * 1.6 * smooth(gone, gone + .8, t) + (max(0., size * (sink + reach(o)) - 1.25) * smooth(hit, hit + .16, t) if turn is None else 0); tr = turn if turn is not None else quat(self.r.normal(size=3), 230 * q + self.r.uniform(0, 360)); b = S.bones(p, ((t > t0) & (t < gone + .8)) * smooth(-.02, .12, t - t0), tr, light=light - (light * .45) * smooth(hit, gone, t)); S.put(o, b, scale=size)
        m = max(0., hit - lead); self.soft.lay('mark', (to[0], to[2]), 2 * r + 1.6, m, hit, self.ground, after=.04, tint=self.mark); self.boomed(to, hit, boom, snow_, fire)
        if trail is not None: self.soft.add(src, v, t0 + .04, fly * 1.08, 3.6 * size ** .5, 2.4 * size ** .5, .002, g, .10, .95, trail, .8, 3, 0)
        if smoke is not None: # a trail that hangs in the air, and a column over the place
            for u in np.linspace(.12, .93, 5): i = min(int((t0 + u * fly) * S.fps), S.n - 1); self.soft.add(p[i], v * .05 + [0, 1, 0], t0 + u * fly, 1.5, 1.3 * size, 3.4 * size, 1., -.3, 0, .05, smoke, .62)
            for q in range(2): self.soft.add(to + [0, 1.5 + 2 * q, 0], (self.r.uniform(-1.5, 1.5), 6 + 3 * q, self.r.uniform(-1, 1)), hit + .12 + .3 * q, 2.4, 3.5 * size ** .5, 8.5 * size ** .5, .8, -.5, 0, .05, smoke, .72, None, None, .5)
        if sparks is not None:
            for u in np.linspace(.05, .9, 6): i = min(int((t0 + u * fly) * S.fps), S.n - 1); w = v - [0, g * u * fly, 0]; self.soft.add(p[i], w * .45 + self.r.normal(0, 2.4, 3), t0 + u * fly, .75, .55 * size ** .5, .15, .8, 11., .09, 1., sparks, 1., 3)
            for q in range(7): a = q * .9 + x; self.soft.add(to + [0, 1, 0], (9 * math.cos(a), self.r.uniform(9, 17), 9 * math.sin(a)), hit, 1.1, .7, .2, .5, 19., .09, 1., sparks, 1., 3)
        if real:
            k = rest if rest is not None else max(1.4, size * .9); self.danger.add(t, to, r, max(hit, 1.25), max(hit, 1.25) + .3, say, m, high=4.5, push=push, deep=deep, drain=drain)
            if lie > .8: self.danger.add(t, to, k, max(hit, 1.25) + .31, max(hit, 1.25) + lie, say, m, high=k + .8, push=push * .8, drain=drain)
        return b
    def poke(self, objs, x, z, hit, stay=1.2, r=3.6, size=1., tall=9., say='HIT!', push=8., deep=0., drain=.12, light=None, yaw=None, tilt=0., boom=.8, snow_=(.93, .96, 1.), fire=(1., .55, .12), high=None, lead=1.9, wobble=0., real=True, down=.5, second=None):
        """objs stand up out of the snow at second hit and go back after stay"""
        size *= self.BY; r *= .82; boom *= .9; S, t = self.S, self.t; to = self.on(x, z); up = pop(t, hit - .06, .26, .14) * (1 - smooth(hit + stay, hit + stay + down, t)); yaw = self.r.uniform(0, 360) if yaw is None else yaw; turn = qmul(quat((0, 1, 0), yaw), quat((1, 0, .3), tilt + wobble * np.sin(t * 9 + x) * up)); b = S.bones(to + np.stack([0 * t, (up - 1) * tall * size, 0 * t], -1), (up > .004) * 1., turn, light=light)
        for o in objs if isinstance(objs, (list, tuple)) else [objs]: S.put(o, b, scale=size)
        m = max(0., hit - lead); self.soft.lay('mark', (to[0], to[2]), 2 * r + 1.6, m, hit, self.ground, after=.04, tint=self.mark); self.boomed(to, hit, boom, snow_, fire, 3)
        if real: self.danger.add(t, to, r, max(hit, 1.25), max(hit, 1.25) + stay + down * .4, say, m, high=high if high is not None else tall * size * .8, push=push, deep=deep, drain=drain)
        return b
    def roller(self, o, R, lane, t0, out, z0, pace, z1, last, say='HIT!', fly=.85, roll=True, hop=1., weave=3.2, wide=None, r=None, push=8., deep=0., drain=.12, puffs_=True, axle=0., arc=9., rush=7., high=None, scale=1., light=None, shatter=None, real=True, boom=True, alpha=.88, lift=None):
        """o leaves out (seen from the act) at t0, comes down at z0 of the mountain fly seconds later, and bounds along the run, lane metres beside its line, at pace m/s, until z1 or second last. -> places, its last second"""
        S, t, snow, rr = self.S, self.t, self.snow, self.r; land = t0 + fly; a = np.maximum(t - land, 0); z = z0 + pace * a + rush * (1 - np.exp(-a / .8)); best = None; ph = rr.uniform(0, 6.28)
        for off in np.arange(-5, 5.1, 1.): # round what stands in the way
            lx = snow.mid(z) + lane + off + weave * np.sin(z / 19 + ph); m = (z >= z0) & (z <= z1); cost = np.nanmax(np.abs(np.gradient(snow(lx, z))[m] + .4)) + .04 * abs(off); i_ = np.clip(((z - snow.z[0]) / 2).round().astype(int), 0, len(snow.z) - 1); j_ = np.clip(((lx - snow.x[0]) / 2).round().astype(int), 0, len(snow.x) - 1); cost += 3. * np.mean((snow.top[i_, j_] - snow.h[i_, j_])[m] > 1.)
            if best is None or cost < best[0]: best = (cost, lx)
        x = best[1]; g_ = np.asarray(snow(x, z), float); g_ = np.where(np.isfinite(g_), g_, np.interp(z, snow.line[:, 2], snow.line[:, 1])); w = 4; k_ = np.arange(-w, w + 1); even = lambda a: np.convolve(np.pad(a, 4, 'reflect', reflect_type='odd'), np.ones(9) / 9, 'valid'); fall_ = np.gradient(even(g_)); hi = np.array([(g_[np.clip(i + k_, 0, S.n - 1)] - fall_[i] * (np.clip(i + k_, 0, S.n - 1) - i)).max() for i in range(S.n)]); hi = even(hi); times = [land]
        while times[-1] < S.seconds + 1: times.append(times[-1] + rr.uniform(.75, 1.25))
        y = hi + (R if lift is None else lift) + hop * hops(t, times, [1.23 * (q - p) ** 2 * rr.uniform(.9, 1.5) for p, q in zip(times, times[1:])]); u = np.clip((t - t0) / fly, 0, 1); i0 = int(np.argmax(t >= land)); start = np.array([x[i0], y[i0], z[i0]]); away = np.asarray(out) + self.o; pos = np.where((t < land)[:, None], away + (start - away) * u[:, None] + np.stack([0 * u, arc * u * (1 - u), 0 * u], -1), np.stack([x, y, z], -1)); end = float(t[np.argmax((z > z1) | (t > last))]); pos = pos - self.o
        if roll: turn = qmul(rolling(pos, R, S.fps, start=rr.uniform(0, 360)), quat((0, 0, 1), 7 * np.sin(t * 6 + ph))) if axle == 0 else qmul(rolling(pos, R, S.fps, start=rr.uniform(0, 360)), quat((0, 1, 0), axle))
        else: d = np.gradient(pos, axis=0); d[:, 1] = np.where(t < land, 0, even(np.gradient(hi))); d = np.where(np.linalg.norm(d, axis=1, keepdims=True) > 1e-4, d, [0, 0, 1.]); turn = qmul(look(d), quat((0, 1, 0), 26 * np.sin(t * 3.1 + ph) + axle))
        b = S.bones(pos, smooth(t0 - .02, t0 + .06, t) * (t < end), turn, light=light)
        for q in o if isinstance(o, (list, tuple)) else [o]: S.put(q, b, scale=scale)
        if real: self.danger.add(t, pos, (r or R + .5), max(1.25, land + .1), end, say, 0., high=R + .4 if high is None else high, push=push, deep=deep, drain=drain)
        m = (t >= land - .05) & (t <= end) & (z < z1); self.soft.path(x[m] - self.o[0], z[m] - self.o[2], t[m], self.ground, wide or 2 * R, tint=self.lit, alpha=alpha) # what it will come down, shown before it does: one groove from where it lands to where it breaks
        if puffs_:
            for q in times[:-1:2]:
                if q < end - .2: i = min(int(q * S.fps), S.n - 1); burst(self.soft, [x[i] - self.o[0], hi[i] - self.o[1], z[i] - self.o[2]], q, 1, 2.4, 7, 6, 3, 1.1, alpha=.8)
        i = max(int(end * S.fps) - 1, 0)
        if boom: burst(self.soft, pos[i], end, 2, 5, 13, 10, 6, 1.6); flash(self.soft, pos[i], end, 14, (1., .72, .25), .35)
        if shatter: n_ = 5; ang = np.arange(n_) * 2 * np.pi / n_ + ph; f = fall(S, np.tile(pos[i], (n_, 1)), np.stack([10 * np.cos(ang), 9 + 6 * np.abs(np.sin(ang)), 9 * np.sin(ang) + 13], -1), end - .02, floor=lambda a_, b_: self.ground(a_, b_) + .6, gone=end + 1.4, grow=.04); [S.put(shatter[m % len(shatter)], f + m, scale=scale) for m in range(n_)]
        return pos, end
    def follow(self, n, first=60., last=280., speed=22., wait=.4): d = np.linspace(first, last, n); return [(self.ring[1] + q, q / speed + wait) for q in d] # places down the hill and when each is struck: after who set it off has gone by, and in front of whoever comes behind
    def limb(self, o, tall, x, z, rise, down, stay, yaw, size=1., r=1.7, say='HIT!', push=8., deep=0., drain=.12, n=7, light=None, sway=11., real=True, back=.7, boom=.9, snow_=(.93, .96, 1.), fire=(1., .55, .12)):
        """A long thing that stands up out of the snow at rise, swaying (its model along y, tall metres), and at second down strikes flat across the snow towards yaw; there it lies for stay seconds. The strip it will fall on is lit from rise on"""
        S, t = self.S, self.t; L = tall * size; h = L / (n - 1); to = self.on(x, z); a = math.radians(yaw); d = np.array([math.sin(a), 0, math.cos(a)]); gy = [float(self.ground(to[0] + d[0] * h * k, to[2] + d[2] * h * k)) for k in range(n + 1)]; gy = np.where(np.isfinite(gy), gy, to[1]); ph = self.r.uniform(0, 6.28); end = down + stay; first = len(S.pos)
        p = to + np.stack([0 * t, (smooth(rise, rise + .7, t) - 1) * L + r * .45 * smooth(down - .3, down, t) - (L * .16 + 2 * r) * smooth(end, end + back, t), 0 * t], -1); on_ = ((t > rise - .02) & (t < end + back)) * 1.
        for k in range(n):
            f = smooth(down - .34 + .015 * k, down + .02 * k, t); f = f - .10 * np.sin(np.clip((t - down) / .35, 0, 1) * math.pi) * (k / n); stand = -7 * smooth(rise + .3, down - .3, t) - (16 * smooth(down - .55, down - .34, t)) + sway * (k / n) * np.sin(t * 3.1 - k * .75 + ph) * 1.6 - 7 * k * smooth(rise + .3, rise + 1., t); lie = 90 - math.degrees(math.atan2(gy[k + 1] - gy[k], h)); q = qmul(quat((0, 1, 0), yaw), quat((1, 0, 0), stand * (1 - f) + lie * f)); S.bones(p - qrot(q, np.tile([0., k * h, 0], (S.n, 1))), on_, q, np.tile(to, (S.n, 1)), light); p = p + qrot(q, np.tile([0., h, 0], (S.n, 1)))
        def bend(v): f = np.clip(v[:, 1] / h - .5, 0, n - 1 - 1e-6); i = f.astype(int); return first + i, first + np.minimum(i + 1, n - 1), smooth(0, 1, f - i)
        for q in o if isinstance(o, (list, tuple)) else [o]: S.put(q, first, scale=size, second=bend)
        self.soft.lay('track', (to[0] + d[0] * L / 2, to[2] + d[2] * L / 2), L, rise + .1, down, self.ground, after=.04, wide=2 * r + 2, yaw=yaw, tint=self.lit, alpha=.92, n=4); burst(self.soft, to, rise, 3, 3.2, 9, 9, 6, 1.5, snow_)
        for q in (.35, .85): burst(self.soft, to + d * L * q + [0, gy[int(q * n)] - to[1], 0], down, 2, 3 * boom, 10 * boom, 9, 8, 1.5, snow_)
        flash(self.soft, to + d * L * .6 + [0, 1.5, 0], down, 15 * boom, fire, .35); self.soft.lay('shock', to + d * L * .6, 11 * boom, down, down + .55, self.ground, tint=fire)
        if real:
            m = max(1, int(math.ceil(L / (2 * r * .95)))); assert down - rise >= 1.3 - 1e-6 and down >= 1.4, (say, rise, down)
            for k in range(m): e = to + d * L * (k + .5) / m; e[1] = float(np.interp((k + .5) / m * n, range(n + 1), gy)); self.danger.add(t, e, r + .5, down, down + max(stay, .25), say, rise + .1, high=2 * r + .4, push=push, deep=deep, drain=drain)
        return first
