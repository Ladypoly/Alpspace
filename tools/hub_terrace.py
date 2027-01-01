"""The viewing terrace that hangs over the cliff left of the hut: deck, rail and lookout, the timbers that carry it, and what stands on it.
bash tools/hub_run.sh hub_terrace.py                 writes Assets/Alpspace/Hub/HutTerrace.fbx, its lines in hut_parts.json, output/terrace/terrace.blend
Meshes HutTerrace_<Kind> and coarse HutTerrace_<Kind>_Far. All of them share one lightmap square (uv 'lm') of their own; the coarse ones lie on the
same places of it. tools/hub_bowl.py calls terrace(yard), tools/hub_layout.py uses solids() and floor(). Hut-local metres; here x, y = Unity z, z up."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); OUT = os.path.join(ROOT, 'output', 'terrace')

# ------------------------------------------------------------------------------------------------- plan (x, Unity z), no Blender needed
BODY = [(-10, -2.6), (-17.2, -2.6), (-21.6, 1.8), (-21.6, 6.6), (-17.2, 11.0), (-10, 11.0)]
_r = math.sqrt(.5); MID = (-19.4, 8.8)      # the lookout stands on the slanted edge front left; n points out over the valley, d along the edge
def look(n, d): return (MID[0] - _r * n + _r * d, MID[1] + _r * n + _r * d)
PROW = [look(0, -1.6), look(1.55, -.85), look(1.55, .85), look(0, 1.6)]
EDGE = BODY[:4] + PROW + BODY[4:]
OPEN = (.80, 9.10)      # clear way between the old deck and this one
DIVE = (-15.28, -13.59)      # the gap in the front rail, from post to post: here one jumps down into the run-out of the trick ramp (hub_dive.py)
IN = .12                # the rail's middle line lies this far inside the edge
def offset(pts, d):
    """Open line moved to its right-hand side (inwards here)."""
    out = []; n = len(pts)
    for i in range(n):
        e = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < n: q = (pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]); l = math.hypot(*q); e.append((q[1] / l, -q[0] / l))
        k = 1 + (e[0][0] * e[-1][0] + e[0][1] * e[-1][1]); m = (e[0][0] + e[-1][0], e[0][1] + e[-1][1]); out.append((pts[i][0] + m[0] * d / k, pts[i][1] + m[1] * d / k))
    return out
def railing():
    """Corner points of the rail, from the old deck's back post round to its front post."""
    p = offset(EDGE, IN); p[0] = (-9.9, p[0][1]); p[-1] = (-9.9, p[-1][1]); return [(-9.9, -.95)] + p
LOUNGE = [((-19.72, 2.30), 6), ((-19.86, 3.95), 0), ((-19.80, 5.60), -7)]      # middle of each, turned out of the straight view to the left
BENCH = (-11.35, -16.35, -2.13); TABLE = (-13.85, -1.22); STUMPS = ((-14.55, -.42, .43), (-13.55, -.28, .40), (-12.62, -.62, .45)); WIDE = .46; SCOPE = look(.72, 0); STEP = look(.02, .10)      # seats as modelled here; hub_seats.py makes them wider: WIDE and the boxes in solids() are what stands since
PLANT = ((-10.62, .10, 0), (-10.62, 10.12, 0), (-17.42, -1.66, 45), (-16.95, 10.00, 45)); LANT = 1.92
INNS = ((-12.80, 2.45), (-12.80, 7.95))      # tables under parasols, long along the hut's depth; between them the way to the lookout
FIRE = (-16.12, 5.20)      # low fire dish; two plank benches along x, two stools, round it
def floor():
    """The deck people walk on: its outline (x, z) and height."""
    return [(round(x, 3), round(z, 3)) for x, z in EDGE], 0.0
def solids():
    b = L.box; s = []; p = railing()
    for (x0, z0), (x1, z1) in [q for a, b in zip(p, p[1:]) for q in ([(a, (DIVE[0], a[1])), ((DIVE[1], a[1]), b)] if a[1] == b[1] and a[1] > 5 else [(a, b)])]: s.append(b((x0 + x1) / 2, (z0 + z1) / 2, math.hypot(x1 - x0, z1 - z0) + .10, .16, 0, 1.05, -math.degrees(math.atan2(z1 - z0, x1 - x0)), 'terrace_rail'))
    s += [b(-9.9, (-1.1 + OPEN[0]) / 2, .16, OPEN[0] + 1.1, 0, 1.05, 0, 'rail'), b(-9.9, (OPEN[1] + 11) / 2, .16, 11 - OPEN[1], 0, 1.05, 0, 'rail'), b(-9.75, 5.2, .2, .2, 0, 1.05, 0, 'string_post')]      # as high as the rail: what is thin above it gives way, riders come down here from the trick ramp
    s += [b(x, z, .2, .2, 0, 1.05, 0, 'string_post') for x, z in strings_at()]
    for (x, z), a in LOUNGE: c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); s += [b(x - .28 * c, z - .28 * q, 1.42, .68, 0, .40, -a, 'lounger'), b(x + .70 * c, z + .70 * q, .60, .68, 0, .86, -a, 'lounger')]
    s += [b((BENCH[0] + BENCH[1]) / 2, BENCH[2] + .073, BENCH[0] - BENCH[1], .60, 0, .46, 0, 'terrace_bench'), b(*TABLE, 2.1, .78, 0, .74, 0, 'terrace_table')] + [b(x + (.06 if k == 2 else 0), z + (.06 if k == 2 else 0), WIDE, WIDE, 0, h, 0, 'stump') for k, (x, z, h) in enumerate(STUMPS)]
    s += [b(*SCOPE, .42, .42, 0, 1.18, 45, 'telescope'), b(-11.55, 10.62, 1.3, .30, 0, 1.05, 0, 'skis')] + [b(x, z, .54, .54, 0, .46, a, 'planter') for x, z, a in PLANT]
    for x, z in INNS: s += [b(x, z, .80, 1.80, 0, .75, 0, 'inn_table')] + [b(x + q * .7485, z, .60, 1.70, 0, .46, 0, 'inn_bench') for q in (-1, 1)]
    x, z = FIRE; s += [b(x, z, .84, .84, 0, .42, a, 'fire_dish') for a in (0, 45)] + [b(x, z + q * 1.1325, 1.40, .605, 0, .43, 0, 'fire_bench') for q in (-1, 1)] + [b(x + q * .96, z, WIDE, WIDE, 0, .44, 0, 'fire_stool') for q in (-1, 1)]
    return s
def strings_at(): p = railing(); return [p[2], p[3], p[4], p[9]]      # the four corners with a tall post
def strings():
    q = [(x, 2.98, z) for x, z in strings_at()]; q = [(-9.7, 3.35, -1.0)] + q + [(-9.75, 3.05, 10.7)]; return [(a, b, .10 + .055 * math.dist(a, b), max(4, round(math.dist(a, b) / .72))) for a, b in zip(q, q[1:])]

# ----------------------------------------------------------------------------------------------- the old terrace makes room (hub_bowl.py)
def terrace(yard):
    """yard: name -> object of the delivered HutYard.fbx in hut coordinates. Opens the left rail, moves skis, board and snowman, takes away the fir."""
    import bmesh
    from mathutils import Vector, Matrix
    from hub_lib import nz      # not hub_yard: importing that empties the scene
    ground = lambda x, z: L.snow_y(x, z) + (.0476 * math.exp(-((abs(x) - 10.1) / .9) ** 2) if z < 10.9 else 0) + .05 * nz((x, z, 0), .9, 3) * L.sstep(9.9, 12, abs(x)); dz = ground(-11.9, 14.2) - ground(-13.0, 7.2)      # as hub_yard.HH
    def lean(at, to, k):      # stood in the drift with its end .20 deep: now on the boards, leaning on the front rail
        t = math.radians(k); return Matrix.Translation(to) @ Matrix.Rotation(-t, 4, 'X') @ Matrix.Translation(-Vector(at))
    for o in yard.values():
        me = o.data; par = list(range(len(me.vertices)))
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for e in me.edges: par[top(e.vertices[0])] = top(e.vertices[1])
        g = {}; [g.setdefault(top(i), []).append(i) for i in range(len(par))]; gone = []; moved = 0; turned = {}
        for p in g.values():
            c = [me.vertices[i].co for i in p]; x0, y0, z0 = [min(q[k] for q in c) for k in range(3)]; x1, y1, z1 = [max(q[k] for q in c) for k in range(3)]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            rail = x0 > -10.02 and x1 < -9.78 and z0 < 1.1 and z1 < 1.25 and z0 > -.1
            if rail and ((y1 - y0 > 6) or (.70 < y0 and y1 < 9.20 and not (y1 < .82 or y0 > 9.08))) and x1 - x0 < .25: gone += p; continue      # handrail, crosses, posts and snow between the two end bays
            if y1 - y0 > 6 and x0 < -9.9 and -9.4 < x1 < -9 and x0 > -10.4 and z1 < .3: gone += p; continue        # the drift along the old rail
            if -17.3 < mx < -17.1 and 5.5 < my < 5.7 and z1 > 2: gone += p; continue                            # a fir where the loungers stand
            if (mx + 13) ** 2 + (my - 7.2) ** 2 < .9 and x1 - x0 < 1.3: M = Matrix.Translation((1.1, 7.0, dz))
            elif -11.35 < mx < -10.5 and 8.55 < my < 9.75 and x1 - x0 < .5:
                k = 0 if mx > -10.68 else 1 if mx > -10.9 else 2; X = (-11.62, -11.80, -12.28)[k] - (-10.62, -10.72, -11.06)[k]
                if z1 < .1: k2 = 0 if my > 8.85 and mx > -10.7 else 1 if my < 9.2 else 2; M = Matrix.Translation(((-11.62, -11.80, -12.28)[k2] - mx, 10.56 - my, .02 - (z0 + .03)))      # the little heap at its foot
                else: f = [q for q in c if q.z < z0 + .03]; f = sum(f, Vector()) / len(f); up = [q for q in c if q.z > z1 - .5]; up = sum(up, Vector()) / len(up); now = math.degrees(math.atan2(up.y - f.y, up.z - f.z)); M = lean(f, (f.x + X, 10.56, .0), 12.0 - now)
            else: continue
            moved += len(p)
            for i in p: me.vertices[i].co = M @ me.vertices[i].co; turned[i] = M.to_3x3()
        if turned: me.update()
        if gone:
            b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in gone], context='VERTS'); b.to_mesh(me); b.free()
        if gone or moved: print('[terrace]', o.name + ':', len(gone), 'points gone,', moved, 'moved')

