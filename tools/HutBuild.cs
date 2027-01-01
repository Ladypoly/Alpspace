using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Newtonsoft.Json.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// The ski hut: pictures, materials, prefab, light and the cube it mirrors. Models and lists come from tools/hub_*.py.
// Order: HutBuild.Import, HutBuild.Place; then for "in" and for "out": Bake, Render, wait for State, Baked; then HutBuild.Light, HutBuild.Cube, HutBuild.Light.
// The light is two bakes in scenes of their own (the room has a sun of its own). Light() puts the three maps on the hut in the workshop, always right
// before pictures or AlpBundle.Make ["hut"]: Unity forgets them when the scene is opened again.
public static class HutBuild {
    const string H = "Assets/Alpspace/Hub/", T = H + "Textures/", M = H + "Materials/", L = H + "Light/", Here = "Alpspace/Hub/Light";
    static readonly string[] Lit = { "HutCorner", "HutRoom", "HutFine", "HutYard", "HutOuter", "HutTerrace" };
    static bool Inside(string file) => file == "HutCorner" || file == "HutRoom" || file == "HutFine";
    static string Map(string file) => Inside(file) || file == "HutTerrace" ? file : "HutOutside";
    static string BakeScene(string which) => H + (which == "in" ? "BakeIn.unity" : "BakeOut.unity");
    static JObject Parts => JObject.Parse(File.ReadAllText(H + "hut_parts.json"));
    static Vector3 V(JToken t) => new Vector3((float)t[0], (float)t[1], (float)t[2]);

