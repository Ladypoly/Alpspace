"""Fills what lies between the pieces on the rocks' pictures (Crag.png, CragN.png) with the nearest rock. The plainer meshes of a rock look a little over the edge of
its piece, and saw black there. After crag_bake.py. python tools/crag_fill.py"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

V = Path(__file__).resolve().parent.parent / "Assets/Alpspace/Village"
a, n = (np.asarray(Image.open(V / f)) for f in ("Crag.png", "CragN.png"))
empty = ndi.binary_dilation(a[..., :3].max(-1) < 3, iterations=1) & (ndi.uniform_filter((a[..., :3].max(-1) < 3).astype(np.float32), 9) > .2)
print("empty before", (a[..., :3].max(-1) < 3).mean(), "filled", empty.mean())
for f, p in (("Crag.png", a), ("CragN.png", n)):
    k = a.shape[0] // p.shape[0]  # the second is half as big
    i = ndi.distance_transform_edt(ndi.maximum_filter(empty, k)[::k, ::k], return_distances=False, return_indices=True)
    Image.fromarray(p[i[0], i[1]]).save(V / f)
