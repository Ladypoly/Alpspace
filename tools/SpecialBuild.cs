using System; using System.Collections.Generic; using System.IO; using System.Linq; using BS; using Unity.VisualScripting; using UnityEditor; using UnityEngine; using UnityEngine.Rendering; using UV = Unity.VisualScripting;

// Makes the small file of a special: RideBuild.SpecialIn ["galaxy,aurora,yeti,bell"] takes the finished parts from output/designs/ready/<name>/ into Assets/Alpspace/Special/<name>/ and makes Special<Name>.prefab, which AlpBundle.Make packs.
// Materials: own (what the rider sees under their own feet; it shows their boost, their steering, their landing), near (everybody else's), room (in the gondola). PC draws the full shader, the headset the cheaper one, chosen when it is compiled.
public static partial class RideBuild {
    const string ReadyFrom = "output/designs/ready/"; static string Cap(string n) => char.ToUpper(n[0]) + n.Substring(1);
    static string HereName(string n) => "AL_" + (n == "bell" ? "GreatBell" : Cap(n)) + "Here"; // MARKS in page/src/maps.ts
    static void ImportPic(string path, bool srgb, int w, int h) {
        var t = (TextureImporter)AssetImporter.GetAtPath(path); t.sRGBTexture = srgb; t.alphaSource = TextureImporterAlphaSource.FromInput; t.alphaIsTransparency = false; t.wrapMode = TextureWrapMode.Repeat; t.mipmapEnabled = true; t.anisoLevel = 4; t.filterMode = FilterMode.Trilinear; t.npotScale = TextureImporterNPOTScale.None; t.isReadable = false; int size = Mathf.Max(w, h); t.maxTextureSize = size;
        foreach (var (plat, fmt) in new[] { ("Android", TextureImporterFormat.ASTC_6x6), ("Standalone", TextureImporterFormat.BC7) }) { var p = t.GetPlatformTextureSettings(plat); p.overridden = true; p.maxTextureSize = size; p.format = fmt; t.SetPlatformTextureSettings(p); } t.SaveAndReimport();
    }
    // how much higher than on an ordinary deck its boost level lies, in metres, for board and skis: just over the surface where the blocks are read, straps and steep tips left out (measured on the shapes, 1 January). Too high and it floats round the shins
    static readonly Dictionary<string, (float, float)> Lifts = new Dictionary<string, (float, float)> { ["galaxy"] = (.14f, .10f), ["aurora"] = (.10f, .16f), ["yeti"] = (.17f, .17f), ["bell"] = (.10f, .10f) };
    public static string SpecialIn(string names) {
        var said = ""; Directory.CreateDirectory(Sp); var none = Nothing(); var graph = RideGraph.SaveHere(Sp + "SpecialHere.asset", Hub + Letterbox + Vector3.up * 10);
        foreach (var n in names.Split(',')) {
            string d = ReadyFrom + n + "/", a = Sp + n + "/"; Directory.CreateDirectory(a); foreach (var f in Directory.GetFiles(d).Where(f => !f.Contains("_far") && !f.Contains("_preview") && (f.EndsWith(".png") || f.EndsWith(".asset")))) File.Copy(f, a + Path.GetFileName(f), true);
            var code = $"output/designs/work/lab/unity/ship/Special_{n}.shader"; File.Copy(code, a + $"Special_{n}.shader", true); AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var l in File.ReadAllLines(d + "pics.txt")) { var q = l.Split(' '); if (File.Exists(a + q[0] + ".png")) ImportPic(a + q[0] + ".png", q[1] == "1", int.Parse(q[2]), int.Parse(q[3])); }
            var shader = AssetDatabase.LoadAssetAtPath<Shader>(a + $"Special_{n}.shader"); if (!shader || ShaderUtil.ShaderHasError(shader)) throw new Exception(n + ": the shader has errors");
            Mesh Shape(string kind, string step, bool light) { var m = AssetDatabase.LoadAssetAtPath<Mesh>(a + $"{n}_{kind}{step}{(light ? "_light" : "")}.asset"); if (!m && !light) throw new Exception($"{n}_{kind}{step}: no shape"); return m ? m : none; }
            Material Look(string kind, string use, bool light) {
                string step = use == "own" ? "" : "_near", p = a + $"{n}_{kind}_{use}{(light ? "_light" : "")}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, p); } m.shader = shader; m.enableInstancing = true;
                for (int k = 0; k < 5; k++) { var f = new[] { $"{n}_{kind}{step}_{k}.png", $"{n}_{kind}_{k}.png", $"{n}_{k}.png" }.FirstOrDefault(q => File.Exists(a + q)); m.SetTexture("_T" + k, f == null ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(a + f)); } // the step's own picture, else the kind's, else the one for all
                m.SetVector("_Half", kind == "ski" ? new Vector4(.24f, .80f, .02f, 0) : new Vector4(.27f, .92f, 0, 0)); m.SetFloat("_Cull", n == "yeti" ? 2 : 0); m.SetFloat("_Own", use == "own" ? 1 : 0); m.SetFloat("_Room", use == "room" ? 1 : 0); m.SetFloat("_Stunt", use == "room" ? 0 : 1); m.SetFloat("_Probe", use == "room" || light ? 0 : 1); m.SetFloat("_Still", -1);
                m.SetFloat("_SrcBlend", 1); m.SetFloat("_DstBlend", light ? 10 : 0); m.SetFloat("_ZWrite", light ? 0 : 1); m.renderQueue = light ? 3000 : -1; EditorUtility.SetDirty(m); return m;
            }
            var root = new GameObject("Special" + Cap(n)); try {
                AlpBuild.Here(root.transform, HereName(n)); var here = root.transform.Find(HereName(n)); var v = here.gameObject.AddComponent<Variables>().declarations; v.Set("First", (float)(RideGraph.Later + Array.IndexOf(Extras, n) * 2)); var kept = G(root.transform, "Kept", Vector3.zero); // never shown: it makes sure that shapes and shaders travel with the file
                foreach (int k in new[] { 0, 1 }) { var kind = k == 0 ? "board" : "ski"; var own = Shape(kind, "", false); var near = Shape(kind, "_near", false);
                    foreach (var (key, o) in new (string, object)[] { ("m", own), ("s", Look(kind, "own", false)), ("g", Shape(kind, "", true)), ("h", Look(kind, "own", true)), ("n", near), ("q", Look(kind, "near", false)), ("j", Shape(kind, "_near", true)), ("k", Look(kind, "near", true)), ("c", Look(kind, "room", false)), ("d", Look(kind, "room", true)), ("p", Rest(near)), ("y", Vector3.up * ((k == 1 ? Lifts[n].Item2 : Lifts[n].Item1) - .85f)) }) v.Set(key + k, o);
                    foreach (var (f, r) in new[] { ("m", "s"), ("g", "h"), ("n", "q"), ("j", "k"), ("n", "c"), ("j", "d") }) { var t = G(kept, kind + "_" + r, Vector3.zero); t.gameObject.AddComponent<MeshFilter>().sharedMesh = (Mesh)v.Get(f + k); t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = (Material)v.Get(r + k); }
                    said += $"{n} {kind}: own {own.triangles.Length / 3} + {((Mesh)v.Get("g" + k)).triangles.Length / 3}, near {near.triangles.Length / 3} + {((Mesh)v.Get("j" + k)).triangles.Length / 3} triangles, size {own.bounds.size:F2}, boost level lifted {(k == 1 ? Lifts[n].Item2 : Lifts[n].Item1):F3}, stands at {v.Get("p" + k)}\n"; }
                kept.gameObject.SetActive(false); here.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(graph); PrefabUtility.SaveAsPrefabAsset(root, a + "Special" + Cap(n) + ".prefab");
            } finally { UnityEngine.Object.DestroyImmediate(root); }
        }
        AssetDatabase.SaveAssets(); return said;
    }
}
