using System; using System.IO; using System.Linq; using System.Reflection; using System.Threading.Tasks; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

// A special board (tools/SpecialBuild.cs) needs no workshop and no light: AlpBundle.Make ["galaxy"].
// Makes the files the page loads: AlpBundle.Make ["slope"] or ["hut"], with the workshop open, as that is where the light is. Same steps as the Builder's
// Snippet bundles tab. The file goes to SnippetBundles/ (to upload to the host; tools/bundle_server.py serves it to Play mode); bundles.json tells the page its name.
// Takes minutes: Unity goes to Android and back. Watch output/bundle_state.txt.
public static class AlpBundle {
    const string Names = "Assets/Alpspace/bundles.json", State = "output/bundle_state.txt", Out = "SnippetBundles/";
    static void Say(string s) => File.AppendAllText(State, DateTime.Now.ToString("HH:mm:ss ") + s + "\n");
    public static string Make(string which) {
        if (Directory.Exists("Assets/Alpspace/Special/" + which)) { var at = $"Assets/Alpspace/Special/{which}/Special{char.ToUpper(which[0])}{which.Substring(1)}.prefab"; var one = AssetDatabase.LoadAssetAtPath<GameObject>(at); if (!one) return "no " + at; File.WriteAllText(State, ""); Say("building " + which); Run(which, one, at); return "building, see " + State; }
        var path = which == "hut" ? "Assets/Alpspace/Hub/Hut.prefab" : AlpSlope.Every.First(s => s.Key == which).Prefab; if (which != "hut" && AlpSlope.Now.Key != which) return "AlpSlope.Use that mountain first"; var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path); if (!prefab) return "no " + path;
        if (EditorSceneManager.GetActiveScene().path != AlpStage.ShopPath) return "open the workshop first"; if (which == "hut") HutBuild.Light(); else if (which != "thaw") Relight(); /* a reopened workshop has lost its light */ File.WriteAllText(State, ""); Say("building " + which); Run(which, prefab, path); return "building, see " + State;
    }
    // some mountains have far things of their own that take the near ones' light: their own Finish does both. It is joined in by tools/village.sh, city.sh, rails.sh, wave.sh, so it is looked for by name
    static void Relight() { var own = AlpSlope.Now.Key == "slope" ? "VillageBuild" : AlpSlope.Now.Key == "city" ? "CityBuild" : AlpSlope.Now.Key == "rails" ? "RailsBuild" : AlpSlope.Now.Key == "wave" ? "WaveBuild" : AlpSlope.Now.Key == "fair" ? "FairBuild" : AlpSlope.Now.Key == "dragon" ? "DragonBuild" : AlpSlope.Now.Key == "moon" ? "MoonBuild" : null; if (own == null) { AlpLight.Finish(); return; } var t = typeof(AlpBundle).Assembly.GetType(own) ?? throw new Exception("make this bundle with the file tools/" + AlpSlope.Now.Key + ".sh joins"); t.GetMethod("Finish").Invoke(null, null); }
    static async void Run(string which, GameObject prefab, string path) {
        EditorApplication.LockReloadAssemblies(); // the platform change wants a script reload; this has to outlive it
        try {
            AssetDatabase.SaveAssetIfDirty(prefab); var type = AppDomain.CurrentDomain.GetAssemblies().SelectMany(a => { try { return a.GetTypes(); } catch { return new Type[0]; } }).First(t => t.Name == "ObjectBundleBuilder");
            var build = type.GetMethods(BindingFlags.Static | BindingFlags.NonPublic).First(m => m.Name == "Build" && m.GetParameters().Length == 2 && m.GetParameters()[0].ParameterType == typeof(GameObject));
            var task = (Task)build.Invoke(null, new object[] { prefab, prefab.name }); await task; var r = task.GetType().GetProperty("Result").GetValue(task); object Of(string n) => r.GetType().GetField(n, BindingFlags.Instance | BindingFlags.NonPublic).GetValue(r);
            using ((IDisposable)r) {
                if (Of("Error") != null) { Say("FAILED " + Of("Error")); return; }
                // a new name for every build: players and the host's cache can never mix up two versions
                Directory.CreateDirectory(Out); var file = prefab.name + "-" + DateTime.UtcNow.ToString("yyMMddHHmm") + ".bee"; File.Copy((string)Of("FilePath"), Out + file, true);
                var j = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(Names)); j[which] = file; File.WriteAllText(Names, j.ToString(Newtonsoft.Json.Formatting.None) + "\n"); Say("DONE " + file + " " + new FileInfo(Out + file).Length / 1048576f + " MB. " + Of("Note"));
            }
        } catch (Exception e) { Say("FAILED " + e); } finally { EditorApplication.UnlockReloadAssemblies(); }
    }
}