    static void Tex(string n, int size, bool srgb, bool alpha, TextureWrapMode u, TextureWrapMode v, int block) { AlpBuild.Tex(T + n + ".png", size, srgb, alpha, u, block); var t = (TextureImporter)AssetImporter.GetAtPath(T + n + ".png"); t.wrapModeU = u; t.wrapModeV = v; t.SaveAndReimport(); }
    static void On(Material m, string toggle, string key, bool on) { if (m.HasProperty(toggle)) m.SetFloat(toggle, on ? 1 : 0); if (on) m.EnableKeyword(key); else m.DisableKeyword(key); }
    static void World(Material m) { foreach (var (n, p) in new[] { ("_CubePos", new Vector3(-1.9f, 1.7f, -7.4f)), ("_BoxMin", new Vector3(-7.7f, 0, -13.2f)), ("_BoxMax", new Vector3(7.7f, 5.0f, -1.5f)) }) if (m.HasProperty(n)) m.SetVector(n, p + AlpBuild.Hub); }
    static Material Coat(string name, string sheet, Vector4 mask, float tile, float amount, bool shine, bool sky = false, bool cloth = false, bool sway = false, bool cut = false, float glow = 0, float glowAll = 0) {
        var m = AlpBuild.Mat(M, name, "Alpspace/Hut", ("_MainTex", T + sheet + ".png"), ("_Detail", T + "HutDetail.png")); m.SetVector("_DetailMask", mask); m.SetFloat("_DetailTile", tile); m.SetFloat("_DetailAmount", amount); m.SetFloat("_MetalDetail", sheet == "HutStone" && amount > 0 ? 1 : 0);
        On(m, "_Shine", "_SHINE", shine); On(m, "_Sky", "_SKY", sky); On(m, "_Cloth", "_CLOTH", cloth); On(m, "_Sway", "_SWAY", sway); On(m, "_Clip", "_ALPHATEST_ON", cut); On(m, "_GlowOn", "_GLOW", glow > 0); m.SetFloat("_Cutoff", .4f); m.SetFloat("_GlowStrength", glow); m.SetFloat("_GlowAll", glowAll);
        m.SetFloat("_Cull", cloth && !sway ? 0 : 2); /* what sways has backs of its own (hub_cloth.py) */ m.renderQueue = cut ? 2450 : -1; m.SetOverrideTag("RenderType", cut ? "TransparentCutout" : ""); /* so that Bakery lets light through the holes */ World(m); EditorUtility.SetDirty(m); return m;
    }
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        foreach (var n in new[] { "HutTimber", "HutBoards", "HutStone", "HutSoft" }) Tex(n, 2048, true, true, TextureWrapMode.Repeat, TextureWrapMode.Clamp, 6);
        Tex("HutProps", 2048, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 6); Tex("HutPet", 1024, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 6); Tex("HutSnow", 1024, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 6); Tex("HutDetail", 512, false, true, TextureWrapMode.Repeat, TextureWrapMode.Repeat, 4); Tex("HutFlames", 1024, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 4); Tex("HutFrost", 512, true, true, TextureWrapMode.Clamp, TextureWrapMode.Clamp, 4);
        foreach (var f in Lit.Concat(new[] { "HutShared", "HutToys", "SnowToys", "HutBakeOnly", "HutTable" })) AlpBuild.Model(H + f + ".fbx", false); AlpBuild.Tex(T + "TableMap.png", 4096, true, true, TextureWrapMode.Clamp, 6); AlpBuild.Tex(T + "TableName.png", 2048, true, false, TextureWrapMode.Clamp, 4);
        Vector4 wood = new Vector4(1, 0, 0, 0), cloth = new Vector4(0, 1, 0, 0), stone = new Vector4(0, 0, 1, 0);
        foreach (var o in new[] { "", "Out" }) { bool sky = o != ""; Coat("HutTimber" + o, "HutTimber", wood, 10, .9f, true, sky); Coat("HutBoards" + o, "HutBoards", wood, 10, .9f, true, sky); Coat("HutStone" + o, "HutStone", stone, 13, .9f, true, sky); Coat("HutProps" + o, "HutProps", wood, 6, 0, true, sky); }
        Coat("HutSoft", "HutSoft", cloth, 9, .8f, false, cloth: true); Coat("HutFur", "HutSoft", cloth, 9, 0, false, cloth: true, cut: true); Coat("HutCloth", "HutProps", cloth, 14, .5f, false, cloth: true, sway: true, cut: true); { var m = Coat("HutPet", "HutPet", cloth, 9, 0, false, cloth: true, cut: true); On(m, "_Breath", "_BREATH", true); var dog = JObject.Parse(File.ReadAllText(H + "cosy.json"))["dog"]; Vector4 foot = V(dog["neck"]) + AlpBuild.Hub; foot.w = (float)dog["look"] * Mathf.Deg2Rad; m.SetVector("_Head", foot); m.SetVector("_Skull", V(dog["skull"]) + AlpBuild.Hub); EditorUtility.SetDirty(m); }
        Coat("HutEmbers", "HutStone", stone, 13, 0, true, glow: 5.5f); Coat("HutBulbs", "HutStone", stone, 13, 0, false, glow: 1.7f, glowAll: 1);
        AlpBuild.Mat(M, "HutSnow", "Alpspace/Snow", ("_MainTex", T + "HutSnow.png"), ("_Detail", AlpBuild.V + "Detail.png")); AlpBuild.Mat(M, "HutGlass", "Alpspace/HutGlass", ("_MainTex", T + "HutFrost.png")); AlpBuild.Mat(M, "HutFire", "Alpspace/HutFire", ("_MainTex", T + "HutFlames.png"), ("_Detail", T + "HutDetail.png"));
        foreach (var n in ((JObject)Parts["materials"]).Properties().Select(q => (string)q.Value).Where(q => q.Contains("Toy")).Append("HutTimberToy").Append("HutTimberToyOut").Distinct()) {
            bool sky = n.EndsWith("Out"); var m = AlpBuild.Mat(M, n, "Alpspace/HutToy", ("_MainTex", T + n.Substring(0, n.IndexOf("Toy")) + ".png")); On(m, "_Sky", "_SKY", sky); m.enableInstancing = true; m.SetVector("_LightUp", sky ? new Vector4(.85f, .85f, .92f) : new Vector4(.46f, .36f, .29f)); m.SetVector("_LightDown", sky ? new Vector4(.255f, .255f, .276f) : new Vector4(.14f, .11f, .09f)); World(m); EditorUtility.SetDirty(m);
        }
        { var m = AlpBuild.Mat(M, "HutTableKeys", "Alpspace/HutToy", ("_MainTex", T + "HutStone.png")); m.SetVector("_LightUp", new Vector4(1.0f, .96f, .92f)); m.SetVector("_LightDown", new Vector4(.52f, .49f, .47f)); m.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(L + "HutRoomCube.exr")); World(m); EditorUtility.SetDirty(m); } // what is pressed must be seen at once
        { var m = AlpBuild.Mat(M, "HutTableMap", "Alpspace/TableMap", ("_MainTex", T + "TableMap.png")); m.SetVector("_LightUp", new Vector4(.80f, .80f, .86f)); m.SetVector("_LightDown", new Vector4(.27f, .27f, .30f)); EditorUtility.SetDirty(m); m = AlpBuild.Mat(M, "HutTableName", "Alpspace/TableMap", ("_MainTex", T + "TableName.png")); m.SetFloat("_Name", 1); m.EnableKeyword("_NAME"); EditorUtility.SetDirty(m); }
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
    // The mountains on the map table are one mesh that turns from one into the other (tools/table_map.py, Alpspace/TableMap). They lie on the
    // table under the little roof outside. The boards with the keys (tools/hub_table.py) grow out of its rim; what is clicked is in the game scene (RideBuild.Pick).
    const float TableY = .808f;
    static Mesh Both() {
        using var f = new BinaryReader(File.OpenRead("output/hub/map/TableMap.bin")); int n = f.ReadInt32(), k = f.ReadInt32(), maps = f.ReadInt32(); const int W = 512; var v = new Vector3[n]; var no = new Vector3[n]; var u = new List<Vector4>(); if (n > 65535) throw new Exception("too many corners");
        int rows = (n * maps + W - 1) / W; var high = new ushort[W * rows * 4]; void Put(int map, int i, float y, float x, float z) { int e = (map * n + i) * 4; high[e] = Mathf.FloatToHalf(y); high[e + 1] = Mathf.FloatToHalf(x); high[e + 2] = Mathf.FloatToHalf(z); }
        for (int i = 0; i < n; i++) { v[i] = new Vector3(f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); no[i] = new Vector3(f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); u.Add(new Vector4(f.ReadSingle(), f.ReadSingle(), i, n)); Put(0, i, v[i].y, no[i].x, no[i].z); for (int q = 1; q < maps; q++) Put(q, i, f.ReadSingle(), f.ReadSingle(), f.ReadSingle()); }
        var t = new int[k * 3]; for (int i = 0; i < t.Length; i++) t[i] = f.ReadInt32(); Directory.CreateDirectory(H + "Table"); var p = H + "Table/TableMap.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); bool fresh = !m; if (fresh) m = new Mesh(); else m.Clear(false);
        m.name = "TableMap"; m.vertices = v; m.normals = no; m.SetUVs(0, u); m.triangles = t; m.bounds = new Bounds(new Vector3(0, .36f, 0), new Vector3(2.3f, .8f, 2.3f)); if (fresh) AssetDatabase.CreateAsset(m, p); EditorUtility.SetDirty(m);
        var tp = H + "Table/TableHigh.asset"; var tex = new Texture2D(W, rows, TextureFormat.RGBAHalf, false, true) { name = "TableHigh", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; tex.SetPixelData(high, 0); tex.Apply(false, false);
        var old = AssetDatabase.LoadAssetAtPath<Texture2D>(tp); if (old) { EditorUtility.CopySerialized(tex, old); EditorUtility.SetDirty(old); tex = old; } else AssetDatabase.CreateAsset(tex, tp); { var so = new SerializedObject(tex); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); }
        var mat = AssetDatabase.LoadAssetAtPath<Material>(M + "HutTableMap.mat"); AssetDatabase.SaveAssetIfDirty(tex); mat.SetTexture("_High", AssetDatabase.LoadAssetAtPath<Texture2D>(tp)); EditorUtility.SetDirty(mat); return m;
    }
    public static string Mountains() { AssetDatabase.Refresh(); AssetDatabase.ImportAsset(T + "TableMap.png"); var m = Both(); AssetDatabase.SaveAssets(); return m.vertexCount + " corners"; } // after tools/table_map.py: the table's mountains alone
    static Mesh Cut(Mesh m, List<int> tris, string name) {
        var at = new Dictionary<int, int>(); var from = new List<int>(); var t = new int[tris.Count]; for (int i = 0; i < t.Length; i++) { if (!at.TryGetValue(tris[i], out int k)) { at[tris[i]] = k = from.Count; from.Add(tris[i]); } t[i] = k; }
        T[] Of<T>(T[] a) => a.Length == 0 ? a : from.Select(i => a[i]).ToArray(); Directory.CreateDirectory(H + "Rest"); var p = H + "Rest/" + name + ".asset"; var q = AssetDatabase.LoadAssetAtPath<Mesh>(p); bool fresh = !q; if (fresh) q = new Mesh(); else q.Clear(); q.name = name;
        q.indexFormat = from.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16; q.vertices = Of(m.vertices); q.normals = Of(m.normals); q.tangents = Of(m.tangents); q.uv = Of(m.uv); q.uv2 = Of(m.uv2); q.colors32 = Of(m.colors32); q.triangles = t; q.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(q, p); EditorUtility.SetDirty(q); return q;
    }
    static string Table(Transform root) {
        var o_ = JObject.Parse(File.ReadAllText(H + "hub_layout.json"))["mapTable"]; var at = V(o_["position"]); var map = Group(root, "HutMap"); map.localPosition = new Vector3(at.x, TableY, at.z); var keys = Group(root, "HutTable"); keys.localPosition = new Vector3(at.x, 0, at.z); map.localRotation = keys.localRotation = Quaternion.Euler(0, (float)o_["yaw"], 0);
        foreach (var (p, mesh, mat) in AssetDatabase.LoadAllAssetsAtPath(H + "HutTable.fbx").OfType<Mesh>().Select(q => (keys, q, M + (q.name.EndsWith("_Timber") ? "HutTimberToyOut" : q.name.EndsWith("_Stone") ? "HutTableKeys" : q.name) + ".mat")).Append((map, Both(), M + "HutTableMap.mat"))) {
            var o = Group(p, mesh.name); o.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; var r = o.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(mat); if (!r.sharedMaterial) throw new Exception("no " + mat); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        return ", table stands at " + at;
    }
    // The small things (tools/hub_fine.py) of each part of the room have a coarser copy, shown from further off than near metres to its middle.
    static readonly (string zone, Vector3 middle, float near)[] Parted = { ("Corner", new(-5.3f, 1.5f, -10.1f), 5.2f), ("Bar", new(5.7f, 1.4f, -11.25f), 5.2f), ("Right", new(6.2f, 1.4f, -5.0f), 5.2f), ("Nook", new(-4.6f, 1.3f, -3), 5), ("Back", new(0, 1.9f, -13.0f), 5), ("Yard", new(-6.2f, 1.2f, 6.3f), 6) };
    static void Zones(Transform fine) { foreach (var (zone, middle, near) in Parted) Zone(fine, zone, "HutFine" + zone + "_", middle, near); }
    static void Yard(Transform yard) => Zone(yard, "Terrace", "HutYard_", new Vector3(-1, 1.2f, 8), 12); static void Deck(Transform root) => Zone(root.Find("HutTerrace"), "Deck", "HutTerrace_", new Vector3(-15.8f, 1.2f, 4.2f), 12); // whole out there, coarser for who looks out from the room
    static void Zone(Transform p, string zone, string start, Vector3 middle, float near) {
        var all = p.GetComponentsInChildren<MeshRenderer>().Where(r => r.name.StartsWith(start)).ToArray(); var far = all.Where(r => r.name.EndsWith("_Far")).ToArray(); if (far.Length == 0) return;
        var g = Group(p, zone); foreach (var r in all) r.transform.SetParent(g, true); var full = all.Except(far).ToArray();
        AlpBuild.DetailIn(g.gameObject, g.InverseTransformPoint(AlpBuild.Hub + middle), near, full, far.Concat(full.Where(r => far.All(q => q.name != r.name + "_Far"))).ToArray());
    }
    // One mesh out of several with the same material and the same lightmap: one draw call instead of many.
    static MeshRenderer Weld(Transform p, string name, params MeshRenderer[] parts) {
        var v = new List<Vector3>(); var n = new List<Vector3>(); var u = new List<Vector2>(); var u2 = new List<Vector2>(); var c = new List<Color32>(); var t = new List<int>(); bool lit = parts.All(r => r.GetComponent<MeshFilter>().sharedMesh.uv2.Length > 0);
        foreach (var r in parts) {
            if (r.sharedMaterial != parts[0].sharedMaterial) throw new Exception("two materials in " + name); var m = r.GetComponent<MeshFilter>().sharedMesh; var k = p.worldToLocalMatrix * r.transform.localToWorldMatrix; var q = k.inverse.transpose; int b = v.Count; bool turn = k.determinant < 0; var ts = m.triangles;
            v.AddRange(m.vertices.Select(x => k.MultiplyPoint3x4(x))); n.AddRange(m.normals.Select(x => q.MultiplyVector(x).normalized)); u.AddRange(m.uv); if (lit) u2.AddRange(m.uv2); c.AddRange(m.colors32.Length > 0 ? m.colors32 : Enumerable.Repeat(new Color32(255, 255, 255, 255), m.vertexCount));
            for (int i = 0; i < ts.Length; i += 3) { t.Add(b + ts[i]); t.Add(b + ts[i + (turn ? 2 : 1)]); t.Add(b + ts[i + (turn ? 1 : 2)]); }
        }
        Directory.CreateDirectory(H + "Rest"); var path = H + "Rest/" + name + ".asset"; var o = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool fresh = !o; if (fresh) o = new Mesh(); else o.Clear(); o.name = name; o.indexFormat = v.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
        o.SetVertices(v); o.SetNormals(n); o.SetUVs(0, u); if (lit) o.SetUVs(1, u2); o.SetColors(c); o.SetTriangles(t, 0); o.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(o, path); EditorUtility.SetDirty(o);
        var g = Group(p, name); g.gameObject.AddComponent<MeshFilter>().sharedMesh = o; var w = g.gameObject.AddComponent<MeshRenderer>(); w.sharedMaterial = parts[0].sharedMaterial; w.shadowCastingMode = ShadowCastingMode.Off; w.receiveShadows = false; w.lightProbeUsage = LightProbeUsage.Off; w.reflectionProbeUsage = ReflectionProbeUsage.Off; return w;
    }
    // What never gets coarser joins both copies of a zone that is nearly always in view, so it needs no draw call of its own.
    static void Ride(LODGroup zone, IEnumerable<MeshRenderer> always) {
        var mid = zone.localReferencePoint; float size = zone.size; // SetLODs measures both anew
        var ever = always.ToArray(); foreach (var r in ever.Where(q => !q.name.EndsWith("_Far")).ToArray()) {
            var f = ever.FirstOrDefault(q => q && q.name == r.name + "_Far"); var l = zone.GetLODs(); var a = l[0].renderers.OfType<MeshRenderer>().FirstOrDefault(q => q.sharedMaterial == r.sharedMaterial); var b = l[1].renderers.OfType<MeshRenderer>().FirstOrDefault(q => q.sharedMaterial == r.sharedMaterial); MeshRenderer x = r, y = f ? f : r; var name = a ? a.name : r.name;
            if (a) { x = y = Weld(zone.transform, name, a, r); if (b && b != a) y = Weld(zone.transform, name + "_Far", b, f ? f : r); else if (f) y = Weld(zone.transform, name + "_Far", a, f); } else { r.transform.SetParent(zone.transform, true); if (f) f.transform.SetParent(zone.transform, true); }
            l[0].renderers = l[0].renderers.Where(q => q != a).Append(x).ToArray(); l[1].renderers = l[1].renderers.Where(q => q != b && q != a).Append(y).ToArray(); zone.SetLODs(l); foreach (var w in new[] { x, y }) Still(w);
            foreach (var q in new[] { a, b, a ? r : null, a ? f : null }.Where(q => q).Distinct().ToArray()) UnityEngine.Object.DestroyImmediate(q.gameObject);
        }
        zone.localReferencePoint = mid; zone.size = size;
    }
    // Zones with their coarse copies, then as few draw calls as the look allows.
    static void Join(Transform root) {
        var fine = root.Find("HutFine"); Zones(fine); Yard(root.Find("HutYard")); Deck(root); var ride = new[] { "Stone", "Soft", "Boards" }; Ride(fine.Find("Nook").GetComponent<LODGroup>(), fine.GetComponentsInChildren<MeshRenderer>().Where(r => ride.Any(k => r.name == "HutFineRest_" + k)));
        Ride(root.Find("HutYard/Terrace").GetComponent<LODGroup>(), root.Find("HutOuter").GetComponentsInChildren<MeshRenderer>());
        { var room = root.Find("HutRoom"); var a = room.Find("HutRoom_Boards").GetComponent<MeshRenderer>(); var b = room.Find("HutRoom_Wet").GetComponent<MeshRenderer>(); var w = Weld(room, "HutRoom_BoardsWet", a, b); Still(w); UnityEngine.Object.DestroyImmediate(a.gameObject); UnityEngine.Object.DestroyImmediate(b.gameObject); w.name = "HutRoom_Boards"; }
        var toys = root.Find("HutToys"); var medals = toys.GetComponentsInChildren<MeshRenderer>().Where(r => r.transform.parent.name.StartsWith("HutToyMedal")).ToArray();
        if (medals.Length == 3) { var g = Group(toys, "HutToyMedals"); g.position = medals.Aggregate(Vector3.zero, (s, r) => s + r.bounds.center) / 3; var w = Weld(g, "HutToyMedals", medals); w.name = "Body"; foreach (var r in medals) UnityEngine.Object.DestroyImmediate(r.transform.parent.gameObject); AlpBuild.DetailIn(g.gameObject, Vector3.zero, 14, new Renderer[] { w }, null); }
    }
    static void Still(MeshRenderer r) => GameObjectUtility.SetStaticEditorFlags(r.gameObject, r.name.EndsWith("Sway") || r.name.Contains("_Pet") || r.name.EndsWith("_Far") ? 0 : StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic);
    // after hub_hut.py fine=..., hub_export.py and hub_fine_light.py: the baked meshes that lost pieces, and the new pieces, in the hut as it stands. Light() next.
    public static string Fine() {
        foreach (var f in new[] { "HutCorner", "HutRoom", "HutFine", "HutToys", "SnowToys", "HutShared", "HutYard", "HutTerrace" }) { AssetDatabase.ImportAsset(H + f + ".fbx", ImportAssetOptions.ForceSynchronousImport); AlpBuild.Model(H + f + ".fbx", false); }
        AssetDatabase.ImportAsset(H + "hut_parts.json"); foreach (var f in new[] { "HutCorner", "HutRoom", "HutFine" }) AssetDatabase.ImportAsset(L + f + "_final.hdr", ImportAssetOptions.ForceSynchronousImport); foreach (var f in new[] { "hub_layout.json", "hub_lights.json", "Textures/HutProps.png" }) AssetDatabase.ImportAsset(H + f); AssetDatabase.ImportAsset(H + "HubCollision.fbx", ImportAssetOptions.ForceSynchronousImport); { var a = (TextureImporter)AssetImporter.GetAtPath(L + "HutRoom_final.hdr"); var t = (TextureImporter)AssetImporter.GetAtPath(L + "HutFine_final.hdr"); EditorUtility.CopySerialized(a, t); t.SaveAndReimport(); }
        var s = AlpStage.Shop(); var root = GameObject.Find("Hub").transform; if (PrefabUtility.IsPartOfPrefabInstance(root)) PrefabUtility.UnpackPrefabInstance(root.gameObject, PrefabUnpackMode.OutermostRoot, InteractionMode.AutomatedAction); long n = 0; foreach (var f in Lit) { var old = root.Find(f); int at = old ? old.GetSiblingIndex() : 2; if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var g = Group(root, f); g.SetSiblingIndex(at); foreach (var r in Stand(g, f).ToArray()) { Still(r); n += r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3; } } foreach (var l in root.Find("HutToys").GetComponentsInChildren<LODGroup>()) AlpBuild.DetailIn(l.gameObject, Vector3.zero, 14, l.GetLODs()[0].renderers, null);
        Join(root); AssetDatabase.SaveAssets(); PrefabUtility.SaveAsPrefabAssetAndConnect(root.gameObject, H + "Hut.prefab", InteractionMode.AutomatedAction); EditorSceneManager.SaveScene(s); return "corner, room and small things: " + n + " triangles with the coarse copies";
    }
    static Transform Group(Transform p, string n) { var t = new GameObject(n).transform; t.SetParent(p, false); return t; }
    public static string Place() {
        var s = AlpStage.Shop(); foreach (var r in s.GetRootGameObjects().Where(g => g.name == "Hub").ToArray()) UnityEngine.Object.DestroyImmediate(r);
        var root = new GameObject("Hub", typeof(BSBakedLighting)).transform; root.position = AlpBuild.Hub; { var so = new SerializedObject(root.GetComponent<BSBakedLighting>()); so.FindProperty("includeLightmaps").boolValue = true; so.ApplyModifiedPropertiesWithoutUndo(); } long tris = 0; var log = "";
        foreach (var f in Lit.Concat(new[] { "HutShared" })) foreach (var r in Stand(Group(root, f), f)) {
            tris += r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3; if (f != "HutShared") Still(r); log += " " + r.name + r.bounds.ToString("F1");
        }
        var toys = Group(root, "HutToys"); var kinds = AssetDatabase.LoadAssetAtPath<GameObject>(H + "HutToys.fbx").GetComponentsInChildren<MeshFilter>().ToDictionary(q => q.sharedMesh.name); int count = 0;
        foreach (var t in Parts["toys"]) { int i = 0; foreach (var at in t["places"]) {
            var f = kinds[(string)t["name"]]; var g = Group(toys, f.sharedMesh.name + (i++ > 0 ? "_" + i : "")); g.localPosition = V(at["position"]); g.localRotation = Quaternion.Euler(0, (float)at["rotY"], 0); var b = Group(g, "Body"); b.localRotation = f.transform.rotation; b.localScale = f.transform.lossyScale; b.gameObject.AddComponent<MeshFilter>().sharedMesh = f.sharedMesh;
            var r = b.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(M + (string)t["material"] + ".mat"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; AlpBuild.DetailIn(g.gameObject, Vector3.zero, (float)t["cullDistance"], new Renderer[] { r }, null); count++;
        } }
        Join(root); var solid = Group(root, "Solid"); foreach (var c in Parts["colliders"]) { var g = Group(solid, (string)c[0]); g.localPosition = V(c[1]); g.gameObject.AddComponent<BoxCollider>().size = V(c[2]); }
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
    // Cloth has two sheets in one place on one bit of the light map: only the one towards the sun is baked, or whichever came last (often the dark one) would light both
    static void Sunny(MeshRenderer r) {
        var m = r.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var uv = m.uv2; var no = m.normals; var sun = new Vector3(-.62f, .9f, .50f); var o = UnityEngine.Object.Instantiate(m); o.name = m.name + "_Sunny";
        for (int s = 0; s < m.subMeshCount; s++) {
            var t = m.GetTriangles(s); int n = t.Length / 3; float D(int k) => Vector3.Dot(no[t[k * 3]] + no[t[k * 3 + 1]] + no[t[k * 3 + 2]], sun); Vector2 U(int k, int e) => uv[t[k * 3 + e]]; float X(Vector2 a, Vector2 b, Vector2 c) => (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
            bool In(int k, Vector2 p) { float a = X(U(k, 0), U(k, 1), p), b = X(U(k, 1), U(k, 2), p), c = X(U(k, 2), U(k, 0), p); float e = Mathf.Abs(a + b + c) * .02f; return Mathf.Min(a, Mathf.Min(b, c)) > -e || Mathf.Max(a, Mathf.Max(b, c)) < e; } // the two sheets are not always cut along the same corner line
            o.SetTriangles(Enumerable.Range(0, n).Where(k => { float d = D(k); if (d > 0) return true; var p = (U(k, 0) + U(k, 1) + U(k, 2)) / 3; return !Enumerable.Range(0, n).Any(q => q != k && D(q) > 0 && In(q, p)); }).SelectMany(k => new[] { t[k * 3], t[k * 3 + 1], t[k * 3 + 2] }).ToArray(), s);
        }
        r.GetComponent<MeshFilter>().sharedMesh = o;
    }
    public static string Bake(string which, bool final) {
        foreach (var w in Resources.FindObjectsOfTypeAll<ftRenderLightmap>()) w.Close(); Directory.CreateDirectory(L); AssetDatabase.Refresh(); var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); EditorSceneManager.SaveScene(s, BakeScene(which)); bool inside = which == "in";
        var q = JObject.Parse(File.ReadAllText(H + "hub_lights.json")); var root = new GameObject("Hut").transform; root.position = AlpBuild.Hub; int n = 0;
        foreach (var f in Lit) { bool room = Inside(f); if (inside && !room) continue; var g = room == inside ? MapGroup(Map(f), room && f != "HutFine" ? 2048 : f == "HutTerrace" && !final ? 512 : 1024) : null; foreach (var r in Stand(root, f)) { if (r.name.EndsWith("_Far") || r.name.EndsWith("_Wet") || r.name.Contains("_Pylon")) { UnityEngine.Object.DestroyImmediate(r.gameObject); continue; } if (r.name.EndsWith("Sway")) Sunny(r); Catch(r, g); n++; } }
        if (inside) foreach (var r in Stand(root, "HutBakeOnly")) Catch(r, null);
        else { // the walls of the hollow and their rocks throw their shadow on the terrace
            var v = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Alpspace/Thaw/FirstThaw.prefab").transform.Find("Solid"); var rock = AssetDatabase.LoadAssetAtPath<Material>(M + "HutStoneOut.mat"); foreach (var c in v.GetComponentsInChildren<MeshCollider>()) { if (c.transform.localPosition.magnitude > 460) continue; var o = new GameObject(c.name).transform; o.SetParent(root, false); o.localPosition = c.transform.localPosition; o.gameObject.AddComponent<MeshFilter>().sharedMesh = c.sharedMesh; var r = o.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = rock; Catch(r, null); n++; }
            // the face of the board TRICK SCHOOL and its plank stand in the game scene (tools/SchoolBuild.cs), not in the hut: here two plain boards throw their shadow
            foreach (var (y, w, h) in new[] { (0f, 3.40f, 1.80f), (-1.267f, 2.92f, .42f) }) { var o = GameObject.CreatePrimitive(PrimitiveType.Cube); o.name = "School"; UnityEngine.Object.DestroyImmediate(o.GetComponent<Collider>()); var turn = Quaternion.Euler(0, 97, 0); o.transform.SetParent(root, false); o.transform.localPosition = new Vector3(9.20f, 1.917f, 3.05f) + turn * new Vector3(0, y, .01f); o.transform.localRotation = turn; o.transform.localScale = new Vector3(w, h, .05f); var r = o.GetComponent<MeshRenderer>(); r.sharedMaterial = rock; Catch(r, null); n++; }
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
        foreach (var n in (which == "in" ? new[] { "HutCorner", "HutRoom", "HutFine" } : new[] { "HutOutside", "HutTerrace" }).Concat(new[] { "Check" })) if (File.Exists(L + n + "_final.hdr")) File.Delete(L + n + "_final.hdr");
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
    // The shader ends every colour in a soft shoulder below 1; in a mirror that makes windows and lamps as dim as a wall. Here the shoulder is taken off again
    // (Shoulder in AlpHut.shader, backwards) and what was almost white becomes a real light: that is what glaze, glass and metal shine with.
    static void Bright(string path) {
        var i = (TextureImporter)AssetImporter.GetAtPath(path); i.textureShape = TextureImporterShape.Texture2D; i.isReadable = true; i.mipmapEnabled = false; i.npotScale = TextureImporterNPOTScale.None; foreach (var pc in new[] { "Android", "Standalone" }) i.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = pc, overridden = true, format = TextureImporterFormat.RGBAHalf, maxTextureSize = 2048 }); /* else the numbers come back squeezed */ i.SaveAndReimport();
        var t = AssetDatabase.LoadAssetAtPath<Texture2D>(path); var c = t.GetPixels(); float top = 0; int lamps = 0; for (int k = 0; k < c.Length; k++) { var q = c[k]; for (int e = 0; e < 3; e++) { float y = Mathf.Min(q[e], .992f); q[e] = y < .5f ? y : .5f - Mathf.Log(2 * (1 - y)) / 1.3333f; } float l = q.grayscale; q *= 1 + 2.2f * Mathf.SmoothStep(0, 1, (l - .9f) / 1.6f); if (l > 1.5f) lamps++; { float most = Mathf.Max(q.r, Mathf.Max(q.g, q.b)); if (most > 4.5f) q *= 4.5f / most; } /* what a Quest can store */ top = Mathf.Max(top, q.grayscale); q.a = 1; c[k] = q; }
        var o = new Texture2D(t.width, t.height, TextureFormat.RGBAFloat, false, true); o.SetPixels(c); o.Apply(); File.WriteAllBytes(path, o.EncodeToEXR(Texture2D.EXRFlags.CompressZIP)); Debug.Log($"mirror {t.width} x {t.height}, brightest {top:F1}, {100f * lamps / c.Length:F1} % lamps and windows, middle {c.Select(q => q.grayscale).OrderBy(q => q).ElementAt(c.Length / 2):F2}, {t.format}"); UnityEngine.Object.DestroyImmediate(o);
        foreach (var pc in new[] { "Android", "Standalone" }) i.ClearPlatformTextureSettings(pc); i.textureShape = TextureImporterShape.TextureCube; i.isReadable = false; i.mipmapEnabled = true; i.textureCompression = TextureImporterCompression.CompressedHQ; var s = new TextureImporterSettings(); i.ReadTextureSettings(s); s.cubemapConvolution = TextureImporterCubemapConvolution.Specular; s.seamlessCubemap = true; i.SetTextureSettings(s); i.SaveAndReimport();
    }
    // what metal, glass and varnish mirror: the lit room, taken from its middle. Needs Light() first
    public static string Cube() {
        AlpStage.Shop(); foreach (var f in Directory.GetFiles(M, "Hut*.mat")) { var m = AssetDatabase.LoadAssetAtPath<Material>(f.Replace('\\', '/')); if (m.HasProperty("_Cube")) m.SetTexture("_Cube", null); } Light(); /* no mirror in the mirror */ var hub = GameObject.Find("Hub").transform; var fx = hub.GetComponentsInChildren<MeshRenderer>().First(q => q.name == "HutAll_Fx"); fx.enabled = false; var g = new GameObject("tmpprobe"); g.transform.position = AlpBuild.Hub + new Vector3(-1.9f, 1.7f, -7.4f);
        try { var p = g.AddComponent<ReflectionProbe>(); p.mode = ReflectionProbeMode.Custom; p.renderDynamicObjects = true; p.resolution = 256; p.hdr = true; p.nearClipPlane = .05f; p.farClipPlane = 1500; p.size = Vector3.one * 60; p.clearFlags = ReflectionProbeClearFlags.Skybox; if (!Lightmapping.BakeReflectionProbe(p, L + "HutRoomCube.exr")) return "no cube"; } finally { g.GetComponent<ReflectionProbe>().enabled = false; g.SetActive(false); UnityEngine.Object.DestroyImmediate(g); fx.enabled = true; }
        Bright(L + "HutRoomCube.exr"); var t = AssetDatabase.LoadAssetAtPath<Cubemap>(L + "HutRoomCube.exr"); int n = 0; foreach (var f in Directory.GetFiles(M, "Hut*.mat")) { var m = AssetDatabase.LoadAssetAtPath<Material>(f.Replace('\\', '/')); if (!m.HasProperty("_Cube")) continue; m.SetTexture("_Cube", t); EditorUtility.SetDirty(m); n++; }
        AssetDatabase.SaveAssets(); EditorSceneManager.OpenScene(AlpStage.ShopPath); /* the renderer keeps the deleted probe on its list and draws nothing but black until the scene is opened anew */ return "cube " + t.width + " " + t.format + " on " + n + " materials";
    }
}
