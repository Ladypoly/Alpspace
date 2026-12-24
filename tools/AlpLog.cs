using System; using System.Linq; using System.Reflection; using System.Text;
// Reads the console without the console tool: grouped lines, newest last.
public static class AlpLog {
    public static string Read(string filter, int last) {
        var asm = typeof(UnityEditor.Editor).Assembly; var L = asm.GetType("UnityEditor.LogEntries"); var E = asm.GetType("UnityEditor.LogEntry"); const BindingFlags F = BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        int n = (int)L.GetMethod("StartGettingEntries", F).Invoke(null, null); var e = Activator.CreateInstance(E); var get = L.GetMethod("GetEntryInternal", F); var o = new System.Collections.Generic.List<string>();
        try { for (int i = 0; i < n; i++) { get.Invoke(null, new[] { i, e }); var m = (string)E.GetField("message", F).GetValue(e); int mode = (int)E.GetField("mode", F).GetValue(e); if (filter != "" && m.IndexOf(filter, StringComparison.OrdinalIgnoreCase) < 0) continue; m = m.Split('\n')[0]; o.Add(((mode & (1 | 2 | 16 | 64 | 256 | 2048 | 131072)) != 0 ? "E " : (mode & (128 | 512 | 4096)) != 0 ? "W " : "  ") + (m.Length > 260 ? m.Substring(0, 260) : m)); } } finally { L.GetMethod("EndGettingEntries", F).Invoke(null, null); }
        return n + " entries\n" + string.Join("\n", o.GroupBy(x => x).Select(g => g.Count() + "x " + g.Key).Reverse().Take(last).Reverse());
    }
}
