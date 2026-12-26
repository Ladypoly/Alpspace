"""The hut made smaller: room 18.0 x 13.0 m -> 15.4 x 11.6 m, side walls one course of logs lower (3.30 -> 2.97 m), ridge 8.1 -> 7.1 m, same pitch.
Front wall line, door, deck, gates and terrace stay. Works on the hut as it was modelled (git, commit BASE), never on its own result:
loose furniture moves whole, group by group (GROUPS); walls, floor, beams and roof are shortened only between the posts, trusses and windows (X, S, drop),
with their pictures cut instead of squeezed. Light maps' uvs stay.
bash tools/hub_run.sh hub_snug.py      writes HutCorner, HutRoom, HutFine, HutShared, HutTable, HutBakeOnly .fbx, hut_parts.json and HutPlay/hut_play.json
HUB_OUT=folder writes the meshes there instead, HUB_ONLY="HutRoom HutFine" only these and no lists. hub_wear.py puts jackets, scarves and helmets in.
hub_bowl.py calls yard() and outer() for the two outdoor files. snug(x, y, z) tells where any point of the old hut stands now."""
import os, sys, math, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); OUT = os.environ.get('HUB_OUT') or HUB; SRC = os.path.join(ROOT, 'output', 'snug', 'src'); BASE = 'f2c4530'
T = math.tan(math.radians(28)); COURSE = .33

