"""Runaway Express: the picture all rolling stock is dressed in (Assets/Alpspace/Rails/Train.png). Rows are pixels from the top; alpha is light that shines on its own.
Strips repeat sideways. rails_train.py reads ROWS and CELLS from here."""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
N = 1024
# strip: first row, last row, metres across the picture's whole width, metres of its height
ROWS = dict(plate=(0, 96, 8.0, 1.5), paint=(96, 160, 6.0, 1.0), metal=(160, 208, 4.0, .6), wood=(208, 304, 6.0, 1.2), roof=(304, 368, 8.0, 1.4), coal=(368, 432, 3.2, .8), snow=(432, 496, 5.0, .9), under=(496, 528, 6.0, .6), side=(528, 848, 8.4, 2.6))
CELLS = dict(lamp=(4, 852, 60, 908), red=(68, 852, 124, 908), plain=(132, 852, 188, 908), number=(196, 852, 380, 936), name=(388, 852, 1020, 916), road=(388, 924, 1020, 1020), badge=(4, 916, 108, 1020), brake=(116, 916, 188, 1020), herald=(196, 944, 380, 1020))
BAYS = 4
RAILWAY, LOCO = "KETTLECRAG RAILWAY", "SNOWGOOSE"


def paint():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    r = np.random.default_rng(8)

    def cloud(h, w, *scales):
        """Soft noise that repeats sideways, about -1..1."""
        out = np.zeros((h, w))
        for sy, sx, a in scales:
            q = r.normal(size=(max(2, int(h / sy)) + 2, max(2, int(w / sx))))
            q = np.concatenate([q, q[:, :1]], 1)
            im = np.asarray(Image.fromarray(q.astype(np.float32)).resize((w + int(w / (q.shape[1] - 1)), h), Image.BICUBIC))
            out += im[:h, :w] * a
        return out

    A = np.zeros((N, N, 4))
    row = lambda k: slice(ROWS[k][0], ROWS[k][1])
    h = lambda k: ROWS[k][1] - ROWS[k][0]

    def put(k, grey, tint=(1, 1, 1)):
        A[row(k), :, :3] = np.clip(np.asarray(grey)[..., None] * np.array(tint), 0, 1)

    # riveted plate: seams, rows of rivets with their own light and shade. Painted steel is even: no streaks, they read as wood
    H = h("plate")
    g = .72 + .013 * cloud(H, N, (40, 48, 1), (9, 10, .4))
    y, x = np.mgrid[0:H, 0:N]
    for s in (0, 256, 512, 768):
        d = np.abs((x - s + 512) % 1024 - 512)
        g -= .28 * np.exp(-(d / 1.6) ** 2)
        for o in (-11, 11):
            for yy in range(7, H, 13):
                dx, dy = (x - s - o + 512) % 1024 - 512, y - yy
                q = np.exp(-(dx ** 2 + dy ** 2) / 7.0)
                g += q * (-.10 * dy / 2.6 + .10)
    for yy in (4, H - 5):
        for xx in range(8, N, 16):
            dx, dy = (x - xx + 512) % 1024 - 512, y - yy
            g += np.exp(-(dx ** 2 + dy ** 2) / 5.0) * (-.10 * dy / 2.2 + .08)
    put("plate", g)
    put("paint", .86 + .010 * cloud(h("paint"), N, (36, 40, 1), (10, 11, .4)))
    put("metal", .74 + .016 * cloud(h("metal"), N, (26, 28, 1), (7, 8, .5)), (1, .985, .96))
    H = h("wood")
    g = .66 + .07 * cloud(H, N, (2, 120, 1), (4, 40, .6))
    for k in range(6):
        a = slice(k * 16, k * 16 + 16)
        g[a] += r.uniform(-.10, .10)
        g[k * 16:k * 16 + 2] -= .34
        g[k * 16 + 2:k * 16 + 3] += .07
        for e in range(0, N, 128):
            for q in (6, 11):
                g[k * 16 + q:k * 16 + q + 2, (e + 4) % N:(e + 7) % N or None] -= .25
    put("wood", g)
    H = h("roof")
    y, x = np.mgrid[0:H, 0:N]
    g = .60 + .04 * cloud(H, N, (24, 40, 1), (5, 8, .6))
    d = np.abs((x + 64) % 128 - 64)
    g += .10 * np.exp(-((d - 2) / 2.0) ** 2) - .16 * np.exp(-((d - 6) / 2.0) ** 2)
    put("roof", g)
    H = h("coal")
    k = r.uniform(0, 1, (260, 3)) * [N, H, 1]
    best, val = np.full((H, N), 1e9), np.zeros((H, N))
    sec = best.copy()
    y, x = np.mgrid[0:H, 0:N]
    for cx, cy, t in k:
        dd = ((x - cx + 512) % 1024 - 512) ** 2 + np.minimum((y - cy) ** 2, np.minimum((y - cy + H) ** 2, (y - cy - H) ** 2)) * 1.3
        nearer = dd < best
        sec = np.where(nearer, best, np.minimum(sec, dd))
        val = np.where(nearer, t + (y - cy) * -.018 + ((x - cx + 512) % 1024 - 512) * -.010, val)
        best = np.minimum(best, dd)
    put("coal", (.10 + .16 * np.clip(val, 0, 1)) * np.clip((np.sqrt(sec) - np.sqrt(best)) / 3, .25, 1), (1, 1, 1.06))
    put("snow", .93 + .025 * cloud(h("snow"), N, (12, 30, 1), (4, 6, .5)), (.97, .985, 1))
    put("under", .22 + .05 * cloud(h("under"), N, (6, 12, 1), (3, 3, .6)))

    # four bays of a carriage's side: crimson below, cream above, gold lines, a lit window with people behind it
    H, W = h("side"), N // BAYS
    K = 4
    side = Image.new("RGBA", (N * K, H * K), (128, 22, 20, 0))
    d = ImageDraw.Draw(side)
    s = lambda *q: tuple(int(round(v * K)) for v in q)
    font = lambda f, z: ImageFont.truetype(f, int(z * K))
    anton = str(ROOT / "Assets/ThirdParty/Anton/Anton.ttf")
    d.rectangle(s(0, 0, N, 42), fill=(120, 20, 18, 0))
    d.rectangle(s(0, 42, N, 196), fill=(226, 206, 164, 0))
    gold = (232, 178, 76, 0)
    for yy, t in ((42, 3), (196, 4), (300, 3)):
        d.rectangle(s(0, yy - t / 2, N, yy + t / 2), fill=gold)
    for b in range(BAYS):
        x0 = b * W
        d.rounded_rectangle(s(x0 + 14, 210, x0 + W - 14, 290), radius=10 * K, outline=gold, width=int(1.6 * K))
        d.rounded_rectangle(s(x0 + 19, 215, x0 + W - 19, 285), radius=7 * K, outline=(84, 10, 10, 0), width=K)
        d.rectangle(s(x0 - 1, 200, x0 + 1, 298), fill=(76, 10, 10, 0))
        d.rounded_rectangle(s(x0 + 30, 56, x0 + W - 30, 184), radius=16 * K, fill=(96, 56, 30, 0))  # the frame
        glass = s(x0 + 42, 68, x0 + W - 42, 172)
        lit = Image.new("RGBA", side.size, (0, 0, 0, 0))
        q = ImageDraw.Draw(lit)
        gw, gh = glass[2] - glass[0], glass[3] - glass[1]
        yy, xx = np.mgrid[0:gh, 0:gw]
        cx = gw * (.35 + .1 * b)
        f = np.exp(-(((xx - cx) / (gw * .6)) ** 2 + ((yy - gh * .26) / (gh * .75)) ** 2))
        warm = np.stack([255 * (.62 + .38 * f), 255 * (.36 + .46 * f), 255 * (.12 + .38 * f ** 1.5), np.full_like(f, 205) + 45 * f], -1)
        pane = Image.fromarray(np.clip(warm, 0, 255).astype("uint8"), "RGBA")
        p = ImageDraw.Draw(pane)
        G = lambda *q: tuple(int(v) for v in np.array(q) * ([gw, gh] * (len(q) // 2)))
        p.rectangle(G(0, .80, 1, 1), fill=(118, 40, 22, 120))  # seat backs
        for c, e in ((.24, 0), (.74, 1)):
            p.rounded_rectangle(G(c - .17, .50 + .03 * e, c + .17, 1.1), radius=int(gh * .08), fill=(140, 52, 26, 130))
        lampx = .35 + .1 * b
        p.line(G(lampx, 0, lampx, .16), fill=(70, 40, 20, 150), width=K)
        p.polygon(G(lampx - .10, .30, lampx + .10, .30, lampx + .05, .16, lampx - .05, .16), fill=(255, 246, 214, 255))
        for c, up, hat in {0: ((.30, .44, 1),), 1: ((.26, .50, 0), (.72, .46, 0)), 2: (), 3: ((.70, .42, 1), (.40, .60, 0))}[b]:  # travellers, dark against the light
            ink = (54, 24, 16, 60)
            p.ellipse(G(c - .065, up - .02, c + .065, up + .20), fill=ink)
            p.rounded_rectangle(G(c - .15, up + .21, c + .15, 1.1), radius=int(gh * .12), fill=ink)
            if hat:
                p.rectangle(G(c - .10, up + .01, c + .10, up + .05), fill=ink), p.rectangle(G(c - .055, up - .11, c + .055, up + .03), fill=ink)
        for e in (0, 1):  # curtains
            c0 = 0 if not e else 1
            sg = 1 if not e else -1
            p.polygon(G(c0, 0, c0 + sg * .30, 0, c0 + sg * .16, .55, c0 + sg * .20, .62, c0 + sg * .13, 1, c0, 1), fill=(168, 46, 26, 150))
            for t in (.05, .10, .15):
                p.line(G(c0 + sg * t * 1.6, 0, c0 + sg * t * .9, 1), fill=(112, 26, 16, 130), width=K)
        side.paste(pane, glass[:2])
        d.rectangle((glass[0], glass[1] + int(gh * .24), glass[2], glass[1] + int(gh * .24) + 3 * K), fill=(84, 48, 26, 0))  # the vent above
    t = "   ·   ".join([RAILWAY] * 2) + "   ·   "
    f = font(anton, 25)
    wide = d.textlength(t, font=f)
    strip = Image.new("RGBA", (int(wide), 42 * K), (120, 20, 18, 0))
    q = ImageDraw.Draw(strip)
    q.text((2 * K, 21 * K), t, font=f, fill=(70, 8, 8, 0), anchor="lm")
    q.text((0, 20 * K), t, font=f, fill=(244, 196, 96, 0), anchor="lm")
    strip = strip.convert("RGB").resize((N * K, 38 * K), Image.LANCZOS)
    strip.putalpha(0)
    side.paste(strip, (0, 2 * K))
    a = np.asarray(side, float) / 255
    keep = a[..., 3:]
    small = a.reshape(H, K, N, K, 4).mean((1, 3))
    small[..., :3] *= (1 + .03 * cloud(H, N, (40, 40, 1)) + .05 * cloud(H, N, (200, 6, 1)) * np.linspace(.2, 1.4, H)[:, None])[..., None]
    low = np.clip((np.arange(H) - H * .78) / (H * .22), 0, 1)[:, None, None] * .45  # road dirt towards the foot
    small[..., :3] = small[..., :3] * (1 - low) + np.array([.30, .25, .22]) * low
    A[row("side")] = small

    # single pictures
    pic = Image.new("RGBA", (N * K, 176 * K), (22, 22, 24, 0))
    d = ImageDraw.Draw(pic)
    at = lambda k, m=0: s(CELLS[k][0] + m, CELLS[k][1] - 848 + m, CELLS[k][2] - m, CELLS[k][3] - 848 - m)
    for k, c0, c1 in (("lamp", (255, 236, 190), (255, 176, 74)), ("red", (255, 96, 60), (190, 14, 8))):
        d.rectangle(at(k, -3), fill=(*c1, 255))
        b = at(k)
        for t in np.linspace(1, 0, 24):
            m, z = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), (b[2] - b[0]) / 2 * t
            d.ellipse((m[0] - z, m[1] - z, m[0] + z, m[1] + z), fill=(*[int(c1[i] + (c0[i] - c1[i]) * (1 - t) ** .7) for i in range(3)], 255))
    d.rectangle(at("plain", -3), fill=(255, 255, 255, 0))

    def plate(k, text, size, ground, ink, line=True, font_=anton, second=None):
        b = at(k)
        d.rectangle(at(k, -3), fill=(*ground, 0))
        if line:
            d.rounded_rectangle((b[0] + 4 * K, b[1] + 4 * K, b[2] - 4 * K, b[3] - 4 * K), radius=7 * K, outline=(*ink, 0), width=int(2.4 * K))
        c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        f = font(font_, size)
        d.text((c[0], c[1] - (12 * K if second else 1.5 * K)), text, font=f, fill=(*ink, 0), anchor="mm")
        if second:
            d.text((c[0], c[1] + 25 * K), second, font=font(font_, size * .45), fill=(*ink, 0), anchor="mm")

    plate("number", "1887", 56, (24, 24, 26), (240, 196, 100))
    plate("name", LOCO, 42, (130, 18, 16), (246, 206, 120))
    plate("road", RAILWAY, 58, (20, 22, 26), (244, 232, 206), second="OVER THE TOP SINCE 1887")
    plate("brake", "!", 70, (238, 176, 40), (24, 22, 20))
    plate("herald", "K · R", 46, (236, 226, 204), (40, 34, 32), line=False)
    b = at("badge")
    c, R = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), (b[2] - b[0]) / 2
    d.rectangle(at("badge", -3), fill=(128, 18, 16, 0))
    d.ellipse((c[0] - R * .96, c[1] - R * .96, c[0] + R * .96, c[1] + R * .96), fill=(238, 184, 84, 0))
    d.ellipse((c[0] - R * .84, c[1] - R * .84, c[0] + R * .84, c[1] + R * .84), fill=(24, 40, 62, 0))
    d.polygon([(c[0] + R * x, c[1] + R * y) for x, y in ((-.72, .42), (-.22, -.42), (-.02, -.12), (.18, -.52), (.72, .42))], fill=(238, 242, 250, 0))
    d.polygon([(c[0] + R * x, c[1] + R * y) for x, y in ((-.34, -.21), (-.22, -.42), (-.02, -.12), (-.10, .10), (-.20, -.06))], fill=(150, 176, 214, 0))
    d.arc((c[0] - R * .8, c[1] - R * .1, c[0] + R * .8, c[1] + R * .9), 200, 340, fill=(238, 184, 84, 0), width=4 * K)
    p = np.asarray(pic, float) / 255
    A[848:] = p.reshape(176, K, N, K, 4).mean((1, 3))
    im = Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    (ROOT / "Assets/Alpspace/Rails").mkdir(exist_ok=True)
    im.save(ROOT / "Assets/Alpspace/Rails/Train.png")
    im.convert("RGB").save(ROOT / "output/rails/train_tex.jpg", quality=92)


if __name__ == "__main__":
    paint()
