import assert from "node:assert/strict";
import { test } from "node:test";
import { makeSleds, type News, readSled, type Sleds, TAG } from "../src/sled.ts";
import { SLOTS, type P } from "../src/run.ts";

interface Player { uid: string; sleds: Sleds; pads: (P | null)[]; news: News[] }
// n players on one clock; what one shouts every other one hears at once. rider[slot] is who sits on that board
function room(n: number, spots = n) {
    const clock = { t: 0 }, rider: (string | null)[] = Array(40).fill(null), here = new Set<string>(), all: Player[] = [];
    for (let i = 0; i < n; i++) {
        const uid = `u${i}`, pads: (P | null)[] = Array(spots).fill(null); here.add(uid);
        const sleds = makeSleds({ me: () => uid, now: () => clock.t, present: u => here.has(u), rides: s => rider[s], spots, spot: (k, at) => { pads[k] = at; },
            shout: m => { const got = readSled(JSON.parse(JSON.stringify(m)), 40); if (got && here.has(uid)) for (const o of all) if (o.uid !== uid) o.sleds.hear(uid, got); } });
        all.push({ uid, sleds, pads, news: [] });
    }
    const run = (ms: number) => { for (const end = clock.t + ms; clock.t < end;) { clock.t += 100; for (const p of all) if (here.has(p.uid)) { const x = p.sleds.tick(); if (x) p.news.push(x); } } };
    return { all, rider, run, leave: (i: number) => here.delete(`u${i}`), up(i: number, at: P, slot: number) { rider[slot] = `u${i}`; all[i].sleds.drive(at, slot); } };
}
const spot = (x: number): P => ({ x, y: .58, z: 17.5 }), clickable = (p: Player) => p.pads.filter(Boolean).length;

