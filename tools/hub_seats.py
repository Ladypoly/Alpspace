"""Seats as big as the one who sits on them. The app's marker on a free seat is a ring 0.59 m across; benches were 0.30 to 0.44 m deep, stools 0.36 m wide.
Nothing is scaled out of shape: a bench gets more boards of the same width and planks beside its legs, blankets that hung over the edge lie flat, round
things grow from their middle and keep their rim, what gets longer keeps its grain. Every new part lies on the light of the part it was copied from, so
the bake stays (uv 'lm'); a new bake gives the copies the light of their twins. Where the twin has the shadow of a blanket baked in, the copy takes
only the clean stretch of it (the numbers after a way: axis, from, to), drawn out over its length.
bash tools/hub_run.sh hub_seats.py [folder]     reads the models as they were (git, commit BASE), never its own result, and writes HutRoom, HutFine,
HutTerrace, HutYard .fbx (into the folder instead, for a look). If one of these is ever made anew by another script, run this one after it with
HUB_SRC=folder of those files. Places of the seats: tools/SeatBuild.cs; what stops a body: hub_layout.py and hub_terrace.py. Hut-local metres, x, y = Unity z, up z."""
import os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); BASE = '619a319'; FILES = ('HutRoom', 'HutFine', 'HutTerrace', 'HutYard')
GRAIN = 2.2      # metres of wood along one width of the picture

# ---- ways to move the points of a part: P (n, 3) -> P
def by(x=0, y=0, h=0): return lambda P: P + np.array([x, y, h])
def then(*fs):
    def go(P):
        for f in fs: P = f(P)
        return P
    return go
def longer(ax, cut, d):      # everything beyond the cut goes d further: the part gets longer, its end keeps its shape
    def go(P): Q = P.copy(); Q[:, ax] += np.where((P[:, ax] - cut) * np.sign(d) > 0, d, 0); return Q
    return go
def spread(ax, mid, core, d):      # both ends d further out, even in between
    def go(P): Q = P.copy(); Q[:, ax] += d * np.clip((P[:, ax] - mid) / core, -1, 1); return Q
    return go
def squeeze(ax, a, b, a1, b1):      # a..b becomes a1..b1
    def go(P): Q = P.copy(); Q[:, ax] = a1 + (P[:, ax] - a) * (b1 - a1) / (b - a); return Q
    return go
def rounder(c, core, d):      # grows from its middle, the rim (outside core) keeps its shape
    def go(P):
        Q = P.copy(); v = P[:, :2] - c; r = np.maximum(np.hypot(v[:, 0], v[:, 1]), 1e-9); Q[:, :2] += v * (d * np.minimum(r / core, 1) / r)[:, None]; return Q
    return go
def outward(c, d):      # away from c, as one piece
    def go(P): m = (P.min(0) + P.max(0))[:2] / 2 - c; m = m / np.hypot(*m) * d; return P + np.array([m[0], m[1], 0])
    return go
def thicker(k):      # a straight pole round its own line
    def go(P): m = P.mean(0); a = np.linalg.svd(P - m, full_matrices=False)[2][0]; l = m + np.outer((P - m) @ a, a); return l + (P - l) * k
    return go
def rods(c, k):      # the straight irons between the legs of a stool: their line grows from the middle, they stay as thin
    def go(P): m = P.mean(0); a = np.linalg.svd(P - m, full_matrices=False)[2][0]; l = m + np.outer((P - m) @ a, a); Q = P.copy(); Q[:, :2] += (l[:, :2] - c) * (k - 1); return Q
    return go
def radial(c, d):      # each point further from c: for the boards of the curved bench
    def go(P): v = P[:, :2] - c; Q = P.copy(); Q[:, :2] += v / np.hypot(v[:, 0], v[:, 1])[:, None] * d; return Q
    return go
