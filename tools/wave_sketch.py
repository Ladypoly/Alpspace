"""A sketch, not a model: five rideable wave walls for the Frozen Wave, drawn from the planned bends. Pictures only: output/wave_walls."""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
ROOT='R:/UNITY/Altspace/Alpspace/'; OUT=ROOT+'output/wave_walls/'
turns=json.load(open(OUT+'turns.json')); GR=.34
def head(z): return sum(math.radians(a)*(.5+.5*np.tanh(.7979*(z-c)/w)) for c,w,a in turns)
Z=np.arange(0,5400,1.); H=head(Z); CX=np.r_[0,np.cumsum((np.sin(H[1:])+np.sin(H[:-1]))/2)]; CZ=np.r_[0,np.cumsum((np.cos(H[1:])+np.cos(H[:-1]))/2)]
def frame(z): h=np.interp(z,Z,H); return np.interp(z,Z,CX),np.interp(z,Z,CZ),h
def world(z,u,y):  # blender: x, y=down the run, z up
    x,q,h=frame(z); return np.stack([x+np.cos(h)*u,q-np.sin(h)*u,-GR*z+y],-1)
S=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
rg=np.random.default_rng(4)
def nz(x,seed,scale):
    r=np.random.default_rng(seed); return sum(np.sin(np.asarray(x)/scale*f+r.uniform(0,6.3))*a for f,a in ((1,.5),(2.3,.3),(4.9,.2)))
# id: walls (from, to, outer side +1 right / -1 left), wall radius, steepest angle, lip radius and angle, view
SC={
 'swell':dict(walls=[(1408,1592,-1)],len=20,th=68,lr=3.2,la=118),
 'reef':dict(walls=[(1822,1984,1),(1996,2158,-1)],len=24,th=76,lr=3.6,la=130),
 'maelstrom':dict(walls=[(2478,2692,1)],len=30,th=84,lr=4.6,la=138,eye=True),
 'tube':dict(walls=[(3234,3426,-1)],len=24,th=80,lr=9.5,la=205),
 'edge':dict(walls=[(4350,4530,1)],len=28,th=86,lr=3.0,la=112,rail=True)}
FL=5.0; FOOT=14.
def prof(c,e,q):  # q 0 foot .. 1 top of the ridden wall, e how far it has grown: metres out, metres up, steepness. A quick foot, then a face that goes on getting steeper
    D=c['len']*(.16+.84*e); T=math.radians(c['th'])*(.17+.83*e); f=min(T,math.radians(58)); d=np.linspace(0,D,160); a=np.where(d<FOOT*f,d/FOOT,f+np.clip((d-FOOT*f)/12,0,1)*(T-f)); a=np.minimum(a,T)
    x=np.r_[0,np.cumsum((np.cos(a[1:])+np.cos(a[:-1]))/2*np.diff(d))]; y=np.r_[0,np.cumsum((np.sin(a[1:])+np.sin(a[:-1]))/2*np.diff(d))]; k=np.asarray(q)*D; return np.interp(k,d,x),np.interp(k,d,y),np.interp(k,d,a)
