using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEngine; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// Chalk for the two boards in the hut: four sticks and a sponge on the ledge of each, to be taken in the hand (each player gets their own, the ledge stays full), and a
// face that shows the page's drawing. What is held draws where its end, or the sponge's felt, touches a board. Places: Assets/Alpspace/HutPlay/chalk.json (tools/chalk_plan.py). The page's side: chalk.ts and chalkpaint.ts. Part of RideBuild.HutPlay.
public static partial class RideBuild {
    static readonly Color[] ChalkInks = { new Color(.93f, .91f, .84f), new Color(1, .74f, .13f), new Color(.32f, .66f, 1), new Color(1, .36f, .30f) };
    const int Sponge = 4;

    static void ChalkGraph(G g) {
        for (int b = 0; b < 2; b++) { string voice = "Out" + b; g.Hear("Chalk:draw" + b, v => { g.Put(g.V(voice), AudT, "volume", v * .55f); g.If(v > .01f, () => g.Call(g.V(voice), AudT, "Play", Type.EmptyTypes), () => g.Call(g.V(voice), AudT, "Pause", Type.EmptyTypes)); }); }
    }
    // a stick or a sponge; "took" and "gone" with its board, its kind and the hand. What draws is a child that is only awake in the hand of whoever plays here
    static void PieceGraph(G g) {
        X Say(string what, X side) => Join(g, g.Text(what + ":{0}:{1}", g.Int(g.V("Board")), g.Int(g.V("Kind"))), g.Text(":{0}", g.Int(side)));
        Taken(g, side => { g.Set("Side", side); SetOn(g, g.V("Draw"), "Side", side); Active(g, g.V("Draw"), true); TellAt(g, g.V("Page"), Say("took", side)); });
        Left(g, () => { Active(g, g.V("Draw"), false); g.Put(g.V("Col"), typeof(Collider), "isTrigger", false); TellAt(g, g.V("Page"), Say("gone", g.V("Side"))); }); // now it may fall and lie
    }
    static void DrawGraph(G g, Rect[] slates, float[] planes) {
        X C(X v, string axis) => g.Get(v, VecT, axis); void Lift() => g.If(g.V("On") > .5f, () => { g.Set("On", 0f); TellAt(g, g.V("Page"), g.Text("lift:{0}", g.Int(g.V("Side")))); });
        g.Hear("Chalk:drop", v => LetGo(g, g.V("Piece")));
        g.Each<UV.OnEnable>(() => { g.Set("On", 0f); g.Set("Sent", 0f); });
        g.Each<UV.Update>(() => {
            var tip = g.Let(g.VSub(At(g, g.V("Tip")), new X((object)Hub))); g.Set("Hit", -1f); var near = g.Let(g.Pick(g.V("Kind") > Sponge - .5f, .022f, .012f));
            for (int b = 0; b < 2; b++) { int n = b; var s = slates[n]; g.If((C(tip, "z") < near + planes[n]) & (C(tip, "z") > planes[n] - .30f) & (C(tip, "x") > s.xMin) & (C(tip, "x") < s.xMax) & (C(tip, "y") > s.yMin) & (C(tip, "y") < s.yMax), () => g.Set("Hit", (float)n)); }
            g.If(g.V("Hit") > -.5f, () => g.If(Now(g) - g.V("Sent") > .025f, () => { g.Set("Sent", Now(g)); g.Set("On", 1f); TellAt(g, g.V("Page"), Join(g, g.Text("touch:{0}:{1}:{2}", g.Int(g.V("Hit")), g.Int(C(tip, "x") * 1000f), g.Int(C(tip, "y") * 1000f)), g.Text(":{0}:{1}", g.Int(g.V("Kind")), g.Int(g.V("Side"))))); }), Lift);
        });
    }
    static Mesh Tinted(Mesh from, string n, Color ink) {
        var path = HP + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh(); EditorUtility.CopySerialized(from, m); m.name = n; var c = from.colors; if (c.Length == 0) c = Enumerable.Repeat(new Color(.5f, .5f, .5f, .3f), from.vertexCount).ToArray();
        m.colors = c.Select(q => { float v = q.maxColorComponent; return new Color(v * ink.linear.r, v * ink.linear.g, v * ink.linear.b, q.a); }).ToArray(); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static Mesh ChalkFace(string n, float w, float h, Rect uv) {
        var path = HP + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh(); m.Clear(); m.name = n; w /= 2; h /= 2;
        m.vertices = new[] { new Vector3(w, -h, 0), new Vector3(-w, -h, 0), new Vector3(w, h, 0), new Vector3(-w, h, 0) }; m.uv = new[] { new Vector2(uv.xMin, uv.yMin), new Vector2(uv.xMax, uv.yMin), new Vector2(uv.xMin, uv.yMax), new Vector2(uv.xMax, uv.yMax) }; m.triangles = new[] { 0, 1, 2, 2, 1, 3 }; m.RecalculateNormals(); m.RecalculateBounds(); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static void Chalk(Transform root, Color ink) {
        AlpBuild.Model(HP + "Chalk.fbx", false); var a = (AudioImporter)AssetImporter.GetAtPath(Au + "HutChalkLoop.wav"); { var s = a.defaultSampleSettings; a.forceToMono = true; s.loadType = AudioClipLoadType.CompressedInMemory; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = .4f; a.defaultSampleSettings = s; a.SaveAndReimport(); }
        var plan = JObject.Parse(File.ReadAllText(HP + "chalk.json")); var src = AssetDatabase.LoadAssetAtPath<GameObject>(HP + "Chalk.fbx"); foreach (var f in src.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix);
        for (int i = 0; i < 4; i++) shapes["Chalk" + i] = (Tinted(shapes["ChalkStick"].mesh, "ChalkStick" + i, ChalkInks[i]), shapes["ChalkStick"].at); string Which(int i) => i < Sponge ? "Chalk" + i : "ChalkEraser";
        var chalk = AlpBuild.Mat(HP, "Chalk", "Alpspace/Chalk"); float W = (float)plan["sheet"]["width"], H = (float)plan["sheet"]["height"]; var links = new List<(string, object)>(); var pieces = new List<(int board, int kind, Transform root, GameObject handle)>(); var home = G(root, "Chalk", Vector3.zero); var slates = new Rect[2]; var planes = new float[2]; var trays = new Vector3[2]; Transform first = null;
        for (int b = 0; b < 2; b++) {
            var q = plan["boards"][b]; float w = (float)q["width"], h = (float)q["height"]; var mid = new Vector3((float)q["x"], (float)q["y"], (float)q["z"]); slates[b] = new Rect(mid.x - w / 2, mid.y - h / 2, w, h); planes[b] = mid.z;
            var t = G(home, "AL_Chalk" + b, mid, 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, 0, .005f); c.size = new Vector3(w, h, .01f); if (b == 0) first = t;
            var r = q["rect"]; var face = G(home, "AL_ChalkFace" + b, mid + Vector3.forward * .011f); Id(face); Dress(face.gameObject, ChalkFace("ChalkFace" + b, w, h, new Rect((float)r["x"] / W, 1 - ((float)r["y"] + (float)r["height"]) / H, (float)r["width"] / W, (float)r["height"] / H)), chalk);
            trays[b] = P(q["tray"]); var tray = G(home, "AL_ChalkTray" + b, trays[b], 5); Id(tray); if (shapes.ContainsKey("ChalkTray")) Shape(tray, "Look", "ChalkTray", inside, Vector3.zero); c = tray.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, .03f, .02f); c.size = new Vector3(1.0f, .12f, .14f);
            for (int k = 0; k < 5; k++) { var p = q["pieces"][k]; var e = p["turn"]; bool felt = k == Sponge; var (s, h1, _) = Spawned(tray, "ChalkPiece" + b + k, new Vector3((float)p["x"], (float)p["y"], (float)p["z"]) - trays[b], Quaternion.Euler((float)e[0], (float)e[1], (float)e[2]), felt ? .12f : .06f, 8, 8, felt ? "sponge" : "chalk", o => {
                if (felt) { var x = o.gameObject.AddComponent<BoxCollider>(); x.size = new Vector3(.13f, .04f, .05f); x.isTrigger = true; x.excludeLayers = 1 << 20; } else { var x = o.gameObject.AddComponent<CapsuleCollider>(); x.direction = 2; x.radius = .008f; x.height = .09f; x.isTrigger = true; x.excludeLayers = 1 << 20; } }); Shape(s, "Look", Which(k), inside, Vector3.zero); pieces.Add((b, k, s, h1)); }
            Words(home, "AL_ChalkHint" + b, trays[b] + new Vector3(0, -.075f, .045f), .42f, ink, new Vector2(1.4f, .08f)).localRotation = Quaternion.Euler(0, 180, 0); AlpBuild.DetailIn(tray.gameObject, Vector3.zero, 11, tray.GetComponentsInChildren<MeshRenderer>(true), null);
            links.Add(("Out" + b, ChalkVoice(home, "Out" + b, mid)));
        }
        Run(first.gameObject, "Chalk", ChalkGraph, links.ToArray());
        foreach (var (b, k, t, h) in pieces) {
            var draw = G(t, "Draw", Vector3.zero); var tip = G(t, "Tip", k == Sponge ? Vector3.zero : new Vector3(.0438f, .007f, 0));
            Run(draw.gameObject, "ChalkDraw", g => DrawGraph(g, slates, planes), ("Tip", tip), ("Piece", t.gameObject), ("Page", first.gameObject), ("Kind", new Own(k)), ("Side", new Own(1)), ("On", 0f), ("Sent", 0f), ("Hit", -1f)); draw.gameObject.SetActive(false);
            Run(t.gameObject, "ChalkPiece", PieceGraph, ("Handle", h), ("Me", t), ("Self", t.gameObject), ("Draw", draw.gameObject), ("Page", first.gameObject), ("Col", h.GetComponent<Collider>()), ("Board", new Own(b)), ("Kind", new Own(k)), ("Side", 1f));
        }
    }
    static AudioSource ChalkVoice(Transform p, string n, Vector3 at) { var v = Voice(p, n, at, 9, 0); v.clip = Clip("HutChalkLoop"); v.loop = true; return v; }
}
