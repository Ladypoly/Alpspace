"""Bends a finished straight mountain along a winding line (the same sums are in tools/AlpBend.cs, Assets/Alpspace/Editor/BendModels.cs and page/src/bend.ts).

Straight metres: x to the right, y up, z down the course. Each turn is [where its middle is (z), how long it is (one sigma, m), degrees to the right].
A point u metres beside the line at z goes to C(z) + the way sideways there. Far from the line the turns are smoothed out, so nothing folds on the inside of a curve."""
import json, math, sys
import numpy as np
from scipy.spatial import cKDTree
CORE, CALM, BANK, SIDE, FADE = 18., 2.6, 24., 30., 45.   # straight across for this many metres each way; how fast the turns calm down beyond; how much a turn leans (rise per metre beside = BANK * curvature); how far out it goes on rising
# hold: [from z, to z, metres]: straight across for this many metres there, as a train crosses or a big thing stands there
def step(x): return .5 + .5 * np.tanh(.7979 * x)
def dstep(x): return .39895 / np.cosh(np.clip(.7979 * x, -40, 40)) ** 2
class Bend:
    calm = CALM
    def __init__(self, turns, hold=(), lo=-200, hi=3200):
        self.hold = [tuple(map(float, h)) for h in hold]
        self.t = [(float(c), float(w), math.radians(a)) for c, w, a in turns]; self.lo = lo
        z = np.arange(lo, hi + .5); h = self.head(z, 0); zero = -lo
        self.cx = np.r_[0, np.cumsum((np.sin(h[1:]) + np.sin(h[:-1])) / 2)]; self.cz = np.r_[0, np.cumsum((np.cos(h[1:]) + np.cos(h[:-1])) / 2)]
        self.cx -= self.cx[zero]; self.cz -= self.cz[zero]; self.z = z
    def head(self, z, off):
        o = 0
        for c, w, a in self.t: o = o + a * step((z - c) / np.sqrt(w * w + (self.calm * off) ** 2))
        return o
    def curve(self, z, off=0):
        o = 0
        for c, w, a in self.t: q = np.sqrt(w * w + (self.calm * off) ** 2); o = o + a / q * dstep((z - c) / q)
        return o
    def core(self, z):
        o = np.full_like(np.asarray(z, float), CORE)
        for a, b, w, *fade in self.hold: t = np.clip(np.maximum(a - z, z - b) / (fade[0] if fade else FADE), 0, 1); o = np.maximum(o, CORE + (w - CORE) * (1 - t * t * (3 - 2 * t)))
        return o
    def middle(self, z):
        h0, h1 = self.head(self.z[0], 0), self.head(self.z[-1], 0); lo, hi = np.minimum(z - self.z[0], 0), np.maximum(z - self.z[-1], 0)
        return np.interp(z, self.z, self.cx) + np.sin(h0) * lo + np.sin(h1) * hi, np.interp(z, self.z, self.cz) + np.cos(h0) * lo + np.cos(h1) * hi
    def ground(self, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); px, pz = self.middle(z); c = self.core(z); core = np.clip(x, -c, c); h = self.head(z, 0)
        px = px + np.cos(h) * core; pz = pz - np.sin(h) * core
        out = x - core; n = 24; far = np.abs(out)  # the rest of the way in growing steps, midpoint rule
        for k in range(n):
            a, b = far * (k / n) ** 2, far * ((k + 1) / n) ** 2; q = self.head(z, (a + b) / 2); d = np.sign(out) * (b - a); px = px + np.cos(q) * d; pz = pz - np.sin(q) * d
        return px, pz
    def lift(self, x, z): return -BANK * self.curve(z) * SIDE * np.tanh(np.asarray(x, float) / SIDE)
    def yaw(self, x, z): return np.degrees(self.head(np.asarray(z, float), np.maximum(np.abs(x) - self.core(z), 0)))
    def back(self, X, Y, Z):  # from the bent mountain to straight metres
        X, Z = np.asarray(X, float), np.asarray(Z, float); x, z = np.zeros_like(X), Z.copy()
        near = cKDTree(np.stack([self.cx, self.cz], 1)).query(np.stack([X.ravel(), Z.ravel()], 1))[1].reshape(X.shape); z = self.z[near]; h = self.head(z, 0); mx, mz = self.middle(z); x = (X - mx) * np.cos(h) - (Z - mz) * np.sin(h)
        for _ in range(12):
            a, b = self.ground(x, z); xz, zz = self.ground(x, z + .5); h = np.radians(self.yaw(x, z)); jx, jz, kx, kz = np.cos(h), -np.sin(h), (xz - a) / .5, (zz - b) / .5
            d = jx * kz - jz * kx; ex, ez = X - a, Z - b; x = x + (ex * kz - ez * kx) / d; z = z + (jx * ez - jz * ex) / d
        return x, np.asarray(Y, float) - self.lift(x, z), z
    def __call__(self, x, y, z): px, pz = self.ground(x, z); return px, np.asarray(y, float) + self.lift(x, z), pz
def load(folder):
    try: j = json.load(open(folder + '/bend.json')); return Bend(j['turns'], j.get('hold', ()))
    except FileNotFoundError: return None
