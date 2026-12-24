"""Small textures of the glowing and moving things."""
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
def save(a, n):
    h, w = a.shape[:2]; o = np.ones((h, w, 4), np.float32); o[..., :a.shape[2]] = np.clip(a, 0, 1); im = bpy.data.images.new(n, w, h, alpha=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(o.ravel()); im.filepath_raw = os.path.join(L.OUT, n + '.png'); im.file_format = 'PNG'; im.save(); print(n, w, h)
hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
a = np.zeros((80, 16, 3), np.float32)
for i, c in enumerate(('FFE2A8', 'FF7A5C', 'FFD24A', '7FD4FF', 'FF7DB8')): a[i * 16:i * 16 + 16] = hx(c)
save(a, 'Glow_Bulbs')
a = np.zeros((16, 80, 3), np.float32)
for i, c in enumerate(('FF6A55', 'FFD75A', '6FD2FF', 'FF7DB8', 'FFE2A8')): a[:, i * 16:i * 16 + 16] = hx(c)
save(a, 'Glow_Signs')
a = np.zeros((16, 16, 3), np.float32); a[:] = hx('FF7DC0'); save(a, 'Glow_MapRun')
y, x = np.mgrid[0:96, 0:160] / np.array([96, 160]).reshape(2, 1, 1); g = np.exp(-(((x - .45) / .6) ** 2 + ((y - .35) / .7) ** 2)); a = hx('C8571C') * (1 - g[..., None]) + hx('FFC36B') * g[..., None]
bar = (np.abs(x - .5) < .02) | (np.abs(y - .59) < .025); a[bar] = hx('3A2216'); save(a.astype(np.float32), 'Glow_Window')
# flame: teardrop tongues, alpha fades at the tip and the edges
H, W = 256, 128; y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = (x + .5) / W * 2 - 1, (y + .5) / H; al = np.zeros((H, W), np.float32); core = al.copy()
for cx, hw, h, ph in ((0, .62, .98, 0), (-.42, .34, .62, 1.3), (.44, .33, .70, 2.1), (.16, .26, .84, .6)):
    b = cx + .10 * np.sin(v * 7 + ph) * v; t = np.clip(v / h, 0, 1); w = hw * (np.sin(np.pi * np.clip(t * .85 + .13, 0, 1)) ** .8) * (1 - t) ** .45; d = np.clip(1 - np.abs(u - b) / np.maximum(w, 1e-3), 0, 1) * (t < 1); al = np.maximum(al, np.clip(d * 3, 0, 1)); core = np.maximum(core, d * (1 - t * .8))
k = core[..., None]; col = hx('F0480C') * (1 - np.clip(k * 2.2, 0, 1)) + hx('FFB02E') * np.clip(k * 2.2, 0, 1); c2 = np.clip(k * 2.2 - .9, 0, 1); col = col * (1 - c2) + hx('FFF0B8') * c2; al *= np.clip(v / .04, 0, 1) * np.clip((1 - np.abs(u)) / .08, 0, 1); save(np.concatenate([col, al[..., None]], 2), 'Fire_Flames')
im = bpy.data.images.load(os.path.join(L.WORK, 'art', 'flag.png')); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)[..., :3]; xx = np.linspace(0, 1, w)[None, :, None]; yy = np.linspace(0, 1, h)[:, None, None]; f = .90 + .13 * np.sin(xx * 6.5 + yy * .7 + 1.2); p = p * f * np.array([1.0, .965, .93]); im2 = bpy.data.images.new('t', w, h); q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(p, 0, 1); im2.pixels.foreach_set(q.ravel()); im2.scale(512, 320); im2.filepath_raw = os.path.join(L.OUT, 'Cloth_Flags.png'); im2.file_format = 'PNG'; im2.save()
