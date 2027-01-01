using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using BS;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Unity.VisualScripting; using Newtonsoft.Json.Linq;

// Everything a rider needs, put into the scene: sixteen rides at the start, gates, bells, pace riders, HUD, sounds, veil.
// Run after tools/RideGraph.cs (this file is joined to it by tools/ride.sh, as script run takes one file).
public static partial class RideBuild {
    const string R = "Assets/Alpspace/Ride/", Au = "Assets/Alpspace/Audio/", ScenePath = "Assets/Scenes/Alpspace.unity"; public const int Slots = RideGraph.Slots;
    static readonly Vector3 Hub = new Vector3(0, 2560, -1250);
    static Dictionary<string, Mesh> mesh; static Material[] skins; static Material blaze, uber, gear, plank, sign, bell, fx, clump, streaks, meter, meterS, laneM, track, twin, spray, ghost, veil, wing, bow, lit, sledge; static JObject course; static JObject hubj;

    static void Set(Component c, params (string, object)[] fields) {
        var so = new SerializedObject(c); foreach (var (k, v) in fields) { var p = so.FindProperty(k); if (p == null) throw new Exception(c.GetType().Name + " has no " + k);
            switch (v) { case bool b: p.boolValue = b; break; case int i: if (p.propertyType == SerializedPropertyType.Enum) p.intValue = i; else p.intValue = i; break; case float f: p.floatValue = f; break; case string s: p.stringValue = s; break; case Vector2 a: p.vector2Value = a; break; case Vector3 a: p.vector3Value = a; break; case Vector4 a: p.vector4Value = a; break; default: throw new Exception("type " + v); } }
        so.ApplyModifiedPropertiesWithoutUndo();
    }
    static Transform G(Transform p, string n, Vector3 at, int layer = 0) { var g = new GameObject(n) { layer = layer }; g.transform.SetParent(p, false); g.transform.localPosition = at; return g.transform; }
    static Transform Show(Transform p, string n, string m, Material mat, Vector3 at, float yaw = 0) {
        var t = G(p, n, at); t.localEulerAngles = new Vector3(0, yaw, 0); t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh[m]; var r = t.gameObject.AddComponent<MeshRenderer>();
        r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; Probed(r); return t;
    }
    static void Probed(MeshRenderer r) { if (!r.sharedMaterial.HasProperty("_Probe") || r.sharedMaterial.GetFloat("_Probe") < .01f) return; r.lightProbeUsage = LightProbeUsage.BlendProbes; r.reflectionProbeUsage = ReflectionProbeUsage.Simple; } // tools/ProbeBuild.cs
    static T Page<T>(Transform t) where T : Component { Id(t); return t.gameObject.AddComponent<T>(); }
    static void Id(Transform t) { var o = t.GetComponent<BSObjectId>(); if (!o) o = t.gameObject.AddComponent<BSObjectId>(); o.Id = "alp_" + t.name.ToLowerInvariant(); EditorUtility.SetDirty(o); }
    // Anton, every letter drawn beforehand, with a dark edge so it reads on snow and sky
    const string Ink = "Assets/Alpspace/Fonts/";
    static TMPro.TMP_FontAsset Letters() {
        var path = Ink + "Anton SDF.asset"; var f = AssetDatabase.LoadAssetAtPath<TMPro.TMP_FontAsset>(path); if (f) return f; Directory.CreateDirectory(Ink);
        f = TMPro.TMP_FontAsset.CreateFontAsset(AssetDatabase.LoadAssetAtPath<Font>("Assets/ThirdParty/Anton/Anton.ttf"), 72, 9, UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA, 1024, 1024, TMPro.AtlasPopulationMode.Dynamic, false);
        var all = new string(Enumerable.Range(32, 95).Concat(Enumerable.Range(192, 64)).Select(c => (char)c).ToArray()); f.TryAddCharacters(all, out var missing); f.atlasPopulationMode = TMPro.AtlasPopulationMode.Static;
        f.fallbackFontAssetTable = new List<TMPro.TMP_FontAsset> { TMPro.TMP_Settings.defaultFontAsset }; AssetDatabase.CreateAsset(f, path); f.atlasTexture.name = "Anton Atlas"; f.material.name = "Anton Material"; AssetDatabase.AddObjectToAsset(f.atlasTexture, f); AssetDatabase.AddObjectToAsset(f.material, f); AssetDatabase.SaveAssets(); return f;
    }
    static Material LetterMat(string n, bool onTop) {
        var path = Ink + "Anton " + n + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (!m) { m = new Material(Letters().material); AssetDatabase.CreateAsset(m, path); }
        m.shader = Shader.Find(onTop ? "TextMeshPro/Mobile/Distance Field Overlay" : "TextMeshPro/Mobile/Distance Field"); m.SetTexture("_MainTex", Letters().atlasTexture); m.SetFloat("_FaceDilate", .08f); m.SetColor("_OutlineColor", new Color(.03f, .05f, .16f, 1)); m.SetFloat("_OutlineWidth", n == "Hut" ? .12f : .22f); m.EnableKeyword("OUTLINE_ON"); m.SetFloat("_CullMode", 2); /* never seen mirrored from behind */ EditorUtility.SetDirty(m); return m;
    }
    static Transform Words(Transform p, string n, Vector3 at, float size, Color c, Vector2 box, string text = "", int align = 1, int valign = 1) {
        var go = G(p, n, at).gameObject; var f = Letters(); var m = go.AddComponent<TMPro.TextMeshPro>(); var t = go.transform; t.localPosition = at; /* the text swaps the transform for its own */ m.font = f; m.fontSharedMaterial = n.StartsWith("AL_Hud") ? LetterMat("HUD", true) : LetterMat(n.StartsWith("AL_ModeInfo") ? "Gate" : "Hut", false); m.raycastTarget = false; var b = Page<BSText>(t);
        Set(b, ("text", text), ("fontSize", size), ("color", (Vector4)c), ("rectTransformSizeDelta", box), ("horizontalAlignment", align), ("verticalAlignment", valign), ("enableWordWrapping", false)); return t;
    }
    static float Snow(float x, float z, float from = 2900) { return Physics.Raycast(new Vector3(x + Hub.x, from, z + Hub.z), Vector3.down, out var h, 3100, RideGraph.Ground, QueryTriggerInteraction.Ignore) ? h.point.y - Hub.y : throw new Exception($"no snow at {x},{z}"); }
    // the maps are drawn straight and wound afterwards (Bend.cs): where a place of the drawing really is, and which way it looks
    static Vector3 On(Bend b, Vector3 p) => b == null ? p : b.At(p);
    static float Way(Bend b, Vector3 p) => b == null ? 0 : b.Yaw(p);
    static float SnowNear(Vector3 p) => Physics.Raycast(Hub + p + Vector3.up * 5, Vector3.down, out var h, 60, RideGraph.Ground, QueryTriggerInteraction.Ignore) ? h.point.y - Hub.y : p.y;
    static Vector3 P(JToken a) => new Vector3((float)a[0], (float)a[1], (float)a[2]);
    // Picked by ear (tools/picked_sounds.py). What Pixabay's licence keeps out of a public repository lies in Ours; without it a fresh clone builds with the older sounds
    const string Ours = "Assets/ThirdParty/Sounds/";
    static readonly Dictionary<string, string> Before = new() { ["BoostFar"] = "Boost", ["BoostFireLoop"] = "RockLoop", ["BoostEnd"] = "SnowThrow", ["Toy"] = "Jump", ["UberYeti"] = "Special", ["UberAlphorn"] = "Special", ["UberEdelweiss"] = "Special", ["UberStorm"] = "Special", ["GondolaLoop"] = "RockLoop", ["GondolaMast"] = "Land", ["TrainHorn"] = "Go", ["DragonRoar"] = "Special" };
    static AudioClip Clip(string n) { foreach (var f in new[] { Ours + n, Au + n }) { var c = AssetDatabase.LoadAssetAtPath<AudioClip>(f + ".wav"); if (c) return c; } return Before.TryGetValue(n, out var old) ? Clip(old) : throw new FileNotFoundException(n); }

