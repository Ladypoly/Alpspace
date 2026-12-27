import assert from "node:assert/strict";
import test from "node:test";
import { packPoints } from "../src/chalk.ts";
import * as P from "../src/window.ts";

let clock = 0;
type Message = { tag: string; c: number; s: string[] };
function page() {
    const log = { sent: [] as Message[], lines: "", on: [] as number[], held: [] as string[], buzzed: 0 };
    const panes = P.wirePanes({
        shout: m => { const text = JSON.stringify(m); assert.ok(text.length < 4000); log.sent.push(JSON.parse(text)); }, now: () => clock, buzz: () => { log.buzzed++; },
        tell: (m, v) => { if (m === "Pane:lines") log.lines += v; else if (m === "Pane:on") log.on.push(Number(v)); else log.held.push(`${m}=${v}`); },
    });
    return { panes, log };
}
const pieces = (s: string) => (s.match(/\d{18}/g) ?? []).map(q => [Number(q.slice(0, 5)), Number(q.slice(5, 9)), Number(q.slice(9, 14)), Number(q.slice(14))]);
const near = (a: number, b: number) => Math.abs(a - b) <= 2;

test("windows: a line drawn by one arrives whole at the friend in the same cabin", () => {
    clock = 0; const a = page(), b = page(); a.panes.tick(4); b.panes.tick(4);
    const path = Array.from({ length: 40 }, (_, i) => [5000 + i * 20, 400 + i * 5]);
    path.forEach(([u, v], i) => { a.panes.said(`p:1:${i ? 0 : 1}:${u}:${v}`); clock += 50; if (i % 5 === 4) a.panes.tick(4); }); a.panes.said("l:1"); a.panes.tick(4);
    assert.ok(a.log.sent.length <= 8); for (const m of a.log.sent) b.panes.hear(m, "a");
    const got = pieces(b.log.lines).filter(q => q[0] !== q[2] || q[1] !== q[3]); assert.equal(b.log.lines.length % 18, 0); assert.equal(got.length, 39);
    got.forEach((q, i) => { assert.ok(near(q[0], path[i][0]) && q[1] === path[i][1] && near(q[2], path[i + 1][0]) && q[3] === path[i + 1][1]); if (i) assert.deepEqual(q.slice(0, 2), got[i - 1].slice(2)); }); assert.ok(a.log.buzzed > 5);
});
test("windows: two hands don't get mixed up, a new line isn't tied to the old one, a tap is a dot", () => {
    clock = 0; const a = page(), b = page(); a.panes.tick(0); b.panes.tick(0);
    for (const s of ["p:0:1:1000:100", "p:1:1:9000:900", "p:0:0:1050:100", "p:1:0:9050:900", "l:0", "p:0:1:1200:300"]) a.panes.said(s); a.panes.tick(0);
    assert.equal(a.log.sent.length, 1); b.panes.hear(a.log.sent[0], "a"); const got = pieces(b.log.lines); assert.equal(got.length, 3);
    assert.deepEqual(got.map(q => q[1]), [100, 900, 300]); assert.deepEqual(got[2].slice(0, 2), got[2].slice(2));
});
test("windows: at most four messages a second, however much is drawn", () => {
    clock = 0; const a = page(); a.panes.tick(1);
    for (let t = 0; t < 10_000; t += 10) { clock += 10; a.panes.said(`p:${t / 10 % 2}:${t % 70 ? 0 : 1}:${t % 14000}:${t % 1200}`); if (t % P.SEND_EVERY === 0) a.panes.tick(1); }
    assert.ok(a.log.sent.length <= 41); assert.ok(a.log.sent.every(m => m.s.length <= P.LINES && m.s.every(q => q.length <= P.LONGEST * 4)));
});
test("windows: only the same cabin counts, and nothing outside of one", () => {
    clock = 0; const a = page(); const line = { tag: P.TAG, c: 3, s: [packPoints([10, 10, 20, 20])] };
    a.panes.hear(line, "x"); a.panes.said("p:0:1:5:5"); a.panes.tick(null); a.panes.tick(2); a.panes.hear(line, "x"); assert.equal(a.log.lines, ""); assert.equal(a.log.sent.length, 0);
    a.panes.tick(3); a.panes.hear(line, "x"); assert.equal(pieces(a.log.lines).length, 1); assert.deepEqual(a.log.on, [1, 0, 1]);
    a.panes.said("p:0:1:5:5"); a.panes.tick(null); a.panes.tick(null); assert.equal(a.log.sent.length, 0); assert.equal(a.log.on.at(-1), 0); // left: what was not sent yet is gone
    a.panes.press(1, true); assert.deepEqual(a.log.held, []); a.panes.press(1, false); assert.deepEqual(a.log.held, ["Pane:hold1=0"]);
});
test("windows: the graph hears once a second that somebody rides", () => { clock = 0; const a = page(); for (let i = 0; i < 12; i++) { a.panes.tick(1); clock += 250; } assert.deepEqual(a.log.on, [1, 1, 1]); });
test("windows: nonsense and floods from others stay out", () => {
    clock = 0; const a = page(); a.panes.tick(1); const hear = (s: unknown) => a.panes.hear({ tag: P.TAG, c: 1, s } as never, "x");
    for (const bad of [null, "0000", 7, [7], ["ab<d"], ["abc"], [packPoints([4090, 10])], [packPoints([10, 1281])], [packPoints(Array(60).fill(5))]]) hear(bad); assert.equal(a.log.lines, "");
    hear([packPoints([0, 0, 4000, 0])]); assert.equal(a.log.lines, ""); // no jump right across the car
    for (let i = 0; i < 400; i++) hear(Array(9).fill(packPoints(Array.from({ length: 40 }, (_, k) => 100 + k)))); assert.ok(pieces(a.log.lines).length <= 800); const was = a.log.lines.length;
    clock += 11_000; hear([packPoints([1, 1, 2, 2])]); assert.equal(a.log.lines.length, was + 18);
});
