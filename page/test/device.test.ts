import assert from "node:assert/strict";
import { test } from "node:test";
import { makeCoach } from "../src/coach.ts";
import { LATER, makeDevice, readVr, SOON, SURE } from "../src/device.ts";
import { lesson, steering } from "../src/lesson.ts";
import { footText, lessonsFor, steps } from "../src/practice.ts";
import { CONTROLLER, hints, KEYS, tips, type Words } from "../src/words.ts";

function make(answer: () => Promise<boolean | null>) {
    const p = { t: 0, asked: 0 }, said: boolean[] = [], d = makeDevice({ now: () => p.t, ask: () => { p.asked++; return answer(); }, changed: k => void said.push(k) });
    const run = async (ms: number) => { for (const end = p.t + ms; p.t < end;) { p.t += 100; d.tick(); await Promise.resolve(); await Promise.resolve(); await Promise.resolve(); } };
    return { d, p, said, run };
}
test("an answer that is none is no desktop and no headset", () => { assert.equal(readVr([]), null); assert.equal(readVr(undefined), null); assert.equal(readVr(["0", "1"]), null); assert.equal(readVr(["0", "1", "0", "0"]), false); assert.equal(readVr(["1", "0", "1"]), true); });
test("a desktop has keys, a headset controllers", async () => {
    const a = make(async () => false); await a.run(300); assert.equal(a.d.keys(), true); assert.deepEqual(a.said, [true]); const b = make(async () => true); await b.run(60_000); assert.equal(b.d.keys(), false); assert.deepEqual(b.said, []);
});
test("asked too early, failing or never answered: it is asked again until it is certain", async () => {
    let n = 0; const a = make(async () => { n++; if (n === 1) throw new Error("no"); return n === 2 ? null : false; }); await a.run(SOON * 2 - 200); assert.equal(a.d.known(), false); await a.run(SOON); assert.equal(a.d.keys(), true);
    let k = 0; const b = make(() => (++k < 3 ? new Promise<boolean>(() => {}) : Promise.resolve(false))); await b.run(SOON * 3); assert.equal(b.d.keys(), true);
    let vr = true; const c = make(async () => vr); await c.run(3000); vr = false; await c.run(SOON); assert.equal(c.d.keys(), true, "the app was still starting"); await c.run(SURE); const was = c.p.asked; await c.run(LATER * 3); assert.ok(c.p.asked - was <= 3); vr = true; await c.run(LATER); assert.equal(c.d.keys(), false, "the headset is on now");
});
test("what the player presses: a key turns the words at once, a stick back; one bumped key in a headset does not", async () => {
    const a = make(async () => null); await a.run(5000); a.d.key(); assert.equal(a.d.keys(), true); await a.run(5000); assert.equal(a.d.keys(), true);
    const b = make(async () => true); await b.run(3000); b.d.key(); assert.equal(b.d.keys(), false); await b.run(1000); b.d.key(); assert.equal(b.d.keys(), true, "a headset lies on the desk"); await b.run(60_000); assert.equal(b.d.keys(), true, "the same old answer changes nothing"); b.d.stick(); assert.equal(b.d.keys(), false); b.d.key(); await b.run(500); b.d.key(); assert.equal(b.d.keys(), false, "the stick was moved just now");
    const c = make(async () => false); await c.run(3000); c.d.stick(); assert.equal(c.d.keys(), false, "a gamepad"); c.d.key(); assert.equal(c.d.keys(), true);
});
test("whoever has keys never reads of a stick, a trigger, a grip or B, and whoever has controllers never of a key", () => {
    const learned = (w: Words) => { const c = makeCoach([{ x: 0, y: 0, z: 60 }], w, [], () => {}), out: string[] = []; for (let t = 0; t < 900; t += 1) { const m = c.tip({ t, grounded: true, at: { x: 0, y: 0, z: t % 2 ? 0 : 30 }, speed: 20, boost: 1, crouched: false }); if (m) out.push(m.line, m.sub); } assert.ok(out.length > 12); return out; };
    const all = (w: Words, bodies: (0 | 1 | 2)[]) => [...hints(w).flat(), ...tips(w), ...lesson(w), ...bodies.map(b => steering(w, b, w.keys)), ...learned(w), footText(w), ...bodies.flatMap(body => lessonsFor(w.keys).flatMap(l => steps(l, { w, body, gear: "board" })))].map(t => t.replace(/<[^>]*>/g, ""));
    for (const t of all(KEYS, [0])) assert.doesNotMatch(t, /\b([Ss]ticks?|[Tt]rigger|TRIGGER|[Gg]rip|GRIP|[Cc]ontrollers?|B)\b/, t);
    for (const t of all(CONTROLLER, [0, 1, 2])) assert.doesNotMatch(t, /WASD|\b(Space|SPACE|Backspace|Shift|SHIFT|[Mm]ouse|[Kk]eys?|W|S|D)\b/, t);
});
