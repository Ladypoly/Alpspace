import assert from "node:assert/strict";
import { test } from "node:test";
import { AGAIN, makeFire, OUT, readFire, says } from "../src/fire.ts";

test("fire: said when it lights and when it goes out, a hop in between is no end, a long one is said again", () => {
    const said: [number, boolean][] = []; let t = 0; const fire = makeFire(hot => said.push([t, hot > 0]));
    const run = (ms: number, burning: boolean) => { for (const end = t + ms; t < end; t += 100) fire(t, burning); };
    run(500, false); assert.equal(said.length, 0); run(600, true); assert.deepEqual(said.map(s => s[1]), [true]); run(200, false); run(300, true); assert.equal(said.length, 1);
    run(OUT + 100, false); assert.deepEqual(said.map(s => s[1]), [true, false]); run(2000, false); assert.equal(said.length, 2);
    run(3000, true); const more = said.slice(2); assert.ok(more.length >= 2 && more.length <= 4 && more.every(s => s[1])); assert.ok(more[1][0] - more[0][0] >= AGAIN);
});
test("fire: what another page sends is checked", () => {
    assert.deepEqual(readFire({ slot: 3, on: true }), { slot: 3, hot: 1 }, "a page that knows no specials"); assert.deepEqual(readFire({ slot: 3, on: false }), { slot: 3, hot: 0 });
    for (const hot of [0, 1, 2, 3, 4] as const) assert.deepEqual(readFire(JSON.parse(JSON.stringify(says(7, hot)))), { slot: 7, hot }); assert.deepEqual(([0, 1, 2, 3, 4] as const).map(h => says(7, h).on), [false, true, true, false, true], "what such a page sees");
    for (const m of [{ slot: 2, on: true, hot: 5 }, { slot: 2, on: true, hot: "3" }, { slot: 2, on: true, hot: 1.5 }, {}, { slot: -1, on: true }, { slot: 50, on: true }, { slot: 1.5, on: true }, { slot: 2, on: 1 }]) assert.equal(readFire(m), null);
});
test("fire: a special and an endless boost are said as they change, and an endless one again and again for whoever comes later", () => {
    const said: [number, number][] = []; let t = 0; const fire = makeFire(hot => said.push([t, hot])), run = (ms: number, ...how: [boolean, boolean, boolean]) => { for (const end = t + ms; t < end; t += 100) fire(t, ...how); };
    run(1000, false, true, false); run(300, false, false, true); assert.deepEqual(said.map(s => s[1]), [2, 3]); run(5000, false, false, true); const again = said.slice(1); assert.ok(again.every(s => s[1] === 3) && again.length >= 4); for (let i = 1; i < again.length; i++) assert.ok(again[i][0] - again[i - 1][0] <= AGAIN + 100);
    run(500, true, false, true); run(1000, false, false, true); run(500, false, false, false); assert.deepEqual(said.map(s => s[1]).filter((h, i, a) => h !== a[i - 1]), [2, 3, 4, 3, 0]);
});
