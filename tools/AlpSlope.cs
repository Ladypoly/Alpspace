using System.Linq; using UnityEditor; using UnityEngine;

// The mountains, and which one the tools work on now: AlpSlope.Use ["ember"]. Each has a folder, a workshop scene and a bundle of its own.
public class Slope { public string Id, Name, Dir, Prefab, Shop, Key; public int N; public Vector3 At; public float Mood; }
public static class AlpSlope {
    public static readonly Slope[] All = {
        new Slope { Id = "village", Name = "Village", Dir = "Assets/Alpspace/Village/", Prefab = "Assets/Alpspace/Village/VillageRun.prefab", Shop = "Assets/Alpspace/Workshop.unity", Key = "slope", N = 25, At = Vector3.zero, Mood = 0 },
        new Slope { Id = "ember", Name = "Ember", Dir = "Assets/Alpspace/Ember/", Prefab = "Assets/Alpspace/Ember/EmberBowl.prefab", Shop = "Assets/Alpspace/WorkshopEmber.unity", Key = "ember", N = 24, At = new Vector3(3000, 0, 0), Mood = 1 },
    };
    // prototypes: rideable in their workshops, not in the game yet
    public static readonly Slope[] Drafts = {
        new Slope { Id = "black_abyss", Name = "Abyss", Dir = "Assets/Alpspace/Abyss/", Prefab = "Assets/Alpspace/Abyss/BlackAbyss.prefab", Shop = "Assets/Alpspace/WorkshopAbyss.unity", Key = "abyss", N = 18, At = new Vector3(-3000, 0, 0), Mood = 0 },
        new Slope { Id = "whiteout_city", Name = "City", Dir = "Assets/Alpspace/City/", Prefab = "Assets/Alpspace/City/WhiteoutCity.prefab", Shop = "Assets/Alpspace/WorkshopCity.unity", Key = "city", N = 19, At = new Vector3(6000, 0, 0), Mood = 0 },
        new Slope { Id = "runaway_express", Name = "Rails", Dir = "Assets/Alpspace/Rails/", Prefab = "Assets/Alpspace/Rails/RunawayExpress.prefab", Shop = "Assets/Alpspace/WorkshopRails.unity", Key = "rails", N = 20, At = new Vector3(-6000, 0, 0), Mood = 0 },
        new Slope { Id = "frozen_wave", Name = "Wave", Dir = "Assets/Alpspace/Wave/", Prefab = "Assets/Alpspace/Wave/FrozenWave.prefab", Shop = "Assets/Alpspace/WorkshopWave.unity", Key = "wave", N = 18, At = new Vector3(9000, 0, 0), Mood = 0 },
    };
    public static Slope Now => All.Concat(Drafts).First(s => s.Id == SessionState.GetString("alp.slope", "village"));
    public static string Use(string id) { SessionState.SetString("alp.slope", All.Concat(Drafts).First(s => s.Id == id).Id); Shader.SetGlobalFloat("_AlpMood", Now.Mood); return "working on " + Now.Name; }
}
