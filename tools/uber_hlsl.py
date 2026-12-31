"""AlpUber.hlsl as Python, so the pictures and the clash check use the very same lines as the shader. board(points, move, s, ...), prop(points, uv0, uv1, uv2, move, s, ...): arrays in, arrays out."""
import re
from pathlib import Path
import numpy as np
SRC = Path(__file__).resolve().parents[1] / "Assets/Alpspace/Shaders/AlpUber.hlsl"
class V:
    """float2 or float3, one array a component"""
    __slots__ = ("c",)
    def __init__(v, *c): object.__setattr__(v, "c", list(c))
    def __getattr__(v, n): q = [v.c["xyz".index(k)] for k in n]; return q[0] if len(q) == 1 else V(*q)
    def __setattr__(v, n, to):
        for i, k in enumerate(n): v.c["xyz".index(k)] = to if len(n) == 1 else to.c[i]
    def _(v, o, f): return V(*[f(p, q) for p, q in zip(v.c, o.c if isinstance(o, V) else [o] * len(v.c))])
    def __add__(v, o): return v._(o, lambda p, q: p + q)
    def __sub__(v, o): return v._(o, lambda p, q: p - q)
    def __mul__(v, o): return v._(o, lambda p, q: p * q)
    def __truediv__(v, o): return v._(o, lambda p, q: p / q)
    def __rsub__(v, o): return v._(o, lambda p, q: q - p)
    __radd__ = __add__; __rmul__ = __mul__
def each(f): return lambda *a: V(*[f(*[x.c[i] if isinstance(x, V) else x for x in a]) for i in range(len(next(x for x in a if isinstance(x, V)).c))]) if any(isinstance(x, V) for x in a) else f(*a)
sat = lambda x: np.clip(x, 0, 1); smooth = lambda a, b, s: (lambda t: t * t * (3 - 2 * t))(sat((s - a) / (b - a))); dot = lambda a, b: sum(p * q for p, q in zip(a.c, b.c))
ENV = dict(np=np, sin=np.sin, cos=np.cos, exp=np.exp, sqrt=np.sqrt, abs=each(np.abs), sign=each(np.sign), floor=each(np.floor), frac=each(lambda x: x - np.floor(x)), min=each(np.minimum), max=each(np.maximum), pow=each(np.power), clamp=each(np.clip), saturate=each(sat), smoothstep=smooth, dot=dot,
           lerp=each(lambda a, b, t: a + (b - a) * t), step=lambda a, x: (np.asarray(x) >= a) * 1.0, length=lambda a: np.sqrt(dot(a, a)), normalize=lambda a: a / np.sqrt(np.maximum(dot(a, a), 1e-20)), cross=lambda a, b: V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x),
           float2=lambda *a: V(*a), float3=lambda *a: V(*a), copy=lambda x: V(*[np.array(k, float) for k in x.c]) if isinstance(x, V) else np.array(x, float))
def python(text):
    out, deep = [], 0
    for line in text.splitlines():
        line = re.sub(r"//.*", "", line).strip()
        if not line: continue
        if line.startswith("#define"): _, n, v = line.split(None, 2); out.append(f"{n} = {v}"); continue
        if line == "}": deep -= 1; continue
        f = re.match(r"float[23]? (\w+)\((.*)\) \{$", line); g = re.match(r"if \((.*)\) \{$", line)
        if f: out.append("    " * deep + f"def {f[1]}({', '.join(a.split()[-1] for a in f[2].split(','))}):"); deep += 1; continue
        if g: out.append("    " * deep + f"if {g[1]}:"); deep += 1; continue
        line = line.rstrip(";"); line = re.sub(r"^([\w.]+) ([-+*/])= (.*)$", r"\1 = \1 \2 (\3)", line); d = re.match(r"float[23]? (\w+) = (.*)$", line); out.append("    " * deep + (f"{d[1]} = copy({d[2]})" if d else line))
    return "\n".join(out)
exec(compile(python(SRC.read_text(encoding="utf-8")), str(SRC), "exec"), ENV)
def arrays(v, n): return np.stack([np.broadcast_to(np.asarray(k, float), (n,)) for k in v.c], 1)
def board(p, m, s, own=0., skis=0., wind=0., down=(0, -1, 0), room=9.): p = np.asarray(p, float); return arrays(ENV["AlpUberBoard"](V(*p.T), m, s, own, skis, wind, V(*down), room), len(p))
def prop(p, a, b, c, m, s, own=0., skis=0., wind=0., down=(0, -1, 0), room=9.):  # a.x, the kind, is one number for a whole part: the shader branches on it, here each kind goes by itself
    p, a, b, c = (np.asarray(x, float) for x in (p, a, b, c)); out = np.zeros_like(p)
    for k in np.unique(a[:, 0]): w = a[:, 0] == k; out[w] = arrays(ENV["AlpUberProp"](V(*p[w].T), V(k, a[w, 1]), V(*b[w].T), V(*c[w].T), m, s, own, skis, wind, V(*down), room), int(w.sum()))
    return out
def shine(p, n, a, b, c, *rest, **more):  # the normals after the move, as the shader has them: from two points close by
    n = np.asarray(n, float); h = np.where(np.abs(n[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]); t = np.cross(n, h); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(n, t); e = .004
    o, x, y = prop(p, a, b, c, *rest, **more), prop(p + t * e, a, b, c, *rest, **more), prop(p + u * e, a, b, c, *rest, **more); q = np.cross(x - o, y - o); l = np.linalg.norm(q, axis=1, keepdims=True); return np.where(l > 1e-14, q / np.maximum(l, 1e-14), n) * (1 - .7 * rest[2] * (a[:, :1] != 2) * (rest[0] == 1)) + np.array([0, .7, 0]) * rest[2] * (a[:, :1] != 2) * (rest[0] == 1)
if __name__ == "__main__": print(python(SRC.read_text(encoding="utf-8")))
