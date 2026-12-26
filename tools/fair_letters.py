"""Letters of tin for Midnight Fair: outlines of words as flat triangles, their rims, and a line of points down the middle of every stroke for the lamps. -> output/fair/letters.npz. python tools/fair_letters.py"""
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from scipy.ndimage import distance_transform_edt
ROOT = Path(__file__).resolve().parents[1]; F = 'C:/Windows/Fonts/'; out = {}
for word, font, gap in (('MIDNIGHT FAIR', 'ROCKEB.TTF', .15), ('GHOST TRAIN', 'RAVIE.TTF', .17), ('THE OLD RATTLER', 'SHOWG.TTF', .17), ('BIG TOP', 'SHOWG.TTF', .13), ('DODGEMS', 'BROADW.TTF', .14)):
    shape = Polygon(); x = 0.
    for c in word:  # letter by letter with air between them, so that the lamps have room
        if c == ' ': x += .34; continue
        t = TextPath((0, 0), c, size=100, prop=FontProperties(fname=F + font)); ps = [Polygon(np.asarray(p) / 100) for p in t.to_polygons(closed_only=True) if len(p) > 3]; g = Polygon()
        for p in ps: g = g.symmetric_difference(p.buffer(0))
        b = g.bounds; shape = shape.union(shapely.affinity.translate(g, x - b[0], 0)); x += b[2] - b[0] + .10
    shape = shape.simplify(.006); V, idx, T, E = [], {}, [], []
    def vid(p):
        k = (round(p[0], 5), round(p[1], 5))
        if k not in idx: idx[k] = len(V); V.append(k)
        return idx[k]
    for t in shapely.constrained_delaunay_triangles(shape).geoms:
        q = list(t.exterior.coords)[:3]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); q = q if a > 0 else q[::-1]; T.append([vid(p) for p in q])
    for g in (shape.geoms if hasattr(shape, 'geoms') else [shape]):
        for r in [shapely.geometry.polygon.orient(g).exterior, *shapely.geometry.polygon.orient(g).interiors]: c = list(r.coords); E += [[vid(a), vid(b)] for a, b in zip(c, c[1:])]
    s = 160; b = shape.bounds; im = Image.new('L', (int((b[2] - b[0]) * s) + 20, int((b[3] - b[1]) * s) + 20)); d = ImageDraw.Draw(im); P = lambda c: [((x - b[0]) * s + 10, (y - b[1]) * s + 10) for x, y in c]
    for g in (shape.geoms if hasattr(shape, 'geoms') else [shape]):
        d.polygon(P(g.exterior.coords), fill=255)
        for r in g.interiors: d.polygon(P(r.coords), fill=0)
    m = np.asarray(im) > 128; k = skeletonize(m); dist = distance_transform_edt(m); py, px = np.nonzero(k & (dist > .030 * s)); pts = []
    for a in np.lexsort((py, px)):  # keep one every gap
        q = np.array([(px[a] - 10) / s + b[0], (py[a] - 10) / s + b[1]])
        if all((abs(q - o) ** 2).sum() > gap ** 2 for o in pts): pts.append(q)
    out |= {word + '_v': np.array(V), word + '_f': np.array(T), word + '_e': np.array(E), word + '_p': np.array(pts)}; print(word, len(V), len(T), len(E), 'lamps', len(pts), 'wide', round(b[2] - b[0], 2), 'high', round(b[3] - b[1], 2))
np.savez(ROOT / 'output/fair/letters.npz', **out)
