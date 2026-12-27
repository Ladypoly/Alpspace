using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Newtonsoft.Json.Linq;

// Light for what moves: riders, boards, whoever stands in the hut. The mountains stand at places of their own (AlpSlope.At), so one net of light probes in the game's
// scene serves them all; a bundle cannot bring any. Each probe looks round itself in the finished picture (six small views) and gets the sun on top where nothing is in its way.
// Reflection probes hang in each mountain's prefab, for boards, medals and avatars: one for every stretch, one for every tunnel.
// AlpProbes.Map ["village"] for each mountain and AlpProbes.Hut [] (they write output/probes and the prefabs), then AlpProbes.Scene []. Joined in by tools/probe.sh.
// A mountain's Place makes its prefab anew: run Map again after it, before its bundle.
public static class AlpProbes {
    const string Out = "output/probes/"; const float Step = 30, Low = 1.4f, Least = .17f; // the lamps are too small for six views of 20 pixels, so the room gets what its lightmap shows (_LightUp of Alpspace/HutToy); no face ever goes black
    static readonly float[] Room = { 2f, 3.1f, 3.3f };
    class Net { public List<Vector3> At = new List<Vector3>(); public List<SphericalHarmonicsL2> Sh = new List<SphericalHarmonicsL2>(); }
    static (Vector3 way, Vector3 light) Sun(string key) {
        var day = new Vector3(-.5505f, .4204f, .7206f); switch (key) {
            case "ember": return (day, new Vector3(.70f, .335f, .165f)); case "thaw": return (new Vector3(-.6219f, .6019f, .5015f), new Vector3(.86f, .775f, .64f)); case "rails": return (new Vector3(-.4305f, .3003f, .8510f), new Vector3(1.15f, .72f, .38f));
            case "wave": return (day, new Vector3(1.02f, .84f, .58f)); case "abyss": return (day, Vector3.zero); case "fair": return (day, new Vector3(.30f, .42f, .74f)); case "dragon": return (new Vector3(-.669f, .208f, .7135f), new Vector3(1.35f, .82f, .50f)); case "moon": return (day, new Vector3(1.10f, 1.04f, .97f));
            default: return (day, new Vector3(.96f, .77f, .53f)); } }

