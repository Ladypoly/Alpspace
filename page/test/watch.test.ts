import assert from "node:assert/strict";
import { test } from "node:test";
import type { Rider } from "../src/heat.ts";
import { CARS, LINGER, makeWatch, readWatch, SEATS, SILENT, STUCK, type News, type Race, type Watch } from "../src/watch.ts";

const rider = (uid: string, z: number, phase: Rider["phase"] = "ride"): Rider => ({ uid, name: uid.toUpperCase(), phase, here: true, ready: true, z, time: 0, score: 0, wins: 0, heard: 0, left: 0, most: 0 });
// players and the races they all know of; messages come late and some never
function hill(names: string[], races: Race[], { lag = 80, loss = 0, seed = 5 } = {}) {
    let t = 0, r = seed; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
    const gone = new Set<string>(), post: { at: number; to: string; from: string; m: object }[] = [], news: Record<string, News[]> = Object.fromEntries(names.map(n => [n, []])), heard: string[] = [];
    const all: Record<string, Watch> = Object.fromEntries(names.map((me, i) => [me, makeWatch({ me: () => me, now: () => t + i * 9999, races: () => races, finish: () => 5000, present: u => !gone.has(u),
        say: m => { for (const to of names) if (to !== me && rnd() >= loss) post.push({ at: t + lag * (.5 + rnd()), to, from: me, m: JSON.parse(JSON.stringify(m)) }); } })]));
    const get = (n: string) => races.flatMap(q => q.riders).find(q => q.uid === n)!;
    const ride = (ms: number, speed = 25) => { for (const end = t + ms; t < end;) { t += 50; for (const q of races) for (const a of q.riders) if (a.phase === "ride" && !gone.has(a.uid)) a.z += speed * .05;
        for (let k = post.length - 1; k >= 0; k--) if (post[k].at <= t) { const [p] = post.splice(k, 1), m = readWatch(p.m as never); if (m && !gone.has(p.to) && !gone.has(p.from) && all[p.to].hear(p.from, m)) heard.push(p.to); } for (const n of names) if (!gone.has(n)) news[n].push(...all[n].tick()); } };
    const place = (n: string) => { const s = all[n].on(); return s ? `${s.on}.${s.seat}` : "-"; };
    return { all, news, gone, heard, ride, place, races, done: (n: string) => { get(n).phase = "done"; }, get };
}
const race = (id: string, course: number, ...riders: Rider[]): Race => ({ id, mode: 0, course, riders });
const two = () => [race("g1", 0, rider("a", 5000, "done"), rider("b", 900), rider("c", 400)), race("g2", 0, rider("x", 700), rider("y", 100)), race("g3", 4, rider("p", 50))];