def lerp(t, x):
    if x <= t[0][0]: return x + t[0][1] - t[0][0]
    for (a, p), (b, q) in zip(t, t[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return x + t[-1][1] - t[-1][0]
def step(a, b, v): t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
XT = [(0, 0), (1.97, 1.97), (4.15, 3.717), (4.55, 4.117), (6.75, 5.883), (7.15, 6.283), (8.95, 7.65), (9.6, 8.3), (10.88, 9.18)]      # posts of the front keep their width, the panes between them and the eaves get narrower
ZT = [(-14.5, -13.1), (-12.98, -12.33), (-9.9, -9.25), (-9.32, -9.12), (-3.4, -3.2), (-2.6, -2.6)]                                   # left: behind the back window, between it and the posters, before the jukebox
def X(x): return math.copysign(lerp(XT, abs(x)), x)
def S(z): return lerp(ZT, z)
def roof(x): return 3.3 + (9 - abs(x)) * T
def roof1(x): return 3.3 - COURSE + (7.7 - abs(x)) * T
def drop(x): return roof(x) - roof1(X(x))      # how far what lies on the roof slope comes down
def field(x, h):
    """How far anything of the building comes down."""
    if h <= 2.72: return 0
    top = roof(x) - .5
    if h >= top or top <= 3.7: return drop(x)
    return COURSE if h <= 3.7 else COURSE + (drop(x) - COURSE) * (h - 3.7) / (top - 3.7)
def front(x, h):
    """The same in the front wall: door head and its beam stay."""
    x = abs(x); b = drop(6.2)
    if x > 8.9: return COURSE if h > 2.7 else 0
    if h <= 3.04: return 0
    top = roof(x) - .12
    if h >= top: return drop(x)
    if top <= 4.84: return drop(x) * (h - 3.04) / (top - 3.04)
    return b * (h - 3.04) / 1.56 if h < 4.6 else b if h < 4.85 else b + (drop(x) - b) * (h - 4.85) / max(top - 4.85, .01)

# (name, x0, x1, z0, z1, h0, h1, dx, dz): the first box that holds the middle of a thing takes it along; wall = turns with a wall
GROUPS = [
    ('jukebox', -9.02, -8.15, -3.22, -2.1, -.1, 2.1, 1.3, 0),
    ('left wall', -9.02, -8.82, -14.0, -3.6, .9, 2.65, 1.3, 'S'), ('left wall', -8.82, -8.55, -14.0, -3.6, 1.1, 2.65, 1.3, 'S'),
    ('pictures', -9, -7.2, -14.8, -14.2, .85, 3.1, 1.11, 1.4), ('crossed skis', -7.2, -6.05, -14.8, -14.2, .85, 3.1, .90, 1.4), ('small pictures', -6.05, -5.0, -14.8, -14.2, .85, 3.1, .74, 1.4),
    ('clock', -5.0, -4.5, -14.8, -14.2, .85, 3.1, 8.73, 1.4), ('specials board', -4.5, -1.08, -14.8, -14.2, .85, 3.1, .12, 1.4), ('trophies', -1.08, 1.08, -14.8, -14.2, .85, 3.1, 0, 1.4),
    ('leaderboard', 1.08, 3.9, -14.8, -14.2, .85, 3.1, -.12, 1.4), ('photo', 3.9, 5.1, -14.8, -14.2, .85, 3.1, 0, 1.4), ('photos', 5.1, 6.4, -14.8, -14.2, .85, 3.1, -.05, 1.4), ('menu', 6.4, 8.4, -14.8, -14.2, .85, 3.1, -.65, 1.4),
    ('cushion', -3.3, -1.5, -12.4, -11.2, -.1, .4, .55, .3), ('hood', -6.7, -4.1, -10.9, -8.7, 1.9, 5.6, 1.3, .7), ('fire', -9.0, -2.2, -14.2, -6.7, -.2, 2.5, 1.3, .7),
    ('barrel table', -7.95, -5.7, -4.85, -3.3, -.1, 1.4, 1.4, -.3), ('drying rack', -4.3, -2.15, -2.45, -1.68, -.1, 2.0, 0, 0),
    ('door', -2.6, 2.6, -2.62, -1.0, -.1, 2.75, 0, 0),
    ('chandelier', -1.0, 1.0, -8.6, -6.735, 2.6, 7.62, 0, .4), ('chandelier beam', -.2, .2, -8.0, -7.2, 7.62, 7.8, 0, .4), ('map table', -2.2, 2.2, -9.7, -3.1, -.1, 1.6, 0, .4),
    ('spawn rug', -1.1, 1.1, -13, -11.3, -.1, .1, 0, 1.0),
    ('bar', 4.7, 9.02, -13.8, -8.55, -.1, 4.2, -1.3, .45), ('coats', 8.5, 9.02, -8.55, -6.83, -.1, 2.9, -1.3, .185),
    ('rack', 7.8, 9.02, -6.83, -1.8, .02, 2.98, -1.3, 0), ('rack', 8.4, 9.02, -6.83, -1.8, -.1, .02, -1.3, 0), ('show frame', 6.62, 8.05, -2.8, -1.64, -.1, 2.9, -1.3, 0), ('window bench', 4.5, 6.8, -2.3, -1.66, -.1, 1.2, -1.3, 0),
    ('long table', 2.85, 6.6, -7.85, -5.95, -.1, 6.2, -.6, 1.0)]
SHIFT = {}
for g in GROUPS: SHIFT.setdefault(g[0], g[7:])
SHIFT['table'] = SHIFT['map table']
STR = 7.5 / 8.8; STRZ = (-3.6, -6.6, -12.6)      # strings of lights inside hang from the trusses
def group(x, h, z):
    for g in GROUPS:
        if g[1] <= x <= g[2] and g[3] <= z <= g[4] and g[5] <= h <= g[6]: return g[0]
def hang(name, x, h):
    """How far a point of a group comes down: what hangs from the roof follows it."""
    if name == 'hood': return 0 if h < 3.3 else COURSE if h > 4.5 else COURSE * (h - 3.2) / 2.07
    if name == 'chandelier': return COURSE if h < 4.2 else COURSE + (drop(0) - COURSE) * (h - 4.2) / 3.49
    if name == 'chandelier beam': return drop(0)
    if name in ('bar', 'long table') and h > 3: d = SHIFT[name][0]; return roof(x) - roof1(x + d)
    return 0
def coat(z): return -7.575 + (z + 7.76) * .76
def snug(x, y, z, who=None):
    """Old point (Unity hut-local) -> where it is now. who: a group's name; 'string' for the lights inside; 'building' for walls, floor and roof; left out: found by place."""
    if z > -1.05 and not who: return (x, y, z)
    who = who or ('string' if 2.55 < y < 3.3 and min(abs(z - q) for q in STRZ) < .1 and abs(x) < 8.85 else group(x, y, z)) or 'building'
    if who == 'string': return (x * STR, y - COURSE, S(z))
    if who == 'building': return (X(x), y - field(x, y), S(z))
    dx, dz = SHIFT[who]
    if who == 'coats': return (x + dx, y, coat(z))
    return (x + dx, y - hang(who, x, y), S(z) if dz == 'S' else z + dz)

# --- meshes ----------------------------------------------------------------------------------------------------------
def source(f):
    """The file as it was before any of this."""
    p = os.path.join(SRC, os.path.basename(f))
    if not os.path.exists(p): os.makedirs(SRC, exist_ok=True); open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{f}'], cwd=ROOT, capture_output=True, check=True).stdout)
    return p
LOG = {}
def inside(name, a, b, c, n):
    """What becomes of a piece of the inside: None gone, or a function of its points. Also says whether its picture is to be cut."""
    x, z, h = c; s = b - a; kind = (name.split('_') + [''])[1]; timber = kind == 'Timber' and not name.startswith('HutFine')
    if name.startswith('HutSkin') or name == 'HutAll_Glass': return 'building', True
    if name.startswith('HutTable'): return 'table', False
    if h > 2.9 and (kind == 'Timber' or kind == 'Boards' and n == 4) and abs(roof(x) - h) < .3: return 'building', True      # the roof, out to its front edge
    if z > -1.05: return ('yard string' if abs(x) > 9.2 and h > 2.4 and -1.1 < a[1] < 5.3 else 'stay'), False
    if kind in ('Bulbs', 'Stone', 'Fx') and 2.55 < h < 3.35 and s[1] < .4 and min(abs(z - q) for q in STRZ) < .13 and (abs(z + 6.6) > .2 or abs(x) > 1.9) and not (h > 3.22 and s[0] < .5) and (h > 2.7 or abs(x) < 8.6): return 'string', False
    if kind == 'Timber' and abs(x) < 8.9 and -14.4 < z < -1.75 and h < 2.75 and b[2] > .03 and group(x, h, z): return group(x, h, z), False      # legs of the furniture
    if timber or kind == 'Wet' or (s[2] < .012 and (kind == 'Boards' and n < 5 and h < .012 or kind == 'Stone' and h < 0 and s[0] > 2)): 
        if timber and (z < -14.42 and z > -14.55 and s[0] < 3.5 and .8 < h < 2.9): return group(x, h, z), False
        if timber and 7.6 < h < 7.8 and s[1] < 2.2 and s[0] < .3 and s[1] > 1: return 'chandelier beam', False
        return 'building', True
    if abs(x) > 9.02 or z < -14.65 or h > 4.6 and not (group(x, h, z) in ('hood', 'chandelier')): return 'building', True
    if kind == 'Boards' and n == 4 and h > 3 and (roof(x) - h < .2 or z < -14.6): return 'building', True
    if name.startswith('HutFineRest_Timber') and (z < -14.55 or x < -8.99 or n < 2 or h > 2.9): return 'building', True
    if kind == 'Stone' and 3.2 < h < 4.6 and s[2] < .7 and min(abs(z - q) for q in (*STRZ, -9.1)) < .2 and abs(x) < 8.8 and not group(x, h, z) == 'hood': return 'building', True      # iron on the trusses
    if z > -1.75 and not group(x, h, z): return 'building', True
    g = group(x, h, z)
    if g: return g, False
    return ('building', True) if kind == 'Fx' else ('?', True)

def pieces(me):
    par = list(range(len(me.vertices)))
    def top(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges: par[top(e.vertices[0])] = top(e.vertices[1])
    g = {}; [g.setdefault(top(i), []).append(i) for i in range(len(par))]; return list(g.values())

def building(p, a, b, c, name=''):
    """The points of one piece of the shell, moved. None: this course of logs is gone."""
    import numpy as np
    x, z, h = c; s = b - a; q = p.copy(); wood = 'Timber' in name or 'Stone' in name
    if 'Timber' in name and (8.9 < abs(x) < 9.5 or z < -14.55 and h < 3.1) and z < -1.2 or 'Timber' in name and 9 < abs(x) < 9.5 and z < -.9:
        if 2.72 < h < 2.9 and s[2] > .3 and s[2] < .45: return None
        if 2.9 < h < 3.05 and s[2] < .13 and max(s) > 1: return None
    q[:, 0] = X(x) + (p[:, 0] - x) if s[0] < .34 and len(p) > 4 and 'Wet' not in name else [X(v) for v in p[:, 0]]
    q[:, 1] = S(z) + (p[:, 1] - z) if s[1] < .6 and h > .5 else [S(v) for v in p[:, 1]]
    if h > 2.9 and abs(z + 9.05) < .3 and s[1] < .4: q[:, 1] = p[:, 1] + .65      # the truss in front of the hood keeps its distance to it
    if -1.53 < z < -1.0 and h > 1.0 and s[1] < .8 and not (abs(x) > 8.9 and s[0] < .7): 
        q[:, 2] = [v[2] - front(v[0], v[2]) for v in p]
        if s[0] > 4 and h < 3.05: q[:, 2] = [min(w, max(roof1(v) + .05, 2.72)) if w > 2.9 else w for v, w in zip(q[:, 0], q[:, 2])]
    elif z > -1.25 and s[1] > 1 and s[1] < 2 and s[2] > .9: q[:, 2] -= drop(x)      # braces under the purlins
    elif 3.2 < a[2] and b[2] < 3.76 and s[0] > 4 or s[0] < .5 and h < 3.7 and roof(x) - h > .5: q[:, 2] -= 0 if h < 2.72 else COURSE
    elif s[0] < .34 and s[2] < .7: q[:, 2] -= field(x, h)
    else: q[:, 2] = [v[2] - field(v[0], v[2]) for v in p]
    return q

def recut(me, pts, old, new, uv, loops_of):
    """Slides the picture so that what was taken out is cut out: same grain, same size of stones."""
    import numpy as np
    d = new[pts] - old[pts]; m = d - d[np.argmin(np.abs(old[pts] - old[pts].mean(0)).sum(1))]
    if np.abs(m).max() < .004: return
    shift = np.zeros_like(old); shift[pts] = m
    for f in loops_of:
        l = np.arange(f.loop_start, f.loop_start + f.loop_total); v = [me.loops[i].vertex_index for i in l]; P = old[v]; U = uv[l]
        G = np.linalg.lstsq(P - P.mean(0), U - U.mean(0), rcond=1e-3)[0]; uv[l] = U + shift[v] @ G

def work(o, rule):
    import numpy as np, bmesh
    me = o.data; n = len(me.vertices); old = np.empty(n * 3); me.vertices.foreach_get('co', old); old = old.reshape(-1, 3); new = old.copy()
    nor = [tuple(q.vector) for q in me.corner_normals]; L = me.uv_layers['tex'] if 'tex' in me.uv_layers else None; uv = np.empty(len(me.loops) * 2); L and L.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); ps = pieces(me); owner = {}; gone = []
    for k, p in enumerate(ps):
        for i in p: owner[i] = k
    faces = [[] for _ in ps]; [faces[owner[f.vertices[0]]].append(f) for f in me.polygons]
    for k, p in enumerate(ps):
        P = old[p]; a, b = P.min(0), P.max(0); r, cut = rule(o.name, P, a, b, (a + b) / 2)
        if r is None: gone += p; continue
        new[p] = r
        if cut and L: recut(me, p, old, new, uv, faces[k])
    me.vertices.foreach_set('co', new.ravel()); L and L.data.foreach_set('uv', uv.ravel()); me.update(); me.normals_split_custom_set(nor)
    if gone:
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in gone], context='VERTS'); b.to_mesh(me); b.free()
    return old, new, len(gone)

