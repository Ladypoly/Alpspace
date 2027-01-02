"""The board TRICK SCHOOL for the game: one mesh for everything that is not the rider, one for the standing names. Metres on the board: x right, y up, z into it; the reader looks along z.
What a corner does is in its numbers (kind, id, q); look() is the shader's sum, here to draw and check it by. python build.py counts and checks."""
import json,math,re,random; import numpy as np
from mesh import lin,SNOW
E_='E:/ClaudeWork/alpspace_school/'; P=json.load(open(E_+'out/plan.json',encoding='utf8')); UV=json.load(open(E_+'out/uv.json')); pl=P['plan']; W,H=pl['w'],pl['h']
STILL,TILE,TAB,KEY,MARK,STEP,CARDICON,INFO,ARROW,BAR,WALL,KNOB,POINT=range(13)
NIGHT,INK,GOLD,CREAM,CAP0,CAP1,PLANK,IRON,ENAMEL=lin(24,32,58),lin(16,20,36),lin(255,196,48),lin(255,244,222),lin(34,46,84),lin(44,58,104),lin(30,40,72),lin(66,68,76),lin(186,40,32)
FAM=[lin(40,128,214),*[lin(*c) for c in((40,140,215),(240,128,24),(38,158,96),(214,52,48),(128,62,184),(236,178,28),(18,150,160),(36,58,130))]]
FRONT=(0,0,-1.)
class Board:
    def __init__(s): s.v=[]; s.t=[]
    def at(s,p,n,c,uv=None,kind=0,id=0,q=(0,0,0,0),icon=0): u=UV['white']; s.v.append((*p,*n,*c,*(uv or ((u[0]+u[2])/2,(u[1]+u[3])/2)),kind,id,*q,icon)); return len(s.v)-1
    def face(s,pts,n=None,c=NIGHT,**k):
        if n is None: a,b,d=(np.array(pts[i],float) for i in(0,1,2)); n=np.cross(b-a,d-a); n=n/np.linalg.norm(n)
        q=[s.at(p,n,c,**k) for p in pts]; s.t+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]; return q
B=Board()
def ring(r,n=3): return [(sx,sy,-sx*r+r*math.cos(a),-sy*r+r*math.sin(a)) for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for a in[(k+i/(n-1))*math.pi/2 for i in range(n)]]      # anticlockwise as read
def strip(a,b): m=len(a); B.t.extend(t for i in range(m) for t in((a[i],b[i],b[(i+1)%m]),(a[i],b[(i+1)%m],a[(i+1)%m])))
def plate(box,front,back,c,r=.026,bev=.006,kind=0,id=0,inner=None,tone=None,edge=INK,pic=None):
    """a painted board with round corners and a soft edge. kind TILE, TAB: its place comes from the table, here only how each corner lies; inner: left/right, top, bottom of its picture"""
    x,y,w,h=box; R=ring(r); S=ring(r-bev); N=[(math.copysign(1,q[0]),)for q in R]; free=kind in(TILE,TAB); m=len(R)
    def put(q,dx,z,n,c,flag=0,uv=None): sx,sy,ox,oy=q; ox-=sx*dx; oy-=sy*dx; return B.at((ox,oy,z) if free else (x+sx*w/2+ox,y+sy*h/2+oy,z),n,tone(y+sy*h/2+oy) if tone and flag!=3 else c,kind=kind,id=id,q=(sx,sy,flag,0),uv=uv)
    out=[]
    for i,q in enumerate(R): a=math.atan2(q[3]+q[1]*r,q[2]+q[0]*r); out.append((math.cos(a),math.sin(a),0))
    b0=[put(q,0,back,n,edge,3) for q,n in zip(R,out)]; b1=[put(q,0,front+bev,n,edge,3) for q,n in zip(R,out)]; c0=[put(q,0,front+bev,(n[0]*.75,n[1]*.75,-.66),c,1) for q,n in zip(R,out)]; c1=[put(q,bev,front,FRONT,c,1) for q in S]
    rev=lambda a,b:strip(b,a); rev(b1,b0); rev(c1,c0)
    if inner is None: B.t.extend((c1[0],c1[i+1],c1[i]) for i in range(1,m-1)); return
    ex,et,eb=inner; I=ring(.017); u=pic; loop=[]; p1=[]
    for sx,sy,ox,oy in I:
        e=(sx*-ex,-et if sy>0 else eb); q=(sx,sy,ox+e[0],oy+e[1]); loop.append(q)
    d=[put(q,0,front,FRONT,c,1) for q in loop]; rev(d,c1)
    for q in loop:
        if free: p1.append(put(q,0,front,FRONT,(1,1,1),2))
        else: px,py=x+q[0]*w/2+q[2],y+q[1]*h/2+q[3]; fx=(px-(x-w/2+ex))/(w-2*ex); fy=(py-(y-h/2+eb))/(h-et-eb); p1.append(put(q,0,front,FRONT,(1,1,1),2,uv=(u[0]+(u[2]-u[0])*fx,u[1]+(u[3]-u[1])*fy)))
    B.t.extend((p1[0],p1[i+1],p1[i]) for i in range(1,len(p1)-1))
