"""The carved rider, his gear and what stands round him, as few corners as it takes. Every corner hangs on one joint or between two: p is seen from joint a, from b it is p minus long along z.
parts: dict(p,n,c,a,b,w,long,tag,t). tag: 0 rider, 1 board, 2 skis, 3 sled, 10+ the extras (1 flame, 2 rail, 3 snowball, 4 kicker, 5 hut). Colours linear."""
import math, numpy as np, rig
lin=lambda *c:tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c)
CREAM,RED,BROWN,SKIN,DARK,BOOT,TACHE=lin(246,232,204),lin(205,38,30),lin(112,74,46),lin(226,164,120),lin(26,22,20),lin(58,40,30),lin(122,80,44); GREEN,GOLD,BLUE,SNOW,NAVY=lin(44,120,74),lin(255,190,40),lin(28,104,190),lin(238,244,255),lin(24,40,80)
COATS=[(CREAM,RED,BROWN,RED),(GREEN,CREAM,DARK,GREEN),(RED,CREAM,BROWN,GOLD)]      # coat, stripe, trousers, hat
class Part:
    def __init__(s): s.p=[];s.c=[];s.a=[];s.b=[];s.w=[];s.l=[];s.t=[];s.g=[];s.soft=[]
    def v(s,p,c,a,b=None,w=0.,long=0.,tag=0,g=0): s.p.append(p);s.c.append(c);s.a.append(a);s.b.append(a if b is None else b);s.w.append(w);s.l.append(long);s.g.append(tag);s.soft.append(g); return len(s.p)-1
    def done(s):
        """normals smooth inside one surface (soft: its number), hard where a surface ends"""
        p=np.array(s.p,float); t=np.array(s.t); n=np.zeros_like(p); f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); key={}; own=np.zeros(len(p),int)
        for i,(q,g,a) in enumerate(zip(p,s.soft,s.a)): own[i]=key.setdefault((*np.round(q,5),g,a),len(key)) if g else key.setdefault((i,),len(key))
        m=np.zeros((len(key),3)); [np.add.at(m,own[t[:,k]],f) for k in range(3)]; n=m[own]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); keep=np.linalg.norm(f,axis=1)>1e-9
        return dict(p=p,n=n,c=np.array(s.c),a=np.array(s.a),b=np.array(s.b),w=np.array(s.w,float),l=np.array(s.l,float),g=np.array(s.g),t=t[keep])
NUM=[0]
def loft(P,rings,sides,tag=0,turned=0.):
    """closed tube along z. rings: (z, rx, ry, colour, x, y, a, b, w, long); a change of colour starts a new ring at the same place. First and last ring are pulled to a point"""
    NUM[0]+=1; g=NUM[0]; rows=[]; was=None
    for i,(z,rx,ry,c,x,y,a,b,w,l) in enumerate(rings):
        ring=lambda c:[P.v((x+rx*math.cos(2*math.pi*(k+turned)/sides),y+ry*math.sin(2*math.pi*(k+turned)/sides),z),c,a,b,w,l,tag,g) for k in range(sides)]
        if was is not None and c!=was: rows.append(('cut',ring(was))); rows.append(('new',ring(c)))
        else: rows.append(('',ring(c)))
        was=c
    for (k0,u),(k1,v) in zip(rows,rows[1:]):
        if k1=='new': continue
        for i in range(sides): j=(i+1)%sides; P.t+=[(u[i],u[j],v[j]),(u[i],v[j],v[i])]
    for (z,rx,ry,c,x,y,a,b,w,l),(_,r),flip in((rings[0],rows[0],True),(rings[-1],rows[-1],False)):
        m=P.v((x,y,z),c,a,b,w,l,tag,g); P.t+=[((m,r[(i+1)%sides],r[i]) if flip else (m,r[i],r[(i+1)%sides])) for i in range(sides)]
def _solid(P,faces,c,a,tag,soft=0):
    """flat faces, each with its own corners"""
    for k,f in enumerate(faces): q=[P.v(p,c[k] if isinstance(c,list) else c,a,tag=tag) for p in f]; P.t+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
def solid(P,faces,c,a,tag,soft=0,out=None):
    """flat faces, every one turned outwards: away from the middle of the body, or along out"""
    mid=np.mean([np.mean(f,0) for f in faces],0); good=[]
    for f in faces:
        q=np.array(f,float); n=np.cross(q[1]-q[0],q[2]-q[0]); d=np.array(out,float) if out is not None else q.mean(0)-mid; good.append(f if n@d>=0 else f[::-1])
    _solid(P,good,c,a,tag,soft)
