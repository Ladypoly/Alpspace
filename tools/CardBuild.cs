using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEngine; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// Holograms Against Humanity at the round table of the hut: one hand of seven, four answers, the question, the winner's star and a line over the table, all of them each
// player's own (the page lays them out: page/src/hahplay.ts), and the box with the lens on the table, which one presses to join. Rules: hah.ts, cards: hahdeck.json.
// The hand stands on a holder with a button and a handle to move it by. Pictures, box and holder: tools/card_tex.py, tools/hub_cards.py, tools/hub_cardrail.py. Part of RideBuild.HutPlay.
public static partial class RideBuild {
    static readonly Vector3 CardTable = new Vector3(0, .82f, -7.2f);

    static Mesh Pane(string n, Vector2[] rim, Vector2 half, float round) { // a pane, and the shine round it as a second part
        var path = HP + n + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh(); m.Clear(); int k = rim.Length; var v = new List<Vector3> { Vector3.zero }; var u = new List<Vector2> { Vector2.zero }; var c = new List<Color> { Color.white };
        foreach (var p in rim) { v.Add(p); u.Add(p); c.Add(Color.white); }
        for (int i = 0; i < k; i++) { var a = rim[(i + k - 1) % k]; var b = rim[(i + 1) % k]; var o = new Vector2(b.y - a.y, a.x - b.x).normalized * -round; if (Vector2.Dot(o, rim[i]) < 0) o = -o; v.Add(rim[i]); u.Add(rim[i]); c.Add(new Color(1, 1, 1, .9f)); v.Add(rim[i] + o); u.Add(rim[i] + o); c.Add(new Color(1, 1, 1, 0)); }
        var body = new List<int>(); var shine = new List<int>(); for (int i = 0; i < k; i++) { int j = (i + 1) % k; body.AddRange(new[] { 0, 1 + i, 1 + j }); int a = 1 + k + 2 * i, b = 1 + k + 2 * j; shine.AddRange(new[] { a, a + 1, b, b, a + 1, b + 1 }); }
        m.name = n; m.SetVertices(v); m.SetUVs(0, u); m.SetUVs(1, v.Select(_ => half).ToList()); m.SetColors(c); m.subMeshCount = 2; m.SetTriangles(body, 0); m.SetTriangles(shine, 1); m.RecalculateBounds(); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static Vector2[] Rounded(float w, float h) { float r = Mathf.Min(w, h) * .5f * .16f; var o = new List<Vector2>(); foreach (var (x, y, a) in new[] { (1, 1, 0f), (-1, 1, 90f), (-1, -1, 180f), (1, -1, 270f) }) for (int i = 0; i <= 6; i++) { float t = (a + i * 15) * Mathf.Deg2Rad; o.Add(new Vector2(x * (w / 2 - r) + r * Mathf.Cos(t), y * (h / 2 - r) + r * Mathf.Sin(t))); } return o.ToArray(); }
    static Vector2[] StarRim(float r) { var o = new List<Vector2>(); for (int i = 0; i < 10; i++) { float t = (90 + i * 36) * Mathf.Deg2Rad, q = i % 2 == 0 ? r : r * .52f; o.Add(new Vector2(Mathf.Cos(t) * q, Mathf.Sin(t) * q)); } return o.ToArray(); }
    static Material Holo(string n, Color glass, Color light, Color second, float foot, bool shine) {
        var m = AlpBuild.Mat(HP, n, "Alpspace/HoloCard", ("_MainTex", HP + "HoloCard.png")); m.SetColor("_Glass", glass); m.SetColor("_Light", light); m.SetColor("_Second", second); m.SetFloat("_Foot", foot); m.SetFloat("_Shine", shine ? 1 : 0); m.SetFloat("_ZWrite", shine ? 0 : 1); m.renderQueue = shine ? 2981 : 2980; EditorUtility.SetDirty(m); return m;
    }
    static void BoxGraph(G g) { // whoever walks off while they play gives up their place
        g.Each<UV.Update>(() => g.If(Now(g) - g.V("Sent") > 1.5f, () => { g.Set("Sent", Now(g)); g.If(g.Len(g.VSub(Head(g), At(g, g.V("Me")))) > 3.4f, () => g.Tell(new X((object)"far"))); }));
    }
    // The holder of one's own hand of cards: a curved rail with the cards, the button and a handle. In the hand is only a body without a picture (Grip); the shelf comes after it, always
    // upright, turned as much as the hand turns, never into the table and never out of reach. The page says what stands on it, in one text and only when that changes: held() in hahplay.ts.
    const float CardR = .54f, RailR = .5156f, CardStep = 12.5f, RailLow = .975f, RailTop = 1.45f; // the cards' and the rail's distance from the eye (tools/hub_cardrail.py), degrees between cards, how low and high the rail may be
    static readonly Vector3 RailBar = new Vector3(0, -.126f, -.030f); // the handle, from the top of the rail
    static void HolderGraph(G g) {
        Type Mf = typeof(Mathf), Qu = typeof(Quaternion), Rb = typeof(Rigidbody); X K(object o) => new X(o); X C(X v, string axis) => g.Get(v, VecT, axis); X M(string n, params X[] a) => g.F(Mf, n, a.Select(_ => FloT).ToArray(), a);
        X Turned(X tilt, X yaw) => g.F(Qu, "Euler", new[] { FloT, FloT, FloT }, tilt, yaw, 0f); void Put(X t, X p, X r) => g.Call(t, TraT, "SetPositionAndRotation", new[] { VecT, Qu }, p, r); void Inside(X t, X p, X r) => g.Call(t, TraT, "SetLocalPositionAndRotation", new[] { VecT, Qu }, p, r);
        void Stand() => Put(g.V("Shelf"), g.V("P"), Turned(g.V("Tilt"), g.V("Yaw")));
        void Rest() { g.Put(g.V("Body"), Rb, "linearVelocity", Vector3.zero); g.Put(g.V("Body"), Rb, "angularVelocity", Vector3.zero); Put(g.V("Grip"), g.Fn(g.V("Shelf"), TraT, "TransformPoint", new[] { VecT }, RailBar), g.Get(g.V("Shelf"), TraT, "rotation")); }
        void Home() { // in front of the stump, as far from the table as the player's head is: 1.38 m on a screen
            var a = g.Let((g.V("Seat") * 72f + 54f) * Mathf.Deg2Rad); var c = g.Let(M("Cos", a)); var s = g.Let(M("Sin", a)); var h = g.Let(g.VSub(Head(g), Hub + CardTable)); var r = g.Let(g.Clamp(C(h, "x") * c + C(h, "z") * s, 1.30f, 1.60f)); g.Set("Eye", g.VAdd(Hub + new Vector3(CardTable.x, RailLow, CardTable.z), Vec(g, c * r, 0f, s * r)));
            var y = g.Let((X)216f - g.V("Seat") * 72f); g.Set("ToYaw", y); g.Set("ToTilt", 0f); g.Set("ToP", g.VAdd(g.V("Eye"), Vec(g, M("Sin", y * Mathf.Deg2Rad) * RailR, 0f, M("Cos", y * Mathf.Deg2Rad) * RailR))); g.Set("Moved", 0f); g.Set("Go", 1f);
        }
        void Marks() { for (int i = 0; i < 4; i++) g.Put(g.V("A" + i), TraT, "localScale", Vec(g, 1f, 1f, g.Pick(g.Abs(g.V("Mark") - (i + 1f)) < .5f, 2f, 1f))); }
        HearText(g, "Hand:lay", s => {
            X Fig(int at) => Num(g, Part(g, s, K(at), K(1))); var seat = g.Let(Fig(1) - 1f); var on = g.Let(Fig(2)); var many = g.Let(Fig(3));
            g.If((on < .5f) & (g.V("Held") > .5f), () => LetGo(g, g.V("GripO")));
            g.If(g.Abs(seat - g.V("Seat")) > .5f, () => { g.Set("Seat", seat); g.If(seat > -.5f, () => { g.Set("Sat", Now(g) + 3f); Home(); g.Set("P", g.V("ToP")); g.Set("Yaw", g.V("ToYaw")); g.Set("Tilt", 0f); }); });
            g.If((on > .5f) & (g.V("On") < .5f), () => g.Set("Snap", 1f)); g.Set("On", on); Active(g, g.V("ShelfO"), on > .5f); Active(g, g.V("GripO"), on > .5f);
            g.Set("One", -1f); g.Set("Two", -1f);
            for (int i = 0; i < 7; i++) { var d = g.Let(Fig(4 + i)); g.Set("T" + i, ((X)(float)i - (many - 1f) * .5f) * CardStep); g.Set("U" + i, g.Pick(d > .5f, 1f, 0f)); float at = i; g.If((d > 1.5f) & (d < 2.5f), () => g.Set("One", at)); g.If(d > 2.5f, () => g.Set("Two", at)); }
            Active(g, g.V("BadgeA"), g.V("One") > -.5f); Active(g, g.V("BadgeB"), g.V("Two") > -.5f); var lit = g.Let(Fig(11) > .5f); Active(g, g.V("Lit"), lit); Active(g, g.V("Dim"), !lit); g.Set("Mark", Fig(12)); g.Set("Busy", Now(g) + .8f);
            g.If(on > .5f, () => { Stand(); Rest(); });
        });
        { var e = g.Add(new OnGrab()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.Set("Held", 1f); g.Set("Took", Now(g)); g.Set("Known", 0f); g.Set("Go", 1f); }
        { var e = g.Add(new OnRelease()); g.Wire(e.banterHeldEvents, g.V("Handle")); g.On(e, e.trigger); g.If(g.V("Held") > .5f, () => { g.Set("Held", 0f); g.Set("Go", 1f); g.Set("Moved", 1f); g.Tell(K("moved")); }); }
        g.Each<UV.Update>(() => {
            g.If(g.V("Busy") > Now(g), () => { // cards take their places, chosen ones a little higher
                var k = g.Let(g.Pick(g.V("Snap") > .5f, 1f, (X)1f - M("Exp", Delta(g) * -14f))); g.Set("Snap", 0f); Marks();
                for (int i = 0; i < 7; i++) {
                    string n = i.ToString(); var a = g.Let(g.Lerp(g.V("W" + n), g.V("T" + n), k)); var up = g.Let(g.Lerp(g.V("L" + n), g.V("U" + n), k)); g.Set("W" + n, a); g.Set("L" + n, up); var r = g.Let((X)CardR - up * .010f);
                    var p = g.Let(Vec(g, M("Sin", a * Mathf.Deg2Rad) * r, up * .040f + .079f, M("Cos", a * Mathf.Deg2Rad) * r - RailR)); var q = g.Let(Turned(0f, a)); Inside(g.V("C" + n), p, q); g.Put(g.V("F" + n), TraT, "localScale", Vec(g, 1f, 1f, g.V("U" + n) + 1f));
                    g.If(g.Abs(g.V("One") - (float)i) < .5f, () => Inside(g.V("BadgeAT"), p, q)); g.If(g.Abs(g.V("Two") - (float)i) < .5f, () => Inside(g.V("BadgeBT"), p, q));
                }
            });
            g.If(g.V("On") > .5f, () => {
                g.If(g.V("Held") > .5f, () => {
                    var b = g.V("Grip"); var right = g.Let(g.Get(b, TraT, "right")); var yaw = g.Let(M("Atan2", C(right, "z") * -1f, C(right, "x")) * Mathf.Rad2Deg); var tilt = g.Let(M("Asin", g.Clamp(C(g.Get(b, TraT, "forward"), "y") * -1f, -1f, 1f)) * Mathf.Rad2Deg);
                    g.If((g.V("Known") < .5f) & (Now(g) - g.V("Took") > .3f), () => { g.Set("OffYaw", g.V("Yaw") - yaw); g.Set("OffTilt", g.V("Tilt") - tilt); g.Set("Known", 1f); }); // from how the hand came to hold it, it turns with the hand
                    var to = g.Let(g.VSub(At(g, b), g.Fn(g.V("Shelf"), TraT, "TransformVector", new[] { VecT }, RailBar))); var off = g.Let(g.Flat(g.VSub(to, g.V("Eye")), Vector3.up)); var far = g.Let(g.Len(off));
                    var near = g.Let(g.VAdd(g.V("Eye"), g.VMul(g.Norm(off), g.Clamp(far, .30f, .80f)))); g.Set("ToP", Vec(g, C(near, "x"), g.Clamp(C(to, "y"), Hub.y + RailLow, Hub.y + RailTop), C(near, "z")));
                    g.If((g.V("Known") > .5f) & (g.Len(g.Flat(right, Vector3.up)) > .3f), () => { var see = g.Let(g.VSub(g.V("ToP"), Head(g))); var face = g.Let(M("Atan2", C(see, "x"), C(see, "z")) * Mathf.Rad2Deg);
                        g.Set("ToYaw", face + g.Clamp(M("DeltaAngle", face, yaw + g.V("OffYaw")), -60f, 60f)); g.Set("ToTilt", g.Clamp(tilt + g.V("OffTilt"), -20f, 40f)); });
                });
                g.If(g.V("Go") > .5f, () => {
                    var k = g.Let((X)1f - M("Exp", Delta(g) * -20f)); var turn = g.Let(M("DeltaAngle", g.V("Yaw"), g.V("ToYaw"))); g.Set("P", g.F(VecT, "Lerp", new[] { VecT, VecT, FloT }, g.V("P"), g.V("ToP"), k)); g.Set("Yaw", g.V("Yaw") + turn * k); g.Set("Tilt", g.Lerp(g.V("Tilt"), g.V("ToTilt"), k)); Stand();
                    g.If(g.V("Held") < .5f, () => { Rest(); g.If((g.Len(g.VSub(g.V("P"), g.V("ToP"))) < .002f) & (g.Abs(turn) < .1f), () => g.Set("Go", 0f)); });
                }, () => g.If(g.Len(g.VSub(At(g, g.V("Grip")), g.Fn(g.V("Shelf"), TraT, "TransformPoint", new[] { VecT }, RailBar))) > .003f, Rest));
                g.If((Now(g) > g.V("Look")) & (g.V("Held") < .5f), () => { g.Set("Look", Now(g) + .3f); g.If(g.V("Moved") < .5f, () => g.If(Now(g) < g.V("Sat"), Home), () => g.If(g.Len(g.Flat(g.VSub(Head(g), g.V("Eye")), Vector3.up)) > 1.1f, Home)); }); // just sat down: where the head comes to rest. Later: its player got up
            });
        });
    }
    // fitted with the SDK's own hand (EditorGrabPosePreview), bar 92 mm out from the wrist
    static readonly Grip RailGrip = new Grip { pos = new Vector3(0, -.0162f, -.0132f), turn = new Vector3(285, 0, 90), thumb = V4(0, .2f, .8f, -.75f), index = V4(.4f, .05f, .6f), middle = V4(.4f, .2f, .4f), ring = V4(.4f, 0, .6f), little = V4(.3f, 0, .5f) };
    static void HoloCards(Transform root) {
        AlpBuild.Tex(HP + "HoloCard.png", 512, false, false, TextureWrapMode.Repeat, 4); AlpBuild.Model(HP + "CardBox.fbx", false); AlpBuild.Model(HP + "CardRail.fbx", false);
        foreach (var n in new[] { "CardBox", "CardRail" }) { var model = AssetDatabase.LoadAssetAtPath<GameObject>(HP + n + ".fbx"); foreach (var f in model.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, model.transform.worldToLocalMatrix * f.transform.localToWorldMatrix); }
        Color ice = new Color(.36f, .93f, 1), violet = new Color(.66f, .42f, 1), pink = new Color(1, .36f, .80f), gold = new Color(1, .78f, .22f), amber = new Color(1, .50f, .16f), paper = new Color(.96f, 1, 1);
        Material blue = Holo("HoloAnswer", new Color(.012f, .045f, .095f, .93f), ice, violet, 1, false), blueShine = Holo("HoloAnswerShine", Color.clear, ice, violet, 0, true), dark = Holo("HoloQuestion", new Color(.030f, .008f, .050f, .95f), pink, violet, 1, false), darkShine = Holo("HoloQuestionShine", Color.clear, pink, violet, 0, true), sun = Holo("HoloStar", new Color(1, .74f, .20f, 1), new Color(1, .92f, .55f), gold, 0, false), sunShine = Holo("HoloStarShine", Color.clear, gold, amber, 0, true);
        var open = new AnimationCurve(new Keyframe(0, .02f), new Keyframe(.16f, .75f), new Keyframe(.25f, 1.04f), new Keyframe(.34f, 1)); var tall = new AnimationCurve(new Keyframe(0, .80f), new Keyframe(.20f, 1.03f), new Keyframe(.34f, 1));
        var home = G(root, "HoloCards", Vector3.zero); var hidden = new Vector3(CardTable.x, .5f, CardTable.z);
        var links = new List<(string, object)>(); Transform Card(Transform on, Vector3 at, string n, float w, float h, float lean, Material pane, Material shine, float size, Vector2 box, bool press) {
            var t = G(on, "AL_" + n, at, press ? 5 : 0); Id(t); if (press) { var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(w, h, .03f); }
            var fold = G(t, "Fold", Vector3.zero); fold.localRotation = Quaternion.Euler(lean, 0, 0); var a = Moves(t.gameObject, "CardOpen", ("Fold", "localScale.x", open), ("Fold", "localScale.y", tall), ("Fold", "localScale.z", AnimationCurve.Constant(0, .34f, 1))); a.playAutomatically = true;
            var r = Dress(G(fold, "Pane", Vector3.zero).gameObject, Pane("Pane" + Mathf.RoundToInt(w * 1000), Rounded(w, h), new Vector2(w, h) / 2, Mathf.Min(w, h) * .11f), pane); r.sharedMaterials = new[] { pane, shine };
            var words = Words(fold, "AL_" + n + "Text", new Vector3(0, h * .045f, -.004f), size, paper, box); Set(words.GetComponent<BSText>(), ("enableWordWrapping", true)); return t;
        }
        // the holder: its rail, the cards, the button in its frame, 1 and 2 for questions that want two cards, and the body in the hand
        var holder = G(home, "AL_CardHolder", Vector3.zero); Id(holder); var shelf = G(holder, "Shelf", hidden); Shape(shelf, "Rail", "CardRail", inside, Vector3.zero);
        for (int i = 0; i < 7; i++) { float q = (i - 3) * CardStep * Mathf.Deg2Rad; var t = Card(shelf, new Vector3(Mathf.Sin(q) * CardR, .079f, Mathf.Cos(q) * CardR - RailR), "Card" + i, .112f, .158f, 18, blue, blueShine, .115f, new Vector2(.094f, .120f), true); t.localRotation = Quaternion.Euler(0, (i - 3) * CardStep, 0); links.Add(("C" + i, t)); links.Add(("F" + i, t.Find("Fold"))); foreach (var n in new[] { "T", "U", "W", "L" }) links.Add((n + i, 0f)); }
        {   Color grey = new Color(.40f, .50f, .58f), leaf = new Color(.72f, 1, .66f); Material dim = Holo("HoloButton", new Color(.030f, .045f, .065f, .97f), grey, grey, 0, false), go = Holo("HoloButtonLit", new Color(.020f, .36f, .20f, 1), leaf, leaf, 0, false), goShine = Holo("HoloButtonLitShine", Color.clear, gold, leaf, 0, true);
            var t = G(shelf, "AL_CardConfirm", new Vector3(0, -.0445f, -.0374f), 5); t.localRotation = Quaternion.Euler(35, 0, 0); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(.262f, .060f, .012f); var face = Pane("Pane250", Rounded(.250f, .047f), new Vector2(.125f, .0235f), .007f);
            var off = G(t, "Dim", Vector3.zero); Dress(off.gameObject, face, dim); var lit = G(t, "Lit", Vector3.zero); lit.localScale = new Vector3(1, 1, 2); Dress(lit.gameObject, face, go).sharedMaterials = new[] { go, goShine }; lit.gameObject.SetActive(false); links.Add(("Dim", off.gameObject)); links.Add(("Lit", lit.gameObject));
            Words(t, "AL_CardConfirmText", new Vector3(0, 0, -.003f), .27f, paper, new Vector2(.236f, .042f)); }
        foreach (var (n, figure) in new[] { ("BadgeA", "1"), ("BadgeB", "2") }) {
            var t = G(shelf, n, new Vector3(0, .079f, 0)); var lean = G(t, "Fold", Vector3.zero); lean.localRotation = Quaternion.Euler(18, 0, 0); var disc = Enumerable.Range(0, 24).Select(i => new Vector2(Mathf.Cos(i * Mathf.PI / 12), Mathf.Sin(i * Mathf.PI / 12)) * .0145f).ToArray();
            Dress(G(lean, "Pane", new Vector3(0, .078f, -.005f)).gameObject, Pane("PaneBadge", disc, Vector2.one * .05f, .004f), sun); Words(lean, n + "Text", new Vector3(0, .078f, -.008f), .19f, paper, new Vector2(.03f, .03f), figure); t.gameObject.SetActive(false); links.Add((n, t.gameObject)); links.Add((n + "T", t)); }
        {   // the hand goes over the bar, the palm down, thumb and fingers round it. No weight, no picture: what one sees is the handle of the shelf
            var t = G(holder, "CardGrip", hidden + RailBar); Id(t); var body = t.gameObject.AddComponent<Rigidbody>(); body.mass = .25f; body.useGravity = false; body.interpolation = RigidbodyInterpolation.Interpolate; body.linearDamping = 2; body.angularDamping = 2; body.automaticCenterOfMass = false; body.centerOfMass = Vector3.zero; body.automaticInertiaTensor = false; body.inertiaTensor = Vector3.one * .0008f; t.gameObject.AddComponent<BSWorldObject>();
            Grips["rail"] = RailGrip; var handle = Handle(t, "HandleCardRail", "rail", o => { var c = o.gameObject.AddComponent<CapsuleCollider>(); c.direction = 0; c.radius = .024f; c.height = .15f; c.isTrigger = true; c.excludeLayers = 1 << 20; });
            links.AddRange(new (string, object)[] { ("Shelf", shelf), ("ShelfO", shelf.gameObject), ("Grip", t), ("GripO", t.gameObject), ("Body", body), ("Handle", handle) }); }
        for (int i = 0; i < 4; i++) links.Add(("A" + i, Card(home, hidden, "Answer" + i, .235f, .330f, 0, blue, blueShine, .245f, new Vector2(.198f, .250f), true).Find("Fold")));
        foreach (var n in new[] { "On", "Held", "Took", "Known", "Go", "Moved", "Look", "Busy", "Snap", "Mark", "Yaw", "Tilt", "ToYaw", "ToTilt", "OffYaw", "OffTilt", "Sat" }) links.Add((n, 0f)); foreach (var n in new[] { "Seat", "One", "Two" }) links.Add((n, -1f)); foreach (var n in new[] { "P", "ToP", "Eye" }) links.Add((n, Vector3.zero)); Run(holder.gameObject, "CardHolder", HolderGraph, links.ToArray());
        Card(home, hidden, "CardBlack", .74f, .40f, 0, dark, darkShine, .50f, new Vector2(.66f, .29f), false);
        { var t = G(home, "AL_CardStar", hidden); Id(t); var fold = G(t, "Fold", new Vector3(.098f, .150f, -.012f)); var a = Moves(t.gameObject, "CardOpen", ("Fold", "localScale.x", open), ("Fold", "localScale.y", tall), ("Fold", "localScale.z", AnimationCurve.Constant(0, .34f, 1))); a.playAutomatically = true; var r = Dress(G(fold, "Pane", Vector3.zero).gameObject, Pane("PaneStar", StarRim(.046f), Vector2.one * .046f, .012f), sun); r.sharedMaterials = new[] { sun, sunShine }; }
        Words(home, "AL_CardInfo", CardTable + Vector3.up * 1.03f, .62f, paper, new Vector2(1.5f, .24f));
        // the box on the table; its plate names those who made the game
        var b = G(root, "AL_CardBox", CardTable + new Vector3(.02f, .001f, .52f), 5); Id(b); var bc = b.gameObject.AddComponent<BoxCollider>(); bc.isTrigger = true; bc.center = new Vector3(0, .05f, 0); bc.size = new Vector3(.27f, .13f, .18f); var look = Shape(b, "Look", "CardBox", inside, Vector3.zero);
        var ends = look.GetComponentInChildren<MeshRenderer>().bounds; Debug.Log($"card box {ends.size}, middle {ends.center - b.position}");
        Run(b.gameObject, "CardBox", BoxGraph, ("Me", b), ("Sent", 0f));
        var plate = Words(b, "CardCredits", new Vector3(0, .0186f, .0952f), .068f, new Color(.10f, .05f, .015f), new Vector2(.19f, .042f), "<size=150%>HOLOGRAMS AGAINST HUMANITY</size>\nby falkrons and the AltspaceVR community\n<size=80%>after Cards Against Humanity. CC BY-NC-SA 4.0</size>"); plate.localRotation = Quaternion.LookRotation(new Vector3(0, -.819f, -.574f), new Vector3(0, .574f, -.819f));
    }
}
