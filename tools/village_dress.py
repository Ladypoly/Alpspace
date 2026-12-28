"""What only the Village Run has: chalets to jump over, the mill chute, its signs. Run by slope_build.py inside its own names."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
for k, q in enumerate(vc.ROOFS):
    fall = float(vc.level(q["z"] - 12, q["u"]) - vc.level(q["z"] + 12, q["u"])) / 24 * .8
    chalet("barn", q["z"], q["u"], q["length"], q["width"], q["up"], .22, 0, fall, seed=k)
HOUSE_KINDS = ("chalet", "farmhouse", "stadel", "hut", "chalet", "farmhouse", "stadel", "chalet", "hut", "farmhouse", "stadel", "chalet")
for k, (z, u, yw) in enumerate(vc.HOUSES):
    chalet(HOUSE_KINDS[k], z, u, 13 + k % 3 * 2, 9.5 + k % 2 * 1.5, 5.4 + k % 2, .30, yw + (90 if k % 3 == 1 else 0), 0, seed=20 + k)

# the mill chute: plank walls, frames over the top, six steel ridges
from flume_rail import rail
g0, g1 = vc.FLUME
zz = np.arange(g0 + 2, 1572, 6.0)
for i in range(len(zz)):
    za, zb = zz[i], min(zz[i] + 6, 1571)
    g, sol = props[chunk(za)], walls[chunk(za)]
    xa, xb = float(vc.centre(za)), float(vc.centre(zb))
    ya, yb = gy(xa, za), gy(xb, zb)
    for s in (-1, 1):
        A, Bq = np.array([xa + s * 17.4, ya, za]), np.array([xb + s * 17.4, yb, zb])
        for k in range(3):
            g.beam(A + [s * k * .12, .35 + k * .72, 0], Bq + [s * k * .12, .35 + k * .72, 0], .14, .66, "planks", (.9 - k * .06,) * 3, seed=i * 3 + k)
        g.beam(A + [s * .35, -1.5, 0], A + [s * .75, 2.7, 0], .3, .3, "beam", up=(0, 0, 1), seed=i)
        g.beam(A + [s * 1.9, -2.5, 0], A + [s * .7, 2.0, 0], .2, .2, "beam", up=(0, 0, 1), seed=i + 7)
        g.soft_slab(A + [s * .3, 2.45, 3], (.5, .2, 5.8), frame(Bq - A), (2, 4), .1, seed=i)
        q = [A + [0, -.5, 0], Bq + [0, -.5, 0], Bq + [s * .3, 2.5, 0], A + [s * .3, 2.5, 0]]
        sol.poly(q if s < 0 else q[::-1], "stone")
    if i % 5 == 2:  # portal frames with a red lamp bar
        top = 8.6
        for s in (-1, 1):
            g.beam([xa + s * 18.2, ya - 2, za], [xa + s * 15.5, ya + top, za], .5, .5, "beam", up=(0, 0, 1), bevel=.07, seed=i)
            g.beam([xa + s * 17, ya + 4.6, za], [xa + s * 9.5, ya + top, za], .3, .3, "beam", up=(0, 0, 1), seed=i)
        g.beam([xa - 17.4, ya + top + .2, za], [xa + 17.4, ya + top + .2, za], .6, .55, "beam", up=(0, 0, 1), bevel=.07, seed=i)
        g.soft_slab([xa, ya + top + .5, za], (35, .4, .8), None, (12, 2), .15, seed=i)
        for k in range(-3, 4):
            g.box([xa + k * 4.6, ya + top - .5, za - .1], (2.6, .8, .12), "steel", RED if k % 2 else YEL)
for r in COURSE["rails"]:
    if r["id"].startswith("flume"):  # one closed body each (in the finished models: tools/slopes/weld_rails.py)
        v, faces = rail(r["points"], (.95, .30, .12) if r["id"][-1] in "05" else (.75, .33, .18))
        for f in faces:
            props[chunk(r["points"][f["seg"]][2])].face(v[f["v"]], f["uv"], f["tint"])

banner_arch(vc.START + 6, 11, 6.2, 3, RED, title="VILLAGE RUN", back="ALPSPACE")
banner_arch(vc.FINISH, 24, 8.5, 2, YEL, title="FINISH", ink=(1, .72, .10), plate=(.035, .035, .05))
# every other way down is announced: yellow arrows over a cut, pink over a high road
for c in vc.CUTS:
    sign_z = c["z0"] + (44 if c["id"] == "raven_cut" else 26)  # past the bend, where riders no longer drift into its outer leg
    banner_arch(sign_z, 8.5, 6.0, 4, YEL, title="SHORTCUT", u=float(c["u"](sign_z)))
for q in vc.ISLANDS:
    banner_arch(q["a"] + 62, 9.0, 6.6, 4, (1.0, .27, .60), title="HIGH LINE", u=q["hi"] * 31.0)
exec(compile((ROOT / "tools/village_sets.py").read_text(encoding="utf-8"), "village_sets.py", "exec"))
exec(compile((ROOT / "tools/village_new.py").read_text(encoding="utf-8"), "village_new.py", "exec"))
exec(compile((ROOT / "tools/village_story.py").read_text(encoding="utf-8"), "village_story.py", "exec"))
(OUT / "lamps.json").write_text(json.dumps(LAMPS), encoding="utf-8")


def ground_colour(x, z, u, col, ice):
    """Wind draws long soft streaks over the open snow, and it is bluer inside the mine."""
    a = noise(x + z * .24, z * .16, 8, 21) * .55 + noise(x + z * .18, z * .22, 3.2, 22) * .30 + noise(x, z, 55, 23) * .45
    k = smooth(-.05, .42, a) * (1 - ice) * .9
    col = col * (1 - k[..., None] * np.array([.17, .10, .015]))
    inside = np.max([smooth(c[0] - 4, c[0] + 8, z) * (1 - smooth(c[1] - 8, c[1] + 4, z)) * smooth(c[3] + 3, c[3] - 2, np.abs(u - c[2](z))) for c in CAVES], 0)
    return col * (1 - (inside * (1 - ice))[..., None] * np.array([.30, .24, .16]))
