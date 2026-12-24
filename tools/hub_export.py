"""Write the delivered FBX files from output/hub/hub.blend. One material per mesh, named like its texture; UV0 only.
Baked meshes: UV0 = atlas. Glow_, Fire_, Cloth_: UV0 = own small texture. Vertex colours only on fire (red = height) and cloth (red = 0 at the pole)."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'hub.blend')); sc = bpy.context.scene; F = {}; tot = 0
for o in list(sc.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o); continue
    a = o['atlas']; me = o.data; anim = a.startswith(('Glow', 'Fire', 'Cloth')); keep = 'src' if anim else 'bake'
    for n in [u.name for u in me.uv_layers if u.name != keep]: me.uv_layers.remove(me.uv_layers[n])
    me.uv_layers[keep].name = 'UVMap'
    if not a.startswith(('Fire', 'Cloth')):
        for n in [c.name for c in me.color_attributes]: me.color_attributes.remove(me.color_attributes[n])
    m = bpy.data.materials.get('X_' + a) or bpy.data.materials.new('X_' + a); m['final'] = a; me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    F.setdefault('HubEffects' if anim else o.name.split('_')[0], []).append(o); me.calc_loop_triangles(); tot += len(me.loop_triangles)
for m in list(bpy.data.materials):
    if 'final' not in m: bpy.data.materials.remove(m)
for m in bpy.data.materials: m.name = m['final']; del m['final']
for f, obs in sorted(F.items()): B.export_fbx(obs, os.path.join(L.OUT, f + '.fbx'))
print('EXPORTED', tot, 'triangles', sum(len(v) for v in F.values()), 'meshes', len(bpy.data.materials), 'materials')
