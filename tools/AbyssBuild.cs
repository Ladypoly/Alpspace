using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Black Abyss: the ice that tools/slopes/abyss_*.py grew, as meshes with their own light, on top of what AlpBuild and AlpLight do for every mountain.
// Order: AbyssBuild.Import, Place, Setup, AlpLight.Bake, wait for AlpLight.State, Finish, then Shoot and Cost.
public static class AbyssBuild {
    const string D = "Assets/Alpspace/Abyss/", V = "Assets/Alpspace/Village/", B = "output/abyss/bin/", MD = D + "Meshes/", DM = D + "Materials/";
    static Vector3 Hub => AlpBuild.Hub + AlpSlope.Now.At; static Transform World => AlpSlope.Root(AlpSlope.Now).transform;
    public static string Open() { AlpSlope.Use("black_abyss"); var s = AlpStage.Shop(); ftLightmaps.RefreshFull(); return s.path + ", " + Relink(); }
    // a workshop opened again forgets that the far snow borrows the near one's light map: it shows flat and white. The bundle is safe, AlpBundle runs AlpLight.Finish first
    static string Relink() {
        var w = AlpSlope.Root(AlpSlope.Now)?.transform; if (!w || !w.Find("Far")) return "no far snow yet"; int n = 0, lost = 0, dark = 0;
        foreach (Transform sec in w.Find("Far")) { var id = sec.name.Substring(8); var f = sec.Find("FarTerrain_" + id); var q = w.Find("Terrain/Terrain_" + id); if (!f || !q) continue; var a = f.GetComponent<MeshRenderer>(); var b = q.GetComponent<MeshRenderer>(); n++; if (a.lightmapIndex < 0 || a.lightmapIndex > 60000) lost++; a.lightmapIndex = b.lightmapIndex; a.lightmapScaleOffset = b.lightmapScaleOffset; if (b.lightmapIndex < 0 || b.lightmapIndex > 60000) dark++; }
        return $"far snow {n}, had lost its light {lost}, near ground without light {dark}";
    }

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
    // at the end of a hold that only looked: Open hands the light out again, which leaves the workshop marked as changed
    public static string Leave() { var at = Open(); var s = EditorSceneManager.GetActiveScene(); if (!s.path.EndsWith("WorkshopAbyss.unity")) return "not my workshop, nothing saved: " + s.path; EditorSceneManager.SaveScene(s); return $"{at}; saved, changed still {s.isDirty}, LOD bias {QualitySettings.lodBias}"; }
    // Only the far steps of the ice anew, near ice, light and everything placed stay: the meshes keep their places in the file, so nothing has to be put again. They come straight out of the packer and are bent here, once
    public static string Farther() => Swap(new[] { "IceFar_", "IceVery_", "BackFar_" });
    // The same for the near ice after its rims were mended. Its baked shadow on the snow stays the old one
    public static string Nearer() => Swap(new[] { "Ice_", "IceFar_", "IceVery_", "Back_", "BackFar_" });
    static string Swap(string[] which) {
        Open(); var had = Load("Ice").ToDictionary(m => m.name); var bend = Bend.Of(AlpSlope.Now.Dir); int n = 0, tris = 0, before = 0; var log = ""; float far = 0;
        using (var r = new BinaryReader(File.OpenRead(B + "ice.bin"))) for (int k = r.ReadInt32(); k > 0; k--) {
            var name = System.Text.Encoding.ASCII.GetString(r.ReadBytes(r.ReadByte())); int nv = r.ReadInt32(), ni = r.ReadInt32(); var v = r.ReadBytes(nv * 24); var f = new int[ni]; Buffer.BlockCopy(r.ReadBytes(ni * 4), 0, f, 0, ni * 4);
            if (!had.TryGetValue(name, out var old)) { log += " new " + name; continue; } if (!which.Any(w => name.StartsWith(w))) { if (old.vertexCount != nv || old.GetIndexCount(0) != ni) log += " OTHER " + name; continue; }
            var m = new Mesh { name = name }; m.SetVertexBufferParams(nv, IceL); m.SetVertexBufferData(v, 0, 0, v.Length, 0, (MeshUpdateFlags)15); if (nv > 65535) { m.SetIndexBufferParams(ni, IndexFormat.UInt32); m.SetIndexBufferData(f, 0, 0, ni, (MeshUpdateFlags)15); } else { m.SetIndexBufferParams(ni, IndexFormat.UInt16); m.SetIndexBufferData(f.Select(i => (ushort)i).ToArray(), 0, 0, ni, (MeshUpdateFlags)15); }
            m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, ni) { vertexCount = nv }, (MeshUpdateFlags)13); m.RecalculateBounds(); Bend.Shape(m, null, bend); m.RecalculateBounds(); far = Mathf.Max(far, (m.bounds.center - old.bounds.center).magnitude); before += (int)old.GetIndexCount(0) / 3; tris += ni / 3; n++;
            EditorUtility.CopySerialized(m, old); old.name = name; var so = new SerializedObject(old); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(old); UnityEngine.Object.DestroyImmediate(m);
        }
        AssetDatabase.SaveAssets(); return $"ice {n} pieces, triangles {before} -> {tris}, middles moved at most {far:0.0} m;{log}";
    }
    // Is every step of the ice where the near one stands? Its middle, and where it lies once it is bent back
    public static string Together() {
        Open(); var all = Load("Ice").ToDictionary(m => m.name); var bend = Bend.Of(AlpSlope.Now.Dir); var o = "";
        foreach (var m in all.Values) { var id = m.name.Substring(m.name.Length - 2); float mid = -30 + 100 * int.Parse(id), z = bend.Back(m.bounds.center).z; using (var data = MeshUtility.AcquireReadOnlyMeshData(m)) using (var vs = new Unity.Collections.NativeArray<Vector3>(m.vertexCount, Unity.Collections.Allocator.Temp)) { data[0].GetVertices(vs); var lo = Vector3.one * 1e9f; var hi = -lo; foreach (var x in vs) { lo = Vector3.Min(lo, x); hi = Vector3.Max(hi, x); } if ((lo - m.bounds.min).magnitude > 1 || (hi - m.bounds.max).magnitude > 1) o += $" {m.name} corners {lo:0}..{hi:0} but box {m.bounds.min:0}..{m.bounds.max:0};"; } var near = all.TryGetValue((m.name.StartsWith("Back") ? "Back_" : m.name.StartsWith("Mam") ? "Mammoth_" : m.name.StartsWith("Bri") ? "Bridge_" : "Ice_") + id, out var q) ? (q.bounds.center - m.bounds.center).magnitude : 0; if (Mathf.Abs(z - mid) > 90 || near > 45) o += $" {m.name}: z {z:0} for {mid}, from the near one {near:0} m, box {m.bounds.center:0} {m.bounds.size:0};"; }
        return all.Count + " pieces;" + o;
    }
    // what stands in the way of a look: the pieces whose own box the line meets, nearest first
    public static string Who(string shot, float turn, float pitch) {
        Open(); var q = shot.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var ray = new Ray(Hub + new Vector3(q[0], q[1], q[2]), Quaternion.Euler(q[4], q[3], 0) * Quaternion.Euler(pitch, turn, 0) * Vector3.forward);
        return string.Join("; ", UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Select(r => (r, hit: r.bounds.IntersectRay(ray, out var d), d)).Where(x => x.hit && x.d < 80).OrderBy(x => x.r.bounds.size.magnitude).Take(9).Select(x => $"{x.d:0.0} m {x.r.transform.parent?.name}/{x.r.name} {x.r.sharedMaterial?.name} size {x.r.bounds.size:0}"));
    }
    public static string Import() {
        AlpSlope.Use("black_abyss"); var a = AlpBuild.Import(); AlpBuild.Tex(D + "AbyssCups.png", 1024, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "AbyssDeep.png", 1024, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "AbyssGlow.png", 2048, false, false, TextureWrapMode.Clamp, 4);
        return a + ", " + Meshes();
    }
    // The colliders' file came anew: is every collider of the workshop still on its mesh, and how many faces has each lot
    public static string Bodies() {
        AssetDatabase.ImportAsset(D + "AbyssSolid.fbx", ImportAssetOptions.ForceSynchronousImport | ImportAssetOptions.ForceUpdate); Open(); var c = World.GetComponentsInChildren<MeshCollider>(true).Where(x => x.name.StartsWith("Solid_")).ToArray();
        return $"{c.Length} bodies, without a mesh {c.Count(x => !x.sharedMesh)}, not from the file {c.Count(x => x.sharedMesh && !AssetDatabase.GetAssetPath(x.sharedMesh).EndsWith("AbyssSolid.fbx"))}, faces {c.Where(x => x.sharedMesh).Sum(x => (long)x.sharedMesh.GetIndexCount(0) / 3)}, box of the last {c.Last().sharedMesh.bounds}";
    }
    // Meshes swapped inside a file: the graphics card and the colliders keep the old ones until the scene is opened anew. Only when nothing is unsaved
    public static string Anew() {
        AlpSlope.Use("black_abyss"); var s = EditorSceneManager.GetActiveScene(); if (s.isDirty) return "STOP, unsaved: " + s.path; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); EditorUtility.UnloadUnusedAssetsImmediate(true);
        AssetDatabase.ImportAsset(MD + "Ice.asset", ImportAssetOptions.ForceSynchronousImport | ImportAssetOptions.ForceUpdate); return Open();
    }
    // Where the scraps of the floor stood: what does a board meet there? Lines "x,y,z,metre"
    public static string Scraps(string file) {
        Open(); Physics.SyncTransforms(); var o = new SortedDictionary<string, int>(); foreach (var l in File.ReadAllLines(file)) { var q = l.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1], q[2]); var k = Physics.Raycast(p + Vector3.up * .5f, Vector3.down, out var h, .52f, ~0, QueryTriggerInteraction.Ignore) ? h.collider.name + " at " + (int)(q[3] / 50) * 50 : "nothing there any more"; o.TryGetValue(k, out var c); o[k] = c + 1; }
        return string.Join("; ", o.Select(x => x.Value + " " + x.Key));
    }
    // How far is the snow under each rail, right under it and to both sides, and what lies there
    public static string Rails() {
        Open(); Physics.SyncTransforms(); var o = ""; foreach (Transform hold in World.Find("Rails")) { var d = new List<string>(); foreach (var b in hold.GetComponentsInChildren<BoxCollider>()) { var t = b.transform; var side = Vector3.Cross(Vector3.up, t.forward).normalized; d.Add(string.Join("/", new[] { -2f, -1f, 0f, 1f, 2f }.Select(u => { var p = t.position + side * u + Vector3.up * 3; var h = Physics.RaycastAll(p, Vector3.down, 40, ~0, QueryTriggerInteraction.Ignore).Where(x => x.collider.name.StartsWith("Terrain")).OrderBy(x => x.distance).ToArray(); return h.Length > 0 ? (h[0].distance - 3).ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) : "-"; }))); } o += $"{hold.name}: {string.Join("  ", d.Where((x, i) => i % Math.Max(1, d.Count / 7) == 0))}\n"; } return o;
    }
    // The real snow under many places: x y z as floats in, the height of the snow out (-9999: none within 30 m)
    public static string Snow(string from, string to) {
        Open(); Physics.SyncTransforms(); var b = File.ReadAllBytes(from); var f = new float[b.Length / 4]; Buffer.BlockCopy(b, 0, f, 0, b.Length); var o = new float[f.Length / 3]; int none = 0; var ground = World.Find("Terrain").GetComponentsInChildren<MeshCollider>();
        for (int i = 0; i < o.Length; i++) { var p = Hub + new Vector3(f[i * 3], f[i * 3 + 1], f[i * 3 + 2]); float best = -9999; var ray = new Ray(p, Vector3.down); foreach (var c in ground) if (c.bounds.min.x <= p.x && c.bounds.max.x >= p.x && c.bounds.min.z <= p.z && c.bounds.max.z >= p.z && c.Raycast(ray, out var h, 30)) best = Mathf.Max(best, h.point.y - Hub.y); if (best < -9000) none++; o[i] = best; }
        var w = new byte[o.Length * 4]; Buffer.BlockCopy(o, 0, w, 0, w.Length); File.WriteAllBytes(to, w); return $"{o.Length} places, no snow under {none}";
    }
    // The near ice may be read by the edge finder while it looks for edges; afterwards never, it would cost the memory twice
    public static string Readable(bool yes) { int n = 0; foreach (var m in Load("Ice")) { var so = new SerializedObject(m); so.FindProperty("m_IsReadable").boolValue = yes; so.ApplyModifiedPropertiesWithoutUndo(); if (m.isReadable == yes) n++; } if (!yes) AssetDatabase.SaveAssets(); return $"{n} pieces readable: {yes}"; }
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
    static void Red(Transform w) {
        var sign = AlpBuild.Mat(DM, "AbyssProps", "Alpspace/AbyssProp"); foreach (var r in w.GetComponentsInChildren<MeshRenderer>(true)) if (r.name.StartsWith("Props_") || r.name.StartsWith("FarStuff_")) { sign.SetTexture("_MainTex", r.sharedMaterial.GetTexture("_MainTex")); r.sharedMaterial = sign; } EditorUtility.SetDirty(sign); // red stays red in the halls
    }
    // the third act falls under the open sky: the sun's light, not the hall's. After ActBuild.Place
    public static string OpenAir() { int n = 0; foreach (var k in new[] { "Trigger", "Show", "Soft" }) { var m = AssetDatabase.LoadAssetAtPath<Material>(D + "Act/" + k + "C.mat"); if (!m) continue; m.DisableKeyword("_AIR_ABYSS"); m.EnableKeyword("_AIR_NONE"); EditorUtility.SetDirty(m); n++; } AssetDatabase.SaveAssets(); return n + " materials under the open sky"; }
    public static string Signs() { AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); Open(); Red(World); Save(); return "flags and boards have their own light"; }
    public static string Place() {
        Open(); var log = AlpBuild.Place(); var w = World; Free(w); foreach (var n in new[] { "Ice", "Shafts", "Mist", "Basalt", "Lava" }) if (w.Find(n)) UnityEngine.Object.DestroyImmediate(w.Find(n).gameObject);
        foreach (Transform t in w.Find("Terrain")) { var m = t.GetComponent<MeshRenderer>().sharedMaterial; m.shader = Shader.Find("Alpspace/AbyssSnow"); m.SetVector("_GlowAt", new Vector4(44, 4612, 116, -80 + 100 * int.Parse(t.name.Substring(t.name.Length - 2)))); /* the snow is bent, the picture is not: the shader counts from the section's own first metre */ m.SetTexture("_Glow", AssetDatabase.LoadAssetAtPath<Texture2D>(D + "AbyssGlow.png")); EditorUtility.SetDirty(m); }
        var ice = AlpBuild.Mat(DM, "Ice", "Alpspace/AbyssIce", ("_MainTex", D + "AbyssCups.png"), ("_Deep", D + "AbyssDeep.png")); var all = Load("Ice").ToDictionary(m => m.name); var root = new GameObject("Ice").transform; root.SetParent(w, false);
        var over = AlpBuild.Mat(DM, "Bridge", "Alpspace/AbyssSnow", ("_Detail", V + "Detail.png")); over.SetFloat("_Own", 1); foreach (var m in all.Where(q => q.Key.StartsWith("Bridge_"))) { var g = new GameObject("Part_" + m.Key); g.transform.SetParent(root, false); Levels(g, m.Value.bounds.center, (300, new Renderer[] { Put(g.transform, m.Value, over) })); }
        for (int i = 0; i < AlpSlope.Now.N; i++) foreach (var (near, far, to, end) in new[] { ("Ice_", "IceFar_", 112f, i > 3 && i < 13 || i > 27 && i < 45 ? 520f : 800f), ("Back_", "BackFar_", 150f, 1200f) }) {
            var id = i.ToString("00"); if (!all.ContainsKey(near + id) && !all.ContainsKey(far + id)) continue; var g = new GameObject("Part_" + near + id); g.transform.SetParent(root, false);
            var a = all.TryGetValue(near + id, out var ma) ? new Renderer[] { Put(g.transform, ma, ice) } : new Renderer[0]; var b = all.TryGetValue(far + id, out var mb) ? new Renderer[] { Put(g.transform, mb, ice) } : new Renderer[0];
            if (near == "Ice_" && end < 600 && all.TryGetValue("IceVery_" + id, out var mc)) Levels(g, (ma ? ma : mb).bounds.center, (to, a), (235, b), (430, new Renderer[] { Put(g.transform, mc, ice) })); else Levels(g, (ma ? ma : mb).bounds.center, (to, a), (end, b));
        }
        var fur = AlpBuild.Mat(DM, "Mammoth", "Alpspace/AbyssMammoth", ("_Detail", V + "Detail.png")); var awake = AlpBuild.Mat(DM, "MammothAwake", "Alpspace/AbyssMammoth", ("_Detail", V + "Detail.png")); awake.SetFloat("_Awake", 1); // one in the ice, one in the sun
        foreach (var m in all.Where(q => q.Key.StartsWith("Mammoth_"))) { var id = m.Key.Substring(8); var mat = m.Value.bounds.center.z > 3700 ? awake : fur; var g = new GameObject("Part_" + m.Key); g.transform.SetParent(root, false); Levels(g, m.Value.bounds.center, (75, new Renderer[] { Put(g.transform, m.Value, mat) }), (480, all.TryGetValue("MammothFar_" + id, out var mf) ? new Renderer[] { Put(g.transform, mf, mat) } : new Renderer[0])); }
        var sm = AlpBuild.Mat(DM, "Shaft", "Alpspace/AbyssShaft", ("_MainTex", V + "Clouds.png")); foreach (var m in Load("Shafts")) Put(w, m, sm).name = "Shafts"; var mm = AlpBuild.Mat(DM, "Mist", "Alpspace/AbyssMist", ("_MainTex", V + "Clouds.png")); foreach (var m in Load("Mist")) Put(w, m, mm).name = "Mist";
        Red(w); foreach (Transform t in w.Find("Props")) { var r = t.GetComponent<MeshRenderer>(); r.forceMeshLod = 0; EditorUtility.SetDirty(r); } // the edges to grind are in there: what is ridden stays whole, a thinner one shows stripes just ahead of the board
        if (w.Find("AL_SlopeHere")) UnityEngine.Object.DestroyImmediate(w.Find("AL_SlopeHere").gameObject); AlpBuild.Here(w, "AL_AbyssHere"); // the page waits for this name
        Save(); return log + ", ice placed";
    }
    public static string Setup() {
        Open(); var log = AlpLight.Setup(false); var w = World; Free(w); int n = 0;
        foreach (var r in w.Find("Ice").GetComponentsInChildren<MeshRenderer>(true)) if (!r.name.Contains("Far") && !r.name.Contains("Very")) { // the ice throws its shadow and brings its own light
            GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); n++; }
        // AlpLight hangs the lamps where they are on the straight mountain: along the bends with them, once, and a look whether each has snow under it and ice over it
        var bend = Bend.Of(AlpSlope.Now.Dir); int hung = 0; float far = 0; var where = ""; Physics.SyncTransforms();
        foreach (Transform t in GameObject.Find("Light").transform) if (t.name == "Soak") {
            var p = t.position - w.position; var q = bend.At(p); far = Mathf.Max(far, Vector3.Distance(p, q)); t.position = w.position + q; t.name = "SoakBent"; hung++;
            where += $" z{p.z:0}:" + (Physics.Raycast(t.position, Vector3.down, out var d, 80, ~0, QueryTriggerInteraction.Ignore) ? $"{d.distance:0.0}" : "NO SNOW") + "/" + (Physics.Raycast(t.position + Vector3.up * 90, Vector3.down, out var o, 88, ~0, QueryTriggerInteraction.Ignore) ? $"{90 - o.distance:0}" : "open"); }
        // every piece must lie in its own hundred metres once it is bent back: one that was bent twice does not
        var off = w.GetComponentsInChildren<MeshFilter>(true).Where(q => q.sharedMesh && System.Text.RegularExpressions.Regex.IsMatch(q.sharedMesh.name, @"_\d\d$")).Select(q => { var name = q.sharedMesh.name; float mid = -30 + 100 * int.Parse(name.Substring(name.Length - 2)); return (name, d: Mathf.Abs(bend.Back(q.sharedMesh.bounds.center).z - mid)); }).OrderByDescending(q => q.d).ToArray();
        int whole = w.Find("Props").Cast<Transform>().Count(t => t.GetComponent<MeshRenderer>().forceMeshLod == 0); var said = $", bent once {off.Length} pieces, furthest off their place " + string.Join(" ", off.Take(4).Select(q => $"{q.name} {q.d:0}")) + $", props kept whole {whole} of {w.Find("Props").childCount}";
        if (off[0].d > 200) return "STOP, bent twice?" + said;
        Save(); return log + said + ", ice in the way of the light " + n + $", lamps moved along the bends {hung}, up to {far:0} m; snow under / ice over in m" + where;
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
    // the same pictures with the far steps where a headset has them: 97 degrees high, LOD bias 1 there, 2 in this editor
    public static string ShootAs(string file, string shots, int w, int h, float fov, float bias) {
        float had = QualitySettings.lodBias; try { QualitySettings.lodBias = bias * Mathf.Tan(fov * .5f * Mathf.Deg2Rad) / Mathf.Tan(97 * .5f * Mathf.Deg2Rad); return Shoot(file, shots, w, h, fov) + " as with bias " + bias; } finally { QualitySettings.lodBias = had; }
    }
    static float costBias = 1; public static string CostAs(string views, float bias) { costBias = bias; try { return Cost(views) + "bias " + bias + ", the editor's own is " + QualitySettings.lodBias; } finally { costBias = 1; } }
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
        Open(); Physics.SyncTransforms(); var o = new System.Text.StringBuilder(); float far = 0; string farAt = ""; int pts = 0, none = 0, off = 0, inIce = 0; var where = new Dictionary<string, int>(); var per = new SortedDictionary<string, int[]>(); void At(string k) { where.TryGetValue(k, out var c); where[k] = c + 1; }
        foreach (var line in File.ReadAllLines(file).Where(l => l.Length > 9)) { var c = line.Split('|'); var who = c[0].Split(' ')[1]; if (!per.ContainsKey(who)) per[who] = new int[4]; int n0 = none, f0 = off, b0 = inIce, p0 = pts; foreach (var s in c[1].Split(';')) {
            var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1], q[2]); pts++; bool ride = q[3] > .5f; int z = (int)(q[2] / 20) * 20;
            if (ride) { if (!Physics.Raycast(p + Vector3.up * 1.6f, Vector3.down, out var h, 8)) { none++; At("no ground " + z); } else if (Mathf.Abs(h.point.y - p.y) > .6f) { off++; if (Mathf.Abs(h.point.y - p.y) > far) { far = Mathf.Abs(h.point.y - p.y); farAt = "z " + q[2] + " " + who + " " + (h.point.y - p.y) + " on " + h.collider.name; } At("off " + z + " " + h.collider.name + " " + (h.point.y - p.y > 0 ? "over" : "under")); } }
            if (Physics.CheckSphere(p + Vector3.up * 1.5f, .5f)) { inIce++; At("body in something " + z + " " + who); }
        } per[who][0] += pts - p0; per[who][1] += none - n0; per[who][2] += off - f0; per[who][3] += inIce - b0; }
        foreach (var k in per) o.Append($"{k.Key}: points {k.Value[0]}, no ground {k.Value[1]}, ground off {k.Value[2]}, body in something {k.Value[3]}\n");
        o.Append($"points {pts}, ridden with no ground {none}, ground more than .6 m off {off}, body in something solid {inIce}, furthest off {farAt}\n"); foreach (var k in where.OrderByDescending(k => k.Value).Take(25)) o.Append(k.Key + ": " + k.Value + "\n"); return o.ToString();
    }
    // puts every section's point of measure back on its snow, and every group's size to 100 m; the last step without an end, for Sight to find it again
    public static string Even() {
        Open(); var w = World; Physics.SyncTransforms(); int n = 0; foreach (var g in w.GetComponentsInChildren<LODGroup>()) { if (g.name is "Trigger" or "Ring") continue; var l = g.GetLODs(); var at = g.localReferencePoint;
            if (g.name.StartsWith("Section_")) { var c = w.Find("Terrain/Terrain_" + g.name.Substring(8)).GetComponent<MeshCollider>(); at = c.sharedMesh.bounds.center; for (float r = 0; r < 60; r += 10) if (c.Raycast(new Ray(w.position + new Vector3(at.x + r, 900, at.z), Vector3.down), out var hit, 3000)) { at = hit.point - w.position; break; } l[^1].screenRelativeTransitionHeight = 0; }
            g.SetLODs(l); g.localReferencePoint = at; g.size = 100 / Mathf.Max(g.transform.lossyScale.x, .001f); EditorUtility.SetDirty(g); n++; } Save(); return n + " groups measure from their snow again";
    }
    // How far away each part can be seen at all from where riders go (the mountain folds, most of it stands behind its own walls), and nothing is drawn further than that. After Place, the bend and Finish.
    // rides: abyss_views.py <file> lines. Every part painted in a colour of its own, a cube of pictures every step metres
    public static string Sight(string rides, int step) {
        Open(); var w = World; var groups = w.GetComponentsInChildren<LODGroup>().ToArray(); var far = new float[groups.Length]; var was = new List<(Renderer r, Material[] m)>(); var ids = new Dictionary<Renderer, int>(); for (int i = 0; i < groups.Length; i++) foreach (var l in groups[i].GetLODs()) foreach (var r in l.renderers) if (r) ids[r] = i;
        var paint = Shader.Find("Universal Render Pipeline/Unlit"); var mats = Enumerable.Range(0, groups.Length + 1).Select(i => { var m = new Material(paint) { hideFlags = HideFlags.HideAndDontSave }; m.SetColor("_BaseColor", ((Color)new Color32((byte)(i % 16 * 16 + 8), (byte)(i / 16 % 16 * 16 + 8), (byte)(i / 256 * 16 + 8), 255)).gamma); m.SetFloat("_Cull", 0); return m; }).ToArray();
        var hide = new List<Renderer>(); bool fog = RenderSettings.fog; RenderSettings.fog = false; int N = 160; var rt = new RenderTexture(N, N, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); var tex = new Texture2D(N, N, TextureFormat.RGBA32, false, true); var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; int shots = 0, odd = 0;
        try {
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled)) { if (r.name == "Mist" || r.name == "Shafts" || !(r is MeshRenderer)) { r.enabled = false; hide.Add(r); continue; } was.Add((r, r.sharedMaterials)); r.sharedMaterials = Enumerable.Repeat(mats[ids.TryGetValue(r, out var i) ? i : groups.Length], r.sharedMaterials.Length).ToArray(); }
            var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 90; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 6000; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.white; cam.allowHDR = false; cam.allowMSAA = false; cam.targetTexture = rt;
            foreach (var line in File.ReadAllLines(rides)) { var last = Vector3.one * 1e6f; foreach (var s in line.Split('|')[1].Split(';')) {
                var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1] + 2.2f, q[2]); if ((p - last).magnitude < step) continue; last = p;
                for (int f = 0; f < 4; f++) {
                    cam.transform.SetPositionAndRotation(p, Quaternion.Euler(8, f * 90, 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, N, N), 0, 0); RenderTexture.active = null; shots++; var seen = new Dictionary<int, int>();
                    var px = tex.GetPixels32(); for (int e = N; e < px.Length; e++) { var c = px[e]; if (e % N == 0 || c.r == 255 && c.g == 255 && c.b == 255) continue; bool Same(Color32 z) => z.r == c.r && z.g == c.g && z.b == c.b; if (!Same(px[e - 1]) || !Same(px[e - N])) continue; /* an edge between two colours looks like a third */ int k = c.r / 16 + c.g / 16 * 16 + c.b / 16 * 256; if (k > groups.Length) { odd++; continue; } seen[k] = seen.TryGetValue(k, out var n) ? n + 1 : 1; }
                    foreach (var k in seen) if (k.Key < groups.Length) far[k.Key] = Mathf.Max(far[k.Key], Vector3.Distance(p, groups[k.Key].transform.TransformPoint(groups[k.Key].localReferencePoint)));
                } } }
        } finally { foreach (var (r, m) in was) r.sharedMaterials = m; foreach (var r in hide) r.enabled = true; RenderSettings.fog = fog; foreach (var m in mats) UnityEngine.Object.DestroyImmediate(m); UnityEngine.Object.DestroyImmediate(go); rt.Release(); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); }
        var o = new System.Text.StringBuilder($"pictures {shots}, odd colours {odd}, parts {groups.Length}; seen to: "); int cut = 0;
        for (int i = 0; i < groups.Length; i++) {
            float end = Mathf.Max(far[i] * 1.06f + 60, 320), lo = 100 / (2 * end * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); var l = groups[i].GetLODs().ToList(); if (l[^1].screenRelativeTransitionHeight >= lo) continue; cut++;
            while (l.Count > 1 && l[^2].screenRelativeTransitionHeight <= lo * 1.001f) { foreach (var r in l[^1].renderers) if (r && !l.Take(l.Count - 1).Any(q => q.renderers.Contains(r))) r.gameObject.SetActive(false); /* in no step any more it would always be drawn */ l.RemoveAt(l.Count - 1); } var z = l[^1]; z.screenRelativeTransitionHeight = lo; l[^1] = z; var (at, size) = (groups[i].localReferencePoint, groups[i].size); groups[i].SetLODs(l.ToArray()); groups[i].localReferencePoint = at; groups[i].size = size; /* SetLODs measures both anew */ EditorUtility.SetDirty(groups[i]); o.Append(groups[i].name + " " + (int)far[i] + ", ");
        }
        Save(); return o.Append("cut " + cut).ToString();
    }
    // What a headset would draw along the ways: as AlpCost, for this mountain. No occlusion counted.
    public static string Cost(string views) {
        Open(); var all = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled && r.gameObject.activeInHierarchy).Select(r => { var m = r.GetComponent<MeshFilter>(); return (r, t: m && m.sharedMesh ? Enumerable.Range(0, m.sharedMesh.subMeshCount).Sum(i => (int)m.sharedMesh.GetIndexCount(i) / 3) : 0, root: r.name.Split('_')[0]); }).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size * g.transform.lossyScale.x, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToLookup(x => x.r);
        bool Shown(Renderer r, Vector3 p) { var g = lod[r].ToArray(); return g.Length == 0 || g.Any(x => { float h = costBias * x.size / (2 * Vector3.Distance(p, x.at) * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); return h >= x.lo && h < x.hi; }); }
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500; var rows = new List<(int t, int d, string n, string w)>();
        foreach (var s in File.ReadAllText(views).Trim().Split(';')) {
            var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Hub + new Vector3(q[0], q[1], q[2]); cam.transform.SetPositionAndRotation(p, Quaternion.Euler(q[4], q[3], 0)); var f = GeometryUtility.CalculateFrustumPlanes(cam);
            var on = all.Where(a => GeometryUtility.TestPlanesAABB(f, a.r.bounds) && Shown(a.r, p)).ToArray(); rows.Add((on.Sum(a => a.t), on.Sum(a => a.r.sharedMaterials.Length), $"x {q[0]:0} z {q[2]:0}", string.Join(" ", on.GroupBy(a => a.root).OrderByDescending(g => g.Sum(a => a.t)).Take(9).Select(g => $"{g.Key} {g.Count()}/{g.Sum(a => a.t) / 1000}k"))));
        }
        UnityEngine.Object.DestroyImmediate(go); var o = new System.Text.StringBuilder($"renderers {all.Length}, views {rows.Count}, median {rows.OrderBy(r => r.t).ElementAt(rows.Count / 2).t / 1000}k tris {rows.OrderBy(r => r.d).ElementAt(rows.Count / 2).d} draws\n"); foreach (var r in rows.OrderByDescending(r => r.t).Take(6)) o.AppendLine($"{r.n}: {r.t / 1000}k tris, {r.d} draws: {r.w}"); foreach (var r in rows.OrderByDescending(r => r.d).Take(2)) o.AppendLine($"most draws {r.n}: {r.d}: {r.w}"); return o.ToString();
    }
}
