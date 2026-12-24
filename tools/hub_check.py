"""Check the delivered hub from the files alone: re-import every FBX in a clean Blender. Prints PASS/FAIL lines.
Re-imported objects are turned back by 180 degrees about the vertical, so Blender (x, y, z) = Unity (x, z, y)."""
import bpy, sys, os, math, json, glob
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
O = L.OUT; bad = 0
def say(ok, *a):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', *a)
J = json.load(open(os.path.join(O, 'hub_layout.json'))); S = J; vis = {}; col = {}
for f in sorted(glob.glob(O + '/*.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); n = os.path.basename(f)
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': say(False, n, 'non-mesh', o.name); continue
        r = o.matrix_world; ident = all(abs(r[i][j] - (Matrix.Identity(4)[i][j])) < 1e-4 for i in range(4) for j in range(4)) or all(abs(abs((Vector(r.col[i][:3])).length) - 1) < 1e-4 for i in range(3)) and r.translation.length < 1e-5
        if not ident: say(False, o.name, 'transform', r)
        me = o.data; me.calc_loop_triangles(); w = r; M = Matrix.Rotation(math.pi, 4, 'Z') @ w
        v = np.array([M @ q.co for q in me.vertices]); t = np.array([x.vertices for x in me.loop_triangles]); lp = np.array([x.loops for x in me.loop_triangles])
        d = dict(v=v, t=t, m=[m.name for m in me.materials], uvs=[u.name for u in me.uv_layers], cols=[c.name for c in me.color_attributes], file=n)
        if me.uv_layers: u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); d['uv'] = u.reshape(-1, 2)[lp]
        if me.color_attributes: c = me.color_attributes[0]; d['c'] = np.array([q.color[0] for q in c.data]); d['cl'] = lp; d['cd'] = c.domain
        (col if n == 'HubCollision.fbx' else vis)[o.name] = d
tris = {k: len(d['t']) for k, d in vis.items()}; print(json.dumps(tris)); tot = sum(tris.values()); mats = sorted({m for d in vis.values() for m in d['m']})
say(tot <= 60000, 'triangles', tot); say(len(vis) <= 25, 'meshes', len(vis)); say(len(mats) <= 12, 'materials', len(mats), mats); say(all(len(d['m']) == 1 for d in vis.values()), 'one material per mesh')
tex = {}
for p in glob.glob(O + '/*.png'):
    i = bpy.data.images.load(p); tex[os.path.basename(p)[:-4]] = tuple(i.size)
say(set(mats) == set(tex), 'each material has its texture', tex); say(all(max(s) <= 2048 for s in tex.values()), 'texture size')
say(all(len(d['uvs']) == 1 for d in vis.values()), 'one UV set'); 
for k, d in vis.items():
    if k.startswith('Cloth'): say(d['cols'] and d['c'].min() < .01 and d['c'].max() > .99, k, 'vertex red range', d['c'].min(), d['c'].max())
# UV overlap: every triangle rasterised on the 2048 grid, pixel centres strictly inside; also outside 0..1
R = 2048
for a in mats:
    if a.startswith(('Glow', 'Fire', 'Cloth')): continue
    H = np.zeros((R, R), np.uint8); I_ = np.full((R, R), -1, np.int32); uv = np.concatenate([d['uv'] for d in vis.values() if d['m'][0] == a]); wh = [(k, d['v'][t].mean(0).round(2).tolist()) for k, d in vis.items() if d['m'][0] == a for t in d['t']]; hit = {}; ok = uv.min() >= 0 and uv.max() <= 1; Z = 0
    for ti, tr in enumerate(uv * R):
        a_ = (tr[1, 0] - tr[0, 0]) * (tr[2, 1] - tr[0, 1]) - (tr[1, 1] - tr[0, 1]) * (tr[2, 0] - tr[0, 0])
        if abs(a_) < 1e-3: Z += 1; continue
        lo = np.maximum(np.floor(tr.min(0)).astype(int), 0); hi = np.minimum(np.ceil(tr.max(0)).astype(int) + 1, R); x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); ins = np.ones(x.shape, bool)
        for i in range(3): p, q = tr[i], tr[(i + 1) % 3]; e = ((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) * np.sign(a_); ins &= e > 1e-3 * np.linalg.norm(q - p)
        W_ = I_[lo[1]:hi[1], lo[0]:hi[0]]; o_ = W_[ins & (W_ >= 0)]
        if len(o_): hit[(int(o_[0]), ti)] = len(o_)
        W_[ins] = ti; H[lo[1]:hi[1], lo[0]:hi[0]] += ins
    say(ok and (H > 1).sum() <= 40, a, 'UV overlap px', int((H > 1).sum()), 'filled %.0f%%' % ((H > 0).mean() * 100), 'zero-area tris', Z, 'inside 0..1', ok)
    if (H > 1).sum() > 40: print('   worst', [(n, wh[i], wh[j]) for (i, j), n in sorted(hit.items(), key=lambda q: -q[1])[:14]])
# axes and scale
A = np.concatenate([d['v'] for d in vis.values()]); print('bounds Unity x,z,y', A.min(0).round(2), A.max(0).round(2))
lg = vis['HubExterior_Logo']['v']; say(lg[:, 1].mean() > 1 and lg[:, 2].min() > 3, 'logo faces +Z in front, mean', lg.mean(0).round(2)); gd = vis['HubExterior_CableCar']['v']; say(gd[:, 0].max() > 10, 'cable car on +X', gd.mean(0).round(2))
# visible faces that show their back: from many eye points shoot rays, count first hits on a back face
V, T, own = [], [], []; b = 0
for k, d in vis.items():
    if k.startswith(('Glow_Windows', 'Fire', 'Cloth')): continue
    V.append(d['v']); T.append(d['t'] + b); own += [k] * len(d['t']); b += len(d['v'])
V, T = np.concatenate(V), np.concatenate(T); tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); rs = np.random.default_rng(3); bk = {}; nr = 0
E = [(x, y, 1.65) for x in (-6, -1.8, 1.9, 4.6) for y in (-12.5, -6, -3)] + [(x, y, 1.65) for x in (-7.5, -2.8, 0, 3, 8) for y in (.5, 4, 6.5, 10.4)] + [(x, y, L.snow_y(x, y) + 1.65) for x, y in ((0, 16), (-8, 18), (8, 20), (-14, 4), (14, 8), (13.5, -8), (-13.5, -10), (0, -19))] + [(-30, 40, 5), (30, 40, 0), (0, 60, 12), (40, -30, 5), (-40, -20, 12)]
for e in E:
    for d in rs.normal(size=(5000, 3)):
        d = Vector(d).normalized(); h = tree.ray_cast(Vector(e), d)
        if h[0] is None: continue
        if h[0].y < 22 < e[1] and (Vector(e) + d * ((22 - e[1]) / d.y)).z < L.snow_y(max(-22, min(22, e[0] + d.x * (22 - e[1]) / d.y)), 22): continue   # looks in under the cap: the mountain stands there
        nr += 1
        if h[1].dot(d) > 1e-4: bk.setdefault(own[h[2]], []).append(tuple(round(c, 2) for c in h[0]))
