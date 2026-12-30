"""Snowballs and what else is picked up on the way down: icons in glossy enamel with a hoop of light, snowmen, a bubble, the snow on the goggles.
Colour is in the corners (linear); its alpha says what it is: 1 glows by itself, .5 enamel, .25 dull (wood, felt, coal), 0 snow. Shader: Alpspace/Item.
bash tools/hub_run.sh snow_items.py   -> Assets/Alpspace/Snow/Snow.fbx, output/snow/*.png"""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector, noise
import hub_lib as B
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'Assets', 'Alpspace', 'Snow'); os.makedirs(OUT, exist_ok=True)
V = Vector; T = Matrix.Translation; R = lambda ax, d: Matrix.Rotation(math.radians(d), 4, ax); S = lambda x, y=None, z=None: Matrix.Diagonal((x, y or x, z or x, 1))
GLOW, SHINY, DULL, SNOW = 1, .5, .25, 0
WHITE = (.90, .95, 1.0); COAL = (.012, .012, .016)


class Thing:
    """bmesh pieces in Blender axes (z up, front towards -y), each with one colour or a function of the place."""
    def __init__(s): s.v, s.f, s.c, s.smooth = [], [], [], []
    def add(s, bm, m, col, a, smooth=True, whole=False):  # whole: a face has the colour of its middle, so stripes stay sharp
        n = len(s.v); bm.verts.ensure_lookup_table(); bm.normal_update()
        for i, v in enumerate(bm.verts): v.index = i
        s.v += [m @ v.co for v in bm.verts]; flip = m.to_3x3().determinant() < 0
        for f in bm.faces:
            k = [v.index for v in f.verts]; k = k[::-1] if flip else k
            s.f.append([n + i for i in k]); s.smooth.append(smooth); mid = sum((s.v[n + i] for i in k), V()) / len(k); s.c.append([(*(col(mid if whole else s.v[n + i]) if callable(col) else col), a) for i in k])
        bm.free(); return s
    def make(s, name, angle=38):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.polygons.foreach_set('use_smooth', s.smooth); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        i = 0
        for f in s.c:
            for q in f: c.data[i].color = q; i += 1
        uv = me.uv_layers.new(name='UVMap'); me.set_sharp_from_angle(angle=math.radians(angle)); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def ico(sub, r, lump=0, seed=0, freq=2.2, flat=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); n = noise.noise(d * freq + V((seed * 7.3, 1.7, seed))) + .45 * noise.noise(d * freq * 2.7 + V((3, seed * 3.1, 9))); v.co = d * r * (1 + lump * n); v.co.z *= flat
    return bm
def lathe(profile, n=20):
    bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] if r > 1e-5 else [bm.verts.new((0, 0, z))] for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            q = [a[k % len(a)], a[(k + 1) % n % len(a)], b[(k + 1) % n % len(b)], b[k % len(b)]]; u = []
            for v in q:
                if v not in u: u.append(v)
            if len(u) > 2: bm.faces.new(u)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def torus(R0, r, n=40, m=8):
    bm = bmesh.new(); g = [[bm.verts.new(((R0 + r * math.cos(b)) * math.cos(a), (R0 + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in (2 * math.pi * j / m for j in range(m))] for a in (2 * math.pi * i / n for i in range(n))]
    for i in range(n):
        for j in range(m): bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][(j + 1) % m], g[i][(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def tube(path, rad, n=8):
    """A bent round bar; rad: one width or one for each point."""
    bm = bmesh.new(); P = [V(p) for p in path]; rad = [rad] * len(P) if not isinstance(rad, (list, tuple)) else rad; rings = []; up = V((.13, .31, .94))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); x = d.cross(up).normalized(); y = d.cross(x); rings.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * rad[i]) for a in (2 * math.pi * k / n for k in range(n))])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def plate(outline, depth, bevel, crown=0):
    """A flat shape (x, z) with a thickness along y, its rims rounded, its two faces domed by crown."""
    bm = bmesh.new(); n = len(outline); c = sum((V((x, 0, z)) for x, z in outline), V()) / n; rows = []
    prof = [(1 - .9 * bevel, -1), (1 - .25 * bevel, -.86), (1, -.5), (1, .5), (1 - .25 * bevel, .86), (1 - .9 * bevel, 1)]
    for f, d in prof: rows.append([bm.verts.new((c.x + (x - c.x) * f, d * depth / 2, c.z + (z - c.z) * f)) for x, z in outline])
    for a, b in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for row, d in ((rows[0], -1), (rows[-1], 1)):
        mid = [bm.verts.new((c.x + (v.co.x - c.x) * .5, v.co.y + d * crown * .8, c.z + (v.co.z - c.z) * .5)) for v in row]; top = bm.verts.new((c.x, row[0].co.y + d * crown, c.z))
        for k in range(n): bm.faces.new((row[k], row[(k + 1) % n], mid[(k + 1) % n], mid[k])); bm.faces.new((mid[k], mid[(k + 1) % n], top))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def words(text, size, depth, bevel, fine=3):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = size; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 1 if fine > 2 else 0; cu.resolution_u = fine; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(os.path.join(ROOT, 'Assets', 'ThirdParty', 'Anton', 'Anton.ttf'))
    o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bpy.data.objects.remove(o); return bm
