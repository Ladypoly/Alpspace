"""Paint the hut's texture sheets: surface colour only, no light (sRGB), smoothness in alpha (cut-out for HutSoft).
python tools/hub_tex.py [sheet ...]  reads output/hub/src (our own generated pictures) and output/hub/dl/tex (CC0)."""
import os, sys
import numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hub_sheets import R, S, SHEETS
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); SRC = ROOT + '/output/hub/src/'; DL = ROOT + '/output/hub/dl/tex/'; ART = ROOT + '/output/hub/art/'
OUT = ROOT + '/output/hub/deliver/Assets/Alpspace/Hub/Textures/'; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(5)
def load(p):
    p = p if os.path.isabs(p) else SRC + p; i = cv2.imread(p, cv2.IMREAD_COLOR); assert i is not None, p
    return i[..., ::-1].astype(np.float32) / 255
def quad(img, pts, w=900, h=900):
    """Cut a flat face out of a photo by its four corners (shares of the picture: top left, top right, bottom right, bottom left)."""
    H, W = img.shape[:2]; m = cv2.getPerspectiveTransform(np.float32([(x * W, y * H) for x, y in pts]), np.float32([(0, 0), (w, 0), (w, h), (0, h)])); return cv2.warpPerspective(img, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def box(f, x0, y0, x1, y1): i = load(f); H, W = i.shape[:2]; return i[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
def lin(c): c = np.clip(c, 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def enc(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def lum(c): return c @ np.array([.2126, .7152, .0722], np.float32)
def size(a, w, h): return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if w * h < a.shape[0] * a.shape[1] else cv2.INTER_CUBIC)
def hexlin(h): return lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32))
def noise(h, w, s, seed=0, wrap=True):
    n = np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32); n = ndi.gaussian_filter(n, s, mode='wrap' if wrap else 'reflect'); return n / (n.std() + 1e-9)
def wrapx(a, b=150):
    """Make a strip repeat along x: its last b pixels fade into what comes before its start."""
    w = a.shape[1] - b; t = np.linspace(0, 1, b, dtype=np.float32)[None, :, None]; t = t * t * (3 - 2 * t); o = a[:, :w].copy(); o[:, :b] = a[:, w:] * (1 - t) + a[:, :b] * t; return o
def edges(img, thr=.10):
    """Top and bottom of the wood in every column of a picture on a plain background, as smooth lines."""
    bg = np.median(np.concatenate([img[:12].reshape(-1, 3), img[-12:].reshape(-1, 3)]), 0); sat = img.max(2) - img.min(2); d = (np.abs(img - bg).max(2) > thr) & ((sat > .10) | (lum(img) < .30))
    d = ndi.binary_opening(d, np.ones((5, 5))); lab, n = ndi.label(d); k = np.argmax(ndi.sum(d, lab, range(1, n + 1))) + 1; d = ndi.binary_fill_holes(lab == k); xs = np.nonzero(d.sum(0) > .5 * np.median(d.sum(0)[d.sum(0) > 0]))[0]; x0, x1 = xs[0], xs[-1]
    t = np.array([np.argmax(d[:, x]) for x in range(x0, x1 + 1)], float); b = np.array([len(d) - 1 - np.argmax(d[::-1, x]) for x in range(x0, x1 + 1)], float); return x0, x1, ndi.median_filter(t, 61), ndi.median_filter(b, 61)
