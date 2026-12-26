"""Where things stand in front of the hut, so that one way leads through: map table, door, a gate, the gondola.
hub_yard.py modelled the three gates in a row across the terrace, the podium at the right rail, bell and gong beside the middle gate.
Here each of them moves as a whole: MOVES = name: (middle it was modelled at, middle now, turn clockwise from above). hub_layout.py, hub_bowl.py and places() use it.
python tools/hub_flow.py writes the two lists, bash tools/hub_run.sh hub_flow.py also HutFine.fbx (the podium's fittings, the boots)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MOVES = {
    'gateRace': ((-6.0, 8.6), (0.0, 10.6), 42), 'gateTricks': ((0.0, 8.6), (4.1, 7.1), 37), 'gateFreeride': ((6.0, 8.6), (7.8, 3.9), 18),      # a fan: whoever walks through one walks towards the gondola
    'podium': ((8.05, 5.0), (-6.2, 9.6), -90),      # across from the door, the valley behind the winners
    'bell': ((-3.05, 10.05), (9.15, 9.3), 90),      # on the way to the platform: the gondola's bell
    'gong': ((3.05, 10.05), (-2.75, 9.3), -20), 'trough': ((3.05, 5.5), (-2.9, 5.3), 0)}
def turn(dx, dz, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return dx * c + dz * s, dz * c - dx * s
def at(name, dx=0, dz=0):
    """A place given from the middle as modelled -> hut-local (x, z)."""
    _, m, a = MOVES[name]; q = turn(dx, dz, a); return m[0] + q[0], m[1] + q[1]
def which(x0, x1, z0, z1, h0, h1):
    """What a piece belongs to, by its extent as modelled (x, z, height)."""
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    if x1 - x0 > 6.5 or z1 - z0 > 6.2 or (h0 > 2.4 and x0 > 9.0 and x1 - x0 < .14 and h1 < 3.1): return None      # the last: bulbs on the string along the rail
    for n in ('bell', 'gong'):
        a = MOVES[n][0]
        if abs(x - a[0]) < .80 and abs(z - a[1]) < .50 and x1 - x0 < 1.8 and z1 - z0 < 1.1 and h1 < 2.6: return n
    a = MOVES['trough'][0]
    if abs(x - a[0]) < .60 and abs(z - a[1]) < 1.25 and h1 < 1.0 and x1 - x0 < 1.0: return 'trough'
    a = MOVES['podium'][0]
    if 6.7 < x < 9.55 and 1.7 < z < 8.0 and x1 < 9.72: return 'podium'
    for n in ('gateRace', 'gateTricks', 'gateFreeride'):
        a = MOVES[n][0]
        if abs(x - a[0]) < 2.95 and x0 > a[0] - 3.4 and x1 < a[0] + 3.4 and 6.9 < z < 9.75 and z1 < 10.4: return n
def flow(yard):
    """yard: name -> object of HutYard in hut coordinates (x, y = z of Unity, z up)."""
    from mathutils import Vector, Matrix
    count = {}
    for o in yard.values():
        me = o.data; par = list(range(len(me.vertices))); seen = {}
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for v in me.vertices:
            k = tuple(round(c, 4) for c in v.co)
            if k in seen: par[top(v.index)] = top(seen[k])
            else: seen[k] = v.index
        for e in me.edges: par[top(e.vertices[0])] = top(e.vertices[1])
        g = {}; [g.setdefault(top(i), []).append(i) for i in range(len(par))]; turned = {}; normals = [Vector(l.vector) for l in me.corner_normals]
        for p in g.values():
            c = [me.vertices[i].co for i in p]; b = [f(q[k] for q in c) for k in range(3) for f in (min, max)]; n = which(*b)
            if not n: continue
            old, new, a = MOVES[n]; R = Matrix.Rotation(math.radians(-a), 4, 'Z'); M = Matrix.Translation((*new, 0)) @ R @ Matrix.Translation((-old[0], -old[1], 0)); count.setdefault(n, {}).setdefault(o.name[8:], []).append(len(p))
            for i in p: me.vertices[i].co = M @ me.vertices[i].co; turned[i] = R.to_3x3()
        if turned:
            for f in me.polygons:
                for l in f.loop_indices:
                    if me.loops[l].vertex_index in turned: normals[l] = turned[me.loops[l].vertex_index] @ normals[l]
            me.update(); me.normals_split_custom_set(normals)
    for n, k in count.items(): print('[flow]', n, {a: (len(b), sum(b)) for a, b in k.items()})
def places():
    """Snowballs, bell, gong and their colliders in the two lists. From the delivery before this one (git, BASE), so it can run again."""
    import json, os, subprocess, hub_snug; BASE = '300c6ad'
    f = 'Assets/Alpspace/Hub/hut_parts.json'; old = lambda q: json.loads(subprocess.run(['git', 'show', f'{BASE}:{q}'], cwd=hub_snug.ROOT, capture_output=True, check=True).stdout.decode('utf-8'))
    def go(n, p): m = MOVES[n][0]; x, z = at(n, p[0] - m[0], p[2] - m[1]); return [round(x, 4), p[1], round(z, 4)]
    j = old(f)
    for t in j['toys']:
        if t['name'] == 'HutToySnowball':
            for p in t['places']: p['position'] = go('trough', p['position'])
    for c in j['colliders']:
        n = {'snow_trough': 'trough', 'bell_frame': 'bell', 'gong_frame': 'gong'}.get(c[0])
        if n: c[1] = go(n, c[1]); c[2] = [c[2][2], c[2][1], c[2][0]] if abs(MOVES[n][2]) == 90 else c[2]
    hub_snug.write(f, j); f = 'Assets/Alpspace/HutPlay/hut_play.json'; j = old(f)
    for t in j['pieces']:
        n = 'bell' if t['name'].startswith('PlayBell') else 'gong' if t['name'] == 'PlayGong' else None
        for p in t['places'] if n else (): p['position'] = go(n, p['position']); p['rotY'] = MOVES[n][2]
    hub_snug.write(f, j)
def fine():
    """HutFine: the podium's fittings lie among the small things of the room. The boots under the coat bench are new too."""
    import os, subprocess, bpy, hub_snug, hub_wear, hub_lib as B; from mathutils import Matrix; BASE = '300c6ad'; f = 'Assets/Alpspace/Hub/HutFine.fbx'; tmp = os.path.join(hub_snug.ROOT, 'output', 'flow', 'HutFine_base.fbx'); os.makedirs(os.path.dirname(tmp), exist_ok=True)
    open(tmp, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{f}'], cwd=hub_snug.ROOT, capture_output=True, check=True).stdout); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=tmp, colors_type='LINEAR'); out = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix(); out[o.name] = o
    flow({n: o for n, o in out.items() if n.startswith('HutFineYard')}); hub_wear.boots(out); B.export_fbx(sorted(out.values(), key=lambda o: o.name), os.path.join(hub_snug.ROOT, f))
if __name__ == '__main__':
    import sys
    places(); 'bpy' in sys.modules and fine()
