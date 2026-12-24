"""Printed cloth for the three mode gates and flags, in the same letters, colours and icons as before.
blender -b --factory-startup --python tools/hub_prints.py    writes output/hub/art/cloth_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_art_lib as A
from hub_art_lib import *
def checker(c, x0, y0, x1, y1, n, a=WHITE, b=INK):
    s = (y1 - y0) / n; m = round((x1 - x0) / s)
    for i in range(m):
        for j in range(n): c.poly([(x0 + i * s, y0 + j * s), (x0 + (i + 1) * s, y0 + j * s), (x0 + (i + 1) * s, y0 + (j + 1) * s), (x0 + i * s, y0 + (j + 1) * s)], a if (i + j) % 2 else b)
W, H, P = 3.974, 1.0, 312
c = C(W, H, P, RED); checker(c, 0, 0, .75, 1, 4); checker(c, W - .75, 0, W, 1, 4); c.poly([(.75, 0), (.80, 0), (.80, 1), (.75, 1)], WHITE); c.poly([(W - .8, 0), (W - .75, 0), (W - .75, 1), (W - .8, 1)], WHITE)
c.text('RACE', W / 2, .2, .60, WHITE, .1, .16, .05, INK); c.save('cloth_race')
c = C(W, H, P, YEL)
for s in (0, 1):
    for k in range(3): x = k * .34 - .30; q = [(x, 0), (x + .17, 0), (x + .45, 1), (x + .28, 1)]; c.poly(q if not s else [(W - a, b) for a, b in q], INK)
c.poly([(.98, 0), (W - .98, 0), (W - .98, 1), (.98, 1)], YEL); c.star(1.12, .49, .33, INK); c.star(1.12, .49, .26, WHITE); c.star(1.12, .49, .19, ORG); c.text('TRICKS', 2.22, .32, .5, INK, .1, .16, width=1.48); c.save('cloth_tricks')
c = C(W, H, P, BLU); peaks(c, 8, 0, .5, NAVY, WHITE, 9)
c.poly([(.55, .0), (W - .55, .0), (W - .75, .92), (.75, .92)], BLU); c.poly([(.80, .16), (1.12, .78), (1.26, .56), (1.36, .68), (1.62, .16)], NAVY); c.poly([(.99, .53), (1.12, .78), (1.26, .56), (1.17, .47), (1.10, .57), (1.05, .47)], WHITE); c.poly([(1.30, .61), (1.36, .68), (1.45, .50), (1.37, .55)], WHITE)
c.text('FREERIDE', 2.47, .27, .5, WHITE, .1, .16, .04, NAVY, width=1.62); c.save('cloth_free')
c = C(2.42, 1.0, 256, WHITE); checker(c, 0, 0, 2.42, 1, 4); c.save('checker4')
print('prints done')
