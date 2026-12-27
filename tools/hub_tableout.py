"""The map table moves out onto the terrace, where the three gates stood (their job, the mode, is a key at the table now). Edits the delivered models in place, once:
HutYard loses the gates, their pads and snow, and gets the table's body (taken from HutRoom) under a little shingled roof on four posts, with a board for the news on both sides;
HutRoom keeps its round table, now with a top of boards, mugs, a lantern and stools round it. HutFine loses what hung on the gates. Then both bakes.
bash tools/hub_run.sh hub_tableout.py [folder to write to]      base: output/tableout/base (copies made at the first run)"""
import json, math, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
import hub_lib as B, hub_layout as L, hub_flow as FL, hub_wear as WR, hub_fort as FT, hub_ware as W, hub_room as RM, hub_corner as K, hub_cosy as CO
from hub_lib import V, Part, rbox, sheet, sweep, tube, lathe, dome, nz, rnd, solid2d
from hub_hq import P3, to, win, finish, clamp, lerp, hewn, roundlog, islands, thin, mesh_ob, kill
from hub_corner import quad
OUT = sys.argv[-1] if sys.argv[-1] != '--' and os.path.isdir(sys.argv[-1]) else L.OUT; BASE = os.path.join(L.ROOT, 'output', 'tableout', 'base')
FILES = ('HutYard', 'HutOuter', 'HutRoom', 'HutCorner', 'HutFine', 'HutShared')
os.makedirs(BASE, exist_ok=True)
for f in FILES:
    if not os.path.exists(os.path.join(BASE, f + '.fbx')): shutil.copy(os.path.join(L.OUT, f + '.fbx'), BASE)
HERE = Matrix.Translation((*L.MAP, 0)) @ Matrix.Rotation(math.radians(-L.MAP_YAW), 4, 'Z')      # the map table's own axes -> hut
new = {}
def put(q, zone='Yard', M=HERE): new.setdefault((zone, q.sheet[3:]), []).append(q.x(M) if M else q); return q
def wood(pts, w, h, s, reg='beam_a', **k): return put(hewn([V(*p) for p in pts], w, h, reg, s, **{**dict(wane=(.012, .032), wob=.004, seg=.8, worn=1.1), **k}))
def iron(P, s=1, T=1.0, reg='iron', a=.9, ang=40): return put(to(P, reg, 'window', s, ang=ang).tint(T, T, T, a))

# ------------------------------------------------------------------------------------------------ what goes
def gate(x, y, z):
    """Middle of a piece, in the hut as it stands: does it belong to a gate?"""
    for n in ('gateRace', 'gateTricks', 'gateFreeride'):
        _, m, a = FL.MOVES[n]; dx, dy = x - m[0], y - m[1]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, w = dx * c - dy * s, dx * s + dy * c      # back to the gate's own axes
        if abs(u) < 3.1 and abs(w) < 1.75: return True
    return False
def small(me, p):
    v = [me.vertices[i].co for i in p]; e = [max(q[k] for q in v) - min(q[k] for q in v) for k in range(3)]; return max(e[:2]) < 6.0
def drop(o, test):
    """hub_wear.drop, but it leaves big pieces like the ground alone."""
    me = o.data; pcs = WR.pieces(me); mids = {}
    for p in pcs:
        if not small(me, p):
            v = [me.vertices[i].co for i in p]; mids[tuple((min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3))] = 1
    return WR.drop(o, lambda x, y, z: (x, y, z) not in mids and test(x, y, z))

