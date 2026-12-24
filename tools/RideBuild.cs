using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using BS;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Unity.VisualScripting; using Newtonsoft.Json.Linq;

// Everything a rider needs, put into the scene: eight rides at the start, gates, bells, pace riders, HUD, sounds, veil.
// Run after tools/RideGraph.cs (this file is joined to it by tools/ride.sh, as script run takes one file).
public static class RideBuild {
    const string R = "Assets/Alpspace/Ride/", Au = "Assets/Alpspace/Audio/", ScenePath = "Assets/Scenes/Alpspace.unity"; public const int Slots = 8;
    static readonly Vector3 Hub = new Vector3(0, 560, -1250);
    static Dictionary<string, Mesh> mesh; static Material gear, sign, bell, fx, track, ghost, veil; static JObject course; static JObject hubj;

    static void Set(Component c, params (string, object)[] fields) {
        var so = new SerializedObject(c); foreach (var (k, v) in fields) { var p = so.FindProperty(k); if (p == null) throw new Exception(c.GetType().Name + " has no " + k);
            switch (v) { case bool b: p.boolValue = b; break; case int i: if (p.propertyType == SerializedPropertyType.Enum) p.intValue = i; else p.intValue = i; break; case float f: p.floatValue = f; break; case string s: p.stringValue = s; break; case Vector2 a: p.vector2Value = a; break; case Vector3 a: p.vector3Value = a; break; case Vector4 a: p.vector4Value = a; break; default: throw new Exception("type " + v); } }
        so.ApplyModifiedPropertiesWithoutUndo();
    }
    static Transform G(Transform p, string n, Vector3 at, int layer = 0) { var g = new GameObject(n) { layer = layer }; g.transform.SetParent(p, false); g.transform.localPosition = at; return g.transform; }
    static Transform Show(Transform p, string n, string m, Material mat, Vector3 at, float yaw = 0) {
        var t = G(p, n, at); t.localEulerAngles = new Vector3(0, yaw, 0); t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh[m]; var r = t.gameObject.AddComponent<MeshRenderer>();
        r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return t;
    }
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
        m.shader = Shader.Find(onTop ? "TextMeshPro/Mobile/Distance Field Overlay" : "TextMeshPro/Mobile/Distance Field"); m.SetTexture("_MainTex", Letters().atlasTexture); m.SetFloat("_FaceDilate", .08f); m.SetColor("_OutlineColor", new Color(.03f, .05f, .16f, 1)); m.SetFloat("_OutlineWidth", n == "Hut" ? .12f : .22f); m.EnableKeyword("OUTLINE_ON"); EditorUtility.SetDirty(m); return m;
    }
    static Transform Words(Transform p, string n, Vector3 at, float size, Color c, Vector2 box, string text = "", int align = 1, int valign = 1) {
        var go = G(p, n, at).gameObject; var f = Letters(); var m = go.AddComponent<TMPro.TextMeshPro>(); var t = go.transform; t.localPosition = at; /* the text swaps the transform for its own */ m.font = f; m.fontSharedMaterial = n.StartsWith("AL_Hud") ? LetterMat("HUD", true) : LetterMat(n.StartsWith("AL_ModeInfo") || n == "AL_Welcome" ? "Gate" : "Hut", false); m.raycastTarget = false; var b = Page<BSText>(t);
        Set(b, ("text", text), ("fontSize", size), ("color", (Vector4)c), ("rectTransformSizeDelta", box), ("horizontalAlignment", align), ("verticalAlignment", valign), ("enableWordWrapping", false)); return t;
    }
    static float Snow(float x, float z, float from = 900) { return Physics.Raycast(new Vector3(x + Hub.x, from, z + Hub.z), Vector3.down, out var h, 2500, 1, QueryTriggerInteraction.Ignore) ? h.point.y - Hub.y : throw new Exception($"no snow at {x},{z}"); }
    static float SnowNear(Vector3 p) => Physics.Raycast(Hub + p + Vector3.up * 5, Vector3.down, out var h, 60, 1, QueryTriggerInteraction.Ignore) ? h.point.y - Hub.y : p.y;
    static Vector3 P(JToken a) => new Vector3((float)a[0], (float)a[1], (float)a[2]);
    static AudioClip Clip(string n) => AssetDatabase.LoadAssetAtPath<AudioClip>(Au + n + ".wav") ?? throw new FileNotFoundException(n);

    static void Import() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        AlpBuild.Tex(R + "Gear.png", 2048, true, false, TextureWrapMode.Clamp, 5); AlpBuild.Tex(R + "Signs.png", 1024, true, false, TextureWrapMode.Clamp, 6); AlpBuild.Model(R + "Gear.fbx", false);
        foreach (var f in Directory.GetFiles(Au, "*.wav").Select(q => q.Replace('\\', '/'))) {
            var a = (AudioImporter)AssetImporter.GetAtPath(f); var n = Path.GetFileNameWithoutExtension(f); var s = a.defaultSampleSettings; a.forceToMono = n != "Music";
            s.loadType = n == "Music" ? AudioClipLoadType.Streaming : n.EndsWith("Loop") ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = n.EndsWith("Loop") || n == "Music" ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .55f; s.preloadAudioData = n != "Music";
            a.defaultSampleSettings = s; a.loadInBackground = n == "Music"; a.SaveAndReimport();
        }
    }
    static Material Mat(string n, string shader, params (string, string)[] tex) => AlpBuild.Mat(R + "Materials/", n, "Alpspace/" + shader, tex);
    static ParticleSystem Puff(Transform p, string n, Vector3 at, float life, float speed, float size, int max, float cone, bool streak = false) {
        var t = G(p, n, at); var s = t.gameObject.AddComponent<ParticleSystem>(); s.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear); var m = s.main; m.loop = true; m.playOnAwake = true; m.startLifetime = new ParticleSystem.MinMaxCurve(life * .5f, life); m.startSpeed = new ParticleSystem.MinMaxCurve(speed * .4f, speed); m.startSize = new ParticleSystem.MinMaxCurve(size * .5f, size); m.maxParticles = max; m.simulationSpace = ParticleSystemSimulationSpace.World; m.gravityModifier = streak ? 0 : .55f; m.startColor = new Color(1, 1, 1, streak ? .5f : .85f); m.startRotation = streak ? 0f : new ParticleSystem.MinMaxCurve(0, 6.28f);
        var e = s.emission; e.rateOverTime = 0; var sh = s.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = cone; sh.radius = streak ? 3.2f : .3f; if (streak) { sh.shapeType = ParticleSystemShapeType.Donut; sh.radius = 3.4f; sh.donutRadius = 1.1f; }
        var k = s.colorOverLifetime; k.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, streak ? new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .3f), new GradientAlphaKey(0, 1) } : new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.6f, .4f), new GradientAlphaKey(0, 1) }); k.color = g;
        if (!streak) { var z = s.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.Linear(0, .4f, 1, 1)); }
        var r = t.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = fx; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; if (streak) { r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 14; r.velocityScale = 0; } return s;
    }
    static AudioSource Loop(Transform p, string n) { var a = G(p, n, Vector3.zero).gameObject.AddComponent<AudioSource>(); a.clip = Clip(n + "Loop"); a.loop = true; a.playOnAwake = true; a.volume = 0; a.spatialBlend = 0; return a; }

    static readonly SeatPose Board = new SeatPose { // sideways on the deck, left foot leading, knees soft, chest opened towards the nose
        pelvisPosition = new Vector3(-.10f, -.03f, -.02f), pelvisRotation = Quaternion.Euler(0, 58, 0), chestHint = new Vector3(.02f, .45f, .10f),
        leftFootPosition = new Vector3(0, -.80f, .27f), leftFootRotation = Quaternion.Euler(0, 72, 0), rightFootPosition = new Vector3(0, -.80f, -.27f), rightFootRotation = Quaternion.Euler(0, 96, 0),
        leftKneeHint = new Vector3(.32f, -.35f, .34f), rightKneeHint = new Vector3(.34f, -.35f, -.26f), leftHandPosition = new Vector3(.18f, .16f, .62f), leftHandRotation = Quaternion.Euler(0, 10, 0), rightHandPosition = new Vector3(.30f, .20f, -.46f), rightHandRotation = Quaternion.Euler(0, 110, 0) };
    static readonly SeatPose Skis = new SeatPose {
        pelvisPosition = new Vector3(0, -.05f, -.12f), pelvisRotation = Quaternion.identity, chestHint = new Vector3(0, .42f, .10f),
        leftFootPosition = new Vector3(-.12f, -.80f, -.02f), leftFootRotation = Quaternion.identity, rightFootPosition = new Vector3(.12f, -.80f, -.02f), rightFootRotation = Quaternion.identity,
        leftKneeHint = new Vector3(-.13f, -.35f, .4f), rightKneeHint = new Vector3(.13f, -.35f, .4f), leftHandPosition = new Vector3(-.36f, .08f, .38f), leftHandRotation = Quaternion.Euler(0, 15, 0), rightHandPosition = new Vector3(.36f, .08f, .38f), rightHandRotation = Quaternion.Euler(0, -15, 0) };
    static BSSeat Chair(Transform p, string n, SeatPose pose) {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath("fb1c6d01b9804fa9a77c30532a802802")); var g = (GameObject)PrefabUtility.InstantiatePrefab(prefab, p); PrefabUtility.UnpackPrefabInstance(g, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        g.name = n; g.transform.localPosition = Vector3.zero; g.transform.localRotation = Quaternion.identity; foreach (var c in g.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(c);
        foreach (var r in g.GetComponentsInChildren<Renderer>(true)) UnityEngine.Object.DestroyImmediate(r.gameObject == g ? (UnityEngine.Object)r : r.gameObject);
        var s = g.GetComponent<BSSeat>(); Id(g.transform); Set(s, ("unseatOnMove", false), ("unseatOnJump", false), ("useExitPosition", false), ("viewMode", (int)SeatViewMode.UprightFollowYaw), ("personalPoseMode", 2), ("viewSmoothing", .06f), ("autoPlaceFeet", false)); s.Pose = pose; EditorUtility.SetDirty(s); return s;
    }
    static AnimationClip Pace(string n, float seconds, float side) {
        var rows = File.ReadAllLines("output/ride_mid.csv").Where(l => l != "").Select(l => l.Split(',').Select(q => float.Parse(q, CultureInfo.InvariantCulture)).ToArray()).ToArray(); float end = rows.First(r => r[3] >= 2420)[0], k = seconds / end;
        var c = new AnimationClip { legacy = true, frameRate = 30, name = n, wrapMode = WrapMode.ClampForever }; var pos = new[] { new AnimationCurve(), new AnimationCurve(), new AnimationCurve() }; var rot = new[] { new AnimationCurve(), new AnimationCurve(), new AnimationCurve(), new AnimationCurve() }; var was = Quaternion.identity;
        foreach (var r in rows) { var f = new Vector3(r[6], r[7], r[8]); var up = new Vector3(r[9], r[10], r[11]); var p = new Vector3(r[1], r[2], r[3]) + Vector3.Cross(Vector3.up, f).normalized * side; float t = r[0] * k;
            if (r[5] < .5f && Physics.Raycast(Hub + p + Vector3.up * 3, Vector3.down, out var h, 9, 1, QueryTriggerInteraction.Ignore)) p.y = h.point.y - Hub.y; else p -= up * .9f;
            var q = Quaternion.LookRotation(Vector3.ProjectOnPlane(f, up), up) * Quaternion.Euler(0, 0, r[12]); if (Quaternion.Dot(q, was) < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w); was = q;
            for (int i = 0; i < 3; i++) pos[i].AddKey(t, p[i]); for (int i = 0; i < 4; i++) rot[i].AddKey(t, q[i]); }
        if (n == "PaceGold") File.WriteAllText(R + "pace.json", "{\"seconds\":" + seconds.ToString(CultureInfo.InvariantCulture) + ",\"z\":[" + string.Join(",", Enumerable.Range(0, (int)seconds + 2).Select(q => pos[2].Evaluate(q).ToString("0", CultureInfo.InvariantCulture))) + "]}\n");
        for (int i = 0; i < 3; i++) c.SetCurve("", typeof(Transform), "localPosition." + "xyz"[i], pos[i]); for (int i = 0; i < 4; i++) c.SetCurve("", typeof(Transform), "localRotation." + "xyzw"[i], rot[i]); c.EnsureQuaternionContinuity();
        var path = R + n + ".anim"; var old = AssetDatabase.LoadAssetAtPath<AnimationClip>(path); if (old) { EditorUtility.CopySerialized(c, old); EditorUtility.SetDirty(old); return old; } AssetDatabase.CreateAsset(c, path); return c;
    }

    // riding changes only: rewrites the eight graphs and leaves the scene as it is
    public static string Graphs() { for (int i = 0; i < Slots; i++) RideGraph.Save("Ride" + i, R + "Graphs/Ride" + i + ".asset"); AssetDatabase.SaveAssets(); return "graphs written"; }
    static void Twin(GameObject go, string id) { // sends the board's turn to the others; see RideGraph
        var v = go.GetComponent<Variables>().declarations; var t = go.transform.Find("Twin") ?? go.transform.Find("AL_Twin" + id); if (!t) t = G(go.transform, "Twin", Vector3.zero); t.name = "AL_Twin" + id; t.gameObject.layer = RideGraph.RideLayer; Id(t);
        var y = t.GetComponent<BSSyncedObject>(); if (!y) y = t.gameObject.AddComponent<BSSyncedObject>(); Set(y, ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", false), ("takeOwnershipOnProximity", false), ("takeFromHand", false), ("kinematicIfNotOwned", false)); v.Set("Twin", t); v.Set("TwinSync", y); EditorUtility.SetDirty(go.GetComponent<Variables>());
    }
    // adds the twins to a scene built before they existed, and leaves everything else alone
    public static string Twins() {
        int n = 0; var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; foreach (var m in s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<ScriptMachine>(true)).Where(m => m.name.StartsWith("AL_Ride"))) { Twin(m.gameObject, m.name.Substring(7)); n++; }
        EditorSceneManager.MarkSceneDirty(s); return n + " twins, saved " + EditorSceneManager.SaveScene(s);
    }
    public static string All(bool import) {
        if (import) Import(); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) s = EditorSceneManager.OpenScene(ScenePath);
        mesh = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); course = JObject.Parse(File.ReadAllText("Assets/Alpspace/Village/course.json")); hubj = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json"));
        gear = Mat("Gear", "Gear", ("_MainTex", R + "Gear.png")); sign = Mat("Signs", "Gear", ("_MainTex", R + "Signs.png")); bell = Mat("Bell", "Gear", ("_MainTex", R + "Gear.png")); bell.SetFloat("_Spin", 1.3f); fx = Mat("Snow puff", "Fx"); track = Mat("Track", "Fx"); track.SetFloat("_Mode", 1); ghost = Mat("Next gate", "Ghost"); ghost.SetColor("_Tint", new Color(.2f, 1.1f, 1.6f)); veil = Mat("Veil", "Veil"); var bar = Mat("Boost bar", "Gear", ("_MainTex", R + "Gear.png")); bar.SetFloat("_Glow", 1);
        foreach (var g in s.GetRootGameObjects().Where(g => g.name == "Game")) UnityEngine.Object.DestroyImmediate(g); var root = new GameObject("Game").transform; root.position = Hub; Physics.SyncTransforms();
        var links = new Dictionary<string, object>();

        // one set of effects and one HUD, moved along by whichever ride this player is on
        var f = G(root, "AL_Fx", new Vector3(0, -90, 0)); links["Fx"] = f; links["Spray"] = Puff(f, "Spray", new Vector3(0, -.82f, -.5f), .9f, 4.5f, .55f, 90, 38); ((ParticleSystem)links["Spray"]).transform.localEulerAngles = new Vector3(-50, 180, 0); links["Burst"] = Puff(f, "Burst", new Vector3(0, -.85f, 0), 1.1f, 5.5f, .9f, 90, 75); ((ParticleSystem)links["Burst"]).transform.localEulerAngles = new Vector3(-90, 0, 0);
        links["Rush"] = Puff(f, "Rush", new Vector3(0, .5f, 16), .55f, 0, .035f, 24, 0, true);
        foreach (var n in new[] { "Wind", "Carve", "Grind" }) links[n] = Loop(f, n);
        var tr = G(f, "Trail", new Vector3(0, -.875f, -.3f)); tr.localEulerAngles = new Vector3(90, 0, 0); var tl = tr.gameObject.AddComponent<TrailRenderer>(); tl.time = 7; tl.widthMultiplier = .55f; tl.minVertexDistance = .8f; tl.alignment = LineAlignment.TransformZ; tl.sharedMaterial = track; tl.emitting = false; tl.textureMode = LineTextureMode.Stretch; tl.shadowCastingMode = ShadowCastingMode.Off; tl.receiveShadows = false; tl.generateLightingData = false; tl.colorGradient = new Gradient { colorKeys = new[] { new GradientColorKey(Color.white, 0) }, alphaKeys = new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.8f, .7f), new GradientAlphaKey(0, 1) } }; links["Trail"] = tl;
        var hud = G(root, "AL_Hud", new Vector3(0, -90, 0)); Id(hud); links["Hud"] = hud; Color ink = Color.white, warm = new Color(1, .84f, .25f);
        Words(hud, "AL_HudTime", new Vector3(-1.7f, 1.06f, 3.4f), 3.19f, ink, new Vector2(2, .4f), "0:00.00"); Words(hud, "AL_HudPlace", new Vector3(-1.7f, .78f, 3.4f), 1.74f, warm, new Vector2(2, .3f)); Words(hud, "AL_HudScore", new Vector3(1.7f, 1.06f, 3.4f), 3.19f, ink, new Vector2(2, .4f), "0"); Words(hud, "AL_HudCombo", new Vector3(1.7f, .78f, 3.4f), 1.74f, warm, new Vector2(2, .3f));
        Words(hud, "AL_HudTrick", new Vector3(0, 1.72f, 3.6f), 3.77f, warm, new Vector2(4.4f, .5f)); Words(hud, "AL_HudSub", new Vector3(0, 1.38f, 3.6f), 2.17f, ink, new Vector2(4.4f, .4f)); Words(hud, "AL_HudCount", new Vector3(0, .95f, 3.6f), 8.7f, ink, new Vector2(4, 1)); Words(hud, "AL_HudSpeed", new Vector3(.86f, -.02f, 2.6f), 2.17f, ink, new Vector2(.8f, .3f), "0"); Words(hud, "AL_HudWord", new Vector3(0, .13f, 2.6f), 1.74f, warm, new Vector2(2, .3f));
        Show(hud, "BarBack", "BarBack", bar, new Vector3(-.5f, -.02f, 2.6f)); links["HudBar"] = Show(hud, "BarFill", "BarFill", bar, new Vector3(-.5f, -.02f, 2.595f));
        foreach (var h in new[] { "L", "R" }) { var t = G(root, "AL_Hand" + h, new Vector3(0, -90, 0)); var a = Page<BSAttachedObject>(t); Set(a, ("avatarAttachmentPoint", (int)(h == "L" ? AvatarBoneName.LEFTARM_HAND : AvatarBoneName.RIGHTARM_HAND))); links["Hand" + h] = t; }

        // the rides, side by side behind the start line
        float z0 = 27; for (int i = 0; i < Slots; i++) {
            var id = "Ride" + i; float x = (i - (Slots - 1) / 2f) * 2f; var at = new Vector3(x, Snow(x, z0) + RideGraph.Hip + .04f, z0);
            var home = G(root, "Home" + i, at); var go = RideGraph.Frame("AL_" + id); go.transform.SetParent(root, false); go.transform.localPosition = at; Id(go.transform); var v = go.GetComponent<Variables>().declarations; foreach (var k in links) v.Set(k.Key, k.Value);
            var sync = go.AddComponent<BSSyncedObject>(); Set(sync, ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", false), ("takeOwnershipOnProximity", false), ("takeFromHand", false), ("kinematicIfNotOwned", true)); v.Set("Sync", sync); Twin(go, i.ToString()); v.Set("Home", home);
            var b = (Transform)v.Get("RigB"); foreach (var kind in new[] { "Board_", "Skis_" }) foreach (var n in new[] { "Free", "Trick", "Gold", "Race" }) { var t = Show(b, kind + n, kind + n, gear, new Vector3(0, -.85f, 0)); t.gameObject.SetActive(kind + n == "Board_Free"); }
            var sb = Chair(b, "AL_SeatB" + i, Board); var ss = Chair(b, "AL_SeatS" + i, Skis); v.Set("SeatB", sb); v.Set("SeatBT", sb.transform); v.Set("SeatS", ss); v.Set("SeatST", ss.transform); v.Set("Seat", sb); v.Set("SeatT", sb.transform);
            foreach (var k in v.Where(q => q.value == null || (q.value is UnityEngine.Object o && !o)).Select(q => q.name).ToArray()) throw new Exception(id + " lacks " + k);
            go.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.Save(id, R + "Graphs/" + id + ".asset"));
        }

        // gates, the guide ring over the next one, the finish and the bells
        var gates = G(root, "Gates", Vector3.zero); int gi = 0;
        foreach (var g in course["gates"]) { var p = P(g["position"]); float half = (float)g["half"], yaw = (float)g["yaw"]; var right = Quaternion.Euler(0, yaw, 0) * Vector3.right; foreach (var q in new[] { -1, 1 }) { var a = p + right * half * q; a.y = SnowNear(a); Show(gates, "Flag" + gi + (q < 0 ? "L" : "R"), gi % 2 == 0 ? "Flag_Red" : "Flag_Blue", gear, a, yaw + (q < 0 ? 0 : 180)); } gi++; }
        // the start gate's board, read from the hut and from the slope
        { var p = course["line"].Select(P).OrderBy(q => Mathf.Abs(q.z - 34)).First(); float y = Snow(p.x, 34) + 6.98f; Words(gates, "StartName", new Vector3(p.x, y, 34 - .56f), 14, new Color(1, .93f, .82f), new Vector2(18, 2), "VILLAGE RUN"); Words(gates, "StartBack", new Vector3(p.x, y, 34 + .56f), 14, new Color(1, .31f, .63f), new Vector2(18, 2), "ALPSPACE").localRotation = Quaternion.Euler(0, 180, 0); }
        { var p = course["line"].Select(P).First(q => q.z >= (float)course["finish"]); foreach (var q in new[] { -9, -6, 6, 9 }) { var a = p + Vector3.right * q; a.y = SnowNear(a); Show(gates, "Finish" + q, "Flag_Check", gear, a, q < 0 ? 0 : 180); } }
        { var g = course["gates"][0]; var t = Show(root, "AL_Next", "Arch", ghost, P(g["position"]), (float)g["yaw"]); Id(t); }
        int bi = 0; foreach (var q in course["bells"]) { var t = Show(root, "AL_Bell" + bi++, "Bell", bell, P(q)); t.localScale = Vector3.one * 2.2f; Id(t); }

        // pace riders
        var pace = G(root, "Pace", Vector3.zero); var pv = pace.gameObject.AddComponent<Variables>().declarations; var look = new[] { ("Gold", 90f, 0f, new Color(1.5f, .95f, .15f)), ("Silver", 108f, -2.6f, new Color(.75f, 1.0f, 1.3f)), ("Bronze", 130f, 2.6f, new Color(1.4f, .5f, .2f)) };
        for (int i = 0; i < 3; i++) { var (n, sec, side, col) = look[i]; var m = Mat("Pace " + n, "Ghost"); m.SetColor("_Tint", col); var t = Show(pace, "Pace" + n, "Rider", m, new Vector3(side, Snow(side, 24), 24)); var a = t.gameObject.AddComponent<Animation>(); var c = Pace("Pace" + n, sec, side); a.AddClip(c, c.name); a.clip = c; a.playAutomatically = false; a.cullingType = AnimationCullingType.BasedOnRenderers; pv.Set("G" + i, a); t.gameObject.SetActive(false); }
        pace.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveGhosts(R + "Graphs/Pace.asset"));

        Hut(root);
        { var t = G(root, "AL_Sounds", Vector3.zero); var a = Page<BSAudioSource>(t); a.clips = new[] { "Land", "Crash", "Jump", "Boost", "Trick1", "Trick2", "Trick3", "Special", "Unlock", "Medal", "Beep", "Go", "Gate", "Miss", "Click", "Cowbell" }.Select(Clip).ToList(); Set(a, ("playOnAwake", false), ("spatialBlend", 0f), ("volume", .8f)); EditorUtility.SetDirty(a); }
        { var t = G(root, "AL_Music", Vector3.zero); var u = t.gameObject.AddComponent<AudioSource>(); u.clip = Clip("Music"); u.loop = true; u.playOnAwake = true; u.volume = .32f; u.spatialBlend = 0; var a = Page<BSAudioSource>(t); Set(a, ("playOnAwake", true), ("loop", true), ("spatialBlend", 0f), ("volume", .32f)); }
        { var t = G(root, "AL_Veil", new Vector3(0, -90, 0)); var c = G(t, "Shell", Vector3.zero); c.localScale = Vector3.one * 1.1f; c.gameObject.AddComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("New-Sphere.fbx"); var r = c.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = veil; r.shadowCastingMode = ShadowCastingMode.Off; Id(t); Id(c); }
        // small things nobody can make out from far away stop drawing there
        foreach (var r in gates.GetComponentsInChildren<MeshRenderer>(true)) AlpBuild.Detail(r.gameObject, Vector3.zero, 280, new Renderer[] { r }, null);
        foreach (Transform t in root) { if (t.name.StartsWith("AL_Bell")) AlpBuild.Detail(t.gameObject, Vector3.zero, 280, t.GetComponentsInChildren<MeshRenderer>(true), null); if (t.name.StartsWith("AL_Ride")) { var parts = t.GetComponentsInChildren<MeshRenderer>(true); if (parts.Length > 0) AlpBuild.Detail(t.gameObject, Vector3.zero, 200, parts, null); } }
        { var t = root.Find("Hut"); AlpBuild.Detail(t.gameObject, new Vector3(0, 1, -4), 70, t.GetComponentsInChildren<MeshRenderer>(true), null); }
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, ScenePath);
        return "ride built: " + root.GetComponentsInChildren<BSObjectId>(true).Length + " page objects, " + root.GetComponentsInChildren<MeshRenderer>(false).Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3) + " triangles shown";
    }
    // what the player touches in the hut: gear on the racks, mode gates, boards of words
    static void Hut(Transform root) {
        var h = G(root, "Hut", Vector3.zero); var names = new[] { "Free", "Trick", "Gold", "Race" }; var ink = new Color(1, .96f, .86f); var mounts = hubj["gearMounts"] as JArray;
        for (int i = 0; i < 8; i++) {
            Vector3 p, fw; if (mounts != null) { p = P(mounts[i]["position"]); fw = P(mounts[i]["forward"]); } else { var r = hubj[i < 4 ? "rackSnowboard" : "rackSkis"]; p = P(r["position"]) + new Vector3(0, 0, (i % 4 - 1.5f) * .55f); fw = P(r["forward"]); }
            var t = G(h, "AL_Gear" + i, p); t.localRotation = Quaternion.LookRotation(-fw); Id(t); var m = Show(t, "Look", (i < 4 ? "Board_" : "Skis_") + names[i % 4], gear, new Vector3(0, 0, .02f)); m.localRotation = Quaternion.Euler(-90, 0, 0) * Quaternion.identity; // hung nose up, deck to the room
            t.gameObject.layer = 5; var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(.46f, 1.8f, .3f); var lab = mounts?[i]["label"]; Words(h, "AL_GearName" + i, lab != null ? P(lab["position"]) + fw * .004f : p + fw * .1f + Vector3.down * .98f, .42f, ink, new Vector2(.42f, .13f)).localRotation = Quaternion.LookRotation(-fw);
        }
        var radio = G(h, "AL_Radio", new Vector3(-6.9f, 1.18f, -3.9f), 5); Id(radio); var rb0 = radio.gameObject.AddComponent<BoxCollider>(); rb0.isTrigger = true; rb0.size = new Vector3(.7f, .5f, .7f);
        Words(h, "AL_RadioText", new Vector3(-6.9f, 1.55f, -3.9f), .7f, Color.white, new Vector2(1.2f, .2f)).localRotation = Quaternion.LookRotation(new Vector3(-.75f, 0, .6f));
        int k = 0; foreach (var n in new[] { "gateRace", "gateTricks", "gateFreeride" }) { var g = hubj[n]; if (g == null) { k++; continue; } var p = P(g["position"]); var t = G(h, "AL_Mode" + k, p + Vector3.up * 1.3f, 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(2.7f, 2.6f, .3f);
            var pad = G(h, "AL_Pad" + k, p + Vector3.up); Page<BSColliderEvents>(pad); var d = pad.gameObject.AddComponent<BoxCollider>(); d.isTrigger = true; d.size = new Vector3(1.9f, 1.8f, 1.0f); Words(h, "AL_ModeInfo" + k, p + new Vector3(0, 2.02f, -.1f), 2.7f, ink, new Vector2(2.6f, .5f)); k++; }
        var lb = hubj["leaderboard"]; var sp = hubj["specialsBoard"]; var back = Quaternion.Euler(0, 180, 0);
        foreach (var (n, o, w) in new[] { ("AL_Leaders", P(lb["position"]), (float)lb["width"]), ("AL_Specials", P(sp["position"]), (float)sp["width"]) }) { var t = Words(h, n, o + new Vector3(0, 0, .06f), .85f, ink, new Vector2(w - .25f, 1.5f), "", 0, 1); t.localRotation = back; }
        var mt = hubj["mapTable"]; var info = Words(h, "AL_Welcome", P(mt["position"]) + new Vector3(0, 1.45f, 0), 1.6f, new Color(1, .96f, .86f), new Vector2(4, .8f));
        { var plate = Show(h, "WelcomePlate", "BarBack", gear, P(mt["position"]) + new Vector3(1.35f, 1.45f, .03f), 180); plate.localScale = new Vector3(2.7f, 7, 1); }
    }
}
