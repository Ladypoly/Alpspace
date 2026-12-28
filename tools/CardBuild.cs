using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEngine; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// Holograms Against Humanity at the round table of the hut: one hand of seven, four answers, the question, the winner's star and a line over the table, all of them each
// player's own (the page lays them out: page/src/hahplay.ts), and the box with the lens on the table, which one presses to join. Rules: hah.ts, cards: hahdeck.json.
// Pictures and box: tools/card_tex.py, tools/hub_cards.py. Part of RideBuild.HutPlay.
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
    static void HoloCards(Transform root) {
        AlpBuild.Tex(HP + "HoloCard.png", 512, false, false, TextureWrapMode.Repeat, 4); AlpBuild.Model(HP + "CardBox.fbx", false);
        Color ice = new Color(.36f, .93f, 1), violet = new Color(.66f, .42f, 1), pink = new Color(1, .36f, .80f), gold = new Color(1, .78f, .22f), amber = new Color(1, .50f, .16f), paper = new Color(.96f, 1, 1);
        Material blue = Holo("HoloAnswer", new Color(.012f, .045f, .095f, .93f), ice, violet, 1, false), blueShine = Holo("HoloAnswerShine", Color.clear, ice, violet, 0, true), dark = Holo("HoloQuestion", new Color(.030f, .008f, .050f, .95f), pink, violet, 1, false), darkShine = Holo("HoloQuestionShine", Color.clear, pink, violet, 0, true), sun = Holo("HoloStar", new Color(1, .74f, .20f, 1), new Color(1, .92f, .55f), gold, 0, false), sunShine = Holo("HoloStarShine", Color.clear, gold, amber, 0, true);
        var open = new AnimationCurve(new Keyframe(0, .02f), new Keyframe(.16f, .75f), new Keyframe(.25f, 1.04f), new Keyframe(.34f, 1)); var tall = new AnimationCurve(new Keyframe(0, .80f), new Keyframe(.20f, 1.03f), new Keyframe(.34f, 1));
        var home = G(root, "HoloCards", Vector3.zero); var hidden = new Vector3(CardTable.x, .5f, CardTable.z);
        Transform Card(string n, float w, float h, float lean, Material pane, Material shine, float size, Vector2 box, bool press) {
            var t = G(home, "AL_" + n, hidden, press ? 5 : 0); Id(t); if (press) { var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(w, h, .03f); }
            var fold = G(t, "Fold", Vector3.zero); fold.localRotation = Quaternion.Euler(lean, 0, 0); var a = Moves(t.gameObject, "CardOpen", ("Fold", "localScale.x", open), ("Fold", "localScale.y", tall), ("Fold", "localScale.z", AnimationCurve.Constant(0, .34f, 1))); a.playAutomatically = true;
            var r = Dress(G(fold, "Pane", Vector3.zero).gameObject, Pane("Pane" + Mathf.RoundToInt(w * 1000), Rounded(w, h), new Vector2(w, h) / 2, Mathf.Min(w, h) * .11f), pane); r.sharedMaterials = new[] { pane, shine };
            var words = Words(fold, "AL_" + n + "Text", new Vector3(0, h * .045f, -.004f), size, paper, box); Set(words.GetComponent<BSText>(), ("enableWordWrapping", true)); return t;
        }
        for (int i = 0; i < 7; i++) Card("Card" + i, .112f, .158f, 18, blue, blueShine, .115f, new Vector2(.094f, .120f), true);
        for (int i = 0; i < 4; i++) Card("Answer" + i, .235f, .330f, 0, blue, blueShine, .245f, new Vector2(.198f, .250f), true);
        Card("CardBlack", .74f, .40f, 0, dark, darkShine, .50f, new Vector2(.66f, .29f), false);
        { var t = G(home, "AL_CardStar", hidden); Id(t); var fold = G(t, "Fold", new Vector3(.098f, .150f, -.012f)); var a = Moves(t.gameObject, "CardOpen", ("Fold", "localScale.x", open), ("Fold", "localScale.y", tall), ("Fold", "localScale.z", AnimationCurve.Constant(0, .34f, 1))); a.playAutomatically = true; var r = Dress(G(fold, "Pane", Vector3.zero).gameObject, Pane("PaneStar", StarRim(.046f), Vector2.one * .046f, .012f), sun); r.sharedMaterials = new[] { sun, sunShine }; }
        Words(home, "AL_CardInfo", CardTable + Vector3.up * 1.03f, .62f, paper, new Vector2(1.5f, .24f));
        // the box on the table; its plate names those who made the game
        var src = AssetDatabase.LoadAssetAtPath<GameObject>(HP + "CardBox.fbx"); foreach (var f in src.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix);
        var b = G(root, "AL_CardBox", CardTable + new Vector3(.02f, .001f, .52f), 5); Id(b); var bc = b.gameObject.AddComponent<BoxCollider>(); bc.isTrigger = true; bc.center = new Vector3(0, .05f, 0); bc.size = new Vector3(.27f, .13f, .18f); var look = Shape(b, "Look", "CardBox", inside, Vector3.zero);
        var ends = look.GetComponentInChildren<MeshRenderer>().bounds; Debug.Log($"card box {ends.size}, middle {ends.center - b.position}");
        Run(b.gameObject, "CardBox", BoxGraph, ("Me", b), ("Sent", 0f));
        var plate = Words(b, "CardCredits", new Vector3(0, .0186f, .0952f), .068f, new Color(.10f, .05f, .015f), new Vector2(.19f, .042f), "<size=150%>HOLOGRAMS AGAINST HUMANITY</size>\nby falkrons and the AltspaceVR community\n<size=80%>after Cards Against Humanity. CC BY-NC-SA 4.0</size>"); plate.localRotation = Quaternion.LookRotation(new Vector3(0, -.819f, -.574f), new Vector3(0, .574f, -.819f));
    }
}
