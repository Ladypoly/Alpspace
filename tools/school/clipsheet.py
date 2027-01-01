"""pictures of the rider in every movement. blender -b --python clipsheet.py -- outdir size samples name@s,name,...|all     (without @: its resting moment)"""
import bpy,sys,math,os; sys.path.insert(0,'E:/ClaudeWork/alpspace_school/scripts'); import numpy as np, rig, mesh
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; OUT,SZ,N=A[0],int(A[1]),int(A[2]); WANT=rig.CLIPS if A[3]=='all' else A[3].split(','); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
m=bpy.data.materials.new('wood'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55; b.inputs['Specular IOR Level'].default_value=.35; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; r=t.nodes.new('ShaderNodeAttribute'); r.attribute_name='own'; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(70,70,9); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=4; k=t.nodes.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value=.3; k.inputs['From Max'].default_value=.7; k.inputs['To Min'].default_value=.80; k.inputs['To Max'].default_value=1.10; x=t.nodes.new('ShaderNodeVectorMath'); x.operation='SCALE'; t.links.new(r.outputs['Vector'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector']); t.links.new(n.outputs[0],k.inputs[0]); t.links.new(k.outputs[0],x.inputs['Scale']); t.links.new(at.outputs['Vector'],x.inputs[0]); t.links.new(x.outputs[0],b.inputs['Base Color'])
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=N; S.render.film_transparent=True; S.view_settings.view_transform='Khronos PBR Neutral'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.threads_mode='FIXED'; S.render.threads=4; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.85
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=rig.SIZE*2; cam.data.sensor_fit='HORIZONTAL'; cam.location=(0,-5,0); cam.rotation_euler=(math.pi/2,0,0); S.render.resolution_x=SZ*2; S.render.resolution_y=SZ
def sun(d,e,c): o=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); S.collection.objects.link(o); o.data.energy=e; o.data.color=c; o.data.angle=.08; o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
sun((-.45,-.8,.75),3.4,(1,.93,.82)); sun((.9,-.3,.2),1.3,(.65,.82,1))
def put(m_,s,name,who=0):
    p,nn,hide=mesh.spread(name,m_,s,who); t_=m_['t'][~hide[m_['t']].any(1)]; me=bpy.data.meshes.new('q'); q=p[:,[0,2,1]]; me.from_pydata(q.tolist(),[],t_[:,::-1].tolist()); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[m_['c'],np.ones(len(p))].ravel()); a=me.attributes.new('own','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',(m_['p']+m_['a'][:,None]*.37).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(nn[:,[0,2,1]].tolist()); me.materials.append(m); o=bpy.data.objects.new('q',me); S.collection.objects.link(o); return o
SLEDF='E:/ClaudeWork/alpspace_school/out/sled.npz'; sled=dict(np.load(SLEDF)) if os.path.exists(SLEDF) else None
fine=[mesh.join(mesh.rider(0,2.),mesh.board(2),mesh.skis(2),mesh.extras(2)),mesh.rider(1,2.),mesh.rider(2,2.)]
def prop(num,s,name):
    if num not in rig.M.__dict__.get('_',{}) and num not in PR: PR[num]=uber_props.MESHES[num]()
    p,t_,c,a_,b_,c_,n_=PR[num]; c0=rig.clip(name,s); B=rig.bones(c0)[0][12]; more=dict(own=0.,skis=0.,wind=rig.wind(c0),down=rig.down(c0),room=9. if num!=4 else 1.); q=rig.H.prop(p,a_,b_,c_,num,s,**more); nn=rig.H.shine(p,n_,a_,b_,c_,num,s,0.,**{k:v for k,v in more.items() if k!='own'}); f=lambda v:(v@B[0].T)
    me=bpy.data.meshes.new('q'); me.from_pydata((f(q)*B[2]+B[1])[:,[0,2,1]].tolist(),[],np.asarray(t_)[:,::-1].tolist()); k_=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); k_.data.foreach_set('color',np.c_[np.asarray(c)[:,:3],np.ones(len(p))].ravel()); a=me.attributes.new('own','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(p,float).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); v=f(nn)[:,[0,2,1]]; v=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9); me.normals_split_custom_set_from_vertices(v.tolist()); me.materials.append(m); o=bpy.data.objects.new('q',me); S.collection.objects.link(o); return o
import uber_props; PR={}
if __name__=='__main__':
    for q in WANT:
        name,_,s=q.partition('@'); s=float(s) if s else rig.key(name); c=rig.clip(name,s); made=[put(fine[i],s,name,i) for i in range(len(c['people']))]
        if sled and c['gear']=='sled': made.append(put(sled,s,name))
        if c['num']: made.append(prop(c['num'],s,name))
        S.render.filepath=f"{OUT}/{q.replace('@','_')}.png"; bpy.ops.render.render(write_still=True); print('PIC',q)
        for o in made: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
