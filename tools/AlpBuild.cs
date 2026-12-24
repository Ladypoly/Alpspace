using System; using System.Collections.Generic; using System.IO; using System.Linq;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// Puts the exported village into the scene. Run with script run; nothing here ships.
public static class AlpBuild {
    public const string V = "Assets/Alpspace/Village/", M = V + "Materials/", ScenePath = "Assets/Scenes/Alpspace.unity";
    public static readonly Vector3 Hub = new Vector3(0, 560, -1250);

    public static void Tex(string path, int size, bool srgb, bool alpha, TextureWrapMode wrap, int block = 6, bool read = false) {
        var t = (TextureImporter)AssetImporter.GetAtPath(path);
        t.sRGBTexture = srgb; t.alphaSource = alpha ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; t.alphaIsTransparency = false;
        t.wrapMode = wrap; t.mipmapEnabled = true; t.maxTextureSize = size; t.anisoLevel = 4; t.filterMode = FilterMode.Bilinear; t.npotScale = TextureImporterNPOTScale.None;
        t.mipMapsPreserveCoverage = path.EndsWith("Trees.png"); t.alphaTestReferenceValue = .42f; t.isReadable = read;
        var a = t.GetPlatformTextureSettings("Android"); a.overridden = true; a.maxTextureSize = size;
        a.format = block == 4 ? TextureImporterFormat.ASTC_4x4 : block == 5 ? TextureImporterFormat.ASTC_5x5 : block == 8 ? TextureImporterFormat.ASTC_8x8 : TextureImporterFormat.ASTC_6x6;
        t.SetPlatformTextureSettings(a);
        var s = t.GetPlatformTextureSettings("Standalone"); s.overridden = true; s.maxTextureSize = size; s.format = TextureImporterFormat.BC7; t.SetPlatformTextureSettings(s);
        t.SaveAndReimport();
    }
    public static void Model(string path, bool readable, ModelImporterNormals normals = ModelImporterNormals.Import) {
        var m = (ModelImporter)AssetImporter.GetAtPath(path);
        m.materialImportMode = ModelImporterMaterialImportMode.None; m.importAnimation = false; m.animationType = ModelImporterAnimationType.None;
        m.importTangents = ModelImporterTangents.None; m.importNormals = normals; m.isReadable = readable; m.importCameras = m.importLights = false;
        m.meshCompression = ModelImporterMeshCompression.Off; m.generateSecondaryUV = false; m.addCollider = false; m.weldVertices = true;
        m.SaveAndReimport();
    }
    public static Material Mat(string dir, string name, string shader, params (string, string)[] tex) {
        Directory.CreateDirectory(dir);
        var p = dir + name + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p);
        if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, p); }
        m.shader = Shader.Find(shader);
        foreach (var (k, f) in tex) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>(f); if (!t) throw new FileNotFoundException(f); m.SetTexture(k, t); }
        EditorUtility.SetDirty(m); return m;
    }
    static Transform Fresh(Transform parent, string name) {
        var old = parent ? parent.Find(name) : null; if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var g = new GameObject(name).transform; g.SetParent(parent, false); return g;
    }
    public static string Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        AssetDatabase.StartAssetEditing();
        try {
            foreach (var f in Directory.GetFiles(V, "Terrain_*.png")) Tex(f.Replace('\\', '/'), 1024, true, true, TextureWrapMode.Clamp, 8);
            Tex(V + "Trim.png", 2048, true, true, TextureWrapMode.Repeat); Tex(V + "Trees.png", 2048, true, true, TextureWrapMode.Clamp, 5); Tex(V + "Crag.png", 4096, true, true, TextureWrapMode.Clamp); Tex(V + "CragN.png", 2048, false, true, TextureWrapMode.Clamp, 5);
            Tex(V + "Ranges.png", 2048, true, true, TextureWrapMode.Repeat); Tex(V + "Detail.png", 512, false, true, TextureWrapMode.Repeat, 5); Tex(V + "Clouds.png", 512, false, true, TextureWrapMode.Repeat, 5);
            Model(V + "VillageTerrain.fbx", true); Model(V + "VillageRocks.fbx", false); Model(V + "VillageRocksFar.fbx", false); Model(V + "VillageProps.fbx", false);
            Model(V + "VillageTrees.fbx", false); Model(V + "VillageFar.fbx", false); Model(V + "VillageSolid.fbx", true, ModelImporterNormals.None);
        } finally { AssetDatabase.StopAssetEditing(); }
        return "imported";
    }
    // sky and air, the same in the game's scene and in the workshop
    public static void Air() {
        RenderSettings.skybox = Mat(M, "Sky", "Alpspace/Sky", ("_Ranges", V + "Ranges.png"), ("_Clouds", V + "Clouds.png")); RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(.62f, .66f, .82f);
    }
    public static string Place() {
        var s = AlpStage.Shop();
        var world = s.GetRootGameObjects().FirstOrDefault(g => g.name == "Village"); if (!world) world = new GameObject("Village", typeof(BS.BSBakedLighting));
        if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        world.transform.position = Hub;
        Air();
        var det = V + "Detail.png";
        var rock = Mat(M, "Rock", "Alpspace/Rock", ("_MainTex", V + "Crag.png"), ("_Shape", V + "CragN.png")); var prop = Mat(M, "Props", "Alpspace/Prop", ("_MainTex", V + "Trim.png")); var tree = Mat(M, "Trees", "Alpspace/Tree", ("_MainTex", V + "Trees.png"));
        long tris = 0;
        foreach (var kind in new[] { "Terrain", "Rocks", "Props", "Trees", "Solid" }) {
            var root = Fresh(world.transform, kind);
            foreach (var mesh in AssetDatabase.LoadAllAssetsAtPath(V + "Village" + kind + ".fbx").OfType<Mesh>().OrderBy(m => m.name)) {
                var g = new GameObject(mesh.name); g.transform.SetParent(root, false); g.layer = 0;
                if (kind != "Solid") {
                    tris += mesh.triangles.Length / 3;
                    g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>();
                    r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                    r.sharedMaterial = kind == "Rocks" ? rock : kind == "Props" ? prop : kind == "Trees" ? tree
                        : Mat(M, mesh.name, "Alpspace/Snow", ("_MainTex", V + mesh.name + ".png"), ("_Detail", det));
                    GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic);
                }
                if (kind == "Terrain" || kind == "Solid") { var c = g.AddComponent<MeshCollider>(); c.sharedMesh = mesh; }
            }
        }
        Far(world.transform, prop);
        Rails(world.transform);
        Here(world.transform, "AL_SlopeHere");
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, V + "VillageRun.prefab", InteractionMode.AutomatedAction); // the slope ships as this prefab, its light with it
        AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, AlpStage.ShopPath);
        return "placed, triangles " + tris;
    }
    // A detail switch at a real distance: Quest sees about 97 degrees top to bottom; a narrower desktop view keeps full detail further out.
    public static LODGroup Detail(GameObject g, Vector3 at, float near, Renderer[] full, Renderer[] far) {
        var l = g.GetComponent<LODGroup>(); if (!l) l = g.AddComponent<LODGroup>(); float s = 100 / (2 * near * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); l.fadeMode = LODFadeMode.None;
        l.SetLODs(far == null ? new[] { new LOD(s, full) } : new[] { new LOD(s, full), new LOD(0, far) }); l.localReferencePoint = at; float k = Mathf.Max(g.transform.lossyScale.x, .001f); l.size = 100 / k; return l;
    }
    // far rocks and props carry the baked light in their vertex colours: a copy of our own, filled by AlpLight.Finish
    static Mesh Lit(Mesh m) { Directory.CreateDirectory(V + "Light/Far"); var p = V + "Light/Far/" + m.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(m); c.name = m.name; AssetDatabase.CreateAsset(c, p); } else { EditorUtility.CopySerialized(m, c); c.name = m.name; EditorUtility.SetDirty(c); } return c; }
    const float FullDetail = 260;
    // The page looks for this to know the bundle has really arrived.
    public static void Here(Transform root, string name) { var t = root.Find(name); if (!t) { t = new GameObject(name).transform; t.SetParent(root, false); } var o = t.GetComponent<BS.BSObjectId>(); if (!o) o = t.gameObject.AddComponent<BS.BSObjectId>(); o.Id = "alp_" + name.ToLowerInvariant(); EditorUtility.SetDirty(o); }
    static void Far(Transform world, Material prop) {
        var root = Fresh(world, "Far"); var far = AssetDatabase.LoadAllAssetsAtPath(V + "VillageFar.fbx").OfType<Mesh>().Concat(AssetDatabase.LoadAllAssetsAtPath(V + "VillageRocksFar.fbx").OfType<Mesh>()).ToDictionary(m => m.name); var rock = AssetDatabase.LoadAssetAtPath<Material>(M + "Rock.mat"); Renderer Old(string kind, string n) { var t = world.Find(kind + "/" + n); return t ? t.GetComponent<Renderer>() : null; }
        for (int i = 0; i < 25; i++) {
            var id = i.ToString("00"); var g = Fresh(root, "Section_" + id); var ground = Old("Terrain", "Terrain_" + id); var trees = Old("Trees", "Trees_" + id); var low = new List<Renderer>(); if (trees) low.Add(trees);
            foreach (var n in new[] { "FarTerrain_", "FarRocks_", "FarStuff_" }) if (far.TryGetValue(n + id, out var m)) { var q = new GameObject(m.name); q.transform.SetParent(g, false); q.AddComponent<MeshFilter>().sharedMesh = n == "FarTerrain_" ? m : Lit(m); var r = q.AddComponent<MeshRenderer>(); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.sharedMaterial = n == "FarTerrain_" ? ground.sharedMaterial : n == "FarRocks_" ? rock : prop; low.Add(r); }
            var c = ground.GetComponent<MeshFilter>().sharedMesh.bounds.center; c.y = ground.GetComponent<MeshCollider>().Raycast(new Ray(world.position + new Vector3(c.x, 900, c.z), Vector3.down), out var hit, 3000) ? hit.point.y - world.position.y : c.y;
            Detail(g.gameObject, c, FullDetail, new[] { ground, Old("Rocks", "Rocks_" + id), Old("Props", "Props_" + id), trees }.Where(r => r).ToArray(), low.ToArray());
            // past 1.1 km the haze hides single trees
            var l = g.GetComponent<LODGroup>(); var was = l.GetLODs(); float deep = was[0].screenRelativeTransitionHeight * FullDetail / 1100; l.SetLODs(new[] { was[0], new LOD(deep, was[1].renderers), new LOD(0, low.Where(r => r != trees).ToArray()) }); l.size = 100 / Mathf.Max(g.lossyScale.x, .001f);
        }
    }
    [Serializable] public class Rail { public string id, kind; }
    static void Rails(Transform world) {
        var root = Fresh(world, "Rails"); var o = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(V + "course.json"));
        foreach (var r in o["rails"]) {
            var p = r["points"].Select(q => new Vector3((float)q[0], (float)q[1], (float)q[2])).ToArray();
            var h = Fresh(root, (string)r["id"]);
            for (int i = 0; i + 1 < p.Length; i++) {
                var g = new GameObject("s" + i); g.layer = 7; g.transform.SetParent(h, false);
                g.transform.localPosition = (p[i] + p[i + 1]) / 2; g.transform.localRotation = Quaternion.LookRotation(p[i + 1] - p[i]);
                var b = g.AddComponent<BoxCollider>(); b.isTrigger = true; b.size = new Vector3(.3f, .25f, (p[i + 1] - p[i]).magnitude + .1f);
            }
        }
    }
    // shots: "x,y,z,yaw,pitch;..." in hub-local metres; y is height above the ground there
    public static string Shoot(string file, string shots, int w, int h, float fov) {
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var list = shots.Split(';'); int cols = list.Length > 1 ? 2 : 1, rows = (list.Length + cols - 1) / cols;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w * cols, h * rows, TextureFormat.RGB24, false);
        Physics.SyncTransforms(); var log = "";
        for (int i = 0; i < list.Length; i++) {
            var q = list[i].Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
            var p = Hub + new Vector3(q[0], 0, q[2]); if (Physics.Raycast(new Vector3(p.x, Mathf.Abs(q[0]) < 9 && q[2] < 0 && q[2] > -15 ? Hub.y + 1.5f : 900, p.z), Vector3.down, out var hit, 2000, 1)) p.y = hit.point.y; log += hit.collider ? hit.collider.name + " " : "none ";
            p.y += q[1]; go.transform.SetPositionAndRotation(p, Quaternion.Euler(q[4], q[3], 0)); cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
            tex.ReadPixels(new Rect(0, 0, w, h), (i % cols) * w, (rows - 1 - i / cols) * h);
        }
        RenderTexture.active = null; tex.Apply(); Directory.CreateDirectory(Path.GetDirectoryName(file)); File.WriteAllBytes(file, tex.EncodeToJPG(88));
        UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return log;
    }
}
public static class AlpAll {
    const string A = "1.6,1.7,40.0,4.3,8;56.0,1.7,225.0,20.2,14;169.0,1.7,330.0,15.9,14;83.9,1.7,400.0,-16.8,14;85.1,1.7,520.0,-37.6,14;0.0,1.7,640.0,-42.4,12;-108.9,1.7,700.0,-21.6,14;-64.6,1.7,860.0,21.2,14";
    const string B = "141.3,1.7,1120.0,5.8,12;104.9,1.7,1180.0,-5.1,12;8.5,1.7,1395.0,-4.8,18;3.2,1.7,1625.0,-18.7,14;-123.9,1.7,1740.0,-19.2,14;-34.6,1.7,1770.0,-1.3,14;-14.0,1.7,2000.0,0.0,6;-14.0,1.7,2200.0,0.0,20";
    public static string Redo(string tag) { return AlpBuild.Import() + " " + AlpBuild.Place() + Shots(tag); }
    public static string Shots(string tag) { UnityEditor.AssetDatabase.Refresh(); AlpBuild.Shoot("output/village/" + tag + "a.jpg", A, 960, 600, 75); return AlpBuild.Shoot("output/village/" + tag + "b.jpg", B, 960, 600, 75); }
}

