"""The pictures of Shaders/AlpGlacier.shader, all made here: GlacierIce (what lies inside), GlacierSkin (the face of the ice), GlacierThings (what is frozen in; raw pictures from output/glacier/eggs.sh).
Every hidden thing has a body: how far each of its points comes out is in B, made from a depth map of its own picture (output/glacier/motifs/depth, 16 bit, near = 0; Depth Anything 3 on this PC), its metres from things.py ('thick').
glacier_tex.py <out folder> [ice] [skin] [things] [boat]   boat: the Frozen Wave's lifeboat, a picture of its own (WaveThing)"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as EDT, map_coordinates as MC, zoom, label
OUT = sys.argv[1].rstrip('/') + '/'; WHAT = sys.argv[2:] or ['ice', 'skin', 'things']; RAW = 'E:/ClaudeWork/alpspace_designs/glacier/raw/'; N = 512; K = 2; M = N * K
def fbm(seed, first, octaves, gain=.5, stretch=(1, 1), n=M):      # tiles; first: waves across the picture
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fy, fx = np.meshgrid(f / stretch[0], f / stretch[1], indexing='ij'); w = np.fft.fft2(r.standard_normal((n, n))); k = np.hypot(fx, fy); o = np.zeros((n, n)); a = 1.
    for i in range(octaves): c = first * 2 ** i; b = np.fft.ifft2(w * np.exp(-((k - c) / (c * .45)) ** 2)).real; o += b / b.std() * a; a *= gain
    return o / o.std()
def unit(a, lo=.5, hi=99.5): p, q = np.percentile(a, (lo, hi)); return np.clip((a - p) / (q - p), 0, 1)
def small(a): return a.reshape(N, K, N, K).mean((1, 3))
def sheets(seed, cells, squeeze, warp):
    """how far to the nearest crack, + on its one side and - on its other: straight edged plates of ice, every second one turned over. Halves of .5 m, the picture is 8 m wide"""
    r = np.random.default_rng(seed); P = r.random((cells, 2)) * M; side = r.permutation(np.arange(cells) % 2); y, x = np.mgrid[:M, :M].astype(float); wx, wy = fbm(seed + 1, 2, 4, .45) * warp, fbm(seed + 2, 2, 4, .45) * warp; x, y = x + wx, y + wy; best = np.full((M, M), 1e9); who = np.zeros((M, M), int)
    for i, (px, py) in enumerate(P):
        dx = (x - px + M / 2) % M - M / 2; dy = (y - py + M / 2) % M - M / 2; d = (dx * squeeze[0] + dy * squeeze[2]) ** 2 + (dy * squeeze[1]) ** 2; m = d < best; best[m] = d[m]; who[m] = i
    s = side[who] > 0; t = np.tile(s, (3, 3)); d = (EDT(t) - EDT(~t))[M:2 * M, M:2 * M] * 8. / M; return small(np.clip(d / .5, -1, 1)) * .5 + .5
def save(a, name): a = np.clip(a, 0, 1); Image.fromarray((a[::-1] * 255 + .5).astype(np.uint8), 'RGBA').save(OUT + name); print(name, a.shape, [round(float(a[..., i].mean()), 2) for i in range(4)])
if 'ice' in WHAT:
    r = np.random.default_rng(5); b = np.zeros((M, M))      # bubbles: strings of them that rose while the water froze, and single ones
    def dot(x, y, s, k): R = int(s * 3) + 1; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; q = np.hypot(xx, yy) / s; v = k * np.clip(1.6 - q, 0, 1) * (.55 + .45 * np.clip(q, 0, 1)); iy, ix = (yy + int(y)) % M, (xx + int(x)) % M; b[iy, ix] = np.maximum(b[iy, ix], v)
    for _ in range(9):      # a few groups: each a loose column, thick in its middle, with a cloud of small ones round it
        cx, cy = r.random(2) * M; wide, tall = r.uniform(14, 42), r.uniform(60, 190); big = r.uniform(1.8, 4.2)
        for _ in range(r.integers(3, 7)):
            x, y = cx + r.normal(0, wide * .5), cy + r.uniform(-tall, tall * .4); s = big * r.uniform(.5, 1.); lean = r.normal(0, .10); k = r.uniform(.4, 1)
            for j in range(r.integers(3, 15)): dot(x + r.normal(0, s * .8), y, s * r.uniform(.45, 1.15), k * r.uniform(.5, 1)); y += s * r.uniform(1.8, 13) ; x += lean * 12
        for _ in range(r.integers(20, 60)): dot(cx + r.normal(0, wide), cy + r.normal(0, tall * .6), r.uniform(1.0, 2.4), r.uniform(.15, .7))
    for _ in range(130): dot(*(r.random(2) * M), r.uniform(1.2, 2.8), r.uniform(.15, .6))
    for _ in range(7): dot(*(r.random(2) * M), r.uniform(5, 10), r.uniform(.3, .6))
    save(np.dstack([sheets(11, 9, (1.5, .62, .55), 9), small(b), small(unit(fbm(3, 2, 7, .62, (1, 1.5)))), sheets(29, 7, (.75, 1.25, -.5), 12)]), 'GlacierIce.png')
if 'skin' in WHAT:      # 4 m: hollows the wind and the sun have licked out, flutes the water ran down, frost on the ribs
    a = np.abs(fbm(41, 4, 2, .5, (1, .8))) ; h = .9 * G(np.minimum(a, 1.4), 3, mode='wrap') + .42 * np.abs(fbm(42, 7, 3, .5, (.28, 1.))) + .10 * fbm(43, 22, 3, .6); h = h / h.std(); px = 4. / M; hh = h * .016
    gx, gy = ((np.roll(hh, -1, i) - np.roll(hh, 1, i)) / (2 * px) for i in (1, 0)); n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); fine = fbm(44, 30, 4, .8); frost = unit(-h * .8 + fine * .55 + .6 * fbm(45, 3, 3)); hair = np.exp(-(fbm(46, 5, 3, .5, (.6, 1.)) / .035) ** 2) * (fbm(47, 2, 2) > .2); hair = G(hair.astype(float), .8, mode='wrap')
    save(np.dstack([small(n[..., 0]) * .5 + .5, small(n[..., 1]) * .5 + .5, small(frost), small(unit(hair, 0, 99.8))]), 'GlacierSkin.png')
if 'things' in WHAT:      # what is frozen in: the creator's own pictures on black (output/glacier/motifs). R light and dark, G what glows by itself, B how near the face, A cut-out. Places in the picture: CELL, the shader has the same
    from scipy.ndimage import gaussian_filter1d, binary_closing, binary_fill_holes, binary_erosion
    SRC = 'R:/UNITY/Altspace/Alpspace/output/glacier/motifs/'; import json; AW = 2048; PUT = {}; A_ = np.zeros((1024, AW, 4)); A_[..., 2] = .3
    BOX = dict(cabin=(220, 1076, 22, 1210), dragon=(24, 2140, 22, 698), claw=(84, 1156, 40, 1240), rexfish=(4, 1240, 88, 1154), toiletfish=(70, 1186, 50, 1190), ufoeye=(14, 1240, 66, 1148), ufoteeth=(100, 1152, 16, 1224), ufobutt=(12, 1240, 60, 1252))      # cut out of the pictures: x, x, y, y
    CELL = dict(dragon=(0, 332, 0, 1024), ufoeye=(336, 972, 464, 1024), ufoteeth=(976, 1464, 464, 1024), claw=(1468, 2048, 464, 1024), rexfish=(336, 840, 0, 460), ufobutt=(844, 1300, 0, 460), toiletfish=(1304, 1712, 0, 460), cabin=(1716, 2048, 0, 460))      # in the atlas, y from below; most room for the small jokes
    def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    WARM = GREEN = COOL = LAMP = ICY = 0; MADE = {t['pic']: dict(thick=t['thick'], high=t['high']) for t in eval(open('R:/UNITY/Altspace/Alpspace/output/glacier/things.py').read())}; MADE['claw']['ox'] = 183; MADE['dragon']['round_'] = 6; MADE['dragon']['fade'] = 4; MADE['rexfish']['fade'] = 22; MADE['claw']['fade'] = MADE['ufobutt']['fade'] = 18; MADE['cabin'].update(round_=16, fade=14)
    def ball(h):      # the eye: the ball stands out of its lids, and its pupil is a hole one looks into
        y, x = np.mgrid[:h.shape[0], :h.shape[1]].astype(float); ex, ey = (x - 627) / 613, (607 - y) / 541; white = smooth(.408 - .62 * ex * ex - ey, -.015, .05) * smooth(ey + .345 - .70 * ex * ex, -.015, .05); r2 = (ex / .95) ** 2 + ((ey - .03) / .62) ** 2; hole = 1 - smooth(np.hypot((ex - .212) / .150, (ey - .102) / .178), .55, 1.05)
        return h * (1 - white) + white * (np.clip(.50 + .42 * np.sqrt(np.clip(1 - r2, 0, 1)) + (h - G(h, 30)) * 1.2, 0, 1) - .42 * hole)
    MADE['ufoeye']['shape'] = ball
    def jaws(h):      # the small ship between the fangs: one thing of its own at one depth, its edges clean however slanting one looks; the throat behind it deep
        x0, x1, y0, y1 = BOX['ufoteeth']; y, x = np.mgrid[:h.shape[0], :h.shape[1]].astype(float); q = np.hypot((x - x0 - .5 * (x1 - x0)) / (.100 * (x1 - x0)), (y - y0 - .556 * (y1 - y0)) / (.052 * (y1 - y0))); k = 1 - smooth(q, .92, 1.06); return h * (1 - k) + k * .80
    MADE['ufoteeth']['shape'] = jaws
    def put(name, L, glow, near, cut, soft):
        """what lies deeper loses its sharpness and its edge: three blurs, mixed by nearness"""
        body = {k: v for k, v in MADE[name].items()}; L, glow, near, cut = rise(name, L, glow, cut, rows=BOX[name][3] - BOX[name][2], **body)
        x0, x1, y0, y1 = BOX[name]; X0, X1, Y0, Y1 = CELL[name]; pad = 5; W, H = X1 - X0 - 2 * pad, Y1 - Y0 - 2 * pad; turn = name == 'dragon'; yy_, xx_ = np.mgrid[:cut.shape[0], :cut.shape[1]]; cut = cut * smooth(np.minimum(np.minimum(xx_ - x0, x1 - xx_), np.minimum(yy_ - y0, y1 - yy_)), 0, 34); q = [a[y0:y1, x0:x1] for a in (L, glow, near, cut)]
        if turn: q = [np.rot90(a, 1) for a in q]      # lies on its side in the atlas: its back to the left, its head below
        h, w = q[0].shape; k = min(W / w, H / h); W2, H2 = int(w * k), int(h * k); L, glow, near, cut = q; far = 1 - near; o = []
        for a, pre in ((L, True), (glow, False), (near, False), (cut, False)):
            v = []
            for s in (.45 / k, soft * .5 / k, soft / k): b = G(a * cut if pre else a, s); v.append(b / np.maximum(G(cut, s), .02) if pre else b)
            f = np.clip(far * 1.1, 0, 2); o.append(np.where(f < 1, v[0] * (1 - f) + v[1] * f, v[1] * (2 - f) + v[2] * (f - 1)))
        o = np.stack(o, -1); im = np.stack([np.asarray(Image.fromarray(o[..., i].astype(np.float32)).resize((W2, H2), Image.LANCZOS)) for i in range(4)], -1)[::-1]; cx, cy = (X0 + X1) // 2, (Y0 + Y1) // 2; a, b = cy - H2 // 2, cx - W2 // 2; A_[a:a + H2, b:b + W2] = np.clip(im, 0, 1); PUT[name] = dict(cell=[(b + W2 / 2) / AW, (a + H2 / 2) / 1024, W2 / 2 / AW, H2 / 2048], wide=w / h); print(name, PUT[name])
    def rise(name, L, glow, cut, ox=0, thick=3., high=5., rows=1200, shape=None, round_=26, fade=34, bent=1., tilt=0.):
        """the body: 1 as far out as it comes, 0 the back. What turns away from the light (which falls in through the face, so from whoever looks) goes dark, hollows get no light, and the outline goes round into the dark instead of ending"""
        z = 1 - np.asarray(Image.open(SRC + 'depth/' + name + '.png')).astype(float) / 65535
        if ox: o = np.pad(z, ((0, max(0, cut.shape[0] - z.shape[0])), (ox, cut.shape[1] - z.shape[1] - ox)), mode='edge'); z = o[:cut.shape[0]]
        m = cut > .25; lo, hi = np.percentile(z[m], [1.5, 99.6]); h = np.clip((z - lo) / (hi - lo), 0, 1) ** bent; px = high / rows
        if shape: h = np.clip(shape(h), 0, 1)
        e = EDT(np.pad(m, 1))[1:-1, 1:-1]; t = np.clip(e / round_, 0, 1); body = .10 + .90 * h; h = body * np.sqrt(1 - (1 - t) ** 2) * m; H_ = G(h, 2.2) * thick; gy, gx = np.gradient(G(h * thick, 4.) / px); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); ny = -gy * nz      # -gy: picture rows run down
        hollow = sum(np.clip(G(H_, s_) - H_, 0, None) / (s_ * px) * w for s_, w in ((10, .55), (34, .9), (100, 1.1))); light = (.10 + .90 * smooth(nz, .10, .66)) * np.exp(-1.5 * hollow) * (1 + .22 * np.clip(-ny, -1, 1) * 1.) * (1 + .20 * smooth(h, .5, 1.))
        return np.clip(L * light, 0, 1), glow * np.exp(-.6 * hollow), np.clip(G(h, 1.4), 0, 1), cut * smooth(e, 2, fade) * np.maximum(smooth(nz, .03, .22), smooth(e, fade * .7, fade * 1.6))      # inside, a steep side is dark and hides the ice behind it; only at the outline it dissolves
        
    def source(name, dark, keep=(), close=0):
        a = np.asarray(Image.open(SRC + name + '.png').convert('RGB')).astype(float) / 255; v = a.max(-1); l, n = label(v < dark); e = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); m = ~np.isin(l, e[e > 0])
        if close: m = binary_fill_holes(binary_closing(np.pad(m, 60), iterations=close))[60:-60, 60:-60]
        for x0, x1, y0, y1, t in keep: w = np.zeros_like(m); w[y0:y1, x0:x1] = True; q = (v < t) & w; l, n = label(q); z = np.bincount(l.ravel()); z[0] = 0; m &= ~(z[l] > 60)      # openings one looks through
        rim = 4; inner = binary_erosion(m, iterations=rim); i = EDT(~inner, return_distances=False, return_indices=True); lum = a @ [.3, .55, .15]; safe = np.where(inner, lum, G(lum, 1.5)[tuple(i)] * .8); thin = m & ~(EDT(~inner) < rim * 2.2)      # the thin blue light round all of it goes: the edge takes what is further in
        safe = np.where(thin, lum * .75, safe); return a, np.where(m, safe, 0), m.astype(float), EDT(m)
    def even(L, m, s, k): b = G(L * m, s) / np.maximum(G(m, s), .02); return np.clip(L / (b + .06) * .30 * k + L * (1 - k), 0, 1)      # takes its own big light and shade away: the ice gives the light here
    yy = lambda a: np.mgrid[:a.shape[0], :a.shape[1]].astype(float)
    a, L, m, d = source('cabin', .045, ((660, 800, 180, 360, .05), (290, 800, 1040, 1185, .047))); y, x = yy(L); warm = np.clip((a[..., 0] - a[..., 2]) * 3.4 - .16, 0, 1) * smooth(y, 540, 580) * (1 - smooth(y, 850, 880)); lamp = np.exp(-((x - 651) ** 2 + (y - 640) ** 2) / 26. ** 2) * a[..., 0]; glow = np.clip(G(warm, 1.2) * .34 + lamp * .45, 0, 1)
    near = .80 - .36 * smooth(np.abs(x - 610 - (y - 700) * -.2), 120, 360) - .45 * smooth(400 - y, 0, 330) - .55 * smooth(y, 860, 1190); put('cabin', np.clip(L * 2.6, 0, 1) ** 1.5 * (1 - .9 * np.clip(glow * 3.6, 0, 1)) * .46, glow * m, np.clip(near, .25, 1), m, 5)
    a, L, m, d = source('dragon', .05, ((390, 460, 130, 185, .05), (250, 300, 305, 345, .05), (560, 1110, 400, 660, .075))); y, x = yy(L); turq = np.clip((a[..., 1] - a[..., 0]) * 1.9 - .22, 0, 1) * (1 - smooth(np.hypot(x - 790, (y - 500) * 1.1), 120, 260)); near = .95 - .55 * smooth(x, 600, 2100) - .25 * np.clip(.5 - L * 1.4, 0, .5)
    put('dragon', np.clip(even(L, m, 60, .3) * 1.9, 0, 1) ** 1.25, turq, np.clip(near, 0, 1), m * (1 - .55 * smooth(turq, .05, .4) * (L < .55)), 5); 
    from scipy.ndimage import map_coordinates as mc; from PIL import ImageDraw
    def wedge(butt, teeth, wide=740, cx=622, cy=606, tilt=-9, k0=4):
        """the saucer out of the jaws' picture, large, between the cheeks of the other: they give way, hug it and lie over the ends of its rim"""
        H,W=butt.shape[:2]; y,x=np.mgrid[:H,:W].astype(float)
        # the saucer alone: its outline by hand, in the jaws' picture
        P=[(135,560),(400,398),(462,338),(482,318),(500,284),(530,243),(570,207),(625,175),(690,157),(755,152),(820,160),(890,184),(945,218),(985,256),(1006,288),(1045,292),(1100,333),(1260,388),(1366,446),(1335,492),(1060,612),(1010,640),(945,678),(860,708),(745,718),(640,705),(560,680),(505,660),(440,662),(330,640),(150,582)]; s=252/1500; P=[(500+a*s,620+b*s) for a,b in P]
        m=Image.new('L',(1254*k0,1254*k0)); ImageDraw.Draw(m).polygon([(a*k0,b*k0) for a,b in P],fill=255); m=G(np.asarray(m.resize((1254,1254),Image.BOX),float)/255,.9)
        i=EDT(m<.97,return_distances=False,return_indices=True); src=teeth[tuple(i)]; src=np.where((m<.97)[...,None],np.stack([G(src[...,q],1.) for q in range(3)],-1),src)      # its edge takes what is further in
        c0=(500+750*s,620+505*s); k=wide/205.; a=np.radians(tilt); u=((x-cx)*np.cos(a)+(y-cy)*np.sin(a))/k+c0[0]; v=(-(x-cx)*np.sin(a)+(y-cy)*np.cos(a))/k+c0[1]
        S=np.stack([mc(src[...,q],[v,u],order=3,mode='constant') for q in range(3)],-1).clip(0,1); A=smooth(mc(m,[v,u],order=1,mode='constant'),.36,.72); S=(S+.55*(S-np.stack([G(S[...,q],3.2) for q in range(3)],-1))).clip(0,1)
        # the cheeks give way
        g=112*np.clip(np.exp(-((y-cy)/210)**2)-.10,0,1)/.9; d=x-cx; w=640.; sx=np.where(np.abs(d)>g,cx+np.sign(d)*w*(np.abs(d)-g)/(w-g),cx); B=np.stack([mc(butt[...,q],[y,sx],order=1,mode='nearest') for q in range(3)],-1); gap=smooth(np.abs(d),g+16,g-6)*smooth(g,0,22); B*=(1-gap)[...,None]
        dist=EDT(A<.5); ring=np.exp(-((dist-60)/24)**2); up=-np.gradient(G(A,26),axis=0); up=up/np.abs(up).max(); lum=1+ring*(.38+.55*np.clip(up,-1,1)); ang=np.arctan2(y-cy,(x-cx)*.5); fold=np.exp(-dist/46.)*np.exp(-((np.abs(d)-wide*.42)/110)**2)*(dist>0); lum*=1-.34*fold*smooth(np.sin(ang*34+np.sin(ang*13)*2),.1,.95)
        sh=np.clip(G(np.roll(A,16,0),24)*1.25,0,1); con=np.exp(-dist/9.); B=B*(lum*(1-.80*sh)*(1-.75*con))[...,None]
        # and lie over the ends of its rim
        ca,sa=np.cos(a+np.radians(-6)),np.sin(a+np.radians(-6)); over=np.zeros((H,W)); edge=np.zeros((H,W)); shade=np.zeros((H,W))
        for sd in (-1,1):
            tx,ty=cx+sd*wide*.5*ca+(0 if sd<0 else -8),cy+sd*wide*.5*sa+14; r=np.hypot((x-(tx+sd*120))/222.,(y-(ty-30*1))/205.); r+=.012*np.sin(y*.09+sd); o=smooth(r,1.012,.988); over=np.maximum(over,o); edge=np.maximum(edge,np.exp(-((r-.93)/.045)**2)*(r<1.01)); shade=np.maximum(shade,np.exp(-np.maximum(r-1,0)/.12))
        dark=(1-.72*shade)*(1-.25*smooth((y-cy),0,160)); C=B*(1-A[...,None])+(S*dark[...,None])*A[...,None]
        skin=np.stack([mc(butt[...,q],[y,cx+d*1.0],order=1) for q in range(3)],-1); skin=skin*(.62+.95*edge+.10)[...,None]*(1-.55*smooth(y-cy,40,200))[...,None]; f=over*smooth(G(A,10),.02,.25); C=C*(1-f[...,None])+skin*f[...,None]; A=A*(1-f)
        return C.clip(0,1),A,S*dark[...,None]
    def joke(name, solid=(), fade=0, top=None, bottom=None, light=None):
        """the square pictures. solid: ellipses that stay closed though black; fade: melts into the ice where it is black anyway; top, bottom: from, to"""
        a = np.asarray(Image.open(SRC + 'maybe/' + name + '.png').convert('RGB')).astype(float) / 255; v = a.max(-1); y, x = yy(v); l, n = label(v < .047); e = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); m = ~np.isin(l, e[e > 0]); z = np.bincount(l.ravel()); mean = np.bincount(l.ravel(), v.ravel()) / np.maximum(z, 1)
        for i in np.nonzero((z > 250) & (mean * 255 < 3.2))[0]:
            if i: m &= l != i      # truly black and closed in: one looks through
        if light is not None: a = light; m |= binary_fill_holes(m)
        for cx, cy, rx, ry in solid: m |= ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1
        lum = a @ [.3, .55, .15]; inner = binary_erosion(m, iterations=5); i = EDT(~inner, return_distances=False, return_indices=True); L = np.where(m, np.where(inner, lum, lum[tuple(i)] * .7), 0); M = m.astype(float); cut = M.copy(); d = EDT(m)      # the blue rim goes
        if fade:
            k = smooth(G(v * M, 12), *fade)
            for cx, cy, rx, ry in solid: k = np.maximum(k, 1 - smooth(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2, .7, 1.2))
            cut *= k
        if top: cut *= smooth(y, *top)
        if bottom: cut *= 1 - smooth(y, *bottom)
        return a, L, cut, x, y, d
    def oval(x, y, cx, cy, rx, ry, turn=0, edge=.35): c, s_ = np.cos(np.radians(turn)), np.sin(np.radians(turn)); u, w = x - cx, y - cy; return 1 - smooth(np.hypot((u * c + w * s_) / rx, (w * c - u * s_) / ry), 1 - edge, 1 + edge)
    teal = lambda a, k, t: np.clip((a[..., 1] - a[..., 0]) * k - t, 0, 1)
    def stand():
        """the giant's foot: what it stands on is the real snow in front of the wall, which hides the claws' tips. Its leg goes up into the dark and is gone before the crown.  The ship stands free between them"""
        W, H, ox = 1620, 1330, 183; Y, X = np.mgrid[:H, :W].astype(float); a, L, m, x, y, d = joke('claw'); im = Image.new('L', (1254, 1254), 0); ImageDraw.Draw(im).polygon([(484, 1026), (552, 968), (598, 878), (632, 810), (704, 872), (750, 1030), (742, 1142), (536, 1142)], fill=255); ship = G(np.asarray(im, float) / 255, 4); hide = oval(x, y, 612, 960, 210, 230, 0, .4) - ship * smooth(L, .20, .38)
        e = np.clip(even(L, m, 120, .42) * (1.75 + 1.0 * ship) * (1 - .62 * np.clip(hide, 0, 1)), 0, 1) ** 1.35; rim = np.exp(-((d - 9) / 6.) ** 2) * m * (1 - ship)
        def at(q): o = np.zeros((H, W)); o[:1254, ox:ox + 1254] = q; return o
        up = smooth(Y, 120, 800); M, S, B = np.clip(at(m), 0, 1), at(ship), at(rim); R = at(e) * (.30 + .70 * up) + B * .14 * up; M = M * smooth(Y, 190, 640); near = np.clip(.38 + .62 * smooth(Y, 120, 860), 0, 1)
        BOX['claw'] = (150, 1470, 150, H); put('claw', R, np.clip(B * M * .10 * (1 - up) * smooth(Y, 60, 400) + S * at(e) * .12 * M, 0, 1), near, M, 7)
    stand()
    a, L, m, x, y, d = joke('rexfish'); near = .95 - .55 * smooth(y, 480, 1100); put('rexfish', np.clip(even(L, m, 90, .45) * 2.1, 0, 1) ** 1.25, 0 * L, near, m, 6)
    a, L, m, x, y, d = joke('toiletfish', solid=[(627, 650, 340, 330)], fade=(.03, .15)); pot = oval(x, y, 625, 850, 78, 158, 0, .10) * smooth(L, .10, .30); near = .97 - .70 * smooth(np.hypot(x - 627, (y - 640) * .95), 330, 600); near = np.maximum(near, pot)
    fish = np.clip(even(L, m, 110, .5) * 1.5, 0, 1) ** 1.3; put('toiletfish', fish * (1 - pot) + pot * np.clip(L * 1.15, 0, 1) ** .95 * 1.25, 0 * L, near, m, 8)
    a, L, m, x, y, d = joke('ufoeye', solid=[(627, 600, 520, 220)]); hull = oval(x, y, 573, 562, 92, 34, -24, .16) * smooth(L, .30, .50); ex, ey = (x - 627) / 613, (607 - y) / 541; white = smooth(.408 - .62 * ex * ex - ey, -.02, .03) * smooth(ey + .345 - .70 * ex * ex, -.02, .03); iris = oval(x, y, 612, 590, 355, 300, 0, .06) * white
    near = np.maximum(white, 1 - .8 * smooth(np.hypot(ex, ey), .55, 1.)); put('ufoeye', np.clip(even(L, m, 130, .4) * (1.45 + .35 * iris), 0, 1) ** 1.15, np.clip(hull * (.10 + .75 * L) + iris * np.clip(L - .12, 0, 1) * .34, 0, 1), near, m * (1 - smooth(np.hypot(ex, ey * 1.01), .84, 1.)), 9)
    a, L, m, x, y, d = joke('ufoteeth', solid=[(627, 760, 330, 300), (480, 330, 250, 170), (780, 330, 250, 170)], fade=(.012, .075)); hull = oval(x, y, 627, 692, 108, 52, 0, .12); near = .97 - .75 * smooth(np.hypot((x - 627) * 1.15, y - 620), 330, 620); put('ufoteeth', np.clip(even(L, m, 120, .45) * 1.5, 0, 1) ** 1.25, np.clip(hull * (teal(a, 2.6, .12) + .55 * smooth(L, .25, .7)), 0, 1), np.maximum(near, hull), m, 8)
    pic = lambda q: np.asarray(Image.open(SRC + 'maybe/' + q + '.png').convert('RGB')).astype(float) / 255; both, hull, saucer = wedge(pic('ufobutt'), pic('ufoteeth')); a, L, m, x, y, d = joke('ufobutt', solid=[(622, 700, 130, 300)], fade=(.02, .10), top=(60, 250), bottom=(1200, 1254), light=both); sl = saucer @ [.3, .55, .15]; near = .95 - .55 * smooth(600 - y, 300, 620) - .16 * smooth(y - 600, 300, 620)
    R = np.clip(even(L, m, 140, .3) * 2.0, 0, 1) ** 1.5 * (1 - .15 * smooth(np.hypot(x - 622, y - 606), 250, 640)) * (1 + .5 * smooth(y, 820, 1000)); put('ufobutt', R * (1 - hull) + np.clip(sl * 1.2, 0, 1) ** 1.25 * .80 * hull, np.clip(hull * (teal(saucer, 1.7, .16) * (.10 + .62 * smooth(sl, .40, .9)) + .12 * smooth(sl, .80, .98)), 0, 1), np.maximum(near, smooth(G(hull, 6), .1, .6)), np.maximum(m, hull), 8)
    save(A_, 'GlacierThings.png'); json.dump(PUT, open('R:/UNITY/Altspace/Alpspace/output/glacier/cells.json', 'w'), indent=1)
