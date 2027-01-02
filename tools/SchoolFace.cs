using System; using System.IO; using System.Linq;
using UnityEditor; using UnityEngine;
// Only the board's still face and its names, from output/school.bin (tools/school/pack.py), into the meshes that stand: no object in the scene and no picture changes.
public static class SchoolFace {
    public static string Go() {
        using var f = new BinaryReader(File.OpenRead("output/school.bin")); var said = "";
        for (int k = f.ReadInt32(); k > 0; k--) {
            var name = System.Text.Encoding.UTF8.GetString(f.ReadBytes(f.ReadInt32())); int n = f.ReadInt32(), m = f.ReadInt32(); var v = new Vector3[n]; var nn = new Vector3[n]; var c = new Color32[n]; var u = new Vector4[n]; var q = new Vector4[n]; float F() => f.ReadSingle(); byte B() => (byte)Mathf.RoundToInt(Mathf.Clamp01(F()) * 255);
            for (int i = 0; i < n; i++) { v[i] = new Vector3(F(), F(), F()); nn[i] = new Vector3(F(), F(), F()); c[i] = new Color32(B(), B(), B(), B()); u[i] = new Vector4(F(), F(), F(), F()); q[i] = new Vector4(F(), F(), F(), F()); }
            var t = Enumerable.Range(0, m * 3).Select(_ => f.ReadInt32()).ToArray(); if (name != "Face" && name != "Words") continue;
            int right = 0; for (int i = 0; i < t.Length; i += 3) right += Vector3.Dot(Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]), nn[t[i]] + nn[t[i + 1]] + nn[t[i + 2]]) >= 0 ? 1 : -1; if (right < 0) for (int i = 0; i < t.Length; i += 3) (t[i + 1], t[i + 2]) = (t[i + 2], t[i + 1]);
            var g = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Ride/School/" + name + ".asset"); var bounds = g.bounds; g.Clear(); g.SetVertices(v); g.SetNormals(nn); g.SetColors(c); g.SetUVs(0, u); g.SetUVs(1, q); g.SetTriangles(t, 0, false); g.bounds = bounds; EditorUtility.SetDirty(g); said += name + " " + n + " ";
        }
        AssetDatabase.SaveAssets(); return said;
    }
}
