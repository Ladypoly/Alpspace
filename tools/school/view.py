"""The finished model as the shader draws it. blender -b --python view.py -- out.png state[@s],... [front|left|low] [width]"""
import bpy,sys,math,json; sys.path.insert(0,'E:/ClaudeWork/alpspace_school/scripts'); import numpy as np, build as b, rig, mesh, motion
from mathutils import Vector,Matrix
E_='E:/ClaudeWork/alpspace_school/'; PICZ,PICD=-.022,.019
def mats():
    def new(n):
        m=bpy.data.materials.new(n); m.use_nodes=True; m.use_backface_culling=True; t=m.node_tree; [t.nodes.remove(x) for x in list(t.nodes)]; o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); return m,t,o,e
    def attr(t,n): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a
    def vm(t,op,x,y):
        v=t.nodes.new('ShaderNodeVectorMath'); v.operation=op; t.links.new(x,v.inputs[0]); t.links.new(y,v.inputs[1]); return v.outputs[0]
    def mix(t,f,x,y):
        v=t.nodes.new('ShaderNodeMix'); v.data_type='RGBA'; t.links.new(f,v.inputs[0]); t.links.new(x,v.inputs[6]); t.links.new(y,v.inputs[7]); return v.outputs[2]
    m,t,o,e=new('face'); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(E_+'out/School.png'); i.image.alpha_mode='CHANNEL_PACKED'; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'; t.links.new(u.outputs[0],i.inputs[0]); c=attr(t,'Col'); l=attr(t,'Light'); d=attr(t,'Flag'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(d.outputs['Vector'],sp.inputs[0])
    plain=vm(t,'MULTIPLY',i.outputs[0],c.outputs['Vector']); icon=mix(t,i.outputs[1],c.outputs['Color'],i.outputs[0]); base=mix(t,sp.outputs[0],plain,icon); bw=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(base,bw.inputs[0]); dk=t.nodes.new('ShaderNodeVectorMath'); dk.operation='SCALE'; dk.inputs['Scale'].default_value=.20; cc=t.nodes.new('ShaderNodeCombineXYZ'); [t.links.new(bw.outputs[0],cc.inputs[k]) for k in range(3)]; t.links.new(cc.outputs[0],dk.inputs[0]); base=mix(t,sp.outputs[1],base,dk.outputs[0]); t.links.new(vm(t,'MULTIPLY',base,l.outputs['Vector']),e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); face=m
    m,t,o,e=new('fig'); t.links.new(vm(t,'MULTIPLY',attr(t,'Col').outputs['Vector'],attr(t,'Light').outputs['Vector']),e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); fig=m
    m,t,o,e=new('text'); m.surface_render_method='BLENDED'; im=bpy.data.images.new('font',b.FN,b.FN,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; a=b.SHEET.astype('f4')/255; im.pixels.foreach_set(np.stack([a,a,a,np.ones_like(a)],2).ravel()); im.pack(); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'; t.links.new(u.outputs[0],i.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.44; r.inputs[2].default_value=.56; t.links.new(i.outputs[0],r.inputs[0]); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(r.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(vm(t,'MULTIPLY',attr(t,'Col').outputs['Vector'],attr(t,'Light').outputs['Vector']),e.inputs[0]); t.links.new(mx.outputs[0],o.inputs[0])
    return face,fig,m
def obj(p,t,c,l,mat,uv=None,flag=None,M=Matrix()):
    me=bpy.data.meshes.new('q'); me.from_pydata(p[:,[0,2,1]].tolist(),[],t[:,::-1].tolist()); n=len(p)
    for k,v in(('Col',c),('Light',l)): a=me.attributes.new(k,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[v,np.ones(n)].ravel())
    if flag is not None: a=me.attributes.new('Flag','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',flag.ravel())
    if uv is not None: u=me.uv_layers.new(name='uv'); ix=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',ix); u.data.foreach_set('uv',uv[ix].ravel())
    me.materials.append(mat); o=bpy.data.objects.new('school',me); o.matrix_world=M; bpy.context.scene.collection.objects.link(o); return o
def figure(name,s):
    """everybody and everything in the picture at moment s: list of (points, normals, colours, triangles)"""
    import uber_props; c=rig.clip(name,s); out=[]; parts=[(mesh.join(mesh.rider(0),mesh.board(),mesh.skis(),mesh.extras()) if i==0 else mesh.rider(i,.72),i) for i in range(len(c['people']))]
    if c['gear']=='sled': parts.append((dict(np.load(E_+'out/sled.npz')),0))
    for m,w in parts: p,n,h=mesh.spread(name,m,s,w); out.append((p,n,np.asarray(m['c'])[:,:3],m['t'][~h[m['t']].any(1)]))
    num=c['num']
    if num and num in uber_props.MESHES:
        p,t,cc,a,b1,c1,n=uber_props.MESHES[num](); R,T,K=rig.bones(c)[0][12][:3]; more=dict(wind=rig.wind(c),down=rig.down(c),room=9. if num!=4 else 1.); q=rig.H.prop(p,a,b1,c1,num,s,own=0.,skis=0.,**more); nn=rig.H.shine(p,n,a,b1,c1,num,s,0.,skis=0.,**more); nn=nn@R.T; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); out.append((q@R.T*K+T,nn,np.asarray(cc)[:,:3],np.asarray(t)))
    return out
