using System.Linq; using UnityEditor; using UnityEngine;

// The mountains, and which one the tools work on now: AlpSlope.Use ["ember"]. Each has a folder, a workshop scene and a bundle of its own.
public class Slope { public string Id, Name, Dir, Prefab, Shop, Key; public int N; public Vector3 At; public float Mood; }
public static class AlpSlope {
    public static readonly Slope[] All = {
        new Slope { Id = "village", Name = "Village", Dir = "Assets/Alpspace/Village/", Prefab = "Assets/Alpspace/Village/VillageRun.prefab", Shop = "Assets/Alpspace/Workshop.unity", Key = "slope", N = 25, At = Vector3.zero, Mood = 0 },
        new Slope { Id = "ember", Name = "Ember", Dir = "Assets/Alpspace/Ember/", Prefab = "Assets/Alpspace/Ember/EmberBowl.prefab", Shop = "Assets/Alpspace/WorkshopEmber.unity", Key = "ember", N = 24, At = new Vector3(3000, 0, 0), Mood = 1 },
    };
    public static Slope Now => All.First(s => s.Id == SessionState.GetString("alp.slope", "village"));
    public static string Use(string id) { SessionState.SetString("alp.slope", All.First(s => s.Id == id).Id); Shader.SetGlobalFloat("_AlpMood", Now.Mood); return "working on " + Now.Name; }
}
