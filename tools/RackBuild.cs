using System; using System.Collections.Generic; using System.IO; using System.Linq;
using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
using Newtonsoft.Json.Linq;
// Choosing a board or skis in the hut: twelve designs on the wall that turn from boards to skis (Rack.fbx from tools/rack_build.py, Alpspace/Rack), and the one
// looked at turning large in the show frame. The furniture round it is baked into the hut's bundle (tools/hub_layout.py: gearMounts, gearShow).
public static partial class RideBuild {
    // where a design hangs on the hut's wall: the click boxes and what the hand takes (LayBuild.cs) are at the same place
    static Vector3 WallAt(int design) => new Vector3(7.36f, 1.12f, design < 6 ? -2.235f - .39f * design : -4.715f - .39f * (design - 6));
    static void Rack(Transform h) {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); AlpBuild.Model(R + "Rack.fbx", false); AlpBuild.Tex(R + "RackIce.png", 256, false, true, TextureWrapMode.Repeat, 6);
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Rack.fbx").OfType<Mesh>()) mesh[m.name] = m;
        var left = Vector3.left; var wall = G(h, "Rack", new Vector3(7.42f, 1.12f, -4.45f)); wall.localRotation = Quaternion.LookRotation(left);
        for (int i = 0; i < 3; i++) { var m = Mat("Rack" + (i + 1), "Rack", ("_MainTex", R + "Gear" + (i == 0 ? "" : (i + 1).ToString()) + ".png"), ("_Ice", R + "RackIce.png")); m.SetFloat("_Foil", i == 2 ? .55f : 0); EditorUtility.SetDirty(m); Show(wall, "Wall" + i, "Rack" + i, m, Vector3.zero); }
        More(wall);
        for (int i = 0; i < 12; i++) { var t = G(h, "AL_Gear" + i, WallAt(i), 5); Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(.34f, 1.86f, .375f); }
        // the show frame. Until the hut's plan has it: the place it was drawn for
        var show = hubj["gearShow"]; Vector3 At(string part, Vector3 other) => show == null ? other : P(part == "" ? show["position"] : show[part]["position"]); var fw = show != null ? P(show["forward"]).normalized : new Vector3(-.40f, 0, -.92f).normalized;
        var foot = At("", new Vector3(6.05f, 0, -2.35f)); var side = Vector3.Cross(fw, Vector3.up).normalized; // the viewer's left
        var hero = G(h, "Hero", foot + Vector3.up * .98f); hero.localRotation = Quaternion.LookRotation(-fw);
        for (int n = 0; n < 24; n++) { var (shape, sheet) = Look(n); var m = Mat("Show" + (sheet + 1), "Gear", ("_MainTex", R + "Gear" + (sheet == 0 ? "" : (sheet + 1).ToString()) + ".png")); m.SetFloat("_Turn", .75f); m.SetFloat("_Foil", sheet == 2 ? .55f : 0); EditorUtility.SetDirty(m); var t = Show(hero, shape + "_" + sheet, shape, m, new Vector3(0, shape.StartsWith("Skis") ? .08f : 0, 0)); t.localRotation = Quaternion.Euler(-90, 0, 0); t.gameObject.SetActive(n == 0); }
        var (worn, card) = Frame24(hero);
        var face = Quaternion.LookRotation(-fw); var ink = new Color(1, .96f, .86f); Words(h, "AL_GearCard", At("header", foot + Vector3.up * 2.34f + fw * .06f) + fw * .012f, 1.35f, ink, new Vector2(1.14f, .35f)).localRotation = face;
        foreach (var (n, part, s) in new[] { ("AL_KindBoard", "paddleBoard", 1f), ("AL_KindSkis", "paddleSkis", -1f) }) {
            var t = G(h, n, At(part, foot + side * .60f * s + Vector3.up * 1.02f + fw * .09f), 5); t.localRotation = face; Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3(.40f, .40f, .22f);
            var frame = Show(h, n + "Lit", "RackRing", lit, t.localPosition + fw * .012f); frame.localRotation = Quaternion.LookRotation(fw); Id(frame);
        }
        var run = wall.gameObject.AddComponent<Variables>(); run.declarations.Set("Hero", hero); { var (f, r, gf, gr) = Worn(worn); foreach (var (k, o) in new (string, object)[] { ("Looks", h.parent.Find("Looks").gameObject), ("Turn", worn), ("F", f), ("R", r), ("GF", gf), ("GR", gr) }) run.declarations.Set(k, o); }
        PageSign(h); wall.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(RideGraph.SaveRack(R + "Graphs/Rack.asset"));
    }
    // only the wall and the frame, in the game scene as it is
    public static string RackAgain() {
        var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        mesh = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); hubj = JObject.Parse(File.ReadAllText("Assets/Alpspace/Hub/hub_layout.json")); Lit();
        var h = s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).First(t => t.name == "Hut" && t.parent && t.GetComponentInChildren<BSObjectId>(true));
        foreach (var t in h.Cast<Transform>().Where(t => t.name.StartsWith("AL_Gear") || t.name.StartsWith("AL_Kind") || t.name.StartsWith("AL_RackPage") || t.name == "Rack" || t.name == "Hero" || t.name == "Plate").ToArray()) if (t && (t.name != "Plate" || t.localPosition.x > 8)) UnityEngine.Object.DestroyImmediate(t.gameObject);
        Rack(h); var lod = h.GetComponent<LODGroup>(); if (lod) { var l = lod.GetLODs(); l[0].renderers = h.GetComponentsInChildren<MeshRenderer>(true); lod.SetLODs(l); }
        AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); return "wall built, saved " + EditorSceneManager.SaveScene(s) + (hubj["gearShow"] == null ? " (frame's place guessed)" : "");
    }
}
