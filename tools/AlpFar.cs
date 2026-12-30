using System;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
// The shaders pull far land in to where the eye's view ends (Shaders/AlpView.hlsl), but Unity leaves out whatever lies beyond that end before any shader runs.
// So the boxes of everything on the horizon reach to within 850 m of every place on the ride, on the side where the land is: then a view of only 1000 m shows it too. Run after building one of these mountains.
public static class AlpFar {
    const float Reach = 850;
    static bool Horizon(string slope, string shader, string name) => slope == "moon_drop" ? shader == "Alpspace/MoonFar" || name.StartsWith("LowTerrain_") : slope == "first_thaw" ? name == "Land" || name.StartsWith("Wood") || name == "Lake" : name.StartsWith("land_") || name.StartsWith("FarTerrain_") || name.StartsWith("FarBasalt_") || name.StartsWith("DeepTerrain_") || name.StartsWith("Miles_");
    public static string Fix() => string.Join("\n", new[] { "moon_drop", "runaway_express", "first_thaw" }.Select(One));
    static string One(string id) {
        AlpSlope.Use(id); AlpStage.Shop(); var s = AlpSlope.Now; var root = AlpSlope.Root(s); var o = root.transform.position; int n = 0, fixedIn = 0;
        var eyes = JObject.Parse(File.ReadAllText(s.Dir + "course.json"))["line"].Select(q => o + AlpBend.P(s, new Vector3((float)q[0], (float)q[1], (float)q[2]))).Where((_, i) => i % 12 == 0).ToArray();
        foreach (var g in root.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.sharedMaterial && Horizon(id, r.sharedMaterial.shader.name, r.name)).GroupBy(r => r.GetComponent<MeshFilter>().sharedMesh)) {
            var m = g.Key; var t = g.First().transform; var b = m.bounds; var all = b; foreach (var e in eyes) { var eye = t.InverseTransformPoint(e); var p = b.ClosestPoint(eye); float l = (p - eye).magnitude; if (l > Reach) all.Encapsulate(eye + (p - eye) * (Reach / l)); }
            if ((all.size - b.size).magnitude < 1) continue; if (!AssetDatabase.GetAssetPath(m).EndsWith(".asset")) { fixedIn++; continue; } m.bounds = all; EditorUtility.SetDirty(m); n++;
        }
        AssetDatabase.SaveAssets(); return s.Name + ": " + n + " boxes reach nearer, " + fixedIn + " lie in a model file";
    }
}