# ------------------------------------------------------------------------------------------------ the little roof
def shelter():
    P_, TOP, EAVE = L.ROOF_POST, 2.62, 2.36      # posts; height of the plate they carry; half width of the roof at its eaves
    for a in (-1, 1):
        for b in (-1, 1):
            wood([(a * P_, b * P_, -.02), (a * P_, b * P_, 1.3), (a * P_, b * P_, TOP)], .19, .19, f'po{a}{b}', up=(0, 1, 0), caps=(False, False)); put(FT.snowy(lambda u, v, a=a, b=b: mound(u, v, a * P_, b * P_, .42 + .06 * a, .36 + .05 * b, .19 + .03 * a * b, a * 3 + b), 28, 9, 110, f'pf{a}{b}', .8, wrap=True))
            iron(rbox(.215, .215, .07, .006).mv(a * P_, b * P_, .30), a, .9)
            for d in ((-a, 0), (0, -b)): up_ = .14 if d[0] == 0 else 0; wood([(a * P_ + d[0] * .06, b * P_ + d[1] * .06, TOP - .60 + up_), (a * P_ + d[0] * .34, b * P_ + d[1] * .34, TOP - .22 + up_), (a * P_ + d[0] * .60, b * P_ + d[1] * .60, TOP + .03 + up_)], .10, .12, f'br{a}{b}{d}', 'beam_c', up=(d[1], d[0], .01), caps=(False, False), bow=.02)
    for s in (-1, 1):
        wood([(-P_ - .34, s * P_, TOP + .085), (0, s * P_, TOP + .085), (P_ + .34, s * P_, TOP + .085)], .19, .19, f'pl{s}'); wood([(s * P_, -P_ - .34, TOP + .235), (s * P_, 0, TOP + .235), (s * P_, P_ + .34, TOP + .235)], .18, .17, f'pm{s}', 'beam_b')
    # a hipped roof: four sides of boards seen from below, courses of split shingles above, deep snow on top
    z0, rise = TOP + .30, 1.38; peak = z0 + rise
    def on(side, u, t, up=0.0):      # u -1..1 along the eave, t 0 eave .. 1 peak
        w = EAVE * (1 - t); x, y = u * w, -w; a = math.radians(90 * side); c, s = math.cos(a), math.sin(a); n = V(0, -rise, EAVE).normalized() * up; x, y, z = x, y + n.y, z0 + rise * t + n.z; return V(x * c - y * s, x * s + y * c, z)
    for side in range(4):
        r = rnd(f'sh{side}'); k = 7
        for i in range(k):      # boards under it, along the eave
            # lapped: a board's lower edge hangs a little under the one below it, and a riser closes the step. Corners meet those of the next side, so no sky anywhere
            t0, t1 = i / k * .9985, (i + 1) / k * .9985; low = V(0, 0, .016); f = [on(side, -1, t0) - low, on(side, -1, t1), on(side, 1, t1), on(side, 1, t0) - low, on(side, -1, t0), on(side, 1, t0)]; e0, e1 = EAVE * (1 - t0), EAVE * (1 - t1); T = r.uniform(.80, 1.05)
            q = Part(f, [[0, 3, 2, 1], [4, 5, 3, 0]], [[(-e0, t0 * 2.6), (e0, t0 * 2.6), (e1, t1 * 2.6), (-e1, t1 * 2.6)], [(-e0, t0 * 2.6 - .016), (e0, t0 * 2.6 - .016), (e0, t0 * 2.6), (-e0, t0 * 2.6)]])
            if (q.v[3] - q.v[0]).cross(q.v[2] - q.v[0]).z > 0: q.f = [w[::-1] for w in q.f]; q.uv = [w[::-1] for w in q.uv]
            put(to(q, r.choice(('beam_b', 'beam_c')), 'strip', (side, i), ang=5, ld=.7).tint(T))
        wood([on(side, -1.015, -.012, .055), on(side, 0, -.012, .055), on(side, 1.015, -.012, .055)], .07, .17, f'ea{side}', 'beam_b', caps=(True, True))
        for j, t in enumerate((-.045, .045)):      # two rows of shingles look out from under the snow
            m = 17; x = -1.0
            for i in range(m):
                a, b = -1 + 2 * i / m + .006, -1 + 2 * (i + 1) / m - .006; d = r.uniform(-.012, .012); th = .020 + r.uniform(0, .008); o = .035 + j * .022; c = [on(side, a, t + d, o), on(side, b, t + d, o), on(side, b, t + .15, o), on(side, a, t + .15, o), on(side, a, t + d, o + th), on(side, b, t + d, o + th), on(side, b, t + .15, o + .006), on(side, a, t + .15, o + .006)]
                q = Part(c, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7]]).boxuv(); put(to(q, r.choice(('plank', 'beam_c')), 'window', (side, j, i), ang=10, ld=.5).tint(r.uniform(.62, .95)))
    def snow(u, v):      # one cushion over all four sides
        a = -2 * math.pi * u; c, s = math.cos(a), math.sin(a); k = 1 / max(abs(c), abs(s)); k = lerp(k, min(k, 1.36), .9); t = 1 - v; e = min(1, v / .10) ; R = EAVE * (1 - .075) * v; x, y = R * k * c, R * k * s; flat = max(abs(x), abs(y)) / EAVE; h = z0 + rise * (1 - flat)
        d = .36 * (1 - .30 * flat) * min(1, max(0, (1 - v) / .13)) ** .5 + .05 * nz((x, y, 0), .9, 4) * (1 - v ** 6); return x, y, h - .16 * math.exp(-(v / .13) ** 2) + d + .012 * nz((x, y, 1), 4, 2) + .018
    q = FT.snowy(snow, 96, 34, 620, 'roof', .8, wrap=True); q.ld = .40; put(q)
    iron(lathe([(.03, peak + .02), (.028, peak + .46), (.045, peak + .47), (.045, peak + .50), (0, peak + .52)], 10.0), 3, 1.1, 'brass')
    # the board for the news on the front beam, a second one for who comes from the gondola
    for s in (-1, 1):
        y = s * (P_ + .135); wood([(-1.30, y, TOP - .115), (1.30, y, TOP - .115)], .055, .50, f'bo{s}', 'beam_b', wane=(.008, .02), tint=.62, seg=.5)
        for x in (-1.12, 1.12): iron(tube([V(x, y, TOP + .10), V(x, y, TOP + .30)], .012, 8.0, up=(0, 1, 0)), x, .9); iron(rbox(.05, .070, .10, .005).mv(x, y, TOP + .09), x, .95)
    # a lantern under the peak: the table is bright at dusk too
    grab(RM.lantern_, 0, 0, 0, 1.55, M=HERE @ Matrix.Translation((0, 0, 2.18))); CO.flame(L.MAP[0], L.MAP[1], 2.18 + .104 * 1.55, 1.6); iron(tube([V(0, 0, 2.70), V(0, 0, peak - .06)], .007, 6.0, up=(0, 1, 0)), 5, .9)
