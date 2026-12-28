"""The third tree of the Village's sheet turns into a larch (LarchTrees.png; Trees.png itself serves other mountains too) in its autumn gold: python tools/village_larch.py Assets/Alpspace/Village/Trees.png Assets/Alpspace/Village/LarchTrees.png. The Golden Larches (z 3180 to 3548) plant only this one, everywhere else only the three firs."""
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32) / 255
h, w, _ = im.shape
t = im[:, w // 2:w // 4 * 3].copy()
c = t[..., :3]
lum, sat = c.mean(-1), c.max(-1) - c.min(-1)
snow = np.clip((lum - .42) / .22, 0, 1)[..., None]
bark = np.clip((c[..., 0] - c[..., 1] - .02) / .06, 0, 1)[..., None] * .55
k = np.clip(lum / .30, 0, 1.35)[..., None]
y, x = np.mgrid[0:h, 0:w // 4]
grain = (.5 + .5 * np.sin(x * .021 + 2.1 * np.sin(y * .017)) * np.cos(y * .013))[..., None]
gold = np.array([.98, .64, .12]) * (1 - grain) + np.array([.92, .47, .07]) * grain
t[..., :3] = c * snow + (1 - snow) * ((1 - bark) * gold * (.20 + .80 * k) + bark * c * 1.3)
im[:, w // 2:w // 4 * 3] = np.clip(t, 0, 1)
Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA").save(sys.argv[2])
