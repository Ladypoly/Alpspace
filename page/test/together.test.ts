import assert from "node:assert/strict";
import { test } from "node:test";
import { AGAIN, between, CYCLE, makeTogether, SOON, wrap } from "../src/together.ts";

// a page whose own clock starts anywhere, and a graph that answers after a while; way: ms there and back, now and then a slow frame
function page(own: number, error = 0, seed = 3, quick = 18) {
    let t = 0, r = seed; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, room = (at: number) => Math.round(wrap(at + CYCLE - 4000 + error)), post: { at: number; text?: string; n?: number }[] = [];
    const c = makeTogether({ now: () => t + own, ask: n => post.push({ at: t + quick / 2 * (1 + rnd() * 3), n }) }); let deaf = false;
    return { c, asks: () => post.length, deaf(on: boolean) { deaf = on; }, room: () => wrap(t + CYCLE - 4000 + error), get t() { return t; }, run(ms: number) { for (const end = t + ms; t < end;) { t += 1; for (let k = post.length - 1; k >= 0; k--) if (post[k].at <= t) { const [p] = post.splice(k, 1); if (p.n !== undefined) { if (!deaf) post.push({ at: t + quick / 2 * (1 + rnd() * 3), text: `"clock:${p.n}:${room(t)}"` }); } else c.hear(p.text!); } if (t % 50 === 0) c.tick(); } } };
}
test("pages with clocks of their own agree on the time to a few ms, also across the turn", () => {
    const all = [0, 1e6, 987654].map((own, i) => page(own, 0, 3 + i)); all.forEach(p => p.run(1500));
    for (const p of all) assert.ok(Math.abs(between(p.room(), p.c.now()!)) <= p.c.sure() + 1 && p.c.sure() < 25, `${between(p.room(), p.c.now()!)} of ${p.c.sure()}`);
    const at = all[0].c.at(7000)!; for (const p of all) { p.run(3000); assert.ok(Math.abs(p.c.until(at)! - 4000) < 20); }
});
test("no graph, no time: nothing breaks, and it is asked again", () => {
    const p = page(0); p.deaf(true); p.run(3000); assert.equal(p.c.now(), null); assert.equal(p.c.until(5), null); assert.equal(p.c.at(5), null); p.deaf(false); p.run(SOON + 500); assert.notEqual(p.c.now(), null);
});
test("an answer that took too long is not believed, nor one nobody asked for", () => {
    const p = page(0, 0, 3, 900); p.run(3000); assert.equal(p.c.now(), null); p.c.hear("clock:77:5"); assert.equal(p.c.now(), null); p.c.hear("nonsense"); assert.equal(p.c.now(), null);
});
test("the app sets its clock right after joining: the page follows at the next round, or at once when it is told to", () => {
    const p = page(0); p.run(1500); const before = p.c.now()!; p.run(AGAIN + 2000); assert.ok(Math.abs(between(before, p.c.now()!) - AGAIN - 2000) < 40); p.c.fresh(); p.run(700); assert.ok(p.c.sure() < 25);
});
test("the short way round", () => { assert.equal(between(CYCLE - 5, 5), 10); assert.equal(between(5, CYCLE - 5), -10); assert.equal(wrap(-1), CYCLE - 1); });