def snow(lo, hi):  # bluer below, as snow is in the shade
    return lambda p: tuple(a + (b - a) * max(0, min(1, (p.z - lo) / (hi - lo))) for a, b in zip((.46, .62, .88), WHITE))
def coin(t, deep, rim, glow):  # a thick enamel medal behind the sign, seen from far off against white snow; its two sides are alike
    n = 48; r = .60; flat = lambda h, f: [(f * r * math.cos(2 * math.pi * k / n), f * r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    t.add(plate(flat(0, .93), .055, .03), S(1), deep, SHINY); t.add(torus(r * .97, .050, n, 10), R('X', 90), rim, SHINY)
    for sgn in (-1, 1): t.add(torus(r * .83, .012, n, 6), T((0, sgn * .030, 0)) @ R('X', 90), glow, GLOW)
    t.add(torus(r * 1.22, .024, 52, 7), R('X', 78) @ R('Y', 12), glow, GLOW)

bpy.ops.wm.read_factory_settings(use_empty=True); all_ = []
# --- the thrown ball, about as big as a fist: scaled up where it has to be seen from afar
all_.append(Thing().add(ico(3, .5, .075, 3), S(1), snow(-.5, .35), SNOW).make('SnowBall', 180))
# --- what hangs over the run, about 1.2 m across
t = Thing()
for i, (x, z, r) in enumerate(((-.185, -.135, .195), (.19, -.15, .185), (.01, .165, .205))): t.add(ico(3, r, .07, i + 1), T((x, (.02, -.03, .03)[i], z)), snow(z - r, z + r * .7), SNOW)
coin(t, (.012, .075, .42), (.72, .80, .92), (.12, .62, 1.0)); all_.append(t.make('ItemBall', 180))
t = Thing(); shape = lambda k: [(k * x, k * z) for x, z in [(0, .43), (.12, .37), (.25, .345), (.345, .35), (.35, .16), (.325, -.02), (.26, -.19), (.15, -.335), (0, -.45), (-.15, -.335), (-.26, -.19), (-.325, -.02), (-.35, .16), (-.345, .35), (-.25, .345), (-.12, .37)]]
t.add(plate(shape(.93), .15, .10, .015), S(1), (.62, .68, .76), SHINY); t.add(plate(shape(.75), .185, .10, .045), S(1), (.02, .30, .72), SHINY)
for k in range(3):
    for sgn in (-1, 1):
        m = T((0, sgn * .128, .015)) @ R('Y', 60 * k); t.add(tube([(0, 0, -.19), (0, sgn * .012, 0), (0, 0, .19)], .017, 6), m, WHITE, SHINY)
        for e in (-1, 1):
            for d in (-1, 1): t.add(tube([(0, 0, e * .10), (d * .055, 0, e * .155)], .012, 5), m, WHITE, SHINY)
coin(t, (.004, .16, .13), (.80, .84, .86), (.05, 1.0, .62)); all_.append(t.make('ItemShield', 40))
t = Thing(); lean = R('Y', 24) @ T((0, 0, .06)) @ S(.86)
body = [(0, .47), (.045, .42), (.095, .33), (.128, .22), (.142, .08), (.138, -.08), (.115, -.22), (.092, -.27), (.10, -.285), (.085, -.31), (0, -.31)]
t.add(lathe(body, 22), lean, lambda p: (.86, .88, .92) if (lean.inverted() @ p).z < .235 else (.86, .05, .03), SHINY)
t.add(torus(.133, .016, 24, 6), lean @ T((0, 0, .215)), (.95, .55, .08), SHINY); t.add(torus(.060, .017, 18, 6), lean @ T((0, -.133, .06)) @ R('X', 86), (.95, .55, .08), SHINY); t.add(ico(2, .054, 0), lean @ T((0, -.128, .06)) @ S(1, .45, 1), (.05, .42, .80), SHINY)
for k in range(3): t.add(plate([(.09, .0), (.17, -.10), (.265, -.27), (.255, -.37), (.205, -.33), (.09, -.235)], .034, .12), lean @ R('Z', 90 + 120 * k), (.86, .05, .03), SHINY)
t.add(lathe([(0, -.30), (.075, -.33), (.088, -.40), (.055, -.50), (.018, -.60), (0, -.64)], 14), lean, lambda p: (1.0, .50, .05) if (lean.inverted() @ p).z < -.36 else (1, .92, .45), GLOW)
coin(t, (.030, .022, .060), (.90, .24, .03), (1.0, .30, .03)); all_.append(t.make('ItemRocket', 40))
t = Thing(); star = [((.46 if k % 2 == 0 else .235) * math.sin(math.pi * k / 5), (.46 if k % 2 == 0 else .235) * math.cos(math.pi * k / 5)) for k in range(10)]
rounded = []
for k in range(10):
    p, a, b = V((*star[k], 0)), V((*star[k - 1], 0)), V((*star[(k + 1) % 10], 0)); w = .16 if k % 2 == 0 else .10; rounded += [tuple((p + (a - p) * w)[:2]), tuple((p + (a - p) * w * .3 + (b - p) * w * .3)[:2]), tuple((p + (b - p) * w)[:2])]
t.add(plate(rounded, .15, .16, .05), S(1), (1.0, .56, .035), SHINY)
for sgn in (-1, 1): t.add(words('x2', .34, .014, .006), R('Z', 0 if sgn < 0 else 180) @ T((0, -.133, -.02)) @ R('X', 90), (.22, .05, .02), SHINY, False)
coin(t, (.115, .010, .235), (1.0, .56, .035), (1.0, .16, .72)); all_.append(t.make('ItemDouble', 40))
# --- the mystery box, 1.1 m: a block of ice in a dark frame with brass corners, a glowing question mark on each side, snow on its lid
def block(w, d, h, bevel, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * w, v.co.y * d, v.co.z * h))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, profile=.6, affect='EDGES'); return bm
def arc(r, a, b, n=14, z=0, x=0): return [(x + r * math.cos(math.radians(a + (b - a) * k / n)), 0, z + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]
def both(t, make, m, col, a, smooth=True):  # the same on the front and on the back of a medal
    for z in (0, 180): t.add(make(), R('Z', z) @ m, col, a, smooth)
def query(s=1): return tube([(s * x, 0, s * z) for x, z in [(-.170, .150), (-.165, .215), (-.125, .275), (-.060, .312), (.010, .318), (.085, .300), (.140, .250), (.160, .180), (.145, .110), (.100, .055), (.045, .005), (.012, -.050), (.004, -.120)]], [s * q for q in (.046, .053, .056, .057, .057, .057, .057, .057, .057, .056, .055, .053, .047)], 8)
def lid(w, n=14):
    """Snow that has settled on a flat lid: one skin, thick in the middle, hanging over the edges in soft tongues."""
    bm = bmesh.new(); rows = []
    for f, z, down in ((0, .215, 0), (.30, .205, 0), (.58, .175, 0), (.80, .125, 0), (.93, .065, 0), (1.0, .0, 1), (.965, -.03, 1)):
        row = []
        for k in range(1 if f == 0 else n * 4):
            q = 2 * math.pi * k / (n * 4); d = V((math.cos(q), math.sin(q), 0)); sq = 1 / max(abs(d.x), abs(d.y)) ** .80; wave = noise.noise(d * 1.1 + V((4, 1, 7))); hang = .30 + .22 * math.sin(3 * q + 1) + .20 * math.sin(5 * q + 2.2)
            row.append(bm.verts.new((d.x * w * f * sq, d.y * w * f * sq, z * (1 + .35 * wave) + (.03 * noise.noise(d * f * 1.8 + V((1, 8, 2))) if f else 0) - down * .20 * hang)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n * 4): bm.faces.new((a[0], b[k], b[(k + 1) % (n * 4)]) if len(a) == 1 else (a[k], b[k], b[(k + 1) % (n * 4)], a[(k + 1) % (n * 4)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def ice(p):  # deep in the middle, frosted white along its edges and in a few cracks
    e = sorted((abs(p.x), abs(p.y), abs(p.z)))[1] / .47; frost = max(0, min(1, (e - .52) / .42)) ** 1.5; vein = max(0, 1 - abs(noise.noise(p * 2.7 + V((3, 9, 1)))) * 9) * .45; w = max(frost, vein); return tuple(a + (b - a) * w for a, b in zip((.012, .17, .50), (.62, .86, 1.0)))
FRAME, BRASS = (.018, .045, .13), (.95, .56, .10)
t = Thing(); core = block(.94, .94, .94, .05, 1); bmesh.ops.subdivide_edges(core, edges=[e for e in core.edges if e.calc_length() > .5], cuts=7, use_grid_fill=True); t.add(core, S(1), ice, SHINY)
for a in range(3):
    for u in (-1, 1):
        for v in (-1, 1):
            c = [0, 0, 0]; c[(a + 1) % 3], c[(a + 2) % 3] = u * .465, v * .465; s = [.13, .13, .13]; s[a] = .82; t.add(block(*s, .024, 1), T(c), FRAME, SHINY)
for x in (-1, 1):
    for y in (-1, 1):
        for z in (-1, 1): t.add(block(.205, .205, .205, .040, 1), T((x * .465, y * .465, z * .465)), BRASS, SHINY)
for k in range(4): m = R('Z', 90 * k) @ T((0, -.485, -.01)); t.add(query(), m @ T((0, 0, -.015)), (1.0, .80, .22), GLOW); t.add(ico(2, .064, 0), m @ T((.004, 0, -.250)), (1.0, .80, .22), GLOW)
t.add(lid(.555), T((0, 0, .535)), snow(.44, .72), SNOW)
all_.append(t.make('ItemBox', 40))
# --- big snowball, rolling: the ball, what it throws up, the arrows of its way
t = Thing(); down = R('Y', 24)
t.add(ico(3, .285, .07, 12), T((.10, -.03, -.01)), snow(-.28, .26), SNOW); t.add(plate([(-.50, -.035), (.50, -.035), (.47, .03), (.2, .045), (-.2, .025), (-.47, .035)], .17, .05), T((-.02, 0, -.315)) @ down @ S(.56, 1, 1), snow(-.55, -.10), SNOW)
for z, a, b in ((.20, -.36, -.10), (.09, -.45, -.20), (-.02, -.40, -.19)): both(t, lambda: tube([(a + (b - a) * k / 6, 0, 0) for k in range(7)], [.006, .014, .020, .024, .025, .024, .012], 7), T((0, -.075, z)) @ down, (.30, .80, 1.0), SHINY)
for x, z, r in ((.36, -.27, .046), (.40, -.18, .030), (.30, -.36, .034)): both(t, lambda: ico(2, r, .12, r * 99), T((x - .02, -.10, z)), snow(-.4, -.2), SNOW)
coin(t, (.03, .13, .30), (.55, .66, .84), (.30, .80, 1.0)); all_.append(t.make('ItemBig', 180))
# --- flurry: goggles with snow on the glass
t = Thing(); lens = [(.40 * math.copysign(abs(math.cos(q)) ** .62, math.cos(q)), .215 * math.copysign(abs(math.sin(q)) ** .72, math.sin(q)) - (.055 * math.exp(-(math.cos(q) / .22) ** 2) if math.sin(q) < 0 else 0) * -1) for q in (2 * math.pi * k / 36 for k in range(36))]
t.add(plate([(x * 1.0, z * 1.0) for x, z in lens], .20, .10, .01), S(1), (.86, .89, .94), SHINY); t.add(plate([(x * .84, z * .78) for x, z in lens], .235, .12, .035), S(1), lambda p: (.95, .30 + .9 * max(0, p.z + .1), .04), SHINY)
for sgn in (-1, 1): t.add(block(.17, .10, .20, .025), T((sgn * .455, 0, .01)), lambda p: (.98, .80, .10) if abs(p.z - .01) < .035 else (.10, .10, .18), DULL, True, True)
for x, z, r in ((-.27, .13, .105), (-.13, .175, .075), (.25, -.11, .10), (.12, -.15, .062), (.31, .14, .06), (-.31, -.09, .06)): both(t, lambda: ico(2, r, .12, x * 31 + z, 2.4, .8), T((x, -.115, z)) @ S(1, .5, 1), snow(z - r, z + r), SNOW)
coin(t, (.20, .03, .10), (.90, .92, .96), (1.0, .34, .55)); all_.append(t.make('ItemFlurry', 40))
# --- ice patch: a sheet of ice with its shine, and the wavy track of whoever slid on it
t = Thing(); g = random.Random(11); rim_ = [((.40 + .035 * math.sin(3 * q + 1) + .03 * math.sin(5 * q)) * math.cos(q), -.17 + (.165 + .02 * math.sin(4 * q)) * math.sin(q)) for q in (2 * math.pi * k / 40 for k in range(40))]
t.add(plate(rim_, .19, .07, .02), S(1), lambda p: (.30, .74, .96) if p.z > -.18 else (.16, .52, .86), SHINY)
for x, z, l in ((-.17, -.13, .15), (-.09, -.17, .10), (.15, -.20, .13)): both(t, lambda: tube([(-l / 2, 0, -l * .22), (0, 0, 0), (l / 2, 0, l * .22)], [.005, .014, .005], 6), T((x, -.118, z)), WHITE, SHINY)
slab = [(.33 * math.copysign(abs(math.cos(q)) ** .55, math.cos(q)), .070 * math.copysign(abs(math.sin(q)) ** .8, math.sin(q))) for q in (2 * math.pi * k / 28 for k in range(28))]
both(t, lambda: plate(slab, .045, .10, .006), T((.03, -.085, .13)) @ R('Y', -34), lambda p: (.98, .42, .05), SHINY)
for r, a, b in ((.30, 160, 215), (.37, 165, 205)): both(t, lambda: tube(arc(r, a, b, 10), [.005 + .013 * math.sin(math.pi * k / 10) for k in range(11)], 7), T((.03, -.075, .13)), WHITE, SHINY)
coin(t, (.03, .05, .22), (.42, .78, .95), (.25, .85, 1.0)); all_.append(t.make('ItemPatch', 40))
# --- tow rope: a coil with its hook
t = Thing(); ROPE = lambda p: (.98, .40, .06) if int((math.atan2(p.z - .05, p.x) + math.pi) / (2 * math.pi) * 30) % 2 else (.96, .90, .78)
for k, (r, y) in enumerate(((.185, -.040), (.185, .040), (.128, 0))): t.add(torus(r, .036, 48, 8), T((-.13, y, .17)) @ R('X', 90 + (k - 1) * 3), lambda p: (.98, .40, .06) if int((math.atan2(p.z - .17, p.x + .13) + math.pi) / (2 * math.pi) * 24) % 2 else (.96, .90, .78), DULL, True, True)
t.add(tube([(.03, 0, .10), (.07, 0, .075), (.10, 0, .05), (.12, 0, .02)], .036, 8), S(1), (.98, .40, .06), DULL)
t.add(torus(.066, .036, 20, 8), T((.135, 0, -.025)) @ R('X', 90), (.80, .84, .90), SHINY)
t.add(tube([(.135, 0, -.085), (.135, 0, -.14)] + [(.135 - .125 + .125 * math.cos(math.radians(-6 - 196 * k / 14)), 0, -.20 + .125 * math.sin(math.radians(-6 - 196 * k / 14))) for k in range(15)], [.056] * 8 + [.055, .054, .052, .049, .045, .039, .031, .021, .008], 12), S(1), (.80, .84, .90), SHINY)
coin(t, (.02, .17, .07), (.96, .66, .14), (.55, 1.0, .25)); all_.append(t.make('ItemTow', 40))
# --- storm kite: the sail and its lines, small on the medal, 4.6 m wide in the air
def sail(w, chord, high, cells=9):
    bm = bmesh.new(); rows = []
    for i in range(cells * 4 + 1):
        u = i / (cells * 4) * 2 - 1; q = u * 1.12; c = chord * (1 - .62 * abs(u) ** 2.4); puff = .5 + .5 * abs(math.sin(math.pi * i / 4)); mid = V((w / 2 * math.sin(q) / math.sin(1.12), 0, high * (math.cos(q) - math.cos(1.12)) / (1 - math.cos(1.12)))); up = V((math.sin(q), 0, math.cos(q)))
        rows.append([bm.verts.new(mid + V((0, c * a, 0)) + up * c * h * (.75 + .25 * puff)) for a, h in ((-.50, .02), (-.44, .13), (-.22, .20), (.10, .14), (.50, .0), (.10, .03), (-.22, -.02), (-.44, -.05))])
    for a, b in zip(rows, rows[1:]):
        for k in range(8): bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def cloth(w):  # broad panels, white at the front edge
    return lambda p: (.95, .96, 1.0) if abs(p.x) / w < .07 else ((.90, .06, .05) if int(abs(p.x) / w * 9 + .4) % 2 else (.98, .60, .04))
t = Thing(); t.add(sail(.80, .30, .24), T((0, -.02, .10)) @ R('X', 62), cloth(.80), SHINY, True, True)
for x, z in ((-.36, .08), (-.16, .19), (.16, .19), (.36, .08)): both(t, lambda: tube([(x, 0, z), (0, 0, -.33)], .0085, 5), T((0, -.060, 0)), WHITE, DULL)
both(t, lambda: tube([(-.13, 0, -.34), (.13, 0, -.34)], .022, 9), T((0, -.060, 0)), (.10, .11, .16), DULL)
coin(t, (.03, .24, .44), (.97, .97, 1.0), (1.0, .62, .10)); all_.append(t.make('ItemKite', 40))
t = Thing(); t.add(sail(4.6, 1.35, 1.25, 11), S(1), cloth(4.6), SHINY, True, True)
for x in (-1.9, -.75, .75, 1.9): z = 1.25 * (math.cos(math.asin(min(1, abs(x) / 2.3 * math.sin(1.12)))) - math.cos(1.12)) / (1 - math.cos(1.12)); t.add(tube([(x, -.2, z), (x * .06, 2.6, -4.6)], .012, 4), S(1), WHITE, DULL)
all_.append(t.make('Kite', 40))
# --- the patch as it lies in the snow, 3.2 m long: a thin sheet, its rim run down into the snow
bm = bmesh.new(); rows = []
for f, h in ((0, .035), (.45, .034), (.80, .030), (.95, .018), (1.0, -.05)):
    rows.append([bm.verts.new((0, 0, h))] if f == 0 else [bm.verts.new((f * (1.10 + .10 * math.sin(3 * q + 1) + .07 * math.sin(5 * q)) * math.cos(q), f * (1.60 + .13 * math.sin(2 * q) + .08 * math.sin(7 * q)) * math.sin(q), h)) for q in (2 * math.pi * k / 36 for k in range(36))])
for a, b in zip(rows, rows[1:]):
    for k in range(36): bm.faces.new((a[0], b[k], b[(k + 1) % 36]) if len(a) == 1 else (a[k], b[k], b[(k + 1) % 36], a[(k + 1) % 36]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); all_.append(Thing().add(bm, S(1), lambda p: tuple(x * (.78 + .3 * noise.noise(p * 1.9)) for x in (.22, .62, .92)), SHINY).make('Patch', 180))
# --- snowman, 1.75 m
rnd = random.Random(5); t = Thing()
for z, r, s in ((.40, .47, 1), (1.00, .335, 2), (1.44, .235, 3)): t.add(ico(3, r, .05, s, 2.0, .93), T((0, 0, z)), snow(z - r, z + r * .6), SNOW)
t.add(ico(3, .60, .10, 8, 2.5, .24), T((0, 0, .02)), snow(-.1, .12), SNOW)
felt = (.035, .032, .045); hat = T((.012, .02, 1.615)) @ R('Y', 9) @ R('X', -6)
t.add(lathe([(0, .0), (.235, .0), (.25, .012), (.235, .026), (.150, .032), (.142, .05), (.138, .20), (.150, .275), (.142, .292), (.0, .296)], 22), hat, felt, DULL); t.add(lathe([(.146, .035), (.155, .045), (.151, .085), (.142, .092)], 22), hat, (.62, .03, .04), DULL)
nose = [(0, -.21 - .0, 1.44), (0, -.30, 1.437), (0, -.40, 1.425), (.004, -.475, 1.415)]; t.add(tube(nose, [.036, .031, .019, .004], 10), S(1), (.95, .27, .02), DULL)
for x in (-.085, .085): t.add(ico(2, .029, .10, 4), T((x, -.205, 1.512)), COAL, SHINY)
for k in range(6): a = math.radians(-46 + 92 * k / 5); t.add(ico(1, .017, .1, k), T((.115 * math.sin(a), -.214 + .02 * abs(math.sin(a)), 1.395 - .058 * math.cos(a))), COAL, SHINY)
for z in (.88, 1.02, 1.14): t.add(ico(2, .031, .12, z), T((0, -.318 + .30 * max(0, abs(z - 1.0) - .02), z)), COAL, SHINY)
scarf = (.05, .22, .62); ring = [(.222 * math.cos(a), .215 * math.sin(a), 1.262 + .016 * math.sin(3 * a)) for a in (2 * math.pi * k / 26 for k in range(27))]; t.add(tube(ring, .056, 9), S(1), lambda p: scarf if int((math.atan2(p.y, p.x) + math.pi + .01) / (2 * math.pi) * 26) // 2 % 2 else (.86, .88, .92), DULL, whole=True)
for dx, ln, y in ((.10, .40, -.27), (.165, .33, -.235)):
    bm = bmesh.new(); rows = [[bm.verts.new((dx + e * .052 + .05 * k / 7, y - .085 * math.sin(k / 7 * 2.4) + f * .013, 1.24 - ln * k / 7)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in range(8)]
    for a, b in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); t.add(bm, S(1), lambda p, l=ln: scarf if int((1.24 - p.z) / l * 7) % 2 else (.86, .88, .92), DULL, whole=True)
bark = (.13, .075, .042)
for sgn in (-1, 1):
    arm = [(sgn * .29, -.02, 1.04), (sgn * .45, -.05, 1.13), (sgn * .60, -.05, 1.20 + .04 * sgn), (sgn * .76, -.09, 1.34 + .05 * sgn)]; t.add(tube(arm, [.021, .019, .016, .008], 7), S(1), bark, DULL); e = V(arm[2])
    for d in ((.10, -.06, .02), (.03, .03, .13)): t.add(tube([e, e + V((sgn * d[0], d[1], d[2]))], [.012, .005], 5), S(1), bark, DULL)
all_.append(t.make('SnowMan', 55))
# --- a bubble round whoever has a shield, one metre in radius
all_.append(Thing().add(ico(3, 1), S(1), (.3, .75, 1), GLOW).make('Bubble', 180))
# --- snow on the goggles: clumps round the edge of the view, seen from the origin along +y; the middle stays free. Alpha: which one, for its own way down
def burst(r, seed, n=30):  # a snowball that has burst on glass: domed in the middle, its rim ragged, with a few tongues thrown outwards; seen from -y
    bm = bmesh.new(); g = random.Random(seed); tongues = [(g.uniform(0, 6.283), g.uniform(.25, .6), g.uniform(.10, .22)) for _ in range(6)]; rows = []
    for f, h in ((.22, .30), (.48, .27), (.74, .17), (.93, .07), (1.0, -.02)):
        row = []
        for k in range(n):
            q = 2 * math.pi * k / n; d = V((math.cos(q), 0, math.sin(q))); out = 1 + .16 * noise.noise(d * 2.3 + V((seed, 0, 5))) + .10 * noise.noise(d * 6 + V((3, seed, 0)))
            for at, l, w in tongues: e = abs((q - at + math.pi) % (2 * math.pi) - math.pi); out += l * math.exp(-(e / w) ** 2) * max(0, f - .3)
            p = d * r * f * out; p.y = -r * h * (1 + .55 * noise.noise(d * f * 5 + V((seed * 2, 7, 1)))); row.append(bm.verts.new(p))
        rows.append(row)
    top = bm.verts.new((0, -r * .31, 0))
    for k in range(n): bm.faces.new((top, rows[0][k], rows[0][(k + 1) % n]))
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((a_[k], b_[k], b_[(k + 1) % n], a_[(k + 1) % n]))
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    return bm
t = Thing()
for i in range(15):
    a = 2 * math.pi * (i + rnd.uniform(-.35, .35)) / 15; e = math.radians(rnd.uniform(37, 50)) * (1.14 if abs(math.cos(a)) > .7 else .94); d = V((math.sin(e) * math.cos(a), math.cos(e), math.sin(e) * math.sin(a))); q = d.to_track_quat('Y', 'Z').to_matrix().to_4x4(); r = rnd.uniform(.05, .12); own = .02 + .96 * rnd.random()
    t.add(burst(r, i + 1), T(d * .82) @ q @ R('Y', rnd.uniform(0, 360)), WHITE, own)
    for j in range(5): w = rnd.uniform(0, 6.283); o = d * .82 + q.to_3x3() @ V((math.cos(w), 0, math.sin(w))) * r * rnd.uniform(1.25, 2.1); t.add(ico(1, r * rnd.uniform(.05, .14), .3, i * 7 + j), T(o) @ q @ S(1, .5, 1), WHITE, .02 + .96 * rnd.random())
all_.append(t.make('Splat', 180))
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in all_})
B.export_fbx(all_, os.path.join(OUT, 'Snow.fbx'))
# a look at them
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 1500, 620; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .48, .75, 1)
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; nt.links.new(at.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3
show = [o for o in all_ if o.name not in ('Bubble', 'Splat')]
for i, o in enumerate(show): o.data.materials.append(m); o.location = ((i - 2.5) * 1.35, 0, .9 if o.name != 'SnowMan' else 0)
for o in all_:
    if o not in show: o.hide_render = True
su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 3; su.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(su)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.location = (0, -9.2, 1.35); c.rotation_euler = (math.radians(87), 0, 0); c.data.lens = 42; sc.collection.objects.link(c); sc.camera = c
os.makedirs(os.path.join(ROOT, 'output', 'snow'), exist_ok=True); sc.render.filepath = os.path.join(ROOT, 'output', 'snow', 'models.png'); bpy.ops.render.render(write_still=True)
