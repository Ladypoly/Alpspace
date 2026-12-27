using System.Collections.Generic; using System.Linq; using UnityEngine; using UnityEngine.Rendering;
// Which pieces of the first mountain can be seen from the hut and its terrace at all? AlpSeen.Run [], with AlpStage.All open, writes the ones nobody can see
// to Assets/Alpspace/Village/unseen.txt. AlpLight.Finish puts those under AL_OutOfSight, which the page switches off while its player is up there.
// Every piece is painted in a colour of its own and looked for in pictures from all over the place. Leaves have holes: they hide nothing behind them.
public static class AlpSeen {
    const int N = 1024, Few = 100;
    public static string Run() {
        var hub = new Vector3(0, 2560, -1250); var all = Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled && r.gameObject.activeInHierarchy).ToArray();
        var keep = all.Select(r => r.sharedMaterials).ToArray(); var holes = keep.Select(k => k.Any(m => m && (m.renderQueue >= 2450 || m.shader.name.Contains("Tree")))).ToArray(); var clear = keep.Select(k => k.Any(m => m && m.renderQueue > 2600)).ToArray();
        var px = new int[all.Length]; var made = new List<Material>(); var sh = Shader.Find("Universal Render Pipeline/Unlit"); bool fog = RenderSettings.fog; RenderSettings.fog = false; int views = 0;
        var go = new GameObject("tmpcam") { hideFlags = HideFlags.HideAndDontSave }; var rt = new RenderTexture(N, N, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var tex = new Texture2D(N, N, TextureFormat.RGB24, false);
        try {
            for (int i = 0; i < all.Length; i++) { int n = i + 1; var m = new Material(sh); m.SetColor("_BaseColor", new Color32((byte)(n % 32 * 8 + 4), (byte)(n / 32 % 32 * 8 + 4), 4, 255)); m.SetFloat("_Cull", 0); made.Add(m); all[i].sharedMaterials = Enumerable.Repeat(m, keep[i].Length).ToArray(); }
            var cam = go.AddComponent<Camera>(); cam.fieldOfView = 90; cam.aspect = 1; cam.nearClipPlane = .05f; cam.farClipPlane = 1500; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.black; cam.allowMSAA = false; cam.allowHDR = false; cam.targetTexture = rt;
            for (int pass = 0; pass < 2; pass++) {
                for (int i = 0; i < all.Length; i++) all[i].enabled = !clear[i] && (pass == 1 || !holes[i]);
                foreach (var x in new[] { -12f, -8, -4, 0, 4, 8, 12 }) foreach (var z in new[] { -13f, -9, -5, 0, 4, 8, 12, 16, 20 }) foreach (var y in new[] { 1.1f, 2.3f }) for (int a = -90; a <= 90; a += 90) {
                    go.transform.SetPositionAndRotation(hub + new Vector3(x, y, z), Quaternion.Euler(0, a, 0)); cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, N, N), 0, 0); views++;
                    foreach (var c in tex.GetPixels32()) if (c.b < 12 && (c.r | c.g) != 0) { int n = c.r / 8 + c.g / 8 * 32 - 1; if (n >= 0 && n < all.Length && holes[n] == (pass == 1)) px[n]++; }
                }
            }
        } finally { RenderTexture.active = null; for (int i = 0; i < all.Length; i++) { all[i].sharedMaterials = keep[i]; all[i].enabled = true; } foreach (var m in made) Object.DestroyImmediate(m); Object.DestroyImmediate(go); RenderSettings.fog = fog; }
        var kinds = new[] { "FarTerrain_", "FarRocks_", "FarStuff_", "FarBasalt_", "Rocks_", "Props_", "Trees_", "Basalt_" }; int T(MeshRenderer r) { var m = r.GetComponent<MeshFilter>().sharedMesh; return Enumerable.Range(0, m.subMeshCount).Sum(k => (int)m.GetIndexCount(k) / 3); }
        var village = Enumerable.Range(0, all.Length).Where(i => all[i].transform.root.name == "Village" && kinds.Any(k => all[i].name.StartsWith(k))).ToArray(); var gone = village.Where(i => px[i] <= Few).ToArray();
        System.IO.File.WriteAllText("Assets/Alpspace/Village/unseen.txt", string.Join("\n", gone.Select(i => all[i].name).OrderBy(n => n)) + "\n");
        return $"{views} views, {all.Length} pieces, {gone.Length} of {village.Length} unseen; seen: " + string.Join(" ", village.Except(gone).OrderByDescending(i => T(all[i])).Select(i => all[i].name + " " + px[i]));
    }
}
