"""Closes and straightens the hut in the delivered models, in place:
- roof boards, floor and both decks: neighbours share their corners (also where one board ends beside the middle of another), one height each, narrow end joints; a dark sheet over the roof boards
- timbers: their pictures no longer reach the pale edge of the photo, nor are they squeezed or stretched across a narrow side
- the four roof trusses anew: rafters let into the tie beam, king post on it, straight struts, iron straps that lie on the wood, with bolts
- the trunk under the table: its bark runs round it in even steps, no side with one stretched line
- the mortar between the flagstones round the hearth lies under all of them, above the boards
- the firs past the edge of the cliff stand on firm snow
Runs once on the models as hub_fort.py and hub_mend.py left them.      bash tools/hub_run.sh hub_weld.py [parts: roof floor deck grain truss trees stump bed lift]"""
import hashlib, math, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy, numpy as np
from mathutils import Vector
import hub_lib as B, hub_wear as WR
from hub_lib import V, Part, rbox, lathe
from hub_hq import P3, to, finish, hewn
from hub_fort import read, HUB
DO = [a for a in sys.argv[1:] if a in ('roof', 'floor', 'deck', 'grain', 'truss', 'trees', 'stump', 'bed', 'lift')] or ['roof', 'floor', 'deck', 'grain', 'truss', 'trees', 'stump', 'bed', 'lift']
TAN = math.tan(math.radians(28)); CO, SI = math.cos(math.radians(28)), math.sin(math.radians(28))
def under(x): return 7.0642 - abs(x) * TAN      # underside of the roof boards
# ------------------------------------------------------------------------------------------------ boards that share their corners
def weld(objs, test, height, name, joint=None, up=1):
    F = []      # object, polygon, corners [x, y], per corner: tex, lm, tint
    for o in objs:
        me = o.data; T, L, C = me.uv_layers['tex'].data, me.uv_layers['lm'].data, me.color_attributes['tint'].data
        for p in me.polygons:
            if test(p): F.append([o, p.index, [list(me.vertices[i].co[:2]) for i in p.vertices], [(*T[i].uv, *L[i].uv, *C[i].color) for i in p.loop_indices]])
    if joint:      # the dark joint at the end of a board: narrower
        cut = []
        for f in F:
            a = np.array(f[2]); lo, hi = a.min(0), a.max(0)
            if len(a) == 4 and hi[1] - lo[1] < .0085 and hi[0] - lo[0] > .02: cut.append((lo[0], hi[0], hi[1], lo[1] + joint))
        cut = np.array(cut)
        for f in F:
            a = np.array(f[2]); lo, hi = a.min(0), a.max(0); k = cut[(abs(cut[:, 0] - lo[0]) < .003) & (abs(cut[:, 1] - hi[0]) < .003)]
            for q in f[2]:
                for c in k:
                    if abs(q[1] - c[2]) < .0012: q[1] = float(c[3]); break
        print('[weld]', name, 'joints', len(cut))
    pts = []; grid = {}      # corners closer than 2 mm become one
    def spot(q):
        i, j = int(math.floor(q[0] / .004)), int(math.floor(q[1] / .004))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for k in grid.get((i + a, j + b), ()):
                    if math.hypot(pts[k][0] - q[0], pts[k][1] - q[1]) < .002: return k
        pts.append(tuple(q)); grid.setdefault((i, j), []).append(len(pts) - 1); return len(pts) - 1
    for f in F: f.append([spot(q) for q in f[2]])
    X = np.array(pts); added = 0; new = defaultdict(list)
    for o, idx, _, at, ids in F:
        ring = []; ra = []; corner = []; n = len(ids)
        for k in range(n):
            i, j = ids[k], ids[(k + 1) % n]
            if i == j: continue
            corner.append(len(ring)); ring.append(i); ra.append(at[k]); a, d = X[i], X[j] - X[i]; l2 = float(d @ d); t = ((X - a) @ d) / l2; off = np.abs((X[:, 0] - a[0]) * d[1] - (X[:, 1] - a[1]) * d[0]) / math.sqrt(l2)
            for m in sorted(np.where((off < .0016) & (t * math.sqrt(l2) > .002) & ((1 - t) * math.sqrt(l2) > .002))[0], key=lambda m: t[m]): ring.append(int(m)); ra.append(tuple(p + (q - p) * float(t[m]) for p, q in zip(at[k], at[(k + 1) % n]))); added += 1
        if len(ring) < 3: continue
        if len(corner) == 4 and len(ring) > 4:      # two long sides, zipped together: no thin triangles along a side
            N = len(ring); side = [[(corner[s] + e) % N for e in range((corner[(s + 1) % 4] - corner[s]) % N + 1)] for s in range(4)]; ln = [len(s) for s in side]; s = 0 if ln[0] + ln[2] >= ln[1] + ln[3] else 1; A, Z = side[s], side[(s + 2) % 4][::-1]; E1, E2 = side[(s + 3) % 4], side[(s + 1) % 4]
            if len(E1) == 2 and len(E2) == 2:
                i = j = 0; d = X[ring[A[-1]]] - X[ring[A[0]]]; pr = lambda k: float((X[ring[k]] - X[ring[A[0]]]) @ d)
                while i < len(A) - 1 or j < len(Z) - 1:
                    if j == len(Z) - 1 or i < len(A) - 1 and pr(A[i + 1]) <= pr(Z[j + 1]): t = (A[i], A[i + 1], Z[j]); i += 1
                    else: t = (A[i], Z[j + 1], Z[j]); j += 1
                    new[o.name].append([(ring[k], ra[k]) for k in t])
                continue
        new[o.name].append([(ring[k], ra[k]) for k in range(len(ring))])
    P = [Vector((x, y, height(x, y))) for x, y in pts]
    for o in objs:
        me = o.data; gone = {f[1] for f in F if f[0] is o}
        if not gone: continue
        nor = [tuple(c.vector) for c in me.corner_normals]; b = bmesh.new(); b.from_mesh(me); N = b.loops.layers.float_vector.new('nn')
        for l, q in zip((l for f in b.faces for l in f.loops), nor): l[N] = q
        b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); T, L = b.loops.layers.uv['tex'], b.loops.layers.uv['lm']; C = b.loops.layers.float_color['tint']; vs = {}; tris = 0
        for f in new[o.name]:
            for k, _ in f:
                if k not in vs: vs[k] = b.verts.new(P[k])
            try: g = b.faces.new([vs[k] for k, _ in f])
            except ValueError: continue
            g.smooth = True
            g.normal_update(); n = g.normal.copy(); n = n if n.z * up > 0 else -n; tris += len(f) - 2
            for l, (_, a) in zip(g.loops, f): l[T].uv = a[:2]; l[L].uv = a[2:4]; l[C] = a[4:]; l[N] = n
        b.to_mesh(me); b.free(); nor = [tuple(q.vector) for q in me.attributes['nn'].data]; me.attributes.remove(me.attributes['nn']); me.normals_split_custom_set(nor); print('[weld]', name, o.name, 'boards', len(gone), 'triangles', tris)
    print('[weld]', name, 'corners', len(pts), 'put in beside a neighbour', added)
