"""Bakery's light for the cable car (Assets/Alpspace/Cabin/Light/*_final.hdr) as a small picture: square root, 1 is four times full light.
python tools/cabin_light.py [gain]"""
import glob, os, sys
import numpy as np
from PIL import Image

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def hdr(path):
    b = open(path, "rb").read()
    p = b.index(b"\n\n") + 2
    e = b.index(b"\n", p)
    a, h, _, w = b[p:e].split()
    h, w, p = int(h), int(w), e + 1
    d = np.frombuffer(b, np.uint8)
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        if d[p] == 2 and d[p + 1] == 2 and (int(d[p + 2]) << 8 | int(d[p + 3])) == w:
            p += 4
            for k in range(4):
                x = 0
                while x < w:
                    n = int(d[p])
                    if n > 128:
                        out[y, x:x + n - 128, k] = d[p + 1]
                        x, p = x + n - 128, p + 2
                    else:
                        out[y, x:x + n, k] = d[p + 1:p + 1 + n]
                        x, p = x + n, p + 1 + n
        else:
            out[y] = d[p:p + 4 * w].reshape(w, 4)
            p += 4 * w
    f = np.where(out[..., 3:] > 0, 2.0 ** (out[..., 3:].astype(float) - 136), 0)
    rgb = out[..., :3] * f
    return rgb if a == b"-Y" else rgb[::-1]


files = glob.glob("Assets/Alpspace/Cabin/Light/*_final.hdr")
assert len(files) == 1, files
l = hdr(files[0]) * (float(sys.argv[1]) if len(sys.argv) > 1 else 1)
lit = l.max(2) > 1e-4
print(files[0], l.shape, "lit", lit.mean().round(3), "median", np.median(l[lit], 0).round(3), "top", np.percentile(l[lit], 99, 0).round(2))
Image.fromarray((np.sqrt(np.clip(l / 4, 0, 1)) * 255 + .5).astype(np.uint8)).save("Assets/Alpspace/Cabin/CabinLight.png", optimize=True)
print(os.path.getsize("Assets/Alpspace/Cabin/CabinLight.png") // 1024, "KB")
