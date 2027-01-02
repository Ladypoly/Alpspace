"""The sleigh behind recorded rides, worked out just as the graph does (tools/WatchBuild.cs, the same numbers), fifty steps a second: how it moves, whom it sees, what it comes near.
python sim.py [Map ...]. Also writes the ropes for the scene: Assets/Alpspace/Watch/ropes.json"""
import pickle, sys, json
from rail import *
from scipy.interpolate import PPoly, CubicSpline
BACK_, K, PUSH, TURN, FAR, FORK, ODD = 11., 1.2, 9., 25., 45., 3., 9. # metres behind; stiffness 1/s; most m/s² along the rope; most degrees a second; too far behind: a blink; nearer by so much to the side rope: along it
LOST, EASE, AIM, REST, DEAD, HID, WOE, CALM = 90., .7, 1.6, 75., 12., 1.3, 32., .8 # the friend so far back up the hill: a blink (till then the chair waits and looks round to them; whoever slips back gets up to WOE metres more, a seat with an overview, that melt by CALM a second); how softly the look follows, 1/s; the turning's stiffness; steady view: a blink when the friend is so many degrees off; so far off the middle they may be before it turns at all
IN, OUT_, GAP, CLEAR = 1.6, 2.4, 110., .03 # the cat: seconds it takes to breathe out before a tight place and in after it, and no full cat for less than so many metres
def load(n):
    d = pickle.load(open(OUT + n + "_ropes.pkl", "rb")); return [(q["name"], PPoly(q["c"], q["x"]), q) for q in d["ropes"]]
def breath(hill, ropes):
    """for every rope how full the cat is along it, as keys, and the tight places. Side ropes and the main one agree where they part and meet"""
    tight, speed_ = [], lambda s: speed(hill, np.clip(s, 0, hill.end - 20), hill.few)
    for _, c, _ in ropes:
        s = np.arange(c.x[0], c.x[-1], .5); tight.append([(s[max(a - 3, 0)], s[min(b + 3, len(s) - 1)]) for a, b in index(geo.near(c(s) + [0, CAT, 0], *hill.solid.a, 2.8)[0] < FULL + CLEAR)])
    main = ropes[0][1]; out = []
    for k, (_, c, _) in enumerate(ropes):
        t = list(tight[k])
        if k: t += [q for q in tight[0] if q[1] <= c.x[0] + 30 or q[0] >= c.x[-1] - 30] # before and after it is the main rope
        else: t += [q for j, (_, c2, _) in enumerate(ropes[1:], 1) for q in tight[j] if q[0] < c2.x[0] + 110 or q[1] > c2.x[-1] - 110]
        t = sorted(t); m = []
        for a, b in t:
            if m and a - m[-1][1] < GAP + 75: m[-1][1] = max(b, m[-1][1])
            else: m.append([a, b])
        keys = []
        for a, b in m: va, vb = speed_(np.array([a, b])) if 0 else (float(np.interp(a, SZ[hill.name][0], SZ[hill.name][1])), float(np.interp(b, SZ[hill.name][0], SZ[hill.name][1]))); keys += [(a - va * IN, 1.), (a, 0.), (b, 0.), (b + vb * OUT_, 1.)]
        out.append((keys, [(float(a), float(b)) for a, b in m if b > c.x[0] and a < c.x[-1]]))
    return out
SZ = {}
def quick(hill): z = np.arange(0, hill.end - 2, DZ); SZ[hill.name] = z, speed(hill, z, hill.few)
def index(mask): e = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0])); return list(zip(e[::2], e[1::2] - 1))
def full(keys, s):
    """a soft S between the keys: what Unity's curve with level keys does"""
    if not keys: return np.ones_like(np.asarray(s, float))
    x = np.array([k[0] for k in keys]); y = np.array([k[1] for k in keys]); i = np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2); t = np.clip((s - x[i]) / np.maximum(x[i + 1] - x[i], 1e-6), 0, 1); return y[i] + (y[i + 1] - y[i]) * t * t * (3 - 2 * t)