nb = sum(map(len, bk.values())); say(nb / nr < .0005, 'rays that meet a back face', nb, 'of', nr, {k: (len(v), v[:3]) for k, v in bk.items()})
# collision
ct = {k: len(d['t']) for k, d in col.items()}; say(set(ct) == {'Col_Floor', 'Col_Solid'} and sum(ct.values()) < 3000, 'collision', ct)
for k, d in col.items():
    ed = {}
    key = {}; ids = [key.setdefault(tuple(np.round(p, 4)), len(key)) for p in d['v']]
    for t in d['t']:
        for i in range(3): e = (ids[t[i]], ids[t[(i + 1) % 3]]); ed[e] = ed.get(e, 0) + 1
    opn = [e for e, n in ed.items() if ed.get(e[::-1], 0) != n]; op = len(opn); kk = list(key); op and print([(kk[a], kk[b]) for a, b in opn][:8]); say(op == 0, k, 'open or inconsistent edges', op)
F = BVHTree.FromPolygons(col['Col_Floor']['v'].tolist(), col['Col_Floor']['t'].tolist()); C = BVHTree.FromPolygons(col['Col_Solid']['v'].tolist(), col['Col_Solid']['t'].tolist()); down = Vector((0, 0, -1))
gv = [vis[k] for k in ('HubShell_Room', 'HubTerrace_Deck', 'HubSummit_Snow')]; o = 0; vv, tt = [], []
for d in gv: vv.append(d['v']); tt.append(d['t'] + o); o += len(d['v'])
G = BVHTree.FromPolygons(np.concatenate(vv).tolist(), np.concatenate(tt).tolist()); df = []; miss = 0
for x in np.arange(-22, 22.1, .5):
    for y in np.arange(-24, 21.9, .5):
        if math.hypot(x, y + 2) > 23: continue
        if any(abs(abs(x) - e) < .15 for e in (9.3, 10)) and -15.2 < y < 11 or -17 < y < -14.3 and abs(x) < 10.4 or 8.6 < abs(x) < 10.1 and -17 < y < -1: continue   # the edge of the boards itself and the foot of the walls
        top = L.snow_y(x, y) + 1.0 if not (abs(x) < 10 and -15 < y < 11) else .35
        a, c = F.ray_cast(Vector((x, y, top)), down)[0], G.ray_cast(Vector((x, y, top)), down)[0]
        if a is None or c is None: miss += 1; continue
        df.append((abs(a.z - c.z), round(x, 1), round(y, 1), round(a.z, 2), round(c.z, 2)))
