"""The snow's surface: wind ripples, soft lumps and grain as one height, already lit by the evening sun, so the shader gets the relief for free.
Reads Clouds.png (the plain grain, which the sky also uses) and writes Detail.png: R lit snow relief, G ice, B rock, A glints."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "Assets/Alpspace/Village"
N = 512  # one tile covers 4.76 m close up and 27 m from afar
SUN = np.array([-.5505, .7206]) / np.hypot(.5505, .7206)  # x, z
c = np.asarray(Image.open(OUT / "Clouds.png").convert("RGBA"), float) / 255
rng = np.random.default_rng(12)
fx, fz = np.meshgrid(np.fft.fftfreq(N, 1 / N), np.fft.fftfreq(N, 1 / N))
k = np.hypot(fx, fz) + 1e-6


def field(weight):
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * weight).real
    return f / f.std()


along = np.abs(fx * np.cos(.45) + fz * np.sin(.45)) / k  # ripples stand across the wind
ripple = field(np.exp(-((k - 9) / 3.2) ** 2) * along ** 14)
broken = np.clip(field(np.exp(-(k / 4) ** 2)) * .6 + .45, 0, 1)  # and come and go in patches
lumps = field(np.where(k > 2, k ** -1.9, 0) * np.exp(-(k / 60) ** 2))
grain = field(np.exp(-((k - 110) / 50) ** 2))
h = ripple * broken * .0110 + lumps * .0130 + grain * .0004 + (c[::-1, :, 0] - .5) * .008  # metres; row 0 is v = 0 here
step = 4.76 / N
dz, dx = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / (2 * step) for a in (0, 1)]
lit = -(dx * SUN[0] + dz * SUN[1])
lit = .5 + .5 * np.tanh(lit / (lit.std() * 2.0))
c[..., 0] = lit[::-1]
Image.fromarray((c * 255).round().clip(0, 255).astype("uint8"), "RGBA").save(OUT / "Detail.png")
Image.fromarray((np.tile(lit[::-1], (1, 2)) * 255).astype("uint8")).save(OUT.parents[2] / "output/snow_detail.png")