def disc(r,z,n,uvbox,kind,id=0,q=(0,0,0,0),at=(0,0),sides=12,fill=.475):
    """a small round sign lying on a plate"""
    v=[]; 
    for i in range(sides): a=2*math.pi*(i+.5)/sides; c,s=math.cos(a),math.sin(a); v.append(B.at((at[0]+r*c,at[1]+r*s,z),n,(1,1,1),(uvbox[0]+(uvbox[2]-uvbox[0])*(.5+fill*c),uvbox[1]+(uvbox[3]-uvbox[1])*(.5+fill*s)) if uvbox else None,kind,id,q))
    B.t.extend((v[0],v[i+1],v[i]) for i in range(1,sides-1)); return v
def icon(x,y,h,z,uvbox,bg,kind,id=0,q=(0,0,0,0)):
    v=[B.at((x+a*h/2,y+b*h/2,z),FRONT,bg(y+b*h/2) if callable(bg) else bg,(uvbox[0] if a<0 else uvbox[2],uvbox[1] if b<0 else uvbox[3]),kind,id,(a,b,*q[2:]),1) for a,b in((-1,-1),(-1,1),(1,1),(1,-1))]; B.t.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])])
def beam(p,q,w,d,seed,bev=.008):
    """a length of the hut's timber, its long edges broken; w across, d into the board"""
    p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm(q-p); u=(q-p)/l; f=np.array((0,0,1.)); a=np.cross(f,u); rnd=random.Random(seed); o=rnd.random()*max(0,1-l/2.95); T=UV['timber']; vv=lambda k,s:T[1]+(T[3]-T[1])*(s+k)
    sec=[(-w/2+bev,-d/2),(w/2-bev,-d/2),(w/2,-d/2+bev),(w/2,d/2-bev),(w/2-bev,d/2),(-w/2+bev,d/2),(-w/2,d/2-bev),(-w/2,-d/2+bev)]; nm=[-f,a,f,-a]; run=0; base=rnd.random()*.35
    for i in range(8):
        s0,s1=sec[i],sec[(i+1)%8]; n0=nm[i//2]; n1=nm[(i//2+(i%2))%4]; k=math.dist(s0,s1)/.215; g=[]
        for end,e in((p,0),(q,1)):
            for s,n,kk in((s0,n0,run),(s1,n1,run+k)): g.append(B.at(tuple(end+a*s[0]+f*s[1]),tuple(n),(1,1,1),(o+e*l/2.95,vv((kk%.62),base*.0+.19*(seed%2)))))
        run=(run+k)%.40; B.t.extend([(g[0],g[2],g[3]),(g[0],g[3],g[1])])
    for end,sg in((p,-1),(q,1)): c=[B.at(tuple(end+a*s[0]+f*s[1]),tuple(u*sg),(.80,.66,.50),(.03+s[0]*.3,vv(.5+s[1]*2,0))) for s in sec]; B.t.extend(((c[0],c[i],c[i+1]) if sg<0 else (c[0],c[i+1],c[i])) for i in range(1,7))
def turned(prof,at,axis,c,sides,smooth=True,kind=0,cap=False):
    """turned about an axis: (r, along); the profile runs so that its outside is on its left"""
    ax=np.array(axis,float); ax/=np.linalg.norm(ax); x=np.cross(ax,(1,0,0) if abs(ax[0])<.8 else (0,1,0)); x/=np.linalg.norm(x); y=np.cross(ax,x); at=np.array(at,float); rows=[]
    for j,(r,z) in enumerate(prof):
        a,b=prof[max(0,j-1)],prof[min(len(prof)-1,j+1)]; dr,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dr,dz) or 1; rows.append([B.at(tuple(at+ax*z+(x*math.cos(t)+y*math.sin(t))*r),tuple(ax*dr/L-(x*math.cos(t)+y*math.sin(t))*dz/L),c[j] if isinstance(c,list) else c,kind=kind) for t in[2*math.pi*i/sides for i in range(sides)]])
    for a,b in zip(rows,rows[1:]): strip(a,b)
    return rows
def snow(x0,x1,z,y,d,h,seed,n=14,m=5):
    """a settled ridge of snow on an edge: rounded, uneven, closed underneath by what it lies on"""
    rnd=random.Random(seed); hs=[.75+.5*rnd.random() for _ in range(n+1)]; rows=[]
    for i in range(n+1):
        t=i/n; e=max(.0,1-abs(2*t-1)**6)**.5; rows.append([(x0+(x1-x0)*t,y+h*e*hs[i]*math.sin(math.pi*k/m)**.8-.004,z-d*(.35+.65*e)*math.cos(math.pi*k/m)*(1+.25*(hs[i]-1))) for k in range(m+1)])
    R=np.array(rows); du=np.gradient(R,axis=0); dv=np.gradient(R,axis=1); N=np.cross(dv,du); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); N*=np.sign(N[n//2,m//2,1]); ids=[[B.at(tuple(R[i,k]),tuple(N[i,k]),SNOW) for k in range(m+1)] for i in range(n+1)]
    for i in range(n):
        for k in range(m): q=(ids[i][k],ids[i][k+1],ids[i+1][k+1],ids[i+1][k]); B.t.extend([(q[0],q[1],q[2]),(q[0],q[2],q[3])])
def lump(pts,z0,z1,c,cut,kind,id=0,q=(0,0,0,0)):
    """a sawn layer: pts from left to right is its upper edge, straight below"""
    lo=min(p[1] for p in pts)-1; base=pts[0][2]; f=lambda p,z,n,c:B.at((p[0],p[1],z),n,c,kind=kind,id=id,q=q)
    for a,b in zip(pts,pts[1:]):
        v=[B.at((a[0],base,z0),FRONT,c,kind=kind,id=id,q=q),f(a,z0,FRONT,c),f(b,z0,FRONT,c),B.at((b[0],base,z0),FRONT,c,kind=kind,id=id,q=q)]; B.t.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])]); d=np.array((a[1]-b[1],b[0]-a[0],0)); d=d/np.linalg.norm(d); e=[f(a,z0,d,cut),f(a,z1,d,cut),f(b,z1,d,cut),f(b,z0,d,cut)]; B.t.extend([(e[0],e[1],e[2]),(e[0],e[2],e[3])])