def follow(hill, ropes, ride, cats=None, steady=False, back=BACK_):
    """out: place 0-2, heading 3, metres behind 4, rope 5, speed 6, how full the cat is 7, blinked 8"""
    dt = .02; t = np.arange(0, ride[-1, 0], dt); body = np.stack([np.interp(t, ride[:, 0], ride[:, c]) for c in (6, 7, 8)], 1); z = np.interp(t, ride[:, 0], ride[:, 3]); i = np.argmax(z > 25); body, t = body[i:], t[i:]; s = z[i]
    main = ropes[0][1]; cur = 0; p = max(0., s - back); v = 0.; fv = 0.; head = None; out = []; blinks = 0; slip = np.zeros(3); calm = 0.; look_ = None; cat = 1.
    woe = 0.; hid = 0.; here = main(p)
    for n_, b in enumerate(body):
        c = ropes[cur][1]; a = np.clip(s, c.x[0], c.x[-1]); q, d = c(a), c(a, 1); step = np.clip(((b - q)[[0, 2]] @ d[[0, 2]]) / (d[[0, 2]] @ d[[0, 2]]), -3, 3); blink = False
        if a != s: step = np.clip(z[i] - s, 0, 0) + ((b - main(s))[[0, 2]] @ main(s, 1)[[0, 2]]) / (main(s, 1)[[0, 2]] @ main(s, 1)[[0, 2]]) # the friend is past the end of the side rope already: measured on the main one
        s = float(np.clip(s + np.clip(step, -3, 3), 0, main.x[-1])); fv += (np.clip(step, -3, 3) / dt - fv) * dt * 3
        woe = min(max(woe + max(-float(np.clip(step, -3, 3)), 0) - CALM * dt, 0), WOE); want = s - back - woe; acc = np.clip((want - p) * K * K + 2 * K * (max(fv, 0) - v), -PUSH, PUSH); v = max(0., v + acc * dt); p = float(np.clip(p + v * dt, 0, main.x[-1])); calm -= dt
        if (want - p > FAR or p - want > LOST) and calm < 0: p, v, blink, calm = max(0., want), max(fv, 0), True, 1.5
        if n_ % 10 == 0: hid = 0. if seen(np.ascontiguousarray((here + [0, EYE, 0])[None]), np.ascontiguousarray((b + [0, .9, 0])[None]), *hill.hide.a)[0] else hid + .2
        # which rope: is the friend nearer to where one rides this way or that. While two ropes still lie together it changes unseen; later only when the friend has been out of sight for a while, by a blink
        def lane(k, w): q = ropes[k][2]; return np.hypot(*(b[[0, 2]] - [np.interp(s, q['zs'], q[w][:, j]) for j in (0, 2)]))
        if cur == 0 or p < ropes[cur][1].x[-1] - 30:
            best, much = -1, 0.
            if cur: more = lane(cur, 'way') - lane(cur, 'line'); best, much = (0, more) if more > much else (best, much)
            for k, (_, r, q) in enumerate(ropes[1:], 1):
                if k == cur or not r.x[0] <= p < r.x[-1] - 40: continue
                more = (lane(cur, 'way') if cur else lane(k, 'line')) - lane(k, 'way')
                if more > much: best, much = k, more
            if best > 0 and cur == 0 and much > FORK and p < ropes[best][2]['until']: slip = main(p) - ropes[best][1](p); cur = best
            if best >= 0 and much > FORK and hid > HID and fv > 3 and calm < 0: cur, hid, blink, slip, calm = best, 0., True, np.zeros(3), 6.
        if cur and p >= ropes[cur][1].x[-1]: cur = 0
        c = ropes[cur][1]; slip = slip * (1 - 2 * dt); P = here = c(p) + slip; blinks += blink
        goal = float(full(cats[cur][0], p)) if cats else 1.; cat = goal if blink or not out else min(goal, cat + dt / OUT_) # never fuller than the place allows; it fills slowly
        # it turns to the friend, as one would, softly; the look runs ahead of a quick one a little
        d = b - P; d[1] = 0; look_ = d if look_ is None or blink else look_ + (d - look_) * EASE * 3 * dt; y = np.degrees(np.arctan2(look_[0], look_[2]))
        if head is None or blink: head = y
        elif steady:
            if abs((np.degrees(np.arctan2(d[0], d[2])) - head + 180) % 360 - 180) > REST and calm < 0: head = y = np.degrees(np.arctan2(d[0], d[2])); blink = True; blinks += 1; calm = 2 + .3 * woe
        else: off = (y - head + 180) % 360 - 180; head += np.clip(np.sign(off) * max(abs(off) - DEAD, 0) * AIM * dt, -TURN * dt, TURN * dt)
        out.append((*P, head, s - p, cur, v, cat, blink))
    return t, body, np.array(out), blinks