# ------------------------------------------------------------------------------------------------ the grain on timbers
STRIP = ((0, 296), (304, 296), (608, 296), (912, 416), (1336, 416)); PX = 2048 / 2.2
def grain(o):
    me = o.data; U = me.uv_layers['tex'].data; far = o.name.endswith('_Far'); own = {}; done = 0
    for k, p in enumerate(WR.pieces(me)):
        for i in p: own[i] = k
    groups = defaultdict(list)
    for p in me.polygons:
        uv = np.array([U[i].uv for i in p.loop_indices]) * 2048; y = 2048 - uv[:, 1]; s = next((k for k, (a, h) in enumerate(STRIP) if a - (400 if k == 0 else 2) <= y.min() and y.max() <= a + h + 2), None)
        if s is None: continue
        if far:
            a, h = STRIP[s]; lo, hi = a + .085 * h, a + .915 * h
            if s < 3 and (y.min() < lo or y.max() > hi):
                for i in p.loop_indices: v = 2048 - U[i].uv[1] * 2048; U[i].uv[1] = 1 - (a + .085 * h + .83 * (v - a)) / 2048
                done += 1
            continue
        groups[(own[p.vertices[0]], s, *((-1, p.index) if y.min() < -2 else (round(y.min() / 5), round(y.max() / 5))))].append(p)
    for (k, s, *_), ps in groups.items():
        a, h = STRIP[s]; lo, hi = (a + .085 * h, a + .915 * h) if s < 3 else (a + 4, a + h - 4); W = []; ymin = 1e9; ymax = -1e9
        for p in ps:
            uv = [U[i].uv for i in p.loop_indices]; span = (max(q[0] for q in uv) - min(q[0] for q in uv)) * 2.2; ys = [2048 - q[1] * 2048 for q in uv]; ymin = min(ymin, *ys); ymax = max(ymax, *ys)
            if span > .004: W.append(p.area * (2 if len(p.vertices) == 3 else 1) / span)
        if not W: continue
        w = float(np.median(W)); want = hi - lo if ymin < -2 else min(hi - lo, max(w * PX, 6)); have = ymax - ymin
        if have < 8 and w > .03 or ymin < -2:      # a log's side that got a single line of the picture, or a side that ran off the sheet
            for p in ps:
                L = list(p.loop_indices); co = [me.vertices[me.loops[i].vertex_index].co for i in L]; q = [U[i].uv[0] for i in L]; g = Vector()
                for i in range(len(L)): g += (co[i] - p.center) * (q[i] - sum(q) / len(q))
                if g.length < 1e-9: continue
                c = p.normal.cross(g.normalized()); s_ = [(x - p.center).dot(c) for x in co]; m0 = min(s_); mid = min(max(ymin, lo + want / 2), hi - want / 2)
                for i, x in zip(L, s_): U[i].uv[1] = 1 - (mid - want / 2 + min(want, (x - m0) * PX)) / 2048
                done += 1
            continue
        if s >= 3 or have < 1: continue
        if ymin >= lo - 1 and ymax <= hi + 1 and .7 < have / want < 1.4: continue
        slack = (hi - lo) - want; r = int(hashlib.md5(f'{o.name}{k}{s}{round(ymin)}'.encode()).hexdigest()[:6], 16) / 0xffffff; c = (ymin + ymax) / 2; c = lo + want / 2 + slack * r if have > .7 * (hi - lo) else min(max(c, lo + want / 2), hi - want / 2)
        for p in ps:
            for i in p.loop_indices: y = 2048 - U[i].uv[1] * 2048; U[i].uv[1] = 1 - (c + (y - (ymin + ymax) / 2) * want / have) / 2048
            done += 1
    print('[grain]', o.name, 'sides', done, 'of', len(me.polygons))
