"""power helper: the new pick-ups side by side, glowing parts lit. bash tools/hub_run.sh power_look.py -> output/power/look.png"""
import bpy, math, os
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'output', 'power')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'fbx', 'Snow.fbx')); sc = bpy.context.scene
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .28
def attr(ob): return ob.data.color_attributes[0].name
names = ['ItemBox', 'ItemBall', 'ItemShield', 'ItemRocket', 'ItemDouble', 'ItemBig', 'ItemFlurry', 'ItemPatch', 'ItemTow', 'ItemKite']; obs = {o.name: o for o in sc.objects if o.type == 'MESH'}
at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = attr(obs['ItemBox']); nt.links.new(at.outputs['Color'], b.inputs['Base Color']); nt.links.new(at.outputs['Color'], b.inputs['Emission Color'])
g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .9; nt.links.new(at.outputs['Alpha'], g.inputs[0]); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 1.1; nt.links.new(g.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs['Emission Strength'])
for n, o in obs.items():
    o.data.materials.clear(); o.data.materials.append(m); o.hide_render = n not in names
for i, n in enumerate(names):
    o = obs[n]; o.parent = None; o.location = ((i % 5 - 2) * 1.75, 0, 1.7 if i < 5 else -.1); o.rotation_euler.z += math.radians(-28 if n == 'ItemBox' else 168)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .48, .75, 1)
su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 3; su.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(su)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.location = (0, -14, 1.9); c.rotation_euler = (math.radians(85.5), 0, 0); c.data.lens = 54; sc.collection.objects.link(c); sc.camera = c
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1800, 820; sc.render.filepath = os.path.join(D, 'look.png'); bpy.ops.render.render(write_still=True)
print('SIZES', {n: tuple(round(v, 2) for v in obs[n].dimensions) for n in names + ['Kite', 'Patch']})