if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore"); book, where = {}, {}
    for n in sys.argv[1:] or MAPS:
        h = Hill(n); quick(h); ropes = load(n); cats = breath(h, ropes); rr = lambda x: round(float(x), 2)
        book[n] = [dict(name=a, s=[rr(x) for x in c.x], p=np.round(c(c.x), 3).tolist(), t=np.round(c(c.x, 1), 5).tolist(), cat=[[rr(x), y] for x, y in k[0]] or [[0., 1.]], **(dict(zs=q['zs'].tolist(), way=q['way'].round(2).tolist(), line=q['line'].round(2).tolist(), until=q['until']) if 'zs' in q else {})) for (a, c, q), k in zip(ropes, cats)]
        places = []; L = h.end
        for (a, c, q), k in zip(ropes, cats): places.append((a, [(round(u), round(v)) for u, v in k[1]], 100 * (full(k[0], np.arange(c.x[0], c.x[-1], 1.)) < .5).mean()))
        where[n] = places; print(f"{n}: small on the main way {places[0][2]:.0f} %:", places[0][1], "; side ways", [(a, k) for a, k, _ in places[1:] if k])
        for lane in [k for k in ("line", "calm_line", "pro1") if k in h.rides] + WAYS[n]:
            t, b, o, blinks = follow(h, ropes, h.rides[lane], cats); P = o[:, :3]; e = slice(0, None, 10); near = geo.near(P[e] + [0, MID, 0], *h.solid.a, 2.8)[0]; top = geo.near(P[e] + [0, CAT, 0], *h.solid.a, 2.8)[0]; cat = o[e, 7]; top = np.where(cat > .02, top, 9.)
            vis = seen(np.ascontiguousarray(P[e] + [0, EYE, 0]), np.ascontiguousarray(b[e] + [0, .9, 0]), *h.hide.a); hidden = runs(~vis, t[e], 1); long = max([y - x for x, y in hidden] + [0]); steady = follow(h, ropes, h.rides[lane], cats, True)[3]
            jump = o[:, 8] > 0; ve = np.gradient(gaussian_filter1d(P, 5, axis=0), .02, axis=0); ac = np.gradient(ve, .02, axis=0); ac[np.convolve(jump, np.ones(60), "same") > 0] = np.nan; w = abs(np.gradient(np.unwrap(np.radians(o[:, 3])))) / .02 * 57.3; w[jump] = np.nan; d = b - P; a = np.radians(o[:, 3]); loc = np.stack([d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a), d[:, 1]], 1)
            np.save(OUT + f"see_{n}_{lane}.npy", np.column_stack([loc[e], o[e, 7], vis]).astype(np.float32))
            print(f"   {lane:10s} chair clear {100 * (near >= TIGHT - .1).mean():5.1f} % least {near.min():.2f}, full cat clear {100 * (top >= 1.80).mean():5.1f} % least {min(top.min(), 2.8):.2f} | sees {100 * vis.mean():5.1f} %, gap {long:.0f} s | up-down 95% {np.nanpercentile(abs(ac[:, 1]), 95):.1f} side {np.nanpercentile(np.linalg.norm(ac[:, [0, 2]], axis=1), 95):.1f} m/s2 | turns {np.nanpercentile(w, 50):.0f}, 90% {np.nanpercentile(w, 90):.0f} deg/s | blinks {blinks}, steady {steady} in {t[-1]:.0f} s | cat changes {int((abs(np.diff((o[:, 7] > .5).astype(int))) > 0).sum())}, {100 * (o[:, 7] < .5).mean():.0f} % small", flush=True)
    if len(book) == 9: json.dump(book, open(R + "Assets/Alpspace/Watch/ropes.json", "w"), separators=(",", ":"))
