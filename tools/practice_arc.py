"""The grind rail of the trick ramp: a steel rail on a larch log that leaves the run's left bank, goes over the gorge on an arch of two logs and comes down to the landing on trestles.
practice_shape.py calls add(): meshes Arc, ArcSolid (what one bumps into; the steel itself is a row of triggers, PracticeBuild.Arc) and Arc_Far, all of it timber. Returns the rail's points for places.json."""
import numpy as np
from scipy.interpolate import PchipInterpolator
Z0, Z1, CATCH = -88., 46., -86.6      # where the rail begins (under the snow), ends, and from where on it is felt: along the whole left edge of the drop, so that whoever just keeps steering left ends on it and not in the crevasse

def line(S):
    """the steel's top along z: bent like a skater's line, as steep as a board without boost still gets over"""
    z = np.arange(Z0, Z1 + .01, .25); P = PchipInterpolator
    x = P([-88, -62, -56, -50, -42, -30, -18, -4, 10, 24, 36, 46], [-34.0, -34.0, -34.25, -35.1, -36.5, -37.7, -38.5, -39.0, -39.1, -38.9, -38.3, -37.5])(z)
    down = z[z >= -62]
    def up(k): s = P([-62, -58, -54, -50, -46, -42, -36, -30, -24, -18, -10, 0, 12, 22, 32, 40, 46], [-.52, -.24, .03, .28, .44, .52, .44, .28, .08, -.14 * k, -.46 * k, -.8 * k, -1.0 * k, -.95 * k, -.76 * k, -.60, -.55])(down); return S.run_y(-62) + 1.12 + np.r_[0, np.cumsum((s[1:] + s[:-1]) / 2 * .25)]
    end = float(S.hill(np.array([-37.5]), np.array([46.]))[0]) + .42; lo, hi = .5, 2.
    for _ in range(40): k = (lo + hi) / 2; lo, hi = (k, hi) if up(k)[-1] > end else (lo, k)
    y = np.interp(z, down, up(k)); low = S.run_y(z) + P([-88, -86.6, -64, -60.6, -58, -54, -50, -47, -44, -41], [-.6, .3, .3, .35, .5, .65, .95, 1.3, 1.45, float(np.interp(-41, z, y) - S.run_y(-41.))])(np.minimum(z, -41)); return z, x, np.where(z < -41, low, y)      # knee high beside the run at first: one steers onto it, no jump

