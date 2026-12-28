"""The box for the hologram cards on the round table of the hut, for Assets/Alpspace/HutPlay/CardBox.fbx: an oak tray, two packs of dark and pale glass cards in it, a brass lens
that throws the pictures, and a brass plate for the names of those who made the game. Uses places of HutPlay.png like hub_chalk.py. Pivot: middle, on the table; the plate faces +y.
bash tools/hub_run.sh hub_cards.py [folder]     CardBox.fbx (default: output)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_lib as B, hub_chalk as C
from hub_lib import *
from hub_hq import *
ROOT = C.ROOT; OUT = C.OUT; C.BOX.update(brass=(8, 8, 338, 256), cream=(395, 437, 409, 451))
oak = lambda P, t=.62: C.pic(P, 'plank', (t, t * .90, t * .80), .5, 40, 900); brass = lambda P, t=1.0, a=.96: C.pic(P, 'brass', (t, t, t), a, 40, 900); glaze = lambda P, T, a=.5, ang=40: C.pic(P, 'white', T, a, ang, 100)
def ring(outer, inner, z0, z1, c):
    """a frame round a rectangle: outer and inner half sizes, chamfered at the top"""
    P = Part(); rows = [(outer, z0), (outer, z1 - c), ((outer[0] - c, outer[1] - c), z1), ((inner[0] + c, inner[1] + c), z1), (inner, z1 - c), (inner, z0)]
    for (w, d), z in rows: P.v += [V(x * w, y * d, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for j in range(5):
        for k in range(4):
            m = (k + 1) % 4; f = [j * 4 + k, j * 4 + m, j * 4 + 4 + m, j * 4 + 4 + k]; P.f.append(f); a, b = P.v[f[0]], P.v[f[1]]; run = (P.v[f[3]] - a).length; L = (b - a).length; e = (P.v[f[2]] - P.v[f[3]]).length; o = (L - e) / 2; P.uv.append([(0, 0), (L, 0), (L - o, run), (o, run)])
    return P
def pack(x, T, seed):
    r = rnd(seed); q = []; z = .0075
    for i in range(9): h = r.uniform(.0014, .0024); q.append(glaze(rbox(.058, .083, h, .0005).rot('Z', r.gauss(0, 1.4)).mv(x + r.gauss(0, .0006), .012 + r.gauss(0, .0008), z), tuple(c * r.uniform(.85, 1.1) for c in T), .75)); z += h + .0002
    return q
def box():
    q = [oak(ring((.118, .072), (.108, .062), 0, .026, .0025)), oak(rbox(.217, .125, .0070, .0004), .42), brass(ring((.1075, .0615), (.1050, .0590), .0072, .0095, .0006))]
    q += pack(.060, (.10, .10, .16), 1) + pack(-.008, (.86, .98, 1.10), 2)
    q.append(brass(lathe([(.0300, .0072), (.0305, .0130), (.0285, .0200), (.0262, .0235), (.0240, .0240), (.0232, .0215), (.0215, .0205)], 28.0).mv(-.072, .012, 0))); q.append(brass(lathe([(.0325, .0072), (.0330, .0085), (.0312, .0100)], 28.0).mv(-.072, .012, 0), .8))
    q.append(glaze(lathe([(.0216, .0200), (.0200, .0250), (.0150, .0292), (.0080, .0314), (0, .0320)], 24.0).mv(-.072, .012, 0), (.16, .95, 1.25), .85, 80))      # the lens
    q.append(brass(rbox(.204, .046, .0032, .0008).rot('X', -35).mv(0, .093, .0155), 1.02, .82))      # the plate leaning on the front
    return q
if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mat = bpy.data.materials.new('HutPlay'); o = finish('CardBox', box(), bpy.context.scene.collection, mat); o.data.uv_layers.remove(o.data.uv_layers['lm']); o.data.calc_loop_triangles(); v = [p.co for p in o.data.vertices]
    print('CardBox', len(o.data.loop_triangles), 'triangles', [[round(min(p[k] for p in v), 4), round(max(p[k] for p in v), 4)] for k in range(3)]); B.export_fbx([o], os.path.join(OUT, 'CardBox.fbx'))
