"""How far a rider reaches while tumbling: the gear's and the figure's points, measured from the middle the ride turns them about (.9 m over the board)."""
import bpy, math
for f in ("Assets/Alpspace/Ride/Gear.fbx", "Assets/Alpspace/Practice/Ghost.fbx"):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.fbx(filepath="R:/UNITY/Altspace/Alpspace/" + f)
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; lo = [min(q[i] for q in p) for i in range(3)]; hi = [max(q[i] for q in p) for i in range(3)]
        print("REACH", f.split("/")[-1], o.name, [round(a, 2) for a in lo], [round(a, 2) for a in hi], "sideways while spinning %.2f" % max(math.hypot(q.x, q.y) for q in p), "about .9 m up %.2f" % max(math.sqrt(q.x ** 2 + q.y ** 2 + (q.z - .9) ** 2) for q in p))
