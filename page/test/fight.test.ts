import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { assist, BALLS, FASTEST, type FightPlan, makeFight, pack, readThrow, REST } from "../src/fight.ts";

const plan = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Hub/snowfight.json", import.meta.url), "utf8")) as FightPlan, [heap] = plan.heaps, mm = (v: number[]) => v.map(x => Math.round(x * 1000));
function make(n: number) {
    const time = { now: 50 }, all = Array.from({ length: n }, (_, i) => {
        const p = { told: [] as string[], board: "", free: true, on: true, vr: true, i };
        const fight = makeFight({ plan, tell: (m, v) => p.told.push(`${m}=${v}`), shout: m => { for (const o of all) if (o.p.i !== i) o.fight.heard(`u${i}`, JSON.parse(JSON.stringify(m))); }, me: () => `u${i}`, name: u => u.toUpperCase(), now: () => time.now, free: () => p.free, on: () => p.on, say: t => { p.board = t; }, buzz() {}, took() {}, vr: () => p.vr });
        return { p, fight };
    });
    const go = `go:${mm([heap[0], 1.5, heap[2], 3, 2, 9]).join(":")}:1`;
    const toss = (i: number) => { all[i].fight.hear("scoop:1"); time.now += .5; all[i].fight.hear(go); time.now += .5; };
    return { all, time, toss, go };
}
test("a ball is grabbed and thrown: it leaves the hand and flies on every machine", () => {
    const { all: [a, b], toss } = make(2); toss(0); assert.equal(a.p.told[0], "Fight:ball=0"); const fly = a.p.told[1]; assert.match(fly, /^Fight:fly=\d{37}$/); assert.deepEqual(b.p.told, [fly]); assert.ok(!a.fight.holding());
});
test("in VR no button throws; without it a click does, but not the one that took the ball", () => {
    const { all: [a], time, go } = make(1); a.fight.hear("scoop:1"); time.now += 1; a.fight.click(); assert.deepEqual(a.p.told, ["Fight:ball=0"]); a.fight.hear(go);
    time.now += 1; a.p.vr = false; a.fight.hear("scoop:1"); a.fight.click(); assert.equal(a.p.told.at(-1), "Fight:ball=1"); time.now += .5; a.fight.click(); assert.equal(a.p.told.at(-1), "Fight:let=1"); a.fight.hear(go); assert.match(a.p.told.at(-1)!, /^Fight:fly=/);
});
test("one in each hand: each is thrown for itself, and never faster than the others believe", () => {
    const { all: [a, b], time, go } = make(2); a.fight.hear("scoop:0"); a.fight.hear("scoop:1"); a.fight.hear(go); assert.ok(a.fight.holding()); time.now += .5; a.fight.hear(`go:${mm([heap[0], 1.5, heap[2], 5, 5, 40]).join(":")}:0`); assert.ok(!a.fight.holding()); assert.equal(b.p.told.length, 2);
    a.fight.hear(go); a.fight.hear("scoop:1"); time.now += 1; a.fight.hear(`go:${mm([80, 1.5, 80, 3, 2, 9]).join(":")}:1`); assert.equal(b.p.told.length, 2, "nothing in the hand, or carried off: nothing flies");
});
const lands = (from: number[], v: number[], at: number[]) => { let best = 9; for (let t = 0; t < 3; t += .005) best = Math.min(best, Math.hypot(from[0] + v[0] * t - at[0], from[1] + v[1] * t - 4.905 * t * t - at[1], from[2] + v[2] * t - at[2])); return best; };
test("a throw that nearly goes there hits; one that goes elsewhere, or is far too weak, is left alone", () => {
    const from = [0, 1.5, 0], head = [1, 1.6, 9], can = [-4, .5, 6];
    for (const v of [[1.2, 1, 10], [.4, 4, 9], [2, -1, 12]]) { const w = assist(from, v, [can, head], 8); assert.ok(lands(from, w, head) < .3, `${v}`); assert.ok(Math.hypot(...w) <= FASTEST); }
    assert.deepEqual(assist(from, [-9, 2, -3], [head, can], 8), [-9, 2, -3]); assert.deepEqual(assist(from, [.3, 1, 3], [head], 8), [.3, 1, 3]); assert.deepEqual(assist(from, [0, 0, 1], [head], 8), [0, 0, 1]);
    assert.ok(assist(from, [0, -4, 8], [], 8)[1] > -2, "opened late"); assert.equal(assist(from, [0, -9, 3], [], 8)[1], -9, "meant for the ground");
});
test("a can that is hit falls once and counts for who threw, on every board alike", () => {
    const { all: [a, b], toss, time } = make(2); toss(0); const t = plan.targets[0], hit = `hit:0:${mm(t.at).join(":")}`; for (const x of [a, b]) { x.fight.hear(hit); x.fight.hear(hit); assert.equal(x.p.told.filter(m => m === "Fight:knock=0").length, 1); assert.match(x.p.board, /U0 {2}1/); }
    time.now += REST + 1; a.fight.hear(hit); assert.match(a.p.board, /U0 {2}2/); a.fight.hear("hit:0:0:0:0"); assert.match(a.p.board, /U0 {2}2/);
});
test("whoever is hit says so, and it counts once; not oneself, not who has switched it off", () => {
    const { all: [a, b], toss } = make(2); toss(0); a.fight.hear("me:0"); assert.ok(!a.p.told.includes("Snow:face=1")); b.fight.hear("me:0"); b.fight.hear("me:0"); assert.equal(b.p.told.filter(m => m === "Snow:face=1").length, 1); assert.match(a.p.board, /U0 {2}1/); assert.match(b.p.board, /U0 {2}1/);
    const { all: [, d], toss: again } = make(2); d.p.on = false; again(0); d.fight.hear("me:0"); assert.ok(!d.p.told.includes("Snow:face=1"));
});
test("off to the gondola the ball is put away, and nobody on a mountain takes one", () => { const { all: [a], go } = make(1); a.fight.hear("scoop:1"); a.p.free = false; a.fight.tick(); assert.ok(!a.fight.holding()); assert.equal(a.p.told.at(-1), "Fight:let=2"); a.fight.hear(go); a.fight.hear("scoop:0"); assert.ok(!a.fight.holding()); assert.ok(!a.p.told.some(m => m.startsWith("Fight:fly"))); });
test("nonsense from the network does nothing", () => {
    const { all: [a] } = make(1), ok = [...mm(heap), 0, 1000, 5000]; assert.ok(readThrow({ v: ok }, plan.heaps)); for (const v of [ok.slice(1), [...ok.slice(0, 5), NaN], [...ok.slice(0, 5), FASTEST * 1000 + 1], [40_000, 0, 40_000, 0, 0, 0], ["1", 0, 0, 0, 0, 0], "x"]) assert.equal(readThrow({ v }, plan.heaps), null);
    a.fight.heard("u9", { do: "throw", v: ok }); a.fight.heard("u9", { do: "throw", v: ok }); assert.equal(a.p.told.length, 1); a.fight.heard("u9", { do: "splat", by: "u7" }); a.fight.hear("hit:7:0:0:0"); a.fight.hear("hit:x"); assert.ok(!a.p.board.includes("U7"));
});
test("the graph reads each number at a fixed place", () => { const s = pack(BALLS - 1, [-12345, 0, 49999, -1, 1, 24000]); assert.equal(s.length, 37); assert.equal(Number(s.slice(1, 7)) - 50_000, -12345); assert.equal(Number(s.slice(31, 37)) - 50_000, 24000); });
test("who is hit shows it on every machine at once, and who threw it hears so; a bell rings for everyone", () => {
    const time = { now: 50 }, ids = ["u0", "u1", "u2"], targets = [...plan.targets, { name: "bell", toy: "Bell", at: [9, 2, 9], middle: [9, 1.7, 9], r: .3 }];
    const all = ids.map((id, i) => { const told: string[] = [], rung: string[] = [], cheers: string[] = []; const fight = makeFight({ plan: { ...plan, targets }, tell: (m, v) => void told.push(`${m}=${v}`), shout: m => { for (const o of all) if (o.i !== i) o.fight.heard(id, JSON.parse(JSON.stringify(m))); }, me: () => id, others: () => ids.filter(u => u !== id), name: u => u.toUpperCase(), now: () => time.now, free: () => true, on: () => true, say() {}, buzz() {}, took() {}, vr: () => true, ring: t => void rung.push(t), cheer: n => void cheers.push(n) }); return { i, told, rung, cheers, fight }; });
    const [a, b, c] = all; a.fight.hear("scoop:1"); time.now += .5; a.fight.hear(`go:${mm([heap[0], 1.5, heap[2], 3, 2, 9]).join(":")}:1`); assert.ok(c.told.includes("Fight:foe=0u0") && c.told.includes("Fight:foe=1u1"), "those who only watch know the bodies too");
    a.fight.hear("got:0:0"); assert.deepEqual(a.cheers, ["U1"]); assert.ok(a.told.includes("Fight:cheer=0")); time.now += .1; b.fight.hear("me:0"); assert.deepEqual(a.cheers, ["U1"], "once"); assert.ok(!a.told.some(m => m.startsWith("Fight:struck")), "already seen here"); assert.ok(c.told.includes("Fight:struck=1"), "not seen here: shown now"); assert.deepEqual(c.cheers, []);
    c.fight.hear("got:0:0"); assert.deepEqual(c.cheers, [], "nobody is hit by their own ball"); for (const x of all) { x.fight.hear(`hit:0:${mm([9, 1.7, 9]).join(":")}`); assert.deepEqual(x.rung, ["Bell"]); assert.ok(!x.told.some(m => m.startsWith("Fight:knock"))); }
});
