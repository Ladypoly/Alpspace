using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Moon Drop: what only this mountain needs in Unity. bash tools/moon.sh, then output/moon/MoonAll.cs: MoonBuild.Import, Place, Light, AlpLight.Bake, (wait), Finish, Shots, Cost, Weight.
public static class MoonBuild {
    const string D = "Assets/Alpspace/Moon/", V = "Assets/Alpspace/Village/", DM = D + "Materials/", P = D + "Moon", L = D + "Light/"; static Vector3 At => new Vector3(0, 2560, -1250) + AlpSlope.Now.At; const int N = 50;
    static readonly System.Globalization.CultureInfo C = System.Globalization.CultureInfo.InvariantCulture;
    public static string Open() { AlpSlope.Use("moon_drop"); var s = AlpStage.Shop(); ftLightmaps.RefreshFull(); Relink(); return s.path + " roots " + string.Join(", ", s.GetRootGameObjects().Select(g => g.name)) + " maps " + LightmapSettings.lightmaps.Length; }
    // the run stands bent in the world, everything written in files is in straight metres
    static Bend Way => Bend.Of(D); static Vector3 Turned(Vector3 p) => Way?.At(p) ?? p; static float Heading(Vector3 p) => Way?.Yaw(p) ?? 0;
    static Mesh[] All(string kind) => !File.Exists(P + kind + ".fbx") ? new Mesh[0] : AssetDatabase.LoadAllAssetsAtPath(P + kind + ".fbx").OfType<Mesh>().OrderBy(m => m.name).ToArray();
    static readonly string[] Kinds = { "Terrain", "Rocks", "Props", "Basalt", "Crystal", "Glow", "Solid" };
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AssetDatabase.StartAssetEditing();
        try {
            foreach (var f in Directory.GetFiles(D, "Terrain_*.png")) { int k = int.Parse(Path.GetFileNameWithoutExtension(f).Substring(8)); AlpBuild.Tex(f.Replace('\\', '/'), k < 16 || k > 45 ? 1024 : 512, true, true, TextureWrapMode.Clamp, 8); } /* the 3,000 m that came later at half size, or the mountain is too heavy to load */
            AlpBuild.Tex(D + "Trim.png", 4096, true, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "Stone.png", 1024, false, true, TextureWrapMode.Repeat, 6); AlpBuild.Tex(D + "Puff.png", 512, false, false, TextureWrapMode.Clamp, 5); AlpBuild.Tex(D + "Planet.png", 4096, true, true, TextureWrapMode.Clamp, 5); AlpBuild.Tex(D + "Heaven.png", 2048, true, false, TextureWrapMode.Repeat, 6); if (File.Exists(D + "FarLand.png")) AlpBuild.Tex(D + "FarLand.png", 4096, true, false, TextureWrapMode.Clamp, 6);
            foreach (var k in Kinds.Concat(new[] { "RocksFar", "Far" })) if (File.Exists(P + k + ".fbx")) AlpBuild.Model(P + k + ".fbx", k == "Terrain" || k == "Solid", k == "Solid" ? ModelImporterNormals.None : ModelImporterNormals.Import);
            if (File.Exists(D + "FarLand.fbx")) AlpBuild.Model(D + "FarLand.fbx", false);
        } finally { AssetDatabase.StopAssetEditing(); }
        return "imported; shaders with errors: " + string.Join(" ", Directory.GetFiles(D, "*.shader").Select(f => AssetDatabase.LoadAssetAtPath<Shader>(f.Replace('\\', '/'))).Where(s => ShaderUtil.ShaderHasError(s)).SelectMany(s => ShaderUtil.GetShaderMessages(s).Take(3).Select(m => s.name + ": " + m.message + " line " + m.line)));
    }
    static Transform Fresh(Transform parent, string name) { var old = parent.Find(name); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var g = new GameObject(name).transform; g.SetParent(parent, false); return g; }
    static MeshRenderer Put(Transform parent, Mesh m, Material mat, string name = null) {
        var g = new GameObject(name ?? m.name); g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
        r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r;
    }
    static Mesh Own(string name) { Directory.CreateDirectory(D + "Meshes"); var p = D + "Meshes/" + name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = name; EditorUtility.SetDirty(m); return m; }
    // a model's mesh as an asset of its own, simpler versions included; made anew each time: written over an old one it is no longer drawn
    static Mesh Copy(Mesh m) { Directory.CreateDirectory(L + "Far"); var p = L + "Far/" + m.name + ".asset"; AssetDatabase.DeleteAsset(p); var c = UnityEngine.Object.Instantiate(m); c.name = m.name; AssetDatabase.CreateAsset(c, p); return c; }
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
    static void Swap3(GameObject on, Vector3 at, float near, float lowFrom, Renderer[] full, Renderer[] far, Renderer[] low, float gone = 1150) {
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
    static GameObject World() { var world = AlpSlope.Root(AlpSlope.Now); if (!world) world = new GameObject(AlpSlope.Now.Name, typeof(BS.BSBakedLighting)); if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); return world; }
    static Material Sky(string name, string tex, int part, int z, int dst, int queue) { var m = AlpBuild.Mat(DM, name, "Alpspace/MoonSky", tex == null ? new (string, string)[0] : new[] { ("_MainTex", tex) }); m.SetFloat("_Part", part); m.SetFloat("_Z", z); m.SetFloat("_Dst", dst); m.renderQueue = queue; return m; }
    static Vector3 Dir(float az, float el) { az *= Mathf.Deg2Rad; el *= Mathf.Deg2Rad; return new Vector3(Mathf.Sin(az) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Cos(az) * Mathf.Cos(el)); }
    // space: a ball with the far stars, 1500 near ones, the planet on a curved piece of sky 100 by 50 degrees
    static void Space(Transform w) {
        var b = new Bounds(new Vector3(750, -950, 1800), new Vector3(3600, 4200, 5800)); var back = Fresh(w, "Backdrop"); var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
        for (int j = 0; j <= 16; j++) for (int i = 0; i <= 32; i++) v.Add(Dir(i * 360f / 32, j * 180f / 16 - 90)); for (int j = 0; j < 16; j++) for (int i = 0; i < 32; i++) { int k = j * 33 + i; t.AddRange(new[] { k, k + 33, k + 34, k, k + 34, k + 1 }); }
        var m = Own("Dome"); m.SetVertices(v); m.SetTriangles(t, 0); m.bounds = b; Put(back, m, Sky("Space", D + "Heaven.png", 0, 1, 0, 2400));
        var rnd = new System.Random(11); float R() => (float)rnd.NextDouble(); var at = Enumerable.Range(0, 1500).Select(_ => Dir(R() * 360, Mathf.Asin(R() * 1.35f - .35f) * Mathf.Rad2Deg)).ToArray(); var big = at.Select(_ => Mathf.Pow(R(), 7)).ToArray(); var hue = at.Select(_ => R()).ToArray();
        m = Dots("Dust", at, i => new Vector2(.0010f + .0026f * big[i], 0), i => Color.Lerp(Color.Lerp(new Color(.62f, .74f, 1), Color.white, Mathf.Min(1, hue[i] * 1.6f)), new Color(1, .74f, .52f), Mathf.Max(0, hue[i] * 5 - 4)) * (.09f + .91f * Mathf.Pow(big[i], .6f)), b); /* AlpBend leaves meshes of these names alone: they go round the eye */ Put(back, m, Sky("Stars", null, 1, 0, 1, 2401), "Stars");
        v.Clear(); t.Clear(); var q = Quaternion.LookRotation(new Vector3(.6556f, .3746f, .6556f)); int nx = 28, ny = 14;
        for (int j = 0; j <= ny; j++) for (int i = 0; i <= nx; i++) { float x = (i / (float)nx - .5f) * 100, y = (j / (float)ny - .5f) * 50, a = Mathf.Sqrt(x * x + y * y) * Mathf.Deg2Rad; var s = a < 1e-5f ? Vector2.zero : new Vector2(x, y).normalized * Mathf.Sin(a); v.Add(q * new Vector3(s.x, s.y, Mathf.Cos(a))); uv.Add(new Vector2(i / (float)nx, j / (float)ny)); }
        for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { int k = j * (nx + 1) + i; t.AddRange(new[] { k, k + nx + 1, k + nx + 2, k, k + nx + 2, k + 1 }); }
        m = Own("Embers"); m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.bounds = b; Put(back, m, Sky("Planet", D + "Planet.png", 2, 0, 10, 2402), "Planet");
    }
    public static string Place() {
        AlpSlope.Use("moon_drop"); var s = AlpStage.Shop(); var world = World(); var w = world.transform; w.position = At; foreach (var t in w.Cast<Transform>().ToArray()) UnityEngine.Object.DestroyImmediate(t.gameObject); AlpBuild.Air();
        var det = V + "Detail.png"; var rock = AlpBuild.Mat(DM, "Rock", "Alpspace/MoonRock", ("_MainTex", V + "Crag.png"), ("_Shape", V + "CragN.png")); var prop = AlpBuild.Mat(DM, "Props", "Alpspace/MoonProp", ("_MainTex", D + "Trim.png")); var stone = AlpBuild.Mat(DM, "Stone", "Alpspace/MoonStone", ("_MainTex", D + "Stone.png"), ("_Detail", det));
        var calm = AlpBuild.Mat(DM, "PropsCalm", "Alpspace/MoonProp", ("_MainTex", D + "Trim.png")); calm.SetFloat("_Calm", .7f); /* the rocket one rides through: see the shader */ var crystal = AlpBuild.Mat(DM, "Crystal", "Alpspace/MoonCrystal", ("_Detail", det)); var glow = AlpBuild.Mat(DM, "Glow", "Alpspace/MoonGlow", ("_MainTex", D + "Puff.png"));
        long tris = 0; Material Of(string kind, string n) => kind == "Rocks" ? rock : kind == "Props" ? (n == "Props_07" || n == "Props_08" || n == "Props_09" ? calm : prop) : kind == "Basalt" ? stone : kind == "Crystal" ? crystal : kind == "Glow" ? glow : AlpBuild.Mat(DM, n, "Alpspace/MoonGround", ("_MainTex", D + n + ".png"), ("_Detail", det));
        foreach (var kind in Kinds) { var root = Fresh(w, kind);
            foreach (var m in All(kind)) { GameObject g; if (kind == "Solid") { g = new GameObject(m.name); g.transform.SetParent(root, false); } else { tris += m.GetIndexCount(0) / 3; var r = Put(root, m, Of(kind, m.name)); g = r.gameObject; if (kind == "Props" || kind == "Basalt") r.forceMeshLod = 0; /* Unity's own thinner versions make big triangles out of slim bars and drop signs: near the rider everything is whole, thinner twins only far off, see Far */ if (kind != "Glow") GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic); }
                if (kind == "Terrain" || kind == "Solid") { g.layer = 14; g.AddComponent<MeshCollider>().sharedMesh = m; } } }
        Physics.SyncTransforms(); var fr = Fresh(w, "Far"); Far(w, fr, rock, stone, prop); Land(w); Space(w);
        var rails = Fresh(w, "Rails"); foreach (var r in Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["rails"]) { var p = r["points"].Select(q => new Vector3((float)q[0], (float)q[1], (float)q[2])).ToArray(); var h = Fresh(rails, (string)r["id"]);
            for (int i = 0; i + 1 < p.Length; i++) { var g = new GameObject("s" + i) { layer = 7 }; g.transform.SetParent(h, false); g.transform.localPosition = (p[i] + p[i + 1]) / 2; g.transform.localRotation = Quaternion.LookRotation(p[i + 1] - p[i]); var x = g.AddComponent<BoxCollider>(); x.isTrigger = true; x.size = new Vector3(.3f, .25f, (p[i + 1] - p[i]).magnitude + .1f); } }
        Mark(w); PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, AlpStage.ShopPath); return "placed, triangles " + tris;
    }
    // the land out to the horizon, in pieces a view can leave out; made in the bent world, so nothing bends it again (AlpBend leaves what is called Far alone when Place has just run)
    public static string Ground() { AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); Open(); var world = World(); Land(world.transform); PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "far land laid again, pieces " + world.transform.Find("Land").childCount; }
    static void Land(Transform w) {
        if (!File.Exists(D + "FarLand.bytes")) return; var mat = AlpBuild.Mat(DM, "FarLand", "Alpspace/MoonFar", ("_MainTex", D + "FarLand.png"), ("_Detail", V + "Detail.png")); var root = Fresh(w, "Land"); using var f = new BinaryReader(File.OpenRead(D + "FarLand.bytes"));
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); // one piece: its box reaches round the whole run (AlpFar), so all of it is always drawn
        while (f.BaseStream.Position < f.BaseStream.Length) { int nv = f.ReadInt32(), nt = f.ReadInt32(), at = v.Count; for (int i = 0; i < nv; i++) { v.Add(new Vector3(f.ReadSingle(), f.ReadSingle(), f.ReadSingle())); uv.Add(new Vector2(f.ReadSingle(), f.ReadSingle())); } for (int i = 0; i < nt; i++) t.Add(at + f.ReadInt32()); }
        var m = Own("FarLand_0"); m.indexFormat = v.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16; m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateBounds(); /* AlpFar.Fix() widens it afterwards: the shader pulls the horizon in, the eye's far plane must not leave it out */ Put(root, m, mat);
    }
    // far and low versions of every section
    static void Far(Transform w, Transform fr, Material rock, Material stone, Material prop) {
        var far = All("Far").Concat(All("RocksFar")).ToDictionary(m => m.name); Renderer Old(string kind, string n) { var t = w.Find(kind + "/" + kind + "_" + n); return t ? t.GetComponent<Renderer>() : null; } Renderer[] Few(params Renderer[] q) => q.Where(r => r).ToArray(); var thin = Fresh(fr, "Thin");
        Renderer Twin(Renderer r) { var m = r.GetComponent<MeshFilter>().sharedMesh; return m.lodCount < 2 ? null : Put(thin, m, r.sharedMaterial, "Low" + r.name); } // the same mesh as thin as Unity likes it; Dress gives it the light of the whole one
        void Whole(Renderer b, Vector3 at, float near, float gone) { var t = Twin(b); if (t) Swap(b.gameObject, at, near, Few(b), Few(t), gone); else Swap(b.gameObject, at, gone, Few(b), null); }
        for (int i = 0; i < N; i++) { var id = i.ToString("00"); var ground = Old("Terrain", id); if (!ground) continue; var low = new Dictionary<string, Renderer>(); Transform g = null; if (far.Count > 0) { g = Fresh(fr, "Section_" + id);
            foreach (var n in new[] { "FarTerrain_", "FarRocks_", "FarStuff_", "FarBasalt_", "LowTerrain_" }) if (far.TryGetValue(n + id, out var m)) low[n] = Put(g, n == "FarStuff_" || n == "FarRocks_" || n == "FarBasalt_" || n == "LowTerrain_" ? Lit(m) : m, n.EndsWith("Terrain_") ? ground.sharedMaterial : n == "FarRocks_" ? rock : n == "FarBasalt_" ? stone : prop); }
            var c = ground.GetComponent<MeshFilter>().sharedMesh.bounds.center; if (ground.GetComponent<MeshCollider>().Raycast(new Ray(w.position + new Vector3(c.x, 900, c.z), Vector3.down), out var hit, 5000)) c.y = hit.point.y - w.position.y; var here = c; if (Way != null) c = Way.Back(c); // AlpBend turns the single pieces' points with the rest, not those of the sections
            Renderer Low(string n) => low.TryGetValue(n, out var r) ? r : null; if (Low("LowTerrain_")) { Swap3(g.gameObject, here, 210, 460, Few(ground, Old("Rocks", id)), Few(Low("FarTerrain_"), Low("FarRocks_")), Few(Low("LowTerrain_"))); var a = Old("Props", id); if (a && Low("FarStuff_")) Swap(a.gameObject, c, 170, Few(a), Few(Low("FarStuff_")), id == "47" || id == "48" || id == "46" ? 0 : 900); a = Old("Basalt", id); if (a) Swap(a.gameObject, c, 200, Few(a), Few(Low("FarBasalt_"))); }
            if (low.Count > 0) { var b = Old("Props", id); if (b && Low("FarStuff_") == null) Whole(b, c, i >= 46 ? 420 : i >= 18 && i <= 25 ? 125 : 175, i >= 46 || i >= 7 && i <= 9 ? 1700 : i >= 18 && i <= 25 ? 1250 : 1050); b = Old("Basalt", id); if (b && Low("FarBasalt_") == null) Whole(b, c, 175, 1050); } var e = Old("Glow", id); if (e) Swap(e.gameObject, c, 640, Few(e), null); e = Old("Crystal", id); if (e) Swap(e.gameObject, c, 520, Few(e), null);
        }
    }
    // after ActAll.Place: how far the things one sets off are drawn. Lift, sunflowers and the rest weigh 1,400 to 12,900 triangles each and are specks beyond this; the rocket is a landmark
    public static string Acts() {
        Open(); var world = World(); var w = world.transform; var o = ""; foreach (var (b, near) in new[] { ("", 900f), ("B", 600f), ("C", 500f), ("D", 650f), ("E", 500f) }) { var t = w.Find("Act" + b + "/Trigger"); if (!t) { o += " no act " + b; continue; } var r = t.GetComponent<MeshRenderer>(); 
            // never thin these meshes: in them every flower and every part stands on one spot until the shader spreads them, Unity melts them together
            r.forceMeshLod = -1; Swap(t.gameObject, Vector3.up * 2, near, new Renderer[] { r }, null); o += $" {b}:{near}"; }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "act distances" + o;
    }
    // --- light, a draft: one white sun with sharp shadows, the planet's lilac shine from the other side, black sky, lamps
    static BakeryLightmapGroup Group(string name, int size, BakeryLightmapGroup.ftLMGroupMode mode) {
        var p = L + "Groups/" + name + ".asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(p); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, p); }
        g.resolution = size; g.mode = mode; g.bitmask = 1; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g); return g;
    }
    static void Catch(MeshRenderer r, BakeryLightmapGroup g) {
        GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps;
        var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 1; so.ApplyModifiedPropertiesWithoutUndo(); var s = r.GetComponent<BakeryLightmapGroupSelector>(); if (!s) s = r.gameObject.AddComponent<BakeryLightmapGroupSelector>(); s.lmgroupAsset = g;
    }
    public static string Light() {
        AlpSlope.Use("moon_drop"); AlpStage.Shop(); Directory.CreateDirectory(L + "Groups"); AssetDatabase.Refresh(); var world = World(); var w = world.transform; int n = 0;
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Basalt" }) foreach (Transform t in w.Find(kind)) { var id = t.name.Substring(t.name.Length - 2); n++;
            Catch(t.GetComponent<MeshRenderer>(), kind == "Terrain" ? Group("Ground_" + id, int.Parse(id) < 16 || int.Parse(id) > 45 ? 1024 : 512, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Basalt" ? Group("Basalt_" + id, 512, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Props" && t.GetComponent<MeshFilter>().sharedMesh.vertexCount > 9000 ? Group("Signs_" + id, 1024, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : Group("Stands_" + id, 512, BakeryLightmapGroup.ftLMGroupMode.PackAtlas)); }
        var old = GameObject.Find("Light"); if (old) UnityEngine.Object.DestroyImmediate(old); var root = new GameObject("Light").transform;
        var sun = new GameObject("Sun").AddComponent<BakeryDirectLight>(); sun.transform.SetParent(root); sun.transform.rotation = Quaternion.LookRotation(new Vector3(.5505f, -.4204f, -.7206f)); sun.color = new Color(1, .946f, .875f).gamma; sun.intensity = 1.12f; sun.indirectIntensity = 1; sun.shadowSpread = .008f; sun.samples = 6;
        var shine = new GameObject("Planet").AddComponent<BakeryDirectLight>(); shine.transform.SetParent(root); shine.transform.rotation = Quaternion.LookRotation(new Vector3(-.6556f, -.3746f, -.6556f)); shine.color = new Color(.64f, .50f, 1f).gamma; shine.intensity = .30f; shine.indirectIntensity = 1; shine.shadowSpread = .30f; shine.samples = 10;
        var sky = new GameObject("Sky").AddComponent<BakerySkyLight>(); sky.transform.SetParent(root); sky.color = new Color(.42f, .46f, .78f).gamma; sky.intensity = .13f; sky.samples = 12; sky.hemispherical = false;
        foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText(D + "lamps.json"))) { var o = new GameObject("Lamp").AddComponent<BakeryPointLight>(); o.transform.SetParent(root); o.transform.position = w.position + Turned(new Vector3((float)q[0], (float)q[1], (float)q[2])); o.color = ((int)q[5] == 2 ? new Color(1, .86f, .71f) : new Color(.36f, .80f, 1f)).gamma; o.intensity = (float)q[3] * ((int)q[5] == 2 ? 1.6f : .85f); o.cutoff = (float)q[4]; o.shadowSpread = 1.2f; o.realisticFalloff = false; o.samples = 8; o.indirectIntensity = 1; }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); BakerySettingsGuard.Final = false; return "draft ready to bake, renderers " + n + ", lamps " + (root.childCount - 3);
    }
    // a file of lines "name x y z yaw pitch": course metres, y given, one picture each
    public static string Shots(string list, string outDir, int w, int h, float fov) {
        Open(); Directory.CreateDirectory(outDir); var rows = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).Select(l => l.Split(' ')).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w, h, TextureFormat.RGB24, false); cam.targetTexture = rt;
        foreach (var q in rows) { float F(int i) => float.Parse(q[i], C); var p = new Vector3(F(1), F(2), F(3)); go.transform.SetPositionAndRotation(At + Turned(p), Quaternion.Euler(F(5), F(4) + Heading(p), 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); File.WriteAllBytes(outDir + "/" + q[0] + ".jpg", tex.EncodeToJPG(90)); }
        RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return rows.Length + " pictures";
    }
    // which simpler version Unity takes: one more for every time the piece looks half as big, the first below 2^(Half - 1) pixels (Bend.cs). Rounded towards the fuller one; an eye picture of 1832 pixels
    static int Level(Mesh m, Bounds b, Vector3 eye, float tan) { float far = Mathf.Max(Vector3.Distance(eye, b.center), .1f), px = 1832 * b.size.magnitude / (2 * far * tan); return Mathf.Clamp(Mathf.FloorToInt(m.lodSelectionCurve.lodBias - Mathf.Log(px, 2)), 0, m.lodCount - 1); }
    // what a Quest 2 sized view would be sent: down the line and down every way, and looking round
    public static string Cost() {
        Open(); var all = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled).Select(r => (r, b: r.bounds, t: (int)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3)).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToDictionary(x => x.r);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!lod.TryGetValue(a.r, out var x)) return true; float h = x.size / (2 * Vector3.Distance(p, x.at) * tan); return h >= x.lo && h < x.hi; }).ToArray(); for (int i = 0; i < on.Length; i++) { var m = on[i].r.GetComponent<MeshFilter>().sharedMesh; if (m.lodCount > 1 && on[i].r.forceMeshLod != 0) on[i].t = (int)m.GetLod(0, Level(m, on[i].b, p, tan)).indexCount / 3; } rows.Add((on.Sum(a => a.t), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.transform.parent.name.StartsWith("Section") ? "Far" : a.r.transform.parent.name).OrderByDescending(g => g.Sum(a => a.t)).Select(g => $"{g.Key} {g.Sum(a => a.t) / 1000f:0.0}k in {g.Count()}")))); }
        var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(p => Turned(new Vector3((float)p[0], (float)p[1], (float)p[2]))).ToArray();
        for (int i = 0; i + 6 < line.Length; i += 8) { var p = At + line[i] + Vector3.up * 1.6f; See(p, Quaternion.LookRotation(line[i + 6] - line[i]), $"z {line[i].z:0} ahead"); if (i % 24 == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"z {line[i].z:0} yaw {y}"); }
        foreach (var q in File.ReadAllLines("output/long_moon/shots.txt").Where(l => l.Trim().Length > 0).Select(l => l.Split(' '))) { var p = new Vector3(float.Parse(q[1], C), float.Parse(q[2], C), float.Parse(q[3], C)); See(At + Turned(p), Quaternion.Euler(float.Parse(q[5], C), float.Parse(q[4], C) + Heading(p), 0), q[0]); }
        UnityEngine.Object.DestroyImmediate(go); return $"{rows.Count} views, triangles sent: median {rows.Select(r => r.t).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.t)}, over 120k {rows.Count(r => r.t > 120000)}; draws median {rows.Select(r => r.d).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(8).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // replays the test rides of tools/moon_rides.py over what really stands in the scene (no Play mode): is there snow under the board, does anything visible go through the rider, how wide is the way overhead
    public static string Ride(string outDir) {
        Open(); Directory.CreateDirectory(outDir); var made = new List<Collider>(); var text = ""; var hitsAll = new Dictionary<string, int>();
        try {
            foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)) { var k = r.transform.parent ? r.transform.parent.name : ""; if (k != "Basalt" && k != "Props" && k != "Rocks") continue; var c = r.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = r.GetComponent<MeshFilter>().sharedMesh; made.Add(c); }
            Physics.SyncTransforms(); var seen = new HashSet<Collider>(made);
            foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText("output/moon/rides/rides.json"))) {
                var rows = File.ReadAllLines("output/moon/rides/" + q["name"] + ".csv").Select(l => l.Split(',').Select(v => float.Parse(v, C)).ToArray()).ToArray(); int none = 0, off = 0, on = 0; float worst = 0; var hits = new List<string>();
                for (int i = 0; i + 1 < rows.Length; i++) { Vector3 a = At + Turned(new Vector3(rows[i][1], rows[i][2], rows[i][3])), b = At + Turned(new Vector3(rows[i + 1][1], rows[i + 1][2], rows[i + 1][3]));
                    if ((int)rows[i][5] == 0) { on++; if (!Physics.Raycast(a + Vector3.up * 1.2f, Vector3.down, out var g, 8, 1 << 14)) none++; else { float d = Mathf.Abs(g.point.y - a.y); worst = Mathf.Max(worst, d); if (d > .35f) off++; } }
                    var m = b - a; if (m.magnitude > .05f && m.magnitude < 12) foreach (var h in Physics.SphereCastAll(a + Vector3.up * 1.25f, .3f, m.normalized, m.magnitude)) if (seen.Contains(h.collider) && h.distance > 0) { hits.Add($"{h.collider.transform.parent.name}_{h.collider.name} z{h.point.z - At.z:0}"); } }
                foreach (var h in hits.Distinct()) hitsAll[h] = hitsAll.TryGetValue(h, out var n) ? n + 1 : 1;
                text += $"{q["name"]} end {q["end"]} time {q["time"]} top {q["top"]} walls {q["walls"]} stops {q["stops"]} crack {q["crack"]} longest air {q["air"]} s | on snow {on}, no ground {none}, more than .35 off {off}, worst {worst:0.00} | touches {hits.Distinct().Count()}\n"; }
        } finally { foreach (var c in made) UnityEngine.Object.DestroyImmediate(c); }
        File.WriteAllText(outDir + "/rides.txt", text + string.Join("\n", hitsAll.OrderByDescending(h => h.Value).Select(h => h.Key + " in " + h.Value))); return text + "touched: " + string.Join(", ", hitsAll.OrderByDescending(h => h.Value).Take(25).Select(h => h.Key + " x" + h.Value));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/moon/bundle, nothing the page loads
    public static string Pack() {
        var o = "output/moon/bundle"; Directory.CreateDirectory(o); var b = new AssetBundleBuild { assetBundleName = "moon_drop_weight", assetNames = new[] { AlpSlope.Every.First(q => q.Id == "moon_drop").Prefab } };
        var m = BuildPipeline.BuildAssetBundles(o, new[] { b }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget); return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/moon_drop_weight").Length / 1048576f).ToString("0.0", C) + " MB packed" : "failed, see the log";
    }
    // what the bundle has to carry, as the platform it is set to stores it
    public static string Weight() {
        var size = typeof(Editor).Assembly.GetType("UnityEditor.TextureUtil").GetMethod("GetStorageMemorySizeLong", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic, null, new[] { typeof(Texture) }, null); var s = EditorUserBuildSettings.activeBuildTarget + "\n"; double all = 0, mesh = 0;
        foreach (var d in AssetDatabase.GetDependencies(AlpSlope.Every.First(q => q.Id == "moon_drop").Prefab, true).OrderBy(q => q)) foreach (var o in AssetDatabase.LoadAllAssetsAtPath(d)) { if (o is Texture t) { double m = (long)size.Invoke(null, new object[] { t }) / 1048576.0; all += m; if (m > .6) s += $"{Path.GetFileName(d)} {t.width}x{t.height} {(t is Texture2D q ? q.format.ToString() : "")} {m:0.0} MB\n"; } if (o is Mesh k) { double m = k.vertexCount * (double)Enumerable.Range(0, k.vertexBufferCount).Sum(b => k.GetVertexBufferStride(b)); for (int i = 0; i < k.subMeshCount; i++) m += k.GetIndexCount(i) * (k.indexFormat == IndexFormat.UInt16 ? 2 : 4); mesh += m / 1048576.0; } }
        return s + $"pictures {all:0.0} MB, meshes {mesh:0.0} MB, before packing";
    }
}
