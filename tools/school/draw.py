"""Drawing kit for the sketches: metres on the board, x right, z up from the middle. All shapes are our own."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
R='R:/UNITY/Altspace/Alpspace/'; E_='E:/ClaudeWork/alpspace_school/'
ANTON=R+'Assets/ThirdParty/Anton/Anton.ttf'
GOLD,CREAM,NIGHT,INK,ICE,RED,GREEN=(255,196,48),(255,244,222),(24,32,58),(16,20,36),(170,214,255),(222,50,40),(40,170,110)
FAM=dict(ride=(40,140,215),turns=(240,128,24),grabs=(38,158,96),board=(214,52,48),specials=(128,62,184),arms=(236,178,28),sled=(18,150,160),points=(36,58,130))
def mixc(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
class C:
    def __init__(s,w,h,k=1250,bg=NIGHT,ss=2):
        s.w,s.h,s.k=w,h,k*ss; s.ss=ss; s.im=Image.new('RGBA',(round(w*s.k),round(h*s.k)),bg+(255,)); s.d=ImageDraw.Draw(s.im); s.least=9
    def p(s,x,z): return ((x+s.w/2)*s.k,(s.h/2-z)*s.k)
    def rr(s,x,z,w,h,r,fill,line=None,lw=0,top=None):
        """rounded box round its middle; top: lighter colour at the upper edge"""
        a=s.p(x-w/2,z+h/2); b=s.p(x+w/2,z-h/2); box=[*a,*b]
        if top is None: s.d.rounded_rectangle(box,r*s.k,fill=fill,outline=line,width=round(lw*s.k)); return
        W,H=round(b[0]-a[0]),round(b[1]-a[1]); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([0,0,W-1,H-1],r*s.k,fill=255); g=np.linspace(0,1,H)[:,None,None]; a_=(np.array(top)*(1-g)+np.array(fill)*g); s.im.paste(Image.fromarray(np.broadcast_to(a_,(H,W,3)).astype('u1')),(round(a[0]),round(a[1])),m)
        if line: s.d.rounded_rectangle(box,r*s.k,outline=line,width=round(lw*s.k))
    def poly(s,pts,fill): s.d.polygon([s.p(*q) for q in pts],fill=fill)
    def disc(s,x,z,r,fill,line=None,lw=0): a=s.p(x-r,z+r); b=s.p(x+r,z-r); s.d.ellipse([*a,*b],fill=fill,outline=line,width=round(lw*s.k))
    def line(s,pts,w,fill):
        q=[s.p(*p) for p in pts]; s.d.line(q,fill=fill,width=round(w*s.k),joint='curve')
        for p in (q[0],q[-1]): r=w*s.k/2; s.d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=fill)
    def size(s,t,cap):
        f=ImageFont.truetype(ANTON,round(cap*s.k/.73)); b=f.getbbox(t); return f,(b[2]-b[0])/s.k
    def text(s,t,x,z,cap,fill,a='m',maxw=None,shadow=None):
        """z: middle of the capitals. Shrinks until it fits, and tells how small it got"""
        f,w=s.size(t,cap)
        while maxw and w>maxw: cap*=.97; f,w=s.size(t,cap)
        s.least=min(s.least,cap); b=f.getbbox('H'); px,py=s.p(x,z); ox={'l':0,'m':-w*s.k/2,'r':-w*s.k}[a]-f.getbbox(t)[0]; py-=(b[1]+b[3])/2
        if shadow: s.d.text((px+ox+cap*.06*s.k,py+cap*.08*s.k),t,font=f,fill=shadow)
        s.d.text((px+ox,py),t,font=f,fill=fill); return w
    def arc(s,x,z,rx,rz,a0,a1,w,fill,head=True,tilt=0):
        """bent arrow, degrees counter-clockwise, thicker to its point"""
        n=60; t=math.radians(tilt); P=lambda a,k=0:(lambda c,d:(x+c*math.cos(t)-d*math.sin(t),z+c*math.sin(t)+d*math.cos(t)))((rx+k)*math.cos(math.radians(a)),(rz+k)*math.sin(math.radians(a)))
        out=[];inn=[]
        for i in range(n+1): a=a0+(a1-a0)*i/n; q=w*(.25+.75*i/n)/2; out.append(P(a,q)); inn.append(P(a,-q))
        s.poly(out+inn[::-1],fill)
        if head: d=math.copysign(1,a1-a0); q=P(a1+d*math.degrees(w*1.9/max(rx,rz))); s.poly([P(a1,w*1.25),q,P(a1,-w*1.25)],fill)
    def arrow(s,x,z,dx,dz,w,fill):
        l=math.hypot(dx,dz); ux,uz=dx/l,dz/l; nx,nz=-uz,ux; h=min(l*.55,w*1.5); m=(x+dx-ux*h,z+dz-uz*h)
        s.poly([(x+nx*w/2,z+nz*w/2),(m[0]+nx*w/2,m[1]+nz*w/2),(m[0]+nx*w*1.25,m[1]+nz*w*1.25),(x+dx,z+dz),(m[0]-nx*w*1.25,m[1]-nz*w*1.25),(m[0]-nx*w/2,m[1]-nz*w/2),(x-nx*w/2,z-nz*w/2)],fill)
    def sticker(s,name,x,z,size,clip=None,grey=False,edge=.008,flip=False,dark=.0):
        """a rendered rider with a cream paper edge; clip: (x,z,w,h,r) keeps it in its frame"""
        i=Image.open(E_+f'carved/{name}.png').convert('RGBA'); n=round(size*s.k); i=i.resize((n,n),Image.LANCZOS)
        if flip: i=i.transpose(Image.FLIP_LEFT_RIGHT)
        if grey: a=i.getchannel('A'); i=ImageEnhance.Color(i).enhance(.12); i=ImageEnhance.Brightness(i).enhance(1-dark); i.putalpha(a)
        pad=round(edge*s.k)+4; L=Image.new('RGBA',(n+2*pad,n+2*pad)); L.paste(i,(pad,pad)); a=L.getchannel('A')
        lay=Image.new('RGBA',s.im.size) if False else None; r=max(1,edge*s.k); small=a.resize((a.width//4,a.height//4)); big=small.filter(ImageFilter.MaxFilter(max(3,2*round(r/4)+1))).filter(ImageFilter.GaussianBlur(1.2)).resize(a.size,Image.BICUBIC).point(lambda v:255 if v>150 else 0 if v<90 else int((v-90)*4.25))
        px,py=s.p(x,z); o=(round(px-L.width/2),round(py-L.height/2)); base=Image.new('RGBA',L.size,(0,0,0,0)); base.paste((mixc(CREAM,(120,126,150),.55) if grey else CREAM)+(255,),(0,0),big); base.alpha_composite(L)
        if clip: m=Image.new('L',L.size,0); q=s.p(clip[0]-clip[2]/2,clip[1]+clip[3]/2); w=s.p(clip[0]+clip[2]/2,clip[1]-clip[3]/2); ImageDraw.Draw(m).rounded_rectangle([q[0]-o[0],q[1]-o[1],w[0]-o[0],w[1]-o[1]],clip[4]*s.k,fill=255); base.putalpha(ImageChops.multiply(base.getchannel('A'),m))
        s.im.paste(base,o,base)
    def scene(s,x,z,w,h,r,col,rays=True,seed=0,dim=False):
        """the poster behind a rider: sunburst, two ridges, snow"""
        W,H=round(w*s.k),round(h*s.k); y,X=np.mgrid[0:H,0:W].astype('f4'); u=X/W-.5; v=.5-y/H; a=np.arctan2(v*H/W+.18,u); ray=(np.sin(a*18)>0)*1.; f=np.clip(.55+v*.9,0,1)[...,None]; c=np.array(col,'f4'); im=c*(.72+.34*f)
        if rays: im=im*(1+.10*ray[...,None])
        rng=np.random.default_rng(seed+3)
        for k,(b,amp,t) in enumerate(((-.16,.15,.35),(-.27,.11,.72))):
            xs=np.linspace(-.5,.5,9); hs=b+amp*(rng.random(9)*.9+.1)*np.where(np.arange(9)%2,1,.25); ridge=np.interp(u[0],xs,hs); m=(v<ridge[None,:])[...,None]; im=np.where(m,im*(1-t)+np.array((236,244,255))*t,im)
        if dim: g=im.mean(2,keepdims=True); im=(im*.25+g*.75)*.50+np.array((20,24,44))*.5
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([0,0,W-1,H-1],r*s.k,fill=255); q=s.p(x-w/2,z+h/2); s.im.paste(Image.fromarray(np.clip(im,0,255).astype('u1')),(round(q[0]),round(q[1])),m)
    def check(s,x,z,r):
        s.disc(x,z,r*1.12,CREAM); s.disc(x,z,r,GREEN); s.line([(x-.48*r,z-.02*r),(x-.12*r,z-.40*r),(x+.52*r,z+.42*r)],r*.26,(255,255,255))
    def lock(s,x,z,r,col=CREAM):
        s.arc(x,z+.22*r,.46*r,.56*r,-10,190,.22*r/.75,col,False); s.arc(x,z+.22*r,.46*r,.56*r,190,-10,.22*r/.75,col,False); s.rr(x,z-.28*r,1.42*r,1.06*r,.16*r,col); s.disc(x,z-.20*r,.16*r,INK); s.rr(x,z-.42*r,.13*r,.34*r,.05*r,INK)
    # ---- controls. Each fills a square of side h round (x, z); the part to press is gold and has an arrow or rings beside it
    def smooth(s,pts,n=10):
        o=[]; N=len(pts)
        for i in range(N):
            a,b,c,d=(np.array(pts[(i+k)%N],float) for k in(-1,0,1,2))
            for t in np.arange(n)/n: o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
        return o
    BODY,EDGE=(232,236,246),(70,80,112)
    def stick(s,x,z,h,way=None,button=None):
        """the top of a controller: stick and two buttons"""
        b=s.smooth([(x-.06*h,z-.02*h),(x+.16*h,z-.02*h),(x+.30*h,z-.34*h),(x+.27*h,z-.53*h),(x+.13*h,z-.57*h),(x+.03*h,z-.42*h)]); s.poly(b,s.BODY); s.line(b+b[:1],h*.03,s.EDGE); z+=.09*h
        r=h*.42; s.disc(x,z,r,s.BODY,s.EDGE,h*.03); sx,sz=x-.12*h,z-.03*h; on=way is not None
        for n,(bx,bz) in dict(A=(.25,-.13),B=(.29,.13)).items():
            lit=button==n
            if way in('sides','right'): continue
            s.disc(x+bx*h,z+bz*h,h*(.150 if lit else .085),GOLD if lit else (60,70,100),INK if lit else None,h*.018); lit and s.text(n,x+bx*h,z+bz*h,h*.155,INK)
        s.disc(sx,sz,.235*h,(60,70,100)); ox,oz={'up':(0,1),'down':(0,-1),'left':(-1,0),'right':(1,0)}.get(way,(0,0)); s.disc(sx+ox*.065*h,sz+oz*.065*h,.155*h,GOLD if on else (150,160,190),INK,h*.018)
        for w_ in ({'sides':('left','right'),'along':('up','down'),'rest':()}.get(way,(way,)) if on else ()):
            ox,oz={'up':(0,1),'down':(0,-1),'left':(-1,0),'right':(1,0)}[w_]; s.arrow(sx+ox*.20*h,sz+oz*.20*h,ox*.40*h,oz*.40*h,.16*h,INK); s.arrow(sx+ox*.22*h,sz+oz*.22*h,ox*.34*h,oz*.34*h,.105*h,GOLD)
    def side(s,x,z,h,part):
        """a controller from the side: trigger in front, grip on the handle"""
        q=lambda P:[(x+a*h,z+b*h) for a,b in P]; t,g=part=='trigger',part=='grip'
        trig=s.smooth(q([(-.10,.14),(-.20,.13),(-.33,.02),(-.36,-.12),(-.28,-.15),(-.20,-.05),(-.08,.0)])); s.poly(trig,GOLD if t else (150,160,190)); s.line(trig+trig[:1],h*.022,INK if t else s.EDGE)
        body=s.smooth(q([(-.24,.24),(-.02,.36),(.22,.33),(.33,.20),(.30,.02),(.34,-.18),(.36,-.40),(.24,-.47),(.10,-.40),(.06,-.18),(-.02,.02),(-.20,.10)])); s.poly(body,s.BODY); s.line(body+body[:1],h*.026,s.EDGE)
        s.rr(x+.06*h,z+.40*h,.17*h,.05*h,.02*h,(60,70,100)); s.rr(x+.06*h,z+.36*h,.08*h,.05*h,.01*h,(60,70,100))
        gp=s.smooth(q([(.03,-.02),(.14,.0),(.16,-.12),(.17,-.26),(.10,-.30),(.01,-.24),(-.02,-.12)])); s.poly(gp,GOLD if g else (190,198,218)); s.line(gp+gp[:1],h*.024,INK if g else s.EDGE)
        if t: s.arrow(x-.50*h,z-.10*h,.17*h,.05*h,.10*h,GOLD)
        if g: s.arrow(x-.30*h,z-.16*h,.27*h,0,.11*h,GOLD)
    def key(s,x,z,w,h,t,lit=False,cap=None):
        s.rr(x,z-.05*h,w,h,.17*h,INK if not lit else (120,80,0)); s.rr(x,z,w,h*.96,.17*h,(214,220,234) if not lit else (236,160,20)); s.rr(x,z+.035*h,w-.14*h,h*.80,.12*h,(246,248,252) if not lit else GOLD); s.text(t,x,z+.035*h,cap or h*.40,(96,106,136) if not lit else INK,maxw=w-.22*h)
    def wasd(s,x,z,h,lit=''):
        k=h*.44
        for t,a,b in (('W',0,.5),('A',-1,-.5),('S',0,-.5),('D',1,-.5)): s.key(x+a*k*1.05,z+b*k*1.08,k,k,t,t in lit,k*.48)
    def mouse(s,x,z,h,left=True):
        s.rr(x,z,.60*h,.92*h,.28*h,s.BODY,s.EDGE,h*.03); m=Image.new('L',s.im.size,0) if False else None
        a=s.smooth([(x-.28*h,z+.06*h),(x-.28*h,z+.24*h),(x-.20*h,z+.40*h),(x-.06*h,z+.445*h),(x-.015*h,z+.42*h),(x-.015*h,z+.2*h),(x-.015*h,z+.06*h),(x-.12*h,z+.05*h)],8); s.poly(a,GOLD if left else s.BODY); s.line(a+a[:1],h*.024,INK); s.rr(x,z+.22*h,.085*h,.18*h,.04*h,(60,70,100))
    def done(s,grain=.10,seed=1):
        """smaller, with the grain of real boards under the paint"""
        im=s.im.convert('RGB').resize((s.im.width//s.ss,s.im.height//s.ss),Image.LANCZOS); g=Image.open(R+'Assets/Alpspace/Hub/Textures/HutTimber.png').convert('L').crop((60,640,1980,890)); W,H=im.size; rows=max(1,round(H/(s.k/s.ss*.215))); rh=math.ceil(H/rows); G=Image.new('L',(W,H)); rng=np.random.default_rng(seed)
        for i in range(rows): t=g.resize((int(W*1.3),rh),Image.BICUBIC); o=int(rng.integers(0,int(W*.3)+1)); t=t.transpose(Image.FLIP_LEFT_RIGHT) if i%2 else t; G.paste(t.crop((o,0,o+W,rh)),(0,i*rh))
        a=np.asarray(G,'f4')/255; a=a/a.mean(); k=1+grain*(a-1)*2.2; return Image.fromarray(np.clip(np.asarray(im,'f4')*np.clip(k,.55,1.25)[...,None],0,255).astype('u1'))
