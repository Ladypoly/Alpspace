import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { BALL, BIG, chances, DOUBLES, draw, FLURRY, HAND, JUMPED, KINDS, KITE, KITE_FOR, makeItems, MEN, need, OPEN, PATCH, PATCH_FOR, type Plan, readBall, readItem, ROCKET, ROCKET_FOR, ROLL, SAFE, SHIELD, SPARE, type Standing, TOP, TOW, WIDE } from "../src/items.ts";
import { SLOTS } from "../src/run.ts";

const ROWS = 9, plan: Plan = { rows: Array.from({ length: ROWS }, (_, r) => [-5, 0, 5].map(x => [x, 0, 100 + r * 100])), men: Array.from({ length: MEN }, (_, i) => [10, 0, 150 + i * 80]) };
// one mountain, everybody's page on it; graphs answer as told. z: how far down each of them is
function make(n: number, race = true) {
    const time = { now: 100 }, z = Array.from({ length: n }, (_, i) => (n - i) * 50), reports: Record<string, unknown>[] = [];
    const all = Array.from({ length: n }, (_, i) => {
        const p = { told: [] as string[], shown: new Set<string>(), said: [] as string[], label: "", paid: 0, boost: 0, slowed: 0, slipped: 0, double: 0, pull: 0, duck: false, luck: 0, i };
        const items = makeItems({
            tell: (m, v) => p.told.push(`${m}=${v}`), shout: m => { reports.push(m as Record<string, unknown>); const got = JSON.parse(JSON.stringify(m)) as Record<string, unknown>; for (const o of all) if (o.p.i !== i) { if (got.tag === "alp:ball") o.items.ball(`u${i}`, got); if (got.tag === "alp:item") o.items.item(`u${i}`, got); if (got.tag === "alp:struck") o.items.struck(`u${i}`, got); if (got.tag === "alp:guard") o.items.guarded(`u${i}`, got); } },
            now: () => time.now, random: () => p.luck, place() {}, show: (name, on) => { if (on) p.shown.add(name); else p.shown.delete(name); }, label: s => { p.label = s; }, rider: s => (s < n ? `u${s}` : null), name: uid => uid,
            standing: () => ({ place: 1 + z.filter(q => q > z[i]).length, of: n, gap: Math.max(...z) - z[i], race }), gap: uid => z[Number(uid.slice(1))] - z[i],
            ahead: reach => { const near = z.map((q, k) => [q - z[i], k]).filter(([d]) => d > 4 && d < reach).sort((a, b) => a[0] - b[0])[0]; return near ? near[1] : null; }, ducking: () => p.duck,
            pop: line => p.said.push(line), sound() {}, buzz() {}, boost: v => { p.boost += v; }, pull: v => { p.pull = v; }, slow: v => { p.slowed += v; }, slip: () => { p.slipped++; }, pay: (_, v) => { p.paid += v; }, double: v => { p.double = v; }, button: "B",
        });
        items.line(plan, i, 3, true); p.told.length = 0; return { items, p };
    });
    const ride = (i: number, x: number, at: number, y = .9) => all[i].items.moved({ x, y, z: at - 2 }, { x, y, z: at + 2 });
    const pass = (seconds: number) => { for (const end = time.now + seconds; time.now < end;) { time.now += .1; for (const a of all) a.items.tick(); } };
    const use = (i: number, kind: number) => { all[i].items.give(kind); return all[i].items.use(); };
    // throws, and it comes down on everybody's machine
    const hit = (from: number, to: number, high = 0, off = 0, kind: number = BALL) => { use(from, kind); all[from].items.hear(`aim:${to}`); time.now += 1; for (const a of all) a.items.hear(kind === BIG ? `roll:${from}:${to}:${high}:${off}` : `land:${from}:${to}:${high}`); };
    return { all, time, z, ride, pass, use, hit, reports };
}
const at = (place: number, of: number, gap: number, race = true): Standing => ({ place, of, gap, race });

