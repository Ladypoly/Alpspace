import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { ACTS, REST, makeActs, readAct, through } from "../src/acts.ts";
import type { P } from "../src/run.ts";
import type { SlopeId } from "../src/slopes.ts";

const DIRS: Partial<Record<SlopeId, string>> = { village: "Village", ember: "Ember", city: "City", rails: "Rails", wave: "Wave", abyss: "Abyss", fair: "Fair", dragon: "Dragon", moon: "Moon" };
const course = (dir: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${dir}/course.json`, import.meta.url), "utf8")) as { line: number[][]; start: number; finish: number };
const near = (p: P, dx: number, dy: number, dz: number): P => ({ x: p.x + dx, y: p.y + dy, z: p.z + dz });
function room(n: number) { // pages that hear each other, one clock
    let t = 100; const told: number[][] = Array.from({ length: n }, () => []);
    const all: ReturnType<typeof makeActs>[] = told.map((mine, i) => makeActs({
        tell: (_, id) => mine.push(id), now: () => t,
        shout: m => { const call = readAct(JSON.parse(JSON.stringify(m))); if (call) all.forEach((a, k) => { if (k !== i) a.heard(call.id); }); },
    }));
    return { all, told, pass(s: number) { t += s; } };
}

test("every mountain but the one with the lake has its act, each with a number of its own, beside the racing line", () => {
    assert.deepEqual(Object.keys(ACTS).sort(), ["abyss", "city", "dragon", "ember", "fair", "moon", "rails", "village", "wave"]);
    const ids = Object.values(ACTS).flat().map(a => a.id); assert.equal(new Set(ids).size, ids.length);
    for (const [slope, dir] of Object.entries(DIRS)) for (const a of ACTS[slope as SlopeId]!) {
        const c = course(dir!), k = c.line.findIndex(p => p[2] > a.at.z), p = c.line[k], q = c.line[k - 1], f = (a.at.z - q[2]) / (p[2] - q[2]), x = q[0] + (p[0] - q[0]) * f, y = q[1] + (p[1] - q[1]) * f;
        assert.ok(a.at.z > c.start + 100 && a.at.z < c.finish - 150, `${slope} has room to play`);
        assert.ok(Math.abs(a.at.x - x) < 20, `${slope} is ${Math.abs(a.at.x - x)} m off the line`);
        assert.ok(Math.abs(a.at.y - y) < 4, `${slope} lies ${a.at.y - y} m above the line`);
    }
});
test("the way between two reports counts, not the reports", () => {
    const a = ACTS.wave![0];
    assert.ok(through(near(a.at, 4, 1, -9), near(a.at, 4, 1, 9), a));
    assert.ok(through(near(a.at, 0, 8, -2), near(a.at, 0, 8, 1), a), "jumped over it");
    assert.ok(!through(near(a.at, 12, 1, -9), near(a.at, 12, 1, 9), a));
    assert.ok(!through(near(a.at, 0, 30, -2), near(a.at, 0, 30, 1), a));
    assert.ok(!through(near(a.at, 0, 1, -200), near(a.at, 0, 1, 200), a), "carried past it");
    assert.ok(!through(near(a.at, 12, 1, 0), near(a.at, 12, 1, 0), a), "standing still beside it");
});
test("it plays once for everyone, pays who set it off, and rests", () => {
    const r = room(3), a = ACTS.city![0], go = (i: number) => r.all[i].moved("city", near(a.at, 1, 1, -4), near(a.at, 1, 1, 4));
    assert.equal(go(0)?.id, a.id); assert.deepEqual(r.told, [[a.id], [a.id], [a.id]]);
    r.pass(1); assert.equal(go(1)?.id, a.id, "side by side: both are paid"); assert.equal(go(1), null, "but once"); assert.equal(go(0), null);
    assert.deepEqual(r.told, [[a.id], [a.id], [a.id]], "and it still plays once");
    r.pass(5); assert.equal(go(2), null); r.pass(REST - 6); assert.equal(go(2)?.id, a.id); assert.equal(r.told[0].length, 2);
});
test("only a number that stands for something is believed, and nobody can make it go off all the time", () => {
    for (const id of [7, -1, 1.5, "30", NaN, null, undefined]) assert.equal(readAct({ tag: "alp:act", id }), null);
    const r = room(1); for (let k = 0; k < 50; k++) { r.all[0].heard(30); r.pass(.1); }
    assert.equal(r.told[0].length, 1);
});
test("nothing goes off on the mountain with the lake", () => {
    const r = room(1); assert.equal(r.all[0].moved("thaw", { x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 5 }), null);
});
