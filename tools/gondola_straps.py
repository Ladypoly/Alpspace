"""The cable car's room, mended in place so that its baked light stays:
- the ten strap handles are made anew: one leather belt round the rail and round the ring, a brass clamp, a turned wooden ring. The middle pair hung inside the post's collar and across a line at which the swing changes: 11 cm further on
- the band over the windows and everything that runs round with it repeats a whole number of times, and its gilded lines take their light from the band under them
- the corners of the wall beside the doors go back up (gondola_mend.py had pulled them down: one saw out through the gap), the bell has an inside, the curtains' ties lie round the cloth, the helmet's strap lies on
  the helmet and reaches the goggles, the curtains' two sides are joined, the ribs stand on their bead; rails, rings and wall lamps are rounder
New pieces get small places of their own in the light picture, in the room the old ones leave, filled with the light the old ones had.
Reads output/straps/Cabin.fbx and CabinLight.png (the state before), so it can be run again:  bash tools/hub_run.sh gondola_straps.py [write], then python tools/gondola_straps.py [write] (the light picture),
RideBuild.CabinPack and the scene. The jump in the band itself was no fault of the mesh: in AlpCabin.shader the lamp's glint changed lamps at the middle of the car, and a mirrored ray along a wall drew a hairline."""
import math, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'Assets', 'Alpspace', 'Cabin'); O_ = os.path.join(R, 'output', 'straps'); SIDE = 1024
sys.path.insert(0, os.path.join(R, 'tools'))


def texels(uv, pos, n, grow=1.2):
    """Every texel of the light picture that a triangle covers: column, row from the top, place, normal, triangle."""
    o = []
    for i in range(len(uv)):
        q = uv[i] * SIDE; x0, y0 = np.floor(q.min(0) - 1).astype(int); x1, y1 = np.ceil(q.max(0) + 1).astype(int); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); a, b, e = q; Q = (b[1] - e[1]) * (a[0] - e[0]) + (e[0] - b[0]) * (a[1] - e[1])
        if abs(Q) < 1e-9: continue
        l0 = ((b[1] - e[1]) * (X - e[0]) + (e[0] - b[0]) * (Y - e[1])) / Q; l1 = ((e[1] - a[1]) * (X - e[0]) + (a[0] - e[0]) * (Y - e[1])) / Q; l2 = 1 - l0 - l1; h = max(np.ptp(q[:, 0]), np.ptp(q[:, 1]), 1); k = np.minimum(np.minimum(l0, l1), l2) > -grow / h
        if k.any(): o.append(np.c_[np.floor(X[k]), SIDE - 1 - np.floor(Y[k]), l0[k][:, None] * pos[i][0] + l1[k][:, None] * pos[i][1] + l2[k][:, None] * pos[i][2], np.repeat(n[i][None], k.sum(), 0), np.full(k.sum(), i)])
    o = np.concatenate(o) if o else np.zeros((0, 9)); return o[(o[:, 0] >= 0) & (o[:, 0] < SIDE) & (o[:, 1] >= 0) & (o[:, 1] < SIDE)]


