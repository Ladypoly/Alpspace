"""The dragon itself, sculpted as solids: every bone is laid where it lies on the mountain (straight metres: x right, y up, z down the run), roughened, cracked and worn, and turned into a mesh.

python tools/slopes/dragon_bones.py [name part ...]   writes output/dragon/hi/<bone>.npz: v, f, n, cav (convex > 0), id (which stroke), and the strokes themselves for the picture coordinates
Then dragon_low.py (Blender) thins them out and dragon_skin.py gives them their picture coordinates and colours."""
import math
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator, CubicSpline
from skimage.measure import marching_cubes

OUT = ROOT / "output/dragon/hi"
C = 24  # numbers in one stroke: a3 b3 side3 nrm3 wa ha wb hb k op cap s0 rv chain grow -


@njit(cache=True)
def h3(a, b, c, s):
    n = (a * 374761393 + b * 668265263 + c * 1274126177 + s * 974634777) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1103515245) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 2654435761) & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 16777215.0


@njit(cache=True)
def vn(x, y, z, s):
    a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    u, v, w = x - a, y - b, z - c
    u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
    r = 0.0
    for i in range(2):
        for j in range(2):
            for k in range(2):
                r += h3(a + i, b + j, c + k, s) * (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w)
    return r * 2 - 1


@njit(cache=True)
def raster(D, I, o, h, S):
    nx, ny, nz = D.shape
    for m in range(len(S)):
        q = S[m]
        a, b, sd, nr = q[0:3], q[3:6], q[6:9], q[9:12]
        d_ = b - a
        L = np.sqrt((d_ * d_).sum()) + 1e-6
        ax = d_ / L
        R = max(q[12], q[13], q[14], q[15]) + q[16] + 1.2
        lo = np.minimum(a, b) - R
        hi = np.maximum(a, b) + R
        i0, i1 = max(0, int((lo[0] - o[0]) / h)), min(nx, int((hi[0] - o[0]) / h) + 2)
        j0, j1 = max(0, int((lo[1] - o[1]) / h)), min(ny, int((hi[1] - o[1]) / h) + 2)
        k0, k1 = max(0, int((lo[2] - o[2]) / h)), min(nz, int((hi[2] - o[2]) / h) + 2)
        k = max(q[16], 1e-3)
        for i in range(i0, i1):
            x = o[0] + i * h - a[0]
            for j in range(j0, j1):
                y = o[1] + j * h - a[1]
                for l in range(k0, k1):
                    z = o[2] + l * h - a[2]
                    t = x * ax[0] + y * ax[1] + z * ax[2]
                    c = min(max(t, 0.0), L)
                    f = c / L
                    w, g = q[12] + (q[14] - q[12]) * f, q[13] + (q[15] - q[13]) * f
                    e = (t - c)
                    s_, n_ = x * sd[0] + y * sd[1] + z * sd[2], x * nr[0] + y * nr[1] + z * nr[2]
                    cp = min(w, g) * q[18] + 1e-3
                    r0 = np.sqrt((s_ / w) ** 2 + (n_ / g) ** 2 + (e / cp) ** 2)
                    r1 = np.sqrt((s_ / (w * w)) ** 2 + (n_ / (g * g)) ** 2 + (e / (cp * cp)) ** 2) + 1e-9
                    d = r0 * (r0 - 1) / r1 if r0 > .02 else -min(w, g)
                    v = D[i, j, l]
                    if q[17] < 0:  # carved away
                        d = -d
                        u = max(k - abs(d - v), 0.0) / k
                        D[i, j, l] = max(d, v) + u * u * k * .25
                    else:
                        if d < v:
                            I[i, j, l] = m
                        u = max(k - abs(d - v), 0.0) / k
                        D[i, j, l] = min(d, v) - u * u * k * .25


@njit(cache=True)
def rough(D, I, o, h, S, g, seed, worn):
    """What an age under ice does: long grain, dents, pits, splits along the grain, chipped edges. g: how coarse, in metres."""
    nx, ny, nz = D.shape
    for i in range(nx):
        for j in range(ny):
            for l in range(nz):
                d = D[i, j, l]
                if d > 1.5 * g + .8 or d < -1.5 * g - .8 or I[i, j, l] < 0:
                    continue
                q = S[I[i, j, l]]
                x, y, z = o[0] + i * h, o[1] + j * h, o[2] + l * h
                a = q[3:6] - q[0:3]
                n = np.sqrt((a * a).sum()) + 1e-6
                a = a / n
                t = (x * a[0] + y * a[1] + z * a[2]) * .88
                u, v, w = x - a[0] * t, y - a[1] * t, z - a[2] * t
                thin = min(1.0, .5 * (q[12] + q[13]) / (1.6 * g))
                e = .30 * vn(x / (3.2 * g), y / (3.2 * g), z / (3.2 * g), seed) + .15 * vn(x / (1.3 * g), y / (1.3 * g), z / (1.3 * g), seed + 5)
                e += .16 * abs(vn(u / (1.05 * g), v / (1.05 * g), w / (1.05 * g), seed + 9)) + .06 * vn(u / (.42 * g), v / (.42 * g), w / (.42 * g), seed + 11)
                p = vn(x / (.95 * g), y / (.95 * g), z / (.95 * g), seed + 21)
                e += .55 * max(0.0, p - .42)
                b = abs(vn(u / (2.6 * g) + .3 * e, v / (2.6 * g), w / (2.6 * g), seed + 31))
                if b < .055:
                    e += .42 * (1 - b / .055) * max(0.0, vn(x / (7 * g), y / (7 * g), z / (7 * g), seed + 33) + .35)
                c = vn(x / (2.4 * g), y / (2.4 * g), z / (2.4 * g), seed + 41)
                e += worn * 1.4 * max(0.0, c - .52)
                D[i, j, l] = d + e * g * thin


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-9)


