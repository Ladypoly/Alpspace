"""The rider of the board TRICK SCHOOL: every movement of the large picture as numbers. Poses come from the game's own code (tools/uber_moves.py, and the ways of RideGraph.Toys), so the board shows what the game does.
No Blender needed. Unity's axes: x right, y up, z ahead; the picture's: x right, y up, z into the board. clip(name, s) -> one moment; bones(c) -> 14 joints in the picture; python rig.py checks reach and frame."""
import sys, math, json
import numpy as np
T='R:/UNITY/Altspace/Alpspace/tools/'; sys.path.insert(0,T); import uber_moves as M, uber_hlsl as H
E_='E:/ClaudeWork/alpspace_school/'; PLAN=json.load(open(E_+'out/plan.json',encoding='utf8')); CLIPS=PLAN['clips']; SPEC={q['id']:q for q in PLAN['specials']}
span,hold,lp=M.span,M.hold,lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b)); sin,cos,pi=math.sin,math.cos,math.pi
def mat(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def quat(m):
    t=np.trace(m); q=np.zeros(4)
    if t>0: s=math.sqrt(t+1)*2; q[:]=((m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4)
    else:
        i=int(np.argmax(np.diag(m))); j,k=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-12,1+m[i,i]-m[j,j]-m[k,k]))*2; q[i]=s/4; q[3]=(m[k,j]-m[j,k])/s; q[j]=(m[j,i]+m[i,j])/s; q[k]=(m[k,i]+m[i,k])/s
    return q/np.linalg.norm(q)
def X(x=0,y=0,z=0,rx=0,ry=0,rz=0): m=np.eye(4); m[:3,:3]=mat(M.euler(rx,ry,rz)); m[:3,3]=(x,y,z); return m
def frame(Mb=None,lean=None,hands=None,knees=None,feet=None,free=0.,gear='board',at=None,w=1.):
    """a pose of one's own. lean, hands, knees, feet: seen from the hips the way the body faces (ahead, up, right); at: a hand on a point of the board instead; free: how far the feet are off the board"""
    f=M.Frame(gear,1,0); r=M.RIDE[gear]; dk=np.array((0,-M.DECK,0))
    if Mb is not None: q=tuple(quat(Mb[:3,:3])); f.feet=[tuple(Mb[:3,:3]@np.array(p)+Mb[:3,3]+dk) for p in r['feet']]; f.toes=[M.times(q,t) for t in r['toes']]
    if free:
        still=[tuple(np.array(p)+dk) for p in r['feet']]; go=[f.body(*k) for k in (feet or [(.10,-.60,-.15),(-.06,-.64,.15)])]; f.feet=[lp(a,b,free) for a,b in zip(still,go)]; f.toes=[M.slerp(t,M.times(f.hips,M.euler(30,0,0)),free) for t in r['toes']]
    if lean: f.chest=lp(f.chest,f.body(*lean),w)
    for i,p in enumerate(hands or ()):
        if p is not None: f.hands[i]=lp(f.hands[i],f.body(*p),w)
    for i,(p,u) in (at or {}).items(): f.hands[i]=lp(f.hands[i],tuple(Mb[:3,:3]@np.array(p)+Mb[:3,3]+dk),u)
    if knees: f.knees=[lp(k,f.body(*p),w) for k,p in zip(f.knees,knees)]
    return f
