"""The movements as the table the vertex shader reads: per clip 25 rows, per joint 2 texels (turn as quaternion; place, size), slot 14: down and wind, slot 15: relief, room, resting moment, extra. -> out/motion.npz. Checks the table against the sums at moments between the rows."""
import sys; sys.path.insert(0,'R:/UNITY/Altspace/Alpspace/tools'); import numpy as np, rig, mesh, uber_props as U
E_='E:/ClaudeWork/alpspace_school/out/'; N=25; HALF=.0185
def quat(R):
    w=np.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2; x=np.sqrt(max(0,1+R[0,0]-R[1,1]-R[2,2]))/2; y=np.sqrt(max(0,1-R[0,0]+R[1,1]-R[2,2]))/2; z=np.sqrt(max(0,1-R[0,0]-R[1,1]+R[2,2]))/2; q=[x,y,z,w]; k=int(np.argmax(q))
    f=[lambda:(x,(R[0,1]+R[1,0])/4/x,(R[0,2]+R[2,0])/4/x,(R[2,1]-R[1,2])/4/x),lambda:((R[0,1]+R[1,0])/4/y,y,(R[1,2]+R[2,1])/4/y,(R[0,2]-R[2,0])/4/y),lambda:((R[0,2]+R[2,0])/4/z,(R[1,2]+R[2,1])/4/z,z,(R[1,0]-R[0,1])/4/z),lambda:((R[2,1]-R[1,2])/4/w,(R[0,2]-R[2,0])/4/w,(R[1,0]-R[0,1])/4/w,w)][k](); return np.array(f)
def parts(name):
    c=rig.clip(name,0); out=[(mesh.join(mesh.rider(),mesh.board(),mesh.skis(),mesh.extras()) if i==0 else mesh.rider(i,.72),i) for i in range(len(c['people']))]
    if c['gear']=='sled': out.append((SLED,0))
    return out
SLED=dict(np.load(E_+'sled.npz')); P={k:v() for k,v in U.MESHES.items()}; _R={}
def relief(name):
    """how much the depth is pressed together in this movement: straight, so that what lies on something stays on it, and the deepest point just fits into the picture"""
    if name not in _R:
        z=.2; ps=parts(name)
        for s in np.linspace(0,1,N):
            c=rig.clip(name,s)
            for m,w in ps: p,_,h=mesh.spread(name,m,s,w); z=max(z,np.abs(p[~h][:,2]).max())
            if c['num'] in P and c['num']!=4: q=P[c['num']]; B=rig.bones(c)[0][12]; z=max(z,np.abs((rig.H.prop(q[0],q[3],q[4],q[5],c['num'],s,own=0.,skis=0.,wind=rig.wind(c),down=rig.down(c),room=9.)@B[0].T*B[2]+B[1])[:,2]).max())
        _R[name]=HALF/z
    return _R[name]
if __name__=='__main__':
    rows=[]; start={}; worst=0
    def table(name,who):
        last=None; out=np.zeros((N,32,4))
        for i in range(N):
            c=rig.clip(name,i/(N-1)); B=rig.bones(c)[who]; q=np.array([quat(np.asarray(b[0])) for b in B])
            if last is not None: q*=np.where((q*last).sum(1)<0,-1,1)[:,None]
            last=q; out[i,0:28:2]=q; out[i,1:28:2,:3]=[b[1] for b in B]; out[i,1:28:2,3]=[b[2] for b in B]; out[i,28,:3]=rig.down(c); out[i,28,3]=np.ravel(rig.wind(c))[0] if np.ndim(rig.wind(c)) else rig.wind(c); out[i,30]=(relief(name),9. if c['num']!=4 else 1.,rig.key(name),c['extra'])
        return out
    dets=set()
    for name in rig.CLIPS:
        for who in range(len(rig.clip(name,0)['people'])): start[(name,who)]=len(rows)*N; rows.append(table(name,who))
    T=np.concatenate(rows).astype('f2'); np.savez(E_+'motion.npz',table=T,names=np.array([f'{a}|{b}|{v}' for (a,b),v in start.items()])); print('table',T.shape,T.nbytes//1024,'KB'); import zlib; print('packed',len(zlib.compress(T.tobytes(),9))//1024,'KB')
    def turn(q): x,y,z,w=q.T; return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],1).reshape(-1,3,3)
    bad={}
    for (name,who),r in start.items():
        for s in(.11,.19,.31,.43,.57,.69,.83,.94):
            f=s*(N-1); i=int(f); k=f-i; row=T[r+i].astype(float)*(1-k)+T[r+i+1].astype(float)*k; q=row[0:28:2]; q=q/np.linalg.norm(q,axis=1,keepdims=True); R=turn(q); X=row[1:28:2]; B=rig.bones(rig.clip(name,s))[who]
            pts=np.array(((0,0,.0),(0,0,-.3),(.0,.1,.1))); e=max(np.abs((pts@R[j].T*X[j,3]+X[j,:3])-(pts@np.asarray(B[j][0]).T*B[j][2]+B[j][1])).max() for j in range(13)); bad[name]=max(bad.get(name,0),e)
    w=sorted(bad.items(),key=lambda x:-x[1])[:8]; print('furthest beside the real movement, mm:',[(a,round(1000*b,1)) for a,b in w])
