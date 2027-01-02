using System.IO; using UnityEditor; using UnityEngine; using System.Linq; using System.Collections.Generic;
public static class Paint {
    static HashSet<Vector3Int> Points(string want) { var r = new BinaryReader(File.OpenRead("output/practice/shape.bin")); var set = new HashSet<Vector3Int>(); int count = r.ReadInt32();
        for (int k = 0; k < count; k++) { var name = System.Text.Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32())); float[] A() { int n = r.ReadInt32(), w = r.ReadInt32(); var a = new float[n * w]; for (int i = 0; i < a.Length; i++) a[i] = r.ReadSingle(); return a; } var p = A(); A(); A(); A(); int f = r.ReadInt32(), ww = r.ReadInt32(); r.ReadBytes(f * ww * 4);
            if (name == want) for (int i = 0; i < p.Length; i += 3) set.Add(Vector3Int.RoundToInt(new Vector3(p[i], p[i + 1], p[i + 2]) * 100)); } r.Close(); return set; }
    /** no bare rock on the side wall beside the terrace: on its coarse triangles it stood there as grey slabs. The same as practice_shape.py now makes it; run after PracticeBuild.Shape with an older shape.bin */
    public static string Go() { var s = "";
        foreach (var (file, part) in new[] { ("PracticeSnowNear", "Flank"), ("PracticeSnowFar", "Flank_Far") }) { var m = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Practice/" + file + ".asset"); var set = Points(part); var v = m.vertices; var c = m.colors; int n = 0;
            for (int i = 0; i < v.Length; i++) if (c[i].a > 0 && v[i].z < 38 && set.Contains(Vector3Int.RoundToInt(v[i] * 100))) { c[i].a *= Mathf.Clamp01((v[i].z - 28) / 10); n++; }
            m.colors = c; EditorUtility.SetDirty(m); s += $"{file}: {n} points back to snow; "; }
        s += Slit();
        AssetDatabase.SaveAssets(); return s; }
    // between the edge of the yard's snow and that wall, just under the terrace's corner, one looked through to the sky: a sheet of snow behind it, seen from both sides
    static string Slit() {
        var m = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Practice/PracticeSnowNear.asset"); var v = m.vertices.ToList(); var at = new[] { new Vector3(-11.15f, -1.25f, 13.1f), new Vector3(-12.1f, -1.6f, 14.2f), new Vector3(-12.1f, -6.6f, 15.4f), new Vector3(-11.15f, -6.6f, 13.4f) };
        if (v.Any(q => (q - at[0]).sqrMagnitude < 1e-6f)) return "slit already shut";
        var n = m.normals.ToList(); var c = m.colors.ToList(); var u = m.uv.ToList(); var t = m.triangles.ToList(); var facing = Vector3.Cross(at[1] - at[0], at[3] - at[0]).normalized; if (facing.z > 0) facing = -facing;
        foreach (var side in new[] { 1f, -1f }) { int first = v.Count; foreach (var q in at) { var near = Enumerable.Range(0, m.vertexCount).OrderBy(i => (v[i] - q).sqrMagnitude).First(); v.Add(q); n.Add((facing * side + Vector3.up).normalized); var col = c[near]; col.a = 0; c.Add(col); u.Add(new Vector2(9, 60)); }
            foreach (var (i, j, k) in new[] { (0, 1, 2), (0, 2, 3) }) { bool front = Vector3.Dot(Vector3.Cross(at[j] - at[i], at[k] - at[i]), facing * side) > 0; t.AddRange(new[] { first + i, first + (front ? j : k), first + (front ? k : j) }); } }
        // and far under it all a bed of snow, only seen from above: whatever narrow hole is left between the yard's snow, that wall and the run shows snow too, not the sky
        { int first = v.Count; var rows = new[] { (0f, -6.5f), (10f, -7f), (14f, -8f), (18f, -10f), (22f, -12f), (27f, -15f) }; var lit = c[Enumerable.Range(0, m.vertexCount).OrderBy(i => (v[i] - new Vector3(-12, -6, 17)).sqrMagnitude).First()]; lit.a = 0;
            foreach (var (z, y) in rows) foreach (var x in new[] { -17f, 2f }) { v.Add(new Vector3(x, y, z)); n.Add(Vector3.up); c.Add(lit); u.Add(new Vector2(9, 60)); }
            for (int r = 0; r + 1 < rows.Length; r++) { int q = first + r * 2; foreach (var tri in new[] { new[] { q, q + 2, q + 1 }, new[] { q + 1, q + 2, q + 3 } }) { bool up = Vector3.Cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]).y > 0; t.AddRange(up ? tri : new[] { tri[0], tri[2], tri[1] }); } } }
        m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); return "slit shut"; } }