CAM=(6.9,4.0,.6); TOYS={1:((0,-.35,.25),(0,0,720),(0,1,0),1,(0,0,-.12),2.75),2:((0,2.1,2.1),(0,1080,0),(0,1,0),.56,(0,.1,.45),3.35),3:((1.2,.7,7),(0,1440,0),(0,1,0),.24,(0,.5,.12),3.0),4:((0,-2.6,1.6),(720,0,0),(0,1,0),.40,(0,.2,-.42),3.5),5:((0,2.0,1.9),(0,2160,0),(-14,1,0),.56,(0,.1,.42),3.3),6:((1.5,.9,0),(0,360,0),(-88,1,1.5),.62,(0,0,.05),2.9),7:((0,1.0,1.5),(0,1440,0),(-85,1,0),.72,(0,.3,.10),2.9),8:((0,.75,2.2),(0,360,0),(-25,3,0),.52,(0,.35,.05),2.8)}  # move, turn, how (RideGraph.Toys); how much of the way fits the picture; middle, width
VIEW={1:((6.9,4,.4),(0,0,.05),2.5),2:((6.9,3.0,.5),(0,0,.95),4.5),3:((6.9,3.2,.6),(0,0,.1),3.5),4:((6.0,5.2,.3),(0,0,.45),3.2),5:((6.9,4,.8),(0,0,-.10),3.4),6:((6.6,4.4,1.6),(0,0,-.30),3.5),7:((6.9,2.0,.6),(0,.1,.1),5.6),8:((6.9,4,.6),(0,0,-.1),3.5),9:((6.9,4.2,1.1),(0,-.5,-.1),3.7),10:((6.9,3.4,1.0),(0,-.5,.15),4.4)}
KEY={'steer':.25,'special-1':.35,'special-2':.65,'special-3':.66,'special-4':.42,'special-5':.50,'special-6':.48,'special-7':.53,'special-8':.34,'special-9':.50,'special-10':.50,'right':.74,'left':.74,'frontflip':.40,'backflip':.40,'roll':.68,'misty':.66,'rodeo':.62,'cork':.34,'whip':.76,'straight':.72,'jump':.55,'toy-1':.20,'toy-3':.5,'toy-8':.17,'ramp':.62,'free':.9,'snowball':.52,'pose-6':.44}
ARMS={1:((.02,.50,-.80),(.02,.50,.80)),2:((.04,1.06,-.24),(.04,1.06,.24)),3:((.14,-.04,-.44),(.10,1.02,.36)),4:((.34,.34,-.035),(.34,.34,.035)),5:((.06,.02,-.38),(.22,.64,.02)),7:((.05,.74,-.19),(.05,.74,.19)),8:((.62,.50,-.13),(.62,.50,.13)),9:((-.24,-.02,-.36),(-.24,-.02,.36))}
GRAB={'none':((.15,0,-.08),1,(0,.40,0,6,0,16)),'up':((.0,.02,.60),0,(0,.42,-.10,-30,0,8)),'right':((.15,0,.12),0,(0,.42,0,-6,0,16)),'down':((.0,.02,-.62),1,(0,.42,.10,30,0,8)),'left':((-.15,0,.06),0,(-.10,.44,0,-4,0,-38))}
SKI={'none':((.17,.02,.0),1,(0,.40,.06,8,0,0)),'up':((.12,.03,.34),None,(0,.44,-.06,-26,0,0)),'right':((.17,.02,.24),0,(0,.42,0,-10,0,-14)),'down':((.17,.02,-.52),1,(0,.40,.14,34,0,0)),'left':((-.17,.02,-.34),0,(0,.42,.10,24,0,14))}
STUNT={1:[dict(up=(0,.28,0),chest=(0,.40,.16),foot=(.42,-.34,-.72),knee=(.36,-.36,-.28),hand=(.10,-.18,.345)),dict(up=(0,0,0),chest=(0,.42,-.02),foot=(.52,-.12,.06),knee=(.34,.02,-.20),hand=(.62,.16,-.50)),dict(up=(0,.15,0),chest=(0,.38,.20),foot=(.12,-.10,-2.02),knee=(.14,-.02,-1.55),hand=(.09,.135,-.985))],
 2:[dict(hand=(.30,.56,.12)),dict(hand=(.32,.74,-.50)),dict(hand=(.34,1.02,-1.08))]}
FOUND={}
HANDS={n:[(.20,.25,-.60),(.20,.25,.60)] for n in('skis-left','board-left')}      # where the hands start and the free one stays, where the usual place would snap an elbow over
def settle(who,at,pose,h,gear):
    """how far to bend, lean and pull up so the mitten lies on the board and the legs still fit: looked for once"""
    if who in FOUND: return FOUND[who]
    best=(9,None); x,y,z,rx,ry,rz=pose
    for ly in(0,.05,.10,.15):
        full=X(x,y+ly,z,rx,ry,rz)
        for ang in range(5,80,6):
            for sd in range(-60,61,10):
                a,q=math.radians(ang),math.radians(sd); bd=(.49*sin(a)*cos(q),.49*cos(a),.49*sin(a)*sin(q)); f=frame(full,bd,h,at={k:(v[0],1) for k,v in at.items()},gear=gear); j=M.figure(f); chin=min(math.dist(j['head'],rig_deck(full,p)) for p in((0,0,.3),(0,0,0),(0,0,-.3)))
                cost=max(j[k]['reach'] for k in at)*6+max(0,max(j[0]['short'],j[1]['short'])-.02)*8+.10*ang/80+.06*abs(sd)/60+.5*ly+max(0,.24-chin)*3
                if cost<best[0]: best=(cost,(bd,ly))
    FOUND[who]=best[1]; return best[1]
