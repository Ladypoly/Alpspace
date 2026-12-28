import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { SLOTS } from "../src/run.ts";
import { ahead, GRASS, makeBare, PLANKS, readGround, SNOW, STONE, type BareFile } from "../src/bare.ts";

const file = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/bare.json", import.meta.url), "utf8")) as Record<string, BareFile>;
const course = (n: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${n}/course.json`, import.meta.url), "utf8")) as { ways: Record<string, number[][]>; line: number[][] };

test("a box counts in its own cells and at its own height, and nowhere else", () => {
    const under = makeBare({ cell: 2, boxes: [[10, -3, 2, 4, 3, 50], [20, 0, 1, 1, 2]] });
    assert.equal(under({ x: -5.9, y: 50.9, z: 20.1 }), PLANKS); assert.equal(under({ x: 1.9, y: 50.9, z: 23.9 }), PLANKS); assert.equal(under({ x: 2.1, y: 50.9, z: 21 }), SNOW); assert.equal(under({ x: 0, y: 50.9, z: 24.1 }), SNOW);
    assert.equal(under({ x: 0, y: 60, z: 21 }), SNOW, "high above it"); assert.equal(under({ x: 0, y: 45, z: 21 }), SNOW, "in the hold of the ship"); assert.equal(under({ x: 1, y: -900, z: 41 }), STONE); assert.equal(makeBare()({ x: 0, y: 0, z: 0 }), SNOW);
});
test("it is felt a report ahead, but never across a rescue", () => {
    assert.deepEqual(ahead({ x: 1, y: 5, z: 12 }, { x: 0, y: 6, z: 10 }), { x: 2, y: 4, z: 14 }); assert.deepEqual(ahead({ x: 1, y: 5, z: 80 }, { x: 0, y: 6, z: 10 }), { x: 1, y: 5, z: 80 }); assert.deepEqual(ahead({ x: 1, y: 5, z: 8 }, null), { x: 1, y: 5, z: 8 });
});
test("the mountains stay mountains of snow: every way is nearly all white, the ship is planks, the volcano has bare stone, the valley grass", () => {
    const all = (n: string, key: string) => Object.values(course(n).ways).map(l => { const under = makeBare(file[key]); const seen = l.map(([x, y, z]) => under({ x, y: y + .9, z })); return { seen, bare: seen.filter(Boolean).length / l.length }; });
    for (const [n, key] of [["Ember", "ember"], ["City", "city"], ["Wave", "wave"], ["Dragon", "dragon"]]) for (const w of all(n, key)) assert.ok(w.bare < .13, `${n} ${w.bare}`);
    assert.ok(all("Wave", "wave").some(w => w.seen.includes(PLANKS))); assert.ok(file.ember.boxes.some(b => b[4] === 2));
    const thaw = all("Thaw", "thaw"); for (const w of thaw) { assert.ok(w.bare < .4, `${w.bare}`); assert.ok(w.seen.slice(0, w.seen.length >> 1).filter(Boolean).length < w.seen.length * .08); } assert.ok(thaw.some(w => w.seen.includes(GRASS)));
});
test("only a real board and a real ground are believed from others", () => {
    assert.deepEqual(readGround({ slot: 3, under: 2 }), { slot: 3, under: 2 }); for (const m of [{ slot: SLOTS, under: 1 }, { slot: 1 }, { slot: 1.5, under: 1 }, { slot: 1, under: 44 }, { slot: "1", under: 1 }, { slot: 1, under: NaN }]) assert.equal(readGround(m), null);
});
