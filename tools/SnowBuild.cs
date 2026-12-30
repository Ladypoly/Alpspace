using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Globalization; using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using Newtonsoft.Json.Linq; using UV = Unity.VisualScripting;

// Snowballs: the fight on the hut's terrace, and what is picked up and thrown on the way down. Models: tools/snow_items.py, sounds: tools/snow_sound.py,
// the page's side: items.ts and fight.ts. RideBuild.Snowballs puts it all into the scene (after RideBuild.All, whose boards it hangs shields on; part of
// tools/hutplay.sh), SnowPlan.Go finds the places on the mountains. One graph flies every ball: the page only says who threw at whom, or from where and how fast.
public static partial class RideBuild {
    const string SN = "Assets/Alpspace/Snow/", ItemsFile = R + "items.json", FightFile = "Assets/Alpspace/Hub/snowfight.json"; const int Flying = 12 /* balls in the air at once, whoever threw them */, Loose = 10, Men = 8, Digits = 6, TargetLayer = RideGraph.RideLayer; const float Fist = .14f, Palm = .05f /* half as wide as the one in the hand */, Big = .42f, Ofs = 50000;
    static readonly string[] Items = { "Ball", "Shield", "Rocket", "Double", "Big", "Flurry", "Patch", "Tow", "Kite" }; /* items.ts KINDS */ const int Boxes = 12 /* items.ts OPEN rows of three */, Patches = 6, Rolling = 3, Sails = 3, Ropes = 3; const float KiteFor = 6, RopeFor = 3;
    static readonly Type QuaT = typeof(Quaternion), ParT = typeof(ParticleSystem), RayT = typeof(RaycastHit), PhyT = typeof(Physics);

    static X Child(G g, X holder, X i) => g.Fn(holder, TraT, "GetChild", new[] { IntT }, g.Int(i));
    static X Bit(G g, X mask, int i) => g.F(typeof(Mathf), "Repeat", new[] { FloT, FloT }, g.F(typeof(Mathf), "Floor", new[] { FloT }, mask / (float)(1 << i)), 2f) > .5f;
    static X Whole(G g, X v) => g.F(typeof(Mathf), "Floor", new[] { FloT }, v + .01f);
    static X Six(G g, string head, X a, X b, X c, X d, X e, X f) { var s = StrT; return g.F(s, "Concat", new[] { s, s }, g.Text(head + ":{0}:{1}:{2}", a, b, c), g.Text(":{0}:{1}:{2}", d, e, f)); }
    static (X ok, X hit) Ray(G g, X from, X way, X far, int mask, float round = 0) {
        var by = round > 0 ? g.Call(null, PhyT, "SphereCast", new[] { VecT, FloT, VecT, RayT.MakeByRefType(), FloT, IntT, typeof(QueryTriggerInteraction) }, from, round, way, null, far, new X((object)mask), new X((object)QueryTriggerInteraction.Collide))
            : g.Call(null, PhyT, "Raycast", new[] { VecT, VecT, RayT.MakeByRefType(), FloT, IntT, typeof(QueryTriggerInteraction) }, from, way, null, far, new X((object)mask), new X((object)QueryTriggerInteraction.Ignore));
        return (new X(by.result), new X(by.outputParameters.Values.First()));
    }
    static void Burst(G g, X at, int n, float loud) { g.Put(g.V("PuffT"), TraT, "position", at); g.Call(g.V("Puff"), ParT, "Emit", new[] { IntT }, new X((object)n)); if (loud > 0) { g.Put(g.V("OutT"), TraT, "position", at); Sound(g, g.V("Out"), g.V("SplatC"), loud); } }
    static void Thrown(G g, X at) { g.Put(g.V("OutT"), TraT, "position", at); Sound(g, g.V("Out"), g.V("ThrowC"), .8f); }

