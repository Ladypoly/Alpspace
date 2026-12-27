"""What makes the hut lived in: a reading corner with an armchair, books and a standing lamp under the left window, a Saint Bernard asleep on the hide by the fire (breathes in the
vertex shader, colour alpha is the weight), mittens and socks drying on the hood, a basket of logs, curtains and fir garlands on the front windows, rugs, sheepskins on the benches,
candles and lanterns in groups, steam over the mugs. Joins the meshes of HutFine.fbx and HutShared.fbx: only the dog is a draw call of its own.
Base: output/cosy/base (the files as they were before), so it can run again and again.      bash tools/hub_run.sh hub_cosy.py
Axes as in the other hub scripts: x, y = Unity z, z = height."""
import hashlib, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import hub_pet, hub_lean, hub_lib as B, hub_corner as K, hub_room as RM, hub_more as HM, hub_wear as WR, hub_ware as W
from hub_lib import V, Part, rbox, sheet, sweep, tube, lathe, nz, rnd, circ
from hub_hq import P3, to, win, finish, clamp, lerp, hewn, roundlog, thin, mesh_ob, kill, cubesphere, evaluated
from hub_fort import read
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); BASE = os.path.join(ROOT, 'output', 'cosy', 'base')
new = {}; cards = []; lamps = []; steam = []
ss = WR.ss; T4 = Matrix.Translation; RZ = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z'); RX = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); RY = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y')
def put(q, zone, M=None): new.setdefault((zone, q.sheet[3:]), []).append(q.x(M) if M else q); return q
def grab(zone, fn, *a, M=None, ld=1, **k):
    """A thing out of the other hub scripts, into a zone of mine."""
    K.G.clear(); fn(*a, **k)
    for (_, n), ps in K.G.items():
        for q in ps:
            if M: q.x(M)
            q.ld *= ld; z, s = ('Rest', 'Fur') if n == 'Fur' else ('All', 'Bulbs') if n == 'Bulbs' else (zone, q.sheet[3:]); new.setdefault((z, s), []).append(q)
    K.G.clear()


# ---------------------------------------------------------------- light and air
def card(c, w, h, kind, ph, st, cell=None, foot=False):
    """One quad of the effects mesh: Alpspace/HutFire turns it to the eye; uv 'lm' holds the corner's offset from its middle."""
    of = [(-w / 2, 0 if foot else -h / 2), (w / 2, 0 if foot else -h / 2), (w / 2, h if foot else h / 2), (-w / 2, h if foot else h / 2)]; u0, u1 = (0, 1) if cell is None else (cell / 4, cell / 4 + .25)
    cards.append(P3([V(c[0] + a, c[1], c[2] + b) for a, b in of], [[0, 1, 2, 3]], [of], [[(u0, 0), (u1, 0), (u1, 1), (u0, 1)]], [[(kind, ph, st, 1)] * 4], 'HutFire', ang=5))
def flame(x, y, z, s=1.0):
    i = len(cards); card((x, y, z), .024 * s, .058 * s, 0, (i * .37) % 1, .95, i % 4, True); card((x, y, z + .025), .24 * s, .24 * s, .5, .2 + (i * .29) % .7, .34)
def hot(x, y, z):
    for i in range(2): card((x + .012 * (i * 2 - 1), y, z + .03 + .04 * i), .07 + .03 * i, .11, 1.0, (.13 * len(cards)) % 1, .22)
def candle(zone, x, y, z, r, h, seed, dish=True):
    """Wax that has run: a hollow round the wick, an uneven rim, tears down the side."""
    o = seed * 3.1; n = 10
    if dish: put(W.metal(lathe([(r * 1.5, 0), (r * 1.75, .004), (r * 1.9, .011), (r * 1.6, .007), (0, .006)], 11.0), 1.0, seed), zone, T4((x, y, z))); z += .006
    def run(p):
        a = math.atan2(p.y, p.x); q = math.hypot(p.x, p.y)
        if q < r * .5: return p
        t = p.z / h; w = max(0, nz((math.cos(a) * 1.3, math.sin(a) * 1.3, 0), 1.7, o)) * ss(.25, .95, t) * .28 + .05 * nz((math.cos(a), math.sin(a), t * 3), 2, o); return V(p.x * (1 + w), p.y * (1 + w), p.z + (.010 * nz((math.cos(a), math.sin(a), 0), 1.2, o + 4) if t > .9 else 0))
    q = lathe([(r * 1.10, 0), (r, h * .45), (r * 1.0, h * .86), (r * .94, h), (r * .74, h * .985), (r * .55, h - .010), (0, h - .012)], float(n)).fn(run); q = W.glaze(q, (1.02, .93, .74), seed, .30, k=30, ang=75); q.shade(lambda p: tuple(1 + a * ss(h * .45, h, p.z) for a in (.10, -.02, -.12))); put(q, zone, T4((x, y, z)))
    put(to(tube([(0, 0, h - .014), (.0015, 0, h + .008)], .0016, 4.0), 'black', 'window', 1), zone, T4((x, y, z))); flame(x, y, z + h + .003, .8 + r * 6)
def lantern(zone, x, y, z, s, a=0):
    grab(zone, RM.lantern_, 0, 0, 0, s, M=T4((x, y, z)) @ RZ(a)); new[('All', 'Bulbs')].pop(); flame(x, y, z + .104 * s, .95 * s)
def lamp(name, x, y, z, k, col=(1, .62, .28), r=.03): lamps.append(dict(name=name, type='point', position=[round(x, 3), round(z, 3), round(y, 3)], color=list(col), strength=k, radius=r))


# ---------------------------------------------------------------- soft bodies
def inner(q, reg='fur', k=.66):
    """The hide on the sheet is cut out along its edge and dark there: stay in its middle."""
    if reg == 'fur': c = win(reg, .5, .5); q.t = [[tuple(m + (a - m) * k for a, m in zip(p, c)) for p in f] for f in q.t]
    return q
def box(c, h, rx=0, ry=0, rz=0, p=5): return T4(c) @ RZ(rz) @ RY(ry) @ RX(rx) @ Matrix.Diagonal((*h, 1)), p
def egg(c, h, rx=0, ry=0, rz=0): return box(c, h, rx, ry, rz, 2)
def limb(a, b, r0, r1, n=4): return [egg(Vector(a).lerp(Vector(b), i / (n - 1)), (lerp(r0, r1, i / (n - 1)),) * 3) for i in range(n)]
def skin(parts, vox, it, tris, fn=None):
    """Bodies that grow into one another, smoothed, thinned; normals and the depth of the folds come from the fine one."""
    v0, f0 = cubesphere(8); v = []; f = []
    for m, p in parts: n = len(v); v += [m @ (q / sum(abs(c) ** p for c in q) ** (1 / p)) for q in v0]; f += [[i + n for i in q] for q in f0]
    o = mesh_ob('sk', v, f, [[(0, 0)] * 4 for _ in f]); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = it; m.factor = .6; me = evaluated(o); o.modifiers.clear(); o.data = me
    if not me.uv_layers: me.uv_layers.new(name='m')
    if fn:
        for p in me.vertices: p.co = fn(p.co.copy(), p.normal.copy())
        me.update()
    d = thin(o, tris); kill(o); return d
def coat(d, reg, k, T, a=.5, seed=1, deep=1.6, ld=1.0, cut=0):
    """cut: pieces of the coat at most this big, so that all of them show the hair at one size."""
    v, f, uv, N, C = d; P = Part([p.copy() for p in v], f).boxuv()
    if cut:
        for i, u in enumerate(P.uv): c = [sum(p[j] for p in u) / len(u) for j in (0, 1)]; b = [math.floor(q / cut) for q in c]; P.uv[i] = [(p[0] + b[0] * .7, p[1] + b[1] * .7) for p in u]
    q = to(P, reg, 'window', seed, ang=180, ld=ld, k=k); q.n = [n.copy() for n in N]; inner(q, reg)
    q.c = [[tuple(clamp(.5 * t * (1 + clamp(C[i] * deep, -.4, .18))) for t in (T(v[i], N[i]) if callable(T) else T)) + ((a(v[i], N[i]) if callable(a) else a),) for i in g] for g in f]; return q
