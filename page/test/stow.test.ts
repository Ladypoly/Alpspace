import assert from "node:assert/strict";
import { test } from "node:test";
import { makeStow, PLACES } from "../src/stow.ts";
import { type Beacon, makeHeats, readBeacon } from "../src/heat.ts";

const rack = () => { const at = Array(PLACES).fill(-1); let said = 0; const s = makeStow((i, g) => { at[i] = g; said++; }); return { at, show: s.show, said: () => said }; };
test("everybody's gear gets a place of its own and keeps it when others come and go", () => {
    const r = rack(); r.show([{ uid: "c", gear: 3 }], "c"); assert.deepEqual(r.at.slice(0, 3), [3, -1, -1]);
    r.show([{ uid: "a", gear: 20 }, { uid: "c", gear: 3 }], "c"); assert.deepEqual(r.at.slice(0, 3), [3, 20, -1]);
    r.show([{ uid: "a", gear: 20 }, { uid: "b", gear: 5 }], "a"); assert.deepEqual(r.at.slice(0, 3), [5, 20, -1]);
    r.show([], "a"); assert.ok(r.at.every(g => g === -1));
});
test("nothing is said twice", () => { const r = rack(), all = [{ uid: "a", gear: 1 }]; r.show(all, "a"); const n = r.said(); r.show(all, "a"); assert.equal(r.said(), n); });
test("with more riders than places everyone still sees their own", () => {
    const all = Array.from({ length: 50 }, (_, i) => ({ uid: `u${String(i).padStart(2, "0")}`, gear: i % 24 })), r = rack(); r.show(all, "u49"); assert.equal(r.at[PLACES - 1], 49 % 24); assert.deepEqual(r.at.slice(0, PLACES - 1), [0, 1, 2, 3, 4, 5, 6]);
    r.show(all, "u49"); assert.equal(r.at[PLACES - 1], 49 % 24);
});
test("the gondola's group knows what everyone rides until they are on it", () => {
    let t = 0; const box: { from: number; b: Beacon }[] = [], gear = [2, 17, 9];
    const all = gear.map((g, i) => makeHeats({ me: () => `u${i}`, now: () => t, stamp: () => `${i}`, say: b => box.push({ from: i, b: readBeacon(JSON.parse(JSON.stringify(b)))! }), gear: () => g }));
    const run = (ms: number) => { for (const end = t + ms; t < end; t += 50) { for (const h of all) h.tick(); for (const { from, b } of box.splice(0)) all.forEach((h, i) => { if (i !== from) h.hear(`u${from}`, `R${from}`, b); }); } };
    all[0].dock(0, 1); run(600); assert.deepEqual(all[2].racked(), [{ uid: "u0", gear: 2 }]); // seen from outside, too
    all[1].dock(0, 1); run(600); for (const h of all) assert.deepEqual(h.racked(), [{ uid: "u0", gear: 2 }, { uid: "u1", gear: 17 }]);
    run(8000); assert.equal(all[0].docked(), null); assert.deepEqual(all[0].racked().map(r => r.gear), [2, 17]); assert.deepEqual(all[2].racked(), []); // on the way: with them, not at the hut
    all[1].seated(); run(600); assert.deepEqual(all[0].racked(), [{ uid: "u0", gear: 2 }]);
});
test("a page of an older version says nothing about its gear and leaves the place empty", () => {
    const b = readBeacon({ tag: "alp:heat", id: "g.x", mode: 0, course: 0, phase: "dock", left: 4000, most: 9000, here: false, ready: false, z: 0, time: 0, score: 0, wins: 0 })!; assert.equal(b.gear, undefined);
    const h = makeHeats({ me: () => "me", now: () => 0, say() {} }); h.hear("old", "Old", b); assert.deepEqual(h.racked(), []); assert.equal(readBeacon({ ...b, gear: 999 })!.gear, 0, "a board this page does not know yet stands there as the first one");
});