def rider(who=0,fine=1.,tag=0):
    P=Part(); coat,stripe,leg,hat=COATS[who]; N=lambda n:max(5,round(n*fine)); R=lambda z,rx,ry,c,x=0,y=0,a=0:(z,rx,ry,c,x,y,a,None,0,0)
    loft(P,[R(-.125,.075,.065,leg),R(-.07,.140,.118,leg),R(.02,.152,.126,leg),R(.02,.166,.140,coat),R(.13,.164,.136,coat),R(.13,.164,.136,stripe),R(.165,.165,.136,stripe),R(.165,.165,.136,coat),R(.205,.168,.136,coat),R(.205,.168,.136,stripe),R(.265,.174,.136,stripe),R(.265,.174,.136,coat),R(.305,.178,.134,coat),R(.305,.178,.134,stripe),R(.335,.180,.132,stripe),R(.335,.180,.132,coat),R(.42,.160,.115,coat),R(.475,.095,.088,coat),R(.53,.070,.070,coat)],N(10),tag)
    H=lambda z,r,c,y=0:(z,r*.94,r,c,0,y,1,None,0,0)
    loft(P,[H(-.172,.045,SKIN,-.012),H(-.135,.085,SKIN,-.008),H(-.075,.112,SKIN),H(-.01,.120,SKIN),H(.012,.121,SKIN),H(.012,.134,CREAM),H(.030,.150,CREAM),H(.062,.150,CREAM),H(.082,.132,CREAM),H(.082,.128,hat),H(.135,.108,hat),H(.172,.066,hat),H(.190,.030,hat),H(.190,.034,CREAM),H(.212,.055,CREAM),H(.242,.050,CREAM),H(.264,.022,CREAM)],N(10),tag)
    def blob(x,y,z,rx,ry,rz,c,a=1,sides=5): loft(P,[(z-rz*.95,rx*.35,ry*.35,c,x,y,a,None,0,0),(z-rz*.45,rx*.9,ry*.9,c,x,y,a,None,0,0),(z+rz*.45,rx*.9,ry*.9,c,x,y,a,None,0,0),(z+rz*.95,rx*.35,ry*.35,c,x,y,a,None,0,0)],N(sides),tag)
    blob(0,-.124,-.050,.022,.026,.024,lin(214,136,98)); [blob(s*.042,-.113,-.015,.015,.012,.020,DARK) for s in(-1,1)]; [blob(s*.030,-.114,-.090,.036,.018,.016,TACHE) for s in(-1,1)]
    for i in(0,1):
        a,b,L=2+i,4+i,rig.M.ARM; A=lambda z,r,c:(z,r,r,c,0,0,a,b,min(1,max(0,(z-L)/.10+.5)),L)
        loft(P,[A(-.055,.035,coat),A(-.03,.066,coat),A(.05,.076,coat),A(.19,.068,coat),A(.245,.065,coat),A(.29,.066,coat),A(.335,.064,coat),A(.41,.060,coat),A(.41,.060,stripe),A(.445,.060,stripe),A(.445,.060,coat),A(.495,.058,coat),A(.495,.050,RED),A(.520,.064,RED),A(.575,.070,RED),A(.625,.052,RED),A(.648,.022,RED)],N(7),tag)
        a,b,L2=6+i,8+i,rig.M.THIGH; A=lambda z,r,c:(z,r,r,c,0,0,a,b,min(1,max(0,(z-L2)/.13+.5)),L2)
        loft(P,[A(-.085,.050,leg),A(-.04,.096,leg),A(.05,.114,leg),A(.20,.102,leg),A(.345,.090,leg),A(.406,.090,leg),A(.470,.086,leg),A(.62,.080,leg),A(.775,.082,leg),A(.805,.062,leg)],N(7),tag)
        f=10+i; B=lambda z,rx,ry,y:(z,rx,ry,BOOT,0,y,f,None,0,0); loft(P,[B(-.100,.030,.045,-.030),B(-.082,.060,.082,.005),B(-.02,.070,.095,.020),B(.05,.066,.072,-.008),B(.12,.060,.045,-.035),B(.17,.045,.032,-.047),B(.185,.022,.018,-.052)],N(8),tag,.5)
    return P.done()
def deck(z,half,wide,waist,tip):      # half a deck's width at z
    a=abs(z); k=min(1,a/tip); e=max(0,(a-tip)/(half-tip)); return (waist+(wide-waist)*k*k)*math.sqrt(max(0,1-e**2.4))
