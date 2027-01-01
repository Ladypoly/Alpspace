import assert from "node:assert/strict";
import { test } from "node:test";
import { makeHeats, QUICK, readBeacon, type Beacon } from "../src/heat.ts";
import { order } from "../src/line.ts";
import { between, CYCLE, makeTogether, wrap } from "../src/together.ts";

// the start with many pages: clocks of their own, messages lost and late, a graph that answers after a while, ticks that do not fall together
function room(n: number, { loss = 0, lag = 80, seed = 5, clock = (_: number): boolean => true } = {}) {
    let t = 0, r = seed; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, here = Array(n).fill(true), went: number[] = [], noticed: number[] = [], post: { at: number; to: number; go(): void }[] = [];
    const real = () => wrap(t + CYCLE - 20_000), uid = (i: number) => `user-${String(i).padStart(2, "0")}-${(i * 7919).toString(36)}`; // the turn ends in the middle of it
    const clocks = Array.from({ length: n }, (_, i) => { const c = makeTogether({ now: () => t + i * 54_321, ask: k => { if (clock(i)) post.push({ at: t + 5 + rnd() * 25, to: i, go: () => { const text = `clock:${k}:${Math.round(real())}`; post.push({ at: t + 5 + rnd() * 25, to: i, go: () => c.hear(text) }); } }); } }); return c; });
    const all = Array.from({ length: n }, (_, i) => makeHeats({ me: () => uid(i), now: () => t + i * 54_321, stamp: () => `${i}`, room: clocks[i], line: (_, q) => order("city", q), say: b => {
        if (here[i]) for (let to = 0; to < n; to++) if (to !== i && rnd() >= loss) { const m: Beacon = readBeacon(JSON.parse(JSON.stringify(b)))!; post.push({ at: t + lag * (.5 + rnd()), to, go: () => all[to].hear(uid(i), `P${i}`, m) }); }
    } }));
    const run = (ms: number) => { for (const end = t + ms; t < end;) { t += 5; for (let k = post.length - 1; k >= 0; k--) if (post[k].at <= t) { const [m] = post.splice(k, 1); if (here[m.to]) m.go(); } for (let i = 0; i < n; i++) if (here[i] && (t + i * 35) % 100 === 0) { clocks[i].tick(); for (const e of all[i].tick()) if (e.kind === "go") { went[i] = all[i].went() - i * 54_321; noticed[i] = t; } } } };
    const sit = (i: number) => all[i].seated([0, 1.3, -1.3, 2.6, -2.6][i % 5], 8.5 + Math.floor(i / 5) * 1.9);
    run(2000); all.forEach(h => { h.dock(0, 2); run(60); }); run(8000);
    return { all, run, sit, here, went, noticed, now: () => t };
}
const spread = (g: number[]) => { const v = g.filter(x => x !== undefined); return Math.max(...v) - Math.min(...v); };
const places = (r: ReturnType<typeof room>, who: number[]) => who.map(i => r.all[i].line());

for (const [n, loss, lag] of [[2, 0, 80], [6, .25, 250], [13, .25, 400], [30, .1, 150]] as const) test(`${n} riders, ${loss * 100} % lost, up to ${lag * 1.5} ms late: one line, one moment`, () => {
    let worst = 0, late = 0;
    for (let seed = 1; seed < (n > 20 ? 3 : 9); seed++) {
        const r = room(n, { loss, lag, seed: seed * 101 }); for (let i = 0; i < n; i++) { r.sit(i); r.run(90); }
        for (let k = 0; k < 100 && !r.all.some(h => h.line()); k++) r.run(100); r.run(1500); const got = places(r, r.all.map((_, i) => i)); assert.ok(got.every(Boolean), "everybody knows their place a second and a half after the first");
        assert.equal(new Set(got.map(g => g!.place)).size, n, "each a place of their own"); assert.equal(new Set(got.map(g => g!.at)).size, 1);
        r.run(QUICK); assert.equal(r.went.filter(x => x !== undefined).length, n); worst = Math.max(worst, spread(r.went)); late = Math.max(late, spread(r.noticed));
    }
    console.log(`${n} riders: GO within ${worst.toFixed(0)} ms of each other by the pages' clocks; a tick alone would have been ${late.toFixed(0)} ms`); assert.ok(worst <= 50, `${worst} ms`);
});
test("the one who keeps the countdown leaves or vanishes during the glide: same line, same moment", () => {
    for (const how of ["leaves", "vanishes"]) {
        const r = room(5, { loss: .1 }); for (let i = 0; i < 5; i++) r.sit(i); r.run(3000); const before = places(r, [1, 2, 3, 4]); assert.ok(before.every(Boolean));
        if (how === "leaves") r.all[0].leave(); else r.here[0] = false; r.run(1500); assert.deepEqual(places(r, [1, 2, 3, 4]), before, "nobody's place moves"); r.run(5000);
        assert.equal(r.went.slice(1).filter(x => x !== undefined).length, 4); assert.ok(spread(r.went.slice(1)) <= 50, `${how}: ${spread(r.went.slice(1))}`);
    }
});
test("somebody has to get on once more during the glide: all wait on the line, and start together", () => {
    const r = room(4); for (let i = 0; i < 4; i++) r.sit(i); r.run(3000); const before = places(r, [0, 1, 3]).map(p => p!.place); r.all[2].unseated(); r.run(9000); assert.equal(r.went.filter(x => x !== undefined).length, 0);
    r.sit(2); r.run(1500); assert.deepEqual(places(r, [0, 1, 3]).map(p => p!.place), before); r.run(8000); assert.equal(r.went.filter(x => x !== undefined).length, 4); assert.ok(spread(r.went) <= 50);
});
test("one page without the room's clock still starts, as well as messages allow", () => {
    for (const who of [0, 2]) { const r = room(4, { clock: i => i !== who }); for (let i = 0; i < 4; i++) r.sit(i); r.run(3000); assert.ok(places(r, [0, 1, 2, 3]).every(Boolean)); r.run(8000); assert.equal(r.went.filter(x => x !== undefined).length, 4); console.log(`no clock at ${who}: ${spread(r.went)} ms`); assert.ok(spread(r.went) < 500); }
});
test("nonsense on the line is thrown away", () => {
    const b = { id: "x", mode: 0, phase: "gather" }; assert.equal(readBeacon({ ...b, at: CYCLE + 1 })!.at, undefined); assert.equal(readBeacon({ ...b, line: [1, 2] })!.line, undefined); assert.equal(readBeacon({ ...b, line: Array(99).fill("a") })!.line, undefined); assert.deepEqual(readBeacon({ ...b, spot: ["a", 5] })!.spot, [0, 5]); assert.equal(between(1, 1), 0);
});
