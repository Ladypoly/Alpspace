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
    for k in range(6): t = math.radians(k * 60 + 15); pt(f'Chandelier{k}', (L.TABLE[0] + .82 * math.cos(t), 2.9, L.TABLE[1] + .82 * math.sin(t)), [1, .76, .48], .5, .06)
    for i, z in enumerate((-12.9, -11.1, -9.3)): pt(f'Bar{i}', (7.6, 2.75, z), [1, .78, .5], .5, .12)
    pt('Lantern', (-8.96, .99 + .16, -10.7), [1, .52, .18], .035, .03)
    return dict(about='Alpspace hut light list, written by tools/hub_lights.py. Unity hub-local metres, linear colours. strength: lightmap value on a white surface facing the light (sun), at 1 m (point, inverse square falloff), or radiance (sky).',
        sun=dict(direction=[.74, -.36, -.57], color=[1, .74, .44], strength=6.0, shadowSpreadDegrees=1.0, affects='hut inside only; the terrace keeps the slope sun (0.55, -0.42, -0.72). Turned 15 degrees so the patches reach the sofa. Outer eaves must not cast shadows for it'),
        sky=dict(color=[.36, .52, .95], strength=4.0, affects='hut inside only'), lights=o)
if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True); d = lights(); s = json.dumps(d, indent=1)
    import re; s = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', s); open(OUT, 'w', encoding='utf-8', newline='\n').write(s + '\n'); print(OUT, len(d['lights']), 'lamps')
