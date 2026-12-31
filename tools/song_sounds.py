"""Ride cues cut from the world's own songs (split into drums, bass, other by demucs) and two CC0 recordings. No tone and no noise is computed here: only cut, play faster or slower, layer.
Usage: song_sounds.py <folder with stems> <folder with 1714/1714.flac and 2452/2452.flac> <out folder>"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

STEMS, RAW, OUT = (Path(a) for a in sys.argv[1:4])
SR = 44100
SEC = lambda s: int(round(s * SR))


def cut(song, t, long, stems="other", fade=.012, pre=.003):
    x = sum(sf.read(STEMS / f"{song}_{s}.flac", start=SEC(t - pre), frames=SEC(long + pre), always_2d=True)[0].mean(1) for s in stems.split("+"))
    a, b = SEC(pre), min(SEC(fade), len(x) // 2)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x / np.abs(x).max()


def raw(name, t=0, long=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(RAW / name / f"{name}.flac")] + (["-t", str(long)] if long else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(float)


def play(x, speed):
    """plays the cut at a speed, or along a curve of speeds (a hand on the record)"""
    v = np.full(int(len(x) / speed), speed) if np.isscalar(speed) else np.asarray(speed, float)
    return np.interp(np.cumsum(v) - v[0], np.arange(len(x)), x, right=0)


def curve(long, *points):
    t, v = zip(*points)
    return np.interp(np.linspace(0, 1, SEC(long)), t, v)


def band(x, lo=None, hi=None, order=2):
    if lo: x = signal.sosfilt(signal.butter(order, lo, "high", fs=SR, output="sos"), x)
    if hi: x = signal.sosfilt(signal.butter(order, hi, "low", fs=SR, output="sos"), x)
    return x


def shape(x, *points):
    t, v = zip(*points)
    return x * np.interp(np.linspace(0, 1, len(x)), t, v)


def mix(long, *layers):
    y = np.zeros(SEC(long))
    for t, gain, x in layers:
        a = SEC(t); x = x[:len(y) - a]; y[a:a + len(x)] += gain * x
    return y


def glue(x, drive=1.6):
    return np.tanh(x / np.abs(x).max() * drive) / np.tanh(drive)


def loud(p):
    q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "apad=pad_dur=1,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return max(float(v) for v in re.findall(r" M:\s*(-?[\d.]+)", q)), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", q)[-1]), float(re.findall(r"I:\s+(-?[\d.]+) LUFS", q)[-1])


def save(name, x, want, loop=False):
    p = OUT / f"{name}.wav"
    x = band(x, 32) if not loop else x
    if not loop:
        x = x[:np.nonzero(np.abs(x) > 3e-4 * np.abs(x).max() * 4)[0][-1] + 1]
        x[:64] *= np.linspace(0, 1, 64); n = min(SEC(.03), len(x) // 6); x[-n:] *= np.linspace(1, 0, n) ** 2
    x = x / np.abs(x).max() * .7
    sf.write(p, x, SR, subtype="PCM_16"); m, pk, i = loud(p)
    x = x * 10 ** (min(-1.2 - pk, want - (i if loop else m)) / 20); sf.write(p, x, SR, subtype="PCM_16"); m, pk, i = loud(p)
    print(f"{name:14} {len(x) / SR:5.2f} s  {(i if loop else m):6.1f} LUFS  peak {pk:5.1f}", flush=True)


# --- the band: guitar stabs that stop dead, funk scratches, single drums
D = [cut("tricky", t, .235) for t in (139.912, 143.110, 146.312)]           # the stabs before the last chorus, on D
A = [cut("tricky", t, .235) for t in (140.311, 143.514, 146.712)]           # and on A
E5 = [cut("down", t, .74, fade=.12) for t in (149.680, 148.078, 197.671)]   # long chord on E
G7 = [cut("move", t, n, fade=.1) for t, n in ((172.852, .92), (154.963, .98), (152.498, .66))]
CHK = [cut("move", t, .11, fade=.05) for t in (165.319, 165.634, 167.779, 168.098, 170.248, 170.562, 170.867, 171.171)]
SNARE = [cut("riding", 87.197, .40, "drums", .15), cut("together", 144.756, .40, "drums", .12), cut("send", 112.240, .28, "drums", .08)]
KICK = [cut("move", 154.045, .30, "drums", .1), cut("tricky", 139.712, .34, "drums", .1), cut("fresh", 129.386, .40, "drums", .1)]
TOM = [cut("show", 119.269, .45, "drums", .2), cut("move", 57.903, .29, "drums", .1), cut("move", 115.512, .29, "drums", .1), cut("show", 90.589, .29, "drums", .1)]
CRASH = [cut("launch", 138.675, .27, "drums", .05), cut("slope", 183.628, .26, "drums", .05), cut("slope", 185.770, 1.30, "drums", .4), cut("launch", 91.118, 2.6, "drums", .8), cut("show", 150.074, .60, "drums", .2)]
STICK = [cut("meet", t, .06, "drums", .02) for t in (4.205, 8.925, 10.107)]
RIM = [cut("together", 95.280, .24, "drums", .1), cut("fast", 47.956, .30, "drums", .12)]
ROLL = cut("tricky", 136.111, 1.63, "drums", .01)
FALL = raw("2452"); FALL = FALL[max(0, np.argmax(np.abs(FALL) > .06 * np.abs(FALL).max()) - 200):]; FALL /= np.abs(FALL).max()
STORM = raw("1714", 20, 40); STORM /= np.abs(STORM).max()


def scratch(x, *moves):  # moves: seconds, speed there; the record goes to and fro under the hand
    v = np.concatenate([s * np.sin(np.linspace(0, np.pi, SEC(t))) for t, s in moves]); at = np.cumsum(v); at -= at.min()
    return np.interp(at, np.arange(len(x)), x, right=0) * np.minimum(1, np.abs(v) * 2)


def gust(at, long, speed=1.0, lo=60, hi=5000):
    x = play(STORM[SEC(at):SEC(at) + int(SEC(long) * max(1, speed)) + 9], speed)[:SEC(long)]; x = band(x, lo, hi); return x / np.abs(x).max()


def snow(at, long, k=.7):  # a handful of loose stuff: the wash of a cymbal and the storm, slowed down and dulled
    x = play(CRASH[3][SEC(.25 + at):], .42)[:SEC(long)]; x = band(x, 260, 3400); return shape(x / np.abs(x).max(), (0, 1), (.12, .7), (.45, .22), (1, 0)) * k + shape(gust(3 + at * 7, long, 1.6, 200, 4200), (0, .8), (.3, .4), (1, 0)) * .35


def body(speed, hi=1900): x = play(FALL, speed); return band(x, 40, hi) + .1 * band(x, 1900, 6000)


def drop(x, long, to=.12): return play(x, curve(long, (0, 1), (.25, .8), (1, to)))


OUT.mkdir(parents=True, exist_ok=True)
for k in range(3):
    c = CHK[2 * k:] + CHK[:2 * k]
    save(f"Trick1_{k + 1}", glue(mix(.50, (0, .9, [D, A, D][k][k]), (0, .55, SNARE[k]), (0, .4, KICK[0]), (.215, .42, c[0]), (.315, .30, c[1])), 2.2), -13)
    save(f"Trick2_{k + 1}", glue(mix(.72, (0, .8, D[k][:SEC(.17)] * np.linspace(1, .8, SEC(.17))), (0, .5, KICK[0]), (.18, 1, A[k]), (.18, .65, SNARE[(k + 1) % 3]), (.18, .5, KICK[1]), (.42, .45, c[2]), (.52, .5, c[3]), (.60, .3, c[4]))), -12)
    end = [E5[0], E5[2], G7[1]][k]
    save(f"Trick3_{k + 1}", glue(mix(1.35, (0, .75, D[k][:SEC(.16)]), (0, .5, KICK[0]), (.16, .85, A[k][:SEC(.16)]), (.16, .5, SNARE[0]), (.32, 1, end), (.32, .7, KICK[1]), (.32, .55, CRASH[2]), (.32, .5, SNARE[1]), (.94, .4, scratch(CHK[k] if k else D[0], (.09, 1.6), (.08, -1.5), (.12, 1.9))))), -11.5)
for k in range(2):
    roll = shape(ROLL[-SEC(.46):], (0, .1), (1, .9))
    save(f"Special_{k + 1}", glue(mix(2.3, (0, .7, roll), (.0, .45, shape(play(CRASH[3][:SEC(.5)][::-1], 1.08), (0, 0), (1, 1))), (.46, 1, G7[k]), (.46, .8, KICK[2]), (.46, .7, CRASH[2]), (.46, .6, SNARE[1]), (.46, .55, TOM[0]), ([1.46, 1.38][k], .55, A[k][:SEC(.15)]), ([1.46, 1.38][k], .5, SNARE[0]), ([1.64, 1.56][k], .7, D[k]), ([1.64, 1.56][k], .7, KICK[1]), ([1.64, 1.56][k], .4, CRASH[4])), 2.3), -11)
band_end = cut("fresh", 158.590, 2.05, "drums+bass+other", .5)
save("Unlock_1", glue(mix(2.1, (0, 1, band_end), (.99, .35, CRASH[2]))), -12)
save("Medal_1", glue(mix(3.3, (0, .6, shape(ROLL[-SEC(.95):], (0, .05), (1, 1))), (.95, 1, cut("slope", 185.660, 1.75, "drums+bass+other", .8)), (.95, .75, G7[0]), (.95, .6, CRASH[2]), (.95, .7, KICK[2]), (2.07, .5, D[0][:SEC(.15)]), (2.25, .8, play(E5[0], 2 ** (3 / 12))), (2.25, .7, KICK[1]), (2.25, .5, CRASH[4])), 2.3), -11)
for k in range(3):
    save(f"Gate_{k + 1}", mix(.24, (0, .8, CHK[[1, 3, 5][k]]), (0, .5, RIM[0]), (.085, .35, CHK[[0, 2, 4][k]])), -18)
    save(f"Beep_{k + 1}", glue(mix(.2, (0, 1, STICK[k]), (0, .7, play(RIM[1], 1.25)[:SEC(.18)]), (0, .6, TOM[2][:SEC(.18)])), 3), -18)
    save(f"Jump_{k + 1}", mix(.50, (0, .7, play(KICK[0], [1.25, 1.3, 1.2][k])), (0, .55, snow(.2 * k, .26)), (.01, .6, shape(play(band(CRASH[3], 300)[::-1][SEC(1.2 + .3 * k):], curve(.42, (0, .35), (1, 1.15))), (0, .1), (.55, 1), (1, 0))), (0, .45, shape(gust(5 + 6 * k, .5, 1.9, 150, 5000), (0, .3), (.4, 1), (1, 0)))), -17)
    save(f"LandHard_{k + 1}", glue(mix(.85, (0, .9, play(TOM[0], [.72, .78, .68][k])), (0, .7, KICK[2]), (0, .8, body([.8, .86, .75][k])), (.01, .35, band(play(SNARE[k], .55), 120, 2600)), (.02, .8, snow(.25 * k, .8)))), -13)
    save(f"Crash_{k + 1}", glue(mix(1.65, (0, .5, scratch(D[k], (.05, 2.6), (.07, -2.2))), (.09, 1, body([.8, .9, .74][k])), (.09, .8, play(TOM[0], .75)), (.09, .8, snow(.2 * k, .9)), *[(t + .02 * k, g, play([TOM[1], TOM[3], TOM[2]][j % 3], v)) for j, (t, g, v) in enumerate(((.36, .5, 1.1), (.52, .55, .9), (.74, .45, .75), (1.0, .35, .62)))], (.40, .6, body(1.05)), (.78, .4, body(.92)), (.55, .5, snow(.6 - .2 * k, 1.0)), ([1.18, 1.1, 1.25][k], .32, shape(play(CRASH[4], [1.5, 1.35, 1.65][k]), (0, 1), (1, .2))))), -12)
    save(f"RailHit_{k + 1}", glue(mix(.42, (0, 1, shape(band(play(CRASH[k % 2], [.8, .92, .7][k]), 500), (0, 1), (.35, .5), (1, 0))), (0, .8, play(RIM[0], [.7, .78, .62][k])), (0, .28, KICK[0]), (0, .5, play(CHK[k + 2], .8)), (.055, .4, play(RIM[0], [1.1, 1.2, 1.0][k]))), 1.9), -14)
for k in range(4):
    save(f"Land_{k + 1}", mix(.55, (0, .8, play([TOM[1], TOM[3], TOM[2], TOM[1]][k], [.78, .8, .7, .7][k])), (0, .6, body([1.0, 1.1, .92, 1.05][k], 1300)), (0, 1, snow(.17 * k, .5))), -16)
for k in range(2):
    save(f"RailWood_{k + 1}", glue(mix(.34, (0, .8, play(RIM[1], [.62, .7][k])), (0, .7, play(STICK[k], .4)), (0, .8, play(TOM[1 + k], .95)), (.05, .3, play(RIM[1], .8)))), -15)
    save(f"Miss_{k + 1}", mix(.62, (0, 1, drop([A, D][k][k], .42)), (0, .3, drop(SNARE[0], .3)), (.40, .55, play(TOM[1 + k], .7))), -16)
save("Go_1", glue(mix(1.25, (0, 1, cut("fast", 109.022, .9, fade=.4)), (0, .8, KICK[1]), (0, .7, CRASH[2]), (0, .6, SNARE[0]), (0, .5, TOM[0]))), -12)

# boost: a blow, then a fire made of storm and cymbal wash, slowed and overdriven, then the air running out
n = SEC(3.6); wash = play(CRASH[3][SEC(.3):SEC(2.4)], .5); wash = np.tile(np.concatenate([wash, wash[::-1]]), 2)[:n]; wash /= np.sqrt((wash ** 2).mean())
deep = band(play(STORM[SEC(6):], .55)[:n], 75, 900); deep /= np.sqrt((deep ** 2).mean())
roar = band(play(STORM[SEC(22):], 2.2)[:n], 250, 4500); roar /= np.sqrt((roar ** 2).mean())
rag = np.abs(play(band(ROLL, 60, 2500), 1.9)); rag = np.resize(np.concatenate([rag[SEC(.05):SEC(.8)], rag[SEC(.05):SEC(.8)][::-1]]), n); rag = band(rag, None, 26); rag /= rag.mean()  # the flutter is the snare roll
fire = np.tanh((.8 * deep + 1.15 * roar * (.45 + .55 * rag) + .42 * wash * (.6 + .4 * rag)) * .55)
f = SEC(.6); w = np.sqrt(np.linspace(0, 1, f)); loop = fire[:-f].copy(); loop[:f] = loop[:f] * w + fire[-f:] * w[::-1]
save("BoostLoop", loop, -19, True)
for k in range(2):
    dive = play(E5[k], curve(.5, (0, .5), (.35, 1.9), (1, 2.6)))
    save(f"Boost_{k + 1}", glue(mix(1.25, (0, 1, play(KICK[2], .8)), (0, .8, play(TOM[0], .6)), (0, .6, CRASH[k]), (.0, .55, shape(dive, (0, .8), (.6, .7), (1, 0))), (0, 1.1, shape(fire[SEC(.4 * k):SEC(.4 * k + 1.25)], (0, .5), (.12, 1), (.45, .7), (1, .0)))), 1.9), -11.5)
    save(f"BoostEnd_{k + 1}", mix(.95, (0, 1, shape(play(fire, curve(.95, (0, 1), (1, .3))), (0, .8), (.25, .5), (1, 0))), (0, .5, shape(play(CRASH[3][SEC(.4 * k):], curve(.8, (0, 1.2), (1, .35))), (0, 1), (1, 0))), (.0, .4, play(CHK[k], .6))), -17)
