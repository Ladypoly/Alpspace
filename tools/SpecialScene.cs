using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using UV = Unity.VisualScripting;

// The special boards and skis in the game scene. Their shapes and materials are not in it: each comes as a small file of its own when somebody in sight wears one (page/src/special.ts, tools/SpecialBuild.cs).
// "Looks" knows every look by its number. For a special it holds, from the start, a stand-in (Glacier) under the very names the file's own graph fills in later, so nothing that puts a board on ever has to ask whether it is here.
// For number n: m s its shape and material under one's own feet and in the show frame, g h its see-through light there; n q and j k the same, lighter, for everybody else; c d those in the gondola, p where it stands there; y where its boost level is.
public static partial class RideBuild {
    public static readonly string[] Extras = { "galaxy", "aurora", "yeti", "bell" }; // designs 12, 13, ... in page/src/tricks.ts, in this order for ever
    const string Sp = "Assets/Alpspace/Special/"; static readonly Vector3 Letterbox = new Vector3(0, -700, 0); // where a file's graph finds Looks: a box far below the hut that nothing else touches
    static Mesh Nothing() { const string p = Sp + "None.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (m) return m; Directory.CreateDirectory(Sp); m = new Mesh { name = "None", vertices = new Vector3[3], normals = new[] { Vector3.up, Vector3.up, Vector3.up }, triangles = new[] { 0, 1, 2 } }; AssetDatabase.CreateAsset(m, p); return m; } // for what a special does not have
    static void StandIns(Transform shelf) {
        var v = shelf.GetComponent<Variables>().declarations; var none = Nothing(); var b = Rest((Mesh)v.Get("m0")); var s = Rest((Mesh)v.Get("m4"));
        for (int i = 0; i < RideGraph.Specials * 2; i++) { int n = RideGraph.Later + i, like = i % 2 * 4; var mat = v.Get("s" + like); var car = v.IsDefined("c" + like) ? v.Get("c" + like) : mat; // the gondola's come a step later (CarGear), which calls this again
            foreach (var (k, o) in new[] { ("m", v.Get("m" + like)), ("n", v.Get("m" + like)), ("s", mat), ("q", mat), ("c", car), ("g", none), ("j", none), ("h", mat), ("k", mat), ("d", car), ("p", i % 2 == 0 ? b : s), ("y", Vector3.down * .85f) }) v.Set(k + n, o); }
        var box = shelf.GetComponent<BoxCollider>(); if (!box) box = shelf.gameObject.AddComponent<BoxCollider>(); box.isTrigger = true; box.center = Letterbox; box.size = Vector3.one * 4; shelf.gameObject.layer = 5; EditorUtility.SetDirty(shelf.GetComponent<Variables>());
    }
    // a second part for see-through light, which only some specials have: off for everything else
    static (MeshFilter, MeshRenderer) Glow(Transform look) {
        var t = look.Find("Glow"); if (!t) { t = G(look, "Glow", Vector3.zero, look.gameObject.layer); t.gameObject.AddComponent<MeshFilter>(); t.gameObject.AddComponent<MeshRenderer>(); } var f = t.GetComponent<MeshFilter>(); f.sharedMesh = Nothing(); var r = t.GetComponent<MeshRenderer>(); r.sharedMaterial = look.GetComponent<MeshRenderer>().sharedMaterial;
        r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.enabled = false; return (f, r);
    }
    static void Glow(VariableDeclarations board) { var (f, r) = Glow(((MeshFilter)board.Get("Look")).transform); board.Set("Glow", f); board.Set("GlowR", r); }
    static (MeshFilter, MeshRenderer, MeshFilter, MeshRenderer) Worn(Transform look) { var (f, r) = Glow(look); return (look.GetComponent<MeshFilter>(), look.GetComponent<MeshRenderer>(), f, r); }
    // The Great Bell's two voices. When it is played and how loud: RideGraph.Chime
    static void Chime(Transform fx, Dictionary<string, object> links) {
        foreach (var (n, clip, pitch) in new[] { ("ChimeLow", "Cowbell", .55f), ("ChimeHigh", "Cowbell", .95f) }) { var t = fx.Find(n); if (!t) { t = G(fx, n, Vector3.zero); t.gameObject.AddComponent<AudioSource>(); } var a = t.GetComponent<AudioSource>(); a.clip = Clip(clip); a.pitch = pitch; a.playOnAwake = a.loop = false; a.spatialBlend = 0; a.volume = 0; a.priority = 60; links[n] = a; }
    }

    // ---- a special waits on its mountain for whoever has done all the rest there: one object, the page says which and where (Find:look, special.ts) ----
    static void Find(Transform root) {
        var old = root.Find("AL_Find"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var t = G(root, "AL_Find", new Vector3(0, -90, 0)); Id(t); var looks = root.Find("Looks"); var v = looks.GetComponent<Variables>().declarations;
        var turn = G(t, "Turn", Vector3.zero); var look = G(turn, "Look", Vector3.zero); look.localRotation = Quaternion.Euler(-62, 0, 0); look.gameObject.AddComponent<MeshFilter>().sharedMesh = (Mesh)v.Get("m0"); var r = look.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = (Material)v.Get("s0"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.BlendProbes; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        var shine = G(t, "Shine", Vector3.zero); shine.gameObject.AddComponent<MeshFilter>().sharedMesh = Beam(); var sr = shine.gameObject.AddComponent<MeshRenderer>(); sr.sharedMaterial = Mat("Find", "Find"); sr.shadowCastingMode = ShadowCastingMode.Off; sr.receiveShadows = false; sr.lightProbeUsage = LightProbeUsage.Off; sr.reflectionProbeUsage = ReflectionProbeUsage.Off;
        var vs = t.gameObject.AddComponent<Variables>(); var (f, lr, gf, gr) = Worn(look); gr.enabled = true; foreach (var (k, o) in new (string, object)[] { ("Looks", looks.gameObject), ("Turn", turn), ("F", f), ("R", lr), ("GF", gf), ("GR", gr) }) vs.declarations.Set(k, o); t.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveFind(R + "Graphs/Find.asset"));
    }
    // two sheets that turn to the eye: a round glow behind the board, and a thin light standing over it, to be seen from far up the hill
    static Mesh Beam() {
        const string p = R + "FindShine.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = "FindShine"; var v = new List<Vector3>(); var uv = new List<Vector3>(); var t = new List<int>();
        for (int k = 0; k < 2; k++) for (int i = 0; i < 4; i++) { int x = i % 2 * 2 - 1, y = i / 2 * 2 - 1; v.Add(Vector3.zero); uv.Add(new Vector3(x, y, k)); if (i == 3) { int q = v.Count - 4; t.AddRange(new[] { q, q + 2, q + 1, q + 1, q + 2, q + 3 }); } }
        m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(0, 9, 0), new Vector3(7, 24, 7)); EditorUtility.SetDirty(m); return m;
    }

    // ---- the wall's second page: pictures of the specials, cut out, in the same places and in the same ice ----
    const int CellW = 128, CellH = 384; const float CardW = .56f, CardH = 1.68f; // the shader's CARD, metres on the wall
    static Texture2D Cards() {
        const string to = R + "RackMore.png"; var sheet = new Color[CellW * 12 * CellH * 2]; const float SeenW = 2.24f / 3, SeenH = 2.24f; // what the pictures show (Trial.cs, Ready)
        for (int d = 0; d < Extras.Length; d++) for (int k = 0; k < 2; k++) {
            var from = $"output/designs/ready/{Extras[d]}/{Extras[d]}_{(k == 0 ? "board" : "ski")}_preview.png"; var t = new Texture2D(2, 2, TextureFormat.RGBA32, false); t.LoadImage(File.ReadAllBytes(from)); var px = t.GetPixels(); int w = t.width, h = t.height; int x0 = w, x1 = 0, y0 = h, y1 = 0; for (int i = 0; i < px.Length; i++) if (px[i].a > .5f) { int x = i % w, y = i / w; x0 = Math.Min(x0, x); x1 = Math.Max(x1, x); y0 = Math.Min(y0, y); y1 = Math.Max(y1, y); }
            float scale = Mathf.Min(.43f / ((x1 - x0) * SeenW / w), 1.62f / ((y1 - y0) * SeenH / h)); var mid = new Vector2((x0 + x1) * .5f / w, (y0 + y1) * .5f / h); // each as large as its place allows
            for (int y = 0; y < CellH; y++) for (int x = 0; x < CellW; x++) { var sum = new Vector4(); for (int s = 0; s < 9; s++) { float u = ((x + (s % 3 + .5f) / 3) / CellW - .5f) * CardW / scale / SeenW + mid.x, q = ((y + (s / 3 + .5f) / 3) / CellH - .5f) * CardH / scale / SeenH + mid.y; if (u <= 0 || q <= 0 || u >= 1 || q >= 1) continue; var c = px[(int)(q * h) * w + (int)(u * w)]; sum += new Vector4(c.r * c.a, c.g * c.a, c.b * c.a, c.a); }
                float a = sum.w / 9; sheet[(y + (k == 0 ? CellH : 0)) * CellW * 12 + d * CellW + x] = a > .004f ? new Color(sum.x / sum.w, sum.y / sum.w, sum.z / sum.w, a) : new Color(.45f, .45f, .5f, 0); }
            UnityEngine.Object.DestroyImmediate(t);
        }
        var o = new Texture2D(CellW * 12, CellH * 2, TextureFormat.RGBA32, false); o.SetPixels(sheet); var bytes = o.EncodeToPNG(); UnityEngine.Object.DestroyImmediate(o); if (!File.Exists(to) || !File.ReadAllBytes(to).SequenceEqual(bytes)) File.WriteAllBytes(to, bytes); AssetDatabase.ImportAsset(to, ImportAssetOptions.ForceSynchronousImport);
        var imp = (TextureImporter)AssetImporter.GetAtPath(to); imp.sRGBTexture = true; imp.alphaIsTransparency = true; imp.wrapMode = TextureWrapMode.Clamp; imp.mipmapEnabled = true; imp.mipMapsPreserveCoverage = true; imp.alphaTestReferenceValue = .45f; imp.anisoLevel = 4; imp.npotScale = TextureImporterNPOTScale.None; imp.maxTextureSize = 2048; foreach (var (plat, fmt) in new[] { ("Android", TextureImporterFormat.ASTC_6x6), ("Standalone", TextureImporterFormat.BC7) }) { var p = imp.GetPlatformTextureSettings(plat); p.overridden = true; p.maxTextureSize = 2048; p.format = fmt; imp.SetPlatformTextureSettings(p); } imp.SaveAndReimport(); return AssetDatabase.LoadAssetAtPath<Texture2D>(to);
    }
    // the blocks of ice and the badges come out of the first page's own meshes, so the two pages match to the millimetre
    static void More(Transform wall) {
        Cards(); var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color>(); var u0 = new List<Vector2>(); var u1 = new List<Vector2>(); var u2 = new List<Vector2>(); var tri = new List<int>(); var slot = new Dictionary<int, float>();
        for (int s = 0; s < 3; s++) { var m = mesh["Rack" + s]; var mv = m.vertices; var mn = m.normals; var mc = m.colors; var a = m.uv; var b = m.uv2; var q = m.uv3; var map = new Dictionary<int, int>(); var mt = m.triangles;
            for (int i = 0; i < mt.Length; i++) { int k = mt[i], d = Mathf.RoundToInt(b[k].y); slot[d] = b[k].x; if (d >= Extras.Length || q[k].x < 1.5f) continue; if (!map.TryGetValue(k, out int to)) { map[k] = to = v.Count; v.Add(mv[k]); n.Add(mn[k]); c.Add(mc[k]); u0.Add(a[k]); u1.Add(b[k]); u2.Add(q[k]); } tri.Add(to); } }
        for (int d = 0; d < Extras.Length; d++) for (int k = 0; k < 2; k++) { int q = v.Count; float side = k == 0 ? 1 : -1; for (int i = 0; i < 4; i++) { float x = i % 2 - .5f, y = i / 2 - .5f; v.Add(new Vector3(slot[d] - side * x * CardW, y * CardH, side * (.035f + d % 2 * .02f))); n.Add(new Vector3(0, 0, side)); c.Add(new Color(1, 1, 1, .12f)); u0.Add(new Vector2((d + x + .5f) / 12, (y + .5f + (k == 0 ? 1 : 0)) * .5f)); u1.Add(new Vector2(slot[d], d)); u2.Add(new Vector2(k, 0)); } tri.AddRange(new[] { q, q + 1, q + 2, q + 2, q + 1, q + 3 }); }
        { // the sign in front of the hats: a dark board in a light frame. Its words: PageSign
            void Box(Vector3 at, Vector3 half, Color col) { foreach (var f in new[] { Vector3.forward, Vector3.left, Vector3.right, Vector3.up, Vector3.down }) { var a = Vector3.Cross(f, Mathf.Abs(f.y) > .5f ? Vector3.forward : Vector3.up); var b = Vector3.Cross(a, f); int q = v.Count; for (int i = 0; i < 4; i++) { v.Add(at + Vector3.Scale(f + a * (i % 2 * 2 - 1) + b * (i / 2 * 2 - 1), half)); n.Add(f); c.Add(col); u0.Add(Vector2.zero); u1.Add(new Vector2(0, -9)); u2.Add(new Vector2(4, 0)); } tri.AddRange(new[] { q, q + 1, q + 2, q + 2, q + 1, q + 3 }); } }
            var on = new Vector3(0, PageAt.y - 1.12f, 7.42f - PageAt.x - .024f); Box(on, new Vector3(.46f, .125f, .012f), new Color(.42f, .24f, .11f)); Box(on + new Vector3(0, 0, .006f), new Vector3(.444f, .109f, .012f), new Color(.10f, .055f, .03f)); }
        const string p = R + "RackMore.asset"; var o = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!o) { o = new Mesh(); AssetDatabase.CreateAsset(o, p); } o.Clear(); o.name = "RackMore"; o.SetVertices(v); o.SetNormals(n); o.SetColors(c); o.SetUVs(0, u0); o.SetUVs(1, u1); o.SetUVs(2, u2); o.SetTriangles(tri, 0); o.bounds = mesh["Rack0"].bounds; { var all = o.bounds; for (int s = 1; s < 3; s++) all.Encapsulate(mesh["Rack" + s].bounds); all.Expand(.3f); o.bounds = all; } EditorUtility.SetDirty(o); mesh["RackMore"] = o;
        var look = Mat("RackMore", "Rack", ("_MainTex", R + "RackMore.png"), ("_Ice", R + "RackIce.png")); look.SetFloat("_Page", 1); look.SetFloat("_Cards", 1); look.EnableKeyword("_CARDS"); look.SetFloat("_Foil", 0); EditorUtility.SetDirty(look); Show(wall, "WallMore", "RackMore", look, Vector3.zero);
    }
    // the show frame's parts 24, a special turned by the graph, and 25, its picture while its shape is on its way
    static (Transform, Transform) Frame24(Transform hero) {
        var t = Show(hero, "Special", "Board_Free", AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/Gear.mat"), Vector3.zero); t.localRotation = Quaternion.Euler(-90, 0, 0); Glow(t).Item2.enabled = true; t.gameObject.SetActive(false);
        const string p = R + "RackCard.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(p); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, p); } m.Clear(); m.name = "RackCard"; m.vertices = Enumerable.Range(0, 4).Select(i => new Vector3((i % 2 - .5f) * CardW, (i / 2 - .5f) * CardH, 0) * 1.05f).ToArray(); m.uv = Enumerable.Range(0, 4).Select(i => new Vector2(i % 2, i / 2)).ToArray(); m.triangles = new[] { 0, 2, 1, 1, 2, 3 }; m.RecalculateBounds(); EditorUtility.SetDirty(m); mesh["RackCard"] = m;
        var q = Show(hero, "Picture", "RackCard", Mat("RackCard", "RackCard", ("_MainTex", R + "RackMore.png")), Vector3.zero); q.gameObject.SetActive(false); if (q.GetSiblingIndex() != 25) throw new Exception("the frame's parts are out of order: " + q.GetSiblingIndex()); return (t, q);
    }
    // turns to the next twelve: page/src/game.ts, turnPage
    static readonly Vector3 PageAt = new Vector3(7.13f, 2.13f, -4.45f);
    static void PageSign(Transform h) {
        var t = Words(h, "AL_RackPage", PageAt + Vector3.left * .012f, .8f, new Color(1, .96f, .86f), new Vector2(1.2f, .4f)); t.localRotation = Quaternion.LookRotation(Vector3.right); t.gameObject.layer = 5; var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(1.0f, .32f, .12f);
    }

    // Everything for the specials, put into the scene as it stands. After it: RideBuild.Lay, for what is carried in the hand
    public static string SpecialAgain() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); } var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; var said = Graphs();
        var shelf = root.Find("Looks"); StandIns(shelf); var me = root.Find("AL_Ride").GetComponent<Variables>(); var links = new Dictionary<string, object>(); Chime(root.Find("AL_Fx"), links); foreach (var k in links) me.declarations.Set(k.Key, k.Value); me.declarations.Set("Looks", shelf.gameObject); EditorUtility.SetDirty(me);
        for (int i = 0; i < Slots; i++) { var t = root.Find("AL_Ride" + i); var v = t.GetComponent<Variables>(); Glow(v.declarations); EditorUtility.SetDirty(v); AlpBuild.Detail(t.gameObject, Vector3.zero, 200, t.GetComponentsInChildren<MeshRenderer>(true), null); }
        Find(root); said += "\n" + CarGear(root); EditorSceneManager.MarkSceneDirty(s); return said + "\n" + RackAgain();
    }
}
