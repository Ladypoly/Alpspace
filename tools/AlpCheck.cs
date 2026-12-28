using System.Linq; using UnityEditor; using UnityEngine; using UnityEditor.SceneManagement;
// The SDK's build checklist, the graph allow list, shader errors and the kit's report, in one go.
public static class AlpCheck {
    public static string Run() {
        var s = EditorSceneManager.GetActiveScene(); var o = new System.Text.StringBuilder();
        var bad = BS.SDKEditor.ValidateVisualScripting.CollectDisallowedElements(s.GetRootGameObjects(), true); o.AppendLine("graph nodes not allowed: " + bad.Count); foreach (var b in bad.Take(30)) o.AppendLine("  " + b);
        var r = BS.SDKEditor.BuildChecks.BuildChecklist.Run(s.path, null, true); o.AppendLine("checklist: " + r.Summary); foreach (var i in r.Issues) { var d = i.ToString().Replace("\n", " "); o.AppendLine($"  {i.Severity} {i.CheckId}: {d.Substring(0, System.Math.Min(420, d.Length))}"); }
        foreach (var g in AssetDatabase.FindAssets("t:Shader", new[] { "Assets/Alpspace" })) { var sh = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(g)); foreach (var m in ShaderUtil.GetShaderMessages(sh)) o.AppendLine($"shader {sh.name}: {m.severity} {m.message} line {m.line}"); }
        var game = s.GetRootGameObjects().FirstOrDefault(g => g.name == "Game"); if (game) for (int i = 0; i < 50; i++) if (game.transform.GetChild(i).name != "AL_Ride" + i) o.AppendLine($"riders would push the wrong one: child {i} of Game is {game.transform.GetChild(i).name}, run RideBuild.BoardsFirst");
        return o.ToString();
    }
}
