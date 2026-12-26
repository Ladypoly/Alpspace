"""The wall of boards and skis in the hut, one mesh for each picture sheet: twelve uprights, each with a deck in front and a pair of skis behind, a block of ice
round what isn't earned yet and a badge for the one chosen. Alpspace/Rack turns, frees and pushes them; nothing else moves.
bash output/heavy.sh main blender -b --factory-startup --threads 4 --python tools/rack_build.py
Rack space: x to the viewer's left (the hut's +z), y up, z into the room; the middle of the wall is the origin. UV1: the upright's x, the design. UV2: the part."""
import sys, math
from pathlib import Path
import numpy as np
SRC = (Path(__file__).resolve().parent / "gear_build.py").read_text(encoding="utf-8")
exec(SRC[:SRC.index("\ndef board(k, name, col)")].replace("__file__", repr(str(Path(__file__).resolve()))))
MID, STEP = -4.45, .39
SLOT = [-2.235 - STEP * k for k in range(6)] + [-4.715 - STEP * k for k in range(6)]     # the hut's z of every upright, as in tools/hub_layout.py
BOARD, SKIS, ICE, BADGE = range(4)
GOLD, INK = (1.0, .62, .10, .9), (.05, .07, .20, .3)
rng = np.random.default_rng(7)


def bare(m, rows, cols, **k):
    """A deck without its underside, which only the wall would see."""
    n = len(m.f); deck(m, rows=rows, cols=cols, **k); a, b = n + rows * cols, n + 2 * rows * cols
    for q in (m.f, m.uv, m.c): del q[a:b]


def stand(m, back, d):
    """Deck space (x across, y off the deck, z along) to the wall: nose up, deck to the room, or to the wall for what hangs behind."""
    s = -1 if back else 1
    return [(-s * x, z, s * (y + d)) for x, y, z in m.v]


def ice(seed):
    """A block of clear ice: rounded outline, uneven faces on both sides, drips at the foot."""
    m = M(); r = np.random.default_rng(seed); n = 24; a = np.arange(n) / n * 2 * math.pi
    s = lambda q, p: np.sign(q) * np.abs(q) ** (2 / p)
    out = np.column_stack([s(np.cos(a), 5) * .180, s(np.sin(a), 7) * .885]); out += r.normal(0, .0035, out.shape); out[:, 0] = np.clip(out[:, 0], -.187, .187)
    foot = np.sin(a) < -.9; out[foot, 1] -= r.uniform(0, .06, foot.sum())
    ring = lambda k, z, j: np.column_stack([out * k + r.normal(0, j, out.shape), z + r.normal(0, j, n)])
    rows = [ring(1, 0, 0)]
    for sgn in (1, -1):
        P = [rows[0], ring(.985, .064 * sgn, .002), ring(np.array([.80, .945]), .094 * sgn, .0035), np.repeat([[0, 0, .100 * sgn]], n, 0)]
        m.grid(P, lambda i, k: (0, 0), (1, 1, 1, .9), wrap=True, flip=sgn < 0)
    return m


def badge():
    m = M(); disc = lambda q: np.column_stack([np.cos(q) * .062, np.sin(q) * .062]); a = -np.arange(20) / 20 * 2 * math.pi
    ring = lambda r, z: np.column_stack([np.cos(a) * r, np.sin(a) * r, np.full(20, z)])
    m.grid([ring(.056, -.006), ring(.062, .002), ring(.058, .010), ring(.050, .008)], WHITE, GOLD, wrap=True, flip=True); m.cap(ring(.050, .008), WHITE, INK, True)
    w = .0085; tick = np.array([(-.028, .004), (-.009, -.017), (.030, .024)])                    # seen from the room its x runs the other way, so mirror it
    d = [tick[1] - tick[0], tick[2] - tick[1]]; nr = [np.array([-q[1], q[0]]) / np.linalg.norm(q) * w for q in d]; k = (nr[0] + nr[1]); k = k / np.dot(k, k) * w * w * 2
    pts = [tick[0] - nr[0], tick[1] - k, tick[2] - nr[1], tick[2] + nr[1], tick[1] + k, tick[0] + nr[0]]
    f = [(-x, y, .0135) for x, y in pts]; b = len(m.v); m.v += f
    for q in ([0, 1, 4, 5], [1, 2, 3, 4]):
        m.f.append([b + i for i in q[::-1]]); m.uv.append([WHITE] * 4); m.c.append([GOLD] * 4)
    return m


