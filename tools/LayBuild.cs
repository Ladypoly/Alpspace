using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UV = Unity.VisualScripting;

// The easy way into the free ride: take the board or skis just chosen out of the show frame, or a sled that leans outside, throw it into the snow and it lies there, nose downhill, for everybody to see.
// Every one taken is a copy of its own, so there are as many as people want. Where it lies goes to the page (lay.ts), which puts a place to click on it; a click is the start.
// RideBuild.Lay puts it all into the scene as a root of its own (after RideBuild.All: it needs the gear's meshes and materials; part of tools/hutplay.sh).
public static partial class RideBuild {
    const float Back = 20; /* seconds until the app itself takes away a copy nobody holds, BACK in lay.ts: only for a page that says nothing, which lets it sink into the snow after ten */ const int SledKind = 2, Pads = 3; // PADS in lay.ts
    static readonly Type BodT = typeof(Rigidbody), ColT = typeof(Collider);
    // posts of the front wall, clear of the door, the windows, the bench, the crates and the shovels
    static readonly float[] SledPosts = { -6.11f, 1.80f, 3.96f }; const float WallFace = -1.095f, Planks = -.002f, LeanBy = 12; // measured on HutYard: one runner on the wood, clear of the shovels

    // Carried by the long edge, nose forward when the arm hangs: the edge in the crook of the hand, the fingers on the smooth base, the thumb on top; the sled by its side rail, the thumb
    // over the slat, clear of the cross bar and of the bindings. The handle lies on the thing's middle line, so that the left hand is the mirror image and gets the other edge. x, y, z: the point of the edge (or rail) that lies at
    // palmX, palmZ in the right hand's frame (fingers +z, palm to -x); tilt: how far the thing leans in the crook. All of it fitted to the SDK's own hand (output/v4/freeride/grip/fit.mjs)
    static Grip Edge(float x, float y, float z, float palmX, float palmZ, float tilt, Vector4 thumb, params Vector4[] f) {
        var into = Quaternion.LookRotation(Vector3.up, new Vector3(-Mathf.Sin(tilt), 0, -Mathf.Cos(tilt))); var back = Quaternion.Inverse(into); var there = new Vector3(palmX, 0, palmZ) - into * new Vector3(x, 0, z); // where the handle is in the hand
        return new Grip { at = new Vector3(0, y, 0), pos = back * (new Vector3(-.028f, 0, .073f) /* the SDK's palm */ - there), turn = back.eulerAngles, thumb = thumb, index = f[0], middle = f[1], ring = f[2], little = f[3] };
    }
    // carried and laid down, the two skis lie side by side; on the feet they stand wider
    const float Closer = .0585f; // the shovels, their widest part, 3 mm apart
    static Mesh Pair(string shape) {
        var path = R + "Lay/" + shape + ".asset"; Directory.CreateDirectory(R + "Lay"); var was = mesh[shape]; var m = UnityEngine.Object.Instantiate(was); m.name = shape + "_Pair";
        m.vertices = was.vertices.Select(v => new Vector3(v.x - Mathf.Sign(v.x) * Closer, v.y, v.z)).ToArray(); m.RecalculateBounds(); m.UploadMeshData(false);
        var kept = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (kept && kept.vertexCount != m.vertexCount) { AssetDatabase.DeleteAsset(path); kept = null; } if (kept) { kept.vertices = m.vertices; kept.RecalculateBounds(); EditorUtility.SetDirty(kept); return kept; } /* a copy of the whole thing would not reach the graphics card */ AssetDatabase.CreateAsset(m, path); return m;
    }
    // a special is held like the others, by the edge it has there itself: its lighter shape, cut through where the hand is
    static string SpecialGrip(int i) {
        bool skis = i % 2 == 1; string n = Extras[i / 2], name = "special" + i; var m = AssetDatabase.LoadAssetAtPath<Mesh>(Sp + $"{n}/{n}_{(skis ? "ski" : "board")}_near.asset"); if (!m) return skis ? "skis" : "board"; float at = skis ? -.03f : 0; var v = m.vertices; var t = m.triangles; var edge = new Vector3(0, 0, at);
        for (int k = 0; k < t.Length; k++) { var a = v[t[k]]; var b = v[t[k - k % 3 + (k + 1) % 3]]; if ((a.z - at) * (b.z - at) > 0 || Mathf.Abs(a.z - b.z) < 1e-5f) continue; var p = Vector3.Lerp(a, b, (at - a.z) / (b.z - a.z)); if (p.x > edge.x) edge = p; }
        var q = skis ? Edge(edge.x, edge.y, at, -.030f, .104f, -.60f, V4(-.30f, .10f, .10f, -.10f), V4(.35f, .25f, .17f), V4(.35f, .25f, .17f), V4(.35f, .20f, .14f), V4(.30f, .10f, .07f)) : Edge(edge.x, edge.y, at, -.022f, .092f, -.30f, V4(-.30f, .20f, .20f, -.20f), V4(.45f, .15f, .11f), V4(.50f, .05f, .03f), V4(.45f, .10f, .07f), V4(.35f, .20f, .14f)); Grips[name] = q; return name;
    }
    static void LayGrips() {
        Grips["board"] = Edge(.143f, .021f, 0, -.022f, .092f, -.30f, V4(-.30f, .20f, .20f, -.20f), V4(.45f, .15f, .11f), V4(.50f, .05f, .03f), V4(.45f, .10f, .07f), V4(.35f, .20f, .14f));
        Grips["skis"] = Edge(.170f - Closer, .0225f, -.03f, -.030f, .104f, -.60f, V4(-.30f, .10f, .10f, -.10f), V4(.35f, .25f, .17f), V4(.35f, .25f, .17f), V4(.35f, .20f, .14f), V4(.30f, .10f, .07f));
        Grips["sled"] = Edge(.200f, .262f, -.17f, -.022f, .074f, -.15f, V4(-.30f, 0, 0, -1), V4(.45f, .10f, .03f), V4(.45f, .10f, .03f), V4(.45f, 0, 0), V4(.40f, .05f, .02f));
    }

