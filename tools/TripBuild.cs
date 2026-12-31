using System; using System.Collections.Generic; using System.Linq; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UV = Unity.VisualScripting;

// The ride in the cable car, by one graph on AL_Ropeway: the snowstorm that comes down on the car, how fast everything outside goes by, masts and jerks, and the change from one car to the next.
// There are three cars, all the same inside: the hut's (0), the travelling one (1) and the one at the mountains (2). While the storm covers every window (AlpMistSkin.shader) the player is taken
// from one to the next with the SDK's doorway (BSTeleporter, walk through): the graph sets it onto their head, so they keep place, height, heading and speed, and nothing has to cover their eyes.
// From the page (page/src/travel.ts):  Mist:to 1 into the storm, 0 out of it;  Mist:set 1 or 0 at once;  Cabin:pace 0 to 1 how fast;  Swap:go 10 x from + to.  To the page: swap:1 it worked, swap:0 it did not.
public static partial class RideBuild {
    const float TubeFrom = 9f, TubeIn = -7f, TubeOut = -16f, TubeHalf = 2.6f; // metres from the middle of the car: where the wall of snow comes into sight, where the car is well inside, where it has gone by; half a car with its glass
    static ScriptGraphAsset SaveTrip(string path, Dictionary<string, UnityEngine.Object> refs) {
        var g = new G(); foreach (var k in refs.Keys) { g.vars[k] = null; g.refs.Add(k); }
        foreach (var (n, v) in new[] { ("Phase", 0f), ("M", 0f), ("Way", 0f), ("Pace", 0f), ("PaceTo", 0f), ("Sway", 0f), ("Mast", 0f), ("Swap", 0f), ("From", 0f), ("To", 0f), ("Tries", 0f), ("Is", 0f), ("Solid", 0f), ("Gust", 0f) }) { g.vars[n] = v; g.g.variables.Set(n, v); }
        Type F = typeof(float), V3 = typeof(Vector3), V4 = typeof(Vector4), T3 = typeof(Transform), Q = typeof(Quaternion), S = typeof(string), Sh = typeof(Shader), Au3 = typeof(AudioSource), Mf = typeof(Mathf); X K(object o) => new X(o);
        X Now(string n) => g.Get(null, typeof(Time), n); void One(string name, X v) => g.Call(null, Sh, "SetGlobalFloat", new[] { S, F }, K(name), v);
        void Out() { // 1 going in: the storm lies ahead of its edge; 2 inside; 3 coming out: it lies behind the edge
            var ph = g.Let(g.V("Phase")); var m = g.Let(g.V("M")); g.Set("Is", g.Pick(ph < .5f, 0f, g.Pick(ph < 1.5f, g.Clamp((new X(TubeHalf) - m) / (TubeHalf * 2), 0f, 1f), g.Pick(ph < 2.5f, 1f, g.Clamp((m + TubeHalf) / (TubeHalf * 2), 0f, 1f)))));
            g.Set("Solid", g.Pick(ph < .5f, 0f, g.Pick(ph < 1.5f, g.Clamp((new X(TubeFrom) - m) / 2.5f, 0f, 1f), g.Pick(ph < 2.5f, 1f, g.Clamp((m - TubeOut) / 6f, 0f, 1f))))); One("_AlpMist", g.V("Is"));
            g.Call(null, Sh, "SetGlobalVector", new[] { S, V4 }, K("_AlpTube"), g.F(V4, ".ctor", new[] { F, F, F, F }, g.Pick((ph > .5f) & (ph < 1.5f), m, -1000f), g.Pick(ph > 2.5f, m, 1000f), g.V("Way"), g.V("Solid")));
        }
        void Jerk(float how) => g.Set("Sway", how);
        g.Hear("Mist:to", v => { g.If(v > .5f, () => g.If(g.V("Phase") < 1.5f | g.V("Phase") > 2.5f, () => { g.Set("Phase", 1f); g.Set("M", TubeFrom); Jerk(.8f); }), () => g.If(g.V("Phase") > .5f & g.V("Phase") < 2.5f, () => { g.Set("Phase", 3f); g.Set("M", TubeFrom + 5f); })); Out(); });
        g.Hear("Mist:set", v => { g.Set("Phase", g.Pick(v > .5f, 2f, 0f)); Out(); });
        foreach (var n in new[] { "Dock", "Station" }) g.Hear(n + ":open", v => { g.Set("Gust", 1f); g.Call(g.V("Blow"), Au3, "Play", Type.EmptyTypes); }); // the doors fly open and the wind of the place comes in
        g.Hear("Cabin:pace", v => g.Set("PaceTo", g.Clamp(v, 0f, 1f)));
        g.Hear("Swap:go", v => { var from = g.Let(g.F(Mf, "Floor", new[] { F }, v / 10f + .01f)); g.Set("From", from); g.Set("To", v - from * 10f); g.Set("Swap", 1f); g.Set("Tries", 0f); });
        X Car(string which) => g.Pick(g.V(which) < .5f, g.V("Dock"), g.Pick(g.V(which) < 1.5f, g.V("Cabin"), g.V("Station")));
        g.Each<UV.Update>(() => {
            var dt = g.Let(Now("deltaTime"));
            g.If((g.V("Phase") > .5f) | (g.V("Pace") + g.V("PaceTo") > .001f), () => {
                g.Set("Pace", g.Mv(g.V("Pace"), g.V("PaceTo"), dt * .45f)); var go = g.Let(g.V("Pace") * 11f + g.Pick(g.V("Phase") > .5f, 7f, 3f)); var way = g.Let(g.V("Way") + go * dt); g.Set("Way", g.Pick(way > 2200f, way - 2200f, way)); One("_AlpWay", g.V("Way"));
                // the masts of Cabin_Outside pass the middle of the car every 110 metres, at 66: a clack over the rollers and a swing
                var mast = g.Let(g.F(Mf, "Floor", new[] { F }, (g.V("Way") + 44f) / 110f)); g.If(!((g.Abs(mast - g.V("Mast"))) < .5f), () => { g.Set("Mast", mast); g.If(g.V("Phase") < .5f, () => { Jerk(.55f); g.Put(g.V("Clack"), Au3, "pitch", 1f); g.Call(g.V("Clack"), Au3, "Play", Type.EmptyTypes); }); });
                g.If((g.V("Phase") > .5f) & !((g.Abs(g.V("Phase") - 2f)) < .5f), () => {
                    g.Set("M", g.V("M") - dt * (10f + g.Clamp(new X(TubeFrom) - g.V("M"), 0f, 12f) * .55f)); g.If((g.V("Phase") < 1.5f) & (g.V("M") < TubeIn), () => g.Set("Phase", 2f)); g.If((g.V("Phase") > 2.5f) & (g.V("M") < TubeOut), () => g.Set("Phase", 0f)); });
                Out();
                var loud = g.Let(g.V("Is")); g.Put(g.V("Rumble"), Au3, "volume", loud * (g.V("Pace") * .22f + .06f)); g.Put(g.V("Rumble"), Au3, "pitch", g.V("Pace") * .2f + .8f); g.Put(g.V("Wind"), Au3, "volume", (g.V("Pace") * .16f + .22f) * (loud * .7f + 1f)); g.Put(g.V("Wind"), Au3, "pitch", g.V("Pace") * .45f + .75f + loud * .18f);
            });
            g.If(g.V("Gust") > 0f, () => { g.Set("Gust", g.V("Gust") - dt * .55f); var left = g.Let(g.Clamp(g.V("Gust"), 0f, 1f)); g.Put(g.V("Blow"), Au3, "volume", left * left * .5f); g.Put(g.V("Blow"), Au3, "pitch", left * .5f + .7f); g.If(left < .001f, () => g.Call(g.V("Blow"), Au3, "Stop", Type.EmptyTypes)); });
            g.If(g.V("Sway") > .002f, () => { g.Set("Sway", g.V("Sway") * (1f - g.Clamp(dt * 1.1f, 0f, .5f))); g.If(g.V("Sway") < .003f, () => g.Set("Sway", 0f)); One("_AlpSway", g.V("Sway")); });
            // The doorway goes with the head: a metre ahead of it for two frames, which arms it, then onto it. It takes the player in the same frame, after this. A few frames later the head has to be in the other car
            g.If(g.V("Swap") > .5f, () => {
                var step = g.Let(g.V("Swap")); var head = g.Let(new X(g.Add(new GetLocalUserState()).userPosition)); var from = g.Let(Car("From")); var to = g.Let(Car("To"));
                g.If(step < 3.5f, () => {
                    var fwd = g.Let(g.Get(from, T3, "forward")); var at = g.Let(g.VAdd(head, g.VMul(fwd, g.Pick(step < 2.5f, 1f, -.02f)))); g.Put(g.V("Door"), T3, "position", at); g.Put(g.V("Door"), T3, "rotation", g.Get(from, T3, "rotation"));
                    g.Put(g.V("Exit"), T3, "position", g.Fn(to, T3, "TransformPoint", new[] { V3 }, g.Fn(from, T3, "InverseTransformPoint", new[] { V3 }, at))); g.Put(g.V("Exit"), T3, "rotation", g.Get(to, T3, "rotation"));
                    g.If(step < 1.5f, () => g.Call(g.V("DoorO"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, K(true)));
                });
                g.Set("Swap", step + 1f);
                g.If(step > 6.5f, () => { // seven frames
                    var there = g.Let(g.Len(g.VSub(head, g.Get(to, T3, "position"))) < 5f); g.Call(g.V("DoorO"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, K(false));
                    g.If(there, () => { g.Set("Swap", 0f); g.Tell(K("swap:1")); }, () => { g.Set("Tries", g.V("Tries") + 1f); g.If(g.V("Tries") > 5.5f, () => { g.Set("Swap", 0f); g.Tell(K("swap:0")); }, () => g.Set("Swap", 1f)); });
                });
            });
        });
        var x = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !x; if (fresh) x = ScriptableObject.CreateInstance<ScriptGraphAsset>(); x.graph = g.g; if (fresh) AssetDatabase.CreateAsset(x, path); EditorUtility.SetDirty(x); AssetDatabase.SaveAssetIfDirty(x); return x;
    }
    /// root: what holds AL_Station and the hut's Dock. Run it again after RideBuild or CabinPlace: it links to the cars
    static string Trip(Transform root) {
        foreach (var n in new[] { "Mist", "AL_Ropeway" }) { var old = root.Find(n); if (old) UnityEngine.Object.DestroyImmediate(old.gameObject); }
        var cabin = root.gameObject.scene.GetRootGameObjects().FirstOrDefault(o => o.name == "AL_Cabin"); var dock = root.Find("Dock"); var station = root.Find("AL_Station"); if (!cabin || !dock || !station) return "a car is missing: cabin " + (bool)cabin + ", dock " + (bool)dock + ", station " + (bool)station;
        var t = G(root, "AL_Ropeway", Vector3.zero); Id(t); var door = G(t, "AL_RopewayDoor", Vector3.zero, 2); Id(door); var box = door.gameObject.AddComponent<BoxCollider>(); box.isTrigger = true; box.size = new Vector3(6, 6, 6); var exit = G(t, "Landing", Vector3.down * 200);
        var b = door.gameObject.AddComponent<BSTeleporter>(); { var so = new SerializedObject(b); so.FindProperty("destination").objectReferenceValue = exit; so.ApplyModifiedPropertiesWithoutUndo(); } Set(b, ("walkThrough", true), ("showRuntimeVisual", false), ("portalPreviewEnabled", false), ("realtimeWhenNearby", false), ("useDestinationPosition", false), ("stopVelocity", false)); door.gameObject.SetActive(false);
        AudioSource Sound(string n, string clip, bool loop, float volume) { var a = G(t, n, Vector3.zero).gameObject.AddComponent<AudioSource>(); a.clip = Clip(clip); a.loop = loop; a.playOnAwake = loop; a.volume = volume; a.spatialBlend = 0; return a; }
        var refs = new Dictionary<string, UnityEngine.Object> { ["Dock"] = dock, ["Cabin"] = cabin.transform, ["Station"] = station, ["Door"] = door, ["DoorO"] = door.gameObject, ["Exit"] = exit, ["Wind"] = cabin.transform.Find("Wind").GetComponent<AudioSource>(), ["Rumble"] = Sound("Rumble", "GondolaLoop", true, 0), ["Clack"] = Sound("Clack", "GondolaMast", false, .4f), ["Blow"] = Sound("Blow", "WindLoop", true, 0) }; ((AudioSource)refs["Blow"]).playOnAwake = false;
        var m = t.gameObject.AddComponent<ScriptMachine>(); m.nest.SwitchToMacro(SaveTrip(R + "Graphs/Mist.asset", refs)); var v = t.GetComponent<Variables>() ?? t.gameObject.AddComponent<Variables>(); foreach (var k in refs) v.declarations.Set(k.Key, k.Value); EditorUtility.SetDirty(v);
        return $"ropeway placed, nodes {((ScriptGraphAsset)m.nest.macro).graph.units.Count}";
    }
    public static string TripPlace() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) return "open " + ScenePath + " first"; var station = s.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).FirstOrDefault(q => q.name == "AL_Station"); if (!station) return "no AL_Station";
        // the doors' graphs and the step off the platform, as DockBuild.cs has them
        SaveDock(R + "Graphs/Dock.asset"); SaveDock(R + "Graphs/Station.asset", "Station"); var step = station.Find("AL_StationOut"); if (!step) return "no AL_StationOut"; step.localPosition = new Vector3(0, 1.2f, OutAt); step.GetComponent<BoxCollider>().size = new Vector3(4.4f, 2.6f, OutDeep); EditorUtility.SetDirty(step.gameObject);
        var log = Trip(station.parent); AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return log;
    }
}