def plank(P,half,wide,waist,tip,x0,rise,cols,rows,tag,top,base,edge,thick=.022):
    """a board that can bend: rows along it, cols across"""
    zs=[half*math.sin(math.pi/2*(2*i/rows-1)*.985)/math.sin(math.pi/2*.985) for i in range(rows+1)]; up=lambda z:rise*max(0,(abs(z)-tip)/(half-tip))**1.7; G=[]
    for side,y,c in((1,thick,top),(0,0,base)):
        NUM[0]+=1; G.append([[P.v((x0+(2*j/cols-1)*max(.012,deck(z,half,wide,waist,tip)),y+up(z),z),c(z,2*j/cols-1) ,12,tag=tag,g=NUM[0]) for j in range(cols+1)] for z in zs])
    for s,g in enumerate(G):
        for i in range(rows):
            for j in range(cols): q=(g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]); P.t+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if s==0 else [(q[0],q[2],q[1]),(q[0],q[3],q[2])]
    loop=[(i,0) for i in range(rows+1)]+[(rows,j) for j in range(1,cols+1)]+[(i,cols) for i in range(rows-1,-1,-1)]+[(0,j) for j in range(cols-1,0,-1)]; NUM[0]+=1; g=NUM[0]
    at=lambda s,ij:P.v(P.p[G[s][ij[0]][ij[1]]],edge,12,tag=tag,g=g); T=[at(0,k) for k in loop]; B=[at(1,k) for k in loop]
    for i in range(len(loop)): j=(i+1)%len(loop); P.t+=[(T[i],B[i],B[j]),(T[i],B[j],T[j])]
def board(fine=1):
    P=Part(); top=lambda z,x:GOLD if abs(z)<.07 else CREAM if .46<abs(z)<.58 else RED if abs(z)>=.58 else BLUE; plank(P,.78,.150,.128,.60,0,.10,4,16*fine,1,top,lambda z,x:CREAM,NAVY); return P.done()
def skis(fine=1):
    P=Part()
    for x in(-.12,.12): plank(P,.86,.058,.046,.66,x,.12,1,12*fine,2,lambda z,x:RED if abs(z)>.55 else CREAM if abs(z)>.42 else BLUE,lambda z,x:CREAM,NAVY)
    return P.done()
def extras(fine=1):
    P=Part(); N=round(8*fine)
    for x,y,k,c in((0,.05,1,lin(255,120,20)),(-.10,.03,.62,lin(255,176,40)),(.10,.04,.55,lin(255,176,40))): loft(P,[(-.62*k,.012,.012,c,x,y,13,None,0,0),(-.40*k,.060*k,.060*k,c,x,y,13,None,0,0),(-.14*k,.110*k,.110*k,c,x,y,13,None,0,0),(.0,.085*k,.085*k,c,x,y,13,None,0,0),(.06,.03*k,.03*k,c,x,y,13,None,0,0)],N,11)
    IRON=lin(150,160,180); loft(P,[(-2.05,.01,.01,IRON,0,0,13,None,0,0),(-2.05,.045,.045,IRON,0,0,13,None,0,0),(2.05,.045,.045,IRON,0,0,13,None,0,0),(2.05,.01,.01,IRON,0,0,13,None,0,0)],N,12)
    for z in(-1.2,1.2):      # posts under the rail
        q=[(-.035,z-.035),(.035,z-.035),(.035,z+.035),(-.035,z+.035)]; solid(P,[[(q[i][0],-.04,q[i][1]),(q[i][0],-.60,q[i][1]),(q[(i+1)%4][0],-.60,q[(i+1)%4][1]),(q[(i+1)%4][0],-.04,q[(i+1)%4][1])] for i in range(4)],lin(92,100,122),13,12)
    loft(P,[(-.095,.03,.03,SNOW,0,0,13,None,0,0),(-.06,.078,.078,SNOW,0,0,13,None,0,0),(0,.10,.10,SNOW,0,0,13,None,0,0),(.06,.078,.078,SNOW,0,0,13,None,0,0),(.095,.03,.03,SNOW,0,0,13,None,0,0)],N,13)
    prof=[(-1.5+i*.25,.02+.62*max(0,(i*.25-.35)/1.15)**2) for i in range(7)]; prof.append((.02,.60)); n=len(prof); xs=(-.55,.55); I=lin(176,206,240); NUM[0]+=1; g=NUM[0]      # the jump of snow
    rows=[[P.v((x,y,z),SNOW,13,tag=14,g=g) for x in xs] for z,y in prof[:-1]]
    for u,v in zip(rows,rows[1:]): P.t+=[(u[0],v[0],v[1]),(u[0],v[1],u[1])]
    e=prof[-2]; solid(P,[[(xs[0],e[1],e[0]),(xs[0],-.30,e[0]+.06),(xs[1],-.30,e[0]+.06),(xs[1],e[1],e[0])]],I,13,14,out=(0,0,1))
    for x in xs: f=[(x,y,z) for z,y in prof[:-1]]+[(x,-.30,e[0]+.06),(x,-.30,prof[0][0])]; c=np.mean(f,0); solid(P,[f if x<0 else f[::-1]],I,13,14,out=(x,0,0))
    W,Rf=lin(150,92,52),SNOW; w,d,h,t=.42,.50,.50,.92; o=.12; b=[(-w,-d),(w,-d),(w,d),(-w,d)]      # the hut: body, gables, snowy roof, door, lit window
    solid(P,[[(b[i][0],0,b[i][1]),(b[i][0],h,b[i][1]),(b[(i+1)%4][0],h,b[(i+1)%4][1]),(b[(i+1)%4][0],0,b[(i+1)%4][1])] for i in range(4)],W,13,15); solid(P,[[(w,h,-d),(w,t,0),(w,h,d)],[(-w,h,d),(-w,t,0),(-w,h,-d)]],W,13,15)
    for s in(-1,1):
        up=[(-w-o,t+.03,0),(w+o,t+.03,0),(w+o,h-.10,s*(d+.13)),(-w-o,h-.10,s*(d+.13))]; lo=[(x,y-.09,z) for x,y,z in up]; f=[up,lo[::-1]]+[[up[i],lo[i],lo[(i+1)%4],up[(i+1)%4]] for i in(1,2,3)]; solid(P,f if s>0 else [q[::-1] for q in f],[SNOW,W,SNOW,SNOW,SNOW],13,15)
    solid(P,[[(w+.012,0,-.12),(w+.012,.34,-.12),(w+.012,.34,.10),(w+.012,0,.10)],[(w+.012,.20,.20),(w+.012,.40,.20),(w+.012,.40,.38),(w+.012,.20,.38)],[(w+.012,.20,-.38),(w+.012,.40,-.38),(w+.012,.40,-.20),(w+.012,.20,-.20)]],[lin(80,44,28),lin(255,206,96),lin(255,206,96)],13,15,out=(1,0,0))
    return P.done()
