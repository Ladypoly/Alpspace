using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// Village Run: what only this mountain needs in Unity, 49 sections long. Joined to the shared tools by tools/village.sh, run as output/VillageAll.cs.
// Order: VillageBuild.Import, Place, Light, AlpLight.Bake, wait for AlpLight.State, Finish, Paint. A section is drawn in four steps: whole (Stay), light with the same materials (tools/slope_far.py) to 400 m, then one mesh with a picture of the lit section on it (tools/village_far.py, Paint), simpler from 750 m on.
public static class VillageBuild {
    const string D = "Assets/Alpspace/Village/"; const float Whole = 200, Mid = 400, Last = 750;
    static Transform World { get { AlpSlope.Use("village"); AlpStage.Shop(); return AlpSlope.Root(AlpSlope.Now).transform; } }
    static Vector3 V3(Newtonsoft.Json.Linq.JToken q) => new Vector3((float)q[0], (float)q[1], (float)q[2]);
    static Vector3[] Line() { var b = Bend.Of(D); return Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(q => b.At(V3(q))).ToArray(); }
    static string Save(Transform w) { PrefabUtility.SaveAsPrefabAssetAndConnect(w.gameObject, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return ", saved"; }

    public static string Import() { AlpSlope.Use("village"); var log = AlpBuild.Import(); AlpBuild.Tex(D + "LarchTrees.png", 2048, true, true, TextureWrapMode.Clamp, 5); AlpBuild.Model(D + "VillageDeep.fbx", false); return log; }
    public static string Place() { AlpSlope.Use("village"); var log = AlpBuild.Place(); log += "; " + AlpBend.Go("slope", true); Woods(); log += Sharp(World); return log + "; " + Deep(); }
    // its own sheet of trees: three firs and the golden larch (tools/village_larch.py); Trees.png itself serves other mountains too
    static void Woods() {
        var from = AssetDatabase.LoadAssetAtPath<Material>(D + "Materials/Trees.mat"); var p = D + "Materials/LarchTrees.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(from); AssetDatabase.CreateAsset(m, p); } else { m.shader = from.shader; m.CopyPropertiesFromMaterial(from); }
        m.name = "LarchTrees"; m.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(D + "LarchTrees.png")); EditorUtility.SetDirty(m); // a material of its own: placing any mountain writes the plain sheet into Trees.mat, which all of them share
        foreach (var r in World.GetComponentsInChildren<Renderer>(true)) { var a = r.sharedMaterials; bool hit = false; for (int i = 0; i < a.Length; i++) if (a[i] == from) { a[i] = m; hit = true; } if (hit) { r.sharedMaterials = a; EditorUtility.SetDirty(r); } }
        AssetDatabase.SaveAssets();
    }
    // small pieces would turn simple too soon: houses and fences keep one step more, the quarry's sawn walls and the square at the finish stay whole while they are near
    // only the distances at which a section turns simpler and then one mesh, on a mountain that is built and lit already. SetLODs measures size and middle anew, both go back to what Deep gives them
    public static string Reach() {
        var w = World; int n = 0; float size = 0, moved = 0;
        foreach (Transform sec in w.Find("Far")) { var g = sec.GetComponent<LODGroup>(); var l = g.GetLODs(); size = Mathf.Max(size, g.size); var was = g.localReferencePoint; float end = l[3].screenRelativeTransitionHeight; l[0].screenRelativeTransitionHeight = High(Stay(int.Parse(sec.name.Substring(8)))); l[1].screenRelativeTransitionHeight = High(Mid); l[2].screenRelativeTransitionHeight = High(Last); l[3].screenRelativeTransitionHeight = Mathf.Min(end, High(Last + 30)); g.SetLODs(l); g.size = 100; var at = Middle(w, sec.name.Substring(8)); moved = Mathf.Max(moved, (at - was).magnitude); g.localReferencePoint = at; EditorUtility.SetDirty(g); n++; }
        return $"{n} sections one mesh from {Mid} m on, the simpler one from {Last} m on, size was up to {size:0.0}, middles moved up to {moved:0.0} m" + Save(w);
    }
    // how far a section stays whole. The village itself is the dearest place, all its houses stand close together; 11 has the log hut over the line, its thinned walls have slits
    static float Stay(int num) => num == 11 ? 300 : num >= 8 && num <= 13 ? 150 : num < 8 ? 175 : Whole;
    static float High(float metres) => 100 / (2 * metres * Mathf.Tan(97 * .5f * Mathf.Deg2Rad));
    static Vector3 Middle(Transform w, string id) { var ground = w.Find("Terrain/Terrain_" + id); var b = ground.GetComponent<MeshFilter>().sharedMesh.bounds; var at = b.center; if (ground.GetComponent<MeshCollider>().Raycast(new Ray(w.position + new Vector3(at.x, b.max.y + 50, at.z), Vector3.down), out var hit, 1000)) at.y = hit.point.y - w.position.y; return at; }
    public static string Sharpen() => Sharp(World) + Save(World);
    static string Sharp(Transform w) { int n = 0; var bend = Bend.Of(D); var flume = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["rails"].Where(q => ((string)q["id"]).StartsWith("flume")).SelectMany(q => q["points"]).Select(q => w.position + bend.At(V3(q))).ToArray(); foreach (Transform t in w.Find("Props")) { var r = t.GetComponent<MeshRenderer>(); int i = int.Parse(t.name.Split('_')[1]); bool stay = i >= 13 && i <= 15 && flume.Any(q => r.bounds.SqrDistance(q) < 4) || i >= 21 && i <= 24 || i >= 35 && i <= 41 || i >= 47; /* the mill's flume, the gorge's ledge road and the covered bridge are ridden: a thinned deck shows as stripes ahead of the board; of the mill's sections only the pieces at the flume */ r.forceMeshLod = (short)(stay ? 0 : -1); r.meshLodSelectionBias = stay ? 0 : -1.4f; /* not less: from -1 on the houses' walls get holes */ EditorUtility.SetDirty(r); n++; } return $", {n} pieces of props kept sharper"; }
    // the third step, and the middle each section is measured from: on its own snow, in the bent mountain
    public static string Deep() { AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var w = World; if (PrefabUtility.IsPartOfPrefabInstance(w)) PrefabUtility.UnpackPrefabInstance(w.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); if (!File.Exists(Shot)) { var none = new Texture2D(4, 4); File.WriteAllBytes(Shot, none.EncodeToPNG()); AssetDatabase.ImportAsset(Shot); }
        var mat = AlpBuild.Mat(D + "Materials/", "Deep", "Alpspace/Deep", ("_MainTex", Shot)); var deep = AssetDatabase.LoadAllAssetsAtPath(D + "VillageDeep.fbx").OfType<Mesh>().ToDictionary(m => m.name); Directory.CreateDirectory(D + "Light/Far"); int tris = 0, last = 0, firs = 0; float moved = 0;
        foreach (Transform sec in w.Find("Far")) {
            var id = sec.name.Substring(8); int num = int.Parse(id); var g = sec.GetComponent<LODGroup>(); var l = g.GetLODs(); float end = l.Length > 2 ? l[l.Length - 1].screenRelativeTransitionHeight : 0; var trees = Firs(w.Find("Trees/Trees_" + id)); var two = new Renderer[2];
            for (int k = 0; k < 2; k++) {
                var name = (k == 0 ? "FarDeep_" : "FarLast_") + id; var c = Card(deep[name], name, Tile(num, k), trees.Where(t => t.hi - t.lo > (k == 0 ? 3 : 5.5f)).ToList()); if (k == 0) { tris += (int)c.GetIndexCount(0) / 3; firs += trees.Count; } else last += (int)c.GetIndexCount(0) / 3;
                var old = sec.Find(name); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var o = new GameObject(name); o.transform.SetParent(sec, false); o.AddComponent<MeshFilter>().sharedMesh = c; var r = o.AddComponent<MeshRenderer>(); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.sharedMaterial = mat; two[k] = r;
            }
            foreach (var x in l[1].renderers) if (x && (x.name.StartsWith("FarRocks") || x.name.StartsWith("FarStuff"))) { var q = x.GetComponent<MeshFilter>().sharedMesh; if (q.lodCount < 2 && q.GetIndexCount(0) > 1200) MeshLodUtility.GenerateMeshLods(q, 3); q.lodSelectionCurve = new Mesh.LodSelectionCurve(1, 9.6f); EditorUtility.SetDirty(q); }
            g.SetLODs(new[] { new LOD(High(Stay(num)), Near(w, id)), new LOD(High(Mid), l[1].renderers), new LOD(High(Last), new[] { two[0] }), new LOD(Mathf.Min(end, High(Last + 30)), new[] { two[1] }) }); g.size = 100; var at = Middle(w, id); moved = Mathf.Max(moved, (at - g.localReferencePoint).magnitude); g.localReferencePoint = at; EditorUtility.SetDirty(g);
        }
        return $"deep: {tris} triangles, {last} the simpler ones, {firs} firs, middles moved up to {moved:0} m" + Save(w);
    }
    const string Shot = D + "Deep.png"; const int Page = 4096, Cell = 512; // the picture: 8 by 8 cells, one for each section, one for the firs, then four of the simpler ones to a cell
    static Rect Tile(int i, int level) { if (level == 0) return new Rect(i % 8 * Cell, i / 8 * Cell, Cell, Cell); int c = 50 + i / 4, h = Cell / 2; return new Rect(c % 8 * Cell + i % 2 * h, c / 8 * Cell + i / 2 % 2 * h, h, h); }
    static readonly Rect Wood = new Rect(49 % 8 * Cell, 49 / 8 * Cell, Cell, Cell / 2);
    // the real trees, each two crossed cards: where it stands, how high and wide, which picture, and its light at the foot and the top
    static List<(Vector2 at, float lo, float hi, float half, Rect uv, Color foot, Color top)> Firs(Transform t) {
        var o = new List<(Vector2 at, float lo, float hi, float half, Rect uv, Color foot, Color top)>(); if (!t) return o; var m = t.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var u = m.uv; var c = m.colors; var tri = m.triangles; var up = Enumerable.Range(0, v.Length).ToArray(); int Top(int i) { while (up[i] != i) i = up[i] = up[up[i]]; return i; }
        for (int k = 0; k < tri.Length; k += 3) { up[Top(tri[k + 1])] = Top(tri[k]); up[Top(tri[k + 2])] = Top(tri[k]); }
        foreach (var card in Enumerable.Range(0, v.Length).GroupBy(Top)) {
            var i = card.ToArray(); if (i.Length < 4) continue; float lo = i.Min(k => v[k].y), hi = i.Max(k => v[k].y), x0 = i.Min(k => v[k].x), x1 = i.Max(k => v[k].x), z0 = i.Min(k => v[k].z), z1 = i.Max(k => v[k].z); var at = new Vector2((x0 + x1) / 2, (z0 + z1) / 2); if (o.Any(q => (q.at - at).sqrMagnitude < .5f && Mathf.Abs(q.lo - lo) < 2)) continue;
            Color Mean(IEnumerable<int> s) { var a = s.Select(k => c[k]).ToArray(); return a.Aggregate(Color.clear, (p, q) => p + q) / a.Length; } float mid = (lo + hi) / 2; float ux = i.Min(k => u[k].x), uy = i.Min(k => u[k].y); o.Add((at, lo, hi, new Vector2(x1 - x0, z1 - z0).magnitude / 2, new Rect(ux, uy, i.Max(k => u[k].x) - ux, i.Max(k => u[k].y) - uy), Mean(i.Where(k => v[k].y <= mid)), Mean(i.Where(k => v[k].y >= mid))));
        }
        return o;
    }
    static Mesh Card(Mesh from, string name, Rect tile, List<(Vector2 at, float lo, float hi, float half, Rect uv, Color foot, Color top)> firs) {
        var v = from.vertices.ToList(); var uv = from.uv.Select(q => new Vector2(tile.x + q.x * tile.width, tile.y + q.y * tile.height) / Page).ToList(); var side = v.Select(_ => Vector2.zero).ToList(); var col = v.Select(_ => new Color32(255, 255, 255, 0)).ToList(); var tri = from.triangles.ToList();
        foreach (var f in firs) { int k = v.Count; foreach (var (s, h) in new[] { (-1, 0), (-1, 1), (1, 1), (1, 0) }) { v.Add(new Vector3(f.at.x, h == 0 ? f.lo : f.hi, f.at.y)); side.Add(new Vector2(s * f.half, 0)); var q = new Vector2(s < 0 ? f.uv.xMin : f.uv.xMax, h == 0 ? f.uv.yMin : f.uv.yMax); uv.Add(new Vector2(Wood.x + q.x * Wood.width, Wood.y + q.y * Wood.height) / Page); col.Add((Color)((h == 0 ? f.foot : f.top) * (1.12f / 1.5f))); } tri.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        var m = new Mesh { name = name }; m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, side); m.SetColors(col); m.SetTriangles(tri, 0); m.RecalculateBounds(); var b = m.bounds; b.Expand(6); m.bounds = b;
        var p = D + "Light/Far/" + name + ".asset"; AssetDatabase.DeleteAsset(p); AssetDatabase.CreateAsset(m, p); return m; // a new file: copied over the old one the graphics card goes on drawing the old shape
    }
    // the workshop with its light: opened again it shows none, and the far copies that borrow the near one's map stay dark even after Bakery has handed its maps out
    public static string Lit() {
        var w = World; ftLightmaps.RefreshFull(); int n = 0; foreach (Transform sec in w.Find("Far")) { var id = sec.name.Substring(8); foreach (var (f, k) in new[] { ("FarTerrain_", "Terrain/Terrain_"), ("FarBasalt_", "Basalt/Basalt_") }) { var a = sec.Find(f + id); var b = w.Find(k + id); if (!a || !b) continue; var r = a.GetComponent<MeshRenderer>(); var q = b.GetComponent<MeshRenderer>(); r.lightmapIndex = q.lightmapIndex; r.lightmapScaleOffset = q.lightmapScaleOffset; if (r.lightmapIndex >= 0 && r.lightmapIndex < 60000) n++; } }
        return $"{LightmapSettings.lightmaps.Length} maps, {n} far pieces share the near one's";
    }
    // photographs every section as it stands there close by, lit, without haze, from nine sides, and lays that over its far meshes. After Finish, and again whenever light or models change
    public static string Paint(string check) {
        var log = Lit(); var w = World; var clock = System.Diagnostics.Stopwatch.StartNew(); const int S = 2048; Shader Own(string body) { var s = ShaderUtil.CreateShaderAsset(body, true); if (ShaderUtil.ShaderHasError(s)) throw new Exception(string.Join("; ", ShaderUtil.GetShaderMessages(s).Select(q => q.message + " " + q.line))); return s; }
        var where = new Material(Own(WhereCode)); var lay = new Material(Own(LayCode)); var bend = Bend.Of(D); var everything = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None); var off = everything.Select(r => r.forceRenderingOff).ToArray(); var groups = w.Find("Far").GetComponentsInChildren<LODGroup>(); var deep = AssetDatabase.LoadAllAssetsAtPath(D + "VillageDeep.fbx").OfType<Mesh>().ToDictionary(m => m.name); var page = new Color32[Page * Page];
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.orthographic = true; cam.aspect = 1; cam.nearClipPlane = -450; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.clear; cam.allowMSAA = false;
        var seen = new RenderTexture(S, S, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear) { filterMode = FilterMode.Bilinear }; var pos = new RenderTexture(S, S, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear) { filterMode = FilterMode.Point }; seen.Create(); pos.Create(); cam.targetTexture = seen; int bare = 0; var forced = new List<(MeshRenderer r, short was)>();
        try {
            foreach (var r in everything) r.forceRenderingOff = true;
            foreach (var g in groups) {
                var id = g.name.Substring(8); int num = int.Parse(id); var near = Near(w, id).Where(r => !r.name.StartsWith("Trees")).Cast<MeshRenderer>().ToArray(); g.ForceLOD(0); foreach (var r in near) { r.forceRenderingOff = false; forced.Add((r, r.forceMeshLod)); r.forceMeshLod = 0; }
                var both = new[] { deep["FarDeep_" + id], deep["FarLast_" + id] }; var sum = both.Select((_, k) => { var t = new RenderTexture(Cell * 2 >> k, Cell * 2 >> k, 0, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); t.Create(); RenderTexture.active = t; GL.Clear(false, true, Color.clear); return t; }).ToArray();
                var pts = both[0].vertices.Select(p => w.TransformPoint(p)).ToArray(); var mid = pts.Aggregate(Vector3.zero, (a, b) => a + b) / pts.Length; float yaw = bend.Yaw(new Vector3(0, 0, num * 100 + 50));
                for (int k = 0; k < 9; k++) {
                    var q = k == 0 ? Quaternion.Euler(90, yaw, 0) : Quaternion.Euler(k < 5 ? 12 : 45, yaw + (k < 5 ? k * 90 : k * 90 + 45), 0); var inv = Quaternion.Inverse(q); var box = new Bounds(inv * (pts[0] - mid), Vector3.zero); foreach (var p in pts) box.Encapsulate(inv * (p - mid)); box.Expand(4); go.transform.SetPositionAndRotation(mid + q * new Vector3(box.center.x, box.center.y, 0), q); cam.orthographicSize = Mathf.Max(box.extents.x, box.extents.y); cam.Render();
                    var view = cam.worldToCameraMatrix; where.SetMatrix("_ToClip", GL.GetGPUProjectionMatrix(cam.projectionMatrix, true) * view); where.SetVector("_Mid", mid); var cmd = new CommandBuffer(); cmd.SetRenderTarget(pos); cmd.ClearRenderTarget(true, true, Color.clear); foreach (var r in near) { cmd.SetGlobalMatrix("_Obj", r.localToWorldMatrix); var m = r.GetComponent<MeshFilter>().sharedMesh; for (int z = 0; z < m.subMeshCount; z++) cmd.DrawMesh(m, r.localToWorldMatrix, where, z, 0); }
                    lay.SetTexture("_Seen", seen); lay.SetTexture("_Pos", pos); lay.SetMatrix("_ToView", cam.projectionMatrix * view); lay.SetVector("_Mid", mid); lay.SetVector("_Eye", go.transform.position); lay.SetVector("_Dir", go.transform.forward); cmd.SetGlobalMatrix("_Obj", w.localToWorldMatrix); for (int z = 0; z < 2; z++) { cmd.SetRenderTarget(sum[z]); cmd.DrawMesh(both[z], w.localToWorldMatrix, lay, 0, 0); }
                    Graphics.ExecuteCommandBuffer(cmd); cmd.Release();
                    if (check != "" && num == 13 && k < 6) { RenderTexture.active = seen; var t = new Texture2D(S, S, TextureFormat.RGBAHalf, false, true); t.ReadPixels(new Rect(0, 0, S, S), 0, 0); var c = t.GetPixels(); var o = new Texture2D(S / 4, S / 4, TextureFormat.RGB24, false); o.SetPixels(Enumerable.Range(0, S * S / 16).Select(e => (c[e / (S / 4) * 4 * S + e % (S / 4) * 4] / 1.5f).gamma).ToArray()); File.WriteAllBytes(check + k + ".jpg", o.EncodeToJPG(85)); UnityEngine.Object.DestroyImmediate(t); UnityEngine.Object.DestroyImmediate(o); }
                }
                for (int z = 0; z < 2; z++) { int n = sum[z].width; RenderTexture.active = sum[z]; var t = new Texture2D(n, n, TextureFormat.RGBAFloat, false, true); t.ReadPixels(new Rect(0, 0, n, n), 0, 0); bare += Fill(t.GetRawTextureData<Vector4>().ToArray(), n, page, Tile(num, z)); UnityEngine.Object.DestroyImmediate(t); RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(sum[z]); }
                foreach (var r in near) r.forceRenderingOff = true; g.ForceLOD(-1);
            }
        } finally { foreach (var (r, was) in forced) r.forceMeshLod = was; for (int i = 0; i < everything.Length; i++) everything[i].forceRenderingOff = off[i]; foreach (var g in groups) g.ForceLOD(-1); RenderTexture.active = null; cam.targetTexture = null; foreach (var x in new UnityEngine.Object[] { go, seen, pos, where, lay }) UnityEngine.Object.DestroyImmediate(x); }
        var sheet = new Texture2D(2, 2); sheet.LoadImage(File.ReadAllBytes(D + "LarchTrees.png")); int fx = sheet.width / (int)Wood.width, fy = sheet.height / (int)Wood.height; var leaf = sheet.GetPixels32();
        for (int y = 0; y < Wood.height; y++) for (int x = 0; x < Wood.width; x++) { int r = 0, g = 0, b = 0, a = 0, n = 0; for (int j = 0; j < fy; j++) for (int i = 0; i < fx; i++) { var c = leaf[(y * fy + j) * sheet.width + x * fx + i]; int e = c.a + 1; r += c.r * e; g += c.g * e; b += c.b * e; a += c.a; n += e; } page[((int)Wood.y + y) * Page + (int)Wood.x + x] = new Color32((byte)(r / n), (byte)(g / n), (byte)(b / n), (byte)(a / (fx * fy))); }
        var done = new Texture2D(Page, Page, TextureFormat.RGBA32, false); done.SetPixels32(page); File.WriteAllBytes(Shot, done.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(done); UnityEngine.Object.DestroyImmediate(sheet); AssetDatabase.ImportAsset(Shot); AlpBuild.Tex(Shot, Page, true, true, TextureWrapMode.Clamp, 6);
        return $"{log}; 49 sections photographed in {clock.Elapsed.TotalSeconds:0} s, {100f * bare / (49 * 1280 * 1024):0}% of the picture is margin, {new FileInfo(Shot).Length / 1e6:0.0} MB";
    }
    // the sum of all views made into colours; what no view reached takes the colour beside it, so no seam shows in the smaller mips
    static int Fill(Vector4[] p, int n, Color32[] page, Rect to) {
        int bare = 0; for (int i = 0; i < p.Length; i++) { if (p[i].w > 1e-9f) { p[i] /= p[i].w; p[i].w = 1; } else { p[i] = Vector4.zero; bare++; } } var l = new List<Vector4[]> { p };
        for (int k = n; k > 1; k /= 2) { var a = l[l.Count - 1]; int h = k / 2; var b = new Vector4[h * h]; for (int y = 0; y < h; y++) for (int x = 0; x < h; x++) { var s = a[2 * y * k + 2 * x] + a[2 * y * k + 2 * x + 1] + a[(2 * y + 1) * k + 2 * x] + a[(2 * y + 1) * k + 2 * x + 1]; b[y * h + x] = s.w > 0 ? s / s.w : s; } l.Add(b); }
        for (int q = l.Count - 2; q >= 0; q--) { int k = n >> q; var a = l[q]; var b = l[q + 1]; for (int y = 0; y < k; y++) for (int x = 0; x < k; x++) if (a[y * k + x].w <= 0) a[y * k + x] = b[y / 2 * (k / 2) + x / 2]; }
        for (int y = 0; y < n / 2; y++) for (int x = 0; x < n / 2; x++) { var s = (p[2 * y * n + 2 * x] + p[2 * y * n + 2 * x + 1] + p[(2 * y + 1) * n + 2 * x] + p[(2 * y + 1) * n + 2 * x + 1]) / 6f; var c = (Color32)new Color(Mathf.Clamp01(s.x), Mathf.Clamp01(s.y), Mathf.Clamp01(s.z)).gamma; c.a = 255; page[((int)to.y + y) * Page + (int)to.x + x] = c; }
        return bare;
    }
    // where in the world each point of a photograph lies
    const string WhereCode = @"Shader ""Hidden/VillageWhere"" { SubShader { Tags { ""RenderPipeline""=""UniversalPipeline"" } Pass { Cull Off ZWrite On ZTest LEqual
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#include ""Assets/Alpspace/Shaders/Alp.hlsl""
float4x4 _ToClip, _Obj; float3 _Mid;
struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
V vert(float4 v : POSITION) { V o; o.ws = mul(_Obj, float4(v.xyz, 1)).xyz; o.pos = mul(_ToClip, float4(o.ws, 1)); o.ws -= _Mid; return o; }
float4 frag(V i) : SV_Target { return float4(i.ws, 1); }
ENDHLSL } } }";
    // a far mesh laid out flat in its cell; every point asks the photograph what stands there, most where the surface looks at the camera and what was seen lies close to it
    const string LayCode = @"Shader ""Hidden/VillageLay"" { SubShader { Tags { ""RenderPipeline""=""UniversalPipeline"" } Pass { Cull Off ZWrite Off ZTest Always Blend One One
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#include ""Assets/Alpspace/Shaders/Alp.hlsl""
float4x4 _ToView, _Obj; float3 _Mid, _Eye, _Dir; TEXTURE2D(_Seen); SAMPLER(sampler_Seen); TEXTURE2D(_Pos); SAMPLER(sampler_Pos);
struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; };
V vert(float4 v : POSITION, float3 n : NORMAL, float2 uv : TEXCOORD0) { V o; o.ws = mul(_Obj, float4(v.xyz, 1)).xyz; o.n = mul((float3x3)_Obj, n); o.pos = float4(uv * 2 - 1, .5, 1);
#if UNITY_UV_STARTS_AT_TOP
o.pos.y = -o.pos.y;
#endif
return o; }
float4 frag(V i) : SV_Target {
float2 uv = mul(_ToView, float4(i.ws, 1)).xy * .5 + .5; if (any(uv < 0) || any(uv > 1)) return 0;
float4 q = SAMPLE_TEXTURE2D_LOD(_Pos, sampler_Pos, uv, 0); if (q.w < .5) return 0; float3 p = q.xyz + _Mid; float d = distance(p, i.ws), f = dot(normalize(i.n), -_Dir);
float g = pow(saturate(f), 4) * exp(-d * d / 10) * step(d, 9) + 1e-5 * saturate(f + .35) * step(d, 25); if (g <= 0) return 0;
float3 c = SAMPLE_TEXTURE2D_LOD(_Seen, sampler_Seen, uv, 0).rgb, v = p - _Eye; float l = max(length(v), .01), a = (1 - exp(-l * .00045 - l * l * 3.6e-7)) * .93; c = max(0, (c - AlpHaze(v / l) * a) / (1 - a));
return float4(c, 1) * g; }
ENDHLSL } } }";
    // everything of a section that is drawn whole: heavy rocks and props come in pieces (tools/village_split.py: Rocks_12, Rocks2_12 ...), each simpler by its own distance
    static Renderer[] Near(Transform w, string id) => new[] { "Terrain", "Rocks", "Props", "Basalt", "Trees" }.SelectMany(k => Pieces(w, k, id)).ToArray();
    static IEnumerable<Renderer> Pieces(Transform w, string kind, string id) => w.Find(kind).Cast<Transform>().Where(t => t.name.EndsWith("_" + id)).Select(t => (Renderer)t.GetComponent<MeshRenderer>());
    // what no rider can see from far away is not drawn there: from the middle of the run and both its sides, on the snow and high in the air, rays to every section's snow and stone
    public static string Seen() {
        var w = World; Physics.SyncTransforms(); var line = Line(); var from = new List<Vector3>(); for (int i = 0; i + 3 < line.Length; i += 4) { var f = line[i + 3] - line[i]; f.y = 0; var side = Vector3.Cross(Vector3.up, f.normalized); foreach (var u in new[] { -45f, 0f, 45f }) { var p = OnSnow(line[i] + side * u, 60); from.Add(p + Vector3.up * 2.5f); from.Add(p + Vector3.up * 28); } }
        var log = ""; int cut = 0; foreach (Transform sec in w.Find("Far")) {
            var g = sec.GetComponent<LODGroup>(); var l = g.GetLODs(); var m = sec.Find("FarDeep_" + sec.name.Substring(8)).GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var n = m.normals; var at = w.position + g.localReferencePoint; float far = Last;
            var to = Enumerable.Range(0, 90).Select(k => k * v.Length / 90).Select(k => w.position + v[k] + n[k] * 1.5f + Vector3.up * 3).ToArray();
            foreach (var p in from) { float d = Vector3.Distance(p, at); if (d <= far || d > 1650) continue; foreach (var q in to) if (!Physics.Linecast(p, q, 1 << 14, QueryTriggerInteraction.Ignore)) { far = d; break; } }
            float end = far + 60, s = 100 / (2 * 260 * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); l[3].screenRelativeTransitionHeight = end > 1550 ? 0 : s * 260 / end; if (end <= 1550) cut++; g.SetLODs(l); g.size = 100; g.localReferencePoint = at - w.position; log += $" {sec.name.Substring(8)}:{end:0}";
        }
        return $"hidden from some distance on: {cut} sections;" + log + Save(w);
    }
    // sections with signs have a map of their own with every mesh laid out over all of it, so their further pieces get one each
    public static string Light() {
        AlpSlope.Use("village"); var log = AlpLight.Setup(false); var w = World; int own = 0;
        foreach (var kind in new[] { "Props", "Rocks" }) foreach (Transform t in w.Find(kind)) { var head = t.name.Split('_')[0]; if (head == kind) continue; var pick = t.GetComponent<BakeryLightmapGroupSelector>(); if (!pick.lmgroupAsset.name.StartsWith("Signs_")) continue; pick.lmgroupAsset = AlpLight.Group("Signs" + head.Substring(kind.Length) + "_" + t.name.Split('_')[1], 256, BakeryLightmapGroup.ftLMGroupMode.OriginalUV); own++; }
        // AlpLight hangs the lamps of the bake where they are on the straight mountain: here on the bent one; and daylight falls down the shafts of the hewn hall
        var bend = Bend.Of(D); var lights = GameObject.Find("Light").transform; int hung = 0; var hall = new List<Vector3>(); foreach (Transform t in lights) if (t.name == "Soak") { var p = t.position - w.position; t.position = w.position + bend.At(p); hung++; if (p.z > 3985 && p.z < 4112) { hall.Add(p); var l = t.GetComponent<BakeryPointLight>(); l.intensity *= 1.7f; l.cutoff *= 1.6f; } }
        foreach (var g in hall.GroupBy(p => Mathf.RoundToInt(p.z / 4))) { var p = g.Aggregate(Vector3.zero, (a, b) => a + b) / g.Count() + Vector3.up * 3.5f; var o = new GameObject("Shaft").AddComponent<BakeryPointLight>(); o.transform.SetParent(lights); o.transform.position = w.position + bend.At(p); o.color = new Color(.70f, .82f, 1).gamma; o.intensity = 1.9f; o.cutoff = 34; o.shadowSpread = 2.5f; o.realisticFalloff = false; o.samples = 8; o.indirectIntensity = 1; }
        return log + ", pieces with a map of their own " + own + ", lamps moved onto the bent run " + hung + ", in the hall " + hall.Count + Save(w);
    }
    public static string Finish() { AlpSlope.Use("village"); var log = AlpLight.Finish(); return log + Middle(World) + Save(World); }
    // AlpLight.Finish lights far rocks and props from the first piece only: here from all of them
    static string Middle(Transform w) {
        var maps = LightmapSettings.lightmaps; var read = new Dictionary<int, AlpLight.Picture>(); int n = 0, none = 0; const float Side = 2; Vector3Int Cell(Vector3 z) => Vector3Int.FloorToInt(z / Side);
        foreach (Transform sec in w.Find("Far")) foreach (var (far, kind, file) in new[] { ("FarRocks_", "Rocks", "RocksFar.fbx"), ("FarStuff_", "Props", "Far.fbx") }) {
            var id = sec.name.Substring(8); var f = sec.Find(far + id); if (!f) continue; var cells = new Dictionary<Vector3Int, List<(Vector3 p, Vector3 n, Color c)>>();
            foreach (var r in Pieces(w, kind, id)) {
                if (r.lightmapIndex < 0 || r.lightmapIndex > 60000) continue; if (!read.TryGetValue(r.lightmapIndex, out var pic)) read[r.lightmapIndex] = pic = AlpLight.Read(AssetDatabase.GetAssetPath(maps[r.lightmapIndex].lightmapColor));
                var q = r.GetComponent<MeshFilter>().sharedMesh; var a = q.vertices; var an = q.normals; var uv = q.uv2; var st = r.lightmapScaleOffset; for (int k = 0; k < a.Length; k++) { var c = Cell(a[k]); if (!cells.TryGetValue(c, out var li)) cells[c] = li = new List<(Vector3, Vector3, Color)>(); li.Add((a[k], an[k], pic.At(new Vector2(uv[k].x * st.x + st.z, uv[k].y * st.y + st.w)))); }
            }
            var m = f.GetComponent<MeshFilter>().sharedMesh; var b = m.vertices; var bn = m.normals; var src = AssetDatabase.LoadAllAssetsAtPath(D + "Village" + file).OfType<Mesh>().First(z => z.name == far + id).colors; var o = new Color32[b.Length];
            for (int k = 0; k < b.Length; k++) {
                var c0 = Cell(b[k]); Color sum = Color.clear; float ws = 0; for (int R = 1; R <= 4 && ws <= 0; R++) for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) if (cells.TryGetValue(c0 + new Vector3Int(x, y, z), out var li)) foreach (var e in li) { float d = (e.p - b[k]).sqrMagnitude, dot = Mathf.Max(0, Vector3.Dot(e.n, bn[k])); if (dot < .3f || d > 16 * R) continue; float g = dot * dot / (d + .04f); sum += e.c * g; ws += g; }
                if (ws <= 0) none++; var l = ws > 0 ? sum / ws : new Color(.2f, .24f, .4f); var t = src.Length > k ? src[k] : Color.white; o[k] = kind == "Rocks" ? (Color32)new Color(l.r / 1.5f, l.g / 1.5f, l.b / 1.5f, t.g) : (Color32)new Color(l.r * t.r / 1.5f, l.g * t.g / 1.5f, l.b * t.b / 1.5f, t.a);
            }
            m.colors32 = o; EditorUtility.SetDirty(m); n += b.Length;
        }
        return $", far corners lit {n}, {none} of them guessed";
    }

    // the rider's eye every so many metres down the line; look: metres ahead it looks at. "z,aside,up,yaw,pitch;..." for places of one's own
    static Texture2D Take(Camera cam, RenderTexture rt, Texture2D tex, int i, int cols, int rows, int w, int h) { cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), (i % cols) * w, (rows - 1 - i / cols) * h); return tex; }
    static string Pictures(string file, List<(Vector3 p, Quaternion q)> eyes, int cols, int w, int h, float fov) {
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox; int rows = (eyes.Count + cols - 1) / cols; var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var tex = new Texture2D(w * cols, h * rows, TextureFormat.RGB24, false);
        for (int i = 0; i < eyes.Count; i++) { go.transform.SetPositionAndRotation(eyes[i].p, eyes[i].q); Take(cam, rt, tex, i, cols, rows, w, h); }
        RenderTexture.active = null; tex.Apply(); File.WriteAllBytes(file, tex.EncodeToJPG(86)); UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); return file + " " + eyes.Count;
    }
    static Vector3 OnSnow(Vector3 p, float over) { p += World.position; return Physics.Raycast(p + Vector3.up * over, Vector3.down, out var hit, 400, 1 << 14) ? hit.point : p; }
    public static string Ride(string file, float z0, float z1, float step) {
        Physics.SyncTransforms(); var b = Bend.Of(D); var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json"))["line"].Select(V3).ToArray(); Vector3 At(float z) { int i = Mathf.Clamp(Array.FindIndex(line, q => q.z >= z), 1, line.Length - 1); return b.At(Vector3.Lerp(line[i - 1], line[i], Mathf.InverseLerp(line[i - 1].z, line[i].z, z))); }
        var eyes = new List<(Vector3, Quaternion)>(); for (float z = z0; z <= z1; z += step) { var p = OnSnow(At(z), 3) + Vector3.up * 1.7f; var q = OnSnow(At(z + 32), 3) + Vector3.up * 1.2f; eyes.Add((p, Quaternion.LookRotation(q - p + Vector3.up * 1.5f))); } return Pictures(file, eyes, 3, 800, 500, 78);
    }
    public static string At(string file, string shots) {
        Physics.SyncTransforms(); var b = Bend.Of(D); var line = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "course.json")); var mid = line["centre"] != null ? line["centre"].Select(V3).ToArray() : line["line"].Select(V3).ToArray(); var eyes = new List<(Vector3, Quaternion)>();
        foreach (var s in shots.Split(';')) { var q = s.Split(',').Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); int i = Mathf.Clamp(Array.FindIndex(mid, m => m.z >= q[0]), 1, mid.Length - 1); var m0 = Vector3.Lerp(mid[i - 1], mid[i], Mathf.InverseLerp(mid[i - 1].z, mid[i].z, q[0])); var p = new Vector3(m0.x + q[1], m0.y, q[0]); var top = World.position + b.At(p); foreach (var h in Physics.RaycastAll(top + Vector3.up * 120, Vector3.down, 400, 1 << 14)) if (h.collider.name.StartsWith("Terrain")) top = h.point; eyes.Add((top + Vector3.up * q[2], Quaternion.Euler(q[4], q[3] + b.Yaw(p), 0))); }
        return Pictures(file, eyes, 2, 1000, 620, 80);
    }

    // what a Quest 2 sized view would be sent, all the way down the line and looking round at some places; the simpler versions a mesh carries itself (MeshLods) count by how big it looks
    public static string Cost(int every) {
        var world = World; var line = Line(); var groups = new Dictionary<Renderer, (LODGroup g, int k)>(); foreach (var g in world.GetComponentsInChildren<LODGroup>()) { var l = g.GetLODs(); for (int k = 0; k < l.Length; k++) foreach (var r in l[k].renderers) if (r) groups[r] = groups.TryGetValue(r, out var had) && had.g == g ? (g, had.k | 1 << k) : (g, 1 << k); }
        var all = world.GetComponentsInChildren<MeshRenderer>().Where(r => r.enabled).Select(r => { var m = r.GetComponent<MeshFilter>().sharedMesh; return (r, b: r.bounds, t: Enumerable.Range(0, m.subMeshCount).Sum(k => (int)m.GetIndexCount(k) / 3), lods: m.lodCount, m); }).ToArray();
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); var rows = new List<(int t, int d, string w)>();
        int Tris((MeshRenderer r, Bounds b, int t, int lods, Mesh m) a, Vector3 p) { if (a.lods < 2 || a.r.forceMeshLod == 0) return a.t; float d = Mathf.Max(.1f, Vector3.Distance(p, a.b.center) - a.b.extents.magnitude * 0), px = a.b.extents.magnitude * 1920 / (d * tan); var c = a.m.lodSelectionCurve; int k = Mathf.Clamp(Mathf.FloorToInt(c.lodBias - c.lodSlope * Mathf.Log(px, 2) + a.r.meshLodSelectionBias), 0, a.lods - 1); return (int)a.m.GetLod(0, k).indexCount / 3; }
        void See(Vector3 p, Quaternion q, string n) { go.transform.SetPositionAndRotation(p, q); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => { if (!GeometryUtility.TestPlanesAABB(f, a.b)) return false; if (!groups.TryGetValue(a.r, out var l)) return true; float d = Vector3.Distance(p, l.g.transform.TransformPoint(l.g.localReferencePoint)), s = l.g.size * l.g.transform.lossyScale.x / (2 * d * tan); var h = l.g.GetLODs(); int k = 0; while (k < h.Length && s < h[k].screenRelativeTransitionHeight) k++; return k < h.Length && (l.k & 1 << k) != 0; }).ToArray(); rows.Add((on.Sum(a => Tris(a, p)), on.Length, n + ": " + string.Join(", ", on.GroupBy(a => a.r.name.Split('_')[0]).Select(g => $"{g.Key} {g.Sum(a => Tris(a, p)) / 1000f:0.0}k in {g.Count()}")))); }
        for (int i = 0; i + 6 < line.Length; i += every) { var p = world.position + line[i] + Vector3.up * 1.6f; var q = Quaternion.LookRotation(line[i + 6] - line[i]); See(p, q, $"point {i} ahead"); if (i % (every * 3) == 0) for (int y = 60; y < 360; y += 60) See(p, Quaternion.Euler(5, y, 0), $"point {i} yaw {y}"); }
        UnityEngine.Object.DestroyImmediate(go); int Mean(Func<(int t, int d, string w), int> k) => rows.Select(k).OrderBy(t => t).ElementAt(rows.Count / 2); return $"{rows.Count} views, triangles: median {Mean(r => r.t)}, most {rows.Max(r => r.t)}; draws: median {Mean(r => r.d)}, most {rows.Max(r => r.d)}\n" + string.Join("\n", rows.OrderByDescending(r => r.t).Take(14).Concat(rows.OrderByDescending(r => r.d).Take(3)).Select(r => $"{r.t} / {r.d} {r.w}"));
    }
    // packs the mountain for the platform Unity is set to, only to weigh it: output/long_village/bundle, nothing the page loads
    public static string Pack() {
        var o = "output/long_village/bundle"; Directory.CreateDirectory(o); var m = BuildPipeline.BuildAssetBundles(o, new[] { new AssetBundleBuild { assetBundleName = "village_weight", assetNames = new[] { AlpSlope.Every.First(s => s.Id == "village").Prefab } } }, BuildAssetBundleOptions.ForceRebuildAssetBundle, EditorUserBuildSettings.activeBuildTarget);
        return m ? EditorUserBuildSettings.activeBuildTarget + " " + (new FileInfo(o + "/village_weight").Length / 1048576f).ToString("0.0") + " MB packed" : "failed, see the log";
    }
}
