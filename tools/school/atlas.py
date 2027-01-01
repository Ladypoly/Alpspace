"""One sheet of 2048 for the whole board: tile pictures, tabs, cards, control pictures, marks, timber. -> out/School.png and out/uv.json (u0, v0, u1, v1; v from below)"""
import json,math,sys; from draw import *; P=json.load(open(E_+'out/plan.json',encoding='utf8')); pl=P['plan']; FAMS=dict(ride='ride',turns='turns',grabs='grabs',off='board',specials='specials',arms='arms',sled='sled',points='points'); SZ=2048
def sprite(name):
    i=Image.open(E_+f't/{name}.png').convert('RGBA'); return i.crop(i.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
def stick_on(c,i,x,z,w,h,edge=.0065):
    """fits the cut-out rider into w x h round (x, z), with a thin cream paper edge"""
    k=min(w*c.k/i.width,h*c.k/i.height); i=i.resize((max(1,round(i.width*k)),max(1,round(i.height*k))),Image.LANCZOS); pad=round(edge*c.k)+3; L=Image.new('RGBA',(i.width+2*pad,i.height+2*pad)); L.paste(i,(pad,pad)); a=L.getchannel('A'); r=max(1,round(edge*c.k))
    big=a.filter(ImageFilter.MaxFilter(2*(r//2)+1)).filter(ImageFilter.MaxFilter(2*((r+1)//2)+1)).filter(ImageFilter.GaussianBlur(1)); base=Image.new('RGBA',L.size,CREAM+(0,)); base.putalpha(big); base.alpha_composite(L); sh=Image.new('RGBA',L.size,(8,12,30,0)); sh.putalpha(big.point(lambda v:int(v*.30)).filter(ImageFilter.GaussianBlur(r)))
    px,py=c.p(x,z); o=(round(px-L.width/2),round(py-L.height/2)); c.im.paste(sh,(o[0]+r,o[1]+r),sh); c.im.paste(base,o,base)
def sign(c,kind,x,z,h,front):
    """the way it turns, as seen in the picture: round the waist behind and before the rider, over the side for flips, up before him for a roll"""
    if kind in('right','left'):
        rx,rz=h*.42,h*.13; zz=z-h*.10
        if not front: c.arc(x,zz,rx,rz,-20,200,h*.045,CREAM,False)
        elif kind=='right': c.arc(x,zz,rx,rz,-28,-132,h*.075,GOLD)
        else: c.arc(x,zz,rx,rz,208,312,h*.075,GOLD)
    elif front and kind=='front': c.arc(x,z,h*.40,h*.44,62,-18,h*.075,GOLD)
    elif front and kind=='back': c.arc(x,z,h*.40,h*.44,-52,28,h*.075,GOLD)
    elif kind=='roll':
        if not front: c.arc(x+h*.30,z,h*.10,h*.34,90,270,h*.045,CREAM,False)
        else: c.arc(x+h*.30,z,h*.10,h*.34,-80,52,h*.07,GOLD)
def star(c,x,z,r,col): c.poly([(x+(r if i%2==0 else r*.46)*math.sin(i*math.pi/5),z+(r if i%2==0 else r*.46)*math.cos(i*math.pi/5)) for i in range(10)],col)
def flagged(c,x,z,h):
    c.line([(x-.32*h,z-.48*h),(x-.32*h,z+.48*h)],.07*h,INK); w=.17*h
    for i in range(4):
        for j in range(3): c.poly([(x-.28*h+(i+a)*w,z+.44*h-(j+b)*w+.03*h*math.sin((i+a)*1.5)) for a,b in((0,0),(1,0),(1,1),(0,1))],CREAM if (i+j)%2 else INK)
def flame(c,x,z,h):
    for k,col in((1,(255,110,20)),(.66,(255,190,40)),(.34,(255,244,190))): c.poly(c.smooth([(x+a*h*k,z-.44*h*(1-k)*.9+b*h*k) for a,b in((0,-.44),(.26,-.34),(.32,-.06),(.14,.18),(.05,.48),(-.08,.22),(-.30,.0),(-.26,-.34))]),col)
def clock(c,x,z,h):
    c.disc(x,z,h*.44,CREAM,INK,h*.05)
    for a in range(4): c.disc(x+.34*h*math.sin(a*math.pi/2),z+.34*h*math.cos(a*math.pi/2),h*.030,INK)
    c.line([(x,z),(x,z+.27*h)],.065*h,INK); c.line([(x,z),(x+.19*h,z-.10*h)],.065*h,RED); c.disc(x,z,.05*h,INK)
def radio(c,x,z,h):
    """a small walkie-talkie with waves on both sides"""
    c.line([(x-.13*h,z+.10*h),(x-.13*h,z+.50*h)],.055*h,CREAM); c.rr(x,z-.10*h,.42*h,.72*h,.07*h,CREAM); c.rr(x,z+.09*h,.28*h,.15*h,.02*h,INK)
    for q in range(3): c.rr(x,z-(.10+.10*q)*h,.26*h,.045*h,.02*h,INK)
    for s in(-1,1):
        for r in(.40,.58): c.arc(x,z+.06*h,r*h,r*h,*((-32,32) if s>0 else (148,212)),.060*h,GOLD,False)
ARROW=((-.20,.34),(-.20,-.30),(-.05,-.17),(.06,-.42),(.17,-.37),(.06,-.13),(.26,-.13))
def icon(c,n,x,z,h):
    V=dict(up='up',down='down',left='left',right='right',sides='sides',along='along',rest='rest')
    if n in V: c.stick(x,z,h*.84,V[n])
    elif n in('a','b'): c.stick(x,z,h*.86,None,n.upper())
    elif n in('trigger','grip'): c.side(x+.06*h,z,h*.92,n)
    elif n=='hands':
        for s in(-1,1): c.poly(c.smooth([(x+s*h*(.27+a),z+b*h) for a,b in((-.13,-.40),(.10,-.40),(.13,.02),(.10,.30),(.0,.36),(-.09,.28),(-.10,.06),(-.22,.10),(-.25,.0),(-.14,-.12))]),c.BODY); c.rr(x+s*h*.25,z-.40*h,.25*h,.11*h,.03*h,RED)
    elif n in('w','s','a-key','d','ad','ws','wasd'): c.wasd(x,z,h*.74,dict(w='W',s='S',d='D',ad='AD',ws='WS',wasd='').get(n,'A'))
    elif n=='space': c.key(x,z,h*.98,h*.42,'SPACE',True,h*.20)
    elif n=='shift': c.key(x,z,h*.92,h*.50,'SHIFT',True,h*.22)
    elif n=='backspace': c.key(x,z,h*.98,h*.50,'BACKSPACE',True,h*.19)
    elif n=='e': c.key(x,z,h*.62,h*.62,'E',True,h*.32)
    elif n=='mouse': c.mouse(x,z,h*.92)
    elif n=='click':
        q=[(x+a*h,z+b*h) for a,b in ARROW]; c.poly(q,CREAM); c.line(q+q[:1],.035*h,INK)
        for a in(1.2,2.1,3.0,3.9): c.line([(x+(-.20+r*math.cos(a))*h,z+(.34+r*math.sin(a))*h) for r in(.10,.16)],.04*h,GOLD)
    elif n=='snow':
        c.poly(c.smooth([(x+a*h,z+b*h) for a,b in((-.48,-.32),(-.40,-.14),(-.16,-.06),(.12,-.10),(.40,-.10),(.48,-.32),(.0,-.38))]),(236,244,255)); c.line([(x-.36*h,z-.02*h),(x-.28*h,z-.10*h),(x+.28*h,z-.02*h),(x+.38*h,z+.08*h)],.085*h,INK); c.line([(x-.34*h,z-.015*h),(x-.28*h,z-.08*h),(x+.28*h,z),(x+.36*h,z+.075*h)],.05*h,(40,140,215)); c.arrow(x,z+.42*h,0,-.30*h,.12*h,GOLD)
    elif n=='clock': clock(c,x,z,h*.96)
    elif n=='star': star(c,x,z-.02*h,h*.50,INK); star(c,x,z-.02*h,h*.42,GOLD)
    elif n=='flame': flame(c,x,z,h*.96)
    elif n=='flag': flagged(c,x+.02*h,z,h*.90)
    else: raise KeyError(n)
sets=[pl['sets'][i] for i in P['sets']]; EDGE,BAR=pl['edge'],pl['bar']; jobs=[]      # (key, width m, height m, painter, share of the sharpness)
def tile(page,i,t,w,h):
    def paint(c):
        c.scene(0,0,w,h,0,FAM[FAMS[page['id']]],seed=i+7*len(page['id'])); a=t['arrow']; r=min(h,w*1.12); x,z=w/2-.085,h/2-.085
        sign(c,a,0,0,r,False); stick_on(c,sprite(t['clip']),0,.03 if t['id']=='word' else -.02 if page['id']=='points' else 0,w*(.94 if a=='none' else .86),h*(.68 if t['id']=='word' else .90 if a=='none' else .84)); sign(c,a,0,0,r,True)
        if t['id']=='combo': c.disc(x,z,.070,CREAM); c.disc(x,z,.062,GOLD); c.text(t['name'].split()[-1],x,z,.050,INK,maxw=.105)
        if t['id'] in('new','race'): icon(c,dict(new='star',race='flag')[t['id']],x,z,.14)
        if t['id']=='endless': icon(c,'flame',x,z,.15)
        if t['id']=='word':
            n=len(t['name']); s=min(.10,(w-.04)/n)
            for q,l in enumerate(t['name']): on=q<5; c.rr((q-(n-1)/2)*s,-h/2+.065,s*.88,.095,.014,GOLD if on else (70,82,122)); c.text(l,(q-(n-1)/2)*s,-h/2+.065,.052,INK if on else CREAM)
    return paint
for p,(page,slots) in enumerate(zip(P['pages'],sets[1:])):
    for i,t in enumerate(page['tricks']): w,h=slots[i][2]-2*EDGE,slots[i][3]-EDGE-BAR; jobs.append((f'tile{p+1}_{i}',w,h,tile(page,i,t,w,h),1))
cw,ch=sets[0][0][2]-2*EDGE,sets[0][0][3]-2*EDGE
def card(i,clip,fam,arrow):
    def paint(c):
        c.scene(0,0,cw,ch,0,FAM[fam],seed=20+i); x=-.205; sign(c,arrow,x,0,.42,False); stick_on(c,sprite(clip),x,0,.36,.48); sign(c,arrow,x,0,.42,True); wx,wz,ww,wh=pl['card']['well']; c.rr(wx,wz,ww,wh,.024,(20,28,54))
        if i==0: c.arrow(x-.140,-.225,0,.15,.036,GOLD)
    return paint
for i,(n,f,a) in enumerate((('jump','ride','none'),('right','turns','right'),('backflip','board','back'),('board-none','grabs','none'))): jobs.append((f'card{i}',cw,ch,card(i,n,f,a),.92))
tw,th=pl['tabs']['keys'][0][2]-.016,pl['tabs']['keys'][0][3]-.016-.074
def tab(p,clip,f):
    def paint(c):
        c.scene(0,0,tw,th,0,FAM[f],seed=p); a='right' if f=='turns' else 'none'
        if clip: sign(c,a,0,0,.27,False); stick_on(c,sprite(clip),0,0,.31,th*.95,.005); sign(c,a,0,0,.27,True)
        else: c.disc(0,0,.108,CREAM); c.disc(0,0,.097,GOLD); c.text(P['pages'][-1]['tricks'][0]['name'].split()[-1],0,0,.092,INK,maxw=.165)
    return paint
for p,(page,clip) in enumerate(zip(P['pages'],('steer','right','board-up','toy-2','special-1','pose-1','wheelie',None))): jobs.append((f'tab{p+1}',tw,th,tab(p,clip,FAMS[page['id']]),.95))
def steer(i):
    def paint(c):
        lo,hi=[((196,52,44),(226,74,62)),((196,130,20),(232,164,40)),((40,104,196),(64,134,226)),((14,104,92),(26,138,120)),((92,48,150),(126,76,190))][i]; c.rr(0,0,.52,.30,0,lo,top=hi); ink=CREAM; l=c.line
        if i==0: c.stick(0,0,.215,'sides')
        if i==1: l([(-.055,-.10),(-.03,-.02),(.03,.055)],.040,ink); c.disc(.062,.100,.032,ink); l([(.02,.045),(.085,.0)],.022,ink); l([(.01,.04),(-.06,.035)],.022,ink); c.arc(-.01,-.06,.15,.15,62,22,.030,GOLD)
        if i==2: l([(0,-.10),(0,.04)],.042,ink); c.disc(0,.095,.032,ink); l([(0,.04),(.115,-.035)],.024,ink); l([(0,.04),(-.115,.095)],.024,ink); c.disc(.115,-.035,.020,GOLD); c.disc(-.115,.095,.020,GOLD); c.arrow(.115,-.055,0,-.060,.026,GOLD)
        if i==3: l([(-.17,0),(.17,0)],.014,CREAM); c.disc(0,0,.070,(18,116,102)); c.poly(c.smooth([(-.095,0),(-.045,.043),(0,.055),(.045,.043),(.095,0),(.045,-.043),(0,-.055),(-.045,-.043)]),CREAM); c.disc(0,0,.036,INK); c.disc(.012,.012,.011,CREAM)
        if i==4: radio(c,0,0,.215)
    return paint
for i in range(5): w,h=(pl['steer']['keys'][0] if i<3 else pl['steer']['steady'] if i==3 else pl['steer']['radio'])[2:]; jobs.append((f'steer{i}',w-.024,h-.024-.080,steer(i),.95))
ICONPX,TIM=100,150; BADGE=('up','right','down','left','sides')
def pack(k):
    """shelves, the highest pictures first"""
    boxes=[(key,round(w*k*q),round(h*k*q),paint,w,h) for key,w,h,paint,q in jobs]+[(f'icon{i}',ICONPX,ICONPX,n,0,0) for i,n in enumerate(P['icons']) if i]+[(f'badge{d}_{n}',60,60,None,0,0) for d in(0,1) for n in BADGE]+[('check',76,76,None,0,0),('lock',76,76,None,0,0),('white',32,32,None,0,0),('grain',380,150,None,0,0)]
    boxes.sort(key=lambda b:(-b[2],-b[1])); shelves=[]; out={}; y=0
    for b in boxes:
        for s in shelves:
            if b[2]<=s[1] and s[2]+b[1]+4<=SZ: out[b[0]]=(s[2],s[0],b); s[2]+=b[1]+4; break
        else: shelves.append([y,b[2],b[1]+4]); out[b[0]]=(0,y,b); y+=b[2]+4
    return out,y
k=800
while pack(k)[1]>SZ-TIM-4: k-=2
place,used=pack(k); A=Image.new('RGBA',(SZ,SZ),(255,255,255,0)); UV={}
for key,(x,y,(_,W,H,paint,w,h)) in place.items():
    UV[key]=[(x+.5)/SZ,1-(y+H-.5)/SZ,(x+W-.5)/SZ,1-(y+.5)/SZ]
    if callable(paint): c=C(w,h,k=max(W/w,H/h),bg=NIGHT,ss=3); paint(c); A.paste(c.im.convert('RGBA').resize((W,H),Image.LANCZOS),(x,y)); continue
    c=C(1,H/W,k=W,ss=4); clear=lambda col:c.im.paste(col+(0,),(0,0,*c.im.size)); im=None
    if key.startswith('icon'): clear((32,42,78)); icon(c,paint,0,0,.94)
    elif key.startswith('badge'):
        d,n=key[5],key[7:]; clear((20,28,54)); o=dict(up=(0,1),down=(0,-1),left=(-1,0),right=(1,0))
        if d=='1': c.disc(0,0,.49,INK); c.disc(0,0,.43,GOLD); c.text(dict(up='W',down='S',left='A',right='D',sides='A D')[n],0,0,.46 if n!='sides' else .32,INK,maxw=.70)
        else:
            c.disc(0,0,.49,INK); c.disc(0,0,.43,(60,70,104))
            if n=='sides': c.arrow(.02,0,-.38,0,.17,GOLD); c.arrow(-.02,0,.38,0,.17,GOLD)
            else: a,b=o[n]; c.arrow(-a*.30,-b*.30,a*.64,b*.64,.22,GOLD)
    elif key=='check': clear(CREAM); c.check(0,0,.43)
    elif key=='lock': clear((20,28,54)); c.disc(0,0,.49,INK); c.lock(0,.02,.33)
    elif key=='white': c.im.paste((255,255,255,255),(0,0,*c.im.size))
    elif key=='grain': g=Image.open(R+'Assets/Alpspace/Hub/Textures/HutTimber.png').convert('L').crop((60,640,1560,890)).resize((W,H),Image.BICUBIC); a=np.asarray(g,'f4'); v=Image.fromarray(np.clip(232*(1+.34*(a/a.mean()-1)),120,255).astype('u1')); im=Image.merge('RGBA',[v,v,v,Image.new('L',(W,H),255)])
    A.paste(im or c.im.resize((W,H),Image.LANCZOS),(x,y))
tim=Image.open(R+'Assets/Alpspace/Hub/Textures/HutTimber.png').convert('RGB'); a,b=tim.size; A.paste(tim.crop((0,round(b*(1-.700)),a,round(b*(1-.562)))).resize((SZ,TIM),Image.LANCZOS).convert('RGBA'),(0,SZ-TIM)); UV['timber']=[0,2/SZ,1,(TIM-2)/SZ]; UV['k']=k
A.save(E_+'out/School.png'); bg=Image.new('RGB',A.size,(90,90,90)); bg.paste(A,(0,0),A); bg.save(E_+'out/School_look.png'); json.dump(UV,open(E_+'out/uv.json','w')); print('pixels a metre',k,'used',used+TIM,'of',SZ,len(place),'pictures')
