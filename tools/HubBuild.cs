using System; using System.IO; using System.Linq; using BS; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;

static class Types { public static Type GetTypes0(this System.Reflection.Assembly a, string name) { if (!a.GetName().Name.Contains("Ora")) return null; try { return a.GetTypes().FirstOrDefault(t => t.Name == name); } catch { return null; } } }
// The ski hut, put into the scene as the hub agent's files describe it, with the spawn, settings and the SDK's start object.
public static class HubBuild {
    const string H = "Assets/Alpspace/Hub/";
    public static string All() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = AlpStage.Shop();
        foreach (var n in new[] { "HubInterior", "HubOutside", "HubProps", "HubTerrace", "HubSummit", "HubTimber" }) AlpBuild.Tex(H + n + ".png", 2048, true, false, TextureWrapMode.Clamp, n == "HubProps" || n == "HubInterior" ? 5 : 6);
        AlpBuild.Tex(H + "Cloth_Flags.png", 512, true, false, TextureWrapMode.Clamp, 5); AlpBuild.Tex(H + "Fire_Flames.png", 256, true, true, TextureWrapMode.Clamp, 5);
        foreach (var n in new[] { "Glow_Bulbs", "Glow_MapRun", "Glow_Signs", "Glow_Window" }) { var t = (TextureImporter)AssetImporter.GetAtPath(H + n + ".png"); t.sRGBTexture = true; t.mipmapEnabled = false; t.textureCompression = TextureImporterCompression.Uncompressed; t.npotScale = TextureImporterNPOTScale.None; t.wrapMode = TextureWrapMode.Clamp; t.SaveAndReimport(); }
        foreach (var r in s.GetRootGameObjects().Where(g => g.name == "Hub").ToArray()) UnityEngine.Object.DestroyImmediate(r); var root = new GameObject("Hub", typeof(BSBakedLighting)).transform; { var so = new SerializedObject(root.GetComponent<BSBakedLighting>()); so.FindProperty("includeLightmaps").boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); } /* on once the new hut is lit by Bakery; the old one has its light painted in */ root.position = AlpBuild.Hub; long tris = 0;
        foreach (var f in new[] { "HubShell", "HubExterior", "HubInterior", "HubTerrace", "HubSummit", "HubEffects" }) {
            AlpBuild.Model(H + f + ".fbx", false); var part = new GameObject(f).transform; part.SetParent(root, false);
            foreach (var m in AssetDatabase.LoadAllAssetsAtPath(H + f + ".fbx").OfType<Mesh>().OrderBy(q => q.name)) {
                var g = new GameObject(m.name); g.transform.SetParent(part, false);  g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); tris += m.triangles.Length / 3; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                var tex = m.name == "HubShell_Room" ? "HubInterior" : m.name == "HubShell_Timber" ? "HubTimber" : f == "HubExterior" ? "HubOutside" : f == "HubInterior" ? "HubProps" : f == "HubEffects" ? (m.name.StartsWith("Glow_Bulbs") ? "Glow_Bulbs" : m.name == "Glow_SignStrips" ? "Glow_Signs" : m.name == "Glow_Windows" ? "Glow_Window" : m.name.StartsWith("Fire") ? "Fire_Flames" : m.name) : f;
                var mat = AlpBuild.Mat(H + "Materials/", tex, "Alpspace/Baked", ("_MainTex", H + tex + ".png")); bool fire = tex == "Fire_Flames"; mat.SetFloat("_Move", tex == "Cloth_Flags" ? 1 : fire ? 2 : tex == "Glow_Bulbs" ? 3 : tex == "Glow_MapRun" || tex == "Glow_Signs" ? 4 : 0); mat.SetFloat("_Bright", fire ? 1.25f : 1);
                if (fire) { mat.EnableKeyword("_ALPHATEST_ON"); mat.SetFloat("_Cut", .35f); mat.SetFloat("_Cull", 2); mat.renderQueue = 2450; } r.sharedMaterial = mat; GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.OccluderStatic);
            }
        }
        AlpBuild.Here(root, "AL_HutHere");
        PrefabUtility.SaveAsPrefabAssetAndConnect(root.gameObject, H + "Hut.prefab", InteractionMode.AutomatedAction); EditorSceneManager.SaveScene(s);
        return "hut built, triangles " + tris + "; " + Ground();
    }
    // What stays in the game's scene: the hut's floor and walls, unseen, so nobody falls while the hut itself is loading or gone; the spawn and the settings
    public static string Ground() {
        var s = AlpStage.Both(); AlpBuild.Model(H + "HubCollision.fbx", true); foreach (var r in s.GetRootGameObjects().Where(g => g.name == "HubGround" || g.name == "Hub").ToArray()) UnityEngine.Object.DestroyImmediate(r);
        var ground = new GameObject("HubGround").transform; ground.position = AlpBuild.Hub; int n = 0; foreach (var m in AssetDatabase.LoadAllAssetsAtPath(H + "HubCollision.fbx").OfType<Mesh>().OrderBy(q => q.name)) { var g = new GameObject(m.name); g.transform.SetParent(ground, false); g.AddComponent<MeshCollider>().sharedMesh = m; n++; }
        void Once<T>(string name, Action<GameObject> fill) where T : Component { foreach (var r in s.GetRootGameObjects().Where(q => q.name == name).ToArray()) UnityEngine.Object.DestroyImmediate(r); var g = new GameObject(name); g.AddComponent<T>(); fill(g); }
        void Put(Component c, string f, Action<SerializedProperty> w) { var so = new SerializedObject(c); var p = so.FindProperty(f); if (p == null) throw new Exception("no " + f); w(p); so.ApplyModifiedPropertiesWithoutUndo(); }
        // Play mode serves the page on 42068 for every project, so with two editors playing the second gets the first one's page. Ours has its own; the builder strips this object.
        Once<BSStarterUpper>("BSStarterUpper", g => { var ora = g.AddComponent(AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("OraManager") ?? a.GetTypes0("OraManager")).First(t => t != null)); Put(ora, "staticPort", p => p.intValue = 42168); });
        Once<BSSpawn>("Spawn", g => { g.transform.position = RideBuild.Cabin + new Vector3(0, .05f, -.35f); Put(g.GetComponent<BSSpawn>(), "radius", p => p.floatValue = .45f); /* everyone arrives in the cable car; the page takes them on to the hut */ });
        Once<BSSettings>("Settings", g => { var c = g.GetComponent<BSSettings>(); Put(c, "clippingPlane", p => p.vector2Value = new Vector2(.05f, 1500)); Put(c, "safetyNetHeight", p => p.floatValue = -340); Put(c, "enableSpiderMan", p => p.boolValue = false); Put(c, "enableBirdFlight", p => p.boolValue = false); });
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, AlpBuild.ScenePath); return "ground placed, " + n + " parts";
    }
}
