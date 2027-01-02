using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Globalization;
using BS; using BS.VisualScripting; using Unity.VisualScripting; using UnityEditor; using UnityEngine;
using UV = Unity.VisualScripting;

// A value in a graph: a wire or a constant. Operators make the stock maths nodes.
public class X {
    public ValueOutput o; public object c;
    public X(ValueOutput v) { o = v; } public X(object v) { c = v; }
    public static implicit operator X(float f) => new X((object)f);
    public static implicit operator X(bool f) => new X((object)f);
    public static implicit operator X(Vector3 f) => new X((object)f);
    static X N(MultiInputUnit<float> u, X a, X b, Func<ValueOutput> r) { u.inputCount = 2; G.I.Add(u); G.I.Wire(u.multiInputs[0], a); G.I.Wire(u.multiInputs[1], b); return new X(r()); }
    public static X operator +(X a, X b) { var u = new ScalarSum(); return N(u, a, b, () => u.sum); }
    public static X operator -(X a, X b) { var u = G.I.Add(new ScalarSubtract()); G.I.Wire(u.minuend, a); G.I.Wire(u.subtrahend, b); return new X(u.difference); }
    public static X operator *(X a, X b) { var u = G.I.Add(new ScalarMultiply()); G.I.Wire(u.a, a); G.I.Wire(u.b, b); return new X(u.product); }
    public static X operator /(X a, X b) { var u = G.I.Add(new ScalarDivide()); G.I.Wire(u.dividend, a); G.I.Wire(u.divisor, b); return new X(u.quotient); }
    public static X operator -(X a) => a * -1f;
    static X Cmp(BinaryComparisonUnit u, X a, X b) { u.numeric = true; G.I.Add(u); G.I.Wire(u.a, a); G.I.Wire(u.b, b); return new X(u.comparison); }
    public static X operator <(X a, X b) => Cmp(new Less(), a, b);
    public static X operator >(X a, X b) => Cmp(new Greater(), a, b);
    public static X operator &(X a, X b) { var u = G.I.Add(new And()); G.I.Wire(u.a, a); G.I.Wire(u.b, b); return new X(u.result); }
    public static X operator |(X a, X b) { var u = G.I.Add(new Or()); G.I.Wire(u.a, a); G.I.Wire(u.b, b); return new X(u.result); }
    public static X operator !(X a) { var u = G.I.Add(new Negate()); G.I.Wire(u.input, a); return new X(u.output); }
}
// Writes graphs in order: every statement hangs on the open ends of the one before it.
public class G {
    public static G I; public FlowGraph g = new FlowGraph(); List<ControlOutput> open = new List<ControlOutput>(); int n; float row;
    public Dictionary<string, object> vars = new Dictionary<string, object>();
    public HashSet<string> refs = new HashSet<string>(); // links to scene objects sit on the object, the rest in the graph itself, which is much quicker to reach
    public G() { I = this; }
    public T Add<T>(T u) where T : IUnit { u.position = new Vector2(n % 24 * 230, row + n / 24 * 170); n++; g.units.Add(u); return u; }
    public void Wire(ValueInput p, X x) {
        if (x.o != null) { x.o.ConnectToValid(p); return; }
        if (x.c == null) return;
        if (p.hasDefaultValue) p.unit.defaultValues[p.key] = x.c;
        else { var l = Add(new Literal(x.c.GetType(), x.c)); l.output.ConnectToValid(p); }
    }
    public void Do(ControlInput i, ControlOutput next) { foreach (var o in open) o.ConnectToValid(i); open.Clear(); if (next != null) open.Add(next); }
    public void On(IUnit ev, ControlOutput t) { row += (n / 24 + 3) * 170; n = 0; open.Clear(); open.Add(t); }
    public void Each<T>(Action body) where T : MachineEventUnit<EmptyEventArgs>, new() { var e = Add(new T()); On(e, e.trigger); body(); }
    public void Hear(string id, Action<X> body) { var e = Add(new OnJsReturnValue()); e.defaultValues[e.id.key] = id; On(e, e.trigger); var p = Add(new ParseStringInvariant()); e.result.ConnectToValid(p.stringInput); body(new X(p.floatOutput)); }
    public X V(string name) { if (!vars.ContainsKey(name)) throw new Exception("undeclared " + name); var u = Add(new GetVariable { kind = refs.Contains(name) ? VariableKind.Object : VariableKind.Graph }); u.defaultValues[u.name.key] = name; return new X(u.value); }
    public void Set(string name, X x) { if (!vars.ContainsKey(name)) throw new Exception("undeclared " + name); var u = Add(new SetVariable { kind = refs.Contains(name) ? VariableKind.Object : VariableKind.Graph }); u.defaultValues[u.name.key] = name; Wire(u.input, x); Do(u.assign, u.assigned); }
    // a variable that sits on some other object
    public X Of(X who, string name) { var u = Add(new GetVariable { kind = VariableKind.Object }); u.defaultValues[u.name.key] = name; Wire(u.@object, who); return new X(u.value); }
    public X Of(X who, X name) { var u = Add(new GetVariable { kind = VariableKind.Object }); Wire(u.name, name); Wire(u.@object, who); return new X(u.value); }
    public void SetOf(X who, string name, X x) { var u = Add(new SetVariable { kind = VariableKind.Object }); u.defaultValues[u.name.key] = name; Wire(u.@object, who); Wire(u.input, x); Do(u.assign, u.assigned); }
    public void SetOf(X who, X name, X x) { var u = Add(new SetVariable { kind = VariableKind.Object }); Wire(u.name, name); Wire(u.@object, who); Wire(u.input, x); Do(u.assign, u.assigned); }
    public X Let(X x) { if (x.o == null) return x; var u = Add(new UV.Cache()); Wire(u.input, x); Do(u.enter, u.exit); return new X(u.output); }
    public void If(X c, Action yes, Action no = null) {
        var u = Add(new UV.If()); Wire(u.condition, c); Do(u.enter, null);
        open.Add(u.ifTrue); yes(); var ends = open.ToList(); open.Clear(); open.Add(u.ifFalse); no?.Invoke(); open.AddRange(ends);
    }
    // no: also when the thing was there and has been destroyed since
    public void IfThere(X o, Action yes, Action no = null) { var u = Add(new NullCheck()); Wire(u.input, o); Do(u.enter, null); open.Add(u.ifNotNull); yes(); var ends = open.ToList(); open.Clear(); open.Add(u.ifNull); no?.Invoke(); open.AddRange(ends); }
    // body once for each number from 0 up to, not including, many
    public void Loop(X many, Action<X> body) { var u = Add(new UV.For()); Wire(u.firstIndex, new X((object)0)); Wire(u.lastIndex, many); Wire(u.step, new X((object)1)); Do(u.enter, u.body); body(new X(u.currentIndex)); open.Clear(); open.Add(u.exit); }
    public X Pick(X c, X a, X b) { var u = Add(new SelectUnit()); Wire(u.condition, c); Wire(u.ifTrue, a); Wire(u.ifFalse, b); return new X(u.selection); }
    static Member M(Type t, string name, Type[] a) => a == null ? new Member(t, name) : new Member(t, name, a);
    public InvokeMember Inv(Type t, string name, Type[] sig, X target, X[] args) {
        var u = Add(new InvokeMember(name == ".ctor" ? new Member(t, t.GetConstructor(sig)) : M(t, name, sig)));
        if (target != null) Wire(u.target, target);
        for (int i = 0; i < args.Length; i++) if (args[i] != null) Wire(u.inputParameters[i], args[i]);
        return u;
    }
    public X F(Type t, string name, Type[] sig, params X[] args) => new X(Inv(t, name, sig, null, args).result);
    public X Fn(X target, Type t, string name, Type[] sig, params X[] args) => new X(Inv(t, name, sig, target, args).result);
    public InvokeMember Call(X target, Type t, string name, Type[] sig, params X[] args) { var u = Inv(t, name, sig, target, args); Do(u.enter, u.exit); return u; }
    public X Get(X target, Type t, string name) { var u = Add(new GetMember(new Member(t, name))); if (target != null) Wire(u.target, target); return new X(u.value); }
    public void Put(X target, Type t, string name, X v) { var u = Add(new SetMember(new Member(t, name))); if (target != null) Wire(u.target, target); Wire(u.input, v); Do(u.assign, u.assigned); }
    public bool test; // a test run keeps the messages in a variable instead of sending them to the page
    public void Tell(X text) { if (test) { var st = typeof(string); Set("Msg", F(st, "Concat", new[] { st, st, st }, V("Msg"), text, new X((object)"|"))); return; } var u = Add(new SendPageMessage()); Wire(u.message, text); Do(u.inputTrigger, u.outputTrigger); }
    // vectors
    static readonly Type v3 = typeof(Vector3), f1 = typeof(float);
    public X VAdd(params X[] a) { var u = new Vector3Sum(); u.inputCount = a.Length; Add(u); for (int i = 0; i < a.Length; i++) Wire(u.multiInputs[i], a[i]); return new X(u.sum); }
    public X VSub(X a, X b) { var u = Add(new Vector3Subtract()); Wire(u.minuend, a); Wire(u.subtrahend, b); return new X(u.difference); }
    public X VMul(X a, X s) => F(v3, "LerpUnclamped", new[] { v3, v3, f1 }, Vector3.zero, a, s);
    public X Dot(X a, X b) { var u = Add(new Vector3DotProduct()); Wire(u.a, a); Wire(u.b, b); return new X(u.dotProduct); }
    public X Cross(X a, X b) { var u = Add(new Vector3CrossProduct()); Wire(u.a, a); Wire(u.b, b); return new X(u.crossProduct); }
    public X Norm(X a) { var u = Add(new Vector3Normalize()); Wire(u.input, a); return new X(u.output); }
    public X Len(X a) => Get(a, v3, "magnitude");
    public X Flat(X a, X nrm) => F(v3, "ProjectOnPlane", new[] { v3, v3 }, a, nrm);
    public X Turn(X a, X b, X rad) => F(v3, "RotateTowards", new[] { v3, v3, f1, f1 }, a, b, rad, 0f);
    // scalars
    public X Mv(X a, X b, X d) => F(typeof(Mathf), "MoveTowards", new[] { f1, f1, f1 }, a, b, d);
    public X Clamp(X a, X lo, X hi) => F(typeof(Mathf), "Clamp", new[] { f1, f1, f1 }, a, lo, hi);
    public X Lerp(X a, X b, X t) { var u = Add(new ScalarLerp()); Wire(u.a, a); Wire(u.b, b); Wire(u.t, t); return new X(u.interpolation); }
    public X Abs(X a) { var u = Add(new ScalarAbsolute()); Wire(u.input, a); return new X(u.output); }
    public X Round(X a) => F(typeof(Mathf), "Round", new[] { f1 }, a);
    public X Int(X a) => F(typeof(Mathf), "RoundToInt", new[] { f1 }, a);
    public X Text(string f, params X[] a) {
        // up to four values fit the plain overloads; more go through an array the graph builds
        var o = typeof(object); var s = typeof(string);
        if (a.Length <= 3) return F(s, "Format", new[] { s }.Concat(a.Select(_ => o)).ToArray(), new X[] { new X((object)f) }.Concat(a).ToArray());
        var l = new CreateList(); l.inputCount = a.Length; Add(l); for (int i = 0; i < a.Length; i++) Wire(l.multiInputs[i], a[i]);
        throw new Exception("too many values");
    }
}