def arrow(kind,cx,cy,rx,ry,a0,a1,w,z,d=.008,n=11):
    """a bent sawn arrow, thicker to its point"""
    id=P['arrows'].index(kind); pos=lambda a,k:(cx+(rx+k)*math.cos(math.radians(a)),cy+(ry+k)*math.sin(math.radians(a))); s=math.copysign(1,a1-a0); top=[];bot=[]
    for i in range(n+1): a=a0+(a1-a0)*i/n; k=w*(.28+.72*i/n)/2; top.append((*pos(a,k),i/n)); bot.append((*pos(a,-k),i/n))
    tip=(*pos(a1+s*math.degrees(w*2.0/max(rx,ry)),0),1.15); barb=((*pos(a1,w*1.25),1.02),(*pos(a1,-w*1.25),1.02)); out=top+[barb[0],tip,barb[1]]+bot[::-1]; area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(out,out[1:]+out[:1]))
    V=lambda p,z,n_,c:B.at((p[0],p[1],z),n_,c,kind=ARROW,id=id,q=(p[2],0,0,0)); tri=lambda *q:B.t.append(q if area<0 else q[::-1]); u=[V(p,z,FRONT,GOLD) for p in top]; l=[V(p,z,FRONT,GOLD) for p in bot]
    for i in range(n): tri(u[i],u[i+1],l[i+1]); tri(u[i],l[i+1],l[i])
    h=[V(p,z,FRONT,GOLD) for p in(barb[0],tip,barb[1])]; tri(*h); DG=tuple(v*.42 for v in GOLD)
    for a,b in zip(out,out[1:]+out[:1]):
        if math.dist(a[:2],b[:2])<1e-6: continue
        nn=np.array((b[1]-a[1],a[0]-b[0],0))*(1 if area>0 else -1); nn/=np.linalg.norm(nn); e=[V(a,z,nn,DG),V(b,z,nn,DG),V(b,z+d,nn,DG),V(a,z+d,nn,DG)]; tri(e[0],e[2],e[1]); tri(e[0],e[3],e[2])
# --- the big board: its painted face with the opening for the picture
ox,oy,ow,oh=pl['picture']; x0,x1,y0,y1=ox-ow/2,ox+ow/2,oy-oh/2,oy+oh/2; F=-.012; D=.062
quad=lambda xa,xb,ya,yb,z,**k:B.face([(xa,ya,z),(xa,yb,z),(xb,yb,z),(xb,ya,z)],FRONT,**k); g=UV['grain']
def grained(a,b,c,d):
    nx=max(1,round((b-a)/1.1)); 
    for i in range(nx):
        u0,u1=a+(b-a)*i/nx,a+(b-a)*(i+1)/nx; uv=[(g[0],g[1]),(g[0],g[3]),(g[2],g[3]),(g[2],g[1])] if i%2==0 else [(g[2],g[1]),(g[2],g[3]),(g[0],g[3]),(g[0],g[1])]; hh=min(1,(d-c)/.45); q=[(u0,c),(u0,d),(u1,d),(u1,c)]; v=[B.at((*p,F),FRONT,NIGHT,(w[0],g[1]+(w[1]-g[1])*hh)) for p,w in zip(q,uv)]; B.t.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])])
top=pl['tabs']['vr'][0][1]-pl['tabs']['vr'][0][3]/2-.011
grained(-W/2,W/2,top,H/2); grained(-W/2,W/2,y1,top); grained(-W/2,W/2,-H/2,y0); grained(-W/2,x0,y0,y1); grained(x1,W/2,y0,y1)
for a,b,n in(((-W/2,-H/2),(-W/2,H/2),(-1,0,0)),((W/2,H/2),(W/2,-H/2),(1,0,0)),((-W/2,H/2),(W/2,H/2),(0,1,0)),((W/2,-H/2),(-W/2,-H/2),(0,-1,0))): B.face([(*a,F),(*a,.07),(*b,.07),(*b,F)],n,INK)
def back(xa,xb,ya,yb,z,rows,seed):
    """the board seen from behind: lengths of the hut's timber on a dark ground, so nobody looks through it"""
    B.face([(xb,ya,z),(xb,yb,z),(xa,yb,z),(xa,ya,z)],(0,0,1),tuple(v*.5 for v in lin(92,64,42))); T=UV['timber']; rnd=random.Random(seed); h=(yb-ya)/rows; l=min(1,(xb-xa)/2.95)
    for i in range(rows):
        cut=xa+(xb-xa)*(.34+.32*rnd.random())
        for a,b in((xa,cut-.002),(cut+.002,xb)):
            o=rnd.random()*max(0,1-(b-a)/2.95); s=.10+.25*rnd.random(); k=.58+.26*rnd.random(); u=(T[0]+(T[2]-T[0])*o,T[0]+(T[2]-T[0])*(o+(b-a)/2.95)) if T[2]-T[0]<.99 else (o,o+(b-a)/2.95); v=(T[1]+(T[3]-T[1])*s,T[1]+(T[3]-T[1])*min(.97,s+h/.215*.62)); c=(k,k*.97,k*.93); y0_,y1_=ya+h*i+.003,ya+h*(i+1)-.003
            q=[B.at((*p,z+.006),(0,0,1),c,w) for p,w in(((b,y0_),(u[1],v[0])),((b,y1_),(u[1],v[1])),((a,y1_),(u[0],v[1])),((a,y0_),(u[0],v[0])))]; B.t.extend([(q[0],q[1],q[2]),(q[0],q[2],q[3])])
