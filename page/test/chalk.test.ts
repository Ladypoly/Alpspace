import assert from "node:assert/strict";
import test from "node:test";
import plan from "../../Assets/Alpspace/HutPlay/chalk.json" with { type: "json" };
import * as K from "../src/chalk.ts";

let clock = 0;
function page(me: string, host: boolean, wire: (m: Record<string, unknown>, from: string) => void) {
    const log = { painted: 0, redrawn: 0, open: [false, false], let: 0, sound: [0, 0], sent: 0 };
    const chalk = K.wireChalk({
        boards: plan.boards, me, isHost: () => host, shout: m => { const text = JSON.stringify(m); assert.ok(text.length < 4000, `${text.length} letters don't fit into a message`); log.sent++; wire(JSON.parse(text), me); },
        tell: (m, v) => { if (m === "Chalk:drop") log.let++; if (m.startsWith("Chalk:draw")) log.sound[Number(m.slice(-1))] = v; },
        paint: (s, from) => { log.painted += s.pts.length / 2 - from; }, redraw: () => { log.redrawn++; }, cursor: () => {}, open: (b, on) => { log.open[b] = on; }, hint: () => {}, now: () => clock,
    });
    return { chalk, log, run(ms: number) { for (let t = 0; t < ms; t += K.SEND_EVERY) { clock += K.SEND_EVERY; chalk.tick(); } } };
}
function room() { const all: ReturnType<typeof page>[] = []; const join = (me: string, host = false) => { const p = page(me, host, (m, from) => { for (const q of all) if (q !== p) q.chalk.hear(m, from); }); all.push(p); return p; }; return { join, all }; }
const at = (b: number, x: number, y: number) => { const s = plan.boards[b]; return { x: s.x + s.width / 2 - x, y: s.y + s.height / 2 - y }; }; // metres from the upper left corner
function draw(p: ReturnType<typeof page>, b: number, y: number, n = 60) { p.chalk.aim(b, at(b, .1, y), 1); p.chalk.press(1, true); for (let i = 1; i < n; i++) { clock += 14; p.chalk.aim(b, at(b, .1 + i * .02, y), 1); if (i % 7 === 0) p.chalk.tick(); } p.chalk.press(1, false); }
const ends = (p: ReturnType<typeof page>, b: number) => p.chalk.strokes(b).map(s => `${s.id}:${s.pen}:${s.pts.join()}`).sort();

