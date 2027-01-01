import assert from "node:assert/strict";
import { test } from "node:test";
import { BOARDING, BOARDING_MOST, GATHER, GROUP, LOADING, LONGEST, makeHeats, QUICK, readBeacon, ROLL, type Beacon, type Heats, type News } from "../src/heat.ts";

// a room of players with delay and loss, on clocks that disagree
function room(n: number, { lag = 80, loss = 0, seed = 7 } = {}) {
    let t = 0, r = seed; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
    const post: { at: number; to: number; from: number; b: Beacon }[] = [], news: News[][] = Array.from({ length: n }, () => []), goes: number[] = [], left: number[] = [], here = Array(n).fill(true);
    const all: Heats[] = Array.from({ length: n }, (_, i) => makeHeats({ me: () => `u${String(i).padStart(2, "0")}`, now: () => t + i * 54321, stamp: () => `${i}s`, say: b => { if (!here[i]) return; for (let to = 0; to < n; to++) if (to !== i && rnd() >= loss) post.push({ at: t + lag * (.5 + rnd()), to, from: i, b: readBeacon(JSON.parse(JSON.stringify(b)))! }); } }));
    const run = (ms: number, each?: (i: number, t: number) => void) => { for (const end = t + ms; t < end;) { t += 50; for (let k = post.length - 1; k >= 0; k--) if (post[k].at <= t) { const [m] = post.splice(k, 1); if (here[m.to]) all[m.to].hear(`u${String(m.from).padStart(2, "0")}`, `P${m.from}`, m.b); } if (t % 100 === 0) all.forEach((h, i) => { if (!here[i]) return; for (const e of h.tick()) { news[i].push(e); if (e.kind === "go") goes[i] = t; if (e.kind === "depart") left[i] = t; } each?.(i, t); }); } };
    return { all, news, goes, left, run, here, now: () => t };
}
const spread = (g: number[]) => Math.max(...g) - Math.min(...g);

