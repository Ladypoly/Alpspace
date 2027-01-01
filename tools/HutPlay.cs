using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// What is played with in the hut: jukebox buttons, the curling table, bell, gong and fire, marshmallow sticks, cocoa mugs, the podium's names and confetti.
// All of it stands under "HutPlay" in the game's scene; the hut itself is a bundle. HutPlay() builds it anew and touches nothing else but the boards on the rack.
// Shapes and places: tools/hub_play.py and hub_layout.py. Sounds: tools/make_hut_sounds.py. The page's side: jukebox, curlplay, toys and podium in page/src.
// bash tools/hutplay.sh, then script run output/HutPlayAll.cs RideBuild.HutPlay
public static partial class RideBuild {
    const string HP = "Assets/Alpspace/HutPlay/";
    static readonly string[] HutSounds = { "HutKnock", "HutSlide", "HutBell", "HutGong", "HutFlare", "HutSizzleLoop", "HutToast", "HutMunch", "HutPour", "HutPlop", "HutSip", "HutCheer", "HutCuckoo", "HutGlobe", "HutDog", "HutDogThump", "HutDogPurr", "HutDogSneeze", "HutDogChomp" };
    static Dictionary<string, (Mesh mesh, Matrix4x4 at)> shapes; static JObject play; static Material inside, outdoors, burns;

