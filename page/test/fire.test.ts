import assert from "node:assert/strict";
import { test } from "node:test";
import { AGAIN, makeFire, OUT, readFire } from "../src/fire.ts";

test("fire: said when it lights and when it goes out, a hop in between is no end, a long one is said again", () => {
    const said: [number, boolean][] = []; let t = 0; const fire = makeFire(on => said.push([t, on]));
    const run = (ms: number, burning: boolean) => { for (const end = t + ms; t < end; t += 100) fire(t, burning); };
    run(500, false); assert.equal(said.length, 0); run(600, true); assert.deepEqual(said.map(s => s[1]), [true]); run(200, false); run(300, true); assert.equal(said.length, 1);
    run(OUT + 100, false); assert.deepEqual(said.map(s => s[1]), [true, false]); run(2000, false); assert.equal(said.length, 2);
    run(3000, true); const more = said.slice(2); assert.ok(more.length >= 2 && more.length <= 4 && more.every(s => s[1])); assert.ok(more[1][0] - more[0][0] >= AGAIN);
});
test("fire: what another page sends is checked", () => {
    assert.deepEqual(readFire({ slot: 3, on: true }), { slot: 3, on: true }); for (const m of [{}, { slot: -1, on: true }, { slot: 50, on: true }, { slot: 1.5, on: true }, { slot: 2, on: 1 }]) assert.equal(readFire(m), null);
});