def lay(ax, m, top, lo, hi, uv):      # a fur or blanket that hung over the edges lies on the wider bench, m + lo to m + hi (None: hangs there as before). Its picture is the sheet rolled out: that says how far out a point belongs
    def go(P):
        Q = P.copy(); d = P[:, ax] - m; flat = np.abs(d) < .13; U = np.c_[uv, np.ones(len(P))]; h0 = np.median(P[flat, 2]) if flat.any() else top + .006
        s = U @ np.linalg.lstsq(U[flat], d[flat], rcond=None)[0] if flat.sum() > 5 else np.sign(d) * (.187 + top - P[:, 2])      # the lining at the edge, a strip of its own under the fur
        for i in np.where(~flat)[0]:
            e = hi if d[i] > 0 else lo
            if e is None: continue
            out = abs(s[i]) - abs(e); q = np.sign(d[i]); g = h0 - top
            if out < 0: Q[i, ax], Q[i, 2] = m + s[i], h0
            else: Q[i, ax], Q[i, 2] = m + e + q * min(out, g), h0 - max(out - g, 0) - .4 * min(out, g)
        return Q
    return go

# ---- what stands where
STOOLS = [(3.822, -8.530), (3.758, -9.410), (3.841, -10.530), (3.722, -11.270), (3.898, -12.172), (-4.781, -4.720), (-6.151, -4.650)]; HIGH_OUT = .115
STUMPS = [(1.62 * math.cos(math.radians(54 + 72 * k)), -7.2 + 1.62 * math.sin(math.radians(54 + 72 * k))) for k in range(5)] + [(-14.55, -.42), (-13.55, -.283), (-12.621, -.625), (-17.08, 5.20), (-15.16, 5.20)]; LOW_OUT = .122
AWAY = {6: (-.09, .57)}      # the second stool at the barrel stands clear of the wider armchair
CHAIR, CA = np.array((-6.70, -5.42)), math.radians(78); CX, CY = np.array((math.cos(CA), math.sin(CA))), np.array((-math.sin(CA), math.cos(CA)))      # as in hub_cosy.py: CX to its left arm, -CY the way it looks
def roomier(whole):      # armchair: arms further apart, seat longer in front; back, arms and feet keep their thickness
    def go(P):
        Q = P.copy(); v = P[:, :2] - CHAIR; lx, ly = v @ CX, v @ CY
        if whole: lx, ly = np.full(len(P), lx.mean()), np.full(len(P), ly.mean())
        Q[:, :2] += np.outer(.060 * np.clip(lx / .20, -1, 1), CX) - np.outer(.060 * np.clip((.06 - ly) / .22, 0, 1), CY); return Q
    return go
PIT = (-6.9, 3.0); INNS = (2.45, 7.95); EMBERS = (-16.12, 5.20)

