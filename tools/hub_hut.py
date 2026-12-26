"""The whole hut in one Blender file: corner, room, terrace, toys. Blender 5.2, headless.
blender -b --factory-startup --python tools/hub_hut.py -- [only=room]   writes output/hub/corner/hut.blend"""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_corner as K, hub_layout as L, hub_room as RM
from hub_hq import *
import bpy
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
T0 = time.time()
if 'who' in A:      # which piece of code spends the triangles
    _add = K.add
    def who(cell, p, name=None):
        f = sys._getframe(1); w = []
        while f and len(w) < 4:
            if f.f_code.co_name not in ('put', '<lambda>', '<listcomp>', 'run', 'I', 'E', 'H', 'PT', 'SN', 'rod', 'Z', 'planks', 'heap'): w.append(f.f_code.co_name + ':' + str(f.f_lineno))
            f = f.f_back
        p.who = w[:2]; return _add(cell, p, name)
    K.add = RM.add = who; import hub_yard; hub_yard.add = who
def run(fs):
    for fn in fs: t = time.time(); n0 = {k: len(v) for k, v in K.G.items()}; fn(); print('built', fn.__name__, '%.1fs' % (time.time() - t), {k[1]: q for k, v in K.G.items() for q in (sum(p.tris() for p in v[n0.get(k, 0):]),) if q}, flush=True)
def whole(fn):      # folded cloth: always kept complete
    def w():
        n0 = {k: len(v) for k, v in K.G.items()}; fn()
        for k, v in K.G.items():
            for p in v[n0.get(k, 0):]: p.keep = True
    w.__name__ = fn.__name__; return w
K.curtains = whole(K.curtains)
run((K.floor, K.wall_logs, K.roof, K.front, K.hearth, K.hood, K.sofa, K.throws, K.curtains, K.lived, K.strings, K.fx)); K.window(*K.WC, 'Corner'); K.window(*K.WIN[1], 'Shell'); K.skin()
for sg in (-1, 1): a, b = sorted((sg * 1.55, sg * 9.1)); add_ = K.add('Shell', to(K.quad([(a, -1.60, -.012), (b, -1.60, -.012), (b, -1.40, -.012), (a, -1.40, -.012)]), 'black', 'window', 1, ld=.2).tint(.8, a=0))      # closes the slit between floor and front
DET[0] = float(A.get('det', .64)); run(RM.ALL); import hub_more; DET[0] = 1.0; run((hub_more.build,))
TOYS = {}
if A.get('only') != 'room':
    import hub_yard as Y, hub_toys as TY, hub_podium
    DET[0] = float(A.get('det', .57)); run(Y.ALL + (hub_podium.podium,)); DET[0] = .85; TOYS = TY.build(); DET[0] = 1.0
