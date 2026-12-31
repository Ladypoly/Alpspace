"""Planning only: what is in Gear.fbx, and the board lying in snow, for the mockups in output/designs. bash tools/hub_run.sh designs_probe.py"""
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath="R:/UNITY/Altspace/Alpspace/Assets/Alpspace/Ride/Gear.fbx")
for o in bpy.context.scene.objects:
    if o.type != "MESH": continue
    m = o.data; xs = [v.co for v in m.vertices]; f = lambda i: (round(min(c[i] for c in xs), 3), round(max(c[i] for c in xs), 3))
    us = [l.uv[:] for l in m.uv_layers[0].data]
    print(o.name, len(m.polygons), "x", f(0), "y", f(1), "z", f(2), "rot", [round(a, 2) for a in o.rotation_euler], "scale", o.scale[0], "u", round(min(u[0] for u in us), 3), round(max(u[0] for u in us), 3), [c.name for c in m.color_attributes])
print("engines", [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
