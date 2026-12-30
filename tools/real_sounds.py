"""Sounds made from recordings (ASSET_CREDITS.md names them). Usage: real_sounds.py <folder with 1714/1714.flac and 2452/2452.flac>
WindLoop: a steady stretch of a storm heard from inside a house, folded into a loop. Crash, Crash2, Crash3: one body falling, dulled by snow, tumbling on, with snow thrown up."""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

SRC, OUT, SR = Path(sys.argv[1]), Path(__file__).resolve().parents[1] / "Assets/Alpspace/Audio", 32000
R = np.random.default_rng(1714)


def read(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def save(name, x, lufs):
    p = OUT / f"{name}.wav"
    x = (x - x.mean()) / np.abs(x).max() * .5
    long = name.endswith("Loop")

    def put(y):
        wavfile.write(p, SR, (y * 32767).round().astype(np.int16))
        q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", ("" if long else "apad=pad_dur=3,") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        whole, short = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", q)[-1]), max(float(v) for v in re.findall(r" S:\s*(-?[\d.]+)", q))
        return whole if long else short, float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", q)[-1])
    loud, peak = put(x)
    loud, peak = put(x * 10 ** (min(-1 - peak, lufs - loud) / 20))
    print(f"{name:9} {len(x) / SR:5.2f} s  {loud:6.1f} LUFS  peak {peak:5.1f} dB")


storm = read(SRC / "1714/1714.flac")
hop, long, fade = SR // 4, 13 * SR, int(1.6 * SR)
low = band(storm, 45, 2600)
loud = np.array([20 * np.log10(np.sqrt((low[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(low) - hop, hop)])
n = long // hop
at = min(range(8, len(loud) - n - 8), key=lambda i: loud[i:i + n].std() + .5 * abs(loud[i:i + 6].mean() - loud[i + n - 6:i + n].mean()))
x = low[at * hop:at * hop + long]
print(f"steady stretch from {at / 4:.1f} s, swells {loud[at:at + n].std():.1f} dB, whole recording {loud.std():.1f} dB")
a = np.sqrt(np.linspace(0, 1, fade))
y = x[:-fade].copy()
y[:fade] = y[:fade] * a + x[-fade:] * a[::-1]
save("WindLoop", y, -24)

fall = read(SRC / "2452/2452.flac")
fall = fall[max(0, np.argmax(np.abs(fall) > .06 * np.abs(fall).max()) - SR // 200):]
BLOWS = (((0, 1, 1), (.34, .86, .45), (.68, .97, .22)), ((0, .9, 1), (.27, 1.08, .5)), ((0, 1.1, 1), (.4, .92, .38), (.62, 1.02, .3)))  # when, pitch, how hard
for k, name in enumerate(("Crash", "Crash2", "Crash3")):
    x = np.zeros(int(1.5 * SR))
    for t, pitch, how in BLOWS[k]:
        one = np.interp(np.arange(0, len(fall) - 1, pitch), np.arange(len(fall)), fall)
        one = band(one, 38, 1900) + .12 * band(one, 1900, 6000)  # snow takes the hard top of a tiled floor
        i = int(t * SR)
        m = min(len(one), len(x) - i)
        x[i:i + m] += one[:m] / np.abs(one).max() * how
        s = np.arange(len(x) - i) / SR
        x[i:] += .07 * how * band(R.normal(0, 1, len(s)), 500, 6500) * np.minimum(s / .02, 1) * np.exp(-s * (5 + k))
    x[-SR // 10:] *= np.linspace(1, 0, SR // 10)
    env = signal.sosfiltfilt(signal.butter(1, 18, fs=SR, output="sos"), np.abs(x)).clip(1e-4)
    save(name, np.tanh(2.2 * x / np.maximum(env / env.max(), .12) ** .3 / np.abs(x).max()), -24)  # the first blow's spike held down, or the whole would have to be quiet