df.sort(reverse=True); q = np.array([d[0] for d in df]); say(np.percentile(q, 98) < .08, 'floor vs seen floor: median %.3f 98%% %.3f max %.3f m' % (np.median(q), np.percentile(q, 98), q.max()), 'missed', miss, df[:6])
# steps along the way out to the slope
z = [F.ray_cast(Vector((0, y, 1.5)), down)[0].z for y in np.arange(-13, 22, .05)]; i = int(np.argmax(abs(np.diff(z)))); print('step at z', -13 + i * .05, z[i:i + 2]); say(max(abs(np.diff(z))) < .05, 'largest step from spawn to the slope %.3f m' % max(abs(np.diff(z))), 'end height %.2f' % z[-1])
# free lanes: a 0.3 m wide, 1.8 m tall body swept through gates, door and out to z = 22
def free(p, q, n=60, r=.3):
    for i in range(n + 1):
        c = Vector(p).lerp(Vector(q), i / n); g = F.ray_cast(c + Vector((0, 0, 1.5)), down)[0]; c.z = g.z if g else c.z
        for h in (.35, .9, 1.7):
            if C.find_nearest(c + Vector((0, 0, h)))[3] < r: return tuple(round(k, 2) for k in c)
    return None
lanes = {'spawn-door-tricks': ((0, -12.2, 0), (0, -9.4, 0)), 'door': ((0, -4, 0), (0, 4, 0)), 'door left': ((-1.2, -3, 0), (-1.2, 2, 0)), 'door right': ((1.2, -3, 0), (1.2, 2, 0)), 'round the table': ((-1.9, -11, 0), (-1.9, -3.5, 0)), 'round the table right': ((1.9, -11, 0), (1.9, -3.5, 0)), 'to the bar': ((2, -10.5, 0), (4.6, -10.5, 0)), 'rack': ((2, -4.4, 0), (8, -4.4, 0)), 'to the gondola': ((4, 2.6, 0), (10.9, 2.6, 0))}
for g in ('gateRace', 'gateTricks', 'gateFreeride'):
    x = S[g]['position'][0]
    for dx in (-.9, 0, .9): lanes[f'{g} {dx}'] = ((x + dx, 4.5 if g != 'gateRace' else 5.2, 0), (x + dx, 21.8, 0))