def rectify(img, w, h, round_=False, inset=.03, ends=.035):
    x0, x1, t, b = edges(img); n = len(t); u = np.linspace(ends, 1 - ends, w) * (n - 1); T = np.interp(u, range(n), ndi.gaussian_filter1d(t, 25)); B = np.interp(u, range(n), ndi.gaussian_filter1d(b, 25)); v = np.linspace(-1, 1, h)
    v = np.sin(np.radians(68) * v) * .985 if round_ else v * (1 - inset * 2); mx = np.repeat((u + x0)[None], h, 0).astype(np.float32); my = ((T + B) / 2 + v[:, None] * (B - T) / 2).astype(np.float32); return cv2.remap(img, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def flatten(c, sx, sy, k=1.0):
    """Take the photo's own light out: divide by its blurred brightness."""
    l = lum(c); m = np.exp(ndi.gaussian_filter(np.log(l + .01), (sy, sx), mode='nearest')); return c * (np.exp(np.log(m + 1e-6).mean()) / m)[..., None] ** k
def tone(c, target, k=.6, val=1.0, con=1.0):
    """Pull the mean colour towards a wanted one (k), keep the grain; con changes contrast."""
    m = c.reshape(-1, 3).mean(0); t = hexlin(target); g = (t / m) ** k; l = np.maximum(lum(c)[..., None], 1e-4) / lum(m); return np.clip(c * g * val * l ** (con - 1), 0, 1)
def sharp(c, s=1.2, k=.6): b = cv2.GaussianBlur(c, (0, 0), s); return np.clip(c + (c - b) * k, 0, 1)
def crevice(c, s=5, k=.35):
    """Dirt gathers where the surface is deep: darken what is darker than its neighbourhood."""
    l = lum(c); d = np.clip(1 - l / (ndi.gaussian_filter(l, s, mode='wrap') + 1e-4), 0, 1); return c * (1 - k * d)[..., None]
SH = {}
def put(name, c, a):
    r = R[name]; s = SH.setdefault(r['sheet'], np.zeros((S, S, 4), np.float32)); c = size(c, r['w'], r['h']) if c.shape[:2] != (r['h'], r['w']) else c; a = np.broadcast_to(a, c.shape[:2]) if np.ndim(a) < 2 else size(a.astype(np.float32), r['w'], r['h'])
    p = 8; q = np.dstack([enc(c), np.clip(a, 0, 1)]); q = np.pad(q, ((p, p), (p, p), (0, 0)), mode='wrap' if False else 'edge') ; y0, x0 = r['y'] - p, r['x'] - p; y1, x1 = y0 + q.shape[0], x0 + q.shape[1]
    sy, sx = max(0, -y0), max(0, -x0); ey, ex = max(0, y1 - S), max(0, x1 - S); dst = s[y0 + sy:y1 - ey, x0 + sx:x1 - ex]; src = q[sy:q.shape[0] - ey, sx:q.shape[1] - ex]; core = np.zeros(src.shape[:2], bool); core[p - sy:p - sy + r['h'], p - sx:p - sx + r['w']] = True; m = core | (dst.sum(2) == 0); dst[m] = src[m]
def wood(name, file, target, k=.55, sm=.35, val=1.0, con=1.0, round_=False, full=False, edge=.0, flat=.8, polish=.10, sat=1.0, img=None):
    r = R[name]; img = load(file) if img is None else img; w = S + 150; c = size(img[int(img.shape[0] * .03):int(img.shape[0] * .97)], w, r['h']) if full else rectify(img, w, r['h'], round_, .01 if not round_ else 0)
    c = lin(c); c = flatten(c, 260, 60 if not round_ else 34, flat); m = cv2.GaussianBlur(c, (0, 0), 170); c = c * (c.reshape(-1, 3).mean(0) / m) ** .75; c = tone(c, target, k, val, con); L_ = lum(c)[..., None]; c = np.clip(L_ + (c - L_) * sat, 0, 1); c = wrapx(c); c = sharp(crevice(c)); l = lum(c); v = np.linspace(-1, 1, r['h'])[:, None]
    if edge: e = np.clip((np.abs(v) * r['h'] / 2 - (r['h'] / 2 - 5 - 2 * noise(1, S, 30, r['y']))) / 5, 0, 1); c = c * (1 - edge * e)[..., None]      # the gap between two boards
    a = sm + polish * np.clip(noise(r['h'], S, 26, r['y'] + 3), -1.5, 1.5) - .9 * np.clip(.75 - l / (ndi.gaussian_filter(l, 9, mode='wrap') + 1e-4), 0, 1); put(name, c, a * np.where(l < .012, .3, 1))
def patch(name, img, target=None, k=.5, sm=.1, val=1.0, con=1.0, fl=.7, crop=.02, cre=.4, sm_l=0.0, flipv=False):
    r = R[name]; h, w = img.shape[:2]; img = img[int(h * crop):int(h * (1 - crop)), int(w * crop):int(w * (1 - crop))]; h, w = img.shape[:2]; asp = r['w'] / r['h']
    if w / h > asp: img = img[:, (w - int(h * asp)) // 2:][:, :int(h * asp)]
    else: img = img[(h - int(w / asp)) // 2:][:int(w / asp)]
    c = lin(size(img, r['w'], r['h'])); c = flatten(c, 120, 120, fl) if fl else c; c = tone(c, target, k, val, con) if target else np.clip(c * val, 0, 1); c = crevice(sharp(c), 6, cre); l = lum(c); a = sm + sm_l * (l / l.mean() - 1); put(name, c, np.clip(a, 0, .95)); return c
def timber():
    wood('beam_a', 'beam_a.png', 'A07D58', k=.92, sm=.26); wood('beam_b', 'beam_b.png', '917050', k=.92, sm=.24, con=.85); wood('beam_c', 'beam_c.png', 'A9835A', sm=.30, k=.92)
    wood('log_a', 'logs_a.png', 'B8966C', k=.97, sm=.24, round_=True, con=.50, sat=.66); wood('log_b', 'logs_b.png', 'AC8E6C', k=.95, sm=.22, round_=True, con=.60, sat=.9)
    r = R['chink']; c = lin(size(load('mortar.png')[200:264, :], S + 150, r['h'])); c = wrapx(tone(c, '8D7F6B', .8)); v = np.abs(np.linspace(-1, 1, r['h']))[:, None, None]; put('chink', c * (1 - .45 * v ** 3), .06)
    i = load('end_log.png'); m = lum(i) > .06; ys, xs = np.nonzero(m); put('end_log', crevice(sharp(tone(lin(size(i[ys.min():ys.max(), xs.min():xs.max()], 512, 512)), 'A67C50', .5)), 5, .3), .15)
    patch('end_beam', quad(load('end_beam.png'), ((.36, .33), (.905, .245), (.885, .765), (.36, .87))), '8A6240', sm=.15); patch('bark', box('bark.png', .03, .36, .97, .66), '6A5442', .5, .08); patch('split', box('split.png', .08, .09, .92, .41), 'C79A62', .5, .14)
def boards():
    T = dict(fl_a='9E7C58', fl_b='956C4A', fl_c='A9835A', fl_d='8F6F50', fl_e='998169', fl_f='A27A52')
    for n, t in T.items(): wood(n, n + '.png', t, img=box('fl_e.png', .035, .275, .965, .655) if n == 'fl_e' else None, full=n == 'fl_e',  k=.9, sm=.62, edge=.86, polish=.12, con=.9)
    wood('ce_a', 'ce_a.png', 'B8925F', k=.9, sm=.14, edge=.9, polish=.04); wood('ce_b', 'ce_b.png', 'A67F55', k=.9, sm=.14, edge=.9, polish=.04); wood('plank', 'plank_a.png', 'AA7E50', k=.9, sm=.58, full=True, polish=.07, con=1.15)
def stone():
    g = box('stone_a.png', 0, 0, .7, .7); b = size(load(DL + 'rock_boulder_dry_diff.jpg')[300:1700, 300:1700], g.shape[1], g.shape[0]); g = np.clip(g * (.45 + .55 * (b / b.mean((0, 1)))), 0, 1)
    patch('stone_a', g, '8E8880', .55, .20, con=.72, sm_l=.10); patch('stone_b', box('stone_b.png', .175, .15, .82, .84), '8A7C6C', .5, .18, con=.95, sm_l=.10); patch('mortar', load('mortar.png'), '7C7265', .6, .06)
    patch('copper', box('copper.png', .06, .05, .93, .94), 'E6B69A', .85, .76, val=1.0, con=.62, sm_l=.16); patch('iron', box('iron.png', .12, .12, .88, .86), '4A4643', .7, .46, sm_l=.25); patch('ash', box('ash.png', .06, .06, .94, .94), None, 0, .03, fl=0, cre=.2, crop=.0); patch('char', box('char.png', 0, .10, 1, .92), None, 0, .10, fl=0, cre=.2)
    def polish(name, col, seed):      # cared-for metal: brushed lines, a breath of tarnish, a few hairline scratches
        r = R[name]; h, w = r['h'], r['w']; br = ndi.gaussian_filter(np.random.default_rng(seed).normal(size=(h, w)), (.6, 14)); br = br / br.std(); ta = np.clip(noise(h, w, 38, seed + 1), 0, 2); c = np.ones((h, w, 3), np.float32) * hexlin(col) * (1 + .030 * br)[..., None] * (1 - .10 * ta[..., None] * np.array([.7, 1, 1.3])); g = np.random.default_rng(seed + 2); q = np.zeros((h, w), np.float32)
        for _ in range(9): a = g.uniform(0, 6.28); x, y = g.uniform(0, w), g.uniform(0, h); l = g.uniform(8, 34); cv2.line(q, (int(x), int(y)), (int(x + l * np.cos(a)), int(y + l * np.sin(a))), 1.0, 1, cv2.LINE_AA)
        put(name, np.clip(c * (1 + .10 * q[..., None]), 0, 1), np.clip((.80 if name == 'brass' else .68) - .09 * ta - .012 * br - .10 * q, 0, .95))
    polish('brass', 'E0AE5C', 40); polish('metal', 'DEDEDE', 50); juke()
    r = R['bulb']; y, x = np.mgrid[-1:1:r['h'] * 1j, -1:1:r['w'] * 1j]; d = np.sqrt(x * x + y * y); g = np.clip(1 - d * .75, 0, 1)[..., None]; put('bulb', np.array([1.0, .62, .22]) * (.55 + .45 * g) + np.array([0, .2, .12]) * g ** 3, .8)
    put('black', np.full((R['black']['h'], R['black']['w'], 3), .012, np.float32), .35); r = R['enamel']; q = noise(r['h'], r['w'], 2, 9)[..., None]; put('enamel', np.clip(np.array([.72, .69, .62]) * (1 - .25 * (q > 2.6)), 0, 1), .86)
def juke(props=False):
    """The jukebox's prints: song cards, name plate, record label, grooves (v runs from the record's middle outwards)."""
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s); K_ = 8; done = lambda n, im, a: put(n, lin(np.asarray(im.convert('RGB').resize((R[n]['w'], R[n]['h']), Image.LANCZOS)).astype(np.float32) / 255), a)
    w, h = R['song']['w'] * K_, R['song']['h'] * K_; im = Image.new('RGB', (w, h), (246, 238, 218)); d = ImageDraw.Draw(im)
    for i, (t, s, c) in enumerate((('NEXT SONG', 'turn the record', (196, 44, 40)), ('LOUDER', 'wake the valley', (214, 140, 24)), ('QUIETER', 'let the snow fall', (40, 98, 168)))):
        y = i * h / 3; m = 14; d.rectangle((m, y + m, w - m, y + h / 3 - m), outline=c, width=14); d.rectangle((m, y + m, w - m, y + 140), fill=c); d.text((w / 2, y + 80), 'A%d' % (i + 1), font=F('ariblk.ttf', 96), fill=(250, 246, 234), anchor='mm'); d.text((w / 2, y + 244), t, font=F('ariblk.ttf', 134 if i else 124), fill=(34, 30, 34), anchor='mm'); d.text((w / 2, y + 376), s, font=F('georgiai.ttf', 104), fill=(90, 80, 74), anchor='mm')
    if props: done('song', im, .55)
    w, h = R['vlabel']['w'] * K_, R['vlabel']['h'] * K_; im = Image.new('RGB', (w, h), (214, 60, 48)); d = ImageDraw.Draw(im); d.rectangle((0, h * .56, w, h), fill=(248, 236, 208)); d.polygon([(w * .16, h * .56), (w * .38, h * .27), (w * .48, h * .40), (w * .62, h * .20), (w * .86, h * .56)], fill=(26, 34, 66)); d.polygon([(w * .62, h * .20), (w * .70, h * .325), (w * .64, h * .30), (w * .60, h * .35), (w * .56, h * .29)], fill=(250, 248, 240)); d.text((w / 2, h * .66), 'ALPSPACE', font=F('ariblk.ttf', 118), fill=(26, 34, 66), anchor='mm'); d.text((w / 2, h * .77), 'Hut Songs', font=F('georgiaz.ttf', 84), fill=(196, 44, 40), anchor='mm'); d.text((w / 2, h * .87), '45 RPM', font=F('ariblk.ttf', 54), fill=(26, 34, 66), anchor='mm'); d.ellipse((w * .47, h * .47, w * .53, h * .53), fill=(20, 20, 24)); 
    if props: done('vlabel', im, .6); return
    K_ = 4
    w, h = R['name']['w'] * K_, R['name']['h'] * K_; im = Image.new('RGB', (w, h), (168, 26, 28)); d = ImageDraw.Draw(im); d.rectangle((14, 14, w - 14, h - 14), outline=(244, 200, 110), width=9); d.text((w / 2, h / 2 - 8), 'Hut Songs', font=F('segoescb.ttf', 118), fill=(252, 236, 200), anchor='mm'); done('name', im, .8)
    r = R['groove']; v = np.linspace(0, 1, r['h'])[:, None]; g = .5 + .5 * np.sin(v * r['h'] * 2.1); gap = sum(np.exp(-((v - q) / .012) ** 2) for q in (.18, .42, .66, .985)); c = .010 + .012 * g + .035 * np.clip(gap, 0, 1); put('groove', np.repeat(np.repeat(c, r['w'], 1)[..., None], 3, 2).astype(np.float32), np.repeat(.62 + .2 * g, r['w'], 1).astype(np.float32))
def soft():
    def cl(name, img, target, k, val=1.0, con=1.0, crop=.0): patch(name, img, target, k, 1.0, val, con, .6, crop, .5)
    F = box('felt.png', .21, .10, .79, .68); cl('felt', F, '2E4A78', .9, con=.8); cl('felt_red', F[::-1], '9A3240', 1.0, con=.7); cl('tweed', box('tweed.png', .08, .08, .92, .92), '857A6E', .6); cl('nordic', box('nordic.png', .10, .13, .90, .91), None, 0); cl('knit', box('knit.png', .14, .10, .84, .90), 'D8CBB2', .6)
    p = load(DL + 'wool_boucle_diff.jpg'); cl('plaid', p[:2048], None, 0); f = pelt(); m = hide_mask(676); f = f * (.62 + .38 * np.clip(cv2.GaussianBlur(cv2.resize(m, f.shape[1::-1]), (0, 0), 34) * 2 - .75, 0, 1))[..., None]; patch('fur', f, 'E9DFCC', .8, 1, 1.0, .85, 0, .0, .3); r = R['fur']; SH['HutSoft'][r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w'], 3] = m
    h = load(DL + 'poly_wool_herringbone_diff.jpg'); cl('curtain', h[:1500, :1500], 'A63A34', 1.0)
    r = R['tuft']; f = lin(size(load('fur.png'), r['w'], r['h'])); f = tone(flatten(f, 60, 60, .8), 'EADFCB', .7); n = 620; A = np.zeros((r['h'], r['w']), np.float32); g = np.random.default_rng(3)      # hairs seen from above: separate locks with gaps between them
    for _ in range(n):
        x, y = g.uniform(0, r['w']), g.uniform(0, r['h']); a = g.normal(-1.57, .7); l = g.uniform(40, 95); pts = [(x + math_cos(a + .5 * np.sin(t * 3 + x)) * t * l, y + math_sin(a + .5 * np.sin(t * 3 + x)) * t * l) for t in np.linspace(0, 1, 9)]
        for k, (p0, p1) in enumerate(zip(pts, pts[1:])): cv2.line(A, tuple(int(q) for q in p0), tuple(int(q) for q in p1), float(1 - k / 11), max(1, int(9 - k)), cv2.LINE_AA)
    put('tuft', f * (.72 + .28 * A)[..., None], A)
math_cos, math_sin = np.cos, np.sin
def hide_mask(n, seed=0, grow=0.0):
    """A sheepskin seen from above: legs, neck and an edge of hanging locks that follow the hair."""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; a = np.arctan2(y, x); r = np.hypot(x, y); d = np.degrees(a); R_ = .66 + .08 * np.abs(np.cos(a)) ** 2
    for b, k, w in ((40, .26, 17), (140, .26, 17), (220, .26, 17), (320, .26, 17), (90, .16, 15), (270, .10, 12)): R_ = R_ + k * np.exp(-((((d - b) + 180) % 360 - 180) / w) ** 2)
    g = np.random.default_rng(seed); q = lambda m, s: np.interp((a + np.pi) / (2 * np.pi) * m, np.arange(m + 1), (lambda z: np.append(z, z[0]))(g.normal(size=m) * s)); return np.clip((R_ + q(90, .022) + q(300, .022) + q(900, .012) + grow - r) * 40 + .5, 0, 1).astype(np.float32)
def pelt(n=676, count=2600, seed=4):
    """Sheepskin wool: small locks cut from the fur photo, turned to run outwards and laid from the edge to the middle like tiles."""
    src = lin(load('fur.png')); src = flatten(src, 90, 90, .7); H, W = src.shape[:2]; g = np.random.default_rng(seed); out = np.ones((n, n, 3), np.float32) * src.mean((0, 1)); P = 120; y, x = np.mgrid[-1:1:P * 1j, -1:1:P * 1j]; pos = np.sort(np.sqrt(g.uniform(0, 1.9, count)))[::-1]
    for r in pos:
        t = g.uniform(0, 6.283); cx, cy = n / 2 * (1 + r * np.cos(t)), n / 2 * (1 + r * np.sin(t)); fl = t + g.normal(0, .45); a0 = g.uniform(0, 6.283); d = g.uniform(.45, .85); sx, sy = W / 2 * (1 + d * np.cos(a0)), H / 2 * (1 + d * np.sin(a0)); k = g.uniform(2.6, 3.6); an = a0 - fl; c_, s_ = np.cos(an) * k, np.sin(an) * k
        w, h = g.uniform(26, 38), g.uniform(13, 20); u = (x * np.cos(fl) + y * np.sin(fl)) * P / 2 / w; v = (-x * np.sin(fl) + y * np.cos(fl)) * P / 2 / h; v = v + .35 * np.sin(u * 2.4 + t * 7); M = np.float32([[c_, -s_, sx - (c_ - s_) * P / 2], [s_, c_, sy - (s_ + c_) * P / 2]]); q = cv2.warpAffine(src, M, (P, P), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); m = np.clip((1 - np.abs(v) ** 1.6 - np.where(u > 0, u, -u) ** 2) * 2.2, 0, 1); sh = .74 + .34 * np.clip(1 - np.abs(v), 0, 1) + .06 * g.normal(); q = q * (sh * (.90 + .14 * np.clip(u, -1, 1)))[..., None]
        x0, y0 = int(cx) - P // 2, int(cy) - P // 2; a, b, c, e = max(0, x0), max(0, y0), min(n, x0 + P), min(n, y0 + P)
        if c <= a or e <= b: continue
        mm = m[b - y0:e - y0, a - x0:c - x0, None]; out[b:e, a:c] = out[b:e, a:c] * (1 - mm) + q[b - y0:e - y0, a - x0:c - x0] * mm
    return enc(out)
def flames():
    W, H = 256, 512; o = np.zeros((H, W * 4, 4), np.float32)
    for i, (f, fl) in enumerate((('flame_a', 0), ('flame_b', 0), ('flame_c', 0), ('flame_b', 1))):
        c = lin(load(f + '.png')); h, w = c.shape[:2]; c = c[int(h * .02):int(h * .97), int(w * .12):int(w * .88)]; c = size(c, W, H)[:, ::-1 if fl else 1]; l = c.max(2); m = np.clip((l - .035) / .16, 0, 1) * np.clip((c[..., 0] - c[..., 2] * 1.3) * 7 + np.clip((l - .6) * 8, 0, 1), 0, 1); m = cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); y, x = np.mgrid[0:1:H * 1j, -1:1:W * 1j]; m *= np.clip((1 - np.abs(x)) / .16, 0, 1) * np.clip(y / .06, 0, 1) * np.clip((1.0 - y) / .22, 0, 1); m = m * m * (3 - 2 * m)
        o[:, i * W:(i + 1) * W, :3] = np.clip(c * 1.25, 0, 1) * m[..., None]; o[:, i * W:(i + 1) * W, 3] = np.clip(m * l * .75, 0, 1)
    cv2.imwrite(OUT + 'HutFlames.png', (np.dstack([enc(o[..., :3]), o[..., 3]])[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8)); print('HutFlames')
def frost():
    l = lum(lin(load('frostb.png'))); l = size(l, 512, 512); y, x = np.mgrid[-1:1:512j, -1:1:512j]; e = np.maximum(np.abs(x) ** 1.5, np.abs(y)); e = np.clip((e - .62) / .38, 0, 1); a = np.clip((l / np.percentile(l, 99)) ** .62, 0, 1) * np.clip(e * 1.5, 0, 1); a = np.maximum(a, .75 * np.clip((e - .8) / .2, 0, 1)); q = np.dstack([np.ones((512, 512, 3), np.float32), a]); cv2.imwrite(OUT + 'HutFrost.png', (q * 255 + .5).astype(np.uint8)); print('HutFrost', a.mean())
def props():
    for i in range(4):
        c = lin(size(load(ART + f'poster{i}.png'), R[f'poster{i}']['w'], R[f'poster{i}']['h'])); h, w = c.shape[:2]; f = 1 - .10 * np.clip(noise(h, w, 60, i), 0, 2)[..., None] * np.array([.4, .7, 1.2]); f *= 1 - .22 * np.clip(noise(h, w, 1.2, i + 7) - 1.9, 0, 1)[..., None]
        for q in (h // 3, 2 * h // 3): f[q - 1:q + 1] *= 1.12; f[q + 1:q + 4] *= .93
        put(f'poster{i}', np.clip(c * f, 0, 1) * .92 + .006, .30)
    c = np.ones((360, 494, 3), np.float32) * hexlin('7A2F2A'); m = noise(360, 494, 1.5, 4)[..., None]; c = c * (1 + .07 * m); c[20:-20, 270:474][:6] = c[20:-20, 270:474][-6:] = hexlin('D9B56A'); c[40:44, 285:460] = hexlin('D9B56A'); c[-44:-40, 285:460] = hexlin('D9B56A')
    pk = np.array([[300, 230], [350, 130], [372, 165], [398, 105], [448, 230]], np.int32); q = np.ascontiguousarray(c); cv2.fillPoly(q, [pk], tuple(float(v) for v in hexlin('D9B56A'))); put('book', size(q, R['book']['w'], R['book']['h']), .35)
    firs(); r = R['paper']; put('paper', np.clip(np.ones((r['h'], r['w'], 3), np.float32) * hexlin('EDE6D6') * (1 - .06 * np.clip(noise(r['h'], r['w'], 20, 5), 0, 2)[..., None]), 0, 1), .15); more_props()
def plain_art(n, f, sm=.3, fade=.08, seed=0, path=ART):
    """A print: the picture, a little faded and rubbed."""
    r = R[n]; c = lin(size(load(path + f), r['w'], r['h'])); w = 1 - fade * np.clip(noise(r['h'], r['w'], 40, seed), 0, 2)[..., None] * np.array([.5, .8, 1.1]) - .18 * np.clip(noise(r['h'], r['w'], 1.1, seed + 7) - 2.0, 0, 1)[..., None]; put(n, np.clip(c * w, 0, 1) * .92 + .006, sm)
def more_props():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s); arr = lambda im: lin(np.asarray(im.convert('RGB')).astype(np.float32) / 255)
    plain_art('poster4', 'poster4.png', seed=4); [plain_art('pad_' + n, f'pad_{n}.png', .45, .05, 20 + i) for i, n in enumerate(('race', 'tricks', 'freeride'))]; [plain_art(n, n + '.png', .06, .06, 30 + i) for i, n in enumerate(('cloth_race', 'cloth_tricks', 'cloth_free'))]; plain_art('flag', 'flag.png', .06, .05, 40); plain_art('checker4', 'checker4.png', .12, .06, 41)
    for n, f in (('board_a', 'board0.png'), ('board_b', 'board3.png'), ('ski', 'ski2.png')): r = R[n]; c = lin(size(np.rot90(load(ART + f)).copy(), r['w'], r['h'])); put(n, sharp(c) * .95, .72)
    for i, (n, b) in enumerate((('photo_a', (.045, .08, .97, .92)), ('photo_b', (0, 0, 1, 1)), ('photo_c', (0, 0, 1, 1)), ('photo_d', (.055, .10, .95, .82)))):
        r = R[f'photo{i}']; c = lin(size(box(n + '.png', *b), r['w'], r['h'])); put(f'photo{i}', np.clip(sharp(c, 1, .4) * .92 + .008, 0, 1), .78)
    r = R['white']; put('white', np.ones((r['h'], r['w'], 3), np.float32) * .78, .55)
    # chalk board
    r = R['menu']; k = 2; w, h = r['w'] * k, r['h'] * k; im = Image.new('RGB', (w, h), (38, 42, 40)); d = ImageDraw.Draw(im); g = np.random.default_rng(8)
    d.text((w * .5, h * .13), 'Hüttenzauber', font=F('segoescb.ttf', 74), fill=(244, 214, 130), anchor='mm'); d.line((w * .16, h * .245, w * .84, h * .235), fill=(230, 226, 214), width=4)
    for i, (a, b) in enumerate((('Hot cocoa', 'with marshmallow'), ('Mulled apple', 'cinnamon, cloves'), ('Pretzel', 'warm, with butter'), ('Apple strudel', 'as long as there is some'))):
        y = h * (.36 + i * .155); d.text((w * .07, y), a, font=F('segoeprb.ttf', 46), fill=(238, 234, 222), anchor='lm'); d.text((w * .45, y + 4), b, font=F('segoepr.ttf', 30), fill=(196, 206, 204), anchor='lm')
    x, y = w * .885, h * .66; ch = (238, 234, 222); d.rounded_rectangle((x - 52, y - 40, x + 40, y + 60), 14, outline=ch, width=6); d.arc((x + 26, y - 18, x + 74, y + 36), -90, 90, fill=ch, width=6)
    for q in (-28, -4, 20): d.line([(x + q + 8 * math_sin(t * .9), y - 56 - t * 9) for t in range(8)], fill=ch, width=5)
    c = arr(im.resize((r['w'], r['h']), Image.LANCZOS)); n = noise(r['h'], r['w'], 14, 3)[..., None]; put('menu', np.clip(c * (1 - .18 * np.clip(noise(r['h'], r['w'], .8, 5)[..., None], 0, 2)) + .012 * np.clip(n, 0, 2), 0, 1), .12)
    # eight jar and bottle labels, 4 x 2
    r = R['labels']; k = 4; w, h = r['w'] * k // 4, r['h'] * k // 2; im = Image.new('RGB', (w * 4, h * 2)); d = ImageDraw.Draw(im)
    for i, (t, bg, fg, f) in enumerate((('KAKAO', '6b2f1c', 'f3e2c0', 'georgiab.ttf'), ('Honey', 'f0c65a', '5a2c10', 'georgiaz.ttf'), ('CINNAMON', 'efe4cc', '7a2d1c', 'georgiab.ttf'), ('Alpine herbs', '2f5a40', 'f1ead2', 'georgiaz.ttf'), ('PINE SYRUP', '23365f', 'f1ead2', 'georgiab.ttf'), ('Apple 1987', 'efe4cc', '2f5a40', 'georgiaz.ttf'), ('COFFEE', '241d1a', 'e2b86a', 'georgiab.ttf'), ('Sugar', '9a3240', 'f7efdc', 'georgiaz.ttf'))):
        x, y = (i % 4) * w, (i // 4) * h; H_ = lambda q: tuple(int(q[j:j + 2], 16) for j in (0, 2, 4)); d.rectangle((x, y, x + w, y + h), fill=H_(bg)); d.rectangle((x + 16, y + 16, x + w - 16, y + h - 16), outline=H_(fg), width=5); s = 92
        while d.textlength(t, font=F(f, s)) > w * .78: s -= 4
        d.text((x + w / 2, y + h * .46), t, font=F(f, s), fill=H_(fg), anchor='mm'); d.polygon([(x + w / 2 - 44, y + h * .82), (x + w / 2 - 12, y + h * .68), (x + w / 2 + 4, y + h * .75), (x + w / 2 + 16, y + h * .70), (x + w / 2 + 44, y + h * .82)], fill=H_(fg))
    c = arr(im.resize((r['w'], r['h']), Image.LANCZOS)); put('labels', c * (1 - .06 * np.clip(noise(r['h'], r['w'], 9, 6), 0, 2)[..., None]), .25)
    # stickers, 3 x 1
    r = R['sticker']; k = 4; w, h = r['w'] * k // 3, r['h'] * k; im = Image.new('RGB', (w * 3, h), (248, 246, 238)); d = ImageDraw.Draw(im); m = 26
    d.rectangle((m, m, w - m, h - m), fill=(255, 79, 160)); d.polygon([(70, h - 170), (w * .42, 130), (w * .55, 250), (w * .66, 190), (w - 70, h - 170)], fill=(250, 248, 240)); d.text((w / 2, h - 100), 'ALPSPACE', font=F('ariblk.ttf', 66), fill=(21, 26, 51), anchor='mm')
    d.rectangle((w + m, m, 2 * w - m, h - m), fill=(21, 26, 51)); d.text((w * 1.5, h * .30), 'POWDER', font=F('ariblk.ttf', 78), fill=(255, 194, 26), anchor='mm'); d.text((w * 1.5, h * .52), 'BEFORE', font=F('ariblk.ttf', 78), fill=(31, 182, 255), anchor='mm'); d.text((w * 1.5, h * .74), 'LUNCH', font=F('ariblk.ttf', 96), fill=(250, 248, 240), anchor='mm')
    d.rectangle((2 * w + m, m, 3 * w - m, h - m), fill=(24, 199, 181)); d.ellipse((2.5 * w - 160, 90, 2.5 * w + 160, 410), fill=(255, 194, 26)); d.polygon([(2 * w + 60, h - 90), (2.35 * w, 260), (2.52 * w, 400), (2.68 * w, 310), (3 * w - 60, h - 90)], fill=(27, 47, 107)); d.text((2.5 * w, h - 60), '2 412 m', font=F('ariblk.ttf', 52), fill=(250, 248, 240), anchor='mm')
    put('sticker', arr(im.resize((r['w'], r['h']), Image.LANCZOS)), .55); tracks(); trailmap(); juke(True)
    for n in ('cloth_race', 'cloth_tricks', 'cloth_free', 'flag', 'checker4'): r = R[n]; p = 8; SH['HutProps'][r['y'] - p:r['y'] + r['h'] + p, r['x'] - p if r['x'] > p else 0:r['x'] + r['w'] + p, 3] = 1.0      # cloth is cut out by alpha like the firs, and never shines
def firs():
    """Two of the slope's own trees, cut-out in alpha. The second lies on its side: its tip points to the right."""
    t = load(ROOT + '/Assets/Alpspace/Village/Trees.png'); a = cv2.imread(ROOT + '/Assets/Alpspace/Village/Trees.png', cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255; w = t.shape[1] // 4
    for n, k in (('fir0', 1), ('fir1', 3)):
        c, m = lin(t[:, k * w:(k + 1) * w]), a[:, k * w:(k + 1) * w]; W = np.maximum(m, 1e-4)[..., None]; far = ndi.gaussian_filter(c * W, (6, 6, 0)) / np.maximum(ndi.gaussian_filter(W, (6, 6, 0)), 1e-5); c = c * m[..., None] + np.clip(far, 0, 1) * (1 - m[..., None]); r = R[n]
        if n == 'fir1': c, m = np.rot90(c, -1).copy(), np.rot90(m, -1).copy()
        c = size(c.astype(np.float32), r['w'], r['h']); m = size(m, r['w'], r['h']); m = np.clip((m - .5) * 1.5 + .56, 0, 1); m[[0, 1, -1, -2]] = 0; m[:, [0, 1, -1, -2]] = 0; put(n, np.clip(c, 0, 1), m)
def trailmap():
    """Piste map of the Village Run: the table's mountain from above, start on the left, with the real line, gates and section names."""
    import json; from PIL import Image, ImageDraw, ImageFont
    F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s); z = np.load(ROOT + '/output/hub/corner/table_model.npz'); q, g, sc, top = z['h'], z['g'], float(z['scale']), float(z['top']); c_ = json.load(open(ROOT + '/Assets/Alpspace/Village/course.json')); line = np.array(c_['line']); r = R['map']; k = 2; W, H = r['w'] * k, r['h'] * k
    m = 3300.0 / W; wz = (np.arange(W) + .5) * m - 420; wx = (np.arange(H) - H * .54) * m; Z_, X_ = np.meshgrid(wz, wx); px = g[1] - g[0]; h = ndi.map_coordinates(ndi.gaussian_filter(q, 1.2), [((top - Z_ / sc) - g[0]) / px, ((-X_ / sc) - g[0]) / px], order=3, mode='nearest') * sc; h = ndi.gaussian_filter(h, 3)
    gy, gx = np.gradient(h, m); st = np.hypot(gx, gy); sh = np.clip((.62 - .55 * gx - .55 * gy) / np.sqrt(1 + st ** 2) / .62, .25, 1.5); snow = hexlin('EEF3F8'); c = snow * (np.array([.45, .60, .86]) + (1 - np.array([.45, .60, .86])) * np.clip(sh, 0, 1.12)[..., None]); rock = np.clip((st - .80) * 4, 0, 1)[..., None]; c = c * (1 - rock * .75) + hexlin('8C8078') * np.clip(sh, .4, 1.2)[..., None] * rock * .75
    n = noise(H, W, 26, 5) + .6 * noise(H, W, 9, 6); lx, ly = (line[:, 2] + 420) / m, line[:, 0] / m + H * .54; dl = np.full((H, W), 255, np.uint8); P = np.int32(np.stack([lx, ly], 1)); cv2.polylines(dl, [P], False, 0, 1); dl = ndi.distance_transform_edt(dl > 0) * m; wood = np.clip((n + .3) * 1.2, 0, 1) * np.clip((dl - 70) / 25, 0, 1) * np.clip((.9 - st) * 4, 0, 1) * np.clip((560 - h) / 60, 0, 1); c = c * (1 - .16 * wood[..., None]) + hexlin('9CC09A') * .16 * wood[..., None]
    ct = np.abs((h / 50) % 1 - .5); g1 = np.maximum(st * m / 50, 1e-4); ln = np.clip(1.4 - (.5 - ct) / g1, 0, 1); c = c * (1 - .16 * ln[..., None]); im = Image.fromarray((enc(np.clip(c, 0, 1)) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); G_ = np.random.default_rng(3); spots = sorted((int(y), int(x)) for x, y in zip(G_.uniform(20, W - 20, 5200), G_.uniform(30, H - 10, 5200)) if G_.random() < wood[int(y), int(x)] * .5)
    for y, x in spots: e = G_.uniform(.8, 1.2); d.polygon([(x - 7 * e, y), (x, y - 20 * e), (x + 7 * e, y)], fill=(74, 118, 92) if (x + y) % 3 else (96, 142, 108))
    pts = [tuple(p) for p in np.stack([lx, ly], 1)]
    d.line(pts, fill=(255, 255, 255), width=26, joint='curve'); d.line(pts, fill=(216, 42, 34), width=14, joint='curve'); at = lambda zz: pts[int(np.argmin(np.abs(line[:, 2] - zz)))]
    def tag(x, y, t, s, fg=(26, 32, 58), bg=(255, 255, 255), f='ariblk.ttf', p=12): b = d.textbbox((x, y), t, font=F(f, s), anchor='mm'); d.rounded_rectangle((b[0] - p, b[1] - p * .7, b[2] + p, b[3] + p * .7), 9, fill=bg); d.text((x, y), t, font=F(f, s), fill=fg, anchor='mm')
    for i, s in enumerate(c_['sections']):
        zz = (s['start'] + s['end']) / 2; x, y = at(zz); 
        if s['end'] - s['start'] < 150: continue
        up = -1 if i % 2 else 1; yy = y + up * (110 + 100 * (i // 2 % 2)); d.line((x, y + up * 16, x, yy), fill=(26, 32, 58), width=5); tag(x, yy, s['name'], 34)
    for i, o in enumerate(c_['gates']): x, y = at(o['position'][2]); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 255, 255), outline=(26, 32, 58), width=5)
    x, y = pts[0]; d.polygon([(x - 74, y - 14), (x - 34, y - 58), (x + 6, y - 14)], fill=(150, 40, 34)); d.rectangle((x - 64, y - 14, x - 4, y + 26), fill=(120, 76, 44)); d.rectangle((x - 44, y, x - 26, y + 26), fill=(250, 220, 140)); tag(x - 30, y + 66, 'SKI HUT', 36, (255, 255, 255), (26, 32, 58))
    x, y = pts[-1]
    for a, b, s in ((30, -30, 1), (84, 6, .8), (40, 40, .7)): X, Y_ = x + a, y + b; d.polygon([(X - 26 * s, Y_ - 10 * s), (X, Y_ - 36 * s), (X + 26 * s, Y_ - 10 * s)], fill=(150, 40, 34)); d.rectangle((X - 20 * s, Y_ - 10 * s, X + 20 * s, Y_ + 16 * s), fill=(214, 190, 150))
    tag(x + 40, y + 96, 'VILLAGE', 36, (255, 255, 255), (26, 32, 58))
    ll = np.linalg.norm(np.diff(line, axis=0), axis=1).sum(); d.rounded_rectangle((36, 36, 640, 196), 14, fill=(26, 32, 58)); d.text((64, 84), 'VILLAGE RUN', font=F('ariblk.ttf', 66), fill=(255, 214, 90), anchor='lm'); d.text((64, 154), '%.1f km   |   %d m down' % (ll / 1000, round(line[0, 1] - line[-1, 1], -1)), font=F('arialbd.ttf', 42), fill=(255, 255, 255), anchor='lm'); d.rectangle((0, 0, W - 1, H - 1), outline=(250, 246, 234), width=18)
    q = lin(np.asarray(im.resize((r['w'], r['h']), Image.LANCZOS)).astype(np.float32) / 255); 
    for x in range(r['w'] // 4, r['w'] - 5, r['w'] // 4): q[:, x - 1:x + 1] *= .90
    put('map', q, .2)
TRACKS = (('Village Run', 'bend/village1.jpg', 2, 3, .42), ('Ember Bowl', 'bend/ember1.jpg', 1, 5, .55), ('Whiteout City', 'bend/city1.jpg', 1, 4, .40), ('Runaway Express', 'bend/rails1.jpg', 1, 1, .45), ('Frozen Wave', 'bend/wave1.jpg', 0, 1, .30), ('Black Abyss', 'bend/abyss1.jpg', 0, 2, .45), ('First Thaw', 'thaw_play2/14.jpg', (0, .20, .425, .62), 0, .5),
    # a better shot of one of these: change file and crop (left, top, right, bottom of the picture), then python tools/hub_tex.py tracks
    ('Midnight Fair', 'fair/u3/09wheel.jpg', (.12, .24, .88, .76), 0, .45), ("Dragon's Rest", 'dragon/r4/s19_1200.jpg', (.10, 0, .92, .62), 0, .10), ('Moon Drop', 'moon/r3/05crater.jpg', (.26, 0, 1, .60), 0, .10))
def tracks():
    """Pictures of the ten mountains for the wall: our own views of the game (tools/bend.py writes them), printed with a white edge and the name."""
    from PIL import Image, ImageDraw, ImageFont
    for i, (name, f, c, r_, k) in enumerate(TRACKS):
        a = load(ROOT + '/output/' + f); H, W = a.shape[:2]; r = R[f'track{i}']
        if isinstance(c, tuple): a = a[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)]
        else: w = W // 3; h = 640; a = a[r_ * h:(r_ + 1) * h, c * w:(c + 1) * w]
        h, w = a.shape[:2]; q = min(h, int(w * r['h'] / r['w'])); y = int((h - q) * k); a = size(a[y:y + q], r['w'] * 3, r['h'] * 3); l = lum(a)[..., None]; a = np.clip(l + (a - l) * 1.14, 0, 1); a = np.clip((a - .5) * 1.08 + .5, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8)); s = Image.new('L', im.size, 0); d = ImageDraw.Draw(s); F_ = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', 60); d.text((36, im.size[1] - 34), name.upper(), font=F_, fill=255, anchor='ls'); m = np.asarray(s).astype(np.float32) / 255
        dk = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 7)[..., None]; a = np.asarray(im).astype(np.float32) / 255; a = a * (1 - .72 * np.clip(dk, 0, 1)); a = a * (1 - m[..., None]) + np.array([1, .97, .90]) * m[..., None]; b = 12; e = np.full_like(a, .93); e[b:-b, b:-b] = a[b:-b, b:-b]
        c_ = lin(sharp(size(e, r['w'], r['h']), .8, .5)); put(f'track{i}', np.clip(c_ * .92 + .006, 0, 1), .72)
def patch_tracks():
    """Only the mountains' pictures, into the sheet that is there."""
    tracks(); p = OUT + 'HutProps.png'; a = cv2.imread(p, cv2.IMREAD_UNCHANGED); s = SH['HutProps']; k = s.sum(2) > 0; q = (np.clip(s[..., [2, 1, 0, 3]], 0, 1) * 255 + .5).astype(np.uint8); a[1248:1884, 0:632] = a[1248:1884, 0:632] * 0; a[k] = q[k]; cv2.imwrite(p, a); print('HutProps', int(k.sum()), 'pixels new')
def mount():
    """The table's mountain: the real slope (hub_table_scan.py) at 1:1575 set into a mountain of its own; colour from height, steepness and rock."""
    from hub_sheets import MR
    z = np.load(ROOT + '/output/hub/corner/table_scan.npz'); H, K, xs, ys = z['H'], z['R'], z['xs'], z['ys']; sc = 1575.0; top = .70; N = 560; g = (np.arange(N) + .5) / N * 2 * MR - MR; X, Y = np.meshgrid(g, g); r = np.hypot(X, Y)      # table metres, Y towards the door
    wx, wz = -X * sc, (top - Y) * sc; i = (-wx - xs[0]) / 4; j = (wz - 20) / 4;  # Blender's x runs the other way
    ok = np.isfinite(H); idx = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); Hf = H[idx[0], idx[1]]; ins = ndi.map_coordinates(ok.astype(np.float32), [j, i], order=1, mode='constant', cval=0) > .5
    base = -800.0; h = (ndi.map_coordinates(Hf, [np.clip(j, 0, H.shape[0] - 1), np.clip(i, 0, H.shape[1] - 1)], order=1) - base) / sc; rock = ndi.map_coordinates(K.astype(np.float32), [j, i], order=1, mode='constant') * ins
    d, ix = ndi.distance_transform_edt(~ins, return_indices=True); d = d * 2 * MR / N; ed = ins & (ndi.distance_transform_edt(ins) < 6); wd = sum(ndi.gaussian_filter(ed.astype(np.float32), q) * q for q in (14, 30, 60, 120)) + 1e-9; he = sum(ndi.gaussian_filter(np.where(ed, h, 0).astype(np.float32), q) * q for q in (14, 30, 60, 120)) / wd; hs = ndi.gaussian_filter(np.where(ins, h, h[ix[0], ix[1]]), 1.0)
    rid = sum(a * (1 - 2 * np.abs(ndi.map_coordinates(noise(256, 256, 256 / f / 2.4, 60 + q), [(Y + MR) / (2 * MR) * 255, (X + MR) / (2 * MR) * 255], order=1)) * .55) for q, (f, a) in enumerate(((4, .50), (9, .30), (19, .16), (41, .08))))
    he = np.maximum(he, 0); D = .16 + 1.0 * he + .10 * ndi.gaussian_filter(rid, 6); t = np.clip(d / D, 0, 1); fall = (1 - t) ** 1.35; out = he * fall + (.24 * rid - .035) * np.maximum(he, 0) ** .7 * np.minimum(1, d / .06) * np.clip(1.10 - t, 0, 1) * 1.2; w = np.clip(1 - d / .035, 0, 1); q = np.where(ins, h, hs * w + (1 - w) * np.maximum(out, 0)); rim = np.clip((MR - .02 - r) / .16, 0, 1); rim = rim * rim * (3 - 2 * rim); q = (np.maximum(q, 0) + .005 * np.clip(noise(N, N, 10, 3), -1, 2) + .003) * rim; q = np.maximum(q, 0)
    np.savez(ROOT + '/output/hub/corner/table_model.npz', h=q.astype(np.float32), g=g.astype(np.float32), scale=sc, top=top, base=base, inside=ins)
    px = 2 * MR / N; gy, gx = np.gradient(ndi.gaussian_filter(q, .8), px); st = np.hypot(gx, gy); cav = q - ndi.gaussian_filter(q, 5); n1, n2 = noise(N, N, 1.1, 71), noise(N, N, 4, 72)
    rk = np.clip((st - .92 + .16 * n1 + .16 * n2) * 5, 0, 1) * np.where(ins, 0, 1); rk = np.maximum(rk, np.clip(rock * 1.6 - .3 + .2 * n1, 0, 1)); st_ = size(lin(box('stone_b.png', .175, .15, .82, .84)), N, N); st_ = st_ / st_.mean((0, 1)); rc = hexlin('6E665F') * st_ ** .8 * (1 - .35 * np.clip(-cav * 90, 0, 1))[..., None] * (1 + .5 * np.clip(cav * 90, 0, 1))[..., None]
    sn = hexlin('F2F4F8') * (1 - np.clip(-cav * 45, 0, .34))[..., None] * np.array([1, 1, 1.0]); sn = np.clip(sn * (1 + .015 * n1[..., None]), 0, 1); c = sn * (1 - rk[..., None]) + rc * rk[..., None]
    # firs: dark pricks with a white edge where the real forest stands, none on the run
    line = np.array(__import__('json').load(open(ROOT + '/Assets/Alpspace/Village/course.json'))['line']); lx, ly = -line[:, 0] / sc, top - line[:, 2] / sc; from_ = np.full((N, N), 255, np.uint8); pts = np.int32(np.stack([(lx + MR) / px, (ly + MR) / px], 1)); cv2.polylines(from_, [pts], False, 0, 1); dl = ndi.distance_transform_edt(from_ > 0) * px
    can = np.ascontiguousarray(c.astype(np.float32)); G_ = np.random.default_rng(12); cnt = 0
    for _ in range(26000):
        a, b = G_.integers(2, N - 3, 2)
        if q[b, a] < .30 + .05 * n2[b, a] and q[b, a] > .012 and st[b, a] < 1.25 and dl[b, a] > .030 + .01 * n2[b, a] and r[b, a] < MR - .05 and n2[b, a] > -.35: s = G_.uniform(.7, 1.15); cv2.circle(can, (int(a), int(b)), 1, tuple(float(v) for v in hexlin('22382F') * s), -1, cv2.LINE_AA); can[b - 1, a] = can[b - 1, a] * .5 + .38; cnt += 1
    c = can; pist = np.clip((.0125 - dl) / .004, 0, 1); c = c * (1 - .10 * pist * (np.sin(X * 2 * np.pi / .0075) > 0))[..., None]
    big = np.repeat(np.repeat(c, 2, 0), 2, 1); big = cv2.GaussianBlur(big, (0, 0), .8); cv2.polylines(big, [pts * 2], False, tuple(float(v) for v in hexlin('D8362A')), 2, cv2.LINE_AA); c = big; r_ = R['mount']; put('mount', sharp(size(c[::-1].copy(), r_['w'], r_['h']), 1, .5), .18); print('mount: firs', cnt, 'highest %.3f m' % q.max())
def snow():
    """White like the slope's own snow (its picture is pure white too); boots and boards press it down. Fades to white at every edge."""
    def ground(photo, b, w, h, lo=.5): i = lin(size(box(photo, *b), w, h)); l = lum(i); return np.clip(l / ndi.gaussian_filter(l, 60, mode='nearest'), lo, 1.06)
    r = R['tracks']; n = r['w']; ppm = n / r['mu']; big = ground('groom.png', (.0, .0, .16, .16), n, n, .7) * 0 + 1; g = np.random.default_rng(6); T = load('tracks.png'); lt = lum(lin(T)); lt = lt / ndi.gaussian_filter(lt, 90, mode='nearest'); Hh, Ww = lt.shape; sol = [lt[int(.735 * Hh):int(.965 * Hh), int(.235 * Ww):int(.385 * Ww)], lt[int(.60 * Hh):int(.80 * Hh), int(.735 * Ww):int(.875 * Ww)], lt[int(.415 * Hh):int(.54 * Hh), int(.655 * Ww):int(.765 * Ww)]]
    out = np.ones((n, n), np.float32) * (1 - .035 * np.clip(noise(n, n, 9, 5), 0, 2) - .03 * np.clip(noise(n, n, 34, 6), -1, 2))
    def stamp(x, y, a, s, k, mir):
        p = sol[k]; p = p[:, ::-1] if mir else p; hh, ww = p.shape; f = s / hh; ca, sa = np.cos(a) / f, np.sin(a) / f; m = int(s * 1.5); M = np.float32([[ca, sa, ww / 2 - (ca + sa) * m / 2], [-sa, ca, hh / 2 - (-sa + ca) * m / 2]]); q = cv2.warpAffine(p, M, (m, m), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=1.0); v, u = np.mgrid[-1:1:m * 1j, -1:1:m * 1j]; U, V_ = (u * np.cos(a) + v * np.sin(a)) * 1.5 * hh / ww, (-u * np.sin(a) + v * np.cos(a)) * 1.5; w = np.clip((1 - np.maximum(np.abs(U), np.abs(V_))) * 6, 0, 1); q = 1 - (1 - q) * w; x0, y0 = int(x - m / 2), int(y - m / 2); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(n, x0 + m), min(n, y0 + m)
        if a1 > a0 and b1 > b0: out[b0:b1, a0:a1] = np.minimum(out[b0:b1, a0:a1] * (.6 + .4 * q[b0 - y0:b1 - y0, a0 - x0:a1 - x0]), np.clip(q[b0 - y0:b1 - y0, a0 - x0:a1 - x0], .30, 1.03) ** 1.15)
    for w in range(9):      # nine people crossing
        a = g.uniform(0, 6.28); x, y = g.uniform(.15, .85, 2) * n; dx, dy = np.sin(a), -np.cos(a); x -= dx * n * .7; y -= dy * n * .7; k = g.integers(0, 3); sz = g.uniform(.31, .37) * ppm
        for t in range(9): s = 1 if t % 2 else -1; stamp(x + dx * t * .62 * ppm - dy * s * .12 * ppm + g.normal(0, 8), y + dy * t * .62 * ppm + dx * s * .12 * ppm + g.normal(0, 8), a + s * .12 + g.normal(0, .06), sz, k, s > 0)
    e = np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1])[None], np.minimum(np.arange(n), np.arange(n)[::-1])[:, None]) / (n * .11); f = np.clip(e, 0, 1); f = f * f * (3 - 2 * f); out = 1 - (1 - out) * f; blue = lambda q: np.dstack([q ** 1.25, q ** 1.10, q ** .85]); put('tracks', np.clip(blue(out), 0, 1), 0)
    r = R['carve']; w, h = r['w'], r['h']; x = np.linspace(-1, 1, w)[None]; y = np.linspace(0, 1, h)[:, None]; o = np.ones((h, w), np.float32) * (1 - .03 * np.clip(noise(h, w, 9, 15), 0, 2))
    for c0, a, ph, wd in ((-.45, .16, .3, .075), (.30, .12, 2.1, .16), (.52, .20, 4.0, .034), (.60, .20, 4.0, .034)): q = (x - c0 - a * np.sin(y * 2 * np.pi + ph)) / wd; o = o * (1 - .34 * np.clip(1.15 - np.abs(q), 0, 1) ** .6 * (1 + .5 * q) * (np.abs(q) < 1.15)) + .03 * np.exp(-((np.abs(q) - 1.35) / .2) ** 2)
    f = np.clip((1 - np.abs(x)) / .14, 0, 1); put('carve', np.clip(blue(1 - (1 - o) * f), 0, 1), 0); r = R['ice']; q = noise(r['h'], r['w'], 22, 31)[..., None]; put('ice', np.clip(np.array([.62, .82, .96]) * (1 + .06 * q), 0, 1), 1.0); r = R['plain']; put('plain', np.ones((r['h'], r['w'], 3), np.float32), 0)