def build(sheet):
    V, F, U0, U1, U2, C = [], [], [], [], [], []
    def put(m, verts, slot, design, part, uv=None):
        b = len(V); V.extend(tuple(p) for p in verts)
        for f, u, c in zip(m.f, m.uv, m.c):
            V0 = [verts[i] for i in f]; F.append([b + i for i in f]); U0.append([uv(p) for p in V0] if uv else list(u)); U1.append((slot, design)); U2.append((part, 0)); C.append([(*q, .3) if len(q) < 4 else q for q in c])
    for k in range(4):
        d = sheet * 4 + k; x = SLOT[d] - MID; u = k * .25
        at = lambda P: [(p[0] + x, p[1], p[2]) for p in P]
        m = M(); bare(m, 16, 3, length=1.62, tip=.345, waist=.285, tipz=.60, rise=.115, thick=.017, u0=u + .004, u1=u + .246); put(m, at(stand(m, False, .012)), x, d, BOARD)
        m = M()
        for s in (-1, 1): a, b = (u + .055, u + .122) if s < 0 else (u + .128, u + .195); bare(m, 14, 1, length=1.78, tip=.128, waist=.088, tipz=.70, rise=.14, thick=.02, u0=a, u1=b, x0=s * .076, tail=.45)
        put(m, at(stand(m, True, .012)), x, d, SKIS)
        m = ice(d + 3); put(m, at(m.v), x, d, ICE, uv=lambda p: (p[0] - x, p[1]))
        m = badge(); put(m, at([(a * 1.25, b * 1.25 + 1.05, c * 1.25 + .17) for a, b, c in m.v]), x, d, BADGE)
    return finish("Rack" + str(sheet), V, F, U0, U1, U2, C)


def finish(name, V, F, U0, U1, U2, C):
    me = bpy.data.meshes.new(name); me.from_pydata([(-x, -z, y) for x, y, z in V], [], [f[::-1] for f in F]); L = [me.uv_layers.new(name=n) for n in ("UVMap", "Slot", "Part")]; ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for p, a, b, c, q in zip(me.polygons, U0, U1, U2, C):
        for k, li in enumerate(p.loop_indices):
            e = len(a) - 1 - k; L[0].data[li].uv = a[e]; L[1].data[li].uv = b; L[2].data[li].uv = c; ca.data[li].color = q[e]
    me.color_attributes.active_color = ca; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); o.select_set(False); print("RACK", name, len(me.polygons), "triangles"); return o


def ring():
    """The band of light round the paddle that is on."""
    m = M(); n = 40; a = np.arange(n) / n * 2 * math.pi; q = lambda r, z: np.column_stack([np.cos(a) * r, np.sin(a) * r, np.full(n, z)])
    m.grid([q(.142, -.004), q(.150, .006), q(.142, .014), q(.133, .006)], WHITE, (1, .70, .16, .4), wrap=True); return m.make("RackRing")


def picture():
    """RackIce.png: slope of the ice's face (red, green), veins and cracks (blue), frost (alpha). Repeats without a seam."""
    n = 256; y, x = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(3)
    def noise(f, p=1.7):
        k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); w = np.where(k > 0, 1 / np.maximum(k, f) ** p, 0) * (k < 70); q = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * w)); return (q - q.mean()) / q.std()
    def cells(m, seed):
        g = np.random.default_rng(seed).random((m, 2)); wx, wy = x + noise(4, 2.4) * .018, y + noise(4, 2.4) * .018; d = np.sort(np.stack([np.hypot((wx - a + .5) % 1 - .5, (wy - b + .5) % 1 - .5) for a, b in g]), 0); return d[1] - d[0]
    h = noise(5, 2.2); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); s = 3 * max(gx.std(), gy.std())
    v = np.clip(1 - cells(9, 1) / .012, 0, 1) * np.clip(noise(3) * .5 + .55, 0, 1) + .6 * np.clip(1 - cells(30, 2) / .008, 0, 1) * np.clip(noise(3) * .6, 0, 1); f = np.clip(noise(8, 1.2) * .22 + .45, 0, 1)
    px = np.stack([np.clip(gx / s * .5 + .5, 0, 1), np.clip(gy / s * .5 + .5, 0, 1), np.clip(v, 0, 1), f], -1); im = bpy.data.images.new("RackIce", n, n, alpha=True, is_data=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(px.astype(np.float32).ravel()); im.filepath_raw = str(OUT / "RackIce.png"); im.file_format = "PNG"; im.save()


objs = [build(s) for s in range(3)] + [ring()]; picture()
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "Rack.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
