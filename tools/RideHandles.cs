using System; using System.Collections.Generic; using System.Linq; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// The five grab rings around a rider in the air, in a headset (RideGraph, "Grab rings"): one mesh, a ring and a bead for each, placed as RideGraph.Rings says
public static partial class RideBuild {
    static Mesh HandleMesh() {
        var v = new List<Vector3>(); var c = new List<Color>(); var u = new List<Vector3>(); var tri = new List<int>();
        var tints = new[] { new Color(1, .72f, .15f), new Color(.2f, .85f, 1), new Color(1, .35f, .6f), new Color(.4f, 1, .45f), new Color(.75f, .55f, 1) };
        for (int k = 0; k < 5; k++) {
            var at = RideGraph.Rings[k]; var face = Quaternion.LookRotation((at - new Vector3(0, 0, -.1f)).normalized);
            void Torus(float R, float r, int n, int m, Color tint) {
                int first = v.Count; for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { float a = i * Mathf.PI * 2 / n, b = j * Mathf.PI * 2 / m; var ring = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); v.Add(at + face * (ring * (R + r * Mathf.Cos(b)) + Vector3.forward * (r * Mathf.Sin(b)))); c.Add(Color.Lerp(tint, Color.white, .35f + .35f * Mathf.Cos(b))); u.Add(at); }
                for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { int p = first + i * m + j, q = first + (i + 1) % n * m + j, p1 = first + i * m + (j + 1) % m, q1 = first + (i + 1) % n * m + (j + 1) % m; tri.AddRange(new[] { p, p1, q, q, p1, q1 }); }
            }
            Torus(.075f, .011f, 28, 8, tints[k]); Torus(.022f, .018f, 14, 8, tints[k]);
        }
        const string path = "Assets/Alpspace/Ride/Handles.asset"; var m_ = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool fresh = !m_; if (fresh) m_ = new Mesh { name = "Handles" }; else m_.Clear();
        m_.SetVertices(v); m_.SetColors(c); m_.SetUVs(0, u); m_.SetTriangles(tri, 0); m_.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(m_, path); EditorUtility.SetDirty(m_); return m_;
    }
    static GameObject MakeHandles(Transform root) {
        var old = root.Find("AL_Handles"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var t = G(root, "AL_Handles", Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = HandleMesh(); var r = t.gameObject.AddComponent<MeshRenderer>();
        const string mat = "Assets/Alpspace/Ride/Materials/Handles.mat"; AssetDatabase.ImportAsset("Assets/Alpspace/Shaders/AlpHandle.shader"); var m = AssetDatabase.LoadAssetAtPath<Material>(mat); if (!m) { m = new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Alpspace/Shaders/AlpHandle.shader")); AssetDatabase.CreateAsset(m, mat); }
        r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; t.gameObject.SetActive(false); return t.gameObject;
    }
    /** only the rings, into the game scene as it is */
    public static string HandlesAdd() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath || s.isDirty || EditorApplication.isPlaying) return "not now: " + s.path + " dirty " + s.isDirty;
        var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; Graphs(); var ride = root.Find("AL_Ride"); var v = ride.GetComponent<Variables>(); v.declarations.Set("Handles", MakeHandles(root)); RideGraph.Numbers(v.declarations); EditorUtility.SetDirty(v);
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return "rings in, saved " + EditorSceneManager.SaveScene(s);
    }
}