def paint():
    """The light picture: spots with a wrong shadow healed from what lies round them, then the new pieces' places."""
    from PIL import Image
    from scipy.spatial import cKDTree
    A = np.array(Image.open(os.path.join(O_, 'CabinLight.png')).convert('RGB')); B = A.astype(float); d = np.load(os.path.join(O_, 'light.npz')); uv, pos, n, part = d['uv'], d['pos'], d['n'], d['part']; lum = lambda c: ((c / 255) ** 2 * 4).mean(-1)
    all_ = texels(uv, pos, n, .3); cov = np.zeros((SIDE, SIDE), bool); cov[all_[:, 1].astype(int), all_[:, 0].astype(int)] = True; healed = np.zeros((SIDE, SIDE), bool)
    def heal(sel, where, reach, least, name):
        t = texels(uv[sel], pos[sel], n[sel]); r, c = t[:, 1].astype(int), t[:, 0].astype(int); L = lum(A[r, c]); key = np.c_[t[:, 2:5], t[:, 5:8] * .3]; tree = cKDTree(key); w = np.flatnonzero(where(t)); near = tree.query_ball_point(key[w], reach)
        med = np.array([np.percentile(L[j], 65) for j in near]); bad = np.zeros(len(t), bool); bad[w] = L[w] < least * med
        for _ in range(2): bad[w] |= np.array([bad[j].any() for j in tree.query_ball_point(key[w], .02)])  # its soft rim too
        if not bad.any(): print('[heal]', name, 0); return
        good = cKDTree(key[~bad]); q, j = good.query(key[bad], k=12); g = 1 / (q + .01) ** 2; v = (A[r[~bad], c[~bad]].astype(float)[j] * g[..., None]).sum(1) / g.sum(1)[:, None]; B[r[bad], c[bad]] = v; healed[r[bad], c[bad]] = True
        print('[heal]', name, int(bad.sum()), 'texels, light', L[bad].mean().round(3), 'now', lum(v).mean().round(3), 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % tuple(np.stack([t[bad, 2:5].min(0), t[bad, 2:5].max(0)], 1).ravel()))
    P = pos.reshape(-1, 3, 3); up = n[:, 1] > .9
    floor = np.flatnonzero(up & (P[:, :, 1].max(1) < .001) & (P[:, :, 1].min(1) > -.0065) & (np.ptp(P[:, :, 2], axis=1) > .2)); heal(floor, lambda t: (abs(t[:, 2]) > .75) & (abs(t[:, 4] + 1.35) < .35), .16, .45, 'floor')
    front = lambda t: ~((abs(t[:, 2]) < .62) & (t[:, 4] > 1.9)) & ~((abs(t[:, 2]) < 1.0) & (t[:, 4] < -1.7))
    heal(np.flatnonzero(part == int(d['cove'])), lambda t: front(t) & (t[:, 3] < 2.212), .13, .80, 'cove'); heal(np.flatnonzero(part == int(d['bead'])), front, .10, .55, 'bead'); heal(np.flatnonzero(part == int(d['under'])), front, .10, .55, 'bead below')
    # the empty texels beside a healed one hold its colour, or the seam shows
    from scipy.ndimage import distance_transform_edt as edt
    q, (iy, ix) = edt(~cov, return_indices=True); fill = ~cov & healed[iy, ix] & (q < 4); B[fill] = B[iy[fill], ix[fill]]
    for x, y, c in zip(d['cx'], d['cy'], d['crgb']): B[y, x] = c
    Image.fromarray(B.round().clip(0, 255).astype(np.uint8), 'RGB').save(os.path.join(D, 'CabinLight.png') if 'write' in sys.argv else os.path.join(O_, 'CabinLight_try.png')); print('[light] written,', int((abs(B - A).max(2) > 1).sum()), 'texels changed,', len(d['cx']), 'of them new places')


if 'bpy' not in sys.modules:
    try: import bpy
    except ImportError: paint(); sys.exit()
import bpy
from mathutils import Vector
from hub_fort import read
from hub_lib import export_fbx
import hub_wear as WR
from gondola_kit import V, Outline, facing, rot, row, unit
from gondola_sheet import STRIP, TILE
WRITE = 'write' in sys.argv; HEAD, TOP = 2.08, 2.60; O = Outline(1.5, 2.25, 2.25, .55, .55, .55)


def arrays(me):
    f = [tuple(p.vertices) for p in me.polygons]; o = {'v': np.array([v.co for v in me.vertices]), 'f': f, 'n': np.array([c.vector for c in me.corner_normals]), 'uv': {}, 'col': {}}
    for u in me.uv_layers: q = np.zeros(len(me.loops) * 2); u.data.foreach_get('uv', q); o['uv'][u.name] = q.reshape(-1, 2)
    for c in me.color_attributes: q = np.zeros(len(me.loops) * 4); c.data.foreach_get('color', q); o['col'][c.name] = (c.data_type, q.reshape(-1, 4))
    return o


U = lambda p: np.stack([-p[..., 0], p[..., 2], -p[..., 1]], -1)   # Blender to Unity axes
B = lambda p: np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)   # and back
bpy.ops.wm.read_factory_settings(use_empty=True); al = read(os.path.join(O_, 'Cabin.fbx')); ob = al['Cabin_Room']; me = ob.data; was = arrays(me); vu = U(was['v']); F = was['f']; at = np.cumsum([0] + [len(f) for f in F]); lv = np.concatenate([np.array(f) for f in F]); pieces = [sorted(p) for p in WR.pieces(me)]; part = np.zeros(len(vu), int)
for k, p in enumerate(pieces): part[p] = k
fp = np.array([part[f[0]] for f in F]); box = lambda k: (vu[pieces[k]].min(0), vu[pieces[k]].max(0)); L, uv0 = was['uv']['Light'], was['uv']['UVMap']; loops = lambda k: np.concatenate([np.arange(at[i], at[i + 1]) for i in np.flatnonzero(fp == k)])
def find(lo, hi, eps=.004):
    r = [k for k in range(len(pieces)) if (abs(box(k)[0] - lo) < eps).all() and (abs(box(k)[1] - hi) < eps).all()]
    if len(r) != 1: raise SystemExit(f'[straps] {len(r)} pieces at {lo} {hi}: this is not the room expected, nothing written')
    return r[0]
me.calc_loop_triangles(); T = np.array([t.loops for t in me.loop_triangles]); Tn = U(np.array([t.normal for t in me.loop_triangles])); Tp = part[lv[T[:, 0]]]
im = bpy.data.images.load(os.path.join(O_, 'CabinLight.png')); im.colorspace_settings.name = 'Non-Color'; px = np.array(im.pixels[:]).reshape(SIDE, SIDE, 4)[::-1, :, :3]  # rows from the top
def samples(ks): s = np.isin(Tp, ks); t = texels(L[T[s]], vu[lv[T[s]]], Tn[s], .2); return t[:, 2:5], t[:, 5:8], (px[t[:, 1].astype(int), t[:, 0].astype(int)]) ** 2 * 4