def join(*q):
    o={k:np.concatenate([m[k] for m in q]) for k in q[0] if k!='t'}; n=0; t=[]
    for m in q: t.append(m['t']+n); n+=len(m['p'])
    o['t']=np.concatenate(t); return o
def spread(name,m,s,who=0,normals=True):
    """the movement's shader, as sums: joints at s, the game's own bending of board and prop in a special. Returns points and normals in the picture, 0 wide where hidden"""
    c=rig.clip(name,s); B=rig.bones(c)[who]; p,n=m['p'].copy(),m['n'].copy(); gear=np.isin(m['g'],(1,2,3)); num=c['num']
    if num and gear.any() and who==0:
        more=dict(own=0.,skis=0.,wind=rig.wind(c),down=rig.down(c),room=9. if num!=4 else 1.); q=p[gear]; h=np.where(np.abs(n[gear][:,:1])<.7,[[1.,0,0]],[[0,1.,0]]); a=np.cross(n[gear],h); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(n[gear],a); f=lambda v:rig.H.board(v,num,s,**more)
        o,x,y=f(q),f(q+a*.004),f(q+b*.004); k=np.cross(x-o,y-o); l=np.linalg.norm(k,axis=1,keepdims=True); p[gear]=o; n[gear]=np.where(l>1e-12,k/np.maximum(l,1e-12),n[gear])
    R=np.stack([b[0] for b in B]); T=np.stack([b[1] for b in B]); K=np.array([b[2] for b in B]); a,b,w=m['a'],m['b'],m['w'][:,None]; pb=p-np.c_[np.zeros(len(p)),np.zeros(len(p)),m['l']]
    o=(np.einsum('nij,nj->ni',R[a],p)*K[a,None]+T[a])*(1-w)+(np.einsum('nij,nj->ni',R[b],pb)*K[b,None]+T[b])*w; nn=np.einsum('nij,nj->ni',R[a],n)*(1-w)+np.einsum('nij,nj->ni',R[b],n)*w; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    want={'board':1,'skis':2,'sled':3}[c['gear']]; g=m['g']; hide=((g>0)&(g<10)&(g!=want))|((g>=10)&(g!=10+c['extra'])); o[hide]=(0,0,0)
    return o,nn,hide
if __name__=='__main__':
    for n,m in dict(rider=rider(),board=board(),skis=skis(),extras=extras()).items(): print(n,len(m['p']),'corners',len(m['t']),'triangles')
