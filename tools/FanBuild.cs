using System.Collections.Generic; using System.Linq; using BS; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
// The wind tunnel in the snow behind the terrace: a great fan in a steel duct on legs. Click it to fly in its air (page/src/game.ts fan; RideGraph "Fan").
// Made here once, placed in the game's scene under Game/AL_Fan; run again only to change it.
public static class FanBuild {
    const string D = "Assets/Alpspace/Fan/";
    static readonly Vector3 Hub = new Vector3(0, 2560, -1250), At = new Vector3(-14, -.7f, -7); // the duct's rim, in the hut's metres
    const float Snow = -3.3f;
    static List<Vector3> v; static List<Vector3> n; static List<Color> c; static List<Vector2> u; static List<int> t;
    static readonly Color Steel = new Color(.42f, .46f, .52f), Dark = new Color(.09f, .1f, .12f), Red = new Color(.75f, .09f, .11f), White = new Color(.9f, .92f, .95f), Wood = new Color(.36f, .22f, .12f), Brass = new Color(.85f, .58f, .16f);
    // what a paint is made of, in uv.y: 1 + smoothness for metal, else the smoothness alone
    static float Surf(Color k) => k.b > k.r * 1.05f ? (k.b < .2f ? .35f : 1.62f) : k.r > .6f && k.b < .3f && k.g > .3f ? 1.75f : k.r > .5f && k.g < .2f ? .72f : k.g > .6f ? .55f : .12f;
    // a shape turned about the upright axis: points (radius, height), each stretch with its own colour and hard edges
    static void Lathe(Vector2[] line, Color[] col, int sides, float spin = 0) {
        for (int k = 0; k + 1 < line.Length; k++) {
            var d = line[k + 1] - line[k]; var nm = new Vector2(d.y, -d.x).normalized; int first = v.Count;
            for (int i = 0; i <= sides; i++) { float a = i * Mathf.PI * 2 / sides; var dir = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); foreach (var p in new[] { line[k], line[k + 1] }) { v.Add(dir * p.x + Vector3.up * p.y); n.Add((dir * nm.x + Vector3.up * nm.y).normalized); c.Add(col[k % col.Length]); u.Add(new Vector2(spin, Surf(col[k % col.Length]))); } }
            for (int i = 0; i < sides; i++) { int q = first + i * 2; t.AddRange(new[] { q, q + 1, q + 3, q, q + 3, q + 2 }); }
        }
    }
    // a round bar from a to b
    static void Bar(Vector3 a, Vector3 b, float r0, float r1, Color col, int sides = 10) {
        var f = (b - a).normalized; var s = Vector3.Cross(f, Mathf.Abs(f.y) > .9f ? Vector3.right : Vector3.up).normalized; var w = Vector3.Cross(f, s); int first = v.Count;
        for (int i = 0; i <= sides; i++) { float q = i * Mathf.PI * 2 / sides; var dir = s * Mathf.Cos(q) + w * Mathf.Sin(q); v.Add(a + dir * r0); v.Add(b + dir * r1); n.Add(dir); n.Add(dir); c.Add(col); c.Add(col); u.Add(new Vector2(0, Surf(col))); u.Add(new Vector2(0, Surf(col))); }
        for (int i = 0; i < sides; i++) { int q = first + i * 2; t.AddRange(new[] { q, q + 1, q + 3, q, q + 3, q + 2 }); }
    }
    // a twisted blade with a rounded tip, thick enough to catch the light on both sides
    static void Blade(float turn) {
        const int N = 12, M = 6; var q = Quaternion.Euler(0, turn, 0);
        for (int face = 0; face < 2; face++) {
            int first = v.Count;
            for (int i = 0; i <= N; i++) for (int j = 0; j <= M; j++) {
                float r = Mathf.Lerp(.3f, 1.48f, i / (float)N), x = j / (float)M - .5f, pitch = Mathf.Lerp(38, 16, i / (float)N) * Mathf.Deg2Rad, chord = Mathf.Lerp(.34f, .62f, Mathf.Sin(i / (float)N * Mathf.PI * .65f)) * (i == N ? .45f : i == N - 1 ? .82f : 1);
                float camber = (.25f - x * x) * .12f, thick = (.25f - x * x) * .07f * (face == 0 ? 1 : -1);
                var p = new Vector3(r, -.3f + x * chord * Mathf.Sin(pitch) + camber + thick, x * chord * Mathf.Cos(pitch));
                v.Add(q * p); n.Add(q * new Vector3(0, Mathf.Cos(pitch), -Mathf.Sin(pitch)) * (face == 0 ? 1 : -1)); c.Add(i >= N - 2 ? Red : White * .82f); u.Add(new Vector2(1, i >= N - 2 ? .72f : 1.45f));
            }
            for (int i = 0; i < N; i++) for (int j = 0; j < M; j++) { int p = first + i * (M + 1) + j, r = p + M + 1; t.AddRange(face == 0 ? new[] { p, p + 1, r + 1, p, r + 1, r } : new[] { p, r + 1, p + 1, p, r, r + 1 }); }
        }
    }
    static Mesh Save(string name) {
        var path = D + name + ".asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool fresh = !m; if (fresh) m = new Mesh { name = name }; m.Clear();
        m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); if (fresh) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static void Fresh() { v = new List<Vector3>(); n = new List<Vector3>(); c = new List<Color>(); u = new List<Vector2>(); t = new List<int>(); }
    static Material Mat(string shader) { AssetDatabase.ImportAsset($"Assets/Alpspace/Shaders/Alp{shader}.shader"); var path = D + shader + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (!m) { m = new Material(Shader.Find("Alp/" + shader)) { enableInstancing = true }; AssetDatabase.CreateAsset(m, path); } return m; }
    static Transform Child(Transform p, string name, Mesh mesh, Material mat) {
        var g = new GameObject(name); g.transform.SetParent(p, false); g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Simple; return g.transform;
    }
    // the snow and rock round the hut, as colliders for a moment
    static List<MeshCollider> Solid() {
        var all = new List<MeshCollider>(); var made = new List<GameObject>();
        foreach (var path in new[] { "Assets/Alpspace/Hub/Hut.prefab", "Assets/Alpspace/Hub/HutOuter.fbx" }) { var h = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path)); if (path.EndsWith("fbx")) h.transform.position = Hub; made.Add(h); }
        foreach (var o in made) foreach (var f in o.GetComponentsInChildren<MeshFilter>()) if (f.sharedMesh && f.name.Contains("Snow") && !f.name.EndsWith("_Far")) { var g = new GameObject("fan_ground"); g.transform.SetPositionAndRotation(f.transform.position, f.transform.rotation); g.transform.localScale = f.transform.lossyScale; var k = g.AddComponent<MeshCollider>(); k.sharedMesh = f.sharedMesh; all.Add(k); }
        foreach (var o in made) Object.DestroyImmediate(o); Physics.SyncTransforms(); return all;
    }
    public static string Go() {
        if (!AssetDatabase.IsValidFolder("Assets/Alpspace/Fan")) AssetDatabase.CreateFolder("Assets/Alpspace", "Fan");
        var s = EditorSceneManager.GetActiveScene(); var root = s.GetRootGameObjects().First(o => o.name == "Game").transform; var old = root.Find("AL_Fan"); if (old) Object.DestroyImmediate(old.gameObject);
        var fan = new GameObject("AL_Fan").transform; fan.SetParent(root, false); fan.position = Hub + At;
        var said = ""; var solid = Solid();
        float Ground(Vector3 p) { var ray = new Ray(new Vector3(p.x, Hub.y + 30, p.z), Vector3.down); float best = -1e9f; foreach (var k in solid) if (k.Raycast(ray, out var h, 60) && h.point.y < Hub.y + At.y - .5f) best = Mathf.Max(best, h.point.y); return best > -1e8f ? best : Hub.y - 7; }
        Fresh();
        // the duct: a bell-mouthed rim outside, a smooth throat inside, a red band and a brass lip
        Lathe(new[] { new Vector2(1.86f, -.75f), new Vector2(1.95f, -.62f), new Vector2(1.9f, -.45f), new Vector2(1.9f, -.22f), new Vector2(1.93f, -.08f), new Vector2(1.86f, .02f), new Vector2(1.74f, .05f), new Vector2(1.62f, 0), new Vector2(1.56f, -.12f), new Vector2(1.56f, -.75f), new Vector2(1.86f, -.75f) },
              new[] { Steel * .8f, Steel, Red, Steel, Brass, Brass, Brass, Steel, Dark * 2, Steel * .6f }, 56);
        Lathe(new[] { new Vector2(1.56f, -.74f), new Vector2(.02f, -.74f) }, new[] { Dark }, 56); // the floor of the duct
        // the motor under the blades and its cap over them
        Lathe(new[] { new Vector2(.34f, -.74f), new Vector2(.34f, -.22f), new Vector2(.28f, -.12f), new Vector2(.17f, -.06f), new Vector2(.02f, -.04f) }, new[] { Steel * .7f, Brass, Red, Red }, 28);
        // six legs down into the snow, braced, each on a wooden pad
        for (int i = 0; i < 6; i++) {
            float a = (i + .5f) * Mathf.PI / 3, b = (i + 1.5f) * Mathf.PI / 3; Vector3 Dir(float q) => new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q));
            Vector3 top = Dir(a) * 1.7f + Vector3.up * -.7f, foot = Dir(a) * 2.15f, next = Dir(b) * 2.15f; foot.y = Ground(Hub + At + foot) - At.y - Hub.y - .12f; next.y = Ground(Hub + At + next) - At.y - Hub.y - .12f; said += $"{foot.y + At.y:0.0} ";
            Bar(top, foot, .11f, .14f, Wood); Bar(Vector3.Lerp(top, foot, .1f), Vector3.Lerp(Dir(b) * 1.7f + Vector3.up * -.7f, next, .5f), .045f, .045f, Steel * .6f, 8);
            Bar(Vector3.Lerp(top, foot, .52f), Vector3.Lerp(Dir(b) * 1.7f + Vector3.up * -.7f, next, .92f), .04f, .04f, Steel * .6f, 8);
            Bar(foot, foot + Vector3.up * .16f, .26f, .2f, Wood * .8f, 14);
        }
        var body = Child(fan, "Body", Save("FanBody"), Mat("Fan"));
        // the grille over the blades, just under the rim: what the air comes through
        Fresh();
        foreach (var r in new[] { .55f, .95f, 1.33f }) Lathe(new[] { new Vector2(r + .02f, -.06f), new Vector2(r, -.04f), new Vector2(r - .02f, -.06f) }, new[] { Steel }, 56);
        for (int i = 0; i < 12; i++) { float a = i * Mathf.PI / 6; var dir = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Bar(dir * .16f + Vector3.up * -.07f, dir * 1.58f + Vector3.up * -.07f, .016f, .016f, Steel, 6); }
        Child(fan, "Grille", Save("FanGrille"), Mat("Fan"));
        Fresh(); for (int i = 0; i < 6; i++) Blade(i * 60); var blades = Child(fan, "Blades", Save("FanBlades"), Mat("Fan"));
        var mb = blades.GetComponent<MeshFilter>().sharedMesh; mb.bounds = new Bounds(new Vector3(0, -.3f, 0), new Vector3(3.1f, .5f, 3.1f));
        // the air
        Fresh(); const int S = 64;
        for (int i = 0; i <= S; i++) { float a = i * Mathf.PI * 2 / S; var dir = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); v.Add(dir * 1.55f); v.Add(dir * 1.9f + Vector3.up * 8.5f); n.Add(dir); n.Add(dir); c.Add(Color.white); c.Add(Color.white); u.Add(new Vector2(i / (float)S, 0)); u.Add(new Vector2(i / (float)S, 1)); }
        for (int i = 0; i < S; i++) { int q = i * 2; t.AddRange(new[] { q, q + 1, q + 3, q, q + 3, q + 2 }); }
        Child(fan, "Air", Save("FanAir"), Mat("Air"));
        // what a hand or a pointer clicks: the whole column of air, and it stands in nobody's way
        var box = fan.gameObject.AddComponent<BoxCollider>(); box.isTrigger = true; box.center = new Vector3(0, 3, 0); box.size = new Vector3(3.8f, 6.4f, 3.8f);
        var id = fan.gameObject.AddComponent<BSObjectId>(); id.Id = "alp_al_fan"; fan.gameObject.AddComponent<BSColliderEvents>();
        foreach (var k in solid) Object.DestroyImmediate(k.gameObject);
        EditorSceneManager.MarkSceneDirty(s); AssetDatabase.SaveAssets(); EditorSceneManager.SaveScene(s);
        return $"fan in: {body.GetComponent<MeshFilter>().sharedMesh.vertexCount} + {mb.vertexCount} vertices, feet at {said}";
    }
}
