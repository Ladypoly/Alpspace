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
    b = load(DL + 'metal_plate_02_diff.jpg'); patch('brass', b[600:1200, 600:1200], 'D9A95A', 1.0, .70, sm_l=.2)
    r = R['bulb']; y, x = np.mgrid[-1:1:r['h'] * 1j, -1:1:r['w'] * 1j]; d = np.sqrt(x * x + y * y); g = np.clip(1 - d * .75, 0, 1)[..., None]; put('bulb', np.array([1.0, .62, .22]) * (.55 + .45 * g) + np.array([0, .2, .12]) * g ** 3, .8)
    put('black', np.full((R['black']['h'], R['black']['w'], 3), .012, np.float32), .35); r = R['enamel']; q = noise(r['h'], r['w'], 2, 9)[..., None]; put('enamel', np.clip(np.array([.72, .69, .62]) * (1 - .25 * (q > 2.6)), 0, 1), .86)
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
    r = R['book']; c = np.ones((r['h'], r['w'], 3), np.float32) * hexlin('7A2F2A'); m = noise(r['h'], r['w'], 1.5, 4)[..., None]; c = c * (1 + .07 * m); c[20:-20, 270:474][:6] = c[20:-20, 270:474][-6:] = hexlin('D9B56A'); c[40:44, 285:460] = hexlin('D9B56A'); c[-44:-40, 285:460] = hexlin('D9B56A')
    pk = np.array([[300, 230], [350, 130], [372, 165], [398, 105], [448, 230]], np.int32); q = np.ascontiguousarray(c); cv2.fillPoly(q, [pk], tuple(float(v) for v in hexlin('D9B56A'))); put('book', q, .35)
    r = R['map']; h, w = r['h'], r['w']; z = noise(h, w, 45, 11) + .4 * noise(h, w, 16, 12); c = np.ones((h, w, 3), np.float32) * hexlin('E9E2CF'); c = np.where((z > .6)[..., None], hexlin('F6F3EA'), np.where((z < -.4)[..., None], hexlin('B9C9A2'), c)); ct = np.abs((z * 5) % 1 - .5); c = np.where((ct > .46)[..., None], c * .72, c); q = np.ascontiguousarray(c.astype(np.float32))
    for col, s in (('D8362A', 1), ('1FA0E8', 2), ('20242C', 3)):
        g = np.random.default_rng(s); x = g.uniform(100, w - 100); p = [(x := x + g.normal(0, 26), y) for y in np.linspace(40, h - 40, 14)]; cv2.polylines(q, [np.int32(p)], False, tuple(float(v) for v in hexlin(col)), 5, cv2.LINE_AA)
    for x in range(0, w, w // 4): q[:, max(0, x - 1):x + 2] *= .8
    put('map', q, .2); r = R['paper']; put('paper', np.clip(np.ones((r['h'], r['w'], 3), np.float32) * hexlin('EDE6D6') * (1 - .06 * np.clip(noise(r['h'], r['w'], 20, 5), 0, 2)[..., None]), 0, 1), .15)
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
    F = dict(HutTimber=timber, HutBoards=boards, HutStone=stone, HutSoft=soft, HutProps=props, HutDetail=detail, HutFlames=flames, HutFrost=frost)
    for n in sys.argv[1:] or F:
        F[n]()
        if n in SH:
            s = SH[n]; s[..., 3][s.sum(2) == 0] = 0; q = (np.clip(s[..., [2, 1, 0, 3]], 0, 1) * 255 + .5).astype(np.uint8); q = cv2.resize(q, (1024, 1024), interpolation=cv2.INTER_AREA) if n == 'HutProps' else q; cv2.imwrite(OUT + n + '.png', q); L = lin(s[..., :3]); print(n, 'mean albedo', L[s.sum(2) > 0].mean(0).round(3))
