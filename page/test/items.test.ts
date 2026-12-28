import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { BACK, COUNT, HAND, JUMPED, kindAt, makeItems, MEN, NAMES, type Plan, readBall, ROWS, SAFE } from "../src/items.ts";
import { SLOTS } from "../src/run.ts";

const plan: Plan = { rows: Array.from({ length: ROWS }, (_, r) => [-5, 0, 5].map(x => [x, 0, 100 + r * 100])), men: Array.from({ length: MEN }, (_, i) => [10, 0, 150 + i * 80]) };
// one mountain, everybody's page on it; graphs answer as told
function make(n: number) {
    const time = { now: 100 }, reports: Record<string, unknown>[] = [];
    const all = Array.from({ length: n }, (_, i) => {
        const p = { told: [] as string[], shown: new Set<string>(), said: [] as string[], paid: 0, boost: 0, slowed: 0, double: 0, i };
        const items = makeItems({
            tell: (m, v) => p.told.push(`${m}=${v}`), shout: m => { reports.push(m as Record<string, unknown>); const got = JSON.parse(JSON.stringify(m)) as Record<string, unknown>; for (const o of all) if (o.i !== i) { if (got.tag === "alp:ball") o.items.ball(`u${i}`, got); if (got.tag === "alp:struck") o.items.struck(`u${i}`, got); if (got.tag === "alp:guard") o.items.guarded(`u${i}`, got); } },
            now: () => time.now, place() {}, show: (name, on) => { if (on) p.shown.add(name); else p.shown.delete(name); }, rider: s => (s < n ? `u${s}` : null), name: uid => uid, pop: line => p.said.push(line), sound() {}, buzz() {},
            boost: v => { p.boost += v; }, slow: v => { p.slowed += v; }, pay: (_, v) => { p.paid += v; }, double: v => { p.double = v; }, grip: "Grip",
        });
        items.line(plan, i, 3, true); p.told.length = 0; return { ...p, items, p };
    });
    const ride = (i: number, x: number, z: number) => all[i].items.moved({ x, y: .9, z: z - 2 }, { x, y: .9, z: z + 2 });
    // throws, and the ball comes down on everybody's machine
    const hit = (from: number, to: number, high = 0) => { all[from].items.throw(); all[from].items.hear(`aim:${to}`); time.now += 1; for (const a of all) a.items.hear(`land:${from}:${to}:${high}`); };
    return { all, time, ride, hit, reports };
}

