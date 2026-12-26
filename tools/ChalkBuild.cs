using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEngine; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// Chalk for the two boards in the hut: four sticks and an eraser on the ledge of each, a face that shows the page's drawing, and for VR the stick in the hand
// that draws where it touches. Places: Assets/Alpspace/HutPlay/chalk.json (tools/chalk_plan.py). The page's side: chalk.ts and chalkpaint.ts. Part of RideBuild.HutPlay.
public static partial class RideBuild {
    static readonly Color[] ChalkInks = { new Color(.93f, .91f, .84f), new Color(1, .74f, .13f), new Color(.32f, .66f, 1), new Color(1, .36f, .30f) };
    const float Reach = .12f; // from the hand to the end of the stick

    static void ChalkGraph(G g, Rect[] slates, float[] planes, Vector3[] trays) {
        X Side(X v) => g.Pick(v > .5f, g.V("R"), g.V("L"));
        X C(X v, string axis) => g.Get(v, VecT, axis);
        for (int b = 0; b < 2; b++) { string voice = "Out" + b; g.Hear("Chalk:draw" + b, v => { g.Put(g.V(voice), AudT, "volume", v * .55f); g.If(v > .01f, () => g.Call(g.V(voice), AudT, "Play", Type.EmptyTypes), () => g.Call(g.V(voice), AudT, "Pause", Type.EmptyTypes)); }); }
        g.Hear("Chalk:vr", v => g.Set("Vr", v));
        g.Hear("Chalk:tray", v => { for (int b = 0; b < 2; b++) for (int k = 0; k < 4; k++) Active(g, g.V("T" + b + k), g.Abs(v - (b * 10 + k + 1f)) > .5f); }); // the stick taken is missing there; the eraser stays, to be taken a second time
        g.Hear("Chalk:hand", v => { g.Set("Hand", v); for (int h = 0; h < 2; h++) for (int k = 0; k < 5; k++) Active(g, g.V("H" + h + k), (g.V("Vr") > .5f) & (g.Abs(v - (h * 10 + k + 1f)) < .5f)); g.If(g.V("On") > .5f, () => { g.Set("On", 0f); g.Tell(new X((object)"lift")); }); });
        g.Hear("Chalk:grab", v => { var at = g.Let(g.VSub(At(g, Side(v)), new X((object)Hub)));
            for (int b = 0; b < 2; b++) { int n = b; g.If((g.Abs(C(at, "x") - trays[n].x) < .55f) & (g.Abs(C(at, "y") - trays[n].y) < .28f) & (g.Abs(C(at, "z") - trays[n].z) < .30f), () => g.Tell(g.Text("grab:" + n + ":{0}:{1}", g.Int(C(at, "x") * 1000f), g.Int(v)))); } });
        // the stick points the way the arm does; where its end meets a board it draws, without any button
        g.Each<UV.Update>(() => g.If((g.V("Hand") > .5f) & (g.V("Vr") > .5f), () => {
            var right = g.Let(g.Pick(g.V("Hand") > 9.5f, 1f, 0f)); var hand = g.Let(At(g, Side(right))); var arm = g.Let(g.VSub(hand, Head(g))); var way = g.Let(g.Get(Vec(g, C(arm, "x"), C(arm, "y") * .4f, C(arm, "z")), VecT, "normalized"));
            var hold = g.Let(g.Pick(right > .5f, g.V("StickR"), g.V("StickL"))); g.Put(hold, TraT, "position", hand); g.Put(hold, TraT, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { VecT }, way));
            var tip = g.Let(g.VSub(g.VAdd(hand, g.VMul(way, Reach)), new X((object)Hub))); g.Set("Hit", -1f);
            for (int b = 0; b < 2; b++) { int n = b; var s = slates[n]; g.If((C(tip, "z") < planes[n] + .03f) & (C(tip, "z") > planes[n] - .30f) & (C(tip, "x") > s.xMin) & (C(tip, "x") < s.xMax) & (C(tip, "y") > s.yMin) & (C(tip, "y") < s.yMax), () => g.Set("Hit", (float)n)); }
            g.If(g.V("Hit") > -.5f, () => g.If(Now(g) - g.V("Sent") > .025f, () => { g.Set("Sent", Now(g)); g.Set("On", 1f); g.Tell(g.Text("touch:{0}:{1}:{2}", g.Int(g.V("Hit")), g.Int(C(tip, "x") * 1000f), g.Int(C(tip, "y") * 1000f))); }),
                () => g.If(g.V("On") > .5f, () => { g.Set("On", 0f); g.Tell(new X((object)"lift")); }));
        }));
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
        for (int i = 0; i < 4; i++) shapes["Chalk" + i] = (Tinted(shapes["ChalkStick"].mesh, "ChalkStick" + i, ChalkInks[i]), shapes["ChalkStick"].at); string Which(int i) => i < 4 ? "Chalk" + i : "ChalkEraser";
        var chalk = AlpBuild.Mat(HP, "Chalk", "Alpspace/Chalk"); float W = (float)plan["sheet"]["width"], H = (float)plan["sheet"]["height"]; var links = new List<(string, object)> { ("Vr", 0f), ("Hand", 0f), ("On", 0f), ("Hit", -1f), ("Sent", 0f) }; var home = G(root, "Chalk", Vector3.zero); var slates = new Rect[2]; var planes = new float[2]; var trays = new Vector3[2]; Transform first = null;
        for (int b = 0; b < 2; b++) {
            var q = plan["boards"][b]; float w = (float)q["width"], h = (float)q["height"]; var mid = new Vector3((float)q["x"], (float)q["y"], (float)q["z"]); slates[b] = new Rect(mid.x - w / 2, mid.y - h / 2, w, h); planes[b] = mid.z;
            var t = G(home, "AL_Chalk" + b, mid, 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, 0, .005f); c.size = new Vector3(w, h, .01f); if (b == 0) first = t;
            var r = q["rect"]; var face = G(home, "AL_ChalkFace" + b, mid + Vector3.forward * .011f); Id(face); Dress(face.gameObject, ChalkFace("ChalkFace" + b, w, h, new Rect((float)r["x"] / W, 1 - ((float)r["y"] + (float)r["height"]) / H, (float)r["width"] / W, (float)r["height"] / H)), chalk);
            trays[b] = P(q["tray"]); var tray = G(home, "AL_ChalkTray" + b, trays[b], 5); Id(tray); if (shapes.ContainsKey("ChalkTray")) Shape(tray, "Look", "ChalkTray", inside, Vector3.zero); c = tray.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, .03f, .02f); c.size = new Vector3(1.0f, .12f, .14f);
            for (int k = 0; k < 5; k++) { var p = q["pieces"][k]; var e = p["turn"]; var s = Shape(tray, "Piece" + k, Which(k), inside, new Vector3((float)p["x"], (float)p["y"], (float)p["z"]) - trays[b]); s.localRotation = Quaternion.Euler((float)e[0], (float)e[1], (float)e[2]); links.Add(("T" + b + k, s.gameObject)); }
            Words(home, "AL_ChalkHint" + b, trays[b] + new Vector3(0, -.075f, .045f), .42f, ink, new Vector2(1.4f, .08f)).localRotation = Quaternion.Euler(0, 180, 0); AlpBuild.DetailIn(tray.gameObject, Vector3.zero, 11, tray.GetComponentsInChildren<MeshRenderer>(true), null);
            links.Add(("Out" + b, ChalkVoice(home, "Out" + b, mid)));
        }
        for (int h = 0; h < 2; h++) {
            string n = h == 0 ? "L" : "R"; var hold = G(home, "Stick" + n, Vector3.zero); links.Add(("Stick" + n, hold)); links.Add((n, UnityEngine.SceneManagement.SceneManager.GetActiveScene().GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).First(t => t.name == "AL_Hand" + n)));
            for (int k = 0; k < 5; k++) { var s = Shape(hold, "Piece" + k, Which(k), inside, new Vector3(0, 0, k < 4 ? Reach - .045f : Reach - .02f)); s.localRotation = k < 4 ? Quaternion.Euler(0, -90, 0) : Quaternion.Euler(-90, 0, 0); s.gameObject.SetActive(false); links.Add(("H" + h + k, s.gameObject)); }
        }
        Run(first.gameObject, "Chalk", g => ChalkGraph(g, slates, planes, trays), links.ToArray());
    }
    static AudioSource ChalkVoice(Transform p, string n, Vector3 at) { var v = Voice(p, n, at, 9, 0); v.clip = Clip("HutChalkLoop"); v.loop = true; return v; }
}
