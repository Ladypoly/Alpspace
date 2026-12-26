using System; using System.Collections.Generic; using System.IO; using System.Linq;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// Bakes the slope's light with Bakery. AlpLight.Setup [false] is a quick draft for testing and the normal choice; [true] is the high quality of the
// final bake, only when the creator says so. Order: AlpBuild.Place, AlpLight.Setup, AlpLight.Bake, wait for AlpLight.State, AlpLight.Finish.
// The hut stands in the bake as a shadow caster only; it brings its own light in its own prefab.
public static class AlpLight {
    static Slope S => AlpSlope.Now; static string V => S.Dir; static string L => S.Dir + "Light/"; static string Log => "output/" + S.Id + "/bake_state.txt";
    static Transform Village => AlpSlope.Root(S).transform;
    static BakeryLightmapGroup Group(string name, int size, BakeryLightmapGroup.ftLMGroupMode mode) {
        var p = L + "Groups/" + name + ".asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(p); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, p); }
        g.resolution = size; g.mode = mode; g.bitmask = 1; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g); return g;
    }
    static void Catch(MeshRenderer r, BakeryLightmapGroup g) { // g null: only throws a shadow
        GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps;
        var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = g ? 1 : 0; so.ApplyModifiedPropertiesWithoutUndo();
        var s = r.GetComponent<BakeryLightmapGroupSelector>(); if (g) { if (!s) s = r.gameObject.AddComponent<BakeryLightmapGroupSelector>(); s.lmgroupAsset = g; } else if (s) UnityEngine.Object.DestroyImmediate(s);
    }
    public static string Setup(bool final) {
        AlpStage.Shop(); // alone: Bakery takes the light and the folder of every open scene
        int size = final ? 1024 : 512; var signs = File.ReadAllText(V + "signs.json"); // boards need a map of their own to be lit cleanly
        Directory.CreateDirectory(L + "Groups"); AssetDatabase.Refresh(); var v = Village; Apart(v, false); int n = 0;
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Trees", "Basalt", "Back" }) if (v.Find(kind)) foreach (Transform t in v.Find(kind)) {
            var id = t.name.Substring(t.name.Length - 2); Catch(t.GetComponent<MeshRenderer>(), kind == "Terrain" ? Group("Ground_" + id, size, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : t.name.StartsWith("Back_") ? Group("Back_" + id, size, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Trees" ? null : kind == "Props" && signs.Contains("\"" + id + "\"") ? Group("Signs_" + id, size, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Basalt" ? Group("Basalt_" + id, t.GetComponent<MeshFilter>().sharedMesh.vertexCount > 9000 ? size : size / 2, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : Group("Stands_" + id, size, BakeryLightmapGroup.ftLMGroupMode.PackAtlas)); n++;
        }
        var hub = GameObject.Find("Hub"); if (hub) foreach (var r in hub.GetComponentsInChildren<MeshRenderer>()) if (!r.name.StartsWith("HutAll_")) Catch(r, null);
        var old = GameObject.Find("Light"); if (old) UnityEngine.Object.DestroyImmediate(old); var root = new GameObject("Light").transform;
        // strengths are what the lightmap shows on flat ground facing the light; colours are linear, Bakery takes them as picked
        var sun = new GameObject("Sun").AddComponent<BakeryDirectLight>(); sun.transform.SetParent(root); sun.transform.rotation = Quaternion.LookRotation(new Vector3(.5505f, -.4204f, -.7206f));
        bool dusk = S.Mood > 0; sun.color = (dusk ? new Color(1, .46f, .22f) : new Color(1, .80f, .55f)).gamma; sun.intensity = dusk ? .72f : 1.0f; sun.indirectIntensity = 1; sun.shadowSpread = .02f; sun.samples = final ? 32 : 6;
        var sky = new GameObject("Sky").AddComponent<BakerySkyLight>(); sky.transform.SetParent(root); sky.color = (dusk ? new Color(.36f, .34f, .78f) : new Color(.36f, .52f, .95f)).gamma; sky.intensity = dusk ? .42f : .46f; sky.samples = final ? 64 : 12; sky.hemispherical = false;
        if (v.Find("Lava")) foreach (Transform t in v.Find("Lava")) Glow(t.gameObject, root, final);
        if (File.Exists(S.Dir + "lamps.json")) foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText(S.Dir + "lamps.json"))) { // daylight that soaks through a roof of ice, and lava in a cave: Bakery drops large light sheets
            var o = new GameObject("Soak").AddComponent<BakeryPointLight>(); o.transform.SetParent(root); o.transform.position = v.position + new Vector3((float)q[0], (float)q[1], (float)q[2]); o.color = ((int)q[5] == 1 ? new Color(1, .20f, .045f) : (int)q[5] == 2 ? new Color(1, .74f, .46f) : new Color(.24f, .62f, 1)).gamma; o.intensity = (float)q[3]; o.cutoff = (float)q[4]; o.shadowSpread = 2.5f; o.realisticFalloff = false; o.samples = final ? 32 : 8; o.indirectIntensity = 1;
        }
        PrefabUtility.SaveAsPrefabAssetAndConnect(v.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); BakerySettingsGuard.Final = final; return (final ? "final" : "draft") + " ready to bake, renderers " + n;
    }
    // what glows lights what stands round it: lava red, spring water green. A lighter copy of the mesh, only for the bake
    static void Glow(GameObject lava, Transform root, bool final) {
        var from = lava.GetComponent<MeshFilter>().sharedMesh; var v = from.vertices; var c = from.colors; var t = from.triangles;
        foreach (var water in new[] { false, true }) {
            var keep = new List<int>(); for (int i = 0; i < t.Length; i += 3) if (c[t[i]].b > .5f == water) { keep.Add(t[i]); keep.Add(t[i + 1]); keep.Add(t[i + 2]); } if (keep.Count == 0) continue;
            var m = new Mesh { name = lava.name + (water ? "_water" : "_glow") }; m.vertices = v.Select(p => p + Vector3.up * .05f).ToArray(); m.uv = from.uv; m.normals = from.normals; m.triangles = keep.ToArray(); m.RecalculateBounds(); Directory.CreateDirectory(L + "Glow"); var path = L + "Glow/" + m.name + ".asset"; AssetDatabase.DeleteAsset(path); AssetDatabase.CreateAsset(m, path);
            var g = new GameObject(m.name); g.transform.SetParent(root, false); g.transform.position = lava.transform.position; g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = lava.GetComponent<MeshRenderer>().sharedMaterial; r.shadowCastingMode = ShadowCastingMode.Off; r.enabled = true;
            var l = g.AddComponent<BakeryLightMesh>(); l.color = (water ? new Color(.25f, .95f, .90f) : new Color(1, .27f, .05f)).gamma; l.intensity = water ? 1.1f : 3.4f; l.cutoff = water ? 18 : 50; float area = 0; var w3 = m.vertices; for (int i = 0; i < keep.Count; i += 3) area += Vector3.Cross(w3[keep[i + 1]] - w3[keep[i]], w3[keep[i + 2]] - w3[keep[i]]).magnitude * .5f;
            l.samples = Mathf.Clamp((int)(area / (water ? 1.2f : 8) * (final ? 3 : 1)), final ? 256 : 48, 3000); /* a ray that stands for too much area is dropped without a word */ l.samples2 = final ? 16 : 6; l.indirectIntensity = 1;
        }
    }
    public static string Bake() {
        if (EditorSceneManager.GetActiveScene().path != S.Shop || UnityEngine.SceneManagement.SceneManager.sceneCount > 1) return "not baked: open this mountain's workshop alone (AlpLight.Setup does)";
        var scene = EditorSceneManager.GetActiveScene(); var go = scene.GetRootGameObjects().FirstOrDefault(q => q.name == "!ftraceLightmaps");
        if (!go) { go = new GameObject("!ftraceLightmaps") { hideFlags = HideFlags.HideInHierarchy }; EditorSceneManager.MoveGameObjectToScene(go, scene); }
        var s = go.GetComponent<ftLightmapsStorage>(); if (!s) s = go.AddComponent<ftLightmapsStorage>();
        BakerySettingsGuard.Restore(); BakerySettingsGuard.Fill(s); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(scene); Directory.CreateDirectory("output/" + S.Id); File.WriteAllText(Log, "started " + DateTime.Now.ToString("HH:mm:ss"));
        var w = EditorWindow.GetWindow<ftRenderLightmap>(); w.LoadRenderSettings(); if ("Assets/" + ftRenderLightmap.outputPath + "/" != L) return "not baked: Bakery would write into " + ftRenderLightmap.outputPath + " instead of " + L; EditorApplication.delayCall += () => w.RenderButton(false); return "bake asked for";
    }
    public static string State() { var m = LightmapSettings.lightmaps; return "busy " + ftRenderLightmap.bakeInProgress + " lightmaps " + m.Length + " files " + (Directory.Exists(L) ? Directory.GetFiles(L, "*_final.hdr").Length : 0) + " first " + (m.Length > 0 && m[0].lightmapColor ? AssetDatabase.GetAssetPath(m[0].lightmapColor) + " " + m[0].lightmapColor.width + " " + m[0].lightmapColor.format : "none"); }

    // --- after the bake: far versions take the same light ---
    class Picture { public int w, h; public Color[] c; public Color At(Vector2 u) { int x = Mathf.Clamp((int)(u.x * w), 0, w - 1), y = Mathf.Clamp((int)(u.y * h), 0, h - 1); return c[y * w + x]; } }
    static Picture Read(string path) { // Radiance picture, run-length packed or flat
        var b = File.ReadAllBytes(path); int p = 0; string Line() { int a = p; while (b[p] != 10) p++; return System.Text.Encoding.ASCII.GetString(b, a, p++ - a); }
        string l; while ((l = Line()).Length > 0) { } var d = Line().Split(' '); int h = int.Parse(d[1]), w = int.Parse(d[3]); var o = new Color[w * h]; var row = new byte[w * 4];
        for (int y = 0; y < h; y++) {
            if (b[p] == 2 && b[p + 1] == 2 && (b[p + 2] << 8 | b[p + 3]) == w) { p += 4; for (int k = 0; k < 4; k++) for (int x = 0; x < w;) { int n = b[p++]; if (n > 128) { n -= 128; byte q = b[p++]; while (n-- > 0) row[x++ * 4 + k] = q; } else while (n-- > 0) row[x++ * 4 + k] = b[p++]; } }
            else { Buffer.BlockCopy(b, p, row, 0, w * 4); p += w * 4; }
            int at = (d[0] == "-Y" ? h - 1 - y : y) * w; for (int x = 0; x < w; x++) { float f = row[x * 4 + 3] == 0 ? 0 : Mathf.Pow(2, row[x * 4 + 3] - 136); o[at + x] = new Color(row[x * 4] * f, row[x * 4 + 1] * f, row[x * 4 + 2] * f, 1); }
        }
        return new Picture { w = w, h = h, c = o };
    }
    // What nobody can see from the hut (tools/AlpSeen.cs) stands under one object that the page switches off up there; before any work on it, everything goes home.
    static int Apart(Transform v, bool apart) {
        if (PrefabUtility.IsPartOfPrefabInstance(v)) PrefabUtility.UnpackPrefabInstance(v.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        string Home(string n) => n.StartsWith("Far") ? "Far/Section_" + n.Substring(n.Length - 2) : n.Substring(0, n.IndexOf('_')); var box = v.Find("AL_OutOfSight");
        if (!apart) { if (box) { foreach (var t in box.Cast<Transform>().ToArray()) t.SetParent(v.Find(Home(t.name)), true); UnityEngine.Object.DestroyImmediate(box.gameObject); } return 0; }
        if (!File.Exists(S.Dir + "unseen.txt")) return 0; AlpBuild.Here(v, "AL_OutOfSight"); box = v.Find("AL_OutOfSight"); int c = 0;
        foreach (var n in File.ReadAllLines(S.Dir + "unseen.txt").Where(n => n.Length > 0)) { var t = v.Find(Home(n) + "/" + n); if (t) { t.SetParent(box, true); c++; } } return c;
    }
    public static string Finish() {
        var v = Village; Apart(v, false); v.position = AlpBuild.Hub + S.At; ftLightmaps.RefreshFull(); /* a workshop opened again shows no light until Bakery hands its maps out */ var maps = LightmapSettings.lightmaps;
        if (v.Find("Terrain/Terrain_00").GetComponent<MeshRenderer>().lightmapIndex is < 0 or > 60000) return "NOT finished: the ground holds no light, bake first"; var read = new Dictionary<int, Picture>(); var log = ""; int lit = 0; var sum = Color.black; int cnt = 0;
        var glow = GameObject.Find("Light"); if (glow) foreach (var r in glow.GetComponentsInChildren<MeshRenderer>()) r.enabled = false;
        for (int i = 0; i < S.N; i++) {
            var id = i.ToString("00"); var ground = v.Find("Terrain/Terrain_" + id).GetComponent<MeshRenderer>(); var sec = v.Find("Far/Section_" + id);
            var ft = sec.Find("FarTerrain_" + id).GetComponent<MeshRenderer>(); ft.lightmapIndex = ground.lightmapIndex; ft.lightmapScaleOffset = ground.lightmapScaleOffset; if (ground.lightmapIndex < 0 || ground.lightmapIndex > 60000) log += " no light on ground " + id;
            { var bn = v.Find("Basalt/Basalt_" + id); var bf = sec.Find("FarBasalt_" + id); if (bn && bf) { var a = bn.GetComponent<MeshRenderer>(); var b = bf.GetComponent<MeshRenderer>(); b.lightmapIndex = a.lightmapIndex; b.lightmapScaleOffset = a.lightmapScaleOffset; } }
            foreach (var (far, near) in new[] { ("FarRocks_", "Rocks/Rocks_"), ("FarStuff_", "Props/Props_") }) {
                var f = sec.Find(far + id); var q = v.Find(near + id); if (!f || !q) continue; var r = q.GetComponent<MeshRenderer>(); if (r.lightmapIndex < 0 || r.lightmapIndex > 60000) { log += " no light on " + q.name; continue; }
                if (!read.TryGetValue(r.lightmapIndex, out var pic)) read[r.lightmapIndex] = pic = Read(AssetDatabase.GetAssetPath(maps[r.lightmapIndex].lightmapColor));
                var m = f.GetComponent<MeshFilter>().sharedMesh; var from = q.GetComponent<MeshFilter>().sharedMesh; Vector3[] a = from.vertices, an = from.normals, b = m.vertices, bn = m.normals; var uv = from.uv2;
                var src = AssetDatabase.LoadAllAssetsAtPath(V + S.Name + (far == "FarRocks_" ? "RocksFar.fbx" : "Far.fbx")).OfType<Mesh>().First(z => z.name == far + id).colors; var o = new Color[b.Length]; var st = r.lightmapScaleOffset;
                var cells = new Dictionary<Vector3Int, List<int>>(); const float Side = 2f; Vector3Int Cell(Vector3 z) => Vector3Int.FloorToInt(z / Side);
                for (int k = 0; k < a.Length; k++) { var c = Cell(a[k]); if (!cells.TryGetValue(c, out var li)) cells[c] = li = new List<int>(); li.Add(k); }
                for (int k = 0; k < b.Length; k++) {
                    var c0 = Cell(b[k]); int R = 1; var total = Color.black; float wsum = 0;
                    for (; R <= 4 && wsum <= 0; R++) for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) if (cells.TryGetValue(c0 + new Vector3Int(x, y, z), out var li)) foreach (var e in li) {
                        float d = (a[e] - b[k]).sqrMagnitude, n = Mathf.Max(0, Vector3.Dot(an[e], bn[k])); if (n < .3f || d > 16 * R) continue; float w = n * n / (d + .04f); total += pic.At(new Vector2(uv[e].x * st.x + st.z, uv[e].y * st.y + st.w)) * w; wsum += w;
                    }
                    var light = wsum > 0 ? total / wsum : new Color(.2f, .24f, .4f); sum += light; cnt++; var t = src.Length > k ? src[k] : Color.white;
                    o[k] = far == "FarRocks_" ? new Color(light.r / 1.5f, light.g / 1.5f, light.b / 1.5f, t.g) : new Color(light.r * t.r / 1.5f, light.g * t.g / 1.5f, light.b * t.b / 1.5f, t.a);
                }
                m.SetColors(o.Select(z => (Color32)z).ToArray()); EditorUtility.SetDirty(m); lit++;
            }
        }
        foreach (var r in v.GetComponentsInChildren<MeshRenderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off; var hub = GameObject.Find("Hub"); if (hub) foreach (var r in hub.GetComponentsInChildren<MeshRenderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off;
        log += ", out of the hut's sight " + Apart(v, true); PrefabUtility.SaveAsPrefabAssetAndConnect(v.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "far meshes lit " + lit + ", mean " + sum / Mathf.Max(1, cnt) + ", lightmaps " + maps.Length + log;
    }
}
