import assert from "node:assert/strict";
import { test } from "node:test";
import { LATER, makeRadio, NONE, OFF, ON, SAVED, spotOf, TELL } from "../src/radio.ts";

const settle = () => new Promise<void>(done => setImmediate(done));
function bench(saved: unknown = null, tell?: (v: number) => unknown) {
    const box: number[] = [], said: string[] = [], kept: unknown[] = [], warned: string[] = [];
    const radio = makeRadio({
        tell: (m, v) => { assert.equal(m, TELL); box.push(v); return tell?.(v); }, say: (a, b) => said.push(`${a}|${b}`), warn: t => warned.push(t),
        storage: { read: k => (k === SAVED ? saved : null), write: (k, v) => { assert.equal(k, SAVED); kept.push(v); } },
    });
    return { radio, box, said, kept, warned, at: async (slope: number | null) => { radio.tick(slope); await settle(); } };
}
const line = (l: readonly [string, string]) => l.join("|");

test("on from the seat at the start until back at the hut, and said once", async () => {
    const b = bench(); let was: number | null = null; const go = async (phase: string, ramp = false) => { was = spotOf(phase, 3, ramp, was); await b.at(was); };
    await go("hut"); assert.deepEqual(b.box, [NONE]); await go("boarding"); assert.deepEqual(b.box, [NONE]); assert.equal(b.said.length, 0);
    await go("count"); await go("ride"); await go("done"); await go("boarding"); await go("count"); await go("ride"); assert.deepEqual(b.box, [NONE, 3]); assert.deepEqual(b.said, [line(ON)]);
    await go("hut"); assert.deepEqual(b.box, [NONE, 3, NONE]); await go("count"); assert.deepEqual(b.said, [line(ON), line(ON)]);
});
test("a guest on a sled has it, the trick ramp has none", () => {
    assert.equal(spotOf("guest", 2, false, null), 2); for (const p of ["count", "ride", "done", "boarding", "guest"]) assert.equal(spotOf(p, 2, true, 2), null);
});
test("off is kept, silences the radio at once and stays off on every mountain", async () => {
    const b = bench(); await b.at(5); b.radio.set(false); await settle(); assert.deepEqual(b.box, [5, NONE]); assert.deepEqual(b.kept, [{ on: false }]); assert.equal(b.said.at(-1), line(OFF)); assert.equal(b.radio.live(), false);
    await b.at(null); await b.at(6); assert.deepEqual(b.box, [5, NONE]); assert.equal(b.said.length, 2);
    const again = bench({ on: false }); await again.at(4); again.radio.watch.on(4); await settle(); assert.deepEqual(again.box, [NONE]); assert.equal(again.said.length, 0);
});
test("switched on at the hut it opens nothing and says so", async () => {
    const b = bench({ on: false }); await b.at(null); b.radio.set(true); await settle(); assert.deepEqual(b.box, [NONE]); assert.deepEqual(b.said, [line(LATER)]); await b.at(0); assert.deepEqual(b.box, [NONE, 0]);
});
test("broken storage counts as on", () => { for (const s of [null, undefined, 7, "x", {}, { on: "no" }]) assert.equal(bench(s).radio.wanted(), true); });
test("whoever watches listens, their own ride comes first, and it ends with the watching", async () => {
    const b = bench(); await b.at(null); b.radio.watch.on(7); await settle(); await b.at(2); await b.at(null); b.radio.watch.off(); await settle(); assert.deepEqual(b.box, [NONE, 7, 2, 7, NONE]);
});
test("one that gets lost is sent again, and the last word counts", async () => {
    let fail = true; const b = bench(null, () => { if (fail) throw new Error("no answer"); }); await b.at(3); assert.equal(b.warned.length, 1); fail = false; await b.at(3); await b.at(3); assert.deepEqual(b.box, [3, 3]);
    let open = () => {}; const s = bench(null, v => (v === 3 ? new Promise<void>(done => { open = done; }) : undefined)); await s.at(3); await s.at(null); assert.deepEqual(s.box, [3]); open(); await settle(); await s.at(null); assert.deepEqual(s.box, [3, NONE]);
});