# ------------------------------------------------------------------------------------------------ trusses
TRUSS = (-11.95, -8.45, -6.4, -3.4); TIE, KING, RAFT, STRUT = .15, .135, .11, .09      # half thickness of each, along the hut: every one a little behind the next
def half(q, side):
    r = q.copy(); k = [i for i, f in enumerate(r.f) if sum(r.v[j].x for j in f) * side > 0]; r.f, r.uv, r.t, r.c = ([z[i] for i in k] for z in (r.f, r.uv, r.t, r.c)); used = sorted({i for f in r.f for i in f}); m = {a: b for b, a in enumerate(used)}; r.v = [r.v[i] for i in used]; r.f = [[m[i] for i in f] for f in r.f]; return r
def band(o, d, st, w, y, s2, seed, th=.009):
    """A forged strap: stations (way along d, how far from the middle of the truss), lying on the wood and stepping where one timber stands behind the other."""
    d = Vector(d).normalized(); e = d.cross(Vector((0, 1, 0))); st = [(st[0][0], st[0][1], .5)] + [(st[0][0] + .018, st[0][1], 1)] + [(*q, 1) for q in st[1:-1]] + [(st[-1][0] - .018, st[-1][1], 1), (st[-1][0], st[-1][1], .5)]; v = []; f = []; uv = []; h = w / 2; c = .003
    for t, off, k in st: v += [Vector(o) + d * t + e * (x * k) + Vector((0, s2 * (off + z), 0)) for x, z in ((-h, -.005), (-h, th - c), (-h + c, th), (h - c, th), (h, th - c), (h, -.005))]
    across = (0, .012, .016, .016 + w, .020 + w, .032 + w)
    for i in range(len(st) - 1):
        for j in range(5): a = i * 6 + j; f.append([a, a + 6, a + 7, a + 1]); uv.append([(st[i][0], across[j]), (st[i + 1][0], across[j]), (st[i + 1][0], across[j + 1]), (st[i][0], across[j + 1])])
    n = len(st) * 6 - 6; f += [[5, 4, 3, 2, 1, 0][::-1], [n + i for i in range(6)][::-1]]; uv += [[(v[i].x + 9, v[i].z) for i in q] for q in f[-2:]]; P = Part(v, f, uv)
    a, b, c_ = (P.v[i] for i in P.f[2][:3])
    if (b - a).cross(c_ - a).y * s2 < 0: P.f = [q[::-1] for q in P.f]; P.uv = [q[::-1] for q in P.uv]
    return to(P, 'iron', 'window', seed, ld=.8, ang=30).tint(1.15, a=1)
