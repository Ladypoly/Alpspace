import assert from "node:assert/strict";
import { test } from "node:test";
import { airName, airPoints, clock, FRESH, gearOpen, raceMedal, reachedGrab, readProgress, Scorer, SPECIALS, specialFor, trickMedal, WORD } from "../src/tricks.ts";
import { Run, type Course } from "../src/run.ts";
import course from "../../Assets/Alpspace/Village/course.json" with { type: "json" };

test("tricks are named by what was done", () => {
    assert.equal(airName(540, 0, []), "540");
    assert.equal(airName(-355, 8, ["Method"]), "360 + Method");
    assert.equal(airName(0, -720, []), "Double Backflip");
    assert.equal(airName(720, 360, ["Indy"]), "Front Cork 720 + Indy");
    assert.equal(airName(10, 20, []), "");
});
test("rolls have a name and pay, alone and with a flip", () => {
    assert.equal(airName(0, 0, [], undefined, 360), "Barrel Roll");
    assert.equal(airName(0, 360, ["Indy"], undefined, -720), "Frontflip + Double Barrel Roll + Indy");
    assert.ok(airPoints(0, 360, 2, 0, undefined, 360) > airPoints(0, 360, 2, 0));
});
test("boost comes in small helpings: one plain trick never fills more than a sixth of it, nothing more than a third or so", () => {
    const plain = new Scorer().air(360, 0, 1.5, 2, [], 0, 0), best = new Scorer().air(0, 1080, 4, 3, ["Indy"], 2, 0, SPECIALS[7]);
    assert.ok(plain && plain !== "crash" && plain.boost < .17); assert.ok(best && best !== "crash" && best.boost < .36);
});
test("more rotation, longer grabs and specials pay more", () => {
    assert.equal(airPoints(0, 0, .8, 0), 0);
    assert.ok(airPoints(360, 0, 1.5, 0) > airPoints(180, 0, 1.5, 0));
    assert.ok(airPoints(180, 0, 1.5, 1) > airPoints(180, 0, 1.5, 0));
    assert.ok(airPoints(0, 720, 3, 0, SPECIALS[0]) > airPoints(720, 720, 3, 0));
});
test("combos multiply and bank once, a crash keeps only the plain points, and the top combo banks at once", () => {
    const s = new Scorer();
    s.air(360, 0, 1.5, 2, [], 0, 0);
    s.air(0, 360, 1.5, 2, [], 0, 2);
    assert.equal(s.settle(3), 0);
    const pot = s.pot;
    assert.equal(s.settle(7), pot * 2);
    assert.equal(s.settle(8), 0);
    s.air(360, 0, 1.5, 2, [], 0, 10);
    const plain = s.pot;
    assert.equal(s.air(300, 0, 1.5, 0, [], 0, 11), "crash");
    assert.equal(s.kept, plain);
    assert.equal(s.settle(20), 0);
    assert.equal(s.score, pot * 2 + plain);
    for (let i = 0; i < 10; i++) { assert.equal(s.settle(30 + i), 0); s.air(360, 0, 1.5, 2, [], 0, 30 + i); }
    const full = s.pot;
    assert.equal(s.settle(39.1), full * 10);
});
test("the same trick again pays less", () => {
    const s = new Scorer();
    const a = s.air(360, 0, 1.5, 2, [], 0, 0), b = s.air(360, 0, 1.5, 2, [], 0, 1);
    assert.ok(a && b && a !== "crash" && b !== "crash" && b.points < a.points);
});
test("eight specials spell the word", () => {
    const s = new Scorer();
    let word = "";
    for (let i = 0; i < 8; i++) { const l = s.air(0, 720, 2, 2, [], 0, i, SPECIALS[i]); if (l && l !== "crash") { word += l.letter; assert.equal(Boolean(l.word), i === 7); } }
    assert.equal(word, WORD);
});
test("every special ends straight, and better ones replace the first", () => {
    for (const s of SPECIALS) { assert.ok(Math.abs(s.spin * s.seconds % 180) < .01 || Math.abs(Math.abs(s.spin * s.seconds % 180) - 180) < .01); assert.ok(Math.abs(Math.round(s.flip * s.seconds / 360) * 360 - s.flip * s.seconds) < .01); }
    assert.equal(specialFor(0, "left").name, "Yeti Roll");
    assert.equal(specialFor(120000, "left").name, "Cable Car");
    assert.equal(specialFor(2e6, "left").name, "Summit Storm");
});
test("medals and gear", () => {
    assert.deepEqual([raceMedal(110), raceMedal(120), raceMedal(140), raceMedal(200)], [3, 2, 1, 0]);
    assert.deepEqual([trickMedal(1), trickMedal(50000), trickMedal(1e6)], [0, 1, 3]);
    assert.ok(gearOpen(FRESH, 0) && gearOpen(FRESH, 4) && !gearOpen(FRESH, 1) && !gearOpen(FRESH, 3));
    assert.deepEqual(readProgress("junk"), FRESH);
    assert.equal(readProgress({ gear: 2 }).gear, 0);
    assert.equal(clock(61.5), "1:01.50");
});
test("a hand on the board names the grab", () => {
    assert.equal(reachedGrab("board", 0, .7), "Nose Grab");
    assert.equal(reachedGrab("board", -.2, 0), "Method");
});
const c = course as unknown as Course & { line: number[][] };
c.bells = (course as unknown as { bells: number[][] }).bells.map(([x, y, z]) => ({ x, y, z }));
c.gates = (course as any).gates.map((g: any) => ({ ...g, position: { x: g.position[0], y: g.position[1], z: g.position[2] } }));
c.checkpoints = (course as any).checkpoints.map((g: any) => ({ ...g, position: { x: g.position[0], y: g.position[1], z: g.position[2] } }));
test("ice is where the course says, and nowhere else", () => {
    const run = new Run(c); assert.ok(c.ice?.length);
    for (const patch of c.ice!) { const [z, x, half] = patch[1]; assert.ok(run.onIce({ x, y: 0, z: z + .1 })); assert.ok(!run.onIce({ x: x + half + 12, y: 0, z: z + .1 })); }
    assert.ok(!run.onIce({ x: 0, y: 0, z: 100 }));
});
test("riding the middle of the course passes every gate and finishes", () => {
    const run = new Run(c);
    const seen = c.line.flatMap(([x, y, z]) => run.move({ x, y, z }));
    assert.equal(seen.filter(p => p.kind === "gate" && p.hit).length, c.gates.length);
    assert.equal(seen.filter(p => p.kind === "finish").length, 1);
});
test("far off the line misses gates, being carried misses too, and rescue goes on downhill", () => {
    const run = new Run(c);
    c.line.slice(0, 200).forEach(([x, y, z]) => run.move({ x: x + 60, y, z }));
    assert.ok(run.missed > 0);
    assert.ok(run.rescue().position.z > run.last!.z);
    assert.ok(run.rescue(1).position.z > run.rescue().position.z + 25, "the second rescue in a row goes past the spot");
});
test("a rider who fell through the world is carried back, one in a big jump is not", () => {
    const point = ([x, y, z]: number[]) => ({ x, y, z });
    const run = new Run({ start: course.start, finish: course.finish, gates: [], bells: [], line: course.line, checkpoints: course.checkpoints.map(c => ({ ...c, position: point(Object.values(c.position)) })) });
    for (const [x, y, z] of course.line) { const at = { x, y, z }; run.move(at); assert.equal(run.lost(at), false, `on the line at z ${z}`); assert.equal(run.lost({ x, y: y + 30, z }), false); assert.equal(run.lost({ x, y: y - 260, z }), true); }
});
