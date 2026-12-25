using System.Linq; using BS; using Unity.VisualScripting; using UnityEngine;
// Pokes the running game in Play mode the way a player would, and reads back what it shows.
public static class AlpPlay {
    static GameObject Find(string n) => Resources.FindObjectsOfTypeAll<Transform>().Where(t => t.gameObject.scene.IsValid() && t.name == n).Select(t => t.gameObject).FirstOrDefault();
    public static string Click(string name) { var g = Find(name); if (!g) return "no " + name; BSScene.Instance().Click(g, g.transform.position, Vector3.back); return "clicked " + name; }
    public static string Key(string down, string key) { var link = BSScene.Instance().link; var k = (KeyCode)System.Enum.Parse(typeof(KeyCode), key); if (down == "down") link.OnKeyPress(k); else link.OnKeyRelease(k); return down + " " + key; }
    public static string State() {
        var o = new System.Text.StringBuilder(); var cam = Camera.main; o.AppendLine($"t {Time.time:0.0} camera {(cam ? (cam.transform.position - new Vector3(0, 560, -1250)).ToString("0.0") : "none")} fps {1 / Time.smoothDeltaTime:0}");
        for (int i = 0; i < 8; i++) { var r = Find("AL_Ride" + i); if (!r) continue; var m = r.GetComponent<ScriptMachine>(); if (m.graph == null) continue; var v = Unity.VisualScripting.Variables.Graph(GraphReference.New(m, true)); var rb = r.GetComponent<Rigidbody>(); if (i > 0 && System.Convert.ToSingle(v.Get("Riding")) < .5f) continue; o.AppendLine($"ride{i} at {(r.transform.position - new Vector3(0, 560, -1250)).ToString("0.0")} v {rb.linearVelocity.magnitude:0.0} kin {rb.isKinematic} riding {v.Get("Riding")} st {v.Get("St")} hold {v.Get("Hold")} boost {v.Get("Boost")} steer {v.Get("Steer")} spin {v.Get("Spin")} flip {v.Get("Flip")}"); }
        foreach (var n in new[] { "HudTop", "HudTrick", "HudSub", "HudCount", "HudBoost", "Welcome", "GearName0", "GearName1", "ModeInfo0", "Leaders" }) { var g = Find("AL_" + n); var t = g ? g.GetComponent<TMPro.TextMeshPro>() : null; if (t && t.text != "") o.AppendLine($"{n}: {t.text.Replace("\n", " / ")}"); }
        return o.ToString();
    }
    public static string Shot(string file) { var c = Camera.main; var rt = new RenderTexture(1280, 720, 24) { antiAliasing = 4 }; var was = c.targetTexture; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; var t = new Texture2D(1280, 720, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); c.targetTexture = was; RenderTexture.active = null; System.IO.File.WriteAllBytes(file, t.EncodeToJPG(88)); return file; }
    // Rides the whole course through the page: only keys and buttons, as a player at a desk would. Style 0 clean, 1 tricks and specials.
    static readonly System.Collections.Generic.HashSet<KeyCode> down = new();
    static void Hold(KeyCode k, bool on) { var l = BSScene.Instance().link; if (on && down.Add(k)) l.OnKeyPress(k); else if (!on && down.Remove(k)) l.OnKeyRelease(k); }
    static bool grip; static void Grip(bool on) { if (on == grip) return; grip = on; var l = BSScene.Instance().link; var b = (ButtonType)System.Enum.Parse(typeof(ButtonType), "GRAB_ACTION"); if (on) l.OnButtonPressed(b, HandSide.RIGHT); else l.OnButtonReleased(b, HandSide.RIGHT); }
    public static string Pilot(int style, float seconds) {
        down.Clear(); grip = false; float across = Camera.main.transform.position.x; bool ember = across > 1500, thaw = across < -1500; var course = Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText("Assets/Alpspace/" + (ember ? "Ember" : thaw ? "Thaw" : "Village") + "/course.json")); var hub = new Vector3(ember ? 3000 : thaw ? -3000 : 0, thaw ? 1460 : 560, -1250); float finish = (float)course["finish"]; var line = course["line"].Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); var lips = course["lips"].Select(l => (float)l["position"][2]).ToArray();
        GameObject ride = null; for (int i = 0; i < 8 && !ride; i++) { var r = Find("AL_Ride" + i); if (r && System.Convert.ToSingle(Unity.VisualScripting.Variables.Graph(GraphReference.New(r.GetComponent<ScriptMachine>(), true)).Get("Riding")) > .5f) ride = r; } if (!ride) return "nobody rides";
        var v = Unity.VisualScripting.Variables.Graph(GraphReference.New(ride.GetComponent<ScriptMachine>(), true)); var rb = ride.GetComponent<Rigidbody>(); var words = new[] { "HudTrick", "HudSub", "HudCount", "HudBoost" }.Select(n => (n, t: Find("AL_" + n).GetComponent<TMPro.TextMeshPro>())).ToArray(); var was = new string[words.Length]; var top = Find("AL_HudTop").GetComponent<TMPro.TextMeshPro>();
        var frames = new System.Collections.Generic.Queue<string>(); bool thrown = false; Quaternion turnWas = Quaternion.identity; float snap = 0, fastest = 0, fixedWas = 0; float end = Time.time + seconds, airAt = 0; int jump = 0; var log = new System.Text.StringBuilder(); const string file = "output/ride/pilot.log"; System.IO.File.WriteAllText(file, "");
        void Note(string m) => System.IO.File.AppendAllText(file, $"{Time.time:0.0} [{top.text}] x{rb.position.x - hub.x:0.0} y{rb.position.y - hub.y:0.0} z{rb.position.z - hub.z:0} {rb.linearVelocity.magnitude * 3.6f:0}km/h b{System.Convert.ToSingle(v.Get("Boost")):0.00} {m}\n");
        var rigb = ride.GetComponentsInChildren<Transform>(true).First(q => q.name == "B"); var bodies = Object.FindObjectsByType<Rigidbody>(FindObjectsSortMode.None).Where(q => q != rb && q.name.IndexOf("AL_") < 0).ToArray();
        void Trace() {
            if (thrown) return; var q = rb.position - hub; var fast = bodies.Where(b => b && !b.isKinematic).OrderByDescending(b => (b.linearVelocity - rb.linearVelocity).magnitude).Take(2).Select(b => $"{b.name}/L{b.gameObject.layer} m{b.mass:0.#} rel {(b.linearVelocity - rb.linearVelocity).magnitude:0} at {(b.position - rb.position).ToString("0.0")}");
            frames.Enqueue($"{Time.time:0.000} ride {q.ToString("0.00")} v {rb.linearVelocity.ToString("0.0")} cap {rb.maxLinearVelocity:0} m {rb.mass} st {v.Get("St")} vel {((Vector3)v.Get("Vel")).magnitude:0.0} corr {((Vector3)v.Get("Corr")).ToString("0.0")} flip {v.Get("Flip")} rigb {(rigb.position - rb.position).ToString("0.00")} | {string.Join(" ; ", fast)}"); if (frames.Count > 200) frames.Dequeue();
            if (rb.linearVelocity.magnitude < 66 && (Camera.main.transform.position - rb.position).magnitude < 6) return;
            thrown = true; System.IO.File.WriteAllLines("output/ride/thrown.log", frames); Note("THROWN near " + string.Join(", ", Physics.OverlapSphere(rb.position, 2.5f, ~0, QueryTriggerInteraction.Ignore).Select(h => h.name + "/L" + h.gameObject.layer).Distinct()));
        }
        void Watch() { if (Time.fixedTime == fixedWas) return; if (fixedWas > 0) { float a = Quaternion.Angle(turnWas, rigb.rotation) / Mathf.Max(.02f, Time.fixedTime - fixedWas); if (a > snap) { snap = a; if (a > 1500) Note($"SNAP {a:0} deg/s"); } } fastest = Mathf.Max(fastest, rb.linearVelocity.magnitude); turnWas = rigb.rotation; fixedWas = Time.fixedTime; }
        void Step() {
            if (!Application.isPlaying || Time.time > end || !ride || System.Convert.ToSingle(v.Get("Riding")) < .5f || rb.position.z - hub.z > finish + 1) { UnityEditor.EditorApplication.update -= Step; if (Application.isPlaying) { foreach (var k in down.ToArray()) Hold(k, false); Grip(false); } Note($"pilot off, fastest turn {snap:0} deg/s, top {fastest * 3.6f:0} km/h, thrown {thrown}"); return; }
            Watch(); Trace();
            for (int i = 0; i < words.Length; i++) { var t = words[i].t.text; if (t != was[i]) { was[i] = t; if (t != "") Note(words[i].n + ": " + t); } }
            var p = rb.position - hub; float sp = rb.linearVelocity.magnitude, st = System.Convert.ToSingle(v.Get("St")); var f = (Vector3)v.Get("F"); int li = 0; while (li + 1 < line.Length && line[li].z < p.z + 14 + sp * .6f) li++;
            const float dodge = 0;
            var ahead = line[li] + new Vector3(dodge, 0, 0) - p; ahead.y = 0; float ang = Vector3.SignedAngle(new Vector3(f.x, 0, f.z), ahead, Vector3.up); bool air = st == 1; if (!air) { airAt = Time.time; } float a = Time.time - airAt;
            if (air && a > .05f && a < .1f) jump++; bool trick = style == 1 && air && a > .15f && a < .85f, big = trick && System.Convert.ToSingle(v.Get("Boost")) > .96f;
            Hold(KeyCode.LeftArrow, air ? trick && jump % 4 == 1 : ang < -4); Hold(KeyCode.RightArrow, air ? trick && jump % 4 == 0 : ang > 4); Hold(KeyCode.UpArrow, air ? trick && jump % 4 == 3 : true); Hold(KeyCode.DownArrow, trick && jump % 4 == 2); // by turns a roll, a back flip, a front flip and a plain spin
            Hold(KeyCode.Return, lips.Any(z => z > p.z && z - p.z < sp * .7f) && !lips.Any(z => z > p.z && z - p.z < sp * .1f + .4f)); Grip(style == 1 && air && jump % 4 != 0 && a > .05f && a < 1.1f || big); Hold(KeyCode.F, style == 0 ? !air : big && a > .3f);
        }
        UnityEditor.EditorApplication.update += Step; return "pilot on " + ride.name;
    }
}
