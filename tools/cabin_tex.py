"""The cable car's one picture: eight bands of 256 rows, 2 m wide and half a metre high each. Alpha is shine. CC0 sources in output/tex."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parent.parent
TEX, OUT = ROOT / "output/tex", ROOT / "Assets/Alpspace/Cabin"
W, H, S = 1024, 2048, 256
rng = np.random.default_rng(4)


def src(name, mean, contrast=1.0, rows=.25, top=0.0):
    im = Image.open(TEX / name / f"{name}_1K-JPG_Color.jpg").convert("RGB")
    a = np.asarray(im.crop((0, int(1024 * top), 1024, int(1024 * (top + rows)))).resize((W, S), Image.LANCZOS), float) / 255
    a = (a - a.mean((0, 1))) * contrast + np.array(mean)
    return a.clip(0, 1)


def noise(cells, seed):
    """Smooth noise that repeats sideways."""
    g = np.random.default_rng(seed).random((max(2, cells // 4) + 1, cells))
    g = np.concatenate([g, g[:, :1]], 1)
    y, x = np.linspace(0, g.shape[0] - 1.001, S), np.arange(W) / W * cells
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    c, d = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def grooves(a, n, depth=.55, px=2):
    """Board joints: a dark line with a light lip below it."""
    for k in range(n):
        y = int((k + .02) * S / n)
        a[y:y + px] *= depth
        a[y + px:y + px + 1] *= 1.12
    return a


def paint(col, seed, wear=.5):
    """Lacquer that has been bumped by ski boots: chips along the edges, fine scratches, a little dust low down."""
    n = noise(64, seed) * .5 + noise(160, seed + 1) * .5
    a = np.array(col)[None, None] * (.90 + .20 * noise(8, seed + 2))[..., None]
    v = np.abs(np.linspace(-1, 1, S))[:, None]
    chip = (n + v ** 10 * .20 * wear - .10 * (1 - v ** 4) > .80).astype(float)[..., None]
    a = a * (1 - chip) + np.array([.40, .39, .40]) * chip
    for _ in range(int(70 * wear)):
        y, x, l = rng.integers(8, S - 8), rng.integers(0, W), rng.integers(20, 130)
        xs = (x + np.arange(l)) % W
        ys = np.clip((y + np.arange(l) * rng.uniform(-.2, .2)).astype(int), 0, S - 1)
        a[ys, xs] = a[ys, xs] * .82 + .10
    return a.clip(0, 1), (.62 - chip[..., 0] * .3 - n * .12)


def metal(col, seed, spread=.12):
    a = np.repeat(np.random.default_rng(seed).random((S, 1)), W, 1) * .5 + noise(220, seed) * .3 + noise(12, seed + 3) * .2
    return (np.array(col)[None, None] * (1 - spread + 2 * spread * a[..., None])).clip(0, 1), .80 + .2 * (a - .5)


bands = []
oak = grooves(src("Planks037A", (.58, .37, .20), 1.05), 1)
bands.append((oak, .34 + .25 * (oak.mean(2) - .4)))
dark = src("Planks040", (.30, .19, .125), 1.15)
bands.append((dark, .26 + .2 * (dark.mean(2) - .2)))
bands.append(paint((.60, .075, .055), 11))
bands.append(paint((.79, .76, .69), 23, .05))
bands.append(metal((.40, .42, .46), 31))
bands.append(metal((.80, .56, .25), 47))
wool = src("Fabric087", (.105, .15, .27), .75, .5)
wool[int(S * .80):int(S * .84)] = wool[int(S * .80):int(S * .84)] * .35 + np.array([.80, .74, .60]) * .65
wool[int(S * .87):int(S * .885)] = wool[int(S * .87):int(S * .885)] * .35 + np.array([.75, .20, .13]) * .65
bands.append((wool, np.zeros((S, W))))
# band 7, from the bottom: leather, snow, and the lamp glass that shines by itself
last = np.zeros((S, W, 3))
shine = np.zeros((S, W))
g = noise(200, 61) * .6 + noise(40, 62) * .4
last[S // 2:] = (np.array([.30, .155, .075]) * (.72 + .5 * g[..., None]))[S // 2:]
shine[S // 2:] = .3
last[S // 4:S // 2] = (np.array([.90, .93, .98]) * (.93 + .1 * g[..., None]))[S // 4:S // 2]
last[:S // 4] = np.array([1.0, .80, .50])
shine[:S // 4] = 1
bands.append((last.clip(0, 1), shine))
sheet = np.zeros((H, W, 4))
for i, (c, a) in enumerate(bands):
    y = H - (i + 1) * S
    sheet[y:y + S, :, :3], sheet[y:y + S, :, 3] = c, np.clip(a, 0, 1)
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray((sheet * 255).round().astype("uint8"), "RGBA").save(OUT / "Cabin.png")
Image.fromarray((sheet[..., :3] * 255).astype("uint8")).resize((512, 1024)).save(ROOT / "output/cabin/sheet.jpg", quality=88)
print("sheet written", (OUT / "Cabin.png").stat().st_size)
