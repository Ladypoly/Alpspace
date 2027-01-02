using System; using System.Collections.Generic; using System.IO; using System.Linq;
using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
using Newtonsoft.Json.Linq;
// The board TRICK SCHOOL between the hut and the gondola. Its numbers and meshes come from tools/school/pack.py (output/school.bin), the places from plan() in page/src/school.ts (school.json), what it shows from the page:
// nothing on it is shared, each player sees their own. Everything that moves or changes does so in the shaders (AlpSchool*.shader); its light is in there as well, so it needs no bake.
public static partial class RideBuild {
    const string Sch = R + "School/";
    static Dictionary<string, Texture2D> SchoolData() {
        Directory.CreateDirectory(Sch); var all = new Dictionary<string, Texture2D>(); using var f = new BinaryReader(File.OpenRead("output/school.bin")); string Name() => System.Text.Encoding.UTF8.GetString(f.ReadBytes(f.ReadInt32()));
        for (int k = f.ReadInt32(); k > 0; k--) {
            var name = Name(); int n = f.ReadInt32(), m = f.ReadInt32(); var v = new Vector3[n]; var nn = new Vector3[n]; var c = new Color32[n]; var u = new Vector4[n]; var q = new Vector4[n]; float F() => f.ReadSingle(); byte B() => (byte)Mathf.RoundToInt(Mathf.Clamp01(F()) * 255);
            for (int i = 0; i < n; i++) { v[i] = new Vector3(F(), F(), F()); nn[i] = new Vector3(F(), F(), F()); c[i] = new Color32(B(), B(), B(), B()); u[i] = new Vector4(F(), F(), F(), F()); q[i] = new Vector4(F(), F(), F(), F()); }
            var t = Enumerable.Range(0, m * 3).Select(_ => f.ReadInt32()).ToArray();
            int right = 0; for (int i = 0; i < t.Length; i += 3) right += Vector3.Dot(Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]), nn[t[i]] + nn[t[i + 1]] + nn[t[i + 2]]) >= 0 ? 1 : -1; if (right < 0) for (int i = 0; i < t.Length; i += 3) (t[i + 1], t[i + 2]) = (t[i + 2], t[i + 1]);
            var path = Sch + name + ".asset"; var old = AssetDatabase.LoadAssetAtPath<Mesh>(path); var g = old ? old : new Mesh(); g.Clear(); g.name = "School" + name; g.SetVertices(v); g.SetNormals(nn); g.SetColors(c); g.SetUVs(0, u); g.SetUVs(1, q); g.SetTriangles(t, 0, false);
            g.bounds = name == "Face" || name == "Words" ? new Bounds(new Vector3(0, -.1f, -.15f), new Vector3(3.6f, 3.1f, .7f)) : new Bounds(new Vector3(-.88f, .06f, -.02f), new Vector3(1.4f, .9f, .1f)); // the shader moves everything to its place, all of it within this
            if (!old) AssetDatabase.CreateAsset(g, path); EditorUtility.SetDirty(g); mesh["School" + name] = g;
        }
        for (int k = f.ReadInt32(); k > 0; k--) {
            var name = Name(); int w = f.ReadInt32(), h = f.ReadInt32(); var path = Sch + name + ".asset"; AssetDatabase.DeleteAsset(path); var t = new Texture2D(w, h, name == "Table" ? TextureFormat.RGBAFloat : TextureFormat.RGBAHalf, false, true) { name = "School" + name, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, anisoLevel = 0 };
            var px = new Color[w * h]; for (int i = 0; i < px.Length; i++) px[i] = new Color(f.ReadSingle(), f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); t.SetPixels(px); t.Apply(false, false); AssetDatabase.CreateAsset(t, path);
            var so = new SerializedObject(t); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); all[name] = t;
        }
        return all;
    }
    static void School(Transform h) {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AlpBuild.Tex(Sch + "School.png", 2048, true, true, TextureWrapMode.Clamp, 5); var plan = JObject.Parse(File.ReadAllText(Sch + "school.json")); var at = plan["plan"]; var data = SchoolData(); Letters();
        Material M(string n, string shader, Texture main = null) { var m = Mat(n, shader); if (main) m.SetTexture("_MainTex", main); m.SetTexture("_Table", data["Table"]); if (m.HasProperty("_Motion")) m.SetTexture("_Motion", data["Motion"]); EditorUtility.SetDirty(m); return m; }
        var root = G(h, "AL_School", new Vector3(9.20f, 1.917f, 3.05f)); Id(root); /* the page carries it to the trick ramp and back: game.ts, board(at) */ root.localRotation = Quaternion.Euler(0, 97, 0);
        Show(root, "Face", "SchoolFace", M("School", "School", AssetDatabase.LoadAssetAtPath<Texture2D>(Sch + "School.png")), Vector3.zero); Show(root, "Names", "SchoolWords", M("SchoolWords", "SchoolWords", Letters().atlasTexture), Vector3.zero);
        var rider = M("SchoolRider", "SchoolRider"); var prop = M("SchoolProp", "SchoolRider"); prop.SetFloat("_Prop", 1); prop.EnableKeyword("_PROP"); prop.SetFloat("_Cull", 0); EditorUtility.SetDirty(prop);
        for (int i = 1; i < 11; i++) mesh["SchoolProp" + i] = AssetDatabase.LoadAssetAtPath<Mesh>(R + "Uber/Prop" + i + ".asset") ?? throw new Exception("no prop " + i);
        Show(root, "Rider", "SchoolRider", rider, Vector3.zero); var crew = Show(root, "Crew", "SchoolCrew", rider, Vector3.zero); var show = Show(root, "Prop", "SchoolProp1", prop, Vector3.zero);
        foreach (var (n, z) in new[] { ("SchoolName", -.033f), ("SchoolWhen", -.033f), ("SchoolHow", -.033f), ("SchoolCareer", -.025f), ("SchoolToGo0", -.052f), ("SchoolToGo1", -.052f), ("SchoolSteer", -.037f) }) {
            var q = at["texts"][n]; var t = Words(root, "AL_" + n, new Vector3((float)q["x"], (float)q["z"], z), (float)q["size"], new Color(1, .957f, .871f), new Vector2((float)q["w"], (float)q["h"]), "", 0, 1); t.localRotation = Quaternion.identity;
        }
        void Press(Transform p, string n, JToken box) { var t = G(p, "AL_" + n, new Vector3((float)box[0], (float)box[1], -.045f), 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3((float)box[2] + .012f, (float)box[3] + .012f, .09f); }
        Transform Group(string n) { var t = G(root, "AL_" + n, Vector3.zero); Id(t); return t; }
        void Row(string group, string name, JToken boxes) { var g = Group(group); int i = 0; foreach (var b in boxes) Press(g, name + i++, b); }
        Row("SchoolTabsVr", "SchoolTab", at["tabs"]["vr"]); Row("SchoolTabsKeys", "SchoolKey", at["tabs"]["keys"]); for (int s = 0; s < 4; s++) Row("SchoolSet" + s, $"SchoolTile{s}_", at["sets"][s]);
        Row("SchoolBody", "SchoolBody", at["steer"]["keys"]); foreach (var n in new[] { "Steady", "Radio" }) Press(root, "School" + n, at["steer"][n.ToLowerInvariant()]);
        var run = root.gameObject.AddComponent<Variables>(); run.declarations.Set("Root", root); run.declarations.Set("Crew", crew.gameObject); run.declarations.Set("Prop", show.gameObject); run.declarations.Set("Mesh", show.GetComponent<MeshFilter>()); for (int i = 1; i < 11; i++) run.declarations.Set("p" + i, mesh["SchoolProp" + i]);
        crew.gameObject.SetActive(false); show.gameObject.SetActive(false);
        // what the page writes can be read up to about 13 m; the board itself is seen from the whole terrace
        { var all = root.GetComponentsInChildren<MeshRenderer>(true); var far = all.Where(r => !r.GetComponent<TMPro.TextMeshPro>()).ToArray(); var lod = root.gameObject.AddComponent<LODGroup>(); lod.fadeMode = LODFadeMode.None; float At(float d) => 10 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); lod.SetLODs(new[] { new LOD(At(13), all), new LOD(At(90), far) }); lod.localReferencePoint = Vector3.zero; lod.size = 10; }
        root.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveSchool(R + "Graphs/School.asset", (int)plan["crew"]));
    }
    // only the board, in the game scene as it is
    public static string SchoolAgain() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        mesh = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); hubj = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json")); Lit();
        var h = s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).First(t => t.name == "Hut" && t.parent && t.GetComponentInChildren<BSObjectId>(true));
        var old = h.Cast<Transform>().Where(t => t.name == "School" || t.name == "AL_School" || t.name == "LessonSteer" || t.name == "SteadyName" || t.name.StartsWith("AL_Lesson") || t.name.StartsWith("AL_Steady") || t.name.StartsWith("AL_Body") || (t.name.StartsWith("Body") && t.name.EndsWith("Name"))).ToArray(); var gone = string.Join(" ", old.Select(t => t.name)); foreach (var t in old) UnityEngine.Object.DestroyImmediate(t.gameObject);
        School(h); HutFar(h);
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return "board built, out: " + gone + "; saved " + EditorSceneManager.SaveScene(s) + "; ids " + s.GetRootGameObjects().Sum(o => o.GetComponentsInChildren<BSObjectId>(true).Length);
    }
    // The old face of the board leaves the meshes the hut's prefab really uses (HutBuild.Fine welds them out of HutYard.fbx): the same faces tools/hub_school.py takes out of that file, so a later Fine() gives the same. Once; a second time finds nothing.
    public static string SchoolOut() {
        var m = Matrix4x4.TRS(new Vector3(9.20f, 1.917f, 3.05f), Quaternion.Euler(0, 97, 0), Vector3.one).inverse; var hut = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Alpspace/Hub/Hut.prefab"); var said = "";
        foreach (var n in new[] { "Stone", "Stone_Far", "Timber", "Timber_Far" }) {
            var g = AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Alpspace/Hub/Rest/HutYard_" + n + ".asset"); var stands = hut.GetComponentsInChildren<MeshFilter>(true).First(q => q.sharedMesh == g).transform; var k = m * hut.transform.worldToLocalMatrix * stands.localToWorldMatrix; var v = g.vertices.Select(k.MultiplyPoint3x4).ToArray(); var t = g.triangles; var keep = new List<int>();
            for (int i = 0; i < t.Length; i += 3) {
                var q = new[] { v[t[i]], v[t[i + 1]], v[t[i + 2]] }; var c = (q[0] + q[1] + q[2]) / 3; float post = new Vector2(Mathf.Abs(c.x) - 1.715f, c.z - .06f).magnitude; bool stays = n.StartsWith("Timber") && post > .078f && post < .135f;
                bool dead = !stays && Mathf.Abs(c.x) < 1.70f && c.z > -.075f && c.z < .105f && Mathf.Abs(c.y) < .90f && q.Max(p => Mathf.Abs(p.y)) < .915f && q.Max(p => Mathf.Abs(p.x)) < 1.86f && !(Mathf.Abs(c.y) > .855f && q.Min(p => p.z) < -.045f && q.Max(p => Mathf.Abs(p.y)) > .862f); if (!dead) { keep.Add(t[i]); keep.Add(t[i + 1]); keep.Add(t[i + 2]); }
            }
            said += n + " " + (t.Length - keep.Count) / 3 + " out; "; if (keep.Count == t.Length) continue;
            var from = keep.Distinct().ToArray(); var to = new Dictionary<int, int>(); foreach (var i in from) to[i] = to.Count; T[] Of<T>(T[] a) => a.Length == 0 ? a : from.Select(i => a[i]).ToArray(); var (p0, n0, t0, u0, u1, c0, b0) = (Of(g.vertices), Of(g.normals), Of(g.tangents), Of(g.uv), Of(g.uv2), Of(g.colors32), g.indexFormat);
            g.Clear(); g.indexFormat = b0; g.vertices = p0; g.normals = n0; g.tangents = t0; g.uv = u0; g.uv2 = u1; g.colors32 = c0; g.triangles = keep.Select(i => to[i]).ToArray(); g.RecalculateBounds(); EditorUtility.SetDirty(g);
        }
        AssetDatabase.SaveAssets(); return said;
    }
}