def bolt(p, s2, seed): return to(lathe([(.0175, -.002), (.0170, .011), (.0125, .0145), (0, .0150)], 6).rot('X', -90 * s2).mv(*p), 'iron', 'window', seed, ld=.5, ang=35).tint(1.7, a=1)
def straps(O, d, st, holes, y, seed, w=.075):
    out = []; d = Vector(d).normalized()
    for s2 in (-1, 1):
        o = Vector((O[0], y, O[1])); out.append(band(o, d, st, w, y, s2, seed + s2))
        for t in holes: off = np.interp(t, [q[0] for q in st], [q[1] for q in st]); out.append(bolt(o + d * t + Vector((0, s2 * (off + .009), 0)), s2, seed + round(t * 90)))
    return out
def truss(k, y, add, corner):
    hw = lambda pts, w, h, reg, s, **a: hewn(pts, w, h, reg, f'{s}{k}', **{'caps': (False, False), 'wob': .003, 'wane': (.012, .04), **a}); r = lambda x: 6.844 - abs(x) * TAN; near = .45 if corner else .33
    n = 6 if corner else 3; tie = hw([(x, y, 3.14) for x in np.linspace(-7.75, 7.75, 2 * n + 1)], 2 * TIE, .36, 'beam_a', 'nt', ld=near)
    a = math.atan2(r(3.6) - 3.72, 3.5); z0 = 3.72 - .1 * math.tan(a)
    for sg in (-1, 1):
        c = 'HutCorner' if corner and sg < 0 else 'HutRoom'; g = .75 if c == 'HutCorner' else .5; W = lambda q: add(c + '_Timber', q); I = lambda qs: [add(c + '_Stone', q) for q in qs]; W(half(tie, sg))
        W(hw([(sg * .04, y, r(.04)), (sg * 6.97, y, r(6.97))], 2 * RAFT, .26, 'beam_b', f'nr{sg}', ld=.6 * g, seg=2.2)); W(hw([(sg * .1, y, 3.72), (sg * 3.6, y, r(3.6))], 2 * STRUT, .20, 'beam_c', f'ns{sg}', ld=.7 * g, seg=1.8)); W(hw([(sg * 5.2, y, 3.26), (sg * 5.2, y, r(5.2))], .16, 2 * STRUT, 'beam_c', f'nq{sg}', ld=.7 * g, up=(0, 1, 0)))
        I(straps((sg * 6.97, 3.14), (sg * CO, 0, -SI), [(-.80, RAFT), (-.46, RAFT), (-.38, TIE), (-.03, TIE)], (-.70, -.55, -.29, -.11), y, 3 * k + sg))
        I(straps((0, z0), (sg * math.cos(a), 0, math.sin(a)), [(.012, KING), (.132, KING), (.182, STRUT), (.52, STRUT)], (.072, .27, .43), y, 5 * k + sg))
    c = 'HutCorner' if corner else 'HutRoom'; add(c + '_Timber', hw([(0, y, 3.24), (0, y, 6.76)], .26, 2 * KING, 'beam_a', 'nk', up=(0, 1, 0), ld=near, seg=1.2))
    for q in straps((0, 0), (0, 0, 1), [(2.957, TIE), (3.27, TIE), (3.335, KING), (3.585, KING)], (3.05, 3.19, 3.47), y, 7 * k, .08): add(c + '_Stone', q)
    add(c + '_Stone', to(rbox(.08, 2 * TIE + .016, .012, .002).mv(0, y, 2.956), 'iron', 'window', k, ld=.8).tint(1.15, a=1))
