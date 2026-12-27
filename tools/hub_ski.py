"""Skis and snowboards standing about the terrace, solid and with bindings, in place of the two bare sheets each of them was (hub_yard.plank_).
hub_terrace.py turns three of them and lays both sheets on one another; whatever hub_bowl.py writes goes through here afterwards. Runs on HutYard.fbx as it is, once
or again. The light map stays as baked: every new piece lies on the place of the sheet it replaces.
bash tools/hub_run.sh hub_ski.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
import hub_lib as B
from hub_lib import V, Part, rbox, sheet
from hub_hq import P3, to, win, finish, clamp
import hub_wear as WR
from hub_more import deck
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILE = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub', 'HutYard.fbx')
# where (x of the foot, depth), what, length, width, lean to the side in degrees, colour of the bindings
STAND = [(-11.80, 10.559, 'ski', 1.74, .100, .5, (.10, .11, .13)), (-11.62, 10.559, 'ski', 1.74, .100, -.6, (.10, .11, .13)), (-12.28, 10.559, 'board_a', 1.52, .28, 2, (.62, .16, .30)),
         (10.62, 8.69, 'ski', 1.74, .100, 1.5, (.10, .11, .13)), (10.80, 8.76, 'ski', 1.74, .100, -1, (.10, .11, .13)), (10.98, 9.60, 'board_b', 1.52, .28, -3, (.08, .34, .33))]


def old(me):
    """The bare sheets: tall, narrow, one corner thick, near one of the places."""
    for p in WR.pieces(me):
        c = [me.vertices[i].co for i in p]; lo = [min(q[k] for q in c) for k in range(3)]; hi = [max(q[k] for q in c) for k in range(3)]; m = [(a + b) / 2 for a, b in zip(lo, hi)]
        if len(p) <= 10 and hi[2] > 1 and hi[2] - lo[2] > 1.3 and hi[0] - lo[0] < .45 and (-12.8 < m[0] < -11.2 and 10 < m[1] < 11 or 10.3 < m[0] < 11.3 and 8.3 < m[1] < 10): yield p, c, m


def frame(c):
    """Foot, direction up the sheet, its width's direction and how far up a corner is."""
    c = sorted(c, key=lambda q: q.z); foot = (c[0] + c[1]) / 2; mid = (c[2] + c[3]) / 2; return foot, (mid - foot).normalized()


def fittings(kind, col):
    """Bindings on a deck lying along y, its crown up at .016."""
    out = []; E = lambda P, t, s=1, ang=45: out.append(to(P, 'enamel', 'window', s, k=60, ang=ang).tint(*t)); dark = (.07, .07, .08); red = tuple(2.2 * v for v in col) if max(col) < .2 else col; h = .016
    if kind == 'ski':
        E(rbox(.056, .50, .010, .003).mv(0, -.06, h + .005), dark); E(rbox(.060, .10, .040, .010, 2).mv(0, .14, h + .030), (.78, .10, .10)); E(rbox(.034, .055, .018, .006, 2).mv(0, .125, h + .058), dark)
        E(rbox(.058, .125, .042, .010, 2).mv(0, -.24, h + .031), (.78, .10, .10)); E(rbox(.040, .060, .034, .010, 2).rot('X', -24).mv(0, -.205, h + .066), dark); E(rbox(.030, .085, .012, .004, 2).rot('X', 30).mv(0, -.310, h + .066), dark)
    else:
        for y in (-.27, .27):
            E(rbox(.255, .115, .014, .006, 2).mv(0, y, h + .007), dark); a = lambda u: math.radians(-82 + 164 * u)
            E(sheet(lambda u, v: (-.062 - (.062 + .012 * v) * math.cos(a(u)), y + (.060 - .010 * v) * math.sin(a(u)), h + .012 + (.205 - .070 * abs(2 * u - 1) ** 2.2) * v), 8, 4, .006), red, 2, 60)
            for x, r in ((-.030, .078), (.075, .055)): E(sheet(lambda u, v: (x + .036 * (v - .5) * (1 + .25 * math.sin(math.pi * u)), y + .062 * math.cos(math.pi * u), h + .010 + r * max(0, math.sin(math.pi * u)) ** .75), 9, 1, .005), dark, 3, 60)
            E(rbox(.026, .010, .024, .003).mv(-.030, y - .061, h + .036), (.7, .7, .72)); E(rbox(.026, .010, .024, .003).mv(.075, y - .061, h + .030), (.7, .7, .72))
    return out