def fit(ks):
    """The light on the old pieces as a smooth function of where a spot looks and how high it is."""
    p, n, c = samples(ks); m = p.mean(0); X = lambda p, n: np.c_[np.ones(len(p)), n, (p[:, 1] - m[1]) * 8, n[:, 1] ** 2]; A = X(p, n); w = np.linalg.solve(A.T @ A + np.eye(A.shape[1]) * .01 * len(p), A.T @ c); lo, hi = np.percentile(c, 8, 0), np.percentile(c, 97, 0); return lambda p, n: np.clip(X(p, n) @ w, lo, hi)


new = dict(v=[], f=[], n=[], col=[], uv=[], light=[]); charts = []; tris = 0
def grid(G, N, u, v, strip, tint, light, swing=None, res=None, dull=1.0):
    """A sheet of points with their normals. u in metres along, v 0 to 1 across the strip, one per row and column or per point. Its light gets a texel per point, or res of them."""
    global tris
    G, N = np.asarray(G, float), np.asarray(N, float); a, b = G.shape[:2]; N = N / np.linalg.norm(N, axis=2, keepdims=True); u = np.broadcast_to(np.asarray(u, float), (a, b)); v = np.broadcast_to(np.asarray(v, float), (a, b)); w = np.zeros((a, b)) if swing is None else swing(G); ra, rb = res or (a, b); n0 = len(new['v']); r = row(strip, v)
    new['v'] += [tuple(p) for p in B(G).reshape(-1, 3)]; ids = np.arange(n0, n0 + a * b).reshape(a, b); fs = []
    for i in range(a - 1):
        for j in range(b - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = [q[k] for k in range(4) if np.linalg.norm(G[q[k]] - G[q[k - 1]]) > 1e-6]
            if len(q) < 3: continue
            P = [G[k] for k in q]; c = np.cross(P[1] - P[0], P[2] - P[0]) + (np.cross(P[2] - P[0], P[3] - P[0]) if len(q) == 4 else 0)
            if np.linalg.norm(c) < 1e-10: continue
            if c @ sum(N[k] for k in q) > 0: q = q[::-1]   # Unity's axes are left-handed: turned round in Blender
            new['f'].append(tuple(ids[k] for k in q)); tris += len(q) - 2
            for k in q: new['n'].append(B(N[k])); new['col'].append((*(np.array(tint) / 1.35), w[k])); new['uv'].append((u[k] / TILE, r[k])); fs.append((k[0] / max(a - 1, 1) * (ra - 1), k[1] / max(b - 1, 1) * (rb - 1)))
    # the light at every texel
    I, J = np.meshgrid(np.linspace(0, a - 1, ra), np.linspace(0, b - 1, rb), indexing='ij'); i0, j0 = np.minimum(I.astype(int), a - 2), np.minimum(J.astype(int), b - 2); s, t = (I - i0)[..., None], (J - j0)[..., None]; mix = lambda Q: (Q[i0, j0] * (1 - t) + Q[i0, j0 + 1] * t) * (1 - s) + (Q[i0 + 1, j0] * (1 - t) + Q[i0 + 1, j0 + 1] * t) * s
    p, n = mix(G).reshape(-1, 3), mix(N).reshape(-1, 3); n /= np.linalg.norm(n, axis=1, keepdims=True); charts.append((len(new['light']), fs, (np.sqrt(np.clip(light(p, n) * dull, 0, 4) / 4) * 255).reshape(ra, rb, 3))); new['light'] += [None] * len(fs)


def lathe(prof, c, M, sides, strip, tint, light, inside=False, sharp=40, turn=0.0, dull=1.0):
    """A turned shape, smooth but for profile corners sharper than `sharp` degrees."""
    P = np.array(prof, float); e = np.diff(P, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; nn = np.stack([e[:, 1], -e[:, 0]], 1) * (-1 if inside else 1); cut = [0] + [k for k in range(1, len(e)) if e[k - 1] @ e[k] < math.cos(math.radians(sharp))] + [len(e)]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a = np.arange(sides + 1) / sides * 2 * math.pi + turn; Vv = s / max(s[-1], (STRIP[strip][1] - 5) / 1000)
    for x, y in zip(cut, cut[1:]):
        k = np.arange(x, y + 1); m = np.array([nn[max(q - 1, x)] + nn[min(q, y - 1)] for q in k]); G = [[c + M @ V(math.cos(q) * P[j, 0], P[j, 1], math.sin(q) * P[j, 0]) for q in a] for j in k]; N = [[M @ V(math.cos(q) * w[0], w[1], math.sin(q) * w[0]) for q in a] for w in m]
        grid(G, N, (a - turn)[None] * P[:, 0].max(), Vv[k][:, None], strip, tint, light, dull=dull)


gone = set(); drop = lambda ks: [gone.update(pieces[k]) for k in ks]; tri_of = lambda ks: int(np.isin(Tp, ks).sum()); saved = 0
LEATHER, EDGE, WOOD, BRASS = (.92, .92, .92), (.50, .50, .52), (.72, .58, .50), (1.0, 1.0, 1.0)
RY, RAIL, TH, HW, HT = 2.30, .0165, .0036, .0155, .0040    # rail: height, radius; belt: thickness, half width, half thickness of its two layers
RING, TUBE, RC = .065, .0098, -.187; TOPR = RC + RING; LEG0, LEG1 = -.024, TOPR + .0145; swing_at = lambda G: np.clip((RY + LEG0 - G[..., 1]) / (LEG0 - LEG1), 0, 1)
print('[straps] pieces', len(pieces), 'triangles', len(T))


def handle(x, z, light):
    P = lambda a, y, d: V(x + a, RY + y, z + d)
    # half of the belt seen along the rail: round the rail, the two layers, round the ring; outside, normal, inside
    o, n, i = [], [], []
    for q in np.radians(np.linspace(90, -50, 5)): e = V(math.cos(q), math.sin(q), 0); o.append(e * (RAIL + TH)); n.append(e); i.append(e * (RAIL - .0008))
    o += [V(HT, LEG0, 0), V(HT, LEG1, 0)]; n += [unit(V(1, .30, 0)), unit(V(1, -.30, 0))]; i += [V(0, -RAIL + .0008, 0), V(0, TOPR + TUBE - .0012, 0)]
    for q in np.radians(np.linspace(50, -90, 4)): e = V(math.cos(q), math.sin(q), 0); o.append(V(0, TOPR, 0) + e * (TUBE + TH - .0004)); n.append(e); i.append(V(0, TOPR, 0) + e * (TUBE - .0016))
    m = V(-1, 1, 1); o += [q * m for q in o[-2:0:-1]] + [o[0]]; n += [q * m for q in n[-2:0:-1]] + [n[0]]; i += [q * m for q in i[-2:0:-1]] + [i[0]]; o, n, i = map(np.array, (o, n, i)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])
    c = V(x, RY, z); zz = lambda q, d: c + q + V(0, 0, d)
    # the ring bends down under the belt's edges by 2 mm, and the belt with it
    sag = np.where(o[:, 1] < LEG1 - .004, RING - math.sqrt(RING ** 2 - HW ** 2), 0)[:, None] * V(0, -1, 0)
    grid([[zz(q + g, d) for q, g in zip(o, sag)] for d in (-HW, HW)], [n, n], s[None], np.array([[.30], [.46]]), 'leather', LEATHER, light, swing_at)
    for d in (-1, 1): grid([[zz(q + g, d * HW) for q, g in zip(e, sag)] for e in (o, i)], np.broadcast_to(V(0, 0, d), (2, len(o), 3)), s[None], np.array([[.60], [.62]]), 'leather', EDGE, light, swing_at, dull=.8)
    # the clamp: domed brass round both layers
    def ringof(hx, hz, y, r):
        q = [(hx, -hz + r), (hx, hz - r), (hx - r, hz), (-hx + r, hz), (-hx, hz - r), (-hx, -hz + r), (-hx + r, -hz), (hx - r, -hz), (hx, -hz + r)]; return [P(a, y, b) for a, b in q]
    G = [ringof(HT - .0004, HW - .0004, -.0335, .001), ringof(.0085, .0190, -.0365, .0025), ringof(.0085, .0190, -.0555, .0025), ringof(HT - .0004, HW - .0004, -.0585, .001)]
    e = [unit(V(*q)) for q in ((1, 0, -.3), (1, 0, .3), (.3, 0, 1), (-.3, 0, 1), (-1, 0, .3), (-1, 0, -.3), (-.3, 0, -1), (.3, 0, -1), (1, 0, -.3))]; N = [[q + V(0, k, 0) for q in e] for k in (1.6, .28, -.28, -1.6)]
    grid(G, N, np.linspace(0, .11, 9)[None], np.array([[.2], [.3], [.6], [.7]]), 'brass', BRASS, light, swing_at)
    # the ring: turned wood, the grain's ends meet under the belt
    A, Q = 24, 6; a = np.arange(A + 1) / A * 2 * math.pi; q = np.arange(Q + 1) / Q * 2 * math.pi; r = lambda a: V(0, math.cos(a), math.sin(a)); N = [[r(k) * math.cos(j) + V(math.sin(j), 0, 0) for k in a] for j in q]; G = [[P(0, RC, 0) + r(k) * RING + N[y][w] * TUBE for w, k in enumerate(a)] for y, j in enumerate(q)]
    grid(G, N, a[None] * RING, np.array([[.30 + .14 * abs(((j / Q * 2) + 1) % 2 - 1)] for j in range(Q + 1)]), 'oak', WOOD, light, lambda G: np.ones(G.shape[:2]))


before = {}; moved = []
for sx in (-1, 1):
    # ---- the rail, rounder; its light by angle and place
    k = find((sx * .66 - .0165, 2.284, -1.47), (sx * .66 + .0165, 2.316, 1.37)); drop([k]); p, n, c = samples([k]); th = np.arctan2(p[:, 1] - RY, p[:, 0] - sx * .66)
    def lit(P, N, p=p, c=c, th=th):
        o = []
        for a, z in zip(np.arctan2(N[:, 1], N[:, 0]), P[:, 2]): w = np.exp(-((np.angle(np.exp(1j * (th - a)))) / .45) ** 2 - ((p[:, 2] - z) / .035) ** 2) + 1e-9; o.append((c * w[:, None]).sum(0) / w.sum())
        return np.array(o)
    a = np.arange(17) / 16 * 2 * math.pi; e = [V(math.cos(q), math.sin(q), 0) for q in a]; grid([[V(sx * .66, RY, z) + q * RAIL for q in e] for z in (-1.462, 1.362)], [e, e], np.array([[0], [2.82]]), np.linspace(.1, .9, 17)[None], 'brass', BRASS, lit, res=(72, 17)); saved += tri_of([k])
    # ---- the handles
    for j in range(5):
        z = -1.15 + j * .56 + (.1 if j > 2 else 0); ks = [k for k in range(len(pieces)) if abs(box(k)[0][0] + box(k)[1][0] - 2 * sx * .66) < .012 and abs(box(k)[0][2] + box(k)[1][2] - 2 * z) < .012 and box(k)[1][1] < 2.33 and box(k)[0][1] > 2.03 and np.ptp(vu[pieces[k]][:, 2]) < .16 and was['col']['Col'][1][loops(k), 3].max() > .05]
        if len(ks) != 5: raise SystemExit(f'[straps] handle {sx} {j}: {len(ks)} pieces, nothing written')
        drop(ks); saved += tri_of(ks); new_z = .08 if j == 2 else z; t0 = tris; f = fit(ks); handle(sx * .66, new_z, f); before[sx, j] = (tri_of(ks), tris - t0)
print('[straps] handle, triangles before and now', before[1, 0])

# ---- wall lamps: cup, glass and rim rounder
for t in (1, 2, 17, 18):
    nn = -O.nrm(t); q = O.at(t, 1.72, -.016) + nn * .095 + V(0, .045, 0); ks = [k for k in range(len(pieces)) if np.linalg.norm((box(k)[0] + box(k)[1])[[0, 2]] / 2 - q[[0, 2]]) < .004 and box(k)[0][1] > 1.75 and box(k)[1][1] < 1.91]
    if len(ks) != 3: raise SystemExit(f'[straps] lamp {t}: {len(ks)} pieces, nothing written')
    brass = [k for k in ks if box(k)[1][1] < 1.79 or box(k)[0][1] > 1.89]; drop(ks); saved += tri_of(ks); I = np.eye(3); S = 15; cup, rim = fit([brass[0]]), fit([brass[1]])
    lathe([(0, -.012), (.012, -.010), (.030, .002), (.040, .014), (.041, .020), (.034, .022)], q, I, S, 'brass', BRASS, cup, sharp=60); shine = lambda p, n: np.full((len(p), 3), .9)
    lathe([(.030, .021), (.043, .045), (.048, .075), (.043, .105), (.047, .128), (.050, .134)], q, I, S, 'glow', BRASS, shine, sharp=80); lathe([(.050, .134), (.044, .126), (.030, .100)], q, I, S, 'glow', BRASS, shine, sharp=80, inside=False); lathe([(.049, .131), (.052, .134), (.049, .138)], q, I, S, 'brass', BRASS, rim, sharp=100)

# ---- the bell's inside
kb = find((.453, 2.200, 1.914), (.587, 2.318, 2.046)); c = V(.52, 2.20, 1.98); s_ = samples([kb]); dark = np.median(s_[2], 0) * .45; lathe([(.0525, .0015), (.0502, .019), (.0385, .078), (0, .098)], c, np.eye(3), 18, 'brass', (.55, .50, .42), lambda p, n: np.tile(dark, (len(p), 1)) * np.clip(1.25 - (p[:, 1:2] - 2.22) * 9, .4, 1.2), inside=True)

# ---- curtains: a tie that lies round the cloth, and the two sides of the cloth joined at their edges
ties = [k for k in range(len(pieces)) if 1.27 < box(k)[0][1] < 1.295 and 1.31 < box(k)[1][1] < 1.33 and tri_of([k]) == 160]; cloths = [k for k in range(len(pieces)) if abs(box(k)[0][1] - .838) < .004 and abs(box(k)[1][1] - 2.068) < .004 and tri_of([k]) == 352]
if len(ties) != 4 or len(cloths) != 8: raise SystemExit(f'[straps] {len(ties)} ties, {len(cloths)} cloths, nothing written')
more = {'f': [], 'src': []}
for k in ties:
    m = (box(k)[0] + box(k)[1]) / 2; two = sorted(cloths, key=lambda q: np.linalg.norm(((box(q)[0] + box(q)[1]) / 2 - m)[[0, 2]]))[:2]; q = vu[pieces[k]]; w = q - q.mean(0); c = q.mean(0); a = np.linalg.svd(w, full_matrices=False)[2][0]; a = a if a[1] > 0 else -a; h = unit(V(a[0], 0, a[2])); g = V(h[2], 0, -h[0])
    up = np.cross(a, g); up = up if up[1] > 0 else -up; hit = []
    for i in np.flatnonzero(np.isin(fp, two)):
        for x, y in zip(F[i], F[i][1:] + F[i][:1]):
            for lift in (-.007, 0, .007):
                p0, p1 = vu[x], vu[y]; d0, d1 = (p0 - c - up * lift) @ up, (p1 - c - up * lift) @ up
                if d0 * d1 < 0: p = p0 + (p1 - p0) * d0 / (d0 - d1); hit.append(((p - c) @ a, (p - c) @ g))
    hit = np.array(hit); ang = np.arange(180) / 180 * 2 * math.pi; dirs = np.c_[np.cos(ang), np.sin(ang)]; RT = .0075; H = (hit @ dirs.T).max(0) + RT * .75  # how far the cloth reaches each way: the tie is that outline
    pts = []
    for i in range(180):
        M = np.array([dirs[i], dirs[(i + 1) % 180]]); pts.append(np.linalg.solve(M, [H[i], H[(i + 1) % 180]]))
    pts = np.array(pts); ln = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1); s = np.concatenate([[0], np.cumsum(ln)]); A, Q = 18, 6; want = np.arange(A) / A * s[-1]; cl = np.vstack([pts, pts[:1]]); ring2 = np.stack([np.interp(want, s, cl[:, j]) for j in (0, 1)], 1); ring = c + ring2[:, :1] * a + ring2[:, 1:] * g; tan = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); out = np.array([unit(np.cross(q, up)) for q in tan]); out *= np.sign((out * (ring - ring.mean(0))).sum(1).mean())
    b = np.arange(Q + 1) / Q * 2 * math.pi; N = [[out[j % A] * math.cos(q) + up * math.sin(q) for j in range(A + 1)] for q in b]; G = [[ring[j % A] + N[i][j] * RT for j in range(A + 1)] for i in range(Q + 1)]; f = fit([k]); drop([k]); saved += 160; grid(G, N, np.arange(A + 1)[None] / A * s[-1], np.array([[.3 + .3 * abs(((i / Q * 2) + 1) % 2 - 1)] for i in range(Q + 1)]), 'brass', BRASS, f)
    wall = [np.linalg.norm(O.at(t, 0, 0)[[0, 2]] - p[[0, 2]]) for p in np.array(G).reshape(-1, 3) for t in np.linspace(0, 34, 400)]; print('[tie] at', c.round(2), 'length', s[-1].round(3), 'nearest to the wall', round(min(wall), 3))
    # the edges
    e = {}
    for w_ in two:
        cnt = {}
        for i in np.flatnonzero(fp == w_):
            f = F[i]
            for j in range(len(f)): cnt.setdefault(frozenset((tuple(vu[f[j]].round(4)), tuple(vu[f[(j + 1) % len(f)]].round(4)))), []).append((at[i] + j, at[i] + (j + 1) % len(f)))
        e[w_] = [l[0] for l in cnt.values() if len(l) == 1 and abs(vu[lv[l[0][0]], 1] - vu[lv[l[0][1]], 1]) > .08]
    x, y = two
    for l0, l1 in e[x]:
        p0, p1 = vu[lv[l0]], vu[lv[l1]]; b_ = min(e[y], key=lambda q: min(np.linalg.norm(vu[lv[q[0]]] - p0) + np.linalg.norm(vu[lv[q[1]]] - p1), np.linalg.norm(vu[lv[q[1]]] - p0) + np.linalg.norm(vu[lv[q[0]]] - p1))); m0, m1 = b_ if np.linalg.norm(vu[lv[b_[0]]] - p0) < np.linalg.norm(vu[lv[b_[1]]] - p0) else b_[::-1]
        if np.linalg.norm(vu[lv[m0]] - p0) > .012: print('[cloth] no partner', p0.round(3)); continue
        mid = vu[pieces[x]].mean(0); more['f'].append((l0, l1, m1, m0, mid))
