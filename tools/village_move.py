"""Village Run, done once on the finished models (31 Dec 2026): the mast at z 1013 stands 5 m further from the race line and holds the wire with a longer arm; the two steel rails at z 3786
stand 2 m further out on each side with the stones under them. Moves only those points in VillageProps.fbx and VillageFar.fbx and the two rails in course.json, all in straight metres (the import bends them).
python tools/village_move.py <folder with VillageProps.fbx, VillageFar.fbx, course.json> <ground of the rails .npy, straight snow points> <folder to write into>"""
import json, struct, sys, zlib
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


class Node:
    __slots__ = ("name", "count", "props", "kids", "tail")


def load(path):
    b = Path(path).read_bytes()
    assert b[:18] == b"Kaydara FBX Binary" and struct.unpack_from("<I", b, 23)[0] == 7400

    def node(i):
        end, n, ln, nl = struct.unpack_from("<IIIB", b, i)
        i += 13
        if end == 0:
            return None, i
        x = Node()
        x.name, x.count, x.props, x.kids, x.tail = b[i:i + nl], n, b[i + nl:i + nl + ln], [], False
        i += nl + ln
        while i < end:
            k, i = node(i)
            if k is None:
                x.tail = True
                break
            x.kids.append(k)
        assert i == end
        return x, i
    top, i = [], 27
    while True:
        x, i = node(i)
        if x is None:
            return b[:27], top, b[i:]
        top.append(x)


def save(path, f):
    head, top, foot = f
    size = lambda x: 13 + len(x.name) + len(x.props) + sum(map(size, x.kids)) + 13 * x.tail
    out = [head]

    def put(x, at):
        out.append(struct.pack("<IIIB", at + size(x), x.count, len(x.props), len(x.name)) + x.name + x.props)
        at += 13 + len(x.name) + len(x.props)
        for k in x.kids:
            at = put(k, at)
        if x.tail:
            out.append(bytes(13))
        return at + 13 * x.tail
    at = 27
    for x in top:
        at = put(x, at)
    at += 13 + 16 + 4
    out.append(bytes(13) + foot[:16] + bytes(4) + bytes(-at % 16 or 16) + foot[-140:])
    Path(path).write_bytes(b"".join(out))


def numbers(x):
    n, packed, ln = struct.unpack_from("<III", x.props, 1)
    d = x.props[13:13 + ln]
    return np.frombuffer(zlib.decompress(d) if packed else d, {100: "<f8", 105: "<i4"}[x.props[0]]).copy()


def meshes(f):
    for g in next(x for x in f[1] if x.name == b"Objects").kids:
        k = {q.name: q for q in g.kids}
        if g.name == b"Geometry" and b"Vertices" in k:
            ln = struct.unpack_from("<I", g.props, 10)[0]
            yield g.props[14:14 + ln].split(b"\0")[0].decode(), k[b"Vertices"], k[b"PolygonVertexIndex"]