test("alone in the room nobody waits", () => {
    const r = room(1); r.all[0].enter(0, 0); r.run(500); r.all[0].seated(); const t = r.now(); r.run(ROLL + 1000);
    assert.ok(r.goes[0] - t <= ROLL + 200);
});
for (const loss of [0, .25]) test(`fifty riders who come one after the other start together (${loss * 100} % of messages lost)`, () => {
    const r = room(GROUP, { loss });
    for (const h of r.all) { h.enter(0, 5); r.run(150); h.seated(); r.run(50); } // all within the time a group gathers
    r.run(GATHER + 8000);
    assert.equal(r.goes.filter(Boolean).length, GROUP); assert.ok(spread(r.goes) < 700, `${spread(r.goes)} ms apart`);
    for (const h of r.all) assert.equal(h.group().length, GROUP);
});
test("fifty riders through the gate in the same moment become one group", () => {
    const r = room(GROUP); r.all.forEach(h => h.enter(0, 5)); r.run(1200); r.all.forEach(h => h.seated()); r.run(GATHER + 6000);
    assert.equal(r.goes.filter(Boolean).length, GROUP); assert.ok(spread(r.goes) < 500); for (const h of r.all) assert.equal(h.group().length, GROUP);
});
test("when all are ready the wait is over", () => {
    const r = room(3); r.all.forEach(h => h.enter(0, 2)); r.run(1500); r.all.forEach(h => h.seated()); r.run(1000); r.all.forEach(h => h.ready()); const t = r.now(); r.run(QUICK + 1500);
    assert.equal(r.goes.filter(Boolean).length, 3); assert.ok(Math.max(...r.goes) - t < QUICK + 900);
});
test("a friend whose slope is still loading is waited for, but not for ever", () => {
    const r = room(2); r.all.forEach(h => h.enter(0, 1)); r.run(500); r.all[0].seated(); r.run(25000); assert.ok(!r.goes[0]);
    r.all[1].seated(); r.run(QUICK + 2000); assert.ok(r.goes[0] && r.goes[1] && spread(r.goes) < 300);
    const q = room(2); q.all.forEach(h => h.enter(0, 1)); q.run(500); q.all[0].seated(); q.run(LONGEST - 10_000); assert.ok(!q.goes[0], "a slow line is no reason to go without them"); q.run(30_000); assert.ok(q.goes[0]);
    const s = room(2); s.all.forEach(h => h.enter(0, 1)); s.run(500); s.all[0].seated(); s.here[1] = false; s.run(LOADING - 5000); assert.ok(!s.goes[0], "an app that unpacks says nothing for a while"); s.run(20_000); assert.ok(s.goes[0], "but one that is gone is not waited for");
});
test("the one who keeps the countdown leaves, or simply vanishes: the others still start together", () => {
    for (const quietly of [false, true]) {
        const r = room(4); r.all.forEach(h => h.enter(0, 3)); r.run(1500); r.all.forEach(h => h.seated()); r.run(4000);
        if (quietly) r.here[0] = false; else r.all[0].leave();
        r.run(GATHER + 6000); const g = r.goes.slice(1); assert.equal(g.filter(Boolean).length, 3); assert.ok(spread(g) < 500);
        assert.equal(r.all[1].group().length, 3);
    }
});
test("fourteen riders make one group: there is no limit", () => {
    const r = room(14); r.all.forEach(h => h.enter(0, 7)); r.run(2500); r.all.forEach(h => h.seated()); r.run(GATHER * 3);
    assert.equal(r.goes.filter(Boolean).length, 14); assert.deepEqual(r.all.map(h => h.group().length), Array(14).fill(14)); assert.ok(spread(r.goes) < 700);
});
test("race and tricks do not mix", () => {
    const r = room(2); r.all[0].enter(0, 1); r.all[1].enter(1, 1); r.run(1000); assert.equal(r.all[0].group().length, 1); assert.deepEqual(r.all[0].calling().map(c => c.mode), [1]);
});
test("six race: places while riding, overtakings, the same final order for all, and the winner keeps a crown", () => {
    const r = room(6, { loss: .1 }); r.all.forEach(h => h.enter(0, 5)); r.run(1200); r.all.forEach(h => { h.seated(); }); r.run(GATHER + 5000);
    const speed = [20, 21, 22, 23, 24, 25], start = r.now(), done = Array(6).fill(false);
    r.run(140000, (i, t) => { const s = (t - start) / 1000, z = s < 20 ? s * (45 - speed[i]) : 20 * (45 - speed[i]) + (s - 20) * speed[i] * 1.6; if (done[i]) return; if (z >= 2400) { done[i] = true; r.all[i].finish(s, 100 * i); } else r.all[i].moved(z, 100 * i); });
    const orders = r.all.map(h => h.group().map(p => (p.uid)).join()); assert.equal(new Set(orders).size, 1, orders.join("\n")); assert.equal(orders[0].split(",")[0], "u05");
    r.news.forEach((n, i) => { const f = n.filter(e => e.kind === "final"); assert.equal(f.length, 1, `rider ${i}`); assert.deepEqual(f[0].kind === "final" && [f[0].place, f[0].of], [6 - i, 6]); });
    assert.ok(r.news[5].some(e => e.kind === "ahead") && r.news[0].some(e => e.kind === "behind")); assert.deepEqual(r.all.map(h => h.wins()), [0, 0, 0, 0, 0, 1]);
    r.all.forEach(h => h.enter(0, 5)); r.run(1500); r.all.forEach(h => h.seated()); r.run(1000); assert.equal(r.all[0].group().length, 6); assert.equal(r.all[0].group().find(p => p.uid === "u05")!.wins, 1);
});
test("the winner may go straight into the next race and still gets the crown", () => {
    const r = room(3); r.all.forEach(h => h.enter(0, 2)); r.run(1200); r.all.forEach(h => h.seated()); r.run(GATHER + 5000);
    r.all[0].finish(100, 0); r.run(1500); r.all[0].enter(0, 2); r.run(4000); r.all[1].finish(120, 0); r.all[2].finish(130, 0); r.run(2000);
    assert.equal(r.all[0].wins(), 1); assert.ok(r.news[0].some(e => e.kind === "final" && e.place === 1 && e.of === 3));
});
test("a rider who gives up does not hold the others' result back", () => {
    const r = room(3); r.all.forEach(h => h.enter(1, 2)); r.run(1200); r.all.forEach(h => h.seated()); r.run(GATHER + 5000);
    r.all[0].finish(100, 500); r.all[1].finish(120, 900); r.run(1000); r.all[2].leave(); r.run(1000);
    assert.deepEqual(r.news[1].filter(e => e.kind === "final"), [{ kind: "final", place: 1, of: 2, winner: "You", mode: 1 }]);
});
test("nonsense from the console is not a beacon", () => { for (const m of [{}, { id: "x" }, { id: "x", mode: 3, phase: "ride" }, { id: 4, mode: 0, phase: "ride" }, { id: "x".repeat(99), mode: 0, phase: "ride" }]) assert.equal(readBeacon(m as never), null); assert.equal(readBeacon({ id: "x", mode: 0, phase: "ride", z: "NaN", time: Infinity })!.z, 0); });
test("two riders side by side are news once, not every second", () => {
    const r = room(2); r.all.forEach(h => h.enter(0, 1)); r.run(1200); r.all.forEach(h => h.seated()); r.run(GATHER + 5000); const start = r.now();
    r.run(30000, (i, t) => { const s = (t - start) / 1000; r.all[i].moved(20 * s + (i ? 12 * Math.sin(s * 2) : 0), 0); });
    const n = r.news[0].filter(e => e.kind === "ahead" || e.kind === "behind").length; assert.ok(n >= 1 && n <= 4, `${n} times`);
});
test("a rider whose connection comes and goes is said to be out once", () => {
    const r = room(3); r.all.forEach(h => h.enter(0, 1)); r.run(1200); r.all.forEach(h => h.seated()); r.run(GATHER + 5000);
    for (let k = 0; k < 3; k++) { r.here[2] = false; r.run(25000); r.here[2] = true; r.run(4000); }
    assert.equal(r.news[0].filter(e => e.kind === "gone").length, 1);
});