back(-W/2,W/2,-H/2,H/2,.070,9,11)
# the sign TRICK SCHOOL above (its front belongs to the hut's yard) has pointed ends and had no back at all
for (w0,ya),(w1,yb),s in(((1.175,.981),(1.250,1.147),.14),((1.250,1.153),(1.175,1.319),.24)):
    T=UV['timber']; f=lambda x,v:(T[0]+(T[2]-T[0])*(.5+x/2.95),T[1]+(T[3]-T[1])*v); q=[B.at((x,y,.034),(0,0,1),(.70,.67,.63),f(x,v)) for x,y,v in((w0,ya,s),(w1,yb,s+.5),(-w1,yb,s+.5),(-w0,ya,s))]; B.t.extend([(q[0],q[1],q[2]),(q[0],q[2],q[3])])
B.face([(1.18,.98,.0305),(1.256,1.15,.0305),(1.18,1.32,.0305),(-1.18,1.32,.0305),(-1.256,1.15,.0305),(-1.18,.98,.0305)],(0,0,1),tuple(v*.5 for v in lin(92,64,42)))
wood=lin(92,56,30)
for a,b,n in(((x0,y1),(x0,y0),(1,0,0)),((x1,y0),(x1,y1),(-1,0,0)),((x1,y1),(x0,y1),(0,-1,0)),((x0,y0),(x1,y0),(0,1,0))): v=[B.at((*p,z),n,tuple(k*s for k in wood)) for p,z,s in((a,F,1),(a,D,.5),(b,D,.5),(b,F,1))]; B.t.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])])
# the painted wall: rays from behind the ridges, darker under the frame
def clip(poly,lo,hi):
    for k,(lim,s) in enumerate(((lo,1),(hi,-1))):
        out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            ia,ib=(a[1]-lim)*s>=0,(b[1]-lim)*s>=0
            if ia: out.append(a)
            if ia!=ib: t=(lim-a[1])/(b[1]-a[1]); out.append((a[0]+(b[0]-a[0])*t,lim))
        poly=out
    return poly
c0=(ox,y0+.10); cor=sorted([math.atan2(y-c0[1],x-c0[0]) for x,y in((x1,y0),(x1,y1),(x0,y1))]); N=18
def edge(a):
    c,s=math.cos(a),math.sin(a); k=min([((x1 if c>0 else x0)-c0[0])/c if abs(c)>1e-9 else 9,((y1 if s>0 else y0)-c0[1])/s if abs(s)>1e-9 else 9]); return (c0[0]+c*k,c0[1]+s*k)
for i in range(N):
    a0,a1=math.pi*i/N,math.pi*(i+1)/N; pts=[c0,edge(a0)]+[edge(c) for c in cor if a0<c<a1]+[edge(a1)]
    for lo,hi in((y0,y1-.10),(y1-.10,y1)):
        q=clip(pts,lo,hi)
        if len(q)<3: continue
        v=[B.at((*p,D),FRONT,(1,1,1),kind=WALL,q=((.74+.34*(p[1]-y0)/oh)*(1.10 if i%2 else 1)*(.62 if p[1]>y1-1e-6 else 1),0,0,0)) for p in q]; B.t.extend((v[0],v[k+1],v[k]) for k in range(1,len(v)-1))
def ridge(z,b,amp,t,seed):
    r=random.Random(seed); n=10; pts=[(x0+ow*i/n,y0+oh*(b+amp*(.25+.75*r.random() if i%2 else .25*r.random())),y0) for i in range(n+1)]; lump(pts,z,D,(1,1,1),(1,1,1),WALL,q=(1.,t,0,0))