for k, (p, q) in lanes.items(): h = free(p, q); say(h is None, 'lane', k, 'blocked at' if h else 'free', h or '')
# sockets: from 1 m in front, looking back at the socket, nothing may stand before it; floor sockets need floor under them and free air above
B2 = lambda p: Vector((p[0], p[2], p[1]))
for k in ('specialsBoard', 'leaderboard', 'trophyShelf', 'rackSnowboard', 'rackSkis'):
    p, f = B2(S[k]['position']), B2(S[k]['forward']); w, h = S[k]['width'] / 2 - .06, S[k]['height'] / 2 - .06; sd = Vector((f.y, -f.x, 0)); g = []
    for a in (-1, -.5, 0, .5, 1):
        for b in (-1, -.5, 0, .5, 1): q = p + sd * a * w + Vector((0, 0, b * h)); r = tree.ray_cast(q + f, -f); g.append(round(1 - r[3], 3) if r[0] else None)
    board = 'oard' in k and k[0] in 'sl'; ok = None not in g and (max(g) - min(g) < .03 and max(g) < 0.001 and min(g) > -.06 if board else max(g) < .45); say(ok, 'socket', k, 'surface in front of the socket plane (m): min', min(x for x in g if x is not None), 'max', max(x for x in g if x is not None))
ks = [k for k in vis if not k.startswith('Fire')]; Tv = BVHTree.FromPolygons(np.concatenate([vis[k]['v'] for k in ks]).tolist(), np.concatenate([vis[k]['t'] + sum(len(vis[q]['v']) for q in ks[:i]) for i, k in enumerate(ks)]).tolist())
for m, g in zip(S['gearMounts'], L.GEAR):   # the space the hung gear fills must be empty: 6 cm thick behind to front, full width and length
    p = B2(m['position']); a, b, c = .04, g[3] / 2, g[4] / 2; bv = [p + Vector((x, y, z)) for x in (-.10, a) for y in (-b, b) for z in (-c, c)]; bt = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]; hits = Tv.overlap(BVHTree.FromPolygons(bv, bt)); lb = B2(m['label']['position']); r = Tv.ray_cast(lb + Vector((-.5, 0, 0)), Vector((1, 0, 0)))
    say(not hits and S['gearMounts'][0]['spacing'] >= .5, 'gear', m['name'], m['position'], 'touching', len(hits), 'room below %.2f' % (p.z - c - .10), 'label plate %.3f behind label' % (r[0].x - lb.x)); say(C.find_nearest(p)[3] > .04, 'gear not inside collision')
for k in ('spawn', 'door', 'gateRace', 'gateTricks', 'gateFreeride', 'cableCar', 'slopeStart'):
    p = B2(S[k]['position']); p.y = min(p.y, 21.95); fl = F.ray_cast(p + Vector((0, 0, 1)), down)[0]; n = C.find_nearest(p + Vector((0, 0, 1)))[3]; say(fl is not None and abs(fl.z - p.z) < .06 and n > .5, 'socket', k, 'floor gap %.3f' % (fl.z - p.z if fl else 9), 'nearest solid %.2f m' % n)
for k, d in (('mapTable', .06),): p = B2(S[k]['position']); r = tree.ray_cast(p + Vector((0, 0, 2)), down); say(r[0].z > p.z - d, 'socket', k, 'top of model %.2f' % r[0].z, 'socket %.2f' % p.z)
print('RESULT', 'all passed' if not bad else f'{bad} failed')
