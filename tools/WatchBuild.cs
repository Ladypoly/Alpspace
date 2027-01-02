using System; using System.Collections.Generic; using System.IO; using System.Linq;
using BS; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

// The flying lift chairs of those who look on (page/src/watch.ts): four seats under a balloon, a manul sewn from cloth (tools/watch/chair.py). A chair never flies freely: each mountain has a
// rope down it, worked out beforehand to be clear of everything and in sight of the riders (tools/watch/rail.py, checked by sim.py), and side ropes where a side way is out of the main one's
// sight. The graph only finds out how far along it the friend is and keeps the chair so far behind. Under arches and in tunnels the cat breathes out and lies small and flat over the seats: how
// full it is stands on the rope, too ("Cat").
// Every page works that out for itself from the friend's board, which is sent round anyway, so nothing of the chair is: a seat holds whoever sits in it to each page's own copy.
// The page says, c being the chair: Watch<c>:who (board, -1 nobody: gone), :from (how far down the friend is, right at the start), :at (the same, as often as the friend says it), :row (the how many-th behind the same friend), 
// :rest (1: the friend is between two boards or off them: wait here), :jump (go there at once, said while the view is black),
// :sit (seat + 1, 0 up), :steady (1: never turns by itself), :ring. Ropes:map says which mountain. Back come watchfar:<c> and watchturn:<c>: please black out and say :jump
public static class WatchBuild {
    public const int Cars = 8, Seats = 4; public const float Back = 11f, Row = 9f, Stiff = 1.2f, Push = 9f, Turn = 25f, Far = 45f, Lost = 90f, Fork = 3f, Steady = 75f, Dead = 12f, Hidden = 1.3f, Woe = 32f, Calms = .8f, Fill = 2.4f; // the same numbers as in sim.py
    const float Astray = 180f; // so far from where the friend says they are, their board on this page does not count
    const string Dir = "Assets/Alpspace/Watch/"; static readonly Type T3 = typeof(Transform), F1 = typeof(float), Cu = typeof(AnimationCurve), Go = typeof(GameObject), Q4 = typeof(Quaternion), V3 = typeof(Vector3);
    static readonly Vector3 Hub = new Vector3(0, 2560, -1250);

