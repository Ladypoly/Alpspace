using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Black Abyss: the ice that tools/slopes/abyss_*.py grew, as meshes with their own light, on top of what AlpBuild and AlpLight do for every mountain.
// Order: AbyssBuild.Import, Place, Setup, AlpLight.Bake, wait for AlpLight.State, Finish, then Shoot and Cost.
public static class AbyssBuild {
    const string D = "Assets/Alpspace/Abyss/", V = "Assets/Alpspace/Village/", B = "output/abyss/bin/", MD = D + "Meshes/", DM = D + "Materials/";
    static Vector3 Hub => AlpBuild.Hub + AlpSlope.Now.At; static Transform World => AlpSlope.Root(AlpSlope.Now).transform;
    public static string Open() { AlpSlope.Use("black_abyss"); var s = AlpStage.Shop(); ftLightmaps.RefreshFull(); return s.path; }

    static readonly VertexAttributeDescriptor[] IceL = { new(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), new(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4) };
    static void Keep(string file, Mesh[] all) { // binary, or they would be written out as text; graphics card only
        Directory.CreateDirectory(MD); foreach (var m in all) { var so = new SerializedObject(m); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); }
        UnityEditorInternal.InternalEditorUtility.SaveToSerializedFileAndForget(all, MD + file + ".asset", false); foreach (var m in all) UnityEngine.Object.DestroyImmediate(m); AssetDatabase.ImportAsset(MD + file + ".asset", ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
    }
    static Mesh[] Load(string file) => AssetDatabase.LoadAllAssetsAtPath(MD + file + ".asset").OfType<Mesh>().OrderBy(m => m.name, StringComparer.Ordinal).ToArray();
    static float[] Floats(string file) { var b = File.ReadAllBytes(B + file); var f = new float[b.Length / 4]; Buffer.BlockCopy(b, 0, f, 0, b.Length); return f; }
    public static string Meshes() {
        var all = new List<Mesh>(); long tris = 0;
        using (var r = new BinaryReader(File.OpenRead(B + "ice.bin"))) for (int k = r.ReadInt32(); k > 0; k--) {
            var name = System.Text.Encoding.ASCII.GetString(r.ReadBytes(r.ReadByte())); int nv = r.ReadInt32(), ni = r.ReadInt32(); var v = r.ReadBytes(nv * 24); var f = new int[ni]; Buffer.BlockCopy(r.ReadBytes(ni * 4), 0, f, 0, ni * 4);
            var m = new Mesh { name = name }; m.SetVertexBufferParams(nv, IceL); m.SetVertexBufferData(v, 0, 0, v.Length, 0, (MeshUpdateFlags)15); bool big = nv > 65535; m.SetIndexBufferParams(ni, big ? IndexFormat.UInt32 : IndexFormat.UInt16);
            if (big) m.SetIndexBufferData(f, 0, 0, ni, (MeshUpdateFlags)15); else m.SetIndexBufferData(f.Select(i => (ushort)i).ToArray(), 0, 0, ni, (MeshUpdateFlags)15);
            m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, ni) { vertexCount = nv }, (MeshUpdateFlags)13); m.RecalculateBounds(); all.Add(m); tris += ni / 3;
        }
        Keep("Ice", all.ToArray());
        var sv = new float[new FileInfo(B + "shafts_v.bin").Length / 4]; Buffer.BlockCopy(File.ReadAllBytes(B + "shafts_v.bin"), 0, sv, 0, sv.Length * 4); var st = new int[new FileInfo(B + "shafts_t.bin").Length / 4]; Buffer.BlockCopy(File.ReadAllBytes(B + "shafts_t.bin"), 0, st, 0, st.Length * 4);
        var n = sv.Length / 8; var s = new Mesh { name = "Shafts" }; s.SetVertices(Enumerable.Range(0, n).Select(i => new Vector3(sv[i * 8], sv[i * 8 + 1], sv[i * 8 + 2])).ToArray()); s.SetNormals(Enumerable.Range(0, n).Select(i => new Vector3(sv[i * 8 + 3], sv[i * 8 + 4], sv[i * 8 + 5])).ToArray());
        s.SetUVs(0, Enumerable.Range(0, n).Select(i => new Vector2(sv[i * 8 + 6], 0)).ToArray()); s.SetTriangles(st, 0); s.RecalculateBounds(); Keep("Shafts", new[] { s });
        float[] mv = Floats("mist_v.bin"); var mt = new int[new FileInfo(B + "mist_t.bin").Length / 4]; Buffer.BlockCopy(File.ReadAllBytes(B + "mist_t.bin"), 0, mt, 0, mt.Length * 4); n = mv.Length / 8; var f_ = new Mesh { name = "Mist" };
        f_.SetVertices(Enumerable.Range(0, n).Select(i => new Vector3(mv[i * 8], mv[i * 8 + 1], mv[i * 8 + 2])).ToArray()); f_.SetUVs(0, Enumerable.Range(0, n).Select(i => new Vector2(mv[i * 8 + 6], mv[i * 8 + 7])).ToArray()); f_.SetTriangles(mt, 0); f_.RecalculateBounds(); Keep("Mist", new[] { f_ });
        return "ice triangles " + tris;
    }
    public static string Import() {
        AlpSlope.Use("black_abyss"); var a = AlpBuild.Import(); AlpBuild.Tex(D + "AbyssCups.png", 1024, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "AbyssDeep.png", 1024, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "AbyssGlow.png", 1024, false, false, TextureWrapMode.Clamp, 4);
        return a + ", " + Meshes();
    }
    static MeshRenderer Put(Transform root, Mesh mesh, Material m) {
        var g = new GameObject(mesh.name); g.transform.SetParent(root, false); g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic); return r;
    }
    static void Free(Transform w) { if (PrefabUtility.IsPartOfPrefabInstance(w)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); }
    static void Save() { PrefabUtility.SaveAsPrefabAssetAndConnect(World.gameObject, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); }
    // the level of detail switches at real distances, metres from the middle of the section
    static void Levels(GameObject g, Vector3 at, params (float to, Renderer[] r)[] l) {
        var q = g.AddComponent<LODGroup>(); q.fadeMode = LODFadeMode.None; q.SetLODs(l.Select(x => new LOD(x.to > 0 ? 100 / (2 * x.to * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)) : 0, x.r)).ToArray()); q.localReferencePoint = at; q.size = 100;
    }
    public static string Place() {
        Open(); var log = AlpBuild.Place(); var w = World; Free(w); foreach (var n in new[] { "Ice", "Shafts", "Mist", "Basalt", "Lava" }) if (w.Find(n)) UnityEngine.Object.DestroyImmediate(w.Find(n).gameObject);
        foreach (Transform t in w.Find("Terrain")) { var m = t.GetComponent<MeshRenderer>().sharedMaterial; m.shader = Shader.Find("Alpspace/AbyssSnow"); m.SetVector("_GlowAt", new Vector4(44, 1512, 116, 0)); m.SetTexture("_Glow", AssetDatabase.LoadAssetAtPath<Texture2D>(D + "AbyssGlow.png")); EditorUtility.SetDirty(m); }
        var ice = AlpBuild.Mat(DM, "Ice", "Alpspace/AbyssIce", ("_MainTex", D + "AbyssCups.png"), ("_Deep", D + "AbyssDeep.png")); var all = Load("Ice").ToDictionary(m => m.name); var root = new GameObject("Ice").transform; root.SetParent(w, false);
        var over = AlpBuild.Mat(DM, "Bridge", "Alpspace/AbyssSnow", ("_Detail", V + "Detail.png")); over.SetFloat("_Own", 1); foreach (var m in all.Where(q => q.Key.StartsWith("Bridge_"))) { var g = new GameObject("Part_" + m.Key); g.transform.SetParent(root, false); Levels(g, m.Value.bounds.center, (300, new Renderer[] { Put(g.transform, m.Value, over) })); }
        for (int i = 0; i < AlpSlope.Now.N; i++) foreach (var (near, far, to, end) in new[] { ("Ice_", "IceFar_", 112f, i > 3 && i < 13 ? 520f : 0f), ("Back_", "BackFar_", 150f, 0f) }) {
            var id = i.ToString("00"); if (!all.ContainsKey(near + id) && !all.ContainsKey(far + id)) continue; var g = new GameObject("Part_" + near + id); g.transform.SetParent(root, false);
            var a = all.TryGetValue(near + id, out var ma) ? new Renderer[] { Put(g.transform, ma, ice) } : new Renderer[0]; var b = all.TryGetValue(far + id, out var mb) ? new Renderer[] { Put(g.transform, mb, ice) } : new Renderer[0];
            if (near == "Ice_" && end > 0 && all.TryGetValue("IceVery_" + id, out var mc)) Levels(g, (ma ? ma : mb).bounds.center, (to, a), (235, b), (430, new Renderer[] { Put(g.transform, mc, ice) })); else Levels(g, (ma ? ma : mb).bounds.center, (to, a), (end, b));
        }
        var sm = AlpBuild.Mat(DM, "Shaft", "Alpspace/AbyssShaft", ("_MainTex", V + "Clouds.png")); foreach (var m in Load("Shafts")) Put(w, m, sm).name = "Shafts"; var mm = AlpBuild.Mat(DM, "Mist", "Alpspace/AbyssMist", ("_MainTex", V + "Clouds.png")); foreach (var m in Load("Mist")) Put(w, m, mm).name = "Mist";
        if (w.Find("AL_SlopeHere")) UnityEngine.Object.DestroyImmediate(w.Find("AL_SlopeHere").gameObject); AlpBuild.Here(w, "AL_AbyssHere"); // the page waits for this name
        Save(); return log + ", ice placed";
    }
    public static string Setup() {
        Open(); var log = AlpLight.Setup(false); var w = World; Free(w); int n = 0;
        foreach (var r in w.Find("Ice").GetComponentsInChildren<MeshRenderer>(true)) if (!r.name.Contains("Far") && !r.name.Contains("Very")) { // the ice throws its shadow and brings its own light
            GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); n++; }
        Save(); return log + ", ice in the way of the light " + n;
    }
    public static string Finish() { Open(); return AlpLight.Finish(); }
    // shots: "x,y,z,yaw,pitch;..." in metres from the hut, y counted like x and z: tools/slopes/abyss_views.py writes them
    public static string Shoot(string file, string shots, int w, int h, float fov) {
        Open(); var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        if (shots.EndsWith(".txt")) shots = File.ReadAllText(shots).Trim(); var list = shots.Split(';'); int cols = list.Length > 1 ? 2 : 1, rows = (list.Length + cols - 1) / cols; var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w * cols, h * rows, TextureFormat.RGB24, false);
        for (int i = 0; i < list.Length; i++) {
            var q = list[i].Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); go.transform.SetPositionAndRotation(Hub + new Vector3(q[0], q[1], q[2]), Quaternion.Euler(q[4], q[3], 0)); cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), (i % cols) * w, (rows - 1 - i / cols) * h);
        }
        RenderTexture.active = null; tex.Apply(); Directory.CreateDirectory(Path.GetDirectoryName(file)); File.WriteAllBytes(file, tex.EncodeToJPG(88)); UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return file;
    }
    // What the mountain weighs for a headset before the bundle is packed: every mesh and picture it uses, once
    public static string Size() {
        Open(); var util = typeof(UnityEditor.Editor).Assembly.GetType("UnityEditor.TextureUtil").GetMethod("GetStorageMemorySizeLong", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic);
        var all = EditorUtility.CollectDependencies(new UnityEngine.Object[] { World.gameObject }).Where(q => q).Distinct().ToArray(); var maps = LightmapSettings.lightmaps.SelectMany(l => new[] { l.lightmapColor, l.lightmapDir }).Where(q => q).Distinct().ToArray();
        long tex = all.OfType<Texture>().Sum(q => (long)util.Invoke(null, new object[] { q })), lm = maps.Sum(q => (long)util.Invoke(null, new object[] { q })), me = 0; int tris = 0;
        foreach (var m in all.OfType<Mesh>()) { for (int i = 0; i < m.vertexBufferCount; i++) me += (long)m.vertexCount * m.GetVertexBufferStride(i); for (int s = 0; s < m.subMeshCount; s++) { me += m.GetIndexCount(s) * (m.indexFormat == UnityEngine.Rendering.IndexFormat.UInt16 ? 2 : 4); tris += (int)m.GetIndexCount(s) / 3; } }
        return $"target {EditorUserBuildSettings.activeBuildTarget}, meshes {all.OfType<Mesh>().Count()} {me / 1048576f:0.0} MB {tris} triangles, pictures {all.OfType<Texture>().Count()} {tex / 1048576f:0.0} MB, light {maps.Length} {lm / 1048576f:0.0} MB; largest " + string.Join(", ", all.OfType<Texture>().OrderByDescending(q => (long)util.Invoke(null, new object[] { q })).Take(6).Select(q => q.name + " " + q.width + " " + (long)util.Invoke(null, new object[] { q }) / 1048576f));
    }
    // The test riders' lines against the colliders that really stand here (no Play mode): is there ground where the course says so, and does a body meet ice? tools/slopes/abyss_views.py writes the lines
    public static string Ride(string file) {
        Open(); Physics.SyncTransforms(); var o = new System.Text.StringBuilder(); int pts = 0, none = 0, off = 0, inIce = 0; var where = new Dictionary<string, int>(); var per = new SortedDictionary<string, int[]>(); void At(string k) { where.TryGetValue(k, out var c); where[k] = c + 1; }
        foreach (var line in File.ReadAllLines(file).Where(l => l.Length > 9)) { var c = line.Split('|'); var who = c[0].Split(' ')[1]; if (!per.ContainsKey(who)) per[who] = new int[4]; int n0 = none, f0 = off, b0 = inIce, p0 = pts; foreach (var s in c[1].Split(';')) {
            var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1], q[2]); pts++; bool ride = q[3] > .5f; int z = (int)(q[2] / 20) * 20;
            if (ride) { if (!Physics.Raycast(p + Vector3.up * 1.6f, Vector3.down, out var h, 8)) { none++; At("no ground " + z); } else if (Mathf.Abs(h.point.y - p.y) > .6f) { off++; At("off " + z + " " + h.collider.name + " " + (h.point.y - p.y > 0 ? "over" : "under")); } }
            if (Physics.CheckSphere(p + Vector3.up * 1.5f, .5f)) { inIce++; At("body in something " + z + " " + who); }
        } per[who][0] += pts - p0; per[who][1] += none - n0; per[who][2] += off - f0; per[who][3] += inIce - b0; }
        foreach (var k in per) o.Append($"{k.Key}: points {k.Value[0]}, no ground {k.Value[1]}, ground off {k.Value[2]}, body in something {k.Value[3]}\n");
        o.Append($"points {pts}, ridden with no ground {none}, ground more than .6 m off {off}, body in something solid {inIce}\n"); foreach (var k in where.OrderByDescending(k => k.Value).Take(25)) o.Append(k.Key + ": " + k.Value + "\n"); return o.ToString();
    }
    // What a headset would draw along the ways: as AlpCost, for this mountain. No occlusion counted.
    public static string Cost(string views) {
        Open(); var all = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled && r.gameObject.activeInHierarchy).Select(r => { var m = r.GetComponent<MeshFilter>(); return (r, t: m && m.sharedMesh ? Enumerable.Range(0, m.sharedMesh.subMeshCount).Sum(i => (int)m.sharedMesh.GetIndexCount(i) / 3) : 0, root: r.name.Split('_')[0]); }).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size * g.transform.lossyScale.x, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToLookup(x => x.r);
        bool Shown(Renderer r, Vector3 p) { var g = lod[r].ToArray(); return g.Length == 0 || g.Any(x => { float h = x.size / (2 * Vector3.Distance(p, x.at) * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); return h >= x.lo && h < x.hi; }); }
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500; var rows = new List<(int t, int d, string n, string w)>();
        foreach (var s in File.ReadAllText(views).Trim().Split(';')) {
            var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1], q[2]); cam.transform.SetPositionAndRotation(p, Quaternion.Euler(q[4], q[3], 0)); var f = GeometryUtility.CalculateFrustumPlanes(cam);
            var on = all.Where(a => GeometryUtility.TestPlanesAABB(f, a.r.bounds) && Shown(a.r, p)).ToArray(); rows.Add((on.Sum(a => a.t), on.Sum(a => a.r.sharedMaterials.Length), $"x {q[0]:0} z {q[2]:0}", string.Join(" ", on.GroupBy(a => a.root).OrderByDescending(g => g.Sum(a => a.t)).Take(9).Select(g => $"{g.Key} {g.Count()}/{g.Sum(a => a.t) / 1000}k"))));
        }
        UnityEngine.Object.DestroyImmediate(go); var o = new System.Text.StringBuilder($"renderers {all.Length}, views {rows.Count}, median {rows.OrderBy(r => r.t).ElementAt(rows.Count / 2).t / 1000}k tris {rows.OrderBy(r => r.d).ElementAt(rows.Count / 2).d} draws\n"); foreach (var r in rows.OrderByDescending(r => r.t).Take(6)) o.AppendLine($"{r.n}: {r.t / 1000}k tris, {r.d} draws: {r.w}"); foreach (var r in rows.OrderByDescending(r => r.d).Take(2)) o.AppendLine($"most draws {r.n}: {r.d}: {r.w}"); return o.ToString();
    }
}