def main(src, ground, out):
    src, out = Path(src), Path(out)
    course = json.loads((src / "course.json").read_text(encoding="utf-8"))
    assert "moved" not in course, "these models are moved already"
    L = np.array(course["line"])
    X, Y = (lambda z: np.interp(z, L[:, 2], L[:, 0])), (lambda z: np.interp(z, L[:, 2], L[:, 1]))
    g = np.load(ground)
    snow = LinearNDInterpolator(g[:, [0, 2]], g[:, 1])

    def aside(z, right):
        t = np.clip((3829 - z) / 17, 0, 1)
        return np.full_like(z, 2.2) if right else -2.4 * t * t * (3 - 2 * t)
    lift = {}
    for rid in ("block_a", "block_b"):
        r = next(r for r in course["rails"] if r["id"] == rid)
        p, right = np.array(r["points"], float), rid == "block_b"
        z = np.arange(p[0, 2] - 2, p[-1, 2] + 3, .5)
        x = np.interp(z, p[:, 2], p[:, 0])
        up = gaussian_filter1d(snow(x + aside(z, right), z) - snow(x, z), 5, mode="nearest")
        assert np.isfinite(up).all()
        lift[right] = (z, up)
        q = p + np.stack([aside(p[:, 2], right), np.interp(p[:, 2], z, up), 0 * p[:, 2]], 1)
        print(rid, "over the snow before", (p[:, 1] - snow(p[:, 0], p[:, 2])).round(1).tolist(), "now", (q[:, 1] - snow(q[:, 0], q[:, 2])).round(1).tolist(), "from the line", (q[:, 0] - X(q[:, 2])).round(1).tolist())
        r["points"] = q.round(3).tolist()
    course["moved"] = ["mast at 1013", "block_a and block_b at 3786"]
    for file, starts in (("VillageProps.fbx", "Props"), ("VillageFar.fbx", "FarStuff_")):
        f = load(src / file)
        for name, node, index in meshes(f):
            if not name.startswith(starts):
                continue
            a = numbers(node).reshape(-1, 3)
            s = a * [-1, 1, 1]
            d, h, z = s[:, 0] - X(s[:, 2]), s[:, 1] - Y(s[:, 2]), s[:, 2]
            if not ((z > 1009) & (z < 1016)).any() and not ((z > 3784) & (z < 3831.5)).any():
                continue
            i = numbers(index)
            e, last = np.where(i < 0, -i - 1, i), np.where(i < 0)[0]
            first = np.r_[0, last[:-1] + 1]
            part = connected_components(coo_matrix((np.ones(len(e)), (np.repeat(e[first], np.diff(np.r_[first, len(i)])), e)), (len(s),) * 2), False)[1]
            n = part.max() + 1
            lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9)
            v = np.stack([d, h, z], 1)
            np.minimum.at(lo, part, v)
            np.maximum.at(hi, part, v)
            mast = (lo[:, 2] > 1010.3) & (hi[:, 2] < 1015.2) & (lo[:, 0] > -2.6) & (hi[:, 0] < 8.6) & (hi[:, 2] - lo[:, 2] < 2.6)
            far = (lo[:, 1] > 8.2) & (hi[:, 0] < 5.6)
            arm = mast & far & ((hi[:, 0] - lo[:, 0] > 3) | (hi[:, 0] < 1.2))
            beam = arm & ((lo[:, 1] > 9.4) | (hi[:, 0] < -1))
            knee = arm & ~beam
            m = mast & ~arm
            k = m[part]
            s[k, 0] += 5.2
            s[k, 1] += .3 * np.clip((9.6 - h[k]) / 10, 0, 1)
            k = beam[part]
            s[k, 0] += 5.2 * np.clip((d[k] + 1.9) / 7.1, 0, 1)
            k = knee[part]
            s[k, 0] += 2.2 + 3.0 * np.clip((d[k] - .4) / 4.4, 0, 1)
            moved = [int(q.sum()) for q in (m, beam, knee)]
            for right in (False, True):
                rail = (lo[:, 2] > 3784) & (hi[:, 2] < 3831.5) & ((lo[:, 0] > 1.4) & (hi[:, 0] < 5.8) if right else (hi[:, 0] < -1.4) & (lo[:, 0] > -7)) & (hi[:, 1] < 4.5)
                if name.startswith("Far"):  # there a rail is one long piece
                    rail |= (lo[:, 2] > 3784) & (hi[:, 2] < 3831.5) & (hi[:, 2] - lo[:, 2] > 30) & ((lo[:, 0] > 1.4) if right else (hi[:, 0] < -1.4))
                k = rail[part]
                s[k, 0] += aside(z[k], right)
                s[k, 1] += np.interp(z[k], *lift[right])
                moved.append(int(rail.sum()))
                # a stone out here stands on a steeper side: its lower half goes on down into the snow
                for at in (3792.1, 3801.4, 3810.6, 3819.8):
                    stone = (rail & (lo[:, 2] > at - 1) & (hi[:, 2] < at + 1))[part]
                    if name.startswith("Far") or not stone.any():
                        continue
                    k = stone & (s[:, 1] < (s[stone, 1].min() + s[stone, 1].max()) / 2)
                    s[k, 1] = np.minimum(s[k, 1], snow(s[k, 0], s[k, 2]) - .3)
            b = s * [-1, 1, 1]
            if (b != a).any():
                raw = zlib.compress(b.astype("<f8").tobytes(), 1)
                node.props = b"d" + struct.pack("<III", b.size, 1, len(raw)) + raw
                print(file, name, "pieces of mast, arm, knee, left rail, right rail", moved, "points", int((b != a).any(1).sum()), "of", len(a), "furthest", round(float(np.linalg.norm(b - a, axis=1).max()), 2))
        save(out / file, f)
    (out / "course.json").write_text(json.dumps(course, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:4])
