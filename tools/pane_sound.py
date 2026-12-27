"""A wet finger on misted glass, looped; the graph turns it up and higher the faster the finger goes. python tools/pane_sound.py   (needs numpy, scipy and ffmpeg)"""
from pathlib import Path
src = (Path(__file__).parent / 'make_sounds.py').read_text(encoding='utf-8'); exec(compile(src[:src.index('# loops the ride graph drives')], 'make_sounds.py', 'exec'))
R = np.random.default_rng(58)
s = 3.2; f = 1050 * slow(s, 5, .86, 1.16) * slow(s, 13, .97, 1.03); p = 2 * np.pi * np.cumsum(f) / SR; grip = slow(s, 5, 0, 1) ** 2 * slow(s, 17, .35, 1)  # it catches and lets go
squeak = (np.sin(p) + .38 * np.sin(2 * p + .4) + .16 * np.sin(3 * p + 1.1)) * grip * (1 + .35 * np.sin(2 * np.pi * np.cumsum(62 * slow(s, 9, .8, 1.25)) / SR))
save('PaneSqueakLoop', loop(.55 * squeak + .55 * band(noise(s), 500, 3200) * slow(s, 11, .5, 1) + .20 * band(noise(s), 120, 420) * slow(s, 6, .4, 1)), -26)