def mound(u, v, x, y, rx, ry, h, s):
    a = -2 * math.pi * u; q = v * (1 + .16 * nz((math.cos(a) * 1.3, math.sin(a) * 1.3, s), 1, 2)); return x + rx * q * math.cos(a), y + ry * q * math.sin(a), -.02 + h * (1 - v * v) ** 1.4 + .02
def grab(fn, *a, M, zone='Yard', **k):
    K.G.clear(); fn(*a, **k)
    for (_, n), ps in K.G.items():
        for q in ps:
            if n != 'Bulbs': put(q, zone, M)
    K.G.clear()

# ------------------------------------------------------------------------------------------------ the round table indoors
def roundtable():
    c = Matrix.Translation((*L.TABLE, 0)); h = L.TABLE_H - .006; r = rnd('rt'); R = 1.092; w = 2 * R / 9
    for i in range(9):      # nine boards, their ends cut round
        x0, x1 = -R + i * w + .0022, -R + (i + 1) * w - .0022; up = [(x, math.sqrt(max(0, R * R - x * x))) for x in np.linspace(x1, x0, 7)]; lo = [(x, -y) for x, y in up[::-1]]; pts = [p for k, p in enumerate(lo + up) if k == 0 or math.dist(p, (lo + up)[k - 1]) > .004]
        if math.dist(pts[0], pts[-1]) < .004: pts.pop()
        f, s = solid2d([pts], 0, .030, .0045); T = r.uniform(.90, 1.10)
        for q in (f, s): put(to(q.rot('X', -90).mv(0, 0, h), 'plank', 'window', i * 7 + 2, ld=1.2, ang=30).tint(T), 'Room', c)
    for k, (a, d, T) in enumerate(((35, .78, RM.RED), (160, .74, RM.NAVY), (285, .80, RM.RED))): [put(q, 'Room', c @ Matrix.Translation((d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), h + .001)) @ Matrix.Rotation(math.radians(a * 2 + 40), 4, 'Z')) for q in W.mug(T, True, sides=14, s=k + 3, stripe=W.LINER, inner=W.LINER)]
    grab(RM.lantern_, 0, 0, 0, 1.25, M=c @ Matrix.Translation((.05, .02, h + .001)) @ Matrix.Rotation(.4, 4, 'Z'), zone='Room'); CO.flame(L.TABLE[0] + .05, L.TABLE[1] + .02, h + .104 * 1.25, 1.2)
    for k, (x, y) in enumerate(L.STOOLS):      # stumps with a cushion of felt
        a = math.atan2(y, x); put(roundlog((x, y, -.01), (x + .004, y, .41), .165, 'bark', f'st{k}', 16, .14, up=(0, 1, 0), caps=(False, True), wob=.05, taper=.95, ld=.9), 'Room', c)
        q = B.cushion(.33, .33, .062, k, 9, 9, .12, .2); q = q.fn(lambda p: V(p.x * math.sqrt(max(.2, 1 - .5 * (p.y / .165) ** 2)) * 1.05, p.y * math.sqrt(max(.2, 1 - .5 * (p.x / .165) ** 2)) * 1.05, p.z)); lo = min(p.z for p in q.v); put(to(q, ('felt_red', 'nordic', 'plaid', 'nordic', 'plaid')[k], 'window', k, ang=80, ld=1.1).rot('Z', math.degrees(a) + 9 * k).mv(x, y, .409 - lo), 'Room', c)

