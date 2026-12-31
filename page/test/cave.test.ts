import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { CAVE, inCave } from "../src/cave.ts";

const read = (f: string) => JSON.parse(readFileSync(new URL("../../Assets/Alpspace/" + f, import.meta.url), "utf8"));
test("the tunnel the page knows is the one that was built", () => {
    const way = (read("Practice/places.json").way.knots as number[][]).map(k => k.slice(0, 3));
    for (const [x, y, z] of CAVE) assert.ok(way.some(k => Math.hypot(k[0] - x, k[1] - y, k[2] - z) < .2), `${x} ${y} ${z}`);
    for (const [x, y, z] of way.slice(6, 28)) assert.ok(inCave({ x, y, z }), "all the way to the lowest bend"); assert.ok(!inCave({ x: way[2][0], y: way[2][1], z: way[2][2] }), "in front of the mouth is still free ride");
});
test("nobody on the mountain itself is taken for one in the tunnel", () => {
    const c = read("Thaw/course.json"); for (const [n, line] of [["line", c.line], ...Object.entries(c.ways)] as [string, number[][]][]) for (const [x, y, z] of line) if (n !== "sunny") assert.ok(!inCave({ x, y: y + .9, z }), `${n} ${z}`);
});
