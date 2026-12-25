
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Runaway Express: what only this mountain needs in Unity. Joined to the shared tools by tools/rails.sh, run as output/RailsAll.cs.
public static class RailsBuild {
    const string D = "Assets/Alpspace/Rails/"; static Vector3 At => AlpBuild.Hub + AlpSlope.Now.At;
    const string V = AlpBuild.V, DM = D + "Materials/", MD = D + "Meshes/"; static Transform World { get { AlpSlope.Use("runaway_express"); AlpStage.Shop(); return AlpSlope.Root(AlpSlope.Now).transform; } }
    static Transform Fresh(Transform parent, string name) { var old = parent.Find(name); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var g = new GameObject(name).transform; g.SetParent(parent, false); return g; }
    static MeshRenderer Show(Transform parent, string name, Mesh m, Material mat) { var g = new GameObject(name); g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.sharedMaterial = mat; return r; }
    // a mesh of our own on disk, the same object each time, so that nothing that points at it comes loose
    static Mesh Own(string name, Action<Mesh> fill) { Directory.CreateDirectory(MD); var p = MD + name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = name; m.indexFormat = IndexFormat.UInt16; fill(m); EditorUtility.SetDirty(m); return m; }
    static Newtonsoft.Json.Linq.JArray Read(string f) => Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText(D + f));
    static Vector3 V3(Newtonsoft.Json.Linq.JToken q) => new Vector3((float)q[0], (float)q[1], (float)q[2]);

    public static string Import() {
        AlpSlope.Use("runaway_express"); var log = AlpBuild.Import(); AssetDatabase.StartAssetEditing();
        try {
            foreach (var f in new[] { "RailsStock", "RailsStockFar", "RailsTrain_express_full", "RailsTrain_express_mid", "RailsTrain_express_far", "RailsTrain_freight_full", "RailsTrain_freight_mid", "RailsTrain_freight_far" }) AlpBuild.Model(D + f + ".fbx", false);
            AlpBuild.Tex(D + "Train.png", 1024, true, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "Puff.png", 512, false, true, TextureWrapMode.Clamp, 5); AlpBuild.Tex(D + "RailsLand.png", 4096, true, true, TextureWrapMode.Clamp); AlpBuild.Tex(D + "RailsSky.png", 2048, true, true, TextureWrapMode.Repeat);
            var sky = (TextureImporter)AssetImporter.GetAtPath(D + "RailsSky.png"); sky.wrapModeV = TextureWrapMode.Clamp; sky.SaveAndReimport();
        } finally { AssetDatabase.StopAssetEditing(); }
        return log;
    }
    public static string Place() { AlpSlope.Use("runaway_express"); var log = AlpBuild.Place(); return log + "; " + Dress(); }
    // how a renderer that is drawn closer than it stands gets past the headset's 1500 m: its box reaches up to 1200 m of every eye on the way down
    static Vector3[] Eyes() => Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(V3).Where((_, i) => i % 40 == 0).ToArray();
    static Bounds Near(Bounds b, Vector3[] eyes) { var o = b; foreach (var e in eyes) { var p = b.ClosestPoint(e); float l = (p - e).magnitude; if (l > 1200) o.Encapsulate(e + (p - e) * (1200 / l)); } return o; }

    public static string Dress() {
        var w = World; if (PrefabUtility.IsPartOfPrefabInstance(w)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); var det = V + "Detail.png"; var eyes = Eyes();
        foreach (Transform t in w.Find("Terrain")) AlpBuild.Mat(DM, t.name, "Alpspace/Rails/Snow", ("_Detail", det));
        AlpBuild.Mat(DM, "Rock", "Alpspace/Rails/Rock"); AlpBuild.Mat(DM, "Props", "Alpspace/Rails/Prop"); AlpBuild.Mat(DM, "Basalt", "Alpspace/Rails/Basalt", ("_Detail", det));
        var tree = AlpBuild.Mat(DM, "RailsTrees", "Alpspace/Rails/Tree", ("_MainTex", V + "Trees.png")); foreach (Transform t in w.Find("Trees")) t.GetComponent<MeshRenderer>().sharedMaterial = tree;
        // the third step down: from 200 m on all of a section in two pieces, its light in the colours
        var prop = AssetDatabase.LoadAssetAtPath<Material>(DM + "Props.mat"); var low = AssetDatabase.LoadAllAssetsAtPath(D + "RailsFar.fbx").OfType<Mesh>().ToDictionary(m => m.name); Directory.CreateDirectory(D + "Light/Far");
        foreach (Transform sec in w.Find("Far")) {
            var id = sec.name.Substring(8); var g = sec.GetComponent<LODGroup>(); var l = g.GetLODs(); var deep = new List<Renderer>(); var trees = l[1].renderers.FirstOrDefault(r => r && r.name.StartsWith("Trees"));
            { var r = Show(sec, "DeepTerrain_" + id, low["DeepTerrain_" + id], w.Find("Terrain/Terrain_" + id).GetComponent<MeshRenderer>().sharedMaterial); deep.Add(r); }
            if (low.TryGetValue("DeepStuff_" + id, out var ds)) { var p = D + "Light/Far/" + ds.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(ds); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(ds, c); c.name = ds.name; EditorUtility.SetDirty(c); deep.Add(Show(sec, ds.name, c, prop)); }
            float Q(float d) => l[0].screenRelativeTransitionHeight * 260 / d; g.SetLODs(new[] { new LOD(Q(NEAR), l[0].renderers), new LOD(Q(200), l[1].renderers), new LOD(Q(700), trees ? deep.Append(trees).ToArray() : deep.ToArray()), new LOD(0, deep.ToArray()) }); g.size = 100;
        }
        // far ground beyond the headset's reach
        foreach (Transform sec in w.Find("Far")) foreach (Transform t in sec) { var f = t.GetComponent<MeshFilter>(); var m = f.sharedMesh; if (!m) continue;
            if (t.name.StartsWith("FarTerrain_") || t.name.StartsWith("FarBasalt_") || t.name.StartsWith("DeepTerrain_")) { var b = Near(m.bounds, eyes); if ((b.size - m.bounds.size).magnitude > 1) { var from = m; Directory.CreateDirectory(MD); var p = MD + t.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(from); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(from, c); c.name = t.name; c.bounds = b; EditorUtility.SetDirty(c); f.sharedMesh = c; } }
            else if (AssetDatabase.GetAssetPath(m).Contains("/Light/Far/")) { m.bounds = Near(m.bounds, eyes); EditorUtility.SetDirty(m); } }
        // wagons that stand, and painted boards: with their section up close, on their own as far as they can be made out
        var train = AlpBuild.Mat(DM, "Stock", "Alpspace/Rails/Train", ("_MainTex", D + "Train.png")); train.SetFloat("_Travel", 0); var stock = Fresh(w, "Stock"); long st = 0; var afar = AssetDatabase.LoadAllAssetsAtPath(D + "RailsStockFar.fbx").OfType<Mesh>().ToDictionary(m => m.name);
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(D + "RailsStock.fbx").OfType<Mesh>().OrderBy(m => m.name)) { var r = Show(stock, m.name, m, train); st += m.GetIndexCount(0) / 3; if (!afar.TryGetValue("StockFar_" + m.name.Substring(6), out var fm)) { AlpBuild.Detail(r.gameObject, m.bounds.center, 430, new Renderer[] { r }, null); continue; } var f = Show(stock, fm.name, fm, train); Steps(stock.gameObject, r.gameObject, m.bounds.center, 46, 420, r, f); }
        return "dressed, stock " + st + Trains(w) + Glows(w) + Land(w, eyes) + Save(w);
    }
    const float NEAR = 108;
    static LODGroup Steps(GameObject _, GameObject g, Vector3 at, float near, float gone, Renderer full, Renderer far) { var l = AlpBuild.Detail(g, at, near, new[] { full }, new[] { far }); var a = l.GetLODs(); l.SetLODs(new[] { a[0], new LOD(a[0].screenRelativeTransitionHeight * near / gone, a[1].renderers) }); l.localReferencePoint = at; l.size = 100 / Mathf.Max(g.transform.lossyScale.x, .001f); return l; }
    static string Save(Transform w) { PrefabUtility.SaveAsPrefabAssetAndConnect(w.gameObject, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return ", saved"; }

    static string Trains(Transform w) {
        var root = Fresh(w, "Trains"); var all = new Dictionary<string, Mesh>(); var list = Read("trains.json");
        foreach (var kind in new[] { "express", "freight" }) {
            foreach (var d in new[] { "full", "mid", "far" }) { var from = AssetDatabase.LoadAllAssetsAtPath($"{D}RailsTrain_{kind}_{d}.fbx").OfType<Mesh>().First(); Directory.CreateDirectory(MD); var p = $"{MD}{kind}_{d}.asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(from); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(from, c); c.name = kind + "_" + d; c.bounds = new Bounds(new Vector3(85, 2.5f, 0), new Vector3(180, 9, 5)); EditorUtility.SetDirty(c); all[c.name] = c; }
            var pl = list.First(q => (string)q["kind"] == kind)["places"]; all["steam_" + kind] = Own("steam_" + kind, m => Steam(m, pl, kind == "freight"));
        }
        foreach (var q in list) {
            var g = new GameObject((string)q["name"]).transform; g.SetParent(root, false); g.localPosition = V3(q["at"]); g.localRotation = Quaternion.Euler(0, (float)q["yaw"], 0) * Quaternion.Euler(0, 0, -(float)q["pitch"]); var kind = (string)q["kind"];
            Material M(string n, string sh, string tex) { var m = AlpBuild.Mat(DM, g.name + n, sh, ("_MainTex", D + tex)); foreach (var (k, f) in new[] { ("_Travel", "travel"), ("_Period", "period"), ("_Phase", "phase"), ("_Lo", "lo"), ("_Hi", "hi"), ("_SunY", "sun") }) m.SetFloat(k, (float)q[f]); EditorUtility.SetDirty(m); return m; }
            var mat = M("", "Alpspace/Rails/Train", "Train.png"); bool beside = g.name == "Racer", over = g.name == "Sky"; var full = Show(g, "full", all[kind + (beside ? "_full" : "_mid")], mat); /* only the express one races is ever seen close from the side */ var far = Show(g, "far", all[kind + "_far"], mat); Steps(null, g.gameObject, new Vector3((float)q["hi"] / 2, over ? 19 : 2, 0), beside ? 100 : over ? 44 : 66, beside ? 760 : over ? 540 : 310, full, far);
            if (!over) Voice(g, "Passing", new Vector3((float)q["hi"] / 2, 2, 0), 120, .6f); // there is nearly always one in its cutting: the sound may stay where it is
            var s = Show(g, "steam", all["steam_" + kind], M("_steam", "Alpspace/Rails/Steam", "Puff.png")); AlpBuild.Detail(s.gameObject, new Vector3((float)q["hi"] / 2, 2, 0), beside || over ? 760 : 400, new Renderer[] { s }, null);
        }
        int sn = 0; foreach (var q in Read("stands.json")) { // engines that wait under steam
            var g = new GameObject("Wait_" + sn++).transform; g.SetParent(root, false); g.localPosition = V3(q["at"]); g.localRotation = Quaternion.Euler(0, (float)q["yaw"], 0) * Quaternion.Euler(0, 0, -(float)q["pitch"]);
            var m = AlpBuild.Mat(DM, g.name + "_steam", "Alpspace/Rails/Steam", ("_MainTex", D + "Puff.png")); foreach (var (k, f) in new[] { ("_Travel", 0f), ("_Period", 10f), ("_Stand", 1f), ("_Lo", -200f), ("_Hi", 200f), ("_SunY", (float)q["sun"]) }) m.SetFloat(k, f); EditorUtility.SetDirty(m);
            var s = Show(g, "steam", all["steam_" + (string)q["kind"]], m); AlpBuild.Detail(s.gameObject, Vector3.zero, 260, new Renderer[] { s }, null); Voice(g, "Waiting", new Vector3(-6, 3, 0), 95, .55f);
        }
        return ", trains " + list.Count + ", waiting " + sn;
    }
    static void Voice(Transform p, string clip, Vector3 at, float reach, float volume) {
        var f = D + clip + ".wav"; var im = (AudioImporter)AssetImporter.GetAtPath(f); var st = im.defaultSampleSettings; if (st.loadType != AudioClipLoadType.CompressedInMemory || !im.forceToMono) { im.forceToMono = true; im.loadInBackground = true; st.loadType = AudioClipLoadType.CompressedInMemory; st.compressionFormat = AudioCompressionFormat.Vorbis; st.quality = .6f; st.preloadAudioData = false; im.defaultSampleSettings = st; im.SaveAndReimport(); }
        var g = new GameObject(clip); g.transform.SetParent(p, false); g.transform.localPosition = at; var a = g.AddComponent<AudioSource>(); a.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(f); a.loop = a.playOnAwake = true; a.volume = volume; a.spatialBlend = 1; a.dopplerLevel = 0; a.minDistance = 9; a.maxDistance = reach; a.rolloffMode = AudioRolloffMode.Custom; a.SetCustomCurve(AudioSourceCurveType.CustomRolloff, new AnimationCurve(new Keyframe(0, 1), new Keyframe(.1f, .8f), new Keyframe(.4f, .28f), new Keyframe(1, 0))); a.priority = 170;
    }
    static void Steam(Mesh m, Newtonsoft.Json.Linq.JToken at, bool plough) {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var turn = new List<Vector2>(); var own = new List<Vector2>(); var t = new List<int>(); var g = new System.Random(5); float R() => (float)g.NextDouble();
        void Puff(Vector3 p, float at_, int kind) { int k = v.Count; var o = new Vector2(R(), R()); foreach (var e in new[] { (0, 0), (0, 1), (1, 1), (1, 0) }) { v.Add(p); uv.Add(new Vector2(e.Item1, e.Item2)); turn.Add(new Vector2(at_, kind)); own.Add(o); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        var stack = at["stack"]; var cyl = at["cylinder"]; var lamp = at["lamp"];
        for (int i = 0; i < 34; i++) Puff(new Vector3((float)stack[0], (float)stack[1], 0), (i + R() * .6f) / 34, 0);
        foreach (var z in new[] { -1.25f, 1.25f }) { for (int i = 0; i < 3; i++) Puff(new Vector3((float)cyl[0], (float)cyl[1], z), (i + (z > 0 ? .5f : 0)) / 3, 1); for (int i = 0; i < 4; i++) Puff(new Vector3(-24 - 11 * i, .35f, z * .9f), R(), 4); if (plough) for (int i = 0; i < 7; i++) Puff(new Vector3(-.9f, .7f + .5f * R(), z * .8f), (i + R() * .4f) / 7, 2); }
        var wh = at["whistle"]; for (int i = 0; i < 5; i++) Puff(new Vector3((float)wh[0], (float)wh[1], 0), (i + R() * .5f) / 5, 5);
        Puff(new Vector3((float)lamp[0] + .3f, (float)lamp[1], 0), 0, 3); m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, turn); m.SetUVs(2, own); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(85, 6, 0), new Vector3(190, 24, 22));
    }
    static string Glows(Transform w) {
        var list = Read("glows.json"); var m = Own("glows", o => { var v = new List<Vector3>(); var uv = new List<Vector2>(); var a = new List<Vector2>(); var b = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
            foreach (var q in list) { int k = v.Count; foreach (var e in new[] { (0, 0), (0, 1), (1, 1), (1, 0) }) { v.Add(V3(q)); uv.Add(new Vector2(e.Item1, e.Item2)); a.Add(new Vector2((float)q[3], (float)q[7])); b.Add(new Vector2((float)q[8], (float)q[9])); c.Add(new Color((float)q[4], (float)q[5], (float)q[6], (float)q[10])); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
            o.SetVertices(v); o.SetUVs(0, uv); o.SetUVs(1, a); o.SetUVs(2, b); o.SetColors(c); o.SetTriangles(t, 0); o.RecalculateBounds(); });
        var root = Fresh(w, "Glows"); Show(root, "Glows", m, AlpBuild.Mat(DM, "Glow", "Alpspace/Rails/Glow")); return ", lamps " + list.Count;
    }
    static string Land(Transform w, Vector3[] eyes) {
        var root = Fresh(w, "Land"); var mat = AlpBuild.Mat(DM, "Land", "Alpspace/Rails/Land", ("_MainTex", D + "RailsLand.png"), ("_Detail", V + "Detail.png")); int all = 0;
        using (var r = new BinaryReader(File.OpenRead("output/rails/land.bin"))) { int n = r.ReadInt32(); for (int i = 0; i < n; i++) {
            int nv = r.ReadInt32(), nf = r.ReadInt32(); var v = new Vector3[nv]; for (int k = 0; k < nv; k++) v[k] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); var uv = new Vector2[nv]; for (int k = 0; k < nv; k++) uv[k] = new Vector2(r.ReadSingle(), r.ReadSingle()); var t = new int[nf * 3]; for (int k = 0; k < t.Length; k++) t[k] = r.ReadInt32(); all += nf;
            var m = Own("land_" + i.ToString("00"), o => { o.indexFormat = nv > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16; o.vertices = v; o.uv = uv; o.triangles = t; o.RecalculateNormals(); o.RecalculateBounds(); o.bounds = Near(o.bounds, eyes); }); Show(root, m.name, m, mat);
        } }
        var dome = Own("dome", o => { const int A = 32, B = 14; var v = new List<Vector3>(); var t = new List<int>(); for (int j = 0; j <= B; j++) for (int i = 0; i <= A; i++) { float e = Mathf.Lerp(-.45f, 1.5708f, j / (float)B), a = i * 2 * Mathf.PI / A; v.Add(new Vector3(Mathf.Cos(e) * Mathf.Sin(a), Mathf.Sin(e), Mathf.Cos(e) * Mathf.Cos(a))); } for (int j = 0; j < B; j++) for (int i = 0; i < A; i++) { int k = j * (A + 1) + i; t.AddRange(new[] { k, k + 1, k + A + 2, k, k + A + 2, k + A + 1 }); } o.SetVertices(v); o.SetTriangles(t, 0); o.bounds = new Bounds(new Vector3(0, -300, 900), new Vector3(3000, 4000, 5000)); });
        Show(Fresh(w, "Dome"), "Dome", dome, AlpBuild.Mat(DM, "Dome", "Alpspace/Rails/Sky", ("_MainTex", D + "RailsSky.png"))); return ", land " + all;
    }

    // light: the shared draft, with this evening's sun and sky
    public static string Light() {
        AlpSlope.Use("runaway_express"); var log = AlpLight.Setup(false); var w = World; var sun = GameObject.Find("Light/Sun").GetComponent<BakeryDirectLight>(); sun.transform.rotation = Quaternion.LookRotation(new Vector3(.4305f, -.3003f, -.8510f)); sun.color = new Color(1, .62f, .31f).gamma; sun.intensity = 1.30f; sun.shadowSpread = .015f;
        var sky = GameObject.Find("Light/Sky").GetComponent<BakerySkyLight>(); sky.color = new Color(.36f, .47f, .88f).gamma; sky.intensity = .46f;
        foreach (Transform t in w.Find("Stock")) { if (t.name.StartsWith("StockFar")) continue; var r = t.GetComponent<MeshRenderer>(); GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); }
        EditorUtility.SetDirty(sun); EditorUtility.SetDirty(sky); EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene()); return log + Save(w);
    }
    public static string Finish() { AlpSlope.Use("runaway_express"); var log = AlpLight.Finish(); var w = World; log += Afar(w); foreach (Transform t in w.Find("Stock")) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0); var eyes = Eyes(); foreach (Transform sec in w.Find("Far")) foreach (Transform t in sec) { var m = t.GetComponent<MeshFilter>().sharedMesh; if (m && AssetDatabase.GetAssetPath(m).Contains("/Light/Far/")) { m.bounds = Near(m.bounds, eyes); EditorUtility.SetDirty(m); } } return log + Save(w); }

    // The light of what stands far off, in its colours: taken from the middle of every baked face near by, where no gap between two charts can darken it
    static string Afar(Transform w) {
        var maps = LightmapSettings.lightmaps; var read = new Dictionary<int, AlpLight.Picture>(); var src = AssetDatabase.LoadAllAssetsAtPath(D + "RailsFar.fbx").Concat(AssetDatabase.LoadAllAssetsAtPath(D + "RailsRocksFar.fbx")).OfType<Mesh>().ToDictionary(m => m.name); int n = 0, none = 0; const float Side = 3f; Vector3Int Cell(Vector3 z) => Vector3Int.FloorToInt(z / Side);
        foreach (Transform sec in w.Find("Far")) {
            var id = sec.name.Substring(8); var ground = w.Find("Terrain/Terrain_" + id).GetComponent<MeshRenderer>(); var dt = sec.Find("DeepTerrain_" + id).GetComponent<MeshRenderer>(); dt.lightmapIndex = ground.lightmapIndex; dt.lightmapScaleOffset = ground.lightmapScaleOffset;
            var pts = new Dictionary<string, Dictionary<Vector3Int, List<(Vector3 p, Vector3 n, Color c)>>>();
            Dictionary<Vector3Int, List<(Vector3 p, Vector3 n, Color c)>> Of(string kind) {
                if (pts.TryGetValue(kind, out var cells)) return cells; pts[kind] = cells = new Dictionary<Vector3Int, List<(Vector3, Vector3, Color)>>(); var q = w.Find(kind + "/" + kind + "_" + id); if (!q) return cells; var r = q.GetComponent<MeshRenderer>(); if (r.lightmapIndex < 0 || r.lightmapIndex > 60000) return cells;
                if (!read.TryGetValue(r.lightmapIndex, out var pic)) read[r.lightmapIndex] = pic = AlpLight.Read(AssetDatabase.GetAssetPath(maps[r.lightmapIndex].lightmapColor)); var m = q.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var no = m.normals; var uv = m.uv2; var t = m.triangles; var st = r.lightmapScaleOffset;
                for (int k = 0; k < t.Length; k += 3) { int a = t[k], b = t[k + 1], c = t[k + 2]; float area = Vector3.Cross(v[b] - v[a], v[c] - v[a]).magnitude * .5f; if (area < .004f) continue; for (int e = area > 5 ? 0 : 3; e < 4; e++) { var h = e == 3 ? new Vector3(1, 1, 1) / 3 : e == 0 ? new Vector3(.7f, .15f, .15f) : e == 1 ? new Vector3(.15f, .7f, .15f) : new Vector3(.15f, .15f, .7f); var u = uv[a] * h.x + uv[b] * h.y + uv[c] * h.z; var l = pic.At(new Vector2(u.x * st.x + st.z, u.y * st.y + st.w)); if (l.r + l.g + l.b < .02f) continue; var p = v[a] * h.x + v[b] * h.y + v[c] * h.z; var z = Cell(p); if (!cells.TryGetValue(z, out var li)) cells[z] = li = new List<(Vector3, Vector3, Color)>(); li.Add((p, (no[a] + no[b] + no[c]).normalized, l)); } }
                return cells;
            }
            foreach (var (far, near) in new[] { ("FarRocks_", new[] { "Rocks" }), ("FarStuff_", new[] { "Props" }), ("DeepStuff_", new[] { "Props", "Rocks", "Basalt" }) }) {
                var f = sec.Find(far + id); if (!f) continue; var m = f.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var no = m.normals; var was = src[far + id].colors; var o = new Color32[v.Length];
                for (int k = 0; k < v.Length; k++) {
                    var c0 = Cell(v[k]); Color sum = Color.clear; float ws = 0;
                    for (int R = 1; R <= 3 && ws <= 0; R++) for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) foreach (var kind in near) if (Of(kind).TryGetValue(c0 + new Vector3Int(x, y, z), out var li)) foreach (var e in li) { float a = Vector3.Dot(e.n, no[k]); if (a < .2f) continue; float g = a * a / ((e.p - v[k]).sqrMagnitude + .15f); sum += e.c * g; ws += g; }
                    if (ws <= 0) none++; var l = ws > 0 ? sum / ws : new Color(.30f, .28f, .34f); l = new Color(Mathf.Max(l.r, .24f + .3f * l.r), Mathf.Max(l.g, .22f + .3f * l.g), Mathf.Max(l.b, .27f + .3f * l.b)); var t = was.Length > k ? was[k] : Color.white; o[k] = far == "FarRocks_" ? new Color(l.r / 1.5f, l.g / 1.5f, l.b / 1.5f, t.g) : new Color(l.r * t.r / 1.5f, l.g * t.g / 1.5f, l.b * t.b / 1.5f, t.a);
                }
                m.colors32 = o; EditorUtility.SetDirty(m); n += v.Length;
            }
        }
        return $", far corners lit {n}, {none} of them guessed";
    }

    // what a Quest 2 sized view would be sent, all the way down the line and looking round at some places
    public static string Cost() => CostEvery(12);
    public static string CostEvery(int every) {
        var world = World; var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(V3).ToArray(); var groups = new Dictionary<Renderer, (LODGroup g, int k)>(); foreach (var g in world.GetComponentsInChildren<LODGroup>()) { var l = g.GetLODs(); for (int k = 0; k < l.Length; k++) foreach (var r in l[k].renderers) if (r) groups[r] = groups.TryGetValue(r, out var had) && had.g == g ? (g, had.k | 1 << k) : (g, 1 << k); }
        var all = world.GetComponentsInChildren<MeshRenderer>().Where(r => r.enabled).Select(r => (r, b: r.bounds, t: (int)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3)).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!groups.TryGetValue(a.r, out var l)) return true; float d = Vector3.Distance(p, l.g.transform.TransformPoint(l.g.localReferencePoint)), s = l.g.size * l.g.transform.lossyScale.x / (2 * d * tan); var h = l.g.GetLODs(); int k = 0; while (k < h.Length && s < h[k].screenRelativeTransitionHeight) k++; return k < h.Length && (l.k & 1 << k) != 0; }).ToArray(); rows.Add((on.Sum(a => a.t), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.transform.parent.name.StartsWith("Section") ? "Far" : a.r.transform.parent.parent.name == "Trains" ? "Trains" : a.r.transform.parent.name).Select(g => $"{g.Key} {g.Sum(a => a.t) / 1000f:0.0}k in {g.Count()}")))); }
        for (int i = 0; i + 6 < line.Length; i += every) { var p = At + line[i] + Vector3.up * 1.6f; var q = Quaternion.LookRotation(line[i + 6] - line[i]); See(p, q, $"z {line[i].z:0} ahead"); if (i % (every * 3) == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"z {line[i].z:0} yaw {y}"); }
        UnityEngine.Object.DestroyImmediate(go); int Mid(Func<(int t, int d, string w), int> k) => rows.Select(k).OrderBy(t => t).ElementAt(rows.Count / 2); return $"{rows.Count} views, triangles: median {Mid(r => r.t)}, most {rows.Max(r => r.t)}; draws: median {Mid(r => r.d)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(6).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/rails/bundle, nothing the page loads
    public static string Pack() {
        var o = "output/rails/bundle"; Directory.CreateDirectory(o); var b = new AssetBundleBuild { assetBundleName = "runaway_express_weight", assetNames = new[] { D + "RunawayExpress.prefab" } };
        var m = BuildPipeline.BuildAssetBundles(o, new[] { b }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget); return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/runaway_express_weight").Length / 1048576f).ToString("0.0") + " MB packed" : "failed, see the log";
    }
    public static string Shaders() { var o = ""; foreach (var f in Directory.GetFiles(D + "Shaders", "*.shader")) { var s = AssetDatabase.LoadAssetAtPath<Shader>(f.Replace('\\', '/')); if (!s) { o += f + " not loaded; "; continue; } foreach (var m in ShaderUtil.GetShaderMessages(s)) o += $"{s.name}:{m.line} {m.severity} {m.message}\n"; } return o == "" ? "all shaders clean" : o; }

    // pictures from tools/slopes/rails_shots.py: places in mountain metres, already at eye height
    public static string Look(string list, string outp, int w, int h) {
        AlpSlope.Use("runaway_express"); AlpStage.Shop(); ftLightmaps.RefreshFull(); AlpBuild.Air(); Directory.CreateDirectory(outp);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = (int?)Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(list))["samples"] ?? 4 }; var tex = new Texture2D(w, h, TextureFormat.RGB24, false); int n = 0;
        try { foreach (var q in Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(list))["shots"]) { var s = (name: (string)q["name"], p: q["p"].Select(a => (float)a).ToArray(), yaw: (float)q["yaw"], pitch: (float)q["pitch"], fov: (float)q["fov"], t: (float)q["t"]);
            Shader.SetGlobalVector("_RailClock", new Vector4(1, s.t, 0, 0)); cam.fieldOfView = s.fov; cam.aspect = (float)w / h; go.transform.SetPositionAndRotation(At + new Vector3(s.p[0], s.p[1], s.p[2]), Quaternion.Euler(s.pitch, s.yaw, 0)); cam.targetTexture = rt; cam.Render(); cam.Render(); RenderTexture.active = rt;
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); File.WriteAllBytes($"{outp}/{s.name}.jpg", tex.EncodeToJPG(90)); n++;
        } } finally { Shader.SetGlobalVector("_RailClock", Vector4.zero); RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); }
        return n + " pictures in " + outp;
    }
}