test("many sleds wait at once, each with its own place to click, on boards beyond the eighth", () => {
    const r = room(14); for (let i = 0; i < 12; i++) r.up(i, spot(-8.1 + i), 20 + i); r.run(500);
    const seen = r.all[12].pads.filter(Boolean) as P[]; assert.equal(seen.length, 12); assert.equal(new Set(seen.map(p => p.x)).size, 12); assert.equal(clickable(r.all[0]), 11, "not on one's own");
    const k = r.all[12].pads.findIndex(p => p?.x === spot(-8.1 + 7).x); assert.ok(r.all[12].sleds.join(k)); r.run(500); assert.deepEqual(r.all[12].news, [{ kind: "on", uid: "u7", slot: 27, place: 1 }]); assert.deepEqual(r.all[7].sleds.guests(), ["u12"]);
    assert.equal(clickable(r.all[13]), 12, "there is still room at the back"); assert.ok(r.all[13].sleds.join(r.all[13].pads.findIndex(p => p?.x === spot(-8.1 + 7).x))); r.run(500); assert.deepEqual(r.all[13].news, [{ kind: "on", uid: "u7", slot: 27, place: 2 }]);
    assert.equal(clickable(r.all[0]), 10, "a full one has no place to click"); assert.equal(r.all[7].news.length, 0);
});
test("places to click stay on their sled while others come and go, and are given out again", () => {
    const r = room(4, 2); r.up(0, spot(4), 0); r.up(1, spot(5.5), 1); r.up(2, spot(7.5), 2); r.run(300); const { pads, sleds } = r.all[3]; assert.deepEqual(pads.map(p => p?.x), [4, 5.5], "two places only");
    r.all[0].sleds.now(2, 30, 0); r.run(300); assert.deepEqual(pads.map(p => p?.x), [7.5, 5.5]); r.leave(1); r.run(6000); assert.deepEqual(pads.map(p => p?.x), [7.5, undefined]); assert.equal(sleds.join(1), false);
});
test("three ask at once: one sits down, one stands at the back, the third is told", () => {
    const r = room(4); r.up(0, spot(4), 9); r.run(300); for (const i of [1, 2, 3]) r.all[i].sleds.join(0); r.run(4000);
    assert.deepEqual(r.all[1].news, [{ kind: "on", uid: "u0", slot: 9, place: 1 }]); assert.deepEqual(r.all[2].news, [{ kind: "on", uid: "u0", slot: 9, place: 2 }]); assert.deepEqual(r.all[3].news, [{ kind: "taken" }]);
});
test("one gets off alone: the other stays where they are, and the place is free for the next one, also for somebody who comes late", () => {
    const r = room(4); r.up(0, spot(4), 9); r.run(300); r.all[1].sleds.join(0); r.run(300); r.all[2].sleds.join(0); r.run(300); assert.deepEqual(r.all[0].sleds.guests(), ["u1", "u2"]);
    r.all[1].sleds.off(); r.run(1500); assert.deepEqual(r.all[0].sleds.guests(), ["u2"]); assert.equal(r.all[2].news.length, 1); assert.equal(r.all[2].sleds.with()?.place, 2);
    r.all[3].sleds.join(r.all[3].pads.findIndex(Boolean)); r.run(500); assert.deepEqual(r.all[3].news, [{ kind: "on", uid: "u0", slot: 9, place: 1 }]);
    r.all[0].sleds.now(2, 40, 9); r.run(1500); r.all[2].sleds.off(); r.run(1500); assert.deepEqual(r.all[0].sleds.guests(), ["u3"], "on the way, too"); assert.equal(r.all[1].sleds.join(0), false, "nobody gets on a sled that rides"); r.leave(3); r.run(1500); assert.deepEqual(r.all[0].sleds.guests(), [], "whoever left the room holds no place");
});
test("the one who steers changes boards or gives up: both friends hear of it, and only of their own sled's stunts", () => {
    const r = room(4), acts: [number, number][] = []; r.up(0, spot(4), 9); r.up(3, spot(7), 12); r.run(300); r.all[1].sleds.join(0); r.all[2].sleds.join(0); r.run(500); assert.equal(acts.length, 0);
    r.rider[9] = null; r.rider[11] = "u0"; r.all[0].sleds.now(1, 17, 11); r.run(300); for (const i of [1, 2]) { assert.deepEqual(r.all[i].news.at(-1), { kind: "slot", was: 9, slot: 11 }); }
    r.all[0].sleds.release(); r.run(300); for (const i of [1, 2]) { assert.deepEqual(r.all[i].news.at(-1), { kind: "off" }); assert.equal(r.all[i].sleds.with(), null); }
});
test("stunts reach those on that sled and nobody else", () => {
    const got: string[] = [], all = ["a", "b", "c", "d"].map(uid => ({ uid, sleds: null as unknown as Sleds })), clock = { t: 0 };
    for (const p of all) p.sleds = makeSleds({ me: () => p.uid, now: () => clock.t, rides: s => (s === 3 ? "a" : s === 4 ? "d" : null), spots: 2, act: n => { got.push(p.uid + n); }, shout: m => { const g = readSled(JSON.parse(JSON.stringify(m)), 40); if (g) for (const o of all) if (o !== p) o.sleds.hear(p.uid, g); } });
    const [a, b, c, d] = all; a.sleds.drive(spot(4), 3); d.sleds.drive(spot(6), 4); for (const p of all) p.sleds.tick(); b.sleds.join(0); b.sleds.tick(); a.sleds.act(1); d.sleds.act(2); a.sleds.act(0); assert.deepEqual(got, ["b1", "b0"]); assert.equal(c.sleds.with(), null);
});
// A page from before there was a third place: it knows `guest` alone, and this is all it reads of a message
test("pages of two versions in one room: the old ones get the bench or nothing, and are never told of a place they can't sit on", () => {
    const base = { tag: TAG, slot: 9, st: 1, at: [4, .58, 17.5], z: 17 }, sent: Record<string, unknown>[] = []; const make = (uid: string) => makeSleds({ me: () => uid, now: () => 1000, rides: () => "x", spots: 1, shout: m => { sent.push(JSON.parse(JSON.stringify(m))); } });
    const mine = make("me"); mine.drive(spot(4), 9); assert.equal(mine.hear("old1", readSled({ tag: TAG, ask: "me" })!), 1); assert.equal(mine.hear("old2", readSled({ tag: TAG, ask: "me" })!), 0, "the runners are not for one who would not know"); assert.equal(sent.at(-1)!.guest, "old1"); assert.equal(sent.at(-1)!.third, "");
    assert.equal(mine.hear("new1", readSled({ tag: TAG, ask: "me", back: true })!), 2); assert.equal(sent.at(-1)!.third, "new1"); assert.equal(typeof sent.at(-1)!.guest, "string", "an old page reads the message as ever");
    const me = make("me"); me.hear("x", readSled({ ...base, guest: "" }) as never); me.tick(); assert.equal(me.join(0), true); const full = make("me"); full.hear("x", readSled({ ...base, guest: "old1" }) as never); full.tick(); assert.equal(full.join(0), false, "an old sled has one place");
    assert.equal(mine.hear("stranger", readSled({ tag: TAG, leave: "me" })!), 0); assert.deepEqual(mine.guests(), ["old1", "new1"], "nobody gives away another one's place");
});
test("nobody is made to believe in a sled: whoever isn't on that board has none to click, and nonsense is not read", () => {
    const r = room(2); r.all[0].sleds.drive(spot(4), 5); r.run(500); assert.equal(clickable(r.all[1]), 0); r.rider[5] = "u0"; r.run(300); assert.equal(clickable(r.all[1]), 1);
    const good = { tag: TAG, slot: SLOTS - 1, st: 1, at: [4, .58, 17.5], z: 17, guest: "" }; assert.ok(readSled(good)); assert.equal(readSled({ ...good, slot: SLOTS }), null);
    for (const bad of [{ slot: -1 }, { st: 4 }, { at: [4, 0] }, { at: [400, 0, 17] }, { at: [4, "0", 17] }, { at: [4, null, 17] }, { at: null }, { z: null }, { guest: 5 }, { guest: "x".repeat(81) }, { third: 5 }, { third: null }, { third: "x".repeat(81) }, { guest: "a", third: "a" }, { leave: 3 }, { leave: "" }, { act: 10 }, { act: "1" }, { act: -1 }, { ask: 3 }, { ask: "" }]) assert.equal(readSled({ ...good, ...bad }), null, JSON.stringify(bad));
});
test("the one who steers gets off and a friend still sits there: everybody knows that the sled is not free yet, and soon after that it is", () => {
    const r = room(3); r.up(0, spot(4), 5); r.run(300); r.all[1].sleds.join(r.all[1].pads.findIndex(Boolean)); r.run(500); assert.equal(r.all[1].news[0]?.kind, "on"); for (const p of r.all) assert.equal(p.sleds.sat(5), true); assert.equal(r.all[2].sleds.sat(6), false);
    r.rider[5] = null; r.all[0].sleds.release(); for (const p of r.all) assert.equal(p.sleds.sat(5), true, "a friend sits on it"); r.run(200); for (const p of r.all) assert.equal(p.sleds.sat(5), false, "and now nobody");
    const q = room(3); q.up(0, spot(4), 5); q.run(300); q.all[1].sleds.join(q.all[1].pads.findIndex(Boolean)); q.run(500); q.leave(1); q.rider[5] = null; q.all[0].sleds.release(); q.run(200); assert.equal(q.all[2].sleds.sat(5), false, "whoever left the world sits nowhere");
});