    // Frozen, never kinematic: in the app the owner's copy is made dynamic again every frame (PacketPartySynchronizedTransform), and what is only kinematic falls through the snow and is taken away
    static void Still(G g, bool on) => g.Put(g.V("Body"), BodT, "constraints", new X((object)(on ? RigidbodyConstraints.FreezeAll : RigidbodyConstraints.None)));
    static X LaySays(G g, string what) => g.Text(what + ":{0}:{1}:{2}", g.Int(g.V("Id")), g.Int(g.V("Kind")), g.Int(g.V("Design")));
    // On the one that stays and on every copy. All that can be chosen stand in the show frame together; only the one this player has chosen (always one they have earned) can be taken there. A copy only by whoever took it first
    static void GearGraph(G g) {
        { var e = g.Add(new UV.Start { coroutine = true }); g.On(e, e.trigger); var n = g.Add(new UV.NullCheck()); g.Wire(n.input, g.Get(g.V("Me"), TraT, "parent")); g.Do(n.enter, null); g.On(n, n.ifNull); // a copy lies under nothing
          g.Set("Copy", 1f); Active(g, g.V("Look"), true); var w = g.Add(new UV.WaitForSecondsUnit()); w.defaultValues[w.seconds.key] = 3f; g.Do(w.enter, w.exit); g.Put(g.V("Col"), ColT, "enabled", g.V("Mine") > .5f); }
        // a special takes its lighter shape from Looks, now and when its file comes (tools/SpecialScene.cs); a copy asks for the file, for its rider may be somebody else
        void Wear() => g.If(g.V("Late") > 0f, () => { X It(string k) => g.Of(g.V("Looks"), g.Text(k + "{0}", g.Int(g.V("Late")))); g.Put(g.V("F"), typeof(MeshFilter), "sharedMesh", It("n")); g.Put(g.V("R"), typeof(Renderer), "sharedMaterial", It("q")); g.Put(g.V("GF"), typeof(MeshFilter), "sharedMesh", It("j")); g.Put(g.V("GR"), typeof(Renderer), "sharedMaterial", It("k")); });
        { var e = g.Add(new UV.Start()); g.On(e, e.trigger); Wear(); g.If(g.V("Late") > 0f, () => g.IfThere(g.Get(g.V("Me"), TraT, "parent"), () => { }, () => TellAt(g, g.V("Page"), g.Text("look:{0}", g.Int(g.V("Design")))))); }
        g.Hear("Look:new", v => g.If(g.Abs(g.V("Late") - (float)RideGraph.Later - .5f - v * 2f) < 1f, Wear));
        void Fit() => g.If(g.V("Copy") < .5f, () => g.Put(g.V("Col"), ColT, "enabled", (g.V("Kind") > SledKind - .5f) | ((g.V("Open") > .5f) & (g.Abs(g.V("Kind") - g.V("Shown")) < .5f))));
        g.Hear("Rack:take", v => { g.Set("Open", g.Pick(g.Abs(v - g.V("Design")) < .5f, 1f, 0f)); Fit(); }); g.Hear("Rack:kind", v => { g.Set("Shown", v); Fit(); });
        Taken(g, side => {
            g.If(g.V("Id") < .5f, () => g.Set("Id", Whole(g, g.F(typeof(UnityEngine.Random), "Range", new[] { FloT, FloT }, 1f, 900000f)))); g.Set("Mine", 1f); Active(g, g.V("Down"), false);
            g.Put(g.V("Col"), ColT, "enabled", new X((object)true)); g.Put(g.V("Col"), ColT, "isTrigger", new X((object)true)); Still(g, false); TellAt(g, g.V("Page"), LaySays(g, "took"));
        });
        Left(g, () => {
            var at = g.Let(g.VSub(At(g, g.V("Me")), new X((object)Hub)));
            g.If((g.Abs(g.Get(at, VecT, "x")) < 8.2f) & (g.Get(at, VecT, "z") < -1.2f), () => { g.Put(g.V("Col"), ColT, "isTrigger", new X((object)false)); TellAt(g, g.V("Page"), LaySays(g, "fell")); }, // in the hut it just drops
                () => { SetOn(g, g.V("Down"), "Id", g.V("Id")); Active(g, g.V("Down"), true); });
        });
        // nobody has touched it for ten seconds: no hand can take it any more, and it sinks away. Where it is goes round the room, so everybody sees that
        g.Hear("Lay:sink", v => g.If((g.V("Mine") > .5f) & (g.Abs(v - g.V("Id")) < .5f) & (g.V("Held") < .5f), () => {
            g.Put(g.V("Col"), ColT, "enabled", new X((object)false)); Still(g, true); Active(g, g.V("Down"), false); SetOn(g, g.V("Down"), "Sink", 1f); Active(g, g.V("Down"), true);
        }));
        g.Hear("Lay:gone", v => g.If((g.V("Mine") > .5f) & (g.Abs(v - g.V("Id")) < .5f), () => { // ridden, or another one was laid down since
            Active(g, g.V("Down"), false); g.If(g.V("Held") > .5f, () => { g.Set("Held", 0f); LetGo(g, g.V("Self")); }); g.Call(null, ObjT, "Destroy", new[] { typeof(UnityEngine.Object) }, g.V("Self"));
        }));
    }
    const float Deep = 1.15f, Sinks = 1.1f; // metres and seconds: a sled is .33 m high, its handle a good metre
    // a child, awake only while the thing goes down onto the snow: a third of a second, then it says where it lies. Nothing flat below: it falls. And once more when it sinks away
    static void DownGraph(G g) {
        var to = new X((object)Vector3.forward); X Mm(X v, string axis) => g.Int(g.Get(v, VecT, axis) * 1000f);
        g.Each<UV.OnEnable>(() => { g.Set("T", -1f); g.Set("Air", 0f); g.Set("From", At(g, g.V("Me"))); });
        g.Each<UV.Update>(() => g.If(g.V("Sink") > .5f, () => {
            g.Set("Air", g.V("Air") + Delta(g)); var t = g.Let(g.Clamp(g.V("Air") / Sinks, 0f, 1f)); g.Put(g.V("Me"), TraT, "position", g.VAdd(g.V("From"), g.VMul(new X((object)(Vector3.down * Deep)), t * t)));
            g.If(g.V("Air") > Sinks + .25f, () => g.Call(null, ObjT, "Destroy", new[] { typeof(UnityEngine.Object) }, g.Get(g.V("Me"), TraT, "gameObject"))); // the last bit of the way still reaches the others
        }, () => g.If(g.V("T") < 0f, () => {
            // thrown, it flies on until the snow is near; whatever misses every snow for three seconds just falls
            g.Set("Air", g.V("Air") + Delta(g)); var from = g.Let(At(g, g.V("Me"))); var (seen, spot) = Ray(g, g.VAdd(from, new X((object)(Vector3.up * .8f))), new X((object)Vector3.down), 1.5f, RideGraph.Ground); var up = g.Let(g.Get(spot, RayT, "normal"));
            g.If(seen & (g.Get(up, VecT, "y") > .8f), () => {
                g.Set("From", from); g.Set("FromR", g.Get(g.V("Me"), TraT, "rotation")); g.Set("To", g.VAdd(g.Get(spot, RayT, "point"), g.VMul(up, .01f))); g.Set("ToR", g.F(QuaT, "LookRotation", new[] { VecT, VecT }, g.Flat(to, up), up));
                Still(g, true); g.Set("T", 0f);
            }, () => g.If(g.V("Air") > 3f, () => { g.Put(g.V("Col"), ColT, "isTrigger", new X((object)false)); TellAt(g, g.V("Page"), LaySays(g, "fell")); Active(g, g.V("Self"), false); }));
        }, () => {
            g.Set("T", g.Clamp(g.V("T") + Delta(g) * 3f, 0f, 1f)); var t = g.Let(g.F(typeof(Mathf), "SmoothStep", new[] { FloT, FloT, FloT }, 0f, 1f, g.V("T")));
            g.Call(g.V("Me"), TraT, "SetPositionAndRotation", new[] { VecT, QuaT }, g.F(VecT, "Lerp", new[] { VecT, VecT, FloT }, g.V("From"), g.V("To"), t), g.F(QuaT, "Slerp", new[] { QuaT, QuaT, FloT }, g.V("FromR"), g.V("ToR"), t));
            g.If(g.V("T") > .999f, () => {
                g.Put(g.V("Body"), BodT, "position", g.V("To")); g.Put(g.V("Body"), BodT, "rotation", g.V("ToR")); // the body still had the pose it was let go in, and set everything back to it one frame later: the sled stood on its tail in the air
                var at = g.Let(g.VSub(g.V("To"), new X((object)Hub))); TellAt(g, g.V("Page"), Join(g, LaySays(g, "lay"), g.Text(":{0}:{1}:{2}", Mm(at, "x"), Mm(at, "y"), Mm(at, "z")))); Active(g, g.V("Self"), false); });
        })));
    }

