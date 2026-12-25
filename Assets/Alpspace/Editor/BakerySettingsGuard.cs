#if BAKERY_INCLUDED
using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// Alpspace's Bakery settings. Bakery's window writes its defaults over them, so they are put back after every script reload,
// on opening the scene and before every bake (tools/AlpLight.cs). Change them here, not in the window.
[InitializeOnLoad]
public static class BakerySettingsGuard {
    const string Shop = "Assets/Alpspace/Workshop";
    // each mountain its own folder, by the name of its workshop: Workshop.unity is the Village, WorkshopEmber.unity is Ember, and so on. Null: no workshop
    public static string Folder(string scene) { if (!scene.StartsWith(Shop) || !scene.EndsWith(".unity")) return null; var n = scene.Substring(Shop.Length, scene.Length - Shop.Length - 6); return "Alpspace/" + (n == "" ? "Village" : n) + "/Light"; }
    // draft for testing, final only when the creator asks for it
    public static bool Final { get => EditorPrefs.GetBool("Alpspace.FinalBake", false); set => EditorPrefs.SetBool("Alpspace.FinalBake", value); }
    static BakerySettingsGuard() { EditorApplication.delayCall += Restore; EditorSceneManager.sceneOpened += (s, _) => Restore(); }
    public static void Restore() {
        if (EditorApplication.isPlayingOrWillChangePlaymode || Folder(EditorSceneManager.GetActiveScene().path) == null) return;
        var g = AssetDatabase.LoadAssetAtPath<ftGlobalStorage>("Assets/Bakery/ftGlobalStorage.asset");
        if (g) { // what this PC's graphics card runs, as Bakery's own detection found it
            g.foundCompatibleSetup = true; g.runsNonRTX = g.runsRTX6 = g.runsOptix5 = g.runsOptix6 = false; g.runsRTX9 = g.runsOptix7 = g.runsOIDN = g.runsOIDN2 = true; EditorUtility.SetDirty(g);
        }
        var p = ftLightmaps.GetProjectSettings();
        if (p) { p.newLightingDataPatch = true; p.mipmapLightmaps = true; p.takeReceiveGIIntoAccount = true; EditorUtility.SetDirty(p); }
        var o = EditorSceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(q => q.name == "!ftraceLightmaps"); var s = o ? o.GetComponent<ftLightmapsStorage>() : null; if (s) Fill(s);
    }
    public static void Fill(ftLightmapsStorage s) {
        s.renderSettingsRTXMode = true; s.renderSettingsDenoise = true; s.renderSettingsDenoiserType = (int)ftGlobalStorage.DenoiserType.OpenImageDenoise2; s.renderSettingsFixSeams = true;
        s.renderSettingsUserRenderMode = 0; s.renderSettingsRenderDirMode = 0; s.renderSettingsLightProbeMode = 1; s.renderSettingsBounces = Final ? 3 : 1; s.renderSettingsGISamples = Final ? 32 : 8;
        s.renderSettingsTexelsPerUnit = 4; s.renderSettingsUnwrapUVs = false; s.renderSettingsForceDisableUnwrapUVs = true; s.renderSettingsUnloadScenes = false; s.renderSettingsSettingsMode = 1;
        s.renderSettingsSuppressPopups = true; s.renderSettingsOverwriteWarning = false; s.renderSettingsCheckOverlaps = false; s.renderSettingsUseScenePath = false; s.renderSettingsOutPath = Folder(EditorSceneManager.GetActiveScene().path) ?? "Alpspace/Unsorted/Light"; /* never a mountain's own */
        s.renderSettingsPrefabWarning = false; s.renderSettingsSamplesWarning = false; s.renderSettingsBeepOnFinish = false; EditorUtility.SetDirty(s);
    }
}
#endif
