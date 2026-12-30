using System; using System.Collections.Generic; using System.IO; using System.Linq; using Newtonsoft.Json.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// Whiteout City's edges to grind: guard rails, parapets, balcony rails and the rims of its decks. What is only drawn has no collision shape of its own (it would shut riders in on flat roofs), so City/grind.json
// holds the lines (straight metres, written by output/long_city/edges.py from the finished models). For the time of one run they stand here as thin ridges named Grind, and EdgeBuild makes its triggers from them:
//   CityGrind.Go ["look"] only tells, CityGrind.Go [""] puts "Edges" in the prefab. Run it after the last change of the models. Joined by output/long_city/join.sh into GrindAll.cs
public static class CityGrind {
    public static string Go(string how) {
        AlpSlope.Use("whiteout_city"); AlpStage.Shop(); var s = AlpSlope.Now; var world = AlpSlope.Root(s).transform; var bend = Bend.Of(s.Dir); var v = new List<Vector3>(); var t = new List<int>(); int lines = 0; var all = new List<List<Vector3>>();
        foreach (var l in (JArray)JObject.Parse(File.ReadAllText(s.Dir + "grind.json"))["lines"]) {
            var p = l.Select(q => new Vector3((float)q[0], (float)q[1], (float)q[2])).ToList(); var fine = new List<Vector3> { p[0] }; for (int i = 1; i < p.Count; i++) { int n = Mathf.Max(1, Mathf.CeilToInt((p[i] - p[i - 1]).magnitude / 2.5f)); for (int k = 1; k <= n; k++) fine.Add(Vector3.Lerp(p[i - 1], p[i], k / (float)n)); }
            if (bend != null) fine = fine.Select(bend.At).ToList(); lines++; all.Add(fine);
        }
        string seen = Picture(world, all, out var dots); // it also takes out the lines whose picture has gaps
        foreach (var fine in all) { int b = v.Count;
            for (int i = 0; i < fine.Count; i++) { var d = fine[Math.Min(i + 1, fine.Count - 1)] - fine[Math.Max(i - 1, 0)]; var side = Vector3.Cross(Vector3.up, d).normalized; v.Add(fine[i]); v.Add(fine[i] - side * .04f - Vector3.up * .05f); v.Add(fine[i] + side * .04f - Vector3.up * .05f); }
            for (int i = 0; i + 1 < fine.Count; i++) { int a = b + i * 3; Face(v, t, a, a + 3, a + 4, a + 1); Face(v, t, a, a + 2, a + 5, a + 3); }
        }
        var g = new GameObject("Grind"); g.layer = 2; g.transform.SetParent(world, false); var m = new Mesh { name = "Grind", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; m.SetVertices(v); m.SetTriangles(t, 0); g.AddComponent<MeshCollider>().sharedMesh = m; string o;
        try { o = EdgeBuild.Go("whiteout_city", "Grind", how); }
        finally {
            world = AlpSlope.Root(s).transform; for (int i = world.childCount - 1; i >= 0; i--) if (world.GetChild(i).name == "Grind") { var c = world.GetChild(i).gameObject; if (PrefabUtility.IsPartOfPrefabInstance(c)) PrefabUtility.UnpackPrefabInstance(world.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); UnityEngine.Object.DestroyImmediate(c); }
            if (how != "look") { PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, s.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); }
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); UnityEngine.Object.DestroyImmediate(m); UnityEngine.Object.DestroyImmediate(dots);
        }
        return lines + " lines offered, " + seen + ". " + o + (File.ReadAllText(s.Prefab).Contains("m_Name: Grind\n") ? " THE HELPER SHAPE IS STILL IN THE PREFAB" : "");
    }
    // EdgeBuild believes in an edge when a corner of something drawn lies within 60 cm of both its ends. The faces here are metres long, their corners far apart: so for the time of the run
    // points stand on the drawn faces themselves, every half metre along a line, and only where a face really passes within 30 cm. A line with nothing drawn beside it gets none and is dropped as before
    static string Picture(Transform world, List<List<Vector3>> all, out Mesh dots) {
        var pts = new List<Vector3>(); int want = 0; string bare = ""; var shown = world.GetComponentsInChildren<MeshRenderer>().Where(r => r.enabled && r.GetComponent<MeshFilter>() && r.GetComponent<MeshFilter>().sharedMesh && (r.name.StartsWith("Props") || r.name.StartsWith("Terrain"))).ToArray(); var had = new Dictionary<MeshRenderer, (Vector3[] v, int[] t)>();
        foreach (var l in all.ToArray()) {
            var box = new Bounds(world.TransformPoint(l[0]), Vector3.zero); foreach (var p in l) box.Encapsulate(world.TransformPoint(p)); box.Expand(.8f); var near = new List<(Vector3 a, Vector3 b, Vector3 c)>();
            foreach (var r in shown.Where(r => r.bounds.Intersects(box))) { if (!had.TryGetValue(r, out var m)) { var q = r.GetComponent<MeshFilter>().sharedMesh; var to = r.transform.localToWorldMatrix; had[r] = m = (q.vertices.Select(x => to.MultiplyPoint3x4(x)).ToArray(), q.triangles); }
                for (int i = 0; i < m.t.Length; i += 3) { Vector3 a = m.v[m.t[i]], b = m.v[m.t[i + 1]], c = m.v[m.t[i + 2]]; var e = new Bounds(a, Vector3.zero); e.Encapsulate(b); e.Encapsulate(c); if (e.Intersects(box)) near.Add((a, b, c)); } }
            int got = 0, n = 0; for (int i = 0; i + 1 < l.Count; i++) { int k = Mathf.Max(1, Mathf.CeilToInt((l[i + 1] - l[i]).magnitude * 2)); for (int j = 0; j <= k; j++) { n++; var p = world.TransformPoint(Vector3.Lerp(l[i], l[i + 1], j / (float)k)); float d = .09f; var best = p; foreach (var f in near) { var q = Closest(p, f.a, f.b, f.c); float w = (q - p).sqrMagnitude; if (w < d) { d = w; best = q; } } if (d < .09f) { got++; pts.Add(world.InverseTransformPoint(best)); } } }
            want += n; if (got < n * .8f) all.Remove(l); if (got < n * .8f) bare += $" ({l[0].x:0},{l[0].y:0},{l[0].z:0}) {100 * got / n}%";
        }
        dots = new Mesh { name = "Grind", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; dots.SetVertices(pts); dots.RecalculateBounds(); var g = new GameObject("Grind"); g.transform.SetParent(world, false); g.AddComponent<MeshFilter>().sharedMesh = dots; g.AddComponent<MeshRenderer>();
        return $"a drawn face within 30 cm at {pts.Count} of {want} points, lines left out for less than 80%:{(bare == "" ? " none" : bare)}";
    }
    static Vector3 Closest(Vector3 p, Vector3 a, Vector3 b, Vector3 c) { // nearest point of a triangle
        Vector3 u = b - a, v = c - a, w = p - a; float d1 = Vector3.Dot(u, w), d2 = Vector3.Dot(v, w); if (d1 <= 0 && d2 <= 0) return a; var x = p - b; float d3 = Vector3.Dot(u, x), d4 = Vector3.Dot(v, x); if (d3 >= 0 && d4 <= d3) return b; float vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return a + u * (d1 / (d1 - d3));
        var y = p - c; float d5 = Vector3.Dot(u, y), d6 = Vector3.Dot(v, y); if (d6 >= 0 && d5 <= d6) return c; float vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return a + v * (d2 / (d2 - d6)); float va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return b + (c - b) * ((d4 - d3) / (d4 - d3 + d5 - d6)); float k = 1 / (va + vb + vc); return float.IsNaN(k) || float.IsInfinity(k) ? a : a + u * (vb * k) + v * (vc * k); }
    static void Face(List<Vector3> v, List<int> t, int a, int b, int c, int d) { bool up = Vector3.Cross(v[b] - v[a], v[c] - v[a]).y > 0; t.AddRange(up ? new[] { a, b, c, a, c, d } : new[] { a, c, b, a, d, c }); }
}
