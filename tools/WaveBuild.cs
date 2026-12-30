using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// The Frozen Wave: what only this mountain needs in Unity. bash tools/wave.sh, then output/wave/WaveAll.cs: WaveBuild.Import, Place, Light, AlpLight.Bake, (wait), AlpLight.Finish, Shots, Cost, Weight.
public static class WaveBuild {
    const string D = "Assets/Alpspace/Wave/", V = "Assets/Alpspace/Village/", DM = D + "Materials/", P = D + "Wave", L = D + "Light/"; static Vector3 At => new Vector3(0, 2560, -1250) + AlpSlope.Now.At; const int N = 54;
    // the long middle is seen in passing: smaller ground pictures and light sheets there, but where clear ice is ridden
    static bool Fine(string id) { int i = int.Parse(id); return i < 14 || i > 48 || i >= 26 && i <= 28 || i == 39 || i == 40; }
    static bool Deck(string id) => Array.IndexOf(new[] { "26", "27", "28", "34", "35", "36", "37", "38", "39", "40" }, id) >= 0; // what is ridden there needs more light points than what is only seen
    static readonly System.Globalization.CultureInfo C = System.Globalization.CultureInfo.InvariantCulture;
    public static string Open() { AlpSlope.Use("frozen_wave"); var s = AlpStage.Shop(); ftLightmaps.RefreshFull(); Relink(); return s.path + " roots " + string.Join(", ", s.GetRootGameObjects().Select(g => g.name)) + " maps " + LightmapSettings.lightmaps.Length; }
    static Mesh[] All(string kind) => AssetDatabase.LoadAllAssetsAtPath(P + kind + ".fbx").OfType<Mesh>().OrderBy(m => m.name).ToArray();
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AssetDatabase.StartAssetEditing();
        try {
            foreach (var f in Directory.GetFiles(D, "Terrain_*.png")) AlpBuild.Tex(f.Replace('\\', '/'), Fine(f.Substring(f.Length - 6, 2)) ? 1024 : 512, true, true, TextureWrapMode.Clamp, 8);
            AlpBuild.Tex(D + "Trim.png", 2048, true, true, TextureWrapMode.Repeat); AlpBuild.Tex(D + "WaveFace.png", 2048, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "WaveCrack.png", 1024, false, true, TextureWrapMode.Repeat, 6); AlpBuild.Tex(D + "WaveCloth.png", 1024, true, true, TextureWrapMode.Clamp, 5); AlpBuild.Tex(D + "WaveSky.png", 4096, true, false, TextureWrapMode.Repeat, 5);
            foreach (var k in new[] { "Terrain", "Sea" }) AlpBuild.Model(P + k + ".fbx", true); foreach (var k in new[] { "Rocks", "RocksFar", "Props", "Far", "Basalt", "Lace", "Cloth" }) AlpBuild.Model(P + k + ".fbx", false);
            AlpBuild.Model(P + "Solid.fbx", true, ModelImporterNormals.None);
        } finally { AssetDatabase.StopAssetEditing(); }
        return "imported; shaders with errors: " + string.Join(" ", Directory.GetFiles(D, "*.shader").Select(f => AssetDatabase.LoadAssetAtPath<Shader>(f.Replace('\\', '/'))).Where(s => ShaderUtil.ShaderHasError(s)).SelectMany(s => ShaderUtil.GetShaderMessages(s).Take(3).Select(m => s.name + ": " + m.message + " line " + m.line)));
    }
    static Transform Fresh(Transform parent, string name) { var old = parent.Find(name); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var g = new GameObject(name).transform; g.SetParent(parent, false); return g; }
    static MeshRenderer Put(Transform parent, Mesh m, Material mat, string name = null) {
        var g = new GameObject(name ?? m.name); g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
        r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r;
    }
    static Mesh Own(string name) { Directory.CreateDirectory(D + "Meshes"); var p = D + "Meshes/" + name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = name; EditorUtility.SetDirty(m); return m; }
    static Mesh Lit(Mesh m) { Directory.CreateDirectory(L + "Far"); var p = L + "Far/" + m.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(m); c.name = m.name; AssetDatabase.CreateAsset(c, p); } else { EditorUtility.CopySerialized(m, c); c.name = m.name; EditorUtility.SetDirty(c); } return c; }
    // little squares that always look at the eye: places, sizes; the shader turns them
    static Mesh Dots(string name, IList<Vector3> at, Func<int, Vector2> two, Func<int, Color> col, Bounds? b) {
        var m = Own(name); var v = new List<Vector3>(); var uv = new List<Vector2>(); var u2 = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
        for (int i = 0; i < at.Count; i++) { int k = v.Count; var own = two(i); var tone = col(i); foreach (var e in new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) }) { v.Add(at[i]); uv.Add(new Vector2(e.Item1, e.Item2)); u2.Add(own); c.Add(tone); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, u2); m.SetColors(c); m.SetTriangles(t, 0); if (b != null) m.bounds = b.Value; else { m.RecalculateBounds(); var q = m.bounds; q.Expand(1); m.bounds = q; } return m;
    }
    // near: metres to the middle of the piece up to which the full version shows; gone: where even the far one ends, 0: never
    static void Swap(GameObject on, Vector3 at, float near, Renderer[] full, Renderer[] far, float gone = 0) {
        var l = on.GetComponent<LODGroup>(); if (!l) l = on.AddComponent<LODGroup>(); float S(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); l.fadeMode = LODFadeMode.None;
        l.SetLODs(far == null || far.Length == 0 ? new[] { new LOD(S(near), full) } : new[] { new LOD(S(near), full), new LOD(gone > 0 ? S(gone) : 0, far) }); l.localReferencePoint = at; l.size = 100;
    }
    // three versions: full, from near on the far one, from low on the lowest
    static void Swap3(GameObject on, Vector3 at, float near, float lowFrom, Renderer[] full, Renderer[] far, Renderer[] low, float gone = 900) {
        var l = on.GetComponent<LODGroup>(); if (!l) l = on.AddComponent<LODGroup>(); float S(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); l.fadeMode = LODFadeMode.None;
        l.SetLODs(new[] { new LOD(S(near), full), new LOD(S(lowFrom), far), new LOD(S(gone), low) }); l.localReferencePoint = at; l.size = 100;
    }
    // the page waits for this name before it takes anyone there; the other one belongs to the Village Run
    static void Mark(Transform w) { var old = w.Find("AL_SlopeHere"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); AlpBuild.Here(w, AlpSlope.Now.Marker); }
    // the light on everything, after a bake or when the workshop was opened again
    public static string Finish() { Open(); var log = AlpLight.Finish(); return log + "; " + Dress(); }
    // a workshop opened again forgets that far copies share the near ones' light sheets: they show red and pale. Bundles are safe, Finish runs first
    static void Relink() { var world = AlpSlope.Root(AlpSlope.Now); if (!world) return; var w = world.transform; var far = w.Find("Far"); if (!far) return; foreach (var r in far.GetComponentsInChildren<MeshRenderer>(true)) { var k = r.name.StartsWith("Low") || r.name.StartsWith("Far") ? r.name.Substring(3) : ""; int u = k.IndexOf('_'); if (u < 1) continue; var q = w.Find(k.Substring(0, u) + "/" + k); if (!q || k.StartsWith("Rocks") || k.StartsWith("Stuff")) continue; var from = q.GetComponent<MeshRenderer>(); r.lightmapIndex = from.lightmapIndex; r.lightmapScaleOffset = from.lightmapScaleOffset; } }
    // after AlpLight.Finish: the lowest versions take the same light sheets
    public static string Dress() {
        Open(); var world = AlpSlope.Root(AlpSlope.Now); var w = world.transform; int n = 0; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        Mark(w); foreach (var r in w.Find("Far").GetComponentsInChildren<MeshRenderer>(true)) if (r.name.StartsWith("Low")) { var k = r.name.Substring(3); var from = w.Find(k.Substring(0, k.IndexOf('_')) + "/" + k).GetComponent<MeshRenderer>(); r.lightmapIndex = from.lightmapIndex; r.lightmapScaleOffset = from.lightmapScaleOffset; if (from.lightmapIndex >= 0 && from.lightmapIndex < 60000) n++; }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "lowest versions lit " + n;
    }
    // The models come in bent already; AlpBend turns every mesh of our own once more, so what is joined from them is joined again after it (Groups).
    static long Backdrop(Transform w) { long tris = 0; var sea = AssetDatabase.LoadAssetAtPath<Material>(DM + "Sea.mat"); var sky = AssetDatabase.LoadAssetAtPath<Material>(DM + "Storm.mat");
        var back = Fresh(w, "Backdrop"); var parts = All("Sea").ToDictionary(m => m.name); foreach (var (name, pick) in new (string, Func<string, bool>)[] { ("Flank", n => n == "Flank"), ("Sea", n => n.StartsWith("Sea_")), ("BreakersAhead", n => n.StartsWith("Breaker_") && n[8] < '5'), ("BreakersRound", n => n.StartsWith("Breaker_") && n[8] >= '5'), ("Dome", n => n == "Dome") }) {
            var m = Own(name); m.CombineMeshes(parts.Where(q => pick(q.Key)).OrderBy(q => q.Key).Select(q => new CombineInstance { mesh = q.Value, transform = Matrix4x4.identity }).ToArray(), true, false); m.RecalculateBounds(); var q2 = m.bounds;
            if (name == "Dome") q2 = new Bounds(new Vector3(0, -900, 2300), new Vector3(4000, 5000, 7000)); else foreach (var z in new[] { 100f, 1200f, 2400f, 3600f, 4500f }) q2.Encapsulate(new Vector3(0, -.35f * z, z)); /* the shader draws what lies too far off nearer by: the camera must not leave it out */ m.bounds = q2; tris += m.GetIndexCount(0) / 3; Put(back, m, name == "Dome" ? sky : sea); }
        return tris;
    }
    public static string Place() {
        AlpSlope.Use("frozen_wave"); var s = AlpStage.Shop(); var world = AlpSlope.Root(AlpSlope.Now); if (!world) world = new GameObject("Wave", typeof(BS.BSBakedLighting)); if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        turned = Bend.Of(D); var w = world.transform; w.position = At; foreach (var t in w.Cast<Transform>().ToArray()) UnityEngine.Object.DestroyImmediate(t.gameObject); AlpBuild.Air();
        var det = V + "Detail.png"; var face = D + "WaveFace.png";
        var rock = AlpBuild.Mat(DM, "Rock", "Alpspace/WaveRock", ("_MainTex", V + "Crag.png"), ("_Shape", V + "CragN.png")); var prop = AlpBuild.Mat(DM, "Props", "Alpspace/WaveProp", ("_MainTex", D + "Trim.png")); var ice = AlpBuild.Mat(DM, "Basalt", "Alpspace/WaveIce", ("_MainTex", face), ("_Detail", det), ("_Crack", D + "WaveCrack.png"));
        var lace = AlpBuild.Mat(DM, "Lace", "Alpspace/WaveCloth", ("_MainTex", face)); lace.SetFloat("_Lace", 1); var cloth = AlpBuild.Mat(DM, "Cloth", "Alpspace/WaveCloth", ("_MainTex", D + "WaveCloth.png")); cloth.SetFloat("_Lace", 0);
        var sea = AlpBuild.Mat(DM, "Sea", "Alpspace/WaveSea", ("_MainTex", face)); var sky = AlpBuild.Mat(DM, "Storm", "Alpspace/WaveSky", ("_MainTex", D + "WaveSky.png"), ("_Clouds", V + "Clouds.png"));
        var hang = AlpBuild.Mat(DM, "Spray", "Alpspace/WaveSpray"); hang.SetFloat("_Drive", 0); var drive = AlpBuild.Mat(DM, "Drive", "Alpspace/WaveSpray"); drive.SetFloat("_Drive", 1); var beam = AlpBuild.Mat(DM, "Beam", "Alpspace/WaveSpray"); beam.SetFloat("_Drive", 2);
        long tris = 0; Material Of(string kind, string n) => kind == "Rocks" ? rock : kind == "Props" ? prop : kind == "Basalt" ? ice : kind == "Lace" ? lace : kind == "Cloth" ? cloth : AlpBuild.Mat(DM, n, "Alpspace/WaveGround", ("_MainTex", D + n + ".png"), ("_Detail", det), ("_Face", face), ("_Crack", D + "WaveCrack.png"));
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Basalt", "Lace", "Cloth", "Solid" }) { var root = Fresh(w, kind);
            foreach (var m in All(kind)) { GameObject g; if (kind == "Solid") { g = new GameObject(m.name); g.transform.SetParent(root, false); } else { tris += m.GetIndexCount(0) / 3; g = Put(root, m, Of(kind, m.name)).gameObject; if (kind != "Lace" && kind != "Cloth") GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic); }
                if (kind == "Terrain" || kind == "Solid") { g.layer = 14; g.AddComponent<MeshCollider>().sharedMesh = m; } } }
        Physics.SyncTransforms(); var far = All("Far").Concat(All("RocksFar")).ToDictionary(m => m.name); var fr = Fresh(w, "Far"); Renderer Old(string kind, string n) { var t = w.Find(kind + "/" + kind + "_" + n); return t ? t.GetComponent<Renderer>() : null; }
        for (int i = 0; i < N; i++) { var id = i.ToString("00"); var g = Fresh(fr, "Section_" + id); var ground = Old("Terrain", id); var low = new Dictionary<string, Renderer>();
            foreach (var n in new[] { "FarTerrain_", "FarRocks_", "FarStuff_", "FarBasalt_", "LowTerrain_", "LowBasalt_" }) if (far.TryGetValue(n + id, out var m)) low[n] = Put(g, n == "FarStuff_" || n == "FarRocks_" ? Lit(m) : m, n.EndsWith("Terrain_") ? ground.sharedMaterial : n == "FarRocks_" ? rock : n.EndsWith("Basalt_") ? ice : prop);
            var c = ground.GetComponent<MeshFilter>().sharedMesh.bounds.center; if (ground.GetComponent<MeshCollider>().Raycast(new Ray(w.position + new Vector3(c.x, 900, c.z), Vector3.down), out var hit, 3000)) c.y = hit.point.y - w.position.y;
            Renderer[] Few(params Renderer[] q) => q.Where(r => r).ToArray(); Renderer Low(string n) => low.TryGetValue(n, out var r) ? r : null;
            Swap3(g.gameObject, c, 190, 420, Few(ground, Old("Rocks", id)), Few(Low("FarTerrain_"), Low("FarRocks_")), Few(Low("LowTerrain_"))); var c0 = turned.Back(c); /* AlpBend turns these by itself, and only the sections not */ var a = Old("Basalt", id); if (a) Swap3(a.gameObject, c0, id == "03" ? 106 : 122, 330, Few(a), Few(Low("FarBasalt_")), Few(Low("LowBasalt_")));
            a = Old("Props", id); if (a) Swap(a.gameObject, c0, id == "08" || id == "09" ? 118 : 150, Few(a), Few(Low("FarStuff_")), id == (N - 1).ToString("00") ? 0 : id == "08" || id == "09" ? 1200 : 600); a = Old("Lace", id); if (a) Swap(a.gameObject, c0, 330, Few(a), null); a = Old("Cloth", id); if (a) Swap(a.gameObject, c0, 800, Few(a), null);
        }
        for (int i = 0; far.TryGetValue("Rest_" + i.ToString("00"), out var m); i++) { var r = Put(Fresh(fr, "Three_" + i.ToString("00")), m, sea); Swap(r.transform.parent.gameObject, turned.Back(m.bounds.center), 740, new Renderer[0], new Renderer[] { r }, 1640); } // three sections as one, in the sea's material, which needs no light sheet
        var b = File.ReadAllBytes(D + "Spray.bytes"); var f = new float[b.Length / 4]; Buffer.BlockCopy(b, 0, f, 0, b.Length); var drops = Enumerable.Range(0, f.Length / 4).Select(i => new Vector4(f[i * 4], f[i * 4 + 1], f[i * 4 + 2], f[i * 4 + 3])).ToArray(); var air = Fresh(w, "Air"); var rnd = new System.Random(4); float R() => (float)rnd.NextDouble();
        foreach (var g in drops.GroupBy(q => Mathf.Clamp((int)((q.z + 80) / 100), 0, N - 1))) { var q = g.ToArray(); var m = Dots("Spray_" + g.Key.ToString("00"), q.Select(z => (Vector3)z).ToArray(), i => new Vector2(q[i].w, R()), i => Color.white, null); var r = Put(air, m, hang); Swap(r.gameObject, m.bounds.center, 230, new Renderer[] { r }, null); }
        Put(air, Dots("Drive", Enumerable.Range(0, 130).Select(i => new Vector3(R(), R(), R())).ToArray(), i => Vector2.zero, i => new Color(R(), 0, R(), 1), new Bounds(new Vector3(0, -900, 2300), new Vector3(3000, 4000, 7000))), drive);
        { var o = JArr(File.ReadAllText(D + "beam.json")); var m = Own("Beam"); var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); // four long sheets: two crossed each way
          foreach (var way in new[] { 1, -1 }) foreach (var up in new[] { false, true }) for (int k = 0; k < 6; k++) { int z = v.Count; foreach (var (e, side) in new[] { (k, -1), (k, 1), (k + 1, 1), (k + 1, -1) }) { float x = e / 6f, wide = side * (1.2f + 15 * x); v.Add(new Vector3(up ? 0 : wide, up ? wide * .5f : 0, way * (1.8f + 330 * x))); uv.Add(new Vector2(x, side)); } t.AddRange(new[] { z, z + 1, z + 2, z, z + 2, z + 3 }); }
          m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, uv); m.SetTriangles(t, 0); m.bounds = new Bounds(Vector3.zero, new Vector3(660, 30, 660)); Put(air, m, beam).transform.localPosition = new Vector3(o[0], o[1], o[2]); }
        { var o = JArr(File.ReadAllText(D + "shafts.json").Replace("], [", ", ")
              .Replace("[[", "[").Replace("]]", "]")); var m = Own("Shafts"); var v = new List<Vector3>(); var nn = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
          for (int i = 0; i + 7 < o.Length; i += 8) { var a0 = new Vector3(o[i], o[i + 1], o[i + 2]); var b0 = new Vector3(o[i + 3], o[i + 4], o[i + 5]); var d = (b0 - a0).normalized; var s0 = Vector3.Cross(d, Vector3.up).normalized; var s1 = Vector3.Cross(d, s0);
            foreach (var (side, face2) in new[] { (s0, s1), (s1, s0) }) for (int k = 0; k <= 4; k++) { float x = k / 4f; int z = v.Count; foreach (var e in new[] { -1, 1 }) { v.Add(Vector3.Lerp(a0, b0, x) + side * (e * Mathf.Lerp(o[i + 6], o[i + 7], x))); nn.Add(face2); uv.Add(new Vector2(x, e)); } if (k < 4) t.AddRange(new[] { z, z + 1, z + 3, z, z + 3, z + 2 }); } }
          m.SetVertices(v); m.SetNormals(nn); m.SetUVs(0, uv); m.SetUVs(1, uv); m.SetTriangles(t, 0); m.RecalculateBounds(); var ray = AlpBuild.Mat(DM, "Shafts", "Alpspace/WaveSpray"); ray.SetFloat("_Drive", 3); var r3 = Put(air, m, ray); Swap(r3.gameObject, m.bounds.center, 260, new Renderer[] { r3 }, null); }
        tris += Backdrop(w);
        var rails = Fresh(w, "Rails"); foreach (var r in Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["rails"]) { var p = r["points"].Select(q => new Vector3((float)q[0], (float)q[1], (float)q[2])).ToArray(); var h = Fresh(rails, (string)r["id"]);
            for (int i = 0; i + 1 < p.Length; i++) { var g = new GameObject("s" + i) { layer = 7 }; g.transform.SetParent(h, false); g.transform.localPosition = (p[i] + p[i + 1]) / 2; g.transform.localRotation = Quaternion.LookRotation(p[i + 1] - p[i]); var x = g.AddComponent<BoxCollider>(); x.isTrigger = true; x.size = new Vector3(.3f, .25f, (p[i + 1] - p[i]).magnitude + .1f); } }
        Mark(w); PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, AlpStage.ShopPath); return "placed, triangles " + tris;
    }
    static Vector3 Bent(Vector3 p) => (turned ??= Bend.Of(D)).At(p); static Bend turned; // the course is in straight metres
    // how far each detail group measures from the middle of what it shows: after the bend it must be the same place
    public static string Groups() {
        Open(); var w = AlpSlope.Root(AlpSlope.Now).transform; if (PrefabUtility.IsPartOfPrefabInstance(w.gameObject)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); Backdrop(w);
        foreach (Transform t in w.Find("Props")) { var i = t.name.Substring(t.name.Length - 2); var r = t.GetComponent<MeshRenderer>(); if (Deck(i) || i == "07" || i == "08" || i == "09") { r.forceMeshLod = 0; EditorUtility.SetDirty(r); } } // what is ridden keeps its whole model: a thinner one pulls the boards' pictures and light apart
        PrefabUtility.SaveAsPrefabAssetAndConnect(w.gameObject, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
        var rows = new List<(float d, string n)>(); foreach (var g in w.GetComponentsInChildren<LODGroup>(true)) { var rs = g.GetLODs().SelectMany(l => l.renderers).Where(r => r && r.GetComponent<MeshFilter>()).ToArray(); if (rs.Length == 0) { rows.Add((-1, g.name + " EMPTY")); continue; }
            var id = g.name.StartsWith("Section_") ? g.name.Substring(8) : null; var ground = id != null ? w.Find("Terrain/Terrain_" + id) : null; var r0 = ground ? ground.GetComponent<MeshRenderer>() : rs[0]; var c = r0.bounds.center; var at = g.transform.TransformPoint(g.localReferencePoint); rows.Add((Vector2.Distance(new Vector2(c.x, c.z), new Vector2(at.x, at.z)), g.transform.parent.name + "/" + g.name)); }
        var sec = rows.Where(r => r.n.Contains("Section_")).ToArray(); return $"{rows.Count} groups; sections: {sec.Length}, farthest {sec.Max(r => r.d):0.0} m; others:\n" + string.Join("\n", rows.Where(r => !r.n.Contains("Section_")).GroupBy(r => r.n.Split('/')[0]).Select(k => $"{k.Key} {k.Count()} farthest " + string.Join(", ", k.OrderByDescending(r => r.d).Take(3).Select(r => $"{r.n} {r.d:0.0}")))) + "\n" + string.Join("; ", sec.OrderByDescending(r => r.d).Take(4).Select(r => $"{r.n} {r.d:0.0}"));
    }
    static float[] JArr(string s) => s.Trim('[', ']', ' ', '\n').Split(',').Select(q => float.Parse(q, C)).ToArray();
    // --- light, a draft: storm slate from all sides, the sun through one hole, green where it soaks through the waves, lanterns
    static BakeryLightmapGroup Group(string name, int size, BakeryLightmapGroup.ftLMGroupMode mode) {
        var p = L + "Groups/" + name + ".asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(p); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, p); }
        g.resolution = size; g.mode = mode; g.bitmask = 1; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g); return g;
    }
    static void Catch(MeshRenderer r, BakeryLightmapGroup g) {
        GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps;
        var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 1; so.ApplyModifiedPropertiesWithoutUndo(); var s = r.GetComponent<BakeryLightmapGroupSelector>(); if (!s) s = r.gameObject.AddComponent<BakeryLightmapGroupSelector>(); s.lmgroupAsset = g;
    }
    public static string Light() {
        AlpSlope.Use("frozen_wave"); AlpStage.Shop(); Directory.CreateDirectory(L + "Groups"); AssetDatabase.Refresh(); var world = AlpSlope.Root(AlpSlope.Now); var w = world.transform; int n = 0; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Basalt" }) foreach (Transform t in w.Find(kind)) { var id = t.name.Substring(t.name.Length - 2); n++;
            Catch(t.GetComponent<MeshRenderer>(), kind == "Terrain" ? Group("Ground_" + id, Fine(id) ? 512 : 256, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Basalt" ? Group("Basalt_" + id, 512, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Props" && t.GetComponent<MeshFilter>().sharedMesh.vertexCount > 9000 ? Group("Signs_" + id, 1024, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : Group("Stands_" + id, Deck(id) ? 1024 : 512, BakeryLightmapGroup.ftLMGroupMode.PackAtlas)); }
        var old = GameObject.Find("Light"); if (old) UnityEngine.Object.DestroyImmediate(old); var root = new GameObject("Light").transform;
        var sun = new GameObject("Sun").AddComponent<BakeryDirectLight>(); sun.transform.SetParent(root); sun.transform.rotation = Quaternion.LookRotation(new Vector3(.5505f, -.4204f, -.7206f)); sun.color = new Color(1, .87f, .70f).gamma; sun.intensity = 1.0f; sun.indirectIntensity = 1; sun.shadowSpread = .03f; sun.samples = 6;
        var sky = new GameObject("Sky").AddComponent<BakerySkyLight>(); sky.transform.SetParent(root); sky.color = new Color(.36f, .50f, .60f).gamma; sky.intensity = .50f; sky.samples = 12; sky.hemispherical = false;
        foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText(D + "lamps.json"))) { var o = new GameObject("Soak").AddComponent<BakeryPointLight>(); o.transform.SetParent(root); o.transform.position = w.position + Bent(new Vector3((float)q[0], (float)q[1], (float)q[2])); o.color = ((int)q[5] == 2 ? new Color(1, .74f, .46f) : new Color(.34f, .88f, .70f)).gamma; o.intensity = (float)q[3] * ((int)q[5] == 2 ? 2.3f : .95f); o.cutoff = (float)q[4]; o.shadowSpread = 2.5f; o.realisticFalloff = false; o.samples = 8; o.indirectIntensity = 1; }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); BakerySettingsGuard.Final = false; return "draft ready to bake, renderers " + n + ", lamps " + (root.childCount - 2);
    }
    // a file of lines "name x y z yaw pitch": course metres, y given, one picture each
    public static string Shots(string list, string outDir, int w, int h, float fov) {
        Open(); Directory.CreateDirectory(outDir); var rows = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).Select(l => l.Split(' ')).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w, h, TextureFormat.RGB24, false); cam.targetTexture = rt;
        foreach (var q in rows) { float F(int i) => float.Parse(q[i], C); go.transform.SetPositionAndRotation(At + new Vector3(F(1), F(2), F(3)), Quaternion.Euler(F(5), F(4), 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); File.WriteAllBytes(outDir + "/" + q[0] + ".jpg", tex.EncodeToJPG(90)); }
        RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return rows.Length + " pictures";
    }
    // what a Quest 2 sized view would be sent: down the line and down every way, and looking round
    public static string Cost() {
        Open(); var all = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled).Select(r => (r, b: r.bounds, t: (int)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3)).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToDictionary(x => x.r);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!lod.TryGetValue(a.r, out var x)) return true; float h = x.size / (2 * Vector3.Distance(p, x.at) * tan); return h >= x.lo && h < x.hi; }).ToArray(); rows.Add((on.Sum(a => a.t), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.transform.parent.name.StartsWith("Section") ? "Far" : a.r.transform.parent.name).OrderByDescending(g => g.Sum(a => a.t)).Select(g => $"{g.Key} {g.Sum(a => a.t) / 1000f:0.0}k in {g.Count()}")))); }
        var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(p => Bent(new Vector3((float)p[0], (float)p[1], (float)p[2]))).ToArray();
        for (int i = 0; i + 6 < line.Length; i += 8) { var p = At + line[i] + Vector3.up * 1.6f; See(p, Quaternion.LookRotation(line[i + 6] - line[i]), $"z {line[i].z:0} ahead"); if (i % 24 == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"z {line[i].z:0} yaw {y}"); }
        foreach (var q in File.ReadAllLines("output/long_wave/shots.txt").Where(l => l.Trim().Length > 0).Select(l => l.Split(' '))) See(At + new Vector3(float.Parse(q[1], C), float.Parse(q[2], C), float.Parse(q[3], C)), Quaternion.Euler(float.Parse(q[5], C), float.Parse(q[4], C), 0), q[0]);
        UnityEngine.Object.DestroyImmediate(go); return $"{rows.Count} views, triangles sent: median {rows.Select(r => r.t).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.t)}, over 120k {rows.Count(r => r.t > 120000)}; draws median {rows.Select(r => r.d).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(8).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // replays the test rides of tools/wave_rides.py over what really stands in the scene (no Play mode): is there snow under the board, does anything visible go through the rider, how wide is the way overhead
    public static string Ride(string outDir) {
        Open(); Directory.CreateDirectory(outDir); var made = new List<Collider>(); var text = ""; var hitsAll = new Dictionary<string, int>();
        try {
            foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)) { var k = r.transform.parent ? r.transform.parent.name : ""; if (k != "Basalt" && k != "Props" && k != "Rocks") continue; var c = r.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = r.GetComponent<MeshFilter>().sharedMesh; made.Add(c); }
            Physics.SyncTransforms(); var seen = new HashSet<Collider>(made);
            foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText("output/long_wave/rides/rides.json"))) {
                var rows = File.ReadAllLines("output/long_wave/rides/" + q["name"] + ".csv").Select(l => l.Split(',').Select(v => float.Parse(v, C)).ToArray()).ToArray(); int none = 0, off = 0, on = 0; float worst = 0; var hits = new List<string>();
                for (int i = 0; i + 1 < rows.Length; i++) { Vector3 a = At + Bent(new Vector3(rows[i][1], rows[i][2], rows[i][3])), b = At + Bent(new Vector3(rows[i + 1][1], rows[i + 1][2], rows[i + 1][3]));
                    if ((int)rows[i][5] == 0) { on++; if (!Physics.Raycast(a + Vector3.up * 1.2f, Vector3.down, out var g, 8, 1 << 14)) none++; else { float d = Mathf.Abs(g.point.y - a.y); worst = Mathf.Max(worst, d); if (d > .35f) off++; } }
                    var m = b - a; if (m.magnitude > .05f && m.magnitude < 12) foreach (var h in Physics.SphereCastAll(a + Vector3.up * 1.25f, .3f, m.normalized, m.magnitude)) if (seen.Contains(h.collider) && h.distance > 0) { hits.Add($"{h.collider.transform.parent.name}_{h.collider.name} z{rows[i][3]:0} u{rows[i][1]:0}"); } }
                foreach (var h in hits.Distinct()) hitsAll[h] = hitsAll.TryGetValue(h, out var n) ? n + 1 : 1;
                text += $"{q["name"]} end {q["end"]} time {q["time"]} top {q["top"]} walls {q["walls"]} stops {q["stops"]} crack {q["crack"]} longest air {q["air"]} s | on snow {on}, no ground {none}, more than .35 off {off}, worst {worst:0.00} | touches {hits.Distinct().Count()}\n"; }
        } finally { foreach (var c in made) UnityEngine.Object.DestroyImmediate(c); }
        File.WriteAllText(outDir + "/rides.txt", text + string.Join("\n", hitsAll.OrderByDescending(h => h.Value).Select(h => h.Key + " in " + h.Value))); return text + "touched: " + string.Join(", ", hitsAll.OrderByDescending(h => h.Value).Take(25).Select(h => h.Key + " x" + h.Value));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/long_wave/bundle, nothing the page loads
    public static string Pack() {
        var o = "output/long_wave/bundle"; Directory.CreateDirectory(o); var b = new AssetBundleBuild { assetBundleName = "frozen_wave_weight", assetNames = new[] { AlpSlope.All.First(q => q.Id == "frozen_wave").Prefab } };
        var m = BuildPipeline.BuildAssetBundles(o, new[] { b }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget); return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/frozen_wave_weight").Length / 1048576f).ToString("0.0", C) + " MB packed" : "failed, see the log";
    }
    // what the bundle has to carry, as the platform it is set to stores it
    public static string Weight() {
        var size = typeof(Editor).Assembly.GetType("UnityEditor.TextureUtil").GetMethod("GetStorageMemorySizeLong", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic, null, new[] { typeof(Texture) }, null); var s = EditorUserBuildSettings.activeBuildTarget + "\n"; double all = 0, mesh = 0;
        foreach (var d in AssetDatabase.GetDependencies(AlpSlope.All.First(q => q.Id == "frozen_wave").Prefab, true).OrderBy(q => q)) foreach (var o in AssetDatabase.LoadAllAssetsAtPath(d)) { if (o is Texture t) { double m = (long)size.Invoke(null, new object[] { t }) / 1048576.0; all += m; if (m > .6) s += $"{Path.GetFileName(d)} {t.width}x{t.height} {(t is Texture2D q ? q.format.ToString() : "")} {m:0.0} MB\n"; } if (o is Mesh k) { double m = k.vertexCount * (double)Enumerable.Range(0, k.vertexBufferCount).Sum(b => k.GetVertexBufferStride(b)); for (int i = 0; i < k.subMeshCount; i++) m += k.GetIndexCount(i) * (k.indexFormat == IndexFormat.UInt16 ? 2 : 4); mesh += m / 1048576.0; } }
        return s + $"pictures {all:0.0} MB, meshes {mesh:0.0} MB, before packing";
    }
}