    static void Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        AlpBuild.Tex(R + "Gear.png", 2048, true, false, TextureWrapMode.Clamp, 5); foreach (var q in new[] { "Gear2", "Gear3" }) AlpBuild.Tex(R + q + ".png", 2048, true, false, TextureWrapMode.Clamp, 6); AlpBuild.Tex(R + "Signs.png", 1024, true, false, TextureWrapMode.Clamp, 6); AlpBuild.Model(R + "Gear.fbx", false);
        Clips(true);
    }
    // all: every clip again; else only those that were just put there, which Unity takes in stereo and without loading them ahead
    static void Clips(bool all) {
        foreach (var f in Directory.GetFiles(Au, "*.wav").Concat(Directory.Exists(Ours) ? Directory.GetFiles(Ours, "*.wav") : new string[0]).Select(q => q.Replace('\\', '/'))) {
            var a = (AudioImporter)AssetImporter.GetAtPath(f); var n = Path.GetFileNameWithoutExtension(f); if (!all && (a.forceToMono || n == "Music")) continue; var s = a.defaultSampleSettings; a.forceToMono = n != "Music";
            s.loadType = n == "Music" ? AudioClipLoadType.Streaming : n.EndsWith("Loop") ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = n.EndsWith("Loop") || n == "Music" ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .55f; s.preloadAudioData = n != "Music";
            a.defaultSampleSettings = s; a.loadInBackground = n == "Music"; { var so = new SerializedObject(a); so.FindProperty("m_Normalize").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); } /* the levels are set in the files */ a.SaveAndReimport();
        }
    }
    static Material Mat(string n, string shader, params (string, string)[] tex) => AlpBuild.Mat(R + "Materials/", n, "Alpspace/" + shader, tex);
    static ParticleSystem Puff(Transform p, string n, Vector3 at, float life, float speed, float size, int max, float cone, bool streak = false, float fall = .55f, float carry = 0, float grow = 2.5f, float alpha = .85f, Material mat = null) {
        var t = G(p, n, at); var s = t.gameObject.AddComponent<ParticleSystem>(); s.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear); var m = s.main; m.loop = true; m.playOnAwake = true; m.startLifetime = new ParticleSystem.MinMaxCurve(life * .5f, life); m.startSpeed = new ParticleSystem.MinMaxCurve(speed * .4f, speed); m.startSize = new ParticleSystem.MinMaxCurve(size * .5f, size); m.maxParticles = max; m.simulationSpace = ParticleSystemSimulationSpace.World; m.gravityModifier = streak ? 0 : fall; m.startColor = streak ? new Color(1, 1, 1, .5f) : new ParticleSystem.MinMaxGradient(new Color(.80f, 1, 1, alpha * .7f), new Color(1, 1, 1, alpha)); /* red is each puff's own number: the shader gives every one another shape by it */ m.startRotation = 0f; if (carry > 0) { var iv = s.inheritVelocity; iv.enabled = true; iv.mode = ParticleSystemInheritVelocityMode.Initial; iv.curve = carry; m.emitterVelocityMode = ParticleSystemEmitterVelocityMode.Transform; }
        var e = s.emission; e.rateOverTime = 0; var sh = s.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = cone; sh.radius = streak ? 3.2f : .3f; if (streak) { sh.shapeType = ParticleSystemShapeType.Donut; sh.radius = 3.4f; sh.donutRadius = 1.1f; }
        var k = s.colorOverLifetime; k.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, streak ? new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .3f), new GradientAlphaKey(0, 1) } : new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.6f, .4f), new GradientAlphaKey(0, 1) }); k.color = g;
        if (!streak) { var z = s.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 1 / grow, 0, 2.2f), new Keyframe(1, 1, .2f, 0))); }
        var r = t.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat ? mat : fx; r.sortingFudge = 0; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; if (streak) { r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 14; r.velocityScale = 0; } return s;
    }
    // Which way the snow faces, a metre apart, for laying tracks flat on it. Returns the map's corner and one over its size.
    const string Crumbs = "Assets/Alpspace/Village/Crumbs.png", TiltMap = "Assets/Alpspace/Village/Tilt.png";
    // the end of its names in the scene and in Alpspace/Track
    static string Letter(Slope s) => new Dictionary<string, string> { ["village"] = "", ["ember"] = "E", ["first_thaw"] = "T", ["whiteout_city"] = "C", ["runaway_express"] = "R", ["frozen_wave"] = "W", ["black_abyss"] = "A", ["midnight_fair"] = "F", ["dragon_rest"] = "D", ["moon_drop"] = "M" }[s.Id];
    static Dictionary<string, float[]> Medals => new() { ["village"] = MedalSeconds, ["ember"] = EmberSeconds, ["whiteout_city"] = new[] { 175f, 210f, 255f }, ["runaway_express"] = new[] { 180f, 215f, 260f }, ["frozen_wave"] = new[] { 195f, 235f, 285f }, ["black_abyss"] = new[] { 165f, 200f, 250f }, ["midnight_fair"] = new[] { 185f, 220f, 270f }, ["dragon_rest"] = new[] { 180f, 215f, 260f }, ["moon_drop"] = new[] { 215f, 255f, 310f } }; // as in page/src/tricks.ts, best first
    static IEnumerable<Slope> Races => AlpSlope.All.Where(s => !s.Free);
    static Material Grooves(string n, float two, Dictionary<Slope, Vector4> areas) { var m = Mat(n, "Track", new[] { ("_Noise", "Assets/Alpspace/Village/Clouds.png"), ("_Crumbs", Crumbs) }.Concat(areas.Keys.Select(s => ("_Tilt" + Letter(s), s.Dir + "Tilt.png"))).ToArray()); foreach (var (s, a) in areas) m.SetVector("_Area" + Letter(s), a); m.SetFloat("_Twin", two); return m; }
    // the track shader reads red and green at full size only: two channels, no smaller copies, a fifth of the download
    public static string TiltSmall(string map = TiltMap) {
        var t = (TextureImporter)AssetImporter.GetAtPath(map); t.mipmapEnabled = false; t.npotScale = TextureImporterNPOTScale.None; t.alphaSource = TextureImporterAlphaSource.None;
        foreach (var (p, f) in new[] { ("Android", TextureImporterFormat.EAC_RG), ("Standalone", TextureImporterFormat.BC5) }) { var q = t.GetPlatformTextureSettings(p); q.overridden = true; q.maxTextureSize = 2048; q.format = f; q.crunchedCompression = false; t.SetPlatformTextureSettings(q); }
        t.SaveAndReimport(); var x = AssetDatabase.LoadAssetAtPath<Texture2D>(map); return x.width + "x" + x.height + " " + x.format + " mips " + x.mipmapCount;
    }
    static Vector4 Tilt(Slope at) {
        var map = at.Dir + "Tilt.png";
        Physics.SyncTransforms(); bool open = at.Free, town = at.Id == "whiteout_city"; var parts = AlpSlope.Root(at).transform.Find(open ? "Solid" : "Terrain").GetComponentsInChildren<MeshCollider>(); var b = parts[0].bounds; foreach (var p in parts) b.Encapsulate(p.bounds);
        if (open) b = new Bounds(new Vector3(Hub.x + at.At.x, b.center.y, Hub.z + 2130), new Vector3(1584, b.size.y, 4356)); /* only where anyone rides, three metres a point */ float per = open ? 3 : 1;
        int w = Mathf.Min(1024, Mathf.CeilToInt(b.size.x / per / 4) * 4), h = Mathf.Min(2048, Mathf.CeilToInt(b.size.z / per / 4) * 4); var px = new Color32[w * h];
        // wagons, bridges and the ship are ridden too, but never what hangs over them: only within two metres of the deck's own line
        var decks = (JObject.Parse(File.ReadAllText(at.Dir + "course.json"))["decks"] ?? new JArray()).SelectMany(d => d["points"].Select(q => (p: Hub + at.At + On(Bend.Of(at.Dir), P(q)), half: (float)d["half"] + 1))).ToArray();
        bool Deck(Vector3 q) => decks.Any(d => Mathf.Abs(q.z - d.p.z) < 9 && Mathf.Abs(q.x - d.p.x) < d.half && Mathf.Abs(q.y - d.p.y) < 5);
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
            var n = Vector3.up; float top = float.MinValue; foreach (var q in Physics.RaycastAll(new Vector3(b.min.x + (x + .5f) / w * b.size.x, b.max.y + 5, b.min.z + (y + .5f) / h * b.size.z), Vector3.down, b.size.y + 10, RideGraph.Ground)) if (q.point.y > top && (q.collider.name.StartsWith("Terrain") || (q.normal.y > .6f && (town || Deck(q.point))))) /* in the city every roof is ridden */ { top = q.point.y; n = q.normal; }
            px[y * w + x] = new Color(n.x * .5f + .5f, n.z * .5f + .5f, 0, 1);
        }
        var t = new Texture2D(w, h, TextureFormat.RGBA32, false, true); t.SetPixels32(px); File.WriteAllBytes(map, t.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(t); AssetDatabase.ImportAsset(map); AlpBuild.Tex(map, 2048, false, false, TextureWrapMode.Clamp, 4); TiltSmall(map);
        return new Vector4(b.min.x, b.min.z, 1 / b.size.x, 1 / b.size.z);
    }
    // the thrown snow, as plain numbers: 80 little cards on each side, lumps and soft puffs in turn, and the shader flies them
    static Mesh Wing() {
        var v = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>(); const int N = 160;
        for (int i = 0; i < N; i++) { float a = i * .61803f % 1, b = i * .75488f % 1, along = i * .56984f % 1; bool soft = i % 2 > 0; int e = v.Count; for (int q = 0; q < 4; q++) { v.Add(new Vector3(q % 2 * 2 - 1, q / 2 * 2 - 1, along)); c.Add(new Color(i / (N / 2), a, b, soft ? 1 : 0)); } tri.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        var path = R + "Wing.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Wing"; m.SetVertices(v); m.SetColors(c); m.SetTriangles(tri, 0); m.bounds = new Bounds(Vector3.zero, new Vector3(30, 30, 1)); EditorUtility.SetDirty(m); return m;
    }
    // the powder at the nose, in the same way: 48 cards on each side
    static Mesh Bow() {
        var v = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>(); const int N = 96;
        for (int i = 0; i < N; i++) { float a = i * .61803f % 1, b = i * .75488f % 1; bool soft = i / 2 % 3 > 0; int e = v.Count; for (int q = 0; q < 4; q++) { v.Add(new Vector3(q % 2 * 2 - 1, q / 2 * 2 - 1, 0)); c.Add(new Color(i % 2, a, b, soft ? 1 : 0)); } tri.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        var path = R + "Bow.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Bow"; m.SetVertices(v); m.SetColors(c); m.SetTriangles(tri, 0); m.bounds = new Bounds(Vector3.zero, new Vector3(30, 200, 1)); EditorUtility.SetDirty(m); return m;
    }
    // the flames of a boost as plain numbers for the Blaze shader: 60 puffs, two streaks, a ring and a glow
    static Mesh Blaze() {
        var v = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>(); void Card(Color q) { int e = v.Count; for (int k = 0; k < 4; k++) { v.Add(new Vector3(k % 2 * 2 - 1, k / 2 * 2 - 1, 0)); c.Add(q); } tri.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        void Band(int n, Func<int, int, Vector3> at, Color q) { int e = v.Count; for (int a = 0; a <= n; a++) for (int b = 0; b < 2; b++) { v.Add(at(a, b)); c.Add(q); if (a < n && b == 0) { int k = e + a * 2; tri.AddRange(new[] { k, k + 1, k + 2, k + 2, k + 1, k + 3 }); } } }
        for (int s = 0; s < 2; s++) Band(8, (a, b) => new Vector3(b * 2 - 1, a / 8f, 0), new Color(s, s * .37f, 0, .33f)); Band(36, (a, b) => new Vector3(a / 36f, b, 0), new Color(0, 0, 0, .66f));
        for (int i = 0; i < 60; i++) Card(new Color(i % 2, i * .61803f % 1, i * .75488f % 1, 0)); Card(new Color(.5f, 0, 0, 1));
        var path = R + "Blaze.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Blaze"; m.SetVertices(v); m.SetColors(c); m.SetTriangles(tri, 0); m.bounds = new Bounds(Vector3.zero, new Vector3(12, 6, 3)); EditorUtility.SetDirty(m); return m;
    }
    // Sparks and water as plain numbers for the Spray shader: alpha times ten says what each corner belongs to. One mesh goes with the board, the other is the splash
    public static string SprayMesh() => Spray(false).vertexCount + " " + Spray(true).vertexCount;
    static Mesh Spray(bool splash) {
        var v = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>(); float R(int i, float k) => i * k % 1;
        void Card(Color q, float low) { int e = v.Count; for (int k = 0; k < 4; k++) { v.Add(new Vector3(k % 2 * 2 - 1, k / 2 == 0 ? low : 1, 0)); c.Add(q); } tri.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        void Sheet(int cols, int rows, Func<float, float, Vector3> at, Color q) { int e = v.Count; for (int a = 0; a <= cols; a++) for (int b = 0; b <= rows; b++) { v.Add(at(a / (float)cols, b / (float)rows)); c.Add(q); if (a < cols && b < rows) { int k = e + a * (rows + 1) + b; tri.AddRange(new[] { k, k + 1, k + rows + 1, k + rows + 1, k + 1, k + rows + 2 }); } } }
        if (splash) { // the foam it leaves, mist, the crown, tongues of water, drops
            Sheet(40, 3, (a, b) => new Vector3(a, b, 0), new Color(0, 0, 0, .9f)); for (int i = 0; i < 4; i++) Card(new Color((i + .5f) / 4, R(i, .75488f), R(i, .56984f), 1), -1);
            Sheet(48, 4, (a, b) => new Vector3(a, b, 0), new Color(0, 0, 0, .4f)); for (int i = 0; i < 14; i++) Card(new Color((i + .3f * R(i, .61803f)) / 14, R(i, .75488f), R(i, .56984f), .8f), -1); for (int i = 0; i < 60; i++) Card(new Color(R(i, .61803f), R(i, .75488f), R(i, .56984f), .5f), -1);
        } else { // the wake, mist, two fans on each side, clusters over them, sparks (drops on the lake) and their glow
            Sheet(14, 10, (a, b) => new Vector3(a * 2 - 1, b, 0), new Color(0, 0, 0, .3f)); for (int i = 0; i < 6; i++) Card(new Color(i % 2, R(i, .61803f), R(i, .56984f), .7f), -1);
            for (int lay = 1; lay >= 0; lay--) foreach (var side in new[] { -1f, 1f }) Sheet(6, 14, (a, b) => new Vector3(side, a, b), new Color(lay, 0, 0, .2f));
            for (int i = 0; i < 20; i++) Card(new Color(i % 2, R(i, .61803f), R(i, .56984f), .6f), -1); for (int k = 0; k < 2; k++) Card(new Color(k, 0, 0, .1f), -1); for (int i = 0; i < 130; i++) Card(new Color(R(i, .61803f), R(i, .75488f), R(i, .56984f), 0), 0);
        }
        var n = splash ? "Splash" : "Spray"; var path = RideBuild.R + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = n; m.SetVertices(v); m.SetColors(c); m.SetTriangles(tri, 0); m.bounds = new Bounds(Vector3.zero, splash ? new Vector3(12, 12, 2.5f) : new Vector3(60, 60, 1.5f)); EditorUtility.SetDirty(m); return m;
    }
    // the upper side of the deck as tools/gear_build.py shapes it (deck, board and skis there), 4 mm above it
    static Mesh Deck(bool skis) {
        float len = skis ? 1.78f : 1.62f, tip = skis ? .128f : .345f, waist = skis ? .088f : .285f, tipz = skis ? .70f : .60f, rise = skis ? .14f : .115f, thick = skis ? .02f : .017f, tail = skis ? .45f : 1; int rows = 34, cols = skis ? 4 : 8;
        var v = new List<Vector3>(); var uv = new List<Vector4>(); var tri = new List<int>();
        foreach (var x0 in skis ? new[] { -.125f, .125f } : new[] { 0f }) for (int i = 0; i <= rows; i++) { float z = Mathf.Sin((i * 2f / rows - 1) * Mathf.PI / 2) * len / 2, a = Mathf.Abs(z), e = Mathf.Clamp01((a - tipz) / (len / 2 - tipz)), k = Mathf.Clamp01(a / tipz);
            float w = (waist + (tip - waist) * k * k) * Mathf.Sqrt(Mathf.Max(1 - Mathf.Pow(e, 2.4f), .0016f)) * .985f / 2, y = rise * (z > 0 ? 1 : tail) * Mathf.Pow(e, 1.7f) + .012f * (1 - k * k) + thick + .004f;
            for (int j = 0; j <= cols; j++) { float s = j * 2f / cols - 1; v.Add(new Vector3(x0 + s * w, y + .002f * (1 - s * s), z)); uv.Add(new Vector4(s, z, w, len / 2)); if (i < rows && j < cols) { int q = v.Count - 1; tri.AddRange(new[] { q, q + cols + 1, q + 1, q + 1, q + cols + 1, q + cols + 2 }); } } }
        var path = R + (skis ? "BoostSkis.asset" : "BoostBoard.asset"); var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = skis ? "BoostSkis" : "BoostBoard"; m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
    }
    // The same level as light on the snow, from the nose to 3.1 m ahead: who looks down the hill has the deck below the edge of their sight. In short pieces, because the shader bends it into the turn
    static Mesh Lane() {
        var path = R + "BoostLane.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "BoostLane"; const float W = .60f, L = 1.05f, Mid = 2.09f; const int N = 14; var v = new List<Vector3>(); var uv = new List<Vector4>(); var tri = new List<int>();
        for (int i = 0; i <= N; i++) for (int j = 0; j < 3; j++) { float z = Mathf.Lerp(-L, L, i / (float)N), x = j - 1; v.Add(new Vector3(x * W, 0, Mid + z)); uv.Add(new Vector4(x, z, W, L)); if (i < N && j < 2) { int q = v.Count - 1; tri.AddRange(new[] { q, q + 3, q + 1, q + 1, q + 3, q + 4 }); } }
        m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0); m.bounds = new Bounds(new Vector3(0, 1.5f, Mid), new Vector3(W * 6, 7, L * 3)); /* tall: on a flat screen the shader lifts it into the picture, and until then it must not be left out */ EditorUtility.SetDirty(m); return m;
    }
    static Mesh Flat(string n, float w, float h) {
        var path = R + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh { name = n }; m.Clear(); w /= 2; h /= 2;
        m.vertices = new[] { new Vector3(-w, -h, 0), new Vector3(w, -h, 0), new Vector3(-w, h, 0), new Vector3(w, h, 0) }; m.uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }; m.normals = Enumerable.Repeat(Vector3.back, 4).ToArray(); m.triangles = new[] { 0, 2, 1, 1, 2, 3 }; m.bounds = new Bounds(Vector3.zero, new Vector3(w * 2, h * 2, .2f)); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    // a sign plate in one piece: round corners, a brass rim that stands proud, a dark field sunk into it. It faces the reader (-z)
    static Transform Plate(Transform p, string n, float w, float h, Vector3 at) {
        const int Q = 6; float r = Mathf.Min(.035f, h * .3f), rim = .007f; var v = new List<Vector3>(); var nn = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>(); int ring = (Q + 1) * 4;
        Color brass = new Color(.80f, .52f, .20f, .55f), side = new Color(.42f, .25f, .09f, .3f), field = new Color(.022f, .03f, .065f, .12f);
        void Ring(float inset, float z, Vector3 face, float lean, Color col) { for (int k = 0; k < 4; k++) for (int i = 0; i <= Q; i++) { float a = (k + i / (float)Q) * Mathf.PI / 2; var d = new Vector3(Mathf.Cos(a), Mathf.Sin(a)); var mid = new Vector3((k == 0 || k == 3 ? 1 : -1) * (w / 2 - r), (k < 2 ? 1 : -1) * (h / 2 - r)); v.Add(mid + d * (r - inset) + Vector3.forward * z); nn.Add((face + d * lean).normalized); c.Add(col); } }
        void Join(int a, int b) { for (int i = 0; i < ring; i++) { int j = (i + 1) % ring; tri.AddRange(new[] { a + i, b + i, a + j, a + j, b + i, b + j }); } }
        Ring(0, .022f, Vector3.zero, 1, side); Ring(0, .003f, Vector3.zero, 1, side); Join(0, ring); // edge
        Ring(0, .003f, Vector3.back, 1, brass); Ring(.002f, 0, Vector3.back, .3f, brass); Ring(rim, 0, Vector3.back, -.3f, brass); Ring(rim + .002f, .004f, Vector3.back, -1, brass); Join(ring * 2, ring * 3); Join(ring * 3, ring * 4); Join(ring * 4, ring * 5);
        Ring(rim + .002f, .004f, Vector3.back, 0, field); for (int i = 1; i < ring - 1; i++) tri.AddRange(new[] { ring * 6, ring * 6 + i + 1, ring * 6 + i });
        for (int i = 0; i < tri.Count; i += 3) { var f = Vector3.Cross(v[tri[i + 1]] - v[tri[i]], v[tri[i + 2]] - v[tri[i]]); if (Vector3.Dot(f, nn[tri[i]] + nn[tri[i + 1]] + nn[tri[i + 2]]) < 0) (tri[i + 1], tri[i + 2]) = (tri[i + 2], tri[i + 1]); }
        var path = R + "Plate" + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Plate" + n; m.SetVertices(v); m.SetNormals(nn); m.SetColors(c); m.SetUVs(0, v.Select(_ => new Vector2(.125f, .0625f)).ToList()); m.SetTriangles(tri, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m);
        mesh["Plate" + n] = m; return Show(p, "Plate", "Plate" + n, plank, at);
    }
    // the places for a hit (RideGraph.Takes): Land.wav, Land2.wav, Land3.wav ... go round until every place has one, so a new recording is only put into the folder
    static AudioClip Take(string n, int place) { if (File.Exists(Ours + n + ".wav")) return Clip(n); var have = Enumerable.Range(1, 9).Select(k => n + (k > 1 ? k.ToString() : "")).Where(q => File.Exists(Au + q + ".wav")).ToArray(); return Clip(have.Length > 0 ? have[place % have.Length] : n); }
    static AudioSource Loop(Transform p, string n) { var a = G(p, n, Vector3.zero).gameObject.AddComponent<AudioSource>(); a.clip = Clip(n + "Loop"); a.loop = true; a.playOnAwake = true; a.volume = 0; a.spatialBlend = 0; return a; }

    static readonly SeatPose Board = new SeatPose { // sideways on the deck, left foot leading, knees soft, chest opened towards the nose
        pelvisPosition = new Vector3(-.10f, -.03f, -.02f), pelvisRotation = Quaternion.Euler(0, 58, 0), chestHint = new Vector3(.02f, .45f, .10f),
        leftFootPosition = new Vector3(0, -.80f, .27f), leftFootRotation = Quaternion.Euler(0, 72, 0), rightFootPosition = new Vector3(0, -.80f, -.27f), rightFootRotation = Quaternion.Euler(0, 96, 0),
        leftKneeHint = new Vector3(.32f, -.35f, .34f), rightKneeHint = new Vector3(.34f, -.35f, -.26f), leftHandPosition = new Vector3(.18f, .16f, .62f), leftHandRotation = Quaternion.Euler(0, 10, 0), rightHandPosition = new Vector3(.30f, .20f, -.46f), rightHandRotation = Quaternion.Euler(0, 110, 0) };
    static readonly SeatPose Skis = new SeatPose {
        pelvisPosition = new Vector3(0, -.05f, -.12f), pelvisRotation = Quaternion.identity, chestHint = new Vector3(0, .42f, .10f),
        leftFootPosition = new Vector3(-.12f, -.80f, -.02f), leftFootRotation = Quaternion.identity, rightFootPosition = new Vector3(.12f, -.80f, -.02f), rightFootRotation = Quaternion.identity,
        leftKneeHint = new Vector3(-.13f, -.35f, .4f), rightKneeHint = new Vector3(.13f, -.35f, .4f), leftHandPosition = new Vector3(-.36f, .08f, .38f), leftHandRotation = Quaternion.Euler(0, 15, 0), rightHandPosition = new Vector3(.36f, .08f, .38f), rightHandRotation = Quaternion.Euler(0, -15, 0) };
    // On the sled (tools/sled_build.py): the one in front sits low between the runners, feet against the curl, hands at the rope's grip; the second on the bench behind, feet on the runners, holding its edge;
    // the third stands at the back on the runners' ends, holding the bow. All numbers as seen from the point the ride turns about, .85 above the snow; the right side, the left one is its mirror
    static SeatPose Astride(int place, Vector3 chest, Vector3 foot, float toes, Vector3 knee, Vector3 hand, Vector3 grip, bool free = false) { var o = RideGraph.Places[place].at; Vector3 L(Vector3 v) => new Vector3(-v.x, v.y, v.z) - o; Vector3 lh = free ? new Vector3(.09f, .135f, -.985f) : hand; return new SeatPose {
        pelvisPosition = Vector3.zero, pelvisRotation = Quaternion.identity, chestHint = chest, leftFootPosition = L(foot), rightFootPosition = foot - o, leftFootRotation = Quaternion.Euler(toes, 0, 0), rightFootRotation = Quaternion.Euler(toes, 0, 0),
        leftKneeHint = L(knee), rightKneeHint = knee - o, leftHandPosition = L(lh), rightHandPosition = hand - o, leftHandRotation = Quaternion.Euler(free ? 0 : grip.x, free ? 0 : -grip.y, free ? 0 : -grip.z), rightHandRotation = Quaternion.Euler(grip) }; }
    static SeatPose SledSeat(int place) => place == 0 ? Astride(0, new Vector3(0, .42f, -.05f), new Vector3(.075f, -.61f, .83f), -55, new Vector3(.25f, -.12f, .50f), new Vector3(.10f, -.18f, .345f), new Vector3(0, -15, 0))
        : place == 1 ? Astride(1, new Vector3(0, .42f, .05f), new Vector3(.232f, -.80f, -.06f), 0, new Vector3(.30f, -.20f, -.10f), new Vector3(.22f, -.30f, -.44f), new Vector3(25, 0, 0))
        : Astride(2, new Vector3(0, .42f, .10f), new Vector3(.2035f, -.7835f, -1.06f), 0, new Vector3(.21f, -.38f, -.80f), new Vector3(.09f, .135f, -.985f), Vector3.zero);
    // what each does in the air (RideGraph.Acting). 1: up off the sled, holding on, the legs fly out behind. 2: hands up; the one at the back keeps one on the bow
    static SeatPose SledAct(int place, int act) { var up = act == 1 ? RideGraph.Places[place].up : Vector3.zero; SeatPose At(SeatPose q) { q.leftFootPosition -= up; q.rightFootPosition -= up; q.leftKneeHint -= up; q.rightKneeHint -= up; q.leftHandPosition -= up; q.rightHandPosition -= up; return q; }
        return At(place == 0 ? act == 1 ? Astride(0, new Vector3(0, .40f, .16f), new Vector3(.42f, -.34f, -.72f), 70, new Vector3(.36f, -.36f, -.28f), new Vector3(.10f, -.18f, .345f), new Vector3(0, -15, 0)) : Astride(0, new Vector3(0, .42f, -.05f), new Vector3(.075f, -.61f, .83f), -55, new Vector3(.25f, -.12f, .50f), new Vector3(.30f, .56f, .12f), new Vector3(-80, 0, 0))
            : place == 1 ? act == 1 ? Astride(1, new Vector3(0, .42f, -.02f), new Vector3(.52f, -.12f, .06f), -40, new Vector3(.34f, .02f, -.20f), new Vector3(.62f, .16f, -.50f), new Vector3(0, 90, 0)) : Astride(1, new Vector3(0, .42f, .05f), new Vector3(.232f, -.80f, -.06f), 0, new Vector3(.30f, -.20f, -.10f), new Vector3(.32f, .74f, -.50f), new Vector3(-80, 0, 0))
            : act == 1 ? Astride(2, new Vector3(0, .38f, .20f), new Vector3(.12f, -.10f, -2.02f), 80, new Vector3(.14f, -.02f, -1.55f), new Vector3(.09f, .135f, -.985f), Vector3.zero) : Astride(2, new Vector3(0, .42f, .06f), new Vector3(.2035f, -.7835f, -1.06f), 0, new Vector3(.21f, -.38f, -.80f), new Vector3(.34f, 1.02f, -1.08f), new Vector3(-80, 0, 0), true)); }
    static BSSeat Acts(Transform p, int place) { var sit = SledSeat(place); var s = Chair(p, RideGraph.Places[place].act, sit); SledPoses(s, place); s.gameObject.SetActive(false); return s; }
    static void SledPoses(BSSeat s, int place) { var sit = SledSeat(place); Frames(s, new[] { sit, SledAct(place, 1), sit, SledAct(place, 2), sit }.Concat(new[] { "9", "10" }.SelectMany(m => RideGraph.UberMoves["sled"][m][place].Select(f => Posed(f, Vector3.zero)))).ToArray(), 1); /* from 5 on the specials */ }
    // The poses of the specials (tools/uber_moves.py), 25 a move, eight moves, and all of them once more turned half round with the board: for whoever lands and leaves it backwards. Nobody sits here
    static SeatPose Posed(JToken f, Vector3 pelvis) { var v = f.Select(q => (float)q).ToArray(); Vector3 P3(int i) => new Vector3(v[i], v[i + 1], v[i + 2]); Quaternion Q(int i) => new Quaternion(v[i], v[i + 1], v[i + 2], v[i + 3]).normalized;
        return new SeatPose { pelvisPosition = pelvis, pelvisRotation = Q(0), chestHint = P3(4), leftFootPosition = P3(7), leftFootRotation = Q(10), rightFootPosition = P3(14), rightFootRotation = Q(17), leftKneeHint = P3(21), rightKneeHint = P3(24), leftHandPosition = P3(27), leftHandRotation = Q(30), rightHandPosition = P3(34), rightHandRotation = Q(37) }; }
    static SeatPose Turned(SeatPose at, Quaternion q) { var o = at; o.pelvisRotation = q * at.pelvisRotation; o.leftFootPosition = q * at.leftFootPosition; o.rightFootPosition = q * at.rightFootPosition; o.leftFootRotation = q * at.leftFootRotation; o.rightFootRotation = q * at.rightFootRotation; o.leftKneeHint = q * at.leftKneeHint; o.rightKneeHint = q * at.rightKneeHint;
        o.leftHandPosition = q * at.leftHandPosition; o.rightHandPosition = q * at.rightHandPosition; o.leftHandRotation = q * at.leftHandRotation; o.rightHandRotation = q * at.rightHandRotation; return o; }
    static BSSeat Ubers(Transform p, string n, string gear, SeatPose sit) {
        var s = Chair(p, n, sit); var all = Enumerable.Range(1, 8).SelectMany(m => RideGraph.UberMoves[gear][m.ToString()].Select(f => Posed(f, sit.pelvisPosition))).ToArray(); if (all.Length != 8 * RideGraph.UberSteps) throw new Exception(n + ": " + all.Length + " poses");
        Frames(s, all.Concat(all.Select(q => Turned(q, Quaternion.Euler(0, 180, 0)))).ToArray(), RideGraph.UberSteps - 1); s.gameObject.SetActive(false); return s;
    }
    // what every board needs for them, switched off until one runs; and the shapes and lengths, looked up by number
    static MeshFilter Prop(Transform b) { var t = G(b, "Prop", new Vector3(0, -.85f, 0)); var f = t.gameObject.AddComponent<MeshFilter>(); f.sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(R + "Uber/Prop1.asset"); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = uber; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; Probed(r); r.reflectionProbeUsage = ReflectionProbeUsage.Off; t.gameObject.SetActive(false); return f; }
    static void Ubers(VariableDeclarations looks) { uber = Mat("Uber", "Uber"); var props = Props(); for (int n = 0; n < props.Length; n++) looks.Set("u" + (n + 1), props[n]); RideGraph.Numbers(looks); }
    static void Dots(Material q, bool ski) { q.SetVector("_Dots", ski ? new Vector4(.034f, .036f, .009f, 0) : new Vector4(.098f, .046f, .0135f, 0)); EditorUtility.SetDirty(q); }
    // Only the specials, put into the scene as it stands: poses, props and graphs. All else, the other seats too, stays untouched
    public static string Specials() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); foreach (var n in new[] { "Gear", "Uber", "Boost" }) AssetDatabase.ImportAsset("Assets/Alpspace/Shaders/Alp" + n + ".shader", ImportAssetOptions.ForceSynchronousImport | ImportAssetOptions.ForceUpdate); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; Material Old(string n) => AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/" + n + ".mat") ?? throw new FileNotFoundException(n);
        foreach (var n in new[] { "Gear", "Gear2", "Gear3", "Sled" }) { var m = Old(n); m.SetFloat("_Stunt", 1); EditorUtility.SetDirty(m); } Dots(Old("Boost board"), false); Dots(Old("Boost skis"), true);
        var shelf = root.Find("Looks"); Ubers(shelf.GetComponent<Variables>().declarations); foreach (var n in new[] { "UbB", "UbS" }) if (shelf.Find(n)) UnityEngine.Object.DestroyImmediate(shelf.Find(n).gameObject); var me = root.Find("AL_Ride").GetComponent<Variables>().declarations; RideGraph.Numbers(me);
        me.Set("UbB", Ubers(shelf, "UbB", "board", Board)); me.Set("UbS", Ubers(shelf, "UbS", "skis", Skis)); for (int q = 0; q < 3; q++) SledPoses(shelf.Find(RideGraph.Places[q].act).GetComponent<BSSeat>(), q);
        for (int i = 0; i < Slots; i++) { var t = root.Find("AL_Ride" + i); var v = t.GetComponent<Variables>().declarations; var b = (Transform)v.Get("RigB"); if (b.Find("Prop")) UnityEngine.Object.DestroyImmediate(b.Find("Prop").gameObject); v.Set("Prop", Prop(b)); foreach (var k in Marks) v.Set(k, 0f); AlpBuild.Detail(t.gameObject, Vector3.zero, 200, t.GetComponentsInChildren<MeshRenderer>(true), null); EditorUtility.SetDirty(t.GetComponent<Variables>()); }
        foreach (var t in new[] { shelf, root.Find("AL_Ride") }) EditorUtility.SetDirty(t.GetComponent<Variables>()); var said = Graphs(); AssetDatabase.SaveAssets(); if (Old("Gear").GetFloat("_Stunt") < .5f) throw new Exception("the skins did not take the switch"); EditorSceneManager.MarkSceneDirty(s); return said + ", specials on " + Slots + " boards, nodes " + string.Join(" + ", new[] { "Ride", "Board" }.Select(n => AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(R + "Graphs/" + n + ".asset").graph.units.Count));
    }
    static readonly string[] Marks = { "Stunt", "StuntT", "StuntW", "Aboard" };
    // Their props, one mesh a move, out of tools/uber_props.py. Without its file the meshes stay as they are
    static Mesh[] Props() {
        const string dir = R + "Uber/", from = "output/uber_props.bin"; Directory.CreateDirectory(dir); if (File.Exists(from)) using (var f = new BinaryReader(File.OpenRead(from))) for (int k = f.ReadInt32(); k > 0; k--) {
            int move = f.ReadInt32(), n = f.ReadInt32(), t = f.ReadInt32(); var v = new Vector3[n]; var nn = new Vector3[n]; var c = new Color32[n]; var uv = new[] { new Vector2[n], new Vector2[n], new Vector2[n] }; float F() => f.ReadSingle();
            for (int i = 0; i < n; i++) { v[i] = new Vector3(F(), F(), F()); nn[i] = new Vector3(F(), F(), F()); c[i] = new Color(F(), F(), F(), F()); foreach (var q in uv) q[i] = new Vector2(F(), F()); }
            var tri = new int[t * 3]; for (int i = 0; i < tri.Length; i++) tri[i] = f.ReadInt32(); var path = dir + "Prop" + move + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!m) { m = new Mesh(); AssetDatabase.CreateAsset(m, path); } m.Clear(); m.name = "Prop" + move;
            m.vertices = v; m.normals = nn; m.colors32 = c; m.uv = uv[0]; m.uv2 = uv[1]; m.uv3 = uv[2]; m.triangles = tri; MeshUtility.Optimize(m); m.bounds = new Bounds(new Vector3(0, .2f, 0), new Vector3(1, 1, 2)); /* the scale it is drawn with makes this eight metres and more: the shader throws it about */ EditorUtility.SetDirty(m); }
        return Enumerable.Range(1, RideGraph.Ubers.Length).Select(i => AssetDatabase.LoadAssetAtPath<Mesh>(dir + "Prop" + i + ".asset") ?? throw new FileNotFoundException(dir + "Prop" + i)).ToArray();
    }
    // the glowing frame round what is chosen: it lies still on its key
    static void Lit() { lit = Mat("Lit", "Gear", ("_MainTex", R + "Gear.png")); lit.SetFloat("_Spin", 0); lit.SetFloat("_Flutter", 0); lit.SetFloat("_Glow", 1.0f); EditorUtility.SetDirty(lit); }
    // the sled: tools/sled_build.py
    static void Sledge() {
        AlpBuild.Model(R + "Sled.fbx", false); AlpBuild.Tex(R + "Sled.png", 1024, true, false, TextureWrapMode.Clamp, 6); foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Sled.fbx").OfType<Mesh>()) mesh[m.name] = m;
        sledge = Mat("Sled", "Gear", ("_MainTex", R + "Sled.png")); sledge.SetFloat("_Flutter", 0); sledge.SetFloat("_Probe", 1); sledge.SetFloat("_Stunt", 1); EditorUtility.SetDirty(sledge);
    }
    static BSSeat Chair(Transform p, string n, SeatPose pose) {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath("fb1c6d01b9804fa9a77c30532a802802")); var g = (GameObject)PrefabUtility.InstantiatePrefab(prefab, p); PrefabUtility.UnpackPrefabInstance(g, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        g.name = n; g.transform.localPosition = Vector3.zero; g.transform.localRotation = Quaternion.identity; foreach (var c in g.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(c);
        foreach (var r in g.GetComponentsInChildren<Renderer>(true)) UnityEngine.Object.DestroyImmediate(r.gameObject == g ? (UnityEngine.Object)r : r.gameObject);
        var s = g.GetComponent<BSSeat>(); Id(g.transform); Set(s, ("unseatOnMove", false), ("unseatOnJump", false), ("useExitPosition", false), ("viewMode", (int)SeatViewMode.UprightFollowYaw), ("personalPoseMode", 2), ("viewSmoothing", 0f), ("autoPlaceFeet", false)); s.Pose = pose; EditorUtility.SetDirty(s); return s;
    }
    // A seat whose pose can change while somebody sits on it: the app asks a seat that plays an animation for its pose in every picture, and one whose animation has no length
    // answers with the pose it has right now. The ride's graph sets that (RideGraph, Legs)
    static void Live(BSSeat s) { Frames(s, new[] { s.Pose, s.Pose }, 15); const System.Reflection.BindingFlags F = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic;
        typeof(BSSeat).GetField("poseAnimationKeys", F).SetValue(s, new[] { s.Pose, s.Pose }); typeof(BSSeat).GetField("poseAnimationKeyDuration", F).SetValue(s, 0f); EditorUtility.SetDirty(s); if (!s.HasPoseAnimation || s.PoseAnimationLength != 0) throw new Exception("the seat's pose can't change"); }
    static void Frames(BSSeat s, SeatPose[] all, float rate) { typeof(BSSeat).GetMethod("SetPoseAnimation", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).Invoke(s, new object[] { all, rate, "", "" }); EditorUtility.SetDirty(s); }
    // ... and the pose for every way the board can point: hips, knees, feet and hands go round with it, ten seconds of it are the whole circle. Nobody sits here
    static BSSeat Twist(Transform p, string n, SeatPose at) {
        var s = Chair(p, n, at); Frames(s, Enumerable.Range(0, 37).Select(i => { var q = Quaternion.Euler(0, i * 10, 0); var o = at; o.pelvisRotation = q * at.pelvisRotation;
            o.leftFootPosition = q * at.leftFootPosition; o.rightFootPosition = q * at.rightFootPosition; o.leftFootRotation = q * at.leftFootRotation; o.rightFootRotation = q * at.rightFootRotation; o.leftKneeHint = q * at.leftKneeHint; o.rightKneeHint = q * at.rightKneeHint;
            o.leftHandPosition = q * at.leftHandPosition; o.rightHandPosition = q * at.rightHandPosition; o.leftHandRotation = q * at.leftHandRotation; o.rightHandRotation = q * at.rightHandRotation; return o; }).ToArray(), 3.6f);
        s.gameObject.SetActive(false); return s;
    }
    static AnimationClip Pace(string n, float seconds, float side, Slope s = null) {
        s = s ?? AlpSlope.All[0]; bool first = s.Id == "village"; var hub = Hub + s.At; var bend = Bend.Of(s.Dir); var run = new AnimationCurve(); float goal = (float)JObject.Parse(File.ReadAllText(s.Dir + "course.json"))["finish"];
        var rows = File.ReadAllLines(first ? "output/ride_mid.csv" : "output/ride_" + s.Id + ".csv").Where(l => l != "").Select(l => l.Split(',').Select(q => float.Parse(q, CultureInfo.InvariantCulture)).ToArray()).ToArray(); float end = (rows.FirstOrDefault(r => r[3] >= goal) ?? rows.Last())[0], k = seconds / end;
        var c = new AnimationClip { legacy = true, frameRate = 30, name = n, wrapMode = WrapMode.ClampForever }; var pos = new[] { new AnimationCurve(), new AnimationCurve(), new AnimationCurve() }; var rot = new[] { new AnimationCurve(), new AnimationCurve(), new AnimationCurve(), new AnimationCurve() }; var was = Quaternion.identity;
        foreach (var r in rows) { var f = new Vector3(r[6], r[7], r[8]); var up = new Vector3(r[9], r[10], r[11]); var p = new Vector3(r[1], r[2], r[3]) + Vector3.Cross(Vector3.up, f).normalized * side; float t = r[0] * k; run.AddKey(t, p.z); var turn = Quaternion.Euler(0, Way(bend, p), 0); p = On(bend, p); f = turn * f; up = turn * up;
            if (r[5] < .5f && Physics.Raycast(hub + p + Vector3.up * 3, Vector3.down, out var h, 9, RideGraph.Ground, QueryTriggerInteraction.Ignore)) p.y = h.point.y - hub.y; else p -= up * .9f;
            var q = Quaternion.LookRotation(Vector3.ProjectOnPlane(f, up), up) * Quaternion.Euler(0, 0, r[12]); if (Quaternion.Dot(q, was) < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w); was = q;
            for (int i = 0; i < 3; i++) pos[i].AddKey(t, p[i] + s.At[i]); for (int i = 0; i < 4; i++) rot[i].AddKey(t, q[i]); }
        if (n.EndsWith("Gold")) File.WriteAllText(R + (first ? "pace.json" : "pace_" + s.Id + ".json"), "{\"seconds\":" + seconds.ToString(CultureInfo.InvariantCulture) + ",\"z\":[" + string.Join(",", Enumerable.Range(0, (int)seconds + 2).Select(q => run.Evaluate(q).ToString("0", CultureInfo.InvariantCulture))) + "]}\n");
        for (int i = 0; i < 3; i++) c.SetCurve("", typeof(Transform), "localPosition." + "xyz"[i], pos[i]); for (int i = 0; i < 4; i++) c.SetCurve("", typeof(Transform), "localRotation." + "xyzw"[i], rot[i]); c.EnsureQuaternionContinuity();
        var path = R + n + ".anim"; var old = AssetDatabase.LoadAssetAtPath<AnimationClip>(path); if (old) { EditorUtility.CopySerialized(c, old); EditorUtility.SetDirty(old); return old; } AssetDatabase.CreateAsset(c, path); return c;
    }

    // the flags of the gates hang together under one object, so the page hides them when nobody races; the finish keeps its own
    static void GateFlags(Transform gates) { var f = gates.Find("AL_Flags"); if (!f) f = G(gates, "AL_Flags", Vector3.zero); Id(f); f.gameObject.SetActive(true); foreach (var t in gates.Cast<Transform>().Where(t => t.name.StartsWith("Flag")).ToArray()) t.SetParent(f, false); }
    // riding changes only: rewrites the eight graphs and leaves the scene as it is
    public static readonly float[] MedalSeconds = { 235f, 275f, 335f }, EmberSeconds = { 185f, 220f, 270f }; // RACE_MEDALS in page/src/tricks.ts, best first
    // as many bells as the mountain with the most has: they wait under the first one, and the page carries them to wherever one rides
    static int Spare(Transform root) { int most = Races.Max(q => JObject.Parse(File.ReadAllText(q.Dir + "course.json"))["bells"].Count()), n = 0; var first = root.Find("AL_Bell0"); while (root.Find("AL_Bell" + n)) n++; int had = n; for (; n < most; n++) { var t = Show(root, "AL_Bell" + n, "Bell", bell, first.localPosition); t.localScale = first.localScale; Id(t); AlpBuild.Detail(t.gameObject, Vector3.zero, 280, t.GetComponentsInChildren<MeshRenderer>(true), null); } return n - had; }
    // One mountain has a new shape: only its own gates, finish, bells, pace riders and grooves change, everything else in the scene stays. RideBuild.One ["village"]
    public static string One(string id) {
        AlpSlope.Use(id); var q = AlpSlope.Now; var s = AlpStage.Both(); var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; Physics.SyncTransforms(); var co = JObject.Parse(File.ReadAllText(q.Dir + "course.json")); var bend = Bend.Of(q.Dir); T Get<T>(string n) where T : UnityEngine.Object => AssetDatabase.LoadAssetAtPath<T>(R + n) ?? throw new FileNotFoundException(n);
        mesh = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); gear = Get<Material>("Materials/Gear.mat"); bell = Get<Material>("Materials/Bell.mat"); ghost = Get<Material>("Materials/Next gate.mat");
        // whose flag is it: the letter in its name says so (a place can't: a long mountain bends into its neighbour's strip)
        var mine = new System.Text.RegularExpressions.Regex("^(Flag|Finish)" + Letter(q) + "[-0-9]");
        var gates = root.Find("Gates"); int gone = 0; foreach (var t in gates.GetComponentsInChildren<Transform>(true).Where(t => mine.IsMatch(t.name)).ToArray()) { UnityEngine.Object.DestroyImmediate(t.gameObject); gone++; }
        void Flag(string n, string m, Vector3 a, float yaw) { a.y = SnowNear(a); var t = Show(gates, n, m, gear, a, yaw); AlpBuild.Detail(t.gameObject, Vector3.zero, 280, new Renderer[] { t.GetComponent<MeshRenderer>() }, null); }
        int gi = 0; foreach (var g in co["gates"]) { var o = P(g["position"]); var p = On(bend, o) + q.At; float half = (float)g["half"], yaw = (float)g["yaw"] + Way(bend, o); var right = Quaternion.Euler(0, yaw, 0) * Vector3.right; foreach (var k in new[] { -1, 1 }) Flag("Flag" + Letter(q) + gi + (k < 0 ? "L" : "R"), gi % 2 == 0 ? "Flag_Red" : "Flag_Blue", p + right * half * k, yaw + (k < 0 ? 0 : 180)); gi++; }
        { var o = co["line"].Select(P).First(p => p.z >= (float)co["finish"]); foreach (var k in new[] { -9, -6, 6, 9 }) Flag("Finish" + Letter(q) + k, "Flag_Check", On(bend, o + Vector3.right * k) + q.At, k < 0 ? 0 : 180); }
        int bells = 0; if (id == "village") { // the ring and the bells stand on the first mountain, the page carries them to the others
            var g = co["gates"][0]; var next = root.Find("AL_Next"); next.localPosition = On(bend, P(g["position"])) + q.At; next.localEulerAngles = new Vector3(0, (float)g["yaw"] + Way(bend, P(g["position"])), 0);
            foreach (var t in root.Cast<Transform>().Where(t => t.name.StartsWith("AL_Bell")).ToArray()) UnityEngine.Object.DestroyImmediate(t.gameObject);
            foreach (var b in co["bells"]) { var t = Show(root, "AL_Bell" + bells++, "Bell", bell, On(bend, P(b)) + q.At); t.localScale = Vector3.one * 2.2f; Id(t); AlpBuild.Detail(t.gameObject, Vector3.zero, 280, t.GetComponentsInChildren<MeshRenderer>(true), null); }
        }
        { var pn = "Pace" + Letter(q); var secs = Medals[id]; var riders = root.Find(pn); int k = 0; foreach (var (n, side) in new[] { ("Gold", 0f), ("Silver", -2.6f), ("Bronze", 2.6f) }) { var t = riders.Find(pn + n); t.localPosition = new Vector3(side + q.At.x, Snow(side + q.At.x, 24 + q.At.z), 24 + q.At.z); Pace(pn + n, secs[k++], side, q); } } // the clips keep their files, so the riders keep their links
        { var a = Tilt(q); foreach (var n in new[] { "Track", "Track skis" }) { var m = Get<Material>("Materials/" + n + ".mat"); m.SetVector("_Area" + Letter(q), a); EditorUtility.SetDirty(m); } }
        // do the boards and the gondola still stand where the page puts them
        var homes = JObject.Parse(File.ReadAllText(R + "homes.json"))[id == "village" ? id : q.Key]; float off = homes.Max(h => Mathf.Abs(Snow((float)h[0] + q.At.x, (float)h[2] + q.At.z, 2900 + q.At.y) - q.At.y + RideGraph.Hip + .04f - (float)h[1]));
        int spare = Spare(root); First(root); GateFlags(gates); AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return $"{id}: {gone} old flags out, {gi} gates, {bells} bells, {spare} spare bells, boards off by {off:0.00} m at most, all flags {gates.GetComponentsInChildren<MeshRenderer>(true).Length}, saved {EditorSceneManager.SaveScene(s, ScenePath)}";
    }
    // new medal times only: rewrites the three riders' clips, with the workshop open
    public static string Paces() { AlpStage.Shop(); Physics.SyncTransforms(); Pace("PaceGold", MedalSeconds[0], 0f); Pace("PaceSilver", MedalSeconds[1], -2.6f); Pace("PaceBronze", MedalSeconds[2], 2.6f); AssetDatabase.SaveAssets(); return File.ReadAllText(R + "pace.json").Substring(0, 60); }
    // seats keep no easing of their own (RideGraph eases the board instead): sets it on the boards of the open scene
    public static string Seats() { var all = UnityEngine.Object.FindObjectsByType<BSSeat>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(x => x.name.StartsWith("AL_Seat")).ToArray(); foreach (var x in all) Set(x, ("viewSmoothing", 0f)); UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty(); return all.Length + " seats, " + all.Count(x => x.ViewSmoothing == 0f) + " without easing"; }
    // the ride graphs find each other as the first children of Game (RideGraph.Others)
    static void First(Transform game) { for (int i = 0; game.Find("AL_Ride" + i) is Transform t && t; i++) t.SetSiblingIndex(i); }
    public static string BoardsFirst() { var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; var game = s.GetRootGameObjects().First(o => o.name == "Game").transform; First(game); EditorSceneManager.MarkSceneDirty(s); return string.Join(" ", Enumerable.Range(0, Slots + 1).Select(i => game.GetChild(i).name)) + ", saved " + EditorSceneManager.SaveScene(s); }
    public static string Graphs() { RideGraph.Save(R + "Graphs/Ride.asset"); RideGraph.Save(R + "Graphs/Board.asset", true); AssetDatabase.SaveAssets(); return "graphs written"; }
    static void Twin(GameObject go, string id) { // sends the board's turn to the others; see RideGraph
        var v = go.GetComponent<Variables>().declarations; var t = go.transform.Find("Twin") ?? go.transform.Find("AL_Twin" + id); if (!t) t = G(go.transform, "Twin", Vector3.zero); t.name = "AL_Twin" + id; t.gameObject.layer = RideGraph.RideLayer; Id(t);
        var y = t.GetComponent<BSSyncedObject>(); if (!y) y = t.gameObject.AddComponent<BSSyncedObject>(); Set(y, ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", false), ("takeOwnershipOnProximity", false), ("takeFromHand", false), ("kinematicIfNotOwned", false)); v.Set("Twin", t); v.Set("TwinSync", y); EditorUtility.SetDirty(go.GetComponent<Variables>());
    }
    // adds the twins to a scene built before they existed, and leaves everything else alone
    public static string Twins() {
        int n = 0; var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; foreach (var m in s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<ScriptMachine>(true)).Where(m => m.name.StartsWith("AL_Ride"))) { Twin(m.gameObject, m.name.Substring(7)); n++; }
        EditorSceneManager.MarkSceneDirty(s); return n + " twins, saved " + EditorSceneManager.SaveScene(s);
    }
    // Where a board waits on a mountain (x, z): thirteen in a row, the lowest numbers in the middle, two metres apart (closer on Moon Drop, whose start is narrow), and row
    // behind row up the hill. Each row rolls forward by as much as the first (game.ts, atz). On First Thaw the first row stands beyond the gate and the sleds, the others before it
    const int Row = 13; static Vector2 Stand(string key, int i) { int c = i % Row, r = i / Row; float x = (c + 1) / 2 * (c % 2 == 0 ? 1 : -1) * (key == "moon" ? 1.4f : 2f); return new Vector2(x, key == "thaw" ? 19.6f + r * 2.6f : RideGraph.Park - r * 2.6f); }
    static Vector2 Parked(int i) => new Vector2((i % Row - 6) * 2, RideGraph.Park + i / Row); // at the hut, unseen, while nobody rides it
    static string Place(Vector2 p, Vector3 off) => string.Format(CultureInfo.InvariantCulture, "[{0:0.###},{1:0.###},{2:0.###}]", p.x, Snow(p.x + off.x, p.y + off.z, 2900 + off.y) - off.y + RideGraph.Hip + .04f, p.y);
    // the same, but every mountain keeps its flags, pace riders and grooves as they stand in the scene: for changes to the boards and the hut while longer mountains are still being made (RideBuild.One brings those in)
    static bool keep; public static string AllKept() { keep = true; try { return All(false); } finally { keep = false; } }
    public static string All(bool import) {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); if (import) Import(); else Clips(false); AlpSlope.Use("village"); var s = AlpStage.All(); AlpBuild.Air(); 
        mesh = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); course = JObject.Parse(File.ReadAllText("Assets/Alpspace/Village/course.json")); hubj = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json"));
        gear = Mat("Gear", "Gear", ("_MainTex", R + "Gear.png")); sign = Mat("Signs", "Gear", ("_MainTex", R + "Signs.png")); skins = new[] { gear, Mat("Gear2", "Gear", ("_MainTex", R + "Gear2.png")), Mat("Gear3", "Gear", ("_MainTex", R + "Gear3.png")) }; skins[2].SetFloat("_Foil", .55f); foreach (var k in skins) { k.SetFloat("_Probe", 1); k.SetFloat("_Stunt", 1); EditorUtility.SetDirty(k); } bell = Mat("Bell", "Gear", ("_MainTex", R + "Gear.png")); bell.SetFloat("_Spin", 1.3f); plank = Mat("Plate", "Gear", ("_MainTex", R + "Gear.png")); plank.SetFloat("_Flutter", 0); /* a sign, not a banner: fluttering, it waved through its own words */ fx = Mat("Snow puff", "Fx"); fx.SetFloat("_Break", 1); fx.SetTexture("_Noise", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Alpspace/Village/Clouds.png")); clump = Mat("Snow clumps", "Fx"); clump.SetFloat("_Break", 1); clump.SetFloat("_Hard", 1); clump.SetTexture("_Noise", fx.GetTexture("_Noise")); streaks = Mat("Speed streaks", "Fx"); AlpBuild.Tex(Crumbs, 512, false, false, TextureWrapMode.Repeat, 6); var worn = AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/Track.mat"); var areas = AlpSlope.All.ToDictionary(q => q, q => keep ? worn.GetVector("_Area" + Letter(q)) : Tilt(q)); track = Grooves("Track", 0, areas); twin = Grooves("Track skis", 1, areas); AlpBuild.Tex("Assets/Alpspace/Shaders/SprayWater.png", 1024, false, false, TextureWrapMode.Repeat, 6); spray = Mat("Spray", "Spray", ("_Water", "Assets/Alpspace/Shaders/SprayWater.png")); laneM = Mat("Boost lane", "Boost"); laneM.SetFloat("_Blocks", 10); laneM.SetFloat("_Lane", 1); laneM.SetVector("_Bar", new Vector4(-.90f, .50f, .29f, 0)); laneM.SetVector("_Bolt", new Vector4(.79f, .125f, 1.5f, 0)); EditorUtility.SetDirty(laneM); meter = Mat("Boost board", "Boost"); meterS = Mat("Boost skis", "Boost"); foreach (var q in new[] { meter, meterS }) { bool ski = q == meterS; q.SetFloat("_Blocks", 5); q.SetFloat("_Lane", 0); q.SetVector("_Bar", ski ? new Vector4(.02f, .46f, .030f, 0) : new Vector4(-.10f, .46f, .036f, .094f)); Dots(q, ski); q.SetVector("_Bolt", ski ? new Vector4(.62f, .055f, 1.3f, 0) : new Vector4(.60f, .085f, 1.1f, 0)); EditorUtility.SetDirty(q); } wing = Mat("Wing", "Wing", ("_Noise", "Assets/Alpspace/Village/Clouds.png")); bow = Mat("Bow", "Bow", ("_Noise", "Assets/Alpspace/Village/Clouds.png")); blaze = Mat("Blaze", "Blaze", ("_Noise", "Assets/Alpspace/Village/Clouds.png")); Lit(); Sledge(); ghost = Mat("Next gate", "Ghost"); ghost.SetColor("_Tint", new Color(.2f, 1.1f, 1.6f)); veil = Mat("Veil", "Veil");
        var stay = new List<Transform>(); foreach (var g in s.GetRootGameObjects().Where(g => g.name == "Game")) { if (keep) stay.AddRange(g.transform.Cast<Transform>().Where(t => t.name == "Gates" || Races.Any(q => t.name == "Pace" + Letter(q)))); foreach (var t in stay) t.SetParent(null, false); UnityEngine.Object.DestroyImmediate(g); }
        if (keep && stay.Count != Races.Count() + 1) throw new Exception("the scene holds " + stay.Count + " of the mountains' things, not " + (Races.Count() + 1)); var root = new GameObject("Game").transform; root.position = Hub; foreach (var t in stay) t.SetParent(root, false); Physics.SyncTransforms();
        var links = new Dictionary<string, object>();

        // one set of effects and one HUD, moved along by whichever ride this player is on
        var f = G(root, "AL_Fx", new Vector3(0, -90, 0)); links["Fx"] = f; // one big puff for a crash. What the board throws up is the Wing on every ride
        links["Burst"] = Puff(f, "Burst", new Vector3(0, -.80f, .2f), 1.0f, 5.5f, 1.3f, 40, 78, false, .12f, .75f, 3f, .6f); ((ParticleSystem)links["Burst"]).transform.localEulerAngles = new Vector3(-90, 0, 0);
        links["Rush"] = Puff(f, "Rush", new Vector3(0, .5f, 16), .55f, 0, .035f, 24, 0, true, mat: streaks);
        foreach (var n in new[] { "Wind", "Carve", "Grind" }) links[n] = Loop(f, n);
        // the ride's other layers and its hits: RideGraph, Layers and Hit. Clips by name, tools/ride_sounds.py makes the stand-ins
        links["Powder"] = Loop(f, "Powder"); links["IceS"] = Loop(f, "Ice"); links["WindHigh"] = Loop(f, "WindHigh"); links["ClipSteel"] = Clip("GrindLoop"); links["ClipWood"] = Clip("WoodLoop"); links["ClipRock"] = Clip("RockLoop");
        foreach (var n in new[] { "Hits", "Pushes" }) { var a = G(f, n, Vector3.zero).gameObject.AddComponent<AudioSource>(); a.playOnAwake = false; a.spatialBlend = 0; a.volume = 1; a.priority = 40; links[n] = a; }
        Chime(f, links); foreach (var (take, many) in RideGraph.Takes) for (int k = 0; k < many; k++) links[take + k] = Take(take, k);
        var hud = G(root, "AL_Hud", new Vector3(0, -90, 0)); Id(hud); links["Hud"] = hud; Color ink = Color.white, warm = new Color(1, .84f, .25f);
        // one line at the top, one message, the countdown. How much boost there is shines on the board itself
        Words(hud, "AL_HudTop", new Vector3(0, 1.30f, 3.6f), 3.0f, ink, new Vector2(4.4f, .4f)); Words(hud, "AL_HudTrick", new Vector3(0, 1.86f, 3.6f), 3.6f, warm, new Vector2(4.6f, .5f)); Words(hud, "AL_HudSub", new Vector3(0, 1.57f, 3.6f), 1.9f, ink, new Vector2(4.6f, .3f)); Words(hud, "AL_HudCount", new Vector3(0, .85f, 3.6f), 8.7f, ink, new Vector2(4, 1));
        foreach (var h in new[] { "L", "R" }) { var t = G(root, "AL_Hand" + h, new Vector3(0, -90, 0)); var a = Page<BSAttachedObject>(t); Set(a, ("avatarAttachmentPoint", (int)(h == "L" ? AvatarBoneName.LEFTARM_HAND : AvatarBoneName.RIGHTARM_HAND))); links["Hand" + h] = t; }
        { var t = G(root, "AL_HudNewsAt", new Vector3(0, -90, 0)); Set(Page<BSAttachedObject>(t), ("avatarAttachmentPoint", (int)AvatarBoneName.HEAD)); Words(t, "AL_HudNews", new Vector3(0, -.30f, 1.7f), .85f, ink, new Vector2(1.5f, .4f)); } // news for this player at the hut, where the ride's own signs do not follow

        // the rides, side by side behind the start line
        var waits = AlpSlope.All.Select(_ => new List<string>()).ToArray(); // where each board waits on each mountain: the page moves the homes
        var boards = RideGraph.Save(R + "Graphs/Board.asset", true);
        // the 25 looks, once for all: each board shows the one it is told (RideGraph.Board)
        var shelf = G(root, "Looks", Vector3.zero); var looks = shelf.gameObject; { var all = looks.AddComponent<Variables>().declarations; for (int n = 0; n < 24; n++) { var (shape, sheet) = Look(n); all.Set("m" + n, mesh[shape]); all.Set("s" + n, skins[sheet]); } all.Set("m24", mesh["SledRide"]); all.Set("s24", sledge); Ubers(all); StandIns(shelf); } // 24 is the sled for three, its rope in hand
        for (int i = 0; i < Slots; i++) {
            var id = "Ride" + i; var p = Parked(i); var at = new Vector3(p.x, Snow(p.x, p.y) + RideGraph.Hip + .04f, p.y);
            var home = G(root, "AL_Home" + i, at); Id(home); for (int q = 0; q < waits.Length; q++) waits[q].Add(Place(Stand(AlpSlope.All[q].Key, i), AlpSlope.All[q].At)); var go = RideGraph.Frame("AL_" + id); go.transform.SetParent(root, false); go.transform.localPosition = at; Id(go.transform); var v = go.GetComponent<Variables>().declarations; foreach (var k in new[] { "Soft", "Ice", "OnR", "Fire", "Skis", "Local", "Rear" }.Concat(Marks)) v.Set(k, 0f); v.Set("Own", (float)i); v.Set("Looks", looks);
            var sync = go.AddComponent<BSSyncedObject>(); Set(sync, ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", false), ("takeOwnershipOnProximity", false), ("takeFromHand", false), ("kinematicIfNotOwned", true)); v.Set("Sync", sync); Twin(go, i.ToString()); v.Set("Home", home);
            { // its groove and the powder behind it; the ride's graph lays them on the snow
                var tr = G(go.transform, "Track", new Vector3(0, -.875f, 0)); tr.localEulerAngles = new Vector3(-90, 0, 0); var ln = G(root, "Line" + i, at + new Vector3(0, -150, 0)); ln.localEulerAngles = new Vector3(90, 0, 0); var tl = ln.gameObject.AddComponent<TrailRenderer>(); tl.time = 30; tl.widthMultiplier = .004f; tl.minVertexDistance = 1.2f; tl.alignment = LineAlignment.TransformZ; tl.sharedMaterial = track; tl.emitting = true; tl.textureMode = LineTextureMode.Stretch; tl.shadowCastingMode = ShadowCastingMode.Off; tl.receiveShadows = false; tl.lightProbeUsage = LightProbeUsage.Off; tl.reflectionProbeUsage = ReflectionProbeUsage.Off; tl.generateLightingData = true;
                tl.colorGradient = new Gradient { colorKeys = new[] { new GradientColorKey(Color.white, 0) }, alphaKeys = new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, .6f), new GradientAlphaKey(0, 1) } };
                v.Set("Track", tr); v.Set("TrackR", tl); v.Set("Line", ln); v.Set("MatB", track); v.Set("MatS", twin); var wake = Puff(tr, "Wake", new Vector3(0, -.3f, -.15f), 1.6f, 1.4f, 1.5f, 24, 40, false, -.02f, .5f, 3.6f, .5f); wake.transform.localEulerAngles = new Vector3(0, 180, 0); v.Set("Wake", wake);
                foreach (var (n, m, look) in new[] { ("Wing", Wing(), wing), ("Bow", Bow(), bow) }) { var t = G(tr, n, Vector3.zero); t.localRotation = Quaternion.LookRotation(Vector3.up, Vector3.back); t.localScale = new Vector3(.01f, n == "Bow" ? 1 : .01f, 1.05f); t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = look; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; v.Set(n, t); }
                { // a friend's boost: the flames at the tail and their roar, which starts by itself when they are switched on
                    var t = G(go.transform, "Blaze", Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = Blaze(); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = blaze; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                    var a = t.gameObject.AddComponent<AudioSource>(); a.clip = Clip("BoostFar"); a.playOnAwake = true; a.loop = false; a.spatialBlend = 1; a.volume = .7f; a.dopplerLevel = 0; a.rolloffMode = AudioRolloffMode.Linear; a.minDistance = 3; a.maxDistance = 70; v.Set("Blaze", t); t.gameObject.SetActive(false);
                }
                foreach (bool one in new[] { false, true }) { var sp = G(one ? root : go.transform, one ? "Splash" + i : "Spray", Vector3.zero); sp.gameObject.AddComponent<MeshFilter>().sharedMesh = Spray(one); var r = sp.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = spray; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; v.Set(one ? "Splash" : "Spray", sp); if (!one) { var a = sp.gameObject.AddComponent<AudioSource>(); a.clip = Clip("GrindLoop"); a.loop = a.playOnAwake = true; a.spatialBlend = 1; a.volume = .4f; a.dopplerLevel = 0; a.rolloffMode = AudioRolloffMode.Linear; a.minDistance = 3; a.maxDistance = 35; a.priority = 200; v.Set("Scrape", a); } sp.gameObject.SetActive(false); } // sparks and water; the splash stays behind on the lake
            }
            var b = (Transform)v.Get("RigB"); { var (shape, sheet) = Look(0); var t = Show(b, "Look", shape, skins[sheet], new Vector3(0, -.85f, 0)); v.Set("Look", t.GetComponentInChildren<MeshFilter>()); v.Set("LookR", t.GetComponentInChildren<MeshRenderer>()); v.Set("Prop", Prop(b)); Glow(v); }
            { // the boost level, lit into the deck; only the one who rides it has it switched on
                var lamp = G(b, "Boost", new Vector3(0, -.85f, 0)); foreach (bool skis in new[] { false, true }) { var t = G(lamp, skis ? "Skis" : "Board", Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = Deck(skis); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = skis ? meterS : meter; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; t.gameObject.SetActive(!skis); }
                v.Set("HudBar", lamp); lamp.gameObject.SetActive(false);
                { var t = G((Transform)v.Get("Rig"), "Lane", new Vector3(0, -.86f, 0)); t.gameObject.AddComponent<MeshFilter>().sharedMesh = Lane(); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = laneM; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; v.Set("HudLane", t); t.gameObject.SetActive(false); } // on the rig, which follows the slope but never leans: a board on its edge would put the light into the snow
            }
            var sb = Chair(b, "AL_SeatB" + i, Board); var ss = Chair(b, "AL_SeatS" + i, Skis); Live(sb); Live(ss); v.Set("SeatB", sb); v.Set("SeatBT", sb.transform); v.Set("SeatS", ss); v.Set("SeatST", ss.transform); v.Set("Seat", sb); v.Set("SeatT", sb.transform);
            for (int q = 0; q < 3; q++) { var (seat, _, place, _) = RideGraph.Places[q]; var c = Chair(b, "AL_" + seat + i, SledSeat(q)); c.transform.localPosition = place; Live(c); v.Set(seat, c); v.Set(seat + "T", c.transform); } // the sled's three places
            foreach (var k in v.Where(q => q.value == null || (q.value is UnityEngine.Object o && !o)).Select(q => q.name).ToArray()) throw new Exception(id + " lacks " + k);
            go.AddComponent<ScriptMachine>().nest.SwitchToMacro(boards);
        }

        // The player's own ride, whichever board it is on
        { var t = G(root, "AL_Ride", new Vector3(0, -90, 0)); Id(t); links["Boards"] = root; links["Me"] = t; links["Looks"] = looks; links["TwistB"] = Twist(shelf, "TwistB", Board); links["TwistS"] = Twist(shelf, "TwistS", Skis); links["UbB"] = Ubers(shelf, "UbB", "board", Board); links["UbS"] = Ubers(shelf, "UbS", "skis", Skis); for (int q = 0; q < 3; q++) links[RideGraph.Places[q].act] = Acts(shelf, q); links["ActS"] = links["ActD"]; var v = t.gameObject.AddComponent<Variables>().declarations; foreach (var k in links) v.Set(k.Key, k.Value); RideGraph.Numbers(v); t.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.Save(R + "Graphs/Ride.asset")); }

        File.WriteAllText(R + "homes.json", "{" + string.Join(",", AlpSlope.All.Select((q, n) => "\"" + (n == 0 ? "village" : q.Key) + "\":[" + string.Join(",", waits[n]) + "]")) + ",\"park\":[" + string.Join(",", Enumerable.Range(0, Slots).Select(i => Place(Parked(i), Vector3.zero))) + "]}\n");

        // gates, the guide ring over the next one, the finish and the bells
        var gates = keep ? root.Find("Gates") : G(root, "Gates", Vector3.zero); int gi = 0;
        foreach (var (co, off, bend) in Races.Where(_ => !keep).Select(q => (JObject.Parse(File.ReadAllText(q.Dir + "course.json")), q.At, Bend.Of(q.Dir)))) {
        foreach (var g in co["gates"]) { var o = P(g["position"]); var p = On(bend, o) + off; float half = (float)g["half"], yaw = (float)g["yaw"] + Way(bend, o); var right = Quaternion.Euler(0, yaw, 0) * Vector3.right; foreach (var q in new[] { -1, 1 }) { var a = p + right * half * q; a.y = SnowNear(a); Show(gates, "Flag" + gi + (q < 0 ? "L" : "R"), gi % 2 == 0 ? "Flag_Red" : "Flag_Blue", gear, a, yaw + (q < 0 ? 0 : 180)); } gi++; }
        { var o = co["line"].Select(P).First(q => q.z >= (float)co["finish"]); foreach (var q in new[] { -9, -6, 6, 9 }) { var a = On(bend, o + Vector3.right * q) + off; a.y = SnowNear(a); Show(gates, "Finish" + q, "Flag_Check", gear, a, q < 0 ? 0 : 180); } } }
        GateFlags(gates); var wind = Bend.Of("Assets/Alpspace/Village/"); { var g = course["gates"][0]; var t = Show(root, "AL_Next", "Arch", ghost, On(wind, P(g["position"])) + AlpSlope.All[0].At, (float)g["yaw"] + Way(wind, P(g["position"]))); Id(t); }
        int bi = 0; foreach (var q in course["bells"]) { var t = Show(root, "AL_Bell" + bi++, "Bell", bell, On(wind, P(q)) + AlpSlope.All[0].At); t.localScale = Vector3.one * 2.2f; Id(t); }

        Spare(root);
        // pace riders
        foreach (var at in Races.Where(_ => !keep)) { var pn = "Pace" + Letter(at); var secs = Medals[at.Id];
        var pace = G(root, pn, Vector3.zero); var pv = pace.gameObject.AddComponent<Variables>().declarations; var look = new[] { ("Gold", secs[0], 0f, new Color(1.5f, .95f, .15f)), ("Silver", secs[1], -2.6f, new Color(.75f, 1.0f, 1.3f)), ("Bronze", secs[2], 2.6f, new Color(1.4f, .5f, .2f)) };
        for (int i = 0; i < 3; i++) { var (n, sec, side, col) = look[i]; var m = Mat("Pace " + n, "Ghost"); m.SetColor("_Tint", col); var t = Show(pace, pn + n, "Rider", m, new Vector3(side + at.At.x, Snow(side + at.At.x, 24 + at.At.z), 24 + at.At.z)); var a = t.gameObject.AddComponent<Animation>(); var c = Pace(pn + n, sec, side, at); a.AddClip(c, c.name); a.clip = c; a.playAutomatically = false; a.cullingType = AnimationCullingType.BasedOnRenderers; pv.Set("G" + i, a); t.gameObject.SetActive(false); }
        pace.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveGhosts(R + "Graphs/" + pn + ".asset", pn)); }

        Find(root); Hut(root); Practice(root, root); Dock(root); Station(root); Debug.Log("stations\n" + StationSpots()); // the gondolas: tools/DockBuild.cs
        { var t = G(root, "AL_Sounds", Vector3.zero); var a = Page<BSAudioSource>(t); a.clips = new[] { "Land", "Crash", "Jump", "Boost", "Trick1", "Trick2", "Trick3", "Special", "Unlock", "Medal", "Beep", "Go", "Gate", "Miss", "Click", "Cowbell", "Splash", "Trick1b", "Trick1c", "Trick2b", "Trick2c", "Trick3b", "Trick3c", "Specialb", "Toy", "BoostEnd", "UberYeti", "UberAlphorn", "UberEdelweiss", "UberStorm", "TrainHorn", "DragonRoar" /* in the order of SOUND in page/src/scene.ts */ }.Select(Clip).ToList(); Set(a, ("playOnAwake", false), ("spatialBlend", 0f), ("volume", .8f)); EditorUtility.SetDirty(a); }
        { var t = G(root, "AL_BoostFire", Vector3.zero); var u = t.gameObject.AddComponent<AudioSource>(); u.clip = Clip("BoostFireLoop"); u.loop = u.playOnAwake = true; u.volume = 0; u.spatialBlend = 0; u.priority = 60; var a = Page<BSAudioSource>(t); Set(a, ("playOnAwake", true), ("loop", true), ("spatialBlend", 0f), ("volume", 0f)); } // burns while the rider boosts: the page turns it up
        { var t = G(root, "AL_Music", Vector3.zero); var u = t.gameObject.AddComponent<AudioSource>(); u.clip = Clip("Music"); u.loop = true; u.playOnAwake = true; u.volume = .32f; u.spatialBlend = 0; var a = Page<BSAudioSource>(t); Set(a, ("playOnAwake", true), ("loop", true), ("spatialBlend", 0f), ("volume", .32f)); }
        { var t = G(root, "AL_Veil", new Vector3(0, -90, 0)); var c = G(t, "Shell", Vector3.zero); c.localScale = Vector3.one * 1.1f; c.gameObject.AddComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("New-Sphere.fbx"); var r = c.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = veil; r.shadowCastingMode = ShadowCastingMode.Off; Id(t); Id(c); }
        // small things nobody can make out from far away stop drawing there
        if (!keep) foreach (var r in gates.GetComponentsInChildren<MeshRenderer>(true)) AlpBuild.Detail(r.gameObject, Vector3.zero, 280, new Renderer[] { r }, null);
        foreach (Transform t in root) { if (t.name.StartsWith("AL_Bell")) AlpBuild.Detail(t.gameObject, Vector3.zero, 280, t.GetComponentsInChildren<MeshRenderer>(true), null); if (t.name.StartsWith("AL_Ride")) { var parts = t.GetComponentsInChildren<MeshRenderer>(true); if (parts.Length > 0) AlpBuild.Detail(t.gameObject, Vector3.zero, 200, parts, null); } }
        { var t = root.Find("Hut"); AlpBuild.Detail(t.gameObject, new Vector3(0, 1, -4), 70, t.GetComponentsInChildren<MeshRenderer>(true), null); }
        for (int i = 0; i < Slots; i++) root.Find("AL_Ride" + i).gameObject.SetActive(false); // nobody sends or draws a board without a rider (page/src/boards.ts)
        First(root); AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, ScenePath);
        return "ride built: " + root.GetComponentsInChildren<BSObjectId>(true).Length + " page objects, " + root.GetComponentsInChildren<MeshRenderer>(false).Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3) + " triangles shown";
    }
    // The table with the mountains outside: arrows, three keys for the mode, the big RIDE button. Boards, keys, the name plate and the mountains come with the hut's
    // bundle (HutBuild.Table, tools/hub_table.py, which writes table.json); here is only what is clicked, lit or written. The World graph turns one mountain into the other and gives the light its colour on each.
    static void Pick(Transform h) {
        var world = G(h.parent, "World", Vector3.zero); world.gameObject.AddComponent<Variables>(); var mt = hubj["mapTable"]; var at = P(mt["position"]); at.y = 0; var ink = new Color(1, .96f, .86f); var zone = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/zone.json"));
        var spot = G(h, "MapTable", at); spot.localRotation = Quaternion.Euler(0, (float)mt["yaw"], 0); var tab = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/table.json"));
        Transform Press(string n, Vector3 p, Quaternion turn, Vector3 size) { var t = G(spot, n, p, 5); t.localRotation = turn; Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = size; return t; }
        foreach (var (n, a) in new[] { ("AL_MapPrev", -.341f), ("AL_MapNext", .341f) }) Press(n, new Vector3(1.316f * Mathf.Sin(a), .766f, -1.316f * Mathf.Cos(a)), Quaternion.Euler(0, -a * Mathf.Rad2Deg, 0) * Quaternion.Euler(45, 0, 0), new Vector3(.26f, .27f, .16f));
        Quaternion Turn(JToken q) => Quaternion.Euler(0, (float)q["yaw"], 0) * Quaternion.Euler((float)q["pitch"], 0, 0); Transform Line(string n, string key, float size, string text = "") { var q = tab[key]; var t = Words(spot, n, P(q["at"]), size, ink, new Vector2((float)q["w"], (float)q["h"]), text); t.localRotation = Turn(q); var m = t.GetComponent<TMPro.TextMeshPro>(); m.enableAutoSizing = true; m.fontSizeMin = size * .5f; m.fontSizeMax = size; return t; }
        mesh["KeyLit"] = KeyLit(); var names = new[] { "RACE", "TRICKS", "JUST\nRIDE" };
        for (int k = 0; k < 3; k++) { var q = tab["mode" + k]; Press("AL_Mode" + k, P(q["at"]), Turn(q), new Vector3((float)q["w"] + .03f, (float)q["h"] + .04f, .1f)); Line("Mode" + k + "Name", "mode" + k, .62f, names[k]); var l = Show(spot, "AL_ModeLit" + k, "KeyLit", lit, P(q["at"])); l.localRotation = Turn(q); Id(l); }
        { var q = tab["ride"]; Press("AL_RideGo", P(q["at"]), Turn(q), new Vector3((float)q["w"] + .04f, (float)q["h"] + .04f, .12f)); Line("RideName", "ride", 1.5f, "RIDE"); }
        Line("AL_ModeInfo", "best", .45f); Line("AL_RideInfo", "call", .45f);
        // only who stands here works the table (page/src/table.ts): a little deeper than one step, as wide as the table
        { var here = G(spot, "AL_TableSpot", Vector3.zero); Page<BSColliderEvents>(here); var c = here.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, 1f, -1.85f); c.size = new Vector3(2.8f, 2.8f, 1.5f); }
        world.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveWorld(R + "Graphs/World.asset"));
    }
    // The board TRICK SCHOOL (model and places: tools/hub_lesson.py): three columns of words and the keys for how one steers. What it says: page/src/lesson.ts
    static void School(Transform h) {
        var at = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/lesson.json")); var ink = new Color(1, .96f, .86f); Quaternion Turn(string k) => Quaternion.Euler(0, (float)at[k]["yaw"], 0);
        void Lesson(string n, string k, float size, int align, int valign, string text = "") { var q = at[k]; var t = Words(h, n, P(q["at"]), size, ink, new Vector2((float)q["w"], (float)q["h"]), text, align, valign); t.localRotation = Turn(k); }
        for (int i = 0; i < 3; i++) Lesson("AL_Lesson" + i, "text" + i, i < 2 ? .44f : .39f, 0, 0);
        Lesson("LessonSteer", "steer", .62f, 1, 1, "STEER\nWITH"); Lesson("AL_LessonHow", "how", .42f, 0, 1); Lesson("AL_LessonView", "view", .34f, 0, 1);
        void Key(string n, string k, string name, string lamp) {
            var q = at[k]; var t = G(h, n, P(q["at"]), 5); t.localRotation = Turn(k); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3((float)q["w"] + .03f, (float)q["h"] + .04f, .1f);
            Lesson(n.Substring(3) + "Name", k, .62f, 1, 1, name); var l = Show(h, lamp, "KeyLit", lit, P(q["at"])); l.localRotation = Turn(k); Id(l);
        }
        var names = new[] { "STICK", "LEAN", "ARMS" }; for (int i = 0; i < 3; i++) Key("AL_Body" + i, "body" + i, names[i], "AL_BodyLit" + i); Key("AL_Steady", "steady", "STEADY\nVIEW", "AL_SteadyLit");
    }
    // the glowing frame round the chosen key: half a round bar bent along the key's edge, in the lamp colour of the gear sheet
    static Mesh KeyLit() {
        const string p = R + "KeyLit.asset"; const float W = .153f, H = .143f, Round = .040f, Bar = .0085f; const int Corner = 6, Side = 5; var v = new List<Vector3>(); var n = new List<Vector3>(); var t = new List<int>(); int ring = 4 * (Corner + 1);
        for (int c = 0; c < 4; c++) for (int i = 0; i <= Corner; i++) { float a = (c + (float)i / Corner) * Mathf.PI / 2; var d = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); var m = new Vector3((c == 0 || c == 3 ? 1 : -1) * (W - Round), (c < 2 ? 1 : -1) * (H - Round), .018f); for (int k = 0; k <= Side; k++) { float b = Mathf.PI * k / Side; var o = d * Mathf.Cos(b) + Vector3.back * Mathf.Sin(b); v.Add(m + d * Round + o * Bar); n.Add(o); } }
        for (int i = 0; i < ring; i++) for (int k = 0; k < Side; k++) { int a = i * (Side + 1) + k, b = (i + 1) % ring * (Side + 1) + k; t.AddRange(new[] { a, a + 1, b, b, a + 1, b + 1 }); }
        { var f = Vector3.Cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]); if (Vector3.Dot(f, n[t[0]] + n[t[1]]) < 0) for (int i = 0; i < t.Count; i += 3) (t[i + 1], t[i + 2]) = (t[i + 2], t[i + 1]); }
        var old = AssetDatabase.LoadAssetAtPath<Mesh>(p); var q = old ? old : new Mesh(); q.Clear(); q.name = "KeyLit"; q.SetVertices(v); q.SetNormals(n); q.SetUVs(0, Enumerable.Repeat(mesh["RackRing"].uv[0], v.Count).ToList()); q.SetTriangles(t, 0); q.RecalculateBounds(); if (!old) AssetDatabase.CreateAsset(q, p); EditorUtility.SetDirty(q); return q;
    }
    // the model and the sheet of a skin's number: 0-3 boards, 4-7 skis on the first sheet, 8-15 boards, 16-23 skis on the two later ones
    static (string, int) Look(int n) { var names = new[] { "Free", "Trick", "Gold", "Race" }; bool skis = n > 15 || (n > 3 && n < 8); return ((skis ? "Skis_" : "Board_") + names[n % 4], n < 8 ? 0 : 1 + (n - 8) / 4 % 2); }
    // what the player touches in the hut: gear on the racks, mode gates, boards of words
    static void Hut(Transform root) {
        var h = G(root, "Hut", Vector3.zero); var ink = new Color(1, .96f, .86f);
        Rack(h); // boards and skis: tools/RackBuild.cs
        // the jukebox and everything else to play with: tools/HutPlay.cs
        // whoever jumps off the summit anywhere but in front lands on a board. In front one just walks: a ride starts with a click on what lies in the snow
        var outside = G(h, "AL_PadOut", Vector3.zero); Page<BSColliderEvents>(outside);
        foreach (var (at, size) in new[] { (new Vector3(-45, -32, 20), new Vector3(62, 54, 120)), (new Vector3(-31, -2, -3), new Vector3(10, 14, 60)), (new Vector3(55, -34, 58), new Vector3(70, 52, 80)), /* over the cliff: a board catches whoever jumps */ (new Vector3(30, -4, -3), new Vector3(10, 16, 44)), (new Vector3(0, -4, -32), new Vector3(70, 16, 10)), (new Vector3(0, -17, -5), new Vector3(90, 8, 70)) }) { var c = outside.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = at; c.size = size; }
        var lb = hubj["leaderboard"]; var sp = hubj["specialsBoard"]; var back = Quaternion.Euler(0, 180, 0);
        foreach (var (n, o, w) in new[] { ("AL_Leaders", P(lb["position"]), (float)lb["width"]), ("AL_Specials", P(sp["position"]), (float)sp["width"]) }) { var slate = JObject.Parse(File.ReadAllText("Assets/Alpspace/HutPlay/chalk.json"))["boards"].First(q => "AL_" + (string)q["words"] == n); var t = Words(h, n, new Vector3((float)slate["x"], (float)slate["y"], (float)slate["z"] + .006f), .85f, ink, new Vector2(w - .25f, 1.5f), "", 0, 1); t.localRotation = back; } // written on the slate itself
        Pick(h); School(h);
    }
}
