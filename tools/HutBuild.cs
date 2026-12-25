using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Newtonsoft.Json.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// The ski hut: pictures, materials, prefab, light and the cube it mirrors. Models and lists come from tools/hub_*.py.
// Order: HutBuild.Import, HutBuild.Place; then for "in" and for "out": Bake, Render, wait for State, Baked; then HutBuild.Light, HutBuild.Cube, HutBuild.Light.
// The light is two bakes in scenes of their own (the room has a sun of its own). Light() puts the three maps on the hut in the workshop, always right
// before pictures or AlpBundle.Make ["hut"]: Unity forgets them when the scene is opened again.
public static class HutBuild {
    const string H = "Assets/Alpspace/Hub/", T = H + "Textures/", M = H + "Materials/", L = H + "Light/", Here = "Alpspace/Hub/Light";
    static readonly string[] Lit = { "HutCorner", "HutRoom", "HutYard", "HutOuter" };
    static string Map(string file) => file == "HutCorner" ? "HutCorner" : file == "HutRoom" ? "HutRoom" : "HutOutside";
    static string BakeScene(string which) => H + (which == "in" ? "BakeIn.unity" : "BakeOut.unity");
    static JObject Parts => JObject.Parse(File.ReadAllText(H + "hut_parts.json"));
    static Vector3 V(JToken t) => new Vector3((float)t[0], (float)t[1], (float)t[2]);

