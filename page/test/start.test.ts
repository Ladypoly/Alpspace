import assert from "node:assert/strict";
import test from "node:test";
import { countdown, party, sign } from "../src/start.ts";

const say = (over: Partial<Parameters<typeof sign>[0]> = {}) => sign({ dock: null, aboard: false, away: false, mine: { mode: 0, course: 0 }, course: i => ["VILLAGE RUN", "EMBER BOWL"][i], mode: i => ["RACE", "TRICKS", "FREERIDE"][i], most: 6, ...over });
const dock = { mode: 0, course: 1, riders: 3, left: 4200, names: ["Anna", "Ben", "Cem"] };
test("an empty gondola shows where it would take this player", () => { assert.match(say(), /VILLAGE RUN.*\nRACE\n.*Step in/); assert.match(say({ mine: { mode: 1, course: 1 } }), /EMBER BOWL.*\nTRICKS/); });
test("with somebody in it, it shows where that one goes, how many are in and when it leaves", () => { const t = say({ dock }); assert.match(t, /EMBER BOWL.*\nRACE {3}3 of 6\n.*Leaves in 5/); assert.match(t, /Take the next one/); assert.match(say({ dock, mine: { mode: 0, course: 1 } }), /Anna \+ 2/); assert.match(say({ dock, aboard: true }), /Anna \+ 2/); });
test("while it is away the next one is announced", () => { assert.match(say({ away: true }), /next gondola is coming/); });
test("the clock and the names read well", () => { assert.equal(countdown(29_400), "0:30"); assert.equal(countdown(61_000), "1:01"); assert.equal(countdown(-5), "0:00"); assert.equal(party(["Anna"]), "Anna"); assert.equal(party(["Anna", "Ben"]), "Anna and Ben"); });
