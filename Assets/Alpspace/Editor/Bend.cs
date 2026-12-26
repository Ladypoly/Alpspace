using System; using System.IO; using System.Linq; using Newtonsoft.Json.Linq; using UnityEditor; using UnityEngine;

// The mountains are modelled straight and bent along a winding line: the models here, on import; everything else by tools/AlpBend.cs, the page by page/src/bend.ts.
// The same sums stand in tools/bend.py, which also explains them. A mountain's turns are in its bend.json; without that file it stays as it was modelled.
public class Bend {
    const double Core = 18, Calm = 2.6, Bank = 24, Side = 30, Fade = 45; const int Lo = -200, Hi = 3200, Steps = 24;
    readonly double[][] turns, hold; readonly double[] cx = new double[Hi - Lo + 1], cz = new double[Hi - Lo + 1];
    public static string File(string folder) => folder.TrimEnd('/') + "/bend.json";
    public static Bend Of(string folder) => System.IO.File.Exists(File(folder)) ? new Bend(System.IO.File.ReadAllText(File(folder))) : null;
    public Bend(string json) {
        var j = JObject.Parse(json); double[][] Rows(string n) => (j[n] as JArray ?? new JArray()).Select(r => r.Select(q => (double)q).ToArray()).ToArray();
        turns = Rows("turns").Select(t => new[] { t[0], t[1], t[2] * Math.PI / 180 }).ToArray(); hold = Rows("hold");
        for (int i = 1; i < cx.Length; i++) { double a = Head(Lo + i - 1, 0), b = Head(Lo + i, 0); cx[i] = cx[i - 1] + (Math.Sin(a) + Math.Sin(b)) / 2; cz[i] = cz[i - 1] + (Math.Cos(a) + Math.Cos(b)) / 2; }
        double x0 = cx[-Lo], z0 = cz[-Lo]; for (int i = 0; i < cx.Length; i++) { cx[i] -= x0; cz[i] -= z0; }
    }
    double Head(double z, double off) { double o = 0; foreach (var t in turns) o += t[2] * (.5 + .5 * Math.Tanh(.7979 * (z - t[0]) / Math.Sqrt(t[1] * t[1] + Calm * Calm * off * off))); return o; }
    double Curve(double z) { double o = 0; foreach (var t in turns) { double c = Math.Cosh(Math.Max(-40, Math.Min(40, .7979 * (z - t[0]) / t[1]))); o += t[2] / t[1] * .39895 / (c * c); } return o; }
    double CoreAt(double z) { double o = Core; foreach (var h in hold) { double t = Math.Max(0, Math.Min(1, Math.Max(h[0] - z, z - h[1]) / (h.Length > 3 ? h[3] : Fade))); o = Math.Max(o, Core + (h[2] - Core) * (1 - t * t * (3 - 2 * t))); } return o; }
    double Lift(double x, double z) => -Bank * Curve(z) * Side * Math.Tanh(x / Side);
    (double x, double z) Ground(double x, double z) {
        double q = Math.Max(Lo, Math.Min(Hi, z)), over = z - q; int i = Math.Min((int)(q - Lo), cx.Length - 2); double f = q - Lo - i, h = Head(z, 0), e = over == 0 ? 0 : Head(q, 0);
        double px = cx[i] + (cx[i + 1] - cx[i]) * f + Math.Sin(e) * over, pz = cz[i] + (cz[i + 1] - cz[i]) * f + (over == 0 ? 0 : Math.Cos(e) * over), w = CoreAt(z), core = Math.Max(-w, Math.Min(w, x)); px += Math.Cos(h) * core; pz -= Math.Sin(h) * core;
        double far = Math.Abs(x - core); if (far > 0) { int s = Math.Sign(x); for (int k = 0; k < Steps; k++) { double a = far * k * k / (Steps * Steps), b = far * (k + 1) * (k + 1) / (Steps * Steps), g = Head(z, (a + b) / 2); px += Math.Cos(g) * s * (b - a); pz -= Math.Sin(g) * s * (b - a); } }
        return (px, pz);
    }
    double HeadAt(double x, double z) => Head(z, Math.Max(0, Math.Abs(x) - CoreAt(z)));
    // degrees to the right of straight down, for something that stands there
    public float Yaw(Vector3 p) => (float)(HeadAt(p.x, p.z) * 180 / Math.PI);
    public Vector3 At(Vector3 p) { var g = Ground(p.x, p.z); return new Vector3((float)g.x, (float)(p.y + Lift(p.x, p.z)), (float)g.z); }
    // the other way: from the bent mountain to straight metres
    public Vector3 Back(Vector3 p) {
        int near = 0; double best = double.MaxValue; for (int i = 0; i < cx.Length; i++) { double d = (cx[i] - p.x) * (cx[i] - p.x) + (cz[i] - p.z) * (cz[i] - p.z); if (d < best) { best = d; near = i; } }
        double z = Lo + near, h = Head(z, 0), x = (p.x - cx[near]) * Math.Cos(h) - (p.z - cz[near]) * Math.Sin(h);
        for (int n = 0; n < 12; n++) { var a = Ground(x, z); var b = Ground(x, z + .5); h = HeadAt(x, z); double jx = Math.Cos(h), jz = -Math.Sin(h), kx = (b.x - a.x) / .5, kz = (b.z - a.z) / .5, d = jx * kz - jz * kx, ex = p.x - a.x, ez = p.z - a.z; x += (ex * kz - ez * kx) / d; z += (jx * ez - jz * ex) / d; if (Math.Abs(ex) + Math.Abs(ez) < 1e-5) break; }
        return new Vector3((float)x, (float)(p.y - Lift(x, z)), (float)z);
    }
    // surfaces turn with the ground under them
    Vector3 Normal(Vector3 p, Vector3 n, bool back) {
        const double e = .25; double h = HeadAt(p.x, p.z); var a = Ground(p.x, p.z - e); var b = Ground(p.x, p.z + e);
        var dx = new Vector3((float)Math.Cos(h), (float)((Lift(p.x + e, p.z) - Lift(p.x - e, p.z)) / (2 * e)), (float)-Math.Sin(h)); var dz = new Vector3((float)((b.x - a.x) / (2 * e)), (float)((Lift(p.x, p.z + e) - Lift(p.x, p.z - e)) / (2 * e)), (float)((b.z - a.z) / (2 * e)));
        return (back ? new Vector3(Vector3.Dot(dx, n), n.y, Vector3.Dot(dz, n)) : Vector3.Cross(Vector3.up, dz) * n.x + Vector3.Cross(dz, dx) * n.y + Vector3.Cross(dx, Vector3.up) * n.z).normalized;
    }
    // was: how it is bent already, null for straight
    public static void Shape(Mesh m, Bend was, Bend now) {
        var v = m.vertices; var n = m.normals; bool lit = n.Length == v.Length; var box = m.bounds; m.RecalculateBounds(); var own = m.bounds; own.Expand(2); bool wide = !own.Contains(box.min) || !own.Contains(box.max); // wider on purpose: its shader moves it
        System.Threading.Tasks.Parallel.For(0, v.Length, i => { if (was != null) { v[i] = was.Back(v[i]); if (lit) n[i] = was.Normal(v[i], n[i], true); } if (now != null) { if (lit) n[i] = now.Normal(v[i], n[i], false); v[i] = now.At(v[i]); } });
        m.vertices = v; if (lit) m.normals = n; m.RecalculateBounds(); if (wide) { var b = m.bounds; b.Encapsulate(box); m.bounds = b; }
    }
}
public class BendModels : AssetPostprocessor {
    // what a mover's shader drives along a line of its own stays straight, and is turned as one piece
    static readonly string[] Whole = { "Train", "Helicopter" };
    // what stands on the snow carries simpler versions of itself: the further away, the fewer triangles, with the same light on it. Half: the first half goes when a piece is 2^(Half - 1) pixels wide, then one half more each time it looks half as big
    static readonly string[] Thin = { "Basalt", "Rocks", "Props", "Lava" }; const float Half = 11;
    void OnPostprocessModel(GameObject g) {
        float gear = assetPath == "Assets/Alpspace/Ride/Gear.fbx" ? 9 : assetPath == "Assets/Alpspace/Ride/Rack.fbx" ? 10.5f : 0; if (gear > 0) foreach (var m in g.GetComponentsInChildren<MeshFilter>(true).Select(q => q.sharedMesh).Where(q => q && q.subMeshCount == 1 && q.triangles.Length > 1500).Distinct()) { MeshLodUtility.GenerateMeshLods(m, 3); m.lodSelectionCurve = new Mesh.LodSelectionCurve(1, gear); } // boards: simpler from about six metres on
        var folder = Path.GetDirectoryName(assetPath).Replace('\\', '/'); if (!assetPath.StartsWith("Assets/Alpspace/") || !Path.GetFileName(assetPath).StartsWith(Path.GetFileName(folder))) return; if (Bend.File(folder) is var f && !File.Exists(f)) return;
        context.DependsOnSourceAsset(f); var bend = Bend.Of(folder); foreach (var m in g.GetComponentsInChildren<MeshFilter>(true).Select(q => q.sharedMesh).Where(q => q && !Whole.Any(w => q.name.StartsWith(w))).Distinct()) Bend.Shape(m, null, bend);
        if (Thin.Any(k => assetPath.EndsWith(k + ".fbx"))) foreach (var m in g.GetComponentsInChildren<MeshFilter>(true).Select(q => q.sharedMesh).Where(q => q && q.subMeshCount == 1 && q.triangles.Length > 2700).Distinct()) { MeshLodUtility.GenerateMeshLods(m, 5); m.lodSelectionCurve = new Mesh.LodSelectionCurve(1, assetPath.EndsWith("Lava.fbx") ? Half - 1 : Half); }
    }
}
