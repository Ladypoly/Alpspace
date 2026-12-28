import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { GROUP, shortlist } from "../src/heat.ts";
import { SLOTS } from "../src/run.ts";

const homes = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/homes.json", import.meta.url), "utf8")) as Record<string, number[][]>;
test("the table after a run: all of eight, else the first three and those round this player", () => {
    assert.deepEqual(shortlist(8, 2), [0, 1, 2, 3, 4, 5, 6, 7]); assert.deepEqual(shortlist(GROUP, 0), [0, 1, 2, 3, 4, 5, 6, -1]); assert.deepEqual(shortlist(12, 11), [0, 1, 2, -1, 8, 9, 10, 11]);
    for (let me = 0; me < GROUP; me++) { const l = shortlist(GROUP, me); assert.ok(l.includes(me), `${me}`); assert.equal(l.length, 8); assert.equal(new Set(l).size, 8); }
});
// RideBuild.All writes the places: until it has run with fifty boards the file holds eight
test("fifty boards wait on every mountain, nobody within a bump's reach of the next on the way to the line", { skip: homes.village.length < SLOTS && "homes.json is older than the fifty boards: run RideBuild.All" }, () => {
    for (const [id, all] of Object.entries(homes)) {
        assert.equal(all.length, SLOTS, id); for (const [i, a] of all.entries()) for (const b of all.slice(i + 1)) { if (id === "park") assert.ok(Math.hypot(a[0] - b[0], a[2] - b[2]) > .9); else assert.ok(Math.hypot(a[0] - b[0], a[2] - b[2]) > 1.35, `${id} ${i}`); } // each row stops as far behind the one before as it stood
        if (id !== "park") assert.ok(all.every(h => Math.abs(h[0]) >= Math.abs(all[0][0])), "number 0 in the middle");
        if (id !== "park" && id !== "thaw") assert.ok(all.every(h => h[2] <= all[0][2]), `${id}: nobody ahead of the first row`);
    }
    assert.ok(homes.thaw.every(h => h[2] > 18.7), "beyond the gate, the signs and the sleds"); assert.ok(homes.park.every(h => h[2] < 17), "behind whoever starts from the yard");
});
