"""Chalk and eraser for the two blackboards on the hut's back wall, for Assets/Alpspace/HutPlay/Chalk.fbx. They use places of the picture HutPlay.png
that hub_play.py made; run that script again and look at BOX below. Pivot: middle of the piece on the ledge it lies on. The stick lies along x.
bash tools/hub_run.sh hub_chalk.py [folder]     Chalk.fbx and chalk.json (default: output)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_lib as B
from hub_lib import *
from hub_hq import *
from hub_hq import P3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = a[0] if a else os.path.join(ROOT, 'output')
BOX = dict(white=(395, 437, 409, 451), plank=(4, 403, 170, 429), felt=(349, 278, 412, 323))      # pixels of 512, from the bottom left: cream of the cocoa, the marshmallow stick and its grip


def pic(P, box, T, a, ang, scale):
    """Lays a part's metre uvs on a place of the picture, scale pixels to the metre, folded back at its edges."""
    x0, y0, x1, y1 = BOX[box]; q = P3(P.v, P.f, P.uv, ang=ang, sheet='HutPlay'); fold = lambda v, n: abs((v + n) % (2 * n) - n)
    q.t = []
    for f in P.uv:
        c = (min(p[0] for p in f), min(p[1] for p in f)); o = (fold(c[0] * scale, (x1 - x0) * .5), fold(c[1] * scale, (y1 - y0) * .5)); q.t.append([((x0 + clamp(o[0] + (p[0] - c[0]) * scale, 0, x1 - x0)) / 512, (y0 + clamp(o[1] + (p[1] - c[1]) * scale, 0, y1 - y0)) / 512) for p in f])
    q.c = [[(.5 * T[0], .5 * T[1], .5 * T[2], a)] * len(f) for f in q.f]; return q


def stick():
    """9 cm, 1.4 cm thick, a little thinner at the far end; +x is the end that writes: worn slanted, its edge crumbled."""
    n = 16; R = .0070; L = .045; P = Part(); r = rnd(4); crumb = [r.uniform(0, 1) ** 2 for _ in range(n)]; ring = []
    def add(fn): ring.append(len(P.v)); P.v += [V(*fn(2 * math.pi * k / n, k)) for k in range(n)]
    flat = lambda a, k, x, s: (x, R * s * math.cos(a), R + R * s * math.sin(a))
    add(lambda a, k: flat(a, k, -L + .0004 * crumb[k], .72)); add(lambda a, k: flat(a, k, -L + .0010 + .0010 * crumb[(k * 3) % n], .93 - .05 * crumb[(k * 5) % n]))
    for x, s in ((-L + .0035, .985), (-.012, .992), (.018, 1.0)): add(lambda a, k: flat(a, k, x, s * (1 + .006 * nz((x * 60, math.cos(a), math.sin(a)), 1.5))))
    slant = lambda a, s: L - .0008 - .0115 * (.5 + .5 * s * math.sin(a)) - .0020 * (s * math.cos(a)) ** 2      # the worn face looks up and forward
    add(lambda a, k: flat(a, k, slant(a, 1) - .0026 - .0016 * crumb[k], 1.0)); add(lambda a, k: flat(a, k, slant(a, .93) - .0006 * crumb[(k * 7) % n], .93 - .07 * crumb[(k * 3) % n])); add(lambda a, k: flat(a, k, slant(a, .5) + .0004 + .0003 * crumb[k], .5))
    for j in range(len(ring) - 1):
        for k in range(n):
            m = (k + 1) % n; P.f.append([ring[j] + k, ring[j] + m, ring[j + 1] + m, ring[j + 1] + k]); P.uv.append([(P.v[ring[j]].x, k * .0027), (P.v[ring[j]].x, k * .0027 + .0027), (P.v[ring[j + 1]].x, k * .0027 + .0027), (P.v[ring[j + 1]].x, k * .0027)])
    for j, x, s in ((0, -L - .0002, 1), (len(ring) - 1, slant(0, 0) + .0006, -1)):
        c = len(P.v); P.v.append(V(x, 0, R))
        for k in range(n): m = (k + 1) % n; f = [c, ring[j] + m, ring[j] + k][::s]; P.f.append(f); P.uv.append([(P.v[i].y, P.v[i].z) for i in f])
    low = min(v.z for v in P.v); P.v = [v - V(0, 0, low) for v in P.v]
    if P.volume() < 0: P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]
    q = pic(P, 'white', (1.12, 1.12, 1.12), .10, 50, 100); return [q.shade(lambda v: 1 - .05 * abs(nz((v.x * 90, v.y * 200, v.z * 200), 1.0)) - (.05 if v.x > .030 and v.z > .006 else 0))]