test("chalk: points survive the way through a message, nonsense doesn't get in", () => {
    const pts = [0, 0, 2800, 1500, 63, 64, 4095, 1]; assert.deepEqual(K.readPoints(K.packPoints(pts)), pts);
    for (const bad of ["", "abc", "ab<d", 7, null, "a".repeat(9999)]) assert.equal(K.readPoints(bad), null);
    assert.ok(K.readBit(["a-1", 1, 4, 0, "0000"], 2)); for (const bad of [["a b", 0, 0, 0, ""], ["a", 2, 0, 0, ""], ["a", 0, 5, 0, ""], ["a", 0, 0, -1, ""], ["a", 0, 0, 0], "x"]) assert.equal(K.readBit(bad, 2), null);
});
test("chalk: the sheet holds both boards side by side, none over the other, a millimetre as long across as down", () => {
    const [a, b] = plan.boards.map(q => q.rect); assert.ok(a.x + a.width < b.x && b.x + b.width <= plan.sheet.width);
    for (const q of plan.boards) { assert.ok(q.rect.y + q.rect.height <= plan.sheet.height); assert.ok(Math.abs(q.rect.width / q.width - q.rect.height / q.height) < 2); assert.equal(q.pieces.length, K.PENS); assert.ok(q.width * 1000 < 4096); }
});
test("chalk: left on the board is left for who looks at it", () => {
    const s = plan.boards[0]; assert.deepEqual(K.onSlate(s, { x: s.x + s.width / 2, y: s.y + s.height / 2 }), { x: 0, y: 0 }); assert.equal(K.onSlate(s, { x: s.x + s.width, y: s.y }), null);
});
test("chalk: what one draws, all have; the words fade while there is a drawing", () => {
    const r = room(), a = r.join("ann", true), b = r.join("bob"); a.chalk.take(0, 1, 1); assert.equal(a.chalk.pen()?.kind, 1); assert.equal(a.log.open[0], true); assert.equal(b.log.open[0], false);
    draw(a, 0, .4); assert.equal(b.log.sound[0], .7); b.run(500); assert.equal(b.log.sound[0], 0); assert.equal(a.chalk.strokes(0).length, 1); assert.ok(a.chalk.strokes(0)[0].pts.length > 60); assert.deepEqual(ends(a, 0), ends(b, 0)); assert.equal(b.log.open[0], true); assert.equal(b.chalk.strokes(0)[0].pen, 1);
});
test("chalk: nothing is drawn without a stick, and none without holding the button", () => {
    const a = room().join("ann", true); draw(a, 0, .4); assert.equal(a.chalk.strokes(0).length, 0); a.chalk.take(0, 0, 1); for (let i = 0; i < 9; i++) a.chalk.aim(0, at(0, .2 + i * .1, .3), 1); assert.equal(a.chalk.strokes(0).length, 0);
});
test("chalk: who comes late gets the whole drawing, however much it is", () => {
    const r = room(), a = r.join("ann", true); a.chalk.take(1, 0, 1); for (let i = 0; i < 40; i++) draw(a, 1, .1 + i * .03, 110); const late = r.join("zoe"); late.run(200); for (let i = 0; i < 60; i++) a.run(100); assert.equal(late.chalk.strokes(1).length, 40); assert.deepEqual(ends(late, 1), ends(a, 1));
    const sent = late.log.sent; late.run(30_000); assert.equal(late.log.sent, sent, "it stops asking");
});
test("chalk: the eraser taken twice wipes the board for all, and the words come back", () => {
    const r = room(), a = r.join("ann", true), b = r.join("bob"); a.chalk.take(0, 0, 1); draw(a, 0, .4); a.run(200); b.chalk.take(0, K.ERASER, 1); draw(b, 0, .4, 20); b.run(200); assert.equal(a.chalk.strokes(0).length, 2);
    b.chalk.take(0, K.ERASER, 1); assert.equal(a.chalk.strokes(0).length + b.chalk.strokes(0).length, 0); a.chalk.drop(); b.chalk.drop(); assert.deepEqual([...a.log.open, ...b.log.open], [false, false, false, false]);
});
test("chalk: a tap leaves a dot where a device tells nothing about holding", () => { const a = room().join("ann", true); clock += 5000; a.chalk.click(0, at(0, .5, .5)); assert.equal(a.chalk.pen()?.kind, 0); a.chalk.click(0, at(0, .5, .5)); assert.equal(a.chalk.strokes(0).length, 1); });
const say = (p: ReturnType<typeof page>, b: number, x: number, kind: number, side: number) => { const q = at(b, x, .5); p.chalk.said(`touch:${b}:${Math.round(q.x * 1000)}:${Math.round(q.y * 1000)}:${kind}:${side}`); };
test("chalk: a stick in the hand draws where it touches, and goes over to the other board", () => {
    const a = room().join("ann", true); a.chalk.said("took:0:2:0"); assert.deepEqual([a.chalk.pen()?.kind, a.chalk.pen()?.side], [2, 0]);
    for (let i = 0; i < 10; i++) say(a, 0, .2 + i * .02, 2, 0); a.chalk.said("lift:0"); say(a, 0, .9, 2, 0); a.chalk.said("lift:0"); say(a, 1, .5, 2, 0); a.chalk.said("lift:0"); assert.deepEqual([a.chalk.strokes(0).length, a.chalk.strokes(1).length], [2, 1]);
    a.run(K.PUT_DOWN * 2); assert.equal(a.chalk.pen()?.kind, 2, "nobody takes it out of the hand"); a.chalk.said("gone:0:2:0"); assert.equal(a.chalk.pen(), null); assert.equal(a.log.let, 0); a.chalk.said("took:0:1:1"); a.chalk.drop(); assert.deepEqual([a.chalk.pen(), a.log.let], [null, 1]);
});
test("chalk: a stick in one hand, the sponge in the other: they take turns, and neither cuts the other's line", () => {
    const a = room().join("ann", true); a.chalk.said("took:0:1:1"); a.chalk.said("took:0:4:0"); for (let i = 0; i < 6; i++) { say(a, 0, .2 + i * .02, 1, 1); say(a, 0, .8 + i * .02, 4, 0); } a.chalk.said("lift:0"); assert.equal(a.chalk.strokes(0).length, 1); a.chalk.said("lift:1"); say(a, 0, .3, 4, 0); assert.deepEqual(a.chalk.strokes(0).map(s => s.pen), [1, 4]);
    a.chalk.said("gone:0:1:1"); assert.equal(a.chalk.pen()?.kind, 4); for (const bad of ["touch:0:x:1:1:1", "took:0:9:1", "took:5:1:1", "touch:0:1:1", "lift", ""]) a.chalk.said(bad); assert.equal(a.chalk.pen()?.kind, 4);
});
test("chalk: one press can grab the stick and hit the ledge too: it stays in the hand; with the sponge a later press there wipes the board", () => {
    const a = room().join("ann", true), x = plan.boards[0].pieces; a.chalk.take(0, 0, 1); draw(a, 0, .4); a.chalk.tray(0, x[K.ERASER].x); a.chalk.said("took:0:4:1"); a.chalk.tray(0, x[K.ERASER].x); assert.equal(a.chalk.pen()?.kind, 4); assert.equal(a.chalk.strokes(0).length, 1); clock += 2000; a.chalk.tray(0, x[0].x); assert.equal(a.chalk.pen()?.kind, 4); a.chalk.tray(0, x[K.ERASER].x); assert.equal(a.chalk.strokes(0).length, 0);
});
test("chalk: a full board drops its oldest lines, a forgotten one is wiped, a forgotten stick goes back", () => {
    const a = room().join("ann", true); a.chalk.take(0, 0, 1); for (let i = 0; i < 80; i++) draw(a, 0, .05 + (i % 40) * .03, 100); const n = a.chalk.strokes(0).reduce((s, q) => s + q.pts.length / 2, 0); assert.ok(n <= K.MOST_POINTS && n > K.MOST_POINTS * .9, String(n));
    a.run(K.PUT_DOWN + 500); assert.equal(a.chalk.pen(), null); assert.equal(a.log.open[0], true); a.run(K.FORGOTTEN); assert.equal(a.chalk.strokes(0).length, 0); assert.equal(a.log.open[0], false);
});
test("chalk: one page can't flood the others", () => { const b = room().join("bob"); for (let i = 0; i < 400; i++) b.chalk.hear({ s: [[`x${i}`, 0, 0, 0, K.packPoints(Array.from({ length: 800 }, (_, k) => (k * 7) % 1400))]], live: 1 }, "eve"); assert.ok(b.log.painted <= 24_400); });
