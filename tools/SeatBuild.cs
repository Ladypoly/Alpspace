using System; using System.Collections.Generic; using System.Linq; using BS; using UnityEditor; using UnityEngine;

// Everywhere one would sit down: the sofa round the hearth, benches, stools, loungers, the gondola. One prefab (HutPlay/HutSeat.prefab), one line per
// piece of furniture below; heights are measured on the models (a ray down on what lies there, cushions and blankets included). The furniture was made
// as wide and deep as the app's marker, a ring 0.59 m across, by tools/hub_seats.py: every place has its 0.58 m and the ring lies on the seat.
// No pictures of their own: aiming at a free seat shows the app's marker. The stick or a jump gets up again. Built by HutPlay().
public static partial class RideBuild {
    enum Sit { Bench, Table, Stool, Lounger, Cabin }
    static SeatPose HowTo(Sit s, float high) { // high: seat above the floor. Soles on the floor, on a tall stool on its ring
        bool tall = s == Sit.Stool && high > .55f, lie = s == Sit.Lounger; float foot = -(tall ? high - .22f : high) + .01f, ahead = tall ? .30f : s == Sit.Table ? .38f : .43f; SeatPose Pose(Vector3 hip, Vector3 chest, Vector3 sole, float toes, Vector3 knee, Vector3 hand) {
            Vector3 L(Vector3 v) => new Vector3(-v.x, v.y, v.z); return new SeatPose { pelvisPosition = hip, pelvisRotation = Quaternion.identity, chestHint = chest, leftFootPosition = L(sole), rightFootPosition = sole, leftFootRotation = Quaternion.Euler(toes, -6, 0), rightFootRotation = Quaternion.Euler(toes, 6, 0), leftKneeHint = L(knee), rightKneeHint = knee, leftHandPosition = L(hand), rightHandPosition = hand, leftHandRotation = Quaternion.Euler(10, 12, 0), rightHandRotation = Quaternion.Euler(10, -12, 0) }; }
        return lie ? Pose(new Vector3(0, .05f, 0), new Vector3(0, .36f, -.26f), new Vector3(.12f, .06f, .84f), -62, new Vector3(.13f, .16f, .42f), new Vector3(.34f, .22f, .12f))
            : Pose(new Vector3(0, .04f, 0), new Vector3(0, .45f, s == Sit.Table ? .06f : 0), new Vector3(.12f, foot, ahead), 0, new Vector3(.13f, tall ? -.06f : .10f, .42f), s == Sit.Table ? new Vector3(.20f, .36f, .40f) : new Vector3(.15f, .15f, .30f));
    }
    static IEnumerable<(string what, Vector3 at, float yaw, Sit how, Vector3 off)> SitDown() { // at: top of the seat, from the hut; yaw: the way one looks; off: where one stands afterwards, from the seat, without its height
        Vector3 front = Vector3.forward * .68f, back = Vector3.back * .66f; (string, Vector3, float, Sit, Vector3) S(string n, float x, float y, float z, float yaw, Sit how, Vector3 off) => (n, new Vector3(x, y, z), yaw, how, off); float To(float x, float z, float tx, float tz) => Mathf.Atan2(tx - x, tz - z) * Mathf.Rad2Deg;
        foreach (var a in new[] { 131f, 145, 173, 187, 201, 215, 229, 243 }) yield return S("Sofa", -4.1f + 2.72f * Mathf.Cos(a * Mathf.Deg2Rad), a == 173 ? .47f : .445f, -9.1f + 2.72f * Mathf.Sin(a * Mathf.Deg2Rad), 270 - a, Sit.Bench, front); // the yeti keeps its place at 159
        foreach (var x in new[] { 2.94f, 3.65f, 4.36f, 5.06f }) { yield return S("LongTable", x, x > 5 ? .49f : x > 3 ? .475f : .45f, -6.6f, 0, Sit.Table, Vector3.back * .78f); yield return S("LongTable", x, x < 4 ? .475f : .45f, -5.2f, 180, Sit.Table, back); }
        foreach (var (x, z, y) in new[] { (3.82f, -8.53f, .655f), (3.76f, -9.41f, .69f), (3.84f, -10.53f, .655f), (3.72f, -11.27f, .69f), (3.90f, -12.17f, .69f) }) yield return S("Bar", x, y, z, 90, Sit.Stool, back);
        yield return S("Barrel", -4.78f, .635f, -4.72f, To(-4.78f, -4.72f, -5.5f, -4.2f), Sit.Stool, back); yield return S("Barrel", -6.24f, .60f, -4.08f, To(-6.24f, -4.08f, -5.5f, -4.2f), Sit.Stool, back);
        foreach (var q in hubj["roundTable"]["stools"]) { var p = P(q); yield return S("Round", p.x, p.y, p.z, To(p.x, p.z, 0, -7.2f), Sit.Table, back); }
        foreach (var x in new[] { 3.89f, 4.49f }) yield return S("Window", x, x > 4 ? .49f : .46f, -2.05f, 180, Sit.Bench, front);
        foreach (var x in new[] { 4.95f, 5.60f, 6.25f }) yield return S("Porch", x, x > 6 ? .49f : .47f, .12f, 0, Sit.Bench, front);
        foreach (var a in new[] { 143f, 168, 193, 218 }) yield return S("FirePit", -6.9f + 2.06f * Mathf.Cos(a * Mathf.Deg2Rad), .47f, 3.0f + 2.06f * Mathf.Sin(a * Mathf.Deg2Rad), 270 - a, Sit.Bench, front);
        foreach (var (x, y) in new[] { (-15.0f, .57f), (-14.2f, .46f), (-13.45f, .46f), (-12.72f, .57f), (-11.95f, .46f) }) yield return S("Rail", x, y, -2.05f, 0, Sit.Bench, new Vector3((x < -13.8f ? -15.5f : -12.2f) - x, 0, .68f)); // beside the table that stands before them
        foreach (var (x, z, y) in new[] { (-14.55f, -.42f, .43f), (-13.55f, -.28f, .40f), (-12.56f, -.57f, .45f) }) yield return S("Stump", x, y, z, To(x, z, -13.85f, -1.22f), Sit.Table, back);
        foreach (var (x, z, y) in new[] { (-13.55f, 2.10f, .47f), (-13.55f, 2.95f, .46f), (-12.05f, 2.0f, .46f), (-12.05f, 2.86f, .57f), (-13.55f, 7.52f, .56f), (-13.55f, 8.38f, .46f), (-12.05f, 7.5f, .46f), (-12.05f, 8.35f, .47f) }) yield return S("Inn", x, y, z, x < -12.8f ? 90 : 270, Sit.Table, back);
        foreach (var x in new[] { -16.465f, -15.775f }) { yield return S("Embers", x, .43f, 4.07f, 0, Sit.Bench, back); yield return S("Embers", x, .43f, 6.33f, 180, Sit.Bench, back); }
        yield return S("Embers", -17.08f, .44f, 5.2f, 90, Sit.Bench, back); yield return S("Embers", -15.16f, .44f, 5.2f, 270, Sit.Bench, back);
        foreach (var (x, z, a) in new[] { (-19.72f, 2.30f, 6f), (-19.86f, 3.95f, 0), (-19.80f, 5.60f, -7f) }) yield return S("Lounger", x + .22f * Mathf.Cos(a * Mathf.Deg2Rad), .44f, z + .22f * Mathf.Sin(a * Mathf.Deg2Rad), 270 - a, Sit.Lounger, new Vector3(.82f, 0, .25f));
        var g = P(hubj["cableCar"]["gondola"]); foreach (var side in new[] { -1, 1 }) foreach (var x in new[] { -.70f, .12f, .94f }) yield return S("Gondola", g.x + x, g.y + .5f, g.z + side * 1.20f, side < 0 ? 0 : 180, Sit.Cabin, Vector3.forward * .55f);
        const string more = "Assets/Alpspace/Hub/cosy.json"; if (System.IO.File.Exists(more) && Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(more))["seat"] is Newtonsoft.Json.Linq.JObject c) { var at = P(c["at"]) + Quaternion.Euler(0, (float)c["yaw"], 0) * Vector3.forward * .03f; yield return S("Armchair", at.x, at.y, at.z, (float)c["yaw"], Sit.Bench, Vector3.forward * .77f); } // the club chair (tools/hub_cosy.py)
    }
    static int SeatsIn(Transform root) {
        var path = HP + "HutSeat.prefab"; { var g = Chair(null, "HutSeat", HowTo(Sit.Bench, .45f)).gameObject; g.layer = 5; var c = g.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0, .07f, .02f); c.size = new Vector3(.57f, .24f, .56f);
            Set(g.GetComponent<BSSeat>(), ("unseatOnMove", true), ("unseatOnJump", true), ("useExitPosition", true), ("personalPoseMode", 0), ("showRuntimeVisual", true)); PrefabUtility.SaveAsPrefabAsset(g, path); UnityEngine.Object.DestroyImmediate(g); }
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path); var all = G(root, "Seats", Vector3.zero); int n = 0;
        foreach (var q in SitDown()) { var g = (GameObject)PrefabUtility.InstantiatePrefab(prefab, all); g.name = "AL_Sit" + n++ + "_" + q.what; g.transform.localPosition = q.at; g.transform.localRotation = Quaternion.Euler(0, q.yaw, 0); Id(g.transform); float high = q.at.y - (q.how == Sit.Cabin ? (float)hubj["cableCar"]["gondola"][1] : 0);
            var s = g.GetComponent<BSSeat>(); Set(s, ("exitPosition", q.off + Vector3.down * (high - .03f))); s.Pose = HowTo(q.how, high); EditorUtility.SetDirty(s); foreach (var c in new Component[] { s, g.transform, g.GetComponent<BSObjectId>() }) PrefabUtility.RecordPrefabInstancePropertyModifications(c); PrefabUtility.RecordPrefabInstancePropertyModifications(g); }
        return n;
    }
}