def room_rule(name, P, a, b, c):
    import numpy as np
    x, z, h = c; g, cut = inside(name, a, b, c, len(P)); LOG.setdefault(g, []).append((name, a.round(2).tolist(), b.round(2).tolist())); q = P.copy()
    if g in ('building', '?'): return building(P, a, b, c, name), cut
    if g == 'stay': return P, False
    if g == 'yard string': return strand(P), False
    if g == 'string':
        k = [X_ * STR for X_ in P[:, 0]] if b[0] - a[0] > .6 else P[:, 0] - x + x * STR; q[:, 0] = k; q[:, 1] += S(z) - z; q[:, 2] -= COURSE; return q, False
    if g == 'coats': return coats(name, P, a, b, c)
    dx, dz = SHIFT[g]; q[:, 0] += dx; q[:, 1] += S(z) - z if dz == 'S' else dz; q[:, 2] -= [hang(g, v[0], v[2]) for v in P] if b[2] > 3 or g == 'chandelier' else 0
    return q, False
def coats(name, P, a, b, c):
    """Bench, boots, coats and picture between bar and rack: the bench shorter, the middle coat gone."""
    x, z, h = c; q = P.copy(); q[:, 0] -= 1.3; far = max(b - a)
    if h > 1.95: q[:, 1] += .185; return q, False
    if h > .85 and far < 1:
        if -7.99 < z < -7.53: return None, False
        q[:, 1] += .30 if z < -7.99 else -.10 if z < -7.2 or 'Stone' in name else -.02; return q, False
    if far > .9: q[:, 1] = [coat(v) for v in P[:, 1]]; return q, True
    q[:, 1] += coat(z) - z; return q, False
