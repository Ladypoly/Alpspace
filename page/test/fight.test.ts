import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { BALLS, FASTEST, type FightPlan, makeFight, pack, readThrow, REST } from "../src/fight.ts";

const plan = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Hub/snowfight.json", import.meta.url), "utf8")) as FightPlan, [heap] = plan.heaps, mm = (v: number[]) => v.map(x => Math.round(x * 1000));
function make(n: number) {
    const time = { now: 50 }, all = Array.from({ length: n }, (_, i) => {
        const p = { told: [] as string[], board: "", free: true, on: true, i };
        const fight = makeFight({ plan, tell: (m, v) => p.told.push(`${m}=${v}`), shout: m => { for (const o of all) if (o.p.i !== i) o.fight.heard(`u${i}`, JSON.parse(JSON.stringify(m))); }, me: () => `u${i}`, name: u => u.toUpperCase(), now: () => time.now, free: () => p.free, on: () => p.on, say: t => { p.board = t; }, buzz() {}, took() {} });
        return { p, fight };
    });
    const go = `go:${mm([heap[0], 1.5, heap[2], 3, 2, 9]).join(":")}`;
    const toss = (i: number) => { all[i].fight.heap(1); time.now += .5; all[i].fight.trigger(1, true); all[i].fight.hear(go); time.now += .5; };
    return { all, time, toss, go };
}
test("click the heap, click again: the ball leaves the hand and flies on every machine", () => {
    const { all: [a, b], toss } = make(2); toss(0); assert.deepEqual(a.p.told.slice(0, 3), ["Fight:hold=2", "Fight:throw=1", "Fight:hold=0"]); const fly = a.p.told[3]; assert.match(fly, /^Fight:fly=\d{37}$/); assert.deepEqual(b.p.told, [fly]); assert.ok(!a.fight.holding());
});
test("in VR: grip in the heap takes one, opening the hand throws with its swing; the same click does not throw at once", () => {
    const { all: [a], time, go } = make(1); a.fight.grip(0, true); assert.deepEqual(a.p.told, ["Fight:grab=0"]); a.fight.hear("scoop:0"); assert.ok(a.fight.holding()); a.fight.grip(1, false); a.fight.trigger(1, true); assert.equal(a.p.told.length, 2);
    time.now += 1; a.fight.grip(0, false); assert.equal(a.p.told.at(-1), "Fight:throw=2"); a.fight.hear(go); assert.ok(!a.fight.holding()); a.fight.heap(1); a.fight.trigger(1, true); assert.equal(a.p.told.at(-1), "Fight:hold=2");
});
test("a can that is hit falls once and counts for who threw, on every board alike", () => {
    const { all: [a, b], toss, time } = make(2); toss(0); const t = plan.targets[0], hit = `hit:0:${mm(t.at).join(":")}`; for (const x of [a, b]) { x.fight.hear(hit); x.fight.hear(hit); assert.equal(x.p.told.filter(m => m === "Fight:knock=0").length, 1); assert.match(x.p.board, /U0 {2}1/); }
    time.now += REST + 1; a.fight.hear(hit); assert.match(a.p.board, /U0 {2}2/); a.fight.hear("hit:0:0:0:0"); assert.match(a.p.board, /U0 {2}2/);
});
test("whoever is hit says so, and it counts once; not oneself, not who has switched it off", () => {
    const { all: [a, b], toss } = make(2); toss(0); a.fight.hear("me:0"); assert.ok(!a.p.told.includes("Snow:face=1")); b.fight.hear("me:0"); b.fight.hear("me:0"); assert.equal(b.p.told.filter(m => m === "Snow:face=1").length, 1); assert.match(a.p.board, /U0 {2}1/); assert.match(b.p.board, /U0 {2}1/);
    const { all: [, d], toss: again } = make(2); d.p.on = false; again(0); d.fight.hear("me:0"); assert.ok(!d.p.told.includes("Snow:face=1"));
});
test("off to the gondola the ball is put down, and nobody on a mountain takes one", () => { const { all: [a] } = make(1); a.fight.heap(); a.p.free = false; a.fight.tick(); assert.ok(!a.fight.holding()); a.fight.heap(); a.fight.grip(0, true); assert.ok(!a.fight.holding()); });
test("nonsense from the network does nothing", () => {
    const { all: [a] } = make(1), ok = [...mm(heap), 0, 1000, 5000]; assert.ok(readThrow({ v: ok }, plan.heaps)); for (const v of [ok.slice(1), [...ok.slice(0, 5), NaN], [...ok.slice(0, 5), FASTEST * 1000 + 1], [40_000, 0, 40_000, 0, 0, 0], ["1", 0, 0, 0, 0, 0], "x"]) assert.equal(readThrow({ v }, plan.heaps), null);
    a.fight.heard("u9", { do: "throw", v: ok }); a.fight.heard("u9", { do: "throw", v: ok }); assert.equal(a.p.told.length, 1); a.fight.heard("u9", { do: "splat", by: "u7" }); a.fight.hear("hit:7:0:0:0"); a.fight.hear("hit:x"); assert.ok(!a.p.board.includes("U7"));
});
test("the graph reads each number at a fixed place", () => { const s = pack(BALLS - 1, [-12345, 0, 49999, -1, 1, 24000]); assert.equal(s.length, 37); assert.equal(Number(s.slice(1, 7)) - 50_000, -12345); assert.equal(Number(s.slice(31, 37)) - 50_000, 24000); });