print('[cloth] edges joined', len(more['f']))
for l0, l1, m1, m0, mid in more['f']:
    P = [vu[lv[q]] for q in (l0, l1, m1, m0)]; c = np.cross(P[1] - P[0], P[2] - P[0]) + np.cross(P[2] - P[0], P[3] - P[0]); q = [0, 1, 2, 3]; out = np.mean(P, 0) - mid; out = V(out[0], 0, out[2])
    if c @ out > 0: q = q[::-1]
    n0 = len(new['v']); new['v'] += [tuple(p) for p in B(np.array(P))]; new['f'].append(tuple(n0 + j for j in q)); tris += 2; nn = B(unit(c) * (1 if c @ out > 0 else -1)); src = (l0, l1, l1, l0)
    for j in q: new['n'].append(nn); new['col'].append(was['col']['Col'][1][src[j]]); new['uv'].append(uv0[src[j]]); new['light'].append(tuple(L[src[j]]))

# ---- the helmet's strap: on the shell, and into the goggles' frame
ks = find((-1.347, .620, .887), (-1.079, .656, 1.156), .006); f = fit([ks]); drop([ks]); saved += tri_of([ks]); hc = V(-1.22, .560, 1.02); Rh = rot('y', -128); shell = lambda y: np.interp(y, [.012, .050, .095, .133], [.128, .131, .126, .111]); a = np.linspace(.94, 2 * math.pi - .94, 19)
prof = [(.0975, -.0012, 1), (.0955, .0034, .5), (.0605, .0034, -.2), (.0585, -.0012, -1)]; pt = lambda q, y, d: hc + Rh @ V(math.sin(q) * (shell(y) + d) * .95, y, math.cos(q) * (shell(y) + d) * 1.10)
grid([[pt(q, y, d) for q in a] for y, d, _ in prof], [[Rh @ unit(V(math.sin(q) / .95, 0, math.cos(q) / 1.10)) + V(0, k, 0) for q in a] for _, _, k in prof], (a * .13)[None], np.array([[.30], [.34], [.54], [.58]]), 'red', BRASS, f)

