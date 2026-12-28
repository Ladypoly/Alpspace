import assert from "node:assert/strict";
import { test } from "node:test";
import { AREA, KEEP, makeLay, readLay, startOf } from "../src/lay.ts";
import type { P } from "../src/run.ts";

function lay() {
    const told: [string, number][] = [], signs: (P | null)[] = [], clock = { t: 0 };
    return { told, signs, clock, it: makeLay({ now: () => clock.t, tell: (m, v) => void told.push([m, v]), sign: at => void signs.push(at) }) };
}
const at = { x: 5, y: -.36, z: 17.5 };

test("what the graph says is read, and anything else is not", () => {
    assert.deepEqual(readLay('"took:12:1:3"', 12), { what: "took", id: 12, kind: 1, design: 3 }); assert.deepEqual(readLay("fell:900000:2:0", 12), { what: "fell", id: 900000, kind: 2, design: 0 });
    assert.deepEqual(readLay("lay:12:0:11:5000:-360:17500", 12), { what: "lay", id: 12, kind: 0, design: 11, at });
    for (const bad of ["", "lay:12:0:11", "lay:12:0:11:a:0:0", "took:0:0:0", "took:1:3:0", "took:1:0:12", "took:1.5:0:0", "gone:1:0:0"]) assert.equal(readLay(bad, 12), null, bad);
});
test("the ride starts where it lies when the way down is free, and in front of what stands there when not", () => {
    const free = startOf(at); assert.equal(free.moved, false); assert.deepEqual([free.at.x, free.at.z], [5, 17.5]); assert.ok(Math.abs(free.at.y - .58) < .001, "as high as a parked sled's rider");
    for (const x of [-8, -5.5, -2.7]) { const s = startOf({ x, y: -.39, z: 18 }); assert.equal(s.at.z, AREA.to, `${x}`); assert.equal(s.at.x, x); assert.ok(s.moved); }
    for (const p of [{ x: -14, y: 0, z: 5 }, { x: 3, y: 0, z: 2 }, { x: 40, y: -9, z: 60 }]) { const s = startOf(p); assert.ok(Math.abs(s.at.x) <= AREA.x && s.at.z >= AREA.from && s.at.z <= AREA.to && s.moved); assert.ok(s.at.y > .4 && s.at.y < .7); }
    for (const x of [-.7, 1.3, 2.85, 9]) assert.equal(startOf({ x, y: -.39, z: 18 }).moved, false, "nothing stands there since the gate has gone"); assert.ok(startOf({ x: 5, y: .3, z: 17.5 }).moved, "on top of something: down to the snow");
});
test("one place to click: on the last one laid, gone when it is taken up again", () => {
    const { it, told, signs } = lay(); it.hear({ what: "took", id: 1, kind: 0, design: 2 }); assert.equal(it.held()?.id, 1); assert.equal(it.lying(), null);
    it.hear({ what: "lay", id: 1, kind: 0, design: 2, at }); assert.equal(it.held(), null); assert.deepEqual(signs, [at]);
    it.hear({ what: "took", id: 1, kind: 0, design: 2 }); assert.equal(it.lying(), null); assert.equal(signs.at(-1), null); assert.deepEqual(told, []);
    it.hear({ what: "lay", id: 1, kind: 0, design: 2, at }); it.hear({ what: "lay", id: 2, kind: 2, design: 0, at }); assert.deepEqual(told, [["Lay:gone", 1]]); assert.equal(it.lying()?.id, 2);
    it.hear({ what: "took", id: 3, kind: 1, design: 0 }); it.hear({ what: "fell", id: 3, kind: 1, design: 0 }); assert.equal(it.lying()?.id, 2, "what falls indoors changes nothing outside"); assert.equal(it.held(), null);
});
test("nobody clicks on nothing: the place goes before the app takes the thing away", () => {
    const { it, told, signs, clock } = lay(); it.hear({ what: "lay", id: 4, kind: 0, design: 0, at }); clock.t = KEEP - 1; it.tick(); assert.ok(it.lying());
    clock.t = KEEP + 1; it.tick(); it.tick(); assert.equal(it.lying(), null); assert.equal(signs.at(-1), null); assert.deepEqual(told, [["Lay:gone", 4]]); assert.ok(KEEP < 120_000);
});
test("clearing takes what lies there and what is held, once", () => {
    const { it, told } = lay(); it.hear({ what: "lay", id: 4, kind: 0, design: 0, at }); it.hear({ what: "took", id: 5, kind: 2, design: 0 }); it.clear(); it.clear(); assert.deepEqual(told, [["Lay:gone", 4], ["Lay:gone", 5]]);
});
