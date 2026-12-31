"""What makes room for the trick ramp beside the terrace in First Thaw's own lists: crags move back into the wall they belong to, three crags and three boulders under the viaduct go,
and so do the trees in the run, the flight and the run-out. tools/thaw_pack.py asks this before it merges anything, so the near, the middle and the far copies, the tree picture
and the colliders all follow from the same list. Which rock stands where was measured by its real shape: output/practice/corridor.py."""
import math
import numpy as np
MID, HALF, BEND, TURN, ROUND = -28.4, 5.4, 13.5, math.radians(-5), 21.      # tools/practice_shape.py; ROUND: how wide the flight turns away from the cliff's nose
# name, where it stood (x, z), and how far it goes back into the wall, or how far in x, y, z (None: gone)
ROCKS = [("cliff_b", -35.0, 54.5, (20.5, 12.8, 8.)), ("cliff_c", -21.6, -15.0, 7.), ("cliff_c", -20.5, -14.8, 2.), ("cliff_b", -26.5, -4.2, None), ("boulder_b", -29.7, -12.4, None), ("boulder_a", -32.3, -39.8, None), ("boulder_b", -23.0, -32.6, None),
         # where the tunnel goes in
         ("cliff_b", -26.74, 31.64, None), ("cliff_c", -24.65, 39.82, None), ("cliff_c", -29.3, 44.33, (-28.3, -4.3, 9.8)), ("cliff_b", -39.16, 68.23, (-17., 0., 6.)), ("cliff_c", -41.47, 79.12, (-4., 0., 0.))]
# the landing's snow is lower than it was: these stood in it, with their tips out
ROCKS += [(n, x, z, None) for n, x, z in (("cliff_a", -21.3, 24.29), ("cliff_c", -26.5, 7.94), ("cliff_c", -23.32, 19.74), ("boulder_b", -33.25, 29.4), ("boulder_a", -30.83, 37.97), ("boulder_a", -27.77, 13.86), ("boulder_a", -33.0, 2.89), ("boulder_b", -35.04, 16.25), ("boulder_b", -30.67, 19.77), ("boulder_b", -34.59, 11.17), ("boulder_a", -36.57, 8.8))]
# crags that lean on the nose the riders jump from, so that it grows out of the same rock as the wall under the hut: name, foot (x, y, z), turn (0 looks down the hill, -90 to the left), size
ADD = [("cliff_b", (-31.6, -15.0, -18.6), -8, (.52, .84, .62)), ("cliff_a", (-24.4, -15.5, -18.6), 16, (.34, 1.12, .62)), ("cliff_c", (-37.6, -14.0, -23.4), -50, (.42, 1.62, .72)),
       ("cliff_b", (-38.6, -9.5, -31.5), -82, (.46, .58, .60)), ("cliff_c", (-19.6, -13.0, -22.6), 52, (.36, 1.55, .62)), ("cliff_a", (-37.6, -3.5, -39.0), -88, (.34, .42, .46)), ("cliff_c", (-28.2, -17.0, -16.6), 4, (.34, .70, .60))]
def middle(z):
    """where the middle lane is at a place down the hill"""
    d, e = np.asarray(z, float) - BEND, -ROUND * math.sin(TURN); return MID + np.where(d <= 0, 0, np.where(d < e, np.sqrt(np.maximum(ROUND ** 2 - np.clip(d, 0, e) ** 2, 0)) - ROUND, (d - e) * math.tan(TURN) - ROUND * (1 - math.cos(TURN))))
def move(r):
    """how far this rock goes: a number, None for gone, 0 for all the others"""
    for n, x, z, by in ROCKS:
        if r["n"] == n and abs(r["p"][0] - x) < .3 and abs(r["p"][2] - z) < .3: return by
    return 0.
def rocks(all_):
    out = []; hit = 0
    for r in all_:
        by = move(r); hit += by != 0
        if by is not None: out.append({**r, "p": [float(a + b) for a, b in zip(r["p"], by if isinstance(by, tuple) else (by, 0., 0.))]} if by else r)
    assert hit == len(ROCKS), f"trick ramp: {hit} of {len(ROCKS)} rocks found"
    return out + [dict(n=n, p=[float(v) for v in p], yaw=float(y), s=[float(v) for v in k], hard=True) for n, p, y, k in ADD]
def in_way(x, z): x, z = np.asarray(x, float), np.asarray(z, float); return (np.abs(x - middle(z)) < HALF + 3.8) & (z > -92) & (z < 90)      # a crown reaches 2.5 m
def trees(rows, pic):
    """rows: the trees one by one; pic: the picture the shader reads, its filled places in the same order"""
    gone = in_way(rows[:, 0], rows[:, 2]); i, j = np.nonzero(pic[..., 3]); assert len(i) == len(rows); pic = pic.copy(); pic[i[gone], j[gone], 3] = 0; left = rows[~gone].copy()
    import practice_shape as P      # the landing's snow lies over the mountain's: a tree there stands on it, as much smaller as it was buried
    x, z = left[:, 0], left[:, 2]; over = P.hill(x, z) - P.ground(x, z); on = (over > .5) & (x > -74) & (x < -10) & (z > -20) & (z < 72); left[on, 1] = P.hill(x[on], z[on]) - .45; left[on, 3] = np.maximum(left[on, 3] - over[on], np.minimum(left[on, 3], 5.5)); print('trick ramp:', int(on.sum()), 'trees set onto the landing')
    return left, pic, rows[gone]