def saddle(zone, x, y, z, ang, top, drops, long, reg, seed, k=1.0, T=(1, 1, 1), shape=True, fur=0, nu=9, nv=12, lift=.008):
    """Hide or blanket over a bench or an arm: `top` is half its width, drops how far it hangs down on either side; long runs along it."""
    o = rnd(('sd', seed).__repr__()).uniform(0, 40); L0, L1 = top + drops[0], top + drops[1]; r = .022
    def f(u, v):
        s = lerp(-L0, L1, v); e = 1 - .30 * abs(2 * v - 1) ** 2.5 * shape + (.10 * nz((v * 2.4, u > .5, 0), 1.6, o) if shape else 0); X = (u - .5) * long * e; s *= 1 + (.12 * nz((u * 2.1, v > .5, 0), 1.7, o + 7) if shape else .03 * nz((u * 2, 0, 0), 1, o)); sg = 1 if s > 0 else -1; d = abs(s); w = .010 * nz((X * 5, s * 5, 0), 1.0, o + 3)
        if d < top - r: q = (d, 0)
        elif d < top - r + r * 1.571: t = (d - top + r) / r; q = (top - r + r * math.sin(t), -r + r * math.cos(t))
        else: h = d - (top - r + r * 1.571); q = (top + .010 * math.sin(X * 17 + o + sg) * min(1, h / .10), -r - h)
        return V(X, sg * (q[0] + lift * (d > top - r)), q[1] + lift + max(-.003, w) * (d < top))
    P = WR.grid(f, [i / nu for i in range(nu + 1)], [j / nv for j in range(nv + 1)]); a, b, c = [Vector(P.v[i]) for i in P.f[len(P.f) // 2][:3]]
    if (b - a).cross(c - a).z < 0: WR.turn_over(P)
    M = T4((x, y, z)) @ RZ(ang); q = to(P.copy() if hasattr(P, 'copy') else P, reg, 'window', seed, ang=100, k=k).tint(*T); inner(q, reg); q.shade(lambda p: 1 + 1.6 * nz(p, 5, o) * .12)
    nr = [Vector() for _ in P.v]
    for g in P.f:
        n = (Vector(P.v[g[1]]) - Vector(P.v[g[0]])).cross(Vector(P.v[g[2]]) - Vector(P.v[g[0]]))
        for i in g: nr[i] += n
    for l in range(fur):      # locks that stand off, cut out
        s = P3([Vector(p) + n.normalized() * (.010 + .010 * l) for p, n in zip(P.v, nr)], [list(g) for g in P.f], [list(u) for u in P.uv], sheet='HutSoft', ang=180, ld=.4, n=[n.normalized() for n in nr]); s.t = [[win('fur', clamp(.5 + (.96 - .06 * l) * ((g % (nv + 1)) / nv - .5)), clamp(.5 + (.96 - .06 * l) * ((g // (nv + 1)) / nu - .5))) for g in h] for h in P.f]; s.c = [[(.5 * T[0] * 1.08, .5 * T[1] * 1.08, .5 * T[2] * 1.08, .5)] * len(g) for g in P.f]; new.setdefault(('Rest', 'Fur'), []).append(s.x(M))
    back = WR.turn_over(P3([Vector(p) - n.normalized() * .004 for p, n in zip(P.v, nr)], [list(g) for g in P.f], [list(u) for u in P.uv])); keep = [i for i, g in enumerate(back.f) if P.ij[i][1] in (0, 1, nv - 1, nv - 2)]; back.f = [back.f[i] for i in keep]; back.uv = [back.uv[i] for i in keep]; back = Part([back.v[i] for i in sorted({i for g in back.f for i in g})], [[sorted({i for g in back.f for i in g}).index(i) for i in g] for g in back.f], back.uv)
    put(q, zone, M); put(to(back, reg if reg != 'fur' else 'tweed', 'window', (seed, 'b'), ang=100, k=k, ld=.4).tint(*[t * .8 for t in T]), zone, M)
def rug(zone, x, y, l, w, a, seed, field='nordic', edge='felt_red', T=(1, 1, 1), fringe=True):
    """Woven rug, l along x: the pattern repeats in mirrored pieces, a border round it, wool at the short ends."""
    M = T4((x, y, 0)) @ RZ(a); z = .0135; e = .085; q = P3(sheet='HutSoft', ang=30, ld=.5); ax, ay = l / 2 - e, w / 2 - e; nx, ny = max(1, round(2 * ax / .62)), max(1, round(2 * ay / .62)); o = rnd(seed).uniform(0, 30)
    def quad(p, t, uv, c=(.5, .5, .5, .3)): n = len(q.v); q.v += [V(a_, b_, z + .0025 * nz((a_ * 2, b_ * 2, 0), 1, o)) for a_, b_ in p]; q.f.append([n, n + 1, n + 2, n + 3]); q.t.append(t); q.uv.append(uv); q.c.append([c] * 4)
    for i in range(nx):
        for j in range(ny):
            x0, x1, y0, y1 = [-ax + 2 * ax * k / nx for k in (i, i + 1)] + [-ay + 2 * ay * k / ny for k in (j, j + 1)]; u = (0, 1) if i % 2 == 0 else (1, 0); v = (0, .5) if ny == 1 else ((0, 1) if j % 2 == 0 else (1, 0)); p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; quad(p, [win(field, u[0], v[0]), win(field, u[1], v[0]), win(field, u[1], v[1]), win(field, u[0], v[1])], p, tuple(.5 * t for t in T) + (.3,))
    for (x0, y0, x1, y1) in ((-l / 2, -w / 2, l / 2, -ay), (-l / 2, ay, l / 2, w / 2), (-l / 2, -ay, -ax, ay), (ax, -ay, l / 2, ay)):
        n = max(1, round(max(x1 - x0, y1 - y0) / .9)); hx = x1 - x0 > y1 - y0
        for k in range(n):
            a0, a1 = k / n, (k + 1) / n; p = [(lerp(x0, x1, a0), y0), (lerp(x0, x1, a1), y0), (lerp(x0, x1, a1), y1), (lerp(x0, x1, a0), y1)] if hx else [(x0, lerp(y0, y1, a0)), (x1, lerp(y0, y1, a0)), (x1, lerp(y0, y1, a1)), (x0, lerp(y0, y1, a1))]; r = [(0, 0), (.9, 0), (.9, .09), (0, .09)] if hx else [(0, 0), (0, .09), (.9, .09), (.9, 0)]; quad(p, [win(edge, .03 + c / .95, .1 + .2 * k + d / .95) if k < 4 else win(edge, .03 + c / .95, .05 + d / .95) for c, d in r], p, (.44, .44, .44, .3))
    put(q, zone, M); R = [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)]; s = Part()
    for (a0, b0), (a1, b1) in zip(R, R[1:] + R[:1]):
        n = len(s.v); d = math.hypot(a1 - a0, b1 - b0); s.v += [V(a0, b0, 0), V(a1, b1, 0), V(a1, b1, z), V(a0, b0, z)]; s.f.append([n, n + 1, n + 2, n + 3]); s.uv.append([(n, 0), (n + d, 0), (n + d, z), (n, z)])
    put(to(s, edge, 'window', 2, ang=30, ld=.3).tint(.7), zone, M)
    if fringe:
        F = Part(); R = rnd(('rf', seed).__repr__()); n = round(w / .036)
        for sg in (-1, 1):
            for i in range(n): b = (i + .5) / n * w - w / 2; k = len(F.v); d = R.uniform(-.014, .014); h = R.uniform(.055, .08); F.v += [V(sg * (l / 2 - .004), b - sg * .010, .009), V(sg * (l / 2 + h), b - sg * .006 + d, .005), V(sg * (l / 2 + h), b + sg * .006 + d, .005), V(sg * (l / 2 - .004), b + sg * .010, .009)]; F.f.append([k, k + 1, k + 2, k + 3]); F.uv.append([(0, b), (h, b), (h, b + .02), (0, b + .02)])
        put(to(F, 'knit', 'window', seed, ang=30, ld=.3).tint(1.0, .95, .85), zone, M)


# ---------------------------------------------------------------- the reading corner
CHAIR = (-6.70, -5.42, 78)
def armchair():
    """An old club chair in cognac leather: body, seat and back cushion, turned feet; a knitted throw over one arm. Looks along -y before it is turned."""
    x, y, a = CHAIR; M = T4((x, y, 0)) @ RZ(a); o = 3.3; hide = lambda p, n: (lambda k: (.46 * k, .205 * k, .088 * k))(1 + .5 * nz(p, 3.1, o) + (.45 if n.z > .6 else 0) * (.5 + nz(p, 6, o)) + .20 * ss(.3, 1, n.z))
    crease = lambda amp: (lambda p, n: p + n * (amp * (nz(p, 6, o) + .5 * nz(p, 15, o)) - .5 * amp * abs(nz((p.x * 1.2, p.y * 1.2, p.z), 9, o + 5))))
    body = [box((0, .02, .235), (.355, .345, .095), p=7)] + [box((s * .345, -.03, .36), (.075, .355, .20), 0, s * 3, p=6) for s in (-1, 1)] + [box((s * .365, -.035, .555), (.098, .37, .068), p=3) for s in (-1, 1)] + [box((0, .335, .60), (.355, .085, .40), -9, p=5)] + [box((0, .40, .98), (.34, .075, .065), p=3)] + [box((s * .345, .215, .74), (.052, .15, .20), -9, 0, s * 8, p=4) for s in (-1, 1)]
    put(coat(skin(body, .016, 5, 800, crease(.004)), 'enamel', 7, hide, .22, 1), 'Nook', M)
    puff = lambda p, n: p + n * (.004 * nz(p, 7, o + 2)); put(coat(skin([box((0, -.075, .405), (.262, .315, .080), p=4)], .014, 4, 170, puff), 'enamel', 7, hide, .27, 2), 'Nook', M)
    def tuft(p, n): return p + V(0, 1, 0) * (.030 * sum(math.exp(-(((p.x - a) / .035) ** 2 + ((p.z - b) / .035) ** 2)) for a, b in ((-.12, .76), (.12, .76), (0, .66), (-.12, .56), (.12, .56)))) * (n.y < 0) + n * (.003 * nz(p, 7, o))
    put(coat(skin([box((0, .205, .67), (.262, .075, .215), -9, p=4)], .013, 3, 240, tuft), 'enamel', 7, hide, .24, 3), 'Nook', M)
    for sx in (-1, 1):
        for sy in (-1, 1): put(W.wood(lathe([(.016, 0), (.020, .008), (.017, .03), (.026, .07), (.034, .105), (.034, .15)], 9.0), .55, 1, .5), 'Nook', M @ T4((sx * .30, .02 + sy * .29, 0)))
    saddle('Nook', *(M @ V(-.365, -.05, .632)), a + 90, .102, (.16, .25), .40, 'knit', 'th', k=1.5, shape=False, T=(1.02, .98, .90))
def pillow(zone, src, c, tol, M, T=(1, 1, 1)): clone(zone, src, lambda p: all(abs(p[i] - c[i]) < tol[i] for i in range(3)), M, T)
OLD = {}
def clone(zone, src, test, M, T=(1, 1, 1)):
    """A second one of something that is already there, normals and all."""
    o = OLD[src]; me = o.data; tx, lm = me.uv_layers['tex'].data, me.uv_layers['lm'].data; col = me.color_attributes['tint'].data; cn = me.corner_normals; hit = 0
    for p in WR.pieces(me):
        v = [me.vertices[i].co for i in p]; c = [(min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3)]
        if not test(c): continue
        hit += 1; at = {}; q = P3(sheet='Hut' + src.split('_')[1], ang=60); S = set(p); q.n = []; A = L = 0; corner = me.color_attributes['tint'].domain == 'CORNER'
        for f in me.polygons:
            if f.vertices[0] not in S: continue
            g = []
            for i in f.loop_indices:
                w = me.loops[i].vertex_index; k = (w, tuple(round(c, 1) for c in cn[i].vector))
                if k not in at: at[k] = len(q.v); q.v.append(me.vertices[w].co.copy()); q.n.append(cn[i].vector.copy())
                g.append(at[k])
            u = [Vector(lm[i].uv) for i in f.loop_indices]; q.f.append(g); q.t.append([tuple(tx[i].uv) for i in f.loop_indices]); q.uv.append([tuple(a) for a in u]); q.c.append([tuple(c * t for c, t in zip(col[i if corner else me.loops[i].vertex_index].color[:3], T)) + (col[i if corner else me.loops[i].vertex_index].color[3],) for i in f.loop_indices]); A += f.area; L += abs(sum(u[i - 1].x * u[i].y - u[i].x * u[i - 1].y for i in range(len(u)))) / 2
        k = math.sqrt(A / max(L, 1e-9)); q.uv = [[(a * k, b * k) for a, b in u] for u in q.uv]; put(q, zone, M)
    assert hit, (src, 'nothing there')
def tome(zone, M, h, d, w, T, s, gold=True):
    """A book standing on its foot, spine to +x: rounded back with raised bands, boards, the paper a little lower."""
    c = [(-d, -w / 2), (-.004, -w / 2), (.002, -w * .30), (.0045, 0), (.002, w * .30), (-.004, w / 2), (-d, w / 2)]; P = Part([V(a, b, z) for z in (0, h) for a, b in c]); n = len(c)
    for i in range(n - 1): P.f.append([i, i + 1, i + 1 + n, i + n]); l = sum(math.dist(c[k], c[k + 1]) for k in range(i)); m = l + math.dist(c[i], c[i + 1]); P.uv.append([(l, 0), (m, 0), (m, h), (l, h)])
    P.f.append(list(range(n, 2 * n))); P.uv.append([(1 + a, b) for a, b in c]); q = W.glaze(P, T, s, .22, k=9, ang=50, ld=.8); q.c[-1] = [(.5 * .92, .5 * .86, .5 * .70, .1)] * n
    k = len(q.v)
    if gold:
        for z in (h * .20, h * .80): b = len(q.v); q.v += [V(.0052 + (.0 if i else -.004), e * w * .36, z + g) for i, e in ((0, -1), (1, 0), (0, 1)) for g in (-.003, .003)]; q.f += [[b, b + 2, b + 3, b + 1], [b + 2, b + 4, b + 5, b + 3]]; q.uv += [[(2, 0), (2.01, 0), (2.01, .006), (2, .006)], [(2.01, 0), (2.02, 0), (2.02, .006), (2.01, .006)]]; q.t += [[win('enamel', .5, .5)] * 4] * 2; q.c += [[(.46, .33, .12, .6)] * 4] * 2
    put(q, zone, M)
SPINES = ((.42, .10, .08), (.10, .16, .30), (.70, .60, .42), (.12, .24, .17), (.24, .13, .08), (.62, .40, .12), (.30, .08, .16), (.18, .30, .34))
def bookcase():
    """Low shelf of planed boards under the window sill, read-out books in it."""
    x0, x1, y0, y1, H = -7.600, -7.355, -5.62, -4.12, .735; R = rnd('bookcase'); b = lambda p, w, h, s, **k: put(hewn(p, w, h, 'plank', ('bc', s), wane=(.003, .008), wob=.001, seg=3, tint=.70, **k), 'Nook'); xm = (x0 + x1) / 2; D = x1 - x0
    for y in (y0 + .014, y1 - .014): b([(xm, y, 0), (xm, y, H - .03)], .028, D, y, up=(1, 0, 0), caps=(False, False))
    b([(xm + .008, y0 - .03, H - .015), (xm + .008, y1 + .03, H - .015)], D + .035, .030, 't'); b([(xm, y0 + .028, .375), (xm, y1 - .028, .375)], D - .01, .024, 'm', caps=(False, False)); b([(xm, y0 + .028, .060), (xm, y1 - .028, .060)], D - .01, .024, 'f', caps=(False, False)); b([(x1 - .02, y0 + .028, .024), (x1 - .02, y1 - .028, .024)], .016, .048, 'p', caps=(False, False))
    q = Part([V(x0 + .012, y0 + .02, .06), V(x0 + .012, y1 - .02, .06), V(x0 + .012, y1 - .02, H - .02), V(x0 + .012, y0 + .02, H - .02)], [[0, 1, 2, 3]], [[(0, 0), (1.46, 0), (1.46, .65), (0, .65)]]); put(to(q, 'plank', 'strip', 5, ld=.6).tint(.42), 'Nook')
    n = 0
    for z, runs in ((.072, ((y0 + .04, 12, 1), (y0 + .86, 9, 0))), (.387, ((y0 + .04, 8, 1), (y0 + .66, 11, 1)))):
        for y, cnt, lean in runs:
            for i in range(cnt):
                h, d, w = R.uniform(.19, .262), R.uniform(.135, .175), R.uniform(.020, .046); T = SPINES[int(R.random() ** 1.0 * len(SPINES))]; k = R.uniform(.85, 1.15); last = lean and i == cnt - 1; tip = 14 if last else R.uniform(-.6, .6); y += w / 2 + .0015 + (h * .5 * math.sin(math.radians(tip)) * 0 if last else 0)
                tome('Nook', T4((x1 - .035 + R.uniform(-.014, .012), y + (.004 if last else 0), z)) @ RX(tip), h, d, w, tuple(c * k for c in T), (n, 'b'), n % 2 == 0); y += w / 2; n += 1
    for i, (w, h, a, T) in enumerate(((.17, .034, 8, SPINES[1]), (.155, .028, -14, SPINES[5]), (.15, .024, 20, SPINES[0]))): tome('Nook', T4((x1 - .10, y0 + 1.30, .387 + sum((.034, .028, .024)[:i]) + h / 2)) @ RZ(a) @ T4((w / 2 - .02, -.11, 0)) @ RX(-90), .22, w, h, T, (i, 'l'))
    candle('Nook', -7.44, -5.36, H, .036, .15, 1); candle('Nook', -7.50, -5.22, H, .031, .095, 2); candle('Nook', -7.40, -5.19, H, .028, .060, 3); lamp('CosyShelf', -7.42, -5.26, H + .20, .035)
    grab('Nook', HM.sprig, -7.475, -4.32, H, .062, .10, 'cosy'); lantern('Nook', -7.47, -4.72, H, .92, 12); lamp('CosyLantern', -7.47, -4.72, H + .13, .02)
def readlamp():
    """Turned stand with a shade of oiled paper that glows."""
    x, y = -7.17, -6.10; M = T4((x, y, 0)); put(W.wood(lathe([(.150, 0), (.155, .012), (.146, .026), (.085, .038), (.040, .052), (.022, .075), (.018, .16), (.026, .20), (.018, .24), (.015, .60), (.024, .68), (.030, .73), (.022, .78), (.014, .84), (.013, 1.20), (.022, 1.26), (.012, 1.30), (.010, 1.40), (.006, 1.42), (.006, 1.640), (.012, 1.648), (0, 1.656)], 12.0), .62, 4, .55), 'Nook', M)
    for z, r in ((1.345, .205), (1.645, .112)): put(W.metal(tube([(r * math.cos(t), r * math.sin(t), z) for t in [2 * math.pi * i / 20 for i in range(20)]], .005, 4.0, closed=True), .55, 1), 'Nook', M)
    for k in range(3): t = 2 * math.pi * k / 3; put(W.metal(tube([(.004 * math.cos(t), .004 * math.sin(t), 1.638), (.112 * math.cos(t), .112 * math.sin(t), 1.645)], .003, 4.0), .55, 1), 'Nook', M)      # the shade hangs on three spokes
    for flip in (0, 1):
        P = WR.grid(lambda u, v: ((lerp(.204, .112, v) - .003 * flip) * (1 + .012 * math.cos(20 * math.pi * u)) * math.cos(2 * math.pi * u), (lerp(.204, .112, v) - .003 * flip) * (1 + .012 * math.cos(20 * math.pi * u)) * math.sin(2 * math.pi * u), lerp(1.346, 1.645, v)), [i / 20 for i in range(21)], [0, .3, .6, 1], True); a, b, c = [Vector(P.v[i]) for i in P.f[0][:3]]; out = (b - a).cross(c - a).dot(Vector((a.x, a.y, 0))) > 0
        if out == bool(flip): WR.turn_over(P)
        q = W.glaze(P, (.60, .36, .15) if not flip else (.95, .66, .34), 1, .1, k=30, ang=80); q.shade(lambda p: 1.15 - .55 * abs((p.z - 1.46) / .17) ** 1.5 * (.6 if p.z < 1.46 else 1)); new.setdefault(('All', 'Bulbs'), []).append(q.x(M.copy()))
    card((x, y, 1.48), .95, .95, .5, .4, .20); lamp('CosyReading', x, y, 1.40, .30, (1, .70, .40), .07)
def sidetable():
    """A slice of a trunk on three legs; what one reads and drinks on it."""
    x, y = -6.52, -6.20; H = .50; q = roundlog((x, y, H - .055), (x, y, H), .185, 'bark', 'st', 16, 9, up=(0, 1, 0), caps=(True, True), taper=1.0, wob=.05); put(q, 'Nook') if q.sheet != 'HutTimber' else new.setdefault(('Rest', 'Timber'), []).append(q)
    for i in range(3): a = math.radians(40 + 120 * i); put(W.wood(tube([(x + .085 * math.cos(a), y + .085 * math.sin(a), H - .05), (x + .15 * math.cos(a), y + .15 * math.sin(a), 0)], lambda t: .017 - .004 * t, 7.0), .8, i, .4), 'Nook')
    for q in W.mug((.62, .10, .09), True, inner=(.98, .96, .92)): put(q, 'Nook', T4((x + .085, y - .04, H)) @ RZ(-70))
    steam.append((x + .085, y - .04, H + .07)); tome('Nook', T4((x - .05, y + .02, H + .011)) @ RZ(28) @ T4((.075, -.10, 0)) @ RX(-90), .20, .14, .022, SPINES[3], 'on'); W_ = (.98, .94, .84)
    # an open one on top, its leaves arched
    def leaf(u, v, s=1): t = u; return V(s * .125 * t, (v - .5) * .185, .010 + .020 * math.sin(math.pi * min(1, t * 1.15)) * (1 - .35 * t))
    for s in (-1, 1):
        P = sheet(lambda u, v, s=s: leaf(u, v, s), 5, 1, flip=s < 0); q = W.glaze(P, W_, 3, .05, k=30, ang=80); put(q, 'Nook', T4((x - .055, y + .025, H + .022)) @ RZ(118))
    q = Part([V(a, b, .0) for a, b in ((-.13, -.097), (.13, -.097), (.13, .097), (-.13, .097))] + [V(a, b, .009) for a, b in ((-.13, -.097), (.13, -.097), (.13, .097), (-.13, .097))], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], [[(0, 0), (.26, 0), (.26, .19), (0, .19)]] + [[(1 + i, 0), (1.2 + i, 0), (1.2 + i, .009), (1 + i, .009)] for i in range(4)]); put(W.glaze(q, SPINES[0], 3, .25, k=9, ang=30), 'Nook', T4((x - .055, y + .025, H + .022)) @ RZ(118))


# ---------------------------------------------------------------- the dog
DOG = (-1.980, -10.645, 40)      # middle of its floor print, the way its nose points: here all of it lies on the hide (its cut-out shape measured), face half to the spawn
DOGTRIS = 6000
def dogframe(): return T4((DOG[0], DOG[1], .054)) @ RZ(DOG[2]) @ Matrix.Diagonal((hub_pet.K, -hub_pet.K, hub_pet.K, 1)) @ T4((.02, -.10, 0))
def dog():
    """A Saint Bernard asleep, chin on its paws; kept in output/cosy/dog as long as tools/hub_pet.py stays the same."""
    src = open(hub_pet.__file__, 'rb').read(); at = os.path.join(ROOT, 'output', 'cosy', 'dog', hashlib.md5(src).hexdigest()[:10] + '.npz')
    if not os.path.exists(at): q = hub_pet.build(DOGTRIS, os.path.join(HUB, 'Textures', 'HutPet.png')); os.makedirs(os.path.dirname(at), exist_ok=True); np.savez(at, *q)
    z = np.load(at); v, g, uv, lm, c, n = [z[f'arr_{i}'] for i in range(6)]; t = lambda a: [[tuple(float(x) for x in p) for p in f] for f in a]
    q = P3([V(*map(float, p)) for p in v], [[int(i) for i in f] for f in g], t(lm), t(uv), t(c), sheet='HutPet', ang=180, n=[V(*map(float, p)) for p in n]); new.setdefault(('Corner', 'Pet'), []).append(q.x(dogframe()))


def farpet(pet):
    """The copy of the dog for whoever is far away."""
    far = pet.copy(); far.data = pet.data.copy(); bpy.context.scene.collection.objects.link(far); far.name = 'HutFineCorner_Pet_Far'; m = far.modifiers.new('d', 'DECIMATE'); m.ratio = .30; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(far.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); far.modifiers.clear(); far.data = me; return far
def dogplace(pet):
    """Where it lies, for the graphs and the shader (cosy.json)."""
    D = T4((DOG[0], DOG[1], .052)) @ RZ(DOG[2]); E = dogframe(); u = lambda p: [round(p[0], 3), round(p[2], 3), round(p[1], 3)]; f = D.to_3x3() @ V(1, 0, 0)
    v = [q.co for q in pet.data.vertices]; I_ = D.inverted(); v = [I_ @ q for q in v]; lo, hi = [V(*[g(q[k] for q in v) for k in range(3)]) for g in (min, max)]
    return dict(at=u(D @ V((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)), yaw=-DOG[2], size=u(hi - lo), head=u(E @ V(*hub_pet.HC)), tail=u(E @ V(*hub_pet.TAIL[8])), neck=u(E @ V(*hub_pet.NECK)), skull=u(E @ V(*hub_pet.SKULL)), look=round(90 - math.degrees(math.atan2(f.y, f.x)), 1))


# ---------------------------------------------------------------- by the fire
def fireside():
    # basket of split logs on the apron
    x, y = -3.36, -10.44; g = GROUND(x, y) + .002; grab('Corner', RM.basket, 0, 0, 0, .20, .20, 'cosy', ld=.22, M=T4((x, y, g)) @ Matrix.Diagonal((1, 1, 1.95, 1))); R = rnd('logs')
    for i, (a, b, r, h, tx, ty) in enumerate(((.0, .02, .050, .47, 3, 4), (.095, .03, .042, .43, 13, -3), (-.09, .05, .044, .45, -12, 6), (.03, -.095, .043, .41, 4, 14), (-.075, -.07, .038, .39, -10, 12), (.05, .115, .040, .42, 6, -14))):
        q = roundlog((0, 0, 0), (0, 0, h), r, 'bark', ('cl', i), 8, 9, up=(0, 1, 0), caps=(False, True), wob=.06, taper=.96); q.x(T4((x + a * .8, y + b * .8, g + .03)) @ RY(tx) @ RX(-ty)); new.setdefault(('Rest', 'Timber'), []).append(q)
    # iron ring round the hood with what has to dry
    cx, cy, r, z = -4.1, -9.1, HOOD[0] + .035, HOOD[1] - .035; put(W.metal(tube([(cx + r * math.cos(t), cy + r * math.sin(t), z) for t in [2 * math.pi * i / 32 for i in range(32)]], .006, 4.0, closed=True), .8, 1, 'iron', .8), 'Corner')
    for i in range(6): t = math.radians(60 * i + 12); put(W.metal(tube([(cx + (r - .06) * math.cos(t), cy + (r - .06) * math.sin(t), z + .045), (cx + r * math.cos(t), cy + r * math.sin(t), z)], .005, 4.0), .8, 1, 'iron', .8), 'Corner')
    def hang(deg, what, T, drop):
        a = math.radians(deg); p = V(cx + r * math.cos(a), cy + r * math.sin(a), z); M = T4(p) @ RZ(deg - 90)
        put(W.metal(tube([V(.006 * math.cos(q), 0, .006 * math.sin(q)) + V(0, 0, .002) for q in [math.radians(d) for d in (-30, 60, 150, 230)]] + [V(0, 0, -drop * .6), V(0, 0, -drop)], .0018, 4.0, up=(0, 1, 0)), .9, 1), 'Corner', M)
        if what == 'mitten': clone('Corner', 'HutFineNook_Soft', lambda c: abs(c[0] + 2.805) < .075 and abs(c[1] + 2.02) < .05 and 1.1 < c[2] < 1.4, M @ T4((0, 0, -drop)) @ T4((2.785, 2.02, -1.388)), T)
        else:
            leg = W.path([(0, 0, 0), (.002, 0, -.10), (0, 0, -.185), (.022, 0, -.245), (.085, 0, -.272), (.135, 0, -.275)], 11); P = sweep(leg, lambda i, t: [((.037 + .006 * math.exp(-((t - .56) / .10) ** 2) - .003 * ss(.6, .8, t) - .018 * ss(.90, 1, t)) * math.cos(q), (.012 + .005 * math.sin(math.pi * t) - .006 * ss(.86, 1, t)) * math.sin(q)) for q in [2 * math.pi * j / 8 for j in range(8)]], up=(0, 1, 0)); q = to(P, 'knit', 'window', deg, ang=100, k=.5); zz = lambda p: p.z
            q.c = [[tuple(.5 * c for c in (T if zz(q.v[i]) < -.03 and not (-.10 < zz(q.v[i]) < -.055) and q.v[i].x < .10 else (1.05, 1, .92))) + (.5,) for i in f] for f in q.f]; put(q, 'Corner', M @ T4((0, 0, -drop)))
    hang(-68, 'mitten', (1.0, 1.0, 1.0), .040); hang(-60, 'mitten', (1.0, 1.0, 1.0), .055); hang(-38, 'sock', (.75, .16, .13), .035); hang(-28, 'sock', (.75, .16, .13), .050); hang(4, 'sock', (.62, .50, .20), .045); hang(12, 'sock', (.62, .50, .20), .035); 
    for i, (x, y, r, h) in enumerate(((-3.02, -8.36, .040, .17), (-2.93, -8.52, .034, .11), (-3.10, -8.50, .031, .07))): candle('Corner', x, y, GROUND(x, y) + .001, r, h, 11 + i)
    lantern('Corner', -2.96, -8.02, GROUND(-2.96, -8.02) + .001, 1.35, 25); lamp('CosyHearth', -2.98, -8.40, .30, .05)
    for i, (y, r, h) in enumerate(((-10.52, .032, .13), (-10.64, .029, .08))): candle('Corner', -7.66, y, SILL, r, h, 21 + i)
    lamp('CosySill', -7.62, -10.57, SILL + .16, .025)


# ---------------------------------------------------------------- cloth and green at the windows
def curtain(zone, x0, x1, side, seed):
    """Hangs on rings from the rod, gathered by a band to the side it belongs to, ends above the sill."""
    top, low, tie, y = 2.505, .90, 1.32, -1.685; o = seed * 2.7; n = 7
    def f(u, v):
        z = lerp(top, low, v); e = ss(0, 1, 1 - abs(z - tie) / (top - tie) if z > tie else 1 - .55 * (tie - z) / (tie - low)) if True else 0; w = lerp(1, .42, e ** 1.6); a = u if side < 0 else 1 - u; X = lerp(x0, x1, a * w if side < 0 else 1 - a * w); amp = lerp(.030, .017, e); return V(X, y + amp * math.sin(2 * math.pi * n * u + .5 * math.sin(3 * v + o)) + .012 * nz((u * 3, v * 3, o), 1.0) - .012 * e, z)
    P = WR.facing(WR.grid(f, [i / 24 for i in range(25)], [0, .25, .46, .60, .68, .78, 1]), lambda m: (m.x, 0, m.z)); q = to(P, 'curtain', 'window', seed, ang=100, k=1.0).tint(.92, .80, .74); q.shade(lambda p: 1 + 9 * (y - p.y) * .9); put(q, zone)
    xt = (lerp(x0, x1, .21) if side < 0 else lerp(x1, x0, .21)); put(to(sweep([V(xt + .125 * math.cos(t), y - .008 + .036 * math.sin(t), tie + .02 * math.cos(t) * side) for t in [2 * math.pi * i / 14 for i in range(14)]], [(-.004, -.022), (.004, -.022), (.004, .022), (-.004, .022)], up=(0, 0, 1), closed=True), 'nordic', 'window', seed, ang=50, k=.6), zone)
def rod(zone, x0, x1):
    y, z = -1.685, 2.530; put(W.wood(tube([(x0, y, z), ((x0 + x1) / 2, y, z + .002), (x1, y, z)], .014, 8.0), .60, 1, .5), zone)
    for x, s in ((x0, -1), (x1, 1)): put(W.wood(lathe([(.014, 0), (.024, .006), (.030, .026), (.022, .046), (0, .054)], 9.0), .60, 2, .5), zone, T4((x, y, z)) @ RY(90 * s)); put(W.metal(tube([(x - s * .10, y, z - .012), (x - s * .10, y + .06, z - .012), (x - s * .10, -1.56, z + .02)], .007, 5.0), .8, 1, 'iron', .8), zone)
def garland(zone, pts, sag, seed, n=22, l=.15, berry=3):
    """Fir twigs bound round a cord, red berries in it; hangs through between its points."""
    R = rnd(('g', seed).__repr__()); line = []
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); m = max(4, round((b - a).length / .16)); line += [a.lerp(b, i / m) - V(0, 0, sag * 4 * (i / m) * (1 - i / m)) for i in range(m)]
    line.append(Vector(pts[-1])); K.G.clear(); L = 0; o = seed * 5.1; r = .30 * l; side = abs((line[1] - line[0]).normalized().y) > .7
    P = sweep(line, lambda i, t: [(r * (1 + .30 * nz((i * .9, j * 1.7, 0), 1, o)) * c, r * .9 * (1 + .30 * nz((i * .9, j * 1.7, 5), 1, o)) * d) for j, (c, d) in enumerate(circ(1, 5))], caps=(True, True)); q = to(P, 'fur', 'window', seed, ang=180, k=.35, ld=.5).tint(.13, .25, .10); inner(q); q.shade(lambda p: 1 + .5 * nz(p, 9, o)); put(q, zone)
    for a, b in zip(line, line[1:]):
        d = b - a; L += d.length; e = d.normalized()
        for k in range(max(1, round(d.length * n))):
            p = a + d * R.random(); t = R.uniform(0, 2 * math.pi); s = (V(-1, 0, 0) if side else V(0, -1, 0)) * abs(math.cos(t)) + V(0, 0, 1) * math.sin(t); g = R.uniform(.75, 1.3); RM.twig(p + s * r * .4, e * R.choice((1, 1, -1)) * .75 + s * .85, l * R.uniform(.75, 1.15), (seed, k, round(p.x * 100)), w=.95, T=(.27 * g, .50 * g, .22 * g), n=2)
    for _, ps in list(K.G.items()): new.setdefault(('Rest', 'Fur'), []).extend(ps)
    K.G.clear(); v0 = [V(*p).normalized() for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; f0 = [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]
    for i in range(round(L * berry)):
        a = R.choice(line); f = V(0, -1, 0) if abs((pts[1][1] - pts[0][1])) < .5 else V(-1, 0, 0)
        for j in range(2): c = a + f * R.uniform(.045, .065) + V(R.uniform(-.03, .03), R.uniform(-.02, .02), R.uniform(-.035, .02)); P = Part([c + p * .0125 for p in v0], [list(g) for g in f0], [[(0, 0), (.01, 0), (0, .01)]] * 8); q = W.glaze(P, (.78, .07, .06), 1, .8, ang=180, ld=.4); q.n = [p.copy() for p in v0]; put(q, zone)
def windows():
    for z, a, b, cs in (('Nook', -5.93, -1.90, ((-5.86, -5.36, -1, 1), (-2.42, -1.96, 1, 2))), ('Right', 1.90, 5.93, ((5.36, 5.86, 1, 3), (1.96, 2.42, -1, 4)))):
        rod(z, a, b); [curtain(z, *c) for c in cs]
        for x0, x1, _, _ in cs:
            for i in range(4): put(W.metal(tube([V(lerp(x0, x1, (i + .5) / 4), -1.685 + .021 * math.cos(t), 2.524 + .021 * math.sin(t)) for t in [2 * math.pi * j / 6 for j in range(6)]], .0024, 3.0, closed=True, up=(1, 0, 0)), 1.0, 1), z)
    for i, (a, b, m) in enumerate(((-5.95, -1.72, 4), (-1.72, 1.72, 3), (1.72, 5.95, 4))): garland('Nook', [(lerp(a, b, k / m), -1.625, 2.80) for k in range(m + 1)], .11, i, berry=4)
    garland('Bar', [(4.235, lerp(-12.95, -8.42, k / 5), .905) for k in range(6)], .075, 9, n=20, l=.11, berry=5)
    for zone, x, y, s, a in (('Nook', -2.02, -1.86, 1.75, 8), ('Nook', -2.25, -1.98, 1.25, -20), ('Right', 1.96, -1.88, 1.6, 15)): lantern(zone, x, y, .004, s, a)
    lamp('CosyDoorL', -2.10, -2.0, .22, .05); lamp('CosyDoorR', 1.95, -2.0, .20, .035)


def seats():
    saddle('Right', 3.28, -5.20, .452, 0, .165, (.11, .15), .86, 'fur', 'sk1', k=1.25, fur=2, lift=.018, T=(.98, .95, .90)); saddle('Right', 4.05, -6.60, .452, 180, .165, (.12, .16), .92, 'fur', 'sk2', k=1.25, fur=2, lift=.018, T=(.74, .60, .47))
    rug('Rest', 4.10, -5.90, 3.95, 2.20, 0, 'long', 'tweed', 'felt_red', (.78, .70, .60)); rug('Rest', 2.80, -10.65, 3.30, .86, 90, 'bar'); rug('Rest', -6.33, -5.52, 2.05, 1.22, -4, 'read', 'plaid', 'felt', (1.0, .86, .72))
    clone('Nook', 'HutFineCorner_Soft', lambda c: abs(c[0] + 7.00) < .04 and abs(c[1] + 10.09) < .04 and abs(c[2] - .60) < .05, T4((-6.66, -5.33, .615)) @ RZ(-10) @ T4((7.00, 10.09, -.60)))


# ---------------------------------------------------------------- put together
def main():
    global GROUND, HOOD, SILL
    bpy.ops.wm.read_factory_settings(use_empty=True); fine = read(os.path.join(BASE, 'HutFine.fbx')); shared = read(os.path.join(BASE, 'HutShared.fbx')); room = read(os.path.join(BASE, 'HutRoom.fbx')); corner = read(os.path.join(BASE, 'HutCorner.fbx')); OLD.update(fine); OLD.update(shared)
    Vt, F = [], []
    for o in list(room.values()) + list(corner.values()): b = len(Vt); Vt += [v.co.copy() for v in o.data.vertices]; F += [tuple(i + b for i in q.vertices) for q in o.data.polygons]
    T = BVHTree.FromPolygons(Vt, F); GROUND = lambda x, y, z=.6: T.ray_cast(V(x, y, z), V(0, 0, -1))[0].z; SILL = T.ray_cast(V(-7.66, -10.6, 1.6), V(0, 0, -1))[0].z
    rim = [v for v in Vt if abs(math.hypot(v.x + 4.1, v.y + 9.1) - .95) < .25 and 1.7 < v.z < 2.3]; lo = min(v.z for v in rim); HOOD = (max(math.hypot(v.x + 4.1, v.y + 9.1) for v in rim if v.z < lo + .06), lo); print('[cosy] hood', HOOD, 'sill', SILL)
    n = lambda: {k: sum(len(g) - 2 for q in ps for g in q.f) for k, ps in new.items()}
    for f in (armchair, bookcase, readlamp, sidetable, dog, fireside, windows, seats): o = n(); f(); print('[cosy]', f.__name__, {'_'.join(k): v - o.get(k, 0) for k, v in n().items() if v != o.get(k, 0)}, flush=True)
    steam.extend([(-5.35, -4.30, .99), (-5.67, -4.35, .99), (-4.45, -7.24, .53), (-4.61, -7.13, .53), (-5.00, -8.62, .58)]); [hot(*p) for p in steam]
    coll = bpy.context.scene.collection; mk = lambda n, ps: finish('new_' + n, ps, coll, bpy.data.materials.new('x')); lit = {}; count = lambda d: {n: (o.data.calc_loop_triangles(), len(o.data.loop_triangles))[1] for n, o in d.items()}; was = count(fine) | count(shared)
    new[('All', 'Fx')] = cards
    for z, s in [k for k in new if k[0] not in ('All', 'Rest') and k[1] != 'Pet' and f'HutFine{k[0]}_{k[1]}' not in fine]: new.setdefault(('Rest', s), []).extend(new.pop((z, s)))
    for (z, s), ps in new.items():
        if z == 'All': WR.join(shared['HutAll_' + s], mk(z + s, ps)); continue
        n = f'HutFine{z}_{s}'; lit[n] = mk(z + s, ps)
        if s in ('Boards', 'Stone', 'Timber'): WR.crisp(lit[n], ps)
    pet = lit.pop('HutFineCorner_Pet'); fine['HutFineCorner_Pet'] = pet; pet.name = 'HutFineCorner_Pet'; pet.data.materials[0].name = 'HutPet'
    missing = [n for n in lit if n not in fine]; assert not missing, missing
    WR.DENS = 85 / 2048; M_ = {k: v for k, v in fine.items() if 'Pet' not in k}; place(M_, lit, pet); hub_pet.relight(pet); fine['HutFineCorner_Pet_Far'] = farpet(pet)
    print('[cosy] lean', {n: hub_lean.lean(o) for n, o in fine.items() if n.split('_')[1] in ('Stone', 'Boards', 'Soft') and not n.endswith('_Far')}, flush=True)
    rezone(fine); outside()
    B.export_fbx(sorted(fine.values(), key=lambda o: o.name), os.path.join(HUB, 'HutFine.fbx')); B.export_fbx(sorted(shared.values(), key=lambda o: o.name), os.path.join(HUB, 'HutShared.fbx')); now = count(fine) | count(shared); print('[cosy] triangles', {n: (was.get(n, 0), v) for n, v in now.items() if was.get(n) != v}, 'near +', sum(v - was.get(n, 0) for n, v in now.items() if not n.endswith('_Far')))
    p = os.path.join(HUB, 'hut_parts.json'); d = json.load(open(p)); d['materials'].update(HutFineCorner_Pet='HutPet', HutFineCorner_Pet_Far='HutPet'); c = [q for q in d['colliders'] if not q[0].startswith('cosy_')]; c += [['cosy_chair', [CHAIR[0], .5, CHAIR[1]], [.84, 1.0, .88]], ['cosy_books', [-7.48, .37, -4.87], [.26, .74, 1.5]]]; d['colliders'] = c; json.dump(d, open(p, 'w'), indent=1)
    p = os.path.join(HUB, 'hub_lights.json'); d = json.load(open(os.path.join(BASE, 'hub_lights.json'))); d['lights'] = d['lights'] + lamps; mood(d); json.dump(d, open(p, 'w'), indent=1)
    M = T4((CHAIR[0], CHAIR[1], 0)) @ RZ(CHAIR[2]); c = M @ V(0, -.10, .49); u = lambda p: [round(p[0], 3), round(p[2], 3), round(p[1], 3)]
    json.dump(dict(note='hut coordinates in Unity axes. seat: at = top of the cushion, yaw = the way one looks, off = where one stands afterwards. dog: at = middle of its floor print, box of the given size [w, h, d] above it, turned by yaw; head, tail = where they lie; neck, skull = where the shader bends it once stroked (_AlpDog); look = yaw its nose points to',
        seat=dict(name='armchair', at=u(c), yaw=180 - CHAIR[2], off=[.75, -.15]), kettle=kettle(), dog=dogplace(pet)), open(os.path.join(HUB, 'cosy.json'), 'w'), indent=1)


def part(o, test):
    """Loose pieces of o that pass test(lower corner, upper corner, triangles) leave it and come back as an object of their own; normals stay."""
    own = {}; ps = [set(p) for p in WR.pieces(o.data)]
    for i, p in enumerate(ps):
        for v in p: own[v] = i
    n = [0] * len(ps)
    for g in o.data.polygons: n[own[g.vertices[0]]] += len(g.vertices) - 2
    hit = set()
    for i, p in enumerate(ps):
        v = [o.data.vertices[j].co for j in p]
        if test([min(q[k] for q in v) for k in range(3)], [max(q[k] for q in v) for k in range(3)], n[i]): hit |= p
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    for q, keep in ((c, True), (o, False)):
        q.data.attributes.new('n0', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', [x for l in q.data.corner_normals for x in l.vector]); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index in hit) != keep], context='VERTS'); bm.to_mesh(q.data); bm.free(); at = q.data.attributes['n0']; m = [tuple(d.vector) for d in at.data]; q.data.attributes.remove(at); q.data.normals_split_custom_set(m)
    return c


def faceup(o):
    """Snow whose faces look into it bakes black: turn those pieces over."""
    m = o.data; own = {}; ps = [list(p) for p in WR.pieces(m)]
    for i, p in enumerate(ps):
        for v in p: own[v] = i
    mid = [sum((m.vertices[v].co for v in p), Vector()) / len(p) for p in ps]; out = [0.0] * len(ps); up = [0.0] * len(ps); ar = [0.0] * len(ps); fs = [[] for _ in ps]
    for g in m.polygons: i = own[g.vertices[0]]; out[i] += g.normal.dot(g.center - mid[i]) * g.area; up[i] += g.normal.z * g.area; ar[i] += g.area; fs[i].append(g.index)
    bad = [i for i in range(len(ps)) if up[i] < -.10 * ar[i] or out[i] < 0 and up[i] < .10 * ar[i]]; print('[cosy] turned over', [(len(fs[i]), [round(c, 2) for c in mid[i]], round(up[i] / ar[i], 2)) for i in bad]); hit = {f for i in bad for f in fs[i]}
    nor = [tuple(l.vector) for l in m.corner_normals]; new_ = {}
    for g in m.polygons:
        for l in g.loop_indices: v = m.loops[l].vertex_index; new_[(g.index, v)] = tuple(-x for x in nor[l]) if g.index in hit else nor[l]
    bm = bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); [bm.faces[f].normal_flip() for f in hit]; bm.to_mesh(m); bm.free(); m.normals_split_custom_set([new_[(g.index, m.loops[l].vertex_index)] for g in m.polygons for l in g.loop_indices])


def rezone(fine):
    """Small things that belong to another part of the room go to that part's meshes: a part whose box spans the hut is never out of view."""
    def move(a, b, test):
        for far in ('', '_Far'):
            o = fine[a + far]; ps = [set(p) for p in WR.pieces(o.data)]; hit = set()
            for p in ps:
                v = [o.data.vertices[i].co for i in p]
                if test(*[(min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3)]): hit |= p
            if not hit: continue
            c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
            for q, keep in ((c, True), (o, False)):
                nor = [tuple(l.vector) for l in q.data.corner_normals]; q.data.attributes.new('n0', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', [x for t in nor for x in t]); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index in hit) != keep], context='VERTS'); bm.to_mesh(q.data); bm.free(); at = q.data.attributes['n0']; n = [tuple(d.vector) for d in at.data]; q.data.attributes.remove(at); q.data.normals_split_custom_set(n)
            n = len(c.data.polygons); WR.join(fine[b + far], c); print('[cosy]', a + far, '->', b + far, n)
    for s in ('Boards', 'Stone'): move(f'HutFineCorner_{s}', f'HutFineBar_{s}', lambda x, y, z: x > 2 and y < -11)
    move('HutFineRight_Stone', 'HutFineNook_Stone', lambda x, y, z: x < 1.7 and y > -3)


def outside():
    """Coarser copies of the snow and the rocks round the hut, for whoever stands inside or far away. Base: output/cosy/base."""
    def coarse(q, k):
        c = q.copy(); c.data = q.data.copy(); bpy.context.scene.collection.objects.link(c); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); c.modifiers.clear(); c.data = me; return c
    for f, names in (('HutOuter', dict(HutOuter_Snow=.34, HutOuter_Stone=.45)), ('HutYard', dict(HutYard_Stone=.40, HutYard_Props=.26)), ('HutTerrace', {})):
        o = read(os.path.join(BASE, f + '.fbx')); done = {}; lean = {n: hub_lean.lean(q, .0045 if 'Snow' in n else .0025, 0) for n, q in o.items() if not n.endswith('_Far') and not any(k in n for k in ('Sway', 'Bulbs'))}; print('[cosy] lean', lean)
        if f == 'HutYard':      # the forts, heaps and the snowman get fewer triangles; the ground with its tracks and all that lay here before stays as it is
            faceup(o['HutYard_Snow']); q, new_ = o['HutYard_Snow'], part(o['HutYard_Snow'], lambda lo, hi, n: n > 24 and lo[1] > 12.3 and hi[0] - lo[0] < 5); print('[cosy] yard snow', len(q.data.polygons), 'forts', len(new_.data.polygons)); near, far = coarse(new_, .38), coarse(new_, .11)
            ground = far0 = o.pop('HutYard_Snow_Far', None); ground = part(far0, lambda lo, hi, n: not (lo[1] > 12.3 and hi[0] - lo[0] < 5 and n > 6)) if far0 else q; k_ = ground.copy(); k_.data = ground.data.copy(); bpy.context.scene.collection.objects.link(k_); WR.join(k_, far)
            WR.join(q, near); [bpy.data.objects.remove(z) for z in {new_, far0} - {None}]; k_.name = k_.data.name = 'HutYard_Snow_Far'; o['HutYard_Snow_Far'] = k_; done['HutYard_Snow_Far'] = len(k_.data.polygons); done['near'] = len(q.data.polygons)
        for n, k in names.items():
            if n + '_Far' in o: bpy.data.objects.remove(o.pop(n + '_Far'))
            c = coarse(o[n], k); me = c.data; c.name = me.name = n + '_Far'; o[c.name] = c; done[n] = len(me.polygons)
        B.export_fbx(sorted(o.values(), key=lambda q: q.name), os.path.join(HUB, f + '.fbx')); print('[cosy] coarse', done)
        for q in o.values(): bpy.data.objects.remove(q)
    p = os.path.join(HUB, 'hut_parts.json'); d = json.load(open(p)); m = d['materials']; m.update({n + '_Far': m[n] for n in ('HutOuter_Snow', 'HutOuter_Stone', 'HutYard_Stone')}); json.dump(d, open(p, 'w'), indent=1)


def kettle():
    """The kettle on the hearth: middle of its bottom and the mouth of its spout."""
    me = OLD['HutFineCorner_Stone'].data
    for p in WR.pieces(me):
        v = [me.vertices[i].co for i in p]; lo, hi = [V(*[g(q[k] for q in v) for k in range(3)]) for g in (min, max)]; c = (lo + hi) / 2
        if len(v) > 200 and abs(c.x + 3.41) < .06 and abs(c.y + 9.72) < .06 and .5 < c.z < .75:
            b = [q for q in v if q.z < lo.z + .012]; b = sum(b, Vector()) / len(b); near = [q.co for q in me.vertices if math.hypot(q.co.x - b.x, q.co.y - b.y) < .24 and lo.z + .03 < q.co.z < lo.z + .30]; far = max(near, key=lambda q: math.hypot(q.x - b.x, q.y - b.y)); t = [q for q in near if (q - far).length < .018]; t = sum(t, Vector()) / len(t); return dict(at=[round(a, 3) for a in (b.x, lo.z, b.y)], spout=[round(a, 3) for a in (t.x, t.z, t.y)])
    raise Exception('no kettle')


def mood(d):
    """The day outside stays; inside it falls off faster, and the lamps and the fire carry the room."""
    d['sky']['strength'] = 2.6; k = dict(Fire=1.25, FireLow=1.6, Chandelier=1.15, Bulb=1.25, Long=1.3, Bar=.95, Rack=.80, NookLantern=1.3, ShelfLantern=1.3, Lantern=1.3)
    for l in d['lights']: l['strength'] = round(l['strength'] * k.get(l['name'].rstrip('0123456789'), 1), 4)


def place(objs, lit, pet):
    """Free places on the light map for everything, the dog's skin too, which stays a mesh of its own. The hundreds of small islands (fringes, needles, berries) are set in blocks first."""
    S = WR.SIZE; D = WR.DENS; g = 3; M = np.zeros((S, S), bool)
    for n, o in objs.items():
        if not n.endswith('_Far'): o.data.calc_loop_triangles(); WR.fill(M, o.data.uv_layers['lm'].data, [tuple(t.loops) for t in o.data.loop_triangles])
    print('[cosy] light map filled', round(float(M.mean()), 3)); todo = []
    for o in list(lit.values()) + [pet]:
        me = o.data; L = me.uv_layers['lm'].data; par = list(range(len(me.polygons))); seen = {}
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for f in me.polygons:
            for i in f.loop_indices:
                k = (me.loops[i].vertex_index, round(L[i].uv[0], 5), round(L[i].uv[1], 5))
                if k in seen: par[top(f.index)] = top(seen[k])
                else: seen[k] = f.index
        isl = {}
        for f in me.polygons: isl.setdefault(top(f.index), []).extend(f.loop_indices)
        for l in isl.values():
            q = np.array([L[i].uv for i in l], float) * D * S; q -= q.min(0); q = q[:, ::-1] if q[:, 1].max() > q[:, 0].max() else q; todo.append([(o, l, q)])
    size = lambda t: np.max([q.max(0) for _, _, q in t], 0); big = [t for t in todo if size(t).max() > 26]; small = sorted((t for t in todo if size(t).max() <= 26), key=lambda t: -size(t)[1]); W_, H_ = 118, 58; x = y = row = 0; cur = []
    for t in small:
        w, h = [int(math.ceil(v)) + 3 for v in size(t)]
        if x + w > W_: x = 0; y += row; row = 0
        if y + h > H_: big.append(cur); cur = []; x = y = row = 0
        o, l, q = t[0]; cur.append((o, l, q + (x, y))); x += w; row = max(row, h)
    if cur: big.append(cur)
    big.sort(key=lambda t: -size(t).prod()); print('[cosy] islands', len(todo), 'small', len(small), 'to place', len(big), 'texels', int(sum(size(t).prod() for t in big)))
    print('[cosy] largest', [(t[0][0].name[4:], len(t), *[int(v) for v in size(t)]) for t in big[:30]])
    for t in big:
        s = size(t)
        for turn in (False, True):
            w, h = [int(math.ceil(v)) + 1 + 2 * g for v in (s[::-1] if turn else s)]; C = np.pad(M.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); free = C[h:, w:] - C[:-h, w:] - C[h:, :-w] + C[:-h, :-w] == 0
            if not free.any(): continue
            y, x = np.unravel_index(np.argmax(free), free.shape); M[y + g - 1:y + h - g + 1, x + g - 1:x + w - g + 1] = True
            for o, l, q in t:
                L = o.data.uv_layers['lm'].data
                for i, p in zip(l, q[:, ::-1] if turn else q): L[i].uv = ((x + g + .5 + p[0]) / S, (y + g + .5 + p[1]) / S)
            break
        else: raise Exception(f'no room on the light map for {t[0][0].name} {s}')
    print('[cosy] light map filled now', round(float(M.mean()), 3)); keep = WR.settle; WR.settle = lambda *a: None
    try: WR.bring(objs, lit)
    finally: WR.settle = keep


if __name__ == '__main__': main()
