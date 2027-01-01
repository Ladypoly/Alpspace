using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UV = Unity.VisualScripting;
// Rides the trick ramp with the board's real graph and Unity's own physics, and says what practice.ts would say to it. Nobody steers but the stick given here. The ramp, the hut and First Thaw stand in a temporary scene that is never saved.
public static class PracticeRide {
    static readonly Vector3 Hub = new Vector3(0, 2560, -1250); static readonly CultureInfo ci = CultureInfo.InvariantCulture;
    /** how much of every push the rider's body swallows: it hangs on the board by a joint and weighs as much as the board (measured in Play with output/ramp2/Fly.cs). 0: an empty board */
    public static float Body = .4f, Jump = 0f, Step = .02f;
    /** runs "lanes,jump,what;...": lanes 0..4, several at once ("024"); jump: how long the key is held before the edge in metres; what: letters.
        Ways down: B boost all the way, S sled, D in from the terrace, H over to the terrace (the stick to the right from halfway down), < or > the stick to one side a second long on the run, W any steering in the air.
        In the tunnel: l r the stick held to a side, h half to the left, w swinging, j jerking, none of them: hands off; A rides on without a stop; a number: so many rounds. E an empty board */
    public static string Go(string runs, float step = .02f, float body = -1, float jump = -1) {
        Step = step; if (body >= 0) Body = body; if (jump >= 0) Jump = jump; var log = new System.Text.StringBuilder(); var was = EditorSceneManager.GetActiveScene(); var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive); var mode = Physics.simulationMode; var old = Time.fixedDeltaTime;
        var still = Enumerable.Range(0, EditorSceneManager.sceneCount).Select(EditorSceneManager.GetSceneAt).Where(q => q != s && q.isLoaded).SelectMany(q => q.GetRootGameObjects()).SelectMany(g => g.GetComponentsInChildren<Rigidbody>(true)).Where(r => !r.isKinematic).ToArray(); // nothing of the open scene may move
        try {
            foreach (var r in still) r.isKinematic = true; EditorSceneManager.SetActiveScene(s); PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Alpspace/Thaw/FirstThaw.prefab"), s); PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Alpspace/Hub/Hut.prefab"), s);
            var root = new GameObject("Practice").transform; root.position = Hub; PracticeBuild.Bare(s); PracticeBuild.Shape(root); way = PracticeBuild.Way(root); Physics.simulationMode = SimulationMode.Script; Physics.SyncTransforms(); Time.fixedDeltaTime = step;
            foreach (var one in runs.Split(';')) { var a = one.Split(','); log.Append("\n" + Ride(a[0].Select(q => q - '0').ToArray(), float.Parse(a[1], ci), a[2])); }
            return log.ToString();
        } finally { Physics.simulationMode = mode; Time.fixedDeltaTime = old; EditorSceneManager.SetActiveScene(was); EditorSceneManager.CloseScene(s, true); foreach (var r in still) if (r) r.isKinematic = false; }
    }
    static Transform way;
    class One { public int lane, round; public string at = "pad"; public GameObject go; public Rigidbody rb; public GraphReference r; public VariableDeclarations gv; public UV.FixedUpdate u; public float t0, top, sum, wall, slow, edge; public int n; public bool done, air; public Vector3 left, last; public HashSet<string> met = new HashSet<string>(); public List<string> said = new List<string>(), out_ = new List<string>(); }
    static string P(Vector3 p) => string.Format(ci, "({0:0.0}, {1:0.0}, {2:0.0})", p.x, p.y, p.z);
    static string Ride(int[] lanes, float hold, string what) {
        bool Is(char c) => what.IndexOf(c) >= 0; int rounds = what.Where(char.IsDigit).Select(c => c - '0').DefaultIfEmpty(1).First(); float body = Is('E') ? 0 : Body; var all = new List<One>(); float lip = PracticeBuild.LipZ, dt = Step;
        try {
            foreach (var lane in lanes) {
                var o = new One { lane = lane, go = RideGraph.Frame("PracticeRide" + lane) }; all.Add(o); var au = o.go.AddComponent<AudioSource>(); var ps = o.go.AddComponent<ParticleSystem>(); var home = new GameObject("h"); home.transform.SetParent(o.go.transform, false); var v = o.go.GetComponent<Variables>(); foreach (var n in new[] { "Wind", "Carve", "Grind" }) v.declarations.Set(n, au); v.declarations.Set("Burst", ps); v.declarations.Set("SeatT", home.transform); v.declarations.Set("Home", home.transform); v.declarations.Set("Way", way); foreach (var n in new[] { "Hud", "HudBar", "HandL", "HandR", "Fx", "Rush", "Seat", "Board", "Boards", "Me" }) if (!v.declarations.IsDefined(n)) v.declarations.Set(n, null);
                var m = o.go.AddComponent<ScriptMachine>(); m.nest.SwitchToEmbed(RideGraph.Build(true)); o.rb = o.go.GetComponent<Rigidbody>(); o.rb.isKinematic = false; o.rb.interpolation = RigidbodyInterpolation.None;
                var d = PracticeBuild.Drop(lane); var at = Hub + (Is('D') ? d + Vector3.up * .3f : new Vector3(PracticeBuild.Mid + PracticeBuild.Lane(lane), 52 + 1.2f, -95f)); o.go.transform.position = at; Physics.SyncTransforms(); o.rb.position = at;
                o.r = GraphReference.New(m, true); o.gv = Variables.Graph(o.r); foreach (var (n, q) in new[] { ("Riding", 1f), ("Pull", 9.8f), ("Gap", 1.4f), ("Calm", 1f), ("Pad", 1f), ("Hold", Is('D') ? 0f : 1f), ("Sled", Is('S') ? 1f : 0f), ("Boost", 0f), ("AtZ", -95f - 27) }) o.gv.Set(n, q); o.gv.Set("Hill", Vector3.forward); o.u = m.nest.embed.units.OfType<UV.FixedUpdate>().First(); if (Is('D')) o.at = "down"; o.last = at - Hub;
            }
            float t = 0; for (int k = 0; k < (int)((18 + 28 * rounds) / dt) && all.Any(o => !o.done); k++) {
                t = k * dt; foreach (var o in all) {
                    if (o.done) continue; var p = o.rb.position - Hub; float N(string n) => Convert.ToSingle(o.gv.Get(n)); float st = N("St"), steer = 0, lean = 0; var v0 = o.rb.linearVelocity; bool jump = false, tun = N("Tun") > .5f;
                    if (o.at == "pad" && t - o.t0 > 1.2f) { o.gv.Set("Hold", 0f); o.at = "run"; o.t0 = t; }
                    if (o.at == "run") {
                        jump = hold > 0 && p.z > lip - hold && p.z < lip - .5f; if (Is('H') && p.z > -83 && p.z < lip + 3) { steer = st < .5f ? Mathf.Clamp((PracticeBuild.Mid + 8.4f - p.x) * .35f - v0.x * .12f, 0, 1) : 0; if (p.x > PracticeBuild.Mid + 6.5f) steer = Mathf.Clamp((PracticeBuild.Mid + 8.8f - p.x) * .15f - v0.x * .1f, -1, 1); }
                        if (Is('<') && p.z > -88 && p.z < -76) steer = -1; if (Is('>') && p.z > -88 && p.z < -76) steer = 1; o.gv.Set("Pull", p.z > lip - 1 && st > .5f && p.x + v0.x / Mathf.Max(v0.z, 1) * (32 - p.z) < -21 ? 5f : 9.8f);
                        if (Is('B')) { o.gv.Set("Boost", 1f); o.gv.Set("BoostIn", 1f); } if (Is('W') && st > .5f) { steer = Mathf.Sin(t * 7); lean = Mathf.Cos(t * 5); }
                        if (p.z > lip - 2 && st > .5f && !o.air) { o.air = true; o.left = p; o.edge = v0.magnitude; }
                        if (o.air && p.z > lip + 3 && st < .5f) { o.air = false; o.at = "down"; o.t0 = t; o.gv.Set("Pull", 9.8f); o.gv.Set("BoostIn", 0f); o.out_.Add(string.Format(ci, "off the edge with {0:0.0} m/s at x {1:0.0}, lands {2} with {3:0.0} m/s, {4:0} m before the mouth", o.edge, o.left.x, P(p), v0.magnitude, PracticeBuild.MouthZ - p.z)); if (p.x > -21 && p.z < 12) { o.out_.Add("THERE: on the terrace's side"); o.done = true; } }
                    }
                    if (tun) steer = Is('l') ? -1 : Is('r') ? 1 : Is('h') ? -.5f : Is('w') ? Mathf.Sin(t * 2.4f) : Is('j') ? (Mathf.Sin(t * 5) > 0 ? 1 : -1) : 0;
                    o.gv.Set("Steer", steer); o.gv.Set("Lean", lean); o.gv.Set("JumpIn", jump ? 1f : 0f); o.u.Trigger(o.r, default); var msg = (string)o.gv.Get("Msg"); o.gv.Set("Msg", "");
                    if (o.air) foreach (var z in new[] { 0, 20, 40 }) if (p.z - v0.z * dt < z && p.z >= z) o.out_.Add(string.Format(ci, "z{0}: y {1:0.0}, {2:0.0} up {3:0.0} on", z, p.y, v0.y, v0.z));
                    if (body > 0 && N("St") < 2.5f) { // the rider hangs on: the push of this step is shared with a body that only falls, as long as the snow does not carry it
                        var want = o.rb.linearVelocity; var has = v0 + Physics.gravity * dt; var got = Vector3.Lerp(want, has, msg.Contains("jump:") ? Jump : body); var hn = (Vector3)o.gv.Get("N"); if (N("St") < .5f) { float less = Vector3.Dot(want - got, hn); if (less > 0) got += hn * less; } o.rb.linearVelocity = got; }
                    foreach (var q in msg.Split('|')) { if (q == "" || q[0] == 'p' || q[0] == 's' && q[1] == ':') continue; o.said.Add(string.Format(ci, "{0:0.0}s z{1:0} {2}", t, p.z, q));
                        if (q.StartsWith("in:")) { o.out_.Add(string.Format(ci, "in after {0:0.0} s with {1:0.0} m/s, {2:0.0} m beside", t - o.t0, v0.magnitude, p.x - PracticeBuild.Mid)); o.at = "tunnel"; o.t0 = t; o.top = o.sum = o.wall = 0; o.n = 0; o.slow = 99; o.gv.Set("Flow", Is('A') ? 9f : 0f); o.gv.Set("Hold", Is('A') ? 0f : 1f); }
                        if (q.StartsWith("there:") && o.at == "tunnel") { o.round++; o.out_.Add(string.Format(ci, "tunnel {0:0.0} s, {1:0.0} m/s on average, {2:0.0} at most, {3:0.0} at least; {4:0} degrees up the wall at most; out {5} with {6:0.0} m/s{7}", t - o.t0, o.sum / Mathf.Max(o.n, 1), o.top, o.slow, o.wall, P(p), v0.magnitude, q.EndsWith("1") ? " LOST" : "")); o.t0 = t; if (Is('A') && o.round < rounds) { o.at = "run"; } else o.at = "stop"; } }
                }
                Physics.Simulate(dt); foreach (var o in all) { if (o.done) continue; var p = o.rb.position - Hub; float sp = o.rb.linearVelocity.magnitude; if (o.at == "tunnel") { o.top = Mathf.Max(o.top, sp); if (t - o.t0 > 2) o.slow = Mathf.Min(o.slow, sp); o.sum += sp; o.n++; if (Convert.ToSingle(o.gv.Get("St")) < .5f) o.wall = Mathf.Max(o.wall, Vector3.Angle((Vector3)o.gv.Get("N"), Vector3.up)); if (k % 3 == 0) Touching(o.rb.position, (Vector3)o.gv.Get("N"), o.rb, o.met); }
                    if (o.at == "stop" && t - o.t0 > 3.5f) { o.out_.Add($"stands at {P(p)} with {sp.ToString("0.0", ci)} m/s"); if (o.round < rounds) { o.at = "pad"; o.t0 = t; } else o.done = true; }
                    if (p.y < -130 || (o.at == "down" && t - o.t0 > 14)) { o.out_.Add($"LOST at {P(p)}, {o.at}, {sp.ToString("0.0", ci)} m/s"); o.done = true; } o.last = p; }
            }
            return $"--- lanes {string.Join("+", lanes.Select(q => q + 1))}, jump held {hold.ToString(ci)} m, {what}:" + string.Concat(all.Select(o => $"\n  lane {o.lane + 1}{(o.done ? "" : $" DID NOT FINISH ({o.at} at {P(o.last)}, along {o.gv.Get("WayS")})")}: {string.Join("; ", o.out_)}; inside: {(o.met.Count == 0 ? "nothing" : string.Join(", ", o.met.Take(6)))}; said: {string.Join(" | ", o.said.Where(q => !q.Contains("in:") && !q.Contains("there:")).Take(14))}"));
        } finally { foreach (var o in all) UnityEngine.Object.DestroyImmediate(o.go); }
    }
    static readonly Collider[] Met = new Collider[16];
    /** what a rider's head would be in: the view stays level, so it is over the board, whichever way the ice looks */
    static void Touching(Vector3 at, Vector3 n, Rigidbody own, HashSet<string> met) { foreach (var up in new[] { .5f, 1.05f }) { int m = Physics.OverlapSphereNonAlloc(at + (n * .5f + Vector3.up * .5f).normalized * up, .25f, Met, ~0, QueryTriggerInteraction.Ignore); for (int i = 0; i < m; i++) if (Met[i].attachedRigidbody != own) met.Add($"{Met[i].name} at {P(at - Hub)}"); } }
}