test("the first one down sits behind the leader of their group, then the next, and when the group is down it is over though others still ride", () => {
    const h = hill(["a", "b", "c", "x", "y"], two()); assert.ok(h.all.a.may("g1")); assert.ok(h.all.a.board("g1")); assert.equal(h.all.a.on()!.who, "b"); assert.ok(!h.all.a.guest());
    h.done("b"); h.ride(LINGER - 500); assert.equal(h.all.a.on()!.who, "b", "across the line: a last look"); h.ride(1000); assert.equal(h.all.a.on()!.who, "c"); assert.equal(h.news.a.at(-1)!.kind, "watch"); h.done("c"); h.ride(LINGER + 500); assert.deepEqual(h.news.a.at(-1), { kind: "over" }); assert.equal(h.news.a.filter(n => n.kind === "over").length, 1);
    assert.ok(h.all.a.over() && h.all.a.on(), "still sitting there"); assert.equal(h.all.b.cars(0).length, 1, "and seen there"); assert.equal(h.all.a.next(1), false); h.all.a.leave(); h.ride(300); assert.equal(h.all.b.cars(0).length, 0);
});
test("back and forth through everybody on that mountain, in an order that stays though they overtake", () => {
    const h = hill(["a", "b"], two()); h.all.a.board("g1"); const seen = () => h.all.a.on()!.who, order = ["b", "c", "x", "y"];
    for (const who of order) { assert.equal(seen(), who); h.get("y").z += 600; h.ride(300); h.all.a.next(1); } assert.equal(seen(), "b");
    for (const who of [...order].reverse()) { h.all.a.next(-1); assert.equal(seen(), who); }
    h.done("x"); h.ride(100); assert.deepEqual(h.all.a.list().map(l => l.uid), ["b", "c", "y"]);
});
test("each one picks for themselves", () => {
    const h = hill(["a", "b", "c", "k"], two()); h.all.a.board("g1"); h.ride(300); h.all.k.aim("g1"); assert.deepEqual(h.all.k.arrive(), { on: true, another: false }); h.ride(300);
    assert.equal(h.place("a").split(".")[0], h.place("k").split(".")[0]); assert.notEqual(h.place("a"), h.place("k")); h.all.k.next(1); h.ride(300); assert.equal(h.all.a.on()!.who, "b"); assert.equal(h.all.k.on()!.who, "c");
    assert.deepEqual(h.all.b.cars(0).map(c => c.who).sort(), ["b", "c"]);
});
test("alone, or with the group down, there is no chair", () => { const h = hill(["a"], [race("g1", 0, rider("a", 5000, "done"))]); assert.ok(!h.all.a.may("g1")); assert.ok(!h.all.a.board("g1")); assert.deepEqual(h.all.a.races(), []); });
test("from the hut: what rides where; too late means the next race on that mountain, or one elsewhere to offer", () => {
    const h = hill(["k"], two()); assert.deepEqual(h.all.k.races().map(q => q.id), ["g1", "g2", "g3"]); assert.equal(h.all.k.aim("g3"), 4); assert.equal(h.all.k.aimed()!.id, "g3"); h.done("p");
    const r = h.all.k.arrive(); assert.ok(!r.on && r.why === "late" && r.next!.id === "g1");
    assert.equal(h.all.k.aim("g1"), 0); h.done("b"); h.done("c"); assert.deepEqual(h.all.k.arrive(), { on: true, another: true }); assert.equal(h.all.k.on()!.who, "x"); assert.ok(h.all.k.guest()); assert.equal(h.all.k.aim("g2"), null);
    h.done("x"); h.done("y"); h.ride(LINGER + 200); assert.deepEqual(h.news.k.at(-1), { kind: "over" });
});
for (const loss of [0, .3]) test(`two in the same moment end up in two places (${loss * 100} % lost)`, () => {
    const h = hill(["a", "k", "l", "b"], two(), { loss }); for (const n of ["k", "l"]) h.all[n].aim("g1"); h.all.a.board("g1"); h.all.k.arrive(); h.all.l.arrive(); h.ride(12000); assert.equal(new Set(["a", "k", "l"].map(h.place)).size, 3); assert.equal(h.all.b.cars(0).length, 1);
});
test("more than four behind one rider make a second chair behind the first; with all eight full nobody else gets on", () => {
    const names = Array.from({ length: 34 }, (_, i) => `u${String(i).padStart(2, "0")}`), h = hill(names, [race("g", 0, rider("r", 0), rider("s", 0))]); for (const n of names) { h.all[n].aim("g"); h.all[n].arrive(); h.ride(200, 1); }
    h.ride(3000, 1); const on = names.map(h.place).filter(p => p !== "-"); assert.equal(on.length, CARS * SEATS); assert.equal(new Set(on).size, CARS * SEATS); assert.deepEqual(h.all.u33.cars(0).map(c => c.row), [0, 1, 2, 3, 4, 5, 6, 7]);
    h.all.u33.aim("g"); const r = h.all.u33.arrive(); assert.ok(!r.on && r.why === "full"); assert.equal(h.all.u00.next(1), false, "no chair is left for the other one"); assert.ok(h.all.u00.on());
});
test("chairs on another mountain are not in the way", () => { const h = hill(["k", "l"], two()); h.all.k.aim("g1"); h.all.k.arrive(); h.ride(300); h.all.l.aim("g3"); h.all.l.arrive(); h.ride(300); assert.equal(h.place("k"), h.place("l")); assert.equal(h.all.k.cars(4).length, 1); assert.deepEqual(h.all.k.cars(0)[0].seats, [null, "k", null, null]); });
test("who leaves the world or stands still for long is waited for no longer, and counts again when they ride on", () => {
    const h = hill(["a", "b", "c"], [race("g1", 0, rider("a", 5000, "done"), rider("b", 900), rider("c", 400))]); h.all.a.board("g1"); h.ride(500); h.gone.add("b"); h.ride(200); assert.equal(h.all.a.on()!.who, "c");
    h.ride(STUCK - 3000, 0); assert.ok(h.all.a.on()); h.ride(4000, 0); assert.deepEqual(h.news.a.at(-1), { kind: "over" }); assert.ok(!h.all.a.rides("c")); h.ride(2000); assert.ok(h.all.a.may("g1") && h.all.a.rides("c"));
});
test("put back up the hill is not standing still", () => { const h = hill(["a"], two()); h.all.a.board("g1"); for (let i = 0; i < 20; i++) { h.ride(5000, 10); h.get("b").z -= 50; } assert.equal(h.all.a.on()!.who, "b"); });
test("who leaves frees the place, and so does who vanishes", () => {
    const h = hill(["a", "k", "b"], two()); h.all.a.board("g1"); h.ride(300); h.all.k.aim("g1"); h.all.k.arrive(); h.ride(300); h.all.a.leave(); h.ride(300); assert.deepEqual(h.all.b.cars(0)[0].seats.filter(Boolean), ["k"]); h.gone.add("k"); h.ride(SILENT); assert.equal(h.all.b.cars(0).length, 0);
});
test("who just rides down a track on their own is in no group, and can be watched all the same", () => {
    const h = hill(["k", "s", "t"], []); const on = (ms: number, z: number) => { for (let i = 0; i < ms; i += 100) { h.all.s.solo(4, z += 2); h.ride(100); } return z; }; let z = on(500, 0); assert.deepEqual(h.all.k.races().map(q => [q.id, q.mode, q.riders.length]), [["solo.4", 2, 1]]); assert.deepEqual(h.all.s.races(), [], "not to oneself");
    assert.equal(h.all.k.aim("solo.4"), 4); assert.ok(h.all.k.arrive().on); z = on(6000, z); assert.equal(h.all.k.on()!.who, "s"); assert.ok(Math.abs(h.all.k.z("s") - z) < 60); assert.equal(h.all.s.cars(4).length, 1); h.all.s.solo(null); h.ride(LINGER + 500); assert.deepEqual(h.news.k.at(-1), { kind: "over" });
});
test("the bell is heard once by each, and only from somebody who sits there", () => {
    const h = hill(["a", "b"], two()); assert.ok(!h.all.a.cheer(0)); h.all.a.board("g1"); h.ride(300); h.all.a.cheer(0); h.ride(300); assert.deepEqual(h.heard, ["b"]); assert.equal(h.all.b.hear("z", { tag: "alp:watch", course: 0, cheer: 0, on: 0, seat: 1 }), null);
});
test("the list says who, which place of how many and how far", () => { const h = hill(["a"], two()); h.all.a.board("g1"); const [b, , x] = h.all.a.list(); assert.deepEqual(b, { uid: "b", name: "B", place: 2, of: 3, mode: 0, left: 4100, mine: true, watched: true }); assert.ok(!x.mine && x.place === 1 && x.of === 2); });
test("nonsense from the network is no message", () => { for (const m of [{}, { course: 0, on: 9, seat: 0, who: "a" }, { course: 99, on: 0, seat: 0, who: "a" }, { course: 0, on: 0, seat: 0, who: "a".repeat(99) }, { course: 0, cheer: 7, on: 0, seat: 0 }, { course: 0, rides: true }, { course: 0, rides: true, z: "far" }, { course: 0, on: 0, seat: .5, who: "a" }]) assert.equal(readWatch(m as never), null); });
test("who rides again is watched where they are now, not at the finish of the race before", () => {
    const h = hill(["k"], [race("g0", 0, rider("a", 4816, "done")), race("g1", 0, rider("a", 100))]); assert.deepEqual(h.all.k.races().map(q => q.id), ["g1"]); h.all.k.aim("g1"); assert.deepEqual(h.all.k.arrive(), { on: true, another: false });
    assert.equal(h.all.k.z("a"), 100); h.ride(1000); assert.equal(h.all.k.z("a"), 125); assert.equal(h.all.k.list().length, 1); assert.equal(h.all.k.list()[0].left, 4875);
});
