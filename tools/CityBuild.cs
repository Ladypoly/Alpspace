using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Globalization;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// What only Whiteout City needs: rider's-eye pictures and numbers. tools/city.sh joins it to the shared tools into output/CityAll.cs.
public static class CityBuild {
    static Slope S => AlpSlope.Now;
    static float F(string a) => float.Parse(a, CultureInfo.InvariantCulture);
    public static string Open() { AlpSlope.Use("whiteout_city"); AlpStage.Shop(); AlpBuild.Air(); ftLightmaps.RefreshFull(); int n = Relink(); return EditorSceneManager.GetActiveScene().path + ", far snow and houses relinked " + n; }
    // A workshop opened again forgets that far snow and stone share the light map of the near ones; they would show white in pictures
    static int Relink() {
        var w = AlpSlope.Root(AlpSlope.Now).transform; int n = 0; if (!w.Find("Far")) return 0; foreach (Transform sec in w.Find("Far")) foreach (var (far, near) in new[] { ("FarTerrain_", "Terrain/Terrain_"), ("FarBasalt_", "Basalt/Basalt_") }) {
            var id = sec.name.Substring(sec.name.Length - 2); var f = sec.Find(far + id); var q = w.Find(near + id); if (!f || !q) continue; var a = f.GetComponent<MeshRenderer>(); var b = q.GetComponent<MeshRenderer>(); if (a.lightmapIndex == b.lightmapIndex && a.lightmapScaleOffset == b.lightmapScaleOffset) continue; a.lightmapIndex = b.lightmapIndex; a.lightmapScaleOffset = b.lightmapScaleOffset; n++;
        }
        foreach (var a in w.Find("Props").GetComponentsInChildren<MeshRenderer>()) foreach (var k in new[] { "Half", "Mid", "Mass" }) { var id = a.name.Substring(5); var f = w.Find("Grades/Section" + id + "/" + k + id); if (!f) continue; var b = f.GetComponent<MeshRenderer>(); if (a.lightmapIndex == b.lightmapIndex && a.lightmapScaleOffset == b.lightmapScaleOffset) continue; b.lightmapIndex = a.lightmapIndex; b.lightmapScaleOffset = a.lightmapScaleOffset; n++; }
        return n;
    }
    // The editor draws with a LOD bias of 2, a Quest with 1, and a narrower picture reaches further too: this is the bias at which a picture of FOV shows the same step as the headset (97 degrees) at the same distance
    static float AsQuest(float fov) { float had = QualitySettings.lodBias; QualitySettings.lodBias = Mathf.Tan(fov * .5f * Mathf.Deg2Rad) / Mathf.Tan(97 * .5f * Mathf.Deg2Rad); return had; }
    // lines "name x y z yaw pitch", in the mountain's own metres; each becomes its own picture, and a sheet of them all
    public static string Shots(string list, string dir, int w, int h, float fov, int cols) {
        var o = Open(); var root = AlpSlope.Root(S).transform; var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.fieldOfView = fov; cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.Skybox;
        var L = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).ToArray(); int tw = w / 2, th = h / 2, rows = (L.Length + cols - 1) / cols; Directory.CreateDirectory(dir);
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var small = new RenderTexture(tw, th, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false); var all = new Texture2D(tw * cols, th * rows, TextureFormat.RGB24, false);
        float had = AsQuest(fov); try { for (int i = 0; i < L.Length; i++) {
            var q = L[i].Split(' '); go.transform.SetPositionAndRotation(root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])), Quaternion.Euler(F(q[5]), F(q[4]), 0)); cam.targetTexture = rt; cam.Render();
            RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); File.WriteAllBytes(dir + "/" + q[0] + ".jpg", tex.EncodeToJPG(88)); Graphics.Blit(rt, small); RenderTexture.active = small; all.ReadPixels(new Rect(0, 0, tw, th), (i % cols) * tw, (rows - 1 - i / cols) * th);
        } } finally { QualitySettings.lodBias = had; }
        RenderTexture.active = null; cam.targetTexture = null; all.Apply(); File.WriteAllBytes(dir + "/sheet.jpg", all.EncodeToJPG(86)); foreach (var u in new UnityEngine.Object[] { go, rt, small, tex, all }) UnityEngine.Object.DestroyImmediate(u); return o + " " + L.Length;
    }

    // one view after another in one strip, the shader's clock STEP seconds further each time: what moves, as stills
    public static string Motion(string list, string file, int w, int h, float fov, float step) {
        Open(); var root = AlpSlope.Root(S).transform; var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.nearClipPlane = .1f; cam.farClipPlane = 1500; cam.fieldOfView = fov;
        var L = File.ReadAllLines(list).Where(l => l.Trim().Length > 0).ToArray(); var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var all = new Texture2D(w * L.Length, h, TextureFormat.RGB24, false);
        float had = AsQuest(fov); try { for (int i = 0; i < L.Length; i++) { var q = L[i].Split(' '); Shader.SetGlobalFloat("_CityClock", i * step); go.transform.SetPositionAndRotation(root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])), Quaternion.Euler(F(q[5]), F(q[4]), 0)); cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt; all.ReadPixels(new Rect(0, 0, w, h), w * i, 0); } }
        finally { Shader.SetGlobalFloat("_CityClock", 0); QualitySettings.lodBias = had; } RenderTexture.active = null; cam.targetTexture = null; all.Apply(); File.WriteAllBytes(file, all.EncodeToJPG(90)); foreach (var u in new UnityEngine.Object[] { go, rt, all }) UnityEngine.Object.DestroyImmediate(u); return file + " " + L.Length;
    }

    static string D => S.Dir; static string P => S.Dir + S.Name; const string V = "Assets/Alpspace/Village/";
    static Material Look() => AlpBuild.Mat(D + "Materials/", "City", "Alpspace/City", ("_MainTex", D + "Trim.png"), ("_Walls", D + "Walls.png"), ("_Pictures", D + "Pictures.png"), ("_Detail", V + "Detail.png"));
    static void Quiet(MeshRenderer r, Material m) { r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; }
    // Before ActBuild.Place: new sounds and pictures of the acts are imported (Place fails on a sound Unity hasn't seen), and acts left half built go
    public static string ActsReady() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); Open(); var world = AlpSlope.Root(S).transform; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var gone = new List<string>(); foreach (var b in new[] { "", "B", "C", "D", "E" }) { var a = world.Find("Act" + b); if (a && !a.GetComponent<Animation>()) { gone.Add(a.name); UnityEngine.Object.DestroyImmediate(a.gameObject); } }
        var missing = new[] { "", "B", "C", "D", "E" }.SelectMany(b => new[] { "Strike" + b + ".wav", "Show" + b + ".wav" }).Where(f => !(AssetImporter.GetAtPath(D + "Act/" + f) is AudioImporter)).ToArray();
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "half built and removed: " + (gone.Count == 0 ? "none" : string.Join(", ", gone)) + "; sounds missing: " + (missing.Length == 0 ? "none" : string.Join(", ", missing));
    }
    public static string Import() {
        AlpSlope.Use("whiteout_city"); var o = AlpBuild.Import(); AlpBuild.Tex(D + "Walls.png", 1024, false, true, TextureWrapMode.Repeat); AlpBuild.Tex(D + "Pictures.png", 2048, true, false, TextureWrapMode.Clamp);
        AlpBuild.Model(P + "Mass.fbx", false); AlpBuild.Model(P + "Mid.fbx", false); AlpBuild.Model(P + "Skyline.fbx", false); AlpBuild.Model(P + "Shade.fbx", false); return o + ", " + Press(Tight);
    }
    // three times as much town in a file that may not grow as much: corners are kept in fewer bits. The ground, the collision and what is only for the bake stay exact
    const ModelImporterMeshCompression Tight = ModelImporterMeshCompression.Low;
    static string Press(ModelImporterMeshCompression how) {
        foreach (var k in new[] { "Props", "Mid", "Mass", "Skyline" }) { var m = (ModelImporter)AssetImporter.GetAtPath(P + k + ".fbx"); if (m.meshCompression == how) continue; m.meshCompression = how; m.SaveAndReimport(); }
        return "meshes " + how;
    }
    const float Near = 54, Mid = 180, Far = 520;
    // AlpBuild.Place, then what is the city's own: its shader on everything built, light far houses cut from the same faces, the skyline, snow in the air
    public static string Place() {
        AlpSlope.Use("whiteout_city"); var o = AlpBuild.Place(); var world = AlpSlope.Root(S).transform; if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        var city = Look(); foreach (Transform t in world.Find("Props")) { var m = t.GetComponent<MeshFilter>().sharedMesh; var pr = t.GetComponent<MeshRenderer>(); pr.sharedMaterials = Enumerable.Repeat(city, m.subMeshCount).ToArray(); pr.forceMeshLod = 0; EditorUtility.SetDirty(pr); } // roofs and roads are ridden: Unity's own thinner versions show as stripes ahead of the board, and the grades below do that job
        var shared = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(D + "grades.json")); // triangles the middle grade shares with the full one: the first part of each mesh
        Dictionary<string, Mesh> All(string f) => AssetDatabase.LoadAllAssetsAtPath(P + f + ".fbx").OfType<Mesh>().ToDictionary(m => m.name); var mass = All("Mass"); var mid = All("Mid"); int far = 0, half = 0; var bend = Bend.Of(D);
        foreach (var n in new[] { "Grades", "Basalt" }) { var t = world.Find(n); if (t) UnityEngine.Object.DestroyImmediate(t.gameObject); } var grades = new GameObject("Grades").transform; grades.SetParent(world, false);
        for (int i = 0; i < S.N; i++) { // what is built changes on its own: all of it, from NEAR m without its small things, from MID m bare houses
            var id = i.ToString("00"); var sec = world.Find("Far/Section_" + id); foreach (var n in new[] { "FarStuff_", "FarBasalt_" }) { var old = sec.Find(n + id); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); }
            var g = sec.GetComponent<LODGroup>(); var lods = g.GetLODs(); for (int k = 0; k < lods.Length; k++) lods[k].renderers = lods[k].renderers.Where(x => x && x.transform.parent.name != "Props").ToArray(); g.SetLODs(lods); g.size = 100 / Mathf.Max(g.transform.lossyScale.x, .001f);
            foreach (var h in new[] { "", "B" }) { // every hundred metres in two halves, the lower one is B
                var full = world.Find("Props/Props" + h + "_" + id); if (!full) continue; var fr = full.GetComponent<Renderer>(); var own = new GameObject("Section" + h + "_" + id); own.transform.SetParent(grades, false);
                Renderer[] Put(Dictionary<string, Mesh> from, string n) { if (!from.TryGetValue(n + h + "_" + id, out var m)) return new Renderer[0]; var q = new GameObject(m.name); q.transform.SetParent(own.transform, false); q.AddComponent<MeshFilter>().sharedMesh = m; var r = q.AddComponent<MeshRenderer>(); Quiet(r, city); if (n == "Mass") far += m.triangles.Length / 3; else half += m.triangles.Length / 3; return new Renderer[] { r }; }
                Renderer[] Half(Mesh m) { int want = (int)shared[m.name]; if (want == 0) return new Renderer[0]; if (Mathf.Abs((int)m.GetIndexCount(0) / 3 - want) > 8) throw new Exception(m.name + ": first part has " + m.GetIndexCount(0) / 3 + " triangles, not " + want); var q = new GameObject("Half" + h + "_" + id); q.transform.SetParent(own.transform, false); q.AddComponent<MeshFilter>().sharedMesh = m; var r = q.AddComponent<MeshRenderer>(); Quiet(r, city); half += want; return new Renderer[] { r }; } // one material: only the first part is drawn
                float At(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); var l = own.AddComponent<LODGroup>(); l.fadeMode = LODFadeMode.None; l.SetLODs(new[] { new LOD(At(Near), new[] { fr }), new LOD(At(Mid), Half(full.GetComponent<MeshFilter>().sharedMesh).Concat(Put(mid, "Mid")).ToArray()), new LOD(0, Put(mass, "Mass")) }); // Join() shuts the last one off at FAR m
                var c0 = own.transform.InverseTransformPoint(sec.TransformPoint(g.localReferencePoint)); if (bend != null) c0 = bend.Back(c0); // the snow it is measured from is bent already; AlpBend.Go bends this point
                l.localReferencePoint = c0 + (h == "B" ? new Vector3(0, -10, 25) : new Vector3(0, 10, -25)); l.size = 100 / Mathf.Max(own.transform.lossyScale.x, .001f);
            }
        }
        foreach (var n in new[] { "Skyline", "Dust" }) { var t = world.Find(n); if (t) UnityEngine.Object.DestroyImmediate(t.gameObject); }
        var sky = new GameObject("Skyline").transform; sky.SetParent(world, false); foreach (var m in All("Skyline").Values) { var q = new GameObject(m.name); q.transform.SetParent(sky, false); q.AddComponent<MeshFilter>().sharedMesh = m; Quiet(q.AddComponent<MeshRenderer>(), city); } Dust(world);
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", half " + half + ", far houses " + far;
    }
    // Beyond FAR m three sections' bare houses are one mesh: one draw instead of six. They take no lightmap, as the skyline does; what the bake left in the shade is written into their corner colours.
    // After AlpBend.Go (the meshes are bent then), again after a bake. A block is there a little before its houses go
    const float Crumb = 6; // square metres: from FAR m on a face of that size is about four pixels high in a headset
    public static string Join() {
        AlpSlope.Use("whiteout_city"); AlpStage.Shop(); var world = AlpSlope.Root(S).transform; var grades = world.Find("Grades"); var city = Look(); if (PrefabUtility.IsPartOfPrefabInstance(world)) PrefabUtility.UnpackPrefabInstance(world.gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        for (int k = grades.childCount - 1; k >= 0; k--) if (grades.GetChild(k).name.StartsWith("Block_")) UnityEngine.Object.DestroyImmediate(grades.GetChild(k).gameObject);
        float At(float d) => 100 / (2 * d * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); var hidden = System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.NonPublic; var maps = LightmapSettings.lightmaps; var read = new Dictionary<int, (int w, int h, Color[] c)>(); int made = 0, dark = 0, all = 0, small = 0, kept = 0;
        (int w, int h, Color[] c) Map(int i) { if (read.TryGetValue(i, out var q)) return q; var o = typeof(AlpLight).GetMethod("Read", hidden).Invoke(null, new object[] { AssetDatabase.GetAssetPath(maps[i].lightmapColor) }); var t = o.GetType(); return read[i] = ((int)t.GetField("w").GetValue(o), (int)t.GetField("h").GetValue(o), (Color[])t.GetField("c").GetValue(o)); }
        float Lum(Color c) => c.r * .3f + c.g * .5f + c.b * .2f; float Plain(Vector3 n) => Lum(new Color(.17f, .24f, .43f)) * (1.15f + .45f * n.y) + Lum(new Color(.96f, .77f, .53f)) * Mathf.Max(0, Vector3.Dot(n, SunAt));
        if (!AssetDatabase.IsValidFolder(D + "Blocks")) AssetDatabase.CreateFolder(D.TrimEnd('/'), "Blocks");
        for (int b = 0; b * 3 < S.N; b++) {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var kind = new List<Vector2>(); var col = new List<Color32>(); var tri = new List<int>(); var mine = new List<LODGroup>();
            for (int i = b * 3; i < Mathf.Min(b * 3 + 3, S.N); i++) foreach (var h in new[] { "", "B" }) {
                var own = grades.Find("Section" + h + "_" + i.ToString("00")); if (!own) continue; var g = own.GetComponent<LODGroup>(); var lods = g.GetLODs(); var at = g.localReferencePoint; var house = own.Find("Mass" + h + "_" + i.ToString("00")); mine.Add(g);
                lods[2].screenRelativeTransitionHeight = At(Far); g.SetLODs(lods); g.localReferencePoint = at; g.size = 100 / Mathf.Max(own.lossyScale.x, .001f); if (!house) continue;
                var m = house.GetComponent<MeshFilter>().sharedMesh; var r = world.Find("Props/Props" + h + "_" + i.ToString("00")).GetComponent<MeshRenderer>(); bool lit = r.lightmapIndex >= 0 && r.lightmapIndex < maps.Length; var st = r.lightmapScaleOffset; int from = v.Count; var mc = m.colors; var mn = m.normals; var l2 = m.uv2;
                v.AddRange(m.vertices); n.AddRange(mn); uv.AddRange(m.uv); kind.AddRange(m.uv3); var mv = m.vertices; var mt = m.triangles; var mk = m.uv3; for (int k = 0; k < mt.Length; k += 3) { Vector3 e1 = mv[mt[k + 1]] - mv[mt[k]], e2 = mv[mt[k + 2]] - mv[mt[k]]; if (Vector3.Cross(e1, e2).magnitude * .5f < Crumb && !(mk[mt[k]].y > 1.5f && mk[mt[k]].y < 2.5f && mk[mt[k]].x > -1.5f && mk[mt[k]].x < -.5f)) { small++; continue; } tri.Add(mt[k] + from); tri.Add(mt[k + 1] + from); tri.Add(mt[k + 2] + from); }
                for (int k = 0; k < mc.Length; k++) { float f = 1; all++; if (lit) { var p = Map(r.lightmapIndex); float x = (l2[k].x * st.x + st.z) * p.w, y = (l2[k].y * st.y + st.w) * p.h; var c = p.c[Mathf.Clamp((int)y, 0, p.h - 1) * p.w + Mathf.Clamp((int)x, 0, p.w - 1)]; f = Mathf.Clamp(Lum(c) / Plain(mn[k]), .25f, 1); if (f < .7f) dark++; } var q = mc[k]; col.Add(new Color(q.r * f, q.g * f, q.b * f, q.a)); }
            }
            if (v.Count == 0) continue; var path = D + "Blocks/Block_" + b.ToString("00") + ".asset"; var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!mesh) { mesh = new Mesh(); AssetDatabase.CreateAsset(mesh, path); } mesh.Clear(); mesh.name = "Block_" + b.ToString("00"); mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetUVs(0, uv); mesh.SetUVs(2, kind); mesh.SetColors(col); mesh.SetTriangles(tri, 0); mesh.OptimizeReorderVertexBuffer(); mesh.RecalculateBounds(); kept += tri.Count / 3; MeshUtility.SetMeshCompression(mesh, ModelImporterMeshCompression.Low); EditorUtility.SetDirty(mesh);
            var o2 = new GameObject(mesh.name); o2.transform.SetParent(grades, false); var body = new GameObject("Houses"); body.transform.SetParent(o2.transform, false); body.AddComponent<MeshFilter>().sharedMesh = mesh; var br = body.AddComponent<MeshRenderer>(); Quiet(br, city); br.forceMeshLod = 0;
            var mid = mine.Aggregate(Vector3.zero, (a, g) => a + g.localReferencePoint) / mine.Count; float reach = mine.Max(g => Vector3.Distance(g.localReferencePoint, mid)); var lg = o2.AddComponent<LODGroup>(); lg.fadeMode = LODFadeMode.None; lg.SetLODs(new[] { new LOD(At(Far - reach * 1.35f), new Renderer[0]), new LOD(0, new Renderer[] { br }) }); lg.localReferencePoint = mid; lg.size = 100 / Mathf.Max(o2.transform.lossyScale.x, .001f); made++;
        }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "blocks " + made + " of " + kept + " triangles, " + small + " too small to see from there left out, corners in the shade " + dark + " of " + all;
    }
    static readonly Vector3 SunAt = new Vector3(-.5505f, .4204f, .7206f); // AlpSun() in Alp.hlsl
    static void Dust(Transform world) {
        var path = D + "Dust.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Dust"; var g = new System.Random(4); float R() => (float)g.NextDouble();
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
        for (int i = 0; i < 256; i++) { var p = new Vector3(R(), R(), R()); var q = new Color(R(), i < 14 ? 1 : 0, R(), 1); int k = v.Count; foreach (var e in new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) }) { v.Add(p); uv.Add(new Vector2(e.Item1, e.Item2)); c.Add(q); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        m.SetVertices(v); m.SetUVs(0, uv); m.SetColors(c); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(0, -1100, 2600), new Vector3(5000, 3400, 6600)); EditorUtility.SetDirty(m);
        var o = new GameObject("Dust"); o.transform.SetParent(world, false); o.AddComponent<MeshFilter>().sharedMesh = m; Quiet(o.AddComponent<MeshRenderer>(), AlpBuild.Mat(D + "Materials/", "Dust", "Alpspace/CityDust", ("_Clouds", V + "Clouds.png")));
    }
    // the bake's stand-in meshes (Cast.asset, or nothing when that file is gone already) go, the model's own come back
    static int Whole() {
        var props = AlpSlope.Root(S).transform.Find("Props").GetComponentsInChildren<MeshRenderer>(); string From(MeshRenderer r) { var m = r.GetComponent<MeshFilter>().sharedMesh; return m ? AssetDatabase.GetAssetPath(m) : ""; } int n = 0;
        var real = new Dictionary<string, Mesh>(); foreach (var file in props.Select(From).Append(P + "Props.fbx").Where(q => q != "" && q != D + "Cast.asset").Distinct()) foreach (var m in AssetDatabase.LoadAllAssetsAtPath(file).OfType<Mesh>()) if (!real.ContainsKey(m.name)) real[m.name] = m;
        foreach (var r in props) { var at = From(r); if (at != "" && at != D + "Cast.asset") continue; var m = real[r.name]; r.GetComponent<MeshFilter>().sharedMesh = m; r.sharedMaterials = Enumerable.Repeat(Look(), m.subMeshCount).ToArray(); EditorUtility.SetDirty(r); n++; }
        AssetDatabase.DeleteAsset(D + "Cast.asset"); return n;
    }
    // puts a prefab right that kept a stand-in
    public static string Mend() { Open(); int n = Whole(); PrefabUtility.SaveAsPrefabAssetAndConnect(AlpSlope.Root(S).transform.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return "real meshes put back " + n; }
    public static string Setup() { AlpSlope.Use("whiteout_city"); AlpStage.Shop(); Whole(); var o = AlpLight.Setup(false); int n = 0;
        // the lamp list is written along the straight course: they go along the bends, or the metro and the tunnels stay dark. Once each: a moved lamp has another name
        var bend = Bend.Of(D); int hung = 0; var town = AlpSlope.Root(S).transform; if (bend != null) foreach (Transform q in GameObject.Find("Light").transform) if (q.name == "Soak") { q.position = town.position + bend.At(q.position - town.position); q.name = "SoakBent"; hung++; }
        foreach (var l in GameObject.Find("Light").GetComponentsInChildren<BakeryPointLight>()) { float k = l.cutoff % 1; if (k < .1f) continue; l.color = (k < .4f ? new Color(.74f, .88f, 1) : new Color(1, .93f, .84f)).gamma; n++; } // the lamp list says by a quarter metre: metro, by a half: office
        // faces no rider ever sees (tools/slopes/whiteout_city_seen.py) stand here only to throw their shadow: outside the prefab, so not in the game
        var shade = new GameObject("Shade").transform; shade.SetParent(GameObject.Find("Light").transform, false); shade.position = AlpSlope.Root(S).transform.position; var look = Look(); int dark = 0;
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(P + "Shade.fbx").OfType<Mesh>()) {
            var q = new GameObject(m.name); q.transform.SetParent(shade, false); q.AddComponent<MeshFilter>().sharedMesh = m; var r = q.AddComponent<MeshRenderer>(); r.sharedMaterials = Enumerable.Repeat(look, m.subMeshCount).ToArray(); r.shadowCastingMode = ShadowCastingMode.On; r.receiveGI = ReceiveGI.Lightmaps; dark += m.triangles.Length / 3;
            GameObjectUtility.SetStaticEditorFlags(q, StaticEditorFlags.ContributeGI); var so = new SerializedObject(r); so.FindProperty("m_ScaleInLightmap").floatValue = 0; so.ApplyModifiedPropertiesWithoutUndo();
        }
        // snow heaps throw no shadow, or the ground under them is black where the far grades leave them out (their second kind number is 1). They are the last part of a stand-in mesh, in a cutout material with nothing left of it. Not a renderer with its shadows off:
        // Bakery numbers such triangles past the end of its own list and its step "Adjusting sample points" then reads foreign memory (CUDA error 700). Whole() puts the real meshes back
        AssetDatabase.DeleteAsset(D + "Cast.asset"); var box = new Mesh(); AssetDatabase.CreateAsset(box, D + "Cast.asset"); int heaps = 0, most = 0; // the first thing in a file takes the file's name, so an empty mesh goes first
        var none = new Texture2D(4, 4, TextureFormat.RGBA32, false, true) { name = "None" }; none.SetPixels32(Enumerable.Repeat(new Color32(225, 230, 240, 0), 16).ToArray()); none.Apply(); var clear = new Material(Shader.Find("Unlit/Transparent Cutout")) { name = "Heaps", mainTexture = none }; AssetDatabase.AddObjectToAsset(none, box); AssetDatabase.AddObjectToAsset(clear, box); // cut out everywhere
        foreach (var r in town.Find("Props").GetComponentsInChildren<MeshRenderer>()) {
            var f = r.GetComponent<MeshFilter>(); var m = f.sharedMesh; var k3 = m.uv3; var parts = new List<List<int>>(); var snow = new List<int>(); foreach (var a in Enumerable.Range(0, m.subMeshCount).Select(i => m.GetTriangles(i))) { var t = new List<int>(); parts.Add(t); for (int i = 0; i < a.Length; i += 3) { var q = k3[a[i]]; var to = q.x < -1.5f && q.x > -2.5f && q.y > .5f && q.y < 1.5f ? snow : t; to.Add(a[i]); to.Add(a[i + 1]); to.Add(a[i + 2]); } }
            if (snow.Count == 0) continue; heaps += snow.Count / 3; most = Mathf.Max(most, snow.Count / 3); var c = new Mesh { name = "Cast_" + r.name, indexFormat = IndexFormat.UInt32 }; c.vertices = m.vertices; c.normals = m.normals; c.tangents = m.tangents; c.uv = m.uv; c.uv2 = m.uv2; c.uv3 = m.uv3; c.colors32 = m.colors32; parts.RemoveAll(q => q.Count == 0); c.subMeshCount = parts.Count + 1; for (int i = 0; i < parts.Count; i++) c.SetTriangles(parts[i], i); c.SetTriangles(snow, parts.Count);
            AssetDatabase.AddObjectToAsset(c, box); f.sharedMesh = c; r.sharedMaterials = Enumerable.Repeat(look, parts.Count).Append(clear).ToArray();
        }
        AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", heaps without a shadow " + heaps + " (at most " + most + " in one mesh), lamps along the bends " + hung + ", coloured " + n + ", unseen triangles that only throw a shadow " + dark;
    }
    public static string Bake() { AlpSlope.Use("whiteout_city"); return AlpLight.Bake(); }
    public static string State() { AlpSlope.Use("whiteout_city"); return AlpLight.State(); }
    // AlpLight.Finish, then the far houses read the near ones' own lightmap: same faces, same place on it
    public static string Finish() {
        AlpSlope.Use("whiteout_city"); Whole(); var o = AlpLight.Finish(); var world = AlpSlope.Root(S).transform; int n = 0;
        for (int i = 0; i < S.N; i++) { var id = i.ToString("00"); foreach (var h in new[] { "", "B" }) foreach (var k in new[] { "Half", "Mid", "Mass" }) { var a = world.Find("Props/Props" + h + "_" + id); var b = a ? world.Find("Grades/Section" + h + "_" + id + "/" + k + h + "_" + id) : null; if (!b) continue; var x = a.GetComponent<MeshRenderer>(); var y = b.GetComponent<MeshRenderer>(); y.lightmapIndex = x.lightmapIndex; y.lightmapScaleOffset = x.lightmapScaleOffset; if (x.lightmapIndex >= 0 && x.lightmapIndex < 60000) n++; } }
        PrefabUtility.SaveAsPrefabAssetAndConnect(world.gameObject, S.Prefab, InteractionMode.AutomatedAction); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene()); return o + ", far houses lit " + n + ", " + Join();
    }
    // what a headset would draw along every way: median and worst triangles and draws, no occlusion counted
    public static string Cost(string lines) {
        Open(); var root = AlpSlope.Root(S).transform; var all = root.GetComponentsInChildren<Renderer>().Where(r => r.enabled).ToArray(); int Parts(Renderer r) { var m = r.GetComponent<MeshFilter>(); return m && m.sharedMesh ? Mathf.Min(m.sharedMesh.subMeshCount, r.sharedMaterials.Length) : 1; } int T(Renderer r) { var m = r.GetComponent<MeshFilter>(); if (!m || !m.sharedMesh) return 0; long n = 0; for (int i = 0; i < Parts(r); i++) n += m.sharedMesh.GetIndexCount(i); return (int)(n / 3); }
        var tris = all.ToDictionary(r => r, T); var lod = root.GetComponentsInChildren<LODGroup>().SelectMany(g => { var l = g.GetLODs(); return l.SelectMany((x, i) => x.renderers.Where(r => r).Select(r => (r, at: g.transform.TransformPoint(g.localReferencePoint), size: g.size * g.transform.lossyScale.x, lo: x.screenRelativeTransitionHeight, hi: i == 0 ? 1e9f : l[i - 1].screenRelativeTransitionHeight))); }).ToLookup(x => x.r);
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = 97; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500; var rows = new List<(int t, int d, string n)>(); string worst = "";
        foreach (var l in File.ReadAllLines(lines).Where(l => l.Trim().Length > 0)) {
            var q = l.Split(' '); var p = root.position + new Vector3(F(q[1]), F(q[2]), F(q[3])); go.transform.SetPositionAndRotation(p, Quaternion.Euler(F(q[5]), F(q[4]), 0)); var f = GeometryUtility.CalculateFrustumPlanes(cam);
            var on = all.Where(r => GeometryUtility.TestPlanesAABB(f, r.bounds) && (!lod.Contains(r) || lod[r].Any(x => { float h = x.size / (2 * Vector3.Distance(p, x.at) * Mathf.Tan(97 * .5f * Mathf.Deg2Rad)); return h >= x.lo && h < x.hi; }))).ToArray(); rows.Add((on.Sum(r => tris[r]), on.Sum(Parts), q[0])); if (rows.Last().t >= rows.Max(r => r.t)) worst = "; worst holds " + string.Join(", ", on.GroupBy(r => r.name.TrimEnd("0123456789".ToCharArray())).OrderByDescending(g => g.Sum(r => tris[r])).Select(g => g.Key + " " + g.Count() + "x " + g.Sum(r => tris[r])));
        }
        UnityEngine.Object.DestroyImmediate(go); int M(IEnumerable<int> x) { var y = x.OrderBy(z => z).ToArray(); return y[y.Length / 2]; }
        return $"views {rows.Count}: triangles median {M(rows.Select(r => r.t))} worst {rows.Max(r => r.t)}, draws median {M(rows.Select(r => r.d))} worst {rows.Max(r => r.d)}; heaviest " + string.Join(", ", rows.OrderByDescending(r => r.t).Take(5).Select(r => r.n + " " + r.t / 1000 + "k/" + r.d)) + worst;
    }
}