def bendy(z): return np.interp(z,Z[1:]-.5,np.diff(H))  # + to the right
def env(z,a,b): L=min(62,(b-a)*.34); return S(a,a+L,z)*(1-S(b-L,b,z))
def mat(name,rough,alpha=1,emit=0,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; a=n.new('ShaderNodeVertexColor'); a.layer_name='Col'
    m.node_tree.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: m.node_tree.links.new(a.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    bn=n.new('ShaderNodeBump'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.9; t.inputs['Detail'].default_value=8; c=n.new('ShaderNodeTexCoord')
    m.node_tree.links.new(c.outputs['Object'],t.inputs['Vector']); m.node_tree.links.new(t.outputs[0],bn.inputs['Height']); bn.inputs['Strength'].default_value=.35; bn.inputs['Distance'].default_value=.5; m.node_tree.links.new(bn.outputs[0],b.inputs['Normal'])
    return m
def grid(name,P,C,m,flip=False):
    n,k=P.shape[:2]; I=np.arange(n*k).reshape(n,k); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist()); col=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); col.data.foreach_set('color',np.concatenate([np.clip(C,0,1).reshape(-1,3),np.ones((n*k,1))],1).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def line(name,pts,r,c,emit=0,cyc=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.points.foreach_set('co',np.c_[pts,np.ones(len(pts))].ravel()); s.use_cyclic_u=cyc; m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit; b.inputs['Roughness'].default_value=.4; cu.materials.append(m); o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); return o
def blob(a,b,r,c):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=(a+b)/2); o=bpy.context.object; o.scale=(r,r,(b-a).length/2+r*.7); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(b-a).to_track_quat('Z','Y') if (b-a).length>.01 else (1,0,0,0); bpy.ops.object.shade_smooth()
    m=bpy.data.materials.new('b'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); o.data.materials.append(m); return o
def rider(p,fwd,up,c):
    up=(Vector(up)).normalized(); f=Vector(fwd).normalized(); r=f.cross(up).normalized(); f=up.cross(r); p=Vector(p); at=lambda a,b,h: p+f*a+r*b+up*h
    blob(at(-.75,0,.07),at(.75,0,.07),.09,(1,.35,.1)); 
    for s in (-1,1): blob(at(.28*s,0,.12),at(.24*s,.18,.5),.10,(.08,.09,.16)); blob(at(.24*s,.18,.5),at(.05*s,-.08,.88),.12,(.08,.09,.16)); blob(at(.05*s,.02,1.32),at(.55*s,.12,1.12),.07,c)
    blob(at(0,-.08,.9),at(.04,.06,1.35),.19,c); blob(at(.05,.08,1.62),at(.05,.08,1.64),.15,(.95,.75,.2))
def scene(key):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; c=SC[key]; snow=mat('snow',.55); icem=mat('ice',.18); W=c['walls']; z0,z1=W[0][0]-150,W[-1][1]+190; zz=np.arange(z0,z1,1.6)
    up=np.zeros(3)
    def height(z,u):  # the snow at u, walls and all
        y=.0022*np.minimum(np.abs(u),40)**2*1.0+.25*nz(z+u*2,3,19)
        for a,b,s in W:
            e=env(z,a,b); q=np.linspace(0,60,240); 
        return y
    E={i:env(zz,a,b) for i,(a,b,s) in enumerate(W)}
    for i,(a,b,s) in enumerate([(None,None,-1),(None,None,1)]):  # both sides of the run: q along the snow
        own=[j for j,w in enumerate(W) if w[2]==s]; e=sum((E[j] for j in own),np.zeros(len(zz))); q=np.r_[np.linspace(0,1,40)]
        o_,y_,T=[],[],np.zeros(len(zz)); qq=np.linspace(0,1,34)[1:]
        for k in range(len(zz)): x,y,t=prof(c,float(e[k]),qq); o_.append(np.r_[np.linspace(0,FL,8),FL+x]); y_.append(np.r_[np.zeros(8),y]); T[k]=t[-1]
        O,Y=np.array(o_),np.array(y_); Y=Y+.18*nz(zz[:,None]*1.+O*1.4,9,14)*S(0,6,O)
        top=(O[:,-1].copy(),Y[:,-1].copy()); f=Y/np.maximum(Y.max(),1); hi=S(.35,1,f)*e[:,None]*.85
        C=np.array([.93,.96,1.])*(1-hi[...,None])+np.array([.10,.62,.62])*hi[...,None]
        g=.5+.5*np.sin(zz[:,None]*.35+O*.3+3*nz(zz[:,None],5,30)); C=C*(1-.10*g[...,None]*hi[...,None]*3)
        P=world(np.repeat(zz[:,None],O.shape[1],1),s*O,Y); grid('ride%d'%i,P,C,snow)
        # lip, torn edge, back
        ee=np.maximum(e,0); lr=c['lr']*(.25+.75*ee)*(1+.12*nz(zz,21,26)); a1=np.radians(c['la'])*ee**.7+T*(1-ee**.7)+.16*nz(zz,31,9)*ee; A=T[:,None]+(np.maximum(a1-T,0))[:,None]*np.linspace(0,1,22)[None]
        x0=top[0][:,None]-(np.sin(T)*lr)[:,None]; y0=top[1][:,None]+(np.cos(T)*lr)[:,None]; LO,LY=x0+np.sin(A)*lr[:,None],y0-np.cos(A)*lr[:,None]
        th=(.3+1.9*ee)[:,None]*(1-.82*np.linspace(0,1,22)[None]**1.5); BO,BY=x0+np.sin(A)*(lr[:,None]+th),y0-np.cos(A)*(lr[:,None]+th)
        # keep the back on the outer side, falling away to the far snow
        hb=np.maximum(BY[:,:1],0); far=np.linspace(0,1,14)[None]; bo=BO[:,:1]+far**1.0*(26+hb*1.5+(0 if own else -8)); room=np.where(bendy(zz)*s>1e-4,.80/np.maximum(bendy(zz)*s,1e-4),1e4)[:,None]; bo=np.where(bo>room*.6,room*.6+(room*.4)*np.tanh((bo-room*.6)/(room*.4)),bo); by=BY[:,:1]*(1-S(0,1,far))+((-5 if not own else 4)+1.2*nz(zz[:,None]+far*30,41,22))*S(0,1,far)
        GO=np.concatenate([LO,BO[:,::-1],bo[:,1:]],1); GY=np.concatenate([LY,BY[:,::-1],by[:,1:]],1); k=np.concatenate([np.linspace(.0,1,22),np.linspace(1,.2,22),np.linspace(.2,0,13)])
        base=np.array([.05,.50,.53]); foam=np.array([.95,.99,1.]); fo=np.r_[S(.72,1,np.linspace(0,1,22)),S(.0,.6,np.linspace(1,0,22))*.0+.45+.5*S(.75,1,np.linspace(1,0,22)),np.linspace(.55,.95,13)][None]+.12*nz(zz[:,None]+np.arange(57)[None]*1.7,51,5); fo=np.clip(fo+(1-ee[:,None])*.9,0,1)
        CC=base*(1-fo[...,None])+foam*fo[...,None]; grid('lip%d'%i,world(np.repeat(zz[:,None],GO.shape[1],1),s*GO,GY),CC,icem)
        if own:
            for j in range(4,len(zz)-4,2):  # icicles on the lip
                if ee[j]>.3 and rg.random()<.75:
                    p=world(zz[j]+rg.uniform(-.8,.8),s*LO[j,-1],LY[j,-1]); l=lr[j]*rg.uniform(.12,.42); bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.10+.05*l,radius2=.01,depth=l,location=(p[0],p[1],p[2]-l/2+.1),rotation=(math.pi,0,0)); o=bpy.context.object; o.data.materials.append(bpy.data.materials.get('icy') or icicle())
            if c.get('rail'):
                j=ee>.5; line('rail',world(zz[j],s*(top[0][j]+.1),top[1][j]+.35),.16,(1,.78,.2),.6)
    def spot(z,s,lift,q):  # a place on the wall: q 0 foot .. 1 top
        e=sum(float(env(z,a,b)) for a,b,w in W if w==s); x,y,t=(float(v) for v in prof(c,e,max(q,0))); O=FL+x if q>0 else FL*(1+q); Y=y
        p=world(np.array(z),s*O,Y); n=(world(np.array(z),s*(O-math.sin(t)),Y+math.cos(t))-p) if q>0 else np.array([0,0,1.]); return p+n*lift,n
    def way(f,lift=.12):
        out=[]
        for z in np.arange(z0+60,z1-70,2.):
            s,q=f(z); out.append(spot(z,s,lift,q)[0])
        P=np.array(out); k=np.ones(9)/9; return np.stack([np.convolve(np.pad(P[:,i],4,'edge'),k,'valid') for i in range(3)],1)
    def low(z): 
        s=min(W,key=lambda w:abs((w[0]+w[1])/2-z))[2]; e=max(float(env(z,a,b)) for a,b,_ in W); return s,-.75+e*1.0
    def high(z):
        s=min(W,key=lambda w:abs((w[0]+w[1])/2-z))[2]; e=max(float(env(z,a,b)) for a,b,_ in W); return s,-.75+(e**.8)*1.62
    line('low',way(low),.055,(.02,.30,1),.5); line('high',way(high),.055,(1,.03,.35),.5)
    cm=bpy.data.materials.new('chev'); cm.use_nodes=True; bb=cm.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value=(1,.22,.02,1); bb.inputs['Roughness'].default_value=.6
    for a,b,s in W:
        for zc in np.arange(a+34,b-34,12.):
            t=np.linspace(0,1,15); V=[]; 
            for d in (0,2.4): V+= [spot(zc+d+(1-abs(2*q-1))*4.6,s,.30,.34+.34*q)[0].tolist() for q in t]
            me=bpy.data.meshes.new('chev'); me.from_pydata(V,[],[(k,k+1,k+16,k+15) for k in range(14)]); me.materials.append(cm); bpy.context.collection.objects.link(bpy.data.objects.new('chev',me))
    m=(W[0][0]+W[0][1])/2
    def solid(c,e):
        q=bpy.data.materials.new('s'); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e; b.inputs['Roughness'].default_value=.25; return q
    gold,box,white=solid((1,.62,.02),.9),solid((.45,.10,1),.35),solid((1,1,1),.8)
    for a,b,s in W:
        mm_=(a+b)/2
        for z in np.arange(a+36,b-34,8.):
            if abs(z-mm_)<9: continue
            p,n=spot(z,s,1.1,.87); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.55,location=p); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(gold)
        for q_ in (.72,.84,.96):
            p,n=spot(mm_+4,s,1.5,q_); bpy.ops.mesh.primitive_cube_add(size=1.9,location=p); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(n).to_track_quat('Z','Y'); o.data.materials.append(box); bv=o.modifiers.new('b','BEVEL'); bv.width=.28; bv.segments=4; bpy.ops.object.shade_smooth()
            line('ring',[np.array(p)+np.array(Vector(n).to_track_quat('Z','Y')@Vector((math.cos(k/32*2*math.pi)*1.55,math.sin(k/32*2*math.pi)*1.55,0))) for k in range(32)],.07,(1,1,1),.8,True)
    for z,f,col in ((m-12,high,(1,.05,.35)),(m-20,low,(.03,.30,1)),(m+14,low,(.1,.7,.25)),(m+34,high,(1,.6,.05))):
        s,q=f(z); p,n=spot(z,s,.0,q); p2,_=spot(z+1,*[f(z+1)[0],0.,f(z+1)[1]]); rider(p,p2-p,n+np.array([0,0,.35]),col)
    if c.get('eye'):  # the whirlpool's eye on the inside of the hairpin
        x,y,h=frame(np.array(2585.)); ce=np.array([x-math.cos(h)*35,y+math.sin(h)*35]); a=np.linspace(0,2*np.pi,90); rr=np.linspace(0,1,26); A_,R_=np.meshgrid(a,rr,indexing='ij'); rad=1.5+R_*15; zz_=-GR*2585-13*(1-R_)**1.6-GR*0+2.0-np.sin(A_)*rad*GR*.5+.7*np.sin(A_*3+R_*11)*(R_*(1-R_)*4)
        P=np.stack([ce[0]+np.cos(A_)*rad,ce[1]+np.sin(A_)*rad,zz_],-1); k=.5+.5*np.sin(A_*3+R_*11); C=np.array([.03,.42,.47])*(1-k[...,None]*.6)+np.array([.9,1,1])*k[...,None]*.6; grid('eye',P,C,icem)
    # far sea
    bpy.ops.mesh.primitive_plane_add(size=9000,location=(float(np.interp(z1,Z,CX)),float(np.interp(z1,Z,CZ)),-GR*z1-120)); o=bpy.context.object; mm=bpy.data.materials.new('sea'); mm.use_nodes=True; b=mm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.03,.16,.20,1); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.1; o.data.materials.append(mm)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(1,.80,.55,1); e[1].position=.55; e[1].color=(.13,.20,.32,1); x=e.new(.16); x.color=(.55,.58,.62,1); bg.inputs[1].default_value=.55
    return sc,spot,low,high,m,W
