using System; using System.IO; using System.Linq; using System.Collections.Generic; using UnityEngine; using UnityEditor; using Unity.VisualScripting; using BS;
// The start in Play mode: clicks the race and the gondola, then writes down ten times a second where the board is, when it lets go by the room's clock, and where the song is. Writes output/start/play.txt
// In Play, standing at the hut: u.sh tools/StartPlay.cs StartPlay.Go '["0"]' (0 race, 1 tricks). The end of the file says what came out.
public static class StartPlay {
    static readonly string Log = "output/start/play.txt"; static double t0, last; static int mode; static bool clicked, aboard; static float at = -1, goal, held = -1, moved = -1, turned; static Vector3 from, was; static readonly List<float> miss = new List<float>();
    static GameObject Find(string n) => Resources.FindObjectsOfTypeAll<Transform>().Where(t => t.gameObject.scene.IsValid() && t.name == n).Select(t => t.gameObject).FirstOrDefault();
    static object Of(GameObject g, string n) { foreach (var m in g.GetComponents<ScriptMachine>()) { var d = Variables.Graph(m.GetReference() as GraphReference); if (d.IsDefined(n)) return d.Get(n); } var v = g.GetComponent<Variables>(); return v && v.declarations.IsDefined(n) ? v.declarations.Get(n) : null; }
    static float F(GameObject g, string n) => g && Of(g, n) is float f ? f : 0;
    static float Room() => SyncedClock.Phase01(10500) * 10500f;
    static void Say(string s) => File.AppendAllText(Log, $"{EditorApplication.timeSinceStartup - t0:0.00} {s}\n");
    static void Click(string n) { var o = Find(n); if (o) { BSScene.Instance().Click(o, o.transform.position, Vector3.back); Say("click " + n); } else Say("no " + n); }
    public static string Go(string m) { Directory.CreateDirectory("output/start"); File.WriteAllText(Log, ""); mode = int.Parse(m); t0 = last = EditorApplication.timeSinceStartup; clicked = aboard = false; at = held = moved = -1; turned = 0; miss.Clear(); EditorApplication.update -= Tick; EditorApplication.update += Tick; return "running, see " + Log; }
    static void End(string s) { Say("END " + s); EditorApplication.update -= Tick; }
    static void Tick() {
        if (!Application.isPlaying) { EditorApplication.update -= Tick; return; } var t = EditorApplication.timeSinceStartup - t0; if (t > 200) { End("nothing after 200 s"); return; }
        if (!clicked) { clicked = true; Click("AL_Mode" + mode); var ice = Shader.GetGlobalVector("_AlpRoomTime"); Say($"ice: {ice}, off by {Mathf.Repeat(ice.x + Time.time - ice.y - Room() + 5250, 10500) - 5250:0.000} s"); return; } if (!aboard && t > 1) { aboard = true; Click("AL_DockGo"); }
        var ride = Resources.FindObjectsOfTypeAll<ScriptMachine>().Select(q => q.gameObject).FirstOrDefault(g => g.scene.IsValid() && g.name.StartsWith("AL_Ride") && F(g, "Riding") > .5f); if (!ride) return;
        var pos = ((Rigidbody)Of(ride, "Body")).position; var lane = F(ride, "Lane"); var hold = F(ride, "Hold"); var song = Find("AL_RideDeck"); if (held < 0) { held = (float)t; from = was = pos; }
        if (lane > .5f && F(ride, "GoAt") > -.5f) { at = F(ride, "GoAt"); goal = F(ride, "AtX"); }
        if (lane > .5f) turned = Mathf.Max(turned, Vector3.Angle(Vector3.forward, Vector3.ProjectOnPlane((Vector3)Of(ride, "F"), Vector3.up)));
        if (at >= 0 && moved < 0 && hold < .5f) { moved = Room(); Say($"GO {(moved - at) * 1000:0} ms after the moment (a picture is {Time.deltaTime * 1000:0} ms); at x {pos.x:0.00} (lane {goal:0.00}), {pos.z + 1250 - 27:0.00} m from the line; rolled there {Vector3.Distance(from, pos):0.0} m, turned at most {turned:0} degrees"); }
        if (t - last > .1) { last = t; Say($"hold {hold:0} lane {lane:0} goat {F(ride, "GoAt"):0.000} room {Room():0.000} pos ({pos.x:0.00}, {pos.z + 1250:0.00}) {((Vector3)Of(ride, "Vel")).magnitude:0.0} m/s song armed {F(song, "Armed"):0} held {F(song, "Held"):0} open {F(song, "Open"):0.0} behind {F(song, "Miss") * 1000:0} ms"); }
        if (moved >= 0) { var on = Mathf.Repeat(Room() - at, 10500); if (on > 3) miss.Add(F(song, "Miss") * 1000); if (on > 15) End(miss.Count == 0 ? "no song" : $"song {miss.Min():0} to {miss.Max():0} ms behind, {miss.Average():0.0} on average, open {F(song, "Open"):0.0}"); }
    }
}