ridge(.058,.30,.26,.34,5); ridge(.054,.17,.20,.66,9)
lump([(x0+ow*i/12,y0+.040+.018*math.sin(i*.84+.6)+.010*math.sin(i*1.8),y0) for i in range(13)],.0,.054,lin(232,240,252),SNOW,STILL)
for a,b in(((x0-.022-.022,y1+.022),(x1+.022+.022,y1+.022)),((x0-.022-.022,y0-.022),(x1+.022+.022,y0-.022))): beam((*a,-.036),(*b,-.036),.046,.060,1 if a[1]>0 else 2)
for i,x in enumerate((x0-.022,x1+.022)): beam((x,y0,-.034),(x,y1,-.034),.044,.050,3+i)
# --- keys, tiles, the strip of the career, the words' board
for i in range(8): plate((0,0,0,0),-.036,-.008,INK,.022,.006,TAB,i+1,(.008,.008,.082))
cream=UV['white']; v=[B.at((a*.045,b,-.033),FRONT,GOLD,kind=POINT,q=(a,b,0,0)) for a,b in((-1,0),(1,0),(0,-.030))]; B.t.append((v[0],v[1],v[2]))
for i in range(10): plate((0,0,0,0),-.034,-.008,INK,.026,.007,TILE,i,(pl['edge'],pl['edge'],pl['bar']))
tone=lambda y:tuple(a+(b-a)*min(1,max(0,(y-(pl['caption'][1]-pl['caption'][3]/2))/pl['caption'][3])) for a,b in zip(CAP0,CAP1)); plate(pl['caption'],-.030,-.008,CAP0,.028,.006,tone=tone)
plate(pl['career']['box'],-.022,-.008,INK,.018,.004)
cx0,cx1,cz=pl['career']['from'],pl['career']['to'],pl['career']['box'][1]
def bar(a,b,h,z,back,c,kind):
    R=ring(h/2,4); out=[(math.cos(math.atan2(q[3]+q[1]*h/2,q[2]+q[0]*h/2)),math.sin(math.atan2(q[3]+q[1]*h/2,q[2]+q[0]*h/2)),0) for q in R]; f=lambda q,z,n,c:B.at(((a if q[0]<0 else b)+q[2],cz+q[1]*h/2+q[3],z),n,c,kind=kind,q=(q[0],q[1],q[2],0)); t=[f(q,z,FRONT,c) for q in R]; B.t.extend((t[0],t[i+1],t[i]) for i in range(1,len(t)-1)); e=[f(q,z,n,c) for q,n in zip(R,out)]; k=[f(q,back,n,tuple(v*.6 for v in c)) for q,n in zip(R,out)]; strip(k,e)
bar(cx0,cx1,.036,-.028,-.021,lin(70,82,122),STILL); bar(cx0,cx1,.037,-.034,-.021,GOLD,BAR)
disc(.027,-.040,FRONT,None,KNOB,at=(0,cz)); 
icon(cx1+.045,cz,.064,-.025,UV['lock'],INK,KNOB,1)
for i in range(10):
    for m,(r,key) in enumerate(((.040,'check'),(.056 if False else .046,'lock'),(.044,'badge'))): disc(r,-.038,FRONT,UV[key] if key!='badge' else UV['badge0_up'],MARK,i,(m,0,0,0),sides=12)
icz,ih=pl['icons']['z'],pl['icons']['h']
for i in range(4): icon(0,icz,ih,-.033,(0,0,1,1),tone,STEP,i)
disc(pl['landed'][2],-.034,FRONT,UV['check'],STEP,9,at=pl['landed'][:2])
WELL=lin(20,28,54); cards=pl['sets'][0]
for i in range(4):
    for k in range(2): icon(0,cards[i][1]+pl['card']['icon']-.0-.03,.20,-.038,(0,0,1,1),WELL,CARDICON,i*2+k)
# --- arrows of the picture: round the rider, never before the frame
A=dict(x=ox,y=oy); arrow('right',ox,oy-.05,.40,.135,-20,-142,.050,-.046); arrow('left',ox,oy-.05,.40,.135,200,322,.050,-.046)
for k,(a,b) in dict(front=((40,-30),(220,150)),back=((-38,32),(142,212))).items(): [arrow(k,ox,oy+.01,.47,.30,p,q,.052,.030) for p,q in(a,b)]
arrow('roll',ox+.36,oy,.085,.27,-90,62,.044,-.044)
# --- the plank below, hung from the lower beam
sx,sy,sw,sh=pl['steer']['box']; Z=-.034
quad(-sw/2,sw/2,sy-sh/2,sy+sh/2,Z+.0,c=PLANK); back(-sw/2,sw/2,sy-sh/2,sy+sh/2,.014,2,12)
for i,y in enumerate((sy-sh/2-.014,sy+sh/2+.014)): beam((-sw/2-.030,y,-.016),(sw/2+.030,y,-.016),.040,.074,5+i)
for i,x in enumerate((-sw/2-.004,sw/2+.004)): beam((x,sy-sh/2+.004,-.015),(x,sy+sh/2-.004,-.015),.036,.066,7+i)
for i,b in enumerate([*pl['steer']['keys'],pl['steer']['steady'],pl['steer']['radio']]):
    if i<3: continue
    plate(b,-.064,-.030,INK,.030,.008,KEY,i,(.012,.012,.092),pic=UV[f'steer{i}']); disc(.034,-.068,FRONT,UV['check'],KEY,i,(0,0,9,0),at=(b[0]+b[2]/2-.040,b[1]+b[3]/2-.040))
for i,n in enumerate(()): icon(pl['steer']['info'][i],sy+.045,.22,Z-.003,UV[f"icon{P['icons'].index(n)}"],PLANK,INFO,i)
for x in(-1.30,-.52,.52,1.30):
    a,b,c,d=x-.020,x+.020,-1.083,-.912; z=-.060; q=[(a,c),(a,d),(b,d),(b,c)]; B.face([(*p,z) for p in q],FRONT,IRON)
    for i in range(4): p,r=q[i],q[(i+1)%4]; n=np.array((p[1]-r[1],r[0]-p[0],0.))*1; n/=np.linalg.norm(n); B.face([(*p,z),(*p,z+.007),(*r,z+.007),(*r,z)],tuple(n),IRON)
    for y in(-.935,-1.060): turned([(.0005,.0075),(.007,.006),(.010,0)],(x,y,z),(0,0,-1),tuple(v*1.5 for v in IRON),6)
