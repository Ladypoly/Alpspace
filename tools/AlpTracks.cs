using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine; using UnityEditor;
// Lays tracks along recorded test rides in the editor, so the deformed snow can be looked at without Play.
public static class AlpTracks {
    static float F(string s) => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture);
    // does a trail remember which way it faced at each point? Step 0 makes it, 1 turns it, 2 reads it, 3 clears up.
    public static string Memory(int step) {
        var g = GameObject.Find("AlpTmpTrail"); if (step == 0) { g = new GameObject("AlpTmpTrail") { hideFlags = HideFlags.DontSave }; g.AddComponent<Camera>().enabled = false; var n = g.AddComponent<TrailRenderer>(); n.alignment = LineAlignment.TransformZ; n.time = 1000; n.minVertexDistance = .1f; }
        var t = g.GetComponent<TrailRenderer>(); if (step == 3) { UnityEngine.Object.DestroyImmediate(g); return "gone"; }
        if (step == 0) { g.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward); for (int i = 0; i < 4; i++) { g.transform.position = new Vector3(0, 9000, i); t.AddPosition(g.transform.position); } }
        if (step == 1) { g.transform.SetPositionAndRotation(new Vector3(0, 9000, 4), Quaternion.LookRotation(Vector3.right, Vector3.forward)); t.AddPosition(g.transform.position); }
        t.sharedMaterial = AssetDatabase.GetBuiltinExtraResource<Material>("Default-Line.mat"); if (step != 2) return t.positionCount + " points";
        // look straight down: a part still lying flat is 1 m wide, a part turned on its edge is a line
        var eye = new GameObject("AlpTmpEye") { hideFlags = HideFlags.DontSave }; var c = eye.AddComponent<Camera>(); c.orthographic = true; c.orthographicSize = 4; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = Color.black; c.farClipPlane = 20; c.nearClipPlane = .1f; eye.transform.SetPositionAndRotation(new Vector3(0, 9000 + 5, 2), Quaternion.LookRotation(Vector3.down, Vector3.forward));
        var rt = new RenderTexture(128, 128, 24); c.targetTexture = rt; c.Render(); RenderTexture.active = rt; var x = new Texture2D(128, 128, TextureFormat.RGB24, false); x.ReadPixels(new Rect(0, 0, 128, 128), 0, 0); RenderTexture.active = null; var o = ""; for (int z = 0; z < 8; z++) { int row = (int)((z * .5f + .25f - 2 + 4) / 8 * 128), w = 0; for (int i = 0; i < 128; i++) if (x.GetPixel(i, row).maxColorComponent > .1f) w++; o += " z" + (z * .5f + .25f) + ":" + w / 16f; }
        UnityEngine.Object.DestroyImmediate(eye); return t.positionCount + " points, width seen from above" + o;
    }
    // files: test rides; from..to: which steps; side: metres to the side of each
    public static string Shoot(string file, string rides, int from, int to, string shots) {
        var made = new List<GameObject>(); var src = GameObject.Find("AL_Ride0").transform.Find("Track"); Physics.SyncTransforms(); var log = ""; int k = 0;
        try {
            foreach (var ride in rides.Split(';')) {
                var part = ride.Split(':'); var side = F(part[1]); var g = UnityEngine.Object.Instantiate(src.gameObject); g.hideFlags = HideFlags.DontSave; made.Add(g); var old = GameObject.Find("Line0").GetComponent<TrailRenderer>(); var tr = g.AddComponent<LineRenderer>(); tr.widthMultiplier = .004f; tr.useWorldSpace = true; tr.alignment = LineAlignment.TransformZ; tr.generateLightingData = true; tr.sharedMaterial = part.Length > 2 && part[2] != "" ? AssetDatabase.LoadAssetAtPath<Material>("Assets/Alpspace/Ride/Materials/Track skis.mat") : old.sharedMaterial; tr.positionCount = 0; old.enabled = false; // a line is drawn the same way, and also outside Play
                var last = Vector3.one * 9999; Vector3 foot = Vector3.zero, face = Vector3.up; int n = 0;
                var rows = File.ReadAllLines(part[0]).Skip(from).Take(to - from).Select(l => l.Split(',')).ToArray(); Vector3 fwd = Vector3.forward; var path = new List<Vector3>();
                var bend = Bend.Of(AlpSlope.Now.Dir); Vector3 At(string[] c) { var q = new Vector3(F(c[1]), F(c[2]), F(c[3])); return AlpBuild.Hub + (bend == null ? q : bend.At(q)); }
                for (int r = 0; r + 1 < rows.Length; r++) { if (rows[r][5] != "1") continue; Vector3 a = At(rows[r]), b = At(rows[r + 1]); int cut = Mathf.Max(1, (int)((b - a).magnitude / .4f)); var f = (b - a).normalized; if ((b - a).magnitude < .1f) continue;
                    for (int q = 0; q < cut; q++) { var p = Vector3.Lerp(a, b, q / (float)cut) + Vector3.Cross(Vector3.up, f).normalized * side;
                        if (Physics.Raycast(p + Vector3.up * 2, Vector3.down, out var hit, 6, 1 | 1 << 14)) { fwd = f; foot = hit.point; face = hit.normal; g.transform.SetPositionAndRotation(hit.point + hit.normal * .025f, Quaternion.LookRotation(-hit.normal, f)); if ((hit.point - last).magnitude > 1.2f) { tr.positionCount++; tr.SetPosition(tr.positionCount - 1, g.transform.position); last = hit.point; path.Add(hit.point - AlpBuild.Hub); n++; } } } }
                // the board has gone on from where its groove begins, as in the ride's graph
                if (Physics.Raycast(foot - fwd * .8f + Vector3.up * 2, Vector3.down, out var end, 6, 1 | 1 << 14)) { while (tr.positionCount > 1 && Vector3.Dot(tr.GetPosition(tr.positionCount - 1) - end.point, fwd) > -.05f) tr.positionCount--; g.transform.SetPositionAndRotation(end.point + face * .025f, Quaternion.LookRotation(-face, fwd)); tr.positionCount++; tr.SetPosition(tr.positionCount - 1, g.transform.position); }
                if (shots == "auto") shots = string.Join(";", new[] { .1f, .35f, .6f, .97f }.Select(w => { var i = (int)(w * path.Count); Vector3 a = path[i], d = path[Mathf.Min(i + 4, path.Count - 1)] - path[Mathf.Max(i - 1, 0)]; a -= d.normalized * 1.5f; return string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0},1.7,{1},{2},{3}", a.x, a.z, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 34); }));
                if (shots == "end") { var e = foot - AlpBuild.Hub; float yaw = Mathf.Atan2(fwd.x, fwd.z) * Mathf.Rad2Deg; string S(float back, float right, float up, float turn, float down) { var q = Quaternion.Euler(0, yaw, 0) * new Vector3(right, 0, -back); return string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4}", e.x + q.x, up, e.z + q.z, yaw + turn, down); }
                    shots = string.Join(";", S(.6f, 0, 1.75f, 0, 52), S(3.5f, 1.5f, 1.5f, -20, 20), S(-3.5f, 2, 1.2f, 215, 12), S(0, 3, .8f, -90, 10)); }
                var pl = g.transform.Find("Plow"); pl.localScale = new Vector3(1, 1.1f, .85f); { var bd = UnityEngine.Object.Instantiate(GameObject.Find("AL_Ride0").GetComponentsInChildren<Transform>(true).First(q => q.name.StartsWith(part.Length > 2 && part[2] != "" ? "Skis_Trick" : "Board_Trick")).gameObject); bd.SetActive(true); bd.hideFlags = HideFlags.DontSave; made.Add(bd); bd.transform.localScale = Vector3.one; var turnd = Quaternion.LookRotation(Vector3.ProjectOnPlane(fwd, face), face); bd.transform.SetPositionAndRotation(foot + face * .02f, turnd);
                    var lamp = UnityEngine.Object.Instantiate(GameObject.Find("AL_Ride0").GetComponentsInChildren<Transform>(true).First(q => q.name == "Boost").gameObject); lamp.hideFlags = HideFlags.DontSave; made.Add(lamp); lamp.SetActive(true); lamp.transform.SetPositionAndRotation(bd.transform.position, turnd); lamp.transform.localScale = new Vector3(1 + (part.Length > 3 ? F(part[3]) : .6f), 1, 1); lamp.transform.GetChild(0).gameObject.SetActive(part.Length < 3 || part[2] == ""); lamp.transform.GetChild(1).gameObject.SetActive(part.Length > 2 && part[2] != ""); }
                var wg = g.transform.Find("Wing"); wg.localScale = new Vector3(.45f, .45f, 22.9f); var bw = g.transform.Find("Bow"); if (bw) { bw.localPosition = new Vector3(0, 1.6f, 0); bw.localScale = new Vector3(.75f, part.Length > 3 && F(part[3]) > 1 ? 1.01f : .01f, 22.9f); }
                log += n + " points, end " + (g.transform.position - AlpBuild.Hub).ToString("F1") + " fwd " + fwd.ToString("F2") + "\n"; k++;
            }
            return log + AlpBuild.Shoot(file, shots, 960, 600, 75);
        } finally { foreach (var g in made) UnityEngine.Object.DestroyImmediate(g); }
    }
}
