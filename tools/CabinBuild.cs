using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Unity.VisualScripting;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// The cable car: where players wait while the hut or a slope loads. It ships in the base world, which everyone downloads first, so it is kept
// tiny: meshes packed to 12-24 bytes a corner, one picture, one 512 px light picture, sounds and letters the ride has already.
// Steps: tools/cabin_tex.py, tools/cabin_build.py, RideBuild.CabinPack, CabinBake, tools/cabin_light.py, CabinPlace.
public static partial class RideBuild {
    public static readonly Vector3 Cabin = new Vector3(0, 2500, 0); // further from everything than anyone sees
    const string C = "Assets/Alpspace/Cabin/", BakeScene = C + "Bake.unity"; const float Unit = 2.7f;

    // ---- meshes: Blender's model, packed ----
    static void Half(BinaryWriter w, params float[] v) { foreach (var f in v) w.Write(Mathf.FloatToHalf(f)); }
    static void S16(BinaryWriter w, params float[] v) { foreach (var f in v) w.Write((short)Mathf.RoundToInt(Mathf.Clamp(f, -1, 1) * 32767)); }
    static void U16(BinaryWriter w, params float[] v) { foreach (var f in v) w.Write((ushort)Mathf.RoundToInt(Mathf.Clamp01(f) * 65535)); }
    static void S8(BinaryWriter w, params float[] v) { foreach (var f in v) w.Write((sbyte)Mathf.RoundToInt(Mathf.Clamp(f, -1, 1) * 127)); }
    static void U8(BinaryWriter w, params float[] v) { foreach (var f in v) w.Write((byte)Mathf.RoundToInt(Mathf.Clamp01(f) * 255)); }
    // whole steps finer than anyone sees, but far coarser than 16 bits: that is what lets the bundle's compression bite
    static float Step(float v, float steps) => Mathf.Round(v * steps) / steps;
    static VertexAttributeDescriptor A(VertexAttribute a, VertexAttributeFormat f, int n) => new VertexAttributeDescriptor(a, f, n);
    static string Pack(Mesh src, Bounds bounds, Action<BinaryWriter, int> corner, params VertexAttributeDescriptor[] layout) {
        // equal corners become one
        var seen = new Dictionary<string, int>(); var data = new MemoryStream(); var ids = new int[src.vertexCount]; int size = 0;
        for (int i = 0; i < src.vertexCount; i++) { var one = new MemoryStream(); corner(new BinaryWriter(one), i); var b = one.ToArray(); size = b.Length; var key = Convert.ToBase64String(b); if (!seen.TryGetValue(key, out ids[i])) { ids[i] = seen[key] = seen.Count; data.Write(b, 0, b.Length); } }
        var raw = src.triangles; var tri = Enumerable.Range(0, raw.Length / 3).Select(t => new[] { ids[raw[t * 3]], ids[raw[t * 3 + 1]], ids[raw[t * 3 + 2]] }).Where(t => t[0] != t[1] && t[1] != t[2] && t[0] != t[2]).SelectMany(t => t).Select(t => (ushort)t).ToArray(); if (seen.Count > 65535) throw new Exception("too many corners");
        var path = C + src.name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool fresh = !m; if (fresh) m = new Mesh(); m.Clear(); m.name = src.name;
        // every kind of data in a block of its own (four at most): equal neighbours then lie side by side, which is what the bundle's compression looks for
        for (int k = 0; k < layout.Length; k++) layout[k].stream = Mathf.Min(k, 3); m.SetVertexBufferParams(seen.Count, layout); var all = data.ToArray(); int from = 0;
        for (int k = 0; k < m.vertexBufferCount; k++) { int wide = m.GetVertexBufferStride(k); var part = new byte[wide * seen.Count]; for (int i = 0; i < seen.Count; i++) Buffer.BlockCopy(all, i * size + from, part, i * wide, wide); m.SetVertexBufferData(part, 0, 0, part.Length, k); from += wide; }
        if (from != size) throw new Exception(src.name + " stride " + from + " not " + size);
        m.SetIndexBufferParams(tri.Length, IndexFormat.UInt16); m.SetIndexBufferData(tri, 0, 0, tri.Length); m.subMeshCount = 1;
        m.SetSubMesh(0, new SubMeshDescriptor(0, tri.Length), MeshUpdateFlags.DontRecalculateBounds); m.bounds = bounds; /* never m.OptimizeIndexBuffers(): it crashes Unity 6000.3.21 on packed meshes, and the import has put the triangles in order already */ if (fresh) AssetDatabase.CreateAsset(m, path);
        var so = new SerializedObject(m); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(m); return $"{src.name} {tri.Length / 3} triangles, {seen.Count} corners, {(data.Length + tri.Length * 2) / 1024} KB\n";
    }
    static Mesh Raw(string n) => AssetDatabase.LoadAllAssetsAtPath(C + "Cabin.fbx").OfType<Mesh>().First(m => m.name == n);
    static Material Trim(bool bake) {
        var m = AlpBuild.Mat(C, bake ? "CabinBake" : "Cabin", "Alpspace/Cabin", ("_MainTex", C + "Cabin.png")); var u = Raw("Cabin_Room").uv; float lo = u.Min(q => q.x), hi = u.Max(q => q.x);
        if (!bake) { m.SetFloat("_Size", Unit); m.SetVector("_Wrap", new Vector4(lo, hi - lo, 0, 0)); var l = AssetDatabase.LoadAssetAtPath<Texture2D>(C + "CabinLight.png"); if (l) m.SetTexture("_Light", l); } return m;
    }
    public static string CabinPack() {
        // the raw mesh lies half a turn round from the world (the importer puts that on the object): every x and z changes sign
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AlpBuild.Model(C + "Cabin.fbx", true); const VertexAttributeFormat h = VertexAttributeFormat.Float16; const VertexAttribute P = VertexAttribute.Position, T0 = VertexAttribute.TexCoord0, T1 = VertexAttribute.TexCoord1;
        var s = Raw("Cabin_Room"); var v = s.vertices; var n = s.normals; var c = s.colors; var u = s.uv; var l = s.uv2; float lo = u.Min(q => q.x), hi = u.Max(q => q.x); var one = new Bounds(new Vector3(0, 1.3f, 0) / Unit, new Vector3(3.6f, 2.7f, 5.1f) / Unit); var log = "";
        log += Pack(s, one, (w, i) => { S16(w, Step(-v[i].x / Unit, 5400), Step(v[i].y / Unit, 5400), Step(-v[i].z / Unit, 5400), 1); S8(w, -n[i].x, n[i].y, -n[i].z, 0); U8(w, c[i].r, c[i].g, c[i].b, c[i].a); U16(w, Step((u[i].x - lo) / (hi - lo), (hi - lo) * 2048), Step(u[i].y, 4096)); U16(w, Step(l[i].x, 2048), Step(l[i].y, 2048)); },
            A(P, VertexAttributeFormat.SNorm16, 4), A(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), A(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), A(T0, VertexAttributeFormat.UNorm16, 2), A(T1, VertexAttributeFormat.UNorm16, 2));
        var f = Raw("Cabin_Frost"); var fv = f.vertices; var fu = f.uv; log += Pack(f, f.bounds, (w, i) => { Half(w, -fv[i].x, fv[i].y, -fv[i].z, 1); Half(w, fu[i].x, fu[i].y); }, A(P, h, 4), A(T0, h, 2));
        var o = Raw("Cabin_Outside"); var ov = o.vertices; var ou = o.uv; var oc = o.colors; log += Pack(o, new Bounds(new Vector3(-3, -27, 0), new Vector3(20, 68, 240)), (w, i) => { Half(w, -ov[i].x, ov[i].y, -ov[i].z, 1); U8(w, oc[i].r, oc[i].g, oc[i].b, 1); Half(w, ou[i].x, ou[i].y); }, A(P, h, 4), A(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), A(T0, h, 2));
        var d = Raw("Cabin_Fog"); var dv = d.vertices; var du = d.uv; log += Pack(d, d.bounds, (w, i) => { Half(w, -dv[i].x, dv[i].y, -dv[i].z, 1); Half(w, du[i].x, du[i].y); }, A(P, h, 4), A(T0, h, 2));
        var k = Raw("Cabin_Snow"); var kv = k.vertices; var ku = k.uv; var kl = k.uv2; log += Pack(k, new Bounds(new Vector3(0, 1, 0), new Vector3(44, 20, 40)), (w, i) => { Half(w, -kv[i].x - (Mathf.Abs(kl[i].y) > 5 ? 0 : ku[i].x - .5f), kv[i].y - (Mathf.Abs(kl[i].y) > 5 ? 0 : ku[i].y - .5f), -kv[i].z, 1); U8(w, ku[i].x, ku[i].y, 0, 0); Half(w, kl[i].x, kl[i].y); }, A(P, h, 4), A(T0, VertexAttributeFormat.UNorm8, 4), A(T1, h, 2));
        Trim(false); AssetDatabase.SaveAssets(); return log;
    }
    static void Shrink(string path, int size, bool srgb, bool alpha, bool mips, TextureImporterFormat quest, TextureImporterFormat pc) {
        var t = (TextureImporter)AssetImporter.GetAtPath(path); t.sRGBTexture = srgb; t.alphaSource = alpha ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; t.alphaIsTransparency = false; t.wrapModeU = TextureWrapMode.Repeat; t.wrapModeV = TextureWrapMode.Clamp;
        t.mipmapEnabled = mips; t.anisoLevel = mips ? 4 : 1; t.npotScale = TextureImporterNPOTScale.None; t.isReadable = false; t.maxTextureSize = size;
        foreach (var (p, f) in new[] { ("Android", quest), ("Standalone", pc) }) { var a = t.GetPlatformTextureSettings(p); a.overridden = true; a.maxTextureSize = size; a.format = f; a.compressionQuality = p == "Android" ? 100 : 60; a.crunchedCompression = p != "Android"; t.SetPlatformTextureSettings(a); } t.SaveAndReimport();
    }
    public static string CabinTextures(int size, int block) {
        Shrink(C + "Cabin.png", size, true, true, true, block == 8 ? TextureImporterFormat.ASTC_8x8 : block == 10 ? TextureImporterFormat.ASTC_10x10 : TextureImporterFormat.ASTC_6x6, TextureImporterFormat.DXT5Crunched);
        if (File.Exists(C + "CabinLight.png")) Shrink(C + "CabinLight.png", 512, false, false, false, TextureImporterFormat.ASTC_8x8, TextureImporterFormat.DXT1Crunched); Shrink(C + "Noise.png", 256, false, false, true, TextureImporterFormat.ASTC_8x8, TextureImporterFormat.DXT1Crunched); { var t = (TextureImporter)AssetImporter.GetAtPath(C + "Noise.png"); t.wrapMode = TextureWrapMode.Repeat; t.anisoLevel = 1; t.SaveAndReimport(); } Trim(false); AssetDatabase.SaveAssets(); return "pictures " + size + " block " + block;
    }