# ------------------------------------------------------------------------------------------------ run
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); files = {f: read(os.path.join(HUB, f + '.fbx')) for f in ('HutCorner', 'HutRoom', 'HutOuter', 'HutYard', 'HutTerrace')}; obs = {n: o for f in files.values() for n, o in f.items()}; coll = bpy.context.scene.collection; count = lambda: {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in obs.items()}; n0 = count(); parts = defaultdict(list); add = lambda n, q: parts[n].append(q)
    if 'grain' in DO:
        for n, o in obs.items():
            if 'Timber' in n: grain(o)
    both = [obs['HutCorner_Boards'], obs['HutRoom_Boards']]
    if 'roof' in DO:
        weld(both, lambda p: p.normal.z < -.8 and abs(p.center.z - under(p.center.x)) < .03, lambda x, y: under(x), 'roof', up=-1)
        for sg in (-1, 1):
            for a, b in ((-14.58, -6.1), (-6.1, .88)):
                q = Part([V(0, a, under(0) + .035), V(sg * 8.03, a, under(8.03) + .035), V(sg * 8.03, b, under(8.03) + .035), V(0, b, under(0) + .035)], [[0, 1, 2, 3]], [[(0, a), (9.1, a), (9.1, b), (0, b)]])
                if (q.v[1] - q.v[0]).cross(q.v[2] - q.v[0]).z > 0: q.f = [q.f[0][::-1]]; q.uv = [q.uv[0][::-1]]
                add('HutCorner_Boards' if sg < 0 and b < -6 else 'HutRoom_Boards', to(q, 'black', 'window', 1, ld=.03).tint(.8, a=0))
    if 'floor' in DO: weld(both, lambda p: p.normal.z > .9 and -.003 < p.center.z < .0045 and len(p.vertices) == 4 and max(abs(p.vertices[0] - p.vertices[2]), 0) >= 0, lambda x, y: 0.0, 'floor', joint=.003)
    if 'deck' in DO:
        for f, t in (('HutYard', 'yard'), ('HutTerrace', 'terrace')):
            for e in ('', '_Far'): weld([obs[f + '_Boards' + e]], lambda p: p.normal.z > .9 and -.0045 < p.center.z < -.0005, lambda x, y: -.002, t + e)
    if 'truss' in DO:
        iron = lambda x, y, z: min(abs(y - t) for t in TRUSS) < .2 and (6.9 < abs(x) < 7.7 and 2.95 < z < 3.4 or abs(x) < .36 and 2.9 < z < 4.2); wood = lambda x, y, z: min(abs(y - t) for t in TRUSS) < .1 and any(abs(abs(x) - a) < .12 and abs(z - b) < .12 for a, b in ((3.885, 3.14), (3.925, 4.757), (1.91, 4.393), (5.2, 3.61), (0, 4.818)))
        for n in ('HutCorner', 'HutRoom'): print('[truss]', n, 'corners out: wood', WR.drop(obs[n + '_Timber'], wood), 'iron', WR.drop(obs[n + '_Stone'], iron))
        for k, y in enumerate(TRUSS): truss(k, y, add, y < -6.1 and k != 2)
    if parts:
        w = {n: finish('new_' + n, ps, coll, bpy.data.materials.new('x')) for n, ps in parts.items()}
        for n, q in w.items():
            if 'Timber' in n and 'grain' in DO: grain(q)
            print('[new]', n, sum(len(p.vertices) - 2 for p in q.data.polygons))
        for f in ('HutCorner', 'HutRoom'):
            k = {n: q for n, q in w.items() if n.startswith(f)}
            if k: WR.DENS = 125 / 2048; WR.bring(files[f], k)
    if 'stump' in DO:
        me = obs['HutRoom_Timber'].data; U = me.uv_layers['tex'].data; k = 0
        for p in me.polygons:
            c = p.center; l = list(p.loop_indices); y = [2048 - U[i].uv[1] * 2048 for i in l]
            if len(l) == 4 and abs(p.normal.z) < .5 and .2 < math.hypot(c.x, c.y + 7.2) < .42 and min(y) > 1830 and p.area > .02:
                a = round((math.degrees(math.atan2(c.y + 7.2, -c.x)) % 360) / 20 - .5) % 18; h = lambda n: 1838 + 176 * (n % 6 if n % 6 <= 3 else 6 - n % 6) / 3; k += 1      # six sides there and back, three times round
                for i, n in zip(l, (a, a, a + 1, a + 1) if abs(y[0] - y[1]) < 1 else (a, a + 1, a + 1, a)): U[i].uv[1] = 1 - h(n) / 2048
        print('[stump] sides', k)
    if 'bed' in DO:
        me = obs['HutCorner_Stone'].data; k = 0; n = 40
        for p in WR.pieces(me):
            p = sorted(p); z = [me.vertices[i].co.z for i in p]
            if len(p) != 2 * n or max(z) - min(z) > .001 or abs(z[0]) > .02: continue
            c = sum((me.vertices[i].co for i in p[:n]), Vector()) / n; k += 1      # it lay beside the ring of flagstones, below the boards
            for j, i in enumerate(p): v = me.vertices[i].co - c; a = math.atan2(v.y, v.x); r = .84 if j < n else 1.57; me.vertices[i].co = (-4.07 + r * math.cos(a), -9.08 + r * math.sin(a), .006)
        print('[bed] mortar under the flagstones', k)
    if 'lift' in DO:
        for n, at, d in (('HutTerrace_Snow', (-21.38, -2.38), .009), ('HutOuter_Snow', (-8.64, -15.23), .007)):      # drifts that lie level with what is under them: x and y of their near left corner
            me = obs[n].data; k = 0
            for p in WR.pieces(me):
                v = [me.vertices[i].co for i in p]; a = [min(q[i] for q in v) for i in (0, 1)]; print('[lift]', n, len(p), [round(q, 2) for q in a]) if math.hypot(a[0] - at[0], a[1] - at[1]) < .5 else 0
                if math.hypot(a[0] - at[0], a[1] - at[1]) < .06:
                    k += 1
                    for i in p: me.vertices[i].co.z += d
            print('[lift]', n, k)
    if 'trees' in DO:
        o = obs['HutYard_Sway']; me = o.data; go = {(-17.0, -9.5): (20.7, -11.4, -.22), (-15.2, -13.2): (17.0, -15.4, -.32), (-18.6, -5.2): (21.2, -3.6, -.32), (15.6, -11.5): (15.6, -11.5, -.28), (18.2, -7.0): (18.2, -7.0, -.29), (17.6, 7.2): (17.6, 7.2, -.30)}; k = 0
        for p in WR.pieces(me):
            v = [me.vertices[i].co for i in p]; c = [(min(q[i] for q in v) + max(q[i] for q in v)) / 2 for i in range(2)]; z = min(q.z for q in v)
            for (x, y), (a, b, s) in go.items():
                if math.hypot(c[0] - x, c[1] - y) < .1 and z < 0:
                    k += 1
                    for i in p: me.vertices[i].co += Vector((a - x, b - y, s - .2 - z))
        print('[trees] cards moved', k)
    n1 = count(); print('[weld] triangles', {n: (n0[n], n1[n]) for n in n0 if n0[n] != n1[n]})
    out = os.environ.get('HUB_OUT', HUB)
    for f, os_ in files.items(): B.export_fbx(sorted(os_.values(), key=lambda o: o.name), os.path.join(out, f + '.fbx'))
