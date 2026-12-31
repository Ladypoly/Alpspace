import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { AREA, startOf } from "../src/lay.ts";
import { facing, woodAt } from "../src/wood.ts";

test("planks end the ride, snow and the air above them do not", () => {
    for (const [x, z, name] of [[0, 0, "porch"], [-15, 5, "terrace"], [-20, 9, "terrace"], [-1, 1.9, "door"], [-6, 9.8, "podium"], [9.4, 13.4, "gondola"]] as const) { assert.equal(woodAt({ x, y: .94, z }), name); assert.equal(woodAt({ x, y: 3, z }), "", "high above"); assert.equal(woodAt({ x, y: -3, z }), "", "under it"); }
    for (const [x, z] of [[3, 5], [0, 11.6], [-1, 9], [5, 20], [-9.4, 5], [-15, 14], [-25, 5]]) assert.equal(woodAt({ x, y: .94, z }), "", `${x} ${z}`);
});
test("nobody starts on wood", () => {
    for (let x = -14; x <= 14; x += .5) for (let z = AREA.from - 3; z < 34; z += .5) { const { at } = startOf({ x, y: 0, z }); assert.equal(woodAt(at), "", `${x} ${z}`); }
    for (const h of (JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/homes.json", import.meta.url), "utf8")) as Record<string, number[][]>).thaw) assert.equal(woodAt({ x: h[0], y: h[1], z: h[2] }), "");
});
test("whoever gets off looks the way they came", () => { assert.equal(Math.round(facing({ x: 0, y: 0, z: 5 }, { x: 0, y: 0, z: 4 })), 180); assert.equal(Math.round(facing({ x: 0, y: 0, z: 0 }, { x: 1, y: 0, z: 0 })), 90); assert.equal(facing(null, { x: 0, y: 0, z: 0 }), 180); });
