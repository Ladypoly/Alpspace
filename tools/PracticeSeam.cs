using System.Linq; using System.Collections.Generic; using UnityEditor; using UnityEngine;
// Beside the terrace the lower edge of the yard's snow and the top edge of the trick ramp's side wall never met: a slot, metres deep downhill, that showed the sky.
// A strip of snow joins the two edges, point for point along the yard's edge, near, far and in the collider. Run after PracticeBuild.Shape.
public static class PracticeSeam {
    static List<(Vector3, Vector3)> Open(Vector3[] v, int[] t) {
        var n = new Dictionary<(Vector3Int, Vector3Int), (int count, Vector3 a, Vector3 b)>();
        for (int i = 0; i < t.Length; i += 3) for (int k = 0; k < 3; k++) { Vector3 a = v[t[i + k]], b = v[t[i + (k + 1) % 3]]; Vector3Int p = Vector3Int.RoundToInt(a * 100), q = Vector3Int.RoundToInt(b * 100); var key = p.x != q.x ? (p.x < q.x ? (p, q) : (q, p)) : p.y != q.y ? (p.y < q.y ? (p, q) : (q, p)) : (p.z < q.z ? (p, q) : (q, p)); n.TryGetValue(key, out var was); n[key] = (was.count + 1, a, b); }
        return n.Values.Where(e => e.count == 1).Select(e => (e.a, e.b)).ToList();
    }
    // The side wall's front end had two edges with nothing between them, and one looked through the wedge into its hollow and out to the sky. Faces from the one edge to the other,
    // on the edges' own points, so rock and light run on; under the ground they go on down
    static string Wedge() {
        var top = new Vector3(-13.21f, -.96f, 16.47f);
        var left = new[] { top, new Vector3(-14.70f, -3.24f, 16.51f), new Vector3(-15.99f, -5.59f, 16.52f), new Vector3(-17.20f, -10.01f, 16.49f), new Vector3(-18.58f, -14.69f, 16.48f) };
        var right = new[] { top, new Vector3(-13.25f, -2.23f, 15.04f), new Vector3(-13.30f, -3.20f, 13.29f), new Vector3(-13.37f, -3.94f, 11.06f), new Vector3(-14.5f, -14.7f, 11f) };
        var s = "";
        foreach (var file in new[] { "PracticeSnowNear", "PracticeSolid" }) {
            var m = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Practice/" + file + ".asset"); var v = m.vertices.ToList(); var n = m.normals.ToList(); var c = m.colors.ToList(); var u = m.uv.ToList(); var t = m.triangles.ToList();
            if (v.Any(p => (p - right[4]).sqrMagnitude < 1e-6f)) { s += file + ": wedge already shut; "; continue; }
            int At(Vector3 p) { var near = Enumerable.Range(0, m.vertexCount).OrderBy(i => (v[i] - p).sqrMagnitude).First(); if ((v[near] - p).magnitude < .06f) return near; v.Add(p); if (n.Count > 0) n.Add(n[near]); if (c.Count > 0) c.Add(c[near]); if (u.Count > 0) u.Add(u[near]); return v.Count - 1; }
            var l = left.Select(At).ToArray(); var r = right.Select(At).ToArray(); var faces = new List<int[]> { new[] { l[0], l[1], r[1] } };
            for (int i = 1; i < 4; i++) { faces.Add(new[] { l[i], l[i + 1], r[i] }); faces.Add(new[] { r[i], l[i + 1], r[i + 1] }); }
            foreach (var f in faces) { var out_ = Vector3.Cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]); bool front = Vector3.Dot(out_, new Vector3(-1, 0, -1)) > 0; t.AddRange(front ? f : new[] { f[0], f[2], f[1] }); t.AddRange(front ? new[] { f[0], f[2], f[1] } : f); }
            // and under the terrace: from the wall's other open edge back to the run's edge
            int a = At(new Vector3(-11.54f, -.94f, 14.23f)), b = right.Length > 3 ? r[3] : 0, far = At(new Vector3(-11.6f, -4.32f, 13.6f)), mid = At(new Vector3(-11.6f, -1.75f, 11.2f)), near_ = At(new Vector3(-11.6f, -1.32f, 8.8f));
            foreach (var f in new[] { new[] { b, a, far }, new[] { b, far, mid }, new[] { b, mid, near_ } }) { t.AddRange(f); t.AddRange(new[] { f[0], f[2], f[1] }); }
            m.SetVertices(v); if (n.Count > 0) m.SetNormals(n); if (c.Count > 0) m.SetColors(c); if (u.Count > 0) m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); s += $"{file}: wedge shut with {faces.Count} faces; ";
        }
        return s;
    }
    public static string Go() {
        var hut = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Alpspace/Hub/Hut.prefab")); var s = "";
        try {
            var all = hut.GetComponentsInChildren<MeshFilter>(true);
            foreach (var (file, yard, Wall) in new[] { ("PracticeSnowNear", "HutYard_Snow", -11.6f), ("PracticeSnowFar", "HutYard_Snow_Far", -12.8f), ("PracticeSolid", "HutYard_Snow", -11.6f) }) {
                var m = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Practice/" + file + ".asset"); var v = m.vertices.ToList(); var t = m.triangles.ToList();
                var bank = all.First(f => f.name == yard); var ramp = all.First(f => f.sharedMesh == m || f.name == "Trick ramp" || f.name == (file == "PracticeSnowFar" ? "Snow far" : "Snow")); var into = ramp.transform.worldToLocalMatrix * bank.transform.localToWorldMatrix;
                var edge = Open(v.ToArray(), t.ToArray()).SelectMany(e => new[] { e.Item1, e.Item2 }).Where(p => Mathf.Abs(p.x - Wall) < .03f && p.z > 7 && p.z < 25).OrderBy(p => p.z).ToList(); if (edge.Count < 2) { s += file + ": no wall edge; "; continue; }
                float Low(float z) { int i = edge.FindIndex(p => p.z >= z); if (i <= 0) return (i == 0 ? edge[0] : edge[edge.Count - 1]).y; var a = edge[i - 1]; var b = edge[i]; return Mathf.Lerp(a.y, b.y, Mathf.InverseLerp(a.z, b.z, z)); }
                var bv = bank.sharedMesh.vertices.Select(p => into.MultiplyPoint3x4(p)).ToArray();
                var top = Open(bv, bank.sharedMesh.triangles).Where(e => new[] { e.Item1, e.Item2 }.All(p => p.x < -9.9f && p.x > -12.5f && p.y < -.5f && p.y > -2.2f && p.z > 7.8f && p.z < 22.1f)).ToList();
                if (top.Count > 0 && v.Any(p => (p - top[0].Item1).sqrMagnitude < 1e-6f) /* the yard's own edge point is in the ramp only once stitched */) { s += file + ": already stitched; "; continue; }
                var n = m.normals.ToList(); var c = m.colors.ToList(); var u = m.uv.ToList(); int had = t.Count / 3;
                var lit = Enumerable.Range(0, m.vertexCount).Where(i => Mathf.Abs(v[i].x - Wall) < .5f && v[i].z > 8 && v[i].z < 22).ToArray();
                foreach (var (a, b) in top) {
                    var quad = new[] { a, b, new Vector3(Wall, Low(b.z), b.z), new Vector3(Wall, Low(a.z), a.z) };
                    foreach (var side in new[] { 1f, -1f }) { int first = v.Count;
                        foreach (var p in quad) { v.Add(p); if (n.Count > 0) n.Add(new Vector3(-.97f, .24f, 0)); if (c.Count > 0) { var col = c[lit.OrderBy(i => (v[i] - p).sqrMagnitude).First()]; col.a = 0; c.Add(col); } if (u.Count > 0) u.Add(new Vector2(9.5f, 60)); /* the shader lays the grain of these from the side */ }
                        t.AddRange(side > 0 ? new[] { first, first + 1, first + 2, first, first + 2, first + 3 } : new[] { first, first + 2, first + 1, first, first + 3, first + 2 }); }
                }
                m.SetVertices(v); if (n.Count > 0) m.SetNormals(n); if (c.Count > 0) m.SetColors(c); if (u.Count > 0) m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); s += $"{file}: {top.Count} edge pieces, {had} -> {t.Count / 3} tris; ";
            }
            s += Wedge();
            AssetDatabase.SaveAssets(); return s;
        } finally { Object.DestroyImmediate(hut); } } }
