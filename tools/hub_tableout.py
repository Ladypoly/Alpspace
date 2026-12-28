"""The map table moves out onto the terrace, where the three gates stood (their job, the mode, is a key at the table now). Edits the delivered models in place, once:
HutYard loses the gates, their pads and snow, and gets the table's body (taken from HutRoom) with a low board for the news behind it, never before the hut's own sign. The FREERIDE gate comes
back further out: with ropes, pennants and the sleds it is the one clear place where the free ride starts;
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

# ------------------------------------------------------------------------------------------------ what comes
ZONE = {}      # the words on the boards, for tools/RideBuild.cs
class Ground:
    """The snow out here as it stands: height at a place."""
    def __init__(self, objs):
        from mathutils.bvhtree import BVHTree
        v, f = [], []
        for o in objs: n = len(v); v += [tuple(q.co) for q in o.data.vertices]; f += [[n + i for i in q.vertices] for q in o.data.polygons]
        self.t = BVHTree.FromPolygons(v, f)
    def __call__(self, x, y):
        at = self.t.ray_cast(Vector((x, y, 1.2)), Vector((0, 0, -1)), 4)[0]; return at.z if at else L.snow_y(x, y)
def cushion(M, w, d, h, s):
    """Fresh snow lying on a narrow top, along x."""
    def f(u, v):
        a = -2 * math.pi * u; q = v * (1 + .05 * nz((math.cos(a) * 2, math.sin(a) * 2, s), 1, 2)); c, k = math.cos(a), math.sin(a); e = 5; m = (abs(c) ** e + abs(k) ** e) ** (-1 / e); x, y = w * q * c * m, d * q * k * m
        return x, y, h * (1 - v ** 4) ** .5 * (1 + .22 * nz((x * 4, y * 3, s), 1, 3)) - .006
    return put(FT.snowy(f, 30, 9, 110, f'cu{s}', .8, wrap=True), M=M)
def sign(name, x, y, yaw, w, h, z, s, both=False, foot=0.0):
    """A board between two short hewn posts, with iron straps and snow on top. x, y: its middle; yaw: clockwise from above, 0 is read from the side of the hut (-y); z: middle of the board above the snow."""
    M = Matrix.Translation((x, y, foot)) @ Matrix.Rotation(math.radians(-yaw), 4, 'Z'); top = z + h / 2 + .13; X = w / 2 + .035; k = dict(wane=(.008, .022), wob=.003, seg=.7)
    def hw(pts, a, b, q, reg='beam_a', **kw): return put(hewn([V(*p) for p in pts], a, b, reg, f'{s}{q}', **{**k, **kw}), M=M)
    for a in (-1, 1):
        hw([(a * X, 0, -.35), (a * X, 0, top)], .125, .125, f'p{a}', up=(0, 1, 0), worn=1.1, caps=(False, True)); cushion(M @ Matrix.Translation((a * X, 0, top)), .070, .070, .060, s * 7 + a)
        for q in (-1, 1): put(to(rbox(.150, .150, .034, .004).mv(a * X, 0, z + q * h * .30), 'iron', 'window', a + q, ang=40).tint(.9, .9, .9, .9), M=M)
        put(FT.snowy(lambda u, v, a=a: mound(u, v, a * X, 0, .26 + .03 * a, .22, .11, a + s), 22, 7, 70, f'pf{s}{a}', .8, wrap=True), M=M)
    hw([(-X, 0, z), (X, 0, z)], .050, h, 'b', 'beam_b', wane=(.006, .016), tint=.60, seg=.5, caps=(False, False)); cushion(M @ Matrix.Translation((0, 0, z + h / 2 - .004)), w / 2 - .05, .030, .045, s * 7 + 3)
    q = M @ Vector((0, 0, z)); ZONE[name] = dict(at=[round(q.x, 4), round(q.z, 4), round(q.y, 4)], yaw=yaw, w=round(w - .16, 3), h=round(h - .09, 3), out=.034, both=both)
GATE, SLEDS_X, LINE_Z = (-0.7, 18.2), (4.8, 6.6, 8.4), 18.2      # the gate one walks through to the free ride; where the sleds for two stand; how far out the ropes hang
def startzone(g, ground):
    """The free ride starts at one clear place: its gate, ropes with pennants on both sides of it, and a bay with the sleds."""
    old, new_, a = FL.MOVES['gateFreeride']; back = Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation((-new_[0], -new_[1], 0)); gx, gy = GATE; h0 = ground(*new_); slope = (ground(gx, gy + 1.2) - ground(gx, gy - 1.2)) / 2.4; h1 = ground(gx, gy); print('[out] snow under the gate', round(h0, 3), '->', round(h1, 3), 'falls', round(slope, 3)); out = {}
    for n, o in g['HutYard'].items():
        if n.endswith('_Far'): continue
        def far(x, y, z): q = back @ Vector((x, y, 0)); return not (abs(q.x) < 2.5 and abs(q.y) < .65)
        big = {tuple((min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3)) for v in ([o.data.vertices[i].co for i in p] for p in WR.pieces(o.data) if not small(o.data, p))}
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); WR.drop(c, lambda x, y, z: (x, y, z) in big or far(x, y, z))
        if not len(c.data.polygons): bpy.data.objects.remove(c); continue
        c.data.transform(back); nor = [tuple(q.vector) for q in c.data.corner_normals]
        for v in c.data.vertices: v.co = Vector((v.co.x + gx, v.co.y + gy, v.co.z - h0 + h1 + slope * v.co.y))      # it stands upright, its foot follows the slope
        c.data.normals_split_custom_set(nor); n == 'HutYard_Stone' and WR.drop(c, lambda x, y, z: abs(x - gx - 1.615) < .08 and abs(y - gy - .25) < .4 and 2.12 < z < 2.32)  # two hooks that held nothing
        out[n] = c; print('[out] the gate', n, count(c))
    ropes = [(-10.5, GATE[0] - 2.75), (GATE[0] + 2.75, SLEDS_X[0] - 1.05), (SLEDS_X[-1] + 1.05, 10.5)]
    for j, (x0, x1) in enumerate(ropes):
        n = max(1, round((x1 - x0) / 2.1)); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; tops = []
        for i, x in enumerate(xs):
            r = rnd(f'rp{j}{i}'); y = LINE_Z + r.uniform(-.05, .05); z = ground(x, y); t = V(x + r.uniform(-.025, .025), y + r.uniform(-.02, .02), z + .98); put(roundlog((x, y, z - .3), t, .046, 'bark', f'rp{j}{i}', 9, .5, up=(0, 1, 0), caps=(False, True)), M=None); tops.append(t)
            put(FT.snowy(lambda u, v: (lambda q: (q[0], q[1], q[2] + z))(mound(u, v, x, y, .20, .18, .09, i + j * 5)), 20, 6, 50, f'rm{j}{i}', .8, wrap=True), M=None); put(FT.snowy(lambda u, v: (lambda q: (q[0], q[1], q[2] + t.z - .012))(mound(u, v, t.x, t.y, .050, .050, .045, i)), 12, 5, 26, f'rc{j}{i}', .8, wrap=True), M=None)
        for i, (p, q) in enumerate(zip(tops, tops[1:])):
            p, q = p - V(0, 0, .10), q - V(0, 0, .10); on = lambda t: p.lerp(q, t) - V(0, 0, .13 * 4 * t * (1 - t)); put(to(tube([on(k / 10) for k in range(11)], .011, 6.0), 'beam_c', 'strip', i, ang=60).tint(1.25, .95, .62), M=None)
            m = 4
            for k in range(m):      # little pennants on the rope, blue like the gate, seen from both sides
                c = on((k + .5) / m); d = (on((k + .8) / m) - on((k + .2) / m)).normalized(); w, ln = .15, .21
                for sd in (-1, 1):
                    P = sheet(lambda u, v: tuple(c + d * ((u - .5) * w * (1 - v)) + V(0, sd * .004 + .018 * math.sin(v * 2.4 + k) * v, -.009 - ln * v * .98)), 2, 4, flip=sd > 0); f = to(P, 'white', 'window', k, ang=80); us = [u / 2 for u in range(3) for _ in range(5)]; vs = [v / 4 for _ in range(3) for v in range(5)]
                    f.c = [[tuple(.5 * e for e in (FT.BLUE if (i + k) % 2 else FT.CREAM)) + (vs[o] * .45,) for o in t_] for t_ in f.f]; new.setdefault(('Yard', 'Sway'), []).append(f)
    y = LINE_Z - .55; sign('ZoneFree', GATE[0] + 3.55, y, 14, 1.75, .60, 1.12, 3, foot=ground(GATE[0] + 3.55, y)); y = LINE_Z - .25; x = SLEDS_X[-1] + 1.70; sign('ZoneSled', x, y, 22, 1.35, .52, 1.08, 4, foot=ground(x, y))
    return out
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
    ground = Ground([o for f in ('HutYard', 'HutOuter') for n, o in g[f].items() if 'Snow' in n and not n.endswith('_Far')]); g0 = {'HutYard': {}}
    for n, o in g['HutYard'].items(): c = o.copy(); c.data = o.data.copy(); g0['HutYard'][n] = c
    for f in ('HutYard', 'HutOuter'):
        for n, o in g[f].items(): k = drop(o, gate); k and print('[out] gates out of', n, was[n], '->', count(o))
    for n, o in g['HutFine'].items():
        if 'Yard' in n or 'Rest' in n: k = drop(o, gate); k and print('[out] small things out of', n, was[n], '->', count(o))
    # the table: its body goes out as a copy, the mountain on it goes for good
    tx, ty = L.TABLE; body = lambda x, y, z: math.hypot(x - tx, y - ty) < 1.32 and z < .90; got = {}
    for n in ('HutRoom_Boards', 'HutRoom_Stone', 'HutRoom_Timber'):
        o = g['HutRoom'][n]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); WR.drop(c, lambda *p, low=.3 if n.endswith('Boards') else -1: not (body(*p) and p[2] > low)); c.data.transform(HERE @ Matrix.Translation((-tx, -ty, 0))); got[n[8:]] = c; print('[out] the table', n, count(c))
    k = WR.drop(g['HutRoom']['HutRoom_Props'], lambda x, y, z: math.hypot(x - tx, y - ty) < 1.12 and .78 < z < 1.4); print('[out] mountain', k)
    plate = lambda x, y, z: abs(x - tx) < .75 and -1.50 < y - ty < -1.18 and .74 < z < .86      # the golden name of the mountain hung on the hut's side
    k = WR.drop(g['HutRoom']['HutRoom_Stone'], lambda x, y, z: math.hypot(x - tx, y - ty) < 1.22 and .849 < z < 1.5); k3 = WR.drop(g['HutRoom']['HutRoom_Boards'], plate); k3 += WR.drop(g['HutRoom']['HutRoom_Stone'], plate) + sum(WR.drop(g['HutRoom'][n], plate) for n in ('HutRoom_Timber',)); k2 = WR.drop(g['HutRoom']['HutRoom_Boards'], lambda x, y, z: math.hypot(x - tx, y - ty) < 1.12 and .85 < z < 1.6); print('[out] houses and pins on it', k, k2, 'name plate', k3)
    rug(g['HutRoom']['HutRoom_Soft']); sign('News', *(HERE @ Vector((0, 1.80, 0))).xy, L.MAP_YAW, 2.15, .52, 1.20, 1, both=True); gate_ = startzone(g0, ground); [put(FT.snowy(lambda u, v: mound(u, v, 0, 0, .98, .92, .11, 8), 36, 9, 150, 'pfT', .8, wrap=True))]; roundtable(); coll = bpy.context.scene.collection; w = {'Yard': {}, 'Room': {}}
    for (zone, sh), ps in new.items(): w[zone][f'Hut{zone}_{sh}'] = finish(f'new_{zone}_{sh}', ps, coll, bpy.data.materials.new('x'))
    for c in [*got.values(), *gate_.values()]:      # these have places on a light map already, not metres: they keep their size there
        for q in c.data.uv_layers['lm'].data: q.uv = q.uv * (2048 / 62)
    for n, c in got.items():      # the copy keeps its shape on the light map, but gets a place in the yard's
        t = f'HutYard_{n}'; (WR.join(w['Yard'][t], c) if t in w['Yard'] else w['Yard'].update({t: c}))
    for t, c in gate_.items(): (WR.join(w['Yard'][t], c) if t in w['Yard'] else w['Yard'].update({t: c}))
    print('[out] new', {n: count(o) for z in w.values() for n, o in z.items()}, 'flames', len(CO.cards)); print('[out] has', sorted(g['HutYard']), sorted(g['HutRoom']))
    WR.DENS = 62 / 2048; WR.bring({**g['HutYard'], **g['HutOuter']}, w['Yard']); WR.DENS = 100 / 2048; WR.bring(g['HutRoom'], w['Room'])
    WR.join(g['HutShared']['HutAll_Fx'], finish('new_fx', CO.cards, coll, bpy.data.materials.new('x')))
    for f in ('HutYard', 'HutRoom', 'HutFine', 'HutShared'): B.export_fbx(sorted(g[f].values(), key=lambda o: o.name), os.path.join(OUT, f + '.fbx'))
    print('[out] triangles', {n: (was[n], count(o)) for f in g.values() for n, o in f.items() if was[n] != count(o)})
    if OUT == L.OUT:
        p = os.path.join(L.OUT, 'hub_lights.json'); d = json.load(open(p)); warm = dict(type='point', color=[1, .62, .28]); keep = lambda q: q['name'] not in ('MapLantern', 'RoundLantern')
        d['lights'] = [q for q in d['lights'] if keep(q)] + [dict(warm, name='RoundLantern', position=[L.TABLE[0] + .05, L.TABLE_H + .15, L.TABLE[1] + .02], strength=.05, radius=.03)]
        d['outside']['lights'] = [q for q in d['outside']['lights'] if keep(q)]; json.dump(d, open(p, 'w'), indent=1)
        json.dump(dict(note='tools/hub_tableout.py: boards for words, places in the hut (x, height, z), and where the sleds stand', signs=ZONE, sleds=[[x, LINE_Z - .75] for x in SLEDS_X], line=LINE_Z), open(os.path.join(L.OUT, 'zone.json'), 'w'), indent=1)
if __name__ == '__main__': main()