# ------------------------------------------------------------------------------------------------------------------------------- the model
def build(far):
    """All pieces of one version: {kind: [parts]}."""
    import hub_corner as K, hub_room as RM, hub_yard as Y, hub_ware as W
    import hub_lib as B
    from hub_lib import V, Part, rnd, nz, rbox, bx, tube, lathe, sweep, rect, sheet, dome, icicle, word, circ
    from hub_hq import P3, to, win, clamp, roundlog, rock, DET
    from hub_room import put, I, E, H, Z, planks, place, WHITE, RED, NAVY, YEL, BLK
    from hub_yard import SN, heap, PT, rod
    from mathutils import Vector, Matrix
    K.G.clear(); RM.CELL[0] = 'Terrace'; DET[0] = .5 if far else .57; near = not far; U = Vector((0, 0, 1)); R = rnd('terrace')
    line = [V(x, y, 0) for x, y in railing()]; edge_ = [V(x, y, 0) for x, y in EDGE]
    def inbody(x, y, m=0):
        return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) <= -m * math.dist(a, b) for a, b in zip(BODY, BODY[1:] + BODY[:1]))
    def clip(poly, shape):
        for a, b in zip(shape, shape[1:] + shape[:1]):
            s = lambda p: -((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])); out = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                if s(p) >= 0: out.append(p)
                if (s(p) >= 0) != (s(q) >= 0): t = s(p) / (s(p) - s(q)); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            poly = out
            if len(poly) < 3: return []
        return poly
    def span(y, m=0):      # where the deck lies in a line across: leftmost x of the body at this depth
        xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(BODY, BODY[1:] + BODY[:1]) if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]]; return min(xs) + m
    # ---- boards: worn, across the deck like the old ones; the lookout has its own that run out to the view
    def board(poly, axis, lo, w, z, seed, T, reg=None, down=False, shade=None):
        r = rnd(seed); reg = reg or r.choice(('fl_a', 'fl_c', 'fl_d', 'fl_e')); u0 = r.random(); al, ac = axis; pv = [V(*p, z) for p in poly]; ar = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))); pv = pv[::-1] if (ar > 0) == down else pv
        q = P3(pv, [list(range(len(pv)))], [[(p.x * al[0] + p.y * al[1], p.x * ac[0] + p.y * ac[1]) for p in pv]], sheet='HutBoards', ang=5, ld=.62 if not down else .22); q.t = [[win(reg, u0 + u / 2.2, clamp((v - lo) / w)) for u, v in q.uv[0]]]; q.c = [[(.5 * T * k, .49 * T * k, .50 * T * k, .5) for p in pv for k in (shade(p) if shade else 1,)]]; put(q)
    def wear(p):      # trodden bright between the opening, the loungers and the lookout; dark and damp along the rail
        e = min(((p - a) - (b - a) * clamp((p - a).dot(b - a) / (b - a).length_squared)).length for a, b in zip(edge_[:-1], edge_[1:])); w = min(((p - a) - (b - a) * clamp((p - a).dot(b - a) / (b - a).length_squared)).length for a, b in ((V(-11, 5.2, 0), V(-14.6, 5.2, 0)), (V(-14.6, 5.2, 0), V(-15.6, 7.6, 0)), (V(-15.6, 7.6, 0), V(*MID, 0)), (V(-14.6, 5.2, 0), V(-15.4, 2.9, 0)), (V(-15.4, 2.9, 0), V(-17.9, 3.0, 0)), (V(-14.5, 3.0, 0), V(-14.3, .3, 0)))); return (.74 + .26 * clamp(e / .9)) * (1 + .20 * clamp(1 - w / 1.3) + .10 * nz(p, .8, 4))
    r = rnd('tboards'); y = -2.6
    while y < 11.0 - 1e-6:
        w = min(r.choice((.21, .23, .25)) * (3.1 if far else 1), 11.0 - y); w = 11.0 - y if 11.0 - y - w < .09 else w; x0 = span(y + w / 2) - .4; x = x0 + r.uniform(-3, -.4)
        while x < -10.05:
            ln = r.uniform(2.8, 4.8); a, b = max(x, x0), min(x + ln, -10.05); x += ln
            if b - a < .02: continue
            p = clip([(a, y), (b, y), (b, y + w), (a, y + w)], BODY)
            if p: board(p, ((1, 0), (0, 1)), y, w, r.uniform(-.004, -.001), (x, y).__repr__(), r.uniform(.70, .98), shade=wear)
        y += w
    n_, d_ = (-_r, _r), (_r, _r); k = -1.6
    while k < 1.6 - 1e-6: w = 3.2 / (5 if far else 14); p = clip([look(*c) for c in ((-.0, k), (1.6, k), (1.6, k + w), (-.0, k + w))][::-1], PROW[::-1] if False else PROW); p and board(p, (n_, d_), MID[0] * _r + MID[1] * _r + k, w, -.002, f'pr{k:.2f}', r.uniform(.72, .95), shade=wear); k += w
    y = -2.6; st = 1.36 if far else .34
    while y < 11.0 - 1e-6: p = clip([(-22, y), (-10.05, y), (-10.05, y + st), (-22, y + st)], BODY); p and board(p, ((1, 0), (0, 1)), y, st, -.045, f'u{y:.2f}', r.uniform(.42, .56), 'fl_d', True); y += st
    board(PROW, (n_, d_), MID[0] * _r + MID[1] * _r - 1.6, 3.2, -.045, 'up', .5, 'fl_d', True)
    # ---- the frame: a bright border under the rail, edge beams, joists, bearers with cut heads
    def box4(p, w, h, s, reg='beam_a', up=(0, 0, 1), caps=(False, False), tint=1.0, ld=.4, **_): return put(to(sweep([p[0], p[-1]], rect(w, h), up=up, caps=caps), reg, 'strip', s, ld=ld, ang=20).tint(tint))
    hb = box4 if far else lambda p, w, h, s, reg='beam_a', **k: H(p, w, h, s, reg, **{**dict(wane=(.012, .035), wob=.006, ld=.42, seg=3.2, caps=(False, False)), **k})
    ec = offset(EDGE, .115)
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        a, b = V(*a, 0), V(*b, 0); d = (b - a).normalized(); i0, i1 = (0 if i == 0 else .05), (0 if i == len(ec) - 2 else .05)
        hb([a - d * i0 + U * -.002, b + d * i1 + U * -.002], .25, .052, f'bo{i}', 'beam_c', tint=.98, ld=.7, seg=5, wane=(.006, .012)); hb([a - d * i0 + U * -.205, b + d * i1 + U * -.205], .20, .35, f'eb{i}', 'beam_b', tint=.92, caps=(near, near), seg=9)
    hb([V(-10.0, -2.5, -.205), V(-10.0, -1.2, -.205)], .20, .35, 'eb-', 'beam_b', tint=.92)
    if near:
        for i in range(9):
            x = -11.5 - 1.17 * i; ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(BODY, BODY[1:]) if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]]; H([(x, min(ys) + .2, -.145), (x, max(ys) - .2, -.145)], .12, .20, f'jo{i}', 'beam_c', ld=.22, seg=99, tint=.8, caps=(False, False), wob=0)
    FX, FY = -14.35, -8.1; BE = [(-1.75, 1.0), (2.05, 1.75), (6.05, 1.75), (10.15, 1.0)]; joints = []
    def iron(a, b, w, h, s, up=(0, 0, 1)): put(to(sweep([a, b], rect(w, h), up=up), 'iron', 'window', s, k=1.5, ld=.4, ang=20).tint(1.15, a=.9))
    def bolt(p, d, s): I(lathe([(.036, 0), (.030, .030), (0, .036)], 6).x(Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()).mv(*p), s, 1.1, ld=.4)
    def strut(top, foot, w, s, band=True):
        d = (foot - top).normalized(); hb([top, foot + d * .7], w, w * 1.08, s, 'beam_a', up=(0, 1, 0), seg=2.6, tint=.95)
        for t in ((.55, .50) if band and near else ()): iron(top + d * t, top + d * (t + .09), w * 1.09, w * 1.17, s, (0, 1, 0))
    def shoe(f, d, side, s):
        """Forged shoe on a block of stone let into the rock."""
        put(rock(1.25, 1.15, 1.0, f'fs{s}', 22 if far else 44, 8, .05, ld=.35, tint=.95).mv(f.x - .10, f.y, f.z - .98))
        if far: return
        a, b = f - d * .62, f + d * .06; iron(a + side * .205, b + side * .205, .036, .30, f'{s}a', tuple(side.cross(d))); iron(a - side * .205, b - side * .205, .036, .30, f'{s}b', tuple(side.cross(d)))
        if near:
            for t in (-.46, -.18):
                for sg in (-1, 1): bolt(f + d * t + side * sg * .222, side * sg, f'{s}{t}{sg}')
            put(to(rbox(.62, .62, .05, .012).mv(f.x, f.y, f.z - .02), 'iron', 'window', s, k=1.5, ld=.4).tint(1.0, a=.9))
    for i, (y, inn) in enumerate(BE):
        x = span(y); hb([(-12.2, y, -.42), (x - .34, y, -.42)], .28, .35, f'be{i}', 'beam_a', caps=(False, True), seg=3); f = V(FX, y, FY); a = V(x + inn, y, -.56); strut(a, f, .33, f'sa{i}'); b = V((a.x + FX) / 2 - .35, y, -.56); f2 = f + (a - f).normalized() * 1.05; strut(b, f2 + V(.05, 0, 0), .24, f'sb{i}', False); d = (f - a).normalized(); shoe(f, d, V(0, 1, 0), i); joints.append((a, f)); 
        if near: SN(sheet(lambda u, v: (x - .335 + .20 * u, y + (v - .5) * .27, -.245 + .055 * math.sin(math.pi * v) ** .6 * (1 - .8 * (1 - u) ** 4)), 3, 3), f'bh{i}', .5)
    pt = V(*look(1.35, 0), -.56); pf = V(FX - .25, 8.35, FY + .1); a, b = V(*look(-2.9, 0), -.42), V(*look(1.90, 0), -.42); hb([a, b], .26, .35, 'pb', 'beam_a', caps=(False, True)); d = (pf - pt).normalized(); strut(pt, pf, .30, 'ps'); shoe(pf, d, V(-d.y, d.x, 0).normalized(), 'p')
    at = lambda q, h: q[0].lerp(q[1], (h - q[0].z) / (q[1].z - q[0].z)); w1 = [at(q, -4.3) + V(-.16, 0, 0) for q in joints]      # a log ties the struts together, iron rods stiffen them
    w1[0].y -= .5; w1[-1].y += .5
    for i, (a, b) in enumerate(zip(w1, w1[1:])): put(roundlog(a, b, .13, 'log_b', f'wl{i}', 6 if far else 9, 9 if far else 2.4, caps=(i == 0, i == 2), ld=.4, up=(1, 0, 0)))
    for i in (0, 2) if near else (): u0, u1 = joints[i], joints[i + 1]; rod([at(u0, -.9), at(u1, -4.2)], .022, i, 3, ld=.2); rod([at(u1, -.9), at(u0, -4.2)], .022, i + 5, 3, ld=.2); 
    u0, u1 = joints[1], joints[2]; near and rod([at(u0, -4.5), at(u1, -7.6)], .022, 3, 3, ld=.2); near and rod([at(u1, -4.5), at(u0, -7.6)], .022, 4, 3, ld=.2)
    # ---- the rail: posts, crossed bars and log of the hut, with a carved rose where the bars cross; carved heads at the corners
    tall = set(strings_at()); r = rnd('trail')
    def head(p, k=1.0):
        hb([p + U * -.02, p + U * 1.17], .165 * k, .165 * k, f'cp{p.x:.1f}{p.y:.1f}', 'beam_b', up=(0, 1, 0), seg=9, ld=.7, tint=1.0)
        if near: put(to(lathe([(.090, 1.13), (.122, 1.165), (.122, 1.195), (.070, 1.225), (.105, 1.29), (.088, 1.345), (0, 1.40)], 4).rot('Z', 45).mv(p.x, p.y), 'plank', 'window', p.x, ld=.7, ang=20).tint(1.0)); heap(p.x, p.y, 1.335, .098, .098, .085, f'ch{p.x:.1f}', 7)
        else: put(to(bx(.17, .17, .22).mv(p.x, p.y, 1.15), 'white', 'window', 1, k=40, ld=.4).tint(.95, a=.2))
    def bar(a, b, o, s):
        if near: return H([a, b], .042, .085, s, 'beam_c', seg=9, caps=(False, False), ld=.6)
        n = o.cross(b - a).normalized() * .043; P = Part([a - n, b - n, b + n, a + n], [], [])
        for f in ([0, 1, 2, 3], [3, 2, 1, 0]): P.f.append(f); P.uv.append([((P.v[i] - a).length * (i in (1, 2)), .08 * (i > 1)) for i in f])
        put(to(P, 'beam_c', 'strip', s, ld=.5, ang=5))
    def rose(c, d, s):      # eight pointed star cut from a board, sitting on the crossing on both sides
        o = d.cross(U); P = Part()
        for sg in (-1, 1):
            b0 = len(P.v); P.v.append(c + o * sg * .062); P.v += [c + (d * math.cos(t) + U * math.sin(t)) * (.135 if j % 2 == 0 else .078) + o * sg * .040 for j in range(12) for t in (math.pi * j / 6,)]
            for j in range(12): f = [b0, b0 + 1 + j, b0 + 1 + (j + 1) % 12]; nn = (P.v[f[1]] - P.v[f[0]]).cross(P.v[f[2]] - P.v[f[0]]); f = f if nn.dot(o) * sg > 0 else f[::-1]; P.f.append(f); P.uv.append([((P.v[i] - c).dot(d) + sg, (P.v[i] - c).z) for i in f])
        put(to(P, 'plank', 'window', s, ld=.7, ang=12).tint(1.35, 1.10, .80))
    for i, (a, b) in enumerate(zip(line, line[1:])):
        l = (b - a).length; d = (b - a) / l; o = d.cross(U); n = max(1, round(l / 1.72)); pts = [a.lerp(b, k / n) for k in range(n + 1)]
        if i in (5, 7): n = 1; pts = [a, b]
        put(roundlog(a + U * 1.0 - d * (.10 if i == 0 else 0), b + U * 1.0 + d * (.10 if i == len(line) - 2 else 0), .072, 'log_b', f'hr{i}', 5 if far else 8, 9 if far else 2.4, caps=(False, False), ld=.8, bow=.0))
        for k, p in enumerate(pts):
            c = k in (0, n); first = i == 0 and k == 0; last = i == len(line) - 2 and k == n
            if not c: hb([p + U * -.02, p + U * .97], .12, .12, f'rp{i}{k}', 'beam_b', up=(0, 1, 0) if abs(o.y) < .99 else (1, 0, 0), seg=9, ld=.7, tint=.95)
            elif k == n and not last:
                if (EDGE and any(math.hypot(p.x - t[0], p.y - t[1]) < .01 for t in tall)):
                    put(roundlog(p + U * -.05, p + U * 3.02, .092, 'log_b', f'sp{i}', 5 if far else 9, 9 if far else 1.6, up=(0, 1, 0), taper=.82, ld=.6)); heap(p.x, p.y, 2.98, .088, .088, .12, i, 7)
                else: head(p)
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            if near: hb([p + U * .115, q + U * .115], .075, .095, f'lr{i}{k}', 'beam_c', seg=9, ld=.6)
            for s, za, zb in ((-.024, .19, .88), (.024, .88, .19)): bar(p + d * .04 + o * s + U * za, q - d * .04 + o * s + U * zb, o, (i, k, s))
            if near: rose((p + q) / 2 + U * .535, d, f'ro{i}{k}')
            ln = (q - p).length; w = ln * r.uniform(.55, .9); m = (p + q) / 2 + d * r.uniform(-.1, .1)
            if near and r.random() < .86: heap(m.x, m.y, 1.050, w / 2, .082, r.uniform(.075, .12), f'rs{i}{k}', 8, 1, math.degrees(math.atan2(d.y, d.x)), .5)
        if far: hb([a + U * .115, b + U * .115], .075, .095, f'lr{i}', 'beam_c')
        if far: SN(sheet(lambda u, v: tuple(a.lerp(b, .04 + .92 * u) + o * (v - .5) * .15 + U * (1.075 + .05 * math.sin(math.pi * v))), 1, 2), i, .4)
    for y0, y1, p in ((-1.11, OPEN[0], .736), (OPEN[1], 11.01, 9.164)): put(roundlog((-9.9, y0, 1.02), (-9.9, y1, 1.02), .075, 'log_b', f'st{y0}', 5 if far else 8, 9, caps=(True, True), ld=.8, bow=0))      # what is left of the old handrail
    # ---- snow: trodden in from the old deck, drifts at the feet of the rail, icicles below the edge
    # its border is a soft lip that lies on the boards in long bows; at the old deck it keeps to the points of the snow there
    e0 = Y.edge(-10); ys = [e0, e0 + .07, e0 + .32, 3, 4.333, 5.667, 7, 8.333, 9.667, 11 - .22]; zs_ = [-.012, .010, .019] + [.017 + .006 * nz((-10, yy, 0), .8, 2) for yy in ys[3:9]] + [.015]
    def old(yy): k = next(k for k in range(len(ys) - 1) if yy <= ys[k + 1] + 1e-6); return zs_[k] + (zs_[k + 1] - zs_[k]) * (yy - ys[k]) / (ys[k + 1] - ys[k])
    def xe(yy): return -11.30 + .55 * math.exp(-((yy - 4.9) / 1.5) ** 2) - .45 * math.exp(-((yy - 10.3) / 1.0) ** 2) + .34 * nz((yy * .55, 3, 1), 1, 5) + .13 * nz((yy * 1.5, 7, 1), 1, 5) + .045 * nz((yy * 4.3, 9, 1), 1, 5) + 1.15 * max(0, 1 - (yy - e0) / 1.1) ** 2.2
    st = .42 if far else .125; rows = sorted(set(ys) | {y0 + (y1 - y0) * k / n for y0, y1 in zip(ys, ys[1:]) for n in (max(1, round((y1 - y0) / st)),) for k in range(n)})
    LIP = ((.22, .030), (.02, .010), (0, -.012)) if far else ((.40, .024), (.20, .036), (.085, .034), (.022, .018), (0, -.010)); q = P3(sheet='HutSnow', ang=80, ld=.8); m = len(LIP) + 2
    for yy in rows:
        x = min(-10.12, xe(yy)); w = -10.0 - x; h0 = old(yy); fat = (.75 + .7 * nz((yy * 1.3, 4, 2), 1, 5)) * min(1, (yy - e0) / .5 + .15); xs = [(-10.0, h0), (x + max(.5, 0) if w > .9 else x + w * .6, h0 * .6 + .4 * .020)] + [(x + min(o, w * (.55 - .12 * i)) if w < .9 else x + o, h * fat if h > 0 else h) for i, (o, h) in enumerate(LIP)]
        q.v += [V(xx, yy, h) for xx, h in xs]
    for i in range(len(rows) - 1):
        for j in range(m - 1): f = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j][::-1]; q.f.append(f); q.uv.append([(q.v[t].x, q.v[t].y) for t in f]); by = 0 if rows[i] < 7 - 1e-6 else 1; q.t.append([win('tracks', clamp((q.v[t].x + 13.2) / 4.0), clamp((q.v[t].y - (.4, 7.0)[by]) / 6.7)) for t in f]); q.c.append([(.5, .5, .5, .5)] * 4)
    f = q.f[0]; f = q.f[(len(rows) // 2) * (m - 1)]; put(q if (q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]).z > 0 else Y.flip(q))
    if near:
        r = rnd('crumbs')
        for yy in (2.2, 3.9, 5.6, 6.6, 9.3): s_ = r.uniform(.05, .10); heap(xe(yy) - r.uniform(.12, .22), yy, -.004, s_, s_ * r.uniform(1.0, 1.7), .022, f'cr{yy}', 12)
    if near:
        foot = offset(EDGE, .20)
        for i, (a, b) in enumerate(zip(foot, foot[1:])):
            a, b = V(*a, 0), V(*b, 0); d = (b - a).normalized(); o = d.cross(U); l = (b - a).length; n = max(3, round(l / .95)); wd = .42 if i not in (4, 5, 6) else .24
            def f(u, v): p = a.lerp(b, .02 + .96 * u) + o * (v - .22) * wd * (1 + .7 * nz((u * l * .8, v, i), 1, 3)); k = max(.12, .55 + .9 * nz((u * l * .55, 2, i), 1, 7)); return (p.x, p.y, -.02 + (.022 + .17 * k * math.sin(math.pi * v) ** .8 * min(1, 6 * u, 6 * (1 - u)) ** .5 if 0 < v < 1 else 0))
            P = sheet(f, n, 3); fc = P.f[1]; P = P if (P.v[fc[1]] - P.v[fc[0]]).cross(P.v[fc[2]] - P.v[fc[0]]).z > 0 else sheet(f, n, 3, flip=True); SN(P, f'ba{i}', .6)
        r = rnd('tice')
        for i, (a, b) in enumerate(zip(EDGE, EDGE[1:])):
            a, b = V(*a, 0), V(*b, 0); l = (b - a).length; s = r.uniform(.2, .8)
            while s < l - .1: p = a.lerp(b, s / l); o = (b - a).normalized().cross(U); p = p + o * .03; ln = r.choice((.16, .24, .34, .5, .7)) * r.uniform(.8, 1.15); SN(icicle(ln, .026 + ln * .045, 3, r.random()).mv(p.x, p.y, -.375), ln, 1.0, 'ice'); s += r.choice((.16, .24, .4, .9, 1.7))
        for x, y in (look(1.35, .3), look(1.3, -.5)): heap(x, y, -.005, .24, .15, .07, x, 7)
    # ---- light: bulbs from corner to corner, lanterns on iron arms
    for a, b, sg, n in strings():
        P = [V(p[0], p[2], p[1]) for p in L.catenary(a, b, sg, n + 2)]; put(to(tube(P if near else P[::3] + [P[-1]], .007 if near else .012, 3, (False, False)), 'black', 'window', 1, k=40, ld=.2).tint(1.0, a=.3))
        for p in P[1:-1]:
            if near: put(to(tube([p + V(0, 0, .01), p - V(0, 0, .05)], .018, 3, (False, False), up=(0, 1, 0)), 'black', 'window', 1, k=40, ld=.3)); put(to(lathe([(0, -.140), (.032, -.10), (.014, -.045)], 4).mv(*p), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs')
            else: put(to(lathe([(0, -.155), (.048, -.09), (0, -.03)], 3).mv(*p), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs')
    c0 = V(-15.6, 4.2, 0)
    for x, y in strings_at():
        p = V(x, y, 0); d = (c0 - p).normalized(); j = p + d * .30
        if near: rod([p + d * .06 + U * (LANT + .28), p + d * .20 + U * (LANT + .46), j + U * (LANT + .44), j + U * (LANT + .36)], .011, 1, 4, up=tuple(d.cross(U))); RM.lantern(j.x, j.y, LANT, 1.2, lite=True)
        else: I(bx(.16, .16, .30).mv(j.x, j.y, LANT), 1, 1.0); put(to(lathe([(0, .02), (.09, .11), (0, .20)], 3).mv(j.x, j.y, LANT), 'bulb', 'window', 1), 'Bulbs')
    # ---- sun loungers
    T3 = ((.80, .12, .10), (.98, .95, .88), (.12, .18, .36))
    def pose(q, M): return put(q.x(M))
    def lounger(M, s, top):
        w = .66; wd = lambda P, sd, T=1.0, a=20: put(to(P, 'plank', 'window', (s, sd), ld=.9, ang=a).tint(T).x(M)); hx, hz = -.38, .35; ba = math.radians(43); bd = V(math.cos(math.pi - ba), 0, math.sin(ba)); bk = lambda t, y=0, o=0: V(hx, y, hz) + bd * t + V(math.sin(ba), 0, math.cos(ba)) * o      # feet towards +x
        if far: wd(bx(1.42, w, .07).mv(.32, 0, .30), 1); wd(sweep([bk(0, 0, -.03), bk(.84, 0, -.03)], rect(w, .05), up=(0, 0, 1)), 2); [wd(bx(.06, w, .30).mv(x, 0, 0), x, .8) for x in (-.32, .86)]
        else:
            for sg in (-1, 1):
                yy = sg * (w / 2 - .02); wd(sweep([(-.52, yy, .305), (.2, yy, .315), (1.02, yy, .325)], rect(.038, .085), caps=(True, True)), sg); wd(sweep([bk(-.03, yy * .90, -.035), bk(.86, yy * .90, -.035)], rect(.034, .05)), (sg, 'b'), .9)
                for x, k in ((-.40, -.05), (.84, .05)): wd(sweep([(x, yy * 1.0, .30), (x + k, yy, 0)], rect(.05, .045), up=(1, 0, 0), caps=(False, False)), (x, sg), .85)
                wd(sweep([(-.62, sg * .37, .565), (-.30, sg * .385, .575), (.10, sg * .385, .565)], lambda i, t: rect((.075, .10, .085)[i], .026)), (sg, 'arm'), 1.05); wd(sweep([(-.02, sg * .362, .30), (-.02, sg * .372, .555)], rect(.05, .032), up=(1, 0, 0), caps=(False, False)), (sg, 'ap'), .9); wd(sweep([bk(.52, sg * .32, -.05), V(-.66, sg * .32, .31)], rect(.03, .035), up=(1, 0, 0), caps=(False, False)), (sg, 'st'), .8)
            for i in range(10): wd(sweep([(-.30 + .138 * i, -w / 2 + .005, .372), (-.30 + .138 * i, w / 2 - .005, .372)], rect(.108, .020), caps=(False, False)) if i % 1 == 0 else None, i, R.uniform(.85, 1.15))
            for i in range(6): wd(sweep([bk(.10 + .142 * i, -w / 2 + .02), bk(.10 + .142 * i, w / 2 - .02)], rect(.112, .020), up=tuple(V(math.sin(ba), 0, math.cos(ba)))), (i, 'bs'), R.uniform(.85, 1.15))
        # what lies on it follows back and seat
        prof = [bk(.90, 0, -.05), bk(.90, 0, .03), bk(.60, 0, .035), bk(.30, 0, .034), bk(.10, 0, .04), V(-.18, 0, .408), V(.12, 0, .402), V(.44, 0, .404)]
        def path(t): k = t * (len(prof) - 1); i = min(int(k), len(prof) - 2); return prof[i].lerp(prof[i + 1], k - i)
        if top == 'pad':      # quilted pad: soft rolls between the seams, a red stripe along both sides, a thicker roll for the neck
            rolls = 9; nu, nv = (3, 2) if far else (rolls * 2, 4); hw = .285
            def f(u, v):
                p = path(.03 + .95 * u); up = Vector((math.sin(ba), 0, math.cos(ba))) if u < .50 else U; j = round(u * nu); seam = near and j % 2 == 0; y = (-1, -.80, 0, .80, 1)[round(v * 4)] if near else 2 * v - 1; side = abs(y) > .9; neck = near and j in (1, 2, 3)
                return tuple(p + V(0, y * hw * (1 - .012 * seam), 0) + up * ((.004 if side else .020 if seam else .062) + .034 * neck * (not side) * (j != 3 or .5)))
            P = sheet(f, nu, nv); fc = P.f[len(P.f) // 2]; P = P if (P.v[fc[1]] - P.v[fc[0]]).cross(P.v[fc[2]] - P.v[fc[0]]).z > 0 else sheet(f, nu, nv, flip=True); q = to(P, 'white', 'window', s, k=1, ld=1.0, ang=85); q.c = [[(*(.5 * t * (.80 if g else 1) for t in ((.78, .12, .10) if near and i % nv in (0, nv - 1) else (.96, .90, .76))), .05) for k in f_ for g in (near and round(k // (nv + 1)) % 2 == 0,)] for i, f_ in enumerate(q.f)]; put(q.x(M))
        else:      # wool blanket, woven stripes, thrown over the back or the foot
            fr, t1 = ((0, .66) if top == 'back' else (.42, 1.0)); nu, nv = (4, 2) if far else (18, 3); foot = [V(-.10, 0, .400), V(.30, 0, .400), V(.70, 0, .402), V(1.00, 0, .404), V(1.075, 0, .37), V(1.085, 0, .16)]
            def f(u, v):
                if top == 'back': p = path(.66 * u) if u > .16 else bk(.90 - .35 * (1 - u / .16), 0, -.075); up = Vector((math.sin(ba), 0, math.cos(ba)))
                else: k = u * 5; i = min(int(k), 4); p = foot[i].lerp(foot[i + 1], k - i); up = U
                side = abs(v - .5) * 2; return tuple(p + V(0, (v - .5) * .60 + .02 * math.sin(u * 7), 0) + up * (.012 + .010 * math.sin(v * 9 + u * 5) * (1 - side) + .006 * nz((u * 6, v * 4, 3), 1)))
            P = sheet(f, nu, nv); q = to(P, 'white', 'window', s, k=1, ld=.9, ang=60); pat = [0, 0, 1, 0, 0, 2, 1, 2, 0, 0, 0, 1, 0, 0, 2, 1, 2, 0]; base = T3 if s % 2 else (T3[2], T3[1], T3[0]); q.c = [[(*(.5 * c * (1 + .10 * math.sin(i * 1.7)) for c in base[pat[(i // nv) * 18 // nu]]), .06)] * 4 for i in range(len(q.f))]; q = q.x(M); fc = q.f[-1 - nv // 2]; put(q); b = q.copy(); b.f = [z[::-1] for z in b.f]; b.uv = [[(x + 40, y) for x, y in z[::-1]] for z in b.uv]; b.t = [z[::-1] for z in b.t]; b.c = [z[::-1] for z in b.c]; near and put(b)
    for i, ((x, y), a) in enumerate(LOUNGE): lounger(place(x, y, 0, 180 + a), i + 1, ('pad', 'back', 'foot')[i])
    # ---- bench along the rail, table with mugs, stumps to sit on
    bx0, bx1, by = BENCH; ln = bx0 - bx1
    if far: box4([(bx1, by, .435), (bx0, by, .435)], .42, .05, 'tb', 'beam_c'); box4([(bx1, by - .25, .74), (bx0, by - .25, .74)], .04, .30, 'tbb', 'beam_c'); [box4([(x, by - .22, 0), (x, by - .22, .88)], .08, .06, f'tbf{x}', 'beam_b', up=(0, 1, 0)) for x in (bx1 + .28, bx0 - .28)]; [box4([(x, by + .12, 0), (x, by + .12, .41)], .08, .07, f'tbg{x}', 'beam_b', up=(0, 1, 0)) for x in (bx1 + .28, bx0 - .28)]
    else:
        for i in range(3): H([(bx1, by - .14 + .145 * i, .432), (bx0, by - .14 + .145 * i, .432)], .137, .052, f'tb{i}', 'beam_c', worn=1.4, tint=R.uniform(.92, 1.06), seg=2.6, wane=(.006, .014), ld=.8)
        for i in range(2): H([(bx1 + .02, by - .235 - .02 * i, .66 + .19 * i), (bx0 - .02, by - .235 - .02 * i, .66 + .19 * i)], .040, .145, f'tbb{i}', 'beam_c', worn=1.35, seg=99, ld=.7)
        for i in range(5): x = bx1 + .28 + (ln - .56) * i / 4; H([(x, by - .20, 0), (x, by - .275, .93)], .08, .06, f'tbp{i}', 'beam_b', up=(0, 1, 0), caps=(False, True), ld=.6); H([(x, by + .12, 0), (x, by + .12, .41)], .08, .07, f'tbl{i}', 'beam_b', up=(0, 1, 0), caps=(False, False), ld=.6); H([(x, by - .22, .37), (x, by + .19, .37)], .06, .075, f'tbc{i}', 'beam_b', ld=.5)
        heap(bx1 + .45, by, .452, .34, .15, .07, 'tbh', 9); RM.at([], 0, 0, 0)
        for k, (dx, dw, T) in enumerate(((1.35, .42, RED), (3.6, .44, NAVY))): 
            c = K.quad([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]); P = B.cushion(dw, .38, .14, k, 6, 6, sag=.12); put(to(P, 'white', 'window', k, k=1, ld=.8, ang=80).tint(*T, a=.06).rot('Z', 4 - 7 * k).mv(bx1 + dx, by, .456))
    tx, ty = TABLE; DET[0] = .57
    if far: box4([(tx - 1.05, ty, .715), (tx + 1.05, ty, .715)], .78, .05, 'tt', 'beam_c', caps=(True, True)); [box4([(tx + s * .75, ty, 0), (tx + s * .75, ty, .69)], .10, .5, f'ttl{s}', 'beam_b', up=(0, 1, 0)) for s in (-1, 1)]
    else:
        for i in range(4): H([(tx - 1.05, ty - .293 + .1955 * i, .715), (tx + 1.05, ty - .293 + .1955 * i, .715)], .186, .048, f'tt{i}', 'beam_c', worn=1.4, tint=R.uniform(.95, 1.1), seg=99, wane=(.006, .014), ld=.9)
        for s in (-1, 1):
            x = tx + s * .74; H([(x, ty - .33, .655), (x, ty + .33, .655)], .08, .07, f'tc{s}', 'beam_b', ld=.5)
            for q in (-1, 1): H([(x, ty + q * .33, 0), (x, ty + q * .16, .63)], .085, .085, f'tl{s}{q}', 'beam_b', up=(0, 1, 0), caps=(False, False), ld=.5)
        for s in (-1, 1): H([(tx + s * .74, ty - .27, .30), (tx + s * .74, ty + .27, .30)], .06, .08, f'tcr{s}', 'beam_b', ld=.4, seg=99)
        H([(tx - .74, ty, .30), (tx + .74, ty, .30)], .06, .09, 'tst', 'beam_b', ld=.4, seg=99); q = K.quad([(tx - .26, ty - .395, .7415), (tx + .26, ty - .395, .7415), (tx + .26, ty + .395, .7415), (tx - .26, ty + .395, .7415)]); c = P3(q.v, q.f, q.uv, sheet='HutProps', ang=5); c.t = [[win('checker4', *u) for u in ((0, 0), (0, 1), (1, 1), (1, 0))]]; c.c = [[(.42, .07, .06, .06)] * 4]; put(c)
        for (dx, dy, a, T, dr) in ((-.62, .20, 200, RED, True), (.52, .22, 330, NAVY, True), (.66, -.20, 80, WHITE, False)): [put(q) for q in RM.mug(place(tx + dx, ty + dy, .739, a), T, dr, True, sides=9, inner=W.LINER)]
        RM.lantern(tx + .02, ty - .05, .742, .9, lite=True)
    for i, (x, y, h) in enumerate(STUMPS): put(roundlog((x, y, -.01), (x, y, h), .175, 'bark', f'su{i}', 10, 9, caps=(False, True), up=(0, 1, 0), ld=.8, wob=.05, taper=.96))
    # ---- two tables under parasols: bench on both sides, runner, something hot on the table
    CR = (.80, .36, .10); CL = ((.86, .13, .11), (.10, .17, .38)); CREAM = (.97, .93, .84)
    def pretzel(x, y, z, a):
        h = [(-.034, -.040, .024), (-.004, .012, .011), (.010, .026, .019), (.034, .050, .012), (.064, .006, .011), (.040, -.032, .012), (0, -.048, .013)]; h += [(-px, py, pz + (.006 if k == 2 else 0)) for k, (px, py, pz) in list(enumerate(h[:-1]))[::-1]]
        p = [V(q.x * 1.15, q.y * 1.15, q.z) for q in W.path(h, 19)]; q = to(tube(p, lambda t: .0066 + .0060 * math.sin(math.pi * t) ** 1.5, 5.0, up=(0, 0, 1)), 'enamel', 'window', 1, k=4, ld=1.0, ang=80).tint(*CR, a=.6); put(q.rot('Z', a).mv(x, y, z))
    def dbl(q):      # cloth, seen from both sides
        put(q)
        if near: b = q.copy(); b.f = [z[::-1] for z in b.f]; b.uv = [[(x + 40, y) for x, y in z[::-1]] for z in b.uv]; b.t = [z[::-1] for z in b.t]; b.c = [z[::-1] for z in b.c]; put(b)
    def throw(x, y, wide, half, top, drop, T, s):      # blanket over a bench: down on one side, over the seat, down on the other; the bench runs along y
        pr = [(-half - .022, top - drop), (-half - .016, top - .03), (-half + .02, top + .010), (0, top + .013), (half - .02, top + .010), (half + .016, top - .03), (half + .022, top - drop * .8)]; nv = 2 if far else 10
        P = sheet(lambda u, v: (x + pr[round(u * 6)][0] + .010 * math.sin(v * 9 + s) * (round(u * 6) in (0, 6)), y + (v - .5) * wide + .012 * math.sin(u * 8 + s), pr[round(u * 6)][1]), 6, nv); q = to(P, 'white', 'window', s, k=1, ld=.8, ang=60); pat = (0, 1, 0, 0, 2, 2, 0, 0, 1, 0); q.c = [[(*(.5 * c for c in (T, CREAM, tuple(k * .55 for k in T))[pat[(k_ % nv) * 10 // nv]]), .06)] * 4 for k_ in range(len(q.f))]
        fc = q.f[2 * nv + nv // 2]; dbl(q if (q.v[fc[1]] - q.v[fc[0]]).cross(q.v[fc[2]] - q.v[fc[0]]).z > 0 else Y.flip(q))
    def parasol(x, y, T, turn, s):
        rim, top, Ra = 2.24, 2.74, 1.22; N = 16; nr = 1 if far else 3
        put(to(lathe([(.030, .02), (.027, top + .05)], 5.0 if far else 8.0).mv(x, y), 'plank', 'window', s, ld=.6, ang=60).tint(.95)); put(to(lathe([(.25, 0), (.25, .05), (.20, .085), (.055, .10), (.050, .20), (0, .20)], 8.0 if far else 16.0).mv(x, y), 'iron', 'window', s, ld=.5, ang=40).tint(1.0, a=.8))
        def cl(k, t):      # taut between the ribs, hanging a little in the middle of every cloth
            a = math.radians(turn) + 2 * math.pi * k / N; odd = k % 2; rr = Ra * t * (.945 if odd else 1); return V(x + rr * math.cos(a), y + rr * math.sin(a), top + (rim - top) * t ** .86 - (.030 * math.sin(math.pi * t * .8) if odd else 0))
        P = P3(sheet='HutProps', ang=30, ld=.7); vs = []; fs = []; uv = []; cs = []
        def face(p, col): b0 = len(vs); vs.extend(p); fs.append(list(range(b0, b0 + len(p)))); e = (p[1] - p[0]).normalized() if (p[1] - p[0]).length > 1e-4 else (p[2] - p[0]).normalized(); g = (p[-1] - p[0]) - e * (p[-1] - p[0]).dot(e); g = g.normalized(); uv.append([((z - p[0]).dot(e), (z - p[0]).dot(g)) for z in p]); cs.append(col)
        for k in range(N):
            col = T if k % 2 else CREAM
            for i in range(nr):
                t0, t1 = i / nr, (i + 1) / nr; a, b, c, d = cl(k, t0), cl(k, t1), cl(k + 1, t1), cl(k + 1, t0); face([a, b, c] if i == 0 else [a, b, c, d], col)
            a, b = cl(k, 1), cl(k + 1, 1); dn = V(0, 0, -.13); mid = (a + b) / 2 + V(0, 0, -.165)      # hem in tongues
            face([a, a + V(0, 0, -.115), mid, b + V(0, 0, -.115), b] if near else [a, a + dn, b + dn, b], col)
        W_ = {}; ix = [W_.setdefault(tuple(round(c, 5) for c in p), len(W_)) for p in vs]; pv = [V(*p) for p in W_]; q = to(Part(pv, [[ix[i] for i in f] for f in fs], uv), 'white', 'window', s, k=1, ld=.7, ang=34); q.c = [[(*(.5 * c for c in col), .05)] * len(f) for f, col in zip(q.f, cs)]; dbl(q)
        if far: return
        put(to(lathe([(.17, top - .055), (.10, top - .010), (.05, top + .030), (0, top + .036)], 8.0).mv(x, y), 'white', 'window', s, k=1, ld=.5, ang=50).tint(*T, a=.05)); put(to(lathe([(.012, top + .03), (.034, top + .065), (.012, top + .10), (0, top + .105)], 6.0).mv(x, y), 'plank', 'window', s, ld=.5).tint(1.1))
        put(to(lathe([(.030, 2.10), (.052, 2.11), (.052, 2.17), (.030, 2.18)], 8.0).mv(x, y), 'brass', 'window', s, k=2, ld=.4).tint(.9, a=.9))
        for k in range(0, N, 2): a = cl(k, .55) - V(0, 0, .028); put(to(sweep([V(x, y, 2.14) + (V(a.x, a.y, 2.14) - V(x, y, 2.14)).normalized() * .05, a], rect(.016, .016), caps=(False, False)), 'plank', 'window', (s, k), ld=.3).tint(.8)); b = cl(k, .985) - V(0, 0, .014); c = cl(k, .10) - V(0, 0, .016); m_ = cl(k, .55) - V(0, 0, .014); put(to(sweep([c, m_, b], rect(.020, .018), caps=(False, True)), 'plank', 'window', (s, k, 1), ld=.3).tint(.85))
        for k0, t0, t1 in ((3, .10, .50), (9, .22, .72)):      # what is left of the last snow
            def sn(u, v, k0=k0, t0=t0, t1=t1): k = k0 + 3 * u; i = int(min(k, k0 + 2.999)); e = 0 if u in (0, 1) or v in (0, 1) else .034; t = t0 + (t1 - t0) * v + .06 * math.sin(k * 2.2 + v * 2); return cl(i, t).lerp(cl(i + 1, t), k - i) + V(0, 0, .004 + e)
            P = sheet(sn, 6, 3); fc = P.f[7]; SN(P if (P.v[fc[1]] - P.v[fc[0]]).cross(P.v[fc[2]] - P.v[fc[0]]).z > 0 else sheet(sn, 6, 3, flip=True), (s, k0), .5)
    for i, (x, y) in enumerate(INNS):
        T = CL[i]; s = f'in{i}'
        if far:
            box4([(x, y - .90, .715), (x, y + .90, .715)], .80, .05, s, 'beam_c', caps=(True, True)); [box4([(x, y + q * .62, 0), (x, y + q * .62, .69)], .52, .10, f'{s}{q}', 'beam_b', up=(0, 1, 0)) for q in (-1, 1)]
            for q in (-1, 1): box4([(x + q * .60, y - .85, .435), (x + q * .60, y + .85, .435)], .30, .05, f'{s}b{q}', 'beam_c', caps=(True, True)); [box4([(x + q * .60, y + w * .60, 0), (x + q * .60, y + w * .60, .41)], .22, .07, f'{s}l{q}{w}', 'beam_b', up=(0, 1, 0)) for w in (-1, 1)]
        else:
            for k in range(4): xx = x - .30 + .20 * k; H([(xx, y - .90, .715), (xx, y + .90, .715)], .190, .048, f'{s}t{k}', 'beam_c', worn=1.45, tint=R.uniform(.98, 1.12), seg=99, wane=(.006, .014), ld=.9)
            for q in (-1, 1):
                H([(x - .33, y + q * .62, .655), (x + .33, y + q * .62, .655)], .08, .07, f'{s}c{q}', 'beam_b', ld=.5)
                for w in (-1, 1): H([(x + w * .34, y + q * .62, 0), (x - w * .20, y + q * .62 + .001 * w, .63)], .085, .060, f'{s}l{q}{w}', 'beam_b', up=(0, 1, 0), caps=(False, False), ld=.5, seg=99)      # crossed legs
                for k in (-1, 1): H([(x + q * .60 + k * .076, y - .85, .435), (x + q * .60 + k * .076, y + .85, .435)], .145, .045, f'{s}b{q}{k}', 'beam_c', worn=1.4, tint=R.uniform(.92, 1.06), seg=99, wane=(.006, .012), ld=.8)
                for w in (-1, 1): H([(x + q * .60, y + w * .60, 0), (x + q * .60, y + w * .60, .412)], .24, .065, f'{s}m{q}{w}', 'beam_b', up=(0, 1, 0), caps=(False, False), ld=.5, seg=99)
            q = K.quad([(x - .405, y - .24, .7415), (x + .405, y - .24, .7415), (x + .405, y + .24, .7415), (x - .405, y + .24, .7415)]); c = P3(q.v, q.f, q.uv, sheet='HutProps', ang=5); c.t = [[win('checker4', *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))]]; c.c = [[(.42, .07, .06, .06) if i == 0 else (.12, .20, .42, .06)] * 4]; put(c)
            for (dx, dy, a, Tm, dr) in (((-.24, -.52, 200, CL[1], True), (.25, -.36, 20, WHITE, True), (.22, .60, 60, CL[0], False)), ((-.25, .50, 160, CL[0], True), (.24, .38, 340, CL[1], True)))[i]: [put(q) for q in RM.mug(place(x + dx, y + dy, .739, a), Tm, dr, True, sides=9, inner=W.LINER)]
            for (dx, dy, a) in (((-.17, .42, 25),), ((.20, -.48, 200), (-.20, -.30, 80)))[i]: [put(q.mv(x + dx, y + dy, .739)) for q in W.plate(.115, WHITE, CL[1 - i], 14.0)]; pretzel(x + dx, y + dy, .752, a)
            RM.lantern(x + (.20 if i else -.18), y + .06, .742, .85, lite=True)
        throw(x + (.60 if i else -.60), y + (.35 if i else -.30), .52, .150, .458, .20, CL[i], 3 + i); parasol(x, y, T, 11 + 9 * i, 5 + i)
        if near: P = B.cushion(.36, .31, .13, 7 + i, 6, 6, sag=.12); put(to(P, 'white', 'window', i, k=1, ld=.7, ang=80).tint(*CL[1 - i], a=.06).rot('Z', 6 - 11 * i).mv(x + (.60 if i == 0 else -.60), y + (.42, -.45)[i], .456))
    # ---- the fire: a forged dish on three legs over a slab of slate, glowing coals and charred logs; benches and stools round it
    x, y = FIRE; r = rnd('dish'); at = lambda d, a, z=0: V(x + d * math.cos(math.radians(a)), y + d * math.sin(math.radians(a)), z)
    put(to(lathe([(.50, -.01), (.50, .022), (.485, .034), (0, .036)], 9.0).fn(lambda p: V(p.x * (1 + .05 * nz(p, 2, 4)), p.y * (1 + .05 * nz(p, 2, 8)), p.z)).mv(x, y), 'iron', 'window', 3, ld=.5, ang=30).tint(.72, .74, .80, a=.35))
    I(lathe([(0, .165), (.16, .18), (.29, .225), (.37, .295), (.405, .372), (.418, .384), (.412, .397), (.392, .390), (.355, .310), (.30, .285)] if near else [(0, .165), (.29, .225), (.41, .39), (.30, .285)], 20.0 if near else 9.0).mv(x, y), 1, .95, k=2, ang=62)
    put(to(lathe([(.35, .300), (.22, .318), (0, .33)], 16.0 if near else 8.0).fn(lambda p: V(p.x, p.y, p.z + .018 * nz(p, 9, 3))).mv(x, y), 'ash', 'window', 1, ang=90, ld=.8).tint(.42, .40, .40, a=.1).shade(lambda p: (lambda g: (1 + 3.2 * g, 1 + .7 * g, 1 - .4 * g))(clamp(1.1 - math.hypot(p.x - x, p.y - y) / .30))))
    if far: put(to(lathe([(.24, .035), (.20, .20)], 3.0).mv(x, y), 'iron', 'window', 9, ld=.3, ang=20).tint(.5, a=.4))
    for a in (90, 210, 330) if near else (): I(sweep([at(.24, a, .20), at(.33, a, .11), at(.36, a, .036)], rect(.032, .014), up=tuple(at(1, a + 90) - at(0, 0))), a, 1.0)
    for i in range(12 if near else 0):
        a, d = r.uniform(0, 360), .30 * r.random() ** .6; g = i % 3 == 0; q = rock(r.uniform(.06, .10), r.uniform(.05, .08), r.uniform(.045, .065), f'dc{i}', 18, 6, .1, reg='char', k=.8, tint=.75, ld=.4); q = q.tint(2.6, .75, .22) if g else q; put(q.rot('Z', a).mv(*at(d, a, .300)))
    for i, (a, d0, d1, z0, z1, rd) in enumerate(((10, .27, -.04, .33, .50, .038), (130, .26, -.03, .33, .51, .036), (250, .27, -.04, .33, .49, .040))): put(roundlog(at(d0, a, z0), at(d1, a + 14, z1), rd, 'char', f'dl{i}', 5 if far else 9, 9 if far else .2, caps=(True, True), end='char', wob=.08, taper=.85, ld=.5).tint(.62, .60, .60))
    for q in (-1, 1):
        yy = y + q * .98
        if far: box4([(x - .60, yy, .400), (x + .60, yy, .400)], .30, .06, f'fb{q}', 'beam_c', caps=(True, True))
        else: H([(x - .60, yy, .398), (x + .60, yy, .398)], .30, .062, f'fb{q}', 'beam_a', worn=1.4, tint=1.02, seg=.6, wane=(.012, .035), ld=.8)
        for w in (-1, 1): put(roundlog((x + w * .40, yy, -.01), (x + w * .40, yy, .37), .125, 'bark', f'fs{q}{w}', 8, 9, up=(0, 1, 0), ld=.6))
        xx = x + q * .96; put(roundlog((xx, y, -.01), (xx, y, .40), .165, 'bark', f'fo{q}', 10, 9, caps=(False, True), up=(0, 1, 0), ld=.7, wob=.05, taper=.97))
        if near: put(to(lathe([(.150, 0), (.172, .012), (.172, .030), (.140, .044), (0, .040)], 14.0).mv(xx, y, .398), 'white', 'window', q, k=1, ld=.7, ang=70).tint(*CL[q > 0], a=.05))
    if near:      # split wood kept dry under the bench
        for k, (dx, dz) in enumerate(((-.12, .052), (0, .052), (.12, .052), (-.06, .150), (.07, .150))): put(roundlog((x + dx, y + .82, dz), (x + dx + .01, y + 1.16, dz + .004), .054, 'bark', f'fw{k}', 8, 9, caps=(True, True), up=(0, 0, 1), ld=.5))
    # ---- the telescope on the lookout
    sx, sy = SCOPE; M = place(sx, sy, 0, 135); br = lambda P, s, T=1.0, a=.97, g=50: put(to(P, 'brass', 'window', s, k=2, ld=1.2, ang=g).tint(T, a=a).x(M)); ir = lambda P, s, T=.95, g=45: put(to(P, 'iron', 'window', s, k=1, ld=.9, ang=g).tint(T, a=.75).x(M))
    tilt = lambda P: P.rot('Y', 90 + 7).mv(0, 0, 1.27)
    if far: ir(lathe([(.20, 0), (.07, .14), (.07, 1.1)], 5), 1); br(tilt(lathe([(.05, -.42), (.095, .55), (0, .56)], 6)), 1)
    else:
        ir(lathe([(.215, 0), (.215, .028), (.165, .050), (.150, .085), (.085, .15), (.060, .27), (.055, .74), (.078, .77), (.078, .80), (.056, .83), (.066, .93), (.092, .95), (.092, .975), (0, .98)], 10.0), 1)
        [ir(lathe([(.017, .028), (.017, .042), (0, .047)], 6).mv(.187 * math.cos(t), .187 * math.sin(t)), t) for t in (.5, 2.07, 3.64, 5.2)]
        PT(rbox(.17, .15, .165, .022).mv(0, 0, .965).x(M), RED, 1, .6); br(rbox(.012, .088, .105, .004).mv(-.088, 0, .995), 2); put(to(bx(.004, .006, .036).mv(-.0955, .012, 1.05).x(M), 'black', 'window', 1, k=20).tint(.6, a=.2)); br(lathe([(.017, 0), (.017, .012), (.008, .03), (0, .032)], 7).rot('Y', -90).mv(-.094, -.022, 1.035), 3)      # coin box: slot and knob on the side of the one who looks
        for s in (-1, 1): ir(sweep([(0, s * .045, 1.12), (0, s * .125, 1.165), (0, s * .125, 1.31)], rect(.06, .018), up=(1, 0, 0)), s); br(lathe([(.030, 0), (.030, .014), (.018, .022), (0, .024)], 9).rot('X', -90 * s).mv(0, s * .133, 1.27), s + 4)
        br(tilt(lathe([(.0, -.500), (.026, -.500), (.036, -.488), (.036, -.455), (.024, -.440), (.024, -.375), (.040, -.365), (.047, -.350), (.047, -.170), (.058, -.158), (.064, -.140), (.066, .150), (.076, .165), (.079, .185), (.086, .420), (.098, .435), (.098, .520), (.088, .528), (.084, .510)], 13.0)), 7, g=40); put(to(tilt(lathe([(.084, .505), (0, .508)], 13.0)), 'black', 'window', 1, k=20, ang=5).tint(2.2, 2.0, 3.2, a=.95).x(M))
        for s in (-1, 1): ir(tilt(tube([(0, s * .05, -.25), (0, s * .12, -.27), (0, s * .15, -.33), (0, s * .15, -.41)], .011, 5.0, up=(1, 0, 0))), s + 8)
        br(tilt(tube([(-.082, 0, -.10), (-.094, 0, -.08), (-.094, 0, .10), (-.084, 0, .12)], .013, 6.0, up=(0, 1, 0))), 9)      # finder on top
        N = place(*STEP, 0, 135); [put(to(q.x(N), 'plank', 'window', i, ld=.8, ang=20).tint(.95)) for i, q in enumerate((rbox(.17, .56, .035, .006).mv(-.09, 0, .135), rbox(.17, .56, .035, .006).mv(.09, 0, .135), bx(.32, .03, .135).mv(0, .22), bx(.32, .03, .135).mv(0, -.22)))]
    # ---- planters with little firs
    keep = Y.HH
    for i, (x, y, a) in enumerate(PLANT):
        M = place(x, y, 0, a); Y.HH = lambda *_: .50
        if far: put(to(bx(.50, .50, .44).x(M), 'plank', 'window', i, ld=.5).tint(.75)); 
        else:
            for k in range(3):
                for s in (-1, 1): z = .085 + .145 * k; H([M @ V(-.25, s * .235, z), M @ V(.25, s * .235, z)], .030, .138, f'pl{i}{k}{s}', 'beam_c', ld=.6, tint=R.uniform(.7, .9)); H([M @ V(s * .235, -.22, z), M @ V(s * .235, .22, z)], .030, .138, f'pm{i}{k}{s}', 'beam_c', ld=.6, tint=R.uniform(.7, .9), caps=(False, False))
            for a_ in (-1, 1):
                for b_ in (-1, 1): put(to(bx(.055, .055, .49).mv(a_ * .245, b_ * .245, 0).x(M), 'plank', 'window', (i, a_, b_), ld=.5).tint(.62))
        SN(sheet(lambda u, v: tuple(M @ V((u - .5) * .44, (v - .5) * .44, .425 + .075 * math.sin(math.pi * u) * math.sin(math.pi * v))), 1 if far else 4, 1 if far else 4), i, .6); Y.fir(x, y, (1.25, 1.45, 1.15, 1.35)[i], 2 * i + (i % 2))
        if near: heap(x + .16, y - .20, -.005, .26, .16, .07, f'ph{i}', 7)
    Y.HH = keep
    # ---- a sign for those who look up: hung under the front edge
    cx, zc = -15.82, -.94; W2, H2 = 1.22, .27; S = Matrix.Translation((cx, 11.02, zc)) @ Matrix.Rotation(math.pi, 4, 'Z'); r = rnd('tsign')
    for i in range(1 if far else 2): h = 2 * H2 / (1 if far else 2); (box4 if far else H)([S @ V(-W2 - (.05 if i else 0), 0, -H2 + h * (i + .5)), S @ V(W2 + (0 if i else .06), 0, -H2 + h * (i + .5))], .050, h - .006, f'sg{i}', 'beam_b', tint=.72, ld=.8, seg=9, wane=(.008, .02))
    B.GL.setdefault('O', (.80, [(.16, 0), (.64, 0), (.80, .16), (.80, .84), (.64, 1), (.16, 1), (0, .84), (0, .16)], [[(.28, .32), (.28, .68), (.33, .73), (.47, .73), (.52, .68), (.52, .32), (.47, .27), (.33, .27)]])); B.GL.setdefault('M', (1.0, [(0, 0), (.26, 0), (.26, .54), (.50, .20), (.74, .54), (.74, 0), (1, 0), (1, 1), (.76, 1), (.50, .62), (.24, 1), (0, 1)], []))
    f, s = word('PANORAMA', .30, .028, 0, .09); f = f if far else f; [put(to(P.mv(0, -.054, -.15).x(S), 'white', 'window', 1, k=40, ld=.9, ang=20).tint(.98, .93, .80, a=.3)) for P in ((f,) if far else (f, s))]
    if near:
        for sg in (-1, 1): iron(S @ V(sg * .98, -.032, -H2 - .02), S @ V(sg * .98, -.032, H2 + .02), .05, .012, sg, (0, 1, 0)); iron(S @ V(sg * .98, .032, -H2 - .02), S @ V(sg * .98, .032, H2 + .02), .05, .012, sg + 3, (0, 1, 0)); rod([S @ V(sg * .98, 0, H2), S @ V(sg * .98, 0, .60)], .012, sg, 4, up=(0, 1, 0))
        heap(cx, 11.02, zc + H2 - .005, 1.05, .045, .06, 'sgs', 10)
    out = {}; N = dict(HutTimber='Timber', HutBoards='Boards', HutStone='Stone', HutProps='Props', HutSnow='Snow')
    for (c, n), ps in K.G.items(): out.setdefault(N.get(n, n), []).extend(ps)
    K.G.clear(); DET[0] = 1.0; return out

MATS = dict(Timber='HutTimberOut', Boards='HutBoardsOut', Stone='HutStoneOut', Props='HutPropsOut', Snow='HutSnow', Sway='HutCloth', Bulbs='HutBulbs')
def main():
    import bpy, hub_lib as B, numpy as np, hub_yard      # empties the scene, so first
    from hub_hq import finish
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.context.scene.collection; mat = lambda m: bpy.data.materials.get(m) or bpy.data.materials.new(m); obs = {}; T = {}
    def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
    for far in (False, True):
        for k, ps in sorted(build(far).items()): o = finish('HutTerrace_' + k + '_Far' * far, ps, coll, mat(MATS[k])); obs[o.name] = o; T[o.name] = tris(o)
    near, coarse = [o for n, o in obs.items() if not n.endswith('_Far')], [o for n, o in obs.items() if n.endswith('_Far')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in near: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.context.view_layer.objects.active = near[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=6.0 / 2048, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    # the coarse meshes take their light from the same spots: a face whose corners all find one piece of the map lies on it, any other gets the spot at its middle
    P, F, UV, ISL = [], [], [], []
    for o in near:
        me = o.data; lm = me.uv_layers['lm'].data; par = {}
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        keys = []
        for t in me.loop_triangles:
            ks = [(o.name, me.loops[l].vertex_index, round(lm[l].uv.x, 5), round(lm[l].uv.y, 5)) for l in t.loops]; [par.setdefault(q, q) for q in ks]; par[top(ks[1])] = top(ks[0]); par[top(ks[2])] = top(ks[0]); keys.append(ks[0]); b = len(P); P += [me.vertices[i].co.copy() for i in t.vertices]; F.append((b, b + 1, b + 2)); UV.append([lm[l].uv.copy() for l in t.loops])
        ISL += [top(q) for q in keys]
    tree = BVHTree.FromPolygons(P, F); from mathutils.geometry import barycentric_transform as bt
    def spot(p, n):
        best = None
        for co, no, i, d in tree.find_nearest_range(p, .30) or []:
            s = d + .15 * (1 - no.dot(n));
            if best is None or s < best[0]: best = (s, i, co)
        if best is None: co, no, i, d = tree.find_nearest(p); best = (d, i, co)
        _, i, co = best; a = [q.to_3d() for q in UV[i]]; q = bt(co, *(P[j] for j in F[i]), *a); return ISL[i], (min(1, max(0, q.x)), min(1, max(0, q.y)))
    for o in coarse:
        me = o.data; lm = me.uv_layers['lm'].data
        for f in me.polygons:
            c = [spot(f.center.lerp(me.vertices[i].co, .96), f.normal) for i in f.vertices]; m = spot(f.center, f.normal)
            for l, q in zip(f.loop_indices, c): lm[l].uv = q[1] if all(e[0] == m[0] for e in c) else m[1]
    a = [o['tris'] if 'tris' in o else T[o.name] for o in near]; print('NEAR', sum(T[o.name] for o in near), {o.name[11:]: T[o.name] for o in near}); print('FAR', sum(T[o.name] for o in coarse), {o.name[11:]: T[o.name] for o in coarse})
    for o in near:      # nothing of the light map lies twice, all of it inside the square
        u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers['lm'].data.foreach_get('uv', u); assert u.min() >= 0 and u.max() <= 1, o.name
    for o in obs.values(): o.data.uv_layers.active = o.data.uv_layers['tex']
    os.makedirs(OUT, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'terrace.blend'), compress=True); B.export_fbx(sorted(obs.values(), key=lambda o: o.name), os.path.join(HUB, 'HutTerrace.fbx'))
    f = os.path.join(HUB, 'hut_parts.json'); s = open(f, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; J = json.loads(s)['materials']; want = {n: MATS[n.split('_')[1]] for n in sorted(obs)}
    keep = [l for l in s.split(nl) if '"HutTerrace_' not in l]; i = next(k for k, l in enumerate(keep) if '"HutYard_Boards"' in l); s2 = nl.join(keep[:i] + [f'  "{n}": "{m}",' for n, m in want.items()] + keep[i:])
    new = json.loads(s2)['materials']; assert all(new[n] == m for n, m in want.items()) and all(new.get(n) == m for n, m in J.items() if not n.startswith('HutTerrace_'))
    if s2 != s: open(f, 'w', encoding='utf-8', newline='').write(s2)
    print('written', os.path.getsize(os.path.join(HUB, 'HutTerrace.fbx')) // 1000, 'kB')
if __name__ == '__main__': main()