def arc(S, far=False, solid=False):
    """the whole of it: near, far (thin things and snow left out) or what one bumps into"""
    P = PchipInterpolator; SNOW = np.array([.80, .84, .92]); w = S.Wood(); z, x, y = line(S); at=lambda q: np.stack([np.interp(q,z,x),np.interp(q,z,y),q],-1); Y=lambda a,b: np.array([a,b])
    q=np.r_[Z0,CATCH,np.linspace(-81,-68,3),np.arange(-65,-45,2.),np.arange(-43,Z1-2,3.),Z1-1.5,Z1]
    top=at(q); log=top-[0,.30,0]; log=log[q>10] if solid else log      # solid is only what stands on the landing: whoever leaves the run too far left, or a sled, flies through the slender logs over the gorge and is not thrown
    solid or w.rail(top-[0,.07,0],.17,.15,'iron',sides=4 if far else 6,tint=1.5,caps=True,under=1.)      # the steel one grinds on
    w.rail(log,.36,.34,'log_a',sides=4 if far else 6,caps=not far)      # the larch under it
    # the arch that carries it: two long logs from the rock of the nose over to the shoulder of the landing
    ax=P([-46.5,-41,-34,-26,11.5],[-35.3,-36.3,-37.35,-38.0,-39.1]); mid=lambda q: np.stack([ax(q),np.interp(q,z,y),q],-1); A=P([-46.5,-41,-34,-27,-20,-12,-4,4,11.5],[13.6,18.5,23.3,26.2,26.95,25.0,19.2,8.6,-6.2]); aq=np.r_[np.linspace(-46.5,-36,5),np.linspace(-32.5,4,12),8.,11.5]; aq=aq[aq>7] if solid else aq
    spread=lambda q: np.interp(q,[-46.5,-20,11.5],[.7,.42,1.55])
    for s in (-1,1): c=mid(aq); w.rail(np.stack([c[:,0]+s*spread(aq),A(aq),aq],1),.34,.34,'log_b',sides=4 if far else 6,caps=False)
    # iron lattice between the two
    b=np.linspace(-39.5,6,8 if far else 15)
    for i,q0 in enumerate([] if solid else b):
        t=at(q0)-[0,.42,0]; l=[np.array([mid(q0)[0]+s*spread(q0),float(A(q0)),q0]) for s in(-1,1)]
        for p in l: w.rail([p,t],.085,.085,'iron',sides=3,up=(0,0,1),tint=.8)
        w.rail(l,.13,.16,'beam_b',up=(0,1,0))
        if i<len(b)-1 and not far:
            q1=b[i+1]; up_first=(i<7); a=(l[i%2],at(q1)-[0,.42,0]) if up_first else (np.array([mid(q1)[0]+(1,-1)[i%2]*spread(q1),float(A(q1)),q1]),t); w.rail(a,.06,.06,'iron',sides=3,up=(1,0,0),tint=.8)
    # timber trestles down the landing, feet in the bank outside the open snow
    snow=lambda X,Z: float(S.hill(np.array([X]),np.array([Z]))[0])
    for q0 in (12.,19.,26.,33.):
        c=at(q0); h=c[1]-.45-snow(c[0],q0); s=.35+h*.13; feet=[np.array([c[0]+a*s,snow(c[0]+a*s,q0)-.5,q0]) for a in(-1,1)]; head=[c+[a*.20,-.42,0] for a in(-1,1)]
        for f,g in zip(feet,head): w.rail([f,g],.28,.28,'log_b',sides=4 if far else 5)
        for u in [] if far or solid else ([.45] if h<8 else [.3,.62]): p=[f+(g-f)*u for f,g in zip(feet,head)]; d=(p[1]-p[0])/np.linalg.norm(p[1]-p[0])*.35; w.rail([p[0]-d,p[1]+d],.12,.20,'beam_a',caps=False)
        w.rail([c+[-.55,-.52,0],c+[.55,-.52,0]],.20,.20,'beam_c',caps=True)
    # what the arch stands on: a crib of crossed logs, half snowed in
    for s in () if far else (-1,1):
        X=at(11.)[0]+s*1.5; g=snow(X,11.)
        for r in range(3):
            for o in (-.5,.5): d=np.array([.95,0,0]) if r%2 else np.array([0,0,.95]); c=np.array([X,g-.25+.30*r,11.])+(np.array([0,0,o]) if r%2 else np.array([o,0,0])); w.rail([c-d,c+d],.32,.32,'log_a',sides=5,caps=True)
        solid or w.rail([[X-.1,g+.62,10.2],[X-.1,g+.66,11.],[X-.1,g+.60,11.8]],1.3,.16,'beam_a',paint=SNOW,only=(0,1,3),under=1.)
    # snow on the logs, and lanterns
    for a,b_ in () if solid else ((-34,-23),(-21,-9)):
        for s in(-1,1): e=np.linspace(a+s,b_+s*.7,6); c=mid(e); w.rail(np.stack([c[:,0]+s*spread(e),A(e)+.17,e],1),.26,.10,'beam_a',paint=SNOW,only=(0,1,3),under=1.)
    for q0,s in () if far or solid else ((-43.,-1),(-20.,-1),(19.,-1)):
        c=at(q0); w.rail([c+[0,-.42,0],c+[s*.95,-.34,0]],.07,.07,'iron',sides=3,tint=.6); w.rail([c+[s*.9,-.34,0],c+[s*.9,-.55,0]],.03,.03,'iron',sides=3,up=(0,0,1),tint=.6); w.lantern(c[0]+s*.9,c[1]-1.0,c[2],1.15)
    w.done('ArcSolid' if solid else 'Arc' + S.tag_(far))

def add(S):
    arc(S); arc(S, far=True); arc(S, solid=True); z, x, y = line(S); q = np.r_[np.arange(CATCH, -67, 2.4), np.arange(-66.2, -30, 1.2), np.arange(-29.4, Z1 - 1, 2.4), Z1]
    return dict(catch=.9, points=[[round(float(np.interp(k, z, v)), 3) for v in (x, y)] + [round(float(k), 3)] for k in q])
