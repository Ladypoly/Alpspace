import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { makeBend } from "../src/bend.ts";

const maps = ["Village", "Ember", "City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon"].map(name => ({ name, bend: makeBend(JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${name}/bend.json`, import.meta.url), "utf8"))) }));

test("a place in the scene leads back to the same straight metres, wherever anyone rides", () => {
    for (const { name, bend } of maps) for (let z = -20; z < 2300; z += 37) for (const x of [-60, -31, -8, 0, 15, 44, 60]) {
        const q = bend.back(bend.at({ x, y: 5, z }));
        assert.ok(Math.hypot(q.x - x, q.y - 5, q.z - z) < .01, `${name} ${x} ${z}: ${JSON.stringify(q)}`);
    }
});

test("the start stands straight, and the hill is never turned so far that down looks like up", () => {
    for (const { name, bend } of maps) {
        const at = bend.at({ x: 3, y: 0, z: 24 }); assert.ok(Math.hypot(at.x - 3, at.z - 24) < .5 && Math.abs(bend.yaw({ x: 0, y: 0, z: 24 })) < 2, name);
        for (let z = 0; z < 2400; z += 10) assert.ok(Math.abs(bend.yaw({ x: 0, y: 0, z })) < 72, `${name} ${z}`);
    }
});
