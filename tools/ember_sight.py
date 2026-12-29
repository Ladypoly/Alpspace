"""How far off each section of Ember Bowl can still be seen, out of what EmberBuild.Sight measured -> tools/ember_sight.txt, read by EmberBuild.Cull.
python tools/ember_sight.py output/long_ember/sight.txt     Per line: section, small things (single trees, columns, stuff) until, gone from, lava until. Metres."""
import collections, sys
import numpy as np
f = sys.argv[1]
at = {int(l.split()[0]): np.array(list(map(float, l.split()[1:]))) for l in open(f + ".at")}
far = collections.defaultdict(lambda: collections.defaultdict(float))
for l in open(f):
    q = l.split(); p = np.array(list(map(float, q[4:7]))); seen = collections.Counter()
    for e in q[7:]:
        j, k, c = map(int, e.split(":")); seen[j, "all"] += c; seen[j, k] += c
    for (j, k), c in seen.items():
        if c >= (8 if k == "all" else 6): far[j][k] = max(far[j][k], float(np.linalg.norm(p - at[j])))  # one point is about half a degree
with open("tools/ember_sight.txt", "w", newline="\n") as o:
    for j in sorted(at):
        s = min(620, max(240, 30 + max(far[j][2], far[j][3], far[j][4]))); o.write(f"{j:02d} {s:.0f} {max(s + 20, far[j]['all'] + 40):.0f} {min(520, max(200, far[j][5] + 30)):.0f}\n")
print(len(at), "sections; gone from", sorted(round(far[j]["all"] + 40) for j in at)[::6])