def detail():
    """One shared close-up picture, neutral at 0.5: red wood fibre, green cloth weave, blue mineral grain, alpha hammered metal."""
    N = 512
    def tile(a):
        b = 96; t = np.linspace(0, 1, b)
        for ax in (0, 1): a = np.moveaxis(a, ax, 0); n = a.shape[0] - b; o = a[:n].copy(); k = t.reshape(-1, *([1] * (a.ndim - 1))); o[:b] = a[n:] * np.sqrt(1 - k) + a[:b] * np.sqrt(k); a = np.moveaxis(o, 0, ax)
        return a
    def hp(l, s=9, amp=.17): l = np.log(l + .02); l = l - ndi.gaussian_filter(l, s); l = tile(l); l = l / l.std(); return np.clip(.5 + amp * np.clip(l, -2.8, 2.8), 0, 1)
    g = np.random.default_rng(2); fib = ndi.gaussian_filter(g.normal(size=(608, 608)), (.7, 16)) * 6 + ndi.gaussian_filter(g.normal(size=(608, 608)), (1.6, 46)) * 12; pores = ndi.gaussian_filter((g.random((608, 608)) > .9975).astype(float), (.6, 5)) * 40; f = tile(fib - pores); f = f / f.std(); wood_ = np.clip(.5 + .15 * np.clip(f, -3, 2.5), 0, 1)
    h = lum(lin(load(DL + 'poly_wool_herringbone_diff.jpg')))[300:908, 300:908]; st = lum(lin(load('stone_a.png')))[200:808, 200:808]; fine = tile(g.normal(size=(608, 608))); q = hp(st, 7); q = np.clip((q - .5) * .95 + .5 + .09 * ndi.gaussian_filter(fine, .6), 0, 1)
    o = np.dstack([wood_, hp(h, 14, .2), q, np.clip(.5 + .2 * ndi.gaussian_filter(fine, 7, mode='wrap') * 12, 0, 1)]); cv2.imwrite(OUT + 'HutDetail.png', (o[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8)); print('HutDetail', o.reshape(-1, 4).mean(0).round(3), o.reshape(-1, 4).std(0).round(3))
if __name__ == '__main__':
    if sys.argv[1:] == ['tracks']: patch_tracks(); sys.exit()
    F = dict(HutTimber=timber, HutBoards=boards, HutStone=stone, HutSoft=soft, HutProps=props, HutSnow=snow, HutDetail=detail, HutFlames=flames, HutFrost=frost)
    for n in sys.argv[1:] or F:
        F[n]()
        if n in SH:
            s = SH[n]; s[..., 3][s.sum(2) == 0] = 0; q = (np.clip(s[..., [2, 1, 0, 3]], 0, 1) * 255 + .5).astype(np.uint8); q = cv2.resize(q, (1024, 1024), interpolation=cv2.INTER_AREA) if n == 'HutSnow' else q; cv2.imwrite(OUT + n + '.png', q); L = lin(s[..., :3]); print(n, 'mean albedo', L[s.sum(2) > 0].mean(0).round(3))
