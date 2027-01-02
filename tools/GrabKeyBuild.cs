using System; using System.Collections.Generic; using System.Linq;
using BS; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// The switch "set grab points" on the plank of the board TRICK SCHOOL (run after SchoolBuild): a tile like its neighbours, in the wind tunnel's paint (Alp/Fan), its words written by the page.
// It hangs under AL_SchoolBody, so only a headset sees it (a keyboard grabs with keys and directions), and it goes wherever the board goes.
// It stands where the words of the chosen steering stood; those move to where the title was.
public static class GrabKeyBuild {
    static void Plate(List<Vector3> v, List<Vector3> n, List<Color> c, List<Vector2> u, List<int> t, float w, float h, float r, float front, float back, Color col, float surf) {
        var ring = new List<Vector2>(); foreach (var (x, y, a) in new[] { (1, 1, 0f), (-1, 1, 90f), (-1, -1, 180f), (1, -1, 270f) }) for (int i = 0; i <= 6; i++) { float q = (a + i * 15) * Mathf.Deg2Rad; ring.Add(new Vector2(x * (w / 2 - r) + Mathf.Cos(q) * r, y * (h / 2 - r) + Mathf.Sin(q) * r)); }
        int Add(Vector3 p, Vector3 no) { v.Add(p); n.Add(no); c.Add(col); u.Add(new Vector2(0, surf)); return v.Count - 1; }
        int mid = Add(new Vector3(0, 0, front), Vector3.back); var face = ring.Select(p => Add(new Vector3(p.x, p.y, front), Vector3.back)).ToArray(); for (int i = 0; i < ring.Count; i++) t.AddRange(new[] { mid, face[(i + 1) % ring.Count], face[i] });
        for (int i = 0; i < ring.Count; i++) { var a = ring[i]; var b = ring[(i + 1) % ring.Count]; var no = new Vector3(b.y - a.y, a.x - b.x, 0).normalized; int s = Add(new Vector3(a.x, a.y, front), no); Add(new Vector3(a.x, a.y, back), no); Add(new Vector3(b.x, b.y, front), no); Add(new Vector3(b.x, b.y, back), no); t.AddRange(new[] { s, s + 2, s + 1, s + 1, s + 2, s + 3 }); }
    }
    public static string Go() {
        var s = EditorSceneManager.GetActiveScene(); var all = s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).ToList();
        var board = all.First(q => q.name == "AL_School"); var body = all.First(q => q.name == "AL_SchoolBody"); var steer = all.First(q => q.name == "AL_SchoolSteer"); var at = (RectTransform)steer; at.anchoredPosition3D = new Vector3(-1.215f, at.anchoredPosition3D.y, at.anchoredPosition3D.z); EditorUtility.SetDirty(at); /* the text's own kind of transform keeps its place in these */ var words = all.First(q => q.name == "AL_SchoolName").gameObject;
        foreach (var o in all.Where(q => q && (q.name == "AL_SchoolGrab" || q.name == "AL_SchoolGrabText")).ToList()) if (o) UnityEngine.Object.DestroyImmediate(o.gameObject);
        var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color>(); var u = new List<Vector2>(); var t = new List<int>();
        Plate(v, n, c, u, t, .385f, .365f, .03f, -.024f, .01f, new Color(.006f, .008f, .018f), .12f); // the ink edge, like the other tiles
        Plate(v, n, c, u, t, .361f, .341f, .024f, -.028f, -.024f, new Color(.03f, .11f, .30f), .12f);  // the face, proud of it
        var path = "Assets/Alpspace/Fan/GrabKey.asset"; var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path); var fresh = !mesh; if (fresh) mesh = new Mesh(); mesh.Clear(); mesh.name = "GrabKey"; mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetColors(c); mesh.SetUVs(0, u); mesh.SetTriangles(t, 0); if (fresh) AssetDatabase.CreateAsset(mesh, path); EditorUtility.SetDirty(mesh);
        var key = new GameObject("AL_SchoolGrab") { layer = 5 }; key.transform.SetParent(body, false); key.transform.position = board.TransformPoint(new Vector3(.408f, -1.267f, -.040f)); key.transform.rotation = board.rotation;
        key.AddComponent<MeshFilter>().sharedMesh = mesh; var r = key.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/Alpspace/Fan/Fan.mat"); r.shadowCastingMode = ShadowCastingMode.Off;
        var box = key.AddComponent<BoxCollider>(); box.isTrigger = true; box.size = new Vector3(.39f, .38f, .09f); box.center = new Vector3(0, 0, -.02f); key.AddComponent<BSObjectId>().Id = "alp_al_schoolgrab";
        var say = UnityEngine.Object.Instantiate(words, key.transform, false); say.name = "AL_SchoolGrabText"; say.transform.localPosition = new Vector3(0, 0, -.033f); say.transform.localRotation = Quaternion.identity; say.GetComponent<BSObjectId>().Id = "alp_al_schoolgrabtext";
        var tm = say.GetComponent<TMPro.TextMeshPro>(); tm.rectTransform.sizeDelta = new Vector2(.34f, .30f); tm.alignment = TMPro.TextAlignmentOptions.Center; tm.enableAutoSizing = false; tm.fontSize = .62f; tm.richText = true; tm.textWrappingMode = TMPro.TextWrappingModes.NoWrap; tm.text = "SET GRAB\nPOINTS\n<color=#FFC430>OFF</color>";
        var so = new SerializedObject(say.GetComponent<BSText>()); /* in the app and in Play the words are laid out by these, not by the TextMeshPro */ so.FindProperty("text").stringValue = tm.text; so.FindProperty("fontSize").floatValue = tm.fontSize; so.FindProperty("rectTransformSizeDelta").vector2Value = tm.rectTransform.sizeDelta;
        foreach (var k in new[] { "horizontalAlignment", "verticalAlignment" }) so.FindProperty(k).intValue = 1; so.FindProperty("enableWordWrapping").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo();
        EditorSceneManager.MarkSceneDirty(s); AssetDatabase.SaveAssets(); return $"switch in at {key.transform.position}, saved {EditorSceneManager.SaveScene(s)}";
    }
}