    static void LayIn(Transform root) {
        LayGrips(); mesh = mesh ?? new Dictionary<string, Mesh>(); foreach (var f in new[] { "Gear.fbx", "Sled.fbx" }) foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + f).OfType<Mesh>()) mesh[m.name] = m;
        Material Look3(string n) => AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/" + n + ".mat") ?? throw new Exception("no material " + n + ": run RideBuild.All first"); foreach (var n in new[] { "Free", "Trick", "Gold", "Race" }) mesh["Pair_" + n] = Pair("Skis_" + n); var sheets = new[] { Look3("Gear"), Look3("Gear2"), Look3("Gear3") }; var sled = Look3("Sled");
        // what the page talks to: where all of them send their messages, this player's own place to click with words above it, and one place to click for every board a friend may sit on a sled with
        Transform Press(string n, Vector3 size) { var t = G(root, n, new Vector3(0, -40, 0), 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = size; return t; } // out of the way until the page places it
        var page = G(root, "AL_Lay", Vector3.zero); Id(page); for (int i = 0; i < Pads; i++) { var nth = i == 0 ? "" : i.ToString(); Press("AL_LayPad" + nth, new Vector3(1, .9f, 1.9f)); Words(root, "AL_LayText" + nth, new Vector3(0, -40, 0), .9f, new Color(1, .96f, .86f), new Vector2(2.2f, .5f)); } for (int i = 0; i < Slots; i++) Press("AL_SledSpot" + i, new Vector3(1, .9f, 1.9f));

        var looks = root.gameObject.scene.GetRootGameObjects().Select(o => o.transform.Find("Looks")).FirstOrDefault(q => q)?.gameObject ?? EditorSceneManager.GetSceneByPath(ScenePath).GetRootGameObjects().Select(o => o.transform.Find("Looks")).First(q => q).gameObject;
        void One(string n, int kind, int design, Vector3 at, Quaternion turn, string shape, Material mat, string grip, float mass, int most, Vector3 middle, Vector3 size) {
            var hold = Grips[grip].at; var (t, handle, body) = Spawned(root, n, at, turn, mass, most, Back, grip, o => {
                var c = o.gameObject.AddComponent<BoxCollider>(); c.center = middle - hold; c.size = size; c.isTrigger = true; c.excludeLayers = 1 << 20; c.enabled = kind == SledKind; });
            body.centerOfMass = middle; body.inertiaTensor = new Vector3(size.y * size.y + size.z * size.z, size.x * size.x + size.z * size.z, size.x * size.x + size.y * size.y) * (mass / 12);
            var look = Show(t, "Look", shape, mat, Vector3.zero); look.gameObject.SetActive(kind == SledKind); // the frame shows boards and skis itself
            var down = G(t, "Down", Vector3.zero); down.gameObject.SetActive(false); var col = handle.GetComponent<Collider>(); var (lf, lr, gf, gr) = Worn(look); int late = kind == SledKind || design < 12 ? -1 : RideGraph.Later + (design - 12) * 2 + kind; gr.enabled = late > 0;
            Run(down.gameObject, "LayDown", DownGraph, ("Me", t), ("Self", down.gameObject), ("Body", body), ("Col", col), ("Page", page.gameObject), ("Id", new Own(0)), ("Sink", new Own(0)), ("Kind", new Own(kind)), ("Design", new Own(design)), ("T", -1f), ("Air", 0f), ("From", Vector3.zero), ("To", Vector3.zero), ("FromR", Quaternion.identity), ("ToR", Quaternion.identity));
            Run(t.gameObject, "LayGear", GearGraph, ("Handle", handle), ("Me", t), ("Self", t.gameObject), ("Look", look.gameObject), ("Down", down.gameObject), ("Body", body), ("Col", col), ("Page", page.gameObject), ("Kind", new Own(kind)), ("Design", new Own(design)), ("Looks", looks), ("Late", new Own(late)), ("F", lf), ("R", lr), ("GF", gf), ("GR", gr), ("Id", 0f), ("Mine", 0f), ("Copy", 0f), ("Open", 0f), ("Shown", 0f));
        }
        var frame = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json"))["gearShow"]; var stand = P(frame["position"]) + Vector3.up * .98f; var hung = Quaternion.LookRotation(Vector3.up, P(frame["forward"]).normalized); // in the frame (Hero in RackBuild.cs): nose up, the top to the room
        for (int kind = 0; kind < 2; kind++) for (int i = 0; i < 12; i++) { // the same numbers as gearAt in tricks.ts
            var (shape, sheet) = Look((i < 4 ? i : i + 4) + (kind == 0 ? 0 : i < 4 ? 4 : 8)); One((kind == 0 ? "LayBoard" : "LaySkis") + i, kind, i, stand, hung, shape.Replace("Skis_", "Pair_"), sheets[sheet], kind == 0 ? "board" : "skis", 3, 50, new Vector3(0, .05f, 0), new Vector3(.40f, .40f, 1.7f)); // it turns in there: as wide as it is deep
        }
        for (int i = 0; i < RideGraph.Specials * 2; i++) { int kind = i % 2, design = 12 + i / 2; var grip = SpecialGrip(i); One((kind == 0 ? "LayBoard" : "LaySkis") + design, kind, design, stand, hung, kind == 0 ? "Board_Free" : "Pair_Free", sheets[0], grip, 3, 50, new Vector3(0, .05f, 0), new Vector3(.40f, .40f, 1.7f)); }
        // sleds stand on their tails and lean with the noses of their runners against a post: the lowest corner on the planks, the furthest back at the wood
        var stands = Quaternion.LookRotation(Quaternion.Euler(-LeanBy, 0, 0) * Vector3.up, Quaternion.Euler(-LeanBy, 0, 0) * Vector3.forward); var corners = mesh["Sled"].vertices.Select(v => stands * v).ToArray(); var foot = new Vector3(0, Planks - corners.Min(v => v.y), WallFace - corners.Min(v => v.z));
        for (int i = 0; i < SledPosts.Length; i++) One("LaySled" + i, SledKind, 0, foot + Vector3.right * SledPosts[i], stands, "Sled", sled, "sled", 6, 50, new Vector3(0, .16f, .05f), new Vector3(.46f, .33f, 1.7f));
    }

    public static string Lay() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        foreach (var o in s.GetRootGameObjects().Where(o => o.name == "Lay").ToArray()) UnityEngine.Object.DestroyImmediate(o); var root = new GameObject("Lay").transform; root.position = Hub; LayIn(root);
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return "boards, skis and sleds to take: " + root.GetComponentsInChildren<BSSpawnerObject>(true).Length + ", saved " + EditorSceneManager.SaveScene(s);
    }
    // the same in a scene of its own that is never saved, to look at the grips and at how the sleds lean
    public static string LayTry() {
        var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive); var was = EditorSceneManager.GetActiveScene(); EditorSceneManager.SetActiveScene(s);
        try { var root = new GameObject("Lay").transform; root.position = Hub; LayIn(root); return "in a temporary scene: " + root.GetComponentsInChildren<BSSpawnerObject>(true).Length + " to take, " + root.GetComponentsInChildren<MeshRenderer>().Length + " drawn"; } finally { EditorSceneManager.SetActiveScene(was); }
    }
}
