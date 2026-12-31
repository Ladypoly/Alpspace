import assert from "node:assert/strict";
import { test } from "node:test";
import { Run, type Course, Spot, Headway } from "../src/run.ts";

const line = Array.from({ length: 80 }, (_, i) => [0, -i * 5 * .4, i * 5]);
const course: Course = { start: 0, finish: 390, gates: [], checkpoints: [{ position: { x: 0, y: -100, z: 250 }, yaw: 0 }], bells: [], line, cracks: [[[100, 0, 60, -40], [120, 0, 60, -48]]] };

test("a rider down in a crack is lost at once, one flying over it is not", () => {
    const run = new Run(course);
    assert.equal(run.lost({ x: 3, y: -30, z: 110 }), false);
    assert.equal(run.lost({ x: 3, y: -46, z: 110 }), false);
    assert.equal(run.lost({ x: 3, y: -53, z: 110 }), true);
    assert.equal(run.lost({ x: 80, y: -53, z: 110 }), false);
});

test("the rescue is before the crack with room to get going, and past it only the third time in a row", () => {
    const run = new Run(course);
    for (const z of [84, 101, 112]) { run.move({ x: 0, y: -40, z }); for (const n of [0, 1]) { const to = run.rescue(n).position.z; assert.ok(to <= 60 && to > 20, `${z} ${to}`); } }
    run.move({ x: 0, y: -60, z: 112 }); assert.ok(run.rescue(2).position.z >= 120);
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

test("rocking in a pocket is noticed, riding, braking and starting are not", () => {
    const run = (path: (t: number) => { x: number; z: number }, still = false) => { const spot = new Spot(); spot.leave(0); for (let t = 0; t < 12; t += .1) if (spot.held({ ...path(t), y: 0 }, t, still, 2.5)) return t; return -1; };
    const when = run(t => (t < 5 ? { x: 0, z: t * 15 } : { x: 0, z: 75 + 5 * Math.sin(t * 3) }));
    assert.ok(when > 7 && when < 9, String(when));
    assert.equal(run(t => ({ x: 0, z: 1.2 * t * t })), -1, "a slow start");
    assert.equal(run(t => ({ x: 20 * Math.sin(t), z: t * 2 })), -1, "wide turns");
    assert.equal(run(() => ({ x: 0, z: 0 }), true), -1, "standing on the brake");
});

test("a big jump off a side wall is no reason for a rescue, circling is", () => {
    const run = (z: (t: number) => number, flying: (t: number) => boolean) => { const h = new Headway(); h.leave(0, 0); for (let t = 0; t < 12; t += .1) if (h.lost(z(t), t, flying(t), 4)) return t; return -1; };
    const circling = run(t => 5 * Math.sin(t), () => false);
    assert.ok(circling > 3.9 && circling < 4.3, String(circling));
    assert.equal(run(t => (t < 7 ? t : 7 + (t - 7) * 15), t => t > 1 && t < 6), -1, "five seconds in the air");
    assert.equal(run(t => t * 6, () => false), -1, "slowly down");
});
