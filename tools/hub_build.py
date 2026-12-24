"""Build every hub mesh, unwrap and pack the bake atlases, save output/hub/hub.blend. Args: [quick]"""
import bpy, sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B, hub_shell as SH, hub_props as PR, hub_terrace as TE, hub_mats as M
bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()
G = B.Group
g = dict(
 floor=G('HubShell_Room', 'HubInterior'), timber=G('HubShell_Timber', 'HubTimber'),
 walls=G('HubExterior_Walls', 'HubOutside'), roof=G('HubExterior_Roof', 'HubOutside'), logo=G('HubExterior_Logo', 'HubOutside'), cable=G('HubExterior_CableCar', 'HubOutside'), flank=G('HubExterior_Summit', 'HubOutside'),
 lounge=G('HubInterior_Lounge', 'HubProps'), bar=G('HubInterior_Bar', 'HubProps'), map=G('HubInterior_Map', 'HubProps'), wallp=G('HubInterior_Walls', 'HubProps'),
 deck=G('HubTerrace_Deck', 'HubTerrace'), gates=G('HubTerrace_Gates', 'HubTerrace'), tprops=G('HubTerrace_Props', 'HubTerrace'),
 snow=G('HubSummit_Snow', 'HubSummit'),
 bulbs=G('Glow_BulbsInside', 'Glow_Bulbs'), bulbs2=G('Glow_BulbsOutside', 'Glow_Bulbs'), signs=G('Glow_SignStrips', 'Glow_Signs'), run=G('Glow_MapRun', 'Glow_MapRun'), win=G('Glow_Windows', 'Glow_Window'),
 fire=G('Fire_Hearth', 'Fire_Flames'), bowl=G('Fire_Bowl', 'Fire_Flames'), cloth=G('Cloth_Flags', 'Cloth_Flags'))
SH.interior(g['floor'], g['timber']); SH.timber(g['timber']); SH.exterior(g['walls']); SH.roof(g['roof']); SH.logo(g['logo'])
PR.lounge(g['lounge']); PR.nook(g['lounge']); PR.bar(g['bar']); PR.maptable(g['map'], g['run']); PR.chandelier(g['map'], g['run'], g['bulbs']); PR.rugs(g['map']); PR.walls(g['wallp']); PR.strings(g['wallp'], g['bulbs'], L.STRINGS_IN)
TE.deck(g['deck']); TE.rails(g['deck'], g['bulbs2']); TE.gates(g['gates'], g['signs']); TE.props(g['tprops'], g['bulbs2'], g['cloth']); PR.strings(g['tprops'], g['bulbs2'], L.STRINGS_OUT)
TE.cablecar(g['cable']); TE.summit(g['snow']); TE.fence(g['flank']); TE.outcrop(g['flank']); TE.flank_trees(g['flank'])
# warm panes: seen only from outside
for cy, w in SH.WIN[-1]:
    x = -9.33; P = B.Part([B.V(x, cy + w / 2, SH.WZ0), B.V(x, cy - w / 2, SH.WZ0), B.V(x, cy - w / 2, SH.WZ1), B.V(x, cy + w / 2, SH.WZ1)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]]); P.src = P.uv; g['win'].add(P, 'Glow_Window')
