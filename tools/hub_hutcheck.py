"""Check the delivered hut from the files alone: every FBX read back in a clean Blender, with the game's own collision boxes.
blender -b --factory-startup --python tools/hub_hutcheck.py      PASS/FAIL lines, then triangles and draw calls per view."""
import bpy, sys, os, math, json, glob
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
D = os.path.join(L.WORK, 'deliver', 'Assets', 'Alpspace', 'Hub'); bad = 0
def say(ok, *a):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', *a, flush=True)
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); r = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); M = np.array(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); v = np.array([q.co for q in me.vertices]) @ M[:3, :3].T + M[:3, 3]; r[o.name] = (v, np.array([t.vertices for t in me.loop_triangles]))
    return r
J = json.load(open(os.path.join(D, 'hut_parts.json'))); S = json.load(open(os.path.join(L.OUT, 'hub_layout.json'))); MESH = {}; TOY = {}; mat_ = {}; CUT = {}; toy = {t['name']: t for t in J['toys']}
for f in sorted(glob.glob(D + '/Hut*.fbx')):
    for n, (v, t) in load(f).items():
        if n in toy:
            for i, q in enumerate(toy[n]['places']): p = q['position']; a = -math.radians(q['rotY']); c, s = math.cos(a), math.sin(a); TOY[f'{n}.{i}'] = (v @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T + np.array([p[0], p[2], p[1]]), t); mat_[f'{n}.{i}'] = toy[n]['material']; CUT[f'{n}.{i}'] = toy[n]['cullDistance']
        elif 'BakeOnly' not in f: MESH[n] = (v, t)
col = load(os.path.join(L.OUT, 'HubCollision.fbx')); mat = {**J['materials'], **mat_}
# ---- triangles and draw calls: a mesh counts when its box touches the view, as Unity culls it
def seen(e, a, fov, asp, items):
    f = (Vector(a) - Vector(e)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); tx = math.tan(math.radians(fov) / 2); ty = tx / asp; N = np.array([f, f * tx - r, f * tx + r, f * ty - u, f * ty + u]); o = np.array([-.05, 0, 0, 0, 0]); T = C = 0; w = []
    for n, (lo, hi, t) in items.items():
        P = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - np.array(e)
        if ((P @ N.T + o).max(0) < 0).any(): continue
        T += t; C += 1; w.append(n)
    return T, C, w
box = lambda d: {n: (v.min(0), v.max(0), len(t)) for n, (v, t) in d.items()}; B, BT = box(MESH), box(TOY); print('meshes', len(B), 'triangles', sum(b[2] for b in B.values()), 'toys', len(BT), sum(b[2] for b in BT.values()))
near = lambda e: {n: b for n, b in BT.items() if np.linalg.norm((b[0] + b[1]) / 2 - np.array(e)) < CUT[n]}; kinds = lambda w: len({n.rsplit('.', 1)[0] for n in w})      # pieces that share a mesh are one instanced draw; worst = [(0, 0)] * 2; rows = []
V_ = {'A door, looking in': ((0, -2.75, 1.7), (0, -8, 1.25)), 'B bar corner, looking out': ((2.3, -13.3, 1.7), (-1.9, -7.6, 1.35)), 'C fire corner, looking out': ((-3.2, -13, 1.7), (2.2, -7.4, 1.25)), 'D terrace, looking at the hut': ((0, 12.6, 1.7), (0, 6, 1.95)), 'terrace, looking at the slope': ((0, 2, 1.7), (0, 20, 1)), 'at the bar': ((4.4, -11, 1.6), (8.7, -11, 1.2)), 'at the fire': ((-3.2, -9.8, 1.2), (-9, -10, 1)), 'spawn': ((0, -12.2, 1.65), (0, 0, 1.5))}
for k, (e, a) in V_.items(): T, C, _ = seen(e, a, 100, 1.0, B); t, c, w = seen(e, a, 100, 1.0, near(e)); print(f'VIEW {k}: {T + t} triangles, {C + kinds(w)} draw calls (toys {t} triangles, {c} pieces, {kinds(w)} draws)')
al = []
for x in np.arange(-8, 8.1, 2):
    for y in list(np.arange(-14, -1.7, 2)) + list(np.arange(0, 21, 3)):
        for h in range(0, 360, 30): e = (x, y, 1.65); T, C, _ = seen(e, (x + math.cos(math.radians(h)), y + math.sin(math.radians(h)), 1.55), 100, 1.0, B); t, c, w = seen(e, (x + math.cos(math.radians(h)), y + math.sin(math.radians(h)), 1.55), 100, 1.0, near(e)); al.append((T + t, C + kinds(w), t, kinds(w), round(x, 1), round(y, 1), h))
