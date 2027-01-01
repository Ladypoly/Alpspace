using System.Linq; using System.Text; using UnityEditor; using UnityEditor.Rendering; using UnityEngine;
/** Compiles every shader of this world the way a Quest build does (Vulkan, Android), one eye and both. The editor itself draws with D3D and never notices a shader only Vulkan refuses. Part of a name, or "" for all */
public static class AlpVulkan {
    public static string Go(string part) {
        var b = new StringBuilder(); int n = 0;
        foreach (var p in AssetDatabase.FindAssets("t:Shader", new[] { "Assets/Alpspace" }).Select(AssetDatabase.GUIDToAssetPath).Where(q => q.EndsWith(".shader") && q.Contains(part))) {
            var s = AssetDatabase.LoadAssetAtPath<Shader>(p); if (!s) { b.AppendLine("none " + p); continue; } var d = ShaderUtil.GetShaderData(s);
            for (int k = 0; k < d.SubshaderCount; k++) for (int i = 0; i < d.GetSubshader(k).PassCount; i++) foreach (var on in new[] { new string[0], new[] { "STEREO_MULTIVIEW_ON" } }) foreach (var t in new[] { ShaderType.Vertex, ShaderType.Fragment }) {
                var r = d.GetSubshader(k).GetPass(i).CompileVariant(t, on, ShaderCompilerPlatform.Vulkan, BuildTarget.Android); n++;
                if (!r.Success) b.AppendLine($"{p} pass {i} {t} {string.Join(" ", on)}: " + string.Join(" | ", r.Messages.Where(m => m.severity == ShaderCompilerMessageSeverity.Error).Select(m => m.message + " l." + m.line).Take(2)));
            }
        }
        return n + " compiled for Vulkan; " + (b.Length == 0 ? "all fine" : b.ToString());
    }
}