class Bone:
    """Strokes joined into one solid."""
    def __init__(self, name, cell=.28, g=.8, worn=1.0, tris=900, group="Bones", far=.2):
        self.name, self.cell, self.g, self.worn, self.tris, self.group, self.far, self.S, self.chains = name, cell, g, worn, tris, group, far, [], 0
        self.seed = zlib.crc32(name.encode()) % 9973

    def rod(self, a, b, wa, ha, wb=None, hb=None, side=(1, 0, 0), k=.6, op=1, cap=1.0, s0=0.0, rv=None, chain=None):
        """From a to b. w: half width along side, h: half width across it."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        wb, hb = wa if wb is None else wb, ha if hb is None else hb
        ax = unit(b - a)
        n = np.cross(ax, np.asarray(side, float))
        if np.linalg.norm(n) < 1e-3:
            n = np.cross(ax, (0, 1.0, .1))
        n = unit(n)
        s = np.cross(n, ax)
        if chain is None:
            chain, self.chains = self.chains, self.chains + 1
        self.S.append([*a, *b, *s, *n, wa, ha, wb, hb, k, op, cap, s0, rv or (wa + ha + wb + hb) / 4, chain, 0, 0])
        return self

    def curve(self, P, W, H=None, side=(1, 0, 0), k=.5, n=10, cap=1.0):
        """A bent bone through points, with half widths at each of them. side: one direction, or one for each point."""
        P = np.asarray(P, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        q = np.linspace(0, s[-1], n + 1)
        c = CubicSpline(s, P)(q) if len(P) > 2 else np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)
        w = PchipInterpolator(s, W)(q)
        h = PchipInterpolator(s, W if H is None else H)(q)
        sd = np.asarray(side, float)
        sd = np.stack([np.interp(q, s, sd[:, i]) for i in range(3)], 1) if sd.ndim == 2 else np.broadcast_to(sd, (n + 1, 3))
        ch, self.chains = self.chains, self.chains + 1
        rv = float((w + h).mean() / 2)
        for i in range(n):
            self.rod(c[i], c[i + 1], w[i], h[i], w[i + 1], h[i + 1], sd[i], k if i else max(k, .3), 1, cap, q[i], rv, ch)
        return c

    def make(self):
        S = np.array(self.S, float)
        R = np.maximum(np.maximum(S[:, 12], S[:, 13]), np.maximum(S[:, 14], S[:, 15])) + 1.4
        on = S[:, 17] > 0
        lo = np.minimum(S[on, 0:3], S[on, 3:6]) - R[on][:, None]
        hi = np.maximum(S[on, 0:3], S[on, 3:6]) + R[on][:, None]
        o, e = lo.min(0), hi.max(0)
        n = np.ceil((e - o) / self.cell).astype(int) + 1
        D, I = np.full(n, 6.0), np.full(n, -1, np.int32)
        raster(D, I, o, self.cell, S)
        rough(D, I, o, self.cell, S, self.g, self.seed, self.worn)
        D = np.clip(D, -3, 3).astype(np.float32)
        D = nd.gaussian_filter(D, .55)
        lab, m = nd.label(D < 0)
        if m > 1:  # crumbs that hang in the air
            size = np.bincount(lab.ravel())[1:]
            D[(lab > 0) & (lab != 1 + size.argmax())] = .5
        v, f, _, _ = marching_cubes(D, 0.0)
        G = nd.gaussian_filter(D, 1.0)
        nr = np.stack([nd.map_coordinates(np.gradient(G, axis=i), v.T, order=1) for i in range(3)], 1)
        nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
        cav = sum(w * nd.map_coordinates(nd.gaussian_filter(D, s / self.cell), v.T, order=1) / s for w, s in ((.5, .5), (.5, 1.3)))
        J = nd.distance_transform_edt(I < 0, return_distances=False, return_indices=True)
        q = np.clip(np.round(v).astype(int), 0, n - 1)
        sid = I[tuple(J[:, q[:, 0], q[:, 1], q[:, 2]])]
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        if (fn * nr[f[:, 0]]).sum() < 0:
            f = f[:, ::-1]
        OUT.mkdir(parents=True, exist_ok=True)
        np.savez(OUT / f"{self.name}.npz", v=(v * self.cell + o).astype(np.float32), f=f.astype(np.int32), n=nr.astype(np.float32), cav=cav.astype(np.float32), id=sid.astype(np.int32), S=S, tris=self.tris, far=self.far, group=self.group)
        return self.name, tuple(int(q) for q in n), len(f)


# ---- where the creature lies ----------------------------------------------------------------------
import dragon_rest as vc
SR = vc.S
centre, base = (lambda z: float(SR.centre(z))), (lambda z: float(SR.base(z)))
ground = lambda x, z: float(SR.terrain(np.array([x], float), np.array([z], float))[0])
X = lambda z, u, up=0.0: np.array([centre(z) + u, base(z) + up, z])           # over the middle of the run
G = lambda z, u, up=0.0: np.array([centre(z) + u, ground(centre(z) + u, z) + up, z])  # over the snow at this very place
BACK = next(d for d in SR.DECKS if d["id"] == "back")
deck = lambda z: float(BACK["y"](z))
TAIL = np.array([[58, 19, .8, .6], [84, 27, 1.6, 1.1], [116, 36, 2.6, 1.7], [160, 46, 3.6, 2.4], [200, 51, 4.6, 3.0], [250, 52, 5.4, 3.6], [300, 48, 5.2, 4.1], [335, 40, 3.6, 4.4], [365, 29, .8, 4.6], [395, 16, -4.0, 4.7], [425, 6, -5.2, 4.8], [454, 0, -4.6, 4.9], [608, 0, -4.8, 5.4]], float)  # z, u, middle over the snow, half width
_t = [PchipInterpolator(TAIL[:, 0], TAIL[:, i]) for i in (1, 2, 3)]


from dragon_lane import clear  # no blade stands where test riders came by


def frame_at(f, z, e=1.5):
    ax = unit(f(z + e) - f(z - e))
    s = unit(np.cross((0, 1.0, 0), ax))
    return ax, s, np.cross(ax, s)


def vertebra(b, c, M, r, L, spine=(1.0, 2.6, .9), wide=1.9, chev=0.0, rnd=None, low=False):
    """One vertebra round c. M: towards the head, right, up. r: half width of its body, L: its length. spine: (half gap, height, lean) of the two blades on its back, in r."""
    ax, s, up = M
    j = (lambda q: 1 + rnd.uniform(-q, q)) if rnd is not None else (lambda q: 1.0)
    P = lambda f, x, y: c + ax * f + s * x * r + up * y * r
    h = L * .47
    # the body: a spool with a hollow front and a ball behind it
    b.rod(P(-h, 0, 0), P(-h * .72, 0, 0), .98 * r, .92 * r, .94 * r, .9 * r, s, .5 * r, cap=.25)
    b.rod(P(-h * .7, 0, 0), P(h * .7, 0, .02), .74 * r, .70 * r, .74 * r, .70 * r, s, .55 * r)
    b.rod(P(h * .74, 0, 0), P(h, 0, 0), .97 * r, .92 * r, 1.02 * r, .96 * r, s, .5 * r, cap=.25)
    b.rod(P(h * 1.02, 0, 0), P(h * 1.5, 0, 0), .62 * r, .58 * r, .7 * r, .66 * r, s, .3 * r, op=-1)
    b.rod(P(-h * 1.0, 0, 0), P(-h * 1.12, 0, 0), .66 * r, .6 * r, .5 * r, .45 * r, s, .3 * r)
    # the arch over the cord
    b.rod(P(-h * .55, 0, .95), P(h * .5, 0, 1.0), .62 * r, .42 * r, .58 * r, .42 * r, s, .5 * r)
    gap, tall, lean = spine
    for q in (-1, 1):
        # wings to the sides, swept back
        b.curve([P(h * .1, q * .55, .72), P(-h * .05, q * wide * .62 * j(.08), .92), P(-h * .45, q * wide * j(.1), .82 * j(.2))], [.52 * r, .42 * r, .34 * r], [.34 * r, .20 * r, .15 * r], ax, .45 * r, 4)
        # prongs that hold on to the next one
        b.rod(P(h * .5, q * .42, 1.02), P(h * 1.18, q * .56, 1.22), .20 * r, .22 * r, .22 * r, .14 * r, s, .3 * r)
        b.rod(P(-h * .5, q * .36, 1.04), P(-h * 1.05, q * .40, 1.18), .18 * r, .20 * r, .16 * r, .13 * r, s, .3 * r)
        if tall > 0:
            t = tall * j(.13)
            blade = [P(h * .05, q * gap * .55, 1.05), P(-h * .1 * lean, q * gap * .92, 1.1 + t * .45), P(-h * (.35 + .75 * lean), q * gap * 1.10 * j(.06), 1.1 + t)]
            clear(blade, .3 * r) and b.curve(blade, [.56 * r, .40 * r, .10 * r], [.26 * r, .16 * r, .07 * r], ax, .4 * r, 7)
        if chev:
            b.curve([P(-h * .85, q * .40, -.8), P(-h * 1.05, q * .22, -1.5), P(-h * 1.35, 0, -1.2 - chev)], [.18 * r, .15 * r, .12 * r], [.22 * r, .2 * r, .13 * r], s, .3 * r, 4)
    return b


def twist(M, rnd, k):
    a, s, u = M
    q = rnd.normal(0, k, 3)
    a2 = unit(a + s * q[0] + u * q[1])
    s2 = unit(s + u * q[2] - a2 * (s @ a2))
    return a2, s2, np.cross(a2, s2)


def bones():
    B = []
    # ---- the tail: from its tip beside the start, along the right bank, and in under the snow of the run
    f = lambda z: G(z, float(_t[0](z)), 0) * [1, 0, 1] + [0, _ty(z), 0]
    zz = np.arange(50, 640, 4.0)
    gy = np.array([ground(centre(z) + float(_t[0](max(z, 58))), z) for z in zz])
    gy = nd.gaussian_filter1d(np.minimum(gy, nd.uniform_filter1d(gy, 7)), 3)
    _ty = lambda z: float(np.interp(z, zz, gy)) + float(_t[1](np.clip(z, 58, 608)))
    z, i = 59.0, 0
    while z < 436:
        r = float(_t[2](z))
        L = 3.0 * r + 2.2
        rnd = np.random.default_rng(100 + i)
        zc = z + L * .45
        M = twist(frame_at(f, zc), rnd, .05)
        b = Bone(f"tail_{i:02d}", cell=max(.13, .075 * r + .05), g=.28 + .20 * r, tris=int(280 + 170 * r), group="Tail")
        vertebra(b, f(zc) + rnd.normal(0, .05, 3) * r, M, r, L, (.75, 1.0 + .75 * min(1, r / 2), 1.0), 1.5 + .35 * min(1, r / 2), .9 if zc < 330 else 0, rnd)
        if not (372 < zc < 440):  # under the snow there
            B.append(b)
        z += L * .97 / max(.8, 1)
        i += 1
    # its very end stands up out of the snow beside the start, curled over the way, with the leaf on it: the first thing one sees of the creature
    K = [f(59.0 + .2), G(54, 19.2, 1.2), G(49, 18.6, 3.4) + [0, .6, 0], G(45.8, 18.4, 8.0), G(45.5, 17.6, 12.6), G(47, 15.4, 16.2), G(48.5, 12.2, 17.9), G(49.5, 9.2, 19.4), G(50, 7.2, 22.2)]
    K = np.array([np.asarray(q, float) for q in K]); sk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    way_ = [PchipInterpolator(sk, K[:, i]) for i in range(3)]; on_ = lambda q: np.array([float(w(q)) for w in way_]); q, i = 1.2, 0
    while q < sk[-1] - .8:
        r = float(np.interp(q, [0, sk[-1]], [1.05, .60])); L = 3.0 * r + .6; rnd = np.random.default_rng(80 + i); a_ = unit(on_(q - .6) - on_(min(q + .6, sk[-1])))
        s_ = unit(np.cross((0, 1.0, 0), a_) if abs(a_[1]) < .9 else np.array([1.0, 0, .1])); s_ = s_ if s_[0] > 0 else -s_; s_ = unit(s_ - a_ * (s_ @ a_)); b = Bone(f"tip_{i:02d}", cell=.10, g=.30, tris=230, group="Tail")
        u_ = np.cross(a_, s_); vertebra(b, on_(q), (a_, s_, u_), r, L, (.75, 1.5, 1.0), 1.6, 0, rnd); B.append(b); q += L * .97; i += 1
    e_, d_ = on_(sk[-1] - .6), unit(on_(sk[-1]) - on_(sk[-1] - 1.0)); s_ = unit(np.cross(d_, (.15, 0, 1.0))); b = Bone("tip_leaf", cell=.11, g=.34, tris=620, group="Tail"); n_ = np.cross(d_, s_)
    b.curve([e_, e_ + d_ * 3.4, e_ + d_ * 7.0, e_ + d_ * 9.8], [.58, .52, .36, .12], [.52, .44, .30, .12], s_, .3, 8)
    for q in (-1, 1): b.curve([e_ + d_ * 1.2, e_ + d_ * 3.0 + s_ * q * 1.7, e_ + d_ * 5.7 + s_ * q * 1.5, e_ + d_ * 9.1 + s_ * q * .15], [.40, 1.25, 1.05, .14], [.20, .20, .17, .08], s_, .35, 9); b.curve([e_ + d_ * 2.0 + s_ * q * 1.1, e_ + d_ * 1.6 + s_ * q * 2.8, e_ + d_ * .6 + s_ * q * 4.0], [.50, .36, .09], [.18, .14, .06], d_, .25, 6)
    B.append(b)
    # the root of the tail: riders roll over its backs, its blades stand on both sides
    for i, zc in enumerate((454, 482, 510, 538, 566, 594)):
        r = 5.4 + .1 * i
        rnd = np.random.default_rng(140 + i)
        M = twist(frame_at(lambda q: X(q, 0), zc), rnd, .035)
        b = Bone(f"root_{i}", cell=.32, g=1.15, tris=1300, group="Root")
        top = ground(centre(zc), zc)
        c = np.array([centre(zc), top - r * 1.62, zc])
        vertebra(b, c, M, r, 24, (2.02, 2.7 + .3 * (i % 3), .8), 2.75, 0, rnd)
        B.append(b)
    # ---- the hips: two great blades that stand out of the snow
    for q, u0 in ((-1, 18.5), (1, 22.5)):
        rnd = np.random.default_rng(160 + q)
        b = Bone(f"hip_{'l' if q < 0 else 'r'}", cell=.34, g=1.2, tris=1700, group="Hips")
        P = lambda z, u, up: G(z, q * u0, 0) * [1, 0, 1] + [q * u, base(z) + up, 0]
        fan = [(664, 1.5, 15.5), (674, 2.8, 19.5), (685, 3.4, 20.5), (695, 3.0, 17.5), (703, 1.6, 12.0)]
        for a, c_ in zip(fan, fan[1:]):
            b.rod(P(*a), P(*c_), 1.0, 2.0, 1.0, 2.0, (1, .1, 0), 1.4)
        for z, u, up in fan:
            b.curve([P(684, -.6, -3), P(684 + (z - 684) * .45, u * .35 - .4, up * .5), P(z, u, up)], [1.5, .75, .8], [3.6, 3.4, 2.6], (1, 0, 0), 1.6, 5)
        b.curve([P(676, .2, 3), P(664, 0, 1.5), P(648, -1.0, -3)], [1.5, 1.2, 1.3], [2.6, 1.9, 2.2], (1, 0, 0), 1.2, 6)
        b.curve([P(692, .2, 3), P(704, .4, 1.2), P(716, 0, -3)], [1.5, 1.2, 1.2], [2.6, 1.8, 2.0], (1, 0, 0), 1.2, 6)
        b.rod(P(685, -4, 4.2), P(685, 4, 4.4), 2.7, 2.7, 2.7, 2.7, (0, 0, 1), .8, op=-1)
        B.append(b)
    # ---- the back and the ribs
    rows = [648, 665, 682, 699] + [716 + 17 * i for i in range(12)] + [920, 936, 951]
    for i, zc in enumerate(rows):
        rnd = np.random.default_rng(200 + i)
        y = deck(zc)
        fb = lambda q: np.array([centre(q), deck(q), q])
        M = twist(frame_at(fb, zc, 4), rnd, .018)
        ax, s, up = M
        L = 16.6 if i < 17 else 14.5
        b = Bone(f"back_{i:02d}", cell=.32, g=1.1, tris=1550, group="Back", far=.18)
        low = y - base(zc) < 5
        c = fb(zc) - up * 6.6
        r = 3.9
        P = lambda f_, x, h: c + ax * f_ + s * x + up * h
        h = L * .47
        b.rod(P(-h * .95, 0, 0), P(-h * .72, 0, 0), 3.6, 3.3, 3.8, 3.5, s, 1.8, cap=.5).rod(P(-h * .7, 0, 0), P(h * .7, 0, 0), 2.9, 2.6, 2.9, 2.6, s, 2).rod(P(h * .72, 0, 0), P(h * .97, 0, 0), 3.9, 3.6, 4.0, 3.6, s, 1.8, cap=.5)
        b.rod(P(-h * .7, 0, 3.6), P(h * .7, 0, 3.6), 2.6, 1.9, 2.4, 1.9, s, 1.8)
        for q in (-1, 1):
            # a buttress from the body up to the wing, and the wing itself, wide enough to carry a road of snow
            b.curve([P(0, q * 2.4, 1.4), P(-.4, q * 6.0, 3.4), P(-1.2, q * 10.6, 5.0)], [2.3, 1.6, 2.2], [1.6, 1.1, 1.0], ax, 1.6, 5)
            b.curve([P(.6, q * 1.0, 5.1), P(0, q * 6.0, 5.4), P(-1.0, q * 12.2 * rnd.uniform(.97, 1.04), 5.8)], [6.6, 4.6, 3.6], [1.0, .75, 1.1], ax, 1.4, 6)
            t = (7.6 + 4.4 * smooth(660, 800, zc) * smooth(965, 850, zc)) * rnd.uniform(.86, 1.12)
            if i in (6, 13) and q > 0 or i == 10 and q < 0:
                t *= .45  # broken off long ago
            blade = [P(.2, q * 11.0, 5.4), P(-1.6, q * 11.9, 6.2 + t * .5), P(-6.6, q * 12.9, 6.2 + t)]
            clear(blade, .9) and b.curve(blade, [3.2, 2.3, .5], [1.5, .9, .35], ax, 1.4, 8)
            b.curve([P(1.5, q * 5.6, 5.2), P(h * .8, q * 7.6, 5.1), P(h * 1.15, q * 8.4, 4.6)], [2.2, 1.7, 1.0], [.9, .8, .5], s, 1.2, 4)
            b.curve([P(-1.5, q * 4.6, 5.2), P(-h * .8, q * 5.6, 5.3), P(-h * 1.12, q * 6.0, 5.1)], [2.0, 1.5, .9], [.9, .7, .5], s, 1.2, 4)
        B.append(b)
        if 4 <= i < 16:
            k = i - 4
            W = float(PchipInterpolator([716, 750, 800, 850, 903], [22.5, 26, 28, 28, 25])(zc))
            for q in (-1, 1):
                rr = np.random.default_rng(300 + k * 2 + (q > 0))
                R = Bone(f"rib_{k:02d}{'l' if q < 0 else 'r'}", cell=.30, g=.95, tris=780, group="Ribs", far=.22)
                H = y - base(zc)
                back = 7 + 4 * rr.uniform(-.3, .5)
                a = P(-.6, q * 11.0, 4.4)
                pts = [P(-.8, q * 4.4, .6), a, X(zc - back * .15, q * W * .93, H * .80 + 1.0), X(zc - back * .45, q * (W + .6) * rr.uniform(.985, 1.02), H * .47), X(zc - back, q * (W - 1.4), .6), X(zc - back * 1.35, q * (W - 4.5), -4.5)]
                if H < 14:
                    pts = [pts[0], a, X(zc - back * .4, q * W * .96, H * .62), X(zc - back, q * (W - .6), .4), X(zc - back * 1.3, q * (W - 3), -4.5)]
                n_ = len(pts)
                w = np.interp(np.linspace(0, 1, n_), [0, .2, .5, .8, 1], [1.5, 2.0, 1.75, 1.5, 1.3]) * rr.uniform(.92, 1.1)
                t = np.interp(np.linspace(0, 1, n_), [0, .2, .5, .8, 1], [1.2, 1.15, .85, .8, .9])
                cut = {(5, 1): .56, (8, -1): .60}.get((k, q))
                c_ = R.curve(pts, w, t, (0, .25, 1), .5, 18)
                if cut:
                    m = int(18 * cut)
                    R.S = R.S[:m]
                    e, d = c_[m], unit(c_[m] - c_[m - 1])
                    R.rod(e - d * 1.4 + [0, 0, 1.2], e + d * 2.0 + [0, 0, 1.9], .55, .5, .1, .1, (0, 0, 1), .5)
                    R.rod(e + d * .8 + [0, 0, -1.6], e + d * 3 + [0, 0, -2.4], 1.4, 1.6, 1.9, 1.9, (0, 0, 1), .3, op=-1)
                    piece = Bone(f"shard_{k:02d}", cell=.28, g=.9, tris=500, group="Ribs", far=.2)
                    piece.curve([X(zc - 12, 38 * q if q > 0 else -31.5, -1), X(zc - 4, (41 if q > 0 else -30.5) * abs(q), 1.0), X(zc + 6, (40 if q > 0 else -30.5), .7), X(zc + 13, (36 if q > 0 else -32), -1.6)], [1.3, 1.6, 1.6, 1.2], [.7, .8, .8, .8], (0, .3, 1), .5, 8)
                    B.append(piece)
                B.append(R)
    # ---- shoulders
    for q in (-1, 1):
        b = Bone(f"shoulder_{'l' if q < 0 else 'r'}", cell=.34, g=1.15, tris=1350, group="Hips")
        P = lambda z, u, up: X(z, q * u, up)
        for z, u, up, w in ((893, 28.5, 22.5, 4.2), (900, 30.2, 17.5, 4.4), (906, 31, 24.0, 3.0)):
            b.curve([P(944, 28, 6.5), P(926, 29.8, 12 + (up - 18) * .3), P(z, u, up + 1)], [2.4, 2.4, w], [1.7, .9, .7], (0, 1, .35), 1.4, 6)
        b.curve([P(944, 28.6, 7), P(926, 31.6, 13.5), P(900, 32.2, 21.5)], [1.0, .8, .6], [1.6, 1.5, .9], (0, 1, .35), .8, 6)
        b.rod(P(944, 28, 7), P(954, 27.5, 3.5), 3.4, 3.0, 3.6, 3.3, (0, 1, 0), 1.4)
        b.rod(P(957.5, 28.5, 2.4), P(960, 29, 1.6), 2.4, 2.2, 2.6, 2.4, (0, 1, 0), .5, op=-1)
        b.curve([P(950, 27, 4), P(962, 24.5, 1.5), P(972, 21, -3)], [2.0, 1.6, 1.6], [1.4, 1.1, 1.2], (0, 1, 0), 1.2, 5)
        B.append(b)

    def long_bone(name, pts, r0, r1, knob=1.45, n=14, tris=900, g=1.0, group="Wings", flat=.86, cell=.32):
        """A long bone with thick, two-headed ends."""
        b = Bone(name, cell=cell, g=g, tris=tris, group=group, far=.2)
        pts = np.asarray(pts, float)
        m = len(pts)
        t = np.linspace(0, 1, m)
        w = r0 + (r1 - r0) * t
        c = b.curve(pts, w, w * flat, (0, 1, 0), .5, n)
        for e, d, r in ((c[0], unit(c[0] - c[1]), r0), (c[-1], unit(c[-1] - c[-2]), r1)):
            s = unit(np.cross(d, (0, 1.0, .2)))
            for q in (-1, 1):
                b.rod(e - d * r * 1.8 + s * q * r * .2, e + s * q * r * .55, r * .8, r * .8, r * knob * .78, r * knob * .82, s, r * .9)
            b.rod(e + d * r * 1.15 - s * 0, e + d * r * 2.4, r * .28, r * 1.6, r * .5, r * 1.6, s, r * .4, op=-1)
        return b
    # ---- the right wing, laid over the tail: four fingers arch over the run
    W0, W1, W2, W3 = X(952, 31, 8), X(858, 68, 27), X(672, 54, 37), None
    B.append(long_bone("wing_r_arm", [W0, X(905, 52, 24), W1], 3.9, 3.2, tris=1100))
    B.append(long_bone("wing_r_fore1", [W1 + [0, 1, -4], X(770, 66, 37), W2 + [0, 0, 4]], 3.0, 2.6, tris=1100))
    B.append(long_bone("wing_r_fore2", [W1 + [4.5, -1.5, -5], X(775, 72.5, 33), W2 + [4, -2, 5]], 1.5, 1.3, tris=700))
    for i, p in enumerate(FINGERS):
        p = finger(i)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s /= s[-1]
        cut = (0, .40, .73, 1)
        rad = (2.9, 2.25, 1.75, .8)
        for j in range(3):
            q = np.linspace(cut[j] + (.006 if j else .012), cut[j + 1] - .006, 5)
            seg = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1)
            B.append(long_bone(f"finger_r{i}{j}", seg, rad[j], rad[j + 1] * (1.0 if j < 2 else .8), 1.5 if j < 2 else 1.25, 12, 620, .85))
    # its claw
    b = Bone("wing_r_claw", cell=.26, g=.8, tris=500, group="Wings")
    b.curve([W2 + [0, 1, 0], W2 + [-4, 7, 6], W2 + [-13, 8, 12], W2 + [-19, 2, 16]], [2.0, 1.5, 1.0, .12], None, (0, 1, 0), .5, 12)
    B.append(b)
    # ---- the left wing: folded out over the left bank
    V0, V1, V2 = X(952, -31, 8), G(902, -84, 10), G(748, -88, 24)
    B.append(long_bone("wing_l_arm", [V0, X(930, -58, 15), V1], 3.2, 2.6, tris=1000))
    B.append(long_bone("wing_l_fore1", [V1 + [0, 1, -4], G(826, -91, 22), V2 + [0, 0, 4]], 2.4, 2.1, tris=1000))
    B.append(long_bone("wing_l_fore2", [V1 + [-4, -1.5, -5], G(828, -96, 17), V2 + [-4, -2, 5]], 1.4, 1.2, tris=700))
    for i, p in enumerate(LEFT):
        p = left(i)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s /= s[-1]
        n = 3 if s.size and i < 2 else 2
        cut, rad = np.linspace(0, 1, n + 1), np.linspace(2.0, .7, n + 1)
        for j in range(n):
            q = np.linspace(cut[j] + .008, cut[j + 1] - .008, 5)
            B.append(long_bone(f"finger_l{i}{j}", np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1), rad[j], rad[j + 1], 1.45, 12, 560, .85))
    b = Bone("wing_l_claw", cell=.26, g=.8, tris=500, group="Wings")
    b.curve([V2 + [0, 1, 0], V2 + [5, 7, 4], V2 + [14, 9, 8], V2 + [21, 3, 10]], [2.0, 1.5, 1.0, .12], None, (0, 1, 0), .5, 12)
    B.append(b)
    # ---- legs, drawn up on the banks
    B.append(long_bone("leg_r_thigh", [X(690, 30, 4), G(655, 45, 14), G(622, 62, 15)], 3.6, 3.2, tris=1000, group="Hips"))
    B.append(long_bone("leg_r_shin", [G(623, 65, 14), G(662, 76, 9), G(700, 80, 0)], 2.6, 2.0, tris=800, group="Hips"))
    B.append(long_bone("arm_r_upper", [X(958, 31, 2), G(985, 52, 8), G(1008, 63, 9)], 2.9, 2.4, tris=900, group="Hips"))
    B.append(long_bone("arm_r_lower", [G(1009, 66, 8), G(1040, 60, 6), G(1066, 52, 1)], 2.2, 1.7, tris=800, group="Hips"))
    for i, (u, z) in enumerate(((44, 1080), (49, 1085), (54, 1086), (59, 1082))):
        b = Bone(f"claw_r{i}", cell=.22, g=.7, tris=420, group="Hips")
        b.curve([G(1066, 50 + i * 1.6, 0), G((1066 + z) / 2 + 2, (50 + i * 1.6 + u) / 2, 4.6), G(z + 3, u, 3.2), G(z + 11, u - 1.5, -2)], [1.2, 1.1, 1.0, .15], None, (0, 1, 0), .5, 12)
        B.append(b)
    # ---- the neck: riders drop from one back to the next
    NECK = [(1000, .0), (1018, .0), (1036, .0), (1054, .0), (1072, .0), (1090.5, .0), (1109, 0), (1127, 0), (1144.5, 0), (1162, 0), (1179.5, 0), (1197, 0), (1214.5, 0), (1232, -.6)]
    nk = next(r for r in SR.roads if r["id"] == "neck")
    for i, (zc, dy) in enumerate(NECK):
        rnd = np.random.default_rng(400 + i)
        u = float(nk["u"](np.clip(zc, 1078, 1240)))
        fn = lambda q: np.array([centre(q) + float(nk["u"](np.clip(q, 1078, 1240))), base(q), q])
        M = twist(frame_at(fn, zc, 5), rnd, .012)
        ax, s, up = M
        zs = np.linspace(zc - 7, zc + 7, 5)
        top = np.mean([ground(centre(z_) + u, z_) for z_ in zs])
        c = np.array([centre(zc) + u, top + dy, zc])
        P = lambda f_, x, h: c + ax * f_ + s * x + up * h
        b = Bone(f"neck_{i:02d}", cell=.32, g=1.0, tris=1700 if 5 <= i else 1300, group="Neck", far=.22)
        h = 8.3
        b.rod(P(-h, 0, -4.3), P(-h * .8, 0, -4.3), 8.4, 4.1, 8.2, 4.0, s, 1.4, cap=.4).rod(P(-h * .8, 0, -4.3), P(h * .8, 0, -4.3), 6.8, 3.9, 6.8, 3.9, s, 1.8).rod(P(h * .8, 0, -4.2), P(h * 1.02, 0, -4.2), 8.6, 4.2, 8.9, 4.3, s, 1.4, cap=.4)
        hi = 5 <= i < 13
        for q in (-1, 1):
            b.curve([P(h * .6, q * 5.6, -1.6), P(.5, q * 10.2, -1.2 if hi else -.8), P(-h * .8, q * 14.6, -2.3 if hi else -1.0)], [3.4, 2.8, 1.7], [1.9, 1.35, .9], ax, 1.6, 6)  # wings
            b.curve([P(h * .7, q * 8.4, -3.6), P(-h * .2, q * 12.0, -4.6), P(-h * 1.6, q * 15.4, -5.4)], [1.8, 1.4, .5], [1.6, 1.2, .5], up, 1.2, 6)  # neck ribs, swept back
            b.curve([P(h * .45, q * 7.6, -1.4), P(0, q * 9.4, .2), P(-h * .55, q * 10.2, 1.5 + .4 * rnd.random())], [2.9, 2.2, .8], [1.5, 1.0, .5], ax, 1.3, 5)
            b.curve([P(h * .7, q * 6.4, -1.0), P(h * 1.2, q * 7.0, -1.2)], [1.6, 1.0], [1.0, .7], s, 1.0, 3)
            # the blades on its back stand apart, as on the back and the tail: an avenue that grows lower towards the skull; two are broken off
            t = float(np.interp(i, [0, 3, 8, 13], [10.5, 9.0, 7.0, 4.6])) * rnd.uniform(.86, 1.14) * (.42 if (i, q) in ((4, -1), (9, 1)) else 1)
            tip = .9 if (i, q) in ((4, -1), (9, 1)) else .22
            blade = [P(h * .35, q * 9.6, -1.8), P(0, q * 11.2, t * .42), P(-h * .75, q * (12.6 + rnd.uniform(-.5, .5)), t * .80), P(-h * 1.25, q * (13.2 + rnd.uniform(-.7, .9)), t)]
            clear(blade, .8) and b.curve(blade, [3.3, 2.5, 1.7, .9 if tip > .5 else .3], [1.25, .85, .55, tip], ax, 1.5, 12)
        B.append(b)
    B += skull()
    B += things()
    import dragon_more  # the country between the teeth and the village
    B += dragon_more.more()
    return B


smooth = lambda a, b, x: float(np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)))
# fingers of the right wing from the wrist over the run to the left bank: (z, u, up over the middle), the last one over the snow there
FINGERS = [[(664, 50, 37), (628, 34, 41), (596, 6, 39), (574, -24, 29), (560, -46, 13), (553, -57, -3)],
           [(662, 52, 37), (608, 42, 43), (556, 14, 40), (524, -20, 30), (505, -45, 14), (497, -57, -3)],
           [(662, 54, 37), (590, 52, 41), (518, 26, 38), (474, -8, 30), (447, -40, 14), (438, -54, -3)],
           [(663, 56, 36), (580, 62, 36), (500, 50, 33), (446, 27, 27), (408, 2, 0), (408, 2, 0)]]
FINGERS[3] = [(663, 56, 36), (590, 63, 35), (520, 60, 32), (460, 55, 22), (418, 52, 8), (404, 52, -3)]
LEFT = [[(742, -88, 24), (690, -86, 26), (620, -78, 20), (556, -68, 8), (536, -64, -3)],
        [(742, -86, 24), (706, -76, 25), (674, -62, 20), (648, -49, 9), (640, -44, -3)],
        [(743, -84, 24), (728, -68, 23), (716, -48, 17), (708, -33, 7), (705, -29, -3)]]


def spline(q, n=60):
    p = np.array([X(z, u, up) for z, u, up in q[:-1]] + [G(*q[-1])])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return CubicSpline(s, p)(np.linspace(0, s[-1], n))


finger = lambda i: spline(FINGERS[i])
left = lambda i: spline(LEFT[i])


def skull():
    B = []
    # its own frame: along the ground's slope from the throat (0) to the snout (140)
    A, E = X(1262, 0), X(1400, 0)
    ax = unit(E - A)
    s = unit(np.cross((0, 1.0, 0), ax))
    up = np.array([0, 1.0, 0])
    Q = lambda f, x, h: np.array([centre(1262 + f) + x, base(1262 + f) + h, 1262 + f])
    b = Bone("skull", cell=.36, g=1.35, worn=.8, tris=9000, group="Skull", far=.22)
    b.curve([Q(20, 0, 29), Q(42, 0, 30), Q(66, 0, 26), Q(95, 0, 22.5), Q(122, 0, 21.8), Q(132, 0, 21.5)], [14, 16.5, 14.0, 10.0, 9.0, 8.0], [7.6, 7.6, 6.4, 4.8, 4.6, 4.2], s, 3, 16)  # roof
    b.curve([Q(16, 0, 25), Q(10, 0, 33), Q(2, 0, 39.5), Q(-7, 0, 43)], [9.0, 6.5, 3.4, .5], [4.6, 3.2, 1.9, .5], s, 2.5, 9)  # crest at the back of the head
    for q in (-1, 1):
        b.curve([Q(20, q * 9, 32), Q(10, q * 14, 35.5), Q(-1, q * 17.5, 37.5)], [3.2, 2.0, .4], [2.8, 1.6, .4], s, 2, 7)
        b.curve([Q(12, q * 5, 23), Q(12, q * 12, 23.5), Q(18, q * 19, 21)], [2.6, 2.6, 2.8], [4.4, 3.8, 3.4], (0, 0, 1), 2, 6)  # wings of the braincase
    b.rod(Q(8, 0, 20.5), Q(16, 0, 21), 3.6, 2.6, 4.4, 3.2, s, 1.6)  # the joint the neck sat on
    b.curve([Q(14, 0, 24), Q(40, 0, 22), Q(80, 0, 19.6), Q(128, 0, 19.0)], [14, 15, 14, 9], [2.6, 2.2, 1.9, 1.7], s, 2.5, 12)  # palate
    for z in range(30, 126, 8):  # folds of the palate
        b.curve([Q(z - 3, -12, 18.3), Q(z, 0, 17.6), Q(z - 3, 12, 18.3)], [.6, .8, .6], [.8, .9, .8], (0, 0, 1), 1.0, 6)
    b.curve([Q(56, 0, 32), Q(84, 0, 27.6), Q(118, 0, 26.2), Q(134, 0, 24.6)], [2.2, 1.8, 1.9, 2.6], [1.8, 1.7, 1.5, 1.4], s, 2, 10)  # ridge of the nose
    for i, z in enumerate((70, 82, 94, 106, 117)):
        b.rod(Q(z, 0, 28.6 - i * .55), Q(z - 5, 0, 32.4 - i * 1.0), 1.1, 1.9, .3, .5, s, 1.0)
    for q in (-1, 1):
        # upper jaw
        b.curve([Q(48, q * 18.5, 19.5), Q(76, q * 17.6, 18.8), Q(104, q * 14.8, 18.0), Q(124, q * 11.4, 17.8), Q(134, q * 4.0, 18.4)], [2.7, 2.6, 2.5, 2.6, 2.9], [4.2, 4.2, 3.9, 3.8, 3.9], s, 2.2, 14)
        # cheek bone and the pillar the jaw hangs on
        b.curve([Q(66, q * 17.8, 20), Q(44, q * 21.6, 17.6), Q(26, q * 22, 17.0)], [1.7, 1.6, 2.0], [2.6, 2.3, 3.0], s, 1.8, 8)
        b.curve([Q(24, q * 17, 27), Q(24, q * 21, 18), Q(25, q * 21.4, 8), Q(27, q * 20.4, -3)], [2.4, 2.4, 2.0, 2.6], [4.6, 4.2, 3.2, 4.0], s, 1.8, 9)
        # brow
        b.curve([Q(30, q * 13, 34.5), Q(46, q * 17.6, 33.6), Q(60, q * 17.2, 31), Q(72, q * 13.5, 27.5)], [2.6, 3.2, 3.0, 1.8], [2.4, 2.7, 2.3, 1.7], s, 2, 9)
        b.rod(Q(47, q * 19.2, 33.6), Q(38, q * 24.5, 38.0), 1.7, 1.9, .3, .35, s, 1.0)
        b.rod(Q(36, q * 17.5, 34.6), Q(26, q * 22.0, 40.5), 1.6, 1.7, .3, .3, s, 1.0)
        b.curve([Q(24, q * 21, 19), Q(14, q * 26.5, 20.5), Q(1, q * 31, 24.5)], [2.0, 1.4, .25], [2.4, 1.5, .25], s, 1.0, 7)
        b.curve([Q(26, q * 20.5, 11), Q(16, q * 25, 11), Q(7, q * 28, 13.5)], [1.6, 1.1, .25], [1.9, 1.2, .25], s, 1.0, 6)
        # openings: eye, in front of it, behind it, nostril
        b.rod(Q(54, q * 26, 27.2), Q(55, q * 12.5, 25.6), 7.0, 5.2, 5.4, 4.6, (0, 0, 1), 1.2, op=-1)
        b.rod(Q(55, q * 13.5, 24.5), Q(58, q * 7.5, 14), 3.0, 3.4, 2.4, 3.0, (0, 0, 1), 1.2, op=-1)
        b.rod(Q(83, q * 22, 22.8), Q(84, q * 9.5, 22.4), 6.2, 2.3, 4.6, 1.9, unit(ax * 1 + np.array([0, .05, 0])), 1.0, op=-1)
        b.rod(Q(33, q * 26, 25.0), Q(32, q * 11, 26), 4.4, 3.2, 3.4, 2.6, (0, 0, 1), 1.0, op=-1)
        b.rod(Q(124, q * 13, 23.4), Q(120, q * 3, 22.8), 3.2, 1.8, 2.0, 1.4, unit(ax), .8, op=-1)
        # great horns
    b.rod(Q(1, 0, 27.5), Q(17, 0, 27), 3.4, 2.9, 2.4, 2.2, s, 1.2, op=-1)  # where the cord went in
    B.append(b)
    for q in (-1, 1):
        n = "l" if q < 0 else "r"
        h = Bone(f"horn_{n}", cell=.3, g=.8, worn=.5, tris=1500, group="Skull", far=.25)
        P = [Q(32, q * 12, 32), Q(16, q * 20, 43), Q(-12, q * 31, 51), Q(-46, q * 38, 51), Q(-74, q * 36, 46), Q(-92, q * 29, 45)]
        c = h.curve(P, [6.0, 5.1, 4.1, 3.0, 1.7, .15], [5.4, 4.6, 3.7, 2.7, 1.5, .15], (0, 1, 0), .5, 34)
        for i in range(2, 26):  # rings
            r = np.interp(i / 34, np.linspace(0, 1, 6), [6.0, 5.1, 4.1, 3.0, 1.7, .15])
            d = unit(c[i + 1] - c[i])
            h.rod(c[i] - d * .35, c[i] + d * .25, r * 1.10, r * 1.05, r * 1.02, r * .98, (0, 1, 0), .35, cap=.12)
        B.append(h)
        m = Bone(f"jaw_{n}", cell=.32, g=1.1, tris=1700, group="Skull", far=.22)
        gy = lambda f, u: ground(centre(1262 + f) + u, 1262 + f) - base(1262 + f)
        m.curve([Q(27, q * 19.6, gy(27, q * 19.6) + 3.5), Q(48, q * 19.0, gy(48, q * 19) + .4), Q(80, q * 17.8, gy(80, q * 17.8) - .3), Q(110, q * 15.8, gy(110, q * 15.8) - .6), Q(126, q * 13.6, gy(126, q * 13.6) - 1.5)], [1.7, 1.6, 1.6, 1.7, 1.6], [3.4, 2.6, 2.3, 2.3, 2.4], s, 1.2, 14)
        m.rod(Q(30, q * 19.4, gy(30, q * 19.4) + 2), Q(24, q * 20, 9), 1.3, 2.4, 1.0, 1.5, s, 1.2)
        B.append(m)
        g = np.random.default_rng(500 + q)
        # teeth, no two alike: above they hang, below they stand
        for j, f in enumerate(np.linspace(62, 128, 11)):
            u = float(np.interp(f, [48, 76, 104, 124, 133], [18.5, 17.6, 14.8, 10.4, 3.5]))
            L = (5.2 + 2.6 * math.sin(j * 1.9 + q) + (4.2 if j == 9 else 0) + (2.5 if j == 6 else 0)) * g.uniform(.9, 1.15)
            r = .62 + L * .115
            t = Bone(f"tooth_u{n}{j:02d}", cell=.15, g=.42, worn=.5, tris=150, group="Teeth", far=.4)
            o = Q(f, q * u, 15.8)
            t.curve([o + [0, 1.6, 0], o + [q * .25, -L * .45, .3], o + [q * -.1, -L, -1.0 - .1 * L]], [r, r * .8, .12], [r * 1.25, r, .12], s, .3, 7)
            if not (j == 4 and q > 0):
                B.append(t)
        for j, f in enumerate(np.linspace(58, 120, 9)):
            u = float(np.interp(f, [48, 80, 110, 126], [19.0, 17.8, 15.8, 13.6]))
            L = (4.0 + 1.6 * math.sin(j * 2.3 + q)) * g.uniform(.85, 1.2) + (2.2 if j == 8 else 0)
            r = .6 + L * .12
            t = Bone(f"tooth_d{n}{j:02d}", cell=.15, g=.42, worn=.5, tris=150, group="Teeth", far=.4)
            o = Q(f, q * u, gy(f, q * u) + .8)
            t.curve([o - [0, 1.5, 0], o + [q * .3, L * .5, 0], o + [q * -.2, L, -.8 - .1 * L]], [r, r * .8, .12], [r * 1.25, r, .12], s, .3, 7)
            if not (j == 3 and q < 0):
                B.append(t)
        for j, (f, u, L) in enumerate(((132.5, 5.4, 6.0), (134, 1.8, 4.2))):
            t = Bone(f"tooth_f{n}{j}", cell=.15, g=.42, worn=.5, tris=150, group="Teeth", far=.4)
            o = Q(f, q * u, 16.2)
            t.curve([o + [0, 1.6, 0], o + [0, -L * .45, .5], o + [0, -L * .78, -.6]], [.95, .75, .12], [1.1, .9, .12], s, .3, 7)
            B.append(t)
    return B


def head(b, o, f, k=1.0):
    """A dragon's head as the village carves it: o the place where the neck ends, f where it looks."""
    f = unit(f)
    s = unit(np.cross((0, 1.0, 0), f))
    u = np.cross(f, s)
    Q = lambda a, x, h: np.asarray(o, float) + (f * a + s * x + u * h) * k
    b.curve([Q(-1.4, 0, -.25), Q(-.2, 0, .1), Q(.9, 0, .15)], [.95 * k, 1.08 * k, .92 * k], [1.0 * k, .98 * k, .8 * k], s, .4 * k, 4)
    b.curve([Q(.6, 0, .15), Q(1.9, 0, .02), Q(3.1, 0, .06), Q(3.5, 0, .10)], [.86 * k, .60 * k, .56 * k, .40 * k], [.62 * k, .42 * k, .44 * k, .34 * k], s, .3 * k, 6)
    b.curve([Q(.0, 0, -.75), Q(1.4, 0, -1.15), Q(2.9, 0, -1.55)], [.62 * k, .46 * k, .30 * k], [.34 * k, .24 * k, .20 * k], s, .25 * k, 5)
    b.curve([Q(2.75, 0, -1.5), Q(3.05, 0, -1.25)], [.24 * k, .10 * k], [.2 * k, .1 * k], s, .15 * k, 2)
    for q in (-1, 1):
        b.curve([Q(1.55, q * .62, .42), Q(.7, q * .92, .80), Q(-.3, q * 1.0, .85)], [.20 * k, .27 * k, .16 * k], [.17 * k, .24 * k, .14 * k], s, .15 * k, 4)
        b.rod(Q(.75, q * 1.02, .42), Q(.75, q * .80, .40), .30 * k, .24 * k, .2 * k, .2 * k, f, .10 * k, op=-1)
        b.rod(Q(.75, q * .80, .40), Q(.75, q * .72, .40), .19 * k, .17 * k, .1 * k, .1 * k, f, .03 * k)
        b.rod(Q(3.2, q * .30, .38), Q(3.05, q * .36, .50), .2 * k, .17 * k, .12 * k, .1 * k, s, .1 * k)
        b.curve([Q(-.6, q * .62, .85), Q(-1.7, q * 1.05, 1.55), Q(-3.0, q * 1.25, 1.75), Q(-4.0, q * 1.05, 1.35), Q(-4.3, q * .85, .75)], [.34 * k, .30 * k, .22 * k, .14 * k, .05 * k], None, s, .15 * k, 9)
        b.curve([Q(-.7, q * .95, .0), Q(-1.5, q * 1.6, .25), Q(-2.4, q * 2.0, .65)], [.30 * k, .22 * k, .05 * k], [.12 * k, .10 * k, .04 * k], u, .1 * k, 4)
        b.curve([Q(-.6, q * .85, -.7), Q(-1.3, q * 1.35, -.9), Q(-2.0, q * 1.6, -.75)], [.24 * k, .17 * k, .04 * k], [.10 * k, .09 * k, .03 * k], u, .1 * k, 3)
        for j, a in enumerate((3.0, 2.5, 2.0, 1.5)):
            L = (.62, .40, .34, .28)[j]
            b.rod(Q(a, q * (.38 + .05 * j), -.22), Q(a - .1, q * (.36 + .05 * j), -.30 - L), .12 * k, .12 * k, .02 * k, .02 * k, s, .05 * k)
        for a, h in ((2.55, -1.32), (1.9, -1.12)):
            b.rod(Q(a, q * .26, h), Q(a - .05, q * .28, h + .42), .10 * k, .10 * k, .02 * k, .02 * k, s, .05 * k)
    return Q


