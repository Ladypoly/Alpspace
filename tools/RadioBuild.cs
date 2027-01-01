using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Newtonsoft.Json.Linq; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UV = Unity.VisualScripting;

// The mountain radio (page/src/radio.ts): a box round every mountain that the app takes for a megaphone stage, so everybody in it is heard from one end to the other. All of them are off in the scene;
// the graph on AL_Radio opens the one the page names, on this player's machine alone:  Radio:on 0 to 9, -1 none. The page can't do it itself: it never learns of an object that is off when the scene loads.
// Joined to the ride tools by output/radio/join.sh. RadioBuild: RideBuild.Radio. It touches nothing in the scene but its own object.
public static partial class RideBuild {
    const float RadioRoom = 300, RadioEdge = 45; // metres of room round every course; where First Thaw's box begins, from the hut: behind the yard (its edge is at 29) and the terrace
    const int NoRay = 2; // Ignore Raycast
    static readonly Bounds AtHut = new Bounds { min = new Vector3(-60, -30, -130), max = new Vector3(60, 90, 41) }; // hut, terrace, yard, gondola, the trick ramp's start and its edge
    // in the scene's metres
    static Bounds RadioBox(Slope s, out List<Vector3> on) {
        var c = JObject.Parse(File.ReadAllText(s.Dir + "course.json")); var bend = Bend.Of(s.Dir); var at = Hub + s.At; on = new List<Vector3>(); var all = new List<Vector3>();
        foreach (var q in c["line"]) { on.Add(at + On(bend, P(q))); } all.AddRange(on);
        if (c["ways"] is JObject ways) foreach (var w in ways.Properties()) foreach (var q in w.Value) all.Add(at + On(bend, P(q))); foreach (var q in c["bells"]) all.Add(at + On(bend, P(q)));
        float half = c["halfWidth"] is JArray h ? h.Max(q => (float)q) : 40; foreach (var q in c["line"]) foreach (var side in new[] { -half, half }) all.Add(at + On(bend, P(q) + Vector3.right * side));
        if (c["open"] is JObject open) foreach (var q in open["sides"]) foreach (var side in new[] { -1f, 1f }) all.Add(at + new Vector3((float)q[1] + side * (float)open["wide"], all[0].y - at.y, Mathf.Clamp((float)q[0], 0, (float)c["finish"])));
        var homes = JObject.Parse(File.ReadAllText(R + "homes.json"))[s.Key == "slope" ? "village" : s.Key].Select(P).ToArray(); foreach (var q in homes) { all.Add(at + q); if (!s.Free) on.Add(at + q); }
        var b = new Bounds(all[0], Vector3.zero); foreach (var q in all) b.Encapsulate(q); b.Expand(RadioRoom * 2);
        if (s.Free) { var from = Hub.z + RadioEdge; b.min = new Vector3(b.min.x, b.min.y, from); on.RemoveAll(q => q.z < from); }
        return b;
    }
    public static string Radio() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; if (s.isDirty) return "somebody's work in the scene is not saved yet";
        var boxes = AlpSlope.All.Select(m => { var b = RadioBox(m, out var on); var bad = on.Where(q => !b.Contains(q)).ToArray(); if (bad.Length > 0) throw new Exception($"{m.Name}: {bad.Length} places of its course lie outside its box"); return (m.Name, b); }).ToArray();
        var hut = new Bounds(AtHut.center + Hub, AtHut.size); foreach (var (n, b) in boxes) if (b.Intersects(hut)) throw new Exception(n + "'s box reaches the hut");
        for (int i = 0; i < boxes.Length; i++) for (int k = 0; k < i; k++) if (boxes[i].b.Intersects(boxes[k].b)) throw new Exception(boxes[i].Name + " and " + boxes[k].Name + " share a place");
        foreach (var o in s.GetRootGameObjects().Where(o => o.name == "AL_Radio").ToArray()) UnityEngine.Object.DestroyImmediate(o);
        var root = new GameObject("AL_Radio").transform; Id(root); var g = new G(); var vs = root.gameObject.AddComponent<Variables>(); var said = "";
        for (int i = 0; i < boxes.Length; i++) {
            var t = G(root, "Radio" + boxes[i].Name, boxes[i].b.center, NoRay); t.gameObject.SetActive(false);
            var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = boxes[i].b.size; c.excludeLayers = ~0; /* nothing is ever told that it is in there: the app asks the box itself */ t.gameObject.AddComponent<BSMegaphoneVolume>();
            g.vars["Box" + i] = null; g.refs.Add("Box" + i); vs.declarations.Set("Box" + i, t.gameObject); said += $"{boxes[i].Name} {boxes[i].b.min - Hub:0} to {boxes[i].b.max - Hub:0}; ";
        }
        g.Hear("Radio:on", v => { var on = g.Let(v); for (int i = 0; i < boxes.Length; i++) g.Call(g.V("Box" + i), typeof(GameObject), "SetActive", new[] { typeof(bool) }, g.Abs(on - (float)i) < .5f); });
        var path = R + "Graphs/Radio.asset"; var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a);
        root.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(a); EditorUtility.SetDirty(vs); EditorSceneManager.MarkSceneDirty(s); return said + "saved " + EditorSceneManager.SaveScene(s);
    }
}