def rule(name, P, uv):
    """None: stays. Else a list of (way, how far its grain slides, new normals): the first is the part itself, the others are copies of it."""
    a, b = P.min(0), P.max(0); x, y, h = (a + b) / 2; s = b - a; n = len(P); kind = name.replace('_Far', '').split('_')[-1]; soft = kind in ('Soft', 'Fur', 'Props'); same = lambda P: P
    one = lambda f, new=False: [(f, 0, new)]
    if name.startswith(('HutRoom', 'HutFine')):
        # stools with an iron ring, at the bar and at the barrel
        if 'Nook' in name and -7.32 < a[0] and b[0] < -6.15 and -5.96 < y < -4.9 and b[2] < 1.08 and b[2] > .03 and math.hypot(*(np.array((x, y)) - CHAIR)) < .55 and not (abs(x + 7.17) < .16 and y < -5.94): return one(roomier(n < 60 and b[2] < .2 or soft))
        for k, c in enumerate(STOOLS):
            go = by(*AWAY.get(k, (0, 0)))
            if math.hypot(x - c[0], y - c[1]) < .22 and max(s[0], s[1]) < .42 and b[2] < .73 and a[2] > -.03:
                c = np.array(c)
                if a[2] > .54: return one(then(rounder(c, .14, HIGH_OUT), go))
                if kind == 'Timber': return one(then(thicker(1.18), outward(c, .088), go))
                if s[2] < .04 and a[2] > .15: return one(then(rods(c, STOOL_K), go))
        for c in STUMPS[:5]:
            if math.hypot(x - c[0], y - c[1]) < .05 and s[0] < .4 and b[2] < .5: return one(rounder(np.array(c), .13, LOW_OUT))
        # long table: two boards more on each bench, one on either side, two planks a leg
        for m in (-6.6, -5.2):
            if not (2.5 < a[0] and b[0] < 5.7 and abs(y - m) < (.22 if soft and s[1] < .03 else .09)): continue      # (the lining of a fur's edge is a strip of its own)
            if s[0] > 3 and .40 < h < .46: q = 1 if y > m else -1; return [(same, 0, False), (by(y=q * .150), .37, False, (0, 2.6, 3.4) if m < -6 else (0, 3.9, 5.6))]
            if s[0] < .06 and .2 < s[1] < .27 and b[2] < .42: return [(by(y=-.1275), 0, False), (by(y=.1275), .21, False)]
            if soft and a[2] < .36 and s[0] > .7: return one(lay(1, m, .452, -.298, .298, uv), True)
        # bench under the window: a board more in front
        if 3.3 < a[0] and b[0] < 5.45 and -2.25 < a[1] and b[1] < -1.6 and b[2] < .9:
            D = .1465
            if kind == 'Boards':
                if s[0] > 2 and s[1] < .01: return one(by(y=-D)) if y < -2.1 else None
                if s[0] > 2 and h > .4 and y < -2.1: return [(same, 0, False), (by(y=-D), .41, False, (0, 3.35, 4.1))]
                if s[0] < .06 and s[1] > .35: return [(squeeze(1, a[1], b[1], a[1] - D, a[1] - D + .2605), 0, False), (squeeze(1, a[1], b[1], b[1] - .2605, b[1]), .3, False)]
                if s[0] > 1.7 and s[1] < .05: return one(by(y=-D))
        return None
    if name.startswith('HutYard'):
        # bench beside the door
        if 4.55 < a[0] and b[0] < 6.65 and -.25 < a[1] and b[1] < .32 and b[2] < .56 and a[2] > -.03:
            D = .1465
            if kind == 'Boards':
                if s[0] > 1.8: return [(same, 0, False), (by(y=D), .33, False, (0, 4.63, 5.5))] if y > .15 else None
                if s[1] > .4: return one(longer(1, .05, D))
                if y > .1: return one(by(y=D))
        # curved bench at the fire bowl: a row of boards more at the back
        c = np.array(PIT); r = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1])
        if r.min() > 1.6 and r.max() < 2.4 and x < -7.6 and b[2] < .56 and a[2] > -.05:
            if kind == 'Boards': return [(same, 0, False), (radial(c, ROW), .29, False)] if r.min() > 1.86 else None
            if kind == 'Timber': return one(outward(c, .10))
            if kind == 'Snow': return one(outward(c, .15))
        return None
    if name.startswith('HutTerrace'):
        # five metres of bench along the back rail: a board more in front
        if -16.4 < a[0] and b[0] < -11.3 and -2.45 < a[1] and b[1] < -1.88 and b[2] < .61 and a[2] > -.05:
            D = .1445
            if kind == 'Timber':
                if s[0] > 4 and -2.0 < y and h < .47: return [(same, 0, False), (by(y=D), .27, False, (0, -14.55, -13.2))]
                if s[0] < .1 and s[1] > .35: return one(longer(1, -2.1, D))
                if s[0] < .1 and y > -2.05: return one(by(y=D))
            if soft and s[0] < .5 and a[2] > .44: return one(then(spread(0, x, .16, .075), spread(1, y, .14, .075), by(y=.055)))
        for k, c in enumerate(STUMPS[5:]):
            if math.hypot(x - c[0], y - c[1]) < .05 and s[0] < .4 and b[2] < .5: return one(then(rounder(np.array(c), .13, LOW_OUT), by(.06, .06) if k == 2 else same))
        # benches of the two tables under the parasols: two boards more on the far side
        for m in INNS:
            if abs(y - m) > .95: continue
            for q in (-1, 1):
                X = -12.8 + q * .60
                if abs(x - X) > .10 or b[2] > .60: continue
                if kind == 'Timber' and s[1] > 1.6: return [(same, 0, False), (by(q * .3035), .31, False, (1, m - .82, m) if (q > 0) == (m < 5) else (1, m, m + .82) if m < 5 else (1, m - .82, m) if q > 0 else (1, m - .1, m + .82))]
                if kind == 'Timber' and s[0] > .2 and s[1] < .1: return [(same, 0, False), (by(q * .2455), .23, False)]
                if soft and a[2] < .40: return one(lay(0, X, .458, None if q > 0 else -.452, .452 if q > 0 else None, uv), True)
                if soft and s[0] < .5 and a[2] > .43: return one(then(spread(0, x, .14, .075), spread(1, y, .12, .075), by(q * .08)))
        # plank benches at the fire dish: longer, a second plank and second blocks behind the first
        for q in (-1, 1):
            Y = EMBERS[1] + q * .98
            if abs(y - Y) > .06 or abs(x - EMBERS[0]) > .61 or kind != 'Timber' or b[2] > .46: continue
            if s[0] > 1: f = spread(0, EMBERS[0], .3, .10); return [(f, 0, False), (then(f, by(y=q * .305)), .4, False)]
            if s[0] < .30 and s[2] > .3 and s[1] < .3: f = by(.08 if x > EMBERS[0] else -.08); return [(f, 0, False), (then(f, by(y=q * .29)), .2, False)]
    return None