// --- the gondola ---
for (const loss of [0, .25]) test(`the gondola waits five seconds more for each one who boards, and all leave together (${loss * 100} % of messages lost)`, () => {
    const r = room(3, { loss }); r.all[0].dock(0, 2); r.run(4000); r.all[1].dock(1, 5); r.run(4000); r.all[2].dock(0, 0); const t = r.now(); r.run(3000); assert.equal(r.left.filter(Boolean).length, 0);
    for (const h of r.all) assert.deepEqual([h.docked()!.riders, h.docked()!.mode, h.docked()!.course], [3, 0, 2], "the first one said where it goes"); r.run(5000);
    assert.equal(r.left.filter(Boolean).length, 3); assert.ok(spread(r.left) < 900, `${spread(r.left)} ms apart`); assert.ok(Math.min(...r.left) - t >= BOARDING - 900);
    r.all.forEach(h => h.seated()); r.run(QUICK + 1500); assert.equal(r.goes.filter(Boolean).length, 3); assert.ok(spread(r.goes) < 900);
});
test("it never waits longer than three quarters of a minute, and with fifty in it it leaves at once", () => {
    const r = room(12); const t = r.now(); for (const h of r.all.slice(0, 11)) { h.dock(0); r.run(4300); } r.run(1500); assert.ok(r.left[0] - t <= BOARDING_MOST + 300, `${r.left[0] - t}`);
    const q = room(GROUP); q.all.forEach(h => { h.dock(0); q.run(300); }); const s = q.now(); q.run(2000); assert.equal(q.left.filter(Boolean).length, GROUP); assert.ok(Math.max(...q.left) - s < 1800);
});
test("one press sends it off, whoever presses", () => { const r = room(3); r.all.forEach(h => { h.dock(0); r.run(400); }); r.all[2].push(); r.run(800); assert.equal(r.left.filter(Boolean).length, 3); });
test("fifty-two at the gondola: fifty ride, two take the next one", () => {
    const r = room(GROUP + 2); r.all.forEach(h => { h.dock(0); r.run(60); }); r.run(1500); const full = r.all.map((_, i) => i).filter(i => !r.left[i] && !r.all[i].aboard()); full.forEach(i => r.all[i].dock(0)); r.run(9000);
    assert.equal(r.left.filter(Boolean).length, GROUP + 2); assert.deepEqual(r.all.map(h => h.group().length).sort((a, b) => a - b), [2, 2, ...Array(GROUP).fill(GROUP)]);
});
test("two who board in the same moment sit in one gondola; whoever steps out again is not taken along", () => {
    const r = room(3); r.all[0].dock(0, 1); r.all[1].dock(1, 3); r.run(700); assert.equal(r.all[0].group().length, 2); assert.deepEqual(r.all[0].trip(), r.all[1].trip());
    r.all[1].leave(); r.run(6000); assert.ok(r.left[0]); assert.ok(!r.left[1]); assert.ok(r.news[1].some(e => e.kind === "away") && r.news[2].some(e => e.kind === "away"), "the others see it go"); assert.equal(r.all[2].docked(), null);
});
test("the doors stay shut until the last one has loaded, and open for all in the same moment", () => {
    const r = room(4); r.all.forEach(h => { h.dock(0); r.run(200); }); r.run(6000); for (const i of [0, 1, 2]) r.all[i].loading(100); r.all[3].loading(40); r.run(20_000);
    for (const i of [0, 1, 2]) assert.deepEqual(r.all[i].missing().map(q => [q.uid, q.load]), [["u03", 40]]); assert.equal(r.all[3].missing().length, 0, "they wait for their own download only");
    r.all[3].loading(98); r.run(1000); assert.equal(r.all[0].missing().length, 1, "still unpacking"); r.all[3].loading(100); r.run(900); for (const h of r.all) assert.equal(h.missing().length, 0);
    const q = room(3); q.all.forEach(h => { h.dock(0); q.run(200); }); q.run(6000); q.all[0].loading(100); q.all[1].loading(100); q.run(1000); assert.equal(q.all[0].missing().length, 1); q.all[2].leave(); q.run(400); assert.equal(q.all[0].missing().length, 0, "who gives up is not waited for");
    const s = room(2); s.all.forEach(h => { h.dock(0); s.run(200); }); s.run(6000); s.all[0].loading(100); s.run(LONGEST + 1000); assert.equal(s.all[0].missing().length, 0, "not for ever");
});
test("the one who keeps the countdown arrives last and is silent for long: nobody starts without them", () => {
    const r = room(4); r.all.forEach(h => { h.dock(0); r.run(200); }); r.run(6000); r.here[0] = false; r.run(3000); for (const i of [1, 2, 3]) r.all[i].seated(); r.run(25_000); assert.equal(r.goes.filter(Boolean).length, 0); r.all[1].loading(10);
    r.here[0] = true; r.all[0].loading(80); r.run(1000); assert.equal(r.all[1].group().find(q => q.uid === "u00")!.load, 80); r.all[0].seated(); r.run(8000); assert.equal(r.goes.filter(Boolean).length, 4); assert.ok(spread(r.goes) < 500);
});
test("at the top a slow loader is waited for, also when all who are there are ready", () => {
    const r = room(3); r.all.forEach(h => { h.dock(0); r.run(200); }); r.run(6000); r.all[0].seated(); r.all[1].seated(); r.run(15_000); assert.equal(r.goes.filter(Boolean).length, 0);
    r.all[0].ready(); r.all[1].ready(); r.run(5000); assert.equal(r.goes.filter(Boolean).length, 0); r.all[2].seated(); r.run(QUICK + 2000); assert.equal(r.goes.filter(Boolean).length, 3); assert.ok(spread(r.goes) < 500);
});
test("who gives up while the others wait for them says so more than once: one lost message holds nobody in the gondola", () => {
    const r = room(2); r.all.forEach(h => { h.dock(0); r.run(200); }); r.run(6000); r.all[0].loading(100); r.run(1000); assert.equal(r.all[0].missing().length, 1); r.here[1] = false; r.all[1].leave(); r.run(100); r.here[1] = true; r.run(3000); assert.equal(r.all[0].missing().length, 0);
    const q = room(2); q.all.forEach(h => { h.dock(0); q.run(200); }); q.all[1].leave(); q.run(200); q.all[1].dock(0); q.run(4000); assert.equal(q.all[0].docked()?.riders, 2, "out and in again at once: still in it");
});
test("out of one group and straight into the next gondola: the repeated goodbye to the old one does not take them out of the new one", () => {
    const r = room(3); r.all.forEach(h => { h.dock(0); r.run(100); }); r.run(6000); r.all.forEach(h => h.seated()); r.run(1500); r.all[0].leave(); r.all[0].dock(1, 3); const seen: number[] = [];
    r.run(4000, i => { if (i === 1) seen.push(r.all[1].docked() ? r.all[1].group().length : 0); }); assert.equal(r.all[1].group().length, 2); r.all[1].leave(); r.all[1].dock(1, 3); r.run(600); assert.equal(r.all[0].group().length, 2); assert.equal(r.all[1].group().length, 2);
    let gaps = 0; r.run(2500, i => { if (i < 2 && r.all[i].aboard() && r.all[i].group().length < 2) gaps++; }); assert.equal(gaps, 0, `${gaps} looks at which one of them was missing`); assert.ok(!r.news[0].some(e => e.kind === "gone" && r.all[0].group().some(q => q.name === e.name)));
});
