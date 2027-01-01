"""the game's own sled, lighter, its picture's colours on the corners -> out/sled.npz"""
import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); D='R:/UNITY/Altspace/Alpspace/Assets/Alpspace/Ride/'; bpy.ops.import_scene.fbx(filepath=D+'Sled.fbx'); o=bpy.data.objects['SledRide']; im=bpy.data.images.load(D+'Sled.png'); W,H=im.size; px=np.array(im.pixels[:]).reshape(H,W,4)
print('OUT sled has',sum(len(p.vertices)-2 for p in o.data.polygons)); bpy.context.view_layer.objects.active=o; me=o.data; c=me.color_attributes.new('C','FLOAT_COLOR','CORNER'); uv=me.uv_layers[0].data
for i in range(len(me.loops)): u=uv[i].uv; q=px[int((u.y%1)*H)%H,int((u.x%1)*W)%W,:3]; c.data[i].color=(*[v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in q],1)
n=sum(len(p.vertices)-2 for p in me.polygons); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,1500/n); t=o.modifiers.new('t','TRIANGULATE'); g=bpy.context.evaluated_depsgraph_get(); q=bpy.data.meshes.new_from_object(o.evaluated_get(g)); P=[];N=[];C=[];T=[];key={}
for f in q.polygons:
    r=[]
    for l in f.loop_indices: v=q.loops[l].vertex_index; co=q.vertices[v].co; nn=q.corner_normals[l].vector; col=q.color_attributes['C'].data[l].color; k=(v,*[round(x,1) for x in nn],*[round(x,1) for x in col[:3]]); r.append(key.setdefault(k,len(P))); (P.append((-co.x,co.y,co.z)),N.append((-nn.x,nn.y,nn.z)),C.append(tuple(col)[:3])) if key[k]==len(P) else None
    T.append(r[::-1])
k=len(P); np.savez('E:/ClaudeWork/alpspace_school/out/sled.npz',p=np.array(P),n=np.array(N),c=np.array(C),a=np.full(k,12),b=np.full(k,12),w=np.zeros(k),l=np.zeros(k),g=np.full(k,3),t=np.array(T)); print('OUT sled now',len(T),k,np.min(P,0),np.max(P,0))