def icicle():
    m=bpy.data.materials.new('icy'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.65,.95,.95,1); b.inputs['Roughness'].default_value=.12; return m
def shoot(sc,name,eye,look,lens):
    cd=bpy.data.cameras.new('c'); cd.lens=lens; cd.clip_end=6000; o=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(o); o.location=eye; o.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.render.resolution_x,sc.render.resolution_y=1000,562; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.25
    sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92; sc.render.filepath=OUT+name; bpy.ops.render.render(write_still=True)
for key in (sys.argv[sys.argv.index('--')+1:] or list(SC)):
    sc,spot,low,high,m,W=scene(key); a,b,s=W[0]
    p,_=spot(m-38,*(low(m-38)[0],0,low(m-38)[1])); q,_=spot(m+14,s,0,.45); eye=p+np.array([0,0,2.3]); f=Vector(q-eye).normalized()
    if key=='tube': p,_=spot(m-52,s,2.0,.34); q,_=spot(m-4,s,3.,.55); eye=p
    if key in('maelstrom','edge'): p,_=spot(m-34,s,2.3,.62); q,_=spot(m-2,s,2.,.74); eye=p
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=3.4; sun.angle=.03; sun.color=(1,.86,.66); so=bpy.data.objects.new('sun',sun); bpy.context.collection.objects.link(so)
    inner=world(np.array(m+30.),-s*70,60.); foot,_=spot(m,s,0,.4); d=Vector(foot-inner); d=Vector((d.x+.5*(world(np.array(m+30.),0.,0.)-world(np.array(m),0.,0.))[0],d.y-60,0)); d.z=-d.length*.62; so.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    shoot(sc,key+'_eye.jpg',eye,q+np.array([0,0,1.]),17)
    mid=(W[0][0]+W[-1][1])/2; t,_=spot(mid,s,0,.2); hi=world(np.array(mid-(105 if key!='maelstrom' else 10)),-s*(62 if key not in('reef','maelstrom') else 20 if key=='reef' else 165),(74 if key not in('tube','maelstrom') else 46 if key=='tube' else 120)); shoot(sc,key+'_air.jpg',hi,t+np.array([0,0,2.]),24)
    print('done',key,flush=True)
