import assert from "node:assert/strict";
import { test } from "node:test";
import { joined } from "../src/account.ts";
import type { Place } from "../src/maps.ts";
import { FIND_REACH, HIDES, hiddenOn, isSpecial, makeSpecials, pageOf, PAGES, passed, PER_PAGE } from "../src/special.ts";
import { designOf, DESIGNS, earnedSet, FEATS, FRESH, gearAt, kindOf, type Progress, raceMedal, readProgress, secretOut, skinOpen, trickMedal } from "../src/tricks.ts";
import abyss from "../../Assets/Alpspace/Abyss/course.json" with { type: "json" };
import city from "../../Assets/Alpspace/City/course.json" with { type: "json" };
import village from "../../Assets/Alpspace/Village/course.json" with { type: "json" };
import moon from "../../Assets/Alpspace/Moon/course.json" with { type: "json" };

const gold = { race: 60, trick: 3e6, bells: [] }, SPECIAL = DESIGNS.flatMap((d, i) => (d.special ? [i] : []));
const have = (p: Partial<Progress>): Progress => ({ ...FRESH, ...p });
test("the specials keep their numbers: they are saved and sent", () => {
    assert.deepEqual(SPECIAL.map(i => [i, DESIGNS[i].name, gearAt("board", i), gearAt("skis", i)]), [[12, "Galaxy", 32, 33], [13, "Polar Lights", 34, 35], [14, "Yeti Feet", 36, 37], [15, "The Great Bell", 38, 39]]);
    for (const i of SPECIAL) { assert.ok(FEATS.includes(`found:${DESIGNS[i].special!.key}` as typeof FEATS[number])); assert.ok(gearAt("skis", i) < 99, "place * 100 + look + 1 has no more room (stow.ts)"); assert.equal(HIDES.filter(h => h.design === i).length, 1); assert.equal(HIDES.find(h => h.design === i)!.slope, DESIGNS[i].special!.slope); }
    assert.ok(!isSpecial(24) && isSpecial(32));
});
test("a special shows itself only to who has gold in Race and in Tricks on its own mountain, and is theirs once found", () => {
    assert.equal(raceMedal(60, [1e3, 1e3, 1e3]), 3); assert.equal(trickMedal(gold.trick), 3);
    for (const i of SPECIAL) {
        const { slope, key } = DESIGNS[i].special!, other = slope === "moon" ? "city" : "moon";
        const on = (id: string, b: object) => have(id === "village" ? b : { [id]: b }); // the first mountain's bests lie at the top of the save
        for (const p of [have({}), on(slope, { ...gold, trick: 0 }), on(slope, { ...gold, race: 0 }), on(other, gold)]) { assert.ok(!secretOut(p, i)); assert.equal(hiddenOn(p, slope), null); }
        const done = on(slope, gold); assert.ok(secretOut(done, i)); assert.equal(hiddenOn(done, slope)?.design, i); assert.equal(hiddenOn(done, other), null); assert.ok(!skinOpen(done, i)); assert.match(DESIGNS[i].far!(done), /find it/); assert.equal(DESIGNS[i].far!(on(slope, { ...gold, trick: 0 })), "1 / 2");
        const mine = { ...done, feats: [`found:${key}` as const] }; assert.ok(skinOpen(mine, i)); assert.equal(hiddenOn(mine, slope), null);
    }
});
test("old saves stay what they are, and a special goes along to every headset", () => {
    for (let g = 0; g < 24; g++) { const all = readProgress({ gear: g, skins: Array.from({ length: 12 }, (_, i) => i) }); assert.equal(all.gear, g); }
    assert.equal(readProgress({ gear: 32 }).gear, 0, "not found: the first board"); assert.equal(readProgress({ gear: 24 }).gear, 0); assert.equal(readProgress({ gear: 77 }).gear, 0);
    const p = readProgress({ gear: 37, feats: ["found:yeti", "win"] }); assert.equal(p.gear, 37); assert.deepEqual([kindOf(37), designOf(37)], ["skis", 14]); assert.ok(p.skins.includes(14));
    const both = joined(readProgress({ feats: ["found:galaxy"] }), p); assert.ok(skinOpen(both, 12) && skinOpen(both, 14) && !skinOpen(both, 13));
});
test("the wall has a page for every twelve, and its sets never mix", () => {
    assert.equal(PAGES, 2); assert.deepEqual([0, 11, 12, 14].map(pageOf), [0, 0, 1, 1]); const p = readProgress({ skins: [0, 11, 12, 14] });
    assert.equal(earnedSet(p), 1 + 2 ** 11); assert.equal(earnedSet(p, 1), 1 + 4); assert.ok(earnedSet({ ...p, skins: DESIGNS.map((_, i) => i) }, 0) < 2 ** PER_PAGE);
});
test("each hiding place is on its course, off the straight way, and is passed at any speed", () => {
    for (const h of HIDES) {
        const f = { moon, city, abyss, village }[h.slope as "moon"]; const ways = Object.values(f.ways as Record<string, number[][]>), near = Math.min(...ways.flat().map(([x, y, z]) => Math.hypot(x - h.at.x, y - h.at.y, z - h.at.z)));
        assert.ok(h.at.z > 100 && h.at.z < f.finish - 100); assert.ok(near < 25, `${h.slope}: ${near.toFixed(1)} m from the nearest way`); assert.ok((f.bells as number[][]).every(b => Math.hypot(b[0] - h.at.x, b[1] - h.at.y, b[2] - h.at.z) > 12), `${h.slope}: a cowbell hangs there`);
        const { x, y, z } = h.at; assert.ok(passed({ x, y: y + 3, z: z - 4 }, { x, y: y - 1, z: z + 3 }, h.at)); assert.ok(!passed({ x: x + FIND_REACH + 1, y, z: z - 9 }, { x: x + FIND_REACH + 1, y, z: z + 9 }, h.at)); assert.ok(passed(h.at, h.at, h.at));
    }
});
function wired(load: () => Promise<boolean>) {
    const told: [string, number][] = [], warned: string[] = []; let loads = 0; const it: Place = { load: () => { loads++; return load(); }, drop() {}, ready: () => false, progress: () => 0 };
    return { s: makeSpecials({ places: { galaxy: it }, tell: (m, v) => void told.push([m, v]), wait: async () => {}, warn: t => void warned.push(t) }), told, warned, loads: () => loads };
}
test("a special is loaded once, told to the scene once, and until then it is not ready", async () => {
    const w = wired(async () => true); assert.ok(w.s.ready(0) && w.s.ready(11) && !w.s.ready(12)); assert.equal(await w.s.want(3), true); assert.equal(w.loads(), 0);
    w.s.wantGear(5); w.s.wantGear(-1); w.s.wantGear(24); assert.equal(w.loads(), 0); w.s.wantGear(32); w.s.wantGear(33); assert.equal(await w.s.want(12), true); assert.equal(w.loads(), 1); assert.deepEqual(w.told, [["Look:new", 0]]); assert.ok(w.s.ready(12));
});
test("one that does not come leaves the stand-in and everything else alone", async () => {
    const no = wired(async () => false); assert.equal(await no.s.want(12), false); assert.equal(await no.s.want(12), false); assert.equal(no.loads(), 1); assert.deepEqual(no.told, []); assert.ok(!no.s.ready(12));
    const bad = wired(async () => { throw new Error("broken"); }); assert.equal(await bad.s.want(12), false); assert.equal(bad.warned.length, 1);
    assert.equal(await no.s.want(13), false, "no file for it yet"); assert.equal(no.warned.length, 1);
});
