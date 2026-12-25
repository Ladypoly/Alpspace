using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Globalization;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// What only Whiteout City needs: rider's-eye pictures and numbers. tools/city.sh joins it to the shared tools into output/CityAll.cs.
public static class CityBuild {
    static Slope S => AlpSlope.Now;
    static float F(string a) => float.Parse(a, CultureInfo.InvariantCulture);
    public static string Open() { AlpSlope.Use("whiteout_city"); AlpStage.Shop(); AlpBuild.Air(); ftLightmaps.RefreshFull(); return EditorSceneManager.GetActiveScene().path; }
    // lines "name x y z yaw pitch", in the mountain's own metres; each becomes its own picture, and a sheet of them all
    public static string Shots(string list, string dir, int w, int h, float fov, int cols) {
        var o = Open(); var root = AlpSlope.Root(S).transform; var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var L = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).ToArray(); int tw = w / 2, th = h / 2, rows = (L.Length + cols - 1) / cols; Directory.CreateDirectory(dir);
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var small = new RenderTexture(tw, th, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false); var all = new Texture2D(tw * cols, th * rows, TextureFormat.RGB24, false);
        for (int i = 0; i < L.Length; i++) {
            var q = L[i].Split(' '); go.transform.SetPositionAndRotation(root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])), Quaternion.Euler(F(q[5]), F(q[4]), 0)); cam.targetTexture = rt; cam.Render();
            RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); File.WriteAllBytes(dir + "/" + q[0] + ".jpg", tex.EncodeToJPG(88)); Graphics.Blit(rt, small); RenderTexture.active = small; all.ReadPixels(new Rect(0, 0, tw, th), (i % cols) * tw, (rows - 1 - i / cols) * th);
        }
        RenderTexture.active = null; cam.targetTexture = null; all.Apply(); File.WriteAllBytes(dir + "/sheet.jpg", all.EncodeToJPG(86)); foreach (var u in new UnityEngine.Object[] { go, rt, small, tex, all }) UnityEngine.Object.DestroyImmediate(u); return o + " " + L.Length;
    }

    // one view after another in one strip, the shader's clock STEP seconds further each time: what moves, as stills
    public static string Motion(string list, string file, int w, int h, float fov, float step) {
        Open(); var root = AlpSlope.Root(S).transform; var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.fieldOfView = fov;
        var L = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).ToArray(); var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var all = new Texture2D(w * L.Length, h, TextureFormat.RGB24, false);
        try { for (int i = 0; i < L.Length; i++) { var q = L[i].Split(' '); Shader.SetGlobalFloat("_CityClock", i * step); go.transform.SetPositionAndRotation(root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])), Quaternion.Euler(F(q[5]), F(q[4]), 0)); cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt; all.ReadPixels(new Rect(0, 0, w, h), w * i, 0); } }
        finally { Shader.SetGlobalFloat("_CityClock", 0); } RenderTexture.active = null; cam.targetTexture = null; all.Apply(); File.WriteAllBytes(file, all.EncodeToJPG(90)); foreach (var u in new UnityEngine.Object[] { go, rt, all }) UnityEngine.Object.DestroyImmediate(u); return file + " " + L.Length;
    }

    static string D => S.Dir; static string P => S.Dir + S.Name; const string V = "Assets/Alpspace/Village/";
    static Material Look() => AlpBuild.Mat(D + "Materials/", "City", "Alpspace/City", ("_MainTex", D + "Trim.png"), ("_Walls", D + "Walls.png"), ("_Pictures", D + "Pictures.png"), ("_Detail", V + "Detail.png"));
    static void Quiet(MeshRenderer r, Material m) { r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; }
    public static string Import() {
        AlpSlope.Use("whiteout_city"); var o = AlpBuild.Import(); AlpBuild.Tex(D + "Walls.png", 1024, false, true, TextureWrapMode.Repeat); AlpBuild.Tex(D + "Pictures.png", 2048, true, false, TextureWrapMode.Clamp);
        AlpBuild.Model(P + "Mass.fbx", false); AlpBuild.Model(P + "Mid.fbx", false); AlpBuild.Model(P + "Skyline.fbx", false); return o;
    }
    const float Near = 66, Mid = 215;
    // AlpBuild.Place, then what is the city's own: its shader on everything built, light far houses cut from the same faces, the skyline, snow in the air
    public static string Place() {
        AlpSlope.Use("whiteout_city"); var o = AlpBuild.Place(); var world = AlpSlope.Root(S).transform; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var city = Look(); foreach (Transform t in world.Find("Props")) t.GetComponent<MeshRenderer>().sharedMaterial = city;
        Dictionary<string, Mesh> All(string f) => AssetDatabase.LoadAllAssetsAtPath(P + f + ".fbx").OfType<Mesh>().ToDictionary(m => m.name); var mass = All("Mass"); var mid = All("Mid"); int far = 0, half = 0;
        foreach (var n in new[] { "Grades", "Basalt" }) { var t = world.Find(n); if (t) UnityEngine.Object.DestroyImmediate(t.gameObject); } var grades = new GameObject("Grades").transform; grades.SetParent(world, false);
        for (int i = 0; i < S.N; i++) { // what is built changes on its own: all of it, from NEAR m without its small things, from MID m bare houses
            var id = i.ToString("00"); var sec = world.Find("Far/Section_" + id); foreach (var n in new[] { "FarStuff_", "FarBasalt_" }) { var old = sec.Find(n + id); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); }
            var g = sec.GetComponent<LODGroup>(); var lods = g.GetLODs(); for (int k = 0; k < lods.Length; k++) lods[k].renderers = lods[k].renderers.Where(x => x && x.transform.parent.name != "Props").ToArray(); g.SetLODs(lods); g.size = 100 / Mathf.Max(g.transform.lossyScale.x, .001f);
            foreach (var h in new[] { "", "B" }) { // every hundred metres in two halves, the lower one is B
                var full = world.Find("Props/Props" + h + "_" + id); if (!full) continue; var fr = full.GetComponent<Renderer>(); var own = new GameObject("Section" + h + "_" + id); own.transform.SetParent(grades, false);
                Renderer[] Put(Dictionary<string, Mesh> from, string n) { if (!from.TryGetValue(n + h + "_" + id, out var m)) return new Renderer[0]; var q = new GameObject(m.name); q.transform.SetParent(own.transform, false); q.AddComponent<MeshFilter>().sharedMesh = m; var r = q.AddComponent<MeshRenderer>(); Quiet(r, city); if (n == "Mass") far += m.triangles.Length / 3; else half += m.triangles.Length / 3; return new Renderer[] { r }; }
                float At(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); var l = own.AddComponent<LODGroup>(); l.fadeMode = LODFadeMode.None; l.SetLODs(new[] { new LOD(At(Near), new[] { fr }), new LOD(At(Mid), Put(mid, "Mid")), new LOD(0, Put(mass, "Mass")) });
                l.localReferencePoint = own.transform.InverseTransformPoint(sec.TransformPoint(g.localReferencePoint)) + (h == "B" ? new Vector3(0, -10, 25) : new Vector3(0, 10, -25)); l.size = 100 / Mathf.Max(own.transform.lossyScale.x, .001f);
            }
        }
        foreach (var n in new[] { "Skyline", "Dust" }) { var t = world.Find(n); if (t) UnityEngine.Object.DestroyImmediate(t.gameObject); }
        var sky = new GameObject("Skyline").transform; sky.SetParent(world, false); foreach (var m in All("Skyline").Values) { var q = new GameObject(m.name); q.transform.SetParent(sky, false); q.AddComponent<MeshFilter>().sharedMesh = m; Quiet(q.AddComponent<MeshRenderer>(), city); } Dust(world);
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", half " + half + ", far houses " + far;
    }
    static void Dust(Transform world) {
        var path = D + "Dust.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Dust"; var g = new System.Random(4); float R() => (float)g.NextDouble();
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
        for (int i = 0; i < 256; i++) { var p = new Vector3(R(), R(), R()); var q = new Color(R(), i < 14 ? 1 : 0, R(), 1); int k = v.Count; foreach (var e in new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) }) { v.Add(p); uv.Add(new Vector2(e.Item1, e.Item2)); c.Add(q); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        m.SetVertices(v); m.SetUVs(0, uv); m.SetColors(c); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(0, -300, 900), new Vector3(1200, 1600, 2600)); EditorUtility.SetDirty(m);
        var o = new GameObject("Dust"); o.transform.SetParent(world, false); o.AddComponent<MeshFilter>().sharedMesh = m; Quiet(o.AddComponent<MeshRenderer>(), AlpBuild.Mat(D + "Materials/", "Dust", "Alpspace/CityDust", ("_Clouds", V + "Clouds.png")));
    }
    public static string Setup() { AlpSlope.Use("whiteout_city"); var o = AlpLight.Setup(false); int n = 0;
        foreach (var l in GameObject.Find("Light").GetComponentsInChildren<BakeryPointLight>()) { float k = l.cutoff % 1; if (k < .1f) continue; l.color = (k < .4f ? new Color(.74f, .88f, 1) : new Color(1, .93f, .84f)).gamma; n++; } // the lamp list says by a quarter metre: metro, by a half: office
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", lamps coloured " + n;
    }
    public static string Bake() { AlpSlope.Use("whiteout_city"); return AlpLight.Bake(); }
    public static string State() { AlpSlope.Use("whiteout_city"); return AlpLight.State(); }
    // AlpLight.Finish, then the far houses read the near ones' own lightmap: same faces, same place on it
    public static string Finish() {
        AlpSlope.Use("whiteout_city"); var o = AlpLight.Finish(); var world = AlpSlope.Root(S).transform; int n = 0;
        for (int i = 0; i < S.N; i++) { var id = i.ToString("00"); foreach (var h in new[] { "", "B" }) foreach (var k in new[] { "Mid", "Mass" }) { var a = world.Find("Props/Props" + h + "_" + id); var b = a ? world.Find("Grades/Section" + h + "_" + id + "/" + k + h + "_" + id) : null; if (!b) continue; var x = a.GetComponent<MeshRenderer>(); var y = b.GetComponent<MeshRenderer>(); y.lightmapIndex = x.lightmapIndex; y.lightmapScaleOffset = x.lightmapScaleOffset; if (x.lightmapIndex >= 0 && x.lightmapIndex < 60000) n++; } }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", far houses lit " + n;
    }
    // what a headset would draw along every way: median and worst triangles and draws, no occlusion counted
    public static string Cost(string lines) {
        Open(); var root = AlpSlope.Root(S).transform; var all = root.GetComponentsInChildren<Renderer>().Where(r => r.enabled).ToArray(); int T(Renderer r) { var m = r.GetComponent<MeshFilter>(); if (!m || !m.sharedMesh) return 0; long n = 0; for (int i = 0; i < m.sharedMesh.subMeshCount; i++) n += m.sharedMesh.GetIndexCount(i); return (int)(n / 3); }
        var tris = all.ToDictionary(r => r, T); var lod = root.GetComponentsInChildren<LODGroup>().SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size * g.transform.lossyScale.x, lo: x.screenRelativeTransitionHeight, hi: i == 0 ? 1e9f : l[i - 1].screenRelativeTransitionHeight))); }).ToLookup(x => x.r);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500; var rows = new List<(int t, int d, string n)>(); string worst = "";
        foreach (var l in File.ReadAllLines(lines).Where(l => l.Trim().Length > 0)) {
            var q = l.Split(' '); var p = root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])); go.transform.SetPositionAndRotation(p, Quaternion.Euler(F(q[5]), F(q[4]), 0)); var f = GeometryUtility.CalculateFrustumPlanes(cam);
            var on = all.Where(r => GeometryUtility.TestPlanesAABB(f, r.bounds) && (!lod.Contains(r) || lod[r].Any(x => { float h = x.size / (2 * Vector3.Distance(p, x.at) * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); return h >= x.lo && h < x.hi; }))).ToArray(); rows.Add((on.Sum(r => tris[r]), on.Length, q[0])); if (rows.Last().t >= rows.Max(r => r.t)) worst = "; worst holds " + string.Join(", ", on.GroupBy(r => r.name.TrimEnd("0123456789".ToCharArray())).OrderByDescending(g => g.Sum(r => tris[r])).Select(g => g.Key + " " + g.Count() + "x " + g.Sum(r => tris[r])));
        }
        UnityEngine.Object.DestroyImmediate(go); int M(IEnumerable<int> x) { var y = x.OrderBy(z => z).ToArray(); return y[y.Length / 2]; }
        return $"views {rows.Count}: triangles median {M(rows.Select(r => r.t))} worst {rows.Max(r => r.t)}, draws median {M(rows.Select(r => r.d))} worst {rows.Max(r => r.d)}; heaviest " + string.Join(", ", rows.OrderByDescending(r => r.t).Take(5).Select(r => r.n + " " + r.t / 1000 + "k/" + r.d)) + worst;
    }
}