    // six views with a right angle each, put together as nine numbers a colour in the order Unity keeps them
    class Eye : IDisposable {
        const int N = 20; readonly Camera cam; readonly RenderTexture rt; readonly Texture2D tex; static readonly Quaternion[] Sides = { Quaternion.identity, Quaternion.Euler(0, 90, 0), Quaternion.Euler(0, 180, 0), Quaternion.Euler(0, 270, 0), Quaternion.Euler(-90, 0, 0), Quaternion.Euler(90, 0, 0) };
        public Eye() { cam = new GameObject("probeeye") { hideFlags = HideFlags.HideAndDontSave }.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 90; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 40000; cam.clearFlags = CameraClearFlags.Skybox; rt = new RenderTexture(N, N, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear); tex = new Texture2D(N, N, TextureFormat.RGBAHalf, false, true); cam.targetTexture = rt; }
        public SphericalHarmonicsL2 Look(Vector3 at, Vector3 sunWay, Vector3 sun) {
            var c = new double[3, 9]; double all = 0; void Add(Vector3 d, Vector3 light, double w) { double[] y = { .282095, .488603 * d.y, .488603 * d.z, .488603 * d.x, 1.092548 * d.x * d.y, 1.092548 * d.y * d.z, .315392 * (3 * d.z * d.z - 1), 1.092548 * d.z * d.x, .546274 * (d.x * d.x - d.y * d.y) }; for (int k = 0; k < 3; k++) for (int i = 0; i < 9; i++) c[k, i] += light[k] * y[i] * w; }
            foreach (var q in Sides) { cam.transform.SetPositionAndRotation(at, q); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, N, N), 0, 0); RenderTexture.active = null; var px = tex.GetPixels();
                for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { float u = (i + .5f) / N * 2 - 1, v = (j + .5f) / N * 2 - 1, l = 1 + u * u + v * v; double w = 4.0 / (N * N) / (l * Math.Sqrt(l)); all += w; var p = px[j * N + i]; Add(q * new Vector3(u, v, 1) / Mathf.Sqrt(l), new Vector3(Mathf.Clamp(p.r, 0, 3), Mathf.Clamp(p.g, 0, 3), Mathf.Clamp(p.b, 0, 3)), w); } }
            for (int k = 0; k < 3; k++) for (int i = 0; i < 9; i++) c[k, i] *= 4 * Math.PI / all; Add(sunWay.normalized, sun, Math.PI);
            double[] basis = { .282095, .488603 * 2 / 3, .488603 * 2 / 3, .488603 * 2 / 3, 1.092548 / 4, 1.092548 / 4, .315392 / 4, 1.092548 / 4, .546274 / 4 }; var o = new SphericalHarmonicsL2();
            for (int k = 0; k < 3; k++) { for (int i = 0; i < 9; i++) o[k, i] = (float)(c[k, i] * basis[i] * (i == 0 ? 1 : i < 4 ? .96 : .72)); /* a hard sun would leave black rings */ o[k, 0] = Mathf.Max(o[k, 0], .07f); }
            return o;
        }
        public void Dispose() { cam.targetTexture = null; UnityEngine.Object.DestroyImmediate(cam.gameObject); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex); }
    }
    // everything solid that is drawn gets something to hit for as long as the scene is open; it is never saved
    static void Solid(GameObject root) {
        foreach (var f in root.GetComponentsInChildren<MeshFilter>()) { var r = f.GetComponent<MeshRenderer>(); if (!r || !r.enabled || !f.sharedMesh || !r.sharedMaterial || r.sharedMaterial.renderQueue >= 2450 || r.bounds.size.magnitude > 3500 || f.name.StartsWith("Far") || f.name.StartsWith("Back") || f.GetComponent<MeshCollider>()) continue; f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh; }
        Physics.SyncTransforms();
    }
    static bool Hit(Vector3 p, Vector3 d, float far, out RaycastHit h) => Physics.Raycast(p, d, out h, far, ~0, QueryTriggerInteraction.Ignore);
    static float Free(Vector3 p, Vector3 sun) { int n = 0; for (int i = 0; i < 5; i++) if (!Hit(p, (sun.normalized + (i == 0 ? Vector3.zero : new Vector3((i & 1) * .05f - .025f, (i & 2) * .02f - .02f, i > 2 ? .03f : -.03f))).normalized, 900, out _)) n++; return n / 5f; }
    static void Save(string key, Net n) { Directory.CreateDirectory(Out); File.WriteAllLines(Out + key + ".txt", n.At.Select((p, i) => string.Join(" ", new[] { p.x, p.y, p.z }.Concat(Enumerable.Range(0, 27).Select(k => n.Sh[i][k / 9, k % 9])).Select(v => v.ToString("0.#####", System.Globalization.CultureInfo.InvariantCulture))))); }
    static string Lit(string key, List<Vector3> at) { var n = new Net(); var (way, light) = Sun(key); int sunny = 0; using (var eye = new Eye()) foreach (var p in at) { float free = Free(p, way); if (free > .5f) sunny++; n.At.Add(p); n.Sh.Add(eye.Look(p, way, light * (.80f * free))); } Save(key, n); var l = n.Sh.Select(s => s[1, 0]).OrderBy(v => v).ToArray(); return $"{at.Count} probes, {sunny} in the sun, green {l[0]:0.00} {l[l.Length / 2]:0.00} {l[l.Length - 1]:0.00}"; }

    static void Mirrors(string prefab, string dir, List<(Vector3 at, Bounds box, int rank)> all, int size, bool box) {
        Directory.CreateDirectory(dir + "Probes"); foreach (var f in Directory.GetFiles(dir + "Probes", "*.exr")) AssetDatabase.DeleteAsset(f.Replace('\\', '/')); AssetDatabase.Refresh(); int n = 0; var made = new List<string>();
        foreach (var (at, b, rank) in all) { var g = new GameObject("tmpprobe"); g.transform.position = at; var p = g.AddComponent<ReflectionProbe>(); p.mode = ReflectionProbeMode.Custom; p.renderDynamicObjects = true; p.resolution = size; p.hdr = true; p.nearClipPlane = .05f; p.farClipPlane = 40000; p.size = Vector3.one * 60; p.clearFlags = ReflectionProbeClearFlags.Skybox; var path = $"{dir}Probes/Mirror_{n++}.exr"; bool ok = Lightmapping.BakeReflectionProbe(p, path); p.enabled = false; UnityEngine.Object.DestroyImmediate(g); if (!ok) throw new Exception("no " + path); made.Add(path); }
        foreach (var path in made) { var i = (TextureImporter)AssetImporter.GetAtPath(path); i.textureShape = TextureImporterShape.TextureCube; i.isReadable = false; i.mipmapEnabled = true; i.maxTextureSize = size * 4; i.textureCompression = TextureImporterCompression.CompressedHQ; var s = new TextureImporterSettings(); i.ReadTextureSettings(s); s.cubemapConvolution = TextureImporterCubemapConvolution.Specular; s.seamlessCubemap = true; i.SetTextureSettings(s); i.SaveAndReimport(); }
        var root = PrefabUtility.LoadPrefabContents(prefab); try {
            var was = root.transform.Find("Probes"); if (was) UnityEngine.Object.DestroyImmediate(was.gameObject); var hold = new GameObject("Probes").transform; hold.SetParent(root.transform, false); var off = Vector3.zero;
            for (int i = 0; i < all.Count; i++) { var g = new GameObject("Mirror_" + i); g.transform.SetParent(hold, false); g.transform.localPosition = root.transform.InverseTransformPoint(all[i].at - off); var p = g.AddComponent<ReflectionProbe>(); p.mode = ReflectionProbeMode.Custom; p.customBakedTexture = AssetDatabase.LoadAssetAtPath<Texture>(made[i]); p.center = all[i].box.center - all[i].at; p.size = all[i].box.size; p.boxProjection = box; p.blendDistance = box ? .4f : 8; p.importance = all[i].rank; p.resolution = size; p.intensity = 1; }
            PrefabUtility.SaveAsPrefabAsset(root, prefab);
        } finally { PrefabUtility.UnloadPrefabContents(root); }
    }
    static void Reopen() { var path = EditorSceneManager.GetActiveScene().path; EditorSceneManager.OpenScene(path); }

    public static string Map(string id) {
        AlpSlope.Use(id); var s = AlpSlope.Now; AlpStage.Shop(); ftLightmaps.RefreshFull(); var root = AlpSlope.Root(s); if (!root) return "no " + s.Name; Solid(root);
        var c = JObject.Parse(File.ReadAllText(s.Dir + "course.json")); var bend = Bend.Of(s.Dir); Vector3 On(Vector3 q) => AlpBuild.Hub + s.At + (bend == null ? q : bend.At(q)); var line = c["line"].Select(a => On(new Vector3((float)a[0], (float)a[1], (float)a[2]))).ToArray(); float end = (float)c["finish"] + 100, step = s.Free ? 60 : Step;
        var at = new List<Vector3>(); var posts = new List<(Vector3 p, bool under)>(); float gone = step; int skipped = 0;
        for (int i = 1; i < line.Length; i++) {
            gone += Vector3.Distance(line[i], line[i - 1]); if (gone < step) continue; if ((float)c["line"][i][2] > end) break; gone = 0; var f = line[i] - line[i - 1]; f.y = 0; f.Normalize(); var side = Vector3.Cross(Vector3.up, f); var p = line[i] + Vector3.up * 3; if (Hit(p, Vector3.down, 60, out var h)) p = h.point; p += Vector3.up * 2.2f;
            bool under = Hit(p, Vector3.up, 45, out var top); posts.Add((p + Vector3.up * (under ? Mathf.Min(2, (top.distance) * .3f) : 2), under)); at.Add(p + Vector3.up * (under ? Mathf.Min(top.distance * .6f, 9) : 9));
            foreach (int k in new[] { -1, 1 }) { float w = Hit(p, side * k, 17, out var wall) ? wall.distance * .7f : 12; var q = p + side * (k * w); if (Hit(q + Vector3.up * .5f, Vector3.down, 40, out var g)) q = g.point + Vector3.up * Low; if (Physics.CheckSphere(q, .15f, ~0, QueryTriggerInteraction.Ignore)) { skipped++; continue; } at.Add(q); }
        }
        // one mirror for every tunnel longer than two posts, one for every 400 metres of open slope
        var mirrors = new List<(Vector3, Bounds, int)>(); int from = 0; for (int i = 1; i <= posts.Count; i++) { if (i < posts.Count && posts[i].under == posts[from].under && (posts[from].under ? i - from < 10 : i - from < (int)(400 / step))) continue; if (i - from >= 2 || !posts[from].under) { var b = new Bounds(posts[from].p, Vector3.zero); for (int k = from; k < i; k++) b.Encapsulate(posts[k].p); bool u = posts[from].under; b.Expand(u ? new Vector3(26, 24, 26) : new Vector3(90, 70, 90)); if (i - from > 1 || !u) mirrors.Add((posts[(from + i - 1) / 2].p, b, u ? 3 : 1)); } from = i; }
        var log = Lit(s.Key, at); Reopen(); ftLightmaps.RefreshFull(); Mirrors(s.Prefab, s.Dir, mirrors, 64, false); Reopen(); return $"{s.Name}: {log}, {skipped} left out, {mirrors.Count} mirrors, {posts.Count(q => q.under)} of {posts.Count} posts under something";
    }
    // the hut, its terrace and the station, as they stand in the Village's workshop
    public static string Hut() {
        AlpSlope.Use("village"); AlpStage.Shop(); HutBuild.Light(); var hub = GameObject.Find("Hub"); Solid(hub); var at = new List<Vector3>(); int inside = 0;
        void Try(float x, float y, float z) { var p = AlpBuild.Hub + new Vector3(x, y, z); if (Physics.CheckSphere(p, .22f, ~0, QueryTriggerInteraction.Ignore) || !Hit(p, Vector3.down, 30, out var g) || g.normal.y < 0 || Hit(p, Vector3.up, 60, out var t) && t.normal.y > .3f) return; if (z < -1) inside++; at.Add(p); }
        foreach (float y in new[] { 1.15f, 3.1f }) for (float x = -7.6f; x < 8; x += 2.5f) for (float z = -13.6f; z < -1.9f; z += 2.3f) Try(x, y, z);
        foreach (float y in new[] { 1.5f, 5.5f }) for (float x = -15; x < 21; x += 5) for (float z = .8f; z < 26; z += 5) Try(x, y, z); foreach (float y in new[] { 1.5f, 6f }) foreach (var (x, z) in new[] { (-14f, -16f), (0f, -19f), (14f, -16f), (-14f, -6f), (14f, -6f) }) Try(x, y + 1, z);
        var log = Lit("hut", at); Reopen(); HutBuild.Light(); var H = AlpBuild.Hub; Mirrors("Assets/Alpspace/Hub/Hut.prefab", "Assets/Alpspace/Hub/", new List<(Vector3, Bounds, int)> { (H + new Vector3(-1.9f, 1.7f, -7.4f), new Bounds(H + new Vector3(0, 2.8f, -8), new Vector3(18, 5.6f, 13.2f)), 3), (H + new Vector3(0, 2.4f, 11), new Bounds(H + new Vector3(2, 8, 13), new Vector3(60, 26, 28)), 1) }, 128, false); Reopen(); return $"hut: {log}, {inside} inside";
    }
    // all of it into the game's scene. Unity makes the net from a group of points; the light in it is ours
    public static string Scene() {
        AlpStage.Only(); var s = EditorSceneManager.GetActiveScene(); foreach (var o in s.GetRootGameObjects().Where(o => o.name == "LightNet").ToArray()) UnityEngine.Object.DestroyImmediate(o); var n = new Net(); var c = System.Globalization.CultureInfo.InvariantCulture;
        foreach (var f in Directory.GetFiles(Out, "*.txt").OrderBy(f => f)) foreach (var l in File.ReadAllLines(f)) { var v = l.Split(' ').Select(q => float.Parse(q, c)).ToArray(); var sh = new SphericalHarmonicsL2(); bool room = Path.GetFileName(f) == "hut.txt" && v[2] < AlpBuild.Hub.z - 1; for (int k = 0; k < 27; k++) sh[k / 9, k % 9] = v[3 + k] * (room ? Room[k / 9] : 1); float lum = .3f * sh[0, 0] + .59f * sh[1, 0] + .11f * sh[2, 0]; if (lum < Least) for (int k = 0; k < 3; k++) sh[k, 0] += (Least - lum) * (k == 0 ? .95f : k == 1 ? 1 : 1.12f); n.At.Add(new Vector3(v[0], v[1], v[2])); n.Sh.Add(sh); }
        var g = new GameObject("LightNet").AddComponent<LightProbeGroup>(); g.probePositions = n.At.ToArray(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s);
        if (!Lightmapping.Bake()) return "no net"; var net = LightmapSettings.lightProbes; if (!net) return "no probes"; var put = net.bakedProbes; int far = 0; var near = new Dictionary<Vector3Int, List<int>>(); Vector3Int Cell(Vector3 p) => Vector3Int.FloorToInt(p); for (int i = 0; i < n.At.Count; i++) { var k = Cell(n.At[i]); if (!near.TryGetValue(k, out var l)) near[k] = l = new List<int>(); l.Add(i); }
        for (int i = 0; i < net.count; i++) { var p = net.positions[i]; int best = -1; float d = .2f; var k = Cell(p); for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) if (near.TryGetValue(k + new Vector3Int(x, y, z), out var l)) foreach (int j in l) { float q = Vector3.Distance(n.At[j], p); if (q < d) { d = q; best = j; } } if (best < 0) far++; else put[i] = n.Sh[best]; }
        net.bakedProbes = put; EditorUtility.SetDirty(net); EditorUtility.SetDirty(Lightmapping.lightingDataAsset); AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); var a = AssetDatabase.GetAssetPath(Lightmapping.lightingDataAsset); return $"{n.At.Count} points, {net.count} probes, {net.cellCount} cells, {far} without light, {a} {new FileInfo(a).Length / 1024} KB, lightmaps {LightmapSettings.lightmaps.Length}";
    }
}
