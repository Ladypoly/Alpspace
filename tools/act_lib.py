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
    def __init__(self): self.c = []
    def add(self, at, v=(0, 0, 0), t0=0., life=2., size=2., grow=6., drag=1.2, fall=0., stretch=0., glow=0., tint=(1, 1, 1), alpha=.9, cell=None, spin=None, hot=0.):
        k = len(self.c); self.c.append(dict(at=list(map(float, at)), v=list(map(float, v)), drag=float(max(drag, .01)), t0=float(t0), life=float(life), size=float(size), grow=float(grow), fall=float(fall), stretch=float(stretch), glow=float(glow), tint=list(map(float, tint)), alpha=float(alpha), cell=int(k % 3 if cell is None else cell), spin=float(rng.uniform(-.35, .35) if spin is None else spin), hot=float(hot)))
    def alive(self, t):
        out = []
        for c in self.c:
            a = t - c['t0']; u = a / c['life']
            if not 0 < u < 1: continue
            e = math.exp(-c['drag'] * a); p = np.array(c['at']) + np.array(c['v']) * (1 - e) / c['drag'] - np.array([0, .5 * c['fall'] * a * a, 0]); w = np.array(c['v']) * e - np.array([0, c['fall'] * a, 0]); s = c['size'] + (c['grow'] - c['size']) * (1 - (1 - u) ** 2.2); out.append((c, p, w, s, float(min(1, a / min(.25, c['life'] * .2)) * (1 - smooth(.35, 1, u))), u))
        return out

def save(name, origin, trigger, show, soft, **more):
    """-> Assets/Alpspace/<name>/Act/Act.bytes: a line of JSON, then the numbers it speaks of"""
    d = f'{ROOT}/Assets/Alpspace/{name}/Act/'; os.makedirs(d, exist_ok=True); blob, head, at = [], dict(origin=list(map(float, origin)), **more), [0]
    def push(a, t): b = np.ascontiguousarray(a).astype(t).tobytes(); blob.append(b); r = [at[0], int(np.asarray(a).size)]; at[0] += len(b); return r
    for key, s in (('trigger', trigger), ('show', show)):
        v, n, uv, col, b, tri = s.arrays(); m = s.mats(); tri = tri[np.argsort(m, kind='stable')]; head[key] = dict(cuts=[int((m == k).sum()) for k in range(int(m.max()) + 1)], fps=s.fps, frames=s.n, bones=len(s.pos), verts=len(v), tris=len(tri), v=push(v, '<f4'), n=push(n, '<f4'), uv=push(uv, '<f4'), col=push(col, '<f4'), bone=push(b, '<f4'), tri=push(tri, '<i4'), pos=push(np.array(s.pos), '<f4'), turn=push(np.array(s.turn), '<f4'), home=push(np.array(s.home), '<f4'))
    head['soft'] = soft.c; j = json.dumps(head).encode(); open(d + 'Act.bytes', 'wb').write(struct.pack('<i', len(j)) + j + b''.join(blob)); most = max(len(soft.alive(t)) for t in np.arange(0, show.seconds, .1)) if soft.c else 0
    print(f'{name}: trigger {head["trigger"]["tris"]} tris, {head["trigger"]["bones"]} bones; show {head["show"]["tris"]} tris, {head["show"]["verts"]} verts, {head["show"]["bones"]} bones, {head["show"]["frames"]} frames; cards {len(soft.c)}, at most {most} at once'); return head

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
        for c in soft.c: d = dict(c); d['at'] = list(self.at(c['at'])); d['v'] = list(qrot(quat((0, 1, 0), float(self.yaw(np.array(c['at'])))), np.array(c['v']))); s.c.append(d)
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
            for q0, q1 in ((-1, -1), (-1, 1), (1, 1), (1, -1)): V.append(p + x * hx * q0 + y * hy * q1); U.append(((cx + .5 + q0 * .49) / 2, (cy + .5 + q1 * .49) / 2)); C.append(np.array(c['tint']) * (1 + 2.5 * c['glow'])); A.append(c['alpha'] * fade * float(smooth(4, 16, l)))
            T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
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