def board(state,s=None,M=Matrix(),mat=None):
    st=b.P['states'][state]; num=st['numbers']; face,fig,text=mat or mats(); L=b.look(num); T=b.T[L['on'][b.T].all(1)]; o=[obj(L['p'],T,L['c'],L['light'],face,L['uv'],np.c_[L['icon'],L['dim'],L['dim']*0],M)]; tris=len(T)
    p,c,on=b.names(num); t=b.LT[on[b.LT].all(1)]; LN=lambda p:b.light(p,np.tile((0,0,-1.),(len(p),1))); o.append(obj(p,t,c,LN(p),text,b.LV[:,3:5],None,M)); tris+=len(t)
    P=[];U=[];C=[]
    for g,u,col,z in b.lines(st['texts'],num['keys']): x0,y0,x1,y1=g; P+=[(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)]; U+=[(u[0],u[1]),(u[0],u[3]),(u[2],u[3]),(u[2],u[1])]; C+=[col]*4
    if P: P=np.array(P); k=np.arange(0,len(P),4); tt=np.concatenate([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]]); o.append(obj(P,tt,np.array(C),LN(P),text,np.array(U),None,M)); tris+=len(tt)
    name=b.P['clips'][int(num['clip'])]; s=rig.key(name) if s is None else s; cx,cy=b.pl['picture'][:2]; lim=[]
    for q,n,c,t in figure(name,s): q=q.copy(); lim.append((q[t].reshape(-1,3).min(0),q[t].reshape(-1,3).max(0))); q[:,0]=np.clip(q[:,0],-b.ow/2-.012,b.ow/2+.012); q[:,1]=np.clip(q[:,1],-b.oh/2-.012,b.oh/2+.012); q[:,0]+=cx; q[:,1]+=cy; q[:,2]=PICZ+np.clip(motion.relief(name)*q[:,2],-.0185,.0185); o.append(obj(q,t,c,b.light(q,n),fig,None,None,M)); tris+=len(t)
    a=np.min([l[0] for l in lim],0); z=np.max([l[1] for l in lim],0); w,h=b.pl['picture'][2:]; print('OUT',state,name,'triangles',tris,'figure x %.2f..%.2f of %.2f  y %.2f..%.2f of %.2f'%(a[0],z[0],w/2,a[1],z[1],h/2)); return o
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=16; S.view_settings.view_transform='Khronos PBR Neutral'; S.render.threads_mode='FIXED'; S.render.threads=4; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.48,.70,1)
    mat=mats(); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; view=A[2] if len(A)>2 else 'front'; W=int(A[3]) if len(A)>3 else 1600
    at={'front':((0,-4.3,-.15),(0,0,-.19)),'left':((-2.6,-2.2,.2),(-.3,0,-.1)),'low':((1.5,-1.5,-1.0),(.3,0,-.3))}[view]; cam.location=at[0]; cam.rotation_euler=(Vector(at[1])-Vector(at[0])).to_track_quat('-Z','Y').to_euler(); cam.data.angle=math.radians(47 if view=='front' else 52); S.render.resolution_x=W; S.render.resolution_y=round(W*.75)
    for q in A[1].split(','):
        n,_,s=q.partition('@'); o=board(n,float(s) if s else None,mat=mat); S.render.filepath=A[0].replace('#',q.replace('@','_')); bpy.ops.render.render(write_still=True); print('PIC',q)
        for x in o: me=x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me)
