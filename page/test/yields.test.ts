import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { makeYields, readYields, REST, SLOW, type YieldFile, yieldsOf } from "../src/yields.ts";

// a slope that falls half a metre each metre; a fence across z 100, x -2..2, from 1.1 m over the line up to 3.3 m; a bush at z 200, x 0
const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_", LINE = [[0, 0, 0], [0, -200, 400]], two = (v: number) => A[v + 2048 >> 6] + A[v + 2048 & 63];
const step = (d: number) => { let s = ""; while (d > 62) { s += A[63]; d -= 63; } return s + A[d]; }, FILE: YieldFile = { gives: step(100) + two(-2) + A[4 * 8 + 1] + two(2), soft: step(100) + A[32] + A[1] + two(0) };
function ride(o: { x?: number; y?: number; v?: number; carried?: boolean }) {
    const y = makeYields(LINE), got: number[] = [], v = o.v ?? 30; y.fill(FILE); for (let k = 0; ; k++) { const z = 80 + v * k / 10; if (z > 220) return got; const m = y.met({ x: o.x ?? 0, y: -z / 2 + (o.y ?? 1.5), z }, 50 + k / 10, v, o.carried ?? false); if (m) got.push(m); }
}
test("the text is read back as columns, counted from the race line", () => {
    const all = readYields(FILE.gives, 1, 2, LINE); assert.equal(all.size, 5); const [low, high] = all.get(100 * 4096 + 2048 - 2)![0]; assert.ok(Math.abs(low - -48.9) < .01 && Math.abs(high - -46.7) < .01);
    assert.equal(readYields(FILE.soft, 2, 1, LINE).size, 1);
});
test("a fence and a bush each cost once, at any speed and between two reports", () => { for (const v of [10, 23, 31, 47, 60]) assert.deepEqual(ride({ v }), [1, 2], `at ${v} m/s`); });
test("beside it, over it, under it, or crawling: nothing", () => { assert.deepEqual(ride({ x: 6 }), []); assert.deepEqual(ride({ y: 6 }), []); assert.deepEqual(ride({ y: -4 }), []); assert.deepEqual(ride({ v: SLOW - 1 }), []); });
test("whoever is carried is left in peace, and so is everyone without the file", () => { assert.deepEqual(ride({ carried: true }), []); const y = makeYields(LINE); y.fill(null); for (let z = 80; z < 220; z += 3) assert.equal(y.met({ x: 0, y: -z / 2 + 1, z }, z, 30, false), 0); });
test("one row of things is one brake, not many", () => {
    let s = ""; for (let i = 0; i < 40; i++) s += step(i ? 1 : 100) + two(0) + A[1] + two(0); const y = makeYields(LINE), at: number[] = []; y.fill({ gives: s, soft: "" });
    for (let k = 0; k < 60; k++) if (y.met({ x: 0, y: -(90 + k) / 2 + 1, z: 90 + k }, k / 10, 10, false)) at.push(k / 10); assert.ok(at.length >= 2 && at.slice(1).every((t, i) => t - at[i] >= REST - 1e-9));
});
test("a file that is missing, broken or not there yet stops nobody, and is asked for again", async () => {
    let asked = 0; const no = async () => { asked++; throw new Error("offline"); };
    assert.equal(await yieldsOf("a", no), null); assert.equal(await yieldsOf("a", async () => ({ ok: false, json: async () => ({}) })), null); assert.equal(await yieldsOf("a", async () => ({ ok: true, json: async () => ({ gives: 3 }) })), null);
    const yes = async () => { asked++; return { ok: true, json: async () => FILE }; }; assert.deepEqual(await yieldsOf("a", yes), FILE); assert.deepEqual(await yieldsOf("a", no), FILE); assert.equal(asked, 2);
});
test("every mountain's file is small, can be read, and hardly anything brakes on the race line", () => {
    for (const id of ["Village", "Ember", "City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon"]) {
        const url = new URL(`../../Assets/WebRoot/yields-${id.toLowerCase()}.json`, import.meta.url); assert.ok(existsSync(url), id); const text = readFileSync(url, "utf8"); assert.ok(text.length < 25_000, `${id} ${text.length}`);
        const { line } = JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${id}/course.json`, import.meta.url), "utf8")) as { line: number[][] }, y = makeYields(line); y.fill(JSON.parse(text)); let t = 0; const on: number[] = [];
        for (let i = 0; i + 1 < line.length; i++) for (let k = 0; k < 4; k++) { const [x, h, z] = line[i].map((v, j) => v + (line[i + 1][j] - v) * k / 4); if (y.met({ x, y: h + .95, z }, t += 2, 20, false)) on.push(Math.round(z)); }
        assert.ok(on.length <= 6, `${id}: brakes on the race line at z ${on}`);
    }
});
