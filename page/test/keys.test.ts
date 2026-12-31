import assert from "node:assert/strict";
import { test } from "node:test";
import { ALONE, BOUND, type KeyIntents, makeKeys, REST } from "../src/keys.ts";

const K = { W: 119, A: 97, S: 115, D: 100, SPACE: 32, SHIFT: 304, MOUSE: 323, Q: 113, E: 101, F: 102, BACK: 8, RIGHT: 275 };
function bench() {
    let t = 1000; const s = { riding: true, air: false, i: REST as KeyIntents, turns: [] as number[], grips: [] as boolean[], flips: [] as boolean[], used: 0 };
    const k = makeKeys({ now: () => t, riding: () => s.riding, air: () => s.air, push: i => { s.i = i; s.turns.push(i.turn); }, grip: d => void s.grips.push(d), flip: on => void s.flips.push(on), use: () => void s.used++ });
    return { ...k, s, run(ms: number) { for (let n = 0; n < ms; n += 50) { t += 50; k.tick(); } }, tap(key: number, ms = 50) { k.press(key); this.run(ms); k.release(key); } };
}
test("a tap steers a little, held down it winds up to a full turn, and lets go softly", () => {
    const b = bench(); b.press(K.D); assert.ok(b.s.i.turn > .2 && b.s.i.turn < .5, String(b.s.i.turn)); b.run(100); assert.ok(b.s.i.turn < 1); b.run(300); assert.equal(b.s.i.turn, 1); b.release(K.D); b.run(150); assert.equal(b.s.i, REST);
    b.press(K.A); b.run(400); b.press(K.D); b.run(150); assert.equal(Math.abs(b.s.i.turn) < .3, true, "both at once go straight on"); b.release(K.A); b.run(50); assert.ok(b.s.i.turn > 0);
});
test("Space, Shift, W and S do what they do everywhere; the arrows and F still work", () => {
    const b = bench(); b.press(K.SPACE); assert.ok(b.s.i.jump); b.release(K.SPACE); assert.ok(!b.s.i.jump); b.press(K.SHIFT); assert.ok(b.s.i.action); b.press(K.F); b.release(K.SHIFT); assert.ok(b.s.i.action); b.release(K.F); assert.ok(!b.s.i.action);
    b.press(K.W); assert.equal(b.s.i.moveY, 1); b.release(K.W); b.press(K.S); assert.equal(b.s.i.moveY, -1); b.release(K.S); b.press(K.RIGHT); assert.ok(b.s.i.turn > 0);
});
test("tucking with W over an edge is no flip; pressed in the air it is one, and only once", () => {
    const b = bench(); b.press(K.W); b.run(500); b.s.air = true; b.run(500); assert.deepEqual(b.s.flips, []); b.release(K.W); b.run(50); b.press(K.W); assert.deepEqual(b.s.flips, [true]); b.run(300); b.release(K.W); assert.deepEqual(b.s.flips, [true, false]);
    b.press(K.S); b.run(100); b.s.air = false; b.run(100); assert.deepEqual(b.s.flips, [true, false, true, false], "over on landing"); b.run(400); b.s.air = true; b.run(200); assert.equal(b.s.flips.length, 4, "still held at the next jump: braking, no flip");
});
test("a spin starts whole in the air, and the key that picked a board trick turns nobody over", () => {
    const b = bench(); b.s.air = true; b.run(50); b.press(K.D); assert.equal(b.s.i.turn, 1); b.press(K.W); assert.deepEqual(b.s.flips, [true]); b.spent(); b.run(300); assert.deepEqual(b.s.flips, [true, false]); assert.equal(b.s.i.moveY, 1);
});
test("mouse or Q hold the board, E uses what one carries and grabs nothing", () => {
    const b = bench(); b.press(K.MOUSE); b.press(K.Q); b.release(K.MOUSE); assert.deepEqual(b.s.grips, [true]); b.release(K.Q); assert.deepEqual(b.s.grips, [true, false]); assert.equal(b.ownGrab(), false); b.press(K.E); assert.equal(b.s.used, 1); assert.equal(b.ownGrab(), true); b.run(ALONE + 50); assert.equal(b.ownGrab(), false);
});
test("off the board the keys belong to the app, and nothing stays pressed", () => {
    const b = bench(); b.press(K.W); b.press(K.MOUSE); b.run(100); b.s.riding = false; b.run(50); assert.equal(b.s.i, REST); assert.deepEqual(b.s.grips, [true, false]); b.press(K.SPACE); b.press(K.E); b.run(100); assert.equal(b.s.i, REST); assert.equal(b.s.used, 0); b.s.riding = true; b.run(50); assert.equal(b.s.i, REST);
    assert.equal(new Set(Object.values(BOUND).flat()).size, Object.values(BOUND).flat().length, "no key twice");
});