def strand(P):
    """The lights from the corner of the roof to the first post on the deck."""
    q = P.copy(); t = ((q[:, 1] + 1) / 6.2).clip(0, 1); q[:, 0] -= (1.3 * (1 - t)) * (1 if P[0, 0] > 0 else -1); q[:, 2] -= COURSE * (1 - t); return q

def yard(objs):
    """HutYard as modelled -> for the smaller hut: name in the gable, its rods, strings of lights, snow at the foot of the wall."""
    def rule(name, P, a, b, c):
        x, z, h = c; s = b - a; q = P.copy()
        if abs(x) < 5 and .4 < z < 1.6 and h > 3.4: 
            if 3.0 < abs(x) < 3.2 and b[0] - a[0] < .12:
                q[:, 0] += X(x) - x; q[:, 2] = P[:, 2] - drop(3.1) if s[2] < 1 else [v - drop(3.1) if v > 5 else v - .62 for v in P[:, 2]]; return q, False
            return sign(P), False
        if abs(x) > 9.5 and abs(x) < 9.9 and h > 2.3 and a[1] > -1.1 and b[1] < 5.3: return strand(P), False
        if 'Snow' in name and z < -.9 and s[0] > 3: return building(P, a, b, c, name), True
        return P, False
    for o in objs.values(): work(o, rule)
