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
    const k = r.all[12].pads.findIndex(p => p?.x === spot(-8.1 + 7).x); assert.ok(r.all[12].sleds.join(k)); r.run(500); assert.deepEqual(r.all[12].news, [{ kind: "on", uid: "u7", slot: 27 }]); assert.equal(r.all[7].sleds.guest(), "u12");
    assert.equal(clickable(r.all[13]), 11, "a full one has no place to click"); assert.equal(r.all[7].news.length, 0);
});
test("places to click stay on their sled while others come and go, and are given out again", () => {
    const r = room(4, 2); r.up(0, spot(4), 0); r.up(1, spot(5.5), 1); r.up(2, spot(7.5), 2); r.run(300); const { pads, sleds } = r.all[3]; assert.deepEqual(pads.map(p => p?.x), [4, 5.5], "two places only");
    r.all[0].sleds.now(2, 30, 0); r.run(300); assert.deepEqual(pads.map(p => p?.x), [7.5, 5.5]); r.leave(1); r.run(6000); assert.deepEqual(pads.map(p => p?.x), [7.5, undefined]); assert.equal(sleds.join(1), false);
});
test("two ask at once: one sits down, the other is told", () => {
    const r = room(3); r.up(0, spot(4), 9); r.run(300); r.all[1].sleds.join(0); r.all[2].sleds.join(0); r.run(4000);
    assert.deepEqual(r.all[1].news, [{ kind: "on", uid: "u0", slot: 9 }]); assert.deepEqual(r.all[2].news, [{ kind: "taken" }]);
});
test("nobody is made to believe in a sled: whoever isn't on that board has none to click, and nonsense is not read", () => {
    const r = room(2); r.all[0].sleds.drive(spot(4), 5); r.run(500); assert.equal(clickable(r.all[1]), 0); r.rider[5] = "u0"; r.run(300); assert.equal(clickable(r.all[1]), 1);
    const good = { tag: TAG, slot: SLOTS - 1, st: 1, at: [4, .58, 17.5], z: 17, guest: "" }; assert.ok(readSled(good)); assert.equal(readSled({ ...good, slot: SLOTS }), null);
    for (const bad of [{ slot: -1 }, { st: 4 }, { at: [4, 0] }, { at: [400, 0, 17] }, { at: [4, "0", 17] }, { at: [4, null, 17] }, { at: null }, { z: null }, { guest: 5 }, { guest: "x".repeat(81) }, { ask: 3 }, { ask: "" }]) assert.equal(readSled({ ...good, ...bad }), null, JSON.stringify(bad));
});
