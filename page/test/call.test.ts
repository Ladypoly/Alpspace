import assert from "node:assert/strict";
import { test } from "node:test";
import { HOLD, makeCalls, readCall, type Call, type Calls } from "../src/call.ts";
import { button } from "../src/start.ts";

function room(n: number, { lag = 80, loss = 0 } = {}) {
    let t = 0, r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, post: { at: number; to: number; from: number; c: Call }[] = [], heard: string[][] = Array.from({ length: n }, () => []);
    const gone = Array(n).fill(false), all: Calls[] = Array.from({ length: n }, (_, i) => makeCalls({ me: () => `u${i}`, now: () => t + i * 54321, say: c => { if (gone[i]) return; for (let to = 0; to < n; to++) if (to !== i && rnd() >= loss) post.push({ at: t + lag * (.5 + rnd()), to, from: i, c }); } }));
    const run = (ms: number, taken = false, here = true) => { for (const end = t + ms; t < end;) { t += 50; for (let k = post.length - 1; k >= 0; k--) if (post[k].at <= t) { const [m] = post.splice(k, 1); all[m.to].hear(`u${m.from}`, `P${m.from}`, m.c); } all.forEach((c, i) => { if (gone[i]) return; const is = c.tick(taken, here); if (is) heard[i].push(is); }); } };
    return { all, run, heard, gone };
}
const village = { mode: 0, course: 0 }, ember = { mode: 1, course: 1 };
test("two press in the same moment: one has it, the other stands in line and gets it afterwards", () => {
    for (const loss of [0, .3]) { const r = room(2, { loss }); r.all[0].press(village, null, true); r.all[1].press(ember, null, true); r.run(3000); assert.deepEqual(r.all.map(c => c.held()?.uid), ["u0", "u0"]); assert.equal(r.all[1].waiting(), true); r.run(HOLD - 1500); assert.deepEqual(r.heard, [["over"], ["yours"]]); assert.equal(r.all[0].held()?.uid, "u1"); }
});
test("the same trip pressed in the same moment is one trip", () => { const r = room(3); r.all.forEach(c => c.press(village, null, true)); r.run(1000); assert.deepEqual(r.all.map(c => [c.held()?.uid, c.waiting()]), [["u0", false], ["u0", false], ["u0", false]]); });
test("whoever leaves the world does not keep it", () => { const r = room(2); r.all[0].press(village, null, true); r.run(500); r.gone[0] = true; r.run(3500); assert.equal(r.all[1].held(), null); });
test("while the gondola is away one stands in line, and it is theirs when it comes", () => { const r = room(1); assert.equal(r.all[0].press(village, null, false), "line"); r.run(9000, false, false); assert.equal(r.all[0].held(), null); r.run(100); assert.deepEqual(r.heard[0], ["yours"]); });
test("the gondola stands for the one who called it, and no longer once they are in it", () => { const r = room(2); r.all[0].press(village, null, true); r.run(1000); assert.ok(r.all[1].hold(["u1"]) > 8500); assert.equal(r.all[1].hold(["u0", "u1"]), 0); assert.equal(r.all[0].press(village, null, true), "in"); assert.equal(r.all[1].press(village, null, true), "join"); });
test("nonsense from another page is not believed", () => { assert.equal(readCall({ id: "a", mode: 3, course: 0, left: 1 }), null); assert.equal(readCall({ id: "a", mode: 0, course: 0, left: 99_999 }), null); assert.equal(readCall({ id: "a", mode: 0, course: 0, left: NaN }), null); assert.ok(readCall({ id: "a", mode: 0, course: 0, left: 0 })); });
test("the line above the button is short enough for its plate, whatever the names", () => {
    const w = { dock: null, held: null, line: false, aboard: false, away: false, mine: village }, long = "Wolfeschlegelsteinhausen", held = { ...village, uid: "x", name: long, left: 9500, mine: false }, dock = { ...village, riders: 3, left: 4000, names: [long, "B", "C"] };
    for (const v of [w, { ...w, held }, { ...w, held: { ...held, mine: true } }, { ...w, held: { ...held, course: 3 } }, { ...w, dock }, { ...w, dock: { ...dock, course: 2 } }, { ...w, line: true }, { ...w, away: true }, { ...w, aboard: true }]) assert.ok(button(v).replace(/<[^>]*>/g, "").length <= 34, button(v));
});