def rug(o):
    """The round rug's rings are strips of a sheet, and where a strip came to its end inside a piece, the pattern was squeezed. Now one good piece, there and back, goes round each ring."""
    me = o.data; uv = me.uv_layers[0].data; tx, ty = L.TABLE; rings = {}; mended = 0
    for p in me.polygons:
        c = p.center; d = math.hypot(c.x - tx, c.y - ty)
        if d < 2.0 and c.z < .06 and len(p.vertices) == 4: rings.setdefault(round(d, 1), []).append((math.atan2(c.y - ty, c.x - tx) % (2 * math.pi), p))
    for d, ps in rings.items():
        n = len(ps)
        if n < 20 or n % 2: print('[out] rug ring', d, 'left as it is,', n, 'pieces'); continue
        ps.sort(key=lambda q: q[0]); wide = lambda p: max(uv[i].uv[0] for i in p.loop_indices) - min(uv[i].uv[0] for i in p.loop_indices); best = max(ps, key=lambda q: wide(q[1]))
        def corner(a, p, i):      # which side of the piece a corner is on, and how far from the middle
            v = me.vertices[me.loops[i].vertex_index].co; t = (math.atan2(v.y - ty, v.x - tx) - a + math.pi) % (2 * math.pi) - math.pi; return t > 0, math.hypot(v.x - tx, v.y - ty)
        have = [(*corner(*best, i), tuple(uv[i].uv)) for i in best[1].loop_indices]
        for k, (a, p) in enumerate(ps):
            for i in p.loop_indices: side, r = corner(a, p, i); uv[i].uv = min((h for h in have if h[0] == (side ^ (k % 2 == 1))), key=lambda h: abs(h[1] - r))[2]
            mended += 1
    print('[out] rug pieces laid anew', mended)

