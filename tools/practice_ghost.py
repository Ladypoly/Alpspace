"""The figure that shows a trick beside the ramp's board: the pace rider's shell in four poses, and one loose board. bash tools/hub_run.sh practice_ghost.py"""
from pathlib import Path
src = Path(__file__).resolve().parent / "gear_build.py"; __file__ = str(src); exec(src.read_text(encoding="utf8").split("\nCOL = [")[0])      # its mesh helper and its boards, not its export
DIR = ROOT / "Assets/Alpspace/Practice"; DIR.mkdir(exist_ok=True)
BASE = dict(hip=(-.08, .62, -.03, .125), belly=(-.03, .80, 0, .125), chest=(.05, 1.0, .03, .15), neck=(.10, 1.17, .05, .065), head=(.13, 1.33, .07, .125), top=(.13, 1.43, .07, .09), kl=(.14, .42, .27, .085), al=(-.03, .13, .28, .07), tl=(.13, .08, .30, .06), kr=(.14, .42, -.25, .085), ar=(-.03, .13, -.28, .07), tr=(.13, .08, -.30, .06),
            sl=(.05, 1.07, .22, .08), el=(.10, .90, .46, .062), hl=(.22, .92, .66, .055), sr=(.04, 1.07, -.16, .08), er=(.02, .92, -.42, .062), hr=(.14, .98, -.62, .055))
LOW = dict(hip=(-.20, .52, -.03, .125), belly=(-.10, .68, 0, .125), chest=(.06, .82, .03, .15), neck=(.17, .96, .05, .065), head=(.25, 1.09, .07, .125), top=(.27, 1.19, .07, .09), kl=(.20, .44, .27, .085), kr=(.20, .44, -.25, .085), sl=(.09, .88, .23, .08), sr=(.09, .88, -.16, .08))
POSES = dict(Ghost_Ride={}, Ghost_Grab=dict(LOW, el=(.06, 1.06, .50, .062), hl=(.02, 1.27, .72, .055), er=(.29, .56, -.13, .062), hr=(.19, .15, -.02, .055)),
             Ghost_Tail=dict(LOW, el=(.10, 1.02, .52, .062), hl=(.10, 1.16, .80, .055), er=(.12, .55, -.44, .062), hr=(.13, .19, -.66, .055)),
             Ghost_Eagle=dict(sl=(.05, 1.09, .23, .08), el=(.05, 1.11, .54, .062), hl=(.05, 1.15, .86, .055), sr=(.04, 1.09, -.17, .08), er=(.04, 1.11, -.48, .062), hr=(.04, 1.15, -.80, .055)))
LINKS = "hip-belly belly-chest chest-neck neck-head head-top hip-kl kl-al al-tl hip-kr kr-ar ar-tr chest-sl sl-el el-hl chest-sr sr-er er-hr".split()
def figure(name, change):
    J = {**BASE, **change}; names = list(J); me = bpy.data.meshes.new(name); me.from_pydata([(-J[n][0], -J[n][2], J[n][1]) for n in names], [tuple(names.index(q) for q in e.split("-")) for e in LINKS], []); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    k = o.modifiers.new("Skin", "SKIN"); k.branch_smoothing = .6
    for i, n in enumerate(names): me.skin_vertices[0].data[i].radius = (J[n][3], J[n][3])
    me.skin_vertices[0].data[0].use_root = True; o.modifiers.new("Sub", "SUBSURF").levels = 2; o.modifiers.new("Dec", "DECIMATE").ratio = .24
    for q in ("Skin", "Sub", "Dec"): bpy.ops.object.modifier_apply(modifier=q)
    bpy.ops.object.shade_smooth(); o.select_set(False); return o
objs = [figure(n, c) for n, c in POSES.items()]; m = M(); deck(m, 1.62, .345, .285, .60, .115, .017, .004, .246, rows=14, cols=2); objs.append(m.make("Ghost_Board"))
for o in objs: o.select_set(True); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles, size", [round(q, 2) for q in o.dimensions])
bpy.ops.export_scene.fbx(filepath=str(DIR / "Ghost.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
