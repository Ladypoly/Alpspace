"""Put the small things of the hut (cell Fine: cups, cushions, jars, coats ...) into the hut that is already baked, without touching the rest.
blender -b --factory-startup --python tools/hub_hut.py -- fine=<hut.blend that was baked last>
What the scripts no longer build is cut out of the baked meshes; every other face keeps its place in the lightmap. The new pieces become the meshes
HutFine_*, with a lightmap of their own (tools/hub_fine_light.py fills it from the old one; a real bake replaces it)."""
import math, time, os, json
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from hub_hq import *
from hub_hq import P3
import hub_layout as L, hub_seen
N = {'HutTimber': 'Timber', 'HutBoards': 'Boards', 'HutStone': 'Stone', 'HutSoft': 'Soft', 'HutProps': 'Props', 'Fur': 'Fur'}
TABLE = Vector((0, -7.6)), 1.1      # the map on the table has an owner of its own
# groups with a coarser copy for the eye further off (LODGroup in tools/HutBuild.cs); what is in none of them is always the same
ZONE = dict(Yard=lambda x, y: y > .5, Back=lambda x, y: -1.4 < x < 1.4 and y < -14, Corner=lambda x, y: x < -1.6 and y < -5.6, Bar=lambda x, y: x > 3.6 and y < -8.9, Right=lambda x, y: x > 8.2 and y > -8.9 or x >= 0 and y > -2.6, Nook=lambda x, y: x < -5 and y > -5.6 or y > -2.6)      # what stands along the front belongs to the side it is on
FAR = {'HutSoft': .34, 'HutStone': .20, 'HutTimber': .5, 'HutBoards': .4}
YARD = {'Props': .40, 'Boards': .5, 'Timber': .5, 'Snow': .42}      # the terrace as it is seen from inside the room
def zone(c): return next((z for z, t in ZONE.items() if t(c.x, c.y)), 'Rest')
def key(P): c = sum(P, Vector()) / len(P); return c, sum(abs(p[i] - c[i]) for p in P for i in range(3))
def arrays(o):
    """Triangles of a mesh with position, normal and lightmap place per corner."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', t); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['lm'].data.foreach_get('uv', u); nn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', nn)
    return dict(p=v[vi[t]].reshape(-1, 3, 3), n=nn.reshape(-1, 3)[t].reshape(-1, 3, 3), u=u.reshape(-1, 2)[t].reshape(-1, 3, 2))
def ao(obs, size=1024):
    """How much each spot of the new pieces is closed in by what is within 20 cm: Cycles, the whole hut stands around them."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.samples = 128; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .20
    img = bpy.data.images.new('ao', size, size, float_buffer=True); img.generated_color = (1, 1, 1, 1); hid = [o for o in bpy.data.objects if o.name.endswith(('_Far', '_Wet')) or o.get('cell') in ('Skin',) or o.name in ('HutAll_Fx', 'HutAll_Glass')]; [setattr(o, 'hide_render', True) for o in hid]; ms = set()
    for o in obs: o.data.uv_layers.active = o.data.uv_layers['lm']; o.data.uv_layers['lm'].active_render = True; ms |= set(o.data.materials)
    for m in ms: m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'aobake'; t.image = img; m.node_tree.nodes.active = t; t.select = True
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.bake(type='AO', margin=0, use_clear=True); a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); np.save(os.path.join(L.WORK, 'corner', 'fine_ao.npy'), a.reshape(size, size, 4)[..., 0]); print('FINE ao mean', a[a > 0].mean())
    for m in ms: m.node_tree.nodes.remove(m.node_tree.nodes['aobake'])
    for o in obs: o.data.uv_layers.active = o.data.uv_layers['tex']; o.data.uv_layers['tex'].active_render = True
    [setattr(o, 'hide_render', False) for o in hid]; bpy.data.images.remove(img)
def coarse(o, r, coll):
    """The same mesh with fewer faces, on the same place of the lightmap."""
    w = o.copy(); w.data = o.data.copy(); w.name = w.data.name = o.name + '_Far'; coll.objects.link(w); m = w.modifiers.new('d', 'DECIMATE'); m.ratio = r
    if o.name.startswith(('HutFineBar', 'HutFineRight')):      # lamp shades are two thin shells that would cut through each other: they keep their faces
        up = [v.index for v in w.data.vertices if (w.matrix_world @ v.co).z > 2.42]; w.data.calc_loop_triangles(); S_ = set(up); n = len(w.data.loop_triangles); k = sum(all(i in S_ for i in t.vertices) for t in w.data.loop_triangles)
        if k: g = w.vertex_groups.new(name='keep'); g.add([v.index for v in w.data.vertices if v.index not in S_], 1, 'REPLACE'); m.vertex_group = 'keep'; m.vertex_group_factor = 1000; m.ratio = (k + r * (n - k)) / n; print('FINE kept', o.name, k)
    m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(w.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); w.modifiers.clear(); w.data = me; me.name = w.name; me.calc_loop_triangles(); print('FINE far', w.name, len(me.loop_triangles))
