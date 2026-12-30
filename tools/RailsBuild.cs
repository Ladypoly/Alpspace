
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
            foreach (var f in new[] { "RailsStock", "RailsStockFar", "RailsTrain_express_full", "RailsTrain_express_mid", "RailsTrain_express_far", "RailsTrain_freight_full", "RailsTrain_freight_mid", "RailsTrain_freight_far", "RailsTrain_cars_full", "RailsTrain_cars_far" }) AlpBuild.Model(D + f + ".fbx", false);
            AlpBuild.Tex(D + "Train.png", 1024, true, true, TextureWrapMode.Repeat, 5); AlpBuild.Tex(D + "Puff.png", 512, false, true, TextureWrapMode.Clamp, 5); AlpBuild.Tex(D + "RailsLand.png", 4096, true, true, TextureWrapMode.Clamp); AlpBuild.Tex(D + "RailsSky.png", 2048, true, true, TextureWrapMode.Repeat);
            var sky = (TextureImporter)AssetImporter.GetAtPath(D + "RailsSky.png"); sky.wrapModeV = TextureWrapMode.Clamp; sky.SaveAndReimport();
        } finally { AssetDatabase.StopAssetEditing(); }
        return log;
    }
    public static string Place() { AlpSlope.Use("runaway_express"); var log = AlpBuild.Place(); return log + "; " + Dress(); }
    // how a renderer that is drawn closer than it stands gets past the headset's 1500 m: its box reaches up to 1200 m of every eye on the way down
    static Vector3[] Line() { var s = AlpSlope.Every.First(q => q.Id == "runaway_express"); return Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(q => AlpBend.P(s, V3(q))).ToArray(); } // as the mountain lies: bent
    static Vector3[] Eyes() => Line().Where((_, i) => i % 40 == 0).ToArray();
    static Bounds Near(Bounds b, Vector3[] eyes) { var o = b; foreach (var e in eyes) { var p = b.ClosestPoint(e); float l = (p - e).magnitude; if (l > 850) o.Encapsulate(e + (p - e) * (850 / l)); } return o; }

    public static string Dress() {
        var w = World; if (PrefabUtility.IsPartOfPrefabInstance(w)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); var det = V + "Detail.png"; var eyes = Eyes();
        foreach (Transform t in w.Find("Terrain")) AlpBuild.Mat(DM, t.name, "Alpspace/Rails/Snow", ("_Detail", det));
        AlpBuild.Mat(DM, "Rock", "Alpspace/Rails/Rock"); AlpBuild.Mat(DM, "Props", "Alpspace/Rails/Prop"); AlpBuild.Mat(DM, "Basalt", "Alpspace/Rails/Basalt", ("_Detail", det));
        var tree = AlpBuild.Mat(DM, "RailsTrees", "Alpspace/Rails/Tree", ("_MainTex", V + "Trees.png")); foreach (Transform t in w.Find("Trees")) t.GetComponent<MeshRenderer>().sharedMaterial = tree;
        // the third step down: from 180 m on all of a section in two pieces, its light in the colours
        var prop = AssetDatabase.LoadAssetAtPath<Material>(DM + "Props.mat"); var low = AssetDatabase.LoadAllAssetsAtPath(D + "RailsFar.fbx").OfType<Mesh>().ToDictionary(m => m.name); Directory.CreateDirectory(D + "Light/Far");
        foreach (Transform sec in w.Find("Far")) {
            var id = sec.name.Substring(8); var g = sec.GetComponent<LODGroup>(); var mid = g.localReferencePoint; var l = g.GetLODs(); var deep = new List<Renderer>(); var trees = l[1].renderers.FirstOrDefault(r => r && r.name.StartsWith("Trees"));
            { var r = Show(sec, "DeepTerrain_" + id, low["DeepTerrain_" + id], w.Find("Terrain/Terrain_" + id).GetComponent<MeshRenderer>().sharedMaterial); deep.Add(r);
                var near = r.sharedMaterial; var fm = AssetDatabase.LoadAssetAtPath<Material>(DM + "Far_" + id + ".mat"); if (!fm) { fm = new Material(near); AssetDatabase.CreateAsset(fm, DM + "Far_" + id + ".mat"); } fm.shader = near.shader; fm.CopyPropertiesFromMaterial(near); fm.SetFloat("_Cull", 2); EditorUtility.SetDirty(fm); r.sharedMaterial = fm; sec.Find("FarTerrain_" + id).GetComponent<MeshRenderer>().sharedMaterial = fm; }
            if (low.TryGetValue("DeepStuff_" + id, out var ds)) { var p = D + "Light/Far/" + ds.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(ds); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(ds, c); c.name = ds.name; EditorUtility.SetDirty(c); deep.Add(Show(sec, ds.name, c, prop)); }
            float Q(float d) => l[0].screenRelativeTransitionHeight * 260 / d; g.SetLODs(new[] { new LOD(Q(NEAR), l[0].renderers), new LOD(Q(180), l[1].renderers), new LOD(Q(620), trees ? deep.Append(trees).ToArray() : deep.ToArray()), new LOD(Q(FAR), deep.ToArray()) }); g.size = 100; g.localReferencePoint = mid; /* SetLODs measures both anew */
        }
        // and from there on five sections in one piece
        var miles = Fresh(w, "Miles"); foreach (var m in low.Values.Where(m => m.name.StartsWith("Miles_")).OrderBy(m => m.name)) { var p = D + "Light/Far/" + m.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(m); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(m, c); c.name = m.name; var b = c.bounds; var r = Show(miles, m.name, c, prop); var g = r.gameObject.AddComponent<LODGroup>(); g.fadeMode = LODFadeMode.None; g.SetLODs(new[] { new LOD(100 / (2 * (FAR - 230) * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)), new Renderer[0]), new LOD(0, new Renderer[] { r }) }); g.localReferencePoint = b.center; g.size = 100; c.bounds = Near(b, eyes); EditorUtility.SetDirty(c); }
        // far ground beyond the headset's reach
        foreach (Transform sec in w.Find("Far")) foreach (Transform t in sec) { var f = t.GetComponent<MeshFilter>(); var m = f.sharedMesh; if (!m) continue;
            if (t.name.StartsWith("FarTerrain_") || t.name.StartsWith("FarBasalt_") || t.name.StartsWith("DeepTerrain_")) { var b = Near(m.bounds, eyes); if ((b.size - m.bounds.size).magnitude > 1) { var from = m; var p = D + "Light/Far/" + t.name + ".asset"; /* there AlpBend knows it is bent already */ AssetDatabase.DeleteAsset(MD + t.name + ".asset"); var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(from); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(from, c); c.name = t.name; c.bounds = b; EditorUtility.SetDirty(c); f.sharedMesh = c; } }
            else if (AssetDatabase.GetAssetPath(m).Contains("/Light/Far/")) { m.bounds = Near(m.bounds, eyes); EditorUtility.SetDirty(m); } }
        // wagons that stand, and painted boards: with their section up close, on their own as far as they can be made out
        var train = AlpBuild.Mat(DM, "Stock", "Alpspace/Rails/Train", ("_MainTex", D + "Train.png")); train.SetFloat("_Travel", 0); var stock = Fresh(w, "Stock"); long st = 0; var afar = AssetDatabase.LoadAllAssetsAtPath(D + "RailsStockFar.fbx").OfType<Mesh>().ToDictionary(m => m.name);
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(D + "RailsStock.fbx").OfType<Mesh>().OrderBy(m => m.name)) { var r = Show(stock, m.name, m, train); st += m.GetIndexCount(0) / 3; if (!afar.TryGetValue("StockFar_" + m.name.Substring(6), out var fm)) { AlpBuild.Detail(r.gameObject, m.bounds.center, 430, new Renderer[] { r }, null); continue; } var f = Show(stock, fm.name, fm, train); Steps(stock.gameObject, r.gameObject, m.bounds.center, 46, 420, r, f); }
        return "dressed, stock " + st + Trains(w) + Glows(w) + Land(w, eyes) + Save(w);
    }
    // only what stands far off is made anew, out of new RailsFar, land.bin and trains: nothing that holds baked light is touched, so the bake stays good. Then Finish
    public static string Refar() {
        AssetDatabase.ImportAsset(D + "RailsFar.fbx", ImportAssetOptions.ForceSynchronousImport | ImportAssetOptions.ForceUpdate); var w = World; if (PrefabUtility.IsPartOfPrefabInstance(w)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var eyes = Eyes(); var bend = Bend.Of(D); var prop = AssetDatabase.LoadAssetAtPath<Material>(DM + "Props.mat"); var low = AssetDatabase.LoadAllAssetsAtPath(D + "RailsFar.fbx").OfType<Mesh>().ToDictionary(m => m.name); int deep = 0;
        Mesh Copy(Mesh from) { var p = D + "Light/Far/" + from.name + ".asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(from); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(from, c); c.name = from.name; c.bounds = Near(from.bounds, eyes); EditorUtility.SetDirty(c); return c; }
        foreach (Transform sec in w.Find("Far")) {
            var id = sec.name.Substring(8); var g = sec.GetComponent<LODGroup>(); var l = g.GetLODs(); if (l.Length != 4) return sec.name + " has " + l.Length + " steps: Place first"; var at = g.localReferencePoint; float size = g.size, one = l[0].screenRelativeTransitionHeight * NEAR;
            if (low.TryGetValue("DeepStuff_" + id, out var ds)) { sec.Find(ds.name).GetComponent<MeshFilter>().sharedMesh = Copy(ds); deep++; }
            l[1].screenRelativeTransitionHeight = one / 180; g.SetLODs(l); g.size = size; g.localReferencePoint = at;
        }
        foreach (Transform m in w.Find("Miles")) { m.GetComponent<MeshFilter>().sharedMesh = Copy(low[m.name]); m.GetComponent<LODGroup>().localReferencePoint = Middle(m.GetComponent<LODGroup>()); }
        { var c = AssetDatabase.LoadAssetAtPath<Mesh>(MD + "express_full.asset"); var box = c.bounds; EditorUtility.CopySerialized(AssetDatabase.LoadAllAssetsAtPath(D + "RailsTrain_express_full.fbx").OfType<Mesh>().First(), c); c.name = "express_full"; Under(c); c.bounds = box; EditorUtility.SetDirty(c); }
        var log = Land(w, eyes); foreach (var g in w.Find("Land").GetComponentsInChildren<LODGroup>(true)) { g.localReferencePoint = bend.At(g.localReferencePoint); foreach (var f in g.GetComponentsInChildren<MeshFilter>(true)) { Bend.Shape(f.sharedMesh, null, bend); EditorUtility.SetDirty(f.sharedMesh); } }
        return "far made anew: " + deep + " deep" + log + "; " + Follow();
    }
    const float NEAR = 108, FAR = 750; const string LandBin = "output/long_rails/out/land.bin";
    static LODGroup Steps(GameObject _, GameObject g, Vector3 at, float near, float gone, Renderer full, Renderer far) { var l = AlpBuild.Detail(g, at, near, new[] { full }, new[] { far }); var a = l.GetLODs(); l.SetLODs(new[] { a[0], new LOD(a[0].screenRelativeTransitionHeight * near / gone, a[1].renderers) }); l.localReferencePoint = at; l.size = 100 / Mathf.Max(g.transform.lossyScale.x, .001f); return l; }
    static string Save(Transform w) { foreach (var kind in new[] { "Props", "Basalt" }) foreach (var r in w.Find(kind).GetComponentsInChildren<MeshRenderer>(true)) { r.forceMeshLod = 0; EditorUtility.SetDirty(r); } // Unity's own thinner versions lose whole walls of the lift houses 60 m off and pull the light on cave floors apart; the far copies do that job
        PrefabUtility.SaveAsPrefabAssetAndConnect(w.gameObject, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return ", saved"; }

    static string Trains(Transform w) {
        var root = Fresh(w, "Trains"); var all = new Dictionary<string, Mesh>(); var list = Read("trains.json");
        foreach (var kind in new[] { "express", "freight", "cars" }) {
            foreach (var d in kind == "cars" ? new[] { "full", "far" } : new[] { "full", "mid", "far" }) { var from = AssetDatabase.LoadAllAssetsAtPath($"{D}RailsTrain_{kind}_{d}.fbx").OfType<Mesh>().First(); Directory.CreateDirectory(MD); var p = $"{MD}{kind}_{d}.asset"; var c = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!c) { c = UnityEngine.Object.Instantiate(from); AssetDatabase.CreateAsset(c, p); } else EditorUtility.CopySerialized(from, c); c.name = kind + "_" + d; if (c.name == "express_full") Under(c); c.bounds = kind == "cars" ? new Bounds(new Vector3(200, -1.5f, 0), new Vector3(430, 14, 8)) : new Bounds(new Vector3(85, 2.5f, 0), new Vector3(180, 9, 5)); EditorUtility.SetDirty(c); all[c.name] = c; }
            if (kind == "cars") continue; var pl = list.First(q => (string)q["kind"] == kind)["places"]; all["steam_" + kind] = Own("steam_" + kind, m => Steam(m, pl, kind == "freight"));
        }
        foreach (var q in list) {
            var g = new GameObject((string)q["name"]).transform; g.SetParent(root, false); g.localPosition = V3(q["at"]); g.localRotation = Quaternion.Euler(0, (float)q["yaw"], 0) * Quaternion.Euler(0, 0, -(float)q["pitch"]); var kind = (string)q["kind"];
            Material M(string n, string sh, string tex) { var m = AlpBuild.Mat(DM, g.name + n, sh, ("_MainTex", D + tex)); foreach (var (k, f) in new[] { ("_Travel", "travel"), ("_Period", "period"), ("_Phase", "phase"), ("_Lo", "lo"), ("_Hi", "hi"), ("_SunY", "sun") }) m.SetFloat(k, (float)q[f]); m.SetFloat("_Hang", kind == "cars" ? .8f : 0); m.SetFloat("_Dim", kind == "cars" ? 1.5f : 9); var (cy, cz) = Curve(g, q, p => p); m.SetVector("_CurveY", cy); m.SetVector("_CurveZ", cz); EditorUtility.SetDirty(m); return m; }
            if (kind == "cars") { var cm = M("", "Alpspace/Rails/Train", "Train.png"); var cf = Show(g, "full", all["cars_full"], cm); var ca = Show(g, "far", all["cars_far"], cm); Steps(null, g.gameObject, new Vector3((float)q["hi"] / 2, 0, 0), 190, 720, cf, ca); continue; }
            bool low = g.name.StartsWith("Loop"), side = g.name == "Gallery"; var mat = M("", "Alpspace/Rails/Train", "Train.png"); bool beside = g.name == "Racer", over = g.name == "Sky" || g.name == "Loop_1"; var full = Show(g, "full", all[kind + (beside ? "_full" : "_mid")], mat); /* only the express one races is ever seen close from the side */ var far = Show(g, "far", all[kind + "_far"], mat); Steps(null, g.gameObject, new Vector3((float)q["hi"] / 2, over ? 19 : 2, 0), beside ? 60 : side ? 175 : over ? 44 : 66, beside ? 760 : over ? 540 : low ? 480 : side ? 420 : 310, full, far);
            if (!over) Voice(g, "Passing", new Vector3((float)q["hi"] / 2, 2, 0), 120, .6f); // there is nearly always one in its cutting: the sound may stay where it is
            var s = Show(g, "steam", all["steam_" + kind], M("_steam", "Alpspace/Rails/Steam", "Puff.png")); AlpBuild.Detail(s.gameObject, new Vector3((float)q["hi"] / 2, 2, 0), beside || over || low ? 760 : side ? 460 : 400, new Renderer[] { s }, null);
        }
        int sn = 0; foreach (var q in Read("stands.json")) { // engines that wait under steam
            var g = new GameObject("Wait_" + sn++).transform; g.SetParent(root, false); g.localPosition = V3(q["at"]); g.localRotation = Quaternion.Euler(0, (float)q["yaw"], 0) * Quaternion.Euler(0, 0, -(float)q["pitch"]);
            var m = AlpBuild.Mat(DM, g.name + "_steam", "Alpspace/Rails/Steam", ("_MainTex", D + "Puff.png")); foreach (var (k, f) in new[] { ("_Travel", 0f), ("_Period", 10f), ("_Stand", 1f), ("_Lo", -200f), ("_Hi", 200f), ("_SunY", (float)q["sun"]) }) m.SetFloat(k, f); EditorUtility.SetDirty(m);
            var s = Show(g, "steam", all["steam_" + (string)q["kind"]], m); AlpBuild.Detail(s.gameObject, Vector3.zero, 260, new Renderer[] { s }, null); Voice(g, "Waiting", new Vector3(-6, 3, 0), 95, .55f);
        }
        int bn = 0; if (File.Exists(D + "bows.json")) foreach (var q in Read("bows.json")) { // the powder a rotary plough throws across the way
            Vector3 a = V3(q["a"]), b = V3(q["b"]); var g = new GameObject("Bow_" + bn++).transform; g.SetParent(root, false); g.localPosition = a; g.localRotation = Quaternion.Euler(0, Mathf.Atan2(-(b.z - a.z), b.x - a.x) * Mathf.Rad2Deg, 0); var flat = new Vector2(b.x - a.x, b.z - a.z).magnitude;
            var m = AlpBuild.Mat(DM, g.name, "Alpspace/Rails/Steam", ("_MainTex", D + "Puff.png")); foreach (var (k, f) in new[] { ("_Travel", flat), ("_Period", b.y - a.y), ("_Phase", (float)q["rise"]), ("_Stand", 1f), ("_Lo", -200f), ("_Hi", 200f), ("_SunY", -99f) }) m.SetFloat(k, f); EditorUtility.SetDirty(m);
            var o = Own("bow", x => { var v = new List<Vector3>(); var uv = new List<Vector2>(); var turn = new List<Vector2>(); var own = new List<Vector2>(); var t = new List<int>(); var rnd = new System.Random(8); const int N = 46; for (int i = 0; i < N; i++) { int k = v.Count; var w = new Vector2((float)rnd.NextDouble(), (float)rnd.NextDouble()); foreach (var e in new[] { (0, 0), (0, 1), (1, 1), (1, 0) }) { v.Add(Vector3.zero); uv.Add(new Vector2(e.Item1, e.Item2)); turn.Add(new Vector2((i + (float)rnd.NextDouble() * .7f) / N, 6)); own.Add(w); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); } x.SetVertices(v); x.SetUVs(0, uv); x.SetUVs(1, turn); x.SetUVs(2, own); x.SetTriangles(t, 0); x.bounds = new Bounds(new Vector3(flat / 2, 4, 0), new Vector3(flat + 8, 34, 18)); });
            var s = Show(g, "steam", o, m); AlpBuild.Detail(s.gameObject, new Vector3(flat / 2, 4, 0), 330, new Renderer[] { s }, null);
        }
        return ", trains " + list.Count + ", waiting " + sn + ", bows " + bn;
    }
    // the express one races beside is seen from the side and from above: what looks straight down at the sleepers is left out
    static void Under(Mesh m) { var v = m.vertices; var t = m.triangles; var o = new List<int>(); for (int i = 0; i < t.Length; i += 3) { var n = Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]).normalized; if (n.y < -.72f) continue; o.Add(t[i]); o.Add(t[i + 1]); o.Add(t[i + 2]); } Debug.Log($"[rails] raced express {t.Length / 3} triangles, {o.Count / 3} without its underside"); m.SetTriangles(o, 0); }
    // A train is one stiff piece on the chord of its line; how the track leaves that chord goes into its shader as two cubics.
    static (Vector4, Vector4) Curve(Transform g, Newtonsoft.Json.Linq.JToken q, Func<Vector3, Vector3> bend) {
        var pts = q["pts"].Select(V3).ToArray(); float lo = (float)q["lo"], hi = (float)q["hi"], L = Mathf.Max(lo + hi, 1); const int N = 60; var at = new List<(float t, float y, float z)>(); float len = 0; for (int i = 1; i < pts.Length; i++) len += (pts[i] - pts[i - 1]).magnitude;
        for (int n = 0; n <= N; n++) { float s = len * n / N; int i = 1; while (i < pts.Length - 1 && s > (pts[i] - pts[i - 1]).magnitude) { s -= (pts[i] - pts[i - 1]).magnitude; i++; } var p = Quaternion.Inverse(g.localRotation) * (bend(Vector3.Lerp(pts[i - 1], pts[i], s / (pts[i] - pts[i - 1]).magnitude)) - g.localPosition); at.Add((p.x / L, p.y, p.z)); }
        Vector4 Fit(Func<(float t, float y, float z), float> f) { var A = new double[4, 5]; foreach (var a in at) { var r = new double[] { 1, a.t, a.t * a.t, a.t * a.t * a.t }; for (int i = 0; i < 4; i++) { for (int j = 0; j < 4; j++) A[i, j] += r[i] * r[j]; A[i, 4] += r[i] * f(a); } } for (int i = 0; i < 4; i++) { int b = i; for (int j = i + 1; j < 4; j++) if (Math.Abs(A[j, i]) > Math.Abs(A[b, i])) b = j; for (int k = 0; k < 5; k++) (A[i, k], A[b, k]) = (A[b, k], A[i, k]); for (int j = 0; j < 4; j++) if (j != i) { var m = A[j, i] / A[i, i]; for (int k = i; k < 5; k++) A[j, k] -= m * A[i, k]; } } return new Vector4((float)(A[0, 4] / A[0, 0]), (float)(A[1, 4] / A[1, 1]), (float)(A[2, 4] / A[2, 2]), (float)(A[3, 4] / A[3, 3])); }
        return (Fit(a => a.y), Fit(a => a.z));
    }
    // after AlpBend.Go: every train keeps to its bent track. Says how far the track leaves the chord and how much of that the cubics miss
    public static string Follow() {
        var w = World; var s = AlpSlope.Now; var o = ""; foreach (var q in Read("trains.json")) { var g = w.Find("Trains/" + (string)q["name"]); if (!g) continue; var (cy, cz) = Curve(g, q, p => AlpBend.P(s, p)); foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) { var m = r.sharedMaterial; m.SetVector("_CurveY", cy); m.SetVector("_CurveZ", cz); EditorUtility.SetDirty(m); }
            var pts = q["pts"].Select(V3).ToArray(); float L = Mathf.Max((float)q["lo"] + (float)q["hi"], 1), off = 0, miss = 0; for (int i = 0; i < pts.Length - 1; i++) for (int k = 0; k <= 20; k++) { var p = Quaternion.Inverse(g.localRotation) * (AlpBend.P(s, Vector3.Lerp(pts[i], pts[i + 1], k / 20f)) - g.localPosition); float t = p.x / L; var v = new Vector4(1, t, t * t, t * t * t); off = Mathf.Max(off, Mathf.Max(Mathf.Abs(p.y), Mathf.Abs(p.z))); miss = Mathf.Max(miss, Mathf.Max(Mathf.Abs(p.y - Vector4.Dot(v, cy)), Mathf.Abs(p.z - Vector4.Dot(v, cz)))); } o += $"{g.name} off the chord {off:0.00}, missed {miss:0.00}; "; }
        foreach (var k in new[] { "Miles", "Stock" }) foreach (var g in w.Find(k).GetComponentsInChildren<LODGroup>(true)) g.localReferencePoint = Middle(g); // their models come in bent: AlpBend has just turned these points a second time
        AssetDatabase.SaveAssets(); return o + "boxes: " + typeof(AlpFar).GetMethod("One", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, new object[] { "runaway_express" }) + "; " + Apart() + Save(w);
    }
    static Vector3 Middle(LODGroup g) { var a = g.GetLODs().SelectMany(l => l.renderers).First(r => r); var m = a.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var b = v.Length > 0 ? new Bounds(v[0], Vector3.zero) : m.GetSubMesh(0).bounds; foreach (var p in v) b.Encapsulate(p); return g.transform.InverseTransformPoint(a.transform.TransformPoint(b.center)); }
    // how far the points that detail is measured from stand from the middle of what they switch; a section measures from its snow
    public static string Apart() {
        var w = World; var o = ""; float sec = 0, high = 0; int miss = 0; Physics.SyncTransforms(); foreach (Transform t in w.Find("Far")) { var g = t.GetComponent<LODGroup>(); var m = w.Find("Terrain/Terrain_" + t.name.Substring(8)).GetComponent<MeshCollider>(); var c = m.sharedMesh.bounds.center; var p = g.localReferencePoint; float up = m.Raycast(new Ray(w.position + new Vector3(p.x, 900, p.z), Vector3.down), out var hit, 5000) ? Mathf.Abs(hit.point.y - w.position.y - p.y) : -1; if (up < 0) { up = 0; miss++; } sec = Mathf.Max(sec, new Vector2(p.x - c.x, p.z - c.z).magnitude); high = Mathf.Max(high, up); } o += $"sections up to {sec:0.0} m from the middle of their snow, {high:0.0} m above or below it, {miss} not over any snow";
        foreach (var k in new[] { "Miles", "Stock" }) { var far = w.Find(k).GetComponentsInChildren<LODGroup>(true).Select(g => (Vector3.Distance(g.transform.TransformPoint(g.localReferencePoint), g.transform.TransformPoint(Middle(g))), g.name)).OrderByDescending(q => q.Item1).ToArray(); o += $"; {k} {far.Length} groups, up to {far[0].Item1:0.0} m ({far[0].name})"; }
        return o;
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
        // eight pieces along the way, each fine and, for who is far from it, plain
        using (var r = new BinaryReader(File.OpenRead(LandBin))) { int n = r.ReadInt32(); var near = new (Renderer r, Bounds b)?[n]; for (int i = 0; i < n * 2; i++) {
            int nv = r.ReadInt32(), nf = r.ReadInt32(); var v = new Vector3[nv]; for (int k = 0; k < nv; k++) v[k] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); var uv = new Vector2[nv]; for (int k = 0; k < nv; k++) uv[k] = new Vector2(r.ReadSingle(), r.ReadSingle()); var t = new int[nf * 3]; for (int k = 0; k < t.Length; k++) t[k] = r.ReadInt32(); if (nv == 0) continue; if (i < n) all += nf; Bounds real = default;
            var m = Own("land_" + i.ToString("00"), o => { o.indexFormat = nv > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16; o.vertices = v; o.uv = uv; o.triangles = t; o.RecalculateNormals(); o.RecalculateBounds(); real = o.bounds; }); var s = Show(root, m.name, m, mat); if (i < n) { near[i] = (s, real); continue; } var f = near[i - n]; if (f == null) { UnityEngine.Object.DestroyImmediate(s.gameObject); continue; }
            var g = new GameObject("piece_" + (i - n).ToString("00")).AddComponent<LODGroup>(); g.transform.SetParent(root, false); s.transform.SetParent(g.transform, false); f.Value.r.transform.SetParent(g.transform, false); AlpBuild.Detail(g.gameObject, f.Value.b.center, 1150, new[] { f.Value.r }, new Renderer[] { s });
        } }
        var dome = Own("dome", o => { const int A = 32, B = 14; var v = new List<Vector3>(); var t = new List<int>(); for (int j = 0; j <= B; j++) for (int i = 0; i <= A; i++) { float e = Mathf.Lerp(-.45f, 1.5708f, j / (float)B), a = i * 2 * Mathf.PI / A; v.Add(new Vector3(Mathf.Cos(e) * Mathf.Sin(a), Mathf.Sin(e), Mathf.Cos(e) * Mathf.Cos(a))); } for (int j = 0; j < B; j++) for (int i = 0; i < A; i++) { int k = j * (A + 1) + i; t.AddRange(new[] { k, k + 1, k + A + 2, k, k + A + 2, k + A + 1 }); } o.SetVertices(v); o.SetTriangles(t, 0); var all_ = new Bounds(eyes[0], Vector3.zero); foreach (var e in eyes) all_.Encapsulate(e); all_.Expand(1600); o.bounds = all_; });
        Show(Fresh(w, "Dome"), "Dome", dome, AlpBuild.Mat(DM, "Dome", "Alpspace/Rails/Sky", ("_MainTex", D + "RailsSky.png"))); return ", land " + all;
    }

    // light: the shared draft, with this evening's sun and sky
    public static string Light() {
        AlpSlope.Use("runaway_express"); var log = AlpLight.Setup(false); var w = World; var sun = GameObject.Find("Light/Sun").GetComponent<BakeryDirectLight>(); sun.transform.rotation = Quaternion.LookRotation(new Vector3(.4305f, -.3003f, -.8510f)); sun.color = new Color(1, .62f, .31f).gamma; sun.intensity = 1.30f; sun.shadowSpread = .015f;
        var sky = GameObject.Find("Light/Sky").GetComponent<BakerySkyLight>(); sky.color = new Color(.36f, .47f, .88f).gamma; sky.intensity = .46f;
        foreach (Transform t in w.Find("Stock")) { if (t.name.StartsWith("StockFar")) continue; var r = t.GetComponent<MeshRenderer>(); GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.ContributeGI); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); }
        EditorUtility.SetDirty(sun); EditorUtility.SetDirty(sky); EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene()); return log + Lamps(w) + Save(w);
    }
    // AlpLight hangs the lamps of the bake where they are on the straight mountain; this takes them along the bends. A lamp that was moved gets another name, so twice does no harm
    static string Lamps(Transform w) {
        var bend = Bend.Of(D); int n = 0, open = 0; float far = 0; Physics.SyncTransforms();
        foreach (Transform t in GameObject.Find("Light").transform) if (t.name == "Soak") { var p = t.position - w.position; var q = bend.At(p); far = Mathf.Max(far, Vector3.Distance(p, q)); t.position = w.position + q; t.name = "SoakBent"; n++; if (!Physics.Raycast(t.position, Vector3.down, 80, 1 | 1 << 14)) open++; }
        return $"; lamps moved along the bends {n}, up to {far:0} m, without ground under them {open}";
    }
    public static string Finish() { AlpSlope.Use("runaway_express"); var shed = Shed(World) + Pit(World, WayOut) + Held(World) + "; "; var log = shed + AlpLight.Finish(); var w = World; log += Afar(w); foreach (Transform t in w.Find("Stock")) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0); var eyes = Eyes(); foreach (Transform sec in w.Find("Far")) foreach (Transform t in sec) { var m = t.GetComponent<MeshFilter>().sharedMesh; if (m && AssetDatabase.GetAssetPath(m).Contains("/Light/Far/")) { m.bounds = Near(m.bounds, eyes); EditorUtility.SetDirty(m); } } return log + Save(w); }

    // The engine shed, mended on the finished model without a new bake: points are only moved, so corners, order, light map places and faces stay as they were baked. Windows that floated over
    // the low right wall slide onto it or shrink to nothing where snow lies, and the snow on the bays reaches over to the ramp's. Always worked out from the models, so twice does no harm;
    // a new model that has this right itself is left alone.
    static string Shed(Transform w) {
        var bend = Bend.Of(D); if (AssetDatabase.LoadAllAssetsAtPath(D + "RailsSolid.fbx").OfType<Mesh>().Any(m => m.vertices.Select(q => bend != null ? bend.Back(q) : q).Any(q => q.z > 3808 && q.z < 3822 && q.x > 3 && q.x < 15 && q.y > -1396))) return "shed: the model has the bays' solid itself, nothing to mend; "; // built anew from rails_high.py
        int slid = 0, gone = 0, edge = 0; var names = ""; var sheet = new List<Vector3>(); // the bays' snow as drawn, for the solid under it
        var drop = new Dictionary<(float z, bool inside), float> { [(3794f, true)] = 0, [(3794f, false)] = 0, [(3800.5f, true)] = 0, [(3807f, true)] = 0, [(3800.5f, false)] = -3.25f, [(3807f, false)] = -2.15f, [(3813.5f, true)] = -1.44f, [(3813.5f, false)] = -1.44f }; // 0: nothing left of it
        var hz = new[] { 3788.5f, 3792, 3795, 3798, 3801, 3804, 3807, 3810, 3813, 3816, 3819, 3822, 3825, 3828.5f }; var hy = new[] { 11.78f, 11.28f, 10.88f, 10.38f, 9.78f, 8.98f, 8.18f, 7.38f, 6.68f, 5.98f, 5.34f, 4.82f, 4.18f, 3.67f }; // just under the ramp's snow at its right edge, over -1400; at the low end a little over it, or its dark rim looks through
        float Ramp(float z) { int i = 0; while (i < hz.Length - 2 && z > hz[i + 1]) i++; return Mathf.Lerp(hy[i], hy[i + 1], Mathf.InverseLerp(hz[i], hz[i + 1], z)) - 1400; }
        foreach (var (path, file) in new[] { ("Props/Props_38", "RailsProps"), ("Basalt/Basalt_38", "RailsBasalt"), ("Basalt/Basalt_39", "RailsBasalt"), ("Far/Section_38/FarStuff_38", "RailsFar"), ("Far/Section_38/FarBasalt_38", "RailsFar"), ("Far/Section_39/FarBasalt_39", "RailsFar"), ("Far/Section_38/DeepStuff_38", "RailsFar"), ("Far/Section_39/DeepStuff_39", "RailsFar") }) {
            var t = w.Find(path); var from = AssetDatabase.LoadAllAssetsAtPath(D + file + ".fbx").OfType<Mesh>().FirstOrDefault(q => q.name == path.Substring(path.LastIndexOf('/') + 1)); if (!t || !from) { names += " no " + path; continue; }
            var v = from.vertices; var uv = from.uv; var uv2 = from.uv2; var flat = v.Select(q => bend != null ? bend.Back(q) : q).ToArray(); int did = 0;
            if (path.Contains("Props") || path.Contains("Stuff")) {
                List<int> Pane(float x, float z) => Enumerable.Range(0, v.Length).Where(k => uv[k].y > .87f && uv[k].x < .5f && Mathf.Abs(flat[k].x - x) < .2f && Mathf.Abs(flat[k].z - z) < 1.3f).ToList();
                foreach (var q in drop) { var a = Pane(q.Key.inside ? 27.24f : 28.46f, q.Key.z); if (a.Count != 4) continue; did++;
                    if (q.Value == 0) { gone++; var c = v[a[0]]; foreach (var k in a) v[k] = c; continue; }
                    slid++; if (q.Key.inside && uv2.Length > 0) { var twin = Pane(16.63f, q.Key.z); if (twin.Count == 4) { float lo = a.Min(k => flat[k].y), tl = twin.Min(k => flat[k].y); foreach (var k in a) { var best = twin.OrderBy(e => Mathf.Abs(flat[e].z - flat[k].z) + Mathf.Abs(flat[e].y - tl - flat[k].y + lo)).First(); uv2[k] = from.uv2[best]; } } } // it hangs under the roof now: the light of its twin on the wall across
                    foreach (var k in a) v[k].y += q.Value; }
            }
            if (path.Contains("Basalt") || path.Contains("Deep")) { // the sheet of snow over the bays: the one piece that goes from the ramp to beyond the right wall
                var id = new Dictionary<Vector3Int, int>(); var spot = flat.Select(q => { var c = Vector3Int.RoundToInt(q * 50); if (!id.TryGetValue(c, out var i)) id[c] = i = id.Count; return i; }).ToArray(); var up = Enumerable.Range(0, id.Count).ToArray(); int Top(int i) { while (up[i] != i) i = up[i] = up[up[i]]; return i; }
                var tr = from.triangles; for (int k = 0; k < tr.Length; k += 3) { up[Top(spot[tr[k + 1]])] = Top(spot[tr[k]]); up[Top(spot[tr[k + 2]])] = Top(spot[tr[k]]); }
                foreach (var g in Enumerable.Range(0, v.Length).GroupBy(k => Top(spot[k]))) { var a = g.ToArray(); if (a.Min(k => flat[k].z) < 3788 || a.Max(k => flat[k].z) > 3829 || a.Max(k => flat[k].x) < 28.7f || a.Min(k => flat[k].x) < -4.2f || a.Min(k => flat[k].x) > -3.3f) continue;
                    foreach (var k in a) if (flat[k].x < -3.3f && flat[k].z < 3828.2f) { /* the last row lies tight against the ramp's end already */ var q = new Vector3(-4.9f, Ramp(flat[k].z), flat[k].z); v[k] = bend != null ? bend.At(q) : q; edge++; did++; }
                    if (path.StartsWith("Basalt")) { var own = new HashSet<int>(a); for (int k = 0; k < tr.Length; k += 3) if (own.Contains(tr[k])) for (int e = 0; e < 3; e++) sheet.Add(v[tr[k + e]]); } }
            }
            if (did == 0) continue; var f = t.GetComponent<MeshFilter>(); var m = f.sharedMesh;
            if (!path.StartsWith("Far")) { var p = MD + "Shed_" + from.name + ".asset"; m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m || m.vertexCount != v.Length) { if (m) AssetDatabase.DeleteAsset(p); m = UnityEngine.Object.Instantiate(from); m.name = from.name; Directory.CreateDirectory(MD); AssetDatabase.CreateAsset(m, p); } }
            if (m.vertexCount != v.Length) { names += " " + from.name + " HAS OTHER CORNERS"; continue; }
            var box = m.bounds; var so = new SerializedObject(m); var open = so.FindProperty("m_IsReadable"); bool was = open.boolValue; if (!was) { open.boolValue = true; so.ApplyModifiedPropertiesWithoutUndo(); }
            m.vertices = v; if (uv2.Length > 0) m.uv2 = uv2; m.bounds = box; m.UploadMeshData(false); if (!was) { so.Update(); so.FindProperty("m_IsReadable").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); }
            EditorUtility.SetDirty(m); f.sharedMesh = m; EditorUtility.SetDirty(f); names += " " + from.name;
        }
        names += Roofed(w, sheet, bend);
        AssetDatabase.SaveAssets(); return $"shed: windows slid {slid}, gone {gone}, snow edge corners {edge} in{names}; ";
    }

    // Nobody falls through the snow over the engine shed's bays: the drawn sheet itself, solid, its left edge led on under the ramp's solid so that no gap stays between the two
    static string Roofed(Transform w, List<Vector3> sheet, Bend bend) {
        if (sheet.Count == 0) return " NO SNOW SHEET FOR THE SOLID"; var id = new Dictionary<Vector3Int, int>(); var v = new List<Vector3>(); var t = new List<int>(); int At(Vector3 q) { var c = Vector3Int.RoundToInt(q * 50); if (!id.TryGetValue(c, out var i)) { id[c] = i = v.Count; v.Add(q); } return i; }
        for (int k = 0; k < sheet.Count; k += 3) { int a = At(sheet[k]), b = At(sheet[k + 1]), c = At(sheet[k + 2]); if (a != b && b != c && c != a) { t.Add(a); t.Add(b); t.Add(c); } }
        var sides = new HashSet<(int, int)>(); for (int k = 0; k < t.Count; k += 3) for (int e = 0; e < 3; e++) sides.Add((t[k + e], t[k + (e + 1) % 3])); var flat = v.Select(q => bend != null ? bend.Back(q) : q).ToArray(); int led = 0, drawn = t.Count / 3;
        foreach (var (a, b) in sides) { if (sides.Contains((b, a)) || flat[a].x > -3.3f || flat[b].x > -3.3f) continue; int Under(int i) { var q = flat[i] + new Vector3(-1.3f, -.4f, 0); return At(bend != null ? bend.At(q) : q); } int c = Under(a), d = Under(b); t.AddRange(new[] { b, a, c, b, c, d }); led++; }
        var p = MD + "Shed_Solid.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); Directory.CreateDirectory(MD); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = "Shed_Solid"; m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); EditorUtility.SetDirty(m);
        var root = w.Find("Solid"); var o = root.Find("Solid_ShedBays"); if (!o) { o = new GameObject("Solid_ShedBays").transform; o.SetParent(root, false); } o.gameObject.layer = root.GetChild(0).gameObject.layer; var col = o.GetComponent<MeshCollider>(); if (!col) col = o.gameObject.AddComponent<MeshCollider>(); col.sharedMesh = null; col.sharedMesh = m; EditorUtility.SetDirty(o.gameObject);
        int up = 0; for (int k = 0; k < t.Count; k += 3) if (Vector3.Cross(v[t[k + 1]] - v[t[k]], v[t[k + 2]] - v[t[k]]).y > 0) up++; return $"; solid under the bays' snow: {drawn} faces as drawn, {led} led under the ramp, {up} of {t.Count / 3} look up, layer {o.gameObject.layer}, box {m.bounds}";
    }

    // The turntable's pit, z 3702: the model has a solid lid over it, half a metre over the ring. Here the lid goes and ring, walls and bridge hold as they are drawn; the snow in it is Held's.
    // way (not in use): an unseen way up over the drawn bank at the low end, 24 degrees, from the snow to the ring; it fades out to both sides and lies under the snow where it ends
    const bool WayOut = false; // tried at 40 km/h: nobody stops at the drawn wall, the slowest came through with 21 km/h
    public static string PitTest(bool way) { AlpSlope.Use("runaway_express"); var w = World; return Pit(w, way) + Held(w) + Save(w); }
    static string Pit(Transform w, bool way) {
        var bend = Bend.Of(D); Vector3 On(Vector3 q) => bend != null ? bend.At(q) : q; Vector3 Off(Vector3 q) => bend != null ? bend.Back(q) : q; const float X = 14.27f, Y = -1375.53f, Z = 3702, R = 9.4f; float Far(Vector3 q) => new Vector2(q.x - X, q.z - Z).magnitude; int gone = 0; var root = w.Find("Solid");
        foreach (var from in AssetDatabase.LoadAllAssetsAtPath(D + "RailsSolid.fbx").OfType<Mesh>()) {
            var o = root.Find(from.name); if (!o) continue; var v = from.vertices; var flat = v.Select(Off).ToArray(); var lid = flat.Select(q => Mathf.Abs(q.y - Y - .4f) < .05f && Mathf.Abs(Far(q) - R - .9f) < .1f).ToArray(); if (!lid.Any(q => q)) continue; var tr = from.triangles; var keep = new List<int>(); for (int k = 0; k < tr.Length; k += 3) if (lid[tr[k]] && lid[tr[k + 1]] && lid[tr[k + 2]]) gone++; else { keep.Add(tr[k]); keep.Add(tr[k + 1]); keep.Add(tr[k + 2]); }
            if (keep.Count == tr.Length) continue; Shape(o.GetComponent<MeshCollider>(), "Pit_" + from.name, v.ToList(), keep);
        }
        var pit = root.Find("Solid_Pit"); if (gone == 0) { if (pit) UnityEngine.Object.DestroyImmediate(pit.gameObject); return "; turntable: no lid in the model"; }
        var id = new Dictionary<Vector3Int, int>(); var pv = new List<Vector3>(); var pt = new List<int>(); int At(Vector3 q) { var c = Vector3Int.RoundToInt(q * 200); if (!id.TryGetValue(c, out var i)) { id[c] = i = pv.Count; pv.Add(q); } return i; }
        foreach (var f in w.Find("Props").GetComponentsInChildren<MeshFilter>()) { int sec = int.Parse(f.name.Substring(f.name.LastIndexOf('_') + 1)); if (sec < 36 || sec > 38) continue; var v = f.sharedMesh.vertices; var flat = v.Select(Off).ToArray(); var tr = f.sharedMesh.triangles; bool In(int i) => Far(flat[i]) < R + 1.8f && flat[i].y < Y + .15f; for (int k = 0; k < tr.Length; k += 3) if (In(tr[k]) && In(tr[k + 1]) && In(tr[k + 2])) for (int e = 0; e < 3; e++) pt.Add(At(v[tr[k + e]])); }
        int drawn = pt.Count / 3; if (way) {
            var rr = new[] { 6.9f, 7.55f, 8.2f, 8.85f, R + .06f }; Vector3 Up(int a, int i) { float g = -70 + a * 5, r = rr[i], bank = -1f + .5f * Mathf.InverseLerp(7.52f, R, r), want = Mathf.Lerp(-1f, .1f, Mathf.InverseLerp(6.9f, R, r)), side = Mathf.SmoothStep(0, 1, (70 - Mathf.Abs(g)) / 25f); return new Vector3(X + r * Mathf.Sin(g * Mathf.Deg2Rad), Y + Mathf.Lerp(bank - .2f, i == 0 ? -1.2f : want, side), Z + r * Mathf.Cos(g * Mathf.Deg2Rad)); }
            for (int a = 0; a < 28; a++) for (int i = 0; i < 4; i++) { int q = At(On(Up(a, i))), b = At(On(Up(a + 1, i))), c = At(On(Up(a + 1, i + 1))), d = At(On(Up(a, i + 1))); foreach (var (g, h, j) in new[] { (q, b, c), (q, c, d) }) { bool up = Vector3.Cross(pv[h] - pv[g], pv[j] - pv[g]).y > 0; pt.Add(g); pt.Add(up ? h : j); pt.Add(up ? j : h); } }
        }
        if (!pit) { pit = new GameObject("Solid_Pit").transform; pit.SetParent(root, false); pit.gameObject.layer = root.GetChild(0).gameObject.layer; pit.gameObject.AddComponent<MeshCollider>(); } Shape(pit.GetComponent<MeshCollider>(), "Solid_Pit", pv, pt); return $"; turntable: lid's {gone} faces gone, {drawn} faces of ring, walls and bridge solid as drawn, way out {pt.Count / 3 - drawn} faces";
    }
    static void Shape(MeshCollider c, string name, List<Vector3> v, List<int> t) {
        var p = MD + name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); Directory.CreateDirectory(MD); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = name; m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); c.sharedMesh = null; c.sharedMesh = m; EditorUtility.SetDirty(c);
    }

    // Snow one can see holds: a drift, cap or ledge (one welded piece of the Basalt meshes) that has nothing solid within .6 m under it somewhere becomes solid itself, exactly as it is drawn.
    // Left out: what lies hidden, up to 4 m under the ground or up to 1.6 m under another solid (the inside of a crest). Worked out anew each time, on whatever model stands there
    static string Held(Transform w) {
        const string N = "Solid_Snow"; var root = w.Find("Solid"); var o = root.Find(N); if (o) o.GetComponent<MeshCollider>().enabled = false; Physics.SyncTransforms();
        var ground = w.Find("Terrain").GetComponentsInChildren<MeshCollider>(); var rest = root.GetComponentsInChildren<MeshCollider>().Where(c => c.name != N).ToArray(); var all = ground.Concat(rest).Select(c => (c, b: c.bounds, land: c.transform.parent.name == "Terrain")).ToArray();
        var id = new Dictionary<Vector3Int, int>(); var pv = new List<Vector3>(); var pt = new List<int>(); int pieces = 0, held = 0, bad = 0, hidden = 0;
        foreach (var f in w.Find("Basalt").GetComponentsInChildren<MeshFilter>()) {
            var m = f.sharedMesh; var v = m.vertices.Select(q => f.transform.TransformPoint(q)).ToArray(); var tr = m.triangles; var box = f.GetComponent<MeshRenderer>().bounds; box.Expand(12); var near = all.Where(c => c.b.Intersects(box)).ToArray();
            var spot = new Dictionary<Vector3Int, int>(); var at = v.Select(q => { var c = Vector3Int.RoundToInt((q - w.position) * 50); if (!spot.TryGetValue(c, out var i)) spot[c] = i = spot.Count; return i; }).ToArray(); var up = Enumerable.Range(0, spot.Count).ToArray(); int Top(int i) { while (up[i] != i) i = up[i] = up[up[i]]; return i; }
            for (int k = 0; k < tr.Length; k += 3) { up[Top(at[tr[k + 1]])] = Top(at[tr[k]]); up[Top(at[tr[k + 2]])] = Top(at[tr[k]]); }
            var open = new Dictionary<int, float>(); var seen = new HashSet<int>(); var tops = new Dictionary<int, List<int>>();
            for (int k = 0; k < tr.Length; k += 3) {
                Vector3 a = v[tr[k]], b = v[tr[k + 1]], c = v[tr[k + 2]]; int g = Top(at[tr[k]]); seen.Add(g); var n = Vector3.Cross(b - a, c - a); float area = n.magnitude * .5f; if (area < 1e-5f || n.y / (2 * area) < .05f) continue; if (!tops.TryGetValue(g, out var li)) tops[g] = li = new List<int>(); li.Add(k); if (n.y / (2 * area) < .35f) continue;
                int steps = Mathf.Clamp(Mathf.CeilToInt(Mathf.Sqrt(area)), 1, 4), miss = 0, tries = 0; // big faces are asked in several places
                for (int i = 0; i < steps; i++) for (int j = 0; j < steps - i; j++) { float s = (i + 1 / 3f) / steps, t = (j + 1 / 3f) / steps; var q = a + (b - a) * s + (c - a) * t; tries++; bool holds = false, under = false; foreach (var (c_, bx, land) in near) { if (q.x < bx.min.x || q.x > bx.max.x || q.z < bx.min.z || q.z > bx.max.z) continue; float high = land ? 4 : 1.6f; if (c_.Raycast(new Ray(q + Vector3.up * high, Vector3.down), out var h, high + .6f)) { if (h.distance > high - .9f) holds = true; else { under = true; if (c_.Raycast(new Ray(q + Vector3.up * .3f, Vector3.down), out _, .9f)) holds = true; } } } if (holds) continue; if (under) { hidden++; continue; } miss++; }
                if (miss > 0) { bad++; open[g] = (open.TryGetValue(g, out var was) ? was : 0) + area * miss / tries; }
            }
            pieces += seen.Count; foreach (var g in open.Keys) { if (open[g] < .15f) continue; held++; foreach (var k in tops[g]) for (int e = 0; e < 3; e++) { var q = w.InverseTransformPoint(v[tr[k + e]]); var c = Vector3Int.RoundToInt(q * 100); if (!id.TryGetValue(c, out var i)) { id[c] = i = pv.Count; pv.Add(q); } pt.Add(i); } }
        }
        // the back of the tunnel's vault lies open in its cutting, z 1138 to 1299: whoever drops onto it from the piste stays on it
        var bend = Bend.Of(D); int vault = 0; foreach (var f in w.Find("Props").GetComponentsInChildren<MeshFilter>()) { int sec = int.Parse(f.name.Substring(f.name.LastIndexOf('_') + 1)); if (sec < 10 || sec > 14) continue; var m = f.sharedMesh; var v = m.vertices.Select(q => w.InverseTransformPoint(f.transform.TransformPoint(q))).ToArray(); var tr = m.triangles;
            for (int k = 0; k < tr.Length; k += 3) { Vector3 a = v[tr[k]], b = v[tr[k + 1]], c = v[tr[k + 2]]; var n = Vector3.Cross(b - a, c - a); if (n.magnitude < 3f || n.normalized.y < .05f) continue; var q = (a + b + c) / 3; if (bend != null) q = bend.Back(q); if (q.z < 1138 || q.z > 1299 || q.x < -60 || q.x > 5) continue; vault++; foreach (var e in new[] { a, b, c }) { var r = Vector3Int.RoundToInt(e * 100); if (!id.TryGetValue(r, out var i)) { id[r] = i = pv.Count; pv.Add(e); } pt.Add(i); } } }
        for (int k = pt.Count - 3; k >= 0; k -= 3) if (pt[k] == pt[k + 1] || pt[k + 1] == pt[k + 2] || pt[k] == pt[k + 2]) pt.RemoveRange(k, 3);
        var p = MD + N + ".asset"; var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!mesh) { mesh = new Mesh(); Directory.CreateDirectory(MD); AssetDatabase.CreateAsset(mesh, p); } mesh.Clear(); mesh.name = N; mesh.indexFormat = IndexFormat.UInt32; mesh.SetVertices(pv); mesh.SetTriangles(pt, 0); mesh.RecalculateBounds(); EditorUtility.SetDirty(mesh);
        if (!o) { o = new GameObject(N).transform; o.SetParent(root, false); } o.gameObject.layer = rest[0].gameObject.layer; var col = o.GetComponent<MeshCollider>(); if (!col) col = o.gameObject.AddComponent<MeshCollider>(); col.enabled = true; col.sharedMesh = null; col.sharedMesh = mesh; EditorUtility.SetDirty(col); AssetDatabase.SaveAssets();
        return $"; snow that did not hold: {held} of {pieces} pieces ({bad} faces, {hidden} places hidden), tunnel vault {vault} faces, now solid with {pt.Count / 3} faces, {pv.Count} corners";
    }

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
        return $", far corners lit {n}, {none} of them guessed" + MilesLit(w, read);
    }
    // The joined pieces take their light from all that stood there, spread over 10 m; bare snow is a shade darker than its light, as the snow's own picture and ripples make it near by
    static string MilesLit(Transform w, Dictionary<int, AlpLight.Picture> read) {
        var maps = LightmapSettings.lightmaps; var src = AssetDatabase.LoadAllAssetsAtPath(D + "RailsFar.fbx").OfType<Mesh>().Where(m => m.name.StartsWith("Miles_")).ToDictionary(m => m.name); const float Side = 5f; Vector3Int Cell(Vector3 z) => Vector3Int.FloorToInt(z / Side); int n = 0, none = 0;
        foreach (Transform mile in w.Find("Miles")) {
            int five = int.Parse(mile.name.Substring(6)); var cells = new Dictionary<Vector3Int, List<(Vector3 p, Vector3 n, Color c, bool snow)>>();
            for (int i = five * 5; i < five * 5 + 5; i++) foreach (var kind in new[] { "Terrain", "Props", "Rocks", "Basalt" }) {
                var q = w.Find(kind + "/" + kind + "_" + i.ToString("00")); if (!q) continue; var r = q.GetComponent<MeshRenderer>(); if (r.lightmapIndex < 0 || r.lightmapIndex > 60000) continue;
                if (!read.TryGetValue(r.lightmapIndex, out var pic)) read[r.lightmapIndex] = pic = AlpLight.Read(AssetDatabase.GetAssetPath(maps[r.lightmapIndex].lightmapColor)); var m = q.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var no = m.normals; var uv = m.uv2; var t = m.triangles; var st = r.lightmapScaleOffset;
                for (int k = 0; k < t.Length; k += 3) { int a = t[k], b = t[k + 1], c = t[k + 2]; if (Vector3.Cross(v[b] - v[a], v[c] - v[a]).magnitude < .3f) continue; var u = (uv[a] + uv[b] + uv[c]) / 3; var l = pic.At(new Vector2(u.x * st.x + st.z, u.y * st.y + st.w)); if (l.r + l.g + l.b < .02f) continue; var p = (v[a] + v[b] + v[c]) / 3; var z = Cell(p); if (!cells.TryGetValue(z, out var li)) cells[z] = li = new List<(Vector3, Vector3, Color, bool)>(); li.Add((p, (no[a] + no[b] + no[c]).normalized, l, kind == "Terrain")); }
            }
            var f = mile.GetComponent<MeshFilter>().sharedMesh; var vs = f.vertices; var ns = f.normals; var was = src[mile.name].colors; var o = new Color32[vs.Length];
            for (int k = 0; k < vs.Length; k++) {
                var at = vs[k] + Vector3.up * 5; var c0 = Cell(at); Color sum = Color.clear; float ws = 0, sn = 0; var t = was.Length > k ? was[k] : Color.white;
                for (int R = 1; R <= 5 && ws <= 0; R++) for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) if (cells.TryGetValue(c0 + new Vector3Int(x, y, z), out var li)) foreach (var e in li) { float a = Vector3.Dot(e.n, ns[k]); if (a < .2f) continue; float g = a * a / ((e.p - at).sqrMagnitude + 9); sum += e.c * g; ws += g; if (e.snow) sn += g; }
                if (ws <= 0) none++; var l = ws > 0 ? sum / ws : new Color(.55f, .45f, .45f); if (ws <= 0 || sn > ws * .5f) l *= new Color(.80f, .81f, .87f); o[k] = new Color(l.r * t.r / 1.5f, l.g * t.g / 1.5f, l.b * t.b / 1.5f, 0);
            }
            f.colors32 = o; EditorUtility.SetDirty(f); n += vs.Length;
        }
        return $", miles {n}, {none} guessed";
    }

    // what a Quest 2 sized view would be sent, all the way down the line and looking round at some places
    public static string Cost() => CostEvery(12);
    public static string CostEvery(int every) {
        var world = World; var line = Line(); var groups = new Dictionary<Renderer, (LODGroup g, int k)>(); foreach (var g in world.GetComponentsInChildren<LODGroup>()) { var l = g.GetLODs(); for (int k = 0; k < l.Length; k++) foreach (var r in l[k].renderers) if (r) groups[r] = groups.TryGetValue(r, out var had) && had.g == g ? (g, had.k | 1 << k) : (g, 1 << k); }
        var all = world.GetComponentsInChildren<MeshRenderer>().Where(r => r.enabled).Select(r => (r, b: r.bounds, t: (int)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3)).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!groups.TryGetValue(a.r, out var l)) return true; float d = Vector3.Distance(p, l.g.transform.TransformPoint(l.g.localReferencePoint)), s = l.g.size * l.g.transform.lossyScale.x / (2 * d * tan); var h = l.g.GetLODs(); int k = 0; while (k < h.Length && s < h[k].screenRelativeTransitionHeight) k++; return k < h.Length && (l.k & 1 << k) != 0; }).ToArray(); rows.Add((on.Sum(a => a.t), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.transform.parent.name.StartsWith("Section") ? "Far" : a.r.transform.parent.parent.name == "Trains" ? "Trains" : a.r.transform.parent.name).Select(g => $"{g.Key} {g.Sum(a => a.t) / 1000f:0.0}k in {g.Count()}")))); }
        for (int i = 0; i + 6 < line.Length; i += every) { var p = At + line[i] + Vector3.up * 1.6f; var q = Quaternion.LookRotation(line[i + 6] - line[i]); See(p, q, $"z {line[i].z:0} ahead"); if (i % (every * 3) == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"z {line[i].z:0} yaw {y}"); }
        UnityEngine.Object.DestroyImmediate(go); int Mid(Func<(int t, int d, string w), int> k) => rows.Select(k).OrderBy(t => t).ElementAt(rows.Count / 2); return $"{rows.Count} views, triangles: median {Mid(r => r.t)}, most {rows.Max(r => r.t)}; draws: median {Mid(r => r.d)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(6).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/rails/bundle, nothing the page loads
    // what a mountain weighs without building a bundle: the stored bytes of every picture, mesh and sound its prefab uses. Weigh ["Assets/.../A.prefab Assets/.../B.prefab"]: one with a known bundle gives the scale
    public static string Weigh(string prefabs) {
        var size = typeof(Editor).Assembly.GetType("UnityEditor.TextureUtil").GetMethod("GetStorageMemorySizeLong", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic); var o = "";
        foreach (var f in prefabs.Split(' ')) {
            double tex = 0, mesh = 0, other = 0; foreach (var d in AssetDatabase.GetDependencies(f, true)) { if (d.EndsWith(".cs") || d.EndsWith(".shader") || d.EndsWith(".hlsl")) continue; var all = AssetDatabase.LoadAllAssetsAtPath(d); if (all.Any(a => a is Texture)) tex += all.OfType<Texture>().Sum(t => (long)size.Invoke(null, new object[] { t })); else if (all.Any(a => a is Mesh)) mesh += all.OfType<Mesh>().Sum(m => { long b = 0; for (int s = 0; s < m.vertexBufferCount; s++) b += (long)m.GetVertexBufferStride(s) * m.vertexCount; for (int s = 0; s < m.subMeshCount; s++) b += (long)m.GetIndexCount(s) * (m.indexFormat == IndexFormat.UInt16 ? 2 : 4); return b; }); else if (File.Exists(d)) other += new FileInfo(d).Length; }
            o += $"{Path.GetFileNameWithoutExtension(f)}: pictures {tex / 1048576:0.0}, meshes {mesh / 1048576:0.0}, rest {other / 1048576:0.0} MB; ";
        } return o + EditorUserBuildSettings.activeBuildTarget;
    }
    public static string Pack() {
        var o = "output/rails/bundle"; Directory.CreateDirectory(o); var b = new AssetBundleBuild { assetBundleName = "runaway_express_weight", assetNames = new[] { D + "RunawayExpress.prefab" } };
        var m = BuildPipeline.BuildAssetBundles(o, new[] { b }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget); return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/runaway_express_weight").Length / 1048576f).ToString("0.0") + " MB packed" : "failed, see the log";
    }
    // a workshop opened again: Bakery hands the light to the near pieces only, their far copies need it from them
    static int Relink(Transform w) { int n = 0; foreach (Transform sec in w.Find("Far")) foreach (var (far, near) in new[] { ("FarTerrain_", "Terrain/Terrain_"), ("DeepTerrain_", "Terrain/Terrain_"), ("FarBasalt_", "Basalt/Basalt_") }) { var id = sec.name.Substring(8); var f = sec.Find(far + id); var q = w.Find(near + id); if (!f || !q) continue; var a = f.GetComponent<MeshRenderer>(); var b = q.GetComponent<MeshRenderer>(); if (a.lightmapIndex != b.lightmapIndex || a.lightmapScaleOffset != b.lightmapScaleOffset) n++; a.lightmapIndex = b.lightmapIndex; a.lightmapScaleOffset = b.lightmapScaleOffset; } return n; }
    // is all of it there: models, light, course against ground, and the start strip free and level
    public static string Whole() {
        var w = World; ftLightmaps.RefreshFull(); int re = Relink(w); var o = "relinked " + re + "; "; int noMesh = 0, empty = 0, noMat = 0, dark = 0, all = 0; var names = new List<string>(); int maps = LightmapSettings.lightmaps.Length, gone = LightmapSettings.lightmaps.Count(m => !m.lightmapColor);
        foreach (var r in w.GetComponentsInChildren<MeshRenderer>(true)) { all++; var f = r.GetComponent<MeshFilter>(); if (!f || !f.sharedMesh) { noMesh++; names.Add(r.name); continue; } if (f.sharedMesh.vertexCount == 0) { empty++; names.Add(r.name); } if (r.sharedMaterials.Any(m => !m || !m.shader || m.shader.name.Contains("Error"))) { noMat++; names.Add(r.name); } var up = r.transform.parent.name; if ((up == "Terrain" || up == "Rocks" || up == "Props" || up == "Basalt" || r.name.StartsWith("FarTerrain") || r.name.StartsWith("DeepTerrain") || r.name.StartsWith("FarBasalt")) && (r.lightmapIndex < 0 || r.lightmapIndex >= maps)) { dark++; names.Add(r.name + " no light"); } }
        o += $"renderers {all}, without mesh {noMesh}, empty {empty}, bad material {noMat}, without light {dark}, maps {maps} missing {gone}: {string.Join(" ", names.Take(20))}\n"; foreach (Transform t in w) o += t.name + " " + t.childCount + ", "; Physics.SyncTransforms();
        var s = AlpSlope.Now; var j = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json")); float worst = 0; int air = 0, n = 0; foreach (var q in j["line"]) { var p = At + AlpBend.P(s, V3(q)); n++; var hits = Physics.RaycastAll(p + Vector3.up * 3, Vector3.down, 40, 1 | 1 << 14); if (hits.Length == 0) { air++; continue; } worst = Mathf.Max(worst, hits.Min(h => Mathf.Abs(h.point.y - p.y))); } o += $"\nline {n} points, without ground {air}, furthest from it {worst:0.00} m\nstart strip:\n";
        for (float z = 9.6f; z <= 18.7f; z += 1.5f) { o += $"z {z:0.0}: "; for (int x = -16; x <= 16; x += 2) { o += Physics.Raycast(At + new Vector3(x, 30, z), Vector3.down, out var h, 80, 1 | 1 << 14) ? $"{h.point.y - At.y:0.00}{(h.collider.name.StartsWith("Terrain") ? "" : "(" + h.collider.name + ")")} " : "- "; } o += "\n"; }
        foreach (var r in w.GetComponentsInChildren<MeshRenderer>(true)) { if (r.transform.parent.name == "Terrain" || r.transform.parent.name.StartsWith("Section") || r.transform.parent.name == "Miles" || r.transform.parent.name == "Dome" || r.name == "steam") continue; var box = new Bounds(At + new Vector3(0, 1.6f, 13.1f), new Vector3(33, 3, 5)); if (!r.bounds.Intersects(box)) continue; var m = r.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var t = m.triangles; int c = 0; var got = new Bounds(); for (int i = 0; i < t.Length; i += 3) { var a = r.transform.TransformPoint(v[t[i]]); var b = new Bounds(a, Vector3.zero); b.Encapsulate(r.transform.TransformPoint(v[t[i + 1]])); b.Encapsulate(r.transform.TransformPoint(v[t[i + 2]])); if (!b.Intersects(box)) continue; b.center -= At; if (c++ == 0) got = b; else got.Encapsulate(b); } if (c > 0) o += $"in the strip: {r.transform.parent.name}/{r.name} {c} triangles, {got.min} to {got.max}\n"; }
        return o;
    }
    public static string Shaders() { var o = ""; foreach (var f in Directory.GetFiles(D + "Shaders", "*.shader")) { var s = AssetDatabase.LoadAssetAtPath<Shader>(f.Replace('\\', '/')); if (!s) { o += f + " not loaded; "; continue; } foreach (var m in ShaderUtil.GetShaderMessages(s)) o += $"{s.name}:{m.line} {m.severity} {m.message}\n"; } return o == "" ? "all shaders clean" : o; }

    // pictures from tools/slopes/rails_shots.py: places in mountain metres, already at eye height
    public static string Look(string list, string outp, int w, int h) {
        AlpSlope.Use("runaway_express"); AlpStage.Shop(); ftLightmaps.RefreshFull(); Relink(World); AlpBuild.Air(); Directory.CreateDirectory(outp); float bias = QualitySettings.lodBias;
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = (int?)Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(list))["samples"] ?? 4 }; var tex = new Texture2D(w, h, TextureFormat.RGB24, false); int n = 0;
        try { foreach (var q in Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(list))["shots"]) { var s = (name: (string)q["name"], p: q["p"].Select(a => (float)a).ToArray(), yaw: (float?)q["yaw"] ?? 0, pitch: (float?)q["pitch"] ?? 0, fov: (float)q["fov"], t: (float)q["t"]);
            Shader.SetGlobalVector("_RailClock", new Vector4(1, s.t, 0, 0)); cam.fieldOfView = s.fov; QualitySettings.lodBias = Mathf.Tan(s.fov * .5f * Mathf.Deg2Rad) / Mathf.Tan(97 * .5f * Mathf.Deg2Rad); /* the far steps come in where a Quest, 97 degrees high with a bias of 1, shows them */ cam.aspect = (float)w / h; cam.farClipPlane = (float?)q["far"] ?? 40000; var hid = (q["hide"] ?? new Newtonsoft.Json.Linq.JArray()).Select(k => World.Find((string)k)?.gameObject).Where(k => k && k.activeSelf).ToArray(); foreach (var k in hid) k.SetActive(false); if (q["to"] != null) { var a = AlpBend.P(AlpSlope.Now, V3(q["p"])); go.transform.SetPositionAndRotation(At + a, Quaternion.LookRotation(AlpBend.P(AlpSlope.Now, V3(q["to"])) - a)); } // straight metres, bent here
            else go.transform.SetPositionAndRotation(At + new Vector3(s.p[0], s.p[1], s.p[2]), Quaternion.Euler(s.pitch, s.yaw, 0)); cam.targetTexture = rt; cam.Render(); cam.Render(); RenderTexture.active = rt;
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); File.WriteAllBytes($"{outp}/{s.name}.jpg", tex.EncodeToJPG(90)); n++; foreach (var k in hid) k.SetActive(true);
        } } finally { QualitySettings.lodBias = bias; Shader.SetGlobalVector("_RailClock", Vector4.zero); RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); }
        return n + " pictures in " + outp;
    }
}
