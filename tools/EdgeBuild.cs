using System; using System.Collections.Generic; using System.IO; using System.Linq; using Newtonsoft.Json.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// Sharp edges a rider can jump on and grind: roof ridges, the crests of frozen waves, the tops of walls. They are looked for in the shapes a rider can stand on, never drawn by hand:
//   EdgeBuild.Go ["village","Solid"]        finds them and puts them in the mountain's prefab ("Edges", the same triggers the rails have). Run it after the last change of its models
//   EdgeBuild.Go ["village","Solid","look"] only tells what it finds
// An edge counts when it is sharp and stands proud of what lies on both its sides, runs down the hill, is long enough, has room for a rider above it and is no rail already.
public static class EdgeBuild {
    const float Sharp = 28, Along = .64f, Long = 7.5f, Proud = .13f, Reach = .6f, RideHop = 7.8f;
    public static string Go(string id, string kinds, string how) {
        AlpSlope.Use(id); AlpStage.Shop(); ftLightmaps.RefreshFull(); var s = AlpSlope.Now; var world = AlpSlope.Root(s).transform; Physics.SyncTransforms(); var bend = Bend.Of(s.Dir); var co = JObject.Parse(File.ReadAllText(s.Dir + "course.json"));
        var names = kinds.Split('|'); var solid = world.GetComponentsInChildren<MeshCollider>().Where(c => c.sharedMesh && c.enabled && names.Any(n => c.name.StartsWith(n))).ToArray(); var mask = 1 | 1 << 14;
        float z0 = (float)co["line"][0][2], step = (float)co["line"][1][2] - z0; var floor = co["floor"] as JArray; var line = co["line"].Select(q => (float)q[0]).ToArray();
        bool Inside(Vector3 p, out Vector3 down) { var q = bend != null ? bend.Back(p) : p; float yaw = bend != null ? bend.Yaw(q) : 0; down = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (q.z < (float)co["start"] + 40 || q.z > (float)co["finish"] - 30) return false; int i = Mathf.Clamp(Mathf.RoundToInt((q.z - z0) / step), 0, line.Length - 1);
            return floor != null ? q.x > (float)floor[i][0] + 1.5f && q.x < (float)floor[i][1] - 1.5f : Mathf.Abs(q.x - line[i]) < 30; }
        // every sharp edge between two faces, corners closer than 2 cm taken as one
        var pts = new List<Vector3>(); var at = new Dictionary<(int, int, int), int>(); var edges = new Dictionary<(int, int), (Vector3 n, Vector3 far, int k)>(); var sharp = new List<(int a, int b)>(); float limit = Mathf.Cos(Sharp * Mathf.Deg2Rad); int faces = 0;
        foreach (var c in solid) { var m = c.sharedMesh; var v = m.vertices; var t = m.triangles; var to = world.worldToLocalMatrix * c.transform.localToWorldMatrix; var idx = new int[v.Length]; edges.Clear(); at.Clear();
            for (int i = 0; i < v.Length; i++) { var p = to.MultiplyPoint3x4(v[i]); var key = (Mathf.RoundToInt(p.x * 50), Mathf.RoundToInt(p.y * 50), Mathf.RoundToInt(p.z * 50)); if (!at.TryGetValue(key, out idx[i])) { idx[i] = at[key] = pts.Count; pts.Add(p); } }
            for (int i = 0; i < t.Length; i += 3) { faces++; var q = new[] { idx[t[i]], idx[t[i + 1]], idx[t[i + 2]] }; if (q[0] == q[1] || q[1] == q[2] || q[0] == q[2]) continue; var n = Vector3.Cross(pts[q[1]] - pts[q[0]], pts[q[2]] - pts[q[0]]).normalized; if (n.y < -.25f) continue;
                for (int e = 0; e < 3; e++) { int a = q[e], b = q[(e + 1) % 3]; var far = pts[q[(e + 2) % 3]]; var key = a < b ? (a, b) : (b, a);
                    if (!edges.TryGetValue(key, out var was)) { edges[key] = (n, far, 1); continue; } edges[key] = (was.n, was.far, was.k + 1); if (was.k > 1 || Vector3.Dot(n, was.n) > limit || Vector3.Dot(far - pts[a], was.n) > -.01f || (n + was.n).normalized.y < .55f) continue;
                    var d = pts[key.Item2] - pts[key.Item1]; if (d.magnitude < .05f || Mathf.Abs(d.normalized.y) > .62f) continue; sharp.Add(key); } } }
        // chains of them that turn only gently
        var by = new Dictionary<int, List<int>>(); for (int i = 0; i < sharp.Count; i++) foreach (var p in new[] { sharp[i].a, sharp[i].b }) { if (!by.TryGetValue(p, out var l)) by[p] = l = new List<int>(); l.Add(i); }
        var used = new bool[sharp.Count]; var chains = new List<List<Vector3>>(); float Size(int i) => (pts[sharp[i].a] - pts[sharp[i].b]).magnitude;
        foreach (var i in Enumerable.Range(0, sharp.Count).OrderByDescending(Size)) { if (used[i]) continue; used[i] = true; var run = new LinkedList<int>(new[] { sharp[i].a, sharp[i].b });
            foreach (var front in new[] { true, false }) for (; ; ) { int end = front ? run.First.Value : run.Last.Value, before = front ? run.First.Next.Value : run.Last.Previous.Value; var dir = (pts[end] - pts[before]).normalized; int best = -1, next = 0; float d = .93f;
                foreach (var e in by[end]) if (!used[e]) { int o = sharp[e].a == end ? sharp[e].b : sharp[e].a; var w = Vector3.Dot((pts[o] - pts[end]).normalized, dir); if (w > d) { d = w; best = e; next = o; } } if (best < 0) break; used[best] = true; if (front) run.AddFirst(next); else run.AddLast(next); }
            chains.Add(run.Select(k => pts[k]).ToList()); }
        // walked every half metre: where may a rider go along it?
        var rails = world.Find("Rails"); var taken = rails ? rails.GetComponentsInChildren<BoxCollider>().Select(b => (world.InverseTransformPoint(b.transform.position), b.size.z / 2, world.InverseTransformDirection(b.transform.forward))).ToList() : new List<(Vector3, float, Vector3)>(); var kept = new List<List<Vector3>>(); int off = 0, flat = 0, tight = 0, dup = 0, cross = 0;
        bool Near(Vector3 p, float r) => taken.Any(q => { var w = p - q.Item1; float u = Mathf.Clamp(Vector3.Dot(w, q.Item3), -q.Item2, q.Item2); return (w - q.Item3 * u).sqrMagnitude < r * r; });
        foreach (var ch in chains.Where(c => Total(c) >= Long).OrderByDescending(Total)) {
            var walk = Every(ch, .5f); var run = new List<Vector3>(); if (Inside(walk[walk.Count / 2], out var down) && Vector3.Dot(walk[walk.Count - 1] - walk[0], down) < 0) walk.Reverse();
            void Close() { if (run.Count > 1 && Total(run) >= Long) { var q = Thin(run); kept.Add(q); for (int i = 0; i + 1 < q.Count; i++) taken.Add(((q[i] + q[i + 1]) / 2, (q[i + 1] - q[i]).magnitude / 2, (q[i + 1] - q[i]).normalized)); } run.Clear(); }
            var mine = new List<bool>(); for (int i = 0; i < walk.Count; i++) { var p = walk[i]; var dir = (walk[Math.Min(i + 1, walk.Count - 1)] - walk[Math.Max(i - 1, 0)]).normalized; bool ok = false;
                if (!Inside(p, out down)) off++; else if (Mathf.Abs(Vector3.Dot(new Vector3(dir.x, 0, dir.z).normalized, down)) < Along) cross++; else if (Near(p, 1.4f)) dup++; else {
                    var w = world.TransformPoint(p); var side = Vector3.Cross(Vector3.up, dir).normalized * Reach; bool Low(Vector3 a) => !Physics.Raycast(a + Vector3.up * .9f, Vector3.down, .9f + Proud, mask, QueryTriggerInteraction.Ignore);
                    if (!Low(w + side) || !Low(w - side)) flat++; else if (Physics.CheckCapsule(w + Vector3.up * .75f, w + Vector3.up * 1.7f, .35f, mask, QueryTriggerInteraction.Ignore)) tight++; else ok = true; }
                mine.Add(ok); }
            for (int i = 0; i < walk.Count; i++) { if (mine[i] || (i > 0 && i + 1 < walk.Count && mine[i - 1] && mine[i + 1])) run.Add(walk[i]); else Close(); } Close(); }
        // a shape that only stands roughly round something drawn has edges nobody sees: both ends must lie on the picture
        var drawn = world.GetComponentsInChildren<MeshRenderer>().Where(r => r.enabled && r.GetComponent<MeshFilter>().sharedMesh is Mesh m && m.isReadable).ToArray(); var corners = new Dictionary<MeshRenderer, Vector3[]>();
        bool Seen(Vector3 p) { var w = world.TransformPoint(p); return drawn.Any(r => { var b = r.bounds; b.Expand(1.2f); if (!b.Contains(w)) return false; if (!corners.TryGetValue(r, out var v)) corners[r] = v = r.GetComponent<MeshFilter>().sharedMesh.vertices; var q = r.transform.InverseTransformPoint(w); return v.Any(x => (x - q).sqrMagnitude < .36f); }); }
        int unseen = kept.RemoveAll(k => !Seen(k[0]) || !Seen(k[k.Count - 1]));
        // can a rider get up there from the snow, with a full jump at 12 to 28 m/s?
        string Way(List<Vector3> k) { var o = ""; foreach (var v in new[] { 12f, 16f, 20f, 24f, 28f }) { bool yes = false; for (float u = 0; u < Total(k) - 3 && !yes; u += 2) { var p = Every(k, 2)[(int)(u / 2)]; var dir = (k[1] - k[0]).normalized; dir.y = 0; dir.Normalize(); foreach (var turn in new[] { -35, -20, -8, 8, 20, 35, 0 }) for (float t = .4f; t < 2.4f && !yes; t += .1f) { var from = p - Quaternion.Euler(0, turn, 0) * dir * v * t; var w = world.TransformPoint(from);
                if (!Physics.Raycast(w + Vector3.up * 25, Vector3.down, out var h, 60, mask) || h.normal.y < .75f) continue; var go = Quaternion.Euler(0, turn, 0) * dir; float rise = -Vector3.Dot(h.normal, go) / h.normal.y * v, y = h.point.y + (rise + RideHop * (rise > 0 ? 1 - Mathf.Clamp01(rise * .33f) * .25f : 1)) * t - 6.9f * t * t - world.TransformPoint(p).y; yes = y > -.2f && y < 1.6f; } } if (yes) o += " " + v; } return o == "" ? "never" : "at" + o; }
        int boxes = 0; string log = ""; foreach (var k in kept) { var q = bend != null ? bend.Back(k[0]) : k[0]; var top = Physics.Raycast(world.TransformPoint(k[k.Count / 2]) + Vector3.Cross(Vector3.up, k[1] - k[0]).normalized * 5 + Vector3.up * .5f, Vector3.down, out var h, 80, mask) ? h.distance - .5f : 99; log += $"z {q.z:0} x {q.x:0.0} long {Total(k):0.0} pieces {k.Count - 1} over the ground beside {top:0.0} by a jump {Way(k)}; "; boxes += k.Count - 1; }
        if (how != "look") {
            var root = AlpBuild.Fresh(world, "Edges"); int n = 0; foreach (var k in kept) { var hold = AlpBuild.Fresh(root, "edge_" + n++); for (int i = 0; i + 1 < k.Count; i++) { var g = new GameObject("s" + i); g.layer = 7; g.transform.SetParent(hold, false); g.transform.localPosition = (k[i] + k[i + 1]) / 2; g.transform.localRotation = Quaternion.LookRotation(k[i + 1] - k[i]); var b = g.AddComponent<BoxCollider>(); b.isTrigger = true; b.size = new Vector3(.3f, .25f, (k[i + 1] - k[i]).magnitude + .1f); } }
            PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, s.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
        }
        return $"{s.Name}: {solid.Length} shapes, {faces} faces, sharp {sharp.Count}, chains {chains.Count}, long ones {chains.Count(c => Total(c) >= Long)}; left out by half metres: outside {off}, across {cross}, a rail there {dup}, not proud {flat}, no room {tight}; edges nobody sees {unseen}. EDGES {kept.Count}, metres {kept.Sum(Total):0}, pieces {boxes}: {log}";
    }
    static float Total(List<Vector3> p) { float o = 0; for (int i = 1; i < p.Count; i++) o += (p[i] - p[i - 1]).magnitude; return o; }
    static List<Vector3> Every(List<Vector3> p, float d) { var o = new List<Vector3> { p[0] }; float left = d; for (int i = 1; i < p.Count; i++) { var a = p[i - 1]; float l = (p[i] - a).magnitude, u = 0; while (l - u >= left) { u += left; o.Add(Vector3.Lerp(a, p[i], u / l)); left = d; } left -= l - u; } if ((o[o.Count - 1] - p[p.Count - 1]).magnitude > .1f) o.Add(p[p.Count - 1]); return o; }
    // as few straight pieces as follow it within 5 cm
    static List<Vector3> Thin(List<Vector3> p) { if (p.Count < 3) return p.ToList(); var d = p[p.Count - 1] - p[0]; int far = 0; float most = .05f; for (int i = 1; i < p.Count - 1; i++) { float e = Vector3.Cross(p[i] - p[0], d.normalized).magnitude; if (e > most) { most = e; far = i; } } if (far == 0) return new List<Vector3> { p[0], p[p.Count - 1] }; var o = Thin(p.GetRange(0, far + 1)); o.AddRange(Thin(p.GetRange(far, p.Count - far)).Skip(1)); return o; }
}