def eraser():
    """13 x 5 x 4 cm, felt down: five strips of felt side by side, glued under a wooden back with a groove for the fingers."""
    w = .0480; st = 5; g = .0012; z1 = .0262; base = [(-w / 2, z1)]
    for i in range(st): a = -w / 2 + w * i / st; b = a + w / st; base += [(a + (g if i else 0), .0032 if i else .0040), (a + .0022, 0), (b - .0022, 0), (b - (g if i < st - 1 else 0), .0032 if i < st - 1 else .0040)] + ([(b, .0085)] if i < st - 1 else [])
    base.append((w / 2, z1)); m = len(base); P = Part(); xs = (-.0632, -.0628, -.021, .021, .0628, .0632)
    for i, x in enumerate(xs):
        e = i in (0, 5); P.v += [V(x + (.0005 * nz((y * 200, z * 90, i), 1.0) if e else 0), y * (.985 if e else 1 + .012 * nz((x * 40, y * 30, 1), 1.0)), max(z + (.0010 if e and z < .02 else 0), 0)) for y, z in base]
    run = [0]
    for p, q in zip(base, base[1:]): run.append(run[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    for i in range(5):
        for k in range(m - 1): P.f.append([i * m + k, i * m + m + k, i * m + m + k + 1, i * m + k + 1]); P.uv.append([(xs[i], run[k]), (xs[i + 1], run[k]), (xs[i + 1], run[k + 1]), (xs[i], run[k + 1])])
    for i, s in ((0, 1), (5, -1)):      # the ends, strip by strip
        o = i * m; quads = [[0, 1, 2, 3, 4, 5]] + [[5 + 5 * (j - 1) + q for q in (0, 1, 2, 3, 4, 5)] for j in range(1, st - 1)] + [[5 + 5 * (st - 2) + q for q in range(5)] + [m - 1]] + [[0] + [5 * j for j in range(1, st)] + [m - 1]]
        for f in quads: f = f[::s]; P.f.append([o + k for k in f]); P.uv.append([base[k] for k in f])
    def out(f): a, b, c = [P.v[k] for k in f[:3]]; return (b - a).cross(c - a)
    if out(P.f[2]).z > 0: P.f[:5 * (m - 1)] = [f[::-1] for f in P.f[:5 * (m - 1)]]; P.uv[:5 * (m - 1)] = [u[::-1] for u in P.uv[:5 * (m - 1)]]
    for k in range(5 * (m - 1), len(P.f)):
        n = sum((P.v[a].cross(P.v[b]) for a, b in zip(P.f[k], P.f[k][1:] + P.f[k][:1])), Vector())
        if n.x * P.v[P.f[k][0]].x < 0: P.f[k] = P.f[k][::-1]; P.uv[k] = P.uv[k][::-1]
    felt = pic(P, 'felt', (.62, .62, .68), .05, 50, 480).shade(lambda v: (1.0 + 1.9 * clamp(1 - v.z / .009) * (.72 + .5 * nz((v.x * 45, v.y * 60, 3), 1.0))) * (.45 if .0080 < v.z < .0090 else 1))      # chalk dust in the felt's working side
    pf = [(-.0250, .0262), (-.0250, .0300), (-.0228, .0326), (-.0228, .0350), (-.0243, .0372), (-.0232, .0394), (-.0205, .0400), (.0205, .0400), (.0232, .0394), (.0243, .0372), (.0228, .0350), (.0228, .0326), (.0250, .0300), (.0250, .0262)]; xw = (-.0650, -.0640, .0640, .0650)
    W_ = Part(); n = len(pf); run = [0]
    for p, q in zip(pf, pf[1:] + pf[:1]): run.append(run[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    for i, x in enumerate(xw): s = .955 if i in (0, 3) else 1; W_.v += [V(x, y * s, .0331 + (z - .0331) * (.86 if i in (0, 3) else 1)) for y, z in pf]
    for i in range(3):
        for k in range(n): q = (k + 1) % n; W_.f.append([i * n + k, i * n + q, i * n + n + q, i * n + n + k]); W_.uv.append([(xw[i], run[k]), (xw[i], run[k + 1]), (xw[i + 1], run[k + 1]), (xw[i + 1], run[k])])
    for i, s in ((0, -1), (3, 1)): h = n // 2; f = [list(range(n))]; W_.f += [[i * n + k for k in g_][::s] for g_ in f]; W_.uv += [[pf[k] for k in g_][::s] for g_ in f]
    if W_.volume() < 0: W_.f = [f[::-1] for f in W_.f]; W_.uv = [u[::-1] for u in W_.uv]
    return [felt, pic(W_, 'plank', (.80, .72, .62), .45, 32, 1000)]


if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mat = bpy.data.materials.new('HutPlay'); obs = []
    for n, ps in (('ChalkStick', stick()), ('ChalkEraser', eraser())):
        o = finish(n, ps, bpy.context.scene.collection, mat); o.data.uv_layers.remove(o.data.uv_layers['lm']); o.data.calc_loop_triangles(); obs.append(o); v = [p.co for p in o.data.vertices]; print(n, len(o.data.loop_triangles), 'triangles', [[round(min(p[k] for p in v), 4), round(max(p[k] for p in v), 4)] for k in range(3)])
    B.export_fbx(obs, os.path.join(OUT, 'Chalk.fbx'))
    TOP = 1.006; Z = -13.000; J = {}; E = lambda x, r, t: dict(position=[round(x, 3), TOP, Z], rotY=r, tint=t)
    for n, cx, w in (('specialsBoard', -2.63, 3.0), ('leaderboard', 2.33, 2.4)):
        J[n] = dict(slateZ=-13.055, facing=[0, 0, 1], slate=dict(center=[cx, 1.851], width=w, height=1.69, bottom=TOP, top=2.695), draw=dict(center=[cx, 1.851], width=round(w - .06, 2), height=1.63),
                    tray=dict(position=[cx, TOP, Z], width=w, depth=.070, frontZ=-12.965), eraser=dict(position=[round(cx - .30, 3), TOP, Z], rotY=4), sticks=[E(cx + x, r, t) for x, r, t in ((-.12, 3, 'white'), (.02, -5, 'yellow'), (.17, 7, 'red'), (.31, -2, 'blue'))])
    json.dump(dict(about='Blackboards on the hut\'s back wall, hut-local metres as in hut_play.json. slate: visible dark face inside the frame, above the ledge; draw: the same, 3 cm away from the frame. tray: middle of the top of the ledge that is there already. Pivots of ChalkStick and ChalkEraser lie on the ledge; rotY turns about the height axis; the stick\'s +x end writes. Written by tools/hub_chalk.py', **J), open(os.path.join(OUT, 'chalk.json'), 'w', newline='\n'), indent=1)
    bpy.context.scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
