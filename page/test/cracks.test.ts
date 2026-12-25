import assert from "node:assert/strict";
import { test } from "node:test";
import { Run, type Course } from "../src/run.ts";

const line = Array.from({ length: 80 }, (_, i) => [0, -i * 5 * .4, i * 5]);
const course: Course = { start: 0, finish: 390, gates: [], checkpoints: [{ position: { x: 0, y: -100, z: 250 }, yaw: 0 }], bells: [], line, cracks: [[[100, 0, 60, -40], [120, 0, 60, -48]]] };

test("a rider down in a crack is lost at once, one flying over it is not", () => {
    const run = new Run(course);
    assert.equal(run.lost({ x: 3, y: -30, z: 110 }), false);
    assert.equal(run.lost({ x: 3, y: -46, z: 110 }), false);
    assert.equal(run.lost({ x: 3, y: -53, z: 110 }), true);
    assert.equal(run.lost({ x: 80, y: -53, z: 110 }), false);
});

test("the rescue is past the crack, also for one who fell in before it", () => {
    const run = new Run(course);
    for (const z of [84, 101, 112]) { run.move({ x: 0, y: -40, z }); assert.ok(run.rescue().position.z >= 120, String(z)); }
});
