"""Draws the pictures of TRACK_RULES.md from the numbers in it, to scale: python tools/track_rules_draw.py  ->  docs/track_rules/*.png"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "docs/track_rules"; OUT.mkdir(parents=True, exist_ok=True)
INK, SOFT, SNOW, ROCK, FAST, SAFE, TRICK, BOX = "#17324d", "#6d8296", "#dcebf7", "#8b98a5", "#e4572e", "#2a7de1", "#7b3fb5", "#f0a202"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.edgecolor": INK})

def sheet(w, h, title, equal=True):
    f, a = plt.subplots(figsize=(w, h), dpi=110); a.set_title(title, loc="left", fontsize=15, fontweight="bold", pad=12); a.axis("off")
    if equal: a.set_aspect("equal")
    return f, a
def save(f, name): f.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white", pad_inches=.25); plt.close(f)
def arrow(a, p, q, c=INK, w=1.6, both=False): a.add_patch(FancyArrowPatch(p, q, arrowstyle="<->" if both else "->", mutation_scale=14, color=c, lw=w, shrinkA=0, shrinkB=0, zorder=6))
def note(a, x, y, s, c=INK, ha="left", va="center", size=11, bold=False): a.text(x, y, s, color=c, ha=ha, va=va, fontsize=size, fontweight="bold" if bold else "normal", zorder=8, linespacing=1.35)

def wall():
    """floor 10 m, round foot of 14 m radius up to 58 degrees, 12 m more up to 86 degrees, then the crown leaning in"""
    st = .1; ang = np.concatenate([np.linspace(0, 58, int(14 * np.radians(58) / st)), np.linspace(58, 86, int(12 / st))]); r = np.radians(ang)
    x, y = 10 + np.cumsum(np.cos(r)) * st, np.cumsum(np.sin(r)) * st
    k = np.radians(np.linspace(86, 150, 75)); return x, y, x[-1] + np.cumsum(np.cos(k)) * st, y[-1] + np.cumsum(np.sin(k)) * st

def bank():
    x, y, cx, cy = wall(); top = y[-1]; f, a = sheet(12, 8.2, "Steilwandkurve im Querschnitt (Art „Normal“)")
    rock = np.max(x) + 6; a.fill(np.concatenate([[-9, -5, 0], x, cx, [rock, rock, -9]]), np.concatenate([[3.2, 1, 0], y, cy, [cy[-1], -3, -3]]), color=SNOW, zorder=1)
    a.plot(np.concatenate([[-9, -5, 0], x]), np.concatenate([[3.2, 1, 0], y]), color=INK, lw=3, zorder=4); a.plot(cx, cy, color=ROCK, lw=5, zorder=4)
    for lo, hi, c in ((0, 1 / 3, SAFE), (1 / 3, 2 / 3, TRICK), (2 / 3, 1, FAST)):
        m = (y >= lo * top) & (y <= hi * top); a.plot(x[m] - .45, y[m] + .05, color=c, lw=7, alpha=.85, solid_capstyle="butt", zorder=5)
    n = x[-1]; note(a, n + 7.2, top / 6, "Unteres Drittel: nichts.\nMan kommt sicher herum.", SAFE); note(a, n + 7.2, top / 2, "Mitte: Pfeile, saubere Linie,\netwas mehr Tempo.", TRICK); note(a, n + 7.2, top * 5 / 6, "Oberes Drittel: Boost-Lichter in einer Reihe,\n2 bis 3 Kisten am höchsten Punkt.", FAST, bold=True)
    note(a, n + 7.2, top + 3.2, "Krone: Welle, Eislippe, Fels oder Dach.\nNeigt sich nach innen.", SOFT)
    for t in (.78, .93): i = np.argmin(abs(y - t * top)); a.add_patch(plt.Rectangle((x[i] - 3.1, y[i] - .7), 1.4, 1.4, color=BOX, ec=INK, lw=1.2, zorder=6))
    arrow(a, (0, -1.3), (10, -1.3), both=True); note(a, 5, -2.1, "flacher Boden 8 bis 12 m", ha="center"); i = np.argmin(abs(y - 6.6)); note(a, x[i] - 1.6, 6.9, "58°", ha="right"); arrow(a, (x[i] - 1.4, 6.8), (x[i] - .1, 6.6)); note(a, 13.2, 3.9, "runder Fuß,\nRadius etwa 14 m", ha="right"); arrow(a, (13.4, 3.4), (15.2, 1.2))
    note(a, x[-1] - 5.2, top + .9, "höchstens 86°", ha="right"); arrow(a, (x[-1] - 5, top + .8), (x[-1] - .3, top - .2)); arrow(a, (-6.5, 0), (-6.5, top), both=True); note(a, -7, top / 2, "Fahrwand\n15 bis 18 m", ha="right"); a.plot([-6.9, x[-1]], [top, top], color=SOFT, lw=.8, ls=(0, (4, 5)), zorder=2); a.plot([-6.9, 0], [0, 0], color=SOFT, lw=.8, ls=(0, (4, 5)), zorder=2)
    a.set_xlim(-13, n + 26); a.set_ylim(-3.2, cy[-1] + 1.5); save(f, "steilwand_querschnitt")

def turns():
    f, a = sheet(12, 5.6, "Drei Arten Steilwandkurven von oben, gleicher Maßstab"); x0 = 0
    for name, R, h, deg in (("Einstieg", 55, "11 bis 13 m hoch", 70), ("Normal", 40, "15 bis 18 m hoch", 80), ("Groß", 30, "18 bis 23 m hoch", 86)):
        t = np.linspace(0, np.pi, 120); L = 60
        def lane(r): return np.concatenate([[x0 + 80 - r] * 2, x0 + 80 - r * np.cos(t), [x0 + 80 + r] * 2]), np.concatenate([[-L, 0], r * np.sin(t), [0, -L]])
        X, Y = lane(R); a.plot(X, Y, color=SNOW, lw=30, solid_capstyle="butt", zorder=1); a.plot(*lane(R + 8), color=ROCK, lw=1, zorder=2)
        a.plot(x0 + 80 - (R + 7) * np.cos(t), (R + 7) * np.sin(t), color=INK, lw=6, zorder=3); a.plot(*lane(R), color=SAFE, lw=1.6, ls="--", zorder=4); u = np.linspace(.12, .88, 80) * np.pi; a.plot(x0 + 80 - (R + 4.2) * np.cos(u), (R + 4.2) * np.sin(u), color=FAST, lw=2.4, zorder=5)
        arrow(a, (x0 + 80, 0), (x0 + 80 + R * np.cos(np.pi / 4), R * np.sin(np.pi / 4))); note(a, x0 + 80, -5, f"Radius\n{R} m", ha="center", va="top"); note(a, x0 + 80, -76, name, ha="center", size=13, bold=True); note(a, x0 + 80, -92, f"{h}, bis {deg}°", ha="center"); x0 += 165
    note(a, 12, 76, "orange: die hohe Linie mit Boost, am Ende 0,5 bis 1,5 s schneller", FAST); note(a, 12, 90, "blau: die tiefe Linie, sicher für alle", SAFE); a.set_xlim(5, 495); a.set_ylim(-100, 98); save(f, "steilwand_radien")

def narrow():
    f, a = sheet(12, 5.4, "Engstelle von oben: Trichter, Enge, Weite, Umweg"); z = np.array([-70, -50, 0, 40, 52, 110]); w = np.array([18, 18, 4.5, 4.5, 17, 20]); zz = np.linspace(-70, 110, 400); ww = np.interp(zz, z, w); k = np.ones(15) / 15; ww = np.convolve(np.pad(ww, 7, mode="edge"), k, "valid")
    a.fill_between(zz, -ww, ww, color=SNOW, zorder=1); a.plot(zz, -ww, color=INK, lw=2.6)
    b = np.linspace(-46, 92, 200); mid = 17 + 21 * np.sin(np.pi * (b + 46) / 138); a.fill_between(b, mid - 5.5, mid + 5.5, color=SNOW, zorder=2); wall_at = np.interp(b, zz, ww); hole = np.interp(zz, b, mid, left=1e3, right=1e3); a.plot(zz, np.where(abs(ww - hole) < 5.5, np.nan, ww), color=INK, lw=2.6, zorder=3)
    for e in (mid + 5.5, mid - 5.5): a.plot(b, np.where(e > wall_at, e, np.nan), color=INK, lw=2.6, zorder=3)
    a.plot(b[5:-5], mid[5:-5], color=SAFE, lw=2, ls="--", zorder=4); note(a, 22, 47.5, "Umweg außen herum: sicher, etwas langsamer", SAFE, ha="center"); arrow(a, (-66, 0), (104, 0), FAST, 2.2); note(a, 58, -5, "schneller und riskanter", FAST)
    for q in (12, 20, 28): a.add_patch(plt.Rectangle((q - 1.4, 1), 2.8, 2.8, color=BOX, ec=INK, lw=1, zorder=6))
    for p, q, s in ((-50, 0, "Trichter\n40 bis 60 m"), (0, 40, "Enge 20 bis 60 m lang"), (40, 90, "geht sofort weit auf")): arrow(a, (p, -25), (q, -25), both=True); note(a, (p + q) / 2, -29, s, ha="center", va="top")
    arrow(a, (34, -4.4), (34, 4.4), both=True); note(a, 20, -10, "6 bis 12 m breit", ha="center", bold=True); note(a, -70, -42, "Die Öffnung sieht man mindestens 3 s vorher. Die Wände tragen. Kein Tor, kein Rücksetzpunkt, kein Hindernis darin.", SOFT); a.set_xlim(-72, 112); a.set_ylim(-46, 52); save(f, "engstelle")

def steps():
    f, a = sheet(12, 6, "Neigung in Stufen, von der Seite (Maßstab echt)")
    def run(parts):
        x, y, d = [0.], [0.], []
        for L, g in parts: d += [g] * int(L)
        d = np.convolve(np.pad(np.array(d, float), 12, mode="edge"), np.ones(25) / 25, "valid")
        for g in d: x.append(x[-1] + np.cos(np.radians(g))); y.append(y[-1] - np.sin(np.radians(g)))
        return np.array(x), np.array(y)
    good = [(100, 12), (60, 34), (130, 11), (50, 37), (85, 14), (75, 31)]; x, y = run(good); a.fill_between(x, y, y.min() - 14, color=SNOW, zorder=1); a.plot(x, y, color=INK, lw=3)
    s = 0
    for i, (L, g) in enumerate(good):
        m = np.searchsorted(np.arange(len(x)), s + L / 2); up = 13 if g < 20 else 10; note(a, x[m] + (4 if g > 20 else 0), y[m] + up, f"{L} m\n{g}°", FAST if g > 20 else SAFE, ha="left" if g > 20 else "center", bold=True); s += L
    a.plot([0, x[-1]], [0, y[-1]], color=ROCK, lw=1.6, ls="--"); note(a, 12, -118, "gestrichelt: gleichmäßig 21°,\ngleiches Gefälle, aber langweilig", SOFT) ; note(a, 300, -10, "Flach 80 bis 150 m mit 10 bis 14°, dann steil 40 bis 80 m\nmit 30 bis 38°. Runde Kuppen, dahinter sieht man Luft.", INK)
    a.set_xlim(-8, x[-1] + 12); a.set_ylim(y.min() - 14, 26); save(f, "neigung_stufen")

def ways():
    f, a = sheet(12, 4.8, "Wege: drei Charaktere, ein Ziel"); z = np.linspace(0, 260, 300); s = np.clip((z - 45) / 60, 0, 1) * np.clip((225 - z) / 55, 0, 1); s = s * s * (3 - 2 * s)
    for off, c, name, why in ((30, SAFE, "sicher", "breit, runde Kurven"), (0, FAST, "schnell", "eng oder hohe Steilwand, Boost"), (-30, TRICK, "trickreich", "Kanten und Schienenketten, Kisten")):
        y = off * s + 3 * np.sin(z / 18) * s; a.plot(z, y, color=SNOW, lw=26, solid_capstyle="round", zorder=1); a.plot(z, y, color=c, lw=2.6, zorder=3); note(a, 135, off + (9.5 if off > -1 else -11), f"{name}: {why}", c, ha="center", bold=True)
    for q in (4, 256): a.plot([q, q], [-9, 9], color=INK, lw=4, zorder=5)
    note(a, 4, -14, "Tor", ha="center"); note(a, 256, -14, "Tor", ha="center"); arrow(a, (10, -21), (55, -21), both=True); note(a, 32, -27, "Abzweig 2,5 s\nvorher zu sehen", ha="center", va="top"); note(a, 262, 36, "höchstens etwa 4,5 s\nUnterschied", SOFT, ha="right"); a.set_xlim(-6, 266); a.set_ylim(-42, 45); save(f, "wege")

def jump():
    f, a = sheet(12, 5.2, "Sprung: die Landung fällt ab wie die Flugbahn"); g = 9.8; v = 22; al = np.radians(-4); t = np.linspace(0, 1.3, 80); X, Y = v * np.cos(al) * t, v * np.sin(al) * t - g * t * t / 2
    lx = np.linspace(-34, 0, 40); ly = -lx * np.tan(np.radians(9)); under = Y - 2 * (1 - (X / X[-1]) ** 3); steep = (under[-1] - under[-2]) / (X[-1] - X[-2]) * .9
    L = np.linspace(X[-1], X[-1] + 30, 60); far = np.linspace(X[-1] + 30, 84, 40); ground = under[-1] + (L - X[-1]) * steep; w = np.linspace(0, 1, 40); fy = ground[-1] - steep * (far[1] - far[0]) + np.cumsum((steep * (1 - np.minimum(w * 2, 1)) - .23 * np.minimum(w * 2, 1)) * (far[1] - far[0]))
    gx = np.concatenate([lx, X, L, far]); gy = np.concatenate([ly, under, ground, fy]); a.fill_between(gx, gy, gy.min() - 4, color=SNOW, zorder=1); a.plot(gx, gy, color=INK, lw=3); a.plot(X, Y, color=FAST, lw=2.4, ls="--", zorder=5)
    arrow(a, (X[-2], Y[-2]), (X[-1], Y[-1]), FAST, 2.4); note(a, 10, 2.4, "meist unter 1,3 s in der Luft", FAST); note(a, -33, 9.5, "Kante, die man\nerkennt"); note(a, 36, -9, "Landehang fast parallel zum Flug: weich", SAFE, bold=True); note(a, 52, -17, "25 m frei von Hartem,\nauch daneben"); note(a, -33, -19, "Aufprall höchstens 17 m/s,\nmit Boost 28 m/s"); a.set_xlim(-36, 86); a.set_ylim(gy.min() - 4, 14); save(f, "sprung")

def outline():
    f, axs = plt.subplots(2, 1, figsize=(12, 6.4), dpi=110, gridspec_kw={"height_ratios": [1, 2.1]})
    def path(turns, L=5000):
        s = np.arange(0, L, 10.); h = np.zeros_like(s)
        for z, w, d in turns: h += np.radians(d) * .5 * (1 + np.tanh((s - z) / w))
        return np.cumsum(np.cos(h)) * 10, np.cumsum(np.sin(h)) * 10, s
    for a, t, title, c in ((axs[0], [(900, 90, 20), (1900, 90, -35), (3000, 90, 30), (4000, 90, -20)], "Zu gerade", ROCK), (axs[1], [(250, 45, 55), (620, 70, -95), (980, 40, 80), (1300, 45, -75), (1750, 60, 145), (2350, 75, -160), (2780, 45, 90), (3050, 40, -85), (3500, 70, 130), (4000, 60, -140), (4400, 45, 75), (4750, 50, -45)], "So", INK)):
        x, y, s = path(t); w = 3.5 + 5 * (.5 + .5 * np.sin(s / 170) * np.sin(s / 410)); n = np.gradient(np.stack([x, y]), axis=1); 
        for i in range(0, len(x) - 1): a.plot(x[i:i + 2], y[i:i + 2], color="#b9d5ec" if title == "So" else "#d3dae1", lw=w[i] if title == "So" else 7, solid_capstyle="round", zorder=1)
        a.plot(x, y, color=c, lw=1.6, zorder=2); a.set_aspect("equal"); a.axis("off"); a.set_title(title, loc="left", fontsize=15, fontweight="bold"); a.set_xlim(-120, 4950); a.margins(y=.12); a.plot(x[0], y[0], "o", color=SAFE, ms=9, zorder=5); a.plot(x[-1], y[-1], "s", color=FAST, ms=9, zorder=5)
        d = np.stack([x, y], 1); 
        if title == "So": near = min(np.hypot(*(d[i] - d[j])) for i in range(0, len(d), 4) for j in range(i + 60, len(d), 4)); print("closest to itself", round(near)); assert near >= 200
    f.text(.5, .03, "Umriss von oben. Kehren ab 140°, schnelles Links-rechts, ungleiche Abstände, Band wird enger und weiter, 200 m Abstand zu sich selbst. Kreis Start, Quadrat Ziel.", ha="center", color=SOFT, fontsize=10.5); save(f, "umriss")

for draw in (bank, turns, narrow, steps, ways, jump, outline): draw(); print(draw.__name__)