def far_yard(coll):
    for n, r in YARD.items(): coarse(bpy.data.objects['HutYard_' + n], r, coll)
def run(G, base, pack, finish_, mat, toys={}):
    t0 = time.time(); fine = {n: ps for (c, n), ps in G.items() if c == 'Fine'}; bpy.ops.wm.open_mainfile(filepath=base); np.savez(os.path.join(L.WORK, 'corner', 'fine_light_old.npz'), **{o.name + '|' + k: v for o in bpy.data.objects if o.type == 'MESH' and o.get('cell') in ('Corner', 'Room') for k, v in arrays(o).items()}); cut = {}; gone = []
    old = {}
    for (c, n), ps in G.items():
        if c not in ('Corner', 'Room', 'Yard', 'All'): continue
        old[f'Hut{c}_' + N.get(n, n)] = ps
    for name, ps in old.items():
        o = bpy.data.objects.get(name)
        if not o: continue
        K = [key([p.v[i] for i in f]) for p in ps for f in p.f]; T = KDTree(len(K)); [T.insert(c, i) for i, (c, s) in enumerate(K)]; T.balance(); me = o.data; hit = set(); dead = []
        for f in me.polygons:
            c, s = key([me.vertices[i].co for i in f.vertices]); m = [i for _, i, d in T.find_range(c, 4e-4) if abs(K[i][1] - s) < 4e-3]; hit.update(m)
            if not m and not (name == 'HutRoom_Props' and (c.xy - TABLE[0]).length < TABLE[1]): dead.append(f.index); gone.append(c.copy())
        if dead and name.split('_')[0] != 'HutAll':
            cn = {(l.vertex_index, f.index): me.corner_normals[l.index].vector.copy() for f in me.polygons for l in (me.loops[i] for i in f.loop_indices)}; order = [f.index for f in me.polygons if f.index not in set(dead)]
            keep_n = [cn[v, i] for i in order for v in me.polygons[i].vertices]; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context='FACES'); bm.to_mesh(me); bm.free(); assert len(me.loops) == len(keep_n); me.normals_split_custom_set(keep_n)
        cut[name] = len(dead); old[name] = (ps, hit)
        if name.split('_')[0] == 'HutAll' and dead: print('FINE note: shared mesh', name, 'has', len(dead), 'faces the scripts do not build, left alone')
    print('FINE cut out', {k: v for k, v in cut.items() if v})
    # what stood behind the old things and was left out of the bake because nobody saw it may show now
    G2 = {('Fine', n): ps for n, ps in fine.items()}; T = KDTree(len(gone)); [T.insert(c, i) for i, c in enumerate(gone)]; T.balance(); more = 0
    for name, x in old.items():
        if not isinstance(x, tuple) or name.startswith('HutAll') or name.endswith(('Fur', 'Sway')): continue
        i = 0
        for p in x[0]:
            fs = []
            for k, f in enumerate(p.f):
                if i not in x[1]:
                    P = [p.v[j] for j in f]; c = key(P)[0]; d = T.find(c)[2]; big = max((q - c).length for q in P)
                    if d < .25 + big and not (name == 'HutRoom_Props' and (c.xy - TABLE[0]).length < TABLE[1]): fs.append(k)
                i += 1
            if fs: q = P3(p.v, [p.f[k] for k in fs], [p.uv[k] for k in fs], [p.t[k] for k in fs], [p.c[k] for k in fs], p.sheet, p.ld, p.ang, p.n); q.behind = 1; more += len(fs); G2.setdefault(('Fine', p.sheet), []).append(q)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.get('cell') not in ('Skin',) and o.name not in ('HutAll_Fx', 'HutAll_Glass', 'HutAll_Bulbs') and not o.name.endswith(('Sway', 'Fur')):
            q = P3([o.matrix_world @ v.co for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons]); q.keep = True; G2.setdefault(('Base', o.name), []).append(q)
    import hub_more; floor = bpy.data.objects['HutRoom_Boards']; wet = finish_('HutRoom_Wet', hub_more.wet(floor), bpy.context.scene.collection, floor.data.materials[0]); wet['cell'] = 'Room'; wet['space'] = floor.get('space', 'Room')
    n0 = sum(p.tris() for ps in fine.values() for p in ps); hub_seen.trim(G2); b = [p for (c, n), ps in G2.items() if c == 'Fine' for p in ps if hasattr(p, 'behind')]; print('FINE triangles', n0, 'candidates behind', more, 'needed', sum(len(p.f) for p in b))
    coll = bpy.context.scene.collection; obs = []; Z = {}; at = {}
    for (c, n), ps in G2.items():
        for p in ps if c == 'Fine' else []: at.setdefault(getattr(p, 'item', '') or id(p), []).extend(p.v)
    for (c, n), ps in G2.items():
        for p in ps if c == 'Fine' else []:
            P = at[getattr(p, 'item', '') or id(p)] if not getattr(p, 'item', '').startswith(('cushions', 'bar', '?')) else p.v; P = p.v if max(v.x for v in P) - min(v.x for v in P) > 5 else P; z = 'Rest' if n in ('Fur', 'HutProps') else 'Right' if getattr(p, 'item', '').startswith(('rack', 'showframe')) else 'Rest' if getattr(p, 'item', '').startswith('backrest') else zone(sum(P, Vector()) / len(P)); Z.setdefault((z, 'HutSoft' if n == 'Floor' else n), []).append(p)
    for (z, n), ps in list(Z.items()):      # a handful of faces is not worth a draw call of its own
        if z != 'Rest' and n not in ('Fur', 'HutProps') and sum(p.tris() for p in ps) < 280: Z.setdefault(('Rest', n), []).extend(Z.pop((z, n)))
    for (z, n), ps in sorted(Z.items()):
        o = finish_(f'HutFine{z}_{N[n]}', ps, coll, bpy.data.materials.get('HutFur' if n == 'Fur' else n) or mat('HutFur' if n == 'Fur' else n)); o['cell'] = 'Fine'; o['space'] = 'Fine'; obs.append(o); o.data.calc_loop_triangles(); print('FINE mesh', o.name, len(o.data.loop_triangles))
    pack(obs)
    b = [p for n in ('Bulbs',) for p in G.get(('All', n), []) if hasattr(p, 'new')]      # lamps that came later: their bulbs join the shared mesh
    if b:
        o = finish_('newbulbs', b, coll, bpy.data.materials['HutBulbs']); u = bpy.data.objects['HutAll_Bulbs']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); u.select_set(True); bpy.context.view_layer.objects.active = u; print('FINE bulbs joined', len(o.data.polygons), 'to', len(u.data.polygons)); bpy.ops.object.join()
    for n, ps in toys.items():      # loose things have no lightmap: only the mesh changes
        o = finish_('new', ps, coll, bpy.data.objects[n].data.materials[0]); was = bpy.data.objects[n].data
        for q in [q for q in bpy.data.objects if q.type == 'MESH' and q.data == was]: q.data = o.data
        bpy.data.objects.remove(o); bpy.data.meshes.remove(was); bpy.data.objects[n].data.name = n
    for o in list(obs):      # the same mesh with fewer faces, on the same place of the lightmap
        z, n = o.name[7:].split('_'); r = FAR.get('Hut' + n)
        if z == 'Rest' or not r or len(o.data.polygons) < 60: continue
        coarse(o, r, coll)
    far_yard(coll)
    np.savez(os.path.join(L.WORK, 'corner', 'fine_light.npz'), **{o.name + '|' + k: v for o in bpy.data.objects if o.type == 'MESH' and o.get('cell') in ('Fine', 'Corner', 'Room') and not o.name.endswith(('_Far', '_Wet')) for k, v in arrays(o).items()})
    ao(obs); tot = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.get('cell') != 'Skin': o.data.calc_loop_triangles(); tot += len(o.data.loop_triangles)
    print('FINE whole hut', tot, 'triangles'); it = [(getattr(p, 'item', '?'), [tuple(v) for v in p.v], p.f) for ps in fine.values() for p in ps]; import pickle; pickle.dump(it, open(os.path.join(L.WORK, 'corner', 'fine_items.pkl'), 'wb'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(L.WORK, 'corner', 'hut.blend'), compress=True); print('FINE saved %.0fs' % (time.time() - t0))