# ---- what stays is only moved: the wall's corners beside the doors, the ribs' feet
V2 = was['v'].copy(); split = 0; corner = [i for i in range(len(F)) if fp[i] == part[F[i][0]] and any(abs(vu[k, 1] - .79) < .002 and abs(abs(vu[k, 0]) - .87) < .003 and vu[k, 2] < -2.24 for k in F[i]) and vu[list(F[i]), 1].max() > .85]; own = {}
if len(corner) != 12: raise SystemExit(f'[straps] {len(corner)} faces at the corners beside the doors, nothing written')
extra = []
for i in corner:
    f = list(F[i])
    for j, k in enumerate(f):
        if abs(vu[k, 1] - .79) < .002 and abs(abs(vu[k, 0]) - .87) < .003:
            if k not in own: own[k] = len(V2) + len(extra); q = was['v'][k].copy(); q[2] = HEAD; extra.append(q)
            f[j] = own[k]
    F[i] = tuple(f)
V2 = np.vstack([V2, np.array(extra)]); part = np.r_[part, np.full(len(extra), -1)]
feet = [k for k in range(len(pieces)) if abs(box(k)[0][1] - 2.18) < .003 and box(k)[1][1] > 2.57 and np.ptp(vu[pieces[k]][:, 2]) < .055]
if len(feet) != 16: raise SystemExit(f'[straps] {len(feet)} ribs, nothing written')
for k in feet:
    for i in pieces[k]:
        if vu[i, 1] < 2.19: V2[i, 2] -= .011