if 'boat' in WHAT:      # the lifeboat with its captain: the creator's own picture, mirrored: bow and lantern to the left, where the arrows lead. Channels as above
    from scipy.ndimage import binary_erosion
    def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    a = np.asarray(Image.open('R:/UNITY/Altspace/Alpspace/output/glacier/motifs/wave/boat.png').convert('RGB')).astype(float)[:, ::-1] / 255; v = a.max(-1); H_, W_ = v.shape; y, x = np.mgrid[:H_, :W_].astype(float); l, n = label(v < .040); e = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); m = ~np.isin(l, e[e > 0]); z = np.bincount(l.ravel()); mean = np.bincount(l.ravel(), v.ravel()) / np.maximum(z, 1)
    open_ = np.nonzero((z > 90) & (mean * 255 < 4.5))[0]; m &= ~np.isin(l, open_[open_ > 0])      # loops of the rope, the gap under the lantern's hook
    lum = a @ [.3, .55, .15]; inner = binary_erosion(m, iterations=2); i = EDT(~inner, return_distances=False, return_indices=True); L = np.where(m, np.where(inner, lum, lum[tuple(i)] * .8), 0); M_ = m.astype(float); warm = np.clip((a[..., 0] - a[..., 2]) * 2.0 - .22, 0, 1); lx, ly = W_ - 1 - 1424., 440.; d = np.hypot(x - lx, (y - ly) * .8)
    glow = np.clip(smooth(G(a[..., 0], 1.5), .75, .98) * (1 - smooth(d, 34, 52)) + .42 * warm * L * (1 - smooth(d, 260, 520)) * (d > 40), 0, 1)
    sx = W_ - 1 - x; oars = smooth(.335 * sx + 400 - y, -6, 6) * (sx < 1075) * (sx > 290) * (y < 535); rope = (sx < 385) * (y < 655) * (1 - smooth(y, 600, 655) * (sx < 330)); far = np.maximum(oars, rope) * .62; near = np.clip(1 - np.maximum(far, .30 * (1 - smooth(sx, 220, 620))), 0, 1); near = G(near, 5)
    # its body, as with the things under the hut: how far out from the depth map, rounded at the outline, its own shade baked in
    dz = 1 - np.asarray(Image.open('R:/UNITY/Altspace/Alpspace/output/glacier/motifs/depth/boat.png')).astype(float)[:, ::-1] / 65535; lo, hi = np.percentile(dz[m], [1.5, 99.6]); h = np.clip((dz - lo) / (hi - lo), 0, 1); en = EDT(np.pad(m, 1))[1:-1, 1:-1]; h = (.10 + .90 * h) * np.sqrt(1 - (1 - np.clip(en / 9, 0, 1)) ** 2) * m; px = 12.4 / 1460; HG = G(h, 2.2) * 1.6; gy, gx = np.gradient(G(h * 1.6, 4) / px); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); hollow = sum(np.clip(G(HG, s_) - HG, 0, None) / (s_ * px) * w_ for s_, w_ in ((10, .55), (34, .9), (100, 1.1)))
    L = L * (.25 + .75 * smooth(nz, .10, .66)) * np.exp(-.7 * hollow) * (1 + .35 * (1 - h)); M_ = M_ * smooth(en, 0, 5) * np.maximum(smooth(nz, .03, .2), .55); near = np.clip(G(h, 1.4), 0, 1)
    out = []
    for q, pre in ((np.clip(L * 1.75, 0, 1) ** 1.05, True), (glow, False), (near, False), (M_, False)): A1, B1 = [(G(q * M_, s_) / np.maximum(G(M_, s_), .02) if pre else G(q, s_)) for s_ in (.8, 4.2)]; f = np.clip((1 - near) * .8, 0, 1); out.append(A1 * (1 - f) + B1 * f)
    o = np.stack(out, -1)[104:916, 50:1510]; im = np.stack([np.asarray(Image.fromarray(o[..., k].astype(np.float32)).resize((1008, 500), Image.LANCZOS)) for k in range(4)], -1); A_ = np.zeros((512, 1024, 4)); A_[..., 2] = .5; A_[6:506, 8:1016] = np.clip(im, 0, 1); save(A_[::-1], 'WaveThing.png'); print('lantern at', ((lx - 50) / 1460 * 1008 + 8) / 512 - 1, 1 - ((ly - 104) / 812 * 500 + 6) / 256, 'wide to high', 1460 / 812 * (1024 / 1008) / (512 / 500))