public static class RideGraph {
    public const string Path = "Assets/Alpspace/Ride/Ride.asset"; public const int RailLayer = 7, RideLayer = 13, SlopeLayer = 14, Ground = 1 | 1 << SlopeLayer; public const int Slots = 50; /* boards in the scene, SLOTS in page/src/run.ts. They are switched off until somebody takes one: only then does the app send it round the room */ public const float Hip = .9f, Park = 12.6f, Line = 27f; public const float Hop = 4.2f, Full = 7.8f, HopKick = 3.2f, Kick = 6.6f, RampSee = .4f, RampFrom = .07f, RampOver = .07f, Fall = 1.4f, Gap = .9f; /* a tapped jump and a full one in m/s, high enough to get up on a rail from the snow beside it. Off a ramp HopKick and Kick, as ever: there the high jump would throw riders past the landing; how hard the air pulls down, in the mountain's own gravity, and over a gap with no snow in sight below. The same numbers as AIR in tools/slopes/slopelib.py */ // boards wait just outside the gates and roll up to the line
    public static readonly Dictionary<string, object> Vars = new Dictionary<string, object> {
        // who and what the page wants
        ["Riding"] = 0f, ["Steer"] = 0f, ["Lean"] = 0f, ["JumpIn"] = 0f, ["BoostIn"] = 0f, ["Grabbing"] = 0f, ["Hold"] = 0f, ["Comfort"] = 0f, ["Assist"] = 0f, ["Haul"] = 0f, ["Fills"] = 0f, ["Worn"] = 0f, ["Thud"] = .08f, ["Came"] = 0f, ["Heat"] = 0f, ["Bow"] = 0f, ["Out"] = 0f, ["Kick"] = -9f, ["KickCool"] = 0f, ["Top"] = 1f, ["Grip"] = 0f, ["Ice"] = 0f, ["Soft"] = 0f, ["Hill"] = Vector3.forward, ["HillF"] = Vector3.forward, ["Wall"] = Vector3.zero, ["Shoved"] = 0f, ["Brush"] = 0f, ["Sled"] = 0f, ["Wound"] = 0f, ["Body3"] = 0f, ["Whirl"] = 0f, ["TwoD"] = 0f, ["Guest"] = 0f, ["Side"] = 1f, ["Across"] = 0f, ["Down"] = 0f,
        // the ride's own state. St: 0 on snow, 1 in the air, 2 on a rail, 3 carried to a checkpoint
        ["Lane"] = 0f, ["AtX"] = 0f, ["GoAt"] = -1f, // the start line: 1 while the board glides to its place there and waits; that place across the run; the second of the room's clock at which it is GO, -1 not settled
        ["Fan"] = 0f, ["FanSet"] = 0f, ["Drag"] = 0f, ["DragHand"] = 0f, ["RX"] = 0f, ["RY"] = 0f, ["RZ"] = 0f, ["St"] = 1f, ["Vel"] = Vector3.zero, ["Corr"] = Vector3.zero, ["N"] = Vector3.up, ["F"] = Vector3.forward, ["View"] = Vector3.forward, ["Boost"] = .15f, ["Fire"] = 0f, ["Roll"] = 0f, ["RollAt"] = 0f, ["RollV"] = 0f, ["PRoll"] = 0f, ["Tilted"] = 0f, ["Blind"] = 0f, ["NoTilt"] = 0f, ["Probe"] = 0f, ["Pull"] = 9.8f, ["Gap"] = Gap, ["AtZ"] = 0f, ["UpSet"] = Vector3.up, ["FS"] = Vector3.forward, ["DFlip"] = 0f, ["DRoll"] = 0f, ["VUp"] = Vector3.up, ["VF"] = Vector3.forward, ["VT"] = 0f, ["QWas"] = Quaternion.identity, ["Nudge"] = 0f, ["Rest"] = Quaternion.identity, ["Behind"] = 0f, ["Charge"] = 0f, ["ThrowT"] = 0f, ["ThrowV"] = 0f, ["Air"] = 0f, ["Jumped"] = 0f,
        ["NoGround"] = 0f, ["RailCool"] = 0f, ["Spin"] = 0f, ["SpinAt"] = 0f, ["FlipAt"] = 0f, ["SpinV"] = 0f, ["Flip"] = 0f, ["FlipV"] = 0f, ["Bank"] = 0f, ["Down"] = 0f, ["Rep"] = 0f, ["RailT"] = 0f, ["Slip"] = 0f, 
        // a special (page/src/uber.ts): which, how far in seconds of how many, its turns, whether they still go on (UOn). UP how much of it is drawn, 1 when none is; UA: board and body point the same way, so the pose may begin;
        // UK how far the board stands turned under the body meanwhile, 0 or 180; ULoose: the grip was let go, so nothing turns over any more; UStick: the stick has not been let go since
        ["Uber"] = 0f, ["UT"] = 0f, ["UL"] = 1.5f, ["UTurn"] = Vector3.zero, ["UOn"] = 0f, ["UP"] = 1f, ["UA"] = 0f, ["UK"] = 0f, ["ULoose"] = 0f, ["UStick"] = 0f, ["UbB"] = null, ["UbS"] = null, ["Count"] = 0f, ["Endless"] = 0f,
        ["Acc"] = 0f, ["Half"] = Vector3.zero, ["Halved"] = 0f, ["Lift"] = 0f, ["Scan"] = 0f, ["Near"] = -1f, ["NearP"] = Vector3.zero, ["NearV"] = Vector3.zero, ["NearD"] = 99f, ["NearT"] = 0f, ["Bumped"] = 0f, ["PushX"] = 0f, ["PushZ"] = 0f, ["Pushed"] = 0f, ["Slow"] = 0f, ["Safe"] = 0f, ["Owed"] = 0f, ["Knock"] = Vector3.zero, ["Took"] = 0f, ["Keep"] = 0f, ["Stuck"] = 0f, ["Pad"] = 0f, ["Calm"] = 0f, ["Haste"] = 55f, ["Flow"] = 0f, ["Ease"] = 0f, ["Body2"] = 0f, ["Cal"] = 0f, ["HeadX"] = 0f, ["HeadY"] = .7f, ["HeadWas"] = .7f, ["Rise"] = 0f, ["Nv"] = 0f, ["StickS"] = 0f, ["Pose"] = Quaternion.identity, ["PFlip"] = 0f, ["PBank"] = 0f, ["PSpin"] = 0f, ["HeadS"] = 0f, ["HeadU"] = 0f, ["BSteer"] = 0f, ["BLean"] = 0f, ["BJump"] = 0f, ["ASteer"] = 0f, ["ATuck"] = 0f, ["AFlip"] = 0f, ["ArmT"] = 0f, ["Armed"] = 0f, ["HVel"] = 0f, ["HWas"] = 0f, ["HLow"] = 0f, ["Flaps"] = 0f, ["FDir"] = 0f, ["PoseN"] = 0f, ["Toy"] = 0f, ["ToyT"] = 0f, ["ToyM"] = Vector3.zero, ["ToyR"] = Vector3.zero, ["ToyO"] = Vector3.zero, ["ToX"] = 0f, ["ToY"] = 0f, ["ToZ"] = 0f, ["To"] = Vector3.zero, ["ToW"] = Vector3.forward, ["Fwd"] = 1f,
        // up through the ice tunnel (InTunnel): how far along, which way it goes there, which way is up for whoever is pressed into a bend, how fast the wind blows, and how hard the board is pressed on the ice
        ["Tun"] = 0f, ["WayS"] = 0f, ["WayT"] = Vector3.forward, ["HillWas"] = Vector3.forward, ["WayE"] = Vector3.up, ["WayW"] = 0f, ["Press"] = 9.8f, ["Way"] = null,
        ["Body"] = null, ["Sync"] = null, ["Seat"] = null, ["SeatT"] = null, ["Rig"] = null, ["RigA"] = null, ["RigB"] = null, ["Home"] = null, ["Burst"] = null, ["Wind"] = null, ["Carve"] = null, ["Grind"] = null, ["Skis"] = 0f, ["Hud"] = null, ["HudBar"] = null, ["HudLane"] = null, ["Rush"] = null, ["HandL"] = null, ["HandR"] = null, ["Handles"] = null, ["GK"] = 0f, ["GSeen"] = 0f, ["GrabB"] = null, ["GrabS"] = null, ["Trial"] = 0f, ["Fx"] = null, ["SeatB"] = null, ["SeatBT"] = null, ["SeatS"] = null, ["SeatST"] = null, ["SeatD"] = null, ["SeatDT"] = null, ["SeatP"] = null, ["SeatPT"] = null, ["SeatQ"] = null, ["SeatQT"] = null, ["ActD"] = null, ["ActP"] = null, ["ActQ"] = null, ["ActS"] = null, ["Twin"] = null, ["TwinSync"] = null,
        ["Snd"] = 0f, ["Edge"] = 0f, ["Stuff"] = 0f, ["StuffWas"] = -1f, ["RailSaid"] = -9f, ["AtLand"] = 0f, ["AtLandHard"] = 0f, ["AtJump"] = 0f, ["AtCrash"] = 0f, ["AtRailHit"] = 0f, ["AtRailWood"] = 0f, // what the board is heard on: 0 steel, 1 wood, 2 stone, 3 ice
        ["Own"] = -1f, ["Many"] = 1f, ["TwistAt"] = 0f, ["TwistB"] = null, ["TwistS"] = null, ["Board"] = null, ["Boards"] = null, ["Me"] = null,
        // the sled: what its riders do in the air (Acting), how far it stands on its tails, and what one who rides along works out for themselves (see Guest)
        ["SeatAt"] = Vector3.zero, ["SeatUp"] = Vector3.zero, ["Act"] = 0f, ["ActTo"] = 0f, ["ActW"] = 0f, ["ActT"] = 0f, ["ActU"] = 0f, ["SeatU9"] = Vector3.zero, ["SeatU10"] = Vector3.zero, ["Wheel"] = 0f, ["AirT"] = 0f, ["Held"] = 0f, ["GWas"] = Vector3.zero, ["Base"] = Vector3.up, ["UpTo"] = Vector3.up,
    };
    // The heavy graph is there once, for the player's own ride: "Ride:board" tells it which of the boards that is, and it takes these from it. What everybody sees of
    // every board, the look and the snow it throws, is a small graph on each (Board). So fifty can ride and each app still works out one ride.
    // The sled's three places, seen from the point its riders turn about (RigB, Hip above the snow): the one who steers, the bench, the runners. And how far each comes off it, flying (Acts)
    public static readonly (string seat, string act, Vector3 at, Vector3 up)[] Places = { ("SeatD", "ActD", new(0, -.47f, .10f), new(0, .28f, 0)), ("SeatP", "ActP", new(0, -.26f, -.555f), new(0, 0, 0)), ("SeatQ", "ActQ", new(0, 0, -1.13f), new(0, .15f, 0)) };
    // The specials: turns (spin, flip, roll) and seconds of each, the same numbers as SPECIALS in page/src/tricks.ts; the sled's two (9, 10) turn in the shader only. Poses and how far the sled's seats move: tools/uber_moves.py
    public static readonly (Vector3 turn, float secs)[] Ubers = { (new(0, 360, 0), 1.1f), (new(0, 0, 0), 1.1f), (new(0, -360, 0), 1.2f), (new(-360, 0, 0), 1.2f), (new(0, 360, 0), 1.5f), (new(720, 0, 0), 1.5f), (new(0, -720, 0), 1.6f), (new(-720, 0, 360), 1.7f), (new(0, 0, 0), 1.1f), (new(0, 0, 0), 1.4f) };
    public static readonly Newtonsoft.Json.Linq.JObject UberMoves = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText("Assets/Alpspace/Ride/uber_moves.json")); public const int UberSteps = 25;
    static Vector3 Lifts(int move, int place) { var q = UberMoves["shift"][move.ToString()][place + 1]; return new Vector3((float)q[0], (float)q[1], (float)q[2]); }
    public static void Numbers(VariableDeclarations v) { for (int i = 0; i < Ubers.Length; i++) { v.Set("ut" + (i + 1), Ubers[i].turn); v.Set("ul" + (i + 1), Ubers[i].secs); } } // looked up by name when one starts
    const float Rear = 28f; static readonly Vector3 Tails = new Vector3(0, -.87f, -1.1f); // a wheelie: how steep, and where the runners stay on the snow
    // Looks by number: 0-3 and 8-15 boards, 4-7 and 16-23 skis (the first eight keep the numbers players have saved), 24 the sled for three. From Later on a special each two numbers, its board and then its skis: tools/SpecialScene.cs
    public const int Later = 32, Specials = 4;
    static X IsSled(X v) => (v > 23.5f) & (v < 24.5f);
    static X IsSpecial(X v) => (v > Later - .5f) & (v < Later + Specials * 2 - .5f);
    // on two runners: they leave two grooves
    public static X TwoRails(G g, X v) => ((v > 3.5f) & (v < 7.5f)) | ((v > 15.5f) & (v < 24.5f)) | ((v > Later - .5f) & (g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, v, 2f) > .5f));
    // the five grab places from the hips under the rider's head (x right, y up, z ahead: around, not in front), and for each grab how the board comes up under the feet: tipped so, lifted by Tuck. The markers: RideBuild.Handles
    public static readonly Vector3[] Rings = { new Vector3(-.48f, 0, 0), new Vector3(0, 0, .50f), new Vector3(0, 0, -.44f), new Vector3(.48f, 0, 0), new Vector3(0, -.25f, .14f) };
    public static readonly Vector3[] Tips = { new Vector3(0, 0, -50), new Vector3(-42, 0, 0), new Vector3(42, 0, 0), new Vector3(0, 0, 50), new Vector3(-12, 0, -18) };
    public static readonly Vector3[] Shifts = { new Vector3(-.22f, .48f, 0), new Vector3(0, .38f, -.02f), new Vector3(0, .38f, .02f), new Vector3(.22f, .48f, 0), new Vector3(0, .46f, .06f) }; // and how far it comes up: the edge to the hand, as near as the legs reach
    static readonly string[] Parts = { "Body", "Sync", "Rig", "RigA", "RigB", "SeatB", "SeatBT", "SeatS", "SeatST", "SeatD", "SeatDT", "SeatP", "SeatPT", "SeatQ", "SeatQT", "Twin", "TwinSync", "HudBar", "HudLane", "Seat", "SeatT", "Home" };
    static readonly string[] Snow = { "Track", "TrackR", "Line", "Wake", "Wing", "Bow", "Spray", "Splash", "Scrape", "MatB", "MatS", "RigB", "Look", "LookR", "Glow", "GlowR", "Blaze", "Prop" };
    static readonly Type RB = typeof(Rigidbody), T3 = typeof(Transform), V3 = typeof(Vector3), F1 = typeof(float), Au = typeof(AudioSource), Ps = typeof(ParticleSystem);

    // --- what the ride sounds like, worked out here so that it is heard at once; the page's own sounds come a message later ---
    // Takes: how many places there are for each hit (RideBuild.Take fills them from Assets/Alpspace/Audio). Heard: the sources and the loops of the hard ground, all on AL_Ride. A test bench has none of it.
    public static readonly (string name, int many)[] Takes = { ("Land", 4), ("LandHard", 3), ("Jump", 3), ("Crash", 3), ("RailHit", 3), ("RailWood", 2) };
    public static readonly string[] Heard = new[] { "Powder", "IceS", "WindHigh", "Hits", "Pushes", "ClipSteel", "ClipWood", "ClipRock", "ChimeLow", "ChimeHigh", "Looks" };
    // one hit: never the same take twice running, a little higher or lower and louder or softer each time
    static void Hit(G g, Func<string, X> V, string source, string take, X loud, X pitch) {
        if (g.test) return; int many = Takes.First(t => t.name == take).many; X Any() => g.Get(null, typeof(UnityEngine.Random), "value");
        var i = g.Let(g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, V("At" + take) + 1f + g.F(typeof(Mathf), "Floor", new[] { F1 }, Any() * (many - 1f)), (float)many)); g.Set("At" + take, i);
        g.Put(V(source), Au, "pitch", pitch * (Any() * .08f + .96f)); g.Call(V(source), Au, "PlayOneShot", new[] { typeof(AudioClip), F1 }, g.Of(V("Me"), g.Text(take + "{0}", g.Int(i))), loud * (Any() * .3f + .86f));
    }
    // The Great Bell answers a landing. This is the one place for it: its two sources are made in tools/SpecialScene.cs (Chime), for now the cowbell at two pitches; real recordings only have to go in there.
    // The board is the big bell, the skis a small one and then a big one. It follows how loud the landing itself was (Thud) and stays under it: measured, the cowbell is 1.7 times as loud as the landing's own clip
    static void Chime(G g, Func<string, X> V, X good) {
        if (g.test) return; g.If(V("Worn") > Later + 5.5f, () => g.If(V("Worn") < Later + 7.5f, () => {
            var loud = g.Let(V("Thud") * (good * .36f + .12f)); var skis = g.Let(V("Worn") > Later + 6.5f); void Ring(string n, X after) { g.Put(V(n), Au, "volume", loud); g.Call(V(n), Au, "PlayDelayed", new[] { F1 }, after); }
            Ring("ChimeLow", g.Pick(skis, .14f, 0f)); g.If(skis, () => Ring("ChimeHigh", 0f)); }));
    }
    static void Tell(G g, string name, X v) => g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)name), v);
    // off the snow or off a rail: nothing rubs any more, at once. That gap is what makes a jump feel high
    static void Hush(G g, Func<string, X> V) { foreach (var n in g.test ? new[] { "Carve", "Grind" } : new[] { "Carve", "Grind", "Powder", "IceS" }) g.Put(V(n), Au, "volume", 0f); g.Set("Snd", 0f); }
    // which rail this is: AlpBuild and the others name its holder by the id in course.json. Edges EdgeBuild found are roofs and walls
    static string RailsOf(params string[] kinds) => "|" + string.Join("|", AlpSlope.All.Select(s => s.Dir + "course.json").Where(File.Exists).SelectMany(f => Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(f))["rails"] ?? new Newtonsoft.Json.Linq.JArray()).Where(r => kinds.Contains((string)r["kind"])).Select(r => (string)r["id"]).Distinct()) + "|";
    static void OnRail(G g, Func<string, X> V, X rt) { if (g.test) return; var S = typeof(string);
        var name = g.Let(g.Get(g.Get(rt, T3, "parent"), T3, "name")); var key = g.Let(g.F(S, "Concat", new[] { S, S, S }, new X((object)"|"), name, new X((object)"|"))); X In(string all) => g.Fn(new X((object)all), S, "Contains", new[] { S }, key);
        g.Set("Stuff", g.Pick(In(RailsOf("wood", "log", "ridge", "awning", "bone")), 1f, g.Pick(In(RailsOf("ice")), 3f, g.Pick(g.Fn(name, S, "StartsWith", new[] { S }, new X((object)"edge_")), 2f, 0f))));
        var time = g.Let(g.Get(null, typeof(Time), "time")); // a board that comes loose for a moment and is caught again knocks only once
        g.If(time - V("RailSaid") > .9f, () => { var loud = g.Let(g.Clamp(V("Air") * .2f + .22f, .22f, .6f)); g.If((V("Stuff") > .5f) & (V("Stuff") < 2.5f), () => Hit(g, V, "Hits", "RailWood", loud, 1f), () => Hit(g, V, "Hits", "RailHit", loud, g.Pick(V("Stuff") > 2.5f, 1.25f, 1f))); }); g.Set("RailSaid", time); g.Set("Snd", 1f);
    }
    // The layers under it, eighteen times a second: how fast and how hard the edge works (Edge) decides how loud, the ground which of them. Every change is eased over about a tenth of a second
    static void Layers(G g, Func<string, X> V, X speed, X dt) { if (g.test) return;
        g.Set("Snd", V("Snd") + dt); g.If(V("Snd") > .045f, () => { g.Set("Snd", 0f);
            var soft = g.Let(V("Soft")); var ice = g.Let(g.Clamp(V("Ice"), 0f, 1f)); var rail = g.Let((V("St") > 1.5f) & (V("St") < 2.5f)); var bare = g.Let((V("St") < .5f) & (soft > 2.5f) & (ice < .5f)); var edge = g.Let(g.Pick(V("St") < .5f, V("Edge"), 0f)); var deep = g.Let((soft > 1.3f) & (soft < 2.5f)); var grass = g.Let((soft > .5f) & (soft < 1.3f));
            void To(string n, X goal, float step, X pitch) { g.Put(V(n), Au, "volume", g.Mv(g.Get(V(n), Au, "volume"), goal, step)); g.Put(V(n), Au, "pitch", pitch); }
            g.If(bare, () => g.Set("Stuff", g.Pick(soft < 3.5f, 2f, 1f)));
            g.If((rail | bare) & (g.Abs(V("Stuff") - V("StuffWas")) > .5f) & (V("Stuff") < 2.5f), () => { g.Set("StuffWas", V("Stuff")); g.Put(V("Grind"), Au, "clip", g.Pick(V("Stuff") > 1.5f, V("ClipRock"), g.Pick(V("Stuff") > .5f, V("ClipWood"), V("ClipSteel")))); g.Call(V("Grind"), Au, "Play", Type.EmptyTypes); });
            To("Carve", edge * g.Pick(bare, .25f, g.Pick(deep, .3f, g.Pick(grass, .3f, 1f))) * (1f - ice * .85f), .2f, g.Lerp(.9f, 1.12f, speed / 42f));
            To("Powder", edge * g.Pick(bare, 0f, g.Pick(deep, 1.1f, g.Pick(grass, .8f, .25f))) * (1f - ice), .2f, g.Lerp(.9f, 1.1f, speed / 42f));
            To("IceS", g.Pick(rail & (V("Stuff") > 2.5f), g.Clamp(speed * .012f + .15f, 0f, .5f), g.Pick(V("Tun") > .5f, g.Clamp(speed * .007f + .05f, 0f, .34f), edge * ice)), .2f, g.Lerp(.95f, 1.1f, speed / 42f));
            To("Grind", g.Pick(rail & (V("Stuff") < 2.5f), g.Clamp(speed * .013f + .2f, 0f, .65f), g.Pick(bare, g.Clamp(speed * .022f, 0f, .5f), 0f)), .2f, g.Lerp(.85f, 1.2f, speed / 38f));
            var air = g.Let(g.Pick((V("St") > .5f) & (V("St") < 1.5f), .09f, 0f)); To("Wind", g.Clamp((speed - 5.5f) * .012f, 0f, .3f), .06f, g.Lerp(.9f, 1.1f, speed / 45f)); To("WindHigh", g.Clamp((speed - 16f) * .014f, 0f, .31f) + air * g.Clamp(speed * .1f, 0f, 1f), .06f, g.Lerp(.95f, 1.15f, speed / 45f));
        });
    }

    // --- up the ice tunnel ---
    // Its middle line is a row of empty objects WayStep metres apart (tools/practice_shape.py knots, PracticeSigns): where its floor is, and in their size how fast the wind blows there.
    // It is ridden like any other snow. The board feels the ice under itself whichever way that looks (N), the stick steers all the time, and what holds it on the wall in a bend is its own speed. Two things are
    // different: the wind that blows up the tunnel pushes, or nobody would get up there, and before the end it blows against whoever is too fast; and the air goes along, so it brakes nobody
    static readonly Newtonsoft.Json.Linq.JToken WayPlan = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText("Assets/Alpspace/Practice/places.json"))["way"]; static readonly float WayStep = (float)WayPlan["step"], WayFrom = (float)WayPlan["first"], WayEnd = (float)WayPlan["end"]; static readonly int WayMany = WayPlan["knots"].Count();
    const float Blow = 5f, BlowMost = 70f, WayRoll = 9f, WayStand = 4.5f, WayBrake = 12f; // how the wind takes hold (1/s, at most m/s2), how fast one comes out rolling on or to stop at the start, how hard it brakes before that (tools: output/ramp2/sim.py tries it)
    static X Knot(G g, Func<string, X> V, X i) => g.Get(g.Fn(V("Way"), T3, "GetChild", new[] { typeof(int) }, g.Int(i)), T3, "position");
    /** where in the tunnel one is: goes on from the place it was at a step ago. Off: whoever is no longer in it */
    static void InTunnel(G g, Func<string, X> V, X pos, X dt) {
        g.If((V("Pad") > .5f) & (V("Tun") < .5f) & (V("St") < 1.5f), () => { // in at the mouth: the first of the way is straight
            var a = g.Let(Knot(g, V, 0f)); var d = g.Let(g.Norm(g.VSub(Knot(g, V, 2f), a))); var off = g.Let(g.VSub(pos, a)); var s = g.Let(g.Dot(off, d) + WayFrom);
            g.If((s > -3f) & (s < 12f) & (g.Len(g.Flat(off, d)) < 14f), () => { g.Set("Tun", 1f); g.Set("WayS", s); g.Set("Press", 9.8f); g.Set("Stuck", 0f); g.Tell(new X((object)"in:0")); g.Call(V("Burst"), Ps, "Clear", Type.EmptyTypes); }); // no powder in the ice, not even what flew along from the landing
        });
        g.If(V("Tun") > .5f, () => {
            var q0 = g.Let((V("WayS") - WayFrom) / WayStep); var i = g.Let(g.Clamp(g.F(typeof(Mathf), "Floor", new[] { F1 }, q0), 1f, WayMany - 3f)); var u = g.Let(q0 - i);
            var a = g.Let(Knot(g, V, i - 1f)); var b = g.Let(Knot(g, V, i)); var c = g.Let(Knot(g, V, i + 1f)); var d = g.Let(Knot(g, V, i + 2f));
            var k1 = g.Let(g.VSub(c, a)); var k2 = g.Let(g.VAdd(k1, g.VMul(g.VSub(a, b), 2f))); var k3 = g.Let(g.VAdd(g.VMul(g.VSub(b, c), 3f), g.VSub(d, a))); // a curve whose bend never jumps
            var at = g.Let(g.VAdd(g.VMul(g.VAdd(a, g.VMul(b, 4f), c), 1f / 6f), g.VMul(g.VAdd(k1, g.VMul(g.VAdd(k2, g.VMul(k3, u / 3f)), u)), u * .5f))); var ahead = g.Let(g.Norm(g.VAdd(k1, g.VMul(g.VAdd(g.VMul(k2, 2f), g.VMul(k3, u)), u))));
            var off = g.Let(g.VSub(pos, at)); var s = g.Let(V("WayS") + g.Dot(off, ahead)); g.Set("WayS", s); g.Set("WayT", ahead); var v = g.Let(g.Dot(V("Vel"), ahead));
            g.Set("WayE", g.Norm(g.VAdd(new Vector3(0, 9.8f, 0), g.VMul(g.VAdd(k2, g.VMul(k3, u)), v * v / (WayStep * WayStep))))); // which way one's weight and the bend together press, turned round
            X Size(X n) => g.Get(g.Get(g.Fn(V("Way"), T3, "GetChild", new[] { typeof(int) }, g.Int(n)), T3, "localScale"), V3, "x"); var end = g.Let(g.Pick(V("Flow") > .5f, WayRoll, WayStand));
            g.Set("WayW", g.F(typeof(Mathf), "Min", new[] { F1, F1 }, g.Lerp(Size(i), Size(i + 1f), u), g.F(typeof(Mathf), "Sqrt", new[] { F1 }, end * end + g.Clamp(WayEnd - 9f - s, 0f, 999f) * (2f * WayBrake))));
            var way = g.Let(g.Norm(g.Turn(V("Hill"), g.Norm(g.Flat(ahead, Vector3.up)), dt * 8f))); g.Set("Hill", way); g.Set("HillF", way);
            g.If((s > WayEnd) | (g.Len(g.Flat(off, ahead)) > 16f), () => { g.Set("Tun", 0f); g.Set("Hill", Vector3.forward); g.Set("HillF", Vector3.forward); g.Tell(g.Text("there:{0}", g.Int(g.Pick(s > WayEnd, 0f, 1f)))); });
        });
    }

    public static FlowGraph Build(bool test = false) { // the test bench has everything on one object, and nobody to run into
        const string id = "Ride"; var g = new G { vars = Vars.ToDictionary(k => k.Key, k => k.Value), test = test }; g.vars["Msg"] = ""; if (!test) foreach (var n in Heard.Concat(Takes.SelectMany(t => Enumerable.Range(0, t.many).Select(i => t.name + i)))) { g.vars[n] = null; g.refs.Add(n); } foreach (var k in Vars) if (k.Value == null && (test || (k.Key != "Board" && !Parts.Contains(k.Key)))) g.refs.Add(k.Key); foreach (var k in g.vars) if (!g.refs.Contains(k.Key)) g.g.variables.Set(k.Key, k.Value); X V(string n) => g.V(n);
        void Zero(params string[] names) { foreach (var n in names) g.Set(n, 0f); }

        // --- what the page says ---
        X Its(X i) => g.Fn(V("Boards"), T3, "GetChild", new[] { typeof(int) }, g.Int(i)); // the boards are its first children (RideBuild.First)
        if (!test) {
            // somebody took this board, or gave it back: switched on it is sent round the room, by whoever rides it, and drawn
            g.Hear("Boards:on", v => { var it = g.Let(g.Get(Its(v), T3, "gameObject")); Clean(it); g.Call(it, typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)true)); });
            // what the last run ended on goes with it: the lake under a board stayed for its next run on snow, and a splash cut short by switching the board off hung there for good
            void Clean(X it) { g.SetOf(it, "StuntT", 1f); g.SetOf(it, "Soft", 0f); g.SetOf(it, "Ice", 0f); g.SetOf(it, "Grab", 0f); g.Call(g.Get(g.Of(it, "Splash"), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)false)); }
            g.Hear("Boards:off", v => g.If(!((g.Abs(V("Own") - v) < .5f) & (V("Riding") + V("Guest") > .5f)), () => { var it = g.Let(g.Get(Its(v), T3, "gameObject")); g.SetOf(it, "Local", 0f); Clean(it); g.Call(it, typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)false)); }));
            g.Hear("Boards:many", v => g.Set("Many", g.Clamp(v, 1f, (float)Slots))); // how many of them, from the first, are to be looked at
            g.Hear(id + ":board", v => g.If(V("Riding") + V("Guest") < .5f, () => {
                var it = g.Let(g.Get(Its(v), T3, "gameObject")); g.Set("Own", v); g.Set("Board", it); foreach (var n in Parts) g.Set(n, g.Of(it, n));
                g.Call(it, typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)true)); g.Set("Near", -1f); g.Set("NearD", 99f); g.Set("Scan", 0f);
            }));
        }
        g.Hear(id + ":hill", v => { var a = g.Let(v * Mathf.Deg2Rad); g.Set("Hill", g.F(V3, ".ctor", new[] { F1, F1, F1 }, g.F(typeof(Mathf), "Sin", new[] { F1 }, a), 0f, g.F(typeof(Mathf), "Cos", new[] { F1 }, a))); g.Set("HillWas", V("Hill")); }); /* the runs wind: which way down is where the rider is now */ g.Hear(id + ":turn", v => g.Set("Steer", v)); g.Hear(id + ":moveY", v => g.Set("Lean", v)); 
        g.Hear(id + ":jump", v => { g.Set("JumpIn", v); g.If((v > .5f) & (V("Charge") < .02f), () => g.Set("Charge", .02f)); }); // even the shortest tap counts
        g.Hear(id + ":action", v => g.Set("BoostIn", v)); g.Hear(id + ":grab", v => g.Set("Grabbing", v)); /* 1: the grip came first, so the stick picks a grab and turns nothing (page/src/game.ts) */
        g.Hear(id + ":lane", v => g.Set("Lane", v)); g.Hear(id + ":atx", v => g.Set("AtX", v)); g.Hear(id + ":goat", v => g.Set("GoAt", v));
        g.Hear(id + ":hold", v => g.Set("Hold", v)); g.Hear(id + ":pad", v => g.Set("Pad", v)); /* on the trick ramp: one starts there from a stand, so slow is not stuck, and is set down standing */ g.Hear(id + ":calm", v => g.Set("Calm", v)); /* 1: a long flight stays as soft as it began */ g.Hear(id + ":haste", v => g.Set("Haste", g.Clamp(v, 2f, 55f))); /* how fast one is carried */ g.Hear(id + ":ease", v => g.Set("Ease", g.Clamp(v, 0f, 20f))); /* 1/s: how softly a carry turns into its way, 0 at once */ g.Hear(id + ":flow", v => g.Set("Flow", g.Clamp(v, 0f, 13f))); /* m/s one comes out with on the trick ramp, 0: standing */ g.Hear(id + ":comfort", v => g.Set("Comfort", v)); g.Hear(id + ":twod", v => g.Set("TwoD", v)); /* on a flat screen */ g.Hear(id + ":pull", v => g.Set("Pull", g.Pick(v > 1f, v, 9.8f))); /* how strongly this mountain pulls: the moon does it less */ g.Hear(id + ":gap", v => g.Set("Gap", g.Pick(v > .1f, v, Gap))); /* over nothing in sight: a crevasse carries a little, a cliff doesn't */ g.Hear(id + ":atz", v => g.Set("AtZ", v)); /* how far down the world it stands */ g.Hear(id + ":grip", v => g.Set("Grip", v)); g.Hear(id + ":ice", v => { g.Set("Ice", v); if (!test) g.SetOf(V("Board"), "Ice", v); }); g.Hear(id + ":lift", v => g.Set("Lift", v)); /* wind out of a crevasse, for whoever comes up short */ g.Hear(id + ":soft", v => { g.Set("Soft", v); if (!test) g.SetOf(V("Board"), "Soft", v); }); /* where the snow has gone: 1 grass, 2 the lake */ g.Hear(id + ":body", v => { g.Set("Body2", v); g.Set("Cal", 0f); g.Set("BSteer", 0f); g.Set("BLean", 0f); g.Set("BJump", 0f); Zero("ASteer", "ATuck", "AFlip", "ArmT", "Armed"); });
        g.Hear(id + ":toy", v => g.If((V("St") > .5f) & (V("St") < 1.5f), () => { // the board leaves the feet and comes back to them: Toys has the ways
            g.Set("Toy", v); g.Set("ToyT", 0f); for (int i = 0; i < Toys.Length; i++) { var (move, turn, how) = Toys[i]; g.If(g.Abs(v - (float)(i + 1)) < .5f, () => { g.Set("ToyM", move); g.Set("ToyR", turn); g.Set("ToyO", how); }); }
        }));
        g.Hear(id + ":act", v => { g.Set("ActTo", v); g.Set("ActT", 0f); }); // what the riders of a sled do in the air, 0: back on it. The page says it to all three
        g.Hear(id + ":hand", v => { // a grip closed: where is that hand on the board, in centimetres
            var at = g.Let(g.Fn(V("RigB"), T3, "InverseTransformPoint", new[] { V3 }, g.Get(g.Pick(v > .5f, V("HandR"), V("HandL")), T3, "position")));
            g.Tell(g.Text("hand:{0}:{1}:{2}", g.Int(g.Get(at, V3, "x") * 100f), g.Int(g.Get(at, V3, "y") * 100f), g.Int(g.Get(at, V3, "z") * 100f)));
        });
        // Grabs. In a headset five places around the rider take one: a hand in one shows its marker, and a grip closed there takes it (asked by the page). 1 left edge, 2 nose, 3 tail, 4 right edge, 5 between the feet
        X Ring(X rings, X k) => g.Let(g.Fn(rings, T3, "GetChild", new[] { typeof(int) }, k));
        X Near(X rings, X at, int k) { var d = g.Let(g.VSub(at, g.Get(Ring(rings, new X((object)k)), T3, "localPosition"))); return g.Len(g.F(V3, ".ctor", new[] { F1, F1, F1 }, g.Get(d, V3, "x"), g.Get(d, V3, "y") * .4f, g.Get(d, V3, "z"))) < .24f; } // tall places: a hand a little high or low is in
        X InZone(X rings, string side, int k) => Near(rings, g.Fn(rings, T3, "InverseTransformPoint", new[] { V3 }, g.Get(V(side), T3, "position")), k);
        g.Hear(id + ":reach", v => { var rings = g.Let(g.Get(V("Handles"), typeof(GameObject), "transform")); var side = g.Pick(v > .5f, V("HandR"), V("HandL")); var at = g.Let(g.Fn(rings, T3, "InverseTransformPoint", new[] { V3 }, g.Get(side, T3, "position")));
            var air = g.Let((V("Riding") > .5f) & (V("St") > .5f) & (V("St") < 1.5f) & (V("UOn") < .5f) & (V("Toy") < .5f) & (V("Sled") < .5f));
            for (int i = 0; i < 4; i++) { int k = i; g.If(air & Near(rings, at, k), () => g.Tell(g.Text("reach:{0}:{1}", g.Int(k + 1), g.Int(g.Pick(v > .5f, 1f, 0f))))); }
            g.If(air & !(Near(rings, at, 0) | Near(rings, at, 1) | Near(rings, at, 2) | Near(rings, at, 3)), () => g.Tell(g.Text("reach:{0}:{1}", g.Int(5), g.Int(g.Pick(v > .5f, 1f, 0f))))); // in no ring: the plain grab, which has none
        });
        g.Hear(id + ":take", v => g.Set("GK", v)); // the grab the legs are to show, 0: none
        // The wind tunnel behind the terrace: the board hangs where its home is, in the air, for as long as one likes, and every trick works. There the four places can be
        // taken in the hand and put where they belong: drag 0 or 1 that hand takes the nearest, 2 or 3 it lets go. The page keeps them and sets them again (ringx, y, z in metres, then ringput)
        g.Hear(id + ":fan", v => { g.Set("Fan", v); g.If(v > .5f, () => g.Set("St", 1f)); });
        g.Hear(id + ":fanset", v => { g.Set("FanSet", v); g.Set("Drag", 0f); g.Set("GK", 0f); });
        g.Hear(id + ":ringx", v => g.Set("RX", v)); g.Hear(id + ":ringy", v => g.Set("RY", v)); g.Hear(id + ":ringz", v => g.Set("RZ", v));
        g.Hear(id + ":ringput", v => { var rings = g.Let(g.Get(V("Handles"), typeof(GameObject), "transform")); g.Put(Ring(rings, g.Int(v)), T3, "localPosition", g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("RX"), V("RY"), V("RZ"))); });
        g.Hear(id + ":drag", v => { var rings = g.Let(g.Get(V("Handles"), typeof(GameObject), "transform")); g.If(v < 1.5f, () => { var at = g.Let(g.Fn(rings, T3, "InverseTransformPoint", new[] { V3 }, g.Get(g.Pick(v > .5f, V("HandR"), V("HandL")), T3, "position")));
                g.If(V("Drag") < .5f, () => { for (int i = 0; i < 4; i++) { int k = i; g.If((V("Drag") < .5f) & (g.Len(g.VSub(at, g.Get(Ring(rings, new X((object)k)), T3, "localPosition"))) < .28f), () => { g.Set("Drag", (float)(k + 1)); g.Set("DragHand", v); }); } });
            }, () => g.If((V("Drag") > .5f) & (g.Abs(V("DragHand") - (v - 2f)) < .5f), () => { var p = g.Let(g.Get(Ring(rings, g.Int(V("Drag") - 1f)), T3, "localPosition")); g.Tell(g.Text("ringk:{0}", g.Int(V("Drag") - 1f))); g.Tell(g.Text("ringat:{0}:{1}:{2}", g.Int(g.Get(p, V3, "x") * 100f), g.Int(g.Get(p, V3, "y") * 100f), g.Int(g.Get(p, V3, "z") * 100f))); g.Set("Drag", 0f); })); });
        void Gauge(X v) => g.Put(V("HudBar"), T3, "localPosition", g.Pick(IsSpecial(v), g.Of(V("Looks"), g.Text("y{0}", g.Int(v))), Vector3.down * .85f));
        if (!test) g.Hear("Look:new", v => g.If((V("Own") > -.5f) & (V("Worn") > (float)Later - .5f), () => Gauge(V("Worn")))); // its file came while it was ridden: until now the level lay as on the stand-in's deck
        g.Hear(id + ":gear", v => { // each kind has its own way to stand; how it looks is the board's own affair (Board)
            g.Set("Skis", g.Pick(TwoRails(g, v), 1f, 0f)); g.Set("Sled", g.Pick(IsSled(v), 1f, 0f)); if (!test) { g.Set("Worn", v); Gauge(v); /* a special stands higher, and its boost level with it */ } for (int i = 0; i < 2; i++) g.Call(g.Get(g.Fn(V("HudBar"), T3, "GetChild", new[] { typeof(int) }, new X((object)i)), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, i == 0 ? V("Skis") < .5f : (V("Skis") > .5f) & (V("Sled") < .5f));
            g.If(V("Riding") < .5f, () => { g.Set("Seat", g.Pick(V("Sled") > .5f, V("SeatD"), g.Pick(V("Skis") > .5f, V("SeatS"), V("SeatB")))); g.Set("SeatT", g.Pick(V("Sled") > .5f, V("SeatDT"), g.Pick(V("Skis") > .5f, V("SeatST"), V("SeatBT")))); });
        });
        // what a special under one's own feet shows of the ride: every one of them reads these numbers, there is only ever one ride of one's own (output of tools/SpecialBuild.cs: _Own)
        if (!test) g.Hear("Own:hit", v => { Tell(g, "_AlpOwnHit", v); Tell(g, "_AlpOwnLand", g.Get(null, typeof(Time), "time")); Chime(g, V, v); });
        g.Hear(id + ":px", v => g.Set("PushX", v)); g.Hear(id + ":pz", v => g.Set("PushZ", v)); g.Hear(id + ":push", v => g.Set("Pushed", 1f)); /* a friend ran into this rider, on their own screen */ g.Hear(id + ":blow", v => { g.Set("Pushed", 2f); g.Set("Slow", g.Clamp(v, 0f, .7f)); }); /* something big an act set loose did (page: hazard.ts): px and pz say which way, whether or not anybody is near; how much of the speed it takes */ g.Hear(id + ":top", v => g.Set("Top", v));
        g.Hear(id + ":count", v => g.Set("Count", v)); g.Hear(id + ":endless", v => g.Set("Endless", v)); // specials in this run, and a boost that costs nothing
        // a special begins: whatever was turning goes straight home, and it takes over until its time is up. 0: called off, a crash or a carry
        g.Hear(id + ":uber", v => g.If((v > .5f) & (V("Riding") > .5f) & (V("St") > .5f) & (V("St") < 1.5f) & (V("UOn") < .5f), () => {
            g.Set("Uber", v); g.Set("UTurn", g.Of(V("Me"), g.Text("ut{0}", g.Int(v)))); g.Set("UL", g.Of(V("Me"), g.Text("ul{0}", g.Int(v)))); foreach (var n in new[] { "Spin", "Flip", "Roll" }) g.Set(n, Whole(n));
            g.Set("UK", g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, g.Round(V("Body3") / 360f) * 360f, V("Spin"))); Zero("UT", "UP", "UA", "ULoose", "SpinV", "FlipV", "RollV", "Across"); g.Set("UStick", 1f); g.Set("UOn", 1f);
            if (!test) { g.SetOf(V("Board"), "Stunt", v); g.SetOf(V("Board"), "StuntT", 0f); }
        }, () => g.If(v < .5f, () => g.Set("UT", 99f))));
        g.Hear(id + ":boost", v => { g.Set("Boost", g.Clamp(V("Boost") + v, 0f, 1f)); g.If(v > 0f, () => { g.Set("Fills", .4f); g.Set("Came", 1f); }); }); /* the gauge shows that something comes in */ g.Hear(id + ":assist", v => g.Set("Assist", g.Clamp(v, 0f, 1f))); /* help for whoever is far behind in a race (page: game.ts) */ g.Hear(id + ":haul", v => g.Set("Haul", g.Clamp(v, 0f, 37f))); /* a rocket, a rope or a kite draws them along: on above 0 */
        g.Hear(id + ":x", v => g.Set("ToX", v)); g.Hear(id + ":y", v => g.Set("ToY", v)); g.Hear(id + ":z", v => g.Set("ToZ", v));
        g.Hear(id + ":yaw", v => { var a = g.Let(v * Mathf.Deg2Rad); g.Set("ToW", g.F(V3, ".ctor", new[] { F1, F1, F1 }, g.F(typeof(Mathf), "Sin", new[] { F1 }, a), 0f, g.F(typeof(Mathf), "Cos", new[] { F1 }, a))); }); // which way it goes on from there
        g.Hear(id + ":goto", v => { // carried there, never jumped: a rider is thrown off a mount that teleports
            g.If(V("Tun") > .5f, () => { g.Set("Tun", 0f); g.Set("Hill", V("HillWas")); g.Set("HillF", V("HillWas")); }); // called out of the tunnel: down is where the page last said, not where the ice was heading, or the next run pulls to one side
            g.Set("To", g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("ToX"), V("ToY"), V("ToZ"))); g.Set("St", 3f); g.Set("Stuck", 0f); Zero("Charge", "Spin", "SpinV", "Flip", "FlipV", "Roll", "RollV", "Down", "UOn", "UStick", "Lift");
            g.Put(V("Body"), RB, "detectCollisions", false);
        });
        // The body and its twin always change hands together. A rider's arms hang on springs from their own body, which is locked to this one, so
        // every turn of this body shakes them (1.4 cm a frame). It never turns: only the picture does, and the twin, which carries nobody, sends that picture's turn to the others.
        void Mine() { foreach (var n in new[] { "Sync", "TwinSync" }) g.Call(V(n), typeof(BSSyncedObject), "_TakeOwnership", Type.EmptyTypes); }
        g.Hear(id + ":claim", v => g.If(!g.Fn(V("Sync"), typeof(BSSyncedObject), "_DoIOwn", Type.EmptyTypes), Mine));
        // The player's own body hangs a walking ball (layer 23) 1.3 m under a rider's hips: in the snow it drags, spins up and throws both of them.
        // So while riding, the board alone touches the mountain. The app puts the pairs back when the world unloads.
        // The slope lies on a layer the app does not count as ground: over ground it puts that ball back under the rider at every step while the ball's fall
        // goes on gathering speed, and the first long jump, with no ground in reach, then ends in a blow of over 20 m/s. The hands (24) bump into layers 13 and 14, so they are let through too.
        // Another rider is a copy here that nothing can push, a moment behind the real one: for the physics engine a post. So the engine lets boards through each
        // other, and the graph itself works out the knock between two riders of the same weight (Others, below).
        void Body(bool off) { foreach (var (part, layer) in new[] { (23, 0), (23, RideLayer), (23, SlopeLayer), (24, RideLayer), (24, SlopeLayer), (RideLayer, RideLayer) }) g.Call(null, typeof(Physics), "IgnoreLayerCollision", new[] { typeof(int), typeof(int), typeof(bool) }, new X((object)part), new X((object)layer), new X((object)off)); }
        void Straight() { foreach (var part in new[] { "Rig", "RigA", "RigB", "Twin" }) g.Put(V(part), T3, "localEulerAngles", Vector3.zero); foreach (var part in new[] { "RigA", "RigB", "Twin", "SeatBT", "SeatST" }) g.Put(V(part), T3, "localPosition", Vector3.zero); g.Set("Toy", 0f); }
        // The feet stay in the bindings while the board turns under the rider: hips and legs go round with it, the view doesn't. A seat hands its pose on in every picture only
        // while it plays an animation (RideBuild.Live), and TwistB and TwistS are seats nobody sits on that know the pose for every way the board can point
        void Legs(X deg) { g.Set("TwistAt", deg); g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(g.Pick(V("Skis") > .5f, V("TwistS"), V("TwistB")), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, deg, 360f) / 36f)); }
        void Stay() { foreach (var part in new[] { "SeatBT", "SeatST" }) g.Put(V(part), T3, "position", g.Get(V("RigA"), T3, "position")); } // the seats hang on the board: when it flies off on its own, whoever sits there stays
        // The app stands a seated player against gravity (Comfort > Gravity Tilting, on for everyone unless switched off). So turning gravity turns the whole view:
        // that is how a flip with the grip held goes right round. Nothing in this world falls by it while it is turned, and it is put back with the board level.
        void Level() { g.Put(null, typeof(Physics), "gravity", new Vector3(0, -9.81f, 0)); g.Set("Tilted", 0f); g.Set("UpSet", Vector3.up); }
        g.Hear(id + ":ride", v => {
            g.If(v > .5f, () => {
                Mine();
                Body(true);
                Zero("GK", "GSeen", "Grabbing", "Steer", "Lean", "JumpIn", "BoostIn", "Charge", "ThrowT", "Spin", "SpinV", "Flip", "FlipV", "Down", "Slip", "UOn", "UStick", "Bank", "Cal", "BSteer", "BLean", "BJump", "Rise", "Nv", "StickS", "PFlip", "PBank", "PSpin", "Roll", "RollV", "PRoll", "Grip", "Ice", "Soft", "Across", "Fire", "Slow", "Safe", "Owed", "Blind", "NoTilt", "DFlip", "DRoll", "Nudge", "Behind", "Toy", "ASteer", "ATuck", "AFlip", "ArmT", "Armed", "Flaps", "FDir", "PoseN", "Wound", "Body3", "Whirl", "Act", "ActTo", "ActW", "Wheel", "ActU", "Tun", "Fan", "FanSet", "Drag"); g.Set("UP", 1f); foreach (var part in new[] { "RigB", "SeatBT", "SeatST" }) g.Put(V(part), T3, "localPosition", Vector3.zero); Level(); g.Set("Probe", .5f); g.Set("Pose", g.Get(V("Home"), T3, "rotation")); g.Set("Vel", Vector3.zero); g.Set("Corr", Vector3.zero); g.Set("St", 1f); g.Set("N", Vector3.up); g.Set("Jumped", 0f);
                g.Set("F", g.Get(V("Home"), T3, "forward")); foreach (var n in new[] { "View", "FS", "VF" }) g.Set(n, V("F")); g.Set("VUp", Vector3.up); g.Set("QWas", V("Pose")); g.Set("VT", g.Get(null, typeof(Time), "realtimeSinceStartup"));
                g.Put(V("Body"), RB, "isKinematic", false); g.Put(V("Body"), RB, "detectCollisions", true); g.Put(V("Body"), RB, "maxDepenetrationVelocity", 5f); g.Put(V("Body"), RB, "maxLinearVelocity", 64f); // a rock the board is pushed into must not fire the rider away
                g.Set("SeatAt", g.Pick(V("Sled") > .5f, new X((object)Places[0].at), new X((object)Vector3.zero))); g.Set("SeatUp", Places[0].up); g.Set("SeatU9", Lifts(9, 0)); g.Set("SeatU10", Lifts(10, 0)); g.Set("ActS", V("ActD")); g.Put(V("SeatT"), T3, "localPosition", V("SeatAt"));
                g.Put(V("SeatT"), T3, "localEulerAngles", Vector3.zero); // bolted to the board: the legs go wherever it goes, the view only turns with it
                g.Put(V("Fx"), T3, "position", g.Get(V("Home"), T3, "position"));
                if (!test) g.If(V("Sled") < .5f, () => Legs(0f));
                g.Call(V("Burst"), Ps, "Emit", new[] { typeof(int) }, new X((object)16)); // powder flies as the feet come down
                g.Call(V("Seat"), typeof(BSSeat), "_Sit", Type.EmptyTypes); g.Set("Riding", 1f); if (!test) { foreach (var n in new[] { "Soft", "Ice" }) g.SetOf(V("Board"), n, 0f); g.SetOf(V("Board"), "Local", 1f); g.SetOf(V("Board"), "Aboard", 1f); } /* the meter on the deck stays off: the one on the snow in front is the boost meter */ foreach (var gauge in new[] { "HudLane" }) g.Call(g.Get(V(gauge), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)true));
            }, () => g.If(V("Own") > -.5f, () => {
                g.Set("Riding", 0f); g.Set("UP", 1f); if (!test) { g.SetOf(V("Board"), "Local", 0f); g.SetOf(V("Board"), "Aboard", 0f); } foreach (var gauge in new[] { "HudBar", "HudLane" }) g.Call(g.Get(V(gauge), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)false)); Level(); Body(false); Straight(); g.If(V("Sled") > .5f, Seated); g.Call(V("Seat"), typeof(BSSeat), "_Stand", Type.EmptyTypes); Zero("GK", "GSeen", "Grabbing", "Steer", "Lean", "JumpIn", "BoostIn", "Assist", "Haul");
                g.Put(V("Body"), RB, "linearVelocity", Vector3.zero); g.Put(V("Wind"), Au, "volume", 0f); if (!test) g.Put(V("WindHigh"), Au, "volume", 0f); Hush(g, V);
            }));
        });
        // everybody sits on the sled again, as if nothing had been
        void Seated() { g.If(V("ActW") > .0001f, () => g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(V("ActS"), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, 0f))); Zero("Act", "ActTo", "ActW", "Wheel"); foreach (var (seat, _, at, _) in Places) { g.Put(V(seat + "T"), T3, "localPosition", at); g.Put(V(seat + "T"), T3, "localEulerAngles", Vector3.zero); } }
        // along on a friend's sled: 1 on the bench, 2 standing on the runners, 0 off it. The view is theirs, and it goes round in a flip the way the driver's does
        g.Hear(id + ":guest", v => g.If(V("Riding") < .5f, () => g.If(v > .5f, () => { Body(true); Seated(); Level();
            for (int i = 1; i < 3; i++) { var (seat, act, at, up) = Places[i]; g.If(g.Abs(v - (float)i) < .5f, () => { g.Set("Seat", V(seat)); g.Set("SeatT", V(seat + "T")); g.Set("ActS", V(act)); g.Set("SeatAt", at); g.Set("SeatUp", up); g.Set("SeatU9", Lifts(9, i)); g.Set("SeatU10", Lifts(10, i)); }); } g.Set("ActU", 0f); if (!test) g.SetOf(V("Board"), "Aboard", 1f);
            Zero("AirT", "Held", "Nudge", "Behind", "Blind", "NoTilt", "Body3"); g.Set("Probe", .5f); g.Set("VUp", Vector3.up); g.Set("UpTo", Vector3.up); g.Set("Base", g.Get(V("RigB"), T3, "up")); g.Set("GWas", g.Get(V("RigA"), T3, "position")); var fwd = g.Let(g.Norm(g.Flat(g.Get(V("RigB"), T3, "forward"), Vector3.up))); foreach (var n in new[] { "FS", "VF", "View" }) g.Set(n, fwd);
            g.Set("QWas", g.Get(V("SeatT"), T3, "rotation")); g.Set("VT", g.Get(null, typeof(Time), "realtimeSinceStartup")); g.Call(V("Seat"), typeof(BSSeat), "_Sit", Type.EmptyTypes); g.Set("Guest", 1f);
        }, () => g.If(V("Guest") > .5f, () => { g.Set("Guest", 0f); if (!test) g.SetOf(V("Board"), "Aboard", 0f); Level(); Seated(); g.Call(V("Seat"), typeof(BSSeat), "_Stand", Type.EmptyTypes); Body(false); }))));
        g.Hear(id + ":home", v => g.If(V("Riding") < .5f, () => {
            Mine(); g.Put(V("Body"), RB, "isKinematic", true); Straight();
            g.Put(V("Body"), RB, "position", g.Get(V("Home"), T3, "position")); g.Put(V("Body"), RB, "rotation", g.Get(V("Home"), T3, "rotation"));
        }));
        // is this board mine by now, and how far from its place does it stand, in decimetres. The page lets nobody sit down before (game.ts, fetched)
        g.Hear(id + ":where", v => g.Tell(g.Text("where:{0}:{1}", g.Int(g.Pick(g.Fn(V("Sync"), typeof(BSSyncedObject), "_DoIOwn", Type.EmptyTypes), 1f, 0f)), g.Int(g.Len(g.VSub(g.Get(V("Body"), RB, "position"), g.Get(V("Home"), T3, "position"))) * 10f))));

        // The seat is jointed to the rider's own body, so a pose that snaps throws them (up to 12,000 km/h). Every turn below is a limited one,
        // and leaving the snow never resets a spin that is still unwinding.
        // a whole turn taken off the angle comes off the drawn one too, or the board would unwind it on the snow
        Func<X> dtNow = null;
        void Wrap(string n) { var to = g.Let(g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, 0f, V(n))); g.Set("P" + n, V("P" + n) + to - V(n)); g.Set(n, to); if (n == "Spin") g.Set("Body3", V("Body3") + g.Round((to - V("Body3")) / 360f) * 360f); }
        void Off() { g.Set("SpinAt", g.Pick(V("Across") > .5f, 0f, V("Spin"))); /* off a rail the board stands crosswise: turning it straight again is no trick */ g.Set("FlipAt", V("Flip")); g.Set("RollAt", V("Roll")); }
        void Rolled() => g.If(g.Abs(V("Roll") - V("RollAt")) > 90f, () => g.Tell(g.Text("roll:{0}", g.Int(V("Roll") - V("RollAt"))))); // said just before the landing it belongs to
        X Whole(string n) => n == "Spin" ? g.Pick(V("Sled") > .5f, g.Round(V(n) / 360f + g.Clamp(V(n), -1f, 1f) * .15f) * 360f, g.Round(V(n) / 180f + g.Clamp(V(n), -1f, 1f) * .15f) * 180f) : g.Round(V(n) / 360f + g.Clamp(V(n), -1f, 1f) * .1f) * 360f; // the straight landing ahead, a little sooner than halfway. A board rides backwards as well, a sled does not
        X Home(string n, float top) { var to = g.Let(Whole(n)); return g.Mv(V(n), to, dtNow() * g.Clamp(g.Abs(to - V(n)) * 6f, 50f, top)); }

        // --- the ride itself ---
        // GO: every board lets go by itself once the clock all players share (the SDK's, set right by the multiplayer server) has come to that moment. Turns of 10,500 s, as in page/src/together.ts:
        // in those a number of a graph is good to a thousandth of a second. A moment long over (a message from the last race) lets nobody go
        X RoomNow() => g.F(typeof(SyncedClock), "Phase01", new[] { typeof(double) }, new X((object)10500.0)) * 10500f;
        g.Each<FixedUpdate>(() => g.If(V("Riding") > .5f, () => {
            g.If((V("Lane") > .5f) & (V("GoAt") > -.5f) & (V("Hold") > .5f), () => { var over = g.Let(g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, RoomNow() - V("GoAt"), 10500f)); g.If(over < 60f, () => { g.Set("Hold", 0f); g.Set("Lane", 0f); g.Set("GoAt", -1f); }); });
            g.Set("Acc", V("Acc") + g.Get(null, typeof(Time), "fixedDeltaTime"));
            g.If(V("Acc") > .0175f, () => { // at most 55 steps a second, whatever rate the app runs its physics at
            var body = g.Let(V("Body"));
            var dt = g.Let(V("Acc")); g.Set("Acc", 0f); dtNow = () => dt;
            var pos = g.Let(g.Get(body, RB, "position"));
            var was = g.Let(V("Vel"));
            g.If(V("Halved") > .5f, () => { g.Set("Halved", 0f); g.Put(body, RB, "linearVelocity", g.VAdd(g.Get(body, RB, "linearVelocity"), V("Half"))); }); /* the app's steps follow the headset's frame rate, so after a slow frame this one may come before the other half did */ g.Set("Vel", g.VSub(g.Get(body, RB, "linearVelocity"), V("Corr"))); g.Set("Corr", Vector3.zero);
            g.Set("NoGround", V("NoGround") - dt); g.Set("RailCool", V("RailCool") - dt); g.Set("Down", V("Down") - dt);
            g.If(V("St") > 2.5f, () => {
                var way = g.Let(g.VSub(V("To"), pos)); var far = g.Let(g.Len(way));
                g.Set("N", g.Norm(g.Turn(V("N"), Vector3.up, dt * 5f)));
                g.If(V("Pad") > .5f, () => g.Set("F", g.Turn(V("F"), V("ToW"), dt * .8f))); /* round to where the next run goes, slowly */
                g.If(far < g.Pick((V("Flow") > .5f) & (V("Pad") > .5f), 1.7f, 1.2f), () => { g.Set("St", 1f); g.Set("Haste", 55f); g.Set("HillF", V("Hill")); g.Set("F", V("ToW")); g.Set("Vel", g.VMul(V("ToW"), g.Pick(V("Pad") > .5f, V("Flow"), 13f))); /* already rolling: nobody starts again from nothing */ g.Set("Jumped", 0f); g.Set("Air", 0f); g.Put(body, RB, "detectCollisions", true); g.Tell(g.Text("there:{0}", g.Int(far))); },
                    () => { var vel = g.Let(V("Vel")); g.Set("Vel", g.VAdd(vel, g.VMul(g.VSub(g.VMul(g.Norm(way), g.Clamp(far * 3f, 2f, V("Haste"))), vel), g.Pick(V("Ease") > .5f, g.Clamp(V("Ease") * dt, 0f, 1f), 1f)))); });
            }, () => {
                InTunnel(g, V, pos, dt); var tun = g.Let(V("Tun") > .5f);
                var bump = g.Let(g.Len(g.VSub(V("Vel"), was)));
                // leaning on a rock or in a corner: remember which way is out, and after half a second push off that way. Only if that fails does the page carry the rider on
                g.If((bump > .4f) & (bump < 12.1f) & (V("St") < 1.5f), () => g.Set("Wall", g.Norm(g.Flat(g.VAdd(g.VMul(V("Wall"), .7f), g.VMul(g.Norm(g.VSub(V("Vel"), was)), .3f)), Vector3.up))));
                g.Set("Shoved", V("Shoved") - dt); g.Set("Safe", V("Safe") - dt);
                var caught = (V("St") > 1.5f) & (V("RailT") > .4f) & (g.Len(g.Get(body, RB, "linearVelocity")) < 1.5f); // a rail that runs into a wall: on a rail Vel never says so
                g.If(((V("Stuck") > .5f) | caught) & (V("Shoved") < 0f) & (V("Lean") > -.4f), () => { g.Set("Shoved", 1.2f); var over = g.Let(g.Cross(Vector3.up, V("Hill"))); var away = g.Let(g.Norm(g.VAdd(g.VMul(over, g.Pick(g.Dot(V("Wall"), over) > 0f, 1f, -1f)), g.VMul(V("Hill"), g.F(typeof(Mathf), "Max", new[] { F1, F1 }, g.Dot(V("Wall"), V("Hill")), .35f))))); /* to the free side, never back up the hill */ g.Set("Vel", g.VAdd(g.VMul(away, 7.5f), new Vector3(0, 5.5f, 0))); g.Set("F", away); g.If(V("St") > 1.5f, () => { Hush(g, V); Off(); }); g.Set("St", 1f); g.Set("NoGround", .16f); g.Set("RailCool", 1f); Zero("Air", "Jumped", "Down"); });
                g.If((bump > 12f) & (V("Down") < 0f) & (V("St") < 1.5f), () => { var off = g.Let(g.Norm(g.VSub(V("Vel"), was)));
                    // pushed up by the snow: a fast landing, or a dip taken at speed. Never a crash: slide on along the ground and keep most of the speed
                    g.If((g.Get(off, V3, "y") > .25f) | tun, () => { var slide = g.Let(g.Flat(was, off)); g.Set("Vel", g.VMul(g.Norm(slide), g.Lerp(g.Len(slide), g.Len(was), .4f))); g.If(!tun, () => g.Call(V("Burst"), Ps, "Emit", new[] { typeof(int) }, new X((object)14))); }, () => {
                    g.If(g.Abs(g.Get(off, V3, "y")) < .6f, () => { // a wall: glance off along it, never nose into it and crawl. Brushing past costs a little speed, only straight into it is a crash
                        var along = g.Let(g.Cross(Vector3.up, off)); g.Set("Brush", g.Abs(g.Dot(g.Norm(was), g.Norm(along)))); var on = g.Let(g.Norm(g.Flat(g.VAdd(g.Norm(g.Flat(was, off)), g.VMul(along, g.Pick(g.Dot(was, along) > 0f, .7f, -.7f)), g.VMul(off, .25f)), Vector3.up)));
                        on = g.Let(g.VAdd(on, g.VMul(V("Hill"), g.F(typeof(Mathf), "Max", new[] { F1, F1 }, .3f - g.Dot(on, V("Hill")), 0f)))); /* nobody is sent back up the hill */ g.Set("Vel", g.VMul(g.Norm(on), g.Clamp(g.Len(was) * g.F(typeof(Mathf), "Max", new[] { F1, F1 }, g.Lerp(.4f, .9f, V("Brush")), g.Pick(V("Safe") > 0f, .85f, 0f)), 8f, 30f))); g.Set("F", g.Norm(V("Vel"))); g.Set("Down", .45f);
                    }, () => { g.Set("Brush", 0f); g.Set("Down", 1.0f); g.Set("Vel", g.VAdd(g.VMul(V("Vel"), .6f), g.VMul(g.VSub(V("Vel"), was), .3f))); });
                    g.If(V("Brush") < .7f, () => { g.Tell(g.Text("hit:{0}", g.Int(bump))); Hit(g, V, "Hits", "Crash", g.Lerp(.4f, .72f, (bump - 12f) / 20f), g.Lerp(1.05f, .92f, (bump - 12f) / 20f)); }); g.Call(V("Burst"), Ps, "Emit", new[] { typeof(int) }, new X((object)40)); }); });
                g.Set("Heat", g.Mv(V("Heat"), V("Fire"), dt * g.Pick(V("Fire") > .5f, 9f, 3f))); g.Set("Bumped", V("Bumped") - dt); g.Set("Knock", Vector3.zero); if (!test) Others(g, V, body, pos, dt); Struck(g, V, Off, dt);
                g.Set("StickS", g.Mv(V("StickS"), V("Steer") * g.Lerp(.45f, 1f, g.Abs(V("Steer"))), dt * g.Pick(g.Abs(V("Steer")) < .1f, 7f, 6f)));
                var gliding = g.Let((V("Lane") > .5f) & (V("Hold") > .5f) & (V("Hold") < 1.5f)); /* on the way to the start line, and waiting on it: the board finds its way by itself */ var ground = g.Let(V("St") < .5f); var steer = g.Let(g.Pick((V("Down") > 0f) | gliding, 0f, g.Pick(ground, g.Clamp(V("StickS") + V("BSteer") + V("ASteer"), -1f, 1f), g.Pick((g.Abs(V("Steer")) < .1f) & (V("Air") > .35f) & (g.Abs(V("ASteer")) > .6f), V("ASteer"), V("Steer"))))); var lean = g.Let(g.Pick((V("Down") > 0f) | gliding, 0f, g.Pick(ground & (g.Abs(V("Lean")) < .1f), g.F(typeof(Mathf), "Max", new[] { F1, F1 }, V("BLean"), V("ATuck")), V("Lean")))); // leaning and crouching steer on the snow; the stick turns tricks, and so do arms held clearly aslant
                // the snow under the board, felt at nose, tail and both edges: one triangle's own tilt would shake everything that stands on it
                var up = g.Let(g.Pick(tun, V("N"), Vector3.up)); var below = g.Let(g.VMul(up, -1f)); /* in the tunnel the snow may be beside or above the board */ (X ok, X at) Feel(X from, X to = null) { var ray = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, from, to ?? new X((object)Vector3.down), null, 30f, new X((object)Ground), new X((object)QueryTriggerInteraction.Ignore)); var ok = g.Let(new X(ray.result)); return (ok, g.Let(g.Get(new X(ray.outputParameters.Values.First()), typeof(RaycastHit), "point"))); }
                var ahead = g.Let(g.VMul(g.Norm(g.Flat(V("F"), up)), 1.1f)); var aside = g.Let(g.VMul(g.Cross(up, ahead), .5f)); var over = g.Let(g.VAdd(pos, g.VMul(up, .5f)));
                var nose = Feel(g.VAdd(over, ahead), below); var tail = Feel(g.VSub(over, ahead), below); var right = Feel(g.VAdd(over, aside), below); var left = Feel(g.VSub(over, aside), below);
                var seen = g.Let(nose.ok & tail.ok & right.ok & left.ok);
                var hn = g.Let(g.Pick(seen, g.Norm(g.Cross(g.VSub(nose.at, tail.at), g.VSub(right.at, left.at))), Vector3.up));
                var mid = g.VMul(g.VAdd(nose.at, tail.at, right.at, left.at), .25f);
                var h = g.Let(g.Pick(seen, g.Dot(g.VSub(pos, mid), hn) - Hip, 99f));
                var vn = g.Let(g.Dot(V("Vel"), hn));

                // rails: an unseen magnet a little wider than the board
                var rail = g.Call(null, typeof(Physics), "SphereCast", new[] { V3, F1, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, g.VAdd(pos, g.VMul(V("F"), .35f), new Vector3(0, .55f, 0)), g.Pick(V("St") > .5f, .85f, .5f), Vector3.down, null, 1.5f, new X((object)(1 << RailLayer)), new X((object)QueryTriggerInteraction.Collide));
                var onRail = g.Let(new X(rail.result) & (V("RailCool") < 0f) & (V("Down") < 0f) & ((V("St") > 1.5f) | (h > .25f) | (V("St") < .5f)));
                var rt = g.Get(new X(rail.outputParameters.Values.First()), typeof(RaycastHit), "transform");
                var rf0 = g.Let(g.Pick(onRail, g.Get(rt, T3, "forward"), Vector3.forward));
                var rf = g.Let(g.VMul(rf0, g.Pick(g.Dot(rf0, V("Vel")) > 0f, 1f, -1f)));
                var take = g.Let(onRail & (V("Sled") < .5f) & (V("UOn") < .5f) & ((V("St") > 1.5f) | (g.Dot(g.Norm(V("Vel")), rf) > .72f)));

                void Pop(X force) { var strength = g.Let(force * (1f - V("Sled") * .3f)); // a jump: hold to crouch, let go to fly
                    g.Set("Vel", g.VAdd(V("Vel"), g.VMul(g.Norm(g.VAdd(hn, Vector3.up)), strength))); g.Set("St", 1f); g.Set("NoGround", .16f); g.Set("RailCool", .3f); g.Set("Jumped", 1f); Zero("Charge", "Air", "FlipV", "RollV", "ThrowT"); g.Set("SpinV", V("Wound") * 480f); Off();
                }
                void EndRail() => g.If(V("St") > 1.5f, () => { g.Tell(g.Text("grind:{0}", g.Int(V("RailT") * 100f))); g.Set("RailT", 0f); Hush(g, V); });
                // a tap is a small hop, a held button a big jump. The high one is only for plain snow, to get up on a rail: the snow a moment ahead and a moment behind has to lie in one plane with the snow
                // under the board, else this is a ramp or its lip, and those throw nobody higher than they were built for (HopKick, Kick). Off a rail or already past an edge it is the low one, too
                void Leap() { var hard = g.Let(g.Clamp((V("Charge") - .25f) / .75f, 0f, 1f)); var low = g.Let(g.Lerp(HopKick, Kick, hard));
                    g.If((V("St") < .5f) & seen, () => {
                        var flat = g.Let(g.Flat(V("Vel"), Vector3.up)); var run = g.Let(g.Get(flat, V3, "magnitude")); var way = g.Let(g.Pick(run > 1f, g.Norm(flat), g.Norm(g.Flat(V("F"), Vector3.up)))); var far = g.Let(g.Clamp(run * RampSee, 5f, 9f));
                        var base_ = g.Let(g.Get(mid, V3, "y")); var rise = g.Let(g.Dot(hn, way) / g.Get(hn, V3, "y") * far * -1f); var on = Feel(g.VAdd(over, g.VMul(way, far), new Vector3(0, 2f, 0))); var back = Feel(g.VAdd(over, g.VMul(way, far * -1f), new Vector3(0, 2f, 0)));
                        var bent = g.Let(g.F(typeof(Mathf), "Max", new[] { F1, F1 }, base_ + rise - g.Get(on.at, V3, "y"), g.Abs(g.Get(back.at, V3, "y") - (base_ - rise))) / far); var ramp = g.Let(g.Pick(on.ok & back.ok, g.Clamp(g.F(typeof(Mathf), "Max", new[] { F1, F1 }, (bent - RampFrom) / RampOver, g.Get(V("Vel"), V3, "y") * .5f), 0f, 1f), 1f));
                        Pop(g.Lerp(g.Lerp(Hop, Full, hard), low, ramp)); g.Set("ThrowV", g.Get(V("Vel"), V3, "y")); g.Set("ThrowT", (1f - ramp) * .1f); }, () => Pop(low)); }
                void Charge(Action still) => g.If((V("JumpIn") > .5f) | (V("BJump") > .5f), () => { g.Set("Charge", g.Mv(V("Charge"), 1f, dt * 1.6f)); g.Set("Wound", g.Mv(V("Wound"), g.Pick(V("Sled") > .5f, 0f, V("Steer")) * g.Clamp(V("Charge") * 2f - .2f, 0f, 1f), dt * 3.2f)); still(); }, () => g.If(V("Charge") > .01f, () => { EndRail(); g.Tell(g.Text("jump:{0}", g.Int(V("Charge") * 100f))); Hit(g, V, "Pushes", "Jump", V("Charge") * .4f + .16f, g.Lerp(1.08f, .93f, V("Charge"))); Leap(); }, still));

                g.If(take, () => {
                    g.If(V("St") < 1.5f, () => { g.Set("RailT", 0f); g.Set("St", 2f); g.Set("SpinV", 0f); g.Set("FlipV", 0f); g.Set("RollV", 0f); Rolled(); g.Tell(g.Text("rail:{0}:{1}:{2}", g.Int(g.Pick(V("Across") > .5f, 0f, V("Spin") - V("SpinAt"))), g.Int(V("Flip") - V("FlipAt")), g.Int(V("Air") * 100f))); OnRail(g, V, rt); Wrap("Spin"); Wrap("Flip"); Wrap("Roll"); g.Set("Side", g.Pick(g.Abs(V("Spin")) > 12f, g.Pick(V("Spin") > 0f, 1f, -1f), g.Pick(V("Skis") > .5f, V("Side"), -1f))); });
                    g.Set("Flip", g.Mv(V("Flip"), 0f, dt * 300f)); g.Set("Roll", g.Mv(V("Roll"), 0f, dt * 300f)); g.Set("Fire", 0f);
                    var c = g.Get(rt, T3, "position"); var foot = g.Let(g.VAdd(c, g.F(V3, "Project", new[] { V3, V3 }, g.VSub(pos, c), rf), new Vector3(0, Hip + .12f, 0)));
                    var s = g.Let(g.Clamp(g.Dot(V("Vel"), rf) - (g.Get(rf, V3, "y") * V("Pull") + .3f) * dt, 9f, 46f));
                    g.Set("RailT", V("RailT") + dt); g.Set("Vel", g.VMul(rf, s)); g.Set("Corr", g.F(V3, "ClampMagnitude", new[] { V3, F1 }, g.VMul(g.VSub(foot, pos), 11f), 9f));
                    g.Set("N", g.Norm(g.Turn(V("N"), Vector3.up, dt * 6f))); g.Set("F", g.Norm(g.Turn(V("F"), rf, dt * 8f)));
                    /* crosswise over the rail, the way it was already turning; the stick swings it round to the other side */ g.If(g.Abs(steer) > .55f, () => g.Set("Side", g.Pick(steer > 0f, 1f, -1f))); g.Set("Across", 1f); g.Set("Spin", g.Mv(V("Spin"), V("Side") * 90f, dt * 380f)); g.Set("Bank", g.Mv(V("Bank"), 0f, dt * 90f));
                    Charge(() => { });
                }, () => {
                    EndRail();
                    g.If(V("St") > 1.5f, () => { Off(); g.Set("St", 1f); g.Set("RailCool", .35f); g.Set("Jumped", 1f); g.Set("Air", 0f); g.Set("Vel", g.VAdd(V("Vel"), new Vector3(0, 2.2f, 0))); });
                    // touching down needs real contact; staying down forgives a hand's width
                    var touch = g.Let(seen & (V("NoGround") < 0f) & (V("Lift") < .5f) & g.Pick(V("St") < .5f, (h < .2f) & (vn < 3.5f), (h < .05f - vn * dt) & (vn < .6f))); // a ragged rim feels like a wall under the board: with the wind under it, it never holds
                    // high up on the tunnel's wall only speed holds a board: too slow for that, and it drops off
                    g.If(tun, () => { g.Set("Press", V("Press") + (g.Pick(ground & touch, vn / dt * -1f, 0f) + g.Get(hn, V3, "y") * 9.8f - V("Press")) * g.Clamp(dt * 6f, 0f, 1f)); g.If(touch & (g.Get(hn, V3, "y") < .1f) & (V("Press") < -1f), () => g.Set("NoGround", .15f)); });
                    var held = g.Let(touch & (V("NoGround") < 0f) & (V("Fan") < .5f));
                    // a special is over, or the snow came first: what it turned counts, and the whole turns that were not drawn (ULoose) are taken off, or the board would make up for them
                    var cut = g.Let(g.Pick(V("UOn") > .5f, V("UT") / V("UL"), 1f)); g.If((V("UOn") > .5f) & ((cut > .9999f) | (held & (V("St") > .5f))), () => { g.Set("UOn", 0f); foreach (var n in new[] { "Spin", "Flip", "Roll" }) { X k = n == "Spin" ? V("UK") : 0f; var to = g.Let(g.Round((V("P" + n) - k) / 360f) * 360f + k); g.Set(n + "At", V(n + "At") + to - V(n)); g.Set(n, to); } });
                    g.If(held, () => {
                        g.If(V("St") > .5f, () => { // landing: how far from straight
                            var es = g.Pick(V("Across") > .5f, 0f, g.Pick(V("Sled") > .5f, g.Abs(g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, V("Spin"), 0f)), g.Abs(g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, V("Spin") * 2f, 0f)) * .5f)); var ef = g.Abs(g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, V("Flip"), 0f));
                            var er = g.Abs(g.F(typeof(Mathf), "DeltaAngle", new[] { F1, F1 }, V("Roll"), 0f)); var err = g.Let(g.F(typeof(Mathf), "Max", new[] { F1, F1 }, es, g.F(typeof(Mathf), "Max", new[] { F1, F1 }, ef, er)) * (1f - V("Sled") * .35f)); /* long runners forgive more */ Rolled(); var q = g.Let(g.Pick(cut < .8f, 0f, g.Pick(cut < .97f, 1f, g.Pick(err < 20f, 3f, g.Pick(err < 44f, 2f, g.Pick(err < 74f, 1f, 0f)))))); /* a special the snow cut short: ENOUGH and WHOLE in page/src/uber.ts */
                            g.Tell(g.Text("land:{0}:{1}:{2}", g.Int(g.Pick(V("Across") > .5f, 0f, V("Spin") - V("SpinAt"))), g.Int(V("Flip") - V("FlipAt")), g.Int(g.Round(V("Air") * 100f) * 10f + q)));
                            { var air = g.Let(V("Air")); var fell = g.Let(g.Clamp(vn * -1f, 0f, 20f)); /* a fall this long that lands crooked is a crash on the page, too (touchdown) */
                                g.If((q < .5f) & (air > .295f), () => Hit(g, V, "Hits", "Crash", g.Lerp(.4f, .7f, g.Len(V("Vel")) / 35f), g.Lerp(1.05f, .93f, g.Len(V("Vel")) / 35f)), () => g.If((air > .1f) & (V("Hold") < .5f), () => g.If(air > 1.1f,
                                    () => { g.Set("Thud", g.Clamp((air - 1.1f) * .18f + fell * .008f + .36f, .36f, .7f)); Hit(g, V, "Hits", "LandHard", V("Thud"), g.Lerp(1.04f, .9f, (air - 1.1f) * .6f)); }, () => { g.Set("Thud", g.Clamp(air * .3f + fell * .012f + .04f, .08f, .42f)); Hit(g, V, "Hits", "Land", V("Thud"), g.Lerp(1.08f, .94f, air)); }))); }
                            g.If(q < .5f, () => { g.Set("Down", 1.4f); g.Set("Vel", g.VMul(V("Vel"), .45f)); });
                            Wrap("Spin"); Wrap("Flip"); Wrap("Roll");
                            g.Set("Nv", g.Clamp(vn, -6f, 0f)); Zero("St", "SpinV", "FlipV", "RollV", "UStick", "Air", "Jumped", "Across", "Wound");
                        });
                        // heading: the stick turns it, otherwise it eases back to where the board is going
                        var v0 = g.Let(g.Flat(V("Vel"), hn)); var s0 = g.Let(g.Len(v0));
                        g.If((vn < -1f) & (V("Down") < 0f), () => g.Set("Keep", g.Lerp(s0, g.Len(V("Vel")), .55f)), () => g.Set("Keep", s0)); // a landing gives back most of the speed it would eat
                        var brake = g.Let(g.Clamp(lean * -1f, 0f, 1f) * g.Pick((V("Sled") > .5f) & (V("Grip") > .5f), 0f, 1f)); /* a sled pulled up on its tails runs on */ var tuck = g.Let(g.Clamp(lean, 0f, 1f));
                        // in the tunnel the stick turns the board up the wall as long as speed and bend still press it on; past that, and with the stick let go, it finds its way down to where it is pressed and on up the tunnel
                        var lies = g.Let(g.Dot(hn, V("WayE"))); var hand = g.Let(g.Pick(tun & (g.Dot(g.Cross(hn, V("F")), V("WayE")) * steer > 0f), steer * g.Clamp((lies - .4f) * 1.8f, 0f, 1f) * g.Clamp((g.Get(hn, V3, "y") + .17f) * 4f, 0f, 1f), steer));
                        var rate = hand * g.Lerp(2.5f, 1.5f, s0 / 42f) * (1f + brake * .4f) * (1f - V("Sled") * .3f) * (1f - V("Heat") * .55f); /* an edge that bites: the board goes where it points. With the boost behind it, it hardly turns: a boost is for the straights */
                        var f1 = g.VAdd(V("F"), g.VMul(g.Cross(hn, V("F")), rate * dt));
                        var f2 = g.Pick((s0 > 2.5f) & !tun, g.Turn(f1, g.Norm(v0), g.Pick(V("Down") > 0f, 6f, (1f - g.Abs(steer)) * 1.8f) * dt), f1);
                        // down the hill: the board may cross it, but swings back down by itself, so nobody lands sideways and rides up the hill. Braking switches that off
                        var alongIt = g.Let(g.Norm(g.Flat(V("WayT"), hn))); var f2a = g.Let(f2); var f2b = g.Let(g.Turn(f2a, alongIt, g.Clamp((.9f - g.Dot(g.Norm(f2a), alongIt)) * 3f, 0f, 1f) * 5f * dt)); var low = g.Let(g.Norm(g.VAdd(g.VMul(alongIt, g.F(typeof(Mathf), "Max", new[] { F1, F1 }, s0, 8f)), g.VMul(g.Flat(V("WayE"), hn), -12f))));
                        var f3 = g.Let(g.Pick(tun, g.Turn(f2b, low, (3f * g.Clamp(1f - g.Abs(steer) * 4f, 0f, 1f) + 4f * g.Clamp((.3f - lies) * 2.5f, 0f, 1f)) * dt), f2a)); var yard = g.Let(g.Pick(V("Hold") > 1.5f, 1f, 0f)); /* in front of the hut, before the run: no hill pulls, only a stick pushed forward moves the board, at a walk */ var rolled = g.Let((V("Pad") > .5f) & (V("Hold") > .5f) & !tun); /* up from the tunnel to the trick ramp's line: uphill every small angle grows, so with the stick let go the nose settles. Standing on the line it stays where the player turns it */ var homing = (1f - yard) * g.Pick(rolled, (1f - g.Abs(steer)) * g.Clamp(s0 * 2f - 1f, 0f, 1f), g.Clamp((.34f - g.Dot(f3, V("Hill"))) * 2.4f, 0f, 1f)) * (1f - brake) * g.Pick(tun, 0f, 3.4f);
                        // slow on a wall: the nose falls off towards the bottom before the board stands still
                        var fall = g.Norm(g.VAdd(g.VMul(g.Flat(Vector3.down, hn), 2f), g.VMul(V("Hill"), .5f))); var stall = g.Clamp((9f - s0) * .25f, 0f, 1f) * g.Clamp(g.Get(f3, V3, "y") * 6f, 0f, 1f) * (1f - brake) * g.Pick(rolled, 0f, 3.4f);
                        var nosed = g.Let(V("F")); g.Set("F", g.Norm(g.Flat(g.Turn(g.Turn(f3, V("Hill"), homing * dt), fall, stall * dt), hn)));
                        // towards a point ahead on its own lane, never faster than 50 degrees a second: a wide, calm bend out and a wide one back, straight again before it stands
                        var toLine = g.Let(g.Clamp(V("AtZ") + (Line - 1250f) - g.Get(pos, V3, "z"), 0f, 99f)); g.If(gliding, () => g.Set("F", g.Norm(g.Flat(g.Turn(nosed, g.Norm(g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("AtX") - g.Get(pos, V3, "x"), 0f, g.Clamp(toLine * .6f, 3f, 6f))), dt * .9f), hn))));
                        g.Set("Slip", g.F(V3, "Angle", new[] { V3, V3 }, v0, V("F")));
                        var v1 = g.VAdd(g.Turn(g.VMul(g.Norm(v0), V("Keep")), g.VMul(V("F"), V("Keep") + .01f), g.Lerp(5.4f, 1.5f, V("Ice")) * dt), g.VMul(g.Flat(g.VMul(Vector3.up, V("Pull") * -1f), hn), dt)); var v2 = g.Let(v1); var s1 = g.Let(g.Len(v2));
                        var stone = g.Let((V("Soft") > 2.5f) & (V("Soft") < 3.5f)); var hard = g.Let((V("Soft") > 2.5f) & (V("Ice") < .5f)); var drag = g.Lerp(.35f, .12f, V("Ice")) + s1 * s1 * g.Pick(tun, 0f, .0050f - tuck * .0014f) + g.Clamp(V("Slip") / 90f, 0f, 1f) * 6f + brake * 9f + g.Clamp(V("Soft"), 0f, 1f) * g.Clamp((s1 - 11f) * g.Pick(stone, .36f, .2f), 0f, 7f); // grass, planks and water take the speed off, stone nearly twice as much, never the last of it
                        // slow is no fun: below 54 km/h the snow carries a rider along, unless they brake or climb
                        var push = g.Pick(yard > .5f, g.Clamp((6.5f - s1) * 1.4f, 0f, 4.5f) * tuck, g.Pick(brake < .1f, g.Clamp((15f - s1) * .7f, 0f, 5f) * g.Clamp(1.1f - g.Get(V("F"), V3, "y") * 4f, 0f, 1f), 0f));
                        var s2 = g.Let(g.Clamp(s1 - (drag * g.Pick(V("Kick") > -1.2f, .35f, 1f) + yard * (1f - tuck) * 3f - push) * dt, 0f, 99f));
                        // slowed right down (a rock, a wall, a snowball) or just off the line: the boost first throws the rider forward, up to a good run-in speed. That push costs nothing, so an empty gauge never leaves anybody standing
                        g.Set("KickCool", V("KickCool") - dt); g.Set("Kick", V("Kick") - dt); g.If((V("BoostIn") > .5f) & (V("Down") < 0f) & (V("KickCool") < 0f) & (V("Hold") < .5f) & (s2 < 12f), () => { g.Set("Kick", .8f); g.Set("KickCool", 3f); g.Set("Came", 1f); g.Tell(g.Text("kick:{0}", g.Int(s2))); g.Call(V("Burst"), Ps, "Emit", new[] { typeof(int) }, new X((object)18)); });
                        var kick = g.Let((V("Kick") > 0f) & (V("BoostIn") > .5f)); var fire = g.Let((V("BoostIn") > .5f) & ((V("Boost") + V("Endless") > .01f) | kick) & (V("Down") < 0f));
                        g.Set("Boost", g.Clamp(V("Boost") + dt * (V("Assist") * .08f + V("Endless") * .10f - g.Pick(fire & (V("Kick") < 0f) & (V("Endless") < .5f), .30f, 0f)), 0f, 1f));
                        g.Set("Fire", g.Pick(fire, 1f, 0f)); var drawn = g.Let(V("Haul") > .5f); var s3 = s2 + dt * g.Pick(kick, 42f * g.Clamp((21f - s2) * .25f, 0f, 1f), 0f) + dt * g.Pick(fire | drawn, g.F(typeof(Mathf), "Max", new[] { F1, F1 }, 6.5f * g.Clamp((V("Top") * 37f - s2) * .12f, 0f, 1f), g.Pick(drawn, 1f, V("Assist")) * 11f * g.Clamp((V("Top") * 34.5f - s2) * .12f, 0f, 1f)), g.Pick(brake < .1f, V("Assist") * 6f * g.Clamp((V("Top") * 34f - s2) * .12f, 0f, 1f), 0f)); // a push that fades out towards 133 km/h. Help, and a rocket, rope or kite, is stronger only below about 110 km/h, where a boost still pushes in full; above that it is never more than a boost, so no jump goes further than a boost always took it
                        g.If((V("Hold") > .5f) & (V("Hold") < 1.5f) & !tun, () => { // held: roll up to the start line and stop on it; past it (the finish) run out softly
                            var left = g.Let(g.Clamp((V("AtZ") + (Line - 1250f) - g.Get(pos, V3, "z")) * 1.1f, 0f, 4.2f)); left = g.Let(g.Pick(gliding, g.F(typeof(Mathf), "Min", new[] { F1, F1 }, g.F(typeof(Mathf), "Sqrt", new[] { F1 }, toLine * 4.4f), g.Clamp(toLine * 4f, 0f, 5.5f)), left)); /* to the line in under six seconds, and braked evenly */ g.Set("Vel", g.VMul(g.Norm(g.Pick(s1 > .2f, v2, V("F"))), g.Mv(s0, left, dt * g.Pick(s0 > left, g.Pick(V("Soft") > 1.5f, 7f, 26f + g.Clamp(s0 - 20f, 0f, 35f) * .6f), 3f))));
                        }, () => g.Set("Vel", g.VMul(g.Norm(g.Pick(s1 > .2f, v2, V("F"))), s3)));
                        // legs: a damped spring to standing height. Pulling down is no stronger than gravity and a half, so a lip still lets go
                        g.Set("Nv", g.Clamp(V("Nv") + g.Clamp(h * -170f - V("Nv") * 25f, V("Pull") * -1.42857f, 160f) * dt, -7f, 9f)); g.Set("Corr", g.VMul(g.Pick((s0 < .15f) & (V("Hold") > .5f), new X((object)Vector3.up), hn), V("Nv"))); // standing in front of the hut: straight up, or the board creeps down the yard
                        g.Set("N", g.Norm(g.Turn(V("N"), hn, dt * g.Pick(tun, 9f, 7f))));
                        g.Set("Spin", g.Mv(V("Spin"), 0f, dt * g.Pick(V("UP") < .999f, 0f, 300f))); g.Set("Flip", g.Mv(V("Flip"), 0f, dt * 300f)); g.Set("Roll", g.Mv(V("Roll"), 0f, dt * 300f));
                        g.Set("Bank", g.Mv(V("Bank"), steer * g.Clamp(s0 * -2.1f, -42f, 0f) * (1f - V("Sled") * .72f), dt * 165f));
                        // snow thrown off the edge: how hard it digs in decides how much, the turn decides which way. Always a little dust in the wake
                        g.Set("HillF", V("Hill")); g.Set("Edge", g.Clamp(s0 * .007f + V("Slip") * .012f + brake * .2f + g.Abs(steer) * s0 * .009f, 0f, .55f)); /* how loud the edge is: Layers */
                        Charge(() => { });
                    }, () => {
                        g.If(V("St") < .5f, () => { g.Set("St", 1f); Zero("Air", "SpinV", "FlipV", "RollV", "Fire"); Off(); Hush(g, V); });
                        { var h0 = g.Let(V("HillF")); var h1 = g.Let(g.Turn(h0, V("Hill"), dt * .7f)); g.Set("HillF", h1); var v0 = g.Let(V("Vel")); // the run winds, and a jump winds with it: a straight flight over a bend ends in the wall beside it
                            g.Set("Vel", g.VAdd(g.VMul(h1, g.Dot(v0, h0)), g.VMul(g.Cross(Vector3.up, h1), g.Dot(v0, g.Cross(Vector3.up, h0))), g.VMul(Vector3.up, g.Get(v0, V3, "y")))); }
                        // the rider's body hangs on the board by a joint and weighs as much as it does, so it swallows half of a jump at once. From plain snow the push goes on for a tenth of a second until both fly; a ramp's stays the way it was
                        g.If(V("ThrowT") > 0f, () => { g.Set("ThrowT", V("ThrowT") - dt); g.Set("ThrowV", V("ThrowV") - V("Pull") * Fall * dt); g.Set("Vel", g.VAdd(V("Vel"), g.VMul(Vector3.up, g.Clamp(V("ThrowV") - g.Get(V("Vel"), V3, "y"), 0f, 9f)))); });
                        g.Set("Air", V("Air") + dt); g.If(V("Fan") > .5f, () => { g.Set("Air", 1f); g.Set("Jumped", 1f); Zero("Charge", "ThrowT"); }); var late = g.Let(g.Clamp((V("Air") - 1.4f) * .8f, 0f, 1f) * g.Pick(V("Calm") > .5f, 0f, 1f)); var sink = g.Let(V("Pull") * g.Pick(seen, -Fall, V("Gap") * -1f) * (late * 0.7f + 1f)); /* long flights come down sooner, and the air holds them back so the fall does not turn into speed */ var gust = g.Let(g.Clamp(V("Lift"), 0f, 1f)); var across = g.Let(g.Clamp(V("Lift") - 1f, 0f, 1f)); var over = g.Let(g.Cross(Vector3.up, V("Hill"))); var vx = g.Let(g.Dot(V("Vel"), over)); // 1: up and on down the hill, 2: up and across, the way they were going
                        g.Set("Vel", g.VAdd(V("Vel"), g.VMul(Vector3.up, g.Lerp(sink, g.Clamp((5f - g.Get(V("Vel"), V3, "y")) * 4f, sink, 30f), gust) * dt), g.VMul(V("Hill"), g.Clamp((3f + (gust - across) * 13f - g.Dot(V("Vel"), V("Hill"))) * 3f, 0f, 12f + gust * 12f) * dt), g.VMul(g.VSub(V("Vel"), g.VMul(Vector3.up, g.Get(V("Vel"), V3, "y"))), late * (1f - g.Clamp(V("Lift"), 0f, 1f)) * -0.9f * dt), g.VMul(over, g.Pick(across > .5f, g.Pick(vx > 0f, 1f, -1f) * g.Clamp((11f - g.Abs(vx)) * 3f, 0f, 14f), vx * gust * -2.5f) * dt))); // thrown back up the hill by a knock: the air brings them round
                        // only letting go jumps, never a bump: the button still works for a quarter second past an edge, and a tap just before landing is kept
                        g.If((V("JumpIn") > .5f) | (V("BJump") > .5f), () => g.If(V("Air") < .3f, () => g.Set("Charge", g.Mv(V("Charge"), 1f, dt * 1.6f))), () => g.If(V("Charge") > .01f, () =>
                            g.If((V("Air") < .25f) & (V("Jumped") < .5f), () => { g.Tell(g.Text("jump:{0}", g.Int(V("Charge") * 100f))); Hit(g, V, "Pushes", "Jump", V("Charge") * .4f + .16f, g.Lerp(1.08f, .93f, V("Charge"))); Leap(); }, () => g.Set("Charge", g.Mv(g.F(typeof(Mathf), "Min", new[] { F1, F1 }, V("Charge"), .02f), 0f, dt * .13f)))));
                        // tricks start once it is clearly a jump, so a ripple in the snow never tips anyone over
                        g.If(V("UOn") > .5f, () => { // a special turns by the clock, whatever the stick does; the rest of it is in the pose and the shader
                            var part = g.Let(g.F(typeof(Mathf), "Min", new[] { F1, F1 }, dt, V("UL") - V("UT")) / V("UL")); g.Set("UT", V("UT") + dt); foreach (var (n, c) in new[] { ("Spin", "x"), ("Flip", "y"), ("Roll", "z") }) g.Set(n, V(n) + g.Get(V("UTurn"), V3, c) * part);
                        }, () => {
                        g.If((g.Abs(steer) < .3f) & (g.Abs(lean) < .3f), () => g.Set("UStick", 0f));
                        var free = g.Let((V("Air") > .14f) & ((V("Jumped") > .5f) | (h > 1.6f)) & (V("UStick") < .5f) & (V("Tun") < .5f) & ((V("Grabbing") < .5f) | (V("Grabbing") > 1.5f)));  /* 2: a grab is held, and the stick turns all the same */
                        // The stick alone spins; with a grip held it throws the whole body: forward and back flips, sideways rolls, and aslant a flip and a spin at once, a cork.
                        // Wound up before the jump (stick aside while crouching) it spins from the first moment and faster. A turn once begun goes on through a flip.
                        var held2 = g.Let((V("Grip") > .5f) & (V("Grabbing") < 1.5f)); var grabbed = g.Let(V("Grabbing") > 1.5f); var aside2 = g.Let(g.Abs(steer) > .3f); var along2 = g.Let(g.Abs(lean) > .3f); var wound = g.Let(g.Abs(V("Wound")));
                        var arms = g.Let((g.Abs(V("AFlip")) > .5f) & (V("Air") > .35f)); var doFlip = g.Let(free & (arms | ((held2 | grabbed) & along2))); var early = g.Let((wound > .3f) & (V("Air") < .45f)); var going = g.Let(doFlip & (g.Abs(V("SpinV")) > 150f));
                        var doSpin = g.Let((free & aside2 & (!held2 | along2)) | early | going); var doRoll = g.Let(free & held2 & aside2 & !along2);
                        var turnTo = g.Let(g.Pick(aside2, g.Clamp(steer * 1.35f, -1f, 1f), g.Pick(early, V("Wound"), g.Clamp(V("SpinV") * .01f, -1f, 1f))));
                        {
                            g.Set("SpinV", g.Mv(V("SpinV"), g.Pick(doSpin, turnTo * (400f + wound * 150f) * (1f - V("Sled") * .2f), 0f), dt * 1900f)); g.Set("FlipV", g.Mv(V("FlipV"), g.Pick(doFlip, g.Pick(arms, V("AFlip"), g.Clamp(lean * 1.35f, -1f, 1f)) * 370f, 0f), dt * 1700f));
                        }
                        g.Set("RollV", g.Mv(V("RollV"), g.Pick(doRoll, g.Clamp(steer * 1.2f, -1f, 1f) * -370f, 0f), dt * 1700f));
                        // let go and the body finds the next straight landing by itself, slowing into it
                        g.If(doSpin, () => { g.Set("Across", 0f); g.Set("Spin", V("Spin") + V("SpinV") * dt); }, () => g.If(V("Across") > .5f, () => { g.Set("Spin", g.Mv(V("Spin"), 0f, dt * 420f)); g.If(g.Abs(V("Spin")) < 1f, () => g.Set("Across", 0f)); }, () => g.Set("Spin", Home("Spin", 460f)))); /* a tucked body comes round quicker */
                        g.If(doFlip, () => g.Set("Flip", V("Flip") + V("FlipV") * dt), () => g.Set("Flip", Home("Flip", 390f)));
                        g.If(doRoll, () => g.Set("Roll", V("Roll") + V("RollV") * dt), () => g.Set("Roll", Home("Roll", 390f)));
                        });
                        g.Set("N", g.Norm(g.Turn(V("N"), g.Pick(h < 14f, hn, Vector3.up), dt * g.Pick(tun, 4f, 1.5f))));
                        g.Set("F", g.Pick(g.Len(V("Vel")) > 2f, g.Turn(V("F"), g.Norm(g.Flat(V("Vel"), Vector3.up)), dt * g.Pick(V("Down") > 0f, 6f, 1.2f)), V("F"))); g.Set("Bank", g.Mv(V("Bank"), 0f, dt * 70f)); g.Set("Slip", 0f);
                    });
                    g.If(tun, () => g.Set("Vel", g.VAdd(V("Vel"), g.VMul(V("WayT"), g.Clamp((V("WayW") - g.Dot(V("Vel"), V("WayT"))) * Blow, -BlowMost, BlowMost) * dt)))); // the wind
                });
            });
            // the one push of this step, then the pose everyone sees
            // where the app's physics runs faster than this graph, every other step had all of the push and the next one none: in the bends of the ice tunnel, at five times one's own weight, that shakes whatever hangs on springs, the hands first.
            // There (and only there, the mountains ride as ever) each of the two steps gets half of it
            g.If(V("Fan") > .5f, () => { // it floats: up and down in two waves and a slow wander round the column, still while the grab places are being set
                var at = g.Let(g.Get(null, typeof(Time), "time")); var much = g.Let(g.Pick(V("FanSet") > .5f, 0f, 1f)); X Wave(float rate, float wide) => g.F(typeof(Mathf), "Sin", new[] { F1 }, at * rate) * wide * much;
                var float_ = g.Let(g.F(V3, ".ctor", new[] { F1, F1, F1 }, Wave(.9f, .35f) + Wave(2.3f, .08f), Wave(1.9f, .3f) + Wave(.7f, .18f), Wave(.65f, .35f) + Wave(1.7f, .08f)));
                g.Set("Vel", g.VMul(g.VSub(g.VAdd(g.Get(V("Home"), T3, "position"), float_), pos), 3f)); g.Set("Corr", Vector3.zero); g.Set("N", Vector3.up); g.Set("Stuck", 0f); }); // held up by the fan's air
            var goal = g.Let(g.VAdd(V("Vel"), V("Corr"))); g.If((V("Pad") > .5f) & (g.Get(null, typeof(Time), "fixedDeltaTime") < .0175f), () => { var half = g.Let(g.VMul(g.VSub(goal, g.Get(body, RB, "linearVelocity")), .5f)); g.Set("Half", half); g.Set("Halved", 1f); g.Put(body, RB, "linearVelocity", g.VSub(goal, half)); }, () => g.Put(body, RB, "linearVelocity", goal));
            var speed = g.Let(g.Len(V("Vel")));
            Layers(g, V, speed, dt);
            g.If((speed < 3f) & (V("Hold") < .5f) & (V("St") < 2.5f) & (V("Pad") < .5f), () => { g.Set("Stuck", V("Stuck") + dt); g.If(V("Stuck") > 1.8f, () => { g.Set("Stuck", 0f); g.Tell(new X((object)"stuck:1")); }); }, () => g.Set("Stuck", 0f)); // wedged: the page has it carried on
            g.Set("Rep", V("Rep") + dt);
            g.If(V("Rep") > .095f, () => {
                g.Set("Rep", 0f);
                g.Tell(g.Text("p:{0}:{1}:{2}", g.Int(g.Get(pos, V3, "x") * 10f), g.Int(g.Get(pos, V3, "y") * 10f), g.Int(g.Get(pos, V3, "z") * 10f)));
                g.Tell(g.Text("s:{0}:{1}:{2}", g.Int(speed * 10f), g.Int(V("Boost") * 100f), g.Int(V("St") + V("Fire") * 10f)));
            });
            }, () => g.If(V("Halved") > .5f, () => { g.Set("Halved", 0f); g.Put(V("Body"), RB, "linearVelocity", g.VAdd(g.Get(V("Body"), RB, "linearVelocity"), V("Half"))); }));
        }));

        // what everybody's copy of a board can't know: whether it is on a rail, and how hard it burns. And this object goes along, as the page asks it where the ride is
        if (!test) g.Each<UV.Update>(() => g.If(V("Riding") + V("Guest") > .5f, () => {
            g.Put(V("Me"), T3, "position", g.Get(V("RigB"), T3, "position")); g.If(V("Riding") > .5f, () => { g.SetOf(V("Board"), "OnR", g.Pick((V("St") > 1.5f) & (V("St") < 2.5f), 1f, 0f)); g.SetOf(V("Board"), "Fire", V("Fire")); });
        }));

        // --- where the app's seated view faces ---
        // The app adds up how far the seat turns round the view's own up, eases that up towards gravity, and never sets the sum right: every hollow and every
        // banked turn leaves a little behind. The same sums are kept here, each time the app has looked at the seat, so the display always hangs in front of the player.
        // The app looks before every physics step, at the start of the frame and right before it draws. Nudge brings the view back on the way ahead: after the drawing the seat
        // leans a few degrees forward, after the physics step the same to the side, and it is straight again for the next picture. Nobody sees it, but going round in such a triangle
        // turns the view, by the triangle's area. A frame without a physics step goes there and back and turns nothing.
        var step = new[] { V3, V3, F1 }; var Quat = typeof(Quaternion);
        X Tan(string f, X x) => g.F(typeof(Mathf), f, new[] { F1 }, x);
        void Tip(X axis) => g.Call(V("SeatT"), T3, "Rotate", new[] { V3, F1, typeof(Space) }, axis, Tan("Atan", Tan("Sqrt", Tan("Tan", g.Abs(V("Nudge")) * (.5f * Mathf.Deg2Rad)))) * (2f * Mathf.Rad2Deg), new X((object)Space.World));
        void Lean() { // the view's up on its way to gravity, and its forward carried along by the shortest turn
            var now = g.Let(g.Get(null, typeof(Time), "realtimeSinceStartup")); var k = g.Let(1f - g.F(typeof(Mathf), "Exp", new[] { F1 }, (now - V("VT")) * -5f)); g.Set("VT", now); var was = g.Let(V("VUp"));
            var nu = g.Let(g.Norm(g.F(V3, "Slerp", step, was, g.Get(null, typeof(BSSeat), "ViewUp"), k))); var sum = g.Let(g.VAdd(was, nu));
            g.Set("VF", g.Norm(g.Flat(g.VSub(V("VF"), g.VMul(sum, g.Dot(sum, V("VF")) / (1.0001f + g.Dot(was, nu)))), nu))); g.Set("VUp", nu);
        }
        void Look() {
            X Part(X q, string c) => g.Get(q, Quat, c); X Im(X q) => g.F(V3, ".ctor", new[] { F1, F1, F1 }, Part(q, "x"), Part(q, "y"), Part(q, "z"));
            var a = g.Let(g.Get(V("SeatT"), T3, "rotation")); var b = g.Let(V("QWas")); var ia = g.Let(Im(a)); var ib = g.Let(Im(b)); g.Set("QWas", a);
            var turn = g.Let(g.VSub(g.VSub(g.VMul(ia, Part(b, "w")), g.VMul(ib, Part(a, "w"))), g.Cross(ia, ib))); // the vector half of a * inverse(b)
            var half = g.Let(g.F(typeof(Mathf), "Atan2", new[] { F1, F1 }, g.Dot(turn, V("VUp")), g.F(Quat, "Dot", new[] { Quat, Quat }, a, b))); // half the turn round the view's up; whole turns fall away in what follows
            var c = g.F(typeof(Mathf), "Cos", new[] { F1 }, half * 2f); var sn = g.F(typeof(Mathf), "Sin", new[] { F1 }, half * 2f);
            g.Set("VF", g.VAdd(g.VMul(V("VF"), c), g.VMul(g.Cross(V("VUp"), V("VF")), sn)));
            Lean();
        }
        X Sin(X deg) => g.F(typeof(Mathf), "Sin", new[] { F1 }, deg * Mathf.Deg2Rad); X Cos(X deg) => g.F(typeof(Mathf), "Cos", new[] { F1 }, deg * Mathf.Deg2Rad); X Vec(X x, X y, X z) => g.F(V3, ".ctor", new[] { F1, F1, F1 }, x, y, z); X Soft(X w) => w * w * (3f - w * 2f);
        // thrown: the ride is turned over, and `to` is where its flip will have carried "up" by the next frame. This is the gravity that brings the view exactly there: the app only goes part of the way each frame
        void Tilt(X t, X thrown, X to) {
            var gap = g.Let(g.F(V3, "Angle", new[] { V3, V3 }, V("VUp"), to)); g.Set("Behind", gap); var part = 1f - g.F(typeof(Mathf), "Exp", new[] { F1 }, t * -5f);
            var far = g.Let(g.F(typeof(Mathf), "Min", new[] { F1, F1 }, gap / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, part, .01f), 150f));
            g.If((V("Tilted") > .5f) & (g.Dot(g.Get(null, typeof(BSSeat), "ViewUp"), V("UpSet")) < .9f), () => { g.Set("Blind", V("Blind") + t); g.If(V("Blind") > .15f, () => { g.Set("NoTilt", 1f); Level(); }); }, () => g.Set("Blind", 0f)); // this player switched the app's tilting off meanwhile
            g.Set("Tilted", 1f); g.If(gap > .05f, () => g.Set("UpSet", g.Norm(g.VAdd(g.VMul(V("VUp"), Cos(far)), g.VMul(g.Norm(g.Flat(to, V("VUp"))), Sin(far))))), () => g.Set("UpSet", to)); g.Put(null, typeof(Physics), "gravity", g.VMul(V("UpSet"), -9.81f));
            g.If(!thrown & (gap < .5f), Level);
        }
        // At the start line gravity leans by one degree for half a second, too little to see: a player whose app does not follow it gets the steady view before the first flip, not in the middle of it
        void Test(X t) => g.If(V("Probe") > 0f, () => { g.Set("Probe", V("Probe") - t); g.Put(null, typeof(Physics), "gravity", new Vector3(.17f, -9.81f, 0)); g.If(V("Probe") < .2f, () => { g.Set("Probe", 0f); g.If(g.Get(g.Get(null, typeof(BSSeat), "ViewUp"), V3, "x") > -.005f, () => g.Set("NoTilt", 1f)); Level(); }); });
        // What the riders of a sled do in the air: 1 all fly, holding on, 2 all hands up (page/src/tricks.ts, STUNTS). ActD, ActP and ActQ are seats nobody sits on that know the poses (RideBuild.Acts):
        // sitting at 0, 2 and 4 seconds, act 1 at 1, act 2 at 3. Where this player's place is now, seen from the sled
        X Acting(X t) {
            var m = g.Let(g.Of(V("Board"), "Stunt")); var wild = g.Let(m > 8.5f); var lift = g.Let(g.Of(V("Board"), "StuntW")); // a special for all three: the board's own graph keeps its time on every screen, so driver and guests read it there
            g.If(wild, () => { g.Set("ActU", 1f); g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(V("ActS"), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, (m - 9f) * (float)UberSteps + g.Of(V("Board"), "StuntT") * (UberSteps - 1f) + 5f));
                for (int i = 0; i < 3; i++) g.Put(V(Places[i].seat + "T"), T3, "localPosition", g.VAdd(Places[i].at, g.VMul(g.Pick(m > 9.5f, Lifts(10, i), Lifts(9, i)), lift)));
            }, () => g.If(V("ActU") > .5f, () => { g.Set("ActU", 0f); g.Set("ActW", 1f); Seated(); }));
            g.If(V("ActTo") > .5f, () => { g.Set("ActT", V("ActT") + t); g.If(V("ActT") > 3f, () => g.Set("ActTo", 0f)); });
            g.If((V("ActW") < .0001f) & (V("ActTo") > .5f), () => g.Set("Act", V("ActTo")));
            var goal = g.Let(g.Pick((V("ActTo") > .5f) & !wild & (g.Abs(V("ActTo") - V("Act")) < .5f), 1f, 0f));
            g.If(g.Abs(goal - V("ActW")) > .0001f, () => {
                g.Set("ActW", g.Mv(V("ActW"), goal, t * 5f)); var w = g.Let(Soft(V("ActW"))); g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(V("ActS"), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, (V("Act") - 1f) * 2f + w));
                g.If(V("Act") < 1.5f, () => { foreach (var (seat, _, at, up) in Places) g.Put(V(seat + "T"), T3, "localPosition", g.VAdd(at, g.VMul(up, w))); });
            });
            return g.Let(g.VAdd(V("SeatAt"), g.Pick(wild, g.VMul(g.Pick(m > 9.5f, V("SeatU10"), V("SeatU9")), lift), g.VMul(V("SeatUp"), g.Pick(V("Act") < 1.5f, Soft(V("ActW")), 0f)))));
        }
        // --- the view, once a frame so it stays smooth ---
        g.Each<UV.Update>(() => g.If(V("Riding") > .5f, () => {
            Look(); var up = Vector3.up; var Q = typeof(Quaternion); var t = g.Let(g.Get(null, typeof(Time), "deltaTime")); X Ease(float rate) => g.Clamp(t * rate, 0f, 1f);
            // The board's pose is written here, once for every picture. The heading is eased here and not by the seat: the app's own easing (View Smoothing)
            // catches up round whatever is up by then, so one roll on a steep slope left the view turned 80 degrees for good.
            // The app turns the view at most some 700 degrees a second. More than half a turn behind it could take the other way round and end up facing backwards, so the flip waits
            var haste = g.Let(g.Clamp((130f - V("Behind")) * 10f, 60f, 680f));
            X Toward(string to, string at) => g.Mv(V(at), g.Lerp(V(at), V(to), Ease(20f)), t * haste); // never quicker than the app can turn the view
            g.Set("FS", g.Norm(g.F(V3, "Slerp", new[] { V3, V3, F1 }, V("FS"), V("F"), Ease(9f))));
            g.Set("Pose", g.F(Q, "Slerp", new[] { Q, Q, F1 }, V("Pose"), g.F(Q, "LookRotation", new[] { V3, V3 }, g.Flat(V("FS"), V("N")), V("N")), Ease(13f)));
            g.Set("DFlip", V("PFlip")); g.Set("DRoll", V("PRoll")); // drawn a frame late: the app learns of a turn of gravity a frame late too
            g.Set("PBank", g.Lerp(V("PBank"), V("Bank"), Ease(9f)));
            var steady = g.Let((V("Comfort") > .5f) | (V("NoTilt") > .5f)); var sled = g.Let(V("Sled") > .5f); var ub = g.Let(V("UP") < .9999f); var wild = g.Let(ub & !sled); X Turns(X a) => g.Round(a / 360f) * 360f;
            g.If(wild, () => { // a special: the rider goes round with the board, but only as long as the grip is held. Let go, or with a steady view, all of it turns upright the short way and stays so
                g.If(steady | ((V("Grip") < .5f) & (V("UT") > .15f)), () => g.Set("ULoose", 1f)); var loose = g.Let(V("ULoose") > .5f); var gentle = g.Let(loose & (V("UA") > .5f)); var k = g.Let(g.Clamp(t * g.Pick(gentle, 6f, 20f), 0f, 1f)); var r = g.Let(t * g.Pick(gentle, 280f, haste)); X Soon(string n, X to) => g.Mv(V(n), g.Lerp(V(n), to, k), r);
                g.Set("PFlip", Soon("PFlip", g.Pick(loose, Turns(V("PFlip")), V("Flip")))); g.Set("PRoll", Soon("PRoll", g.Pick(loose, Turns(V("PRoll")), V("Roll")))); var to = g.Let(g.Pick(loose, Turns(V("Body3")) + V("UK"), V("Spin"))); g.Set("PSpin", Soon("PSpin", to)); g.Set("Body3", g.Pick(V("UA") > .5f, V("PSpin") - V("UK"), Soon("Body3", to - V("UK"))));
            }, () => { g.Set("PFlip", Toward("Flip", "PFlip")); g.Set("PRoll", Toward("Roll", "PRoll")); g.Set("PSpin", g.Lerp(V("PSpin"), V("Spin"), Ease(20f))); });
            g.If(ub, () => { // how much of it is drawn: along with the clock of the ride, and quickly to its end on the snow. Before that the board comes round to the feet
                g.If(V("UA") < .5f, () => g.If(sled | ((g.Abs(V("PSpin") - V("Body3") - V("UK")) < 2f) & (V("Toy") < .5f)), () => g.Set("UA", 1f)), () => g.Set("UP", g.F(typeof(Mathf), "Min", new[] { F1, F1 }, 1f, V("UP") + t * g.Pick(V("UOn") > .5f, (g.Clamp((V("UT") / V("UL") - V("UP")) * 5f, -.5f, 1f) + 1f) / V("UL"), 6f))));
                if (!test) g.SetOf(V("Board"), "StuntT", V("UP")); g.If(V("UP") > .9999f, () => { var round = g.Let(Turns(V("Body3"))); foreach (var n in new[] { "Body3", "PSpin", "Spin", "SpinAt" }) g.Set(n, V(n) - round); }); // the view has been round: nothing unwinds
            });
            // The view goes round with a spin on a flat screen, and in a headset once a grip is held, which is asking for the whole ride. Otherwise only the board and the legs spin.
            g.If((V("St") > .5f) & (V("St") < 1.5f) & (V("Across") < .5f) & (V("Comfort") < .5f) & (V("Sled") < .5f), () => g.If((V("Whirl") < .5f) & ((V("TwoD") > .5f) | ((V("Grip") > .5f) & (V("Grabbing") < 1.5f) & (g.Abs(V("SpinV")) > 60f))), () => { g.Set("Whirl", 1f); g.Set("Body3", V("Body3") + g.Round((V("Spin") - V("Body3")) / 360f) * 360f); }), () => g.Set("Whirl", 0f));
            g.If(!wild, () => g.Set("Body3", g.Pick(sled, g.Pick(steady, 0f, V("PSpin")), g.Mv(V("Body3"), g.Lerp(V("Body3"), g.Pick(V("Whirl") > .5f, V("Spin"), 0f), Ease(16f)), t * 640f)))); // whoever sits on a sled goes round with it
            var tip = g.Let(g.Abs(V("PBank"))); g.Put(V("RigA"), T3, "localPosition", Vec(0f, (Cos(tip) - 1f) * Hip + Sin(tip) * .12f, 0f)); /* deep on the edge the hips come down to the snow, or the board would hang above it */
            g.Put(V("Rig"), T3, "rotation", V("Pose")); g.Put(V("RigA"), T3, "localEulerAngles", Vec(V("DFlip"), 0f, V("PBank") + V("DRoll"))); g.Put(V("RigB"), T3, "localEulerAngles", g.VMul(Vector3.up, V("PSpin")));
            if (!test) g.If(!sled, () => g.If(ub & (V("UA") > .5f), () => { // 25 poses a special, all of them twice: the second time with the board the other way round (RideBuild.Ubers)
                g.Set("TwistAt", 999f); g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(g.Pick(V("Skis") > .5f, V("UbS"), V("UbB")), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, ((V("Uber") - 1f) * (float)UberSteps + V("UP") * (UberSteps - 1f) + g.Pick(g.Abs(V("UK")) > 90f, 8f * UberSteps, 0f)) / (UberSteps - 1f)));
            }, () => { var twist = g.Let(V("PSpin") - V("Body3")); g.If(V("GK") > .5f, () => { // a grab: the legs tuck and bring the board up with them (RideBuild.Grabs), turned as the board is
                var seen = g.Let(V("GK") * 1000f + g.Round(g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, twist, 360f) / 2f));
                g.If(g.Abs(seen - V("GSeen")) > .5f, () => { g.Set("GSeen", seen); g.Set("TwistAt", 999f); g.Put(V("Seat"), typeof(BSSeat), "Pose", g.Fn(g.Pick(V("Skis") > .5f, V("GrabS"), V("GrabB")), typeof(BSSeat), "SamplePoseAnimation", new[] { F1 }, ((V("GK") - 1f) * 37f + g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, twist, 360f) / 10f) / 3.6f)); });
              }, () => { g.Set("GSeen", 0f); g.If(g.Abs(twist - V("TwistAt")) > .2f, () => Legs(twist)); }); }));
            { var air = g.Let((V("St") > .5f) & (V("St") < 1.5f) & (V("UOn") < .5f) & (V("Toy") < .5f) & (V("Sled") < .5f)); var vr = g.Add(new IsVR()); var me = g.Add(new GetLocalUserState()); var rings = g.Let(g.Get(V("Handles"), typeof(GameObject), "transform"));
              var show = g.Let(air & (g.Pick(new X(vr.valueOutputs.First()), 1f, V("Trial")) > .5f));
              g.Call(V("Handles"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, show);
              g.If(show, () => { g.Put(rings, T3, "position", g.VAdd(new X(me.userPosition), g.Fn(V("SeatT"), T3, "TransformDirection", new[] { V3 }, new Vector3(0, -.65f, -.08f)))); g.Put(rings, T3, "rotation", g.Get(V("SeatT"), T3, "rotation")); /* the hips under one's own head, as the view is turned and tipped: the seat is not where a real body is */
                for (int i = 0; i < 5; i++) g.Call(g.Get(g.Fn(rings, T3, "GetChild", new[] { typeof(int) }, new X((object)i)), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, i == 4 ? new X(false) : (V("FanSet") > .5f) | (g.Abs(V("GK") - (i + 1f)) < .5f) | ((V("GK") < .5f) & (InZone(rings, "HandL", i) | InZone(rings, "HandR", i))));
                g.If(V("Drag") > .5f, () => g.Put(g.Fn(rings, T3, "GetChild", new[] { typeof(int) }, g.Int(V("Drag") - 1f)), T3, "position", g.Get(g.Pick(V("DragHand") > .5f, V("HandR"), V("HandL")), T3, "position"))); });
              g.If(!air, () => g.Set("GK", 0f));
            }
            g.If(V("Toy") > .5f, () => { // off on its own: out and back along a bow, whole turns on the way, so it always comes home straight. On the snow again, it hurries
                g.Set("ToyT", g.F(typeof(Mathf), "Min", new[] { F1, F1 }, 1f, V("ToyT") + t * g.Pick((V("St") > .5f) & (V("St") < 1.5f) & (V("UOn") < .5f), 1.05f, 6f))); var s = g.Let(V("ToyT")); var bow = g.Let(Sin(s * 180f)); var ease = g.Let(s * s * (3f - s * 2f));
                var wave = g.Let(g.Abs(Sin(s * 180f * g.Get(V("ToyO"), V3, "y")))); var m = g.Let(V("ToyM")); var r = g.Let(V("ToyR"));
                g.Put(V("RigB"), T3, "localEulerAngles", Vec(g.Get(r, V3, "x") * ease + g.Get(V("ToyO"), V3, "x") * bow, V("PSpin") + g.Get(r, V3, "y") * ease, g.Get(r, V3, "z") * ease));
                var deck = new Vector3(0, -.85f, 0); var swung = g.Let(g.Fn(V("RigA"), T3, "InverseTransformDirection", new[] { V3 }, g.Fn(V("RigB"), T3, "TransformDirection", new[] { V3 }, deck))); // it turns about its own middle, which hangs a leg's length under this object
                g.Put(V("RigB"), T3, "localPosition", g.VAdd(Vec(g.Get(m, V3, "x") * Sin(s * 360f), g.Get(m, V3, "y") * wave, g.Get(m, V3, "z") * wave + g.Get(V("ToyO"), V3, "z") * Cos(s * 360f) * bow), g.VSub(deck, swung)));
                g.If(s > .999f, () => { g.Set("Toy", 0f); g.Put(V("RigB"), T3, "localPosition", Vector3.zero); g.Put(V("RigB"), T3, "localEulerAngles", g.VMul(Vector3.up, V("PSpin"))); });
                Stay();
            });
            g.If(sled, () => { // up on its tails: a grip held and the stick back on the snow. The runners' ends stay where they are
                var up2 = (V("St") < .5f) & (V("Hold") < .5f) & (V("Grip") > .5f) & (V("Lean") < -.3f) & (V("Down") < 0f) & (g.Len(V("Vel")) > 4f) & (g.Abs(V("PFlip")) + g.Abs(V("PRoll")) + g.Abs(V("PSpin")) < 3f);
                g.Set("Wheel", g.Mv(V("Wheel"), g.Pick(up2, 1f, 0f), t * 2.6f)); var high = g.Let(Soft(V("Wheel")) * Rear); var c = g.Let(1f - Cos(high)); var sn = g.Let(Sin(high));
                g.Put(V("RigB"), T3, "localEulerAngles", Vec(high * -1f, V("PSpin"), 0f)); g.Put(V("RigB"), T3, "localPosition", Vec(0f, c * Tails.y - sn * Tails.z, c * Tails.z + sn * Tails.y)); if (!test) g.SetOf(V("Board"), "Rear", Soft(V("Wheel")));
            });
            g.Put(V("Twin"), T3, "rotation", g.Get(V("RigB"), T3, "rotation")); g.Put(V("Twin"), T3, "position", g.Get(V("RigB"), T3, "position"));
            var dir = new[] { V3 }; var thrown = g.Let(g.Abs(V("PFlip")) + g.Abs(V("PRoll")) > .4f);
            // The seat is bolted to the board, and the legs with it. The view is brought back on course further down
            void Bolt(X fwd, X above) => g.Put(V("SeatT"), T3, "rotation", g.F(Q, "LookRotation", new[] { V3, V3 }, fwd, above)); X Ahead(string part, X w) => g.Fn(V(part), T3, "TransformDirection", dir, w);
            g.If(steady, () => { // steady view: the legs leave the board while it does its tricks, and nothing else moves
                g.If(V("Tilted") > .5f, Level); g.Set("Behind", 0f);
                Bolt(Ahead("Rig", Vec(Sin(V("Body3")), 0f, Cos(V("Body3")))), Ahead("Rig", Vec(Sin(V("PBank")) * -1f, Cos(V("PBank")), 0f)));
            }, () => {
                Bolt(Ahead("RigA", Vec(Sin(V("Body3")), 0f, Cos(V("Body3")))), Ahead("RigA", Vector3.up));
                g.If(thrown | (V("Tilted") > .5f), () => {
                    var w = g.Let(g.Fn(V("Rig"), T3, "InverseTransformDirection", dir, up)); var wx = g.Get(w, V3, "x"); var wy = g.Get(w, V3, "y"); var wz = g.Get(w, V3, "z");
                    var ry = g.Let(wx * Sin(V("PRoll")) + wy * Cos(V("PRoll")));
                    var to = g.Let(g.Pick(thrown, Ahead("Rig", Vec(wx * Cos(V("PRoll")) - wy * Sin(V("PRoll")), ry * Cos(V("PFlip")) - wz * Sin(V("PFlip")), ry * Sin(V("PFlip")) + wz * Cos(V("PFlip")))), up));
                    Tilt(t, thrown, to);
                });
            });
            if (!test) g.If(sled, () => { var place = Acting(t); // on a sled the seat is not where the ride turns about
                g.If(steady, () => g.Put(V("SeatT"), T3, "position", g.Pick(V("Wheel") > .0001f, g.Fn(V("RigB"), T3, "TransformPoint", dir, place), g.VAdd(g.Get(V("RigA"), T3, "position"), g.Fn(V("SeatT"), T3, "TransformDirection", dir, place)))), // the sled turns, whoever wants a steady view stays where they are
                    () => { g.Put(V("SeatT"), T3, "rotation", g.Get(V("RigB"), T3, "rotation")); g.Put(V("SeatT"), T3, "localPosition", place); });
            });
            Test(t);
            g.Put(V("Fx"), T3, "position", g.Get(V("RigA"), T3, "position")); g.Put(V("Fx"), T3, "rotation", g.Get(V("Rig"), T3, "rotation")); g.Put(V("Hud"), T3, "position", g.Get(V("SeatT"), T3, "position"));
            // the boost level: its shader takes the scale out again and reads how full it is, how hot it burns, what has just come in, help, how far out it is and which way the board turns
            { var t_ = g.Get(null, typeof(Time), "deltaTime"); X Whole(X v, float n) => g.F(typeof(Mathf), "Floor", new[] { F1 }, v * n + .5f); var air = g.Let((V("St") > .5f) & (V("St") < 1.5f));
                g.Set("Came", g.Mv(V("Came"), 0f, t_ * 2.2f)); var rides = g.Let((V("St") < .5f) & (V("Hold") < .5f) & (g.Len(g.Get(V("Body"), RB, "linearVelocity")) > 1.5f)); g.Set("Out", g.Mv(V("Out"), g.Pick(rides, 1f, 0f), t_ * g.Pick(rides, 2.6f, 5f))); /* the meter is there only while riding on the snow: never standing, grinding or in the air. Out: how far it has popped up */ g.Set("Fills", V("Fills") - t_);
                g.Set("Bow", g.Lerp(V("Bow"), g.Clamp(V("Bank") / -40f / (1f - V("Sled") * .72f), -1f, 1f) * (1f - V("Heat") * .45f), g.Clamp(t_ * 10f, 0f, 1f)));
                var full = g.Let(1f + V("Boost") * .98f + Whole(V("Heat"), 20f)); var more = g.Let(1f + V("Assist") * .98f + Whole(V("Came"), 9f)); X Lvl(X y, X z) => g.F(V3, ".ctor", new[] { F1, F1, F1 }, full, y, z);
                if (!test) g.If(V("Worn") > Later - .5f, () => { Tell(g, "_AlpOwnBoost", V("Boost")); Tell(g, "_AlpOwnLean", V("Bow")); });
                g.Put(V("HudLane"), T3, "localScale", Lvl(1f + V("Bow") * .45f, more + Whole(V("Out"), 31f) * 10f)); }
            g.Call(V("Rush"), Ps, "Emit", new[] { typeof(int) }, g.Int(g.Clamp((g.Len(V("Vel")) - 20f) * .05f, 0f, 1.6f)));
        })); // how a friend's board turns: Board(), below
        // One who rides along knows only how the sled turns. From that: which way is up without the trick (Base, kept from the snow), so how far a flip has carried it, and the view goes with it as the driver's does
        if (!test) g.Each<UV.Update>(() => g.If(V("Guest") > .5f, () => {
            Look(); var up = new X((object)Vector3.up); var Q = typeof(Quaternion); var dir = new[] { V3 }; var ease = new[] { V3, V3, F1 }; var t = g.Let(g.Get(null, typeof(Time), "deltaTime")); X Ease(float rate) => g.Clamp(t * rate, 0f, 1f); X Apart(X a, X b) => g.F(V3, "Angle", new[] { V3, V3 }, a, b);
            g.Put(V("RigB"), T3, "localRotation", g.Get(V("Twin"), T3, "localRotation")); var at = g.Let(g.Get(V("RigA"), T3, "position")); var u = g.Let(g.Get(V("RigB"), T3, "up")); var flat = g.Let(g.Norm(g.Flat(g.Get(V("RigB"), T3, "forward"), up)));
            var ray = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, at, Vector3.down, null, Hip + .55f, new X((object)Ground), new X((object)QueryTriggerInteraction.Ignore)); var on = g.Let(new X(ray.result));
            var n = g.Let(g.Pick(on, g.Get(new X(ray.outputParameters.Values.First()), typeof(RaycastHit), "normal"), up)); g.Set("AirT", g.Pick(on, 0f, V("AirT") + t)); var fly = g.Let(V("AirT") > .1f); var went = g.Let(g.Flat(g.VSub(at, V("GWas")), up)); g.Set("GWas", at);
            g.If(on, () => g.Set("Base", g.Norm(g.F(V3, "Slerp", ease, V("Base"), g.Pick(Apart(u, n) < 15f, u, n), Ease(9f)))));
            var bent = g.Let(Apart(u, V("Base"))); var thrown = g.Let(bent > g.Pick(fly, 10f, 45f)); var c = g.Let(g.Dot(V("Base"), u)); var sum = g.Let(g.VAdd(V("Base"), u));
            g.If((c > -.998f) | !thrown, () => g.Set("UpTo", g.Norm(g.Turn(V("UpTo"), g.Pick(thrown, g.Norm(g.VAdd(up, g.VMul(sum, g.Dot(sum, up) / (1.0001f + c) * -1f), g.VMul(u, g.Dot(V("Base"), up) * 2f))), up), t * 12f)))); // the shortest turn from Base to the sled's own up, done to the world's
            var steady = g.Let((V("Comfort") > .5f) | (V("NoTilt") > .5f)); var place = Acting(t); var upright = g.Let(g.Dot(u, up) > .35f);
            g.If(steady, () => {
                g.If(V("Tilted") > .5f, Level); g.Set("Held", g.Mv(V("Held"), g.Pick(fly, 1f, 0f), t * 4f)); var w = g.Let(Soft(V("Held")));
                g.If(fly, () => g.If(g.Len(went) > .02f, () => g.Set("FS", g.Norm(g.Turn(V("FS"), g.Norm(went), t * 1.2f)))), () => g.If(upright, () => g.Set("FS", g.Norm(g.F(V3, "Slerp", ease, V("FS"), flat, Ease(9f))))));
                g.Put(V("SeatT"), T3, "rotation", g.F(Q, "Slerp", new[] { Q, Q, F1 }, g.Get(V("RigB"), T3, "rotation"), g.F(Q, "LookRotation", new[] { V3, V3 }, g.Flat(V("FS"), V("Base")), V("Base")), w));
                g.Put(V("SeatT"), T3, "position", g.F(V3, "Lerp", ease, g.Fn(V("RigB"), T3, "TransformPoint", dir, place), g.VAdd(at, g.Fn(V("SeatT"), T3, "TransformDirection", dir, place)), w));
            }, () => {
                g.If(upright, () => g.Set("FS", flat)); g.Put(V("SeatT"), T3, "rotation", g.Get(V("RigB"), T3, "rotation")); g.Put(V("SeatT"), T3, "localPosition", place);
                g.If(thrown | (V("Tilted") > .5f), () => Tilt(t, thrown, V("UpTo")));
            });
            Test(t); g.Put(V("Hud"), T3, "position", g.Get(V("SeatT"), T3, "position"));
        }));
        g.Each<FixedUpdate>(() => g.If(V("Riding") + V("Guest") > .5f, () => { Look(); g.If(g.Abs(V("Nudge")) > 0f, () => { g.Put(V("SeatT"), T3, "rotation", V("Rest")); Tip(g.Cross(V("VUp"), V("VF"))); }); }));
        g.Each<UV.LateUpdate>(() => g.If(V("Riding") + V("Guest") > .5f, () => {
            Look(); g.Set("Nudge", 0f);
            g.Put(V("Hud"), T3, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { V3, V3 }, V("VF"), V("VUp")));
            g.If(V("Tilted") < .5f, () => {
                g.Set("View", g.Norm(g.Flat(V("VF"), Vector3.up)));
                var dead = g.Let(g.Norm(g.Flat(V("FS"), Vector3.up))); var round = g.Let(V("Body3") * Mathf.Deg2Rad); X Trig(string f) => g.F(typeof(Mathf), f, new[] { F1 }, round); // in a spin the way ahead goes round too
                var off = g.Let(g.F(V3, "SignedAngle", new[] { V3, V3, V3 }, V("View"), g.VAdd(g.VMul(dead, Trig("Cos")), g.VMul(g.Cross(Vector3.up, dead), Trig("Sin"))), Vector3.up));
                g.If(g.Abs(off) > .5f, () => { g.Set("Nudge", g.Clamp(off * .08f, -1.6f, 1.6f)); g.Set("Rest", V("QWas")); Tip(g.VMul(V("VF"), g.F(typeof(Mathf), "Sign", new[] { F1 }, off))); });
            });
        }));
        // In a headset the body can ride too: lean to steer, crouch to tuck and load a jump, spring up to take off.
        // Read in LateUpdate, once the app has set the head on this frame's seat: any earlier the two are from different moments,
        // and at speed a still head seems to jump half a metre, which steers and jumps by itself.
        g.Each<UV.LateUpdate>(() => g.If((V("Riding") > .5f) & (V("Body2") > .5f) & (V("Body2") < 1.5f), () => {
            var t = g.Let(g.Get(null, typeof(Time), "deltaTime")); X Ease(float rate) => g.Clamp(t * rate, 0f, 1f);
            var me = g.Add(new GetLocalUserState()); var rel = g.Let(g.VSub(new X(me.userPosition), g.Get(V("Hud"), T3, "position")));
            g.Set("HeadS", g.Dot(rel, g.Cross(Vector3.up, V("View")))); g.Set("HeadU", g.Get(rel, V3, "y"));
            var vr = g.Add(new IsVR());
            g.If(new X(vr.valueOutputs.First()), () => {
                var hx = g.Let(V("HeadS")); var hy = g.Let(V("HeadU"));
                g.Set("Cal", V("Cal") + t); g.Set("Rise", g.Lerp(V("Rise"), (hy - V("HeadWas")) / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, t, .001f), .35f)); g.Set("HeadWas", hy);
                g.If(V("Cal") < 1.3f, () => { g.Set("HeadX", g.Pick(V("Cal") < .3f, hx, g.Lerp(V("HeadX"), hx, .1f))); g.Set("HeadY", g.Pick(V("Cal") < .3f, hy, g.Lerp(V("HeadY"), hy, .1f))); }, () => {
                    var side = g.Let(hx - V("HeadX")); var drop = g.Let(V("HeadY") - hy);
                    g.Set("HeadX", g.Mv(V("HeadX"), hx, t * .02f)); g.Set("HeadY", g.Mv(V("HeadY"), hy, t * g.Pick(drop < 0f, .3f, .01f)));
                    g.Set("BSteer", g.Lerp(V("BSteer"), g.Clamp(side - g.Clamp(side, -.07f, .07f), -.2f, .2f) * 5f, Ease(8f))); g.Set("BLean", g.Clamp((drop - .1f) * 5f, 0f, 1f));
                    g.If(drop > .17f, () => g.Set("BJump", 1f), () => g.If((drop < .09f) & (V("BJump") > .5f), () => { g.Set("BJump", 0f); g.If(V("Rise") < .45f, () => g.Set("Charge", 0f)); }));
                });
            });
        }));
        // Riding with the arms, and striking poses with them in the air. Which way is out: the hand that hangs lower steers there; standing sideways like a boarder, the front hand
        // points the way and the back hand swings behind. Hands together in front: tuck. Both thrown up: a jump, the harder the higher. All of it works sitting down, from the lap.
        // Hands are read against each other and against the head, never against the board, so the ride itself shakes nothing in here.
        g.Each<UV.LateUpdate>(() => g.If(V("Riding") > .5f, () => { var vr = g.Add(new IsVR()); g.If(new X(vr.valueOutputs.First()), () => {
            var t = g.Let(g.Get(null, typeof(Time), "deltaTime")); var me = g.Add(new GetLocalUserState()); var head = g.Let(new X(me.userPosition)); var over = g.Let(g.Cross(Vector3.up, V("View"))); X Low(X a, X b) => g.F(typeof(Mathf), "Min", new[] { F1, F1 }, a, b); X High(X a, X b) => g.F(typeof(Mathf), "Max", new[] { F1, F1 }, a, b);
            var l = g.Let(g.VSub(g.Get(V("HandL"), T3, "position"), head)); var r = g.Let(g.VSub(g.Get(V("HandR"), T3, "position"), head)); var ll = g.Let(g.Len(l)); var rl = g.Let(g.Len(r));
            g.If((ll < 1.3f) & (rl < 1.3f), () => {
                var d = g.Let(g.VSub(r, l)); var dx = g.Let(g.Dot(d, over)); var dz = g.Let(g.Dot(d, V("View"))); var dy = g.Let(g.Get(d, V3, "y")); var apart = g.Let(g.Len(d)); var ahead = g.Let((g.Dot(l, V("View")) + g.Dot(r, V("View"))) * .5f);
                var low = g.Let(Low(g.Get(l, V3, "y"), g.Get(r, V3, "y"))); var high = g.Let(High(g.Get(l, V3, "y"), g.Get(r, V3, "y"))); g.Set("ArmT", V("ArmT") + t);
                g.If(V("ArmT") < .5f, () => { g.Set("HWas", low); g.Set("HLow", low); g.Set("HVel", 0f); }, () => {
                    g.Set("HVel", g.Lerp(V("HVel"), (low - V("HWas")) / High(t, .001f), .35f)); g.Set("HWas", low); g.Set("HLow", g.Pick(low < V("HLow"), low, g.Mv(V("HLow"), low, t * .35f))); var lift = g.Let(low - V("HLow")); // the slower hand counts: both have to go up
                    var fly = g.Let((V("St") > .5f) & (V("St") < 1.5f) & (V("Air") > .3f));
                    g.If(V("Body2") > 1.5f, () => {
                        var tilt = g.Let(g.Lerp(g.Pick(dz > 0f, dx, dx * -1f), dy * -1f, g.Clamp((g.Abs(dx) - g.Abs(dz)) * 4f + .5f, 0f, 1f)));
                        g.Set("ASteer", g.Lerp(V("ASteer"), g.Clamp((tilt - g.Clamp(tilt, -.06f, .06f)) * 3.3f, -1f, 1f), g.Clamp(t * 9f, 0f, 1f))); g.Set("ATuck", g.Mv(V("ATuck"), g.Pick((apart < .34f) & (ahead > .22f), 1f, 0f), t * 3f));
                        g.Set("AFlip", g.Pick(fly & (ahead > .47f) & (apart < .7f), 1f, g.Pick(fly & (ahead < -.15f) & (low < -.3f), -1f, 0f))); // arms stretched ahead tip over forward, swung behind the back over backward
                        g.If((V("Armed") > .5f) & (lift > .2f) & (V("HVel") > .9f), () => { g.Set("Armed", 0f); g.If(V("Hold") < .5f, () => g.Set("Charge", g.Clamp((V("HVel") - .7f) * .45f, .1f, 1f))); }, () => g.If((lift < .08f) & (V("HVel") < .2f), () => g.Set("Armed", 1f)));
                    });
                    g.If(fly, () => {
                        // flapping like a chicken helps a little, for a while
                        g.If((V("HVel") > 1.1f) & (V("FDir") < .5f), () => g.Set("FDir", 1f), () => g.If((V("HVel") < -1.1f) & (V("FDir") > .5f), () => { g.Set("FDir", 0f); g.Set("Flaps", V("Flaps") + 1f); g.If(V("Flaps") < 8.5f, () => g.Set("Vel", g.VAdd(V("Vel"), g.VMul(Vector3.up, .8f)))); g.If(g.Abs(V("Flaps") - 3f) < .1f, () => g.Tell(new X((object)"pose:6"))); }));
                        var wings = (g.Dot(r, over) > .42f) & (g.Dot(l, over) < -.42f) & (g.Abs(dy) < .28f);
                        var p = g.Let(g.Pick((ahead > .47f) & (apart < .7f), 8f, g.Pick((ahead < -.15f) & (low < -.3f), 9f, g.Pick((ll < .24f) & (rl < .24f), 7f, g.Pick(Low(ll, rl) < .22f, 5f, g.Pick((apart < .17f) & (low > -.65f), 4f, g.Pick(low > .12f, 2f, g.Pick((high > .15f) & (low < -.2f), 3f, g.Pick(wings, 1f, 0f)))))))));
                        g.If(g.Abs(p - V("PoseN")) > .5f, () => { g.Set("PoseN", p); g.Tell(g.Text("pose:{0}", g.Int(p))); });
                    }, () => { g.Set("Flaps", 0f); g.Set("FDir", 0f); g.If(V("PoseN") > .5f, () => { g.Set("PoseN", 0f); g.Tell(new X((object)"pose:0")); }); });
                });
            }, () => { g.Set("ASteer", g.Mv(V("ASteer"), 0f, t * 3f)); g.Set("ATuck", 0f); g.Set("AFlip", 0f); g.Set("ArmT", 0f); }); // a hand out of sight steers nothing
        }); }));
        return g.g;
    }
    // One small graph for all boards, whoever rides them: how it looks and what it does to the snow
    static FlowGraph Board() {
        var g = new G { vars = new Dictionary<string, object>() }; X V(string n) => g.V(n);
        foreach (var n in new[] { "TWas", "Way", "Tail" }) g.vars[n] = n == "Way" ? Vector3.forward : Vector3.zero; foreach (var n in new[] { "Gear", "Told", "Sledge", "Drawn", "Turn", "Kick", "Heap", "Flew", "Dug", "Much", "Wet", "Lit", "Swam", "Crown", "FireT", "Burn", "BurnT", "BurnV", "Wade", "Wave", "Dash", "Shape", "Cave" }) g.vars[n] = 0f; foreach (var n in new[] { "Sunny", "Big" }) g.vars[n] = 1f;
        foreach (var k in g.vars) g.g.variables.Set(k.Key, k.Value);
        // these sit on the object: its own parts, its number, and what the ride's graph and the page know of it
        foreach (var n in Snow.Concat(new[] { "Own", "Looks", "Soft", "Ice", "OnR", "Fire", "Skis", "Local", "Twin", "RigA", "SeatBT", "SeatST", "SeatDT", "SeatPT", "SeatQT", "Rear", "Stunt", "StuntT", "StuntW", "Aboard", "Grab", "GrabW" })) { g.vars[n] = null; g.refs.Add(n); }
        void Its(string what, Action<X> body) => g.Hear("Board:" + what, v => { var i = g.Let(g.F(typeof(Mathf), "Floor", new[] { F1 }, v * .01f + .001f)); g.If(g.Abs(i - V("Own")) < .5f, () => body(g.Let(v - i * 100f))); }); // <board> * 100 + what
        // A special: under one's own feet the shape and material that show the ride (m, s, and its see-through light g, h), on everybody else's board the lighter ones (n, q, j, k). Until its file is here Looks has the stand-in under the same names
        void Dress(X v) { var own = g.Let(V("Local") > .5f); X It(string mine, string other) => g.Of(V("Looks"), g.Text("{0}{1}", g.Pick(own, new X((object)mine), new X((object)other)), g.Int(v)));
            g.Put(V("Look"), typeof(MeshFilter), "sharedMesh", It("m", "n")); g.Put(V("LookR"), typeof(Renderer), "sharedMaterial", It("s", "q")); g.Put(V("Glow"), typeof(MeshFilter), "sharedMesh", It("g", "j")); g.Put(V("GlowR"), typeof(Renderer), "sharedMaterial", It("h", "k")); g.Set("Told", g.Pick(own, 1f, 0f)); }
        g.Hear("Look:new", v => g.If(g.Abs(V("Gear") - (float)Later - .5f - v * 2f) < 1f, () => g.Set("Told", -1f))); // the file of that special is here: this board changes over with its next frame
        // every page says it, so everyone sees the same board: which number is what, see Later. Any other is none
        Its("gear", v => { var late = g.Let(IsSpecial(v)); var there = g.Let((v < 24.5f) | late); g.Set("Gear", v); g.Put(V("GlowR"), typeof(Renderer), "enabled", late); g.If(late, () => Dress(v)); g.If(there, () => { // Looks is one object for all boards, with the shapes (m0...) and their materials (s0...) on it
                g.If(!late, () => { g.Put(V("Look"), typeof(MeshFilter), "sharedMesh", g.Of(V("Looks"), g.Text("m{0}", g.Int(v)))); g.Put(V("LookR"), typeof(Renderer), "sharedMaterial", g.Of(V("Looks"), g.Text("s{0}", g.Int(v)))); });
                g.Set("Skis", g.Pick(TwoRails(g, v), 1f, 0f)); g.Set("Sledge", g.Pick(IsSled(v), 1f, 0f)); g.Set("Rear", 0f); }); g.Put(V("LookR"), typeof(Renderer), "enabled", there); });
        Its("soft", v => g.If(V("Local") < .5f, () => g.Set("Soft", v)));
        Its("fire", v => g.If(V("Local") < .5f, () => { g.Set("Fire", v); g.Set("FireT", 0f); }));
        Its("uber", v => g.If((V("Local") < .5f) & (v > .5f) & (v < 10.5f), () => { g.Set("Stunt", v); g.Set("StuntT", 0f); })); // its rider began a special; it runs to its end here by itself, whatever else is heard or not // its rider boosts; page/src/fire.ts says it again while it burns
        Its("grab", v => g.Set("Grab", v)); // the board comes up under the feet, tipped (0: back)
        g.Each<UV.Update>(() => g.If((V("Grab") > .5f) | (V("GrabW") > 0f), () => {
            g.Set("GrabW", g.Mv(V("GrabW"), g.Pick(V("Grab") > .5f, 1f, 0f), g.Get(null, typeof(Time), "deltaTime") * 7f)); var w = g.Let(g.F(typeof(Mathf), "SmoothStep", new[] { F1, F1, F1 }, 0f, 1f, V("GrabW")));
            var tip = g.Let(g.Pick(V("Grab") < 1.5f, Tips[0], g.Pick(V("Grab") < 2.5f, Tips[1], g.Pick(V("Grab") < 3.5f, Tips[2], g.Pick(V("Grab") < 4.5f, Tips[3], Tips[4])))));
            var shift = g.Let(g.Pick(V("Grab") < 1.5f, Shifts[0], g.Pick(V("Grab") < 2.5f, Shifts[1], g.Pick(V("Grab") < 3.5f, Shifts[2], g.Pick(V("Grab") < 4.5f, Shifts[3], Shifts[4])))));
            var up = g.Let(g.VAdd(g.VMul(shift, w), new Vector3(0, -.85f, 0)));
            foreach (var part in new[] { g.Get(V("Look"), typeof(MeshFilter), "transform"), g.Get(V("Glow"), typeof(MeshFilter), "transform") }) { g.Put(part, T3, "localEulerAngles", g.VMul(tip, w)); g.Put(part, T3, "localPosition", up); }
        }));
        // A special: the board itself and the prop of the move, bent and thrown about by their shaders alone (AlpStunt.hlsl says how the scale carries the numbers). Its own rider's graph says how far it is, the others' boards count for themselves.
        // Nothing here turns or carries anybody: at its end, sooner on the snow, both are what they were
        void Special(X at, X t) {
            X Soft(X x) { var w = g.Let(g.Clamp(x, 0f, 1f)); return w * w * (3f - w * 2f); } var m = g.Let(V("Stunt")); var up = g.Let(g.Get(V("RigB"), T3, "up")); var cable = g.Let(g.Abs(m - 4f) < .5f); var look = g.Let(g.Get(V("LookR"), typeof(Renderer), "transform"));
            g.If(g.Abs(m - V("Shape")) > .5f, () => { g.Set("Shape", m); g.Put(V("Prop"), typeof(MeshFilter), "sharedMesh", g.Of(V("Looks"), g.Text("u{0}", g.Int(m)))); g.Call(g.Get(V("Prop"), typeof(MeshFilter), "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)true)); });
            var ray = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, at, Vector3.down, null, 30f, new X((object)Ground), new X((object)QueryTriggerInteraction.Ignore)); var hit = new X(ray.outputParameters.Values.First()); var on = g.Let(new X(ray.result));
            var n = g.Let(g.Pick(on, g.Get(hit, typeof(RaycastHit), "normal"), Vector3.up)); var room = g.Let(g.Pick(on, g.Dot(g.VSub(at, g.Get(hit, typeof(RaycastHit), "point")), n) - g.Dot(up, n) * .85f, 7.9f)); // from the middle of the deck
            g.If(V("Local") < .5f, () => g.Set("StuntT", V("StuntT") + t * g.Pick((room < .25f) & (V("StuntT") > .12f), 6f, 1f / g.Of(V("Looks"), g.Text("ul{0}", g.Int(m)))))); var s = g.Let(g.Clamp(V("StuntT"), 0f, 1f));
            g.If(V("Sledge") > .5f, () => { X When(int k) => g.Pick(m > 9.5f, (float)UberMoves["shift"]["10"][0][k], (float)UberMoves["shift"]["9"][0][k]); var a = g.Let(When(0)); var c = g.Let(When(2)); g.Set("StuntW", Soft((s - a) / (When(1) - a)) * (1f - Soft((s - c) / (When(3) - c))));
                g.If(V("Aboard") < .5f, () => { for (int i = 0; i < 3; i++) g.Put(V(Places[i].seat + "T"), T3, "localPosition", g.VAdd(Places[i].at, g.VMul(g.Pick(m > 9.5f, Lifts(10, i), Lifts(9, i)), V("StuntW")))); }); });
            g.If(s > .9999f, () => { g.Set("Stunt", 0f); g.Set("StuntW", 0f); g.Set("Shape", 0f); g.Put(look, T3, "localScale", Vector3.one); g.Call(g.Get(V("Prop"), typeof(MeshFilter), "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)false)); }, () => {
                X Level(X v) => g.Norm(g.Flat(v, Vector3.up)); var way = g.Let(Level(V("Way"))); var slope = g.Dot(n, g.Pick(cable, way, Level(g.Cross(g.Get(V("RigB"), T3, "right"), Vector3.up))));
                var extra = g.Pick(cable, g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, g.F(V3, "SignedAngle", new[] { V3, V3, V3 }, Level(g.Get(V("RigB"), T3, "forward")), way, Vector3.up) / 360f, 1f), g.Clamp(room, .05f, 7.9f) / 8f);
                var size = g.Let(g.F(V3, ".ctor", new[] { F1, F1, F1 }, m + 8f + (V("Local") * 2f + V("Skis") + (g.Clamp(slope, -.95f, .95f) * .5f + .5f) * .98f) * .25f, s + 6f, extra * .98f + 5.01f)); g.Put(look, T3, "localScale", size); g.Put(g.Get(V("Prop"), typeof(MeshFilter), "transform"), T3, "localScale", size); });
        }
        // --- what the board does to the snow, on every player's screen: each copy finds the snow under its own board, whoever rides it ---
        g.Each<UV.Update>(() => {
            g.If((V("Gear") > Later - .5f) & (V("Stunt") < .5f), () => g.If(IsSpecial(V("Gear")) & (g.Abs(V("Told") - V("Local")) > .5f), () => Dress(V("Gear")))); // it became one's own, or somebody else's, or its shape came: never in the middle of a special trick
            // on everyone else's screen the board turns as its rider's does, and flies off when theirs does; less than that is only the two of them arriving a moment apart
            g.If(V("Local") < .5f, () => { g.Put(V("RigB"), T3, "localRotation", g.Get(V("Twin"), T3, "localRotation"));
                // a sled never leaves its riders. Standing on its tails, its middle is higher up than the ride's own point: worked out from the snow, for what the two of them arrive apart is as much
                g.If(V("Sledge") > .5f, () => { var hub = g.Let(g.Get(V("RigA"), T3, "position")); var fwd = g.Let(g.Get(V("RigB"), T3, "forward")); var feel = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, hub, Vector3.down, null, Hip + .45f, new X((object)Ground), new X((object)QueryTriggerInteraction.Ignore));
                    var sn = g.Let(g.Pick(new X(feel.result), g.Get(new X(feel.outputParameters.Values.First()), typeof(RaycastHit), "normal"), Vector3.up)); g.Set("Rear", g.Mv(V("Rear"), g.Pick(new X(feel.result) & (g.Dot(fwd, sn) > .13f) & (g.Dot(g.Get(V("RigB"), T3, "up"), sn) > .7f), 1f, 0f), g.Get(null, typeof(Time), "deltaTime") * 6f));
                    g.If(V("Rear") > .001f, () => g.Put(V("RigB"), T3, "position", g.VAdd(hub, g.VMul(g.VSub(g.VAdd(g.VMul(sn, Tails.y), g.VMul(g.Norm(g.Flat(fwd, sn)), Tails.z)), g.Fn(V("RigB"), T3, "TransformDirection", new[] { V3 }, Tails)), V("Rear")))), () => g.Put(V("RigB"), T3, "localPosition", Vector3.zero));
                }, () => { var off = g.Let(g.Get(V("Twin"), T3, "localPosition")); g.Put(V("RigB"), T3, "localPosition", g.VMul(off, g.Clamp((g.Len(off) - .2f) * 5f, 0f, 1f)));
                g.If((g.Len(off) > .3f) | (g.Len(g.Get(V("SeatBT"), T3, "localPosition")) > .01f), () => { foreach (var part in new[] { "SeatBT", "SeatST" }) g.Put(V(part), T3, "position", g.Get(V("RigA"), T3, "position")); }); }); }); // the seats stay where the rider is
            var at = g.Let(g.Get(V("RigB"), T3, "position")); var went = g.Let(g.Len(g.VSub(at, V("TWas")))); var t = g.Let(g.Get(null, typeof(Time), "deltaTime"));
            g.If(V("Stunt") > .5f, () => Special(at, t));
            void Shown(string n, bool on) => g.Call(g.Get(V(n), T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)on));
            void Settle() { foreach (var n in new[] { "Wing", "Bow" }) { var now = g.Let(g.Get(V(n), T3, "localScale")); g.Put(V(n), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, g.Get(now, V3, "x") * .82f + .002f, n == "Bow" ? g.Get(now, V3, "y") : g.Get(now, V3, "y") * .82f + .002f, g.Get(now, V3, "z"))); } } // the thrown snow falls back
            void Dry() => g.If(V("Lit") > .5f, () => { g.Set("Lit", 0f); g.Set("Much", 0f); Shown("Spray", false); });
            g.If(went > .004f, () => {
                var way = g.Let(g.VMul(g.VSub(at, V("TWas")), 1f / went)); var pace = g.Let(went / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, t, .004f));
                g.Set("TWas", at);
                InvokeMember Ray(X from, X to, X far) => g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, from, to, null, far, new X((object)Ground), new X((object)QueryTriggerInteraction.Ignore));
                var ray = Ray(at, Vector3.down, V("Rear") * .8f + (Hip + .4f)); var hit = new X(ray.outputParameters.Values.First()); var soft = g.Let(V("Soft"));
                // In the ice tunnel (PracticeBuild Ride0 to 3) no board throws snow or cuts a groove, whoever rides it: the tube's wall would cut every cloud off along a straight line. What still flies along from outside goes too
                void Ice(X on) { var tube = g.Let(g.Fn(g.Get(g.Get(on, typeof(RaycastHit), "transform"), T3, "name"), typeof(string), "StartsWith", new[] { typeof(string) }, new X((object)"Ride")));
                    g.If(tube & (V("Cave") < .5f), () => { g.Set("Cave", 1f); g.Call(V("Wake"), Ps, "Clear", Type.EmptyTypes); g.Put(V("Wing"), T3, "localScale", new Vector3(.002f, .002f, 1f)); g.Put(V("Bow"), T3, "localScale", new Vector3(.002f, 1f, 1f)); }); g.If(!tube, () => g.Set("Cave", 0f)); }
                g.If(new X(ray.result), () => Ice(hit), () => { var deep = Ray(at, Vector3.down, 14f); g.If(new X(deep.result), () => Ice(new X(deep.outputParameters.Values.First()))); }); // whoever flies in at the mouth is in the ice before the board touches it
                // on a rail? Its own rider's graph says so; for a friend's board the rail is felt for
                g.If(V("Local") > .5f, () => { }, () => { var bar = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, at, Vector3.down, null, Hip + .35f, new X((object)(1 << RailLayer)), new X((object)QueryTriggerInteraction.Collide)); g.Set("OnR", g.Pick(new X(bar.result) & (pace > 6f), 1f, 0f)); });
                g.If(new X(ray.result) & (went < 5f) & (V("Ice") < .5f) & (V("Cave") < .5f) & (V("OnR") < .5f) & ((soft < .5f) | ((soft > 1.4f) & (soft < 2.5f))), () => { // a longer step is a ride brought back to the start, not a track
                    var n = g.Let(g.Get(hit, typeof(RaycastHit), "normal"));
                    // The groove begins where the board has left the snow, not under it and never in front: at its tail, or just behind its edge when it slides sideways
                    var back = g.Let(g.VMul(way, -.30f - g.Abs(g.F(V3, "Dot", new[] { V3, V3 }, way, g.Get(V("RigB"), T3, "forward"))) * .50f)); var ray2 = Ray(g.VAdd(at, back), Vector3.down, Hip + 1.1f); var hit2 = new X(ray2.outputParameters.Values.First());
                    g.If(new X(ray2.result), () => g.Set("Tail", g.Get(hit2, typeof(RaycastHit), "point")), () => g.Set("Tail", g.VAdd(g.Get(hit, typeof(RaycastHit), "point"), g.Flat(back, n))));
                    g.Put(V("Track"), T3, "position", g.VAdd(V("Tail"), g.VMul(n, .025f))); g.Put(V("Track"), T3, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { V3, V3 }, g.VMul(n, -1f), way)); // its back to the sky: the bank and the thrown snow hang on it turned round 
                    // A trail can't be broken: Unity goes on through a jump and only makes it thin, which the groove's shader, laying it out to full width, can't see.
                    // So a jump runs it deep under the mountain: straight down at the lip, across, and up again where the board lands.
                    g.If(V("Soft") > .5f, () => g.If(V("Drawn") > .5f, () => { g.Set("Drawn", 0f); g.Put(V("Line"), T3, "position", g.VAdd(g.Get(V("Line"), T3, "position"), new Vector3(0, -150, 0))); }), () => // water sprays like snow, but keeps no groove
                    g.If(V("Drawn") > .5f, () => g.Put(V("Line"), T3, "position", g.Get(V("Track"), T3, "position")), () => { // touching down: a board leaves one groove, skis leave two
                        g.Set("Drawn", 1f); g.Set("Kick", g.Clamp(V("Flew") * .6f - .08f, 0f, 1.1f)); g.Set("Flew", 0f);
                        g.If(V("Skis") > .5f, () => g.Put(V("TrackR"), typeof(Renderer), "sharedMaterial", V("MatS")), () => g.Put(V("TrackR"), typeof(Renderer), "sharedMaterial", V("MatB")));
                        g.Put(V("Line"), T3, "position", g.VAdd(g.Get(V("Track"), T3, "position"), new Vector3(0, -150, 0)));
                    }));
                    var sun = Ray(at, new Vector3(-.5505f, .4204f, .7206f), 160f); g.Set("Sunny", g.Mv(V("Sunny"), g.Pick(new X(sun.result), 0f, 1f), t * 5f));
                    // how hard the path bends says how much powder the edge throws up
                    var bend = g.F(V3, "Dot", new[] { V3, V3 }, g.VSub(way, V("Way")), g.F(V3, "Cross", new[] { V3, V3 }, n, way)) * pace / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, t, .004f);
                    g.Set("Turn", g.Lerp(V("Turn"), g.Clamp(bend * .075f, -1f, 1f), g.Clamp(t * 7f, 0f, 1f))); g.Set("Way", way); g.Set("Kick", g.Mv(V("Kick"), 0f, t * 1.7f)); g.Set("Heap", g.Lerp(V("Heap"), g.Clamp(pace * .07f, 0f, 1f), g.Clamp(t * 7f, 0f, 1f)));
                    // powder, and nothing but powder: a bow wave at the nose, a fan off the edge that carves, a splash all round where a jump comes down
                    var both = g.Let(V("Heap") * .26f + V("Kick") + .01f); var fast = g.Let(g.F(typeof(Mathf), "Floor", new[] { F1 }, g.Clamp(pace, 1f, 60f)) + .05f + V("Sunny") * .9f); var hard = g.Let(g.Abs(V("Turn"))); var snow = g.Let(g.Pick(soft > .5f, 0f, 1f)); // on the lake it is the water that flies, not powder
                    g.Put(V("Bow"), T3, "position", g.VAdd(g.Get(hit, typeof(RaycastHit), "point"), g.VMul(back, -1f), g.VMul(n, .03f)));
                    g.Put(V("Bow"), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, (g.Clamp(pace * .034f, 0f, .9f) + V("Kick") * .4f + hard * .25f) * snow + .002f, 1f + V("Turn") * .9f, fast));
                    g.Put(V("Wing"), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, (both + g.Clamp(V("Turn") * 1.25f, 0f, 1.2f)) * snow + .002f, (both + g.Clamp(V("Turn") * -1.25f, 0f, 1.2f)) * snow + .002f, fast));
                    // the cloud that hangs behind the board
                    g.Set("Dug", V("Dug") + went * (1f + g.Abs(V("Turn")) * 1.6f + g.Clamp(V("Fire"), 0f, 1f) * .8f)); g.If((V("Dug") > 1.7f) & (soft < .5f), () => { g.Set("Dug", 0f); g.Call(V("Wake"), Ps, "Emit", new[] { typeof(int) }, new X((object)1)); });
                }, () => { g.If(V("Drawn") > .5f, () => { g.Set("Drawn", 0f); g.Put(V("Line"), T3, "position", g.VAdd(g.Get(V("Line"), T3, "position"), new Vector3(0, -150, 0))); }); g.Set("Flew", g.Pick(new X(ray.result), 0f, V("Flew") + t)); g.Set("Turn", 0f); g.Set("Heap", 0f); g.Set("Way", way); Settle(); });
                // sparks where steel meets rock, planks or a rail, and water where it meets the lake
                var floor = g.Let(new X(ray.result) & (went < 5f)); var rail = g.Let(V("OnR") > .5f); var lake = g.Let((soft > 1.8f) & (soft < 2.2f)); var wet = g.Let(floor & lake & !rail); var bare = floor & !rail & (V("Ice") < .5f) & ((soft > 2.5f) | (g.Abs(soft - 1f) < .3f));
                var goal = g.Let(g.Pick(rail, g.Clamp(pace * .07f, .5f, 1f), g.Pick(wet, g.Clamp((pace - 3f) * .06f, 0f, 1f), g.Pick(bare, g.Clamp((pace - 3f) * .09f, 0f, 1f) * g.Pick(soft < 1.5f, .75f, 1f), 0f))));
                g.If(goal > 0f, () => g.Set("Wet", g.Pick(wet, 1f, 0f))); g.Set("Much", g.Mv(V("Much"), goal, t * g.Pick(goal > V("Much"), 14f, 4.5f)));
                g.If(V("Much") > .01f, () => {
                    g.If(V("Lit") < .5f, () => { g.Set("Lit", 1f); g.Set("Wade", pace); g.Set("Wave", 0f); g.Put(V("Scrape"), Au, "mute", (V("Local") > .5f) | wet); Shown("Spray", true); }); // the sparks bring their own scraping, for everybody but the one who rides: they hear their own
                    var foot = g.Let(g.Pick(floor & !rail, g.VAdd(g.Get(hit, typeof(RaycastHit), "point"), g.VMul(Vector3.up, g.Pick(lake, .15f, .02f))), g.VAdd(at, new Vector3(0, -.87f, 0)))); // the water stands a hand's width above the floor that carries the rider
                    g.Put(V("Spray"), T3, "position", foot); g.Put(V("Spray"), T3, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { V3, V3 }, way, g.Pick(floor & !rail, g.Get(hit, typeof(RaycastHit), "normal"), Vector3.up)));
                    g.Set("Wade", g.Lerp(V("Wade"), g.Clamp(pace, 1f, 60f), g.Clamp(t * 6f, 0f, 1f))); var swims = g.Let(V("Wet") > .5f); g.Set("Wave", g.Pick(swims, g.Mv(V("Wave"), 1.5f, t), 0f)); X Whole(X q) => g.F(typeof(Mathf), "Floor", new[] { F1 }, q); // the head of AlpSpray.shader says how the numbers are packed
                    g.Put(V("Spray"), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("Much") + .01f, g.Pick(swims, (Whole(V("Sunny") * 4f + .5f) + Whole(V("Wave") * 10f + .01f) * 5f + (V("Turn") + 1f) * .45f + .05f) * .1f + 2f, V("Sunny") + .01f), g.Pick(swims, V("Wade"), Whole(g.Clamp(pace, 1f, 60f)) + .25f)));
                }, Dry);
                // into the lake, or down on it again after a hop: one big splash that stays where it happened
                g.If(wet & (pace > 6f) & ((V("Swam") < .5f) | (V("Flew") > .3f)), () => {
                    g.Set("Big", g.Clamp(pace * .04f + V("Flew") * .25f, .5f, 1f)); g.Set("Crown", 1f); g.Set("Dash", g.F(typeof(Mathf), "Floor", new[] { F1 }, g.Clamp(pace, 1f, 60f)) + 1f + V("Sunny") * .9f); Shown("Splash", true);
                    g.Put(V("Splash"), T3, "position", g.VAdd(g.Get(hit, typeof(RaycastHit), "point"), g.VMul(way, .5f), new Vector3(0, .15f, 0))); g.Put(V("Splash"), T3, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { V3, V3 }, g.Norm(g.Flat(way, Vector3.up)), Vector3.up));
                });
                g.If(wet, () => { g.Set("Swam", 1f); g.Set("Flew", 0f); }, () => g.If(lake, () => { }, () => g.Set("Swam", 0f)));
            }, () => { Dry(); g.If(V("Heap") > .05f, () => { g.Set("Heap", g.Mv(V("Heap"), 0f, t * .8f)); Settle(); }); }); // standing still, it settles
            // the flames of a friend's boost. Whoever rides sees their own on the board, the others see it from behind
            g.If(V("Local") < .5f, () => { g.Set("FireT", V("FireT") + t); g.If(V("FireT") > 2.6f, () => g.Set("Fire", 0f)); });
            var burns = g.Let((V("Fire") > .5f) & (g.Abs(V("Fire") - 2f) > .5f) & (V("Local") < .5f)); g.Set("Burn", g.Mv(V("Burn"), g.Pick(burns, g.Pick(g.Abs(V("Fire") - 3f) < .5f, .3f, 1f), 0f), t * g.Pick(burns, 7f, 2.6f))); // a special (2) has its own show; an endless boost (3) glows on between two bursts
            g.If(V("Burn") > .01f, () => {
                g.If(V("BurnT") < .0001f, () => Shown("Blaze", true)); g.Set("BurnT", V("BurnT") + t + .0001f); g.Set("BurnV", g.Lerp(V("BurnV"), g.Clamp(went / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, t, .004f), 1f, 45f), g.Clamp(t * 6f, 0f, 1f)));
                g.Put(V("Blaze"), T3, "position", g.VAdd(at, new Vector3(0, -.80f, 0), g.VMul(V("Way"), -.74f))); g.Put(V("Blaze"), T3, "rotation", g.F(typeof(Quaternion), "LookRotation", new[] { V3, V3 }, V("Way"), Vector3.up));
                g.Put(V("Blaze"), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("Burn"), 1f + g.Clamp(V("BurnT") * 1.4f, 0f, 1f), V("BurnV")));
            }, () => g.If(V("BurnT") > 0f, () => { g.Set("BurnT", 0f); Shown("Blaze", false); }));
            g.If(V("Crown") > 0f, () => { g.Set("Crown", g.Mv(V("Crown"), 0f, t * .75f)); g.Put(V("Splash"), T3, "localScale", g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("Big") + .01f, V("Crown") + .01f, V("Dash"))); g.If(V("Crown") < .001f, () => Shown("Splash", false)); });
        });

        return g.g;
    }
    // Board tricks, in the order of their numbers (page/src/tricks.ts, TOYS). How far it goes: right, up, ahead in metres. How far it turns on the way: pitch, heading, roll in degrees.
    // Then: how far it tips up on the way, how many times it goes out and back, and how far it circles round the rider.
    static readonly (Vector3 move, Vector3 turn, Vector3 how)[] Toys = {
        (new(0, -.35f, .25f), new(0, 0, 720), new(0, 1, 0)), (new(0, 2.1f, 2.1f), new(0, 1080, 0), new(0, 1, 0)), (new(1.2f, .7f, 7f), new(0, 1440, 0), new(0, 1, 0)), (new(0, -2.6f, 1.6f), new(720, 0, 0), new(0, 1, 0)),
        (new(0, 2.0f, 1.9f), new(0, 2160, 0), new(-14, 1, 0)), (new(1.5f, .9f, 0), new(0, 360, 0), new(-88, 1, 1.5f)), (new(0, 1.0f, 1.5f), new(0, 1440, 0), new(-85, 1, 0)), (new(0, .75f, 2.2f), new(0, 360, 0), new(-25, 3, 0)) };
    public static ScriptGraphAsset Save(string path, bool board = false) {
        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path));
        var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>();
        a.graph = board ? Board() : Build(); if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a;
    }
    // Pace riders: one message starts or clears all three on this player's machine only.
    // what changes with the mountain: the sky and the light on people (0 day, 1 ember, 2 spring), and the mountain on the hut's table, which takes 1.8 s to turn into the next.
    // The table shows MapA turning into MapB, Map tells how far; picked again meanwhile, it hurries and then goes on to the newest choice
    public static ScriptGraphAsset SaveWorld(string path) {
        var g = new G(); foreach (var n in new[] { "Map", "MapA", "MapB", "MapTo", "Msg" }) { g.vars[n] = n == "Msg" ? "" : (object)0f; g.g.variables.Set(n, g.vars[n]); }
        g.Hear("World:slope", w => { var v = g.Let(g.Pick(w > 2.5f, new X((object)0f), w)); /* the mountains after the third share the first one's golden day; their own skies come with them */ g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)"_AlpMood"), v);
            g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)"_RailShift"), g.F(typeof(BS.SyncedClock), "Phase01", new[] { typeof(double) }, new X((object)3600.0)) * 3600f - g.Get(null, typeof(Time), "time")); // the trains run by the room's clock: everyone sees them in the same place
             g.Put(null, typeof(RenderSettings), "ambientLight", g.Pick(v > 1.5f, new X((object)new Color(.66f, .74f, .86f)), g.Pick(v > .5f, new X((object)new Color(.52f, .36f, .42f)), new X((object)new Color(.62f, .66f, .82f))))); });
        // the page paints the chalk on the hut's boards: it asks for its size once its sheet stands, and the new picture goes to Alpspace/Chalk
        { var e = g.Add(new OnJsReturnValue()); e.defaultValues[e.id.key] = "Chalk:sheet"; g.On(e, e.trigger); var u = g.Add(new SetWorldBrowserSize()); var sheet = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText("Assets/Alpspace/HutPlay/chalk.json"))["sheet"]; u.defaultValues[u.width.key] = (int)sheet["width"]; u.defaultValues[u.height.key] = (int)sheet["height"]; g.Do(u.inputTrigger, u.outputTrigger); }
        { var e = g.Add(new OnWorldBrowserTexture()); g.On(e, e.trigger); g.Call(null, typeof(Shader), "SetGlobalTexture", new[] { typeof(string), typeof(Texture) }, new X((object)"_AlpChalk"), new X(e.result)); g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)"_AlpChalkOn"), new X((object)1f)); }
        g.Hear("Map:show", v => g.Set("MapTo", v));
        void Show(string name, string v) => g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)name), g.V(v));
        g.Each<Update>(() => g.If(g.Abs(g.V("MapA") - g.V("MapB")) > .5f, () => {
            g.Set("Map", g.Mv(g.V("Map"), 1f, g.Get(null, typeof(Time), "deltaTime") * g.Pick(g.Abs(g.V("MapTo") - g.V("MapB")) > .5f, 1.6f, .5556f)));
            g.If(g.V("Map") > .999f, () => { g.Set("MapA", g.V("MapB")); g.Set("Map", 0f); Show("_TableA", "MapA"); }); Show("_TableMap", "Map");
        }, () => g.If(g.Abs(g.V("MapTo") - g.V("MapA")) > .5f, () => { g.Set("MapB", g.V("MapTo")); Show("_TableB", "MapB"); })));
        return Keep(g, path);
    }
    // The wall of boards and skis (Alpspace/Rack). open: the designs earned, one bit each; what is new melts out of its ice once the player is back and looking.
    // The wall has twelve places and more designs than that: page says which twelve, and open and pick are places on it. kind 0 boards, 1 skis; pick: the place of the design ridden
    // show: the board or skis turning in the frame, 0 to 23; a special (Later on) is the frame's part 24 and gets its shape from Looks; from 100 on its shape is not here yet and part 25 shows its picture
    // the special that waits on a mountain (AL_Find): look is its number, and it turns slowly until it is taken
    public static ScriptGraphAsset SaveFind(string path) {
        var g = new G(); g.vars["Late"] = -1f; g.g.variables.Set("Late", -1f); foreach (var n in new[] { "Looks", "F", "R", "GF", "GR", "Turn" }) { g.vars[n] = null; g.refs.Add(n); }
        void Wear() { X It(string k) => g.Of(g.V("Looks"), g.Text(k + "{0}", g.Int(g.V("Late")))); g.Put(g.V("F"), typeof(MeshFilter), "sharedMesh", It("n")); g.Put(g.V("R"), typeof(Renderer), "sharedMaterial", It("q")); g.Put(g.V("GF"), typeof(MeshFilter), "sharedMesh", It("j")); g.Put(g.V("GR"), typeof(Renderer), "sharedMaterial", It("k")); }
        g.Hear("Find:look", v => { g.Set("Late", g.Pick(IsSpecial(v), v, -1f)); g.If(g.V("Late") > 0f, Wear); }); g.Hear("Look:new", v => g.If(g.V("Late") > 0f, Wear));
        g.Each<Update>(() => g.Put(g.V("Turn"), T3, "localRotation", g.F(typeof(Quaternion), "Euler", new[] { F1, F1, F1 }, 0f, g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, g.Get(null, typeof(Time), "time") * 50f, 360f), 0f)));
        return Keep(g, path);
    }
    // In the file of a special: as soon as it stands in the world it puts its shapes and materials into the scene's Looks, over the stand-ins. A file cannot name anything in the scene, so it feels for the box Looks has far below the hut
    public static readonly string[] HereKeys = { "m", "s", "g", "h", "n", "q", "j", "k", "c", "d", "p", "y" };
    public static ScriptGraphAsset SaveHere(string path, Vector3 above) {
        var g = new G(); foreach (var n in HereKeys.SelectMany(k => new[] { k + "0", k + "1" }).Append("First")) { g.vars[n] = null; g.refs.Add(n); } var e = g.Add(new UV.Start()); g.On(e, e.trigger);
        var ray = g.Call(null, typeof(Physics), "Raycast", new[] { V3, V3, typeof(RaycastHit).MakeByRefType(), F1, typeof(int), typeof(QueryTriggerInteraction) }, above, Vector3.down, null, 20f, new X((object)(1 << 5)), new X((object)QueryTriggerInteraction.Collide)); var hit = new X(ray.outputParameters.Values.First());
        g.If(new X(ray.result), () => { var looks = g.Let(g.Get(g.Get(hit, typeof(RaycastHit), "collider"), typeof(Component), "gameObject")); for (int i = 0; i < 2; i++) foreach (var k in HereKeys) g.SetOf(looks, g.Text(k + "{0}", g.Int(g.V("First") + (float)i)), g.V(k + i)); });
        return Keep(g, path);
    }
    const float TurnBy = 43f; // degrees a second, as AlpGear turns the others in the frame (_Turn)
    // the board TRICK SCHOOL (tools/SchoolBuild.cs): what the page says goes on to its shaders, and a trick that is opened runs twice and comes to rest. At rest nothing is worked out here
    public static ScriptGraphAsset SaveSchool(string path, int crew) {
        var g = new G(); g.vars["At"] = 9f; g.g.variables.Set("At", 9f); foreach (var n in new[] { "Crew", "Prop", "Mesh", "Root" }) { g.vars[n] = null; g.refs.Add(n); } for (int i = 1; i < 11; i++) { g.vars["p" + i] = null; g.refs.Add("p" + i); }
        void Share(string name, X v) => g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)name), v); void On(string who, X v) => g.Call(g.V(who), typeof(GameObject), "SetActive", new[] { typeof(bool) }, v);
        g.Each<UV.Start>(() => { Share("_SchoolAt", 9f); Share("_SchoolPick", -1f); Share("_SchoolClip", 0f); Share("_SchoolPage", 0f); });
        foreach (var n in new[] { "Page", "Pick", "Done", "Shut", "Keys", "Arrow", "Mine", "Icons", "Steer", "Steady", "Radio", "Career" }) g.Hear("School:" + n.ToLowerInvariant(), v => Share("_School" + n, v));
        g.Hear("School:size", v => g.Put(g.V("Root"), T3, "localScale", g.VMul(Vector3.one, g.Clamp(v, .2f, 1f)))); // smaller beside a lane of the trick ramp
        g.Hear("School:clip", v => { Share("_SchoolClip", v); On("Crew", v > crew - .5f); });
        g.Hear("School:prop", v => { var there = (v > .5f) & (v < 10.5f); On("Prop", there); g.If(there, () => { for (int i = 1; i < 11; i++) { int k = i; g.If(g.Abs(v - (float)k) < .5f, () => g.Put(g.V("Mesh"), typeof(MeshFilter), "sharedMesh", g.V("p" + k))); } }); });
        g.Hear("School:play", v => { g.Set("At", 0f); Share("_SchoolAt", 0f); });
        g.Each<Update>(() => g.If(g.V("At") < 3f, () => { g.Set("At", g.V("At") + g.Get(null, typeof(Time), "deltaTime") * .45f); Share("_SchoolAt", g.V("At")); }));
        return Keep(g, path);
    }
    public static ScriptGraphAsset SaveRack(string path) {
        var g = new G(); foreach (var (n, v) in new (string, object)[] { ("Open", 1f), ("Was", 1f), ("Thaw", 1f), ("Kind", 0f), ("KindTo", 0f), ("Shown", 0f), ("Told", 0f), ("Page", 0f), ("Out", 0f), ("Late", -1f), ("Msg", "") }) { g.vars[n] = v; g.g.variables.Set(n, v); } foreach (var n in new[] { "Hero", "Looks", "F", "R", "GF", "GR", "Turn" }) { g.vars[n] = null; g.refs.Add(n); }
        void Share(string name, X v) => g.Call(null, typeof(Shader), "SetGlobalFloat", new[] { typeof(string), typeof(float) }, new X((object)name), v);
        void Part(X i, bool on) { var part = g.Fn(g.V("Hero"), T3, "GetChild", new[] { typeof(int) }, g.Int(i)); g.Call(g.Get(part, T3, "gameObject"), typeof(GameObject), "SetActive", new[] { typeof(bool) }, new X((object)on)); }
        void All() { Share("_RackOpen", g.V("Open")); Share("_RackWas", g.V("Was")); Share("_RackThaw", g.V("Thaw")); Share("_RackSkis", g.V("Kind")); Share("_RackPage", g.V("Page")); Share("_RackOut", g.V("Out")); }
        g.Each<UV.Start>(() => All());
        g.Hear("Rack:page", v => g.If(g.Abs(v - g.V("Page")) > .5f, () => { g.Set("Page", v); g.Set("Out", 1f); g.Set("Told", 0f); All(); }));
        g.Hear("Rack:open", v => { g.If(g.Abs(v - g.V("Open")) > .5f, () => { g.Set("Was", g.V("Open")); g.Set("Open", v); g.Set("Thaw", g.Pick(g.V("Told") > .5f, -2.2f, 1f)); }); g.Set("Told", 1f); All(); });
        g.Hear("Rack:kind", v => g.Set("KindTo", v)); g.Hear("Rack:pick", v => Share("_RackPick", v));
        void Wear() { X It(string k) => g.Of(g.V("Looks"), g.Text(k + "{0}", g.Int(g.V("Late")))); g.Put(g.V("F"), typeof(MeshFilter), "sharedMesh", It("m")); g.Put(g.V("R"), typeof(Renderer), "sharedMaterial", It("s")); g.Put(g.V("GF"), typeof(MeshFilter), "sharedMesh", It("g")); g.Put(g.V("GR"), typeof(Renderer), "sharedMaterial", It("h")); }
        g.Hear("Rack:show", v => { Part(g.V("Shown"), false); g.Set("Late", g.Pick(IsSpecial(v), v, -1f)); g.Set("Shown", g.Pick(v < 23.5f, v, g.Pick(v < 99.5f, 24f, 25f))); g.If(g.V("Late") > 0f, Wear); Share("_RackShow", v - 100f - (float)Later); Part(g.V("Shown"), true); });
        g.Hear("Look:new", v => g.If(g.V("Late") > 0f, Wear));
        g.Each<Update>(() => {
            g.If(g.Abs(g.V("Kind") - g.V("KindTo")) > .0001f, () => { g.Set("Kind", g.Mv(g.V("Kind"), g.V("KindTo"), g.Get(null, typeof(Time), "deltaTime") * .9f)); Share("_RackSkis", g.V("Kind")); });
            g.If(g.V("Out") > 0f, () => { g.Set("Out", g.Mv(g.V("Out"), 0f, g.Get(null, typeof(Time), "deltaTime") * 2.6f)); Share("_RackOut", g.V("Out")); });
            g.If(g.V("Late") > 0f, () => g.Put(g.V("Turn"), T3, "localRotation", g.F(typeof(Quaternion), "Euler", new[] { F1, F1, F1 }, -90f, g.F(typeof(Mathf), "Repeat", new[] { F1, F1 }, g.Get(null, typeof(Time), "time") * TurnBy, 360f), 0f)));
            g.If(g.V("Thaw") < 1f, () => { g.Set("Thaw", g.Mv(g.V("Thaw"), 1f, g.Get(null, typeof(Time), "deltaTime") * .7f)); Share("_RackThaw", g.V("Thaw")); });
        });
        return Keep(g, path);
    }
    public static ScriptGraphAsset KeepAsset(FlowGraph g, string path) { var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a.graph = g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a; }
    static ScriptGraphAsset Keep(G g, string path) { var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>(); a.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a; }
    public static ScriptGraphAsset SaveGhosts(string path, string hears = "Pace") {
        var g = new G(); var An = typeof(Animation); foreach (var n in new[] { "G0", "G1", "G2" }) { g.vars[n] = null; g.refs.Add(n); }
        g.Hear(hears + ":go", v => { foreach (var n in new[] { "G0", "G1", "G2" }) { var o = g.Get(g.V(n), typeof(Component), "gameObject");
            g.Call(o, typeof(GameObject), "SetActive", new[] { typeof(bool) }, v > .5f);
            g.If(v > .5f, () => { g.Call(g.V(n), An, "Rewind", Type.EmptyTypes); g.Call(g.V(n), An, "Play", Type.EmptyTypes); g.If(v > 1.5f, () => { }, () => { g.Call(g.V(n), An, "Sample", Type.EmptyTypes); g.Call(g.V(n), An, "Stop", Type.EmptyTypes); }); }); } }); // 1 lines them up, 2 sends them off
        var a = AssetDatabase.LoadAssetAtPath<ScriptGraphAsset>(path); bool fresh = !a; if (fresh) a = ScriptableObject.CreateInstance<ScriptGraphAsset>();
        a.graph = g.g; if (fresh) AssetDatabase.CreateAsset(a, path); EditorUtility.SetDirty(a); AssetDatabase.SaveAssetIfDirty(a); return a;
    }
    // Riders push each other away like two bodies of the same weight. Each player's own machine moves only their own rider, so whoever sees the bump first takes
    // their half of it and sends the other half over (shove:<board>:<x>:<z>, in centimetres a second); the page hands it to the other rider's graph. A copy runs
    // a tenth to a quarter of a second behind, which is metres at speed: it is thought ahead (Behind at most), and the room a rider takes up is longer than wide, more so when fast.
    const float Wide = 1.15f, High = 1.7f, Behind = .18f;
    static void Others(G g, Func<string, X> V, X body, X pos, X dt) {
        X It(X i) => g.Fn(V("Boards"), T3, "GetChild", new[] { typeof(int) }, g.Int(i)); X At(X i) => g.Get(It(i), T3, "position");
        // Three boards are looked at in every step, and only those up to the last one ridden ("Boards:many"): with sixteen on the hill each is seen nine times a second, with fifty three times. The nearest is then followed closely
        for (int k = 0; k < 3; k++) { g.Set("Scan", g.Pick(V("Scan") > V("Many") - 1.5f, 0f, V("Scan") + 1f)); var it = g.Let(It(V("Scan"))); var seen = g.Let(g.Get(it, T3, "position")); var off = g.Let(g.Pick(g.Get(g.Get(it, T3, "gameObject"), typeof(GameObject), "activeInHierarchy"), g.Len(g.VSub(pos, seen)), 99f));
        g.If((g.Abs(V("Scan") - V("Own")) > .5f) & (g.Abs(V("Scan") - V("Near")) > .5f) & (off < 16f) & (off < V("NearD") - .5f), () => { g.Set("Near", V("Scan")); g.Set("NearP", seen); g.Set("NearV", V("Vel")); g.Set("NearD", off); g.Set("NearT", 0f); }); }
        g.If((V("Near") > -.5f) & !g.Get(g.Get(It(V("Near")), T3, "gameObject"), typeof(GameObject), "activeInHierarchy"), () => { g.Set("Near", -1f); g.Set("NearD", 99f); }); // that one is off its board
        g.If(V("Near") > -.5f, () => {
            var at = g.Let(At(V("Near"))); g.Set("NearV", g.F(V3, "Lerp", new[] { V3, V3, F1 }, V("NearV"), g.F(V3, "ClampMagnitude", new[] { V3, F1 }, g.VMul(g.VSub(at, V("NearP")), 1f / dt), 220f), .2f)); g.Set("NearP", at); g.Set("NearT", V("NearT") + dt);
            g.Set("NearD", g.Len(g.VSub(pos, at))); var free = g.Let((V("Hold") < .5f) & (V("St") < 2.5f)); g.If(V("NearD") < 9f, () => { var gap = g.Let(g.VSub(pos, at));
            var fwd = g.Let(g.Norm(g.Flat(g.VAdd(V("Vel"), g.VMul(V("Hill"), .5f)), Vector3.up))); var right = g.Let(g.Cross(Vector3.up, fwd)); var fast = g.Let(g.Dot(V("NearV"), fwd));
            // the real one is somewhere on the next bit of the copy's way: taken where the two are level, so a bump pushes the right way whatever the delay is
            var ahead = g.Let(g.Dot(gap, fwd)); var late = g.Let(g.Clamp(ahead / g.F(typeof(Mathf), "Max", new[] { F1, F1 }, fast, 1f), 0f, Behind));
            var side = g.Let(g.Dot(gap, right) - g.Dot(V("NearV"), right) * late); var along = g.Let(ahead - fast * late);
            var len = g.Let(1.7f + g.Clamp(fast, 0f, 40f) * .03f); var deep = g.Let(1f - g.Len(g.F(V3, ".ctor", new[] { F1, F1, F1 }, side / Wide, 0f, along / len))); // 0 where they touch, 1 where they are one
            g.If(free & (deep > 0f) & (V("NearT") > .12f) & (g.Abs(g.Get(gap, V3, "y")) < High), () => {
                var n = g.Let(g.Norm(g.VAdd(g.VMul(right, side / (Wide * Wide) + g.Pick(side < 0f, -.02f, .02f)), g.VMul(fwd, along / (len * len)))));
                g.If(V("Bumped") < 0f, () => {
                    var j = g.Let(g.Clamp(g.Dot(g.VSub(V("NearV"), V("Vel")), n) * .75f, 1.5f, 14f)); // equal weights, half springy
                    g.Set("Knock", g.VMul(n, j)); g.Tell(g.Text("shove:{0}:{1}:{2}", g.Int(V("Near")), g.Int(g.Get(n, V3, "x") * j * -100f), g.Int(g.Get(n, V3, "z") * j * -100f)));
                }, () => g.Set("Vel", g.VAdd(V("Vel"), g.VMul(n, deep * 24f * dt)))); // still shoulder to shoulder: pressed apart
            });
            });
            // only ever from someone close by, and never harder than a real one. Right after a bump of their own, only what the other one's was harder by
            g.If((V("Pushed") > .5f) & free, () => { var push = g.Let(g.F(V3, "ClampMagnitude", new[] { V3, F1 }, g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("PushX"), 0f, V("PushZ")), 14f)); var more = g.Let(g.Len(push) - g.Pick(V("Bumped") < 0f, 0f, V("Took")));
                g.If((V("Bumped") < 0f) | (more > 3f), () => g.Set("Knock", g.VMul(g.Norm(push), more))); });
            g.If(V("NearD") > 18f, () => { g.Set("Near", -1f); g.Set("NearD", 99f); });
        });
    }
    // the push of this step, whoever it came from. An act's (Pushed 2) stays below what counts as a crash: it moves the board, never the way it steers or the view
    static void Struck(G g, Func<string, X> V, Action Off, X dt) {
        var act = g.Let(V("Pushed") > 1.5f); // the page has a sound of its own for what an act or a thrown thing does
        g.If((V("Pushed") > 1.5f) & (V("Hold") < .5f) & (V("St") < 2.5f), () => { g.Set("Knock", g.F(V3, "ClampMagnitude", new[] { V3, F1 }, g.F(V3, ".ctor", new[] { F1, F1, F1 }, V("PushX"), 0f, V("PushZ")), 9f)); g.Set("Safe", 1.8f); }); // whoever is knocked into a tree by it only brushes it: one blow, not two
        g.Set("Pushed", 0f);
        g.If(V("Slow") > .001f, () => { var bite = g.Let(g.F(typeof(Mathf), "Min", new[] { F1, F1 }, V("Slow"), dt * 1.1f)); g.Set("Owed", V("Owed") + g.Len(V("Vel")) * bite * .75f); g.Set("Vel", g.VMul(V("Vel"), new X(1f) - bite)); g.Set("Slow", V("Slow") - bite); }); // over a third of a second, in the air too: never a jerk
        // and most of it comes back a second later: on flat snow nobody would get up to speed again by themselves, and one hit would cost the race
        g.If((V("Owed") > .1f) & (V("Safe") < .4f) & (V("St") < 1.5f), () => { var back = g.Let(g.F(typeof(Mathf), "Min", new[] { F1, F1 }, V("Owed"), dt * 8f)); g.Set("Owed", V("Owed") - back); g.If((V("Lean") > -.4f) & (V("Down") < 0f), () => g.Set("Vel", g.VAdd(V("Vel"), g.VMul(g.Norm(V("Vel")), back)))); });
        var hard = g.Let(g.Len(V("Knock")));
        g.If(hard > .1f, () => {
            g.Set("Took", hard + g.Pick(V("Bumped") < 0f, 0f, V("Took"))); g.Set("Bumped", .7f);
            g.If((V("St") > 1.5f) & (hard > 4f), () => { Hush(g, V); Off(); g.Set("St", 1f); g.Set("RailCool", .8f); g.Set("RailT", 0f); g.Set("Air", 0f); g.Set("Jumped", 0f); }); // knocked off the rail
            g.If(V("St") < 1.5f, () => {
                var to = g.Let(g.VAdd(V("Vel"), V("Knock"), g.VMul(Vector3.up, g.Clamp((hard - 4f) * .35f, 0f, 2.5f))));
                g.Set("Vel", g.VAdd(to, g.VMul(V("Hill"), g.F(typeof(Mathf), "Max", new[] { F1, F1 }, 3f - g.Dot(to, V("Hill")), 0f)))); // never back up the hill
                g.If((hard > 5f) & (V("St") < .5f), () => { g.Set("St", 1f); g.Set("NoGround", .16f); g.Set("Air", 0f); g.Set("Jumped", 0f); Off(); }); // off their feet for a moment
            });
            g.If(!act, () => g.If(hard > 9.5f, () => Hit(g, V, "Hits", "Crash", g.Clamp(hard * .04f, .4f, .7f), 1f), () => Hit(g, V, "Hits", "Land", g.Clamp(hard * .05f, .1f, .45f), 1.1f)));
            g.If(hard > 9.5f, () => { g.Set("Down", .9f); g.Tell(g.Text("hit:{0}", g.Int(hard))); }, () => g.Tell(g.Text("bump:{0}", g.Int(hard * 10f))));
            g.If(V("Tun") < .5f, () => g.Call(V("Burst"), Ps, "Emit", new[] { typeof(int) }, g.Pick(hard > 5f, new X((object)36), new X((object)12))));
        });
    }
    static T Child<T>(Transform p, string n, Vector3 at) where T : Component { var g = new GameObject(n); g.transform.SetParent(p, false); g.transform.localPosition = at; g.layer = RideLayer; return typeof(T) == typeof(Transform) ? (T)(Component)g.transform : g.AddComponent<T>(); }
    public static readonly string[] OnBoard = Parts.Concat(Snow).Distinct().ToArray(); // what each board has to have on it
    // Body and helpers only; looks, seat pose and sounds come from RideBuild
    public static GameObject Frame(string name) {
        var root = new GameObject(name) { layer = RideLayer }; var t = root.transform;
        var rb = root.AddComponent<Rigidbody>(); rb.mass = 80; rb.useGravity = false; rb.linearDamping = 0; rb.angularDamping = 0; rb.constraints = RigidbodyConstraints.FreezeRotation; rb.interpolation = RigidbodyInterpolation.Interpolate; rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic; rb.isKinematic = true;
        var col = root.AddComponent<SphereCollider>(); col.radius = .48f; col.center = new Vector3(0, .05f, 0); col.sharedMaterial = Slick();
        var rig = Child<Transform>(t, "Rig", Vector3.zero); var a = Child<Transform>(rig, "A", Vector3.zero); var b = Child<Transform>(a, "B", Vector3.zero); var twin = Child<Transform>(t, "Twin", Vector3.zero);
        var vs = root.AddComponent<Variables>(); foreach (var k in OnBoard) vs.declarations.Set(k, null);
        vs.declarations.Set("Body", rb); vs.declarations.Set("Rig", rig); vs.declarations.Set("RigA", a); vs.declarations.Set("RigB", b); vs.declarations.Set("Twin", twin);
        return root;
    }
    static PhysicsMaterial Slick() { const string p = "Assets/Alpspace/Ride/Slick.physicMaterial"; var m = AssetDatabase.LoadAssetAtPath<PhysicsMaterial>(p); if (m) return m; Directory.CreateDirectory("Assets/Alpspace/Ride"); m = new PhysicsMaterial("Slick") { staticFriction = 0, dynamicFriction = 0, bounciness = 0, frictionCombine = PhysicsMaterialCombine.Minimum, bounceCombine = PhysicsMaterialCombine.Minimum }; AssetDatabase.CreateAsset(m, p); return m; }
}

