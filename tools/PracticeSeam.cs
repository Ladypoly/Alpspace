using System.Linq; using System.Collections.Generic; using UnityEditor; using UnityEngine;
// Beside the terrace the lower edge of the yard's snow and the top edge of the trick ramp's side wall never met: a slot, metres deep downhill, that showed the sky.
// A strip of snow joins the two edges, point for point along the yard's edge, near, far and in the collider. Run after PracticeBuild.Shape.
public static class PracticeSeam {
    static List<(Vector3, Vector3)> Open(Vector3[] v, int[] t) {
        var n = new Dictionary<(Vector3Int, Vector3Int), (int count, Vector3 a, Vector3 b)>();
        for (int i = 0; i < t.Length; i += 3) for (int k = 0; k < 3; k++) { Vector3 a = v[t[i + k]], b = v[t[i + (k + 1) % 3]]; Vector3Int p = Vector3Int.RoundToInt(a * 100), q = Vector3Int.RoundToInt(b * 100); var key = p.x != q.x ? (p.x < q.x ? (p, q) : (q, p)) : p.y != q.y ? (p.y < q.y ? (p, q) : (q, p)) : (p.z < q.z ? (p, q) : (q, p)); n.TryGetValue(key, out var was); n[key] = (was.count + 1, a, b); }
        return n.Values.Where(e => e.count == 1).Select(e => (e.a, e.b)).ToList();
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
                if (v.Any(p => Mathf.Abs(p.x - Wall) < .001f && top.Count > 0 && (p - new Vector3(Wall, Low(top[0].Item1.z) - .2f, top[0].Item1.z)).sqrMagnitude < 1e-6f)) { s += file + ": already stitched; "; continue; }
                var n = m.normals.ToList(); var c = m.colors.ToList(); var u = m.uv.ToList(); int had = t.Count / 3;
                var lit = Enumerable.Range(0, m.vertexCount).Where(i => Mathf.Abs(v[i].x - Wall) < .5f && v[i].z > 8 && v[i].z < 22).ToArray();
                foreach (var (a, b) in top) {
                    var quad = new[] { a, b, new Vector3(Wall, Mathf.Min(Low(b.z), b.y) - .2f, b.z), new Vector3(Wall, Mathf.Min(Low(a.z), a.y) - .2f, a.z) };
                    foreach (var side in new[] { 1f, -1f }) { int first = v.Count;
                        foreach (var p in quad) { v.Add(p); if (n.Count > 0) n.Add(new Vector3(-.97f, .24f, 0)); if (c.Count > 0) { var col = c[lit.OrderBy(i => (v[i] - p).sqrMagnitude).First()]; col.a = 0; c.Add(col); } if (u.Count > 0) u.Add(new Vector2(9.5f, 60)); /* the shader lays the grain of these from the side */ }
                        t.AddRange(side > 0 ? new[] { first, first + 1, first + 2, first, first + 2, first + 3 } : new[] { first, first + 2, first + 1, first, first + 3, first + 2 }); }
                }
                m.SetVertices(v); if (n.Count > 0) m.SetNormals(n); if (c.Count > 0) m.SetColors(c); if (u.Count > 0) m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); s += $"{file}: {top.Count} edge pieces, {had} -> {t.Count / 3} tris; ";
            }
            AssetDatabase.SaveAssets(); return s;
        } finally { Object.DestroyImmediate(hut); } } }
