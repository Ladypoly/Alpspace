"""The sled's nose was at Unity's -z. Turns its model round once: nose to +z, everything else as it was. bash tools/hub_run.sh sled_turn.py <in.fbx> <out.fbx>"""
import bpy, sys, math
from mathutils import Matrix
src, out = sys.argv[-2:]; bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
bpy.ops.import_scene.fbx(filepath=src); obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
def nose(o): m = o.matrix_world; v = [m @ q.co for q in o.data.vertices]; top = max(v, key=lambda p: p.z); return round(top.y, 3), round(top.z, 3), [round(min(p[i] for p in v), 3) for i in range(3)], [round(max(p[i] for p in v), 3) for i in range(3)]
for o in obs:
    print("before", o.name, len(o.data.vertices), nose(o)); m = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Rotation(math.pi, 4, "Z") @ m); o.matrix_world = Matrix.Identity(4); bpy.context.view_layer.update(); o.data.update(); print("after", nose(o)); o.select_set(True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