def sign(P): q = P.copy(); q[:, 0] *= .88; q[:, 2] = 6.66 + (P[:, 2] - 7.68) * .88; return q

def outer(objs):
    """HutOuter as modelled -> walls, roof, icicles and chimney of the smaller hut, the snow drawn in to its walls."""
    import numpy as np; big = max(pieces(objs['HutOuter_Snow'].data), key=len); n = len(big)
    def rule(name, P, a, b, c):
        x, z, h = c; s = b - a; q = P.copy()
        if len(P) == n and name.endswith('Snow'): 
            for i, (u, w, v) in enumerate(P):
                r = abs(u); k = 1 - step(9.9, 14, r); f = 1 - step(15.5, 19.5, -w); e = 1 - step(-1.1, .4, w)
                if abs(w + 1.2) < .02 and 9.2 < r < 10: q[i, 2] = -.02      # beside the narrower hut the snow closes up to the back edge of the deck
                if w > -1.25 and r > 9.6: continue
                q[i, 0] = u + (X(u) - u) * (k if r > 9.35 else 1) * f * e; q[i, 1] = w + (S(w) - w) * (k if r > 9.35 else 1) * f
            return q, True
        if abs(x) > 11.2 or z < -17 or z > 1.6 or h < -1.2: return P, False
        if -6.75 < x < -4.4 and -11 < z < -8.7 and h > 4.5:      # chimney, one course of stones shorter
            if 6.6 < h < 7.05: return None, False
            q[:, 0] += 1.3; q[:, 1] += .7; q[:, 2] -= COURSE + (.735 if h > 7.05 else 0); return q, False
        if abs(x) < 5 and .6 < z < 1.3 and h > 3.4 and ('Stone' in name or len(P) == 19): return sign(P), False
        if 'Snow' in name and len(P) < 14:      # icicles, short ones over the deck where heads are
            q[:, 0] += X(x) - x; q[:, 1] += S(z) - z; q[:, 2] -= drop(x); top = q[:, 2].max()
            if z > -1.7 and abs(x) > 10 and s[2] > .22: q[:, 2] = top - (top - q[:, 2]) * .22 / s[2]
            if abs(x) > 10: q[:, 0] -= math.copysign(.04, x)      # grown into the eave board, not a finger below it
            q[:, 2] += .055 if abs(x) > 10 else .03
            return q, False
        if 'Snow' in name and s[0] > 15 and h > 3: q[:, 0] = [X(v) for v in P[:, 0]]; q[:, 1] = [S(v) for v in P[:, 1]]; q[:, 2] = [v[2] - drop(v[0]) for v in P]; return q, True
        return building(P, a, b, c, name), True
    for o in objs.values():
        old, new, k = work(o, rule); print('[snug]', o.name, k, 'points gone')
    from mathutils import Vector; me = objs['HutOuter_Timber'].data; nor = [tuple(l.vector) for l in me.corner_normals]; mine = set()      # the boards under the eaves lie edge to edge on their rafters again
    for p in pieces(me):
        v = [me.vertices[i].co for i in p]; a, b = min(abs(q.x) for q in v), max(abs(q.x) for q in v)
        if len(p) == 4 and a > 7.98 and b < 9.21 and b - a > .1 and max(q.y for q in v) - min(q.y for q in v) > 14:
            mine |= set(p)
            for q in v: q.z = 2.830 - .4519 * (abs(q.x) - 8)
    for g in me.polygons:
        if g.vertices[0] in mine:
            for i in g.loop_indices: nor[i] = Vector((-.4118 if me.vertices[g.vertices[0]].co.x > 0 else .4118, 0, -.9113))
    me.normals_split_custom_set(nor); print('[snug] boards under the eaves:', len(mine) // 4)

def read(f):
    import bpy; from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=source('Assets/Alpspace/Hub/' + f), colors_type='LINEAR'); out = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix(); out[o.name] = o
    return out