test("a box: the icons roll for a second, then one item is there, and only then the button does something", () => {
    const { all: [a], ride, pass } = make(1); assert.equal([...a.p.shown].filter(s => s.startsWith("Box")).length, OPEN * 3);
    ride(0, 0, 100); assert.ok(!a.p.shown.has("Box1") && a.p.shown.has("Box0")); assert.equal(a.items.holding(), null); a.items.tick(); assert.equal([...a.p.shown].filter(s => s.startsWith("HudItem")).length, 1); assert.equal(a.items.use(), true); assert.equal(a.p.told.filter(t => t.startsWith("Snow:aim")).length, 0);
    pass(ROLL + .2); assert.equal(a.items.holding(), BALL); assert.ok(a.p.shown.has("HudItem0") && a.p.shown.has("HudBall2")); assert.equal(a.p.label, "B"); assert.ok(a.p.said.includes("SNOWBALLS!"));
});
test("one box of a row and no more; past it, high over it or carried there is none", () => {
    const { all: [a], ride } = make(1); ride(0, 9, 100); ride(0, 0, 100, 5); a.items.moved({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 101 }); assert.equal(a.p.told.length, 0); ride(0, -3.6, 100); ride(0, 0, 100); assert.equal(a.p.told.filter(t => t.startsWith("Snow:pick=")).length, 1);
});
test("the boxes behind a rider are the next ones ahead, down to the last row", () => {
    const { all: [a], ride } = make(1); ride(0, 9, 130); assert.equal([...a.p.shown].filter(s => s.startsWith("Box")).length, OPEN * 3); for (let z = 150; z < 900; z += 20) ride(0, 9, z); ride(0, 0, 900); assert.equal(a.p.told.filter(t => t.startsWith("Snow:pick=")).length, 1); ride(0, 9, 940); assert.equal([...a.p.shown].filter(s => s.startsWith("Box")).length, 0);
});
test("with a full slot a box gives boost and the item stays", () => { const { all: [a], ride } = make(1); a.items.give(SHIELD); ride(0, 0, 100); assert.equal(a.items.holding(), SHIELD); assert.equal(a.p.boost, SPARE); });
test("luck: the leader gets small things to defend with, the last one the strong ones, and never the same twice running", () => {
    for (const k of [ROCKET, BIG, FLURRY, TOW, KITE]) assert.equal(chances(at(1, 6, 0))[k], 0, KINDS[k]); const last = chances(at(6, 6, 400)); assert.ok(last[KITE] > 0 && last[TOW] > 0 && last[PATCH] === 0);
    assert.ok(need(at(2, 2, 10)) < .55 && need(at(2, 2, 300)) === 1, "close behind is no emergency"); assert.equal(chances(at(2, 2, 40))[KITE], 0); assert.equal(chances(at(3, 6, 90))[DOUBLES], 0); assert.ok(chances(at(3, 6, 90, false))[DOUBLES] > 0, "points count among tricks only");
    const alone = chances(at(1, 1, 0)); for (const k of [FLURRY, PATCH, TOW]) assert.equal(alone[k], 0, "nobody there for it"); assert.ok(alone[BALL] > 0 && alone[ROCKET] > 0);
    for (let r = 0; r < 1; r += .01) for (const s of [at(1, 6, 0), at(4, 6, 120), at(6, 6, 500), at(1, 1, 0)]) { const k = draw(s, ROCKET, r); assert.ok(k !== ROCKET && chances(s, ROCKET)[k] > 0); }
});
test("a ball hits, pays the thrower and slows the other, who is then safe from everything for a while", () => {
    const { all: [a, b], use, hit, time } = make(2); hit(0, 1); assert.equal(a.items.balls(), HAND - 1); assert.ok(b.p.slowed > 0); assert.equal(a.p.paid, 500); assert.ok(b.p.said.includes("SNOWBALL!") && b.p.said.includes("SPLAT!")); assert.ok(b.p.told.includes("Snow:fly=1"));
    const was = b.p.slowed; hit(0, 1, 0, 0, BIG); assert.equal(b.p.slowed, was, "safe from the big one too"); time.now += SAFE; hit(0, 1, 0, 0, BIG); assert.ok(b.p.slowed > was); assert.ok(b.p.told.includes("Snow:big=1")); assert.equal(a.items.holding(), null); assert.equal(use(0, SHIELD), true);
});
test("whoever jumps is missed and paid, from the big one it is enough to steer aside; a shield takes one hit and is gone", () => {
    const { all: [a, b], use, hit, time } = make(2); hit(0, 1, JUMPED + 1); assert.equal(b.p.slowed, 0); assert.equal(b.p.paid, 300); time.now += 2; hit(0, 1, 0, WIDE + 1, BIG); assert.equal(b.p.slowed, 0); assert.equal(b.p.paid, 600); assert.equal(a.p.paid, 0);
    time.now += 5; use(1, SHIELD); assert.ok(b.items.shielded()); assert.ok(a.p.told.includes("Snow:shield=11")); hit(0, 1); assert.equal(b.p.slowed, 0); assert.ok(!b.items.shielded()); assert.ok(a.p.told.includes("Snow:shield=10")); assert.equal(b.items.block(), false);
});
test("a flurry goes for all ahead and nobody behind, after a warning; ducking pays", () => {
    const { all: [a, b, c], use, pass } = make(3); a.p.duck = true; use(1, FLURRY); assert.ok(a.p.said.includes("FLURRY COMING!")); assert.ok(!c.p.said.includes("FLURRY COMING!")); pass(2); assert.equal(a.p.slowed, 0); assert.equal(a.p.paid, 300);
    use(2, FLURRY); pass(2); assert.ok(b.p.slowed > 0 && b.p.told.includes("Snow:flurry=1")); assert.equal(c.p.slowed, 0);
});
test("an ice patch lies behind the one who dropped it, catches one rider and melts", () => {
    const { all: [a, b], use, ride, pass, z } = make(2); z[0] = 300; z[1] = 250; ride(1, 9, 250); ride(0, 9, 300); use(0, PATCH); assert.ok(a.p.shown.has("Patch0") && b.p.shown.has("Patch0")); ride(0, 9, 299); assert.equal(a.p.slowed, 0, "not one's own"); ride(1, 9, 299); assert.ok(b.p.slowed > 0); assert.equal(b.p.slipped, 1); assert.ok(!b.p.shown.has("Patch0"));
    pass(PATCH_FOR + .5); assert.ok(!a.p.shown.has("Patch0"));
});
test("rocket, rope and kite pull for a while, no faster than the boost, and let go again; under the kite nothing hits", () => {
    const { all: [a, b, c], use, hit, pass } = make(3); use(1, ROCKET); assert.equal(b.p.pull, TOP); pass(ROCKET_FOR + .3); assert.equal(b.p.pull, 0);
    use(1, TOW); assert.ok(b.p.told.includes("Snow:rope=100") && c.p.told.includes("Snow:rope=100")); pass(5); use(0, TOW); assert.equal(a.p.pull, TOP, "nobody ahead: a rocket"); assert.ok(!a.p.told.some(t => t.startsWith("Snow:rope=0")));
    pass(5); use(2, KITE); hit(0, 2); assert.equal(c.p.slowed, 0); assert.equal(c.items.block(), true); pass(KITE_FOR + .3); assert.equal(c.p.pull, 0); hit(0, 2); assert.ok(c.p.slowed > 0); c.items.give(ROCKET); c.items.use(); c.items.stop(); assert.equal(c.p.pull, 0, "at the finish nothing pulls on");
});
test("alone on the mountain there are snowmen: hit once each, paid, and back in a while", () => {
    const { all: [a], hit, time } = make(1); hit(0, SLOTS); assert.equal(a.p.paid, 300); assert.ok(!a.p.shown.has("Man0")); hit(0, SLOTS); assert.equal(a.p.paid, 300);
    a.items.use(); assert.equal(Number(a.p.told.filter(t => t.startsWith("Snow:mask=")).at(-1)!.split("=")[1]), 0b1111_1110); time.now += 20; a.items.tick(); assert.ok(a.p.shown.has("Man0"));
});
test("nobody in reach costs nothing", () => { const { all: [a], use } = make(1); use(0, BIG); a.items.hear("aim:-1"); assert.equal(a.items.holding(), BIG); assert.ok(a.p.said.includes("NOBODY IN REACH")); });
test("a page only believes the rider of the board, on its own mountain", () => {
    const { all: [a, b], ride, z } = make(3), m = { by: 1, to: 0, course: 3 }; a.items.ball("u2", m); a.items.ball("u1", { ...m, course: 4 }); assert.equal(a.p.told.length, 0); a.items.ball("u1", m); a.items.ball("u1", m); assert.deepEqual(a.p.told, ["Snow:fly=100"]); assert.ok(b);
    for (const bad of [{ by: 1, to: 1, course: 3 }, { by: -1, to: 0, course: 3 }, { by: 1, to: SLOTS + MEN, course: 3 }, { by: SLOTS, to: 0, course: 3 }, { by: "1", to: 0, course: 3 }, {}]) assert.equal(readBall(bad), null);
    for (const bad of [{ by: 1, what: ROCKET, course: 3 }, { by: 1, what: PATCH, course: 3 }, { by: 1, what: PATCH, course: 3, at: [0, NaN, 0] }, { by: 1, what: PATCH, course: 3, at: [0, 0, 1e9] }, { by: 1, what: TOW, course: 3, to: 1 }, { by: 1, what: TOW, course: 3 }, { by: "1", what: KITE, course: 3 }, {}]) assert.equal(readItem(bad), null, JSON.stringify(bad));
    a.p.told.length = 0; a.items.item("u2", { by: 1, what: KITE, course: 3 }); a.items.item("u1", { by: 1, what: KITE, course: 9 }); assert.equal(a.p.told.length, 0); a.items.item("u1", { by: 1, what: KITE, course: 3 }); a.items.item("u1", { by: 1, what: KITE, course: 3 }); assert.deepEqual(a.p.told, ["Snow:kite=1"], "and not one after the other");
    ride(0, 9, z[0]); assert.equal(a.p.paid, 200, "the snowman beside the way"); a.p.paid = 0; a.items.item("u2", { by: 2, what: PATCH, course: 3, at: [0, 0, 5000] }); assert.ok(!a.p.shown.has("Patch0"), "a patch far from where they ride"); a.items.struck("u1", { by: 0, how: 0 }); assert.equal(a.p.paid, 0, "no throw, no pay");
});
test("switched off nothing hangs there and nothing hits", () => { const { all: [a, b], hit, use, pass } = make(2); b.items.line(plan, 1, 3, false); assert.equal(b.p.shown.size, 0); hit(0, 1); assert.equal(b.p.slowed, 0); b.items.line(undefined, 1, 3, true); assert.equal(b.items.use(), false); assert.equal(b.p.shown.size, 0); assert.ok(a); use(1, KITE); pass(1); assert.equal(b.p.pull, 0); });
const file = new URL("../../Assets/Alpspace/Ride/items.json", import.meta.url), plans = existsSync(file) ? JSON.parse(readFileSync(file, "utf8")) as Record<string, Plan> : {};
for (const [id, dir] of Object.entries({ village: "Village", ember: "Ember", city: "City", rails: "Rails", wave: "Wave", abyss: "Abyss", fair: "Fair", dragon: "Dragon", moon: "Moon" })) test(`${id}: rows of three on the run and snowmen beside it, none in a landing or a crack`, () => {
    const p = plans[id]; assert.ok(p, "no places"); const c = JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${dir}/course.json`, import.meta.url), "utf8"));
    assert.ok(p.rows.length >= 8, `${p.rows.length} rows`); assert.equal(p.men.length, MEN); for (const r of p.rows) assert.equal(r.length, 3);
    const mid = (z: number) => { const i = Math.max(1, c.line.findIndex((q: number[]) => q[2] >= z)), [a, b] = [c.line[i - 1], c.line[i]]; return a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]); };
    const zs = p.rows.map(r => r[1][2]); zs.slice(1).forEach((z, i) => assert.ok(z - zs[i] > 85, `rows ${zs[i]} and ${z}`));
    for (const [x, , z] of [...p.rows.flat(), ...p.men]) {
        assert.ok(z > c.start + 80 && z < c.finish - 90, `z ${z}`); const half = c.halfWidth[c.line.findIndex((q: number[]) => q[2] >= z)]; assert.ok(Math.abs(x - mid(z)) < half - 1, `x ${x} at ${z}, line ${mid(z)}, half ${half}`);
        for (const l of c.lips) assert.ok(z < l.position[2] - 12 || z > l.position[2] + 50, `lip at ${l.position[2]}, item at ${z}`); for (const k of c.cracks ?? []) assert.ok(z < k[0][0] - 25 || z > k.at(-1)[0] + 40, `crack at ${k[0][0]}, item at ${z}`);
    }
});
test("with nobody in reach the first press says so, the second trades the snowballs for boost, and a late one asks again", () => {
    const { all: [a], use, time } = make(1); use(0, BALL); a.items.hear("aim:-1"); assert.equal(a.items.balls(), HAND); assert.equal(a.p.boost, 0); time.now += 6; a.items.use(); a.items.hear("aim:-1"); assert.equal(a.items.balls(), HAND);
    time.now += 1; a.items.use(); a.items.hear("aim:-1"); assert.equal(a.items.balls(), 0); assert.equal(a.items.holding(), null); assert.equal(a.p.boost, SPARE);
});
