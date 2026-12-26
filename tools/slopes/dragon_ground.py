"""The snow and the deck as grids, and the two ways beside the neck: output/dragon/ground.npz and ways.npy, which the bones are laid on and kept clear of."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import numpy as np
import dragon_rest as c
OUT = ROOT / "output/dragon"
OUT.mkdir(parents=True, exist_ok=True)
z = np.arange(-60, 1880, 2.5)
u = np.concatenate([np.arange(-170, -70, 5), np.arange(-70, 70, 2.), np.arange(70, 171, 5)])
Z, U = np.meshgrid(z, u, indexing="ij")
X = c.S.centre(Z) + U
Y = c.S.terrain(X.ravel(), Z.ravel()).reshape(X.shape)
d = c.S.DECKS[0]
ZZ, UU = np.meshgrid(np.arange(d["z0"], d["z1"], 2.), np.linspace(-d["w"] * .999, d["w"] * .999, 13), indexing="ij")
np.savez(OUT / "ground.npz", P=np.stack([X, Y, Z], -1), D=np.stack([c.S.centre(ZZ) + UU, c.S.deck_y(d, UU, ZZ), ZZ], -1))
L = np.array(json.load(open(ROOT / "Assets/Alpspace/Dragon/course.json"))["line"])
q, ways = np.arange(1040, 1240, .5), []
for k in ("heart", "wing"):
    w = np.array(c.WAYS[k], float)
    x = np.interp(q, L[:, 2], L[:, 0]) + np.interp(q, w[:, 0], w[:, 1])
    ways.append(np.stack([x, c.S.terrain(x, q), q], 1))
np.save(OUT / "ways.npy", np.concatenate(ways))
