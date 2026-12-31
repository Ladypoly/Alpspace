import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { ASTRAY, Astray, ROOM, Run, sidesOf } from "../src/run.ts";
import { readCourse } from "../src/slopes.ts";

const DIRS = ["Village", "Ember", "City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon"];
const file = (d: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${d}/course.json`, import.meta.url), "utf8"));

test("every way, gate, bell and checkpoint of every mountain lies on its course", () => {
    for (const d of DIRS) {
        const f = file(d), run = new Run(readCourse(f));
        for (const [name, way] of Object.entries(f.ways as Record<string, number[][]>)) for (const [x, y, z] of way) assert.equal(run.beside({ x, y, z }), 0, `${d} ${name} at ${z}`);
        for (const g of run.course.gates) for (const s of [-1, 1]) assert.ok(run.beside({ ...g.position, x: g.position.x + s * g.half }) <= ROOM, `${d} gate at ${g.position.z}`);
        for (const p of [...run.course.checkpoints.map(c => c.position), ...run.course.bells]) assert.ok(run.beside(p) <= ROOM, `${d} at ${p.x} ${p.z}: ${run.beside(p)}`);
    }
});
test("forty metres past the edge is beside the course", () => {
    for (const d of DIRS) { const run = new Run(readCourse(file(d))), i = 60, z = run.course.line[i][2]; assert.ok(Math.abs(run.beside({ x: run.course.sides![i][1] + 40, y: 0, z }) - 40) < 1e-6, d); }
});
test("First Thaw has no sides: it is there to ride all over", () => assert.equal(readCourse(file("Thaw")).sides, undefined));
test("a short way out is forgiven, a long one ends where it began, hopping along the edge does not help", () => {
    const a = new Astray(), p = (z: number) => ({ x: 0, y: 0, z }); a.leave(0);
    assert.equal(a.out(p(10), 0, .1), 0); let t = .1, z = 10; const go = (metres: number, secs: number) => { let r = 0; for (let i = 0; i < secs * 10; i++) { t += .1; z += 3; r = Math.max(r, a.out(p(z), metres, t)); } return r; };
    assert.equal(go(ROOM + 5, ASTRAY - .3), 1); assert.equal(a.from, 13); assert.equal(go(0, 6), 0); assert.equal(a.from, null);
    const left = z + 3; assert.equal(go(ROOM + 5, 1.2), 1); go(0, .5); assert.equal(go(ROOM + 5, 2.5), 2); assert.equal(a.from, left);
});
test("a jump that flies straight on over a bend is not off the track, the snow beside it is", () => {
    const a = new Astray(), p = (z: number) => ({ x: 0, y: 0, z }); a.leave(0); for (let t = 0; t < 4; t += .1) assert.equal(a.out(p(t * 30), 25, t, true), 0);
    let r = 0; for (let t = 4; t < 4 + ASTRAY + .5; t += .1) r = Math.max(r, a.out(p(t * 30), 25, t)); assert.equal(r, 2);
});
test("the rescue brings back to where the course was left, not to where the short cut led", () => {
    const run = new Run(readCourse(file("City"))); run.move({ x: 0, y: 0, z: 900 }); for (const [n, z] of [[0, 500], [1, 500]]) { const to = run.rescue(n, z).position.z; assert.ok(to <= z && to > z - 60, `${to}`); } const to = run.rescue().position.z; assert.ok(to <= 900 && to > 860, `${to}`);
});
test("who leaves twice comes back to where they left last", () => {
    const a = new Astray(), p = (z: number) => ({ x: 0, y: 0, z }); a.leave(0); let t = 0, z = 0, r = 0;
    const go = (metres: number, seconds: number) => { for (let i = 0; i < seconds * 10 && r < 2; i++) { t += .1; z += 3; r = a.out(p(z), metres, t); } };
    go(ROOM + 5, 2.5); go(0, 3); const left = z; go(ROOM + 5, 3); assert.equal(r, 2); assert.ok(a.from! > left && a.from! < left + 5);
});
test("who is back on the course and jumps there is not told off again", () => {
    const a = new Astray(), p = (z: number) => ({ x: 0, y: 0, z }); a.leave(0); let t = 0, z = 0;
    const go = (metres: number, seconds: number, flying = false) => { let r = 0; for (let i = 0; i < seconds * 10; i++) { t += .1; z += 3; r = Math.max(r, a.out(p(z), metres, t, flying)); } return r; };
    assert.equal(go(ROOM + 5, 2), 1); assert.equal(go(0, 1), 0); assert.equal(go(0, 2, true), 0); assert.equal(go(ROOM + 5, 1, true), 1);
});
test("who falls far beside the mountain is brought back in the air, a wide jump is not", () => {
    const fly = (metres: number, seconds: number) => { const a = new Astray(); a.leave(0); let r = 0; for (let t = .1; t < seconds; t += .1) r = Math.max(r, a.out({ x: 0, y: 0, z: t * 30 }, metres, t, true)); return r; };
    assert.equal(fly(30, 8), 0); assert.equal(fly(80, 2), 1); assert.equal(fly(80, 4), 2);
});
test("the floor of the run counts as course, also where it reaches past the usual width", () => {
    const line = [[0, 0, 0], [0, 0, 5]];
    assert.deepEqual(sidesOf(line, [10, 10], undefined, undefined, [[-6, 25], [-30, 9]]), [[-30, 25], [-30, 25]]);
    assert.deepEqual(sidesOf(line, [10, 10]), [[-10, 10], [-10, 10]]);
});
