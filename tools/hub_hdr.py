"""Reads and writes the hut's light maps (.hdr, RGBE) texel by texel, whatever mix of packed and plain rows they hold. Rows from the top."""
import numpy as np
def read(p):
    b = open(p, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); w = b[i:j].split(); assert w[0] == b'-Y' and w[2] == b'+X', w; H, W = int(w[1]), int(w[3]); d = np.frombuffer(b, np.uint8, offset=j + 1); head = b[:j + 1]
    if len(d) == H * W * 4 and not (d[0] == 2 and d[1] == 2 and (int(d[2]) << 8 | int(d[3])) == W): return head, d.reshape(H, W, 4).copy(), False
    o = np.zeros((H, W, 4), np.uint8); k = 0
    for y in range(H):
        if not (d[k] == 2 and d[k + 1] == 2 and (int(d[k + 2]) << 8 | int(d[k + 3])) == W): o[y] = d[k:k + W * 4].reshape(W, 4); k += W * 4; continue
        k += 4
        for c in range(4):
            x = 0
            while x < W:
                n = int(d[k]); k += 1
                if n > 128: o[y, x:x + n - 128, c] = d[k]; k += 1; x += n - 128
                else: o[y, x:x + n, c] = d[k:k + n]; k += n; x += n
    return head, o, True
def dec(o): return np.where(o[..., 3:] > 0, o[..., :3] * np.ldexp(1., o[..., 3:].astype(int) - 136), 0)
def enc(f):
    m = f.max(-1); e = np.floor(np.log2(np.maximum(m, 1e-9))).astype(int) + 1; o = np.zeros((*f.shape[:2], 4), np.uint8); o[..., :3] = np.clip(np.round(f * np.ldexp(256., -e)[..., None]), 0, 255); o[..., 3] = np.where(m > 1e-9, e + 128, 0); return o
def write(p, head, o):
    """Plain rows; a row that would look packed (2, 2, ...) can't occur in light this bright."""
    assert not ((o[:, 0, 0] == 2) & (o[:, 0, 1] == 2) & (o[:, 0, 2] < 128)).any(); open(p, 'wb').write(head + o.tobytes())
