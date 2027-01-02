using System; using System.Collections.Generic; using System.Linq; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// The five grab rings around a rider in the air, in a headset (RideGraph, "Grab rings"): one mesh, a ring and a bead for each, placed as RideGraph.Rings says
public static partial class RideBuild {
    static Mesh HandleMesh(int k) {
        var v = new List<Vector3>(); var c = new List<Color>(); var u = new List<Vector3>(); var tri = new List<int>();
        var tint = new[] { new Color(1, .72f, .15f), new Color(.2f, .85f, 1), new Color(1, .35f, .6f), new Color(.4f, 1, .45f), new Color(.75f, .55f, 1) }[k]; var face = Quaternion.LookRotation((RideGraph.Rings[k] - new Vector3(0, .7f, -.1f)).normalized);
        void Torus(float R, float r, int n, int m) {
            int first = v.Count; for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { float a = i * Mathf.PI * 2 / n, b = j * Mathf.PI * 2 / m; var ring = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); v.Add(face * (ring * (R + r * Mathf.Cos(b)) + Vector3.forward * (r * Mathf.Sin(b)))); c.Add(Color.Lerp(tint, Color.white, .35f + .35f * Mathf.Cos(b))); u.Add(Vector3.zero); }
            for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { int p = first + i * m + j, q = first + (i + 1) % n * m + j, p1 = first + i * m + (j + 1) % m, q1 = first + (i + 1) % n * m + (j + 1) % m; tri.AddRange(new[] { p, p1, q, q, p1, q1 }); }
        }
        Torus(.085f, .011f, 28, 8); Torus(.022f, .018f, 14, 8);
        var path = "Assets/Alpspace/Ride/Handle" + (k + 1) + ".asset"; var mesh_ = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool fresh = !mesh_; if (fresh) mesh_ = new Mesh { name = "Handle" + (k + 1) }; else mesh_.Clear();
        mesh_.SetVertices(v); mesh_.SetColors(c); mesh_.SetUVs(0, u); mesh_.SetTriangles(tri, 0); mesh_.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(mesh_, path); EditorUtility.SetDirty(mesh_); return mesh_;
    }
    static GameObject MakeHandles(Transform root) {
        var old = root.Find("AL_Handles"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var t = G(root, "AL_Handles", Vector3.zero); const string mat = "Assets/Alpspace/Ride/Materials/Handles.mat"; AssetDatabase.ImportAsset("Assets/Alpspace/Shaders/AlpHandle.shader"); var m = AssetDatabase.LoadAssetAtPath<Material>(mat); if (!m) { m = new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Alpspace/Shaders/AlpHandle.shader")); AssetDatabase.CreateAsset(m, mat); }
        for (int k = 0; k < 5; k++) { var c = G(t, "Zone" + (k + 1), RideGraph.Rings[k]); c.gameObject.AddComponent<MeshFilter>().sharedMesh = HandleMesh(k); var r = c.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; c.gameObject.SetActive(false); }
        t.gameObject.SetActive(false); return t.gameObject;
    }
    // The rider in a grab: the feet go where the board under them goes (tipped, lifted), the knees bend out, one hand goes down to its edge. One pose for every way the board can point, grab after grab (RideGraph samples them)
    static BSSeat Grabs(Transform p, string n, SeatPose at) {
        var old = p.Find(n); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var deck = new Vector3(0, -.85f, 0); var edges = new[] { new Vector3(-.14f, -.85f, 0), new Vector3(0, -.85f, .72f), new Vector3(0, -.85f, -.72f), new Vector3(.14f, -.85f, 0), new Vector3(.14f, -.85f, 0) }; var left = new[] { true, true, false, true, false };
        var all = new List<SeatPose>();
        for (int k = 0; k < 5; k++) {
            var q = Quaternion.Euler(RideGraph.Tips[k]); Vector3 Move(Vector3 x) => deck + RideGraph.Shifts[k] + q * (x - deck); var o = at;
            o.leftFootPosition = Move(at.leftFootPosition); o.rightFootPosition = Move(at.rightFootPosition); o.leftFootRotation = q * at.leftFootRotation; o.rightFootRotation = q * at.rightFootRotation;
            var bend = new Vector3(.08f, RideGraph.Shifts[k].y * .8f, 0); o.leftKneeHint += bend; o.rightKneeHint += bend; o.pelvisPosition += new Vector3(0, -.06f, 0); o.chestHint += new Vector3(.08f, -.06f, 0);
            if (left[k]) o.leftHandPosition = Move(edges[k]); else o.rightHandPosition = Move(edges[k]);
            for (int i = 0; i < 37; i++) all.Add(Turned(o, Quaternion.Euler(0, i * 10, 0)));
        }
        var s = Chair(p, n, at); Frames(s, all.ToArray(), 3.6f); s.gameObject.SetActive(false); return s;
    }
    /** only the markers, the grab poses and the boards' marks, into the game scene as it is */
    public static string HandlesAdd() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath || s.isDirty || EditorApplication.isPlaying) return "not now: " + s.path + " dirty " + s.isDirty;
        var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; Graphs(); var ride = root.Find("AL_Ride"); var v = ride.GetComponent<Variables>(); var shelf = root.Find("Looks");
        v.declarations.Set("Handles", MakeHandles(root)); v.declarations.Set("GrabB", Grabs(shelf, "GrabB", Board)); v.declarations.Set("GrabS", Grabs(shelf, "GrabS", Skis)); RideGraph.Numbers(v.declarations); EditorUtility.SetDirty(v);
        int boards = 0; for (int i = 0; i < RideGraph.Slots; i++) { var b = root.Find("AL_Ride" + i); if (!b) continue; var d = b.GetComponent<Variables>(); foreach (var name in new[] { "Grab", "GrabW" }) d.declarations.Set(name, 0f); EditorUtility.SetDirty(d); boards++; }
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return "in, boards " + boards + ", saved " + EditorSceneManager.SaveScene(s);
    }
}
