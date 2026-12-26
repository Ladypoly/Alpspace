"""Light of the hut's inside after a change, without a new bake in Unity. Cycles lights the hut as it was baked last and as it is now, with the same
lamps, sun and sky (hub_show.py do=bake, about 40 s on the graphics card). The room's own maps keep their light and take over only what differs;
the new pieces (HutFine) take the Cycles light as it is. Cycles and the Unity bake agree within 4 %.
  hub_show.py -- do=bake unity=1 res=2048 spp=512 cells=Corner,Room      tag=cb_ blend=<hut of the last Unity bake> lights=<its hub_lights.json>
  hub_show.py -- do=bake unity=1 res=2048 spp=512 cells=Corner,Room,Fine tag=ca_
  python tools/hub_fine_light.py
Needs the maps of the last Unity bake in output/hub/light_base. The next Unity bake of the hut writes the same files and replaces them."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LI = os.path.join(R, 'Assets', 'Alpspace', 'Hub', 'Light'); BASE = os.path.join(R, 'output', 'hub', 'light_base'); LM = os.path.join(R, 'output', 'hub', 'corner', 'lm'); K = np.float32((.970, .960, .950))      # blue, green, red: Unity's bake against Cycles
rd = lambda p: cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32)
def fill(a):
    """Everything outside the islands takes the nearest light, so smaller mips stay clean."""
    q = distance_transform_edt(a.sum(-1) <= 0, return_distances=False, return_indices=True); return a[q[0], q[1]]
def save(n, a): cv2.imwrite(os.path.join(LI, n + '_final.hdr'), np.maximum(0, a).astype(np.float32)); print(n, 'mean', a.mean((0, 1))[::-1].round(3), 'max', a.max().round(2))
for c in ('Corner', 'Room'):
    o = rd(os.path.join(BASE, f'Hut{c}_final.hdr')); b, a = (np.maximum(0, rd(os.path.join(LM, f'{t}_{c}.exr'))) * K for t in ('cb', 'ca')); la, lb = (cv2.GaussianBlur(x.sum(-1), (0, 0), 1.0) for x in (a, b)); w = np.clip((np.abs(la - lb) / (.5 * (la + lb) + .03) - .06) / .30, 0, 1)
    w = cv2.GaussianBlur(cv2.dilate(w, np.ones((3, 3))), (0, 0), .8)[..., None]; w[(la + lb) <= 1e-5] = 0; print(c, 'texels changed %.1f %%' % (100 * (w > .3).mean())); save('Hut' + c, (o + (a - b) * (w > .02)) * (1 - w) + a * w)
f = fill(np.maximum(0, rd(os.path.join(LM, 'ca_Fine.exr'))) * K); f = np.minimum(f, 8)      # the brass right beside a bulb would shine into its neighbours
save('HutFine', cv2.resize(f, (1024, 1024), interpolation=cv2.INTER_AREA))
