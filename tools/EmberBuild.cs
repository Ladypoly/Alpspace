using System; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// Ember Bowl only, after AlpBuild.Place (joined file: tools/ember.sh): a mountain of 47 sections. What lies far behind the bends is let go, so a view costs no more than on a short mountain.
public static class EmberBuild {
    const float Coarse = 620, Gone = 1700, Lava = 520, Steam = 420; static float FullDetail = 180; // metres: single trees, stuff and columns go; nothing left; the glow of the lava; the steam
    public static string Place() { AlpSlope.Use("ember"); return AlpBuild.Place() + "; " + AlpBend.Go("ember", true) + "; " + Points() + "; " + Cull(); }
    static Vector3 Middle(Transform world, string id) { var g = world.Find("Terrain/Terrain_" + id); var b = g.GetComponent<MeshFilter>().sharedMesh.bounds; var at = b.center; if (g.GetComponent<MeshCollider>().Raycast(new Ray(world.position + new Vector3(at.x, b.max.y + 50, at.z), Vector3.down), out var hit, 1500)) at.y = hit.point.y - world.position.y; return at; }
    // AlpLight.Setup hangs the lamps of the bake where they are on the straight mountain; this takes them along the bends. Between Setup and Bake; a lamp that was moved gets another name, so twice does no harm
    public static string Lamps() {
        AlpSlope.Use("ember"); AlpStage.Shop(); var w = AlpSlope.Root(AlpSlope.Now).transform; var bend = Bend.Of(AlpSlope.Now.Dir); var lights = GameObject.Find("Light").transform; int n = 0, open = 0; float far = 0; Physics.SyncTransforms();
        foreach (Transform t in lights) if (t.name == "Soak") { var p = t.position - w.position; var q = bend.At(p); far = Mathf.Max(far, Vector3.Distance(p, q)); t.position = w.position + q; t.name = "SoakBent"; n++; if (!Physics.Raycast(t.position, Vector3.down, 80, 1 | 1 << 14)) open++; }
        UnityEditor.SceneManagement.EditorSceneManager.SaveScene(UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene()); return $"lamps moved along the bends {n}, up to {far:0} m; without snow under them {open}";
    }
    // opens this mountain's workshop and says what is open: every hold of the editor starts with it, somebody else had it before
    public static string Where() { AlpSlope.Use("ember"); AlpStage.Shop(); ftLightmaps.RefreshFull(); /* opened again it shows no light by itself */ Relink(); var s = UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene(); return $"{s.path}, unsaved {s.isDirty}, scenes {UnityEngine.SceneManagement.SceneManager.sceneCount}, playing {EditorApplication.isPlaying}, compiling {EditorApplication.isCompiling}, root {AlpSlope.Root(AlpSlope.Now).name}"; }
    // a reopened workshop also forgets that far snow and stone share the light map of the near ones: they show white. The bundle is safe, AlpBundle runs AlpLight.Finish first
    static void Relink() { var w = AlpSlope.Root(AlpSlope.Now).transform; foreach (Transform sec in w.Find("Far")) foreach (var (far, near) in new[] { ("FarTerrain_", "Terrain/Terrain_"), ("FarBasalt_", "Basalt/Basalt_") }) { var id = sec.name.Substring(8); var f = sec.Find(far + id); var q = w.Find(near + id); if (!f || !q) continue; var a = f.GetComponent<MeshRenderer>(); var b = q.GetComponent<MeshRenderer>(); a.lightmapIndex = b.lightmapIndex; a.lightmapScaleOffset = b.lightmapScaleOffset; } }
    // which light map near and far snow and stone point at, as the scene stands
    public static string FarLight() {
        AlpSlope.Use("ember"); var w = AlpSlope.Root(AlpSlope.Now).transform; int same = 0, none = 0, other = 0; var o = "";
        foreach (Transform sec in w.Find("Far")) foreach (var (far, near) in new[] { ("FarTerrain_", "Terrain/Terrain_"), ("FarBasalt_", "Basalt/Basalt_") }) { var id = sec.name.Substring(8); var f = sec.Find(far + id); var q = w.Find(near + id); if (!f || !q) continue; var a = f.GetComponent<MeshRenderer>(); var b = q.GetComponent<MeshRenderer>(); if (a.lightmapIndex == b.lightmapIndex && a.lightmapScaleOffset == b.lightmapScaleOffset) same++; else if (a.lightmapIndex < 0 || a.lightmapIndex > 60000) none++; else other++; if (id == "05" || id == "40") o += $" {f.name} {a.lightmapIndex}/{b.lightmapIndex} batching {UnityEditor.GameObjectUtility.GetStaticEditorFlags(f.gameObject)}/{UnityEditor.GameObjectUtility.GetStaticEditorFlags(q.gameObject)}"; }
        return $"maps {LightmapSettings.lightmaps.Length}; far pieces with the light of the near one {same}, without light {none}, with another map {other};{o}";
    }
    // New models under a mountain that stands and is lit: nothing is placed anew, so Bakery's maps stay with their owners. Only for models whose light layout did not change
    public static string Swap(string which) {
        var d = "Assets/Alpspace/Ember/"; foreach (var k in which.Split(',')) AssetDatabase.ImportAsset(d + "Ember" + k + ".fbx", ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
        var lit = typeof(AlpBuild).GetMethod("Lit", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.NonPublic); int n = 0; foreach (var f in new[] { "Far", "RocksFar" }) foreach (var m in AssetDatabase.LoadAllAssetsAtPath(d + "Ember" + f + ".fbx").OfType<Mesh>()) if (m.name.StartsWith("FarRocks_") || m.name.StartsWith("FarStuff_")) { lit.Invoke(null, new object[] { m }); n++; }
        var w = AlpSlope.Root(AlpSlope.Now).transform; int gone = 0; foreach (var f in w.GetComponentsInChildren<MeshFilter>(true)) if (!f.sharedMesh) gone++; foreach (var c in w.GetComponentsInChildren<MeshCollider>(true)) { if (!c.sharedMesh) gone++; else { var m = c.sharedMesh; c.sharedMesh = null; c.sharedMesh = m; } }
        return $"{which} read again, far copies {n}, pieces without a model {gone}; " + AlpLight.Finish();
    }
    // Pictures as a Quest draws them: detail steps count with LOD bias 1 and its 97 degrees, whatever the angle of the picture; this editor's own bias is 2, which shows far sections finer than they will be
    public static string AsQuest(string file, string shots, int w, int h, float fov) { float had = QualitySettings.lodBias; try { QualitySettings.lodBias = Mathf.Tan(fov * .5f * Mathf.Deg2Rad) / Mathf.Tan(97 * .5f * Mathf.Deg2Rad); return $"bias {had} -> {QualitySettings.lodBias:0.000}; " + AlpBuild.Shoot(file, shots, w, h, fov); } finally { QualitySettings.lodBias = had; } }
    // how far the points that the detail groups measure from lie from the middle of their snow
    public static string Points() { AlpSlope.Use("ember"); AlpStage.Shop(); Physics.SyncTransforms(); var w = AlpSlope.Root(AlpSlope.Now).transform; var d = w.Find("Far").Cast<Transform>().Where(g => g.GetComponent<LODGroup>()).Select(g => (n: g.name.Substring(8), m: Vector3.Distance(g.GetComponent<LODGroup>().localReferencePoint, Middle(w, g.name.Substring(8))))).ToArray(); var worst = d.OrderByDescending(q => q.m).First(); return $"points {d.Length}, off by {d.Average(q => q.m):0.0} m, worst {worst.m:0.0} m at {worst.n}"; }
    // from which distance each section can be seen at all, measured by Sight and output of tools/ember_sight.py: section, small things until, gone from, lava until
    public static string CullAt(string full) { FullDetail = float.Parse(full, System.Globalization.CultureInfo.InvariantCulture); return Cull(); }
    public static string Cull() {
        AlpSlope.Use("ember"); var s = AlpStage.Shop(); Physics.SyncTransforms(); var world = s.GetRootGameObjects().First(g => g.name == AlpSlope.Now.Name); float t = Mathf.Tan(97 * .5f * Mathf.Deg2Rad); int n = 0, m = 0;
        var sight = System.IO.File.Exists("tools/ember_sight.txt") ? System.IO.File.ReadAllLines("tools/ember_sight.txt").Where(l => l.Length > 3).Select(l => l.Split(' ')).ToDictionary(l => l[0], l => l.Select(float.Parse).ToArray()) : new System.Collections.Generic.Dictionary<string, float[]>();
        float H(float metres) => 100 / (2 * metres * t);
        foreach (Transform g in world.transform.Find("Far")) {
            var l = g.GetComponent<LODGroup>(); if (!l) continue; var a = l.GetLODs(); if (a.Length < 2) continue;
            // measured from the middle of its own snow
            var id = g.name.Substring(g.name.Length - 2); var at = Middle(world.transform, id); float coarse = sight.TryGetValue(id, out var q) ? q[1] : Coarse, gone = q != null ? q[2] : Gone;
            var mid = a[1].renderers.Where(r => r).ToArray(); var last = mid.Where(r => r.name.StartsWith("FarTerrain_") || r.name.StartsWith("FarRocks_")).ToArray();
            l.SetLODs(new[] { new LOD(H(FullDetail), a[0].renderers), new LOD(H(coarse), mid), new LOD(H(gone), last) }); l.localReferencePoint = at; l.size = 100 / Mathf.Max(g.lossyScale.x, .001f); n++;
        }
        foreach (var (kind, far) in new[] { ("Lava", Lava), ("Steam", Steam) }) { var root = world.transform.Find(kind); if (!root) continue; foreach (Transform g in root) { var r = g.GetComponent<Renderer>(); if (!r) continue; AlpBuild.Detail(g.gameObject, g.InverseTransformPoint(r.bounds.center), kind == "Lava" && sight.TryGetValue(g.name.Substring(g.name.Length - 2), out var q) ? q[3] : far, new[] { r }, null); m++; } }
        int whole = 0; foreach (var kind in new[] { "Basalt", "Props" }) foreach (var r in world.transform.Find(kind).GetComponentsInChildren<MeshRenderer>(true)) { r.forceMeshLod = 0; EditorUtility.SetDirty(r); whole++; } // Unity's own thinner versions pull the light on cave walls and boards apart; my far copies do that job, and Cost counts whole models
        PrefabUtility.SaveAsPrefabAssetAndConnect(world, AlpSlope.Now.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s, AlpStage.ShopPath);
        return $"{n} sections, {m} pieces of lava and steam, {whole} walls and props kept whole";
    }
    // What a headset would draw along the bent ways (tools/AlpCost.cs walks the straight line, which leaves a mountain that turns this much). Same sums as there.
    public static string Cost(string step) { try { return CostOf(float.Parse(step, System.Globalization.CultureInfo.InvariantCulture)); } catch (System.Exception e) { return e.ToString(); } }
    static string CostOf(float step) {
        AlpSlope.Use("ember"); AlpStage.Shop(); var s = AlpSlope.Now; var bend = Bend.Of(s.Dir); var ways = (Newtonsoft.Json.Linq.JObject)Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(s.Dir + "course.json"))["ways"]; var hub = AlpBuild.Hub + s.At; float tan = Mathf.Tan(97 * .5f * Mathf.Deg2Rad);
        var all = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled && r.gameObject.activeInHierarchy).Select(r => { var m = r.GetComponent<MeshFilter>(); var up = r.transform.GetComponentsInParent<Transform>().Reverse().ToArray(); return (r, t: m && m.sharedMesh ? Enumerable.Range(0, m.sharedMesh.subMeshCount).Sum(i => (int)m.sharedMesh.GetIndexCount(i) / 3) : 0, root: up.Length > 1 ? up[1].name : up[0].name); }).ToArray();
        var lod = UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsSortMode.None).SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size * g.transform.lossyScale.x, hi: i == 0 ? 9e9f : l[i - 1].screenRelativeTransitionHeight, lo: x.screenRelativeTransitionHeight))); }).ToLookup(x => x.r);
        bool Shown(Renderer r, Vector3 p) { var g = lod[r].ToArray(); return g.Length == 0 || g.Any(x => { float h = x.size / (2 * Vector3.Distance(p, x.at) * tan); return h >= x.lo && h < x.hi; }); }
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500;
        var rows = new System.Collections.Generic.List<(int t, int d, string n, string w)>();
        foreach (var way in ways) {
            var line = way.Value.Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); Vector3 On(float z) { int k = Mathf.Clamp(System.Array.FindIndex(line, q => q.z > z), 1, line.Length - 1); return hub + bend.At(Vector3.Lerp(line[k - 1], line[k], Mathf.InverseLerp(line[k - 1].z, line[k].z, z))); }
            for (float z = line[0].z + 4; z < line[line.Length - 1].z - 40; z += step) {
                var e = On(z) + Vector3.up * 1.6f; cam.transform.SetPositionAndRotation(e, Quaternion.LookRotation(On(z + 34) + Vector3.up * 1.6f - e)); var f = GeometryUtility.CalculateFrustumPlanes(cam); var on = all.Where(a => GeometryUtility.TestPlanesAABB(f, a.r.bounds) && Shown(a.r, e)).ToArray();
                rows.Add((on.Sum(a => a.t), on.Sum(a => a.r.sharedMaterials.Length), $"{way.Key} z {z:0}", string.Join(" ", on.GroupBy(a => a.root).OrderByDescending(g => g.Sum(a => a.t)).Take(8).Select(g => $"{g.Key} {g.Count()}/{g.Sum(a => a.t) / 1000}k"))));
            }
        }
        UnityEngine.Object.DestroyImmediate(go); var o = $"{rows.Count} views, middle {rows.OrderBy(r => r.t).ElementAt(rows.Count / 2).t / 1000}k tris and {rows.OrderBy(r => r.d).ElementAt(rows.Count / 2).d} draws, over 120k {rows.Count(r => r.t > 120000)}, over 80 draws {rows.Count(r => r.d > 80)}\n";
        o += string.Join("\n", rows.Select(r => $"{r.n}: {r.t / 1000}k {r.d}")); foreach (var r in rows.OrderByDescending(r => r.t).Take(8)) o += $"\nheavy {r.n}: {r.t / 1000}k, {r.w}"; foreach (var r in rows.OrderByDescending(r => r.d).Take(5)) o += $"\ndraws {r.n}: {r.d}, {r.w}"; return o;
    }
    // Which section can be seen from where: everything painted in one plain colour per section and kind, all round, from the ways and 26 m beside them, on the snow and from 9 m up. One line per view: place, then section:kind:pixels
    static string Note = "";
    public static string Sight(string from, string to, string file) {
        AlpSlope.Use("ember"); AlpStage.Shop(); var s = AlpSlope.Now; var bend = Bend.Of(s.Dir); var ways = (Newtonsoft.Json.Linq.JObject)Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(s.Dir + "course.json"))["ways"]; var hub = AlpBuild.Hub + s.At; var world = AlpSlope.Root(s).transform; const int W = 192;
        var kinds = new[] { "Terrain", "Rocks", "Basalt", "Props", "Trees", "Lava" }; var kept = new System.Collections.Generic.List<(Renderer r, Material[] m)>(); var paint = new System.Collections.Generic.List<Material>(); var off = new System.Collections.Generic.List<Renderer>(); var o = new System.Text.StringBuilder(); bool fog = RenderSettings.fog; var groups = world.GetComponentsInChildren<LODGroup>(true); var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var rt = new RenderTexture(W, W, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); var tex = new Texture2D(W, W, TextureFormat.RGBA32, false, true); int views = 0;
        try {
            ShaderUtil.allowAsyncCompilation = false; RenderSettings.fog = false; foreach (var g in groups) g.ForceLOD(0);
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled)) {
                int k = r.transform.parent ? System.Array.IndexOf(kinds, r.transform.parent.name) : -1; int n = -1; if (k >= 0 && r.name.Length > 3) int.TryParse(r.name.Substring(r.name.Length - 2), out n);
                if (k < 0) { r.enabled = false; off.Add(r); continue; }
                kept.Add((r, r.sharedMaterials)); var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { hideFlags = HideFlags.HideAndDontSave }; m.SetFloat("_Cull", k == 0 ? 0 : 2); m.SetVector("_BaseColor", new Color((n + 1) / 255f, (k + 1) / 255f, 0, 1).gamma); paint.Add(m); r.sharedMaterials = r.sharedMaterials.Select(_ => m).ToArray();
            }
            var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 90; cam.aspect = 1; cam.nearClipPlane = .1f; cam.farClipPlane = 1700; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0, 0, 0, 1); cam.targetTexture = rt; cam.allowMSAA = false; Physics.SyncTransforms();
            foreach (var way in ways) {
                var line = way.Value.Select(q => new Vector3((float)q[0], (float)q[1], (float)q[2])).ToArray(); Vector3 At(float z) { int k = Mathf.Clamp(System.Array.FindIndex(line, q => q.z > z), 1, line.Length - 1); return Vector3.Lerp(line[k - 1], line[k], Mathf.InverseLerp(line[k - 1].z, line[k].z, z)); }
                for (float z = float.Parse(from); z < float.Parse(to); z += 30) foreach (var (side, up) in new[] { (0f, 1.7f), (0f, 9f), (-26f, 1.7f), (26f, 1.7f) }) {
                    var a = At(z); a.x += side; var e = hub + bend.At(a); var hit = Physics.RaycastAll(e + Vector3.up * 60, Vector3.down, 200, 1 << 14).Where(h => h.collider.name.StartsWith("Terrain")).OrderBy(h => h.distance).FirstOrDefault(); if (!hit.collider) continue; e.y = hit.point.y + up;
                    var seen = new System.Collections.Generic.Dictionary<int, int>();
                    for (int y = 0; y < 4; y++) { go.transform.SetPositionAndRotation(e, Quaternion.Euler(4, y * 90 + 45, 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, W, W), 0, 0); if (views == 0 && y == 0) { var raw = tex.GetRawTextureData<Color32>(); Note = $"first picture: top {raw.Max(q => q.r)} {raw.Max(q => q.g)} {raw.Max(q => q.b)} {raw.Max(q => q.a)}, middle {raw[W * W / 2 + W / 2]}"; } foreach (var c in tex.GetRawTextureData<Color32>()) if (c.g > 0) { int key = c.r * 16 + c.g; seen.TryGetValue(key, out int was); seen[key] = was + 1; } }
                    o.Append(FormattableString.Invariant($"{way.Key} {z:0} {side:0} {up:0} {e.x - hub.x:0.0} {e.y - hub.y:0.0} {e.z - hub.z:0.0}")); foreach (var q in seen) o.Append($" {q.Key / 16 - 1}:{q.Key % 16 - 1}:{q.Value}"); o.Append('\n'); views++;
                }
            }
        } finally {
            foreach (var (r, m) in kept) if (r) r.sharedMaterials = m; foreach (var r in off) if (r) r.enabled = true; foreach (var m in paint) UnityEngine.Object.DestroyImmediate(m); foreach (var g in groups) g.ForceLOD(-1); RenderSettings.fog = fog; RenderTexture.active = null; UnityEngine.Object.DestroyImmediate(go); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex);
        }
        System.IO.File.AppendAllText(file, o.ToString()); var at = string.Join("\n", world.Find("Far").Cast<Transform>().Select(g => (g, l: g.GetComponent<LODGroup>())).Where(q => q.l).Select(q => { var c = q.g.TransformPoint(q.l.localReferencePoint) - hub; return FormattableString.Invariant($"{q.g.name.Substring(8)} {c.x:0.0} {c.y:0.0} {c.z:0.0}"); })); System.IO.File.WriteAllText(file + ".at", at);
        return $"{views} views, {kept.Count} painted, {off.Count} left out; {Note}";
    }
}