def model(kind, ln, w, col):
    ski = kind == 'ski'; b = deck(ln, w, .016, ski); parts = []; side = lambda f: f % 6 in (1, 5) or f >= len(b.f) - 2
    for edge in (False, True):
        k = [i for i in range(len(b.f)) if side(i) == edge]; used = sorted({v for i in k for v in b.f[i]}); at = {v: n for n, v in enumerate(used)}; P = Part([b.v[v].copy() for v in used], [[at[v] for v in b.f[i]] for i in k], [b.uv[i] for i in k])
        if edge: parts.append(to(P, 'enamel', 'window', 1, k=60, ang=50).tint(.12, .12, .14))
        else:
            q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=50); s = -1 if kind == 'board_a' else 1; q.t = [[win(kind, clamp(.5 + s * q.v[i].y / ln * .985), clamp(.5 + q.v[i].x / w * .92)) for i in f] for f in q.f]; q.c = [[(.5, .5, .5, .6)] * len(f) for f in q.f]; parts.append(q)
    return parts + fittings(kind, col)


def skis(yard):
    """yard: name -> object of HutYard in hut coordinates."""
    o, far = yard['HutYard_Props'], yard['HutYard_Props_Far']; me = o.data; lm = me.uv_layers['lm'].data; took = {}
    for p, c, m in old(me):
        foot, up = frame(c); i = min(range(len(STAND)), key=lambda k: math.dist((foot.x, foot.y), STAND[k][:2])); s = set(p); faces = [f for f in me.polygons if f.vertices[0] in s]; ny = sum(me.corner_normals[l].vector.y for f in faces for l in f.loop_indices)
        if i in took and took[i][0] < ny: continue      # the sheet that looks at the hut carries the light
        wide = Vector((1, 0, 0)); wide = (wide - up * wide.dot(up)).normalized(); A, L = [], []
        for f in faces:
            for l in f.loop_indices: d = me.vertices[me.loops[l].vertex_index].co - foot; A.append((d.dot(up), d.dot(wide), 1)); L.append(tuple(lm[l].uv))
        A, L = np.array(A), np.array(L); took[i] = (ny, foot, up, np.linalg.lstsq(A, L, rcond=None)[0], A[:, 0].max(), np.abs(A[:, 1]).max(), L.min(0), L.max(0))
    if len(took) != len(STAND): raise SystemExit(f'[ski] {len(took)} of the old sheets found, {len(STAND)} wanted: already replaced?')
    new = []
    for i, (x, y, kind, ln, w, roll, col) in enumerate(STAND):
        _, foot, up, fit, top, half, l0, l1 = took[i]; up = Vector((0, up.y, up.z)).normalized(); parts = model(kind, ln, w, col); out = Vector((0, -up.z, up.y)); M = Matrix((Vector((1, 0, 0)), up, out)).transposed().to_4x4()
        F = Matrix.Translation((x, y, foot.z)) @ M @ Matrix.Rotation(math.radians(roll), 4, 'Z') @ Matrix.Translation((0, ln / 2, 0)); ob = finish(f'ski{i}', parts, bpy.context.scene.collection, bpy.data.materials.new('x')); u = ob.data.uv_layers['lm'].data
        for l in ob.data.loops: q = ob.data.vertices[l.vertex_index].co; t = np.array(((q.y / ln + .5) * top, max(-1, min(1, q.x / (w / 2))) * half * .8, 1)) @ fit; u[l.index].uv = [float(v) for v in np.clip(t, l0, l1)]
        nor = [tuple(F.to_3x3() @ q.vector) for q in ob.data.corner_normals]; ob.data.transform(F); ob.data.normals_split_custom_set(nor); new.append((ob, kind)); print('[ski]', kind, 'foot', [round(v, 2) for v in (x, y, foot.z)], 'lean', round(math.degrees(math.atan2(up.y, up.z)), 1), 'triangles', sum(len(f.vertices) - 2 for f in ob.data.polygons))
    for q in (o, far): gone = [m for _, _, m in old(q.data)]; print('[ski]', q.name, 'points gone', WR.drop(q, lambda x, y, z: any(math.dist((x, y, z), m) < 1e-4 for m in gone)))
    for ob, kind in new:
        c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c); d = c.modifiers.new('d', 'DECIMATE'); d.ratio = .22; dg = bpy.context.evaluated_depsgraph_get(); k = bpy.data.meshes.new_from_object(c.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); c.modifiers.clear(); c.data = k; WR.join(far, c); WR.join(o, ob)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=FILE, colors_type='LINEAR'); out = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix(); out[o.name] = o
    n0 = {n: len(o.data.polygons) for n, o in out.items()}; skis(out); B.export_fbx(sorted(out.values(), key=lambda o: o.name), os.environ.get('HUB_OUT', '') and os.path.join(os.environ['HUB_OUT'], 'HutYard.fbx') or FILE)
    print('[ski] faces', {n: (n0[n], len(o.data.polygons)) for n, o in out.items() if n0[n] != len(o.data.polygons)})
