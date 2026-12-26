"""The hut's lamps, sun and sky in one list. Run with Python it writes output/hub/deliver/Assets/Alpspace/Hub/hub_lights.json;
hub_show.py lights the pictures from that same file. Unity hub-local metres, linear colours.
strength is the value the lightmap gets on a white surface facing the light: for the sun as it is, for a point light at 1 m, for the
sky and light panels their radiance."""
import json, math, os
import hub_layout as L
OUT = os.path.join(L.WORK, 'deliver', 'Assets', 'Alpspace', 'Hub', 'hub_lights.json')
r3 = lambda p: [round(float(x), 3) for x in p]
def lights():
    F = L.FIRE; o = []
    pt = lambda n, p, c, s, rad: o.append(dict(name=n, type='point', position=r3(p), color=c, strength=s, radius=rad))
    pt('Fire', (F[0], .98, F[1]), [1, .54, .22], 2.2, .24); pt('FireLow', (F[0], .62, F[1]), [1, .38, .10], .28, .20)
    k = 0
    for a, b, sg, n in L.STRINGS_IN:
        for p in L.catenary(a, b, sg, n + 2)[1:-1]: pt(f'Bulb{k}', (p[0], p[1] - .095, p[2]), [1, .75, .46], .15, .035); k += 1
    for k in range(6): t = math.radians(k * 60 + 15); pt(f'Chandelier{k}', (L.TABLE[0] + .82 * math.cos(t), 2.47, L.TABLE[1] + .82 * math.sin(t)), [1, .76, .48], .5, .06)
    for i, z in enumerate((-12.45, -10.65, -8.85)): pt(f'Bar{i}', (6.3, 2.55, z), [1, .78, .5], .95, .12)
    for i, z in enumerate(L.RACK_LAMPS): pt(f'Rack{i}', (6.665, 2.665, z), [1, .80, .55], 2.0, .05)
    for i, x in enumerate(L.PIC_X): pt(f'Picture{i}', (x, L.PIC_LAMP[1] - .012, L.PIC_LAMP[0]), [1, .80, .55], 1.25, .05)
    for i, (z, y) in enumerate(L.CASE_LAMPS):
        for j, x in enumerate(L.CASE_X): pt(f'Cabinet{i}{j}', (x, z - .02, y), [1, .80, .55], .20, .02)
    for i, x in enumerate((3.15, 5.05)): pt(f'Long{i}', (x, 1.96, -5.9), [1, .77, .49], .30, .10)
    pt('Jukebox', (-6.95, 1.15, -2.66), [1, .66, .34], .12, .16); pt('NookLantern', (-5.4, 1.06, -4.03), [1, .60, .28], .03, .03); pt('ShelfLantern', (7.50, 2.13, -9.17), [1, .60, .28], .03, .03)
    pt('Lantern', (-7.66, .99 + .16, -10.05), [1, .52, .18], .035, .03)
    n = len(o); pt('Campfire', (L.BOWL[0], .98, L.BOWL[1]), [1, .52, .20], 1.3, .24); pt('FireDish', (-16.12, .72, 5.20), [1, .52, .20], .6, .2)
    for i, x in enumerate((-2.12, 2.12)): pt(f'DoorLantern{i}', (x, 2.37, -.94), [1, .62, .30], .16, .05)
    k = 0
    for a, b, sg, m in L.STRINGS_OUT:
        for p in L.catenary(a, b, sg, m + 2)[1:-1]: pt(f'YardBulb{k}', (p[0], p[1] - .10, p[2]), [1, .75, .46], .09, .035); k += 1
    o, out = o[:n], o[n:]
    return dict(about='Alpspace hut light list, written by tools/hub_lights.py. Unity hub-local metres, linear colours. strength: lightmap value on a white surface facing the light (sun), at 1 m (point, inverse square falloff), or radiance (sky).',
        sun=dict(direction=[.74, -.36, -.57], color=[1, .74, .44], strength=6.0, shadowSpreadDegrees=1.0, affects='hut inside only; the terrace has the sun of First Thaw (0.62, -0.60, -0.50). Turned 15 degrees so the patches reach the sofa. Outer eaves must not cast shadows for it'),
        sky=dict(color=[.36, .52, .95], strength=4.0, affects='hut inside only'), lights=o,
        outside=dict(about='For the terrace, walls, roof and summit (bake two): the slope\'s own sun and sky, these lamps and the inside lamps', sun=dict(direction=[.6219, -.6019, -.5015], color=[.86, .775, .64], strength=1.0, shadowSpreadDegrees=1.0), sky=dict(color=[.36, .52, .95], strength=.46), lights=out))
if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True); d = lights(); s = json.dumps(d, indent=1)
    import re; s = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', s); open(OUT, 'w', encoding='utf-8', newline='\n').write(s + '\n'); print(OUT, len(d['lights']), 'lamps')
