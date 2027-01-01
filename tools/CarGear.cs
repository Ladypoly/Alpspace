using System; using System.Collections.Generic; using System.IO; using System.Linq; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Newtonsoft.Json.Linq;
// The racks in the gondola: what everybody in it rides, leaning in the corners. All three cars (Dock, Cabin, Station) show the same, so nothing jumps when one becomes the other.
// The places and how the gear leans: Ride/car_gear.json from tools/gondola_gearless.py. Who stands where: page/src/stow.ts. "CarGear:put", <place> * 100 + <look> + 1; 0 for the look clears the place
public static partial class RideBuild {
    static ScriptGraphAsset SaveCarGear(string path) {
        var g = new G(); foreach (var n in new[] { "Looks", "Own", "At0", "At1", "At2", "F0", "F1", "F2", "R0", "R1", "R2", "GF0", "GF1", "GF2", "GR0", "GR1", "GR2", "PosB", "PosS" }) { g.vars[n] = null; g.refs.Add(n); } g.vars["Late"] = -1f; g.g.variables.Set("Late", -1f); var F1 = typeof(float);
        // a special (from RideGraph.Later on): its lighter shape and see-through light, under the car's lamps, and where the middle of it stands
        void Wear() { X It(string k) => g.Of(g.V("Looks"), g.Text(k + "{0}", g.Int(g.V("Late")))); var m = g.Let(It("n")); var s = g.Let(It("c")); var gm = g.Let(It("j")); var gs = g.Let(It("d")); var at = g.Let(It("p"));
            foreach (var k in new[] { "0", "1", "2" }) { g.Put(g.V("F" + k), typeof(MeshFilter), "sharedMesh", m); g.Put(g.V("R" + k), typeof(Renderer), "sharedMaterial", s); g.Put(g.V("GF" + k), typeof(MeshFilter), "sharedMesh", gm); g.Put(g.V("GR" + k), typeof(Renderer), "sharedMaterial", gs); g.Put(g.V("At" + k), typeof(Transform), "localPosition", at); } }
        g.Hear("Look:new", v => g.If(g.Abs(g.V("Late") - (float)RideGraph.Later - .5f - v * 2f) < 1f, Wear));
        g.Hear("CarGear:put", v => { var i = g.Let(g.F(typeof(Mathf), "Floor", new[] { F1 }, v * .01f + .001f)); g.If(g.Abs(i - g.V("Own")) < .5f, () => {
            var n = g.Let(v - i * 100f - 1f); var late = g.Let((n > RideGraph.Later - .5f) & (n < RideGraph.Later + RideGraph.Specials * 2 - .5f)); var there = g.Let((n > -.5f) & (n < 23.5f)); g.Set("Late", g.Pick(late, n, -1f)); g.If(late, Wear);
            g.If(there, () => {
                var m = g.Let(g.Of(g.V("Looks"), g.Text("m{0}", g.Int(n)))); var s = g.Let(g.Of(g.V("Looks"), g.Text("c{0}", g.Int(n)))); var at = g.Let(g.Pick(((n > 3.5f) & (n < 7.5f)) | (n > 15.5f), g.V("PosS"), g.V("PosB")));
                foreach (var k in new[] { "0", "1", "2" }) { g.Put(g.V("F" + k), typeof(MeshFilter), "sharedMesh", m); g.Put(g.V("R" + k), typeof(Renderer), "sharedMaterial", s); g.Put(g.V("At" + k), typeof(Transform), "localPosition", at); }
            });
            foreach (var k in new[] { "0", "1", "2" }) { g.Put(g.V("R" + k), typeof(Renderer), "enabled", there | late); g.Put(g.V("GR" + k), typeof(Renderer), "enabled", late); }
        }); });
        return RideGraph.KeepAsset(g.g, path);
    }
    // how high the middle of a board or of the skis is above the place's floor, so that its lowest corner just stands on the plank, with the tail over the place itself
    static Vector3 Rest(Mesh m) { var plan = JObject.Parse(File.ReadAllText(R + "car_gear.json")); float lean = (float)plan["lean"], floor = (float)plan["floor"]; var vs = m.vertices; float half = -vs.Min(p => p.z), low = vs.Min(p => p.y * Mathf.Sin(lean) + p.z * Mathf.Cos(lean)); return new Vector3(0, floor - low, -half * Mathf.Sin(lean)); }
    static string CarGear(Transform root) {
        var s = root.gameObject.scene; var shapes = AssetDatabase.LoadAllAssetsAtPath(R + "Gear.fbx").OfType<Mesh>().ToDictionary(m => m.name); var plan = JObject.Parse(File.ReadAllText(R + "car_gear.json")); float lean = (float)plan["lean"];
        var all = root.GetComponentsInChildren<Transform>(true); Transform Car(string n) => all.First(t => t.name == n).Find("Car"); var cars = new[] { Car("Dock"), s.GetRootGameObjects().First(o => o.name == "AL_Cabin").transform, Car("AL_Station") };
        foreach (var old in cars.Select(c => c.Find("Racks")).Append(root.Find("CarGear")).ToArray()) if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var looks = root.Find("Looks").gameObject; { var v = looks.GetComponent<Variables>().declarations; for (int n = 0; n < 24; n++) { var (_, sheet) = Look(n); var m = Mat("GearCar" + (sheet + 1), "Gear", ("_MainTex", R + "Gear" + (sheet == 0 ? "" : (sheet + 1).ToString()) + ".png")); m.SetFloat("_Room", 1); m.SetFloat("_Foil", sheet == 2 ? .55f : 0); EditorUtility.SetDirty(m); v.Set("c" + n, m); } StandIns(looks.transform); }
        var graph = SaveCarGear(R + "Graphs/CarGear.asset"); var hold = G(root, "CarGear", Vector3.zero); var spots = (JArray)plan["spots"]; var near = new List<Renderer>();
        Vector3 board = Rest(shapes["Board_Free"]), skis = Rest(shapes["Skis_Free"]);
        for (int i = 0; i < spots.Count; i++) {
            Vector3 P3(JToken t) => new Vector3((float)t[0], (float)t[1], (float)t[2]); Vector3 at = P3(spots[i]["at"]), to = P3(spots[i]["out"]); var one = G(hold, "Place" + i, Vector3.zero); var v = one.gameObject.AddComponent<Variables>().declarations;
            v.Set("Own", (float)i); v.Set("Looks", looks); v.Set("PosB", board); v.Set("PosS", skis);
            for (int c = 0; c < 3; c++) {
                var racks = cars[c].Find("Racks"); if (!racks) racks = G(cars[c], "Racks", Vector3.zero); var place = G(racks, "Place" + i, at); place.localRotation = Quaternion.LookRotation(to); // z looks into the car
                var t = G(place, "Gear", board); Vector3 up = new Vector3(0, Mathf.Cos(lean), -Mathf.Sin(lean)), deck = new Vector3(0, Mathf.Sin(lean), Mathf.Cos(lean)); t.localRotation = Quaternion.LookRotation(up, deck);
                var f = t.gameObject.AddComponent<MeshFilter>(); f.sharedMesh = shapes["Board_Free"]; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/GearCar1.mat"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.enabled = false;
                v.Set("At" + c, t); v.Set("F" + c, f); v.Set("R" + c, r); var (gf, gr) = Glow(t); v.Set("GF" + c, gf); v.Set("GR" + c, gr); if (c == 0) { near.Add(r); near.Add(gr); }
            }
            one.gameObject.AddComponent<ScriptMachine>().nest.SwitchToMacro(graph);
        }
        var lod = cars[0].GetComponent<LODGroup>(); if (lod) { var l = lod.GetLODs(); var mid = lod.localReferencePoint; float size = lod.size; l[0].renderers = l[0].renderers.Where(r => r).Concat(near).ToArray(); lod.SetLODs(l); lod.localReferencePoint = mid; lod.size = size; } // SetLODs moves the point it measures from
        return $"racks: {spots.Count} places in {cars.Length} cars, board {board:F3}, skis {skis:F3}";
    }
    // fills the places for a picture: looks, -1 leaves one empty
    public static string CarGearShow(int[] looks) {
        var s = EditorSceneManager.GetActiveScene(); var hold = s.GetRootGameObjects().Select(o => o.transform.Find("CarGear")).First(t => t); int k = 0;
        foreach (Transform one in hold) { var v = one.GetComponent<Variables>().declarations; int n = k < looks.Length ? looks[k] : -1; k++; for (int c = 0; c < 3; c++) { var r = v.Get<MeshRenderer>("R" + c); r.enabled = n >= 0; var gr = v.Get<MeshRenderer>("GR" + c); gr.enabled = n >= RideGraph.Later; if (n < 0) continue; var l = v.Get<GameObject>("Looks").GetComponent<Variables>().declarations; v.Get<MeshFilter>("F" + c).sharedMesh = l.Get<Mesh>((n < RideGraph.Later ? "m" : "n") + n); if (n >= RideGraph.Later) { v.Get<MeshFilter>("GF" + c).sharedMesh = l.Get<Mesh>("j" + n); gr.sharedMaterial = l.Get<Material>("d" + n); } r.sharedMaterial = l.Get<Material>("c" + n); v.Get<Transform>("At" + c).localPosition = n >= RideGraph.Later ? (Vector3)l.Get("p" + n) : (Vector3)v.Get(kind(n) ? "PosS" : "PosB"); } }
        bool kind(int n) => n > 15 || n > 3 && n < 8; return "shown";
    }
}
