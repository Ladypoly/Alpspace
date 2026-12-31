using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using UV = Unity.VisualScripting;

// The misted windows of the cable car, to be drawn on with a finger. One mesh covers every pane from inside and takes the place of Cabin_Frost, so nothing is drawn on top of it.
// The drawing is a sheet unrolled round the car (PaneSheet.asset, a texture that paints itself with AlpPaneSheet.shader): lines, the drops running out of them, and the mist coming back.
// The graph of AL_Panes finds the fingertip or the pointer on the glass and hands the shader four pieces of line a frame: 0 and 1 are the player's own hands, 2 and 3 what the friends draw.
// Only the window at the front and the two in the doors can be drawn on, not those above the benches (window.ts drops such lines too). A finger draws from PaneDraw before the glass on; from PaneSee on a dot shows where.
// The page's side: page/src/window.ts. The sheet's measures stand here, in window.ts and in both shaders. MistPlace() puts it into the travelling car; run it again after the hands (RideBuild) were built anew.
public static partial class RideBuild {
    // the glass: a rectangle with round corners. PaneX, PaneZ: middle of a corner's circle; PaneR: its radius at the glass
    const float PaneX = .95f, PaneZ = 1.70f, PaneR = .606f, PaneDoor = 2.385f, PaneLow = .80f, PaneHigh = 1.28f;
    static readonly float PaneQ = PaneZ + PaneR * Mathf.PI / 2 + PaneX; // a quarter of the way round
    const float PaneEnd = .87f, PaneDraw = .08f, PaneKeep = .10f, PaneSee = .14f, PaneReach = .60f; // half the width that can be drawn on; metres before the glass: a line starts, a line ends, the dot begins to show; and how far the finger one sees may trail behind the hand, where an avatar has short arms
    // The end of the index finger comes from the avatar's own bones, so it is right for every hand and however far the finger is bent. Until those are found: a straight finger of the SDK's hand (GripHandPose), right hand, from the wrist: fingers along z, palm towards -x
    static readonly Vector3 PaneTip = new Vector3(-.007f, .051f, .192f);

