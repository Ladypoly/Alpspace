// Where a race track shows no snow: looks straight down along every way of a mountain, without the baked light, and writes the colour of each 2 m cell to output/bare.
// BareScan.Many ["ember frozen_wave whiteout_city dragon_rest"] (joined behind output/LightAll.cs, with using System.Globalization), then python tools/slopes/bare.py
public static class BareScan {
    static float On1(Vector3[] l, float z, bool y) { int i = Array.FindIndex(l, q => q.z > z); if (i < 1) { var e = i == 0 ? l[0] : l[l.Length - 1]; return y ? e.y : e.x; } float k = Mathf.InverseLerp(l[i - 1].z, l[i].z, z); var p = Vector3.Lerp(l[i - 1], l[i], k); return y ? p.y : p.x; }
    // straight down along every way, without the baked light: what colour lies in each 2 m cell, and how high
    public static string Go(string id) {
        AlpSlope.Use(id); AlpStage.Shop(); var s = AlpSlope.Now; var co = JObject.Parse(File.ReadAllText(s.Dir + "course.json")); var bend = Bend.Of(s.Dir); var hub = AlpBuild.Hub + s.At; Physics.SyncTransforms();
        var root = AlpSlope.Root(s); var all = root.GetComponentsInChildren<Renderer>(true); var was = all.Select(r => r.lightmapIndex).ToArray(); foreach (var r in all) r.lightmapIndex = -1;
        var go = new GameObject("BareCam"); var cam = go.AddComponent<Camera>(); cam.orthographic = true; cam.enabled = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.magenta; cam.nearClipPlane = .1f; cam.farClipPlane = 70; cam.allowHDR = false; cam.allowMSAA = false;
        const int PX = 4, STEP = 10; const float WIDE = 48, C = 2; int w = (int)(WIDE * 2 * PX), sh = (STEP + 6) * PX; cam.orthographicSize = (STEP + 6) / 2f; cam.aspect = w / (float)sh; var rt = new RenderTexture(w, sh, 24); cam.targetTexture = rt; var one = new Texture2D(w, sh, TextureFormat.RGB24, false); var o = "";
        try {
        foreach (var way in ((JObject)co["ways"]).Properties()) foreach (var up in new[] { 7f, 22f }) {
            var line = way.Value.Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); var sb = new System.Text.StringBuilder(); int n = Mathf.CeilToInt(((float)co["finish"] + 60) / STEP), cells = 0;
            Vector3 On(Vector3 q) => hub + (bend == null ? q : bend.At(q));
            for (int k = 0; k < n; k++) { float z = (k + .5f) * STEP, x = On1(line, z, false), y = On1(line, z, true); var mid = On(new Vector3(x, y, z)); var a = On(new Vector3(x, y, z - 2)); var b = On(new Vector3(x, y, z + 2)); var f = b - a; f.y = 0; go.transform.SetPositionAndRotation(mid + Vector3.up * up, Quaternion.LookRotation(Vector3.down, f.normalized)); cam.Render(); RenderTexture.active = rt; one.ReadPixels(new Rect(0, 0, w, sh), 0, 0); var px = one.GetPixels32();
                for (float cz = k * STEP + C / 2; cz < (k + 1) * STEP; cz += C) for (int i = 0; i < 46; i++) { float cx = Mathf.Floor(x / C) * C + (i - 23) * C + C / 2; var at = On(new Vector3(cx, y, cz)); var v = cam.WorldToViewportPoint(at); int u0 = (int)(v.x * w), v0 = (int)(v.y * sh); if (u0 < 4 || v0 < 4 || u0 >= w - 4 || v0 >= sh - 4) continue;
                    if (!Physics.Raycast(new Vector3(at.x, mid.y + up, at.z), Vector3.down, out var h, up + 25, RideGroundMask) || h.normal.y < .5f) continue;
                    sb.Append((int)cx).Append(' ').Append((int)cz).Append(' ').Append((h.point.y - at.y + y).ToString("0.0", CultureInfo.InvariantCulture)).Append(' ').Append(h.collider.name.Replace(' ', '_')); foreach (var (dx, dy) in new[] { (0, 0), (-3, -3), (3, -3), (-3, 3), (3, 3) }) { var c = px[(v0 + dy) * w + u0 + dx]; sb.Append(' ').Append(c.r).Append(',').Append(c.g).Append(',').Append(c.b); } sb.Append('\n'); cells++; } }
            File.WriteAllText($"output/bare/c_{s.Name}_{way.Name}_{(int)up}.txt", sb.ToString()); o += way.Name + " " + cells + "; ";
        } } finally { RenderTexture.active = null; for (int i = 0; i < all.Length; i++) all[i].lightmapIndex = was[i]; UnityEngine.Object.DestroyImmediate(go); }
        return s.Name + ": " + o;
    }
    const int RideGroundMask = 1 | 1 << 14;
    public static string Many(string ids) { var o = ""; foreach (var i in ids.Split(' ')) o += Go(i) + "\n"; return o; }
}