    static void Tex(string n, int size, bool srgb, bool alpha, TextureWrapMode u, TextureWrapMode v, int block) { AlpBuild.Tex(T + n + ".png", size, srgb, alpha, u, block); var t = (TextureImporter)AssetImporter.GetAtPath(T + n + ".png"); t.wrapModeU = u; t.wrapModeV = v; t.SaveAndReimport(); }
    static void On(Material m, string toggle, string key, bool on) { if (m.HasProperty(toggle)) m.SetFloat(toggle, on ? 1 : 0); if (on) m.EnableKeyword(key); else m.DisableKeyword(key); }
    static void World(Material m) { foreach (var (n, p) in new[] { ("_CubePos", new Vector3(-3.2f, 1.7f, -8.1f)), ("_BoxMin", new Vector3(-9, 0, -14.6f)), ("_BoxMax", new Vector3(9, 5.6f, -1.5f)) }) if (m.HasProperty(n)) m.SetVector(n, p + AlpBuild.Hub); }
    static Material Coat(string name, string sheet, Vector4 mask, float tile, float amount, bool shine, bool sky = false, bool cloth = false, bool sway = false, bool cut = false, float glow = 0, float glowAll = 0) {
        var m = AlpBuild.Mat(M, name, "Alpspace/Hut", ("_MainTex", T + sheet + ".png"), ("_Detail", T + "HutDetail.png")); m.SetVector("_DetailMask", mask); m.SetFloat("_DetailTile", tile); m.SetFloat("_DetailAmount", amount); m.SetFloat("_MetalDetail", sheet == "HutStone" && amount > 0 ? 1 : 0);
        On(m, "_Shine", "_SHINE", shine); On(m, "_Sky", "_SKY", sky); On(m, "_Cloth", "_CLOTH", cloth); On(m, "_Sway", "_SWAY", sway); On(m, "_Clip", "_ALPHATEST_ON", cut); On(m, "_GlowOn", "_GLOW", glow > 0); m.SetFloat("_Cutoff", .4f); m.SetFloat("_GlowStrength", glow); m.SetFloat("_GlowAll", glowAll);
        m.SetFloat("_Cull", cloth ? 0 : 2); m.renderQueue = cut ? 2450 : -1; m.SetOverrideTag("RenderType", cut ? "TransparentCutout" : ""); /* so that Bakery lets light through the holes */ World(m); EditorUtility.SetDirty(m); return m;
    }
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        foreach (var n in new[] { "HutTimber", "HutBoards", "HutStone", "HutSoft" }) Tex(n, 2048, true, true, TextureWrapMode.Repeat, TextureWrapMode.Clamp, 6);
        Tex("HutProps", 2048, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 6); Tex("HutSnow", 1024, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 6); Tex("HutDetail", 512, false, true, TextureWrapMode.Repeat, TextureWrapMode.Repeat, 4); Tex("HutFlames", 1024, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 4); Tex("HutFrost", 512, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 4);
        foreach (var f in Lit.Concat(new[] { "HutShared", "HutToys", "HutBakeOnly", "HutTable" })) AlpBuild.Model(H + f + ".fbx", false); AlpBuild.Tex(T + "TableMap.png", 2048, true, true, TextureWrapMode.Clamp, 6); AlpBuild.Tex(T + "TableName.png", 1024, true, false, TextureWrapMode.Clamp, 4);
        Vector4 wood = new Vector4(1, 0, 0, 0), cloth = new Vector4(0, 1, 0, 0), stone = new Vector4(0, 0, 1, 0);
        foreach (var o in new[] { "", "Out" }) { bool sky = o != ""; Coat("HutTimber" + o, "HutTimber", wood, 10, .9f, true, sky); Coat("HutBoards" + o, "HutBoards", wood, 10, .9f, true, sky); Coat("HutStone" + o, "HutStone", stone, 13, .9f, true, sky); Coat("HutProps" + o, "HutProps", wood, 6, 0, true, sky); }
        Coat("HutSoft", "HutSoft", cloth, 9, .8f, false, cloth: true); Coat("HutFur", "HutSoft", cloth, 9, 0, false, cloth: true, cut: true); Coat("HutCloth", "HutProps", cloth, 14, .5f, false, cloth: true, sway: true, cut: true);
        Coat("HutEmbers", "HutStone", stone, 13, 0, true, glow: 5.5f); Coat("HutBulbs", "HutStone", stone, 13, 0, false, glow: 1.7f, glowAll: 1);
        AlpBuild.Mat(M, "HutSnow", "Alpspace/Snow", ("_MainTex", T + "HutSnow.png"), ("_Detail", AlpBuild.V + "Detail.png")); AlpBuild.Mat(M, "HutGlass", "Alpspace/HutGlass", ("_MainTex", T + "HutFrost.png")); AlpBuild.Mat(M, "HutFire", "Alpspace/HutFire", ("_MainTex", T + "HutFlames.png"), ("_Detail", T + "HutDetail.png"));
        foreach (var n in ((JObject)Parts["materials"]).Properties().Select(q => (string)q.Value).Where(q => q.Contains("Toy")).Append("HutTimberToy").Distinct()) {
            bool sky = n.EndsWith("Out"); var m = AlpBuild.Mat(M, n, "Alpspace/HutToy", ("_MainTex", T + n.Substring(0, n.IndexOf("Toy")) + ".png")); On(m, "_Sky", "_SKY", sky); m.enableInstancing = true; m.SetVector("_LightUp", sky ? new Vector4(.85f, .85f, .92f) : new Vector4(.46f, .36f, .29f)); m.SetVector("_LightDown", sky ? new Vector4(.255f, .255f, .276f) : new Vector4(.14f, .11f, .09f)); World(m); EditorUtility.SetDirty(m);
        }
        { var m = AlpBuild.Mat(M, "HutTableKeys", "Alpspace/HutToy", ("_MainTex", T + "HutStone.png")); m.SetVector("_LightUp", new Vector4(1.0f, .84f, .70f)); m.SetVector("_LightDown", new Vector4(.55f, .44f, .36f)); m.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(L + "HutRoomCube.exr")); World(m); EditorUtility.SetDirty(m); } // what is pressed must be seen at once
        { var m = AlpBuild.Mat(M, "HutTableMap", "Alpspace/TableMap", ("_MainTex", T + "TableMap.png")); m = AlpBuild.Mat(M, "HutTableName", "Alpspace/TableMap", ("_MainTex", T + "TableName.png")); m.SetFloat("_Name", 1); m.EnableKeyword("_NAME"); EditorUtility.SetDirty(m); }
        { var m = AssetDatabase.LoadAssetAtPath<Material>(M + "HutTimberToy.mat"); m.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(L + "HutRoomCube.exr")); EditorUtility.SetDirty(m); }
        AssetDatabase.SaveAssets(); return "imported " + Directory.GetFiles(M, "Hut*.mat").Length + " materials";
    }

    // every mesh of a file, standing as the file has it
    static IEnumerable<MeshRenderer> Stand(Transform parent, string file) {
        var src = AssetDatabase.LoadAssetAtPath<GameObject>(H + file + ".fbx"); var mats = (JObject)Parts["materials"];
        foreach (var f in src.GetComponentsInChildren<MeshFilter>().OrderBy(q => q.name)) {
            var n = f.sharedMesh.name; var g = new GameObject(n); g.transform.SetParent(parent, false); var k = src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix; g.transform.localPosition = k.GetColumn(3); g.transform.localRotation = k.rotation; g.transform.localScale = k.lossyScale;
            g.AddComponent<MeshFilter>().sharedMesh = f.sharedMesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(M + (string)mats[n] + ".mat"); if (!r.sharedMaterial) throw new Exception("no material for " + n);
            r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; yield return r;
        }
    }
    // The mountains on the map table are one mesh that turns from one into the other (tools/table_map.py, Alpspace/TableMap). The village's mountain the room was
    // baked with is cut out for it. The board with the arrows (tools/hub_table.py) grows out of the rim; what is clicked is in the game scene (RideBuild.Pick).
    const float TableR = 1.1f, TableY = .808f; static readonly Vector3 TableAt = new Vector3(0, TableY, -7.6f);
    static Mesh Both() {
        using var f = new BinaryReader(File.OpenRead("output/hub/map/TableMap.bin")); int n = f.ReadInt32(), k = f.ReadInt32(), maps = f.ReadInt32(), wide = 2 + (maps - 1) * 3; var v = new Vector3[n]; var no = new Vector3[n]; var u = Enumerable.Range(0, wide / 4).Select(_ => new List<Vector4>()).ToArray(); if (wide % 4 != 0) throw new Exception("not whole fours");
        for (int i = 0; i < n; i++) { v[i] = new Vector3(f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); no[i] = new Vector3(f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); foreach (var q in u) q.Add(new Vector4(f.ReadSingle(), f.ReadSingle(), f.ReadSingle(), f.ReadSingle())); }
        var t = new int[k * 3]; for (int i = 0; i < t.Length; i++) t[i] = f.ReadInt32(); Directory.CreateDirectory(H + "Table"); var p = H + "Table/TableMap.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); bool fresh = !m; if (fresh) m = new Mesh(); else m.Clear();
        m.name = "TableMap"; m.vertices = v; m.normals = no; if (n > 65535) throw new Exception("too many corners"); for (int i = 0; i < u.Length; i++) m.SetUVs(i, u[i]); m.triangles = t; m.bounds = new Bounds(new Vector3(0, .36f, 0), new Vector3(2.3f, .8f, 2.3f)); if (fresh) AssetDatabase.CreateAsset(m, p); EditorUtility.SetDirty(m); return m;
    }
    static Mesh Cut(Mesh m, List<int> tris, string name) {
        var at = new Dictionary<int, int>(); var from = new List<int>(); var t = new int[tris.Count]; for (int i = 0; i < t.Length; i++) { if (!at.TryGetValue(tris[i], out int k)) { at[tris[i]] = k = from.Count; from.Add(tris[i]); } t[i] = k; }
        T[] Of<T>(T[] a) => a.Length == 0 ? a : from.Select(i => a[i]).ToArray(); Directory.CreateDirectory(H + "Table"); var p = H + "Table/" + name + ".asset"; var q = AssetDatabase.LoadAssetAtPath<Mesh>(p); bool fresh = !q; if (fresh) q = new Mesh(); else q.Clear(); q.name = name;
        q.indexFormat = from.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16; q.vertices = Of(m.vertices); q.normals = Of(m.normals); q.tangents = Of(m.tangents); q.uv = Of(m.uv); q.uv2 = Of(m.uv2); q.colors32 = Of(m.colors32); q.triangles = t; q.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(q, p); EditorUtility.SetDirty(q); return q;
    }
    static string Table(Transform root) {
        var room = root.Find("HutRoom"); int cut = 0;
        foreach (var r in room.GetComponentsInChildren<MeshRenderer>()) {
            var f = r.GetComponent<MeshFilter>(); var m = f.sharedMesh; var v = m.vertices.Select(p => root.InverseTransformPoint(r.transform.TransformPoint(p))).ToArray(); var t = m.triangles; List<int> on = new(), off = new();
            for (int i = 0; i < t.Length; i += 3) (Enumerable.Range(i, 3).All(k => { var p = v[t[k]]; return p.y > .79f && p.y < 1.6f && new Vector2(p.x - TableAt.x, p.z - TableAt.z).magnitude < TableR; }) ? on : off).AddRange(new[] { t[i], t[i + 1], t[i + 2] });
            if (on.Count == 0) continue; cut += on.Count / 3; f.sharedMesh = Cut(m, off, r.name + "_Rest");
        }
        var map = Group(root, "HutMap"); map.localPosition = TableAt; var keys = Group(root, "HutTable");
        foreach (var (p, mesh, mat) in AssetDatabase.LoadAllAssetsAtPath(H + "HutTable.fbx").OfType<Mesh>().Select(q => (keys, q, M + (q.name.EndsWith("_Timber") ? "HutTimberToy" : q.name.EndsWith("_Stone") ? "HutTableKeys" : q.name) + ".mat")).Append((map, Both(), M + "HutTableMap.mat"))) {
            var o = Group(p, mesh.name); o.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; var r = o.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(mat); if (!r.sharedMaterial) throw new Exception("no " + mat); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        return ", " + cut + " triangles cut out for the table";
    }
    static Transform Group(Transform p, string n) { var t = new GameObject(n).transform; t.SetParent(p, false); return t; }
    public static string Place() {
        var s = AlpStage.Shop(); foreach (var r in s.GetRootGameObjects().Where(g => g.name == "Hub").ToArray()) UnityEngine.Object.DestroyImmediate(r);
        var root = new GameObject("Hub", typeof(BSBakedLighting)).transform; root.position = AlpBuild.Hub; { var so = new SerializedObject(root.GetComponent<BSBakedLighting>()); so.FindProperty("includeLightmaps").boolValue = true; so.ApplyModifiedPropertiesWithoutUndo(); } long tris = 0; var log = "";
        foreach (var f in Lit.Concat(new[] { "HutShared" })) foreach (var r in Stand(Group(root, f), f)) {
            tris += r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3; if (f != "HutShared") GameObjectUtility.SetStaticEditorFlags(r.gameObject, r.name.EndsWith("Sway") ? 0 : StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic); log += " " + r.name + r.bounds.ToString("F1");
        }
        var toys = Group(root, "HutToys"); var kinds = AssetDatabase.LoadAssetAtPath<GameObject>(H + "HutToys.fbx").GetComponentsInChildren<MeshFilter>().ToDictionary(q => q.sharedMesh.name); int count = 0;
        foreach (var t in Parts["toys"]) { int i = 0; foreach (var at in t["places"]) {
            var f = kinds[(string)t["name"]]; var g = Group(toys, f.sharedMesh.name + (i++ > 0 ? "_" + i : "")); g.localPosition = V(at["position"]); g.localRotation = Quaternion.Euler(0, (float)at["rotY"], 0); var b = Group(g, "Body"); b.localRotation = f.transform.rotation; b.localScale = f.transform.lossyScale; b.gameObject.AddComponent<MeshFilter>().sharedMesh = f.sharedMesh;
            var r = b.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(M + (string)t["material"] + ".mat"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; AlpBuild.Detail(g.gameObject, Vector3.zero, (float)t["cullDistance"], new Renderer[] { r }, null); count++;
        } }
        var solid = Group(root, "Solid"); foreach (var c in Parts["colliders"]) { var g = Group(solid, (string)c[0]); g.localPosition = V(c[1]); g.gameObject.AddComponent<BoxCollider>().size = V(c[2]); }
        log = Table(root) + "\n" + log; AssetDatabase.SaveAssets();
        AlpBuild.Here(root, "AL_HutHere"); PrefabUtility.SaveAsPrefabAssetAndConnect(root.gameObject, H + "Hut.prefab", InteractionMode.AutomatedAction); EditorSceneManager.SaveScene(s); return "hut placed, triangles " + tris + ", toys " + count + "\n" + log;
    }

    // ---- light ----
    static BakeryLightmapGroup MapGroup(string name, int size, int mask = 1) {
        var p = L + name + ".asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(p); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, p); }
        g.resolution = size; g.mode = BakeryLightmapGroup.ftLMGroupMode.OriginalUV; g.bitmask = mask; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g); return g;
    }
    static void Catch(MeshRenderer r, BakeryLightmapGroup g) {
        GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = g ? 1 : 0; so.ApplyModifiedPropertiesWithoutUndo();
        if (g) r.gameObject.AddComponent<BakeryLightmapGroupSelector>().lmgroupAsset = g;
    }
    static Color C(JToken t) => new Color((float)t[0], (float)t[1], (float)t[2]).gamma;
    static void Sun(JToken q, bool final) { var o = new GameObject("Sun").AddComponent<BakeryDirectLight>(); o.transform.rotation = Quaternion.LookRotation(V(q["direction"])); o.color = C(q["color"]); o.intensity = (float)q["strength"]; o.indirectIntensity = 1; o.shadowSpread = .02f; o.samples = final ? 32 : 8; }
    static void Sky(JToken q, bool final) { var o = new GameObject("Sky").AddComponent<BakerySkyLight>(); o.color = C(q["color"]); o.intensity = (float)q["strength"]; o.samples = final ? 64 : 16; o.hemispherical = false; }
    static BakeryPointLight Lamp(string name, Vector3 at, Color c, float power, float radius, bool final) { var o = new GameObject(name).AddComponent<BakeryPointLight>(); o.transform.position = at; o.color = c; o.intensity = power; o.cutoff = Mathf.Clamp(Mathf.Sqrt(power / .002f), 3, 30); o.shadowSpread = radius; o.realisticFalloff = true; o.falloffMinRadius = Mathf.Max(radius, .05f); o.samples = final ? 32 : 8; o.indirectIntensity = 1; return o; }
    public static string Bake(string which, bool final) {
        foreach (var w in Resources.FindObjectsOfTypeAll<ftRenderLightmap>()) w.Close(); Directory.CreateDirectory(L); AssetDatabase.Refresh(); var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); EditorSceneManager.SaveScene(s, BakeScene(which)); bool inside = which == "in";
        var q = JObject.Parse(File.ReadAllText(H + "hub_lights.json")); var root = new GameObject("Hut").transform; root.position = AlpBuild.Hub; int n = 0;
        foreach (var f in Lit) { bool room = f == "HutCorner" || f == "HutRoom"; if (inside && !room) continue; var g = room == inside ? MapGroup(Map(f), room ? 2048 : 1024) : null; foreach (var r in Stand(root, f)) { Catch(r, g); n++; } }
        if (inside) foreach (var r in Stand(root, "HutBakeOnly")) Catch(r, null);
        else { // the slope throws its shadow on the terrace, but for the first piece, which lies over the terrace's edge
            var v = AssetDatabase.LoadAssetAtPath<GameObject>(AlpBuild.V + "VillageRun.prefab").transform; foreach (var kind in new[] { "Terrain", "Rocks" }) foreach (Transform t in v.Find(kind)) { int i = int.Parse(t.name.Substring(t.name.Length - 2)); if (i > 7 || t.name == "Terrain_00") continue; var o = new GameObject(t.name).transform; o.SetParent(root, false); o.localPosition = t.localPosition; o.localRotation = t.localRotation; o.localScale = t.localScale; o.gameObject.AddComponent<MeshFilter>().sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; var r = o.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = t.GetComponent<MeshRenderer>().sharedMaterial; Catch(r, null); n++; }
        }
        var k = inside ? q : q["outside"]; Sun(k["sun"], final); Sky(k["sky"], final); var lamps = q["lights"].Concat(inside ? new JToken[0] : k["lights"].ToArray()).ToArray(); foreach (var l in lamps) Lamp((string)l["name"], AlpBuild.Hub + V(l["position"]), C(l["color"]), (float)l["strength"], (float)l["radius"], final);
        { var p = GameObject.CreatePrimitive(PrimitiveType.Quad); p.name = "Check"; p.transform.position = AlpBuild.Hub + Vector3.right * 900; p.transform.rotation = Quaternion.Euler(90, 0, 0); p.transform.localScale = Vector3.one * .4f; UnityEngine.Object.DestroyImmediate(p.GetComponent<Collider>()); Catch(p.GetComponent<MeshRenderer>(), MapGroup("Check", 32, 2)); p.GetComponent<MeshRenderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(M + "HutSnow.mat"); Lamp("CheckLamp", p.transform.position + Vector3.up, Color.white, 1, .05f, final).bitmask = 2; } // must read 1.0 in Check_final.hdr
        var go = new GameObject("!ftraceLightmaps") { hideFlags = HideFlags.HideInHierarchy }; EditorSceneManager.MoveGameObjectToScene(go, s); var st = go.AddComponent<ftLightmapsStorage>(); BakerySettingsGuard.Final = final; BakerySettingsGuard.Fill(st); st.renderSettingsOutPath = Here; st.renderSettingsBounces = inside ? final ? 5 : 3 : final ? 3 : 1; EditorUtility.SetDirty(st);
        AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, BakeScene(which)); return "ready, " + n + " meshes, " + lamps.Length + " lamps";
    }
    public static string Render(string which) {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != BakeScene(which)) return "wrong scene " + s.path; if (ftRenderLightmap.bakeInProgress) return "already running"; ftLightmapsStorage[] All() => Resources.FindObjectsOfTypeAll<ftLightmapsStorage>().Where(q => q.gameObject.scene == s).ToArray();
        foreach (var q in All().Where(q => q.renderSettingsOutPath != Here)) UnityEngine.Object.DestroyImmediate(q.gameObject); if (All().Length != 1) return All().Length + " settings objects";
        var g = AssetDatabase.LoadAssetAtPath<ftGlobalStorage>("Assets/Bakery/ftGlobalStorage.asset"); g.foundCompatibleSetup = true; g.runsNonRTX = g.runsRTX6 = g.runsOptix5 = g.runsOptix6 = false; g.runsRTX9 = g.runsOptix7 = g.runsOIDN = g.runsOIDN2 = true; EditorUtility.SetDirty(g);
        foreach (var n in (which == "in" ? new[] { "HutCorner", "HutRoom" } : new[] { "HutOutside" }).Concat(new[] { "Check" })) if (File.Exists(L + n + "_final.hdr")) File.Delete(L + n + "_final.hdr");
        var w = EditorWindow.GetWindow<ftRenderLightmap>(); w.LoadRenderSettings(); if (!ftRenderLightmap.rtxMode || ftRenderLightmap.outputPath != Here) return "wrong settings: rtx " + ftRenderLightmap.rtxMode + ", " + ftRenderLightmap.outputPath; w.RenderButton(false); return "started " + ftRenderLightmap.bakeInProgress;
    }
    public static string State() => "busy " + ftRenderLightmap.bakeInProgress + " " + ftRenderLightmap.progressBarText + " files " + string.Join(" ", Directory.Exists(L) ? Directory.GetFiles(L, "*_final.hdr").Select(Path.GetFileName) : new string[0]);
    public static string Baked() { foreach (var w in Resources.FindObjectsOfTypeAll<ftRenderLightmap>()) w.Close(); return "closed"; }
    public static string Light() {
        AlpStage.Shop(); var hub = GameObject.Find("Hub").transform; var maps = LightmapSettings.lightmaps.ToList(); int n = 0;
        foreach (var f in Lit) {
            var p = L + Map(f) + "_final.hdr"; var t = AssetDatabase.LoadAssetAtPath<Texture2D>(p); if (!t) return "no " + p; int i = maps.FindIndex(q => q.lightmapColor == t); if (i < 0) { i = maps.Count; maps.Add(new LightmapData { lightmapColor = t }); }
            foreach (var r in hub.Find(f).GetComponentsInChildren<MeshRenderer>()) { r.lightmapIndex = i; r.lightmapScaleOffset = new Vector4(1, 1, 0, 0); n++; }
        }
        LightmapSettings.lightmaps = maps.ToArray(); return n + " parts lit, maps " + maps.Count;
    }
    // what metal, glass and varnish mirror: the lit room, taken from its middle. Needs Light() first
    public static string Cube() {
        AlpStage.Shop(); var hub = GameObject.Find("Hub").transform; var fx = hub.GetComponentsInChildren<MeshRenderer>().First(q => q.name == "HutAll_Fx"); fx.enabled = false; var g = new GameObject("tmpprobe"); g.transform.position = AlpBuild.Hub + new Vector3(-3.2f, 1.7f, -8.1f);
        try { var p = g.AddComponent<ReflectionProbe>(); p.mode = ReflectionProbeMode.Custom; p.renderDynamicObjects = true; p.resolution = 128; p.hdr = true; p.nearClipPlane = .05f; p.farClipPlane = 1500; p.size = Vector3.one * 60; p.clearFlags = ReflectionProbeClearFlags.Skybox; if (!Lightmapping.BakeReflectionProbe(p, L + "HutRoomCube.exr")) return "no cube"; } finally { g.GetComponent<ReflectionProbe>().enabled = false; g.SetActive(false); UnityEngine.Object.DestroyImmediate(g); fx.enabled = true; }
        var t = AssetDatabase.LoadAssetAtPath<Cubemap>(L + "HutRoomCube.exr"); int n = 0; foreach (var f in Directory.GetFiles(M, "Hut*.mat")) { var m = AssetDatabase.LoadAssetAtPath<Material>(f.Replace('\\', '/')); if (!m.HasProperty("_Cube")) continue; m.SetTexture("_Cube", t); EditorUtility.SetDirty(m); n++; }
        AssetDatabase.SaveAssets(); EditorSceneManager.OpenScene(AlpStage.ShopPath); /* the renderer keeps the deleted probe on its list and draws nothing but black until the scene is opened anew */ return "cube " + t.width + " " + t.format + " on " + n + " materials";
    }
}