def count(o): return sum(len(f.vertices) - 2 for f in o.data.polygons)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); g = {f: FT.read(os.path.join(BASE, f + '.fbx')) for f in FILES}; was = {n: count(o) for f in g.values() for n, o in f.items()}
    for f in ('HutYard', 'HutOuter'):
        for n, o in g[f].items(): k = drop(o, gate); k and print('[out] gates out of', n, was[n], '->', count(o))
    for n, o in g['HutFine'].items():
        if 'Yard' in n or 'Rest' in n: k = drop(o, gate); k and print('[out] small things out of', n, was[n], '->', count(o))
    # the table: its body goes out as a copy, the mountain on it goes for good
    tx, ty = L.TABLE; body = lambda x, y, z: math.hypot(x - tx, y - ty) < 1.32 and z < .90; got = {}
    for n in ('HutRoom_Boards', 'HutRoom_Stone', 'HutRoom_Timber'):
        o = g['HutRoom'][n]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); WR.drop(c, lambda *p, low=.3 if n.endswith('Boards') else -1: not (body(*p) and p[2] > low)); c.data.transform(HERE @ Matrix.Translation((-tx, -ty, 0))); got[n[8:]] = c; print('[out] the table', n, count(c))
    k = WR.drop(g['HutRoom']['HutRoom_Props'], lambda x, y, z: math.hypot(x - tx, y - ty) < 1.12 and .78 < z < 1.4); print('[out] mountain', k)
    k = WR.drop(g['HutRoom']['HutRoom_Stone'], lambda x, y, z: math.hypot(x - tx, y - ty) < .5 and .85 < z < 1.3); k2 = WR.drop(g['HutRoom']['HutRoom_Boards'], lambda x, y, z: math.hypot(x - tx, y - ty) < 1.12 and .85 < z < 1.6); print('[out] houses and pins on it', k, k2)
    rug(g['HutRoom']['HutRoom_Soft']); shelter(); [put(FT.snowy(lambda u, v: mound(u, v, 0, 0, .98, .92, .11, 8), 36, 9, 150, 'pfT', .8, wrap=True))]; roundtable(); coll = bpy.context.scene.collection; w = {'Yard': {}, 'Room': {}}
    for (zone, sh), ps in new.items(): w[zone][f'Hut{zone}_{sh}'] = finish(f'new_{zone}_{sh}', ps, coll, bpy.data.materials.new('x'))
    for n, c in got.items():      # the copy keeps its shape on the light map, but gets a place in the yard's
        t = f'HutYard_{n}'; (WR.join(w['Yard'][t], c) if t in w['Yard'] else w['Yard'].update({t: c}))
    print('[out] new', {n: count(o) for z in w.values() for n, o in z.items()}, 'flames', len(CO.cards)); print('[out] has', sorted(g['HutYard']), sorted(g['HutRoom']))
    WR.DENS = 62 / 2048; WR.bring({**g['HutYard'], **g['HutOuter']}, w['Yard']); WR.DENS = 100 / 2048; WR.bring(g['HutRoom'], w['Room'])
    WR.join(g['HutShared']['HutAll_Fx'], finish('new_fx', CO.cards, coll, bpy.data.materials.new('x')))
    for f in ('HutYard', 'HutRoom', 'HutFine', 'HutShared'): B.export_fbx(sorted(g[f].values(), key=lambda o: o.name), os.path.join(OUT, f + '.fbx'))
    print('[out] triangles', {n: (was[n], count(o)) for f in g.values() for n, o in f.items() if was[n] != count(o)})
    if OUT == L.OUT:
        p = os.path.join(L.OUT, 'hub_lights.json'); d = json.load(open(p)); warm = dict(type='point', color=[1, .62, .28]); keep = lambda q: q['name'] not in ('MapLantern', 'RoundLantern')
        d['lights'] = [q for q in d['lights'] if keep(q)] + [dict(warm, name='RoundLantern', position=[L.TABLE[0] + .05, L.TABLE_H + .15, L.TABLE[1] + .02], strength=.05, radius=.03)]
        d['outside']['lights'] = [q for q in d['outside']['lights'] if keep(q)] + [dict(warm, name='MapLantern', position=[L.MAP[0], 2.35, L.MAP[1]], strength=.55, radius=.06)]; json.dump(d, open(p, 'w'), indent=1)
if __name__ == '__main__': main()