    // one graph for all eight; what is a chair's own sits on it as variables. Skin is what one sees: its height says how full the cat is, its width how far the bell swings (AlpWatch.shader)
    public static FlowGraph Graph(int c) {
        var g = new G(); foreach (var (n, v) in new (string, object)[] { ("Who", -1f), ("S", 0f), ("P", 0f), ("V", 0f), ("FV", 0f), ("RowN", 0f), ("Yaw", 0f), ("Hold", 0f), ("Sat", 0f), ("Wait", 0f), ("Scan", 0f), ("RopeN", 0f), ("Fresh", 0f), ("Best", -1f), ("Much", 0f), ("Calm", 0f), ("Slip", Vector3.zero), ("Go", 0f), ("Line", 0f), ("Hid", 0f), ("WoeN", 0f), ("Cat", 1f), ("Swing", 0f), ("Look", Vector3.forward), ("Here", Vector3.zero), ("Mate", Vector3.zero), ("Odd", 0f), ("Rest", 0f), ("Settle", 0f), ("Told", -999f), ("ToldAt", 0f), ("BV", 0f), ("BS", 0f), ("Bad", 0f), ("Blind", 0f), ("Stray", 0f) }) { g.vars[n] = v; g.g.variables.Set(n, v); }
        foreach (var n in new[] { "Ropes", "Boards", "Body", "Seat0", "Seat1", "Seat2", "Seat3", "Bell", "Skin", "Sled", "Map", "Main", "Rope", "Hud", "Desk" }) { g.vars[n] = null; g.refs.Add(n); } X V(string n) => g.V(n);
        X Kid(X t, X i) => g.Fn(t, T3, "GetChild", new[] { typeof(int) }, g.Int(i)); X GoOf(X t) => g.Get(t, typeof(Component), "gameObject"); void Show(X o, bool on) => g.Call(o, Go, "SetActive", new[] { typeof(bool) }, new X((object)on));
        X Along(X rope, string axis, X s) => g.Fn(g.Of(rope, axis), Cu, "Evaluate", new[] { F1 }, s);
        X At(X rope, X s) => g.F(V3, "op_Addition", new[] { V3, V3 }, g.F(V3, "op_Addition", new[] { V3, V3 }, g.VMul(Vector3.right, Along(rope, "X", s)), g.VMul(Vector3.up, Along(rope, "Y", s))), g.VMul(Vector3.forward, Along(rope, "Z", s)));
        X Wanted() => V("S") - Back - V("WoeN") - V("RowN") * Row;
        X Clock() => g.Get(null, typeof(Time), "time"); string id = "Watch" + c;
        g.Hear("Ropes:map", v => { g.Set("Map", GoOf(Kid(V("Ropes"), v))); g.Set("Main", GoOf(Kid(Kid(V("Ropes"), v), 0f))); g.Set("Rope", V("Main")); g.Set("RopeN", 0f); });
        g.Hear(id + ":who", v => { g.Set("Who", v); Show(V("Sled"), true); g.If(v < -.5f, () => Show(V("Sled"), false)); });
        g.Hear(id + ":from", v => { g.Set("S", v); g.Set("Fresh", 1f); g.Set("Told", v); g.Set("BS", v); g.Set("BV", 0f); g.Set("ToldAt", -999f); g.Set("Blind", 0f); }); // how old that number is nobody says: no speed is read from it
        g.Hear(id + ":at", v => g.If((V("ToldAt") < -998f) | (Clock() - V("ToldAt") > .45f), () => { // a beacon of the friend: from two of them comes how fast they are. One right after another says nothing about that
            var took = g.Let(g.Clamp(Clock() - V("ToldAt"), .2f, 6f)); var fast = g.Let(g.Clamp((v - V("Told")) / took, 0f, 70f));
            g.If((V("Told") < -998f) | (g.Abs(v - V("Told")) > 300f), () => { g.Set("BS", v); g.Set("BV", 0f); }, () => g.If(V("ToldAt") > -998f, () => g.Set("BV", g.Pick(V("BV") < .1f, fast, V("BV") * .4f + fast * .6f)))); g.Set("Told", v); g.Set("ToldAt", Clock()); }));
        g.Hear(id + ":row", v => g.Set("RowN", v));
        g.Hear(id + ":rest", v => g.Set("Rest", v));
        g.Hear(id + ":steady", v => g.Set("Hold", v));
        g.Hear(id + ":jump", v => g.Set("Fresh", 1f));
        g.Hear(id + ":sit", v => {
            for (int i = 0; i < Seats; i++) { int k = i; g.If((V("Sat") > k + .5f) & (V("Sat") < k + 1.5f) & (g.Abs(v - V("Sat")) > .5f), () => g.Call(V("Seat" + k), typeof(BSSeat), "_Stand", Type.EmptyTypes)); }
            for (int i = 0; i < Seats; i++) { int k = i; g.If((v > k + .5f) & (v < k + 1.5f), () => g.Call(V("Seat" + k), typeof(BSSeat), "_Sit", Type.EmptyTypes)); }
            g.Set("Sat", v);
        });
        g.Hear(id + ":ring", v => { g.Call(V("Bell"), typeof(AudioSource), "Play", Type.EmptyTypes); g.Set("Swing", 1f); });

        g.Each<FixedUpdate>(() => g.If((V("Who") > -.5f) & g.Get(V("Sled"), Go, "activeSelf"), () => g.IfThere(V("Main"), () => {
            var dt = g.Let(g.Get(null, typeof(Time), "fixedDeltaTime")); var hill = g.Let(g.Get(V("Map"), Go, "transform"));
            var rides = g.Let(g.Fn(hill, T3, "InverseTransformPoint", new[] { V3 }, g.Get(Kid(V("Boards"), V("Who")), T3, "position")));
            // whose board is suddenly somewhere else has got off it, or was carried: where they were counts until the page says so, or for a moment
            // Where they say they are counts when their board here is far from there (never sent, left behind, taken over by somebody), and when the search along the rope has run into a bend and stays there
            var age = g.Let(g.Clamp(Clock() - V("ToldAt"), 0f, 2.5f)); var told = g.Let(V("Told") > -998f); g.If(told, () => g.Set("BS", g.Clamp(V("BS") + (g.Pick(age < 2.5f, V("BV"), 0f) + (V("Told") + V("BV") * age - V("BS")) * 2f) * dt, 0f, g.Of(V("Main"), "B"))));
            var guess = g.Let(At(V("Main"), V("BS"))); var off = g.Let(told & (g.Len(g.Flat(g.VSub(rides, guess), Vector3.up)) > Astray)); g.Set("Bad", g.Pick(off, V("Bad") + dt, 0f)); var blind = g.Let(off & ((V("Bad") > .6f) | (V("Fresh") > .5f)));
            g.Set("Stray", g.Pick(told & (g.Abs(V("S") - V("BS")) > Astray), V("Stray") + dt, 0f)); g.If((V("Stray") > 1f) | ((V("Stray") > 0f) & (V("Fresh") > .5f)), () => { g.Set("S", V("BS")); g.Set("Stray", 0f); });
            g.If(blind, () => { g.Set("Mate", guess); g.Set("Odd", 0f); g.Set("Blind", 1f); }, () => { g.If(V("Blind") > .5f, () => { g.Set("Blind", 0f); g.Set("Mate", rides); });
            g.Set("Odd", g.Pick((g.Len(g.VSub(rides, V("Mate"))) < 25f) | (V("Fresh") > .5f), 0f, V("Odd") + dt)); g.If((V("Rest") < .5f) & ((V("Odd") < dt * .5f) | (V("Odd") > 1.5f)), () => g.Set("Mate", rides)); }); var friend = g.Let(V("Mate"));
            // how far along the friend is: a step towards the place on the rope that lies square beside them. At most three metres, 150 m/s
            var s = g.Let(V("S")); var on = g.Let(g.Pick(s > g.Of(V("Rope"), "B"), V("Main"), V("Rope"))); var a = g.Let(At(on, s)); var d = g.Let(g.VMul(g.VSub(At(on, s + 1f), At(on, s - 1f)), .5f)); var flat = g.Let(g.Flat(d, Vector3.up));
            var step = g.Let(g.Clamp(g.Dot(g.VSub(friend, a), flat) / (g.Dot(flat, flat) + .0001f), -3f, 3f)); g.Set("S", g.Clamp(s + step, 0f, g.Of(V("Main"), "B")));
            g.Set("FV", V("FV") + (g.Clamp(step / dt, -150f, 150f) - V("FV")) * dt * g.Pick(V("Settle") > 0f, 10f, 3f));
            // whoever slips back gets a little more distance, a seat with an overview, that melts again
            g.Set("WoeN", g.Clamp(V("WoeN") + g.Clamp(step * -1f, 0f, 3f) - Calms * dt, 0f, Woe));
            // the chair: drawn along softly, never backwards: it waits, and looks round to them
            var gap = g.Let(Wanted() - V("P")); g.Set("V", g.Clamp(V("V") + g.Clamp(gap * Stiff * Stiff + (g.Clamp(V("FV"), 0f, 60f) - V("V")) * 2f * Stiff, -Push, Push) * dt, 0f, 60f)); g.Set("P", g.Clamp(V("P") + V("V") * dt, 0f, g.Of(V("Main"), "B")));
            g.If(V("Settle") > 0f, () => { g.Set("Settle", V("Settle") - dt); g.Set("V", g.Clamp(V("FV"), 0f, 60f)); g.Set("P", g.Clamp(Wanted(), 0f, g.Of(V("Main"), "B"))); }); // just come: first right along with them, until their speed is known
            g.Set("Wait", V("Wait") - dt); g.Set("Calm", V("Calm") - dt);
            g.If(((gap > Far) | (gap < -Lost)) & (V("Fresh") < .5f) & (V("Wait") < 0f), () => { g.Set("Wait", 1.5f); g.If(V("Sat") > .5f, () => g.Tell(g.Text("watchfar:{0}", new X((object)c))), () => g.Set("Fresh", 1f)); }); // nobody of this page sits in it: straight there
            var jump = g.Let(V("Fresh") > .5f); g.If(jump, () => { g.Set("WoeN", 0f); /* the distance for a slip was the last friend's */ g.Set("P", g.Clamp(Wanted(), 0f, g.Of(V("Main"), "B"))); g.Set("V", g.Clamp(V("FV"), 0f, 40f)); g.Set("Slip", Vector3.zero); g.Set("Settle", .6f); g.If(V("Go") > .5f, () => { g.Set("RopeN", V("Go") - 1f); g.Set("Rope", GoOf(Kid(hill, V("Go") - 1f))); }, () => { g.Set("RopeN", 0f); g.Set("Rope", V("Main")); }); g.Set("Go", 0f); });
            // out of sight? Looked up five times a second
            g.Set("Hid", V("Hid") + dt); var hides = g.Call(null, typeof(Physics), "Linecast", new[] { V3, V3, typeof(int), typeof(QueryTriggerInteraction) }, g.Fn(hill, T3, "TransformPoint", new[] { V3 }, g.VAdd(V("Here"), Vector3.up * 1.15f)), g.VAdd(g.Fn(hill, T3, "TransformPoint", new[] { V3 }, friend), Vector3.up * .9f), new X((object)RideGraph.Ground), new X((object)QueryTriggerInteraction.Ignore)); g.If(!new X(hides.result), () => g.Set("Hid", 0f));
            // which rope: is the friend nearer to where one rides this way or that. One of them is looked at in every step; after the last the best is taken. While two ropes still lie together
            // the chair changes over unseen (Slip fades what lies between them); later only when the friend has been out of sight for a while, by a blink
            X Lane(X rope, string w, X at_) { var q = g.VSub(friend, g.F(V3, "op_Addition", new[] { V3, V3 }, g.VMul(Vector3.right, Along(rope, w + "X", at_)), g.VMul(Vector3.forward, Along(rope, w + "Z", at_)))); return g.Len(g.Flat(q, Vector3.up)); }
            var side = g.Let(V("RopeN") > .5f); g.If(side & (V("P") > g.Of(V("Rope"), "B") - .01f), () => { g.Set("Rope", V("Main")); g.Set("RopeN", 0f); });
            var many = g.Let(g.Get(hill, T3, "childCount")); g.If(many > 1.5f, () => {
                g.Set("Scan", V("Scan") + 1f); g.If(V("Scan") > many - .5f, () => {
                    g.If((V("Best") > .5f) & (V("RopeN") < .5f) & (V("Much") > Fork) & (V("P") < g.Of(GoOf(Kid(hill, g.Clamp(V("Best"), 0f, 40f))), "Until")), () => {
                        var to = g.Let(GoOf(Kid(hill, V("Best")))); g.Set("Slip", g.VSub(At(V("Main"), V("P")), At(to, V("P")))); g.Set("Rope", to); g.Set("RopeN", V("Best"));
                    }, () => g.If((V("Best") > -.5f) & (V("Much") > Fork) & (V("Hid") > Hidden) & (V("FV") > 3f) & (V("Calm") < 0f), () => { g.Set("Go", V("Best") + 1f); g.Set("Hid", 0f); g.Set("Calm", 6f); g.If(V("Sat") > .5f, () => g.Tell(g.Text("watchfar:{0}", new X((object)c))), () => g.Set("Fresh", 1f)); }));
                    g.Set("Scan", 0f); g.Set("Best", -1f); g.Set("Much", 0f);
                });
                g.If(V("Scan") < .5f, () => g.If((V("RopeN") > .5f) & (V("P") < g.Of(V("Rope"), "B") - 30f), () => { var more = g.Let(Lane(V("Rope"), "W", V("S")) - Lane(V("Rope"), "M", V("S"))); g.If(more > V("Much"), () => { g.Set("Much", more); g.Set("Best", 0f); }); }), () => {
                    var r = g.Let(GoOf(Kid(hill, V("Scan")))); g.If((g.Abs(V("Scan") - V("RopeN")) > .5f) & (V("P") > g.Of(r, "A") - .01f) & (V("P") < g.Of(r, "B") - 40f), () => {
                        g.If(V("RopeN") > .5f, () => g.Set("Line", Lane(V("Rope"), "W", V("S"))), () => g.Set("Line", Lane(r, "M", V("S")))); var more = g.Let(V("Line") - Lane(r, "W", V("S"))); g.If(more > V("Much"), () => { g.Set("Much", more); g.Set("Best", V("Scan")); });
                    });
                });
            });
            g.Set("Slip", g.VMul(V("Slip"), 1f - dt * 2f));
            // level always. It turns to the friend as one would, softly and no faster than is pleasant, and leaves them some room to move first; or, steady, not at all: then the page blacks out for a
            // blink when they are far off to the side
            var here = g.Let(g.VAdd(At(V("Rope"), V("P")), V("Slip"))); g.Set("Here", here); var to_ = g.Let(g.Flat(g.VSub(friend, here), Vector3.up)); X Way(X d_) => g.F(typeof(Mathf), "Atan2", new[] { F1, F1 }, g.Get(d_, V3, "x"), g.Get(d_, V3, "z")) * Mathf.Rad2Deg; X Off(X to) => g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, V("Yaw"), to);
            g.If(jump, () => { g.Set("Look", to_); g.Set("Yaw", Way(to_)); }, () => { g.Set("Look", g.VAdd(V("Look"), g.VMul(g.VSub(to_, V("Look")), dt * 2.1f))); g.If(V("Hold") < .5f, () => { var off = g.Let(Off(Way(V("Look")))); g.Set("Yaw", V("Yaw") + g.Clamp((off - g.Clamp(off, -Dead, Dead)) * 1.6f, -Turn, Turn) * dt); },
                () => g.If((g.Abs(Off(Way(to_))) > Steady) & (V("Calm") < 0f), () => { g.Set("Calm", V("WoeN") * .3f + 2f); g.If(V("Sat") > .5f, () => g.Tell(g.Text("watchturn:{0}", new X((object)c)))); })); });
            // the cat: never fuller than the place allows, and it fills slowly. The bell swings out
            var full = g.Let(Along(V("Rope"), "Cat", V("P"))); g.Set("Cat", g.Pick(jump, full, g.F(typeof(Mathf), "Min", new[] { F1, F1 }, full, V("Cat") + dt / Fill))); g.Set("Swing", g.Clamp(V("Swing") - dt * .45f, 0f, 1f));
            g.Put(V("Skin"), T3, "localScale", g.VAdd(g.VMul(Vector3.right, V("Swing") + 1f), g.VMul(Vector3.up, V("Cat") + 1f), Vector3.forward));
            var at = g.Let(g.Fn(hill, T3, "TransformPoint", new[] { V3 }, here)); var turned = g.Let(g.F(Q4, "Euler", new[] { F1, F1, F1 }, 0f, V("Yaw"), 0f));
            g.If(jump, () => { g.Put(V("Body"), typeof(Rigidbody), "position", at); g.Put(V("Body"), typeof(Rigidbody), "rotation", turned); }, () => { g.Call(V("Body"), typeof(Rigidbody), "MovePosition", new[] { V3 }, at); g.Call(V("Body"), typeof(Rigidbody), "MoveRotation", new[] { Q4 }, turned); });
            g.Set("Fresh", 0f);
        })));
        // what this player alone sees in front of them: the words of the ride, and the writing and the keys on the bar
        g.Each<Update>(() => g.If(V("Sat") > .5f, () => {
            var t = g.Let(g.Get(V("Sled"), Go, "transform")); var p = g.Let(g.Get(t, T3, "position")); var q = g.Let(g.Get(t, T3, "rotation"));
            g.Put(V("Desk"), T3, "position", p); g.Put(V("Desk"), T3, "rotation", q); g.Put(V("Hud"), T3, "position", g.VAdd(p, Vector3.up * .1f)); g.Put(V("Hud"), T3, "rotation", q);
        }));
        return g.g;
    }

    // The ropes: under "Ropes" one object for each slope in the page's order, standing where that mountain stands; under it the main rope and its side ropes, each with its curves
    public static Transform Ropes(Transform root) {
        var all = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(Dir + "ropes.json")); var old = root.Find("Ropes"); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); var top = new GameObject("Ropes").transform; top.SetParent(root, false); top.position = Hub;
        foreach (var slope in AlpSlope.All) {
            var t = new GameObject(slope.Name).transform; t.SetParent(top, false); t.localPosition = slope.At; if (all[slope.Name] == null) continue; // First Thaw: nobody races there
            foreach (var q in all[slope.Name]) {
                var r = new GameObject((string)q["name"]); r.transform.SetParent(t, false); var v = r.AddComponent<Variables>().declarations; var s = q["s"].Select(x => (float)x).ToArray(); v.Set("A", s[0]); v.Set("B", s[s.Length - 1]); v.Set("Cat", new AnimationCurve(q["cat"].Select(k => new Keyframe((float)k[0], (float)k[1], 0, 0)).ToArray()));
                if (q["zs"] != null) { v.Set("Until", (float)q["until"]); var z = q["zs"].Select(x => (float)x).ToArray(); foreach (var (n, of) in new[] { ("W", "way"), ("M", "line") }) foreach (var (ax, k) in new[] { ("X", 0), ("Z", 2) }) { var c = new AnimationCurve(z.Select((x, i) => new Keyframe(x, (float)q[of][i][k])).ToArray()); for (int i = 0; i < z.Length; i++) AnimationUtility.SetKeyLeftTangentMode(c, i, AnimationUtility.TangentMode.Linear); for (int i = 0; i < z.Length; i++) AnimationUtility.SetKeyRightTangentMode(c, i, AnimationUtility.TangentMode.Linear); v.Set(n + ax, c); } } // where one rides the side way, and where the main one
                for (int k = 0; k < 3; k++) v.Set("XYZ"[k].ToString(), new AnimationCurve(s.Select((x, i) => new Keyframe(x, (float)q["p"][i][k], (float)q["t"][i][k], (float)q["t"][i][k])).ToArray()));
            }
        }
        return top;
    }
    // what chair.py wrote: one mesh with both shapes of the cat in it. uv2 and uv3 hold place and normal when breathed out, the colour how much it stirs (cloth, ears and tail, bell) and how it shines, uv4 metal and glow
    public static Mesh Shape(string name) {
        using var f = new BinaryReader(File.OpenRead($"{Dir}{name}.bytes")); int n = f.ReadInt32(), m = f.ReadInt32(); var tri = new int[m * 3]; for (int i = 0; i < tri.Length; i++) tri[i] = f.ReadInt32();
        Vector3[] p = new Vector3[n], no = new Vector3[n], p2 = new Vector3[n], n2 = new Vector3[n]; var uv = new Vector2[n]; var col = new Color[n]; var more = new Vector2[n]; float F() => f.ReadSingle(); Vector3 T() => new Vector3(F(), F(), F());
        for (int i = 0; i < n; i++) { p[i] = T(); no[i] = T(); uv[i] = new Vector2(F(), F()); p2[i] = T(); n2[i] = T(); var w = T(); var s = T(); col[i] = new Color(w.x, w.y, w.z, s.x); more[i] = new Vector2(s.y, s.z); }
        // filled in place: a mesh copied over another is still drawn as the old one until the editor starts again
        var path = Dir + name + ".asset"; var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (!mesh) AssetDatabase.CreateAsset(mesh = new Mesh { name = name }, path); mesh.Clear(); mesh.vertices = p; mesh.normals = no; mesh.uv = uv; mesh.colors = col; mesh.SetUVs(1, p2); mesh.SetUVs(2, n2); mesh.SetUVs(3, more); mesh.triangles = tri;
        mesh.RecalculateBounds(); var b = mesh.bounds; foreach (var q in p2) b.Encapsulate(q); b.Expand(.3f); mesh.bounds = b; mesh.UploadMeshData(false); EditorUtility.SetDirty(mesh); return mesh;
    }
    public static ScriptGraphAsset Save(int c) => RideGraph.KeepAsset(Graph(c), $"{Dir}Watch{c}.asset");
}
public static partial class RideBuild {
    // The chairs in the scene, and the small desk beside the table in the hut from which one goes there. Needs the rides and the hut's table: run after AllKept
    public static string Watchers() {
        const string D = "Assets/Alpspace/Watch/"; AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        foreach (var o in s.GetRootGameObjects().Where(o => o.name == "Watch").ToArray()) UnityEngine.Object.DestroyImmediate(o); var game = s.GetRootGameObjects().First(o => o.name == "Game").transform; var root = new GameObject("Watch").transform;
        AlpBuild.Tex(D + "WatchChair.png", 2048, true, false, TextureWrapMode.Clamp, 6); var mat = AlpBuild.Mat(D, "WatchChair", "Alpspace/Watch", ("_MainTex", D + "WatchChair.png")); mat.SetFloat("_Probe", 1); mat.enableInstancing = true; EditorUtility.SetDirty(mat);
        Mesh near = WatchBuild.Shape("Chair"), far = WatchBuild.Shape("ChairFar"), desk = WatchBuild.Shape("Sign"); var ropes = WatchBuild.Ropes(root); ropes.name = "AL_Ropes"; Id(ropes);
        Renderer Dress(Transform p, string n, Mesh m) { var t = G(p, n, Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = m; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; Probed(r); return r; }
        Transform Key(Transform p, string n, Vector3 at, Quaternion turn, Vector3 size) { var t = G(p, n, at, 5); t.localRotation = turn; Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = size; return t; }
        Color pale = new Color(1, .96f, .86f), glow = new Color(1, .84f, .25f); var lie = Quaternion.Euler(90, 0, 0); // on a desk: read from above, its far edge on top
        // one desk on each half of the bar, so there is one in front of everybody; only the chair this player sits in carries them
        var bar = G(root, "AL_WatchDesk", new Vector3(0, 2470, 0)); Id(bar);
        for (int i = 0; i < 2; i++) {
            var d = G(bar, "Desk" + i, new Vector3(i == 0 ? -.62f : .62f, .600f, .485f)); d.localRotation = Quaternion.Euler(-24, 0, 0); var list = Words(d, "AL_WatchList" + (i == 0 ? "" : "Front"), new Vector3(0, .0300f, .078f), .255f, pale, new Vector2(.27f, .16f)); list.localRotation = lie;
            foreach (var (n, x, text) in new[] { ("Left", -.069f, "<"), ("Right", .069f, ">") }) { Key(d, $"AL_Watch{n}{i}", new Vector3(x, .035f, -.052f), Quaternion.identity, new Vector3(.13f, .05f, .10f)); var w = Words(d, $"AL_Watch{n}{i}Text", new Vector3(x, .0365f, -.052f), .8f, pale, new Vector2(.12f, .10f), text); w.localRotation = lie; }
            Key(d, "AL_WatchHome" + i, new Vector3(0, .035f, -.132f), Quaternion.identity, new Vector3(.28f, .05f, .06f)); { var w = Words(d, $"AL_WatchHome{i}Text", new Vector3(0, .0345f, -.130f), .30f, glow, new Vector2(.27f, .05f), "BACK TO THE HUT"); w.localRotation = lie; }
        }
        Key(bar, "AL_WatchRing", new Vector3(1.15f, .745f, .735f), Quaternion.identity, new Vector3(.24f, .26f, .24f));
        for (int c = 0; c < WatchBuild.Cars; c++) {
            var own = G(root, "AL_Watch" + c, Vector3.zero); Id(own); var sled = G(own, "Chair", new Vector3(0, 2470, 0)); var body = sled.gameObject.AddComponent<Rigidbody>(); body.isKinematic = true; body.useGravity = false; body.interpolation = RigidbodyInterpolation.Interpolate;
            var skin = G(sled, "Skin", Vector3.zero); skin.localScale = new Vector3(1, 2, 1); Renderer a = Dress(skin, "Near", near), b = Dress(skin, "Far", far); var lod = sled.gameObject.AddComponent<LODGroup>(); lod.SetLODs(new[] { new LOD(.12f, new[] { a }), new LOD(.008f, new[] { b }) }); lod.RecalculateBounds();
            var bell = G(sled, "Bell", new Vector3(1.15f, .745f, .735f)).gameObject.AddComponent<AudioSource>(); bell.clip = Clip("Cowbell"); bell.playOnAwake = false; bell.spatialBlend = 1; bell.volume = .8f; bell.minDistance = 3; bell.maxDistance = 70; bell.rolloffMode = AudioRolloffMode.Linear; bell.dopplerLevel = 0;
            var links = new List<(string, object)> { ("Ropes", ropes), ("Boards", game), ("Body", body), ("Sled", sled.gameObject), ("Skin", skin), ("Bell", bell), ("Hud", game.Find("AL_Hud")), ("Desk", bar) };
            for (int k = 0; k < WatchBuild.Seats; k++) { var seat = Chair(sled, $"WatchSeat{c}_{k}", HowTo(Sit.Bench, .45f)); seat.transform.localPosition = new Vector3(-.93f + .62f * k, .45f, -.20f); links.Add(("Seat" + k, seat)); }
            own.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(WatchBuild.Save(c)); var v = own.GetComponent<Variables>(); foreach (var (k, o) in links) v.declarations.Set(k, o); foreach (var k in new[] { "Map", "Main", "Rope" }) v.declarations.Set(k, null); EditorUtility.SetDirty(v); sled.gameObject.SetActive(false);
        }
        // in the hut, on the slope round the table beside the arrows for the mountains: who rides where, the arrows lead to another race, the long key goes there
        var table = game.GetComponentsInChildren<Transform>(true).First(t => t.name == "MapTable"); foreach (var old in table.Cast<Transform>().Where(t => t.name == "Watching").ToArray()) UnityEngine.Object.DestroyImmediate(old.gameObject);
        { const float A = .70f; var d = G(table, "Watching", new Vector3(1.300f * Mathf.Sin(A), .741f, -1.300f * Mathf.Cos(A))); d.localRotation = Quaternion.Euler(0, -A * Mathf.Rad2Deg, 0) * Quaternion.Euler(-45, 0, 0); Dress(d, "Desk", desk); /* in its own size: the shader reads the breath from the scale */ var info = Words(d, "AL_WatchInfo", new Vector3(0, .0300f, .066f), .27f, pale, new Vector2(.27f, .10f)); info.localRotation = lie; var of = Words(d, "AL_WatchOf", new Vector3(0, .0365f, -.052f), .2f, pale, new Vector2(.08f, .05f)); of.localRotation = lie;
            foreach (var (n, x, text) in new[] { ("Prev", -.069f, "<"), ("Next", .069f, ">") }) { Key(d, "AL_Watch" + n, new Vector3(x, .035f, -.052f), Quaternion.identity, new Vector3(.13f, .05f, .10f)); var w = Words(d, $"AL_Watch{n}Text", new Vector3(x, .0365f, -.052f), .8f, new Color(1, .96f, .86f, .6f), new Vector2(.12f, .10f), text); w.localRotation = lie; }
            Key(d, "AL_WatchGo", new Vector3(0, .035f, -.132f), Quaternion.identity, new Vector3(.28f, .05f, .06f)); var go = Words(d, "AL_WatchGoText", new Vector3(0, .0345f, -.130f), .32f, glow, new Vector2(.27f, .08f), "WATCH"); go.localRotation = lie; }
        EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return $"{WatchBuild.Cars} chairs, {near.vertexCount} / {far.vertexCount} corners, {near.triangles.Length / 3} / {far.triangles.Length / 3} triangles, ropes {ropes.Cast<Transform>().Sum(t => t.childCount)}, nodes {AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(D + "Watch0.asset").graph.units.Count}";
    }
}
