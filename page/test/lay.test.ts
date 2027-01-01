import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { AREA, BACK, FLOOR, KEEP, makeLay, PADS, readLay, startOf } from "../src/lay.ts";
import type { P } from "../src/run.ts";

function lay() {
    const told: [string, number][] = [], signs: (P | null)[] = [], clock = { t: 0 };
    return { told, signs, clock, it: makeLay({ now: () => clock.t, tell: (m, v) => void told.push([m, v]), sign: (_, at) => void signs.push(at) }) };
}
const at = { x: 5, y: -.36, z: 17.5 };

test("what the graph says is read, and anything else is not", () => {
    assert.deepEqual(readLay('"took:12:1:3"', 12), { what: "took", id: 12, kind: 1, design: 3 }); assert.deepEqual(readLay("fell:900000:2:0", 12), { what: "fell", id: 900000, kind: 2, design: 0 });
    assert.deepEqual(readLay("lay:12:0:11:5000:-360:17500", 12), { what: "lay", id: 12, kind: 0, design: 11, at });
    for (const bad of ["", "lay:12:0:11", "lay:12:0:11:a:0:0", "took:0:0:0", "took:1:3:0", "took:1:0:12", "took:1.5:0:0", "gone:1:0:0"]) assert.equal(readLay(bad, 12), null, bad);
});
test("the ride starts where it lies, or just in front of what stands in its way", () => {
    for (const p of [{ x: 5, y: -.36, z: 17.5 }, { x: 4.4, y: -.26, z: 15.8 }, { x: 0, y: -.7, z: 27 }, { x: -12, y: -6.3, z: 46 }]) { const s = startOf(p); assert.equal(s.moved, false, `${p.x} ${p.z}`); assert.deepEqual([s.at.x, s.at.z], [p.x, p.z]); assert.ok(Math.abs(s.at.y - p.y - .94) < .001); }
    for (const p of [{ x: -8.5, y: -.2, z: 14.5 }, { x: -2, y: -.2, z: 15 }, { x: -5.5, y: -.36, z: 17.5 }, { x: 9.3, y: -.1, z: 13 }]) { const s = startOf(p); assert.ok(s.moved); assert.ok(s.at.z > p.z && s.at.z < p.z + 5, `${p.x} ${p.z} to ${s.at.z}`); assert.equal(startOf({ ...s.at, y: s.at.y - .94 }).moved, false, "and that place is free"); }
    for (const p of [{ x: -14, y: 0, z: 5 }, { x: 3, y: 0, z: 2 }, { x: 40, y: -9, z: 200 }]) { const s = startOf(p); assert.ok(Math.abs(s.at.x) <= AREA.wide && s.at.z >= AREA.from && s.at.z <= AREA.to && s.moved); }
    assert.ok(startOf({ x: 5, y: .3, z: 17.5 }).moved, "on top of something: down to the snow");
});
test("what is thrown into the snow stays there, each with its own place to click", () => {
    const { it, told, signs } = lay(); it.hear({ what: "took", id: 1, kind: 0, design: 2 }); assert.equal(it.held()?.id, 1); assert.equal(it.lying(0), null);
    it.hear({ what: "lay", id: 1, kind: 0, design: 2, at }); assert.equal(it.held(), null); assert.deepEqual(signs, [at]);
    it.hear({ what: "took", id: 1, kind: 0, design: 2 }); assert.equal(it.lying(0), null); assert.equal(signs.at(-1), null); assert.deepEqual(told, []);
    for (let id = 1; id <= PADS; id++) it.hear({ what: "lay", id, kind: 0, design: 2, at }); assert.deepEqual(told, [], "none of them goes"); assert.equal(it.lying(1)?.id, 2);
    it.hear({ what: "took", id: 9, kind: 1, design: 0 }); it.hear({ what: "fell", id: 9, kind: 1, design: 0 }); assert.equal(it.lying(1)?.id, 2, "what falls indoors changes nothing outside"); assert.equal(it.held(), null);
    it.hear({ what: "lay", id: 50, kind: 2, design: 0, at }); assert.deepEqual(told, [["Lay:gone", 1]], "one too many: the oldest goes"); assert.equal(it.lying(0)?.id, 50);
});
test("dropped indoors a few stay on the floor, not a heap of them", () => {
    const { it, told } = lay(); for (let id = 1; id <= FLOOR + 1; id++) { it.hear({ what: "took", id, kind: 0, design: 0 }); it.hear({ what: "fell", id, kind: 0, design: 0 }); } assert.deepEqual(told, [["Lay:gone", 1]]);
    it.hear({ what: "took", id: 2, kind: 0, design: 0 }); it.hear({ what: "fell", id: 2, kind: 0, design: 0 }); assert.equal(told.length, 1, "the same one again");
});
test("what lies for ten seconds and nobody touches goes, and its place to click with it; the app's own limit is only for a page that says nothing", () => {
    const { it, told, signs, clock } = lay(); it.hear({ what: "lay", id: 4, kind: 2, design: 0, at }); clock.t = KEEP - 1; it.tick(); assert.ok(it.lying(0)); assert.deepEqual(told, []);
    clock.t = KEEP + 1; it.tick(); it.tick(); assert.equal(it.lying(0), null); assert.equal(signs.at(-1), null); assert.deepEqual(told, [["Lay:sink", 4]], "softly, and said once"); assert.equal(KEEP, 10_000); assert.ok(BACK > KEEP + 5_000 && BACK <= 30_000);
    assert.equal(Number(/const float Back = (\d+);/.exec(readFileSync(new URL("../../tools/LayBuild.cs", import.meta.url), "utf8"))?.[1]) * 1000, BACK, "the same number in the scene");
});
test("taken up again after eight seconds: nothing goes out of the hand, and its ten seconds begin anew", () => {
    const { it, told, clock } = lay(), board = { id: 4, kind: 0, design: 0 } as const; it.hear({ what: "lay", ...board, at }); clock.t = 8000; it.tick(); it.hear({ what: "took", ...board }); clock.t = 60_000; it.tick(); assert.deepEqual(told, []); assert.equal(it.held()?.id, 4);
    it.hear({ what: "lay", ...board, at }); clock.t = 69_000; it.tick(); assert.ok(it.lying(0)); clock.t = 70_001; it.tick(); assert.deepEqual(told, [["Lay:sink", 4]]);
});
test("dropped indoors it goes as well, from when it lies still", () => {
    const { it, told, clock } = lay(), sled = { id: 8, kind: 2, design: 0 } as const; it.hear({ what: "took", ...sled }); clock.t = 30_000; it.tick(); it.hear({ what: "fell", ...sled }); clock.t = 30_000 + KEEP; it.tick(); assert.deepEqual(told, [], "a moment to fall"); clock.t = 32_001 + KEEP; it.tick(); it.tick(); assert.deepEqual(told, [["Lay:sink", 8]]);
    it.hear({ what: "fell", ...sled }); clock.t += 5000; it.hear({ what: "took", ...sled }); clock.t += 90_000; it.tick(); assert.equal(told.length, 1);
});
test("clicked after nine seconds it is ridden, and nothing goes a second time; the others go while their owner rides", () => {
    const { it, told, clock } = lay(); it.hear({ what: "lay", id: 4, kind: 0, design: 0, at }); it.hear({ what: "lay", id: 5, kind: 2, design: 0, at }); clock.t = 9000; it.tick(); it.ridden(4); it.away(true); clock.t = 10_500; it.tick(); assert.deepEqual(told, [["Lay:gone", 4], ["Lay:sink", 5]]);
});
test("away on a ride only what was in the hand is gone; what lies in the snow is there on the way back", () => {
    const { it, told, signs } = lay(); it.hear({ what: "lay", id: 4, kind: 0, design: 0, at }); it.hear({ what: "lay", id: 6, kind: 1, design: 0, at }); it.hear({ what: "took", id: 5, kind: 2, design: 0 });
    it.ridden(6); it.away(true); it.away(true); assert.deepEqual(told, [["Lay:gone", 6], ["Lay:gone", 5]]); assert.equal(signs.at(-1), null); it.away(false); assert.deepEqual(signs.at(-1), at); assert.equal(it.lying(0)?.id, 4); assert.equal(it.lying(1), null);
    it.away(true); it.hear({ what: "took", id: 7, kind: 0, design: 0 }); assert.deepEqual(told.at(-1), ["Lay:gone", 7], "nothing in the hand while riding");
});