    static void SnowGraph(G g, string[] knocks) {
        Vector3 up = Vector3.up; X Rider(X i) => At(g, Child(g, g.V("Game"), i)); X Man(X i) => At(g, Child(g, g.V("Men"), i)); X Y(X v) => g.Get(v, VecT, "y");
        // ---- on the mountain ----
        g.Hear("Snow:mask", v => g.Set("Mask", v));
        g.Hear("Snow:many", v => g.Set("Many", g.Clamp(v, 1f, (float)Slots))); // boards up to this one can have a rider
        g.Hear("Snow:aim", v => { // the nearest rider ahead of where this one looks; a snowman if there is none. Only a board with a rider is switched on; the mask is the snowmen's
            var from = g.Let(Rider(v)); g.Put(g.V("Eye"), TraT, "rotation", new X(g.Add(new GetLocalUserState()).userRotation)); var way = g.Let(g.Norm(g.Flat(g.Get(g.V("Eye"), TraT, "forward"), up))); g.Set("Best", 9999f); g.Set("To", -1f);
            void One(X at, bool man, X n) { var gap = g.Let(g.VSub(at, from)); var far = g.Let(g.Len(gap)); g.If((far > 5f) & (far < (man ? 70f : 85f)) & (g.Dot(gap, way) > far * (man ? .86f : .72f)) & (far + (man ? 200f : 0f) < g.V("Best")), () => { g.Set("Best", far + (man ? 200f : 0f)); g.Set("To", n); }); }
            g.Loop(g.Int(g.V("Many")), i => g.If(g.Get(g.Get(Child(g, g.V("Game"), i), TraT, "gameObject"), typeof(GameObject), "activeInHierarchy"), () => One(Rider(i), false, i * 1f)));
            for (int i = 0; i < Men; i++) { int n = i; g.If(Bit(g, g.V("Mask"), n), () => One(Man((float)n), true, (float)(Slots + n))); }
            g.Tell(g.Text("aim:{0}", g.Int(g.V("To")))); });
        g.Hear("Snow:fly", v => { var by = g.Let(Whole(g, v / 100f)); var to = g.Let(v - by * 100f); Thrown(g, Rider(by));
            g.Set("Turn", g.Pick(g.V("Turn") > Flying - 1.5f, 0f, g.V("Turn") + 1f)); // the one that has been back longest
            var aim = g.Let(g.Pick(to < Slots - .5f, Rider(g.Clamp(to, 0f, Slots - 1f)), Man(g.Clamp(to - (float)Slots, 0f, Men - 1f)))); var far = g.Let(g.Len(g.VSub(aim, Rider(by))));
            for (int i = 0; i < Flying; i++) { string s = "B" + i; int n = i; g.If(g.Abs(g.V("Turn") - (float)n) < .5f, () => {
                g.Set(s + "by", by); g.Set(s + "to", to); g.Set(s + "t", 0f); g.Set(s + "d", g.Clamp(far / 42f, .7f, 1.6f)); g.Set(s + "far", g.Clamp(far, 5f, 90f)); g.Set(s + "on", 1f); g.Set("Busy", 1f); Active(g, g.V(s + "o"), true); }); } });
        g.Hear("Snow:shield", v => { var i = g.Let(Whole(g, v / 10f)); Active(g, g.Of(g.Get(Child(g, g.V("Game"), i), TraT, "gameObject"), "Guard"), v - i * 10f > .5f); });
        g.Hear("Snow:pop", v => { Sound(g, g.V("Near"), g.V("ShieldC"), 1f); Burst(g, g.VAdd(Rider(v), new Vector3(0, .5f, 0)), 14, 0); });
        g.Hear("Snow:pick", v => { Sound(g, g.V("Near"), g.V("PickC"), .9f); g.If(v > .5f, () => Burst(g, At(g, Child(g, g.V("Boxes"), v - 1f)), 26, 0)); }); // the box it was, from 1
        // the big one rolls down the snow after whoever it is meant for. It follows them to the side for six tenths of its way, then it only goes straight on: steer aside, or jump
        g.Hear("Snow:big", v => { var by = g.Let(Whole(g, v / 100f)); var to = g.Let(v - by * 100f); Thrown(g, Rider(by)); g.Set("RTurn", g.Pick(g.V("RTurn") > Rolling - 1.5f, 0f, g.V("RTurn") + 1f));
            var aim = g.Let(g.Pick(to < Slots - .5f, Rider(g.Clamp(to, 0f, Slots - 1f)), Man(g.Clamp(to - (float)Slots, 0f, Men - 1f)))); var from = g.Let(Rider(by)); var way = g.Let(g.Norm(g.Flat(g.VSub(aim, from), up)));
            for (int i = 0; i < Rolling; i++) { string s = "R" + i; int n = i; g.If(g.Abs(g.V("RTurn") - (float)n) < .5f, () => { g.Set(s + "by", by); g.Set(s + "to", to); g.Set(s + "t", 0f); g.Set(s + "d", g.Clamp(g.Len(g.VSub(aim, from)) / 25f, 1.6f, 3f)); g.Set(s + "from", g.VAdd(from, g.VMul(way, 2.5f))); g.Set(s + "side", g.Cross(up, way)); g.Set(s + "aim", aim); g.Set(s + "on", 1f); g.Set("Wide", 1f); g.Put(g.V(s), TraT, "localScale", Vector3.one * .5f); g.Put(g.V(s), TraT, "position", from); Active(g, g.V(s + "o"), true); }); } });
        // a patch of ice lies down on the snow under the place the page gave it, a moment later, when it is sure to be there
        g.Hear("Snow:lay", v => { g.Set("LayN", v); g.Set("LayT", .12f); });
        g.Hear("Snow:kite", v => { g.Set("KTurn", g.Pick(g.V("KTurn") > Sails - 1.5f, 0f, g.V("KTurn") + 1f)); for (int i = 0; i < Sails; i++) { string s = "S" + i; int n = i; g.If(g.Abs(g.V("KTurn") - (float)n) < .5f, () => { g.Set(s + "by", v); g.Set(s + "t", KiteFor); g.Set("Wide", 1f); }); } });
        g.Hear("Snow:rope", v => { var by = g.Let(Whole(g, v / 100f)); g.Set("CTurn", g.Pick(g.V("CTurn") > Ropes - 1.5f, 0f, g.V("CTurn") + 1f)); for (int i = 0; i < Ropes; i++) { string s = "C" + i; int n = i; g.If(g.Abs(g.V("CTurn") - (float)n) < .5f, () => { g.Set(s + "by", by); g.Set(s + "to", g.Clamp(v - by * 100f, 0f, Slots - 1f)); g.Set(s + "t", RopeFor); g.Set("Wide", 1f); }); } });
        g.Hear("Snow:flurry", v => { g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { StrT, FloT }, new X((object)"_SnowFaceAt"), Now(g)); g.Set("FaceT", 2.3f); Active(g, g.V("Face"), true); });
        g.Hear("Snow:burst", v => Burst(g, g.VAdd(Man(v), up), 46, 1));
        g.Hear("Snow:face", v => { g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { StrT, FloT }, new X((object)"_SnowFaceAt"), Now(g)); g.Set("FaceT", 2.3f); Active(g, g.V("Face"), true); Sound(g, g.V("Near"), g.V("SplatC"), 1f); });
        // ---- on the terrace ----
        X C(X v, string axis) => g.Get(v, VecT, axis); X Mm(X v) => g.Int(v * 1000f);
        g.Hear("Fight:ball", v => Sound(g, g.V("Near"), g.V("SplatC"), .25f)); // one is in the hand (BallGraph)
        HearText(g, "Fight:foe", t => { var s = g.Add(new GetUserState()); g.Wire(s.idOrName, Part(g, t, new X((object)1), g.Int(g.Get(t, StrT, "Length") - 1f))); var p = g.Let(g.VSub(new X(s.userPosition), new X((object)Hub))); g.Tell(g.F(StrT, "Concat", new[] { StrT, StrT }, g.Text("foe:{0}", Part(g, t, new X((object)0), new X((object)1))), g.Text(":{0}:{1}:{2}", Mm(C(p, "x")), Mm(C(p, "y")), Mm(C(p, "z"))))); }); // where the others' heads are, for the page's help with aiming
        HearText(g, "Fight:fly", t => { X N(int k) => (Num(g, Part(g, t, new X((object)(1 + k * Digits)), new X((object)Digits))) - Ofs) / 1000f; var i = g.Let(Num(g, Part(g, t, new X((object)0), new X((object)1)))); var at = g.Let(g.VAdd(Vec(g, N(0), N(1), N(2)), Hub)); var v = g.Let(Vec(g, N(3), N(4), N(5))); g.If(g.Len(v) > 4f, () => Thrown(g, at));
            for (int k = 0; k < Loose; k++) { string s = "F" + k; int n = k; g.If(g.Abs(i - (float)n) < .5f, () => { g.Set(s + "p", at); g.Set(s + "v", v); g.Set(s + "t", 0f); g.Set(s + "on", 1f); g.Set("Busy", 1f); g.Put(g.V(s), TraT, "position", at); Active(g, g.V(s + "o"), true); }); } });
        g.Hear("Fight:knock", v => { for (int k = 0; k < knocks.Length; k++) { int n = k; g.If(g.Abs(v - (float)n) < .5f, () => { Again(g, g.V("K" + n)); g.Put(g.V("OutT"), TraT, "position", At(g, g.V("KT" + n))); Sound(g, g.V("Out"), g.V(knocks[n]), 1f); }); } });

        g.Each<UV.Update>(() => {
            g.If(g.V("FaceT") > 0f, () => { g.Set("FaceT", g.V("FaceT") - Delta(g)); g.If(g.V("FaceT") < 0f, () => Active(g, g.V("Face"), false)); });
            g.If(g.V("LayT") > 0f, () => { g.Set("LayT", g.V("LayT") - Delta(g)); g.If(g.V("LayT") < .0001f, () => { var t = g.Let(Child(g, g.V("Ices"), g.V("LayN"))); var (ok, hit) = Ray(g, g.VAdd(At(g, t), up * 2f), Vector3.down, 14f, RideGraph.Ground); g.If(ok, () => { g.Put(t, TraT, "position", g.Get(hit, RayT, "point")); g.Put(t, TraT, "rotation", g.F(QuaT, "FromToRotation", new[] { VecT, VecT }, up, g.Get(hit, RayT, "normal"))); }); }); });
            g.If(g.V("Wide") > .5f, () => { // the big things, few and rare: nothing of this runs while none is about
                var dt = g.Let(g.Clamp(Delta(g), 0f, .05f)); g.Set("Wide", 0f);
                for (int i = 0; i < Rolling; i++) { string s = "R" + i; g.If(g.V(s + "on") > .5f, () => {
                    g.Set("Wide", 1f); g.Set(s + "t", g.V(s + "t") + dt / g.V(s + "d")); var t = g.Let(g.Clamp(g.V(s + "t"), 0f, 1f)); var man = g.Let(g.V(s + "to") > Slots - .5f);
                    var body = g.Let(g.Pick(man, Man(g.Clamp(g.V(s + "to") - (float)Slots, 0f, Men - 1f)), Rider(g.Clamp(g.V(s + "to"), 0f, Slots - 1f)))); g.If(t < .6f, () => g.Set(s + "aim", body)); var off = g.Let(g.Dot(g.VSub(body, g.V(s + "aim")), g.V(s + "side")));
                    var over = g.Let(g.F(VecT, "Lerp", new[] { VecT, VecT, FloT }, g.V(s + "from"), g.VSub(body, g.VMul(g.V(s + "side"), off)), t)); var size = g.Let(.6f + t * 1.5f); g.Set("Spot", over);
                    var (ok, hit) = Ray(g, g.VAdd(over, up * 7f), Vector3.down, 30f, RideGraph.Ground); g.If(ok, () => g.Set("Spot", g.VAdd(g.Get(hit, RayT, "point"), g.VMul(up, size * .46f)))); g.Put(g.V(s), TraT, "position", g.V("Spot")); g.Put(g.V(s), TraT, "localScale", g.VMul(Vector3.one, size));
                    g.Call(g.V(s), TraT, "Rotate", new[] { VecT, FloT, typeof(Space) }, g.V(s + "side"), dt * 620f, new X((object)Space.World)); g.Put(g.V("PuffT"), TraT, "position", g.VSub(g.V("Spot"), g.VMul(up, size * .4f))); g.Call(g.V("Puff"), ParT, "Emit", new[] { IntT }, new X((object)1));
                    g.If(t > .999f, () => { g.Set("High", 0f); var (snow, under) = Ray(g, body, Vector3.down, 14f, RideGraph.Ground); g.If(snow, () => g.Set("High", Y(body) - Y(g.Get(under, RayT, "point")) - RideGraph.Hip)); g.Set(s + "on", 0f); Active(g, g.V(s + "o"), false); Burst(g, g.V("Spot"), 60, 1);
                        g.Tell(g.F(StrT, "Concat", new[] { StrT, StrT }, g.Text("roll:{0}:{1}", g.Int(g.V(s + "by")), g.Int(g.V(s + "to"))), g.Text(":{0}:{1}", g.Int(g.V("High") * 100f), g.Int(g.Abs(off) * 100f)))); });
                }); }
                for (int i = 0; i < Sails; i++) { string s = "S" + i; g.If(g.V(s + "t") > 0f, () => { g.Set("Wide", 1f); g.Set(s + "t", g.V(s + "t") - dt); var board = g.Let(Child(g, g.V("Game"), g.V(s + "by"))); var there = g.Let((g.V(s + "t") > 0f) & g.Get(g.Get(board, TraT, "gameObject"), typeof(GameObject), "activeInHierarchy"));
                    var at = g.Let(At(g, board)); var move = g.Let(g.Flat(g.VSub(at, g.V(s + "was")), up)); g.Set(s + "was", at); g.If(g.Len(move) > .02f, () => g.Set(s + "way", g.Norm(g.VAdd(g.VMul(g.V(s + "way"), 12f), g.Norm(move))))); // it flies where the rider goes, and turns slowly
                    g.Put(g.V(s), TraT, "position", g.VAdd(at, g.VAdd(g.VMul(g.V(s + "way"), 2.6f), up * 5.1f))); g.Put(g.V(s), TraT, "rotation", g.F(QuaT, "LookRotation", new[] { VecT, VecT }, g.V(s + "way"), up)); Active(g, g.V(s + "o"), there); }); }
                for (int i = 0; i < Ropes; i++) { string s = "C" + i; g.If(g.V(s + "t") > 0f, () => { g.Set("Wide", 1f); g.Set(s + "t", g.V(s + "t") - dt); var a = g.Let(g.VAdd(Rider(g.V(s + "by")), new Vector3(0, .15f, 0))); var gap = g.Let(g.VSub(g.VAdd(Rider(g.V(s + "to")), new Vector3(0, .15f, 0)), a)); var far = g.Let(g.Len(gap));
                    g.If(far > .5f, () => { g.Put(g.V(s), TraT, "position", a); g.Put(g.V(s), TraT, "rotation", g.F(QuaT, "LookRotation", new[] { VecT, VecT }, gap, up)); g.Put(g.V(s), TraT, "localScale", g.F(VecT, ".ctor", new[] { FloT, FloT, FloT }, 1f, 1f, far)); }); Active(g, g.V(s + "o"), (g.V(s + "t") > 0f) & (far > 3f) & (far < 160f)); }); }
            });
            g.If(g.V("Busy") > .5f, () => {
                var dt = g.Let(g.Clamp(Delta(g), 0f, .05f)); g.Set("Busy", 0f);
                for (int i = 0; i < Flying; i++) { string s = "B" + i; g.If(g.V(s + "on") > .5f, () => {
                    g.Set("Busy", 1f); g.Set(s + "t", g.V(s + "t") + dt / g.V(s + "d")); var t = g.Let(g.Clamp(g.V(s + "t"), 0f, 1f)); g.Set("High", 0f);
                    g.If(g.V(s + "to") < Slots - .5f, () => { var aim = g.Let(Rider(g.V(s + "to"))); g.Set("Aim", aim); var (ok, hit) = Ray(g, aim, Vector3.down, 14f, RideGraph.Ground); g.If(ok, () => { var snow = g.Let(g.Get(hit, RayT, "point")); g.Set("High", Y(aim) - Y(snow) - RideGraph.Hip); g.Set("Aim", g.Pick(g.V("High") > .9f, snow, aim)); }); }, // whoever jumps is flown under
                        () => g.Set("Aim", g.VAdd(Man(g.V(s + "to") - (float)Slots), new Vector3(0, 1.2f, 0))));
                    var at = g.Let(g.VAdd(g.F(VecT, "Lerp", new[] { VecT, VecT, FloT }, g.VAdd(Rider(g.V(s + "by")), new Vector3(0, .7f, 0)), g.V("Aim"), t), g.VMul(up, t * ((X)1f - t) * g.V(s + "far") * .22f)));
                    g.Put(g.V(s), TraT, "position", at); g.Call(g.V(s), TraT, "Rotate", new[] { FloT, FloT, FloT }, dt * 500f, dt * 210f, 0f);
                    g.If(t > .999f, () => { g.Set(s + "on", 0f); Active(g, g.V(s + "o"), false); Burst(g, at, 30, 1); g.Tell(g.Text("land:{0}:{1}:{2}", g.Int(g.V(s + "by")), g.Int(g.V(s + "to")), g.Int(g.V("High") * 100f))); }, () => { g.Put(g.V("PuffT"), TraT, "position", at); g.Call(g.V("Puff"), ParT, "Emit", new[] { IntT }, new X((object)1)); });
                }); }
                for (int i = 0; i < Loose; i++) { string s = "F" + i; int n = i; g.If(g.V(s + "on") > .5f, () => {
                    g.Set("Busy", 1f); g.Set(s + "t", g.V(s + "t") + dt); var p = g.Let(g.V(s + "p")); var v = g.Let(g.V(s + "v")); var len = g.Let(g.Len(v) * dt); var way = g.Let(g.Norm(v)); g.Set("Got", 0f); g.Set("Spot", g.VAdd(p, g.VMul(v, dt)));
                    var head = g.Let(Head(g)); var past = g.Let(g.VAdd(p, g.VMul(way, g.Clamp(g.Dot(g.VSub(head, p), way), 0f, len)))); var off = g.Let(g.VSub(past, head)); // the nearest it comes in this step, to a body from the crown down to the hips
                    g.If((g.V(s + "t") > .2f) & (g.Len(g.Flat(off, up)) < .36f) & (Y(off) > -.95f) & (Y(off) < .22f), () => { g.Set("Got", 3f); g.Set("Spot", past); }, () => {
                        var (hit, what) = Ray(g, p, way, len + .02f, 1 << TargetLayer, .10f); g.If(hit, () => { g.Set("Got", 2f); g.Set("Spot", g.Get(what, RayT, "point")); }, () => { var (wall, where) = Ray(g, p, way, len + .03f, RideGraph.Ground); g.If(wall, () => { g.Set("Got", 1f); g.Set("Spot", g.Get(where, RayT, "point")); }); }); });
                    g.Set(s + "p", g.V("Spot")); g.Put(g.V(s), TraT, "position", g.V("Spot")); g.Set(s + "v", g.VAdd(v, g.VMul(new Vector3(0, -9.81f, 0), dt)));
                    g.If((g.V("Got") > .5f) | (g.V(s + "t") > 5f), () => { g.Set(s + "on", 0f); Active(g, g.V(s + "o"), false); Burst(g, g.V("Spot"), 20, .8f);
                        g.If(g.V("Got") > 2.5f, () => g.Tell(g.Text("me:{0}", (float)n)), () => { var at = g.Let(g.VSub(g.V("Spot"), new X((object)Hub))); g.Tell(g.F(StrT, "Concat", new[] { StrT, StrT }, new X((object)("hit:" + n)), g.Text(":{0}:{1}:{2}", Mm(C(at, "x")), Mm(C(at, "y")), Mm(C(at, "z"))))); }); });
                }); }
            });
        });
    }
    // The ball in the hand: a copy from the heap, thrown by the app as anything is thrown, with the arm's own swing (or along the look when E is held down). Letting go tells the
    // page from where and how fast, and the ball in the hand makes way for the one that every machine lets fly.
    static void BallGraph(G g) {
        X C(X v, string axis) => g.Get(v, VecT, axis); X Mm(X v) => g.Int(v * 1000f); Vector3 up = Vector3.up;
        Taken(g, side => { g.Set("Side", side); g.Put(g.V("Col"), typeof(SphereCollider), "center", Vector3.zero); g.Put(g.V("Col"), typeof(SphereCollider), "radius", Palm); TellAt(g, g.V("Page"), g.Text("scoop:{0}", g.Int(side))); });
        g.Hear("Fight:ball", v => g.If(g.V("Held") > .5f, () => g.Set("Desk", v)));
        g.Hear("Fight:let", v => g.If(g.V("Held") > .5f, () => { g.Set("Quiet", g.Pick(v > 1.5f, 1f, 0f)); LetGo(g, g.V("Self")); })); // 1: a click throws it, 2: it is put away
        Left(g, () => {
            g.If(g.V("Quiet") < .5f, () => {
                var at = g.Let(At(g, g.V("Me"))); g.Set("Push", g.Get(g.V("Body"), typeof(Rigidbody), "linearVelocity"));
                g.If((g.V("Desk") > .5f) & (g.Len(g.V("Push")) < 3f), () => { // let go without a swing, by who has no arm to swing: it comes down on what the eye rests on, up to 40 metres away
                    var state = g.Add(new GetLocalUserState()); var eye = g.Let(new X(state.userPosition)); g.Put(g.V("Me"), TraT, "rotation", new X(state.userRotation)); var look = g.Let(g.Get(g.V("Me"), TraT, "forward")); g.Set("Mark", g.VAdd(eye, g.VMul(look, 26f)));
                    var (seen, spot) = Ray(g, eye, look, 40f, RideGraph.Ground | 1 << TargetLayer, .06f); g.If(seen, () => g.Set("Mark", g.Get(spot, RayT, "point")));
                    var gap = g.Let(g.VSub(g.V("Mark"), at)); var time = g.Let(g.Clamp(g.Len(gap) / 23f, .18f, 1.7f)); g.Set("Push", g.VAdd(g.VMul(gap, (X)1f / time), g.VMul(up, time * (9.81f * .5f))));
                });
                var from = g.Let(g.VSub(at, new X((object)Hub))); var push = g.Let(g.V("Push")); TellAt(g, g.V("Page"), Join(g, Six(g, "go", Mm(C(from, "x")), Mm(C(from, "y")), Mm(C(from, "z")), Mm(C(push, "x")), Mm(C(push, "y")), Mm(C(push, "z"))), g.Text(":{0}", g.Int(g.V("Side")))));
            });
            g.Call(null, ObjT, "Destroy", new[] { typeof(UnityEngine.Object) }, g.V("Self"));
        });
    }
    // a mesh of the FBX, turned into the scene's axes, so that the shader can spin it
    static Mesh Solid(string from, string n, float scale = 1, Bounds? box = null) {
        var (m, k) = shapes[from]; var path = SN + n + ".asset"; var o = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !o; if (made) o = new Mesh(); o.Clear(); o.name = n; k = Matrix4x4.Scale(Vector3.one * scale) * k; var turn = k.inverse.transpose;
        o.vertices = m.vertices.Select(v => k.MultiplyPoint3x4(v)).ToArray(); o.normals = m.normals.Select(v => turn.MultiplyVector(v).normalized).ToArray(); o.colors = m.colors; var tri = m.triangles; if (k.determinant < 0) for (int i = 0; i < tri.Length; i += 3) (tri[i], tri[i + 1]) = (tri[i + 1], tri[i]); o.triangles = tri; if (box is Bounds b) o.bounds = b; else o.RecalculateBounds();
        MeshUtility.SetMeshCompression(o, ModelImporterMeshCompression.Medium); if (made) AssetDatabase.CreateAsset(o, path); EditorUtility.SetDirty(o); return o;
    }
    static AnimationCurve Keys(params float[] k) { var c = new AnimationCurve(); for (int i = 0; i < k.Length; i += 2) c.AddKey(new Keyframe(k[i], k[i + 1])); return c; }
    static void Shapes(string file) { AlpBuild.Model(file, false); var src = AssetDatabase.LoadAssetAtPath<GameObject>(file); foreach (var f in src.GetComponentsInChildren<MeshFilter>()) shapes[f.sharedMesh.name] = (f.sharedMesh, src.transform.worldToLocalMatrix * f.transform.localToWorldMatrix); }

    public static string Snowballs() {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var s = EditorSceneManager.GetActiveScene(); if (s.path != ScenePath) { AlpStage.Only(); s = EditorSceneManager.GetActiveScene(); }
        foreach (var n in new[] { "SnowThrow", "SnowSplat", "SnowPick", "SnowShield", "SnowCan" }) { var a = (AudioImporter)AssetImporter.GetAtPath(Au + n + ".wav"); var q = a.defaultSampleSettings; a.forceToMono = true; q.loadType = AudioClipLoadType.DecompressOnLoad; q.compressionFormat = AudioCompressionFormat.ADPCM; q.preloadAudioData = true; a.defaultSampleSettings = q; a.SaveAndReimport(); }
        foreach (var o in s.GetRootGameObjects().Where(o => o.name == "Snow").ToArray()) UnityEngine.Object.DestroyImmediate(o); var game = s.GetRootGameObjects().First(o => o.name == "Game").transform; var root = new GameObject("Snow").transform; root.position = Hub;
        shapes = new Dictionary<string, (Mesh, Matrix4x4)>(); Shapes(SN + "Snow.fbx"); Material M(string n, string shader, params (string, float)[] v) { var m = AlpBuild.Mat(SN, n, "Alpspace/" + shader); foreach (var (k, x) in v) m.SetFloat(k, x); m.enableInstancing = true; EditorUtility.SetDirty(m); return m; }
        var item = M("Item", "Item", ("_Spin", .22f), ("_Hover", .10f), ("_Probe", 1)); var plain = M("SnowPlain", "Item", ("_Probe", 1)); var man = M("SnowMan", "Item", ("_Lean", .05f), ("_Probe", 1)); var hudM = M("SnowHud", "Item", ("_Spin", 0f), ("_Lift", .8f)); /* stands still: turned to the side a sign cannot be read */ var bubble = M("Bubble", "Bubble"); var splat = M("Splat", "Splat");
        var ball = Solid("SnowBall", "Ball"); var links = new List<(string, object)>(); void Var(params (string, object)[] v) => links.AddRange(v);
        // the one that hears and tells
        var own = G(root, "AL_Snow", Vector3.zero); Id(own);
        // what hangs over the run; the page puts each into its place. All of it is on in the scene, or the page would not know it: items.ts puts it away at the start
        var pool = G(root, "Boxes", Vector3.zero); { var m = Solid("ItemBox", "ItemBox"); for (int i = 0; i < Boxes; i++) { var t = G(pool, "AL_Box" + i, new Vector3(0, -200, 0)); Id(t); AlpBuild.Detail(t.gameObject, Vector3.zero, 230, new Renderer[] { Dress(t.gameObject, m, item) }, null); t.localScale = Vector3.one * 1.45f; } }
        var ices = G(root, "Ices", Vector3.zero); { var m = Solid("Patch", "Patch"); for (int i = 0; i < Patches; i++) { var t = G(ices, "AL_Patch" + i, new Vector3(0, -200, 0)); Id(t); AlpBuild.Detail(t.gameObject, Vector3.zero, 160, new Renderer[] { Dress(t.gameObject, m, plain) }, null); } }
        var big = G(root, "Wide", Vector3.zero); for (int i = 0; i < Rolling; i++) { var t = G(big, "Big" + i, Vector3.zero); Dress(t.gameObject, ball, plain); t.gameObject.SetActive(false); string s_ = "R" + i; Var((s_, t), (s_ + "o", t.gameObject), (s_ + "by", 0f), (s_ + "to", 0f), (s_ + "t", 0f), (s_ + "d", 1f), (s_ + "on", 0f), (s_ + "from", Vector3.zero), (s_ + "side", Vector3.right), (s_ + "aim", Vector3.zero)); }
        for (int i = 0; i < Sails; i++) { var t = G(big, "Kite" + i, Vector3.zero); Dress(t.gameObject, Solid("Kite", "Kite"), plain); t.gameObject.SetActive(false); string s_ = "S" + i; Var((s_, t), (s_ + "o", t.gameObject), (s_ + "by", 0f), (s_ + "t", 0f), (s_ + "was", Vector3.zero), (s_ + "way", Vector3.forward)); }
        for (int i = 0; i < Ropes; i++) { var t = G(big, "Rope" + i, Vector3.zero); Dress(t.gameObject, RopeMesh(), plain); t.gameObject.SetActive(false); string s_ = "C" + i; Var((s_, t), (s_ + "o", t.gameObject), (s_ + "by", 0f), (s_ + "to", 0f), (s_ + "t", 0f)); }
        Var(("Boxes", pool), ("Ices", ices), ("Wide", 0f), ("RTurn", 0f), ("KTurn", 0f), ("CTurn", 0f), ("LayN", 0f), ("LayT", 0f));
        var men = G(root, "Men", Vector3.zero); { var m = Solid("SnowMan", "SnowMan"); for (int i = 0; i < Men; i++) { var t = G(men, "AL_Man" + i, new Vector3(0, -200, 0)); Id(t); AlpBuild.Detail(t.gameObject, Vector3.up, 170, new Renderer[] { Dress(t.gameObject, m, man) }, null); t.localScale = Vector3.one * 1.15f; } }
        // balls in the air
        var air = G(root, "Air", Vector3.zero); for (int i = 0; i < Flying; i++) { var t = G(air, "Ball" + i, Vector3.zero); Dress(t.gameObject, ball, plain); t.localScale = Vector3.one * Big; t.gameObject.SetActive(false); Var(("B" + i, t), ("B" + i + "o", t.gameObject), ("B" + i + "by", 0f), ("B" + i + "to", 0f), ("B" + i + "t", 0f), ("B" + i + "d", 1f), ("B" + i + "far", 0f), ("B" + i + "on", 0f)); }
        for (int i = 0; i < Loose; i++) { var t = G(air, "Loose" + i, Vector3.zero); Dress(t.gameObject, ball, plain); t.localScale = Vector3.one * Fist; t.gameObject.SetActive(false); Var(("F" + i, t), ("F" + i + "o", t.gameObject), ("F" + i + "p", Vector3.zero), ("F" + i + "v", Vector3.zero), ("F" + i + "t", 0f), ("F" + i + "on", 0f)); }
        // shields on the boards, and what one's own view shows
        for (int i = 0; i < Slots; i++) { var ride = game.Find("AL_Ride" + i); var was = ride.Find("Guard"); if (was) UnityEngine.Object.DestroyImmediate(was.gameObject); var t = G(ride, "Guard", new Vector3(0, .1f, 0)); Dress(t.gameObject, i == 0 ? Solid("Bubble", "Bubble") : AssetDatabase.LoadAssetAtPath<Mesh>(SN + "Bubble.asset"), bubble); t.localScale = new Vector3(1.25f, 1.45f, 1.25f); t.gameObject.SetActive(false); ride.GetComponent<Variables>().declarations.Set("Guard", t.gameObject); EditorUtility.SetDirty(ride.GetComponent<Variables>()); }
        { var hud = game.Find("AL_Hud"); foreach (var n in new[] { "AL_HudBall0", "AL_HudBall1", "AL_HudBall2", "AL_HudShield", "AL_HudUse" }.Concat(Items.Select((_, i) => "AL_HudItem" + i))) { var was = hud.Find(n); if (was) UnityEngine.Object.DestroyImmediate(was.gameObject); }
          for (int i = 0; i < 4; i++) { var t = G(hud, i < 3 ? "AL_HudBall" + i : "AL_HudShield", new Vector3(i < 3 ? 1.12f : 1.90f, i < 3 ? 1.13f + i * .14f : 1.27f, 3.4f)); Id(t); Dress(t.gameObject, i < 3 ? ball : Icon("Shield"), hudM); t.localScale = Vector3.one * (i < 3 ? .10f : .17f); }
          // the slot at the edge of the view: what one has, big, with its button under it
          for (int i = 0; i < Items.Length; i++) { var t = G(hud, "AL_HudItem" + i, new Vector3(1.5f, 1.27f, 3.4f)); Id(t); Dress(t.gameObject, Icon(Items[i]), hudM); t.localScale = Vector3.one * .40f; }
          Words(hud, "AL_HudUse", new Vector3(1.5f, .90f, 3.4f), 2.2f, new Color(1, .84f, .25f), new Vector2(.6f, .25f)); }
        { var t = G(root, "Face", Vector3.zero); Dress(t.gameObject, Solid("Splat", "Splat", 1, new Bounds(Vector3.zero, Vector3.one * 60000)), splat); t.gameObject.SetActive(false); Var(("Face", t.gameObject), ("FaceT", 0f)); }
        fx = AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/Snow.mat") ?? AssetDatabase.LoadAssetAtPath<Material>(R + "Materials/Fx.mat"); if (!fx) fx = Puffs(game); var puff = Puff(root, "Puff", Vector3.zero, .85f, 4.5f, .34f, 220, 75, false, 1.1f); Var(("Puff", puff), ("PuffT", puff.transform));
        var voice = Voice(root, "Out", Vector3.zero, 60); voice.minDistance = 3; var near = Voice(root, "Near", Vector3.zero, 10, .8f); near.spatialBlend = 0; Var(("Out", voice), ("OutT", voice.transform), ("Near", near), ("Eye", G(root, "Eye", Vector3.zero)));
        foreach (var n in new[] { "Throw", "Splat", "Pick", "Shield", "Can" }) Var((n + "C", Clip("Snow" + n))); Var(("GongC", Clip("HutGong")), ("Game", game), ("Men", men));
        Var(("Mask", 0f), ("Many", 1f), ("Turn", 0f), ("Best", 0f), ("To", -1f), ("Busy", 0f), ("High", 0f), ("Aim", Vector3.zero), ("Got", 0f), ("Spot", Vector3.zero));
        // the terrace: heaps to take from, cans, hat and gong to throw at
        var plan = JObject.Parse(File.ReadAllText(FightFile)); var heaps = plan["heaps"].Select(P).ToArray(); var spot = G(root, "Fight", Vector3.zero); var knocks = new List<string>(); int hi = 0; foreach (var h in heaps) { // a ball lies on top, and a hand anywhere over the heap takes it: nobody has to bend
            var (t, grab, body) = Spawned(spot, "HeapBall" + hi++, h + Vector3.up * .035f, Quaternion.identity, .15f, 16, 3, "ball", o => { var c = o.gameObject.AddComponent<SphereCollider>(); c.isTrigger = true; c.center = new Vector3(0, .28f, 0); c.radius = .50f; });
            var look = G(t, "Look", Vector3.zero); Dress(look.gameObject, ball, plain); look.localScale = Vector3.one * Palm * 2; Run(t.gameObject, "HeapBall", BallGraph, ("Handle", grab), ("Me", t), ("Self", t.gameObject), ("Body", body), ("Col", grab.GetComponent<SphereCollider>()), ("Page", own.gameObject), ("Side", 1f), ("Desk", 0f), ("Quiet", 0f), ("Push", Vector3.zero), ("Mark", Vector3.zero)); }
        const string Toys = "Assets/Alpspace/Hub/SnowToys.fbx"; bool there = File.Exists(Toys); if (there) Shapes(Toys); int ti = 0;
        foreach (var q in plan["targets"]) {
            var n = (string)q["name"]; var at = P(q["at"]); var mid = q["middle"] == null ? at + new Vector3(0, n == "hat" ? .15f : .075f, 0) : P(q["middle"]); var t = G(spot, "Target" + ti, at); t.localRotation = Quaternion.Euler(0, (float)(q["yaw"] ?? 0f), 0); var c = new GameObject("Hit") { layer = TargetLayer }.AddComponent<SphereCollider>(); c.transform.SetParent(t, false); c.transform.position = Hub + mid; c.isTrigger = true; c.radius = (float)q["r"];
            if (there) { Shape(t, "Look", (string)q["mesh"], ToyMat(n), Vector3.zero); AlpBuild.DetailIn(t.gameObject, Vector3.zero, n == "gong" ? 38 : 28, t.GetComponentsInChildren<Renderer>(), null); } else G(t, "Look", Vector3.zero);
            // off it goes, away from the hut, lies in the snow for a while and is put back
            float sway = (ti * 37 % 11 - 5) * .11f, turn = ti % 2 == 0 ? 1 : -1; var z = Quaternion.Inverse(t.localRotation) * new Vector3(sway, 0, 1); var clip = n == "gong" ? new[] { ("Look", "localEulerAngles.x", Swing(38, 4.2f, 5)) } : new[] {
                ("Look", "localPosition.x", Keys(0, 0, .45f, z.x * 1.1f, 3.1f, z.x * 1.5f, 3.11f, 0, 3.5f, 0)), ("Look", "localPosition.z", Keys(0, 0, .45f, z.z * 1.1f, 3.1f, z.z * 1.5f, 3.11f, 0, 3.5f, 0)), ("Look", "localPosition.y", Keys(0, 0, .16f, n == "hat" ? .75f : .38f, .52f, -.8f, 3.1f, -1.4f, 3.11f, 0, 3.5f, 0)),
                ("Look", "localEulerAngles.x", Keys(0, 0, .5f, turn * 460, 3.1f, turn * 460, 3.11f, 0, 3.5f, 0)), ("Look", "localScale.x", Keys(0, 1, 3.1f, 1, 3.11f, 0, 3.3f, 1.12f, 3.45f, 1)), ("Look", "localScale.y", Keys(0, 1, 3.1f, 1, 3.11f, 0, 3.3f, 1.12f, 3.45f, 1)), ("Look", "localScale.z", Keys(0, 1, 3.1f, 1, 3.11f, 0, 3.3f, 1.12f, 3.45f, 1)) };
            Var(("K" + ti, SnowMoves(t.gameObject, "Knock" + ti, clip)), ("KT" + ti, t)); knocks.Add(n == "gong" ? "GongC" : n == "hat" ? "SplatC" : "CanC"); ti++;
        }
        var ink = new Color(1, .96f, .86f); var sign = plan["sign"]; var words = Words(spot, "AL_FightSign", sign != null ? P(sign["at"]) : new Vector3(-5.65f, 1.75f, 17.9f), 1.5f, ink, new Vector2(2.4f, .9f)); if (sign != null) { words.localRotation = Quaternion.Euler(0, (float)(sign["yaw"] ?? 0f), 0); }
        if (plan["switch"] is JObject sw) { // the plaque that turns it all off and on
            var turn = Quaternion.Euler(0, (float)(sw["yaw"] ?? 0f), 0) * Quaternion.Euler((float)(sw["pitch"] ?? 0f), 0, 0); var t = G(spot, "AL_ItemSwitch", P(sw["at"]), 5); t.localRotation = turn; Id(t); var c = t.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = new Vector3((float)sw["w"], (float)sw["h"], .1f);
            var tx = Words(spot, "AL_ItemSwitchText", P(sw["at"]), .5f, ink, new Vector2((float)sw["w"] * .92f, (float)sw["h"] * .88f)); tx.localRotation = turn;
        }
        SnowRun(own.gameObject, "Snow", g => SnowGraph(g, knocks.ToArray()), links.ToArray());
        foreach (var gone in new[] { SN + "ThrowArc.asset", SN + "ThrowArc.mat", "Assets/Alpspace/Shaders/AlpThrow.shader" }) AssetDatabase.DeleteAsset(gone); // the dotted arc of the old throw
        EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); return $"{links.Count} links, {ti} targets, toys {there}, nodes {AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(SN + "Snow.asset").graph.units.Count}";
    }
    static Mesh RopeMesh() { // one metre along z, drawn out to whatever length is needed; its stripes stretch with it
        const int N = 6, K = 24; var path = SN + "Rope.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(path); bool made = !m; if (made) m = new Mesh(); m.Clear(); m.name = "Rope"; var v = new List<Vector3>(); var n = new List<Vector3>(); var c = new List<Color>(); var tri = new List<int>();
        for (int k = 0; k < K; k++) for (int e = 0; e < 2; e++) for (int i = 0; i <= N; i++) { float a = i * Mathf.PI * 2 / N; var d = new Vector3(Mathf.Cos(a), Mathf.Sin(a)); v.Add(d * .028f + Vector3.forward * (k + e) / K); n.Add(d); c.Add(k % 2 == 0 ? new Color(.98f, .40f, .06f, .25f) : new Color(.96f, .90f, .78f, .25f)); if (e == 0 && i < N) { int q = v.Count - 1, w = q + N + 1; tri.AddRange(new[] { q, q + 1, w, q + 1, w + 1, w }); } }
        m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetTriangles(tri, 0); m.RecalculateBounds(); if (made) AssetDatabase.CreateAsset(m, path); EditorUtility.SetDirty(m); return m;
    }
    static Material ToyMat(string n) { var p = "Assets/Alpspace/Hub/Materials/" + (n == "hat" ? "HutSoftToyOut" : "HutStoneToyOut") + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); return m ? m : throw new Exception("no " + p); }
    static Material Puffs(Transform game) => game.GetComponentsInChildren<ParticleSystemRenderer>(true).First(r => r.name == "Burst").sharedMaterial;
    static Mesh Icon(string of) { // the medal without what glows round it
        var m = Solid("Item" + of, "Hud" + of); var c = m.colors; var t = m.triangles; var keep = new List<int>(); for (int i = 0; i < t.Length; i += 3) if (c[t[i]].a < .9f) { keep.Add(t[i]); keep.Add(t[i + 1]); keep.Add(t[i + 2]); }
        var used = keep.Distinct().OrderBy(i => i).ToArray(); var to = used.Select((v, i) => (v, i)).ToDictionary(q => q.v, q => q.i); var v3 = used.Select(i => m.vertices[i]).ToArray(); var n3 = used.Select(i => m.normals[i]).ToArray(); var c3 = used.Select(i => c[i]).ToArray(); m.Clear(); m.vertices = v3; m.normals = n3; m.colors = c3; m.triangles = keep.Select(i => to[i]).ToArray(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
    }
    static Animation SnowMoves(GameObject g, string n, (string path, string prop, AnimationCurve curve)[] curves) {
        var path = SN + n + ".anim"; var c = AssetDatabase.LoadAssetAtPath<AnimationClip>(path); bool made = !c; if (made) c = new AnimationClip(); c.legacy = true; c.ClearCurves(); foreach (var (p, prop, k) in curves) c.SetCurve(p, typeof(Transform), prop, k); if (made) AssetDatabase.CreateAsset(c, path); EditorUtility.SetDirty(c); var a = g.AddComponent<Animation>(); a.playAutomatically = false; a.AddClip(c, n); a.clip = c; return a;
    }
    static void SnowRun(GameObject o, string n, Action<G> build, (string, object)[] links) {
        var w = new G(); var vs = o.AddComponent<Variables>(); foreach (var (k, v) in links) if (v is UnityEngine.Object) { w.vars[k] = null; w.refs.Add(k); vs.declarations.Set(k, v); } else { w.vars[k] = v; w.g.variables.Set(k, v); }
        build(w); o.AddComponent<ScriptMachine>().nest.SwitchToMacro(KeepGraph(w, SN + n + ".asset")); EditorUtility.SetDirty(vs);
    }
}
// Where things hang on the mountains: even, open snow on the line, tried out with the mountain itself. SnowPlan.Go ["ember"] does one and adds it to items.json, in straight metres.
public static class SnowPlan {
    public static string Go(string id) {
        var s = AlpSlope.All.First(q => q.Id == id); if (s.Free) return "no track"; AlpSlope.Use(id); AlpStage.Shop(); Physics.SyncTransforms(); var bend = Bend.Of(s.Dir); var course = JObject.Parse(File.ReadAllText(s.Dir + "course.json")); var line = course["line"].Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); var half = course["halfWidth"].Select(q => (float)q).ToArray(); float start = (float)course["start"], finish = (float)course["finish"]; var at0 = AlpBuild.Hub + s.At;
        var lips = course["lips"].Select(q => (float)q["position"][2]).ToArray(); var cracks = (course["cracks"] ?? new JArray()).Select(c => ((float)c.First[0], (float)c.Last[0])).ToArray();
        Vector3 Mid(float z) { int i = Mathf.Clamp(Array.FindIndex(line, p => p.z >= z), 1, line.Length - 1); return Vector3.Lerp(line[i - 1], line[i], Mathf.InverseLerp(line[i - 1].z, line[i].z, z)); } float Wide(float z) => half[Mathf.Clamp(Array.FindIndex(line, p => p.z >= z), 0, half.Length - 1)];
        // Real rides (output/tracks/<Map>/line.csv, hands.csv, written by the track sim: time, x, y, z, speed, 0 on the snow / 1 in the air). Rows go where riders really touch the snow, on the way they really take:
        // a roof or a trough may lie well above the course's own line, and over a crest riders fly past. Without such a file the course's line has to do
        Vector4[] Rode(string lane) { var f = $"output/tracks/{s.Name}/{lane}.csv"; return File.Exists(f) ? File.ReadAllLines(f).Where(l => l != "").Select(l => l.Split(',').Take(6).Select(q => float.Parse(q, System.Globalization.CultureInfo.InvariantCulture)).ToArray()).Select(q => new Vector4(q[1], q[2], q[3], q[5])).ToArray() : line.Select(p => new Vector4(p.x, p.y + 1, p.z, 0)).ToArray(); }
        var usual = Rode("line"); var first = Rode("hands"); var game = Rode("play") /* a ride in the game itself, with boost: it flies further */; Vector3 On(Vector4[] ride, float z) { int i = Mathf.Clamp(Array.FindIndex(ride, p => p.z >= z), 1, ride.Length - 1); return Vector3.Lerp(ride[i - 1], ride[i], Mathf.InverseLerp(ride[i - 1].z, ride[i].z, z)); } bool Down(Vector4[] ride, float z) { var near = ride.Where(p => p.z > z - 22 && p.z < z + 8).ToArray(); return near.Length > 1 && near.All(p => p.w == 0); }
        Vector3 World(Vector3 p) => at0 + (bend == null ? p : bend.At(p));
        Vector3? Spot(float x, float z, float high, float room) { var p = new Vector3(x, On(usual, z).y, z); if (!Physics.Raycast(World(p) + Vector3.up * 3, Vector3.down, out var h, 9, RideGraph.Ground, QueryTriggerInteraction.Ignore) || h.normal.y < .80f) return null; if (Physics.CheckSphere(h.point + Vector3.up * (room + .25f), room, ~0, QueryTriggerInteraction.Ignore)) return null; var b = h.point - at0 + Vector3.up * high; return bend == null ? b : bend.Back(b); }
        // and a row must be seen coming: clear sight from the ride 20, 35 and 55 m before it, and the way out free too
        bool Clear(float from, Vector3 to) => !Physics.Linecast(World(On(usual, from) + Vector3.up * .8f), World(to), ~0, QueryTriggerInteraction.Ignore);
        // pass 0-2: every ride touches the snow there, with less and less of a run-up in sight; 3-5: the same without the ride in the game. A row nobody can see coming is left out
        bool Good(Vector3?[] three, float z, int pass) => Down(usual, z) && (pass > 2 || Down(game, z)) && three.All(q => q.Value.y - On(usual, z).y < 2.2f && On(usual, z).y - q.Value.y < 1.2f) && (pass % 3 > 0 || Down(first, z) && Mathf.Abs(On(first, z).x - three[1].Value.x) < 9) && new[] { 20f, 35f, 55f }.Take(3 - pass % 3).All(back => three.All(q => Clear(z - back, q.Value))) && three.All(q => Clear(z + 26, q.Value));
        bool Open(float z) => !(id == "dragon_rest" && z > 640 && z < 730) /* a second way runs above the first there, between ribs */ && !(id == "village" && z > 1840 && z < 1905) /* behind the snow wall */ && !(id == "moon_drop" && z > 1290 && z < 1400) /* among the crystals of the cave */ && z > start + 90 && z < finish - 110 && !lips.Any(l => z > l - 14 && z < l + 55) && !cracks.Any(c => z > c.Item1 - 30 && z < c.Item2 + 45);
        var rows = new List<Vector3[]>(); var men = new List<Vector3>(); var taken = new List<float>(); var why = "";
        const int Rows = 10; /* on nearly five kilometres: a box about every fifteen seconds */ for (int r = 0; r < Rows; r++) { float want = Mathf.Lerp(start + 130, finish - 150, r / (Rows - 1f)); Vector3[] best = null; for (int pass = 0; pass < 6 && best == null; pass++) for (int k = 0; k < (pass == 2 ? 230 : 160) && best == null; k++) { float z = want + (k % 2 == 0 ? 1 : -1) * (k + 1) / 2 * 1.5f; if (!Open(z) || taken.Any(t => Mathf.Abs(t - z) < 90)) continue;
                foreach (var gap in new[] { 5f, 4f }) foreach (var off in new[] { 0f, 3f, -3f, 6f, -6f }) { if (best != null || Mathf.Abs(On(usual, z).x + off - Mid(z).x) + gap > Wide(z) - 1.5f) continue; var three = new[] { -gap, 0f, gap }.Select(d => Spot(On(usual, z).x + off + d, z, 1.65f, 1.0f)).ToArray(); if (three.All(q => q != null) && three.Max(q => q.Value.y) - three.Min(q => q.Value.y) < 2.6f && Good(three, z, pass)) { if (pass > 0) why += $" row {r} pass {pass};"; best = three.Select(q => q.Value).ToArray(); taken.Add(z); } } }
            if (best == null) why += $" row {r} at {want:0} finds no place;"; else rows.Add(best); }
        for (int n = 0; n < 8; n++) { float want = Mathf.Lerp(start + 170, finish - 130, n / 7f); Vector3? best = null; for (int k = 0; k < 500 && best == null; k++) { float z = want + (k % 2 == 0 ? 1 : -1) * (k + 1) / 2 * 1.5f; if (!Open(z) || taken.Any(t => Mathf.Abs(t - z) < 28)) continue; float side = (n + k / 8) % 2 == 0 ? 1 : -1, w = Wide(z); foreach (var x in new[] { .72f, .60f, .85f, .5f }) { best ??= Spot(On(usual, z).x + side * Mathf.Min(w * x, 11), z, -.04f, .8f); if (best != null && Mathf.Abs(best.Value.x - Mid(z).x) > w - 1.5f) best = null; if (best != null && k < 240 && !Clear(z - 28, best.Value + Vector3.up * 1.4f)) best = null; if (best != null) { taken.Add(z); break; } } } if (best == null) why += $" man {n} finds no place;"; else men.Add(best.Value); }
        const string File_ = "Assets/Alpspace/Ride/items.json"; var key = id == "village" ? id : s.Key; var all = File.Exists(File_) ? JObject.Parse(File.ReadAllText(File_)) : new JObject(); JArray J(Vector3 p) => new JArray(Math.Round(p.x, 2), Math.Round(p.y, 2), Math.Round(p.z, 2)); rows = rows.OrderBy(q => q[1].z).ToList();
        all[key] = new JObject { ["rows"] = new JArray(rows.Select(q => new JArray(q.Select(J)))), ["men"] = new JArray(men.OrderBy(q => q.z).Select(J)) }; File.WriteAllText(File_, all.ToString(Newtonsoft.Json.Formatting.None).Replace("},\"", "},\n\"") + "\n"); return $"{s.Name}: {rows.Count} rows at {string.Join(" ", rows.Select(q => q[1].z.ToString("0")))}, {men.Count} men{why}";
    }
}
