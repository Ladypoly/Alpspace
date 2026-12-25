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

test("the wind helps only over a crevasse and only whoever comes up short", () => {
    const run = new Run(course);
    assert.equal(run.short({ x: 0, y: -44, z: 110 }), 1, "level with the edges");
    assert.equal(run.short({ x: 0, y: -40, z: 110 }), 0, "well above: a good jump is left alone");
    for (const p of [{ x: 0, y: -44, z: 90 }, { x: 0, y: -40, z: 102 }, { x: 0, y: -60, z: 125 }, { x: 70, y: -44, z: 110 }]) assert.equal(run.short(p), 0, "never beside it, or on its near edge");
    const long = (half: number) => new Run({ ...course, cracks: [[[100, 0, half, -40], [240, 0, half, -90]]] });
    assert.equal(long(20).short({ x: 0, y: -70, z: 170 }), 2, "a long narrow one: across");
    assert.equal(long(20).short({ x: 0, y: -64, z: 170 }), 0, "not for a hop on the snow beside it");
    assert.equal(long(20).short({ x: 0, y: -64, z: 170 }, true), 2, "but once lifted, all the way up");
    assert.equal(run.short({ x: 0, y: -43, z: 102 }), 1, "dropped straight in at the near edge");
});
