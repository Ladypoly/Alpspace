using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Dragon's Rest: what only this mountain needs in Unity. bash tools/dragon.sh, then output/dragon/DragonAll.cs: DragonBuild.Import, Place, Light, AlpLight.Bake, (wait), DragonBuild.Finish, Shots, Cost, Ride, Weight.
public static class DragonBuild {
    const string D = "Assets/Alpspace/Dragon/", V = "Assets/Alpspace/Village/", DM = D + "Materials/", P = D + "Dragon", L = D + "Light/"; static Vector3 At => new Vector3(0, 2560, -1250) + AlpSlope.Now.At; const int N = 19; const float Mist = -668;
    static readonly Vector3 Sun = new Vector3(-.669f, .208f, .7135f).normalized; static readonly System.Globalization.CultureInfo C = System.Globalization.CultureInfo.InvariantCulture;
    public static string Open() { AlpSlope.Use("dragon_rest"); var s = AlpStage.Shop(); ftLightmaps.RefreshFull(); return s.path + " roots " + string.Join(", ", s.GetRootGameObjects().Select(g => g.name)) + " maps " + LightmapSettings.lightmaps.Length; }
    // the models are bent when they come in (Assets/Alpspace/Editor/Bend.cs); what is made here takes the same way, so AlpBend finds nothing left to do
    static Bend way; static Vector3 B(Vector3 p) { way ??= Bend.Of(D); return way == null ? p : way.At(p); } static float Turn(Vector3 p) { way ??= Bend.Of(D); return way == null ? 0 : way.Yaw(p); }
    static void Bent(Transform rails) { if (!File.Exists(Bend.File(D))) return; var json = File.ReadAllText(Bend.File(D)); var hash = Hash128.Compute(json).ToString().Substring(0, 8); Directory.CreateDirectory("tools/bends"); File.WriteAllText("tools/bends/" + hash + ".json", json); new GameObject("Bent " + hash).transform.SetParent(rails, false); }
    static Mesh[] All(string kind) => AssetDatabase.LoadAllAssetsAtPath(P + kind + ".fbx").OfType<Mesh>().OrderBy(m => m.name).ToArray();
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AssetDatabase.StartAssetEditing();
        try {
            foreach (var f in Directory.GetFiles(D, "Terrain_*.png")) AlpBuild.Tex(f.Replace('\\', '/'), 1024, true, true, TextureWrapMode.Clamp, 8);
            AlpBuild.Tex(D + "Trim.png", 2048, true, true, TextureWrapMode.Repeat); AlpBuild.Tex(D + "Bone.png", 2048, true, true, TextureWrapMode.Repeat, 6); AlpBuild.Tex(D + "BoneN.png", 2048, false, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "Skin.png", 1024, false, true, TextureWrapMode.Repeat, 6); AlpBuild.Tex(D + "DragonSky.png", 4096, true, false, TextureWrapMode.Repeat, 5);
            foreach (var k in new[] { "Terrain", "Sea" }) AlpBuild.Model(P + k + ".fbx", true); foreach (var k in new[] { "Rocks", "RocksFar", "Props", "Trees", "Far", "Bones", "BonesFar", "Cloth", "Heart" }) AlpBuild.Model(P + k + ".fbx", false);
            AlpBuild.Model(P + "Solid.fbx", true, ModelImporterNormals.None);
        } finally { AssetDatabase.StopAssetEditing(); }
        return "imported; shaders with errors: " + Faults();
    }
    public static string Faults() { AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); return string.Join(" ", Directory.GetFiles(D, "*.shader").Select(f => AssetDatabase.LoadAssetAtPath<Shader>(f.Replace('\\', '/'))).Where(s => ShaderUtil.ShaderHasError(s)).SelectMany(s => ShaderUtil.GetShaderMessages(s).Take(3).Select(m => s.name + ": " + m.message + " line " + m.line))); }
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
    static void Swap3(GameObject on, Vector3 at, float near, float lowFrom, Renderer[] full, Renderer[] far, Renderer[] low) {
        var l = on.GetComponent<LODGroup>(); if (!l) l = on.AddComponent<LODGroup>(); float S(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); l.fadeMode = LODFadeMode.None;
        l.SetLODs(new[] { new LOD(S(near), full), new LOD(S(lowFrom), far), new LOD(0, low) }); l.localReferencePoint = at; l.size = 100;
    }
    // the page waits for this name before it takes anyone there; the other one belongs to the Village Run
    static void Mark(Transform w) { var old = w.Find("AL_SlopeHere"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); AlpBuild.Here(w, AlpSlope.Now.Marker); }
    public static string Finish() { Open(); var log = AlpLight.Finish(); return log + "; " + Dress(); }
    // the light on the far bones: each point takes it from the nearest near ones that look the same way; what the bone itself knows (ridge, moss, sky, heart) moves to the second coordinates
    static int Dye(Transform w, string id, Dictionary<int, AlpLight.Picture> read) {
        var near = w.Find("Bones/Bones_" + id); if (!near) return 0; var r = near.GetComponent<MeshRenderer>(); var maps = LightmapSettings.lightmaps; bool lit = r.lightmapIndex >= 0 && r.lightmapIndex < maps.Length; AlpLight.Picture pic = null; var st = r.lightmapScaleOffset;
        if (lit && !read.TryGetValue(r.lightmapIndex, out pic)) read[r.lightmapIndex] = pic = AlpLight.Read(AssetDatabase.GetAssetPath(maps[r.lightmapIndex].lightmapColor));
        var from = near.GetComponent<MeshFilter>().sharedMesh; Vector3[] a = from.vertices, an = from.normals; var uv = from.uv2; const float Side = 3f; Vector3Int Cell(Vector3 z) => Vector3Int.FloorToInt(z / Side); var cells = new Dictionary<Vector3Int, List<int>>();
        if (lit) for (int k = 0; k < a.Length; k++) { var c = Cell(a[k]); if (!cells.TryGetValue(c, out var li)) cells[c] = li = new List<int>(); li.Add(k); }
        int n = 0; foreach (var name in new[] { "FarBones_", "LowBones_" }) { var t = w.Find("Far/Section_" + id + "/" + name + id); if (!t) continue; var m = t.GetComponent<MeshFilter>().sharedMesh; var src = (name == "FarBones_" ? All("BonesFar") : All("Far")).First(q => q.name == name + id); Vector3[] b = src.vertices, bn = src.normals; var own = src.colors; var o = new Color[b.Length];
            for (int k = 0; k < b.Length; k++) { var total = Color.black; float sum = 0; var c0 = Cell(b[k]);
                if (lit) for (int R = 1; R <= 3 && sum <= 0; R++) for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) if (cells.TryGetValue(c0 + new Vector3Int(x, y, z), out var li)) foreach (var e in li) { float d = (a[e] - b[k]).sqrMagnitude, f = Vector3.Dot(an[e], bn[k]); if (f < .3f || d > 25 * R) continue; float g = f * f / (d + .08f); total += pic.At(new Vector2(uv[e].x * st.x + st.z, uv[e].y * st.y + st.w)) * g; sum += g; }
                float s = Mathf.Max(0, Vector3.Dot(bn[k], Sun)), q2 = .75f + .35f * bn[k].y; var l = sum > 0 ? total / sum : new Color(1.62f * s + .175f * q2, .98f * s + .18f * q2, .58f * s + .425f * q2); o[k] = new Color(l.r / 1.5f, l.g / 1.5f, l.b / 1.5f, 1); }
            m.SetColors(o.Select(z => (Color32)z).ToArray()); m.SetUVs(1, own.Select(z => new Vector4(z.r, z.g, z.b, z.a)).ToList()); EditorUtility.SetDirty(m); n++; }
        return n;
    }
    public static string Dress() {
        Open(); var world = AlpSlope.Root(AlpSlope.Now); var w = world.transform; int n = 0, b = 0; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); var read = new Dictionary<int, AlpLight.Picture>();
        Mark(w); foreach (var r in w.Find("Far").GetComponentsInChildren<MeshRenderer>(true)) if (r.name.StartsWith("LowTerrain_")) { var from = w.Find("Terrain/" + r.name.Substring(3)).GetComponent<MeshRenderer>(); r.lightmapIndex = from.lightmapIndex; r.lightmapScaleOffset = from.lightmapScaleOffset; if (from.lightmapIndex >= 0 && from.lightmapIndex < 60000) n++; }
        for (int i = 0; i < N; i++) b += Dye(w, i.ToString("00"), read);
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "lowest ground lit " + n + ", far bones " + b;
    }
    // light that falls between the ribs: from places inside the chest that the sun reaches while bone right beside them keeps it off
    static List<(Vector3 a, Vector3 b, float w)> Shafts(Transform w) {
        var made = new List<Collider>(); var o = new List<(Vector3, Vector3, float)>(); var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(p => B(new Vector3((float)p[0], (float)p[1], (float)p[2]))).ToArray();
        try { foreach (Transform t in w.Find("Bones")) { var c = t.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; made.Add(c); } Physics.SyncTransforms(); var seen = new HashSet<Collider>(made); var s0 = Vector3.Cross(Sun, Vector3.up).normalized;
            bool Shade(Vector3 p, out float d) { d = 0; foreach (var h in Physics.RaycastAll(p + w.position, Sun, 90)) if (seen.Contains(h.collider)) { d = h.distance; return true; } return false; }
            var rnd = new System.Random(5); float R() => (float)rnd.NextDouble();
            for (int tries = 0; tries < 6000 && o.Count < 34; tries++) { int at = line.Length * 650 / 1750 + (int)(line.Length * 330 / 1750f * R()); var m = line[at]; var ahead = (line[at + 1] - m).normalized; var p = m + Vector3.Cross(Vector3.up, ahead) * ((R() - .5f) * 34) + Vector3.up * (1 + 9 * R()) + ahead * (5 * R()); if (Shade(p, out _)) continue; float wide = 1.0f + 1.5f * R(); if (!Shade(p + s0 * (wide + 1.6f), out var d1) || !Shade(p - s0 * (wide + 1.6f), out var d2)) continue;
                float up = Mathf.Min(Mathf.Min(d1, d2) + 2, 34); if (up < 7) continue; var a = p + Sun * up; var b = Physics.Raycast(p + w.position, -Sun, out var g, 40, 1 << 14) ? g.point - w.position : p - Sun * 24; if (o.Any(q => (Vector3.Cross(q.Item1 - a, Sun)).magnitude < 5)) continue; o.Add((a, b, wide)); }
        } finally { foreach (var c in made) UnityEngine.Object.DestroyImmediate(c); } return o;
    }
    // does the evening sun reach the skin of the wings, now that everything lies in its bends: colour r
    static void Lamp(Transform w) {
        var made = new List<Collider>(); try { foreach (var kind in new[] { "Bones", "Rocks" }) foreach (Transform t in w.Find(kind)) { var c = t.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; made.Add(c); } Physics.SyncTransforms(); var seen = new HashSet<Collider>(made); foreach (Transform t in w.Find("Terrain")) seen.Add(t.GetComponent<Collider>());
            foreach (Transform t in w.Find("Cloth")) { var m = t.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var n = m.normals; var c = m.colors; for (int i = 0; i < v.Length; i++) { int free = 0; foreach (var e in new[] { Vector3.zero, Vector3.up * .8f, Vector3.down * .8f }) { var from = w.position + v[i] + e + Sun * 1.6f; if (!Physics.RaycastAll(from, Sun, 500).Any(h => seen.Contains(h.collider))) free++; } c[i].r = free / 3f; } m.colors = c; EditorUtility.SetDirty(m); }
        } finally { foreach (var c in made) UnityEngine.Object.DestroyImmediate(c); }
    }
    public static string Place() {
        AlpSlope.Use("dragon_rest"); var s = AlpStage.Shop(); var world = AlpSlope.Root(AlpSlope.Now); if (!world) world = new GameObject(AlpSlope.Now.Name, typeof(BS.BSBakedLighting)); if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var w = world.transform; w.position = At; foreach (var t in w.Cast<Transform>().ToArray()) UnityEngine.Object.DestroyImmediate(t.gameObject); AlpBuild.Air(); var det = V + "Detail.png"; var clouds = V + "Clouds.png";
        var rock = AlpBuild.Mat(DM, "Rock", "Alpspace/DragonRock", ("_MainTex", V + "Crag.png"), ("_Shape", V + "CragN.png")); var prop = AlpBuild.Mat(DM, "Props", "Alpspace/DragonProp", ("_MainTex", D + "Trim.png")); prop.SetFloat("_Bright", 1.5f); var tree = AlpBuild.Mat(DM, "Trees", "Alpspace/DragonTree", ("_MainTex", V + "Trees.png"));
        Material Bone(string name, float far) { var m = AlpBuild.Mat(DM, name, "Alpspace/DragonBone", ("_MainTex", D + "Bone.png"), ("_Shape", D + "BoneN.png"), ("_Detail", det)); m.SetFloat("_Far", far); return m; } var bone = Bone("Bone", 0); var boneFar = Bone("BoneFar", 1);
        var skin = AlpBuild.Mat(DM, "Skin", "Alpspace/DragonSkin", ("_MainTex", D + "Skin.png")); var heart = AlpBuild.Mat(DM, "Heart", "Alpspace/DragonHeart"); var sky = AlpBuild.Mat(DM, "Evening", "Alpspace/DragonSky", ("_MainTex", D + "DragonSky.png"), ("_Clouds", clouds)); var mist = AlpBuild.Mat(DM, "Mist", "Alpspace/DragonMist", ("_Clouds", clouds)); var land = AlpBuild.Mat(DM, "Land", "Alpspace/DragonLand", ("_Detail", det), ("_Rock", V + "Crag.png")); land.SetFloat("_Mist", At.y + Mist);
        Material Drift(string name, float kind) { var m = AlpBuild.Mat(DM, name, "Alpspace/DragonAir", ("_Clouds", clouds)); m.SetFloat("_Kind", kind); return m; }
        long tris = 0; Material Of(string kind, string n) => kind == "Rocks" ? rock : kind == "Props" ? prop : kind == "Trees" ? tree : kind == "Bones" ? bone : kind == "Cloth" ? skin : kind == "Heart" ? heart : AlpBuild.Mat(DM, n, "Alpspace/DragonGround", ("_MainTex", D + n + ".png"), ("_Detail", det));
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Trees", "Bones", "Cloth", "Heart", "Solid" }) { var root = Fresh(w, kind);
            foreach (var m in All(kind)) { GameObject g; if (kind == "Solid") { g = new GameObject(m.name); g.transform.SetParent(root, false); } else { tris += m.GetIndexCount(0) / 3; g = Put(root, kind == "Cloth" ? Lit(m) : m, Of(kind, m.name)).gameObject; if (kind != "Cloth" && kind != "Heart" && kind != "Trees") GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic); }
                if (kind == "Terrain" || kind == "Solid") { g.layer = 14; g.AddComponent<MeshCollider>().sharedMesh = m; } } }
        Physics.SyncTransforms(); var far = All("Far").Concat(All("RocksFar")).Concat(All("BonesFar")).ToDictionary(m => m.name); var fr = Fresh(w, "Far"); Renderer Old(string kind, string n) { var t = w.Find(kind + "/" + kind + "_" + n); return t ? t.GetComponent<Renderer>() : null; } var none = new Dictionary<int, AlpLight.Picture>();
        for (int i = 0; i < N; i++) { var id = i.ToString("00"); var g = Fresh(fr, "Section_" + id); var ground = Old("Terrain", id); var low = new Dictionary<string, Renderer>();
            foreach (var n in new[] { "FarTerrain_", "FarRocks_", "FarStuff_", "FarBones_", "LowTerrain_", "LowBones_" }) if (far.TryGetValue(n + id, out var m)) low[n] = Put(g, n.EndsWith("Terrain_") ? m : Lit(m), n.EndsWith("Terrain_") ? ground.sharedMaterial : n == "FarRocks_" ? rock : n.EndsWith("Bones_") ? boneFar : prop);
            var c = ground.GetComponent<MeshFilter>().sharedMesh.bounds.center; if (ground.GetComponent<MeshCollider>().Raycast(new Ray(w.position + new Vector3(c.x, 900, c.z), Vector3.down), out var hit, 3000)) c.y = hit.point.y - w.position.y;
            Renderer[] Few(params Renderer[] q) => q.Where(r => r).ToArray(); Renderer Low(string n) => low.TryGetValue(n, out var r) ? r : null;
            Swap3(g.gameObject, c, 170, 400, Few(ground, Old("Rocks", id)), Few(Low("FarTerrain_"), Low("FarRocks_")), Few(Low("LowTerrain_"))); var a = Old("Bones", id); if (a) Swap3(a.gameObject, a.GetComponent<MeshFilter>().sharedMesh.bounds.center, i >= 7 && i <= 9 ? 92 : 125, i == 14 ? 520 : 380, Few(a), Few(Low("FarBones_")), Few(Low("LowBones_")));
            a = Old("Props", id); if (a) Swap(a.gameObject, c, i >= 16 ? 120 : 140, Few(a), Few(Low("FarStuff_")), i >= 14 ? 0 : 600); a = Old("Trees", id); if (a) Swap(a.gameObject, c, 800, Few(a), null); a = Old("Cloth", id); if (a) Swap(a.gameObject, a.GetComponent<MeshFilter>().sharedMesh.bounds.center, 1000, Few(a), null); Dye(w, id, none);
        }
        var air = Fresh(w, "Air"); var rnd = new System.Random(4); float R() => (float)rnd.NextDouble();
        Put(air, Dots("Drive", Enumerable.Range(0, 150).Select(i => new Vector3(R(), R(), R())).ToArray(), i => Vector2.zero, i => new Color(R(), 0, R(), 1), new Bounds(new Vector3(0, -280, 850), new Vector3(1200, 1600, 3200))), Drift("Drive", 1));
        { var at = JArr(File.ReadAllText(D + "smoke.json").Replace("[", "").Replace("]", "")); var v = new List<Vector3>(); for (int i = 0; i + 2 < at.Length; i += 3) for (int k = 0; k < 9; k++) v.Add(B(new Vector3(at[i], at[i + 1], at[i + 2]))); var m = Dots("Smoke", v, i => new Vector2(i % 9 / 9f, i / 9 * .137f), i => Color.white, null); var q = m.bounds; q.Expand(30); m.bounds = q; var r = Put(air, m, Drift("Smoke", 4)); Swap(r.gameObject, m.bounds.center, 420, new Renderer[] { r }, null); }
        Lamp(w); var rays = Shafts(w); if (rays.Count > 0) { var m = Own("Shafts"); var v = new List<Vector3>(); var nn = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
          foreach (var (a0, b0, wide) in rays) { var d = (b0 - a0).normalized; var s0 = Vector3.Cross(d, Vector3.up).normalized; var s1 = Vector3.Cross(d, s0);
            foreach (var (side, face2) in new[] { (s0, s1), (s1, s0) }) for (int k = 0; k <= 4; k++) { float x = k / 4f; int z = v.Count; foreach (var e in new[] { -1, 1 }) { v.Add(Vector3.Lerp(a0, b0, x) + side * (e * wide * (1 + .25f * x))); nn.Add(face2); uv.Add(new Vector2(x, e)); } if (k < 4) t.AddRange(new[] { z, z + 1, z + 3, z, z + 3, z + 2 }); } }
          m.SetVertices(v); m.SetNormals(nn); m.SetUVs(0, uv); m.SetUVs(1, uv); m.SetTriangles(t, 0); m.RecalculateBounds(); var r3 = Put(air, m, Drift("Shafts", 3)); Swap(r3.gameObject, m.bounds.center, 330, new Renderer[] { r3 }, null); }
        var back = Fresh(w, "Backdrop"); foreach (var from in All("Sea")) { var m = Own(from.name); m.CombineMeshes(new[] { new CombineInstance { mesh = from, transform = Matrix4x4.identity } }, true, false); m.RecalculateBounds(); var q2 = m.bounds; /* the shaders draw what lies too far off nearer by: the camera must not leave it out */
            if (m.name == "Dome") q2 = new Bounds(new Vector3(0, -280, 850), new Vector3(2400, 2400, 3200)); else foreach (var z in new[] { 100f, 1000f, 1650f }) q2.Encapsulate(new Vector3(0, -.35f * z, z)); m.bounds = q2; tris += m.GetIndexCount(0) / 3; Put(back, m, m.name == "Dome" ? sky : m.name == "Flank" ? land : mist); }
        var rails = Fresh(w, "Rails"); foreach (var r in Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["rails"]) { var p = r["points"].Select(q => B(new Vector3((float)q[0], (float)q[1], (float)q[2]))).ToArray(); var h = Fresh(rails, (string)r["id"]);
            for (int i = 0; i + 1 < p.Length; i++) { var g = new GameObject("s" + i) { layer = 7 }; g.transform.SetParent(h, false); g.transform.localPosition = (p[i] + p[i + 1]) / 2; g.transform.localRotation = Quaternion.LookRotation(p[i + 1] - p[i]); var x = g.AddComponent<BoxCollider>(); x.isTrigger = true; x.size = new Vector3(.3f, .25f, (p[i + 1] - p[i]).magnitude + .1f); } }
        Bent(rails); Mark(w); PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, AlpStage.ShopPath); return "placed, triangles " + tris;
    }
    static float[] JArr(string s) => s.Trim('[', ']', ' ', '\n').Split(',').Select(q => float.Parse(q, C)).ToArray();
    // --- light, a draft: a low orange sun, violet from all sides, green round the heart and where the lanterns hang, warm windows
    static BakeryLightmapGroup Group(string name, int size, BakeryLightmapGroup.ftLMGroupMode mode) {
        var p = L + "Groups/" + name + ".asset"; var g = AssetDatabase.LoadAssetAtPath<BakeryLightmapGroup>(p); if (!g) { g = ScriptableObject.CreateInstance<BakeryLightmapGroup>(); AssetDatabase.CreateAsset(g, p); }
        g.resolution = size; g.mode = mode; g.bitmask = 1; g.renderDirMode = BakeryLightmapGroup.RenderDirMode.Auto; g.renderMode = BakeryLightmapGroup.RenderMode.Auto; EditorUtility.SetDirty(g); return g;
    }
    static void Catch(MeshRenderer r, BakeryLightmapGroup g) {
        GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps;
        var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 1; so.ApplyModifiedPropertiesWithoutUndo(); var s = r.GetComponent<BakeryLightmapGroupSelector>(); if (!s) s = r.gameObject.AddComponent<BakeryLightmapGroupSelector>(); s.lmgroupAsset = g;
    }
    public static string Light() {
        AlpSlope.Use("dragon_rest"); AlpStage.Shop(); Directory.CreateDirectory(L + "Groups"); AssetDatabase.Refresh(); var world = AlpSlope.Root(AlpSlope.Now); var w = world.transform; int n = 0; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Bones" }) foreach (Transform t in w.Find(kind)) { var id = t.name.Substring(t.name.Length - 2); n++; int size = t.GetComponent<MeshFilter>().sharedMesh.vertexCount;
            Catch(t.GetComponent<MeshRenderer>(), kind == "Terrain" ? Group("Ground_" + id, 512, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Bones" ? Group("Bones_" + id, size > 18000 ? 1024 : 512, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : kind == "Props" && size > 9000 ? Group("Signs_" + id, 1024, BakeryLightmapGroup.ftLMGroupMode.OriginalUV) : Group("Stands_" + id, 512, BakeryLightmapGroup.ftLMGroupMode.PackAtlas)); }
        foreach (var kind in new[] { "Cloth", "Trees" }) foreach (Transform t in w.Find(kind)) { GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.ContributeGI); var r = t.GetComponent<MeshRenderer>(); r.shadowCastingMode = ShadowCastingMode.TwoSided; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); } // only shadows
        var old = GameObject.Find("Light"); if (old) UnityEngine.Object.DestroyImmediate(old); var root = new GameObject("Light").transform;
        var sun = new GameObject("Sun").AddComponent<BakeryDirectLight>(); sun.transform.SetParent(root); sun.transform.rotation = Quaternion.LookRotation(-Sun); sun.color = new Color(1, .605f, .358f).gamma; sun.intensity = 1.62f; sun.indirectIntensity = 1.1f; sun.shadowSpread = .02f; sun.samples = 6;
        var sky = new GameObject("Sky").AddComponent<BakerySkyLight>(); sky.transform.SetParent(root); sky.color = new Color(.41f, .425f, 1f).gamma; sky.intensity = .46f; sky.samples = 12; sky.hemispherical = false;
        foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText(D + "lamps.json"))) { var o = new GameObject("Lamp").AddComponent<BakeryPointLight>(); o.transform.SetParent(root); o.transform.position = w.position + B(new Vector3((float)q[0], (float)q[1], (float)q[2])); bool warm = (int)q[5] == 2; o.color = (warm ? new Color(1, .62f, .30f) : new Color(.20f, 1f, .62f)).gamma; o.intensity = (float)q[3] * (warm ? .11f : .9f); o.cutoff = (float)q[4]; o.shadowSpread = 1.5f; o.realisticFalloff = false; o.samples = 8; o.indirectIntensity = 1; }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); BakerySettingsGuard.Final = false; return "draft ready to bake, renderers " + n + ", lamps " + (root.childCount - 2);
    }
    // a file of lines "name x y z yaw pitch": course metres, y given, one picture each
    public static string Shots(string list, string outDir, int w, int h, float fov) {
        Open(); Directory.CreateDirectory(outDir); var rows = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).Select(l => l.Split(' ')).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w, h, TextureFormat.RGB24, false); cam.targetTexture = rt;
        foreach (var q in rows) { float F(int i) => float.Parse(q[i], C); var p0 = new Vector3(F(1), F(2), F(3)); go.transform.SetPositionAndRotation(At + B(p0), Quaternion.Euler(F(5), F(4) + Turn(p0), 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); File.WriteAllBytes(outDir + "/" + q[0] + ".jpg", tex.EncodeToJPG(90)); }
        RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return rows.Length + " pictures";
    }
    // what a Quest 2 sized view would be sent: down the line and down every way, and looking round
    public static string Cost() {
        Open(); var all = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled).Select(r => (r, b: r.bounds, t: (int)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3)).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToDictionary(x => x.r);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!lod.TryGetValue(a.r, out var x)) return true; float h = x.size / (2 * Vector3.Distance(p, x.at) * tan); return h >= x.lo && h < x.hi; }).ToArray(); rows.Add((on.Sum(a => a.t), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.transform.parent.name.StartsWith("Section") ? "Far" : a.r.transform.parent.name).OrderByDescending(g => g.Sum(a => a.t)).Select(g => $"{g.Key} {g.Sum(a => a.t) / 1000f:0.0}k in {g.Count()}")))); }
        var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(p => B(new Vector3((float)p[0], (float)p[1], (float)p[2]))).ToArray();
        for (int i = 0; i + 6 < line.Length; i += 8) { var p = At + line[i] + Vector3.up * 1.6f; See(p, Quaternion.LookRotation(line[i + 6] - line[i]), $"z {line[i].z:0} ahead"); if (i % 24 == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"z {line[i].z:0} yaw {y}"); }
        foreach (var q in File.ReadAllLines("output/dragon/shots.txt").Where(l => l.Trim().Length > 0).Select(l => l.Split(' '))) { var p0 = new Vector3(float.Parse(q[1], C), float.Parse(q[2], C), float.Parse(q[3], C)); See(At + B(p0), Quaternion.Euler(float.Parse(q[5], C), float.Parse(q[4], C) + Turn(p0), 0), q[0]); }
        UnityEngine.Object.DestroyImmediate(go); return $"{rows.Count} views, triangles sent: median {rows.Select(r => r.t).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.t)}, over 120k {rows.Count(r => r.t > 120000)}; draws median {rows.Select(r => r.d).OrderBy(t => t).ElementAt(rows.Count / 2)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(8).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // replays the test rides of tools/dragon_rides.py over what really stands in the scene (no Play mode): is there snow under the board, does anything visible go through the rider, how wide is the way overhead
    public static string Ride(string outDir) {
        Open(); Directory.CreateDirectory(outDir); var made = new List<Collider>(); var text = ""; var hitsAll = new Dictionary<string, int>();
        try {
            foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)) { var k = r.transform.parent ? r.transform.parent.name : ""; if (k != "Bones" && k != "Props" && k != "Rocks") continue; var c = r.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = r.GetComponent<MeshFilter>().sharedMesh; made.Add(c); }
            Physics.SyncTransforms(); var seen = new HashSet<Collider>(made);
            foreach (var q in Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText("output/dragon/rides/rides.json"))) {
                var rows = File.ReadAllLines("output/dragon/rides/" + q["name"] + ".csv").Select(l => l.Split(',').Select(v => float.Parse(v, C)).ToArray()).ToArray(); int none = 0, off = 0, on = 0; float worst = 0; var hits = new List<string>();
                for (int i = 0; i + 1 < rows.Length; i++) { Vector3 a = At + B(new Vector3(rows[i][1], rows[i][2], rows[i][3])), b = At + B(new Vector3(rows[i + 1][1], rows[i + 1][2], rows[i + 1][3]));
                    if ((int)rows[i][5] == 0) { on++; if (!Physics.Raycast(a + Vector3.up * 1.2f, Vector3.down, out var g, 8, 1 << 14)) none++; else { float d = Mathf.Abs(g.point.y - a.y); worst = Mathf.Max(worst, d); if (d > .35f) off++; } }
                    var m = b - a; if (m.magnitude > .05f && m.magnitude < 12) foreach (var h in Physics.SphereCastAll(a + Vector3.up * 1.25f, .3f, m.normalized, m.magnitude)) if (seen.Contains(h.collider) && h.distance > 0) { hits.Add($"{h.collider.transform.parent.name}_{h.collider.name} z{h.point.z - At.z:0}"); } }
                foreach (var h in hits.Distinct()) hitsAll[h] = hitsAll.TryGetValue(h, out var n) ? n + 1 : 1;
                text += $"{q["name"]} end {q["end"]} time {q["time"]} top {q["top"]} walls {q["walls"]} stops {q["stops"]} crack {q["crack"]} longest air {q["air"]} s | on snow {on}, no ground {none}, more than .35 off {off}, worst {worst:0.00} | touches {hits.Distinct().Count()}\n"; }
        } finally { foreach (var c in made) UnityEngine.Object.DestroyImmediate(c); }
        File.WriteAllText(outDir + "/rides.txt", text + string.Join("\n", hitsAll.OrderByDescending(h => h.Value).Select(h => h.Key + " in " + h.Value))); return text + "touched: " + string.Join(", ", hitsAll.OrderByDescending(h => h.Value).Take(25).Select(h => h.Key + " x" + h.Value));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/dragon/bundle, nothing the page loads
    public static string Pack() {
        var o = "output/dragon/bundle"; Directory.CreateDirectory(o); var b = new AssetBundleBuild { assetBundleName = "dragon_rest_weight", assetNames = new[] { AlpSlope.Every.First(q => q.Id == "dragon_rest").Prefab } };
        var m = BuildPipeline.BuildAssetBundles(o, new[] { b }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget); return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/dragon_rest_weight").Length / 1048576f).ToString("0.0", C) + " MB packed" : "failed, see the log";
    }
    // what the bundle has to carry, as the platform it is set to stores it
    public static string Weight() {
        var size = typeof(Editor).Assembly.GetType("UnityEditor.TextureUtil").GetMethod("GetStorageMemorySizeLong", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic, null, new[] { typeof(Texture) }, null); var s = EditorUserBuildSettings.activeBuildTarget + "\n"; double all = 0, mesh = 0;
        foreach (var d in AssetDatabase.GetDependencies(AlpSlope.Every.First(q => q.Id == "dragon_rest").Prefab, true).OrderBy(q => q)) foreach (var o in AssetDatabase.LoadAllAssetsAtPath(d)) { if (o is Texture t) { double m = (long)size.Invoke(null, new object[] { t }) / 1048576.0; all += m; if (m > .6) s += $"{Path.GetFileName(d)} {t.width}x{t.height} {(t is Texture2D q ? q.format.ToString() : "")} {m:0.0} MB\n"; } if (o is Mesh k) { double m = k.vertexCount * (double)Enumerable.Range(0, k.vertexBufferCount).Sum(b => k.GetVertexBufferStride(b)); for (int i = 0; i < k.subMeshCount; i++) m += k.GetIndexCount(i) * (k.indexFormat == IndexFormat.UInt16 ? 2 : 4); mesh += m / 1048576.0; } }
        return s + $"pictures {all:0.0} MB, meshes {mesh:0.0} MB, before packing";
    }
}