snow(-sw/2-.02,-.60,-.016,sy+sh/2+.034,.036,.030,3); snow(-.45,.45,-.016,sy+sh/2+.034,.036,.026,5,12); snow(.60,sw/2+.02,-.016,sy+sh/2+.034,.036,.030,8)
# --- two small barn lamps over the face, on bent pipes from the upper beam
for x in(-1.43,1.43):
    z=H/2+.055; path=[np.array((x,z+.130*(1-math.cos(a)),-.056-.20*math.sin(a))) for a in[math.pi*.62*i/5 for i in range(6)]]+[np.array((x,z+.155,-.292)),np.array((x,z+.100,-.307))]; rows=[]
    for i,p in enumerate(path): t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]; t/=np.linalg.norm(t); u=np.array((1.,0,0)); w=np.cross(t,u); rows.append([B.at(tuple(p+.008*(u*math.cos(k)+w*math.sin(k))),tuple(u*math.cos(k)+w*math.sin(k)),IRON) for k in[2*math.pi*j/6 for j in range(6)]])
    for a,b in zip(rows,rows[1:]): strip(a,b)
    turned([(.0005,.010),(.022,.008),(.028,.0)],(x,z,-.054),(0,0,-1),IRON,10); ax=(0,1,-.28); at=(x,z+.030,-.307); DARKE=tuple(v*.30 for v in ENAMEL)
    turned([(.008,.094),(.020,.084),(.030,.056),(.056,.038),(.090,.0),(.094,-.012)],at,ax,ENAMEL,12); turned([(.092,-.012),(.052,.030),(.018,.046)],at,ax,lin(255,226,160),12); turned([(.016,.030),(.025,.004),(.018,-.016),(.0005,-.022)],at,ax,lin(255,240,190),8,kind=STILL)
V=np.array([tuple(map(float,v)) for v in B.v]); T=np.array(B.t)
def _wind():
    global T
    f=np.cross(V[T[:,1],:3]-V[T[:,0],:3],V[T[:,2],:3]-V[T[:,0],:3]); k=V[T[:,0],11]; still=np.isin(k,(STILL,BAR)); flat=still&(np.linalg.norm(f,axis=1)<1e-10); turn=still&((f*V[T,3:6].mean(1)).sum(1)<0); T[turn]=T[turn][:,::-1]; T=T[~flat]
_wind()
# --- standing names: letters from the game's own font sheet
def font():
    t=open('R:/UNITY/Altspace/Alpspace/Assets/Alpspace/Fonts/Anton SDF.asset',encoding='utf8').read(); g={}
    for m in re.finditer(r'- m_Index: (\d+)\s+m_Metrics:\s+m_Width: ([-\d.]+)\s+m_Height: ([-\d.]+)\s+m_HorizontalBearingX: ([-\d.]+)\s+m_HorizontalBearingY: ([-\d.]+)\s+m_HorizontalAdvance: ([-\d.]+)\s+m_GlyphRect:\s+m_X: (\d+)\s+m_Y: (\d+)\s+m_Width: (\d+)\s+m_Height: (\d+)',t): g[int(m[1])]=[float(v) for v in m.groups()[1:]]
    u={int(a):int(b) for a,b in re.findall(r'm_Unicode: (\d+)\s+m_GlyphIndex: (\d+)',t)}; raw=re.search(r'_typelessdata: ([0-9a-f]+)',t)[1]; n=int(re.search(r'm_Width: (\d+)\s+m_Height: \d+\s+m_CompleteImageSize',t)[1]); a=np.frombuffer(bytes.fromhex(raw[:n*n*2]),'u1').reshape(n,n); return g,u,a,n
G,U,SHEET,FN=font(); PAD=7.
def letters(text,x,y,size):
    """quads of a line that starts at x, its writing line at y: corners and places in the font's sheet"""
    k=.1/72*size; out=[]
    for ch in text:
        w,h,bx,by,adv,rx,ry,rw,rh=G[U[ord(ch)]]
        if w>0: out.append(((x+(bx-PAD)*k,y+(by-h-PAD)*k,x+(bx+w+PAD)*k,y+(by+PAD)*k),((rx-PAD)/FN,(ry-PAD)/FN,(rx+rw+PAD)/FN,(ry+rh+PAD)/FN)))
        x+=adv*k
    return out,x
KINDS={'plain':0,'tab':1,'tile':2,'card':3,'steer':4,'steady':5,'radio':6}; LV=[];LT=[]
for l in P['labels']:
    size=l['cap']/(56*.1/72); wide=letters(l['text'],0,0,size)[1]; z={'tab':-.0385,'tile':-.0365,'card':-.0385,'steer':-.0665,'steady':-.0665,'radio':-.0665}.get(l['kind'],Z-.003)
    for (a,b,c,d),(u0,v0,u1,v1) in letters(l['text'],l['x']-wide/2,l['z']-l['cap']/2,size)[0]:
        n=len(LV); LV+=[(px,py,z,u,v,KINDS[l['kind']],l['page'],l['slot'],{None:-1,False:0,True:1}[l['keys']],1 if l['ink']=='gold' else 0) for px,py,u,v in((a,b,u0,v0),(a,d,u0,v1),(c,d,u1,v1),(c,b,u1,v0))]; LT+=[(n,n+1,n+2),(n,n+2,n+3)]