al = np.array(al); i = al[:, 0].argmax(); j = al[:, 1].argmax(); say(al[i, 0] <= 75000, 'most triangles in any of', len(al), 'views', int(al[i, 0]), 'at', al[i, 4:].tolist(), 'median', int(np.median(al[:, 0]))); say(al[j, 1] <= 30, 'most draw calls', int(al[j, 1]), 'at', al[j, 4:].tolist(), 'without toys', int((al[:, 1] - al[:, 3]).max()))
# ---- backs, slits and surfaces that fight for the same place
two = ('Soft', 'Fur', 'Cloth', 'Glass', 'Fire'); V, T, own, dbl, b = [], [], [], [], 0
for n, (v, t) in {**MESH, **TOY}.items():
    m = mat[n]
    if 'Fire' in m or 'Glass' in m: continue
    V.append(v); T.append(t + b); own += [n] * len(t); dbl += [any(k in m for k in two)] * len(t); b += len(v)
V, T = np.concatenate(V), np.concatenate(T); tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); rs = np.random.default_rng(5); E = [(x, y, z) for x in (-6.5, -1.9, 1.9, 4.6, 7.4) for y in (-13.6, -10.4, -5.4, -2.6) for z in (1.2, 1.7)] + [(x, y, 1.65) for x in (-8, -3, 0, 3, 8) for y in (.5, 4, 6.8, 10.6, 16)] + [(x, y, L.snow_y(x, y) + 1.65) for x, y in ((-14, 4), (14, 8), (13.5, -8), (-13.5, -10), (0, -19), (-8, -18))]
bk, zf, nr, hole = {}, {}, 0, 0
def pane(e, d):      # does the look leave through the glass front, the door or a window in the left wall?
    a = [((s * 9.0 - e[0]) / d.x, 'side') for s in (-1, 1) if d.x * s > 0] + [((-14.6 - e[1]) / d.y, 'back') if d.y < 0 else ((-1.5 - e[1]) / d.y, 'front')]; t, w = min(a); p = Vector(e) + d * t
    return w == 'front' and p.z > 0 or w == 'side' and p.x < 0 and .4 < p.z < 2.7 and any(abs(p.y - c) < h / 2 + .1 for c, h in ((-11.4, 2.2), (-5.2, 2.0)))
for e in E:
    inside_ = abs(e[0]) < 9 and -14.6 < e[1] < -1.6
    for d in rs.normal(size=(6000, 3)):
        d = Vector(d).normalized(); h = tree.ray_cast(Vector(e), d); nr += 1
        if h[0] is None: hole += inside_ and not pane(e, d); continue
        if h[1].dot(d) > 1e-4 and not dbl[h[2]]:
            g = tree.ray_cast(h[0] + d * .003, d); q = h[0]
            if not (g[0] is None and q.y > 21): bk.setdefault(own[h[2]], []).append((tuple(round(c, 2) for c in q), tuple(round(c, 1) for c in e)))
        elif abs(h[1].dot(d)) > .15:
            g = tree.ray_cast(h[0] + d * 1e-4, d, .0035)
            if g[0] is not None and g[1].dot(h[1]) > .995 and g[1].dot(d) < 0 and abs((g[0] - h[0]).dot(h[1])) < .0008 and g[2] != h[2]: zf.setdefault((own[h[2]], own[g[2]]), []).append(tuple(round(c, 3) for c in h[0]))