ROW = .2075; STOOL_K = 1.56

# ---- one mesh
def part(A, U, P, ax, lo, hi):      # how far the light of a face slides so that the whole length shows only what lies between lo and hi
    a, b = P[:, ax].min(), P[:, ax].max(); e = A - A.mean(0); G = np.linalg.lstsq(e, U - U.mean(0), rcond=1e-3)[0]; d = np.zeros_like(A); d[:, ax] = lo + (A[:, ax] - a) * (hi - lo) / (b - a) - A[:, ax]; return d @ G if np.ptp(A[:, ax]) > .5 * (b - a) / 40 else np.zeros_like(U)
def work(o):
    import bpy, hub_snug as S
    me = o.data; nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.corner_normals; NL = len(me.loops)
    nor = np.empty(NL * 3); me.corner_normals.foreach_get('vector', nor); nor = nor.reshape(-1, 3); lv = np.empty(NL, int); me.loops.foreach_get('vertex_index', lv)
    ps = S.pieces(me); owner = np.empty(nv, int)
    for k, p in enumerate(ps): owner[p] = k
    flat = np.empty((nv, 2)); q = np.empty(NL * 2); me.uv_layers['tex'].data.foreach_get('uv', q); flat[lv] = q.reshape(-1, 2); todo = {k: r for k, p in enumerate(ps) for r in [rule(o.name, co[p], flat[p])] if r}
    if not todo: return None
    faces = {k: [] for k in todo}
    for f in me.polygons:
        k = owner[f.vertices[0]]
        if k in faces: faces[k].append((f.index, f.loop_start, f.loop_total, f.material_index))
    uvs = {}
    for u in me.uv_layers: q = np.empty(NL * 2); u.data.foreach_get('uv', q); uvs[u.name] = q.reshape(-1, 2)
    col = {c.name: (c, np.array([d.color for d in c.data])) for c in me.color_attributes}; new = co.copy(); tex = uvs['tex'].copy(); nor1 = nor.copy(); add = dict(v=[], f=[], uv={k: [] for k in uvs}, col={k: [] for k in col}, n=[], m=[]); base = nv; made = 0
    for k, ways in todo.items():
        if not faces[k]: continue
        p = np.array(ps[k]); at = {v: i for i, v in enumerate(p.tolist())}; P = co[p]; wood = 'Boards' in o.name or 'Timber' in o.name; size = np.ptp(P, axis=0); bark = 'Timber' in o.name and min(size[:2]) > .28 and max(size[:2]) < .42 and .3 < size[2] < .5; u0 = uvs['tex'][faces[k][0][1]][0]
        for w, (fn, slide, fresh, *clean) in enumerate(ways):
            Q = fn(P); d = Q - P; T = {}; N = {}
            for i, st, m, mat in faces[k]:
                L = np.arange(st, st + m); idx = [at[v] for v in lv[L]]; U = uvs['tex'][L].copy(); A = P[idx]; B = Q[idx]
                # along the grain (u) the picture keeps its size: longer wood shows more of it. Across, a board's picture is as wide as the board
                e = A - A.mean(0); G = np.linalg.lstsq(e, U[:, 0] - U[:, 0].mean(), rcond=1e-3)[0]
                n0 = np.cross(A[1] - A[0], A[-1] - A[0]); g = np.linalg.norm(G)
                if wood and abs(g * GRAIN - 1) < .25 and np.ptp(along := d[idx] @ (G / g)) > .004: U[:, 0] += along * g
                if bark and abs(n0[2]) < .3 * np.linalg.norm(n0): U[:, 0] = u0 + (U[:, 0] - u0) / 1.6      # bark of a stump: as coarse upwards as it now is around
                U[:, 0] += slide; T[i] = U; N[i] = nor[L]
            if fresh:      # soft things that lie differently now: round normals of their own
                import collections; acc = collections.defaultdict(lambda: np.zeros(3)); key = lambda q: tuple(np.round(q, 4))
                for i, st, m, mat in faces[k]:
                    q = Q[[at[v] for v in lv[st:st + m]]]; fn_ = sum((np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, m - 1)), np.zeros(3))
                    for z in q: acc[key(z)] += fn_
                for i, st, m, mat in faces[k]:
                    q = Q[[at[v] for v in lv[st:st + m]]]; r = np.array([acc[key(z)] for z in q]); r /= np.maximum(np.linalg.norm(r, axis=1), 1e-9)[:, None]; N[i] = r
            if w == 0:
                new[p] = Q
                for i, st, m, mat in faces[k]: tex[st:st + m] = T[i]; nor1[st:st + m] = N[i]
            else:
                add['v'].append(Q)
                for i, st, m, mat in faces[k]:
                    add['f'].append([base + at[v] for v in lv[st:st + m]]); add['n'].append(N[i]); add['m'].append(mat)
                    for u in uvs: add['uv'][u].append(T[i] if u == 'tex' else uvs[u][st:st + m] + (part(P[[at[v] for v in lv[st:st + m]]], uvs[u][st:st + m], P, *clean[0]) if clean and u == 'lm' else 0))
                    for c, (q, val) in col.items(): add['col'][c].append(val[st:st + m] if q.domain == 'CORNER' else val[lv[st:st + m]])
                base += len(P); made += 1
    F = [list(f.vertices) for f in me.polygons] + add['f']; V = np.vstack([new] + add['v']); m2 = bpy.data.meshes.new(me.name); m2.from_pydata(V.tolist(), [], F); [m2.materials.append(m) for m in me.materials]
    m2.polygons.foreach_set('material_index', [f.material_index for f in me.polygons] + add['m']); m2.polygons.foreach_set('use_smooth', [True] * len(F))
    for u in uvs: l = m2.uv_layers.new(name=u); l.data.foreach_set('uv', np.vstack([tex if u == 'tex' else uvs[u]] + add['uv'][u]).astype(np.float32).ravel())
    for c, (q, val) in col.items():
        l = m2.color_attributes.new(name=c, type=q.data_type, domain='CORNER'); full = val if q.domain == 'CORNER' else val[lv]; l.data.foreach_set('color', np.vstack([full] + add['col'][c]).astype(np.float32).ravel())
    m2.normals_split_custom_set([tuple(q) for q in np.vstack([nor1] + add['n'])]); m2.update(); n0 = sum(len(f.vertices) - 2 for f in me.polygons); n1 = sum(len(f) - 2 for f in F); was = me; o.data = m2; m2.name = was.name; return len(todo), made, n0, n1

def read(f):
    import bpy; from mathutils import Matrix
    src = os.environ.get('HUB_SRC'); p = os.path.join(src, f + '.fbx') if src else os.path.join(ROOT, 'output', 'seats', 'src', f + '.fbx')
    if not src and not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:Assets/Alpspace/Hub/{f}.fbx'], cwd=ROOT, capture_output=True, check=True).stdout)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p, colors_type='LINEAR'); out = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix(); out[o.name] = o
    return out
def main():
    import hub_lib as B; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; out = os.path.abspath(a[0]) if a else HUB
    for f in FILES:
        obs = read(f); t = [0, 0]
        for n, o in sorted(obs.items()):
            r = work(o)
            if r: print(f'[seats] {n:26s} {r[0]:3d} parts changed, {r[1]:3d} added, {r[2]} -> {r[3]} triangles'); t[0] += r[2]; t[1] += r[3]
        B.export_fbx(sorted(obs.values(), key=lambda o: o.name), os.path.join(out, f + '.fbx')); print('[seats]', f, 'triangles', t[1] - t[0], 'more')
if __name__ == '__main__': main()