// Two scenes. The game's own scene ships with the world: rides, signs, the hut's unseen floor and walls. The workshop never ships: the slope and
// the hut stand in it to be built and lit, and leave it as prefabs that the page loads and unloads.
public static class AlpStage {
    public const string ShopPath = "Assets/Alpspace/Workshop.unity"; const string Game = AlpBuild.ScenePath;
    public static UnityEngine.SceneManagement.Scene Shop() { var s = EditorSceneManager.GetActiveScene(); if (s.path == ShopPath && UnityEngine.SceneManagement.SceneManager.sceneCount == 1) return s; Keep(); return EditorSceneManager.OpenScene(ShopPath); }
    // the game's scene to work on, with the workshop beside it to stand on
    public static UnityEngine.SceneManagement.Scene Both() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != Game) { Keep(); s = EditorSceneManager.OpenScene(Game); }
        if (!EditorSceneManager.GetSceneByPath(ShopPath).isLoaded) EditorSceneManager.OpenScene(ShopPath, OpenSceneMode.Additive); EditorSceneManager.SetActiveScene(s); Physics.SyncTransforms(); return s;
    }
    public static string Only() { Keep(); EditorSceneManager.OpenScene(Game); return "game scene open"; }
    static void Keep() { for (int i = 0; i < UnityEngine.SceneManagement.SceneManager.sceneCount; i++) { var s = UnityEngine.SceneManagement.SceneManager.GetSceneAt(i); if (s.isDirty && s.path != "") EditorSceneManager.SaveScene(s); } }
    // once: slope, hut and lights move out of the game's scene
    public static string Split() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != Game) return "open the game scene first"; if (File.Exists(ShopPath)) return "already split";
        var shop = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive); int n = 0;
        foreach (var g in s.GetRootGameObjects().Where(g => g.name == "Village" || g.name == "Hub" || g.name == "Light" || g.name == "!ftraceLightmaps").ToArray()) { EditorSceneManager.MoveGameObjectToScene(g, shop); n++; }
        EditorSceneManager.SaveScene(shop, ShopPath); EditorSceneManager.SetActiveScene(shop); AlpBuild.Air(); EditorSceneManager.SaveScene(shop);
        EditorSceneManager.SetActiveScene(s); Lightmapping.lightingDataAsset = null; LightmapSettings.lightmaps = new LightmapData[0]; EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return n + " roots moved, left: " + string.Join(", ", s.GetRootGameObjects().Select(g => g.name));
    }
}