nb = sum(map(len, bk.values())); say(nb / nr < .0005, 'rays that meet a back', nb, 'of', nr); [print('   back', k, len(v), v[:3]) for k, v in sorted(bk.items(), key=lambda e: -len(e[1]))[:8]]
nz_ = sum(map(len, zf.values())); say(nz_ / nr < .0003, 'rays that meet two surfaces within 0.8 mm', nz_); [print('   pair', k, len(v), v[:3]) for k, v in sorted(zf.items(), key=lambda e: -len(e[1]))[:10]]; say(hole == 0, 'rays that leave the room through walls, roof or floor', hole)
# ---- walking: the game's collision boxes plus the new ones
new = [(n, c, s) for n, c, s in json.load(open(os.path.join(D, 'hut_parts.json')))['colliders']] if 'colliders' in J else []; cv, ct, o = [], [], 0
for v, t in [col['Col_Solid']] + [(np.array([[c[0] + x * s[0] / 2, c[2] + y * s[2] / 2, c[1] + z * s[1] / 2] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]), np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])) for n, c, s in new]: cv.append(v); ct.append(t + o); o += len(v)
C = BVHTree.FromPolygons(np.concatenate(cv).tolist(), np.concatenate(ct).tolist()); F = BVHTree.FromPolygons(col['Col_Floor'][0].tolist(), col['Col_Floor'][1].tolist()); down = Vector((0, 0, -1)); say(len(new) >= 8, 'new boxes', len(new))
gv, gt, o = [], [], 0
for n, (v, t) in MESH.items():
    if n in ('HutRoom_Boards', 'HutCorner_Boards', 'HutYard_Boards', 'HutYard_Snow', 'HutOuter_Snow'): gv.append(v); gt.append(t + o); o += len(v)
G = BVHTree.FromPolygons(np.concatenate(gv).tolist(), np.concatenate(gt).tolist()); df = []; miss = []
for x in np.arange(-21, 21.1, .5):
    for y in np.arange(-22, 21.9, .5):
        if math.hypot(x, y + 2) > 21 or 8.6 < abs(x) < 10.7 and -17 < y < 11.2 or abs(x) < 10.4 and -17 < y < -14.2 or abs(x) < 9.4 and -1.8 < y < -1 or 11 < x < 13.7 and 1.2 < y < 4: continue
        top = L.snow_y(x, y) + .6 if not (abs(x) < 10 and -15 < y < 11) else .11; a, c = F.ray_cast(Vector((x, y, top + 1)), down)[0], G.ray_cast(Vector((x, y, top)), down)[0]
        if a is None or c is None: miss.append((round(x, 1), round(y, 1), a is None)); continue
        df.append((abs(a.z - c.z), round(x, 1), round(y, 1), round(a.z, 2), round(c.z, 2)))
df.sort(reverse=True); q = np.array([d[0] for d in df]); say(np.percentile(q, 97) < .10 and len(miss) < 40, 'floor to stand on and floor you see: median %.3f, 97%% %.3f, most %.3f m' % (np.median(q), np.percentile(q, 97), q.max()), 'no ground at', len(miss), miss[:5], df[:5])
def free(p, q, n=60, r=.3):
    for i in range(n + 1):
        c = Vector(p).lerp(Vector(q), i / n); g = F.ray_cast(c + Vector((0, 0, 1.5)), down)[0]; c.z = g.z if g else c.z
        for h in (.35, .9, 1.7):
            if C.find_nearest(c + Vector((0, 0, h)))[3] < r: return tuple(round(k, 2) for k in c)
