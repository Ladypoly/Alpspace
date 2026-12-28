import assert from "node:assert/strict";
import test from "node:test";
import { countdown, late, party, sign } from "../src/start.ts";

const say = (over: Partial<Parameters<typeof sign>[0]> = {}) => sign({ dock: null, aboard: false, away: false, mine: { mode: 0, course: 0 }, course: i => ["VILLAGE RUN", "EMBER BOWL"][i], mode: i => ["RACE", "TRICKS", "FREERIDE"][i], ...over });
const dock = { mode: 0, course: 1, riders: 3, left: 4200, names: ["Anna", "Ben", "Cem"] };
test("an empty gondola shows where it would take this player", () => { assert.match(say(), /VILLAGE RUN.*\nRACE\n.*Step in/); assert.match(say({ mine: { mode: 1, course: 1 } }), /EMBER BOWL.*\nTRICKS/); });
test("with somebody in it, it shows where that one goes, how many are in and when it leaves", () => { const t = say({ dock }); assert.match(t, /EMBER BOWL.*\nRACE {3}3 on board\n.*Leaves in 5/); assert.match(t, /Take the next one/); assert.match(say({ dock, mine: { mode: 0, course: 1 } }), /Anna \+ 2/); assert.match(say({ dock, aboard: true }), /Anna \+ 2/); });
test("while it is away the next one is announced", () => { assert.match(say({ away: true }), /next gondola is coming/); });
test("the clock and the names read well", () => { assert.equal(countdown(29_400), "0:30"); assert.equal(countdown(61_000), "1:01"); assert.equal(countdown(-5), "0:00"); assert.equal(party(["Anna"]), "Anna"); assert.equal(party(["Anna", "Ben"]), "Anna and Ben"); });
test("the wall of the cabin names only who is still loading, two lines of three at most", () => {
    const r = (i: number, load: number, here = false) => ({ uid: `u${i}`, name: i === 3 ? "A name far too long for it" : `Rider ${i}`, here, load }), plain = (t: string) => t.replace(/<[^>]*>/g, "").split("\n");
    assert.equal(late([r(0, 40)], "u0"), "", "alone"); assert.equal(late([r(0, 100), r(1, 100)], "u0"), "", "all here");
    assert.deepEqual(plain(late([r(0, 40.7), r(1, 100), r(2, 5), r(3, 99), r(4, 3, true)], "u0")), ["Still loading", "You 40%    Rider 2 5%    A name far to… 99%"]);
    const full = plain(late(Array.from({ length: 12 }, (_, i) => r(i + 10, i)), "u10")); assert.equal(full.length, 3); assert.match(full[2], /Rider 13 3% {4}Rider 14 4% {4}\+ 7 more/); assert.match(plain(late(Array.from({ length: 6 }, (_, i) => r(i + 10, i)), "")).at(-1)!, /Rider 15 5%$/);
});