    /// how far round the car a place at the glass is, in metres, from the middle of the doors
    static float PaneRound(float x, float z) {
        float ax = Mathf.Abs(x), az = Mathf.Abs(z), s = Mathf.Min(az, PaneZ) + PaneR * Mathf.Atan2(Mathf.Max(az - PaneZ, 0), Mathf.Max(ax - PaneX, 0)) + PaneX - Mathf.Min(ax, PaneX), q = z > 0 ? s : -s;
        return x > 0 ? PaneQ + q : 3 * PaneQ - q;
    }
    // the car's plan as gondola_kit.Outline has it: the same corners, so the panes sit exactly in the frames
    static (Vector2[] p, Vector2[] n) PanePlan() {
        const float w = 1.5f, l = 2.25f, r = .55f; float a0 = l - r, cx = w - r; var p = new List<Vector2>(); var n = new List<Vector2>(); void Add(float x, float z, float nx, float nz) { p.Add(new Vector2(x, z)); n.Add(new Vector2(nx, nz)); }
        void Arc(float x, float z, float from) { for (int k = 0; k < 6; k++) { float u = (from + 15 * k) * Mathf.Deg2Rad; Add(x + r * Mathf.Cos(u), z + r * Mathf.Sin(u), Mathf.Cos(u), Mathf.Sin(u)); } }
        for (int k = 0; k < 3; k++) Add(w, -a0 + 2 * a0 * k / 3, 1, 0); Arc(cx, a0, 0); Add(cx, l, 0, 1); Arc(-cx, a0, 90); for (int k = 0; k < 3; k++) Add(-w, a0 - 2 * a0 * k / 3, -1, 0); Arc(-cx, -a0, 180); foreach (var x in new[] { -cx, -.87f, .87f }) Add(x, -l, 0, -1); Arc(cx, -a0, 270);
        return (p.ToArray(), n.ToArray());
    }
    /// what: 0 everything, 1 the pane of the right door, 2 that of the left one, 3 all but the doors, 4 those that can be drawn on: the front and both doors
    static Mesh PaneMesh(string name, int what) {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var side = new List<Vector2>(); var tri = new List<int>(); const float under = .008f; // so far the mist reaches under the rubber
        void Strip(List<(Vector2 at, float from)> row, float width, float lo, float hi) { // from: metres along from the visible edge
            int e = v.Count; foreach (var (at, from) in row) foreach (var y in new[] { lo, hi }) { v.Add(new Vector3(at.x, y, at.y)); uv.Add(new Vector2(PaneRound(at.x, at.y) / (4 * PaneQ), (y - PaneLow) / PaneHigh)); side.Add(new Vector2(from, width - from)); }
            for (int i = 0; i + 1 < row.Count; i++) { int a = e + i * 2; var t = new[] { a, a + 1, a + 2, a + 2, a + 1, a + 3 }; var c = Vector3.Cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]); if (Vector3.Dot(c, new Vector3(0, v[a].y, 0) - v[a]) < 0) t = new[] { a, a + 2, a + 1, a + 1, a + 2, a + 3 }; tri.AddRange(t); } // facing the riders: the pointer's ray meets this side only
        }
        if (what == 0 || what == 3 || what == 4) {
            var (p, n) = PanePlan(); int N = p.Length; var run = new float[N + 1]; for (int i = 0; i < N; i++) run[i + 1] = run[i] + Vector2.Distance(p[i], p[(i + 1) % N]);
            Vector2 At(int k, float f) { var c = Vector2.Lerp(n[k % N], n[(k + 1) % N], f); float m = c.magnitude; c /= m; if (f > 0 && f < 1) c /= Mathf.Max(m, .9f); return Vector2.Lerp(p[k % N], p[(k + 1) % N], f) + c * .056f; }
            foreach (var (a, b) in new[] { (0, 1), (1, 2), (2, 3), (3, 9), (9, 10), (10, 16), (16, 17), (17, 18), (18, 19), (19, 26), (27, 34) }) {
                if (what == 4 && a != 9) continue;
                float s0 = run[a] + .088f, s1 = run[b] - .088f; var at = new List<float> { s0 - under }; for (int k = a + 1; k < b; k++) if (run[k] > s0 + .01f && run[k] < s1 - .01f) at.Add(run[k]); at.Add(s1 + under);
                Strip(at.Select(s => { int k = a; while (k + 1 < b && run[k + 1] <= s + 1e-5f) k++; float f = Mathf.Clamp01((s - run[k]) / (run[k + 1] - run[k])); return (At(k, f < 1e-3f ? 0 : f), s - s0); }).ToList(), s1 - s0, .876f, 2.010f);
            }
        }
        foreach (int s in new[] { 1, -1 }) if (what == 0 || what == 4 || what == (s > 0 ? 1 : 2)) Strip(new List<(Vector2, float)> { (new Vector2(s * (.105f - under), -PaneDoor), -under), (new Vector2(s * (.780f + under), -PaneDoor), .675f + under) }, .675f, .852f, 2.011f);
        var path = C + name + ".asset"; var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !mesh; if (made) mesh = new Mesh(); mesh.Clear(); mesh.name = name; mesh.SetVertices(v); mesh.SetUVs(0, uv); mesh.SetUVs(1, side); mesh.SetTriangles(tri, 0); mesh.RecalculateNormals(); mesh.RecalculateBounds(); if (made) AssetDatabase.CreateAsset(mesh, path); EditorUtility.SetDirty(mesh); return mesh;
    }
    static Material PaneMat() {
        var own = AlpBuild.Mat(C, "PaneSheet", "Alpspace/PaneSheet"); var path = C + "PaneSheet.asset"; var t = AssetDatabase.LoadAssetAtPath<CustomRenderTexture>(path);
        if (!t) { t = new CustomRenderTexture(2048, 192, RenderTextureFormat.RG16, RenderTextureReadWrite.Linear); AssetDatabase.CreateAsset(t, path); }
        t.name = "PaneSheet"; t.material = own; t.shaderPass = 0; t.doubleBuffered = true; t.updateMode = CustomRenderTextureUpdateMode.Realtime; t.updatePeriod = 0; t.initializationMode = CustomRenderTextureUpdateMode.OnLoad; t.initializationSource = CustomRenderTextureInitializationSource.TextureAndColor; t.initializationTexture = null; t.initializationColor = Color.clear;
        if (t.useMipMap) { t.Release(); t.useMipMap = false; } t.wrapMode = TextureWrapMode.Clamp; t.filterMode = FilterMode.Bilinear; t.anisoLevel = 0; EditorUtility.SetDirty(t);
        var m = AlpBuild.Mat(C, "Pane", "Alpspace/MistPane", ("_Clouds", C + "Noise.png")); m.SetTexture("_Lines", t); m.SetFloat("_Thick", .60f); EditorUtility.SetDirty(m); return m;
    }
    static MeshRenderer PaneShow(Transform p, string n, Mesh mesh) {
        var t = G(p, n, Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = PaneMat(); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r;
    }
    /// the same mist for a car that stands, in place of its Cabin_Frost: a drawing made on the way stays on it for a moment. car, right, left: unscaled frames of the cabin; the door panes hang on the leaves
    static MeshRenderer MistStanding(Transform car, Transform right = null, Transform left = null) {
        var all = PaneMesh("PanesFixed", 3); if (right) PaneShow(right, "PaneRight", PaneMesh("PaneRight", 1)); if (left) PaneShow(left, "PaneLeft", PaneMesh("PaneLeft", 2)); return PaneShow(car, "Panes", all);
    }

    static void PaneGraph(G g) {
        Type T = typeof(Transform), V3 = typeof(Vector3), V4 = typeof(Vector4), F = typeof(float), S = typeof(string), Sh = typeof(Shader), Mf = typeof(Mathf), A = typeof(AudioSource); X K(object o) => new X(o);
        X Max(X a, X b) => g.F(Mf, "Max", new[] { F, F }, a, b); X Now() => g.Get(null, typeof(Time), "time"); X Dt() => g.Get(null, typeof(Time), "deltaTime");
        void Vec(string name, X a, X b, X c, X d) => g.Call(null, Sh, "SetGlobalVector", new[] { S, V4 }, K(name), g.F(V4, ".ctor", new[] { F, F, F, F }, a, b, c, d)); void Off(int slot) => Vec("_AlpPane" + slot, -9f, -9f, -9f, -9f);
        X Apart(X a, X b) => g.F(Mf, "Sqrt", new[] { F }, a * a + b * b);
        // a place in the world becomes U, H (metres round the car and up from the sill) and D (metres still to go to the glass, 9 beside the windows that can be drawn on). The glass at both ends is flat
        void Map(X world) {
            var p = g.Let(g.Fn(g.V("Car"), T, "InverseTransformPoint", new[] { V3 }, world)); var x = g.Let(g.Get(p, V3, "x")); var z = g.Let(g.Get(p, V3, "z"));
            g.Set("U", g.Pick(z > 0f, 2 * PaneQ - x, g.Pick(x > 0f, x, x + 4 * PaneQ))); g.Set("H", g.Get(p, V3, "y") - PaneLow); g.Set("D", g.Pick(g.Abs(x) < PaneEnd, g.Pick(z > 0f, PaneZ + PaneR - z, z + PaneDoor), 9f));
        }
        void Dot(int h, X strength) => Vec("_AlpPaneDot" + h, g.V("U"), g.V("H"), strength, 0f);
        X Count(X list) { var u = g.Add(new CountItems()); g.Wire(u.collection, list); return new X(u.count); }
        X Item(X list, X i) { var u = g.Add(new GetListItem()); g.Wire(u.list, list); g.Wire(u.index, i); return new X(u.item); }
        // the player's own avatar, reached from the hand: whoever stands within reach of it and has their wrist there. Asked once a second until the finger is found
        void FindFinger(int h) {
            string n = h.ToString(); var hand = g.Let(g.Get(g.V(h == 0 ? "L" : "R"), T, "position")); var near = g.Let(g.F(typeof(Physics), "OverlapSphere", new[] { V3, F }, hand, .15f)); g.Set("Seek" + n, 0f); g.Set("Best", PaneReach);
            g.Loop(Count(near), i => { var c = g.Let(Item(near, i)); g.If((g.V("Seek" + n) < .5f) & g.Fn(c, typeof(Component), "CompareTag", new[] { S }, K(h == 0 ? "BSLocalCharacterLeftHand" : "BSLocalCharacterRightHand")), () => {
                g.Set("Seek" + n, 1f); var all = g.Let(g.Fn(g.Get(g.Get(c, typeof(Component), "transform"), T, "root"), T, "GetComponentsInChildren", new[] { typeof(Type) }, K(typeof(Animator))));
                g.Loop(Count(all), k => { var a = g.Let(Item(all, k)); g.If(g.Get(a, typeof(Animator), "isHuman"), () => {
                    X Bone(HumanBodyBones b) => g.Fn(a, typeof(Animator), "GetBoneTransform", new[] { typeof(HumanBodyBones) }, K(b)); var mid = g.Let(Bone(h == 0 ? HumanBodyBones.LeftIndexIntermediate : HumanBodyBones.RightIndexIntermediate)); var end = g.Let(Bone(h == 0 ? HumanBodyBones.LeftIndexDistal : HumanBodyBones.RightIndexDistal));
                    g.IfThere(mid, () => g.IfThere(end, () => g.If(g.Len(g.VSub(g.Get(end, T, "position"), hand)) < g.V("Best"), () => { g.Set("Best", g.Len(g.VSub(g.Get(end, T, "position"), hand))); g.Set("Mid" + n, mid); g.Set("End" + n, end); })));
                }); });
            }); });
        }
        void Say(int h, X u, X y) { g.Tell(g.Text("p:" + h + ":{0}:{1}:{2}", g.Int(g.V("New" + h)), g.Int(u * 1000f), g.Int(y * 1000f))); g.Set("New" + h, 0f); g.Set("At" + h, Now()); g.Set("SU" + h, u); g.Set("SH" + h, y); }
        void Lift(int h) => g.If(g.V("On" + h) > .5f, () => { g.Set("On" + h, 0f); g.If(Apart(g.V("LU" + h) - g.V("SU" + h), g.V("LH" + h) - g.V("SH" + h)) > .002f, () => Say(h, g.V("LU" + h), g.V("LH" + h))); Off(h); g.Tell(K("l:" + h)); });
        void Leave() => g.If(g.V("On") > .5f, () => {
            g.Set("On", 0f); g.Set("Lines", K("")); g.Set("Aim", 0f); g.Set("Run", 0f); for (int h = 0; h < 2; h++) { g.Set("On" + h, 0f); g.Set("Hold" + h, 0f); } for (int k = 0; k < 4; k++) Off(k);
            for (int h = 0; h < 2; h++) Dot(h, 0f); Vec("_AlpPaneClock", Now(), 0f, 0f, 0f); g.Call(null, Sh, "SetGlobalFloat", new[] { S, F }, K("_AlpPaneLeft"), Now()); g.Call(g.V("Squeak"), A, "Pause", Type.EmptyTypes);
        });
        // ---- the page: in or out of the car, trigger or mouse button held, headset or not, what the friends draw ----
        g.Hear("Pane:on", v => g.If(v > .5f, () => g.If(g.V("On") < .5f, () => { g.Set("On", 1f); g.Set("Since", Now()); for (int k = 0; k < 4; k++) Off(k); g.Call(null, Sh, "SetGlobalFloat", new[] { S, F }, K("_AlpPaneLeft"), 1000000f); }), Leave));
        for (int h = 0; h < 2; h++) { string n = "Hold" + h; g.Hear("Pane:hold" + h, v => g.Set(n, v)); } g.Hear("Pane:vr", v => g.Set("Vr", v));
        { var e = g.Add(new OnJsReturnValue()); e.defaultValues[e.id.key] = "Pane:lines"; g.On(e, e.trigger); var t = g.Let(g.Fn(new X(e.result), S, "Replace", new[] { S, S }, K("\""), K(""))); g.If((g.V("On") > .5f) & (g.Get(g.V("Lines"), S, "Length") < 6000f), () => g.Set("Lines", g.F(S, "Concat", new[] { S, S }, g.V("Lines"), t))); }
        g.Each<UV.OnDisable>(() => Leave());
        // ---- the pointer on the glass ----
        void Aimed(ValueOutput point, ValueOutput side) { Map(new X(point)); g.Set("AU", g.V("U")); g.Set("AH", g.V("H")); g.Set("AW", new X(point)); g.Set("Side", new X(side) + 0f); g.Set("Aim", g.Pick(g.V("D") < .5f, 1f, 0f)); }
        { var e = g.Add(new OnBSPointerEnter()); g.On(e, e.trigger); Aimed(e.point, e.handSide); } { var e = g.Add(new OnBSPointerMove()); g.On(e, e.trigger); Aimed(e.point, e.handSide); }
        { var e = g.Add(new OnBSPointerExit()); g.On(e, e.trigger); g.If(g.Abs(new X(e.handSide) - g.V("Side")) < .5f, () => g.Set("Aim", 0f)); }
        // ---- every frame, while riding ----
        g.Each<UV.Update>(() => g.If(g.V("On") > .5f, () => {
            var now = g.Let(Now()); var dt = g.Let(Dt()); Vec("_AlpPaneClock", now, dt, 1f, g.Pick(now - g.V("Since") < .12f, 1f, 0f)); g.Set("Fast", 0f);
            for (int i = 0; i < 2; i++) {
                int h = i; string n = i.ToString(); g.Set("T", 0f); g.Set("See", 0f);
                g.If(g.V("Vr") > .5f, () => {
                    g.Set("Tip", g.Fn(g.V(h == 0 ? "L" : "R"), T, "TransformPoint", new[] { V3 }, K(h == 0 ? new Vector3(-PaneTip.x, PaneTip.y, PaneTip.z) : PaneTip)));
                    g.IfThere(g.V("End" + n), () => { // the finger goes on past its last joint, by nine tenths of the bone before
                        var end = g.Let(g.Get(g.V("End" + n), T, "position")); g.If(g.Len(g.VSub(end, g.V("Tip"))) < PaneReach, () => g.IfThere(g.V("Mid" + n), () => g.Set("Tip", g.VAdd(end, g.VMul(g.VSub(end, g.Get(g.V("Mid" + n), T, "position")), .9f)))));
                    }, () => g.If(now - g.V("Asked" + n) > 1f, () => { g.Set("Asked" + n, now); FindFinger(h); }));
                    Map(g.V("Tip"));
                    g.If((g.V("D") < PaneSee) & (g.V("D") > -.30f) & (g.V("H") > .06f) & (g.V("H") < 1.22f), () => // a finger may go through the glass: nothing stops it there
                        g.If(g.V("D") < g.Pick(g.V("On" + n) > .5f, PaneKeep, PaneDraw), () => { g.Set("T", 1f); g.Set("Spot", g.V("Tip")); }, () => g.Set("See", g.Clamp((new X(PaneSee) - g.V("D")) / (PaneSee - PaneDraw), 0f, 1f))));
                });
                Dot(h, g.V("See"));
                g.If((g.V("T") < .5f) & (g.V("Hold" + n) > .5f) & (g.V("Aim") > .5f) & (g.Abs(g.V("Side") - (float)h) < .5f), () => { g.Set("T", 1f); g.Set("U", g.V("AU")); g.Set("H", g.V("AH")); g.Set("Spot", g.V("AW")); });
                g.If(g.V("T") > .5f, () => {
                    var u = g.Let(g.V("U")); var y = g.Let(g.V("H")); var way = g.Let(Apart(u - g.V("LU" + n), y - g.V("LH" + n)));
                    g.If((g.V("On" + n) < .5f) | (way > .35f), () => { g.Set("On" + n, 1f); g.Set("New" + n, 1f); g.Set("LU" + n, u); g.Set("LH" + n, y); g.Set("At" + n, 0f); }, () => g.Set("Fast", Max(g.V("Fast"), way / Max(dt, .001f))));
                    Vec("_AlpPane" + n, g.V("LU" + n), g.V("LH" + n), u, y); g.Set("LU" + n, u); g.Set("LH" + n, y);
                    g.If((now - g.V("At" + n) > .05f) & ((g.V("New" + n) > .5f) | (Apart(u - g.V("SU" + n), y - g.V("SH" + n)) > .004f)), () => Say(h, u, y));
                }, () => Lift(h));
            }
            // wet glass squeaks the faster the finger goes, and not at all when it rests
            var was = g.Let(g.V("Run")); g.Set("Run", g.Lerp(was, g.Clamp(g.V("Fast"), 0f, 1.2f), g.Clamp(dt * 14f, 0f, 1f)));
            g.If(g.V("Run") > .02f, () => { g.Put(g.V("SqueakT"), T, "position", g.V("Spot")); g.Put(g.V("Squeak"), A, "volume", g.Clamp(g.V("Run") * .55f, 0f, .34f)); g.Put(g.V("Squeak"), A, "pitch", g.V("Run") * .28f + .86f); g.If(was < .0201f, () => g.Call(g.V("Squeak"), A, "Play", Type.EmptyTypes)); },
                () => g.If(was > .02f, () => { g.Set("Run", 0f); g.Call(g.V("Squeak"), A, "Pause", Type.EmptyTypes); }));
            // the friends' lines, two pieces at a time: 18 digits each, millimetres round 5, up 4, twice. They come in bunches and are drawn at an even pace, faster when many wait
            g.If(now - g.V("Fed") > g.Pick(g.Get(g.V("Lines"), S, "Length") > 200f, 0f, .045f), () => {
                g.Set("Fed", now);
                for (int k = 2; k < 4; k++) { int slot = k; g.If(g.Get(g.V("Lines"), S, "Length") > 17.5f, () => {
                    var t = g.Let(g.V("Lines")); X Num(int from, int count) { var p = g.Add(new ParseStringInvariant()); g.Wire(p.stringInput, g.Fn(t, S, "Substring", new[] { typeof(int), typeof(int) }, K(from), K(count))); return new X(p.floatOutput) * .001f; }
                    Vec("_AlpPane" + slot, Num(0, 5), Num(5, 4), Num(9, 5), Num(14, 4)); g.Set("Lines", g.Fn(t, S, "Substring", new[] { typeof(int) }, K(18)));
                }, () => Off(slot)); }
            });
        }));
    }
    /// the mist of the travelling car. root: AL_Cabin
    static void Mist(Transform root) {
        foreach (var n in new[] { "Frost", "AL_Panes" }) { var old = root.Find(n); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); }
        { var a = (AudioImporter)AssetImporter.GetAtPath(Au + "PaneSqueakLoop.wav"); var s = a.defaultSampleSettings; a.forceToMono = true; s.loadType = AudioClipLoadType.CompressedInMemory; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = .4f; a.defaultSampleSettings = s; a.SaveAndReimport(); }
        var mesh = PaneMesh("Panes", 0); var t = G(root, "AL_Panes", Vector3.zero, 5); Id(t); PaneShow(t, "Look", mesh); t.gameObject.AddComponent<MeshCollider>().sharedMesh = PaneMesh("PanesTouch", 4); // layer 5: the pointer finds it, bodies and hands go through
        var v = G(t, "Squeak", Vector3.up * 1.4f).gameObject.AddComponent<AudioSource>(); v.clip = Clip("PaneSqueakLoop"); v.loop = true; v.playOnAwake = false; v.volume = 0; v.spatialBlend = 1; v.minDistance = .6f; v.maxDistance = 6; v.rolloffMode = AudioRolloffMode.Linear; v.dopplerLevel = 0;
        var scene = root.gameObject.scene.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)); Transform Hand(string n) => scene.FirstOrDefault(q => q.name == n) ?? throw new Exception("no " + n);
        var g = new G(); var vars = t.gameObject.AddComponent<Variables>(); foreach (var (k, o) in new (string, UnityEngine.Object)[] { ("Car", root), ("L", Hand("AL_HandL")), ("R", Hand("AL_HandR")), ("Squeak", v), ("SqueakT", v.transform) }) { g.vars[k] = null; g.refs.Add(k); vars.declarations.Set(k, o); }
        void Var(string k, object o) { g.vars[k] = o; g.g.variables.Set(k, o); }
        foreach (var k in new[] { "On", "Since", "Vr", "Aim", "Side", "AU", "AH", "U", "H", "D", "T", "Fast", "Run", "Fed", "Hold0", "Hold1", "On0", "On1", "New0", "New1", "LU0", "LU1", "LH0", "LH1", "SU0", "SU1", "SH0", "SH1", "At0", "At1", "See", "Asked0", "Asked1", "Seek0", "Seek1", "Best" }) Var(k, 0f); foreach (var k in new[] { "Mid0", "Mid1", "End0", "End1" }) Var(k, null); Var("Tip", Vector3.zero); Var("Lines", ""); Var("AW", Vector3.zero); Var("Spot", Vector3.zero);
        PaneGraph(g); var path = C + "Panes_Graph.asset"; var a2 = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a2; if (fresh) a2 = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a2.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a2, path); EditorUtility.SetDirty(a2); AssetDatabase.SaveAssetIfDirty(a2);
        t.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(a2); EditorUtility.SetDirty(vars);
    }
    public static string MistPlace() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; var root = s.GetRootGameObjects().FirstOrDefault(o => o.name == "AL_Cabin"); if (!root) return "no AL_Cabin: run CabinPlace first";
        Mist(root.transform); AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return $"panes {AssetDatabase.LoadAssetAtPath<Mesh>(C + "Panes.asset").triangles.Length / 3} triangles, nodes {AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(C + "Panes_Graph.asset").graph.units.Count}";
    }
}