# ---- everything that runs right round repeats a whole number of times
turn = O.run[-1] / TILE; UV2 = uv0.copy(); runs = [k for k in range(len(pieces)) if box(k)[0][1] > 2.07 and np.ptp(vu[pieces[k]][:, 0]) > 2.9 and np.ptp(vu[pieces[k]][:, 2]) > 4.4 and abs(uv0[loops(k), 0].max() - turn) < .001]; band = [k for k in runs if abs(box(k)[0][1] - 2.090) < .002 and abs(box(k)[1][1] - 2.152) < .002]; lines = [k for k in runs if np.ptp(vu[pieces[k]][:, 1]) < .005]
if len(runs) != 6 or len(band) != 1 or len(lines) != 2: raise SystemExit(f'[straps] {len(runs)} runs {len(band)} band {len(lines)} lines, nothing written')
for k in runs: UV2[loops(k), 0] *= round(turn) / turn
# ---- the gilded lines have the light of the band 2 mm behind them
L2 = L.copy(); bf = [np.arange(at[i], at[i + 1]) for i in np.flatnonzero(fp == band[0])]; bc = np.array([vu[lv[s]].mean(0) for s in bf])
for k in lines:
    for i in np.flatnonzero(fp == k):
        s = np.arange(at[i], at[i + 1]); c = vu[lv[s]].mean(0); b_ = bf[((bc - c)[:, [0, 2]] ** 2).sum(1).argmin()]; bp = vu[lv[b_]]; lo = [q for q in b_ if vu[lv[q], 1] < 2.12]; hi = [q for q in b_ if vu[lv[q], 1] > 2.12]
        for q in s: p = vu[lv[q]]; w = (p[1] - bp[:, 1].min()) / np.ptp(bp[:, 1]); a_ = min(lo, key=lambda j: np.linalg.norm((vu[lv[j]] - p)[[0, 2]])); b__ = min(hi, key=lambda j: np.linalg.norm((vu[lv[j]] - p)[[0, 2]])); L2[q] = L[a_] * (1 - w) + L[b__] * w

