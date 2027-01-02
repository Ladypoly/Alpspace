"""The balloon: a manul, the round wild cat of the cold steppes, sewn from cloth. Two shapes: full, and breathed out. Metres, x across, y ahead, z up, the chair's floor at 0.
a: angle round it from the nose, towards +x; v: 0 at the mouth of the balloon, 1 on the crown"""
import numpy as np
RING, GORES = 1.92, 12
FULL = np.array([(.425, 1.945), (.50, 2.00), (.66, 2.13), (.98, 2.42), (1.25, 2.76), (1.40, 3.15), (1.435, 3.52), (1.35, 3.92), (1.13, 4.26), (.80, 4.50), (.42, 4.62), (0, 4.655)])
FLAT = np.array([(.425, 1.945), (.50, 1.955), (.62, 1.95), (.78, 1.945), (.90, 1.965), (.945, 2.015), (.93, 2.075), (.84, 2.125), (.67, 2.155), (.45, 2.170), (.22, 2.178), (0, 2.18)])
def spline(p, t):
    """through the points, evenly by number"""
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); n = len(p) - 3; x = np.clip(t, 0, 1) * n; i = np.minimum(x.astype(int), n - 1); f = (x - i)[..., None]; a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
BUMPS = [((.19, 1.40, 3.04), .17, .19), ((0, 1.36, 2.82), .09, .17), ((1.08, .88, 2.98), .15, .30), ((.50, 1.28, 3.86), .05, .24), ((0, 1.44, 3.25), .05, .13)]
def body(a, v):
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = spline(FULL, v); r, z = q[..., 0].clip(0), q[..., 1]; ring = np.clip((v - .10) / .2, 0, 1) * np.clip((1 - v) / .12, 0, 1)
    seam = np.abs(np.sin(a * GORES / 2 + np.pi / 2)) ** .6; r = r * (1 + .030 * (seam - .75) * ring) # every panel bellies out between its seams
    p = np.stack([r * np.sin(a) * 1.05, r * np.cos(a) * .97, z], -1); out = np.stack([np.sin(a), np.cos(a), 0 * a], -1)
    for c, h, s in BUMPS:
        for k in ((1, -1) if c[0] else (1,)): d = ((p - np.array([c[0] * k, c[1], c[2]])) ** 2).sum(-1); p = p + out * (h * np.exp(-d / (2 * s * s)))[..., None]
    return p
def flat(a, v):
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = spline(FLAT, v); r, z = q[..., 0].clip(0), q[..., 1]; on = np.clip((v - .12) / .2, 0, 1) * np.clip((1 - v) / .25, 0, 1)
    fold = np.cos(a * GORES + .9 * np.sin(2 * a)); r = r * (1 + .035 * fold * on); z = z + .016 * fold * on * (v > .45) + .010 * np.sin(3 * a + 1) * on; return np.stack([r * np.sin(a), r * np.cos(a) * .97, z], -1)
def tail(small):
    """path and thickness"""
    if small: return np.array([(0, -.70, 2.00), (.30, -.84, 1.99), (.66, -.74, 1.985), (.92, -.42, 1.985), (1.01, -.05, 1.985), (.98, .28, 1.99), (.90, .50, 2.00)]), np.array([.05, .065, .07, .07, .07, .062, .012])
    return np.array([(0, -1.02, 2.62), (.42, -1.22, 2.56), (.90, -1.06, 2.52), (1.24, -.62, 2.54), (1.38, -.10, 2.62), (1.36, .36, 2.78), (1.25, .66, 3.00)]), np.array([.13, .165, .175, .175, .172, .155, .03])
