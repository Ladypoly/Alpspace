"""First Thaw: small shared helpers for the files that tools/ThawBuild.cs reads."""
import math
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
from first_thaw import ROOT

PIECE = dict(np.load(ROOT / "output/crag/pieces.npz"))
rot = lambda deg: np.array([[math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))], [0, 1, 0], [-math.sin(math.radians(deg)), 0, math.cos(math.radians(deg))]])


def blob(path, *arrays):
    """Every array as rows, columns, then its numbers."""
    with open(path, "wb") as f:
        for a in arrays:
            a = np.ascontiguousarray(a)
            f.write(struct.pack("<ii", *(a.shape if a.ndim == 2 else (len(a), 1))))
            f.write(a.tobytes())


def wound(v, f, n=None):
    """Unity draws clockwise faces: turn those that look away from up (or their normal)."""
    v, f = np.asarray(v, np.float32), np.asarray(f, np.int32)
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    want = np.array([0, 1.0, 0]) if n is None else np.asarray(n)[f[:, 0]]
    bad = (c * want).sum(1) < 0
    f[bad] = f[bad][:, ::-1]
    return f