# flames: crossed, tapering, slightly twisted blades; UV v = height, u across; colour red = height
def flames(Gr, c, z, r, h, n):
    R = B.rnd(Gr.name)
    for i in range(n):
        a = 180 * i / n + 8; hh = h * R.uniform(.8, 1.1); rr = r * R.uniform(.85, 1.05)
        for flip in (False, True):
            f = lambda u, v: (lambda w, t: (c[0] + w * math.cos(t), c[1] + w * math.sin(t), z + hh * v))((2 * u - 1) * rr * (1 - .25 * v), math.radians(a + 22 * v))
            P = B.sheet(f, 2, 4, flip=flip); P.src = [[(q // 5 / 2, q % 5 / 4) for q in fc] for fc in P.f]; Gr.add(P, 'Fire_Flames')
flames(g['fire'], L.FIRE, .36, .46, .95, 3); flames(g['bowl'], L.BOWL, .48, .36, .75, 3)

mats = M.Mats(); obs = {}
for k, q in g.items(): obs[k] = B.build(q, mats.get)
# vertex colours of animated things
for k in ('cloth', 'fire', 'bowl'):
    me = obs[k].data; uv = me.uv_layers['src'].data; c = me.color_attributes['part'].data
    for i in range(len(c)): u = uv[i].uv; c[i].color = (u[0] if k == 'cloth' else u[1], 0, 0, 1)
# drop faces no player can ever see: rays from every face to eye points in the hut, on the terrace, on the cap and far down the run
def eyes():
    E = [(x, y, z) for x in np.arange(-8.4, 8.5, 1.2) for y in np.arange(-14.0, -1.5, 1.05) for z in (.55, 1.2, 1.7, 2.3)] + [(x, y, z) for x in np.arange(-9.6, 9.7, 1.2) for y in np.arange(-.9, 11, 1.08) for z in (.6, 1.3, 1.8, 2.5)]
    E += [(x, y, L.snow_y(x, y) + z) for x in np.arange(-9, 9.1, 3) for y in (12, 15, 18, 21.5) for z in (.8, 2)]
    for r in (13.5, 17, 20.5): E += [(r * math.cos(a), -2 + r * math.sin(a), z) for a in np.arange(0, 6.28, .3) for z in (1, 2.2) if -2 + r * math.sin(a) < 20 and (abs(r * math.cos(a)) > 10.5 or r * math.sin(a) < -14 or r * math.sin(a) > 13.5)]
    for r, zs in ((34, (-6, 4, 13)), (60, (-20, 0, 18)), (140, (-55, -10, 25))): E += [(r * math.cos(a), r * math.sin(a), z) for a in np.arange(0, 6.28, .26) for z in zs]
    return np.array(E)
GRID = [(.02 + .96 * i / 5, .02 + .96 * j / 5 * .999) for i in range(6) for j in range(6 - i) if .04 + .96 * (i + j) / 5 < 1.0]
def cull():
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for k, o in obs.items():
        if g[k].atlas.startswith(('Glow', 'Fire', 'Cloth')): continue
        b = len(vs); vs += [tuple(v.co) for v in o.data.vertices]; o.data.calc_loop_triangles(); fs += [[i + b for i in t.vertices] for t in o.data.loop_triangles]
    T = BVHTree.FromPolygons(vs, fs); E = eyes(); rs = np.random.default_rng(1); E = E[rs.permutation(len(E))]; EV = [B.V(*e) for e in E]; out = {}; hot = list(range(24))
    for k, o in obs.items():
        if k in ('snow',) or g[k].atlas.startswith(('Glow', 'Fire', 'Cloth')): continue
        me = o.data; dead = []; last = 0
        live = set(); me.calc_loop_triangles()
        for p in me.loop_triangles:
            if p.polygon_index in live: continue
            if p.area > 2.5: live.add(p.polygon_index); continue
            n = p.normal; V_ = [me.vertices[i].co for i in p.vertices]; c = (V_[0] + V_[1] + V_[2]) / 3; S = [c] + [c.lerp(v, .82) for v in V_] + ([V_[0] * (1 - s - t) + V_[1] * s + V_[2] * t for s, t in GRID] if p.area > .02 else [c.lerp((a + b) / 2, .82) for a, b in zip(V_, V_[1:] + V_[:1])] if p.area > .004 else []); d = (E - np.array(c)) @ np.array(n); idx = np.nonzero(d > .002)[0]; seen = False
            order = ([last] if d[last] > .002 else []) + idx.tolist()
            for q in S:
                a = q + n * .0012
                for i in order:
                    t = EV[i] - a; ln = t.length
                    if T.ray_cast(a, t / ln, ln)[0] is None: seen = True; last = i; break
                if seen: break
            if seen: live.add(p.polygon_index)
        dead = [i for i in range(len(me.polygons)) if i not in live]
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); m = len(bm.faces); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context='FACES'); bm.to_mesh(me); bm.free(); me.update(); out[o.name] = f'{len(dead)}/{m}'
    print('CULLED', out, 'eyes', len(E), '%.0fs' % (time.time() - t0))
import bmesh
if 'nocull' not in sys.argv: cull()
tot = 0; rep = {}
for k, o in obs.items(): o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tot += n; rep[o.name] = n; o['atlas'] = g[k].atlas
print('TRIANGLES', tot, json.dumps(rep))
# pack: every atlas in one edit session
AT = {}
for k, q in g.items(): AT.setdefault(q.atlas, []).append(obs[k])
for a, os_ in AT.items():
    if a.startswith(('Glow', 'Fire', 'Cloth')): continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['bake']
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=.0014, shape_method='CONCAVE' if a != 'HubSummit' else 'AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    A3 = AU = 0; dl = []
    for o in os_:
        me = o.data; n = len(me.loop_triangles); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['bake'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
        tl = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tv = np.empty_like(tl); me.loop_triangles.foreach_get('vertices', tv); tl, tv = tl.reshape(-1, 3), tv.reshape(-1, 3)
        w = np.linalg.norm(np.cross(v[tv[:, 1]] - v[tv[:, 0]], v[tv[:, 2]] - v[tv[:, 0]]), axis=1) / 2; e1, e2 = u[tl[:, 1]] - u[tl[:, 0]], u[tl[:, 2]] - u[tl[:, 0]]; b = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; A3 += w.sum(); AU += b.sum(); dl.append((o.name, round(math.sqrt(b.sum() / w.sum()) * 2048)))
    print('ATLAS', a, 'fill %.0f%%' % (AU * 100), 'area %.0f m2' % A3, 'px/m', dl)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(L.WORK, 'hub.blend'), compress=True); print('built in %.0fs' % (time.time() - t0))
if 'parts' in sys.argv:
    from collections import Counter
    for k, q in g.items():
        c = Counter(); n = Counter()
        for p, m, *_ in q.items: c[(m, p.tris())] += p.tris(); n[(m, p.tris())] += 1
        print(q.name, [(m, t, 'x%d' % n[(m, t)], v) for (m, t), v in c.most_common(9)])