LV=np.array(LV,float); LT=np.array(LT)
# --- the shader's sums
UP,DOWN,SUNC,SUN=np.array((.86,.90,1.0)),np.array((.52,.50,.52)),np.array((.44,.38,.28)),np.array((-.38,.62,-.69)); SUN=SUN/np.linalg.norm(SUN)
def light(p,n):
    l=DOWN+(UP-DOWN)*(n[:,1:2]*.5+.5)+SUNC*np.maximum(0,n@SUN)[:,None]
    for x in(-1.43,1.43): d=p-np.array((x,.93,-.33)); r=(d**2).sum(1,keepdims=True); l=l+np.array((.34,.22,.09))*np.maximum(0,-(d*n).sum(1,keepdims=True))/np.sqrt(r+1e-6)/(1+r*9)
    return l
bits=lambda v,i:np.floor(v/2.**i)%2
def look(num):
    """corners as the shader sets them for these numbers: p, n, colour, uv, icon, dim, light, and which are drawn"""
    p,n,c,uv,kind,id,q,ic=V[:,:3].copy(),V[:,3:6],V[:,6:9].copy(),V[:,9:11].copy(),V[:,11].astype(int),V[:,12].astype(int),V[:,13:17],V[:,17].copy(); on=np.ones(len(V),bool); dim=np.zeros(len(V)); page,pick,keys=int(num['page']),int(num['pick']),int(num['keys']); S=pl['sets'][P['sets'][page]]; cards=page==0
    rect=lambda box,e:(box[0]-box[2]/2+e[0],box[1]-box[3]/2+e[2],box[0]+box[2]/2-e[0],box[1]+box[3]/2-e[1])
    for i in range(10):
        m=(kind==TILE)&(id==i)
        if i>=len(S): on[m]=False; on[(kind==MARK)&(id==i)]=False; continue
        b=S[i]; sel=i==pick; eb=pl['edge'] if cards else pl['bar']; p[m,0]+=b[0]+q[m,0]*b[2]/2; p[m,1]+=b[1]+q[m,1]*b[3]/2; f=q[m,2]; low=(q[m,1]<0)&(np.abs(V[m,2]+.034)<1e-6)&((f==2)|((f==1)&(np.abs(V[m,1])>.0265)))
        y=p[m,1]; y[low]+=eb-pl['bar']; p[m,1]=y; p[m,2]-=.014*sel; cc=c[m]; cc[f==1]=GOLD if sel else INK; c[m]=cc; box=UV[f'card{i}' if cards else f'tile{page}_{i}']; r=rect(b,(pl['edge'],pl['edge'],eb)); pic=m&(q[:,2]==2); uv[pic,0]=box[0]+(box[2]-box[0])*(p[pic,0]-r[0])/(r[2]-r[0]); uv[pic,1]=box[1]+(box[3]-box[1])*(p[pic,1]-r[1])/(r[3]-r[1]); shut=bits(num['shut'],i); dim[pic]=shut
        for k in range(3):
            m=(kind==MARK)&(id==i)&(q[:,0]==k); way=None if cards else P['pages'][page-1]['tricks'][i]['way']; way='sides' if not cards and P['pages'][page-1]['id']=='off' and way=='right' else way
            if k==2 and(not way or way=='none') or k==0 and not bits(num['done'],i) or k==1 and not shut: on[m]=False; continue
            p[m,0]+=b[0]+(b[2]/2-.058)*(-1 if k==2 or cards else 1); p[m,1]+=b[1]+b[3]/2-.058; p[m,2]-=.014*sel
            if k==2: a,z=UV['badge0_up'],UV[f'badge{keys}_{way}']; uv[m]+=np.array((z[0]-a[0],z[1]-a[1]))
    tabs=[t for t in range(1,9) if not(keys and P['pages'][t-1]['vrOnly'])]; TB=pl['tabs']['keys' if keys else 'vr']; w0=pl['tabs']['keys'][0][2]-.016
    for t in range(1,9):
        m=(kind==TAB)&(id==t)
        if t not in tabs: on[m]=False; continue
        b=TB[tabs.index(t)]; sel=t==page; p[m,0]+=b[0]+q[m,0]*b[2]/2; p[m,1]+=b[1]+q[m,1]*b[3]/2; p[m,2]-=.012*sel; f=q[m,2]; cc=c[m]; cc[f==1]=GOLD if sel else INK; c[m]=cc; r=rect(b,(.008,.008,.082)); pic=m&(q[:,2]==2); z=UV[f'tab{t}']; fx=.5+(p[pic,0]-b[0])/w0; uv[pic,0]=z[0]+(z[2]-z[0])*fx; uv[pic,1]=z[1]+(z[3]-z[1])*(p[pic,1]-r[1])/(r[3]-r[1])
    m=kind==POINT; on[m]=page>0
    if page: b=TB[tabs.index(page)]; p[m,0]+=b[0]; p[m,1]+=b[1]-b[3]/2+.004
    steps=[int(num['icons']//32**i)%32 for i in range(4)]; N=sum(s>0 for s in steps); st=1.24 if N<2 else min(.56,1.27/N)
    for i in range(4):
        m=(kind==STEP)&(id==i); on[m]=i<N
        if i<N: z=UV[f'icon{steps[i]}']; p[m,0]+=pl['caption'][0]+(i-(N-1)/2)*st; uv[m,0]=np.where(q[m,0]<0,z[0],z[2]); uv[m,1]=np.where(q[m,1]<0,z[1],z[3])
    on[(kind==STEP)&(id==9)]=num['mine']>0
    for i in range(4):
        L=P['cardIcons'][keys][i]
        for k in range(2):
            m=(kind==CARDICON)&(id==i*2+k); on[m]=cards and k<len(L)
            if cards and k<len(L): z=UV[f'icon{L[k]}']; h=1 if len(L)>1 else 1.28; p[m,0]=pl['sets'][0][i][0]+pl['card']['well'][0]+(k-(len(L)-1)/2)*.185+q[m,0]*.1*h*(.9 if len(L)>1 else 1); yy=pl['sets'][0][i][1]-.035; p[m,1]=yy+q[m,1]*.1*h*(.9 if len(L)>1 else 1); p[m,2]-=.014*(i==pick); uv[m,0]=np.where(q[m,0]<0,z[0],z[2]); uv[m,1]=np.where(q[m,1]<0,z[1],z[3])
    m=kind==KEY; on[m&(id<3)]=not keys; on[kind==INFO]=bool(keys)
    for i in range(5):
        k=m&(id==i); sel=(num['steer']==i) if i<3 else num['steady']>0 if i==3 else num['radio']>0; cc=c[k]; cc[q[k,2]==1]=GOLD if sel else INK; c[k]=cc; on[k&(q[:,2]==9)&True]&=bool(sel); dim[k&(q[:,2]==2)]=(.75 if i==4 and not sel else 0)
    m=kind==ARROW; on[m]=id[m]==num['arrow']; m=kind==BAR; x=cx0+(cx1-cx0)*num['career']; p[m&(q[:,0]>0),0]+=max(x,cx0+.037)-cx1; on[m]=num['career']>.02; m=(kind==KNOB)&(id==0); p[m,0]+=x; c[m]=CREAM; on[(kind==KNOB)&(id==1)]=num['career']<1
    m=kind==WALL; fam=np.array(FAM[page]); t=q[m,1:2]; c[m]=(fam*(1-t)+np.array(lin(236,244,255))*t)*q[m,:1]
    return dict(p=p,n=n,c=c,uv=uv,icon=ic,dim=dim,light=light(p,n),on=on)
def names(num):
    p=LV[:,:3].copy(); k,page,slot,keys=LV[:,5],LV[:,6],LV[:,7],LV[:,8]; on=((page<0)|(page==num['page']))&((keys<0)|(keys==num['keys'])); sel=np.where(k==1,slot==num['page'],np.where((k==2)|(k==3),slot==num['pick'],np.where(k==4,slot==num['steer'],np.where(k==5,num['steady']>0,False)))); rad=k==6; on&=~rad|(slot==num['radio']); sel=sel|(rad&(num['radio']>0)); p[:,2]-=np.where(k==1,.012,np.where((k==2)|(k==3),.014,0))*sel
    c=np.where((sel&(k!=3))[:,None],INK,np.where(LV[:,9:10]>0,GOLD,CREAM)); return p,c,on
def lines(texts,keys):
    """the lines the page writes, set as the game's text does it: corners, sheet places, colours"""
    out=[]
    for name,t in texts.items():
        b=pl['texts'][name]; rows=t.split('\n') if t else []; lead=b['size']*.1*.92; y=b['z']-b['size']*56*.1/72/2+(len(rows)-1)*lead/2; z={'SchoolName':-.033,'SchoolWhen':-.033,'SchoolHow':-.033,'SchoolCareer':-.025,'SchoolSteer':Z-.003}.get(name,-.052); col=CREAM
        for r in rows:
            x=b['x']-b['w']/2; s=b['size']
            for tag,ch in re.findall(r'<([^>]+)>|([^<])',r):
                if tag.startswith('pos'): x=b['x']-b['w']/2+b['w']*float(tag[4:-1])/100
                elif tag.startswith('size'): s=b['size']*float(tag[5:-1])/100
                elif tag=='/size': s=b['size']
                elif tag.startswith('color'): col=lin(*[int(tag[7+2*i:9+2*i],16) for i in range(3)])
                elif tag=='/color': col=CREAM
                elif ch: q,x=letters(ch,x,y,s); out+=[(*a,z) for a in [(g,u,col) for g,u in q]]
            y-=lead
    return out
if __name__=='__main__':
    part={n:int((V[T[:,0],11]==i).sum()) for i,n in enumerate('still tile tab key mark step cardicon info arrow bar wall knob point'.split())}; print('board',len(T),'triangles',len(V),'corners',part); print('names',len(LT)); import mesh; R=mesh.join(mesh.rider(),mesh.board(),mesh.skis(),mesh.extras()); print('rider with gear',len(R['t']))
    f=np.cross(V[T[:,1],:3]-V[T[:,0],:3],V[T[:,2],:3]-V[T[:,0],:3]); n=V[T,3:6].mean(1); bad=(f*n).sum(1)<-1e-12; print('faces against their normal',int(bad.sum()),[part_ for part_ in set(V[T[bad][:,0],11])] if bad.any() else '')
    for k,s in P['states'].items():
        L=look(s['numbers']); vis=L['on'][T].all(1); p,c,on=names(s['numbers']); print(f"{k:10} seen: board {int(vis.sum())} names {int(on[LT].all(1).sum())} lines {2*len(lines(s['texts'],0))}")
