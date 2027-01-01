"""Everything of the board as numbers for Unity: output/school.bin (tools/SchoolBuild.cs reads it) and the picture Assets/Alpspace/Ride/School/School.png.
Meshes: name, corners, triangles, then per corner place, normal, colour (root of the linear one; alpha), two fours. Pictures: name, wide, high, four numbers a point."""
import json,struct,shutil,os; import numpy as np, build as b, mesh, rig
E_='E:/ClaudeWork/alpspace_school/out/'; ROOT='R:/UNITY/Altspace/Alpspace/'; P,pl,UV=b.P,b.pl,b.UV
out=open(ROOT+'output/school.bin','wb')
def text(s): q=s.encode(); out.write(struct.pack('<i',len(q))+q)
def put(name,p,n,c,a,u,v,t): text(name); out.write(struct.pack('<ii',len(p),len(t))); np.concatenate([p,n,np.sqrt(np.clip(c,0,1)),np.reshape(a,(-1,1)),u,v],1).astype('<f4').tofile(out); np.asarray(t).astype('<i4').tofile(out); print(name,len(p),'corners',len(t),'triangles')
V,T=b.V,b.T; z=np.zeros
out.write(struct.pack('<i',4)); put('Face',V[:,:3],V[:,3:6],V[:,6:9],V[:,17],np.c_[V[:,9:13]],V[:,13:17],T)
L=b.LV; put('Words',L[:,:3],np.tile((0,0,-1.),(len(L),1)),np.ones((len(L),3)),np.ones(len(L)),np.c_[L[:,3:5],L[:,5:7]],np.c_[L[:,7:10],z(len(L))],b.LT)
def figure(name,parts):
    off=0; A=[]; TT=[]
    for m,who in parts: A.append(np.concatenate([m['p'],m['n'],np.asarray(m['c'])[:,:3],np.c_[m['a'],m['b'],m['w'],m['l']],np.c_[m['g'],np.full(len(m['p']),who),z((len(m['p']),2))]],1)); TT.append(m['t']+off); off+=len(m['p'])
    A=np.concatenate(A); put(name,A[:,:3],A[:,3:6],A[:,6:9],np.ones(len(A)),A[:,9:13],A[:,13:17],np.concatenate(TT))
sled=dict(np.load(E_+'sled.npz')); figure('Rider',[(mesh.join(mesh.rider(),mesh.board(),mesh.skis(),mesh.extras()),0)]); figure('Crew',[(mesh.rider(1,.72),1),(mesh.rider(2,.72),2),(sled,0)])
# --- the table: where everything lies, by page, place and device
W=np.zeros((20,64,4)); W[0,:40]=0
for s,boxes in enumerate(pl['sets']): W[0,s*10:s*10+len(boxes)]=boxes
keys=[t for t in range(8) if not P['pages'][t]['vrOnly']]
for i in range(8): W[1,i]=pl['tabs']['vr'][i]
for i,t in enumerate(keys): W[1,8+t]=pl['tabs']['keys'][i]
W[1,16]=(pl['tabs']['keys'][0][2]-.016,pl['edge'],pl['bar'],0); ways=('none','up','right','down','left','sides')
for p in range(9):
    W[1,20+p]=(P['sets'][p],len(pl['sets'][P['sets'][p]]),0,0); W[1,30+p]=(*b.FAM[p],0)
    for i in range(len(pl['sets'][P['sets'][p]])):
        W[2+p,i]=UV[f'card{i}' if p==0 else f'tile{p}_{i}']
        if p: w=P['pages'][p-1]['tricks'][i]['way'] or 'none'; w='sides' if P['pages'][p-1]['id']=='off' and w=='right' else w; W[2+p,16+i,0]=ways.index(w)
for t in range(1,9): W[11,t]=UV[f'tab{t}']
for i in range(1,len(P['icons'])): W[12,i]=UV[f'icon{i}']
for k in range(2):
    for w in range(1,6): W[13,k*8+w]=UV[f'badge{k}_{ways[w]}']
    for i in range(4):
        L_=P['cardIcons'][k][i]
        for j,ic in enumerate(L_): h=(1 if len(L_)>1 else 1.28)*(.9 if len(L_)>1 else 1); W[14,k*8+i*2+j]=UV[f'icon{ic}']; W[15,k*8+i*2+j]=(pl['sets'][0][i][0]+pl['card']['well'][0]+(j-(len(L_)-1)/2)*.185,pl['sets'][0][i][1]-.035,h*.1,1)
M=np.load(E_+'motion.npz'); start={n.split('|')[0]:int(n.split('|')[2]) for n in M['names'][::-1]}; assert list(P['clips'])==list(rig.CLIPS) or set(P['clips'])==set(rig.CLIPS)
for i,n in enumerate(P['clips']): c=rig.clip(n,0); W[16,i]=(start[n],len(c['people']),dict(board=1,skis=2,sled=3)[c['gear']],c['num'])
crew=[i for i,n in enumerate(P['clips']) if rig.clip(n,0)['gear']=='sled']; print('sled movements',crew,'of',len(P['clips']))
W[17,0]=(*pl['picture'],); W[17,1]=(b.cx0,b.cx1,b.pl['caption'][0],b.pl['landed'][0])
out.write(struct.pack('<i',2))
for n,a in(('Table',W),('Motion',M['table'].astype('f4'))): text(n); out.write(struct.pack('<ii',a.shape[1],a.shape[0])); a.astype('<f4').tofile(out); print(n,a.shape)
out.close(); os.makedirs(ROOT+'Assets/Alpspace/Ride/School',exist_ok=True); shutil.copy(E_+'School.png',ROOT+'Assets/Alpspace/Ride/School/School.png')
json.dump(dict(note='tools/school/pack.py from plan() in page/src/school.ts: places on the board, metres right and up from its middle',plan=pl,texts=pl['texts'],crew=crew[0]),open(ROOT+'Assets/Alpspace/Ride/School/school.json','w'),indent=1)
