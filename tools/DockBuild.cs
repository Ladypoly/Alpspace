using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Globalization; using BS; using Unity.VisualScripting; using Newtonsoft.Json.Linq;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// The gondola at the hut, where groups meet: it stands on its platform with open doors, leaves up the rope when the page says so (Dock:go) and the next
// one comes down. Same meshes and materials as the travelling cabin (CabinBuild.cs), so it costs the base world hardly anything. Its walls and floor to
// stand on are in the hut's ground (tools/hub_layout.py, hub_collision.py); while it is away a wall stands in the doorway. Who sits in it: page/src/heat.ts.
public static partial class RideBuild {
    public const float DockAway = 14; // seconds from "go" until the next one's doors are open; AWAY in page/src/game.ts
    const float DockTop = 78.4f, RopeAt = 4.72f, RopeEnd = 56.9f; // metres to the tower on the ridge, the rope's height here and there (tools/hub_bowl.py)
    static ScriptGraphAsset SaveDock(string path, string name = "Dock") {
        var g = new G(); foreach (var n in new[] { "Car", "Left", "Right", "Shut" }) { g.vars[n] = null; g.refs.Add(n); } g.vars["T"] = -1f; g.g.variables.Set("T", -1f);
        Type F1 = typeof(float), V3 = typeof(Vector3), T3 = typeof(Transform), M = typeof(Mathf);
        X One(X v) => g.Clamp(v, 0f, 1f); X At(X x, X y, X z) => g.F(V3, ".ctor", new[] { F1, F1, F1 }, x, y, z);
        void Bar(bool on) => g.Call(g.V("Shut"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)on));
        // somebody arrives in it: it stands there with its doors shut, and opens them when the fog has gone
        g.Hear(name + ":shut", v => { g.Set("T", -1f); g.Put(g.V("Car"), T3, "localPosition", At(0f, 0f, 0f)); g.Put(g.V("Right"), T3, "localPosition", At(0f, 0f, 0f)); g.Put(g.V("Left"), T3, "localPosition", At(0f, 0f, 0f)); Bar(true); });
        g.Hear(name + ":open", v => g.Set("T", DockAway - 1f));
        g.Hear(name + ":go", v => g.If(g.V("T") < 0f, () => { g.Set("T", 0f); g.Call(g.V("Shut"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)true)); }));
        g.Each<Update>(() => g.If(g.V("T") > -.5f, () => {
            g.Set("T", g.V("T") + g.Get(null, typeof(Time), "deltaTime")); var t = g.Let(g.V("T"));
            var d = g.Let(One(t / 1.2f) * (1f - One((t - (DockAway - 1f)) / 1f))); var open = g.Let((1f - d * d * (3f - d * 2f)) * .86f); // the doors, soft at both ends
            g.Put(g.V("Right"), T3, "localPosition", At(open, 0f, 0f)); g.Put(g.V("Left"), T3, "localPosition", At(-open, 0f, 0f));
            var a = g.Let(One(g.Pick(t < 7.25f, (t - 1.5f) / 5.5f, 1f - (t - 7.5f) / 5.5f))); var w = g.Let(a * a * (2f - a) * 1.1f); var k = g.Let(One(w)); // up over the ridge, and the next one down again
            g.Put(g.V("Car"), T3, "localPosition", At(0f, k * (RopeEnd - RopeAt) - k * (1f - k) * 8.8f - (w - k) * 30f, w * DockTop));
            g.If(t > DockAway, () => { g.Set("T", -1f); g.Call(g.V("Shut"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)false)); });
        }));
        var x = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !x; if (fresh) x = ScriptableObject.CreateInstance<ScriptGraphAsset>(); x.graph = g.g; if (fresh) AssetDatabase.CreateAsset(x, path); EditorUtility.SetDirty(x); AssetDatabase.SaveAssetIfDirty(x); return x;
    }
    // the fog right outside the windows, white at 1: the ride ends in it, and the gondola in the station comes out of it
    static ScriptGraphAsset SaveMist(string path) {
        var g = new G(); foreach (var n in new[] { "Is", "To" }) { g.vars[n] = 0f; g.g.variables.Set(n, 0f); } void Out() => g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)"_AlpMist"), g.V("Is"));
        g.Hear("Mist:to", v => g.Set("To", v)); g.Hear("Mist:set", v => { g.Set("To", v); g.Set("Is", v); Out(); });
        g.Each<Update>(() => { var gap = g.Let(g.V("To") - g.V("Is")); g.If(g.F(typeof(Mathf), "Abs", new[] { typeof(float) }, gap) > .0005f, () => { var step = g.Let(g.Get(null, typeof(Time), "deltaTime") * .85f); g.Set("Is", g.V("Is") + g.Clamp(gap, step * -1f, step)); Out(); }); });
        var x = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !x; if (fresh) x = ScriptableObject.CreateInstance<ScriptGraphAsset>(); x.graph = g.g; if (fresh) AssetDatabase.CreateAsset(x, path); EditorUtility.SetDirty(x); AssetDatabase.SaveAssetIfDirty(x); return x;
    }
    // one gondola of its own for all mountains: the page stands it behind the start of the chosen one. Its doors look down the course
    static void Station(Transform root) {
        var ink = new Color(1, .96f, .86f); var s = G(root, "AL_Station", new Vector3(0, -120, 0)); Id(s); Material inside = AssetDatabase.LoadAssetAtPath<Material>(C + "Cabin.mat"), outside = AssetDatabase.LoadAssetAtPath<Material>(C + "Gondola.mat") ?? inside;
        var car = G(s, "Car", Vector3.zero); var right = G(car, "Right", Vector3.zero); var left = G(car, "Left", Vector3.zero); DockPart(car, "Cabin_Room", inside); DockPart(car, "Gondola_Shell", outside); DockPart(right, "Gondola_Door", outside); DockPart(left, "Gondola_DoorL", outside); Fog(car); Rime(car); RouteArrived(car, true); { var b = G(car, "Board", new Vector3(0, 2.26f, 1.86f)); b.localEulerAngles = new Vector3(-11, 0, 0); Words(b, "AL_StationTrip", new Vector3(0, .135f, -.030f), 1.15f, new Color(1, .84f, .5f), new Vector2(1.6f, .14f), ""); } right.localPosition = Vector3.right * .86f; left.localPosition = Vector3.left * .86f;
        DockPart(s, "Gondola_Stand", outside); DockPart(s, "Gondola_Mast", outside);
        var sign = G(s, "Sign", new Vector3(-1.85f, 1.75f, -3.3f)); sign.localRotation = Quaternion.LookRotation(new Vector3(-.5f, 0, .87f)); Words(sign, "AL_StationSign", new Vector3(0, 0, -.03f), 1.9f, ink, new Vector2(1.6f, .88f));
        void Wall(string n, Vector3 at, Vector3 size) { var t = G(s, n, at); t.gameObject.AddComponent<BoxCollider>().size = size; }
        Wall("Floor", new Vector3(0, -.15f, -.95f), new Vector3(3.2f, .3f, 6.4f)); Wall("Front", new Vector3(0, 1.3f, 2.3f), new Vector3(3.2f, 2.8f, .2f)); foreach (var x in new[] { -1f, 1f }) { Wall("Side", new Vector3(x * 1.6f, 1.3f, 0), new Vector3(.2f, 2.8f, 4.6f)); Wall("Post", new Vector3(x * 1.22f, 1.3f, -2.33f), new Vector3(.66f, 2.8f, .16f)); }
        var shut = G(s, "Shut", new Vector3(0, 1.2f, -2.33f)); shut.gameObject.AddComponent<BoxCollider>().size = new Vector3(1.9f, 3, .16f); shut.gameObject.SetActive(false);
        var here = G(s, "AL_StationOut", new Vector3(0, 1.2f, -4.1f)); Page<BSColliderEvents>(here); { var c = here.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(4.4f, 2.6f, 2.6f); }
        var click = G(s, "AL_StationGo", new Vector3(0, 1.3f, -2.75f), 5); Id(click); { var c = click.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(1.8f, 2.4f, .2f); }
        var sm = s.gameObject.AddComponent<ScriptMachine>(); sm.nest.SwitchToMacro(SaveDock(R + "Graphs/Station.asset", "Station")); var v = s.GetComponent<Variables>().declarations; v.Set("Car", car); v.Set("Left", left); v.Set("Right", right); v.Set("Shut", shut.gameObject);
        G(root, "Mist", Vector3.zero).gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(SaveMist(R + "Graphs/Mist.asset"));
    }
    static MeshRenderer Rime(Transform car) { var r = DockPart(car, "Cabin_Frost", AssetDatabase.LoadAssetAtPath<Material>(C + "Frost.mat")); if (r) r.transform.localScale = Vector3.one; return r; } // ice at the edges of the windows
    static void Fog(Transform car) { var m = AssetDatabase.LoadAssetAtPath<Material>(C + "Mist.mat"); if (m) DockPart(car, "Gondola_Mist", m); else Debug.Log("the gondola lacks its fog"); }
    // where that gondola stands on each mountain: behind the row of boards, on snow, clear of everything
    public static string Spots() { AlpStage.All(); return StationSpots(); }
    static string StationSpots() {
        var all = new List<string>(); var log = ""; Physics.SyncTransforms();
        foreach (var q in AlpSlope.All) {
            float best = 1e9f; Vector3 at = default; bool any = false;
            for (float z = RideGraph.Park - 9; z >= RideGraph.Park - 13; z -= 1) for (int k = 0; k < 9; k++) { float x = (k + 1) / 2 * (k % 2 == 0 ? 1.5f : -1.5f); var o = q.At + new Vector3(x, 0, z); float lo = 1e9f, hi = -1e9f; bool ok = true;
                foreach (var dx in new[] { -1.8f, 0, 1.8f }) foreach (var dz in new[] { -2.4f, 0, 2.4f, 4.4f }) { float y; try { y = Snow(o.x + dx, o.z + dz, q.At.y + 900) - q.At.y; } catch { ok = false; break; } lo = Mathf.Min(lo, y); hi = Mathf.Max(hi, y); }
                if (!ok) continue; int hits = Physics.OverlapBox(AlpBuild.Hub + q.At + new Vector3(x, hi + 1.9f, z + .9f), new Vector3(2, 1.6f, 3.4f)).Count(c => !c.isTrigger); float bad = (hi - lo) * 4 + Mathf.Abs(x) * .3f + Mathf.Abs(z - RideGraph.Park + 9) * .3f + hits * 30; if (bad < best) { best = bad; any = true; at = new Vector3(x, hi + .12f, z); } }
            log += $"{q.Key}: {(any ? at.ToString("F1") + " cost " + best.ToString("F1") : "NOWHERE")}\n"; if (any) all.Add(string.Format(CultureInfo.InvariantCulture, "\"{0}\":[{1:0.##},{2:0.##},{3:0.##}]", q.Id == "village" ? "village" : q.Key, at.x, at.y, at.z));
        }
        File.WriteAllText(R + "stations.json", "{" + string.Join(",", all) + "}\n"); return log;
    }
    static Mesh Arrow() { // a thick arrow pointing down at the platform
        var path = R + "DockArrow.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh { name = "DockArrow" }; m.Clear();
        var p = new[] { new Vector2(0, -.55f), new Vector2(.5f, 0), new Vector2(.2f, 0), new Vector2(.2f, .55f), new Vector2(-.2f, .55f), new Vector2(-.2f, 0), new Vector2(-.5f, 0) }; var v = new List<Vector3>(); var tri = new List<int>(); int N = p.Length; var flat = new[] { 0, 6, 1, 5, 4, 3, 5, 3, 2 };
        foreach (var z in new[] { -.09f, .09f }) { int b = v.Count; v.AddRange(p.Select(q => new Vector3(q.x, q.y, z))); for (int i = 0; i < flat.Length; i += 3) tri.AddRange(z < 0 ? new[] { b + flat[i], b + flat[i + 1], b + flat[i + 2] } : new[] { b + flat[i], b + flat[i + 2], b + flat[i + 1] }); }
        for (int i = 0; i < N; i++) { int j = (i + 1) % N, b = v.Count; v.AddRange(new[] { new Vector3(p[i].x, p[i].y, -.09f), new Vector3(p[j].x, p[j].y, -.09f), new Vector3(p[j].x, p[j].y, .09f), new Vector3(p[i].x, p[i].y, .09f) }); tri.AddRange(new[] { b, b + 1, b + 2, b, b + 2, b + 3 }); }
        m.SetVertices(v); m.SetTriangles(tri, 0); m.RecalculateNormals(); m.RecalculateBounds(); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static MeshRenderer DockPart(Transform p, string mesh, Material m, float side = 1) {
        var a = AssetDatabase.LoadAssetAtPath<Mesh>(C + mesh + ".asset"); if (!a) { Debug.Log("the gondola lacks " + mesh); return null; }
        var t = G(p, mesh, Vector3.zero); t.localScale = Vector3.one * Unit; if (side < 0) t.localRotation = Quaternion.identity; t.gameObject.AddComponent<MeshFilter>().sharedMesh = a; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return r;
    }
    static void Dock(Transform root) {
        var o = hubj["cableCar"]; var ink = new Color(1, .96f, .86f); var dock = G(root, "Dock", P(o["gondola"])); dock.localEulerAngles = new Vector3(0, 90, 0); // its front window looks up the slope behind the hut, its doors at the terrace
        Material inside = AssetDatabase.LoadAssetAtPath<Material>(C + "Cabin.mat"), outside = AssetDatabase.LoadAssetAtPath<Material>(C + "Gondola.mat") ?? inside;
        var car = G(dock, "Car", Vector3.zero); var near = new List<Renderer>(); void Has(Renderer r) { if (r) near.Add(r); }
        Has(DockPart(car, "Cabin_Room", inside)); Has(DockPart(car, "Gondola_Shell", outside)); Fog(car); Has(Rime(car)); var right = G(car, "Right", Vector3.zero); var left = G(car, "Left", Vector3.zero); Has(DockPart(right, "Gondola_Door", outside)); Has(DockPart(left, "Gondola_DoorL", outside));
        right.localPosition = Vector3.right * .86f; left.localPosition = Vector3.left * .86f;
        // inside: where it goes and when, on the board over the front window, and the button under it
        var board = G(car, "Board", new Vector3(0, 2.26f, 1.86f)); board.localEulerAngles = new Vector3(-11, 0, 0); near.Add(Words(board, "AL_DockInfo", new Vector3(0, 0, -.026f), .95f, ink, new Vector2(1.66f, .34f)).GetComponent<Renderer>());
        var go = G(car, "AL_DockLeave", new Vector3(0, .98f, 1.98f), 5); Id(go); { var c = go.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(.8f, .32f, .2f); } Plate(go, "Leave", .74f, .24f, Vector3.zero); Words(go, "AL_DockLeaveText", new Vector3(0, 0, -.02f), 1.05f, new Color(1, .84f, .25f), new Vector2(.7f, .2f), "LEAVE NOW");
        var far = DockPart(car, "Gondola_Far", outside); AlpBuild.Detail(car.gameObject, new Vector3(0, 1.5f, 0), 24, near.ToArray(), far ? new Renderer[] { far } : null);
        // the platform and its sign
        var stand = DockPart(dock, "Gondola_Stand", outside); var sign = G(dock, "AL_DockBoard", new Vector3(-1.85f, 1.75f, -3.3f), 5); sign.localRotation = Quaternion.LookRotation(new Vector3(-.5f, 0, .87f)); Id(sign); { var c = sign.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(1.9f, 1.15f, .3f); }
        Words(sign, "AL_DockSign", new Vector3(0, 0, -.03f), 1.75f, ink, new Vector2(1.6f, .88f));
        // stepping in, by foot or by a click on the doorway
        var here = G(dock, "AL_DockIn", new Vector3(0, 1.2f, .1f)); Page<BSColliderEvents>(here); { var c = here.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(2.7f, 2.2f, 3.9f); }
        var click = G(dock, "AL_DockGo", new Vector3(0, 1.3f, -2.62f), 5); Id(click); { var c = click.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(3.2f, 2.6f, .3f); }
        var shut = G(dock, "Shut", new Vector3(0, 1.2f, -2.33f)); shut.gameObject.AddComponent<BoxCollider>().size = new Vector3(1.9f, 3, .16f); shut.gameObject.SetActive(false);
        { var t = G(dock, "AL_DockArrow", new Vector3(0, 3.1f, -3.3f)); Id(t); var m = Mat("Dock arrow", "Ghost"); m.SetColor("_Tint", new Color(1.6f, 1.05f, .2f)); m.SetFloat("_Fill", .55f); t.gameObject.AddComponent<MeshFilter>().sharedMesh = Arrow(); var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; t.localEulerAngles = new Vector3(0, 25, 0); }
        var sm = dock.gameObject.AddComponent<ScriptMachine>(); sm.nest.SwitchToMacro(SaveDock(R + "Graphs/Dock.asset")); var v = dock.GetComponent<Variables>().declarations; v.Set("Car", car); v.Set("Left", left); v.Set("Right", right); v.Set("Shut", shut.gameObject);
    }
}