test("each row has one of snowballs and two others, and never more of a kind than there are models", () => {
    const n = [0, 0, 0, 0]; for (let r = 0; r < ROWS; r++) { const row = [0, 1, 2].map(c => kindAt(r, c)); assert.equal(row.filter(k => k === 0).length, 1); assert.equal(new Set(row).size, 3); row.forEach(k => n[k]++); }
    assert.deepEqual(n, [...COUNT]); assert.equal(make(1).all[0].p.shown.size, ROWS * 3 + MEN);
});
test("riding through takes it, it comes back later, riding past does not, nor being carried", () => {
    const { all: [a], ride, time } = make(1);
    ride(0, -1.5 - 5 - 2.7, 100); assert.equal(a.items.balls(), 0); a.items.moved({ x: 0, y: 0, z: 0 }, { x: -5, y: 0, z: 101 }); assert.equal(a.items.balls(), 0);
    ride(0, -5, 100); assert.equal(a.items.balls(), HAND); assert.ok(!a.p.shown.has(`Item${NAMES[0]}0`)); ride(0, -5, 100); assert.equal(a.p.said.length, 1);
    time.now += BACK + 1; a.items.tick(); assert.ok(a.p.shown.has(`Item${NAMES[0]}0`));
    a.items.moved({ x: 5, y: 5, z: 98 }, { x: 5, y: 5, z: 102 }); assert.equal(a.p.said.length, 1, "over it in a high jump");
});
test("a ball hits, pays the thrower and slows the other, who is then safe for a while", () => {
    const { all: [a, b], ride, hit, time } = make(2); ride(0, -5, 100); hit(0, 1);
    assert.equal(a.items.balls(), HAND - 1); assert.ok(b.p.slowed > 0); assert.equal(a.p.paid, 500); assert.ok(b.p.said.includes("SNOWBALL!") && b.p.said.includes("SPLAT!")); assert.ok(b.p.told.includes("Snow:fly=1"));
    const was = b.p.slowed; hit(0, 1); assert.equal(b.p.slowed, was); time.now += SAFE; hit(0, 1); assert.ok(b.p.slowed > was); assert.equal(a.items.balls(), 0); assert.equal(a.items.throw(), false);
});
test("whoever jumps is missed and paid; a shield takes one hit and is gone", () => {
    const { all: [a, b], ride, hit, time } = make(2); ride(0, -5, 100); hit(0, 1, JUMPED + 1); assert.equal(b.p.slowed, 0); assert.equal(b.p.paid, 300); assert.equal(a.p.paid, 0);
    time.now += 5; const s = [0, 1, 2].findIndex(c => kindAt(0, c) === 1); ride(1, [-5, 0, 5][s], 100); assert.ok(b.items.shielded()); assert.ok(a.p.told.includes("Snow:shield=11"));
    hit(0, 1); assert.equal(b.p.slowed, 0); assert.ok(!b.items.shielded()); assert.ok(a.p.told.includes("Snow:shield=10")); assert.equal(b.items.block(), false);
});
test("alone on the mountain there are snowmen: hit once each, paid, and back in a while", () => {
    const { all: [a], ride, hit, time } = make(1); ride(0, -5, 100); hit(0, SLOTS); assert.equal(a.p.paid, 300); assert.ok(!a.p.shown.has("Man0")); hit(0, SLOTS); assert.equal(a.p.paid, 300);
    a.items.throw(); assert.equal(Number(a.p.told.filter(t => t.startsWith("Snow:mask=")).at(-1)!.split("=")[1]), 0b1111_1110); time.now += 20; a.items.tick(); assert.ok(a.p.shown.has("Man0"));
});
test("nobody in reach costs nothing", () => { const { all: [a], ride } = make(1); ride(0, -5, 100); a.items.throw(); a.items.hear("aim:-1"); assert.equal(a.items.balls(), HAND); assert.ok(a.p.said.includes("NOBODY IN REACH")); });
test("a page only believes the rider of the board, on its own mountain", () => {
    const { all: [a] } = make(3), m = { by: 1, to: 0, course: 3 }; a.items.ball("u2", m); a.items.ball("u1", { ...m, course: 4 }); assert.equal(a.p.told.length, 0); a.items.ball("u1", m); a.items.ball("u1", m); assert.deepEqual(a.p.told, ["Snow:fly=100"]);
    for (const bad of [{ by: 1, to: 1, course: 3 }, { by: -1, to: 0, course: 3 }, { by: 1, to: SLOTS + MEN, course: 3 }, { by: SLOTS, to: 0, course: 3 }, { by: "1", to: 0, course: 3 }, {}]) assert.equal(readBall(bad), null);
    a.items.struck("u1", { by: 0, how: 0 }); assert.equal(a.p.paid, 0, "no throw, no pay");
});
test("switched off nothing hangs there and no ball hits", () => {
    const { all: [a, b], ride, hit } = make(2); b.items.line(plan, 1, 3, false); assert.equal(b.p.shown.size, 0); ride(0, -5, 100); hit(0, 1); assert.equal(b.p.slowed, 0); b.items.line(undefined, 1, 3, true); b.items.throw(); assert.equal(b.p.shown.size, 0);
});
const file = new URL("../../Assets/Alpspace/Ride/items.json", import.meta.url), plans = existsSync(file) ? JSON.parse(readFileSync(file, "utf8")) as Record<string, Plan> : {};
for (const [id, dir] of Object.entries({ village: "Village", ember: "Ember", city: "City", rails: "Rails", wave: "Wave", abyss: "Abyss", fair: "Fair", dragon: "Dragon", moon: "Moon" })) test(`${id}: six rows of three on the run and snowmen beside it, none in a landing or a crack`, () => {
    const p = plans[id]; assert.ok(p, "no places"); const c = JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${dir}/course.json`, import.meta.url), "utf8"));
    assert.equal(p.rows.length, ROWS); assert.equal(p.men.length, MEN); for (const r of p.rows) assert.equal(r.length, 3);
    const mid = (z: number) => { const i = Math.max(1, c.line.findIndex((q: number[]) => q[2] >= z)), [a, b] = [c.line[i - 1], c.line[i]]; return a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]); };
    const zs = p.rows.map(r => r[1][2]); zs.slice(1).forEach((z, i) => assert.ok(z - zs[i] > 85, `rows ${zs[i]} and ${z}`));
    for (const [x, , z] of [...p.rows.flat(), ...p.men]) {
        assert.ok(z > c.start + 80 && z < c.finish - 90, `z ${z}`); const half = c.halfWidth[c.line.findIndex((q: number[]) => q[2] >= z)]; assert.ok(Math.abs(x - mid(z)) < half - 1, `x ${x} at ${z}, line ${mid(z)}, half ${half}`);
        for (const l of c.lips) assert.ok(z < l.position[2] - 12 || z > l.position[2] + 50, `lip at ${l.position[2]}, item at ${z}`); for (const k of c.cracks ?? []) assert.ok(z < k[0][0] - 25 || z > k.at(-1)[0] + 40, `crack at ${k[0][0]}, item at ${z}`);
    }
});
test("between two only the nearer one is taken", () => { const { all: [a], ride } = make(1); ride(0, -2.4, 100); ride(0, -2.4, 102); assert.equal(a.p.said.length, 1); });
