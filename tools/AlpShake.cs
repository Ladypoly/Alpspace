using System; using System.Collections.Generic; using System.Linq; using BS; using Unity.VisualScripting; using UnityEngine; using UnityEngine.Rendering;
// Measures what the rider sees shaking, in Play mode: every rendered frame it notes the board and body against the camera, and how the camera itself moves.
// "Shake" is the part of a movement that turns back within three frames (second difference), so smooth turns and bumps cost nothing.
public static class AlpShake {
    static Transform Find(string n) => Resources.FindObjectsOfTypeAll<Transform>().FirstOrDefault(t => t.gameObject.scene.IsValid() && t.name == n);
    class Track { public string name; public List<float> v = new(); public float Shake(List<float> dt) { double s = 0; int n = 0; for (int i = 2; i < v.Count; i++) { float d = v[i] - 2 * v[i - 1] + v[i - 2]; if (Mathf.Abs(d) > 90 || Mathf.Max(dt[i], dt[i - 1]) > .025f) continue; /* an editor stall is not the ride */ s += d * d; n++; } return n == 0 ? 0 : (float)Math.Sqrt(s / n); } public float Worst() { float w = 0; for (int i = 2; i < v.Count; i++) { float d = Mathf.Abs(v[i] - 2 * v[i - 1] + v[i - 2]); if (d < 90) w = Mathf.Max(w, d); } return w; } }
    public static string Watch(float seconds, int fps, string file) {
        Transform ride = null; { var m = Find("AL_Ride"); if (m && Convert.ToSingle(Unity.VisualScripting.Variables.Graph(GraphReference.New(m.GetComponent<ScriptMachine>(), true)).Get("Riding")) > .5f) ride = (Unity.VisualScripting.Variables.Graph(GraphReference.New(m.GetComponent<ScriptMachine>(), true)).Get("Board") as GameObject)?.transform; } if (!ride) return "nobody rides";
        QualitySettings.vSyncCount = 0; Application.targetFrameRate = fps;
        var gv = Variables.Graph(GraphReference.New(Find("AL_Ride").GetComponent<ScriptMachine>(), true)); gv.Set("Body2", 1f); /* the lean reading runs, though only a headset steers by it */ var ov = ride.GetComponent<Variables>().declarations; var rigb = (Transform)ov.Get("RigB"); var seat = (Transform)ov.Get("SeatT"); Transform look = rigb.Cast<Transform>().First(t => t.gameObject.activeSelf && t.GetComponentInChildren<Renderer>());
        var rows = new List<(string, Func<float>)>(); var cam = Camera.main.transform; float U(ref float was, float now) { was += Mathf.DeltaAngle(was, now); return was; } float a = 0, b = 0, c = 0, d = 0;
        Vector3 Rel() => Quaternion.Inverse(Quaternion.Euler(0, cam.eulerAngles.y, 0)) * (look.position - cam.position);
        rows.Add(("board x to eye, cm", () => Rel().x * 100)); rows.Add(("board y to eye, cm", () => Rel().y * 100)); rows.Add(("board z to eye, cm", () => Rel().z * 100));
        rows.Add(("board pitch, deg", () => U(ref a, look.eulerAngles.x))); rows.Add(("board yaw, deg", () => U(ref b, look.eulerAngles.y))); rows.Add(("board roll, deg", () => U(ref c, look.eulerAngles.z))); rows.Add(("view yaw, deg", () => U(ref d, cam.eulerAngles.y)));
        rows.Add(("eye height, cm", () => cam.position.y * 100)); rows.Add(("height of ride body, cm", () => ride.position.y * 100));
        rows.Add(("state", () => Convert.ToSingle(gv.Get("St")))); rows.Add(("speed", () => ((Vector3)gv.Get("Vel")).magnitude));
        // the hands are loose physics bodies on springs, so they can shake where the board does not
        var hands = Resources.FindObjectsOfTypeAll<MonoBehaviour>().Where(m => m && m.gameObject.scene.IsValid() && m.gameObject.activeInHierarchy && m.GetType().Name == "PhysicsHand" && m.GetComponentInChildren<Rigidbody>()).Take(2).ToArray();
        foreach (var h in hands) { var t = h.GetComponentInChildren<Rigidbody>().transform; Vector3 R() => Quaternion.Inverse(Quaternion.Euler(0, cam.eulerAngles.y, 0)) * (t.position - cam.position) * 100; rows.Add((h.name + " x, cm", () => R().x)); rows.Add((h.name + " y, cm", () => R().y)); rows.Add((h.name + " z, cm", () => R().z)); }
        rows.Add(("lean read, cm", () => Convert.ToSingle(gv.Get("HeadS")) * 100));
        var tracks = rows.Select(r => new Track { name = r.Item1 }).ToArray(); var dts = new List<float>(); var hx = new List<float>(); var hy = new List<float>(); int last = -1, lastU = -1; float end = Time.time + seconds;
        void Drawn(ScriptableRenderContext _, Camera q) { if (q.transform != cam || Time.frameCount == last) return; last = Time.frameCount; for (int i = 0; i < rows.Count; i++) tracks[i].v.Add(rows[i].Item2()); dts.Add(Time.deltaTime); }
        // the head place the graph itself uses for leaning
        void Early() { if (Time.frameCount == lastU) return; lastU = Time.frameCount; hx.Add(Convert.ToSingle(gv.Get("HeadS")) * 100); hy.Add(Convert.ToSingle(gv.Get("HeadU")) * 100);
            if (Time.time < end && Application.isPlaying && ride) return; UnityEditor.EditorApplication.update -= Early; RenderPipelineManager.beginCameraRendering -= Drawn;
            var o = new System.Text.StringBuilder(); o.AppendLine($"{dts.Count} frames, {dts.Count / dts.Sum():0} fps, physics step {Time.fixedDeltaTime * 1000:0.0} ms, on snow {tracks[9].v.Count(x => x < .5f) * 100 / Math.Max(1, dts.Count)}%, speed to {tracks[10].v.DefaultIfEmpty().Max():0} m/s");
            foreach (var t in tracks.Take(9).Concat(tracks.Skip(11))) o.AppendLine($"{t.name,-26} shake {t.Shake(dts):0.000}  worst {t.Worst():0.00}  range {t.v.DefaultIfEmpty().Min():0.0} to {t.v.DefaultIfEmpty().Max():0.0}");
            o.AppendLine($"head side in seat, cm       {hx.Min():0.0} to {hx.Max():0.0}   (moving 7 from rest steers)"); o.AppendLine($"head height in seat, cm     {hy.Min():0.0} to {hy.Max():0.0}   (a drop of 17 loads a jump)");
            System.IO.File.WriteAllText(file, o.ToString()); System.IO.File.WriteAllLines(file + ".csv", new[] { string.Join(",", tracks.Select(t => t.name.Replace(",", ""))) }.Concat(Enumerable.Range(0, dts.Count).Select(i => string.Join(",", tracks.Select(t => t.v[i].ToString("0.000", System.Globalization.CultureInfo.InvariantCulture)))))); Application.targetFrameRate = -1; }
        RenderPipelineManager.beginCameraRendering += Drawn; UnityEditor.EditorApplication.update += Early; return "watching " + ride.name + " seat " + seat.name + " look " + look.name;
    }
}
