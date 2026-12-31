"""The gondola carries what its riders really ride (tools/CarGear.cs): the modelled skis, poles and board go out of the room, with their rails, and so do the pairs in the baskets outside. Every corner gets
a rack for two instead: a brass rail on two posts, an oak plank and a lip on the floor. The new pieces take their light from the old rails, texel by texel, so nothing has to be baked.
Once only: bash tools/hub_run.sh gondola_gearless.py [write], then tools/gondola_dump.py, output/rackcar/relight.py, RideBuild.CabinPack and the scene. Writes the places to Assets/Alpspace/Ride/car_gear.json"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hub_fort import read
from hub_lib import export_fbx
from gondola_kit import Geo, V, facing, rot
import hub_wear as WR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(R, 'Assets', 'Alpspace'); D = os.path.join(A, 'Cabin'); WRITE = 'write' in sys.argv
PLANK, LEAN, PITCH, RAIL = .022, .10, .385, .98
WALNUT = (.60, .50, .46)
CORNERS = [(-1, 20, -1.50, 1.275), (1, -30, 1.63, 1.27)]  # end of the car (-1 the door), turned out of the side wall by so many degrees, where the first of the two stands: z and x


def frame(sx, end, turn, z, x):
    a = math.radians(turn); out = V(-math.cos(a) * sx, 0, math.sin(a)); along = V(-abs(math.sin(a)) * sx, 0, end * math.cos(a))
    return V(x * sx, 0, z), out, along


def rack(g, o, out, along):
    P = lambda s, y, d: o + along * s + out * d + V(0, y, 0)
    back = -math.tan(LEAN) * (RAIL - PLANK) - .0075; a, b = -.165, PITCH + .175; R3 = np.stack([along, V(0, 1, 0), np.cross(along, V(0, 1, 0))], 1)
    g.tube([P(a - .035, RAIL, back), P(a, RAIL, back), P((a + b) / 2, RAIL, back), P(b, RAIL, back), P(b + .035, RAIL, back)], .0115, 10, "brass")
    for s, e in ((a, -1), (b, 1)):
        g.lathe([(0, -.018), (.013, -.013), (.018, 0), (.013, .013), (0, .018)], P(s + e * .045, RAIL, back), 12, "brass")
        g.tube([P(s, RAIL, back), P(s, .5, back), P(s, .0, back)], .0105, 8, "brass", cap=False)
        g.lathe([(.034, 0), (.034, .006), (.014, .014)], P(s, 0, back), 14, "brass")
        g.lathe([(.0165, -.016), (.0165, .016)], P(s, RAIL, back), 10, "brass", R=facing(along))
    for s in (0, PITCH):  # leather where the gear leans
        g.tube([P(s - .13, RAIL, back), P(s, RAIL, back), P(s + .13, RAIL, back)], .0150, 10, "leather", (.9, .9, .9))
    mid, L = PITCH / 2, PITCH + .40
    g.box(P(mid, PLANK / 2, .075), (L, PLANK, .235), "oak", WALNUT, R3, .005, skip="y-")
    g.box(P(mid, PLANK + .012, .183), (L - .02, .026, .010), "brass", (1, 1, 1), R3, .003, skip="y-")
    for s in (-.17, PITCH + .17): g.box(P(s, PLANK + .002, .075), (.022, .004, .19), "brass", (1, 1, 1), R3, .001, skip="y-")


def arrays(me):
    me.calc_loop_triangles(); f = [tuple(p.vertices) for p in me.polygons]; o = {'v': np.array([v.co for v in me.vertices]), 'f': f, 'n': np.array([c.vector for c in me.corner_normals]), 'uv': {}, 'col': {}}
    for u in me.uv_layers: q = np.zeros(len(me.loops) * 2); u.data.foreach_get('uv', q); o['uv'][u.name] = q.reshape(-1, 2)
    for c in me.color_attributes: assert c.domain == 'CORNER'; q = np.zeros(len(me.loops) * 4); c.data.foreach_get('color', q); o['col'][c.name] = (c.data_type, q.reshape(-1, 4))
    return o


def rebuild(ob, gone, more=None):
    """The mesh without the vertices in `gone`, and with `more` (arrays) behind it."""
    a = arrays(ob.data); f0 = a['f']; at = np.cumsum([0] + [len(f) for f in f0]); keep = [i for i, f in enumerate(f0) if f[0] not in gone]; loops = np.concatenate([np.arange(at[i], at[i + 1]) for i in keep]); used = sorted({k for i in keep for k in f0[i]}); new = {k: j for j, k in enumerate(used)}
    v = a['v'][used]; f = [tuple(new[k] for k in f0[i]) for i in keep]; n = a['n'][loops]; uv = {k: q[loops] for k, q in a['uv'].items()}; col = {k: (t, q[loops]) for k, (t, q) in a['col'].items()}
    if more:
        b = len(v); v = np.concatenate([v, more['v']]); f += [tuple(k + b for k in q) for q in more['f']]; n = np.concatenate([n, more['n']]); uv = {k: np.concatenate([q, more['uv'][k]]) for k, q in uv.items()}; col = {k: (t, np.concatenate([q, more['col']])) for k, (t, q) in col.items()}
    name = ob.name; me = bpy.data.meshes.new(name + '_new'); me.from_pydata(v.tolist(), [], f)
    for k, q in uv.items(): me.uv_layers.new(name=k).data.foreach_set('uv', q.astype(np.float32).ravel())
    for k, (t, q) in col.items(): me.color_attributes.new(k, t, 'CORNER').data.foreach_set('color', q.astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set([tuple(q) for q in n]); me.update(); assert len(me.loops) == len(n); ob.data = me; return me


def tint(o): return next(iter(o['col'].values()))[1]


bpy.ops.wm.read_factory_settings(use_empty=True); al = read(os.path.join(D, 'Cabin.fbx')); me = al['Cabin_Room'].data; was = arrays(me); box = {}; gone = set(); decor = set(); rails = set()
for k, p in enumerate(WR.pieces(me)):
    q = was['v'][list(p)]; lo, hi = q.min(0), q.max(0)
    if 339 <= k <= 374: assert lo[1] > 1.38 and hi[1] < 1.86 and min(abs(lo[0]), abs(hi[0])) > .92, k; decor.update(p)
    if 375 <= k <= 386: assert lo[1] > 1.44 and hi[1] < 1.74 and hi[2] < 1.01, k; rails.update(p)
gone = decor | rails; print('[gone]', len(decor), len(rails), 'of', len(was['v']), 'tints', list(was['col']), {k: (t, q.max(0).round(2).tolist()) for k, (t, q) in was['col'].items()}, 'uv', list(was['uv']))
g = Geo(); spots = []
for end, turn, z, x in CORNERS:
    for sx in (1, -1):
        o, out, along = frame(sx, end, turn, z, x); rack(g, o, out, along)
        for k in (0, 1): spots.append((k, end, sx, (o + along * PITCH * k).round(4).tolist(), out.round(5).tolist()))
spots.sort(key=lambda s: (s[0] if s[1] < 0 else s[0] + 2, -s[2]))  # by the door first, where everybody looks who arrives
# ---- the racks as a mesh, smooth where the kit's grids are, with the light of the old rails: the corner whose normal and height are nearest
import bmesh
B = lambda p: np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1); nm = bpy.data.meshes.new('racks'); nm.from_pydata(B(np.array(g.v, float)).tolist(), [], [f[::-1] for f in g.f])
nm.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([q for f in g.uv for q in f[::-1]], np.float32).ravel()); c = nm.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.clip(np.array([t for f, t in zip(g.f, g.tint) for _ in f], np.float32) * [1 / 1.35, 1 / 1.35, 1 / 1.35, 1], 0, 1).astype(np.float32).ravel())
bm = bmesh.new(); bm.from_mesh(nm); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00025); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(nm); bm.free(); nm.polygons.foreach_set('use_smooth', [True] * len(nm.polygons)); nm.set_sharp_from_angle(angle=math.radians(40)); nm.update(); new = arrays(nm)
lv = np.concatenate([np.array(f) for f in was['f']]); r = np.array([k in rails for k in lv]); rp, rn, rl = was['v'][lv][r], was['n'][r], was['uv']['Light'][r]; nl = np.concatenate([np.array(f) for f in new['f']]); np_, nn = new['v'][nl], new['n']
flip = np.where(np_[:, 1] > 0, 1, -1); q = nn * np.stack([np.ones(len(flip)), flip, np.ones(len(flip))], 1); up = np_[:, 2]  # the window end takes the door end's, turned over
light = np.zeros((len(q), 2)); same = np.sign(np_[:, 0])
for s in (-1, 1):
    j = np.flatnonzero(same == s); i = np.flatnonzero(np.sign(rp[:, 0]) == s)
    d = ((q[j][:, None] - rn[i][None]) ** 2).sum(2) + ((up[j][:, None] - rp[i, 2][None]) * 1.2) ** 2 + ((abs(np_[j, 0])[:, None] - abs(rp[i, 0])[None]) * .3) ** 2; light[j] = rl[i][d.argmin(1)]
# every face keeps to one spot of the light picture: between two pieces of it lies something else
k = 0
for f in new['f']: light[k:k + len(f)] = light[k:k + len(f)].mean(0) if np.ptp(light[k:k + len(f)], axis=0).max() < .006 else light[k]; k += len(f)
more = {'v': new['v'], 'f': new['f'], 'n': new['n'], 'col': tint(new), 'uv': {u: new['uv']['UVMap'] if u != 'Light' else light for u in was['uv']}}; print('[racks]', len(new['f']), 'faces')
# ---- do real skis and boards stand free in there?
gear = read(os.path.join(A, 'Ride', 'Gear.fbx')); room = rebuild(al['Cabin_Room'], gone, more); T = BVHTree.FromPolygons([v.co for v in room.vertices], [tuple(p.vertices) for p in room.polygons])
def stand(kind, at, out):
    v = np.array([q.co for q in gear[kind].data.vertices]); v = np.stack([v[:, 0], v[:, 2], v[:, 1]], 1); at, out = np.array(at), np.array(out); up = V(0, math.cos(LEAN), 0) - out * math.sin(LEAN); deck = out * math.cos(LEAN) + V(0, math.sin(LEAN), 0); p = v[:, :1] * np.cross(deck, up) + v[:, 1:2] * deck + v[:, 2:3] * up; p[:, 1] += PLANK + .001 - p[:, 1].min(); mid = -v[:, 2].min() * math.sin(LEAN); p -= out * mid; return p + at, [tuple(f.vertices) for f in gear[kind].data.polygons]
for kind in ('Board_Free', 'Skis_Free'):
    for i, (k, end, sx, at, out) in enumerate(spots):
        p, f = stand(kind, at, out); b = B(p); me_ = BVHTree.FromPolygons([Vector(v) for v in b], f); near = [min((me_.find_nearest(Vector(v), .2)[3] or 9) for v in more['v'][(more['v'][:, 2] > lo_) & (more['v'][:, 2] < hi_)]) for lo_, hi_ in ((.9, 1.05), (-1, .1))]; print('[stand]', kind, i, 'cuts', len(me_.overlap(T)), 'to the rail', round(near[0], 4), 'to plank and lip', round(near[1], 4), 'reach', round(abs(p[:, 0]).min(), 2), 'low', p[:, 1].min().round(4))
if WRITE:
    export_fbx([al[k] for k in ('Cabin_Room', 'Cabin_Rest', 'Cabin_Frost', 'Cabin_Outside', 'Cabin_Fog', 'Cabin_Snow')], os.path.join(D, 'Cabin.fbx'))
    json.dump({'lean': LEAN, 'floor': PLANK + .001, 'spots': [{'at': s[3], 'out': s[4]} for s in spots]}, open(os.path.join(A, 'Ride', 'car_gear.json'), 'w'), indent=1)
# ---- outside: the baskets stay, their pairs go
bpy.ops.wm.read_factory_settings(use_empty=True); al = read(os.path.join(D, 'Gondola.fbx')); names = list(al); o = al['Gondola_Shell']; vs = np.array([v.co for v in o.data.vertices]); gone = set(); n = 0
for p in WR.pieces(o.data):
    q = vs[list(p)]; lo, hi = q.min(0), q.max(0)
    if hi[1] < -2.10 and 1.38 < min(abs(lo[0]), abs(hi[0])) and max(abs(lo[0]), abs(hi[0])) < 1.60 and len(p) in (24, 32) and (hi[2] > 1.6 or lo[2] > .66 and hi[2] < .84): gone.update(p); n += 1
print('[outside]', n, 'pieces', names)
if n != 8: raise SystemExit('[outside] not what was expected, not written')
rebuild(o, gone)
if WRITE: export_fbx([al[k] for k in names], os.path.join(D, 'Gondola.fbx')); print('[written]')