# the old first pass becomes the room; glowing, burning and glass parts of all areas are one mesh each
SHARED = ('Bulbs', 'Fx', 'Glass'); G = {}
for (c, n), ps in K.G.items(): c = 'All' if n in SHARED else 'Fine' if c == 'Fine' else 'Corner' if n == 'Fur' else 'Room' if c in ('Shell', 'Bar') else c; G.setdefault((c, 'HutBoards' if n == 'Floor' else n), []).extend(ps)
mat = lambda m: bpy.data.materials.get(m) or bpy.data.materials.new(m)
def pack(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=6.0 / 2048, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
if 'fine' in A: import hub_fine; hub_fine.run(G, os.path.abspath(A['fine']), pack, finish, mat, {'HutToySnowball': TOYS['HutToySnowball'][0]}); sys.exit(0)
if 'dump' in A:      # every face's middle and size, and the pieces of cell Fine whole: tools/hub_fine.py compares two states of these scripts with it
    import pickle; tp = lambda q: [tuple(x) for x in q]; D = {}; F = []
    for (c, n), ps in G.items():
        for p in ps:
            if c == 'Fine': F.append((n, dict(v=tp(p.v), f=p.f, uv=p.uv, t=p.t, c=p.c, n=p.n and tp(p.n), sheet=p.sheet, ld=p.ld, ang=p.ang, keep=getattr(p, 'keep', False)))); continue
            v = np.array([tuple(q) for q in p.v]); D.setdefault((c, n), []).extend([(*v[f].mean(0), np.abs(v[f] - v[f].mean(0)).sum()) for f in p.f])
    pickle.dump(({k: [tuple(float(x) for x in q) for q in v] for k, v in D.items()}, F), open(A['dump'], 'wb')); print('DUMPED', len(F), 'fine pieces, %.0fs' % (time.time() - T0)); sys.exit(0)
if 'all' not in A:
    import hub_seen; hub_seen.trim(G)
if 'who' in A:
    W = {}
    for (c, n), ps in G.items():
        for p in ps: k = (c, ' < '.join(getattr(p, 'who', ['?'])[::1])); a = W.setdefault(k, [0, 0]); a[0] += p.tris(); a[1] += 1
    for k, a in sorted(W.items(), key=lambda e: -e[1][0])[:int(A['who'])]: print('WHO', *k, a[0], 'in', a[1])
N = {'HutTimber': 'Timber', 'HutBoards': 'Boards', 'HutStone': 'Stone', 'HutSoft': 'Soft', 'HutProps': 'Props', 'HutSnow': 'Snow'}; MAT = {'Embers': 'HutEmbers', 'Bulbs': 'HutBulbs', 'Fur': 'HutFur', 'Glass': 'HutGlass', 'Fx': 'HutFire', 'Sway': 'HutCloth', 'Snow': 'HutSnow'}; coll = bpy.context.scene.collection; tot = {}
OUT = ('Yard', 'Outer', 'Summit'); SPACE = {'Corner': 'Corner', 'Room': 'Room', 'Fine': 'Fine', 'Bar': 'Room', 'Yard': 'Yard', 'Gates': 'Yard', 'Outer': 'Yard', 'Summit': 'Yard', 'Skin': 'Skin', 'All': 'All'}
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
for (cell, sh), parts in sorted(G.items()): o = finish(f'Hut{cell}_' + N.get(sh, sh), parts, coll, mat(MAT.get(sh, sh) + ('Out' if cell in OUT and sh not in ('HutSnow', 'Sway') else ''))); tot[o.name] = tris(o); o['cell'] = cell; o['space'] = SPACE[cell]
for name, (parts, at, od) in TOYS.items():      # one mesh each, standing in one or more places
    for sh in sorted({p.sheet for p in parts}):
        o = finish(name + ('' if len({p.sheet for p in parts}) == 1 else '_' + N[sh]), [p for p in parts if p.sheet == sh], coll, mat(sh + 'Toy' + 'Out' * od)); tot[o.name] = tris(o); o['cell'] = 'Toy'; o['space'] = 'Toy'; o['at'] = json.dumps(at); o.location = at[0][:3]; o.rotation_euler = (0, 0, math.radians(at[0][3])); base = o
        for k, a in enumerate(at[1:], 1): o = base.copy(); bpy.context.scene.collection.objects.link(o); o.name = f'{base.name}.{k}'; o['copy'] = 1; o.location = a[:3]; o.rotation_euler = (0, 0, math.radians(a[3])); tot[o.name] = tot[base.name]
by = {}
for o in bpy.data.objects: by[o['cell']] = by.get(o['cell'], 0) + tot[o.name]
print('TRIANGLES', json.dumps(tot)); print('CELLS', json.dumps(by), 'sum without skin', sum(v for k, v in by.items() if k != 'Skin'))
if 'nopack' not in A:
    for sp in ('Corner', 'Room', 'Fine', 'Yard'):
        obs = [o for o in bpy.data.objects if o.get('space') == sp]
        if obs: t = time.time(); pack(obs); print('packed', sp, '%.0fs' % (time.time() - t), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(L.WORK, 'corner', 'hut.blend'), compress=True); print('saved %.0fs' % (time.time() - T0))