def things():
    """What is not the dragon: the gate the village carved out of two of its tusks, the head they put on their gables, and the crystal its heart has become."""
    B = []
    zf = vc.FINISH
    for n, q in (("l", -1), ("r", 1)):
        b = Bone(f"gate_{n}", cell=.15, g=.24, worn=.35, tris=2300, group="Gate", far=.16)
        P = lambda u, up, dz=0.0: X(zf + dz, q * u, up)
        c = b.curve([P(20.0, -2.5, 1.5), P(20.9, 3.0, .8), P(20.2, 8.2, .3), P(16.9, 12.6, 0), P(12.4, 14.6, -.6), P(9.2, 13.8, -2.4)], [1.55, 1.45, 1.25, 1.05, .92, .86], None, (0, 0, 1), .3, 18)
        for i in range(2, 17):  # a comb of plates down its back
            t = unit(c[i + 1] - c[i - 1])
            o = np.array([q * 1.0, 0, 0])
            out = unit(np.cross(t, (0, 0, 1.0)) * -q)
            out = out if out @ (c[i] - X(zf, 0, 6)) > 0 else -out
            r = 1.45 - .035 * i
            b.rod(c[i] + out * r * .55, c[i] + out * (r + .75) - t * .55, .14, .55, .06, .10, (0, 0, 1), .15)
        for i in (1, 4, 7, 10):  # rings cut into it
            t = unit(c[i + 1] - c[i - 1])
            r = 1.62 - .05 * i
            b.rod(c[i] - t * .16, c[i] + t * .16, r, r, r, r, (0, 0, 1), .08, cap=.2)
        head(b, c[-1] + unit(c[-1] - c[-3]) * .4, (-q * .42, -.22, -.88), 1.45)
        B.append(b)
    for r in (r for r in vc.course()["rails"] if r["kind"] == "bone"):  # what riders slide on: long sinews turned to bone, carried by short struts
        p = np.array(r["points"], float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        n = max(1, int(round(s[-1] / 17)))
        rnd = np.random.default_rng(len(r["id"]))
        for i in range(n):
            q = np.linspace(s[-1] * i / n, s[-1] * (i + 1) / n, 6)
            c = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1) - [0, .36, 0]
            b = Bone(f"rail_{r['id']}_{i:02d}", cell=.13, g=.22, worn=.25, tris=300, group="Rail", far=.22)
            t_ = unit(c[-1] - c[0])
            if i == 0:
                c = np.concatenate([[c[0] - t_ * 3.4 - [0, 1.5, 0]], c])
            if i == n - 1:
                c = np.concatenate([c, [c[-1] + t_ * 3.4 - [0, 1.5, 0]]])
            w = np.interp(np.linspace(0, 1, len(c)), [0, .10, .5, .9, 1], [.50, .40, .34, .40, .50])
            b.curve(c, w, w * .95, unit(np.cross((0, 1.0, 0), t_)), .12, 9)
            for e in (.18, .68):
                z_ = s[-1] * (i + e) / n
                a_ = np.array([np.interp(z_, s, p[:, k]) for k in range(3)]) - [0, .5, 0]
                g_ = ground(a_[0], a_[2])
                if a_[1] - g_ > .2:
                    sd = unit(np.cross((0, 1.0, 0), t_)) * rnd.choice([-1, 1])
                    foot = np.array([a_[0], g_ - .7, a_[2]]) + sd * rnd.uniform(.3, .8) + t_ * rnd.uniform(-1.4, .4)
                    b.curve([a_, (a_ + foot) / 2 - sd * .12, foot], [.34, .20, .34], [.30, .17, .30], t_, .25, 4)
            B.append(b)
    b = Bone("loose_head", cell=.075, g=.06, worn=.2, tris=560, group="Loose", far=.2)
    b.curve([(0, -1.9, -2.6), (0, -.6, -2.2), (0, -.1, -1.0)], [.62, .72, .85], None, (1, 0, 0), .2, 6)
    head(b, (0, 0, 0), (0, -.10, 1), 1.0)
    B.append(b)
    b = Bone("loose_heart", cell=.25, g=.75, worn=.9, tris=640, group="Loose", far=.3)
    b.curve([(0, 1.9, 0), (-.5, -1.2, .3), (-1.3, -4.6, .4)], [3.9, 3.3, .7], [3.2, 2.9, .7], (1, 0, 0), .8, 6)
    b.curve([(1.6, 1.6, .4), (1.2, -1.0, .8), (-.4, -3.6, .7)], [2.7, 2.5, .8], [2.5, 2.3, .8], (1, 0, 0), .5, 5)
    b.curve([(-2.4, 3.2, -.3), (-3.3, 2.0, -.2)], [1.7, 1.3], None, (0, 0, 1), .5, 3)
    b.curve([(2.8, 3.0, .2), (3.6, 1.8, .3)], [1.6, 1.2], None, (0, 0, 1), .5, 3)
    b.curve([(.2, 3.4, 0), (.5, 6.2, 0), (-1.4, 7.7, -.3), (-3.3, 6.6, -.7), (-3.6, 5.2, -.8)], [1.5, 1.25, 1.1, .95, .7], None, (0, 0, 1), .4, 10)
    b.curve([(1.7, 3.4, .9), (2.3, 5.8, 1.0), (3.9, 6.9, 1.4)], [1.1, .95, .7], None, (0, 0, 1), .4, 5)
    b.curve([(-.9, 7.6, -.2), (-1.0, 9.0, -.2)], [.62, .45], None, (0, 0, 1), .3, 3)
    b.curve([(-2.1, 7.4, -.4), (-2.5, 8.6, -.5)], [.55, .40], None, (0, 0, 1), .3, 3)
    B.append(b)
    return B


def run(b):
    return b.make()


if __name__ == "__main__":
    from multiprocessing import Pool
    want = sys.argv[1:]
    L = [b for b in bones() if not want or any(w in b.name for w in want)]
    L.sort(key=lambda b: b.name != "skull")
    if not want:
        for f in OUT.glob("*.npz"):
            f.unlink()
    with Pool(4) as p:
        for r in p.imap_unordered(run, L):
            print(*r, flush=True)
