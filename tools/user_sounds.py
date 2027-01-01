"""Sounds the player tests handed in one by one, cut, levelled and written to Assets/ThirdParty/Sounds (out of git), where RideBuild.Clip looks first.
Usage: user_sounds.py <folder with the files>"""
import glob
import sys

import numpy as np
import soundfile as sf
from scipy import signal
import subprocess

SR, OUT, IN = 48000, "Assets/ThirdParty/Sounds/", sys.argv[1]
S = lambda s: int(round(s * SR))


def read(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", glob.glob(f"{IN}/{glob.escape(f)}*.mp3")[0], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(float)


def ends(x, a, b):
    x = x.copy(); x[:S(a)] *= np.linspace(0, 1, S(a)); x[-S(b):] *= np.cos(np.linspace(0, np.pi / 2, S(b))) ** 2; return x


def even(x, win, most):
    n = S(win); e = np.sqrt(signal.fftconvolve(np.pad(x ** 2, n, mode="reflect"), np.hanning(2 * n) / n, "same")[n:-n].clip(1e-12)); return x * (np.median(e) / e).clip(1 / most, most)


def loop(x, over):
    n = S(over); k = np.linspace(0, np.pi / 2, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sin(k) + x[-n:] * np.cos(k); return y


def lufs(x):
    y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x); y = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y); return -.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12)


def to(x, level):
    x = x * 10 ** ((level - lufs(x)) / 20); top = 10 ** (-1 / 20); knee = top * .7; a = np.abs(x); return np.where(a > knee, np.sign(x) * (knee + (top - knee) * np.tanh((a - knee) / (top - knee))), x)


def write(n, x):
    sf.write(OUT + n + ".wav", x, SR, subtype="PCM_16"); print(f"{n:12} {len(x) / SR:5.2f} s  {lufs(x):6.1f} LUFS  peak {20 * np.log10(np.abs(x).max()):5.1f}")


x = read("Snowboard_driving_th"); write("CarveLoop", to(loop(even(x[S(.3):S(9.0)], .5, 3.), 1.2), -22))  # its swells stay, only the big ones are levelled: it runs the whole ride
x = read("Snowboard_landing_in"); x = ends(x[:S(.95)], .002, .5); write("LandHard", x / np.abs(x).max() * 10 ** (-1 / 20))  # after a big jump only; the small one stays
x = read("happy_old_dog_gettin"); was = lambda n: lufs(sf.read(f"Assets/Alpspace/Audio/{n}.wav")[0])
write("HutDog", to(ends(x[S(1.4):S(2.1)], .03, .15), was("HutDog")))  # one sound when it wakes
write("HutDogPurr", to(ends(x[S(3.1):S(4.75)], .04, .3), was("HutDogPurr")))  # while one pets it, every 5.5 s at the most