# ---- places in the light picture: what the old pieces leave and what was empty
keep = ~np.isin(Tp, [k for k in range(len(pieces)) if pieces[k][0] in gone]); t = texels(L[T[keep]], vu[lv[T[keep]]], Tn[keep], 1.0); busy = np.zeros((SIDE, SIDE), bool); busy[t[:, 1].astype(int), t[:, 0].astype(int)] = True; g = busy.copy()
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): g |= np.roll(busy, (dy, dx), (0, 1))
print('[light] free', int((~g).sum()), 'texels, wanted', sum((c.shape[0] + 4) * (c.shape[1] + 4) for _, _, c in charts)); PAD = 2; cx, cy, crgb = [], [], []
for start, fs, c in sorted(charts, key=lambda q: -(q[2].shape[0] + 4) * (q[2].shape[1] + 4)):
    done = False
    for pad in (PAD, 1):
        for flip in (False, True):
            d = c.transpose(1, 0, 2) if flip else c; h, w = d.shape[0] + 2 * pad, d.shape[1] + 2 * pad; S = np.zeros((SIDE + 1, SIDE + 1), int); S[1:, 1:] = g.cumsum(0).cumsum(1); free = np.argwhere(S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w] == 0)
            if len(free): done = True; break
        if done: break
    if not done: raise SystemExit(f'[light] no place for {c.shape}, nothing written')
    y, x = free[0]; g[y:y + h, x:x + w] = True; e = np.pad(d, ((pad, pad), (pad, pad), (0, 0)), 'edge'); Y, X = np.mgrid[y:y + h, x:x + w]; cx.append(X.ravel()); cy.append(Y.ravel()); crgb.append(e.reshape(-1, 3))
    for j, (i, k) in enumerate(fs):
        if flip: i, k = k, i
        new['light'][start + j] = ((x + pad + k + .5) / SIDE, 1 - (y + pad + i + .5) / SIDE)