    static void PlayImport() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AlpBuild.Tex(HP + "HutPlay.png", 512, true, true, TextureWrapMode.Clamp, 6); AlpBuild.Tex(HP + "PlayFlames.png", 256, true, true, TextureWrapMode.Clamp, 6); AlpBuild.Model(HP + "HutPlay.fbx", false);
        { var from = "Assets/Alpspace/Hub/Light/HutRoomCube.exr"; var to = HP + "PlayCube.exr"; if (!File.Exists(to)) AssetDatabase.CopyAsset(from, to); else { File.Copy(from, to, true); AssetDatabase.ImportAsset(to); } var c = (TextureImporter)AssetImporter.GetAtPath(to); if (c.maxTextureSize != 64) { c.maxTextureSize = 64; c.SaveAndReimport(); } } // the room as brass and glaze mirror it, small
        foreach (var n in HutSounds) {
            var a = (AudioImporter)AssetImporter.GetAtPath(Au + n + ".wav"); var s = a.defaultSampleSettings; bool big = n.EndsWith("Loop") || n == "HutCheer" || n == "HutBell" || n == "HutGong" || n == "HutCuckoo" || n == "HutGlobe" || n == "HutSlide";
            a.forceToMono = true; s.loadType = big ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = big ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .5f; s.preloadAudioData = true; a.defaultSampleSettings = s; a.SaveAndReimport();
        }
    }
    static Material PlayMat(string n, bool sky) { // lit like the hut's loose things (HutBuild.Import), with a small picture of its own
        var m = AlpBuild.Mat(HP, n, "Alpspace/HutToy", ("_MainTex", HP + "HutPlay.png")); m.SetFloat("_Sky", sky ? 1 : 0); if (sky) m.EnableKeyword("_SKY"); else m.DisableKeyword("_SKY"); m.enableInstancing = true;
        m.SetVector("_LightUp", sky ? new Vector4(.85f, .85f, .92f) : new Vector4(.62f, .50f, .41f)); m.SetVector("_LightDown", sky ? new Vector4(.255f, .255f, .276f) : new Vector4(.22f, .17f, .14f));
        foreach (var (k, p) in new[] { ("_CubePos", new Vector3(-1.9f, 1.7f, -7.4f)), ("_BoxMin", new Vector3(-7.7f, 0, -13.2f)), ("_BoxMax", new Vector3(7.7f, 5.0f, -1.5f)) }) m.SetVector(k, p + Hub); if (!sky) m.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(HP + "PlayCube.exr")); EditorUtility.SetDirty(m); return m;
    }
    static MeshRenderer Dress(GameObject g, Mesh m, Material mat) { g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r; }
    static Transform Shape(Transform p, string name, string shape, Material mat, Vector3 at) { // pivot first, then the model's own turn below it
        var t = G(p, name, at); var (m, k) = shapes[shape]; var b = G(t, "Body", k.GetColumn(3)); b.localRotation = k.rotation; b.localScale = k.lossyScale; Dress(b.gameObject, m, mat); return t;
    }
    static JToken Piece(string n) => play["pieces"].First(q => (string)q["name"] == n);
    static AudioSource Voice(Transform p, string n, Vector3 at, float reach, float volume = 1, string loop = null) {
        var a = G(p, n, at).gameObject.AddComponent<AudioSource>(); a.playOnAwake = loop != null; a.loop = loop != null; if (loop != null) a.clip = Clip(loop); a.volume = volume; a.spatialBlend = 1; a.minDistance = 1.2f; a.maxDistance = reach; a.rolloffMode = AudioRolloffMode.Linear; a.dopplerLevel = 0; return a;
    }
    static Mesh KeepMesh(string n, List<Vector3> v, List<Vector2> uv, List<Vector2> uv1, List<Color> c, List<int> tri, Bounds b) {
        var path = HP + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh(); m.Clear(); m.name = n; m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, uv1); m.SetColors(c); m.SetNormals(v.Select(_ => Vector3.up).ToList()); m.SetTriangles(tri, 0); m.bounds = b; if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    // cards for Alpspace/HutFire. kind: 0 flame, .25 spark, .5 glow, 1 steam; cell picks one of the four flames
    static Mesh Cards(string n, Bounds b, params (Vector3 at, float w, float h, float kind, float phase, float strength, int cell)[] cards) {
        var v = new List<Vector3>(); var u = new List<Vector2>(); var u1 = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
        foreach (var q in cards) { bool flame = q.kind == 0; int e = v.Count; for (int k = 0; k < 4; k++) { float x = k % 2, y = k / 2; var off = new Vector2((x - .5f) * q.w, (flame ? y : y - .5f) * q.h); v.Add(q.at + (Vector3)off); u1.Add(off); u.Add(flame ? new Vector2((q.cell + x) / 4f, y) : new Vector2(x, y)); c.Add(new Color(q.kind, q.phase, q.strength, 1)); } t.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        return KeepMesh(n, v, u, u1, c, t, b);
    }
    static Mesh Confetti() {
        var v = new List<Vector3>(); var u = new List<Vector2>(); var u1 = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>(); var ink = new[] { new Color(1, .16f, .10f), new Color(1, .70f, .05f), new Color(.05f, .35f, .95f), new Color(.95f, .10f, .45f), new Color(.10f, .70f, .55f), new Color(1, .95f, .88f) };
        for (int i = 0; i < 360; i++) { float a = i * .61803f % 1, b = i * .75488f % 1, d = i * .56984f % 1; var k = ink[i % 6]; k.a = d; int e = v.Count; for (int q = 0; q < 4; q++) { v.Add(new Vector3(0, .25f, i / 6 % 2 == 0 ? 2.1f : -2.1f)); u.Add(new Vector2(q % 2 * 2 - 1, q / 2 * 2 - 1)); u1.Add(new Vector2(a, b)); c.Add(k); } t.AddRange(new[] { e, e + 2, e + 1, e + 1, e + 2, e + 3 }); }
        return KeepMesh("Confetti", v, u, u1, c, t, new Bounds(new Vector3(0, 3.5f, 0), new Vector3(9, 8, 12)));
    }
    static Animation Moves(GameObject g, string n, params (string path, string prop, AnimationCurve curve)[] curves) {
        var path = HP + n + ".anim"; var c = AssetDatabase.LoadAssetAtPath<AnimationClip>(path); bool made = !c; if (made) c = new AnimationClip(); c.ClearCurves(); c.legacy = true; c.name = n; c.wrapMode = WrapMode.Once; foreach (var q in curves) c.SetCurve(q.path, typeof(Transform), q.prop, q.curve); if (made) AssetDatabase.CreateAsset(c, path); EditorUtility.SetDirty(c);
        var a = g.AddComponent<Animation>(); a.AddClip(c, n); a.clip = c; a.playAutomatically = false; a.cullingType = AnimationCullingType.AlwaysAnimate; return a;
    }
    static AnimationCurve Swing(float degrees, float seconds, float beats, float delay = 0) { var c = new AnimationCurve(); int n = Mathf.CeilToInt(beats * 8); for (int i = 0; i <= n; i++) { float t = i / (float)n; c.AddKey(new Keyframe(delay + t * seconds, degrees * Mathf.Sin(t * beats * 2 * Mathf.PI) * Mathf.Exp(-t * 3.2f) * (1 - t))); } for (int i = 0; i < c.length; i++) c.SmoothTangents(i, 0); return c; }
    class Own { public float v; public Own(float v) { this.v = v; } } // a number each object has for itself, while many share one graph
    static void Links(G w, Variables vs, IEnumerable<(string, object)> links) {
        foreach (var (k, o) in links) if (o is UnityEngine.Object) { w.vars[k] = null; w.refs.Add(k); vs.declarations.Set(k, o); } else if (o is Own q) { w.vars[k] = 0f; w.refs.Add(k); vs.declarations.Set(k, q.v); } else { w.vars[k] = o; w.g.variables.Set(k, o); }
    }
    static void Run(GameObject g, string graph, Action<G> build, params (string, object)[] links) {
        var w = new G(); var vs = g.AddComponent<Variables>(); Links(w, vs, links);
        build(w); Directory.CreateDirectory(HP + "Graphs"); g.AddComponent<ScriptMachine>().nest.SwitchToMacro(KeepGraph(w, HP + "Graphs/" + graph + ".asset")); EditorUtility.SetDirty(vs);
    }
    static ScriptGraphAsset KeepGraph(G g, string path) { var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a; }

    // ---- graphs: small words shared by all of them ----
    static readonly Type StrT = typeof(string), ObjT = typeof(GameObject), AudT = typeof(AudioSource), AniT = typeof(Animation), TraT = typeof(Transform), VecT = typeof(Vector3), FloT = typeof(float), IntT = typeof(int);
    static void Sound(G g, X source, X clip, X loud) => g.Call(source, AudT, "PlayOneShot", new[] { typeof(AudioClip), FloT }, clip, loud);
    static void Active(G g, X o, X on) => g.Call(o, ObjT, "SetActive", new[] { typeof(bool) }, on);
    static void Again(G g, X a) { g.Call(a, AniT, "Rewind", Type.EmptyTypes); g.Call(a, AniT, "Play", Type.EmptyTypes); }
    static X Vec(G g, X x, X y, X z) => g.F(VecT, ".ctor", new[] { FloT, FloT, FloT }, x, y, z);
    static X Num(G g, X text) { var p = g.Add(new ParseStringInvariant()); g.Wire(p.stringInput, text); return new X(p.floatOutput); }
    static void HearText(G g, string id, Action<X> body) { var e = g.Add(new OnJsReturnValue()); e.defaultValues[e.id.key] = id; g.On(e, e.trigger); body(g.Let(g.Fn(new X(e.result), StrT, "Replace", new[] { StrT, StrT }, new X((object)"\""), new X((object)"")))); }
    static X Part(G g, X text, X from, X count) => g.Fn(text, StrT, "Substring", new[] { IntT, IntT }, from, count);
    static X Now(G g) => g.Get(null, typeof(Time), "time");
    static X Delta(G g) => g.Get(null, typeof(Time), "deltaTime");
    static X Head(G g) => new X(g.Add(new GetLocalUserState()).userPosition);
    static X At(G g, X t) => g.Get(t, TraT, "position");

    // the record sleeve on the jukebox (tools/hub_sleeve.py): "Cover" takes the picture of the song from the release (page/src/cover.ts), "CoverHome" lies in front of it with the hut's own while there is none
    static IEnumerable<MeshRenderer> Sleeve(Transform j, Material inside) {
        AlpBuild.Model(HP + "Sleeve.fbx", false); AlpBuild.Tex(HP + "SleeveHome.png", 256, false, false, TextureWrapMode.Clamp, 6); var src = AssetDatabase.LoadAssetAtPath<GameObject>(HP + "Sleeve.fbx"); foreach (var f in src.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix);
        var lamp = new Color(1, .97f, .92f); var home = new Material(Shader.Find("Unlit/Diffuse")) { name = "SleeveHome", mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(HP + "SleeveHome.png"), color = lamp }; AssetDatabase.DeleteAsset(HP + "SleeveHome.mat"); AssetDatabase.CreateAsset(home, HP + "SleeveHome.mat");
        var next = P(Piece("PlayButtonQuieter")["places"][0]["position"]); var box = G(j, "Sleeve", new Vector3(-7.63f, 0, next.z)); box.localRotation = Quaternion.LookRotation(Vector3.left); Shape(box, "Card", "Sleeve", inside, Vector3.zero); // the jukebox stands 1.30 m further in than tools/hub_room.py built it
        var cover = G(box, "AL_Cover", Vector3.zero); Id(cover); Shape(cover, "Picture", "Face", home, Vector3.zero); { var inner = cover.GetChild(0); var turn = Matrix4x4.TRS(inner.localPosition, inner.localRotation, inner.localScale); UnityEngine.Object.DestroyImmediate(inner.gameObject); cover.localPosition = turn.GetColumn(3); cover.localRotation = turn.rotation; cover.localScale = turn.lossyScale; } // the picture has to be on the object the page knows
        cover.gameObject.AddComponent<MeshFilter>().sharedMesh = shapes["Face"].Item1; var r = cover.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = home; r.shadowCastingMode = ShadowCastingMode.Off; var m = cover.gameObject.AddComponent<BSMaterial>(); Set(m, ("shaderName", "Unlit/Diffuse"), ("color", new Vector4(lamp.r, lamp.g, lamp.b, 1)), ("generateMipMaps", true));
        var front = G(box, "AL_CoverHome", new Vector3(0, 0, -.0008f)); Id(front); Shape(front, "Look", "Face", home, Vector3.zero); return box.GetComponentsInChildren<MeshRenderer>(true);
    }
    // the lamp tube round its arch is the volume meter (tools/hub_juketube.py): one mesh, one material, filled by its shader
    static MeshRenderer Tube(Transform j) {
        AssetDatabase.ImportAsset(HP + "JukeTube.fbx", ImportAssetOptions.ForceSynchronousImport); AlpBuild.Model(HP + "JukeTube.fbx", false); var src = AssetDatabase.LoadAssetAtPath<GameObject>(HP + "JukeTube.fbx"); foreach (var f in src.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix);
        var m = AlpBuild.Mat(HP, "JukeTube", "Alpspace/JukeTube"); m.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(HP + "PlayCube.exr")); EditorUtility.SetDirty(m);
        var t = Shape(j, "Volume", "JukeTube", m, new Vector3(-7.63f, 0, P(Piece("PlayButtonQuieter")["places"][0]["position"]).z)); t.localRotation = Quaternion.LookRotation(Vector3.left); return t.GetComponentInChildren<MeshRenderer>(true);
    }
    // The clock everybody shares. The page asks with the number of its question and gets ms (page/src/together.ts). The shader of the ice gets it as two numbers, the room's time and Unity's own at that moment (output/glacier/clock.md),
    // and counts on by itself: looked at every two seconds, set only on joining and when the app has set its clock right, so the things in the ice never stutter
    static void ClockGraph(G g) {
        X Room() => g.F(typeof(SyncedClock), "Phase01", new[] { typeof(double) }, new X((object)10500.0)) * 10500f;
        g.Hear("Clock:ask", v => g.Tell(g.Text("clock:{0}:{1}", g.Int(v), g.Int(Room() * 1000f))));
        g.Each<UV.Update>(() => g.If(Now(g) > g.V("Next"), () => { g.Set("Next", Now(g) + 2f); var t = g.Let(Room()); var now = g.Let(Now(g)); var gap = g.Let(g.F(typeof(Mathf), "Repeat", new[] { FloT, FloT }, t - now, 10500f));
            g.If(g.Abs(gap - g.V("Was")) > .1f, () => { g.Set("Was", gap); g.Call(null, typeof(Shader), "SetGlobalVector", new[] { StrT, typeof(Vector4) }, new X((object)"_AlpRoomTime"), g.F(typeof(Vector4), ".ctor", new[] { FloT, FloT, FloT, FloT }, t, now, 0f, 0f)); });
        }));
    }
    // the page sends "Juke:loud" 0 to 5; the shader climbs from the last level to this one
    static void JukeGraph(G g) {
        foreach (var n in new[] { "Next", "Louder", "Quieter" }) g.Hear("Juke:" + n, v => { Again(g, g.V(n)); Sound(g, g.V("Out"), g.V("Click"), .8f); });
        void Level(X from, X to, X when) => g.Call(null, typeof(Shader), "SetGlobalVector", new[] { StrT, typeof(Vector4) }, new X((object)"_AlpJuke"), g.F(typeof(Vector4), ".ctor", new[] { FloT, FloT, FloT, FloT }, from, to, when, 0f));
        g.Each<UV.Start>(() => Level(g.V("Loud"), g.V("Loud"), 0f));
        g.Hear("Juke:loud", v => { var to = g.Let(g.Clamp(v, 0f, 5f)); Level(g.V("Loud"), to, Now(g)); g.Set("Loud", to); });
    }
    // the kit's deck envelope (make-sounds skill): the page asks for a loudness and a time, this ramps it and says when it is there
    static void DeckGraph(G g) => Deck(g, "Deck", false);
    // The song of a ride (page/src/ridesong.ts) has a deck of its own, which also keeps time: the SDK's stream can only start at the top, whenever it has loaded. So it is started early and silent, its two sources are
    // stopped as soon as they run, and at the agreed moment of the room's clock (RideDeck:at, in seconds of a turn of 10,500 s) they go on, on every machine by itself. From then on where the song is and where it should be are
    // compared in every picture: a little off is made up by half a percent of speed, which nobody hears, and whoever came late hears nothing until the song, three times as fast, has caught up.
    static void RideDeckGraph(G g) => Deck(g, "RideDeck", true);
    static void Deck(G g, string id, bool timed) {
        void Loud() { var v = g.Let(timed ? g.V("Gain") * g.V("Volume") * g.V("Open") : g.V("Gain") * g.V("Volume")); g.Put(g.V("Left"), AudT, "volume", v); g.Put(g.V("Right"), AudT, "volume", v); }
        g.Each<UV.Start>(() => Loud());
        HearText(g, id + ":fade", s => { // serial|gain|seconds
            var i = g.Let(g.Fn(s, StrT, "IndexOf", new[] { StrT }, new X((object)"|"))); g.Set("Serial", Part(g, s, new X((object)0), i)); var rest = g.Let(g.Fn(s, StrT, "Substring", new[] { IntT }, g.Int(i + 1f)));
            var j = g.Let(g.Fn(rest, StrT, "IndexOf", new[] { StrT }, new X((object)"|"))); g.Set("Target", Num(g, Part(g, rest, new X((object)0), j))); g.Set("Seconds", Num(g, g.Fn(rest, StrT, "Substring", new[] { IntT }, g.Int(j + 1f))));
            g.Set("From", g.V("Gain")); g.Set("Began", g.Get(null, typeof(Time), "unscaledTime")); g.Set("Busy", 1f);
        });
        g.Hear(id + ":volume", v => { g.Set("Volume", g.Clamp(v, 0f, 1f)); Loud(); });
        if (timed) {
            X Room() => g.F(typeof(SyncedClock), "Phase01", new[] { typeof(double) }, new X((object)10500.0)) * 10500f;
            X Short(X d) => g.F(typeof(Mathf), "Repeat", new[] { FloT, FloT }, d + 5250f, 10500f) - 5250f; // the short way round the turn
            void Both(string member, X v) { foreach (var n in new[] { "Left", "Right" }) g.Put(g.V(n), AudT, member, v); }
            void Each(string call) { foreach (var n in new[] { "Left", "Right" }) g.Call(g.V(n), AudT, call, Type.EmptyTypes); }
            g.Hear(id + ":hold", v => { g.Set("Armed", v); g.Set("Held", 0f); g.Set("At", -1f); g.Set("Open", 0f); g.Set("Miss", 0f); g.Set("Chase", 0f); Both("pitch", 1f); Loud(); }); // 1: a new song is about to load. 0: no song
            g.Hear(id + ":at", v => g.Set("At", v)); // its first note belongs here; -1: not settled
            g.Each<UV.Update>(() => g.If(g.V("Armed") > .5f, () => {
                var pos = g.Let(g.Get(g.V("Left"), AudT, "timeSamples") / 48000f); var due = g.Let(g.Pick(g.V("At") < -.5f, -99f, Short(Room() - g.V("At"))));
                g.If(g.V("Armed") < 1.5f, () => g.If(g.Get(g.V("Left"), AudT, "isPlaying") & (pos > 0f), () => { Each("Pause"); g.Set("Held", 1f); g.Set("Armed", 2f); g.Tell(g.Text(id + ":held:{0}", g.Int(pos * 1000f))); }), () => {
                    g.If((g.V("Held") > .5f) & (due > pos - .008f), () => { Each("UnPause"); g.Set("Held", 0f); }); // on average half a picture too late otherwise
                    g.If((g.V("Held") < .5f) & g.Get(g.V("Left"), AudT, "isPlaying"), () => {
                        var miss = g.Let(due - pos); g.Set("Miss", g.Lerp(g.V("Miss"), miss, g.Pick(g.Abs(miss - g.V("Miss")) > .2f, 1f, g.Clamp(Delta(g) * 1.5f, 0f, 1f)))); /* the place moves on in steps of a sound block: an average over most of a second */ var far = g.Let(g.Abs(g.V("Miss")));
                        g.If(g.Pick(g.V("Chase") > .5f, miss, g.V("Miss")) > g.Pick(g.V("Chase") > .5f, .02f, .25f), () => { g.Set("Chase", 1f); g.Set("Open", 0f); Both("pitch", 3f); }, () => { g.If(g.V("Chase") > .5f, () => { g.Set("Chase", 0f); g.Set("Miss", miss); }); // behind: silent and three times as fast. Ahead it never is by more than a picture
                            Both("pitch", g.Pick(far < .012f, 1f, g.Pick(g.V("Miss") > 0f, 1.005f, .995f))); g.Set("Open", g.F(typeof(Mathf), "MoveTowards", new[] { FloT, FloT, FloT }, g.V("Open"), 1f, Delta(g) * g.Pick(due < 3f, 20f, 1f))); }); // on time it begins with GO, later it comes in softly
                        Loud();
                    });
                });
            }));
            g.Hear(id + ":ask", v => g.Tell(g.Text(id + ":is:{0}:{1}", g.Int(g.V("Miss") * 1000f), g.Int(g.V("Held"))))); // how many ms it is behind: for tests
        }
        g.Each<UV.Update>(() => g.If(g.V("Busy") > .5f, () => {
            var p = g.Let(g.Clamp((g.Get(null, typeof(Time), "unscaledTime") - g.V("Began")) / g.F(typeof(Mathf), "Max", new[] { FloT, FloT }, g.V("Seconds"), .0001f), 0f, 1f)); g.Set("Gain", g.Lerp(g.V("From"), g.V("Target"), p)); Loud();
            g.If(p > .9999f, () => { g.Set("Busy", 0f); g.Tell(g.F(StrT, "Concat", new[] { StrT, StrT }, new X((object)(id + ":faded:")), g.V("Serial"))); });
        }));
    }
    const float Slow = .30f, Column = 9; // FRICTION and COLUMN of page/src/curling.ts and curlplay.ts
    static void CurlGraph(G g) {
        for (int i = 0; i < 8; i++) { string s = "S" + i; HearText(g, "Curl" + i + ":go", t => {
            X C(int k) => Num(g, Part(g, t, new X((object)(int)(k * Column)), new X((object)(int)Column))); g.Set(s + "p", Vec(g, C(0), 0f, C(1))); g.Set(s + "v", Vec(g, C(2), 0f, C(3))); g.Set(s + "l", C(4)); g.Set(s + "t", Now(g)); g.Put(g.V(s), TraT, "localPosition", g.V(s + "p")); g.If(g.V(s + "l") > 0f, () => { g.Set(s + "on", 1f); g.Set("Busy", 1f); }, () => g.Set(s + "on", 0f)); }); }
        g.Hear("Curl:aim", v => { g.Set("Aim", v); Active(g, g.V("ArrowO"), v > .5f); g.If(v < 1.5f, () => { g.Set("Way", 0f); g.Set("Push", .5f); }); g.Set("Began", Now(g)); g.If(v > .5f, () => g.Set("Busy", 1f)); });
        g.Hear("Curl:ask", v => g.If(v < 1.5f, () => g.Tell(g.Text("aim:{0}", g.Int(g.V("Way") * 1000f))), () => g.Tell(g.Text("power:{0}", g.Int(g.V("Push") * 1000f)))));
        foreach (var (m, clip) in new[] { ("knock", "Knock"), ("win", "Win"), ("click", "Click"), ("no", "No"), ("slide", "Slide") }) g.Hear("Curl:" + m, v => Sound(g, g.V("Out"), g.V(clip), v));
        g.Each<UV.Update>(() => g.If(g.V("Busy") > .5f, () => {
            var now = g.Let(Now(g)); g.Set("Busy", g.V("Aim"));
            g.If(g.V("Aim") > .5f, () => {
                var t = g.Let(now - g.V("Began")); g.If(g.V("Aim") < 1.5f, () => g.Set("Way", g.F(typeof(Mathf), "Sin", new[] { FloT }, t * 1.7f)), () => g.Set("Push", g.F(typeof(Mathf), "PingPong", new[] { FloT, FloT }, t * .55f, 1f)));
                g.Put(g.V("Arrow"), TraT, "localEulerAngles", Vec(g, 0f, g.V("Way") * -7.4f, 0f)); g.Put(g.V("Arrow"), TraT, "localScale", Vec(g, g.V("Push") * 1.2f + .5f, 1f, 1f));
            });
            for (int i = 0; i < 8; i++) { string s = "S" + i; g.If(g.V(s + "on") > .5f, () => {
                var t = g.Let(g.Clamp(now - g.V(s + "t"), 0f, g.V(s + "l"))); var way = g.Let(t * ((X)1f - t / (g.V(s + "l") * 2f))); g.Put(g.V(s), TraT, "localPosition", g.VAdd(g.V(s + "p"), g.VMul(g.V(s + "v"), way))); g.Call(g.V(s), TraT, "Rotate", new[] { FloT, FloT, FloT }, 0f, Delta(g) * 40f, 0f);
                g.If(t < g.V(s + "l"), () => g.Set("Busy", 1f), () => g.Set(s + "on", 0f)); }); }
        }));
    }
    static void ToyGraph(G g) {
        g.Hear("Bell:hit", v => { Again(g, g.V("Bell")); Sound(g, g.V("BellOut"), g.V("BellC"), 1f); }); g.Hear("Gong:hit", v => { Again(g, g.V("Gong")); Sound(g, g.V("GongOut"), g.V("GongC"), 1f); }); g.Hear("Cuckoo:hit", v => { foreach (var n in new[] { "Cuckoo", "Shutter" }) Again(g, g.V(n)); Sound(g, g.V("CuckooOut"), g.V("CuckooC"), 1f); }); g.Hear("Globe:hit", v => { Again(g, g.V("Globe")); Sound(g, g.V("GlobeOut"), g.V("GlobeC"), 1f); }); g.Hear("Log:hit", v => { Again(g, g.V("Flare")); Sound(g, g.V("FireOut"), g.V("FlareC"), 1f); });
        g.Hear("Kettle:hit", v => { Again(g, g.V("Kettle")); Sound(g, g.V("KettleOut"), g.V("KettleC"), 1f); });
        g.Hear("Podium:cheer", v => { Active(g, g.V("Confetti"), v > .5f); g.If(v > .5f, () => { g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { StrT, FloT }, new X((object)"_AlpCheer"), Now(g)); Sound(g, g.V("PodiumOut"), g.V("CheerC"), 1f); }); });
    }
    // The dog by the fire. A hand that strokes it wakes it: head up, eyes half shut while the hand is in its fur, and the more it is stroked the harder the tail beats.
    // Asleep, a touch on the nose makes it sneeze. The page says the same for a click, for a marshmallow and for what friends do: Dog:hit 1 stroked, 2 nose, 3 fed.
    // It passes this player's own hand on to the others (s, n). AlpHut.shader bends the dog by _AlpDogPose; every player sees it look at them.
    static readonly Vector3 DogNose = new Vector3(-1.526f, .144f, -10.339f), DogHead = new Vector3(-1.62f, .30f, -10.42f), DogPalm = new Vector3(0, .02f, .09f);
    static void DogGraph(G g) {
        Type Mf = typeof(Mathf), V4 = typeof(Vector4); X K(object o) => new X(o); void Vec4(string name, X a, X b, X c, X d) => g.Call(null, typeof(Shader), "SetGlobalVector", new[] { StrT, V4 }, K(name), g.F(V4, ".ctor", new[] { FloT, FloT, FloT, FloT }, a, b, c, d));
        X Sin(X a) => g.F(Mf, "Sin", new[] { FloT }, a); void Bark(string clip, X loud) => Sound(g, g.V("Out"), g.V(clip), loud);
        g.Each<UV.Start>(() => { Vec4("_AlpDogPose", 0f, 0f, 0f, 0f); Vec4("_AlpDogHand", 0f, -99f, 0f, 0f); });
        g.Hear("Dog:hit", v => g.Set("Kind", v));
        g.Each<UV.Update>(() => {
            var now = g.Let(Now(g)); var dt = g.Let(Delta(g));
            g.If(g.Len(g.VSub(Head(g), At(g, g.V("Me")))) < 3.2f, () => { foreach (var h in new[] { "L", "R" }) {
                var at = g.Let(g.Fn(g.V(h), TraT, "TransformPoint", new[] { VecT }, K(DogPalm))); var p = g.Let(g.Fn(g.V("Me"), TraT, "InverseTransformPoint", new[] { VecT }, at));
                var x = g.Let(g.Get(p, VecT, "x") / .72f); var y = g.Let((g.Get(p, VecT, "y") - .05f) / (g.V("Up") * .18f + .36f)); var z = g.Let(g.Get(p, VecT, "z") / .52f);
                g.If(x * x + y * y + z * z < 1f, () => {
                    var way = g.Let(g.Len(g.VSub(at, g.V("At" + h)))); g.If(way < .4f, () => { g.Set("Way", g.V("Way") + way); g.Set("Felt", now); g.Set("Spot", at); });
                    g.If((g.V("Way") > .05f) & (now - g.V("Said") > .45f), () => { g.Set("Way", 0f); g.Set("Said", now); g.If((g.V("Up") < .3f) & (g.Len(g.VSub(at, K(DogNose + Hub))) < .13f), () => { g.Set("Kind", 2f); g.Tell(K("n:1")); }, () => { g.Set("Kind", 1f); g.Tell(K("s:" + (h == "L" ? 0 : 1))); }); });
                });
                g.Set("At" + h, at);
            } });
            g.If(g.V("Kind") > .5f, () => {
                var kind = g.Let(g.V("Kind")); g.Set("Kind", 0f);
                g.If(kind > 2.5f, () => { Bark("Chomp", 1f); g.Set("Joy", 1f); }, () => g.If(kind > 1.5f, () => { Bark("Sneeze", 1f); g.Set("Sneezed", now); }, () => g.If(g.V("Up") < .1f, () => Bark("Wake", 1f))));
                g.Set("Joy", g.Clamp(g.V("Joy") + .16f, 0f, 1f)); g.Set("To", now + g.V("Joy") * 3f + 3f);
            });
            g.If((now < g.V("To")) | (g.V("Up") > .001f), () => {
                var awake = g.Let(now < g.V("To")); g.Set("Up", g.V("Up") + g.Clamp(g.Pick(awake, 1f, 0f) - g.V("Up"), dt * -1.1f, dt * 2.6f)); var up = g.Let(g.V("Up")); g.Set("Joy", g.Clamp(g.V("Joy") - dt * .05f, 0f, 1f)); var joy = g.Let(g.V("Joy"));
                g.Set("Amp", g.Lerp(g.V("Amp"), g.Pick(awake & (up > .6f), joy * .5f + .5f, 0f), g.Clamp(dt * 5f, 0f, 1f))); var amp = g.Let(g.V("Amp")); g.Set("Beat", g.V("Beat") + dt * (joy * 1.5f + 3.2f));
                g.If(g.V("Beat") > 1f, () => { g.Set("Beat", g.V("Beat") - 1f); g.If(amp > .2f, () => Bark("Thump", amp * .7f)); });
                g.If((joy > .75f) & awake & (now > g.V("Hum")), () => { g.Set("Hum", now + 5.5f); Bark("Purr", .8f); });
                var felt = g.Let(now - g.V("Felt")); var s = g.Let(now - g.V("Sneezed")); var blink = g.Let(g.F(Mf, "Repeat", new[] { FloT, FloT }, now, 3.7f) < .13f);
                Vec4("_AlpDogPose", up * up * ((X)3f - up * 2f), amp * Sin(g.V("Beat") * Mathf.PI), g.Pick(up < .25f, 0f, g.Pick(blink, 0f, g.Pick((up < .6f) | (felt < .8f) | (s < .8f), 1f, 2f))), g.Pick(s < .9f, Sin(s * (2 * Mathf.PI / .9f)) * .22f, 0f));
                g.Set("Deep", g.Lerp(g.V("Deep"), g.Pick(felt < .12f, 1f, 0f), g.Clamp(dt * 12f, 0f, 1f))); var spot = g.Let(g.V("Spot")); Vec4("_AlpDogHand", g.Get(spot, VecT, "x"), g.Get(spot, VecT, "y"), g.Get(spot, VecT, "z"), g.V("Deep"));
            });
        });
    }
    static void Held(G g) { // both events only come to whoever holds it
        { var e = g.Add(new OnGrab()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.Set("Held", 1f); } { var e = g.Add(new OnRelease()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.Set("Held", 0f); }
    }
    // For what comes from a spawner: the graph sits on the one that stays and on every copy, and the hand holds the first for a moment before it has the copy. A copy lies
    // under nothing. If a second one is wanted too soon there is no copy, and the hand would hang on the one that stays: it lets go again.
    static void Taken(G g, Action<X> copy) {
        g.vars["Held"] = 0f; g.g.variables.Set("Held", 0f); g.vars["Stuck"] = 0f; g.g.variables.Set("Stuck", 0f);
        UV.NullCheck Alone() { var n = g.Add(new UV.NullCheck()); g.Wire(n.input, g.Get(g.V("Me"), TraT, "parent")); g.Do(n.enter, null); return n; }
        { var e = g.Add(new OnGrab()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); var n = Alone(); g.On(n, n.ifNull); g.Set("Held", 1f); copy(g.Let(g.Pick(new X(e.isLeft), 0f, 1f))); }
        { var e = g.Add(new OnGrab { coroutine = true }); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); var n = Alone(); g.On(n, n.ifNotNull); g.Set("Stuck", 1f); var w = g.Add(new UV.WaitForSecondsUnit()); w.defaultValues[w.seconds.key] = .6f; g.Do(w.enter, w.exit); g.If(g.V("Stuck") > .5f, () => LetGo(g, g.V("Self"))); }
        { var e = g.Add(new OnRelease()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.Set("Stuck", 0f); }
    }
    static void Left(G g, Action body) { var e = g.Add(new OnRelease()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.If(g.V("Held") > .5f, () => { g.Set("Held", 0f); body(); }); }
    static void LetGo(G g, X what) { var u = g.Add(new ReleaseGrab()); g.Wire(u.target, what); g.Do(u.inputTrigger, u.outputTrigger); }
    static void TellAt(G g, X page, X text) { var u = g.Add(new SendPageMessage()); g.Wire(u.target, page); g.Wire(u.message, text); g.Do(u.inputTrigger, u.outputTrigger); } // the page knows no copies: what they say goes to an object it does know
    static void SetOn(G g, X other, string name, X v) { var u = g.Add(new SetVariable { kind = VariableKind.Object }); u.defaultValues[u.name.key] = name; g.Wire(u.@object, other); g.Wire(u.input, v); g.Do(u.assign, u.assigned); }
    static X Join(G g, X a, X b) => g.F(StrT, "Concat", new[] { StrT, StrT }, a, b);
    static void Pulled(G g, Action body) { var e = g.Add(new OnGunTrigger()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); body(); }
    // The holder's copy cooks and says "stage:n"; the page passes it on, and every copy, the holder's too, looks like what the page says.
    static void Say(G g, float stage) { g.Set("Said", stage); g.Tell(new X((object)("stage:" + (int)stage))); }
    static void StickGraph(G g, string id) {
        Held(g);
        g.Hear(id + ":look", v => {
            for (int i = 0; i < 4; i++) Active(g, g.V("M" + i), g.Abs(v - (float)i) < .5f); Active(g, g.V("Burn"), g.Abs(v - 3f) < .5f);
            g.If((v > .5f) & (g.Abs(v - g.V("Stage")) > .5f), () => g.If(v > 3.5f, () => Sound(g, g.V("Out"), g.V("Munch"), 1f), () => g.If(v > 2.5f, () => Sound(g, g.V("Out"), g.V("Flare"), .7f), () => Sound(g, g.V("Out"), g.V("Toast"), .8f)))); g.If(v < .5f, () => { g.Set("Heat", 0f); g.Set("Away", 0f); }); g.Set("Stage", v); g.Set("Said", v);
        });
        void Feed() { Say(g, 4); TellAt(g, g.V("Dog"), new X((object)"f:1")); } X ToDog() => g.Len(g.VSub(At(g, g.V("Tip")), new X((object)(DogHead + Hub))));
        Pulled(g, () => g.If((g.V("Said") < 3.5f) & (g.V("Held") > .5f), () => g.If(ToDog() < 1.1f, Feed, () => Say(g, 4))));
        g.Each<UV.Update>(() => g.If(g.V("Held") > .5f, () => {
            var tip = g.Let(At(g, g.V("Tip"))); var warm = g.Let(g.Clamp(((X)1.05f - g.Len(g.VSub(tip, g.V("Fire")))) * 2f, 0f, 1f)); g.Put(g.V("Sizzle"), AudT, "volume", warm * .6f); g.Set("Heat", g.V("Heat") + warm * Delta(g));
            var far = g.Let(g.Len(g.VSub(tip, Head(g)))); g.If(far > .30f, () => g.Set("Away", 1f)); // a new one isn't eaten before the stick has left the mouth
            g.If(g.Abs(g.V("Said") - g.V("Stage")) < .5f, () => g.If(g.V("Stage") < 3.5f, () => g.If((far < .17f) & (g.V("Away") > .5f), () => Say(g, 4), () => g.If(ToDog() < .24f, Feed, () => {
                g.If((g.V("Heat") > 13f) & (g.V("Stage") < 2.5f), () => Say(g, 3), () => g.If((g.V("Heat") > 8.5f) & (g.V("Stage") < 1.5f), () => Say(g, 2), () => g.If((g.V("Heat") > 4f) & (g.V("Stage") < .5f), () => Say(g, 1)))); }))));
        }, () => g.If(g.V("Heat") > 0f, () => { g.Put(g.V("Sizzle"), AudT, "volume", 0f); g.If(g.V("Stage") < .5f, () => g.Set("Heat", 0f)); })));
    }
    static void MugGraph(G g, string id) {
        Held(g); X Near(string what) => g.Len(g.VSub(At(g, g.V("Me")), g.V(what)));
        g.Hear(id + ":look", v => {
            Active(g, g.V("Cocoa"), v > .5f); Active(g, g.V("Float"), v > 1.5f); Active(g, g.V("Steam"), v > .5f);
            g.If(g.Abs(v - g.V("Stage")) > .5f, () => g.If(v < .5f, () => Sound(g, g.V("Out"), g.V("Sip"), 1f), () => g.If(v > 1.5f, () => Sound(g, g.V("Out"), g.V("Plop"), 1f)))); g.Set("Stage", v); g.Set("Said", v); g.Set("Wait", 0f);
        });
        Pulled(g, () => g.If(g.V("Held") > .5f, () => g.If(g.V("Stage") < .5f, () => g.If(Near("Tap") < 1.5f, () => { Sound(g, g.V("Out"), g.V("Pour"), 1f); Say(g, 1); }), () => g.If((g.V("Stage") < 1.5f) & (Near("Bowl") < 1.5f), () => Say(g, 2), () => Say(g, 0)))));
        g.Each<UV.Update>(() => g.If(g.V("Held") > .5f, () => {
            var up = g.Let(g.Get(g.Get(g.V("Me"), TraT, "up"), VecT, "y")); var dt = g.Let(Delta(g)); var ready = g.Let(g.Abs(g.V("Said") - g.V("Stage")) < .5f);
            var fills = g.Let((g.V("Stage") < .5f) & (Near("Tap") < .17f) & (up > .6f)); g.If(!((g.Abs(g.V("Pouring") - g.Pick(fills, 1f, 0f))) < .5f), () => { g.Set("Pouring", g.Pick(fills, 1f, 0f)); Active(g, g.V("Stream"), fills); g.If(fills, () => Sound(g, g.V("Out"), g.V("Pour"), 1f)); });
            var drinks = g.Let((g.V("Stage") > .5f) & (up < .80f) & (g.Len(g.VSub(At(g, g.V("Me")), Head(g))) < .30f)); var drops = g.Let((g.V("Stage") > .5f) & (g.V("Stage") < 1.5f) & (Near("Bowl") < .24f)); var spills = g.Let((g.V("Stage") > .5f) & (up < 0f));
            g.Set("Wait", g.Pick(fills | drinks | drops | spills, g.V("Wait") + dt, 0f));
            g.If(ready & (g.V("Wait") > .9f), () => { g.Set("Wait", 0f); g.If(fills, () => Say(g, 1), () => g.If(drinks | spills, () => Say(g, 0), () => Say(g, 2))); });
        }, () => g.If(g.V("Pouring") > .5f, () => { g.Set("Pouring", 0f); Active(g, g.V("Stream"), false); })));
    }

    // How a hand holds each thing: where on it the handle sits (along: the handle's z runs along the thing's x), where the wrist is seen from there, and how far each
    // finger is bent (three joints, spread) as BSPointHandPose has it. The right hand; the left is its mirror image, so each thing must look the same mirrored in the
    // handle's x. The fingers were laid onto the models with the SDK's own hand; output/HandLook.cs shows every grip from all sides
    class Grip { public Vector3 at, pos, turn; public bool along; public Vector4 thumb, index, middle, ring, little; }
    static Vector4 V4(float a, float b, float c, float d = 0) => new Vector4(a, b, c, d);
    static readonly Dictionary<string, Grip> Grips = new Dictionary<string, Grip> {
        ["chalk"] = new Grip { at = new Vector3(0, .007f, 0), along = true, pos = new Vector3(.0022f, -.0529f, -.0353f), turn = new Vector3(-26, 17.4f, 0), thumb = V4(.202f, .025f, 0, -.063f), index = V4(.224f, .256f, .169f), middle = V4(.215f, .314f, .197f), ring = V4(.36f, .42f, .26f), little = V4(.38f, .44f, .28f) }, // like a pen, 3.5 cm of it stand out
        ["sponge"] = new Grip { at = new Vector3(0, .02f, 0), pos = new Vector3(.004f, .016f, .049f), turn = new Vector3(0, 180, 90), thumb = V4(.302f, .145f, .166f, -.152f), index = V4(.097f, .15f, .144f), middle = V4(.102f, .131f, .128f), ring = V4(.111f, .083f, .094f), little = V4(.073f, .022f, .02f) }, // flat under the palm, the felt clear of the fingers
        ["ball"] = new Grip { pos = new Vector3(.0425f, -.004f, -.015f), thumb = V4(.038f, .084f, .085f), index = V4(.316f, .089f, .105f), middle = V4(.242f, .114f, .103f), ring = V4(.256f, .087f, .087f), little = V4(.274f, .182f, .142f) }, // 10 cm across, in the cup of the hand
        ["mug"] = new Grip { at = new Vector3(0, .046f, 0), along = true, pos = new Vector3(-.017f, 0, -.0375f), turn = new Vector3(0, 90, 0), thumb = V4(-.087f, .222f, .067f), index = V4(.221f, .133f, .107f), middle = V4(.242f, .13f, .111f), ring = V4(.219f, .116f, .096f), little = V4(.185f, .132f, .096f) }, // round its side, the ear away from the palm, upright with the thumb up
        ["stick"] = new Grip { along = true, pos = new Vector3(.006f, .0172f, -.0122f), turn = new Vector3(60, 0, 0), thumb = V4(.204f, .092f, .147f, .194f), index = V4(.17f, .271f, .169f), middle = V4(.354f, .366f, .26f), ring = V4(.441f, .284f, .229f), little = V4(.416f, .62f, .411f) }, // in the fist, forward and up
    };
    static GameObject Handle(Transform t, string n, string grip, Action<Transform> collider) {
        var q = Grips[grip]; var h = G(t, n, q.at, 20); h.localRotation = q.along ? Quaternion.LookRotation(Vector3.right) : Quaternion.identity; Id(h); collider(h); var b = h.gameObject.AddComponent<BSGrabHandle>(); Set(b, ("grabType", (int)BSGrabType.Point), ("grabRadius", 0f));
        var c = b.CustomPointPose; c.enabled = true; c.separateLeft = false; c.right = new BSPointHandPose { position = q.pos, rotation = q.turn, thumb = q.thumb, index = q.index, middle = q.middle, ring = q.ring, little = q.little }; c.left = c.right.Copy(true); EditorUtility.SetDirty(b); h.gameObject.AddComponent<BSHeldEvents>(); return h.gameObject;
    }
    // a thing to carry: still until somebody takes it, back in its place a while after they let go. The app holds it still at rest (kinematicIfNotOwned);
    // Play mode without local multiplayer does not, there the sticks fall off their rack
    static (Transform root, GameObject handle) Carried(Transform p, string n, JToken at, float mass, string grip, Action<Transform> collider) {
        var t = G(p, n, P(at["position"])); t.localRotation = Quaternion.Euler(0, (float)at["rotY"], 0); Id(t); var b = t.gameObject.AddComponent<Rigidbody>(); b.mass = mass; b.interpolation = RigidbodyInterpolation.Interpolate; b.linearDamping = .2f; b.angularDamping = .6f; t.gameObject.AddComponent<BSWorldObject>();
        Set(t.gameObject.AddComponent<BSSyncedObject>(), ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", true), ("takeOwnershipOnProximity", false), ("takeFromHand", true), ("kinematicIfNotOwned", true), ("resetAfterSeconds", 14f));
        return (t, Handle(t, "Handle" + n.Substring(3), grip, collider));
    }
    // A thing there is always another one of: whoever takes it gets a copy of their own, seen by all, and the first stays where it is. A copy let go of is gone
    // after so many seconds. Its handle is a trigger, so that a shelf full of them doesn't push itself apart; then weight and inertia have to be given by hand.
    static (Transform root, GameObject handle, Rigidbody body) Spawned(Transform p, string n, Vector3 at, Quaternion turn, float mass, int most, float back, string grip, Action<Transform> collider) {
        var t = G(p, n, at); t.localRotation = turn; Id(t); var b = t.gameObject.AddComponent<Rigidbody>(); b.mass = mass; b.interpolation = RigidbodyInterpolation.Interpolate; b.linearDamping = .1f; b.angularDamping = .6f; b.automaticCenterOfMass = false; b.centerOfMass = Grips[grip].at; b.automaticInertiaTensor = false; b.inertiaTensor = Vector3.one * mass * .003f; b.isKinematic = true; t.gameObject.AddComponent<BSWorldObject>();
        Set(t.gameObject.AddComponent<BSSyncedObject>(), ("syncPosition", true), ("syncRotation", true), ("takeOwnershipOnCollision", false), ("takeOwnershipOnGrab", true), ("takeOwnershipOnProximity", false), ("takeFromHand", false), ("kinematicIfNotOwned", true), ("resetAfterSeconds", back));
        Set(t.gameObject.AddComponent<BSSpawnerObject>(), ("maxSpawned", most), ("forceKinematic", true)); return (t, Handle(t, "Handle" + n, grip, collider), b);
    }

    public static string HutPlay() {
        PlayImport(); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        foreach (var o in s.GetRootGameObjects().Where(o => o.name == "HutPlay").ToArray()) UnityEngine.Object.DestroyImmediate(o); var root = new GameObject("HutPlay").transform; root.position = Hub;
        play = JObject.Parse(File.ReadAllText(HP + "hut_play.json")); hubj = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json")); var src = AssetDatabase.LoadAssetAtPath<GameObject>(HP + "HutPlay.fbx"); shapes = src.GetComponentsInChildren<MeshFilter>().ToDictionary(f => f.sharedMesh.name, f => (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix));
        inside = PlayMat("HutPlayIn", false); outdoors = PlayMat("HutPlayOut", true); burns = AlpBuild.Mat(HP, "HutPlayFire", "Alpspace/HutFire", ("_MainTex", HP + "PlayFlames.png")); var paper = AlpBuild.Mat(HP, "Confetti", "Alpspace/Confetti"); Color ink = new Color(1, .96f, .86f); Vector3 Point(string n) => P(play["points"][n]);
        GameObject Fx(Transform p, string n, Mesh m, Vector3 at) { var t = G(p, n, at); Dress(t.gameObject, m, burns); return t.gameObject; }
        var small = new Bounds(new Vector3(0, .2f, 0), Vector3.one * .9f);

        // the old look of the hut's corner goes: one big invisible box that switched the music, words hanging in the air
        foreach (var n in new[] { "AL_Radio", "AL_RadioText" }) foreach (var t in s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).Where(t => t.name == n).ToArray()) UnityEngine.Object.DestroyImmediate(t.gameObject);

        // ---- jukebox ----
        { var j = G(root, "Jukebox", Vector3.zero); var up = Point("desk"); var turn = Quaternion.FromToRotation(Vector3.up, up); var links = new List<(string, object)>(); var keys = new List<MeshRenderer>();
          foreach (var n in new[] { "Next", "Quieter", "Louder" }) {
              var t = G(j, "AL_Juke" + n, P(Piece("PlayButton" + n)["places"][0]["position"]), 5); t.localRotation = turn; Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, .02f, 0); c.size = new Vector3(.18f, .09f, .19f);
              var look = Shape(t, "Look", "PlayButton" + n, inside, Vector3.zero); look.localRotation = Quaternion.Inverse(turn); var down = new AnimationCurve(new Keyframe(0, 0), new Keyframe(.06f, -.015f), new Keyframe(.14f, -.015f), new Keyframe(.30f, 0)); links.Add((n, Moves(t.gameObject, "Press", ("Look", "localPosition.y", down)))); keys.AddRange(look.GetComponentsInChildren<MeshRenderer>(true));
          }
          links.Add(("Out", Voice(j, "Out", P(Piece("PlayButtonQuieter")["places"][0]["position"]), 8, .7f))); links.Add(("Click", Clip("Click"))); links.Add(("Loud", 0f)); Run(j.gameObject, "Jukebox", JukeGraph, links.ToArray());
          keys.AddRange(Sleeve(j, inside)); Tube(j); AlpBuild.DetailIn(j.gameObject, P(Piece("PlayButtonQuieter")["places"][0]["position"]), 11, keys.ToArray(), null); // nobody reads or presses it from the other end of the room
          var d = G(root, "AL_Deck", Vector3.zero); Id(d); var pair = new[] { -1f, 1f }.Select(p => { var a = G(d, p < 0 ? "Left" : "Right", Vector3.zero).gameObject.AddComponent<AudioSource>(); a.playOnAwake = false; a.spatialBlend = 0; a.panStereo = p; a.volume = 0; return a; }).ToArray(); // the mp3 songs; everywhere the same, so they go on while riding
          var st = d.gameObject.AddComponent<BSAudioStream>(); { var so = new SerializedObject(st); so.FindProperty("playOnEnable").boolValue = false; var ch = so.FindProperty("channels"); for (int i = 0; i < ch.arraySize; i++) { var e = ch.GetArrayElementAtIndex(i); int role = e.FindPropertyRelative("role").intValue; if (role < 2) e.FindPropertyRelative("source").objectReferenceValue = pair[role]; } so.ApplyModifiedPropertiesWithoutUndo(); }
          Run(d.gameObject, "Deck", DeckGraph, ("Left", pair[0]), ("Right", pair[1]), ("Gain", 0f), ("Volume", 1f), ("From", 0f), ("Target", 0f), ("Began", 0f), ("Seconds", 0f), ("Serial", ""), ("Busy", 0f));
          // the same once more for the rides, which also waits for the start and keeps time
          var rd = G(root, "AL_RideDeck", Vector3.zero); Id(rd); var duo = new[] { -1f, 1f }.Select(p => { var a = G(rd, p < 0 ? "Left" : "Right", Vector3.zero).gameObject.AddComponent<AudioSource>(); a.playOnAwake = false; a.spatialBlend = 0; a.panStereo = p; a.volume = 0; return a; }).ToArray();
          var rs = rd.gameObject.AddComponent<BSAudioStream>(); { var so = new SerializedObject(rs); so.FindProperty("playOnEnable").boolValue = false; var ch = so.FindProperty("channels"); for (int i = 0; i < ch.arraySize; i++) { var e = ch.GetArrayElementAtIndex(i); int role = e.FindPropertyRelative("role").intValue; if (role < 2) e.FindPropertyRelative("source").objectReferenceValue = duo[role]; } so.ApplyModifiedPropertiesWithoutUndo(); }
          Run(rd.gameObject, "RideDeck", RideDeckGraph, ("Left", duo[0]), ("Right", duo[1]), ("Gain", 0f), ("Volume", 1f), ("From", 0f), ("Target", 0f), ("Began", 0f), ("Seconds", 0f), ("Serial", ""), ("Busy", 0f), ("Armed", 0f), ("Held", 0f), ("At", -1f), ("Open", 0f), ("Miss", 0f), ("Chase", 0f));
          // the room's clock for the page and for the things in the ice
          var ck = G(root, "AL_Clock", Vector3.zero); Id(ck); Run(ck.gameObject, "Clock", ClockGraph, ("Was", -99999f), ("Next", 0f)); }

        // ---- curling ----
        { var t = G(root, "AL_Curl", Point("spot"), 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(-.03f, .07f, 0); c.size = new Vector3(.88f, .20f, .74f); var links = new List<(string, object)>();
          for (int i = 0; i < 8; i++) { var q = Shape(t, "Stone" + i, i < 4 ? "PlayStoneRed" : "PlayStoneBlue", inside, new Vector3(-.18f - .15f * (i & 1), 0, (i < 4 ? -1 : 1) * (.13f + .125f * ((i & 3) >> 1)))); q.localRotation = Quaternion.Euler(0, 37 * i, 0); links.Add(("S" + i, q)); foreach (var (k, v) in new (string, object)[] { ("p", Vector3.zero), ("v", Vector3.zero), ("l", 0f), ("t", 0f), ("on", 0f) }) links.Add(("S" + i + k, v)); }
          var arrow = Shape(t, "Arrow", "PlayArrow", inside, Vector3.zero); arrow.gameObject.SetActive(false); links.AddRange(new (string, object)[] { ("Arrow", arrow), ("ArrowO", arrow.gameObject), ("Aim", 0f), ("Way", 0f), ("Push", .5f), ("Began", 0f), ("Busy", 0f), ("Out", Voice(t, "Out", new Vector3(1.4f, .1f, 0), 10)), ("Knock", Clip("HutKnock")), ("Slide", Clip("HutSlide")), ("Win", Clip("Medal")), ("Click", Clip("Click")), ("No", Clip("Miss")) });
          Run(t.gameObject, "Curling", CurlGraph, links.ToArray());
          var slate = Quaternion.LookRotation(new Vector3(Mathf.Cos(8 * Mathf.Deg2Rad), -Mathf.Sin(8 * Mathf.Deg2Rad), 0)); Words(root, "AL_CurlScore", P(play["points"]["score"][0]) - slate * Vector3.forward * .019f, .86f, ink, new Vector2(.64f, .32f)).localRotation = slate; }

        Transform Hand(string n) => s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).FirstOrDefault(q => q.name == n) ?? throw new Exception("no " + n);
        // ---- bell, gong, fire, podium ----
        { var toys = G(root, "Toys", Vector3.zero); var links = new List<(string, object)>(); Vector3 At0(string n) => P(Piece(n)["places"][0]["position"]);
          Transform Press(string n, Vector3 at, Vector3 centre, Vector3 size) { var t = G(toys, "AL_" + n, at, 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = centre; c.size = size; return t; }
          Quaternion Turned(string n) => Quaternion.Euler(0, (float)Piece(n)["places"][0]["rotY"], 0);
          var bell = Press("Bell", At0("PlayBell"), new Vector3(0, -.62f, 0), new Vector3(.44f, 1.25f, .44f)); bell.localRotation = Turned("PlayBell"); var hang = Shape(bell, "Hang", "PlayBell", outdoors, Vector3.zero); var cord = Shape(bell, "Rope", "PlayBellRope", outdoors, At0("PlayBellRope") - At0("PlayBell"));
          AlpBuild.DetailIn(cord.gameObject, new Vector3(0, -.5f, 0), 15, cord.GetComponentsInChildren<MeshRenderer>(true), null);
          links.Add(("Bell", Moves(bell.gameObject, "BellSwing", ("Hang", "localEulerAngles.x", Swing(26, 4.2f, 5)), ("Rope", "localEulerAngles.x", Swing(9, 4.2f, 5, .05f)), ("Rope", "localEulerAngles.z", Swing(5, 3.6f, 4)))));
          var gong = Press("Gong", At0("PlayGong"), new Vector3(0, -.42f, 0), new Vector3(.74f, .80f, .30f)); gong.localRotation = Turned("PlayGong"); var disc = Shape(gong, "Hang", "PlayGong", outdoors, Vector3.zero); links.Add(("Gong", Moves(gong.gameObject, "GongSwing", ("Hang", "localEulerAngles.x", Swing(13, 5f, 5)))));
          var fire = Point("fire"); var log = Press("Log", Point("logs"), new Vector3(0, .06f, 0), new Vector3(.62f, .42f, .62f)); var rnd = new System.Random(4); float R1(float a, float b) => a + (b - a) * (float)rnd.NextDouble();
          var cards = new List<(Vector3, float, float, float, float, float, int)> { (new Vector3(0, .5f, 0), 3.0f, 3.0f, .5f, .3f, .5f, 0) }; for (int i = 0; i < 4; i++) cards.Add((new Vector3(R1(-.16f, .16f), -.14f, R1(-.16f, .16f)), .52f, R1(.95f, 1.25f), 0, i / 4f, 1, i)); for (int i = 0; i < 16; i++) cards.Add((new Vector3(R1(-.35f, .35f), R1(.3f, 1.3f), R1(-.35f, .35f)), .014f, .022f, .25f, i / 16f, 1, 0));
          var flare = G(toys, "Flare", fire); var ff = Fx(flare, "Cards", Cards("Flare", new Bounds(new Vector3(0, .8f, 0), new Vector3(3, 4, 3)), cards.ToArray()), new Vector3(0, -60, 0)); var way = new AnimationCurve(new Keyframe(0, 0), new Keyframe(1.7f, -60)); AnimationUtility.SetKeyLeftTangentMode(way, 1, AnimationUtility.TangentMode.Constant); AnimationUtility.SetKeyRightTangentMode(way, 0, AnimationUtility.TangentMode.Constant); links.Add(("Flare", Moves(flare.gameObject, "Flare", ("Cards", "localPosition.y", way))));
          var stand = P(hubj["podium"][0]["position"]); stand.y = 0; var con = G(toys, "Confetti", stand); Dress(con.gameObject, Confetti(), paper); con.gameObject.SetActive(false); links.Add(("Confetti", con.gameObject));
          // snow globe on the side table: it hops up, tips over and back, the snow whirls and settles on the little hut
          { var at = At0("PlayGlobe"); var t = Press("Globe", at, new Vector3(0, .065f, 0), new Vector3(.15f, .16f, .15f)); var ball = Shape(t, "Ball", "PlayGlobe", inside, Vector3.zero); var clear = AlpBuild.Mat(HP, "HutGlobeGlass", "Alpspace/HutGlass"); clear.SetTexture("_Cube", AssetDatabase.LoadAssetAtPath<Cubemap>(HP + "PlayCube.exr")); clear.enableInstancing = true; EditorUtility.SetDirty(clear);
            AnimationCurve C(params float[] k) { var c = new AnimationCurve(); for (int i = 0; i < k.Length; i += 2) c.AddKey(new Keyframe(k[i], k[i + 1], 0, 0)); return c; }
            var curves = new List<(string, string, AnimationCurve)> { ("Ball", "localPosition.x", C(0, 0, 5.2f, 0)), ("Ball", "localPosition.y", C(0, 0, .18f, .07f, .75f, .07f, .98f, 0)), ("Ball", "localPosition.z", C(0, 0, 5.2f, 0)), ("Ball", "localEulerAngles.z", C(0, 0, .22f, 0, .34f, 38, .48f, -34, .62f, 22, .76f, -8, .9f, 0)) };
            for (int i = 0; i < 2; i++) { var mid = At0("PlayFlakes") - at; var hold = G(ball, "Snow" + i, mid); var f = Shape(hold, "Fall", i == 0 ? "PlayFlakes" : "PlayFlakes2", inside, new Vector3(0, -.0135f, 0)); f.localScale = new Vector3(.94f, .03f, .94f); var road = "Ball/Snow" + i + "/Fall"; float end = i == 0 ? 4.4f : 5.2f, turn = i == 0 ? 330 : -330;
              curves.AddRange(new[] { (road, "localPosition.x", C(0, 0, 5.2f, 0)), (road, "localPosition.z", C(0, 0, 5.2f, 0)), (road, "localPosition.y", C(0, -.0135f, .3f, -.0135f, .55f, 0, 1.4f, 0, end, -.0135f)), (road, "localScale.x", C(0, .94f, .3f, .94f, .55f, 1, 1.4f, 1, end, .94f)), (road, "localScale.z", C(0, .94f, .3f, .94f, .55f, 1, 1.4f, 1, end, .94f)), (road, "localScale.y", C(0, .03f, .3f, .03f, .55f, 1, 1.4f, 1, end, .03f)), (road, "localEulerAngles.y", C(0, 0, .3f, 0, end, turn)) }); }
            Shape(ball, "Glass", "PlayGlobeGlass", clear, Vector3.zero); links.Add(("Globe", Moves(t.gameObject, "GlobeShake", curves.ToArray()))); links.Add(("GlobeOut", Voice(toys, "GlobeOut", at + Vector3.up * .08f, 9))); links.Add(("GlobeC", Clip("HutGlobe"))); var near = AlpBuild.DetailIn(t.gameObject, new Vector3(0, .06f, 0), 4.5f, t.GetComponentsInChildren<MeshRenderer>(true), ball.Find("Body").GetComponents<MeshRenderer>()); var steps = near.GetLODs(); var (hub, wide) = (near.localReferencePoint, near.size); steps[1].screenRelativeTransitionHeight = .5f * 4.5f / 14; near.SetLODs(steps); near.localReferencePoint = hub; near.size = wide; /* SetLODs measures both anew */ } // flakes and glass only for who is near, nothing beyond 14 m
          // cuckoo clock: the pendulum always goes; a press opens the little door and the bird calls three times (the times of HutCuckoo.wav)
          { var bird = At0("PlayCuckoo"); var at = P(play["points"]["clock"]); var t = Press("Cuckoo", at, new Vector3(0, .02f, .06f), new Vector3(.36f, .56f, .24f)); var h0 = G(t, "BirdAt", bird - at); Shape(h0, "Bird", "PlayCuckoo", inside, Vector3.zero); var h1 = G(t, "DoorAt", At0("PlayShutter") - at); Shape(h1, "Door", "PlayShutter", inside, Vector3.zero); var h2 = G(t, "PendulumAt", At0("PlayPendulum") - at); Shape(h2, "Pendulum", "PlayPendulum", inside, Vector3.zero);
            AnimationCurve C(params float[] k) { var c = new AnimationCurve(); for (int i = 0; i < k.Length; i += 2) c.AddKey(new Keyframe(k[i], k[i + 1], 0, 0)); return c; }
            links.Add(("Cuckoo", Moves(h0.gameObject, "CuckooBird", ("Bird", "localPosition.x", C(0, 0, 3.6f, 0)), ("Bird", "localPosition.y", C(0, 0, 3.6f, 0)), ("Bird", "localPosition.z", C(0, 0, .12f, 0, .32f, .058f, 3.05f, .058f, 3.32f, 0)), ("Bird", "localEulerAngles.x", C(0, 0, .33f, 0, .42f, 24, .60f, 6, .72f, 18, 1.05f, 0, 1.33f, 0, 1.42f, 24, 1.60f, 6, 1.72f, 18, 2.05f, 0, 2.33f, 0, 2.42f, 24, 2.60f, 6, 2.72f, 18, 3.0f, 0)))));
            links.Add(("Shutter", Moves(h1.gameObject, "CuckooDoor", ("Door", "localEulerAngles.y", C(0, 0, .16f, -118, .24f, -108, 3.18f, -108, 3.45f, 0)))));
            var tick = Moves(h2.gameObject, "ClockTick", ("Pendulum", "localEulerAngles.z", C(0, -9, .5f, 9, 1, -9))); tick.clip.wrapMode = WrapMode.Loop; EditorUtility.SetDirty(tick.clip); tick.wrapMode = WrapMode.Loop; tick.playAutomatically = true; tick.cullingType = AnimationCullingType.BasedOnRenderers;
            links.Add(("CuckooOut", Voice(toys, "CuckooOut", at, 16))); links.Add(("CuckooC", Clip("HutCuckoo"))); AlpBuild.DetailIn(t.gameObject, Vector3.zero, 14, t.GetComponentsInChildren<MeshRenderer>(true), null); }
          // the dog by the fire and the kettle on it: where they are says the hut (cosy.json, tools/hub_cosy.py)
          { var cosy = File.Exists("Assets/Alpspace/Hub/cosy.json") ? JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/cosy.json")) : new JObject();
            if (cosy["dog"] is JObject d) { var at = P(d["at"]); var size = P(d["size"]); size.y = .62f; /* with its head up */ var dog = Press("Dog", at, Vector3.up * size.y / 2, size); dog.localRotation = Quaternion.Euler(0, (float)(d["yaw"] ?? 0f), 0);
                var own = new List<(string, object)> { ("Me", dog), ("Out", Voice(toys, "DogOut", at + Vector3.up * .3f, 12)), ("L", Hand("AL_HandL")), ("R", Hand("AL_HandR")), ("Wake", Clip("HutDog")), ("Thump", Clip("HutDogThump")), ("Purr", Clip("HutDogPurr")), ("Sneeze", Clip("HutDogSneeze")), ("Chomp", Clip("HutDogChomp")), ("AtL", Vector3.zero), ("AtR", Vector3.zero), ("Spot", Vector3.zero), ("Felt", -99f), ("Sneezed", -99f) };
                own.AddRange(new[] { "Kind", "Up", "Joy", "To", "Amp", "Beat", "Hum", "Way", "Said", "Deep" }.Select(n => (n, (object)0f))); Run(dog.gameObject, "Dog", DogGraph, own.ToArray()); }
            if (cosy["kettle"] is JObject q) { var at = P(q["at"]); Press("Kettle", at, Vector3.up * .1f, new Vector3(.34f, .34f, .34f)); var puff = G(toys, "Whistle", P(q["spout"] ?? q["at"]));
                var jets = new List<(Vector3, float, float, float, float, float, int)>(); for (int i = 0; i < 9; i++) jets.Add((new Vector3(R1(-.02f, .02f), .03f + .02f * i, R1(-.02f, .02f)), .07f + .012f * i, .10f + .016f * i, 1, i / 9f, .34f, 0)); Fx(puff, "Cards", Cards("Whistle", new Bounds(new Vector3(0, .3f, 0), new Vector3(1, 1.4f, 1)), jets.ToArray()), new Vector3(0, -60, 0));
                var on = new AnimationCurve(new Keyframe(0, -60), new Keyframe(.25f, 0), new Keyframe(2.9f, -60)); for (int i = 0; i < 3; i++) AnimationUtility.SetKeyRightTangentMode(on, i, AnimationUtility.TangentMode.Constant); links.Add(("Kettle", Moves(puff.gameObject, "Whistle", ("Cards", "localPosition.y", on)))); links.Add(("KettleOut", Voice(toys, "KettleOut", at + Vector3.up * .2f, 12))); links.Add(("KettleC", Clip("HutKettle"))); } else foreach (var n in new[] { "Kettle", "KettleOut", "KettleC" }) links.Add((n, null)); }
          links.AddRange(new (string, object)[] { ("BellOut", Voice(toys, "BellOut", At0("PlayBell"), 45)), ("GongOut", Voice(toys, "GongOut", At0("PlayGong"), 45)), ("FireOut", Voice(toys, "FireOut", fire, 14)), ("PodiumOut", Voice(toys, "PodiumOut", stand + Vector3.up * 2, 40)), ("BellC", Clip("HutBell")), ("GongC", Clip("HutGong")), ("FlareC", Clip("HutFlare")), ("CheerC", Clip("HutCheer")) });
          Run(toys.gameObject, "Toys", ToyGraph, links.ToArray());

          // ---- marshmallows ----
          var burn = Cards("Burn", small, (new Vector3(0, -.012f, 0), .085f, .15f, 0, .2f, 1.1f, 1), (new Vector3(.01f, -.01f, .01f), .06f, .11f, 0, .7f, 1, 3), (new Vector3(0, .03f, 0), .34f, .34f, .5f, .3f, .45f, 0), (new Vector3(0, .05f, 0), .006f, .010f, .25f, .1f, 1, 0), (new Vector3(.01f, .05f, 0), .006f, .010f, .25f, .6f, 1, 0)); int k = 0; var f0 = fire + Vector3.up * .28f;
          foreach (var at in Piece("PlayStick")["places"]) { var id = "Stick" + k++; var (t, h) = Carried(root, "AL_" + id, at, .12f, "stick", q => { var c = q.gameObject.AddComponent<CapsuleCollider>(); c.direction = 2; c.center = new Vector3(0, 0, .06f); c.radius = .022f; c.height = .40f; c.excludeLayers = 1 << 20; /* sticks don't push each other */ });
              var knob = G(t, "Knob", new Vector3(.80f, 0, 0), 20).gameObject.AddComponent<SphereCollider>(); knob.radius = .02f; knob.excludeLayers = 1 << 20; Shape(t, "Look", "PlayStick", outdoors, Vector3.zero); var tip = G(t, "Tip", new Vector3(.832f, .002f, 0)); var l = new List<(string, object)> { ("Handle", h), ("Tip", tip) };
              for (int i = 0; i < 4; i++) { var m = Shape(tip, "Mallow" + i, "PlayMallow" + i, outdoors, Vector3.zero); m.gameObject.SetActive(i == 0); l.Add(("M" + i, m.gameObject)); } var b = Fx(tip, "Burn", burn, Vector3.zero); b.SetActive(false);
              l.AddRange(new (string, object)[] { ("Burn", b), ("Fire", Hub + f0), ("Dog", root.Find("Toys/AL_Dog").gameObject), ("Held", 0f), ("Heat", 0f), ("Away", 0f), ("Stage", 0f), ("Said", 0f), ("Out", Voice(tip, "Out", Vector3.zero, 9)), ("Sizzle", Voice(tip, "Sizzle", Vector3.zero, 6, 0, "HutSizzleLoop")), ("Toast", Clip("HutToast")), ("Flare", Clip("HutFlare")), ("Munch", Clip("HutMunch")) }); Run(t.gameObject, id, g => StickGraph(g, id), l.ToArray()); AlpBuild.DetailIn(t.gameObject, Vector3.zero, 14, t.GetComponentsInChildren<MeshRenderer>(true), null); }

          // ---- cocoa ----
          var steam = Cards("Steam", small, (new Vector3(0, .02f, 0), .05f, .08f, 1, .1f, .26f, 0), (new Vector3(.01f, .04f, .01f), .06f, .09f, 1, .45f, .22f, 0), (new Vector3(-.01f, .06f, 0), .07f, .10f, 1, .8f, .18f, 0)); var tap = Point("tap"); var stream = Shape(root, "Stream", "PlayPour", inside, tap + new Vector3(0, .094f, 0)); stream.gameObject.SetActive(false); k = 0;
          foreach (var at in Piece("PlayMug")["places"]) { var id = "Mug" + k++; var (t, h) = Carried(root, "AL_" + id, at, .25f, "mug", q => { var c = q.gameObject.AddComponent<CapsuleCollider>(); c.radius = .045f; c.height = .094f; c.center = new Vector3(0, .001f, 0); });
              Shape(t, "Look", "PlayMug", inside, Vector3.zero); var co = Shape(t, "Cocoa", "PlayCocoa", inside, new Vector3(0, .074f, 0)); var fl = Shape(t, "Float", "PlayMallow0", inside, new Vector3(.010f, .080f, .004f)); fl.localRotation = Quaternion.Euler(12, 40, 80); var stm = Fx(t, "Steam", steam, new Vector3(0, .09f, 0)); foreach (var o in new[] { co.gameObject, fl.gameObject, stm }) o.SetActive(false);
              Run(t.gameObject, id, g => MugGraph(g, id), ("Handle", h), ("Me", t), ("Cocoa", co.gameObject), ("Float", fl.gameObject), ("Steam", stm), ("Stream", stream.gameObject), ("Tap", Hub + tap), ("Bowl", Hub + Point("mallows")), ("Held", 0f), ("Stage", 0f), ("Said", 0f), ("Wait", 0f), ("Pouring", 0f), ("Out", Voice(t, "Out", Vector3.zero, 7)), ("Pour", Clip("HutPour")), ("Plop", Clip("HutPlop")), ("Sip", Clip("HutSip")));
              AlpBuild.DetailIn(t.gameObject, Vector3.zero, 14, t.GetComponentsInChildren<MeshRenderer>(true), null); } }

        // ---- podium: places, floors, names ----
        { var pod = G(root, "Podium", Vector3.zero); var mid = P(hubj["podium"][0]["position"]); var into = P(hubj["podium"][0]["forward"]); pod.localPosition = new Vector3(mid.x, 0, mid.z); pod.localRotation = Quaternion.LookRotation(into) * Quaternion.Euler(0, 90, 0); // built looking down -x
          foreach (var q in hubj["podium"]) { int n = (int)q["place"]; var t = G(pod, "Podium" + n, Quaternion.Inverse(pod.localRotation) * (P(q["position"]) - pod.localPosition)); t.localRotation = Quaternion.LookRotation(Vector3.left); var box = G(pod, "Step" + n, new Vector3(t.localPosition.x, t.localPosition.y / 2, t.localPosition.z)).gameObject.AddComponent<BoxCollider>(); box.size = n > 3 ? new Vector3(.58f, t.localPosition.y, .58f) : new Vector3(.98f, t.localPosition.y, n == 1 ? 1.00f : .96f);
              var at = n > 3 ? new Vector3(t.localPosition.x + .46f - .035f - .021f, .812f, t.localPosition.z - .065f) : new Vector3(.72f - .023f, 2.692f + (n == 1 ? .10f : -.02f), t.localPosition.z);
              Words(pod, "AL_PodiumName" + n, at, n > 3 ? .78f : 1.0f, ink, n > 3 ? new Vector2(.50f, .15f) : new Vector2(.80f, .18f)).localRotation = Quaternion.LookRotation(Vector3.right); }
          foreach (var a in new[] { -1, 1 }) { var post = G(pod, "Post", new Vector3(.82f, 1.6f, a * 1.62f)).gameObject.AddComponent<BoxCollider>(); post.size = new Vector3(.22f, 3.2f, .22f); }
          AlpBuild.DetailIn(pod.gameObject, new Vector3(0, 1.5f, 0), 24, pod.GetComponentsInChildren<MeshRenderer>(true), null); }
        Chalk(root, ink); // drawing on the two boards: tools/ChalkBuild.cs
        HoloCards(root); // the card game at the round table: tools/CardBuild.cs
        int seats = SeatsIn(root); // tools/SeatBuild.cs
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return "hut play built: " + seats + " seats, " + root.GetComponentsInChildren<BSObjectId>(true).Length + " page objects, " + root.GetComponentsInChildren<BSSyncedObject>(true).Length + " synced, " + root.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.GetComponent<MeshFilter>() && r.GetComponent<MeshFilter>().sharedMesh).Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3) + " triangles in all, scene saved";
    }
}