def places(path):
    """Positions in the two lists: loose toys and pieces to play with."""
    s = subprocess.run(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8'); return json.loads(s)
def move(p, who=None): return [round(v, 4) for v in snug(p[0], p[1], p[2], who)]
def write(path, j):
    import re; t = json.dumps(j, indent=1); t = re.sub(r'\[\s+(-?[\d.]+),\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]', r'[\1, \2, \3]', t); open(os.path.join(ROOT, path), 'w', encoding='utf-8', newline='\n').write(t + '\n')
def lists():
    f = 'Assets/Alpspace/Hub/hut_parts.json'; j = places(f); now = json.load(open(os.path.join(ROOT, f), encoding='utf-8')); j['materials'] = now['materials']
    for t in j['toys']:
        for p in t['places']: p['position'] = move(p['position'])
    for c in j['colliders']:
        old = c[1]; c[1] = [round(v, 3) for v in snug(*c[1])]
        if c[0] == 'coat_bench': c[2][2] = 1.1
        print('[snug] collider', c[0], old, '->', c[1])
    write(f, j)
    f = 'Assets/Alpspace/HutPlay/hut_play.json'; j = places(f); P = j['points']
    for k, v in P.items():
        if k != 'desk': P[k] = [move(q) for q in v] if isinstance(v[0], list) else move(v)
    for t in j['pieces']:
        for p in t['places']: p['position'] = move(p['position'], 'clock' if t['name'] in ('PlayCuckoo', 'PlayShutter', 'PlayPendulum') else None)
    write(f, j)
def main():
    import bpy; sys.path.insert(0, os.path.join(ROOT, 'tools')); import hub_lib as B, hub_wear; only = os.environ.get('HUB_ONLY', '').split()
    for f in ('HutCorner', 'HutRoom', 'HutFine', 'HutShared', 'HutTable', 'HutBakeOnly'):
        if only and f not in only: continue
        objs = read(f + '.fbx'); n0 = n1 = 0
        for o in objs.values():
            o.data.calc_loop_triangles(); n0 += len(o.data.loop_triangles); work(o, room_rule)
        hub_wear.wear(objs, f); [o.data.calc_loop_triangles() for o in objs.values()]; n1 = sum(len(o.data.loop_triangles) for o in objs.values())
        B.export_fbx(sorted(objs.values(), key=lambda o: o.name), os.path.join(OUT, f + '.fbx')); print('[snug]', f, n0, '->', n1, 'triangles')
    if only: return
    json.dump(LOG, open(os.path.join(ROOT, 'output', 'snug', 'groups.json'), 'w')); print('[snug] groups', {k: len(v) for k, v in LOG.items()})
    for q in LOG.get('?', []): print('[snug] ?', q)
    lists()
if __name__ == '__main__': main()