# ---- one mesh again
fkeep = [i for i in range(len(F)) if F[i][0] not in gone]; ls = np.concatenate([np.arange(at[i], at[i + 1]) for i in fkeep]); used = sorted({k for i in fkeep for k in F[i]}); no = {k: j for j, k in enumerate(used)}; n0 = len(used); f = [tuple(no[k] for k in F[i]) for i in fkeep] + [tuple(k + n0 for k in q) for q in new['f']]
v = np.concatenate([V2[used], np.array(new['v'])]); nor = np.concatenate([was['n'][ls], np.array(new['n'])]); col = np.concatenate([was['col']['Col'][1][ls], np.array(new['col'])]); uvs = {'UVMap': np.concatenate([UV2[ls], np.array(new['uv'])]), 'Light': np.concatenate([L2[ls], np.array(new['light'])])}
m = bpy.data.meshes.new('room'); m.from_pydata(v.tolist(), [], f)
for k in was['uv']: m.uv_layers.new(name=k).data.foreach_set('uv', uvs[k].astype(np.float32).ravel())
m.color_attributes.new('Col', was['col']['Col'][0], 'CORNER').data.foreach_set('color', col.astype(np.float32).ravel()); m.polygons.foreach_set('use_smooth', [True] * len(f)); m.normals_split_custom_set([tuple(q) for q in nor]); m.update(); assert len(m.loops) == len(nor); ob.data = m; m.calc_loop_triangles()
print('[straps] triangles', len(T), 'now', len(m.loop_triangles), 'new', tris, 'gone', saved)
np.savez(os.path.join(O_, 'light.npz'), uv=L[T[keep]], pos=vu[lv[T[keep]]], n=Tn[keep], part=Tp[keep], cove=[k for k in runs if box(k)[1][1] > 2.5][0], bead=[k for k in runs if abs(box(k)[0][1] - 2.151) < .002][0], under=[k for k in runs if box(k)[0][1] < 2.08][0], cx=np.concatenate(cx), cy=np.concatenate(cy), crgb=np.concatenate(crgb))
np.savez(os.path.join(O_, 'kept.npz'), loops=ls, touched_uv=np.concatenate([loops(k) for k in runs]), touched_light=np.concatenate([loops(k) for k in lines]))
export_fbx([al[k] for k in ('Cabin_Room', 'Cabin_Rest', 'Cabin_Frost', 'Cabin_Outside', 'Cabin_Fog', 'Cabin_Snow')], os.path.join(D if WRITE else O_, 'Cabin.fbx' if WRITE else 'Cabin_try.fbx')); print('[straps] written', 'for good' if WRITE else 'to output/straps/Cabin_try.fbx')
