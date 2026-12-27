"""The snow of the acts, seen from close by: a tile of heaped, broken snow, every size of lump in it from the width of the tile down to crumbs, no two alike and none in rows. Red and green: how it leans, blue: how high it is.
-> Assets/Alpspace/Shaders/ActGrain.png. python tools/act_grain.py"""
import os
import numpy as np
from PIL import Image
N = 512; r = np.random.default_rng(4); f = np.fft.fftfreq(N, 1 / N); q = np.hypot(*np.meshgrid(f, f)); q[0, 0] = 1
def cloud(steep, low=1., high=N / 5): a = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * q ** -steep * (q >= low) * np.exp(-(q / high) ** 2))); return (a - a.mean()) / a.std()
def at(a, dx, dy): # the tile read at places moved by dx, dy; it goes on at its edges
    y, x = np.mgrid[0:N, 0:N]; x, y = x + dx, y + dy; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; g = lambda p, s: a[s % N, p % N]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
heap = -np.abs(cloud(2.1, 2.)) ** .8; heap = heap - heap.mean(); heap /= heap.std() # round backs with creases between them, as where snow has slid and piled up
h = at(.75 * cloud(2.5, 1.) + .55 * heap, 9 * cloud(2.4), 9 * cloud(2.4)) + .10 * cloud(1.25, 24.); h = np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-(q / 95) ** 2))); h = (h - h.mean()) / h.std()
dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; k = 3.2 * max(dx.std(), dy.std())
im = Image.fromarray((np.stack([.5 - .5 * np.clip(dx / k, -1, 1), .5 + .5 * np.clip(dy / k, -1, 1), np.clip(.5 + h * .17, 0, 1)], -1) * 255).astype('uint8')).resize((256, 256), Image.BOX)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets/Alpspace/Shaders/ActGrain.png'); im.save(out); print(out, os.path.getsize(out))
