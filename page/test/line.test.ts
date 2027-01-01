import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { BEHIND, credit, detour, GAP, LINE, order, room, spot, TIGHT, WIDE } from "../src/line.ts";
import { gateAt } from "../src/travel.ts";

const dirs: Record<string, string> = { village: "Village", ember: "Ember", city: "City", rails: "Rails", wave: "Wave", abyss: "Abyss", fair: "Fair", dragon: "Dragon", moon: "Moon" };
test("side by side on one line, 2 m apart as long as there is room, never closer than 1.3 m and never outside the free snow", () => {
    assert.deepEqual(spot("city", 0, 1), { x: 0, back: 0 }); assert.deepEqual([0, 1].map(i => spot("city", i, 2).x), [-1, 1]);
    for (const [id, [lo, hi]] of Object.entries(WIDE)) for (let n = 1; n <= 50; n++) {
        const all = Array.from({ length: n }, (_, i) => spot(id, i, n)); for (const s of all) assert.ok(s.x >= lo - .01 && s.x <= hi + .01, `${id} ${n}: ${s.x}`);
        for (const a of all) for (const b of all) if (a !== b && a.back === b.back) assert.ok(Math.abs(a.x - b.x) > TIGHT - .02, `${id} ${n}`);
        assert.equal(all.filter(s => s.back === 0).length, Math.min(n, room(id))); if (n <= room(id, GAP)) for (let i = 1; i < n; i++) assert.ok(Math.abs(all[i].x - all[i - 1].x - GAP) < .02);
    }
    for (const id of Object.keys(WIDE)) console.log(id.padEnd(8), `${WIDE[id][0]} to ${WIDE[id][1]} m: ${room(id, GAP)} at 2 m, ${room(id)} at 1.3 m in one row`);
});
test("nobody's way crosses another's on the way from the gondola to the line", () => {
    for (const n of [1, 2, 3, 5, 8, 12, 13]) {
        const from = Array.from({ length: n }, (_, i) => { const g = gateAt([0, .15, 3.6], [0, .3, 12.6], i); return { id: `u${String(i).padStart(2, "0")}`, x: g.x, z: g.z }; }), line = order("city", from); assert.equal(new Set(line).size, n);
        // who stands left of somebody in the same row at the gondola stands left of them on the line as well
        for (const a of from) for (const b of from) if (Math.abs(a.z - b.z) < .1 && a.x < b.x - .1) assert.ok(line.indexOf(a.id) < line.indexOf(b.id), `${n}: ${a.id} ${b.id}`);
    }
});
test("the same way to the first gate for everybody: less than 3 cm between the longest and the shortest", () => {
    for (const [id, dir] of Object.entries(dirs)) {
        const gate = JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${dir}/course.json`, import.meta.url), "utf8")).gates[0], [x, , z] = gate.position, half = gate.half ?? 13;
        const ways = WIDE[id].map(at => detour({ x: at, y: 0, z: LINE }, { x, y: 0, z }, half - 1)); assert.ok(Math.max(...ways) < .03, `${id}: ${ways}`);
    }
});
test("a second row gets back what it stood behind", () => { assert.equal(spot("moon", room("moon"), 14).back, BEHIND); assert.ok(Math.abs(credit(BEHIND, 24) - .1) < 1e-9); assert.equal(credit(0, 20), 0); });