W = BVHTree.FromPolygons(V.tolist(), T.tolist())
def clear(p, q, n=70, r=.27):      # the same body against what is modelled, from 25 cm up
    for i in range(n + 1):
        c = Vector(p).lerp(Vector(q), i / n); g = F.ray_cast(c + Vector((0, 0, 1.5)), down)[0]; c.z = g.z if g else c.z
        for h in (.52, .9, 1.3, 1.7):
            k = W.find_nearest(c + Vector((0, 0, h)))
            if k[3] < r: return own[k[2]], tuple(round(z, 2) for z in k[0])
lanes = {'spawn to table': ((0, -12.2, 0), (0, -9.4, 0)), 'door': ((0, -4, 0), (0, 4, 0)), 'door left': ((-1.2, -3, 0), (-1.2, 2, 0)), 'door right': ((1.2, -3, 0), (1.2, 2, 0)), 'round the table': ((-1.9, -11, 0), (-1.9, -3.5, 0)), 'round the table right': ((1.9, -11, 0), (1.9, -3.5, 0)), 'to the bar': ((2, -10.5, 0), (4.5, -10.5, 0)), 'gear wall': ((2, -4.4, 0), (8, -4.4, 0)), 'to the gondola': ((4, 2.6, 0), (10.9, 2.6, 0))}
for g in ('gateRace', 'gateTricks', 'gateFreeride'):
    for dx in (-.9, 0, .9): x = S[g]['position'][0]; lanes[f'{g} {dx}'] = ((x + dx, 4.5 if g != 'gateRace' else 5.2, 0), (x + dx, 21.8, 0))
for k, (p, q) in lanes.items(): h, w = free(p, q), clear(p, q); say(h is None and w is None, 'lane', k, 'free' if not (h or w) else ('box', h, 'model', w))
# ---- sockets and gear
B2 = lambda p: Vector((p[0], p[2], p[1]))
for k in ('specialsBoard', 'leaderboard', 'trophyShelf'):
    p, f = B2(S[k]['position']), B2(S[k]['forward']); w, h = S[k]['width'] / 2 - .06, S[k]['height'] / 2 - .06; sd = Vector((f.y, -f.x, 0)); g = []
    for a in (-1, -.5, 0, .5, 1):
        for c in (-1, -.5, 0, .5, 1): r = tree.ray_cast(p + sd * a * w + Vector((0, 0, c * h)) + f, -f); g.append(round(1 - r[3], 3) if r[0] else None)
    say(None not in g and max(g) < (.45 if k == 'trophyShelf' else .001) and (k == 'trophyShelf' or min(g) > -.06), 'socket', k, 'surface before its plane: least', min(x for x in g if x is not None), 'most', max(x for x in g if x is not None))
for m, g in zip(S['gearMounts'], L.GEAR):
    p = B2(m['position']); bv = [p + Vector((x, y, z)) for x in (-.10, .04) for y in (-g[3] / 2, g[3] / 2) for z in (-g[4] / 2, g[4] / 2)]; hits = W.overlap(BVHTree.FromPolygons(bv, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])); r = W.ray_cast(B2(m['label']['position']) + Vector((-.5, 0, 0)), Vector((1, 0, 0))); say(not hits, 'gear', m['name'], 'touches', len(hits), sorted({own[h[0]] for h in hits}), 'label plate %.3f behind the label' % (r[0].x - B2(m['label']['position']).x if r[0] else 9))
for k in ('spawn', 'door', 'gateRace', 'gateTricks', 'gateFreeride', 'cableCar', 'slopeStart'):
    p = B2(S[k]['position']); p.y = min(p.y, 21.95); fl = F.ray_cast(p + Vector((0, 0, 1)), down)[0]; n = C.find_nearest(p + Vector((0, 0, 1)))[3]; say(fl is not None and abs(fl.z - p.z) < .06 and n > .5, 'socket', k, 'nearest box %.2f m' % n)
print('RESULT', 'all passed' if not bad else f'{bad} failed')
