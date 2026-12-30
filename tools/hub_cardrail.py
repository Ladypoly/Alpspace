"""What holds a player's hand of hologram cards at the round table of the hut, for Assets/Alpspace/HutPlay/CardRail.fbx: a curved oak rail with a groove that glows, brass at its
ends, a frame below its middle for the button, and a turned handle on a brass bail to move it all by (four small arrows on it say so). Pivot: top of the rail's middle; the player
sits at -y. Sizes belong to HoloCards() in tools/CardBuild.cs. Uses places of HutPlay.png like hub_cards.py.
bash tools/hub_run.sh hub_cardrail.py [folder]     CardRail.fbx (default: output)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_lib as B, hub_chalk as C
from hub_lib import *
from hub_hq import *
from hub_cards import oak, brass, glaze, ring
RAIL, SPAN, ARM, DROP, NEAR, GRIP = .5156, 45.5, .080, -.126, -.030, .0145      # the rail's radius, half its angle, the bail's half width, how far down and towards the player the handle is, its thickness
def on(deg, z=0.0): a = math.radians(deg); return V(RAIL * math.sin(a), RAIL * math.cos(a) - RAIL, z)
def facing(P, up=None):      # turned the way its volume, or one direction, asks for
    n = P.volume() if up is None else sum(((P.v[f[1]] - P.v[f[0]]).cross(P.v[f[2]] - P.v[f[0]]).dot(up) for f in P.f), 0.0)
    if n < 0: P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]
    return P
def rail():
    path = [on(-SPAN + 2 * SPAN * k / 20) for k in range(21)]; w = .012
    prof = [(w, -.0135), (w, .003), (w - .002, .005), (.0056, .005), (.0046, .0040), (.0046, .0020), (-.0046, .0020), (-.0046, .0040), (-.0056, .005), (-w + .002, .005), (-w, .003), (-w, -.0135), (-w + .0035, -.017), (w - .0035, -.017)]
    q = [oak(facing(sweep(path, prof, caps=(False, False))), .66).shade(lambda p: .55 if p.z < -.0165 else 1.0)]
    q.append(glaze(facing(sweep([p + V(0, 0, .0023) for p in path], [(.0044, 0), (-.0044, 0)], open_prof=True), V(0, 0, 1)), (.20, 1.15, 1.45), .3))      # the light in the groove
    for s in (-1, 1): q.append(brass(rbox(.013, .0275, .0255, .0032).rot('Z', -s * SPAN).mv(*on(s * SPAN, -.0188))))
    return q
def grip():
    y = on(math.degrees(math.asin(ARM / RAIL))).y; q = []
    for s in (-1, 1):
        q.append(brass(rbox(.0125, .0262, .0060, .0014).rot('Z', -s * math.degrees(math.asin(ARM / RAIL))).mv(s * ARM, y, -.0205)))      # the foot under the rail
        pts = smooth_path([(s * ARM, y, -.019), (s * (ARM + .0045), y - .001, -.050), (s * (ARM + .0040), y - .010, DROP + .030), (s * (ARM - .0040), NEAR + .003, DROP + .006), (s * (ARM - .0180), NEAR, DROP)], 10); q.append(brass(facing(tube(pts, .0042, 8.0, caps=(False, False), up=(0, 1, 0)))))
    half = .0625; wood = lathe([(.0088, -half), (.0118, -half + .0015), (.0134, -half + .012), (GRIP, -.018), (GRIP, .018), (.0134, half - .012), (.0118, half - .0015), (.0088, half)], 16.0); wood.uv = [[(b, a) for a, b in f] for f in wood.uv]
    q.append(oak(wood.rot('Y', 90).mv(0, NEAR, DROP), .50))
    for s in (-1, 1): q.append(brass(lathe([(.0040, -.0022), (.0104, -.0022), (.0122, -.0008), (.0122, .0022), (.0104, .0036), (.0040, .0036)], 16.0).rot('Y', 90).mv(s * (half + .0006), NEAR, DROP)))
    # the four arrows, laid round the wood where the player looks at it
    r = GRIP + .0004; lay = lambda u, v: V(u, NEAR - r * math.cos(v / GRIP + .55), DROP + r * math.sin(v / GRIP + .55)); a, b, c, d = .0010, .0034, .0036, .0068; P = Part()
    def poly(p):
        o = len(P.v); P.v += [lay(*k) for k in p]; P.f.append([o + i for i in range(len(p))]); P.uv.append([tuple(k) for k in p])
    poly([(-a, -a), (a, -a), (a, a), (-a, a)])
    for k in range(4):
        t = lambda u, v: [(u, v), (-v, u), (-u, -v), (v, -u)][k]; poly([t(a, -a), t(b, -a), t(b, a), t(a, a)]); poly([t(b, -c * .8), t(d, 0), t(b, c * .8)])
    q.append(glaze(facing(P, V(0, -1, .5)), (1.0, .98, .90), .3)); return q
def frame():
    q = [brass(ring((.1335, .0320), (.1258, .0243), 0, .0062, .0016)), oak(rbox(.2664, .0634, .0040, .0008).mv(0, 0, -.0022), .30)]
    for p in q: p.rot('X', 55).mv(0, -.0345, -.0465)
    for s in (-1, 1): q.append(brass(facing(tube([(s * .050, -.0305, -.0452), (s * .050, -.0190, -.0320), (s * .050, -.0075, -.0160)], .0036, 6.0, caps=(False, False), up=(1, 0, 0)))))
    return q
if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mat = bpy.data.materials.new('HutPlay'); o = finish('CardRail', rail() + grip() + frame(), bpy.context.scene.collection, mat); o.data.uv_layers.remove(o.data.uv_layers['lm']); o.data.calc_loop_triangles(); v = [p.co for p in o.data.vertices]
    print('CardRail', len(o.data.loop_triangles), 'triangles', [[round(min(p[k] for p in v), 4), round(max(p[k] for p in v), 4)] for k in range(3)]); B.export_fbx([o], os.path.join(C.OUT, 'CardRail.fbx'))