rig_deck=lambda Mb,p:tuple(Mb[:3,:3]@np.array(p)+Mb[:3,3]-np.array((0,M.DECK,0)))
def clip(name,s):
    """gear: board, skis or sled; Mb: the gear seen from where it rests under the hips; whole: all of it turned; lift: moved (right, up, ahead); num: a special; look: from where, at what, how wide"""
    w=hold(s,.18,.82); e=span(s,.10,.90); wave=sin(2*pi*s); c=dict(name=name,s=s,gear='board',Mb=X(0,.05+.18*w),whole=np.eye(3),lift=(0,0,0),num=0,look=(CAM,(0,0,.0),2.35),extra=0,ex=np.eye(4),people=None); kind,_,no=name.partition('-'); easy=dict(lean=(.12,.47,0),hands=[(.12,.34,-.62),(.12,.30,.60)]); R=lambda x=0,y=0,z=0:mat(M.euler(x,y,z))
    spun=lambda a,b,r,k:mat(M.times(M.euler(b*k,0,r*k),M.euler(0,a*k,0)))      # the game's own order
    if kind=='special':
        n=int(no); q=SPEC[n]; off,mid,wide=VIEW[n]; c.update(num=n,Mb=np.eye(4),look=(off,mid,wide))
        if n>8: c.update(gear='sled',people=[M.SLED[n][1](p,s) for p in range(3)]); return c
        c.update(whole=spun(q['spin'],q['flip'],q['roll'],s),people=[M.MOVES[n][1]('board',s)]); return c
    if name in('stunt-1','stunt-2','wheelie'):
        P=[]; k=hold(s,.25,.78)
        for p in range(3):
            f=M.Seat(p,9,0.); o=M.PLACES[p]; a=STUNT[2 if name=='stunt-2' else 1][p] if name!='wheelie' else {}; up=M.mul(a.get('up',(0,0,0)),k); f.at=M.add(f.at,up); both=lambda v:[M.sub(M.sub((v[0]*q,v[1],v[2]),o),M.mul(a.get('up',(0,0,0)),1)) for _,q in M.SIDES]
            if 'chest' in a: f.chest=lp(f.chest,a['chest'],k)
            for key,part in(('foot','feet'),('knee','knees'),('hand','hands')):
                if key in a: setattr(f,part,[lp(x,y,k) for x,y in zip(getattr(f,part),both(a[key]))])
            if name=='stunt-2' and p==2: f.hands[0]=M.Seat(p,9,0.).hands[0]
            if name=='stunt-1' and k>.01: f.toes=[M.slerp(t,M.euler(70,0,0),k) for t in f.toes]
            P.append(f)
        c.update(gear='sled',Mb=np.eye(4),people=P,look=((6.9,4.2,1.1),(0,-.5,.10 if name!='wheelie' else .05),3.6)); 
        if name=='wheelie': c.update(whole=R(-20*k),lift=(0,.25*k,0))
        else: c.update(whole=R(-6*k),lift=(0,.12*k,0))
        return c
    if kind=='toy':
        mv,tn,hw,k,mid,wide=TOYS[int(no)]; bow=sin(pi*s); ease=s*s*(3-2*s); wv=abs(sin(pi*s*hw[1])); u=hold(s,.10,.90)
        pos=(mv[0]*sin(2*pi*s)*(k if no!='3' else 1),mv[1]*wv*k,(mv[2]*wv+hw[2]*(cos(2*pi*s))*bow*(1 if no=='6' else 1))*k); Mb=X(*pos,tn[0]*ease+hw[0]*bow,tn[1]*ease,tn[2]*ease)
        up=no in'257'; h=[(.16,.84,-.20),(.18,.82,.22)] if up else [(.16,.40,-.64),(.14,.38,.62)]; c.update(Mb=Mb,look=(CAM,mid,wide),people=[frame(None,(.04,.50,0),h,[(.5,-.16,-.18),(.5,-.22,.20)],free=u,w=u)]); return c
    if kind in('board','skis'):
        p,i,(x,y,z,rx,ry,rz)=(GRAB if kind=='board' else SKI)[no]; u=hold(s,.28,.76); Mb=X(x*u,.05+(y-.05)*w,z*u,rx*u,ry*u,rz*u); body=dict(none=(.34,.33,.06),up=(.34,.34,-.10),right=(.34,.33,-.06),down=(.26,.36,.14),left=(.10,.42,-.10))[no]; h=HANDS.get(name,[(.05,.62,-.66),(.05,.62,.66)])
        at={i:(p,u)} if i is not None else {0:((-p[0],p[1],p[2]),u),1:(p,u)}
        if kind=='skis': body=(.38,.30,.10 if no in('none','down') else -.08 if no in('right','left') else 0); 
        bd,ly=settle(kind+no,at,(x,y,z,rx,ry,rz),h,kind)
        Mb=X(x*u,.05+(y+ly-.05)*w,z*u,rx*u,ry,rz*u); f=frame(Mb,bd,h,at=at,gear=kind,w=w); c.update(gear=kind,Mb=Mb,whole=R(-10*w,0,0) if no!='left' else R(-16*w,0,0),look=(CAM if kind=='board' else (6.9,5.2,1.0),(0,0,.06),2.45),people=[f]); return c
    if kind=='pose':
        n=int(no); flap=sin(6*pi*s)*w; h=ARMS.get(n) or [(.04,.36+.26*flap,-.52),(.04,.36+.26*flap,.52)]; f=frame(c['Mb'],(.04,.49,0),h,w=w); c.update(people=[f],look=((7.4,3.0,.5),(0,0,.10),2.55)); return c
    if name=='reach': c=clip('board-right',s); c.update(name=name,look=((7.4,3.0,.5),(0,0,.06),2.45)); return c
    SP=dict(right=(360,0,0),left=(-360,0,0),frontflip=(0,360,0),backflip=(0,-360,0),roll=(0,0,360),misty=(360,360,0),rodeo=(360,-360,0),cork=(720,-360,0),whip=(720,0,0))
    if name in SP:
        a,b,r=SP[name]; tuck=b or r; Mb=X(0,.05+(.32 if tuck else .18)*w); sg=1 if a>0 else -1; h=[(.36,.02,-.24),(.36,.02,.24)] if tuck else ([(.34,.34,.06),(-.14,.36,.62)] if a>0 else [(-.14,.36,-.62),(.34,.34,-.06)]); wh=spun(a,b,r,e); c.update(Mb=Mb,whole=(R(-14*w,0,10*w) if not tuck else np.eye(3))@wh,people=[frame(Mb,(.24,.40,0) if tuck else (.08,.48,0),h,w=w)],look=((7.0,2.6,.9) if tuck else (6.9,4.0,1.7),(0,0,.02),2.45)); return c
    if name=='steer': Mb=X(0,.10,0,0,0,-24*wave); c.update(Mb=Mb,whole=R(0,-14*wave,-15*wave),people=[frame(Mb,(.18,.44,0),[(.24,.26,-.60),(.10,.24,.60)])]); return c
    if name in('faster','boost'):
        j=.012*sin(14*pi*s)*w; Mb=X(0,.05+.26*w+j); c.update(Mb=Mb,whole=R((-9 if name=='boost' else 7)*w),lift=(0,.0,(.10 if name=='boost' else 0)*w),people=[frame(Mb,(.34,.34,-.05),[(.18,.10,-.44),(-.16,.20,.50)],w=w)],extra=1 if name=='boost' else 0); ex=X(0,0,-.86); g=.55+.45*w+.10*sin(20*pi*s)*w; ex[:3,:3]*=max(.001,g*w); c['ex']=Mb@ex; c['ex'][1,3]-=M.DECK; return c
    if name=='brake': Mb=X(0,.05+.14*w,0,0,0,26*w); c.update(Mb=Mb,whole=R(0,-52*w,0)@R(0,0,16*w),people=[frame(Mb,(.05,.47,0),[(.30,.42,-.58),(.26,.40,.58)],w=w)]); return c
    if name in('jump','ramp'):
        a=span(s,0,.26)*(1-span(s,.28,.40)); u=hold(s,.34,.90); hi=sin(pi*min(1,max(0,(s-.28)/.66))); Mb=X(0,.05+.28*a+.26*u,0,-12*u); c.update(Mb=Mb,whole=R(-10*u),lift=(0,.52*hi-.22,0),people=[frame(Mb,(.20-.08*u,.43+.03*u,0),[(.10,.20+.40*u,-.60),(.14,.20+.34*u,.62)])],look=(CAM,(0,0,.04),2.75)); 
        if name=='ramp': c.update(extra=4,ex=X(0,-1.12,-.62),lift=(0,.52*hi-.20+.34*span(s,.05,.28)*(1-hi)*(1-span(s,.6,.9)),-.75+1.45*span(s,.05,.9)),look=(CAM,(0,-.25,-.12),3.4))
        return c
    if name=='grind': Mb=X(0,.10,0,0,90*w,0); j=6*sin(6*pi*s)*w; c.update(Mb=Mb,whole=R(0,0,j),people=[frame(X(0,.10),(.12,.46,0),[(.10,.46,-.70),(.10,.44,.70)],w=w)],extra=2,ex=X(0,-.84,0)); f=c['people'][0]; q=R(0,90*w,0); return c | dict(whole=R(0,0,j)@R(0,24*w,0),Mb=X(0,.10,0),ex=X(0,-.80,0))
    if name=='snowball':
        u=span(s,.15,.42); v=span(s,.44,.54); hnd=lp((-.10,.52,.55),(.55,.56,.26),v); f=frame(X(0,.08),(.10,.47,0),[(.34,.36,-.44),tuple(lp((.14,.30,.60),hnd,u*(1-span(s,.8,1))))]); g=max(0,(s-.52)/.48); p=np.array(M.add(f.body(.70,.60,.26),(0,0,0))); p=np.array(f.hands[1])+np.array((0,.07,0)) if s<.52 else np.array(f.body(.62,.63,.26))+np.array((.5*g,.25*g-.95*g*g,1.05*g)); ex=np.eye(4); ex[:3,3]=p; ex[:3,:3]*=max(.001,span(s,.02,.12)*(1-span(s,.94,1))); c.update(Mb=X(0,.08),people=[f],extra=3,ex=ex,look=(CAM,(0,.25,.04),2.6)); return c
    if name=='home': u=hold(s,.15,.85); c.update(Mb=X(0,.05),people=[frame(X(0,.05),(.04,.50,0),[(.10,.26,-.52),(.08,.92,.34+.16*sin(8*pi*s)*u)],w=u)],extra=5,ex=X(-.9,-.86,.95),look=(CAM,(0,.45,.05),2.75)); return c
    if name=='free':      # lays it down, steps on it, rides
        u=1-span(s,.22,.50); v=span(s,.55,.72); Mb=X(.34*(1-v),.04+.52*u,.0,0,0,-62*u); f=frame(X(0,.04),(.08+.16*u,.48-.05*u,0),[(.10,.30,-.50),(.10,.30,.50)],free=0); 
        side=lp((-.30,0,0),(0,0,0),v); f.feet=[lp((a[0]-.34,a[1]-.05,a[2]),a,v) for a in f.feet]; f.hands=[lp(h,tuple(Mb[:3,:3]@np.array(p)+Mb[:3,3]-np.array((0,M.DECK,0))),u) for h,p in zip(f.hands,((-.15,.0,.20),(-.15,.0,-.20)))]; c.update(Mb=Mb,people=[f],look=(CAM,(0,0,0),2.5)); return c
    if name=='straight': k=1-span(s,.12,.62); Mb=X(0,.05+.18*w,0,0,46*k*sin(pi*span(s,0,.14)/2),18*k*span(s,0,.14)); c.update(Mb=Mb,whole=R(0,60*k*span(s,0,.14),0)@R(-8*k*w),people=[frame(Mb,(.10,.47,0),[(.10,.44-.12*(1-k),-.68),(.10,.44-.12*(1-k),.66)],w=w)]); return c
    raise KeyError(name)
