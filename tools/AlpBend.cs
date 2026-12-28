using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// Everything on a mountain that is not in its models: rails, trains, spray, far things made here. AlpBend.Go ["wave", false] with nothing else to do: it opens the workshop,
// bends what still stands straight and saves the prefab. Run it after Place and the light. True: Place has just made everything anew out of models that are bent already.
// What it did is kept as an empty object under Rails (Place throws that away with the rest) and in tools/bends, so turns can be changed later: the old ones are taken out first.
public static class AlpBend {
    const string Kept = "tools/bends/";
    static readonly string[] Eye = { "Drive", "Dust", "Embers", "Dome", "dome" }; // these go round the eye
    public static Vector3 P(Slope s, Vector3 p) => Bend.Of(s.Dir)?.At(p) ?? p;
    static Vector3 Turn(Bend was, Bend now, Vector3 p) { if (was != null) p = was.Back(p); return now == null ? p : now.At(p); }
    static float Yaw(Bend was, Bend now, Vector3 p) { float y = 0; if (was != null) { p = was.Back(p); y -= was.Yaw(p); } return now == null ? y : y + now.Yaw(p); }
    public static string Go(string key, bool fresh) {
        var s = AlpSlope.Every.First(q => q.Key == key); AlpSlope.Use(s.Id); AlpStage.Shop(); var world = AlpSlope.Root(s); var w = world.transform; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var json = File.ReadAllText(Bend.File(s.Dir)); var hash = Hash128.Compute(json).ToString().Substring(0, 8); var now = new Bend(json); var home = w.Find("Rails"); var old = home.Cast<Transform>().FirstOrDefault(t => t.name.StartsWith("Bent ")); if (old && old.name == "Bent " + hash) return "bent already";
        var was = old ? new Bend(File.ReadAllText(Kept + old.name.Substring(5) + ".json")) : null; Directory.CreateDirectory(Kept); File.WriteAllText(Kept + hash + ".json", json);
        int meshes = 0, rails = 0, whole = 0, lods = 0; var done = new HashSet<Mesh>();
        void Down(Transform t) {
            bool still = t == w || (t.localPosition == Vector3.zero && t.localRotation == Quaternion.identity && t.localScale == Vector3.one);
            if (!still) {
                var box = t.GetComponent<BoxCollider>(); if (box && box.gameObject.layer == 7) { float half = (box.size.z - .1f) / 2; var f = t.localRotation * Vector3.forward * half; var a = Turn(was, now, t.localPosition - f); var b = Turn(was, now, t.localPosition + f); t.localPosition = (a + b) / 2; t.localRotation = Quaternion.LookRotation(b - a); box.size = new Vector3(box.size.x, box.size.y, (b - a).magnitude + .1f); rails++; return; }
                // one piece: turned round the middle of the way it goes
                var r = t.GetComponentInChildren<MeshRenderer>(true); var mat = r ? r.sharedMaterial : null; float mid = mat && mat.HasProperty("_Lo") && mat.HasProperty("_Hi") ? (mat.GetFloat("_Lo") + mat.GetFloat("_Hi")) / 2 : 0; var m0 = t.localPosition + t.localRotation * new Vector3(mid, 0, 0); var turn = Quaternion.Euler(0, Yaw(was, now, m0), 0); t.localRotation = turn * t.localRotation; t.localPosition = Turn(was, now, m0) - t.localRotation * new Vector3(mid, 0, 0); whole++; return;
            }
            var mf = t.GetComponent<MeshFilter>(); if (mf && mf.sharedMesh && !Eye.Contains(mf.sharedMesh.name) && done.Add(mf.sharedMesh)) {
                var path = AssetDatabase.GetAssetPath(mf.sharedMesh); bool own = path.EndsWith(".asset"), made = path.Contains("/Light/Far/") || mf.sharedMesh.name.StartsWith("Far"); if (own && !(fresh && made)) { Shape(mf.sharedMesh, was, now); meshes++; } }
            var l = t.GetComponent<LODGroup>(); if (l && !(fresh && t.name.StartsWith("Section_") && t.parent && t.parent.name == "Far")) { l.localReferencePoint = Turn(was, now, l.localReferencePoint); lods++; } // fresh sections measure from their snow, which is bent already
            foreach (Transform c in t) if (c != old) Down(c);
        }
        Down(w); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var mark = new GameObject("Bent " + hash).transform; mark.SetParent(home, false);
        foreach (var c in w.GetComponentsInChildren<MeshCollider>(true)) { var m = c.sharedMesh; c.sharedMesh = null; c.sharedMesh = m; }
        AssetDatabase.SaveAssets(); PrefabUtility.SaveAsPrefabAssetAndConnect(world, s.Prefab, InteractionMode.AutomatedAction); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return $"{s.Name}: own meshes {meshes}, rail pieces {rails}, whole things {whole}, detail groups {lods}";
    }
    // a mesh of ours keeps how it is stored: not readable in the game, if it was not
    static void Shape(Mesh m, Bend was, Bend now) {
        var so = new SerializedObject(m); var p = so.FindProperty("m_IsReadable"); bool open = p.boolValue; if (!open) { p.boolValue = true; so.ApplyModifiedPropertiesWithoutUndo(); }
        Bend.Shape(m, was, now); if (!open) { so.Update(); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); } EditorUtility.SetDirty(m);
    }
    // the models as the bend leaves them, for a look at the numbers
    public static string Look(string key) { var s = AlpSlope.Every.First(q => q.Key == key); var t = AssetDatabase.LoadAllAssetsAtPath(s.Dir + s.Name + "Terrain.fbx").OfType<Mesh>().OrderBy(m => m.name).ToArray(); return string.Join("\n", t.Select(m => $"{m.name} x {m.bounds.min.x:0}..{m.bounds.max.x:0} z {m.bounds.min.z:0}..{m.bounds.max.z:0}")); }
}
