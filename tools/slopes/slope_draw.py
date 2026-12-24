"""Map from above and height profile of one slope draft, from its numbers and its test rides."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

from slopelib import OUT

ROUTE = ["#1f6feb", "#e0218a", "#0a9d58", "#8a4fff"]
INK, SOFT_INK = "#1d2433", "#5b6478"


def shaded(s):
    g = s.grid()
    Y = np.where(g["deck"] > -1e8, g["deck"], g["snow"])
    gz, gu = np.gradient(g["snow"])
    n = np.stack([-gu, np.ones_like(gu) * 1.0, -gz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    k = np.clip(n @ (np.array([.62, .62, .48]) / np.linalg.norm([.62, .62, .48])), 0, 1)
    im = np.stack([.42 + k * .56, .48 + k * .51, .62 + k * .38], -1)
    steep = np.clip((np.hypot(gu, gz) - 1.0) / .8, 0, 1)[..., None]
    im = im * (1 - steep * .55) + np.array([.36, .36, .42]) * steep * .55
    ice = np.clip(g["ice"], 0, 1)[..., None]
    im = im * (1 - ice * .8) + np.array([.25, .80, .90]) * ice * .8
    return Y, np.clip(im, 0, 1)


def draw(s, res, path):
    g = s.grid()
    _, im = shaded(s)
    X0, X1 = g["X"].min(), g["X"].max()
    keep = [float(s.centre(z)) + float(s.way(w)(z)) for w in s.WAYS for z in np.arange(30, s.FINISH, 10)]
    lo, hi = max(X0, min(keep) - 75), min(X1, max(keep) + 75)
    xx = np.arange(lo, hi)
    flat = np.full((len(xx), len(g["zz"]), 3), .93)
    for i in range(len(g["zz"])):  # out of the sheared grid onto true x
        j = np.round(xx - g["cx"][i] + 190).astype(int)
        ok = (j >= 0) & (j < 381)
        flat[ok, i] = im[i, j[ok]]
    half = (s.FINISH + 60 - 20) / 2
    H = (hi - lo) / half
    fig = plt.figure(figsize=(17, 17 * H * 2 + 5.4), facecolor="white")
    hs = [17 * H, 17 * H, 4.2]
    gs = fig.add_gridspec(3, 1, height_ratios=hs, hspace=.1, left=.035, right=.99, top=.985, bottom=.05)
    for part in range(2):
        ax = fig.add_subplot(gs[part])
        a, b = 20 + part * half, 20 + (part + 1) * half
        ax.imshow(flat, origin="lower", extent=[g["zz"][0], g["zz"][-1], lo, hi], aspect="equal", interpolation="bilinear")
        for c in s.CEILINGS:
            zz = np.linspace(c["z0"], c["z1"], 30)
            x = s.centre(zz) + c["u"](zz)
            ax.add_patch(Polygon(np.concatenate([np.stack([zz, x - c["w"]], 1), np.stack([zz, x + c["w"]], 1)[::-1]]), closed=True, fc="#2b3350", alpha=.28, ec="#2b3350", lw=1, hatch="//"))
        for d in s.DECKS:
            zz = np.linspace(d["z0"], d["z1"], 30)
            x = s.centre(zz) + d["u"](zz)
            ax.add_patch(Polygon(np.concatenate([np.stack([zz, x - d["w"]], 1), np.stack([zz, x + d["w"]], 1)[::-1]]), closed=True, fc="#b07a45", ec="#4a2a1b", lw=1, alpha=.85, zorder=4))
        for t in s.TOWERS:
            ax.add_patch(Circle((t[0], float(s.centre(t[0])) + t[1]), t[2], fc="#3b3b46", ec="none", zorder=4))
        zz = np.arange(28, s.FINISH + 1, 3.0)
        for w, col in zip(s.WAYS, ROUTE):
            x = s.centre(zz) + s.way(w)(zz)
            ax.plot(zz, x, color="white", lw=4.2, alpha=.7, zorder=5)
            ax.plot(zz, x, color=col, lw=2.2, zorder=6, label=w)
        for r in s.rails():
            p = np.array(r["points"])
            ax.plot(p[:, 2], p[:, 0], color="#ff8a00", lw=3, zorder=7, solid_capstyle="round")
        for st in {id(q[2]): q[2] for q in s.lips()}.values():
            u = np.linspace(st["a"] + 1, st["b"] - 1, 20)
            z = s.lip(st, u)
            off = s._channel(st["road"])["u"](z) if "road" in st else 0
            ax.plot(z, s.centre(z) + u + off, color="#d1002c", lw=2.6, zorder=7)
        for w, col in zip(s.WAYS, ROUTE):
            for e in res["logs"][w, "quick"][1]:
                if e[0] == 1 and e[5] >= 1.5:
                    ax.annotate("", (e[3], e[4]), (e[1], e[2]), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.3, ls=(0, (3, 2)), connectionstyle="arc3,rad=.18"), zorder=8)
                    if e[5] >= 2.2:
                        ax.text((e[1] + e[3]) / 2, (e[2] + e[4]) / 2 + 9, f"{e[5]:.1f} s", fontsize=9, color="white", ha="center", zorder=9, bbox=dict(boxstyle="round,pad=.15", fc=col, ec="none"))
        for q in s.course()["gates"]:
            x, _, z = q["position"]
            ax.plot([z, z], [x - 13, x + 13], color="#111", lw=2.6, zorder=8)
        for z, u, _ in s.BELLS:
            ax.plot(z, float(s.centre(z)) + u, "*", ms=12, mfc="#ffd21a", mec="#6b4b00", zorder=9)
        for f in s.FORKS:
            ax.axvline(f["z"], color=INK, lw=.8, ls=":", zorder=3)
        for k, (n, z0, z1) in enumerate(s.SECTIONS):
            m = min(max((max(z0, a) + min(z1, b)) / 2, a), b)
            if min(z1, b) - max(z0, a) > 40:
                ax.text(m, hi - 7, n, fontsize=11.5, color=INK, ha="center", va="top", weight="bold", zorder=9, bbox=dict(boxstyle="round,pad=.25", fc="white", ec="none", alpha=.85))
            if a < z0 < b:
                ax.axvline(z0, color="white", lw=1, alpha=.7, zorder=3)
        ax.set_xlim(a, b)
        ax.set_ylim(lo, hi)
        ax.tick_params(labelsize=8, colors=SOFT_INK)
        if part == 0:
            from matplotlib.lines import Line2D as L
            hd = [L([], [], color=c, lw=3, label="route: " + w) for w, c in zip(s.WAYS, ROUTE)] + [
                L([], [], color="#ff8a00", lw=3, label="rail"), L([], [], color="#d1002c", lw=3, label="jump lip"), L([], [], color="#111", lw=3, label="race gate"),
                L([], [], color="#b07a45", lw=6, label="bridge, trunk, pipe"), L([], [], color="#7b839c", lw=6, label="under a roof"),
                L([], [], marker="*", color="none", mfc="#ffd21a", mec="#6b4b00", ms=12, label="cowbell"), L([], [], color=SOFT_INK, ls="--", lw=1.3, label="flight of the test rider")]
            ax.legend(handles=hd, loc="lower left", ncol=6, fontsize=9, framealpha=.9)
    ax = fig.add_subplot(gs[2])
    zz = np.arange(28.0, s.FINISH + 1)
    for w, col in zip(s.WAYS, ROUTE):
        x = s.centre(zz) + s.way(w)(zz)
        ax.plot(zz, s.surface(x, zz, w), color=col, lw=1.8, label=w)
        log = res["logs"][w, "quick"][0]
        fly = np.where(log[:, 5] == 1, log[:, 2], np.nan)
        ax.plot(log[:, 3], fly, color=col, lw=1, ls=":")
    lo_y = float(s.base(s.FINISH))
    for n, z0, z1 in s.SECTIONS:
        ax.axvline(z0, color="#d5d9e2", lw=1, zorder=0)
    ax.set_xlim(20, s.FINISH + 40)
    ax.set_ylim(lo_y - 25, 25)
    ax.set_ylabel("height, m", color=SOFT_INK)
    ax.set_xlabel("metres down the mountain (dotted: in the air). Heights drawn larger than lengths", color=SOFT_INK)
    ax.tick_params(labelsize=8, colors=SOFT_INK)
    for k in ("top", "right"):
        ax.spines[k].set_visible(False)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main(s, res):
    OUT.mkdir(parents=True, exist_ok=True)
    draw(s, res, OUT / f"{s.id}_map.png")