    // ---- light: baked in a scene of its own, then turned into a picture by tools/cabin_light.py ----
    public static string CabinBake(float lamps, float walls, float sky) {
        foreach (var w in Resources.FindObjectsOfTypeAll<ftRenderLightmap>()) w.Close(); // an open window puts its own settings into every new scene, and with those the old OptiX versions fail one by one
        var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); EditorSceneManager.SaveScene(s, BakeScene); Directory.CreateDirectory(C + "Light"); var mat = Trim(true);
        var gp = C + "Light/Cabin.asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(gp); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, gp); }
        g.resolution = 512; g.mode = BakeryLightmapGroup.ftLMGroupMode.OriginalUV; g.bitmask = 1; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g);
        foreach (var n in new[] { "Cabin_Room", "Cabin_Rest" }) { // the rest is what no one sees: it only shades
            var o = new GameObject(n); o.transform.eulerAngles = new Vector3(0, 180, 0); o.AddComponent<MeshFilter>().sharedMesh = Raw(n); var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; GameObjectUtility.SetStaticEditorFlags(o, StaticEditorFlags.ContributeGI); r.receiveGI = ReceiveGI.Lightmaps;
            if (n == "Cabin_Room") o.AddComponent<BakeryLightmapGroupSelector>().lmgroupAsset = g; else { var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); }
        }
        var warm = new Color(1, .60f, .30f).gamma;
        void Lamp(Vector3 at, float power, float far, Color c, float soft) { var p = new GameObject("Lamp").AddComponent<BakeryPointLight>(); p.transform.position = at; p.color = c; p.intensity = power; p.cutoff = far; p.shadowSpread = soft; p.samples = 16; p.indirectIntensity = 1; p.realisticFalloff = false; }
        foreach (var z in new[] { -.75f, .75f }) Lamp(new Vector3(0, 2.36f, z), lamps, 4.5f, warm, .10f);
        foreach (var x in new[] { -1f, 1f }) { foreach (var z in new[] { -.567f, .567f }) Lamp(new Vector3(x * 1.27f, 1.90f, z), walls, 2.4f, warm, .05f); Lamp(new Vector3(x * 1.16f, .20f, .12f), walls * .7f, 1.1f, new Color(1, .30f, .08f).gamma, .15f); }
        var day = new GameObject("Sky").AddComponent<BakerySkyLight>(); day.color = new Color(.66f, .78f, 1f).gamma; day.intensity = sky; day.samples = 24; day.hemispherical = false;
        var go = new GameObject("!ftraceLightmaps") { hideFlags = HideFlags.HideInHierarchy }; EditorSceneManager.MoveGameObjectToScene(go, s); var f = go.AddComponent<ftLightmapsStorage>(); BakerySettingsGuard.Final = false; BakerySettingsGuard.Fill(f); f.renderSettingsOutPath = "Alpspace/Cabin/Light"; f.renderSettingsBounces = 3; f.renderSettingsGISamples = 24; EditorUtility.SetDirty(f);
        AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, BakeScene); return "ready to bake";
    }
    public static string CabinRender() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != BakeScene) return "wrong scene " + s.path; if (ftRenderLightmap.bakeInProgress) return "already running";
        ftLightmapsStorage[] All() => Resources.FindObjectsOfTypeAll<ftLightmapsStorage>().Where(q => q.gameObject.scene == s).ToArray();
        foreach (var q in All().Where(q => q.renderSettingsOutPath != "Alpspace/Cabin/Light")) UnityEngine.Object.DestroyImmediate(q.gameObject); if (All().Length != 1) return All().Length + " settings objects";
        var g = AssetDatabase.LoadAssetAtPath<ftGlobalStorage>("Assets/Bakery/ftGlobalStorage.asset"); g.foundCompatibleSetup = true; g.runsNonRTX = g.runsRTX6 = g.runsOptix5 = g.runsOptix6 = false; g.runsRTX9 = g.runsOptix7 = g.runsOIDN = g.runsOIDN2 = true; EditorUtility.SetDirty(g);
        if (File.Exists(C + "Light/Cabin_final.hdr")) File.Delete(C + "Light/Cabin_final.hdr"); var w = EditorWindow.GetWindow<ftRenderLightmap>(); w.LoadRenderSettings(); if (!ftRenderLightmap.rtxMode || ftRenderLightmap.outputPath != "Alpspace/Cabin/Light") return "wrong settings: rtx " + ftRenderLightmap.rtxMode + ", " + ftRenderLightmap.outputPath;
        w.RenderButton(false); return "started " + ftRenderLightmap.bakeInProgress;
    }
    public static string CabinBaked() { foreach (var w in Resources.FindObjectsOfTypeAll<ftRenderLightmap>()) w.Close(); return "closed"; }

    // ---- into the world ----
    static MeshRenderer Part(Transform p, string mesh, Material m, float scale = 1) { var t = G(p, mesh.Replace("Cabin_", ""), Vector3.zero); t.localScale = Vector3.one * scale; t.gameObject.AddComponent<MeshFilter>().sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(C + mesh + ".asset"); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r; }
    static ScriptGraphAsset SaveRoute(string path) { // the little cabin on the board glides to where the page says the download is
        var g = new G(); g.vars["Bar"] = null; g.refs.Add("Bar"); foreach (var n in new[] { "At", "To", "Goal" }) { g.vars[n] = 0f; g.g.variables.Set(n, 0f); } var F1 = typeof(float); var V3 = typeof(Vector3);
        void Show() => g.Put(g.V("Bar"), typeof(Transform), "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, 1f, 1f, g.V("At") + g.V("Goal") * 2f + .01f));
        g.Hear("Cabin:goal", v => { g.Set("Goal", v); g.Set("At", 0f); g.Set("To", 0f); Show(); });
        g.Hear("Cabin:go", v => g.Set("To", v));
        g.Each<Update>(() => g.If(g.Abs(g.V("To") - g.V("At")) > .0005f, () => { g.Set("At", g.Lerp(g.V("At"), g.V("To"), g.Clamp(g.Get(null, typeof(Time), "deltaTime") * 2.2f, 0f, 1f))); Show(); }));
        var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a;
    }
    public static string CabinPlace() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) s = EditorSceneManager.OpenScene(ScenePath); foreach (var q in s.GetRootGameObjects().Where(q => q.name == "Cabin").ToArray()) UnityEngine.Object.DestroyImmediate(q);
        var root = new GameObject("Cabin").transform; root.position = Cabin; const string noise = C + "Noise.png"; Material M(string n, string sh, bool clouds = true) => clouds ? AlpBuild.Mat(C, n, "Alpspace/" + sh, ("_Clouds", noise)) : AlpBuild.Mat(C, n, "Alpspace/" + sh);
        Part(root, "Cabin_Room", Trim(false), Unit); Part(root, "Cabin_Outside", M("Passing", "Passing", false)); Part(root, "Cabin_Fog", M("Fog", "FogDome")); Part(root, "Cabin_Snow", M("Blizzard", "Blizzard")); Part(root, "Cabin_Frost", M("Frost", "Frost"));
        void Wall(string n, Vector3 at, Vector3 size) { var t = G(root, n, at); t.gameObject.AddComponent<BoxCollider>().size = size; }
        Wall("Floor", new Vector3(0, -.15f, 0), new Vector3(3.4f, .3f, 4.9f)); Wall("Roof", new Vector3(0, 2.72f, 0), new Vector3(3.4f, .2f, 4.9f)); foreach (var x in new[] { -1f, 1f }) { Wall("Side", new Vector3(x * 1.6f, 1.3f, 0), new Vector3(.2f, 2.8f, 4.9f)); Wall("End", new Vector3(0, 1.3f, x * 2.35f), new Vector3(3.4f, 2.8f, .2f)); Wall("Bench", new Vector3(x * 1.23f, .26f, .12f), new Vector3(.50f, .52f, 2.55f)); }
        // the board over the front window
        var board = G(root, "Board", new Vector3(0, 2.26f, 1.86f)); board.localEulerAngles = new Vector3(-11, 0, 0); Color ink = new Color(1, .96f, .86f), gold = new Color(1, .84f, .25f);
        Words(board, "AL_Trip", new Vector3(0, .135f, -.026f), 1.15f, gold, new Vector2(1.6f, .14f), "SKI HUT"); Words(board, "AL_Tip", new Vector3(0, -.160f, -.026f), .72f, ink, new Vector2(1.66f, .10f), "Next stop: the hut");
        var bar = G(board, "Route", new Vector3(0, -.025f, -.024f)); bar.gameObject.AddComponent<MeshFilter>().sharedMesh = Flat("Route", 1.52f, .19f); var br = bar.gameObject.AddComponent<MeshRenderer>(); br.sharedMaterial = M("Route", "Route", false); br.sharedMaterial.SetFloat("_Wide", 8); br.shadowCastingMode = ShadowCastingMode.Off; br.receiveShadows = false; br.lightProbeUsage = LightProbeUsage.Off; br.reflectionProbeUsage = ReflectionProbeUsage.Off; bar.localScale = new Vector3(1, 1, .01f);
        var plate = Words(root, "AL_Plate", new Vector3(0, 2.235f, -2.160f), 1.05f, ink, new Vector2(.8f, .14f), "ALPSPACE"); plate.localEulerAngles = new Vector3(0, 180, 0);
        var go = G(root, "CabinGo", Vector3.zero).gameObject; var sm = go.AddComponent<ScriptMachine>(); sm.nest.SwitchToMacro(SaveRoute(C + "Route.asset")); go.GetComponent<Variables>().declarations.Set("Bar", bar);
        var wind = Loop(root, "Wind"); wind.volume = .30f; wind.pitch = .8f; wind.spatialBlend = 1; wind.minDistance = 4; wind.maxDistance = 14; wind.rolloffMode = AudioRolloffMode.Linear; wind.transform.localPosition = new Vector3(0, 2, 0);
        // whoever comes to stand in here is told to the page: it takes them on to the hut once that is there
        var here = G(root, "AL_CabinIn", new Vector3(0, 1.2f, 0)); Page<BSColliderEvents>(here); var box = here.gameObject.AddComponent<BoxCollider>(); box.isTrigger = true; box.size = new Vector3(2.9f, 2.3f, 4.4f);
        foreach (var q in s.GetRootGameObjects().Where(q => q.name == "Spawn")) { q.transform.position = Cabin + new Vector3(0, .05f, -.35f); var so = new SerializedObject(q.GetComponent<BSSpawn>()); so.FindProperty("radius").floatValue = .45f; so.ApplyModifiedPropertiesWithoutUndo(); }
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return "cable car placed";
    }
    public static string CabinShoot(string file) {
        // where the head is, which way it looks: x, y, z, turn, tilt, angle of view
        var views = new[] { new[] { 0, 1.62f, -1.1f, 0, 2, 78 }, new[] { 0, 1.62f, 1.1f, 180, 4, 78 }, new[] { -.6f, 1.55f, -.3f, 62, 6, 74 }, new[] { .5f, 1.35f, .3f, -70, 22, 66 }, new[] { 0, 1.62f, .5f, 0, -9, 50 }, new[] { .3f, 1.6f, .2f, -25, -4, 60 } }; const int w = 900, h = 560;
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.nearClipPlane = .05f; cam.farClipPlane = 1500; var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w * 2, h * 3, TextureFormat.RGB24, false); cam.targetTexture = rt;
        for (int i = 0; i < 6; i++) { var v = views[i]; go.transform.SetPositionAndRotation(Cabin + new Vector3(v[0], v[1], v[2]), Quaternion.Euler(v[4], v[3], 0)); cam.fieldOfView = v[5] * .72f; cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), i % 2 * w, (2 - i / 2) * h); }
        RenderTexture.active = null; tex.Apply(); File.WriteAllBytes(file, tex.EncodeToJPG(88)); UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return file;
    }
}
