import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { ALL_SPECIALS, airName, airPoints, BELLS, clock, designOf, DESIGNS, FIRST_SHEETS, FRESH, freshTracks, earnedSet, gearAt, gearOpen, isGear, kindOf, SLED, type Progress, raceMedal, reachedGrab, readProgress, Scorer, SLED_SPECIALS, SPECIALS, specialFor, trickMedal, WORD } from "../src/tricks.ts";
import { GATE_BONUS, raced, Run, type Course } from "../src/run.ts";
import { readCourse } from "../src/slopes.ts";
import course from "../../Assets/Alpspace/Village/course.json" with { type: "json" };

test("tricks are named by what was done", () => {
    assert.equal(airName(540, 0, []), "Backside 540");
    assert.equal(airName(-355, 8, ["Method"]), "Frontside 360 + Method"); assert.equal(airName(360, 0, [], undefined, 0, true), "Right 360"); assert.equal(airName(180, -360, []), "Rodeo 180"); assert.equal(airName(-360, 360, []), "Misty 360");
    assert.equal(airName(0, -720, []), "Double Backflip");
    assert.equal(airName(720, 360, ["Indy"]), "Front Cork 720 + Indy");
    assert.equal(airName(10, 20, []), "");
});
test("rolls have a name and pay, alone and with a flip", () => {
    assert.equal(airName(0, 0, [], undefined, 360), "Barrel Roll");
    assert.equal(airName(0, 360, ["Indy"], undefined, -720), "Frontflip + Double Barrel Roll + Indy");
    assert.ok(airPoints(0, 360, 2, 0, undefined, 360) > airPoints(0, 360, 2, 0));
});
test("boost comes in helpings: one plain trick never fills more than a quarter of it, and nothing as much as half", () => {
    const plain = new Scorer().air(360, 0, 1.5, 2, [], 0, 0), best = new Scorer().air(0, 1080, 4, 3, ["Indy"], 2, 0, SPECIALS[7]);
    assert.ok(plain && plain !== "crash" && plain.boost > .1 && plain.boost < .25); assert.ok(best && best !== "crash" && best.boost > .4 && best.boost <= .45);
});
test("more rotation, longer grabs and specials pay more", () => {
    assert.equal(airPoints(0, 0, .8, 0), 0);
    assert.ok(airPoints(360, 0, 1.5, 0) > airPoints(180, 0, 1.5, 0));
    assert.ok(airPoints(180, 0, 1.5, 1) > airPoints(180, 0, 1.5, 0));
    assert.ok(airPoints(0, 720, 3, 0, SPECIALS[0]) > airPoints(720, 360, 3, 0));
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
    for (const s of ALL_SPECIALS) for (const turn of [s.spin, s.flip, s.roll]) { assert.equal(Math.abs(turn % 360), 0); assert.ok(Math.abs(turn) / s.seconds < 520, `${s.name}: no faster than a view can follow`); }
    assert.deepEqual(ALL_SPECIALS.map(s => s.id), ALL_SPECIALS.map((_, i) => i + 1));
    assert.equal(specialFor(0, "left").name, "Yeti Roll"); const used = new Map<string, number>(), got: string[] = []; for (let i = 0; i < 5; i++) { const s = specialFor(120000, "none", used); got.push(s.name); used.set(s.name, (used.get(s.name) ?? 0) + 1); }
    assert.deepEqual(got, ["Yeti Roll", "Cowbell Spin", "Fondue Flip", "Cable Car", "Yeti Roll"], "without a direction another one each time"); assert.deepEqual((["none", "left", "right", "up", "down"] as const).map(way => specialFor(2e6, way, used, true).name), ["Coffee Trip", "Coffee Trip", "Coffee Trip", "Family Flag", "Family Flag"]);
    assert.equal(specialFor(120000, "left").name, "Cable Car");
    assert.equal(specialFor(2e6, "left").name, "Summit Storm");
});
test("medals and gear", () => {
    assert.deepEqual([raceMedal(230), raceMedal(260), raceMedal(300), raceMedal(400)], [3, 2, 1, 0]);
    assert.deepEqual([trickMedal(1), trickMedal(50000), trickMedal(1e6)], [0, 1, 3]);
    assert.ok(gearOpen(FRESH, 0) && gearOpen(FRESH, 4) && !gearOpen(FRESH, 1) && !gearOpen(FRESH, 3));
    assert.deepEqual(readProgress("junk"), FRESH);
    assert.equal(readProgress({ gear: 2 }).gear, 0);
    assert.equal(clock(61.5), "1:01.50");
});
test("one plain skin to start with, every other one is earned, by a way of its own", () => {
    assert.deepEqual(DESIGNS.filter(d => d.open(FRESH)).map(d => d.name), ["Glacier"]); assert.equal(new Set(DESIGNS.map(d => d.need)).size, DESIGNS.length);
    const file = (n: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${n}/course.json`, import.meta.url), "utf8")).bells.length;
    assert.deepEqual(["Village", "Ember", "City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon"].map(file), [BELLS.village, BELLS.ember, BELLS.city, BELLS.rails, BELLS.wave, BELLS.abyss, BELLS.fair, BELLS.dragon, BELLS.moon]);
    const some = (n: number) => Array.from({ length: n }, (_, i) => i), have = (p: Partial<Progress>) => DESIGNS.filter(d => d.open({ ...FRESH, ...p })).map(d => d.name).slice(1), em = (b: Partial<Progress["ember"]>) => ({ ember: { ...FRESH.ember, ...b } });
    assert.deepEqual(have({ race: 330 }), ["Dragon"]); assert.deepEqual(have({ trick: 20000 }), ["Yeti"]); assert.deepEqual(have({ bells: some(BELLS.village - 1) }), []); assert.deepEqual(have({ bells: some(BELLS.village) }), ["Bella"]); assert.deepEqual(have(em({ bells: some(BELLS.ember) })), ["Bella"]);
    assert.deepEqual(have({ feats: ["word"] }), ["Star Whale"]); assert.deepEqual(have({ feats: ["win"] }), ["Moon Wolf"]); assert.deepEqual(have({ feats: ["down:village", "down:ember"] }), ["Marmot"]); assert.deepEqual(have({ feats: ["down:ember", "down:thaw"] }), ["Marmot"]); assert.deepEqual(have({ career: 5e5 }), ["Thunder Ibex"]);
    assert.deepEqual(have(em({ race: 84 })), ["Dragon", "Lava Koi"]); assert.deepEqual(have({ bells: some(BELLS.village), city: { race: 0, trick: 0, bells: some(BELLS.city) } }), ["Bella", "Frost Fox"]); assert.deepEqual(have({ city: { race: 90, trick: 0, bells: [] }, feats: ["down:thaw"] }), ["Dragon", "Marmot"]);
    assert.equal(have({ race: 100, trick: 3e5, bells: some(BELLS.village), career: 1e6, feats: ["word", "win"], ember: { race: 80, trick: 3e5, bells: some(BELLS.ember) } }).length, FIRST_SHEETS - 1, "all but the hidden ones: special.test.ts");
});
test("skin numbers: old saves keep their board, the rack shows each one once, an earned one stays", () => {
    assert.deepEqual([0, 3, 4, 7, 8, 15, 16, 23].map(g => [kindOf(g), designOf(g)]), [["board", 0], ["board", 3], ["skis", 0], ["skis", 3], ["board", 4], ["board", 11], ["skis", 4], ["skis", 11]]);
    const all = DESIGNS.flatMap((_, d) => [gearAt("board", d), gearAt("skis", d)]); assert.equal(new Set(all).size, DESIGNS.length * 2);
    assert.equal(SLED, 24, "saved and sent as this number"); for (let d = 0; d < 60; d++) for (const k of ["board", "skis"] as const) { const g = gearAt(k, d); assert.deepEqual([kindOf(g), designOf(g)], [k, d]); assert.ok(isGear(g, 60) && g !== SLED); } assert.deepEqual([24, 27, 31, 32, -1, 1.5, NaN].map(g => isGear(g, 12)), Array(7).fill(false)); assert.ok(isGear(33, 13) && !isGear(34, 13));
    for (const g of all) assert.equal(gearAt(kindOf(g), designOf(g)), g);
    const p = readProgress({ gear: 21, skins: [9, 99, "x"] }); assert.equal(p.gear, 21); assert.deepEqual(p.skins, [0, 9]); assert.equal(readProgress({ gear: 20 }).gear, 0); assert.equal(earnedSet(p), 1 + 2 ** 9); assert.equal(earnedSet(FRESH), 1);
});
test("a track with a new shape starts afresh, what was earned stays", () => {
    const bells = [0, 1, 2], old = readProgress({ race: 93, trick: 30000, bells, city: { race: 60, trick: 0, bells }, ember: { race: 80, trick: 0, bells: [] } }), had = [...old.skins];
    freshTracks(old, { village: 4800, city: 1750, ember: 4650 }); assert.equal(old.race, 0); assert.deepEqual(old.bells, []); assert.equal(old.trick, 30000); assert.deepEqual(old.past.village, { race: 93, bells }); assert.equal(old.city.race, 60); assert.deepEqual(old.city.bells, bells); assert.equal(old.ember.race, 0); assert.deepEqual(readProgress(JSON.parse(JSON.stringify(old))).skins, had); assert.ok(had.includes(8));
    const later = readProgress(JSON.parse(JSON.stringify(old))); later.race = 231; later.bells = [4]; freshTracks(later, { village: 4800, city: 5250, ember: 4650 }); assert.equal(later.race, 231); assert.deepEqual(later.bells, [4]); assert.equal(later.city.race, 0); assert.equal(later.past.city.race, 60);
    const today = readProgress({ race: 260 }); freshTracks(today, { village: 4800 }); assert.equal(today.race, 260); assert.deepEqual(readProgress({ ran: { village: "x", junk: 3 }, past: 7 }).ran, {});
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
test("far off the line misses gates, being carried misses too, and rescue never wins a metre", () => {
    const run = new Run(c);
    c.line.slice(0, 200).forEach(([x, y, z]) => run.move({ x: x + 60, y, z }));
    assert.ok(run.gate > 0 && run.hits < run.gate);
    const { z } = run.last!, at = [0, 1, 2, 3, 9].map(n => run.rescue(n).position.z); assert.ok(at.every(v => v <= z), "never further on, however often");
    assert.ok(at[0] > z - 25 && at[1] < at[0] && at[3] > z - 80 && at[4] === at[3], "beside where they were, with a longer run-up when it happens again");
});
test("a finished rider stands in the finish area, and one who slides on over the edge of the snow is put there", () => {
    const run = new Run(c), end = c.line.at(-1)!, home = run.home().position;
    assert.ok(home.z > c.finish && !run.over(home));
    assert.ok(!run.over({ x: home.x + 60, y: home.y + 30, z: c.finish + 40 }), "rolling out softly is left alone");
    assert.ok(run.over({ x: 80, y: end[1] + 30, z: end[2] - 5 }), "about to leave the snow");
    assert.ok(run.over({ x: home.x, y: home.y - 80, z: home.z }), "through the snow");
});
test("on First Thaw a rider may go anywhere: far to the side is still the mountain, and so is the lake", () => {
    const thaw = readCourse(JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Thaw/course.json", import.meta.url), "utf8"))), run = new Run(thaw);
    for (const [x, y, z] of thaw.line) for (const [dx, dy, gone] of [[0, 0, false], [650, 60, false], [-650, -25, false], [0, -200, true], [900, 0, true]] as const) assert.equal(run.lost({ x: x + dx, y: y + dy, z }), gone, `z ${z}, ${dx} to the side`);
    const [x, y, z] = thaw.line.at(-1)!; assert.equal(run.over({ x, y, z: z + 300 }), false); assert.equal(run.over({ x, y, z: z + 700 }), true); assert.equal(run.under({ x, y, z: z + 60 }), 2); assert.equal(run.under({ x: 0, y: 0, z: 100 }), 0);
});
test("a rider who fell through the world is carried back, one in a big jump is not", () => {
    const point = ([x, y, z]: number[]) => ({ x, y, z });
    const run = new Run({ start: course.start, finish: course.finish, gates: [], bells: [], line: course.line, checkpoints: course.checkpoints.map(c => ({ ...c, position: point(Object.values(c.position)) })) });
    for (const [x, y, z] of course.line) { const at = { x, y, z }; run.move(at); assert.equal(run.lost(at), false, `on the line at z ${z}`); assert.equal(run.lost({ x, y: y + 30, z }), false); assert.equal(run.lost({ x, y: y - 260, z }), true); }
});

test("the board's graph listens to every message the page sends it", () => {
    const at = (p: string) => readFileSync(new URL(`../${p}`, import.meta.url), "utf8");
    const sent = new Set([...at("src/game.ts").matchAll(/toRide\("([a-z]+)"/g)].map(m => m[1])), heard = at("../tools/RideGraph.cs").replace(/\/\/.*$/gm, ""); // what a comment swallowed is not heard
    assert.ok(sent.size > 15);
    for (const m of sent) assert.ok(heard.includes(`g.Hear(id + ":${m}"`), m);
});
test("every gate takes two seconds off, a missed one costs nothing on top, and the order of two runs stays what it was", () => {
    const all = new Run(c), few = new Run(c), n = c.gates.length;
    c.line.forEach(([x, y, z]) => all.move({ x, y, z })); c.line.forEach(([x, y, z], i) => few.move({ x: x + (i > 40 && i < 200 ? 60 : 0), y, z }));
    assert.equal(all.hits, n); assert.ok(few.hits < n);
    const saved = (seconds: number, hits: number) => seconds + GATE_BONUS * (n - hits), shown = (seconds: number, hits: number) => raced(saved(seconds, hits), n);
    assert.equal(shown(200, n), 200 - 2 * n); assert.equal(shown(200, 0), 200); assert.ok(saved(200, n) < saved(200, few.hits));
});
test("a special turns as far and takes as long in the ride's graph as it says here", () => {
    const code = readFileSync(new URL("../../tools/RideGraph.cs", import.meta.url), "utf8"), line = /Ubers = \{(.*?)\};/.exec(code)![1], rows = [...line.matchAll(/new\((-?\d+), (-?\d+), (-?\d+)\), ([\d.]+)f/g)].map(m => m.slice(1).map(Number));
    assert.equal(rows.length, SPECIALS.length + SLED_SPECIALS.length);
    SPECIALS.forEach((s, i) => { assert.equal(rows[i][3], s.seconds, s.name); assert.deepEqual(rows[i].slice(0, 3), [s.spin, s.flip, s.roll ?? 0], s.name); });
    SLED_SPECIALS.forEach((s, i) => { assert.equal(rows[8 + i][3], s.seconds, s.name); assert.deepEqual(rows[8 + i].slice(0, 3), [0, 0, 0]); });
});