def view(c):
    off,mid,wide=c['look']; z=np.array(off,float); z/=np.linalg.norm(z); x=np.cross((0,0,1),z); x/=np.linalg.norm(x); u=np.cross(z,x); V=np.stack([x,u,-z])@np.array(((1,0,0),(0,0,1),(0,1,0)))      # from Unity's axes to the picture's
    dx,dy,k=NUDGE.get(c['name'],(0,0,1)); wide*=k; return V,np.array((mid[0],mid[2],mid[1]),float)-(V[0]*dx+V[1]*dy)*wide/SIZE,wide
NUDGE={'toy-4':(0,.095,1.02),'special-1':(0,.09,1.10),'special-2':(0,.13,1),'special-3':(-.06,.04,1.12),'special-5':(.14,0,1.05),'special-7':(.06,-.02,1.40),'special-9':(0,.08,1),'special-10':(.02,.05,1.12)}      # so that the whole movement stays in the picture: right, up (metres on the board), further away
SIZE=.74      # the picture's height: what "wide" metres fill
def bones(c):
    """(turn 3x3, place, size) for 14 joints a person: body, head, upper arms, forearms, thighs, shins, feet, gear, extra; in the picture"""
    V,mid,wide=view(c); k=SIZE/wide; W=c['whole']; L=np.array(c['lift'],float); put=lambda p:V@(W@np.asarray(p,float)+L-mid)*k; out=[]
    for f in c['people']:
        j=M.figure(f); at=np.array(getattr(f,'at',(0,0,0)),float); P=lambda v:put(np.array(v)+at); rows=[]
        def axes(z,x): z=np.asarray(z,float); z=z/np.linalg.norm(z); x=np.asarray(x,float); x=x-z*(x@z); x/=np.linalg.norm(x) or 1; return V@W@np.stack([x,np.cross(z,x),z],1)
        up=np.array(j['up']); low=max(0,1-max(0,up[1])) if c['num'] in(0,) and c['gear']!='sled' else 0; tip=min(.85,low*1.1); hu=up*(1-tip)+np.array((0,1.,0))*tip; neck=np.array(j['neck']); hu/=np.linalg.norm(hu); head=neck+hu*.16-np.cross(hu,np.array(j['right']))*-.0+np.array(j['ahead'])*.05*(1-tip)+(up*.05*tip)
        rows+=[(axes(j['up'],j['right']),P(j['hips']),k),(axes(hu,j['right']),P(head),k)]
        arms,fore,thigh,shin,feet=[],[],[],[],[]
        for i,_ in M.SIDES:
            q=j[i]; S,E,Hn=(np.array(q[n]) for n in('shoulder','elbow','hand')); a=E-S; b=Hn-E; h=np.cross(a,b); h=h if np.linalg.norm(h)>1e-4 else np.array(j['right']); arms.append((axes(a,h),P(S),k)); fore.append((axes(b,h),P(E),k))
            A,K,N=(np.array(q[n]) for n in('hip','knee','ankle')); a=K-A; b=N-K; h=np.cross(a,b); h=h if np.linalg.norm(h)>1e-4 else np.array(j['right']); thigh.append((axes(a,h),P(A),k)); shin.append((axes(b,h),P(K),k)); feet.append((V@W@mat(q['toes']),P(N),k))
        out.append(rows+arms+fore+thigh+shin+feet)
    G=c['Mb']; deck=np.array((0,-M.DECK,0)); gear=(V@W@G[:3,:3],put(G[:3,3]+deck),k); x=c['ex']; n=np.linalg.norm(x[:3,0]); ex=(V@W@(x[:3,:3]/n),put(x[:3,3]),k*n)
    if c['extra'] in(2,4,5): ex=(V@x[:3,:3],V@(x[:3,3]-mid)*k,k)      # these stand on the ground
    return [r+[gear,ex] for r in out]
def down(c): return tuple(c['whole'].T@np.array((0,-1,0)))
def wind(c): q=SPEC.get(c['num']); return (-q['spin']*c['s']/360)%1 if q else 0.
def key(name): return KEY.get(name,.5)
if __name__=='__main__':
    for n in CLIPS:
        short=reach=0; lo=np.full(2,9.); hi=-lo
        for i in range(25):
            c=clip(n,i/24)
            for f in c['people']:
                j=M.figure(f); short=max(short,*(j[q]['short'] for q in(0,1))); reach=max(reach,*(j[q]['reach'] for q in(0,1))) if .35<i/24<.65 else reach
            for b in bones(c):
                p=np.array([r[1][:2] for r in b[:13]]); lo=np.minimum(lo,p.min(0)); hi=np.maximum(hi,p.max(0))
        print(f"{n:12} leg short {short:.2f}  hand off {reach:.2f}  x {lo[0]:+.2f} {hi[0]:+.2f}  y {lo[1]:+.2f} {hi[1]:+.2f}",'  <<' if short>.04 or lo[1]<-.33 or hi[1]>.33 or hi[0]>.58 or lo[0]<-.58 else '')
