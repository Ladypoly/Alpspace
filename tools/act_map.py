"""Draws what tools/act_scan.py read: python tools/act_map.py Wave ... -> output/acts/map_<map>.png. z runs to the right, x upwards is LEFT of the rider."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
S = 2; ROW = 900
for name in sys.argv[1:]:
    d = np.load(f'output/acts/{name}.npz'); H, T, R, x, z, line = [d[k] for k in ('ground', 'top', 'roof', 'x', 'z', 'line')]; c = json.load(open(f'Assets/Alpspace/{name}/course.json')); st = z[1] - z[0]
    gz, gx = np.gradient(np.nan_to_num(H, nan=-999), st); ref = np.median(gz[np.isfinite(H)]); shade = np.clip(.62 + gx * .45 - (gz - ref) * .6, .1, 1); img = np.dstack([shade * .95, shade * .97, shade])
    over = np.nan_to_num(T - H, nan=0); img[over > .6] = np.dstack([.55 * shade, .35 * shade, .2 * shade])[over > .6]; img[over > 12] = np.dstack([.7 * shade, .15 * shade, .1 * shade])[over > 12]
    rf = np.isfinite(R); img[rf] = img[rf] * .6 + np.array([.1, .2, .5]) * .4
    slope = np.hypot(gx, gz); img[slope > 1.3] *= .75; img[~np.isfinite(H)] = [.1, .1, .15]
    k = int(st * S); im = Image.fromarray((img.transpose(1, 0, 2)[::1] * 255).clip(0, 255).astype('uint8')).resize((len(z) * k, len(x) * k), 1); dr = ImageDraw.Draw(im)  # top row: x = -160, the rider's left
    P = lambda q: ((q[2] - z[0]) * S, (q[0] - x[0]) * S)
    dr.line([P(p) for p in line], fill=(255, 210, 0), width=2)
    for g in c['gates']: a = P(g['position']); h = g['half'] * S; dr.line([(a[0], a[1] - h), (a[0], a[1] + h)], fill=(255, 0, 60), width=3)
    for b in c['bells']: a = P(b); dr.ellipse([a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4], fill=(0, 200, 255))
    for b in c['lips']: a = P(b['position']); dr.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=(255, 0, 255))
    for q in range(0, int(z[-1]), 50): dr.line([(q * S, 0), (q * S, 8 if q % 100 else 640)], fill=(0, 90, 0), width=1); dr.text((q * S + 3, 2), str(q), fill=(0, 0, 0)); dr.text((q * S + 3, 13), f'{np.interp(q, line[:, 2], line[:, 1]):.0f}', fill=(120, 0, 0))
    for q in range(-150, 151, 50): dr.text((2, (q - x[0]) * S - 5), str(q), fill=(0, 0, 160))
    rows = int(np.ceil(im.width / (ROW * S))); out = Image.new('RGB', (ROW * S, rows * (im.height + 6)), (0, 0, 0))
    for r in range(rows): out.paste(im.crop((r * ROW * S, 0, (r + 1) * ROW * S, im.height)), (0, r * (im.height + 6)))
    out.save(f'output/acts/map_{name}.png'); print(name, out.size)
