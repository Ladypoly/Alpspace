"""Runaway Express: the voice of an engine that waits under steam, made from noise and sines alone: a breathing hiss, the pump's slow beat, and once a round the whistle. -> Assets/Alpspace/Rails/Waiting.wav (11 s, loops)"""
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

R, T = 32000, 11.0
n = int(R * T)
t = np.arange(n) / R
rng = np.random.default_rng(7)


def band(lo, hi, seed):
    x = np.random.default_rng(seed).standard_normal(n * 2)
    return sosfilt(butter(3, [lo, hi], "band", fs=R, output="sos"), x)[n:]


def loop(x, fade=1.0):
    """The last second melts into what comes before the first."""
    k = int(R * fade)
    w = np.linspace(0, 1, k)
    y = x.copy()
    y[-k:] = x[-k:] * np.sqrt(1 - w) + x[:k][::-1] * np.sqrt(w)
    return y


hiss = loop(band(1800, 9000, 1)) * (.55 + .25 * np.sin(2 * np.pi * t * 3 / T) + .1 * np.sin(2 * np.pi * t * 7 / T))
low = loop(band(60, 260, 2)) * .8
beat = np.zeros(n)
for k in range(10):  # the air pump: two soft strokes
    for d, a in ((0, 1.0), (.34, .7)):
        s = t - (k * 1.1 + d + .05)
        beat += np.where(s > 0, np.exp(-np.maximum(s, 0) * 13) * (1 - np.exp(-np.maximum(s, 0) * 300)), 0) * a
pump = beat * (band(120, 900, 3) * 1.4 + band(1500, 5000, 4) * .5)
w0, w1 = .15, 1.75  # the whistle: a chord of three pipes that bends up as the steam comes, with breath in it
env = np.clip((t - w0) / .16, 0, 1) * np.clip((w1 - t) / .38, 0, 1)
bend = 1 - .055 * np.exp(-np.maximum(t - w0, 0) * 9) - .05 * np.clip((t - w1 + .35) / .35, 0, 1)
wh = np.zeros(n)
for f, a in ((466, 1), (587, .85), (740, .7)):
    ph = 2 * np.pi * np.cumsum(f * bend * (1 + .004 * np.sin(2 * np.pi * 5.6 * t))) / R
    wh += a * (np.sin(ph) + .33 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .06 * np.sin(4 * ph))
echo = np.zeros(n)
for d, a in ((.41, .22), (.83, .13), (1.37, .08), (2.1, .045)):  # it comes back from the mountains
    k = int(d * R)
    echo[k:] += (wh * env)[:-k] * a
x = hiss * .10 / hiss.std() * .5 + low * .06 / low.std() * .6 + pump * .22 / np.abs(pump).max() + (wh * env + echo) * .16 + env * band(2500, 8000, 5) * .05
x = x / np.abs(x).max() * .84
out = Path(__file__).resolve().parents[2] / "Assets/Alpspace/Rails/Waiting.wav"
with wave.open(str(out), "wb") as f:
    f.setnchannels(1), f.setsampwidth(2), f.setframerate(R)
    f.writeframes((x * 32767).astype("<i2").tobytes())
print("peak .84, rms dB", round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), "seam", round(float(abs(x[0] - x[-1])), 3))

# a train at speed: exhaust beats, every fourth a little louder, wheels over the joints, a roar below. 6 s, loops -> Passing.wav
T2 = 6.0
m = int(R * T2)
t = np.arange(m) / R


def band2(lo, hi, seed):
    y = np.random.default_rng(seed).standard_normal(m * 2)
    return sosfilt(butter(3, [lo, hi], "band", fs=R, output="sos"), y)[m:]


puff, click = np.zeros(m), np.zeros(m)
beats = 48
for k in range(beats):
    s = (t - k * T2 / beats) % T2
    puff += np.exp(-s * 26) * (1 - np.exp(-s * 500)) * (1.0, .72, .84, .70)[k % 4]
for k in range(9):
    for d, a in ((0, 1), (.075, .8), (.31, .7), (.385, .6)):
        s = (t - k * T2 / 9 - d) % T2
        click += a * np.exp(-s * 60)
y = puff * (band2(140, 1100, 11) * 1.1 + band2(1100, 4800, 12) * .55) + click * band2(700, 3800, 13) * .55
r = band2(45, 240, 14) * .8 + band2(1500, 7000, 15) * .12
k = int(R * .8)
w = np.linspace(0, 1, k)
r[-k:] = r[-k:] * np.sqrt(1 - w) + r[:k][::-1] * np.sqrt(w)
y = y / y.std() * .13 + r / r.std() * .07
y = np.tanh(y * 1.3)
k = int(R * .06)
w = np.linspace(0, 1, k)
y[-k:] = y[-k:] * np.sqrt(1 - w) + y[:k][::-1] * np.sqrt(w)
y = y / np.abs(y).max() * .55
out = out.with_name("Passing.wav")
with wave.open(str(out), "wb") as f:
    f.setnchannels(1), f.setsampwidth(2), f.setframerate(R)
    f.writeframes((y * 32767).astype("<i2").tobytes())
print("passing rms dB", round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "seam", round(float(abs(y[0] - y[-1])), 3))