// A pilot rides the real graph down the real snow in edit mode.
public static class RideTest {
    // for the catch-up: the recorded ride of somebody ahead, how many seconds ahead of this one, what tricks earn both of them a second, and whether help comes. Untouched, the pilot rides as ever
    static float[][] rival; static float headStart, earn, always, helped, drawn; static bool help; static readonly List<string> gaps = new List<string>(); static int uber; // specials, see Ubers
    static float RivalZ(float t) { int i = Array.FindIndex(rival, r => r[0] >= t); return i < 0 ? rival[rival.Length - 1][1] : i == 0 ? rival[0][1] : Mathf.Lerp(rival[i - 1][1], rival[i][1], Mathf.InverseLerp(rival[i - 1][0], rival[i][0], t)); }
    static float RivalT(float z) { int i = Array.FindIndex(rival, r => r[1] >= z); return i < 0 ? rival[rival.Length - 1][0] : i == 0 ? rival[0][0] : Mathf.Lerp(rival[i - 1][0], rival[i][0], Mathf.InverseLerp(rival[i - 1][1], rival[i][1], z)); }
    static float[][] Ridden(string csv) => File.ReadAllLines(csv).Select(l => l.Split(',')).Select(c => new[] { float.Parse(c[0], CultureInfo.InvariantCulture), float.Parse(c[3], CultureInfo.InvariantCulture), float.Parse(c[4], CultureInfo.InvariantCulture) }).ToArray();
    // RideTest.Duel ["village","pro1","pro2",12,0.04]: one rides ahead, the other sets out that much later, once without and once with help
    public static string Duel(string id, string first, string second, float later, float earned) {
        AlpSlope.Use(id); AlpStage.Shop(); Physics.SyncTransforms(); var o = ""; try { earn = earned; rival = null; help = false; always = 0; Run(first, 300, false, "output/duel_a.csv"); rival = Ridden("output/duel_a.csv"); headStart = later;
            foreach (var with in new[] { false, true }) { help = with; helped = 0; gaps.Clear(); var r = Run(second, 300, false, with ? "output/duel_c.csv" : "output/duel_b.csv"); o += (with ? "helped: " : "alone: ") + string.Join(" ", gaps) + " | " + r.Substring(0, r.IndexOf(", stuck")) + r.Substring(r.IndexOf(", crashes"), r.IndexOf(", bob") - r.IndexOf(", crashes")) + "\n"; } return id + "\n" + o; }
        finally { rival = null; earn = headStart = always = helped = 0; help = false; }
    }
    // RideTest.Jumps ["village","pro1",0.04]: every jump of the same ride without help, with all the help there is, and with the boost held down all the way, as was always possible
    public static string Jumps(string id, string lane, float earned) {
        AlpSlope.Use(id); AlpStage.Shop(); Physics.SyncTransforms(); var o = ""; try { foreach (var (n, a, e, h) in new[] { ("plain", 0f, earned, 0f), ("full help", 1f, earned, 0f), ("boost all the way", 0f, .31f, 0f), ("drawn all the way", 0f, earned, 1f) }) { always = a; earn = e; drawn = h; var to = "output/jumps_" + n.Split(' ')[0] + ".csv"; var r = Run(lane, 300, false, to); var c = Ridden(to); o += $"{n}: mean {c.Average(q => q[2]):0.0} m/s | {r}\n"; } return o; } finally { always = earn = drawn = 0; }
    }
    // RideTest.Ubers ["village","pro1",0.04]: the same ride without specials, with them (endless from the third on; for 20 s, as in a race; only the gauges they empty), endless from half way on, and with the boost held down all the way, which bounds them all
    public static string Ubers(string id, string lane, float earned) {
        AlpSlope.Use(id); AlpStage.Shop(); Physics.SyncTransforms(); var o = ""; try { foreach (var (n, e, u) in new[] { ("without", earned, 0), ("to the finish", earned, 1), ("20 s", earned, 2), ("emptied", earned, 3), ("half way", earned, 4), ("boost all the way", .31f, 0) }) { earn = e; uber = u; var to = "output/ubers_" + n.Split(' ')[0] + ".csv"; var r = Run(lane, 300, false, to); o += $"{n}: mean {Ridden(to).Average(q => q[2]):0.0} m/s | {r}\n"; } return o; } finally { earn = uber = 0; }
    }
    static object Get(VariableDeclarations v, string n) => v.Get(n);
    static string Met(Vector3 at, Vector3 v, Vector3 now) { var o = $"was {v:0} now {now:0} "; var d = v.normalized; if (Physics.SphereCast(at + Vector3.up * .4f - d, .3f, d, out var h, 4.5f, RideGraph.Ground)) o += $"[{h.collider.name} n {h.normal:0.0} {h.distance:0.0} m]"; foreach (var c in Physics.OverlapSphere(at, 1.6f, RideGraph.Ground)) o += " " + c.name; return o; } // what they ran into
    public static string Run(string lane, float seconds, bool tricks, string dump) {
        var sb = new System.Text.StringBuilder(); var course = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(AlpSlope.Now.Dir + "course.json")); var hub = new Vector3(0, 2560, -1250) + AlpSlope.Now.At; var bend = Bend.Of(AlpSlope.Now.Dir); Vector3 On(Vector3 q) => bend == null ? q : bend.At(q); Vector3 Off(Vector3 q) => bend == null ? q : bend.Back(q); float Hill(Vector3 q) => bend == null ? 0 : bend.Yaw(q); float hillWas = 0; float goal = (float)course["finish"] + 5;
        var line = course["line"].Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray();
        if (course["ways"][lane] != null) line = course["ways"][lane].Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); if (File.Exists("output/way_" + lane + ".json")) line = Newtonsoft.Json.Linq.JArray.Parse(File.ReadAllText("output/way_" + lane + ".json")).Select(p => new Vector3((float)p[0], (float)p[1], (float)p[2])).ToArray(); /* any line of your own, to try one place */ float side = 0; bool hands = lane == "hands", wild = lane.StartsWith("wild"), fresh = lane.StartsWith("new"), good = lane.StartsWith("pro"); var late = new Queue<float>(); float seed = wild ? float.Parse(lane.Substring(4)) * 7.3f : fresh || good ? float.Parse(lane.Substring(3)) * 11.7f : 0, sp0 = 9, crawl = 0, bestZ = 0, bestT = 0; int carried = 0;
        var cracks = (course["cracks"] ?? new Newtonsoft.Json.Linq.JArray()).Select(c => c.Select(r => r.Select(q => (float)q).ToArray()).ToArray()).ToArray(); // as run.ts judges it
        bool Gone(Vector3 p, float below) => cracks.Any(c => Enumerable.Range(0, c.Length - 1).Any(i => { float[] a = c[i], b = c[i + 1]; if (p.z < a[0] || p.z >= b[0]) return false; float k = (p.z - a[0]) / (b[0] - a[0]); return Mathf.Abs(p.x - Mathf.Lerp(a[1], b[1], k)) < a[2] && p.y < Mathf.Lerp(a[3], b[3], k) - below; }));
        // the ground without snow, as page/src/bare.ts has it
        var bare = new Dictionary<(int, int), (int kind, float high)>(); float cell = 2; { var all = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText("Assets/Alpspace/Ride/bare.json"))[AlpSlope.Now.Key]; if (all != null) { cell = (float)all["cell"]; foreach (var b in all["boxes"]) for (int z = 0; z < (int)b[2]; z++) for (int x = 0; x < (int)b[3]; x++) bare[((int)b[0] + z, (int)b[1] + x)] = ((int)b[4], b.Count() > 5 ? (float)b[5] : float.NaN); } }
        float Soft(Vector3 p) => bare.TryGetValue((Mathf.FloorToInt(p.z / cell), Mathf.FloorToInt(p.x / cell)), out var q) && !(p.y < q.high - 1) && !(p.y > q.high + 3.2f) ? new[] { 0f, 1f, 3f, 4f }[q.kind] : 0f; float rough = 0;
        var go = RideGraph.Frame("RideTest"); var mode = Physics.simulationMode; var trace = new List<string>();
        try {
            var au = go.AddComponent<AudioSource>(); var ps = go.AddComponent<ParticleSystem>(); var home = new GameObject("h"); home.transform.SetParent(go.transform, false);
            var v = go.GetComponent<Variables>(); foreach (var n in new[] { "Wind", "Carve", "Grind" }) v.declarations.Set(n, au); foreach (var n in new[] { "Burst" }) v.declarations.Set(n, ps); v.declarations.Set("SeatT", home.transform); v.declarations.Set("Home", home.transform); v.declarations.Set("Me", go); RideGraph.Numbers(v.declarations); foreach (var n in new[] { "UbB", "UbS", "Hud", "HudBar", "HudLane", "HandL", "HandR", "Fx", "Rush", "Seat", "Board", "Boards", "ActD", "ActP", "ActQ", "ActS" }) if (!v.declarations.IsDefined(n)) v.declarations.Set(n, null);
            var m = go.AddComponent<ScriptMachine>(); m.nest.SwitchToEmbed(RideGraph.Build(true));
            var rb = go.GetComponent<Rigidbody>(); rb.isKinematic = false; rb.interpolation = RigidbodyInterpolation.None;
            Physics.simulationMode = SimulationMode.Script; Physics.SyncTransforms();
            var start = hub + On(line[0] + new Vector3(side * .5f, 0, 4)); if (Physics.Raycast(start + Vector3.up * 40, Vector3.down, out var sh, 200, RideGraph.Ground)) start = sh.point; go.transform.position = start + Vector3.up * 1.2f; Physics.SyncTransforms(); rb.position = go.transform.position;
            var reference = GraphReference.New(m, true); var gv = Variables.Graph(reference); gv.Set("Riding", 1f); gv.Set("Pull", AlpSlope.Now.Pull); if (lane.StartsWith("sled")) gv.Set("Sled", 1f);
            var fixedU = m.nest.embed.units.OfType<UV.FixedUpdate>().First(); const float dt = .02f; var gusts = new Queue<float>(new float[5]); float gustNow = 0; int gusted = 0; var spotAt = Vector3.zero; float spotSince = 2; float Short(Vector3 p) { foreach (var c in cracks) { bool far = c[c.Length - 1][0] - c[0][0] >= 60; bool lip = p.z < c[0][0] + 4; for (int i = 0; i + 1 < c.Length; i++) { float[] a = c[i], b = c[i + 1]; if (p.z < a[0] || p.z >= b[0]) continue; float k = (p.z - a[0]) / (b[0] - a[0]); if (Mathf.Abs(p.x - Mathf.Lerp(a[1], b[1], k)) < a[2] && p.y < Mathf.Lerp(a[3], b[3], k) + (lip ? -1.5f : far && gustNow < .5f ? -.5f : 3f)) return far ? 2f : 1f; } } return 0f; } // as run.ts short()
            var steps = (int)(seconds / dt); float top = 0, air = 0, big = 0; int li = 0, stuck = 0; var costs = new List<double>(); float t0 = 0, endless = float.PositiveInfinity, third = 0; int begun = 0, full = 0, landed = 0; bool doing = false; Vector3 last = go.transform.position; var vWas = Vector3.zero; var jolts = new List<float>(); var flips = 0; float jWas = 0; var sw = new System.Diagnostics.Stopwatch();
            var old = Time.fixedDeltaTime; Time.fixedDeltaTime = dt;
            for (int k = 0; k < steps; k++) {
                float t = k * dt; var raw = rb.position - hub; var p = Off(raw); var turned = Quaternion.Euler(0, -Hill(p), 0); if (k % 5 == 0) { float hill = Hill(p + Vector3.forward * rb.linearVelocity.magnitude * .35f); if (Mathf.Abs(hill - hillWas) > 3) { hillWas = hill; gv.Set("Hill", Quaternion.Euler(0, hill, 0) * Vector3.forward); } } /* as game.ts moved() */ while (li + 1 < line.Length && line[li].z < p.z + 14 + rb.linearVelocity.magnitude * .6f) li++;
                var f = (Vector3)Get(gv, "F"); float dodge = 0;
                var ahead = On(line[li] + new Vector3(side + dodge, 0, 0)) - raw; ahead.y = 0; var ang = Vector3.SignedAngle(new Vector3(f.x, 0, f.z), ahead, Vector3.up); float st = Convert.ToSingle(Get(gv, "St")), a = Convert.ToSingle(Get(gv, "Air"));
                gv.Set("Steer", st > .5f ? (tricks && a < .9f && a > .1f ? 1f : 0f) : Mathf.Clamp(ang / 18f, -1, 1)); gv.Set("Lean", st < .5f ? 1f : (tricks && a > .3f && a < .9f ? -1f : 0f));
                bool lip = course["lips"].Any(l => { var d = (float)l["position"][2] - p.z; return d > 0 && d < rb.linearVelocity.magnitude * .7f; }); bool now = course["lips"].Any(l => { var d = (float)l["position"][2] - p.z; return d > 0 && d < rb.linearVelocity.magnitude * .08f + .4f; });
                gv.Set("JumpIn", lip && !now ? 1f : 0f); gv.Set("BoostIn", 1f); gv.Set("Grip", tricks && a > .3f ? 1f : 0f); if (k % 5 == 0) { var w = Short(p); gustNow = st > 1.5f || (w > 1.5f && st < .5f) ? 0f : w; } gusts.Enqueue(gustNow); var blow = gusts.Dequeue(); if (blow > .5f && Convert.ToSingle(Get(gv, "Lift")) < .5f) gusted++; gv.Set("Lift", blow);
                if (k % 5 == 0) { float s = Soft(p); gv.Set("Soft", s); if (s > 0 && st < .5f) rough += .1f; } if (hands) { gv.Set("Steer", 0f); gv.Set("Lean", 0f); gv.Set("JumpIn", 0f); gv.Set("BoostIn", 0f); } // a beginner who touches nothing
                if (wild) { gv.Set("Steer", Mathf.PerlinNoise(t * .7f, seed) * 3f - 1.5f); gv.Set("Lean", 0f); gv.Set("JumpIn", 0f); gv.Set("BoostIn", 0f); } // one who steers any way at all
                if (good) side = (Mathf.PerlinNoise(t * .1f, seed) - .5f) * 14f; // knows the run: every run a slightly different line, so eight of them say more than one
                if (fresh) { // someone's first run: knows where to go, but looks too close, reacts four tenths of a second late, steers too much, dreams a little, and jumps and boosts whenever they like
                    float N(float speed, float row) => Mathf.PerlinNoise(t * speed, seed + row); int near = Array.FindIndex(line, q => q.z > p.z + 8 + rb.linearVelocity.magnitude * .35f); if (near < 0) near = line.Length - 1;
                    var to = On(line[near] + new Vector3((N(.12f, 0) - .5f) * 28f, 0, 0)) - raw; to.y = 0; late.Enqueue(Vector3.SignedAngle(new Vector3(f.x, 0, f.z), to, Vector3.up)); float seen = late.Count > 20 ? late.Dequeue() : 0;
                    gv.Set("Steer", N(.35f, 40) > .66f ? 0f : Mathf.Clamp(seen / 11f, -1, 1)); gv.Set("Lean", 0f); gv.Set("Grip", 0f); gv.Set("JumpIn", N(.5f, 80) > .68f ? 1f : 0f); gv.Set("BoostIn", N(.2f, 120) > .55f ? 1f : 0f);
                }
                if (sp0 < 7f && st < 2.5f) crawl += dt; sp0 = rb.linearVelocity.magnitude;
                if (earn > 0) gv.Set("Boost", Mathf.Min(1, Convert.ToSingle(Get(gv, "Boost")) + earn * dt)); if (always > 0) gv.Set("Assist", always); if (drawn > 0) gv.Set("Haul", drawn);
                if (uber > 0) { // as game.ts does it: a full gauge in the air is a special, nothing is burnt before the third, three of them (or half the way, 4) an endless boost, in a race (2) for twenty seconds. 3: only the emptied gauges
                    gv.Set("UP", Convert.ToSingle(Get(gv, "UOn")) > .5f ? Mathf.Min(.99f, Convert.ToSingle(Get(gv, "UT")) / Convert.ToSingle(Get(gv, "UL"))) : 1f); if (t > endless) { endless = float.PositiveInfinity; landed = 0; gv.Set("Endless", 0f); } if (uber == 4 && p.z > goal / 2) gv.Set("Endless", 1f);
                    if (uber < 4 && Convert.ToSingle(Get(gv, "Endless")) < .5f) gv.Set("BoostIn", 0f); // who wants a special saves up for it
                    if (st == 1 && a > .1f && Convert.ToSingle(Get(gv, "Boost")) > .95f && Convert.ToSingle(Get(gv, "UOn")) < .5f && uber < 4) { int n = begun++ % 8; gv.Set("Boost", 0f); gv.Set("Uber", n + 1f); gv.Set("UTurn", RideGraph.Ubers[n].turn); gv.Set("UL", RideGraph.Ubers[n].secs); gv.Set("UT", 0f); gv.Set("UK", 0f); gv.Set("UStick", 1f); gv.Set("UOn", 1f); doing = true; }
                }
                if (rival != null && k % 5 == 0) { float gap = RivalZ(t + headStart) - p.z; if (help) { float want = Mathf.Clamp01((gap - 30) / 170); helped += Mathf.Clamp(want - helped, -.1f, .06f); gv.Set("Assist", helped < .01f ? 0 : helped); } /* as game.ts does it */ if (k % 500 == 0) gaps.Add($"{t:0}s:{gap:0}m/{t + headStart - RivalT(p.z):0.0}s"); }
                var meant = (Vector3)Get(gv, "Vel"); var real = rb.linearVelocity; sw.Restart(); fixedU.Trigger(reference, default); costs.Add(sw.Elapsed.TotalMilliseconds); Physics.Simulate(dt);
                if (st < .5f && Convert.ToSingle(Get(gv, "St")) < .5f) { var j = (rb.linearVelocity.y - vWas.y) / dt / 9.8f; jolts.Add(Mathf.Abs(j)); if (j * jWas < 0 && Mathf.Abs(j) > .5f && Mathf.Abs(jWas) > .5f) flips++; jWas = j; } vWas = rb.linearVelocity; float sp = rb.linearVelocity.magnitude; top = Mathf.Max(top, sp); if (st > .5f) air += dt; big = Mathf.Max(big, a);
                if (sp < 1.5f) stuck++; var msg = (string)Get(gv, "Msg"); if (p.z > bestZ + 12) { bestZ = p.z; bestT = t; } else if (st == 1 && sp > 10) bestT += dt; /* as run.ts Headway */ if (st > 2.5f || new Vector2(p.x - spotAt.x, p.z - spotAt.z).magnitude > 8) { spotAt = p; spotSince = Mathf.Max(spotSince, t); } /* as run.ts Spot */ bool down = st < 2.5f && (Gone(p, 7) || p.y < line[Math.Max(0, li - 1)].y - 70); if (down || msg.Contains("stuck") || t - bestT > 4 || t - spotSince > 3.3f) { spotSince = t + 2; carried++; trace.Add($"{t:0.0}s z{p.z:0} x{p.x:0} carry:{(down ? "fell" : msg.Contains("stuck") ? "stuck" : "no way on")}"); bestT = t; int ci = Array.FindIndex(line, q => q.z > p.z + 15); while (ci >= 0 && ci + 6 < line.Length && (Gone(line[ci], -999) || !(line[ci].y > line[ci + 6].y && line[ci].y - line[ci + 6].y < (line[ci + 6].z - line[ci].z) * 1.1f))) ci++; if (ci < 0 || ci + 6 >= line.Length) ci = line.Length - 7; var cw = On(line[ci + 6]) - On(line[ci]); cw.y = 0; gv.Set("To", hub + On(line[ci]) + Vector3.up * 1.6f); gv.Set("ToW", cw.normalized); gv.Set("St", 3f); rb.detectCollisions = false; }
                if (doing && msg.Contains("land:")) { doing = false; var said = msg.Split('|').Last(q => q.StartsWith("land:")); if (said[said.Length - 1] != '0') { full++; if (float.IsPositiveInfinity(endless) && Convert.ToSingle(Get(gv, "Endless")) < .5f && ++landed == 3 && uber < 3) { gv.Set("Endless", 1f); if (uber == 2) endless = t + 20; third = p.z / goal; } } }
                foreach (var q in msg.Split('|')) if (q != "" && q[0] != 'p' && q[0] != 's') trace.Add($"{t:0.0}s z{p.z:0} x{p.x:0} {sp:0}m/s {q}" + (q.StartsWith("hit") ? " " + Met(hub + raw, meant, real) : "")); gv.Set("Msg", "");
                if (k % 10 == 0) { var nn = turned * (Vector3)Get(gv, "N"); f = turned * f; sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0:0.00},{1:0.00},{2:0.00},{3:0.00},{4:0.0},{5},{6:0.000},{7:0.000},{8:0.000},{9:0.000},{10:0.000},{11:0.000},{12:0}", t, p.x, p.y, p.z, sp, st, f.x, f.y, f.z, nn.x, nn.y, nn.z, Convert.ToSingle(Get(gv, "Bank")))); } t0 = t; if (p.z > goal || float.IsNaN(p.x) || p.y < line[line.Length - 1].y - 150) break;
            }
            Time.fixedDeltaTime = old; File.WriteAllText(dump, sb.ToString()); File.WriteAllLines(dump + ".log", trace);
            var e = Off(rb.position - hub); return $"{lane}: {(uber > 0 ? $"{begun} specials, {full} landed, the third at {third * 100:0} % | " : "")}{t0:0.0}s end z {e.z:0} top {top * 3.6f:0} km/h, air {air:0.0}s longest {big:0.0}s, stuck {stuck}, crawling {crawl:0.0}s, carried {carried}, on bare ground {rough:0.0}s, gusts {gusted}, crashes {trace.Count(q => q.Contains("hit:") )} hits, {trace.Count(q => q.Contains("land:"))} landings, {trace.Count(q => q.Contains("grind:"))} grinds, bob on snow (g): median {jolts.OrderBy(q => q).ElementAt(jolts.Count / 2):0.00} p95 {jolts.OrderBy(q => q).ElementAt(jolts.Count * 95 / 100):0.00}, up-down flips {flips * 100 / jolts.Count}% of {jolts.Count} steps, nodes {m.nest.embed.units.Count}, graph median {costs.OrderBy(q => q).ElementAt(costs.Count / 2):0.000} ms/step";
        } finally { Physics.simulationMode = mode; UnityEngine.Object.DestroyImmediate(go); }
    }
}
public static class RideBench {
    static double Time1(Action<G> body) {
        var go = new GameObject("bench"); try {
            var g = new G(); g.vars["A"] = 1f; g.vars["P"] = Vector3.one; g.vars["O"] = 1f; g.refs.Add("O"); g.g.variables.Set("A", 1f); g.g.variables.Set("P", Vector3.one);
            g.Each<UV.FixedUpdate>(() => body(g)); var vs = go.AddComponent<Variables>(); vs.declarations.Set("O", 1f);
            var m = go.AddComponent<ScriptMachine>(); m.nest.SwitchToEmbed(g.g); var r = GraphReference.New(m, true); var u = m.nest.embed.units.OfType<UV.FixedUpdate>().First();
            var t = new List<double>(); var sw = new System.Diagnostics.Stopwatch(); for (int i = 0; i < 400; i++) { sw.Restart(); u.Trigger(r, default); t.Add(sw.Elapsed.TotalMilliseconds * 1000); } return t.OrderBy(q => q).ElementAt(200);
        } finally { UnityEngine.Object.DestroyImmediate(go); }
    }
    public static string Run() {
        double none = Time1(g => g.Set("A", 1f)); string R(string n, Action<G> one) => $"{n} {(Time1(g => { for (int i = 0; i < 50; i++) one(g); }) - none) / 50:0.00}us";
        return string.Join("; ", $"empty {none:0.0}us", R("set graph var const", g => g.Set("A", 1f)), R("set obj var const", g => g.Set("O", 1f)), R("set=get graph var", g => g.Set("A", g.V("A"))), R("set=sum const", g => g.Set("A", (X)1f + 2f)), R("set=sum vars", g => g.Set("A", g.V("A") + g.V("A"))), R("set=mul", g => g.Set("A", (X)1f * 2f)), R("set=invoke Mv", g => g.Set("A", g.Mv(1f, 2f, 1f))), R("set=vmul", g => g.Set("P", g.VMul(Vector3.one, 2f))), R("set=vsum", g => g.Set("P", g.VAdd(Vector3.one, Vector3.one))), R("cache const-sum", g => g.Let((X)1f + 2f)), R("if", g => g.If((X)1f < 2f, () => { })), R("get magnitude", g => g.Set("A", g.Len(Vector3.one))), R("dot", g => g.Set("A", g.Dot(Vector3.one, Vector3.up))));
    }
}

// Several pilots one after the other: RideMany.Go ["hands,wild1,wild2"]
public static class RideMany { public static string Go(string lanes) { var s = ""; foreach (var l in lanes.Split(',')) { var r = RideTest.Run(l, 300, false, "output/ride_try_" + l + ".csv"); s += r.Substring(0, r.IndexOf(", bob")) + "\n"; } return s; } }
