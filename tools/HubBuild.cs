using System; using System.IO; using System.Linq; using BS; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

static class Types { public static Type GetTypes0(this System.Reflection.Assembly a, string name) { if (!a.GetName().Name.Contains("Ora")) return null; try { return a.GetTypes().FirstOrDefault(t => t.Name == name); } catch { return null; } } }
// The hut's ground in the game scene, with the spawn, settings and the SDK's start object. The hut itself: tools/HutBuild.cs.
public static class HubBuild {
    const string H = "Assets/Alpspace/Hub/";
    // What stays in the game's scene: the hut's floor and walls, unseen, so nobody falls while the hut itself is loading or gone; the spawn and the settings
    public static string Ground() {
        var s = AlpStage.Both(); AlpBuild.Model(H + "HubCollision.fbx", true); foreach (var r in s.GetRootGameObjects().Where(g => g.name == "HubGround" || g.name == "Hub").ToArray()) UnityEngine.Object.DestroyImmediate(r);
        var ground = new GameObject("HubGround").transform; ground.position = AlpBuild.Hub; int n = 0; foreach (var m in AssetDatabase.LoadAllAssetsAtPath(H + "HubCollision.fbx").OfType<Mesh>().OrderBy(q => q.name)) { var g = new GameObject(m.name); g.transform.SetParent(ground, false); g.AddComponent<MeshCollider>().sharedMesh = m; n++; }
        void Once<T>(string name, Action<GameObject> fill) where T : Component { foreach (var r in s.GetRootGameObjects().Where(q => q.name == name).ToArray()) UnityEngine.Object.DestroyImmediate(r); var g = new GameObject(name); g.AddComponent<T>(); fill(g); }
        void Put(Component c, string f, Action<SerializedProperty> w) { var so = new SerializedObject(c); var p = so.FindProperty(f); if (p == null) throw new Exception("no " + f); w(p); so.ApplyModifiedPropertiesWithoutUndo(); }
        // Play mode serves the page on 42068 for every project, so with two editors playing the second gets the first one's page. Ours has its own; the builder strips this object.
        Once<BSStarterUpper>("BSStarterUpper", g => { var ora = g.AddComponent(AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("OraManager") ?? a.GetTypes0("OraManager")).First(t => t != null)); Put(ora, "staticPort", p => p.intValue = 42168); });
        Once<BSSpawn>("Spawn", g => { g.transform.SetPositionAndRotation(RideBuild.Cabin + new Vector3(0, .05f, .25f), Quaternion.Euler(0, 180, 0)); Put(g.GetComponent<BSSpawn>(), "radius", p => p.floatValue = .45f); /* everyone arrives in the cable car; the page takes them on to the hut */ });
        Once<BSSettings>("Settings", g => { var c = g.GetComponent<BSSettings>(); Put(c, "clippingPlane", p => p.vector2Value = new Vector2(.05f, 40000)); Put(c, "safetyNetHeight", p => p.floatValue = -300 /* the app puts every shared thing below -250 back where it started, boards too: the whole world lies 2000 m up for that. The lowest snow is at 1215 */); Put(c, "refreshRate", p => p.floatValue = 90 /* a second, on the headsets that can: shows how much room there is */); Put(c, "megaphoneDistanceMultiplier", p => p.floatValue = 100 /* full to 4 km, silent at 10: a mountain is kilometres long and the default ends at 100 m */); Put(c, "enableSpiderMan", p => p.boolValue = false); Put(c, "enableBirdFlight", p => p.boolValue = false); });
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, AlpBuild.ScenePath); return "ground placed, " + n + " parts";
    }
}
