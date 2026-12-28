import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { ACTS, POINTS } from "../src/acts.ts";
import { inward, GRACE, HARDEST, type Hit, type Loose, makeHazards, place, pushOf } from "../src/hazard.ts";
import type { SlopeId } from "../src/slopes.ts";

const COURSE = { start: 0, finish: 1000 }, still = (h: Partial<Hit>): Hit => ({ from: 2, every: 1, r: 3, high: 3, p: [[0, 0, 500], [0, 0, 500]], push: 8, say: "BONK!", ...h });
// one who rides straight down at x, reported ten times a second; begins at z0 when the act is `since` seconds old
function ride(hits: Hit[], o: { x?: number; y?: number; z0?: number; speed?: number; since?: number; seconds?: number; course?: typeof COURSE; carried?: (t: number) => boolean }) {
    const h = makeHazards(o.course ?? COURSE), met: { t: number; kind: string }[] = [], v = o.speed ?? 25;
    for (let k = 0; k < (o.seconds ?? 8) * 10; k++) { const t = k / 10, m = h.judge([{ id: 1, since: (o.since ?? 0) + t, hits }], { x: o.x ?? 0, y: o.y ?? 0, z: (o.z0 ?? 450) + v * t }, 100 + t, { speed: v, carried: o.carried?.(t) ?? false }); if (m) met.push({ t, kind: m.kind }); }
    return met;
}

test("a hazard is where its places say, and nowhere before or after", () => {
    const h = still({ from: 1, every: .5, p: [[0, 0, 0], [10, 0, 0], [10, 4, 20]] });
    assert.equal(place(h, .9), null); assert.equal(place(h, 2.1), null); assert.deepEqual(place(h, 1.25), { x: 5, y: 0, z: 0 }); assert.deepEqual(place(h, 1.75), { x: 10, y: 2, z: 10 });
});
test("it hits who rides into it, once", () => { assert.deepEqual(ride([still({})], {}).map(m => m.kind), ["hit"]); });
test("too early, beside it, over it: no hit; just past it: a close call, once", () => {
    assert.deepEqual(ride([still({ from: 6 })], {}), []);
    assert.deepEqual(ride([still({})], { x: 9 }), []);
    assert.deepEqual(ride([still({})], { x: 5 }).map(m => m.kind), ["close"]);
    assert.deepEqual(ride([still({})], { y: 5 }).map(m => m.kind), ["close"], "jumped it");
    assert.deepEqual(ride([still({})], { y: 30 }), []);
});
test("many lumps passing at once are one close call, a later one counts again", () => {
    const beside = [500, 510, 520, 530, 540, 620].map(z => still({ from: 0, every: 9, p: [[5, 0, z], [5, 0, z]] })), got = ride(beside, {});
    assert.deepEqual(got.map(m => m.kind), ["close", "close"]); assert.ok(got[1].t - got[0].t > 2);
});
test("fast ones don't slip through between two reports", () => { for (let z = 440; z < 445; z += .4) assert.equal(ride([still({ r: 2, from: 0, p: [[0, 0, 500], [0, 0, 500], [0, 0, 500], [0, 0, 500]] })], { speed: 45, z0: z, seconds: 2.5 }).filter(m => m.kind === "hit").length, 1); });
test("never twice within three seconds, and no close call right after a hit", () => {
    const row = [500, 520, 540, 560, 600, 640].map(z => still({ from: 0, every: 9, p: [[0, 0, z], [0, 0, z]] })), got = ride(row, {}).filter(m => m.kind === "hit").map(m => m.t);
    assert.ok(got.length >= 2); got.slice(1).forEach((t, i) => assert.ok(t - got[i] >= GRACE)); assert.equal(ride(row.slice(0, 3), {}).length, 1);
});
test("nobody who stands, was just carried back, is at the start or near the finish", () => {
    const h = still({ from: 0, every: 9 });
    assert.deepEqual(ride([h], { speed: 2, z0: 499 }), []); assert.deepEqual(ride([h], { carried: t => t < 1.5 }), []);
    assert.deepEqual(ride([h], { course: { start: 450, finish: 2000 } }), []); assert.deepEqual(ride([h], { course: { start: 0, finish: 570 } }), []);
});
test("a push is never hard enough to throw anybody down, and gains nobody anything", () => {
    for (let a = 0; a < 6.3; a += .1) { const p = pushOf(still({ push: 40 }), Math.cos(a), Math.sin(a)); assert.ok(Math.hypot(p.x, p.z) <= HARDEST + 1e-9); assert.ok(p.z <= HARDEST * .35); assert.ok(Math.abs(p.x) > 1); }
});
// --- the nine mountains themselves ---
const DIRS: Partial<Record<SlopeId, string>> = { village: "Village", ember: "Ember", city: "City", rails: "Rails", wave: "Wave", abyss: "Abyss", fair: "Fair", dragon: "Dragon", moon: "Moon" };
for (const [slope, dir] of Object.entries(DIRS)) test(`${dir}: two acts or more, each gets in the way, with a line past it`, () => {
    const c = JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${dir}/course.json`, import.meta.url), "utf8")) as { line: number[][]; halfWidth: number[]; start: number; finish: number }, acts = ACTS[slope as SlopeId]!;
    const zs = acts.map(a => a.at.z).sort((a, b) => a - b); assert.ok(acts.length >= 2); for (let i = 1; i < zs.length; i++) assert.ok(zs[i] - zs[i - 1] > 250, "well apart, an early one and a late one"); assert.ok(POINTS > 0);
    const at = (z: number) => { const k = Math.max(1, c.line.findIndex(p => p[2] >= z)), p = c.line[k], q = c.line[k - 1], f = (z - q[2]) / (p[2] - q[2]); return { x: q[0] + (p[0] - q[0]) * f, half: c.halfWidth[k] }; };
    for (const a of acts) {
        assert.ok(a.hits.length > 0); let narrow = Infinity;
        for (const h of a.hits) { assert.ok(h.from >= 1.2, `${a.word} strikes at ${h.from}`); assert.ok(h.from + h.every * (h.p.length - 1) <= a.seconds, "over before the picture is"); assert.ok(!(h.deep! > 1.5)); assert.ok(h.p.flat().every(Number.isFinite)); }
        for (let t = 1.2; t < a.seconds; t += .15) {
            const on = a.hits.flatMap(h => { const p = place(h, t); return p ? [{ ...p, r: h.r + .6 }] : []; });
            for (const o of on) for (const d of [-.7, 0, .7]) {
                const z = o.z + d * o.r, m = at(z); let lo = m.x - m.half, best = 0;
                for (const [l, r] of on.filter(q => Math.abs(z - q.z) < q.r).map(q => { const w = Math.sqrt(q.r ** 2 - (z - q.z) ** 2); return [q.x - w, q.x + w]; }).sort((p, q) => p[0] - q[0])) { best = Math.max(best, l - lo); lo = Math.max(lo, r); }
                narrow = Math.min(narrow, Math.max(best, m.x + m.half - lo));
            }
        }
        assert.ok(narrow >= 8, `${a.word}: ${narrow.toFixed(1)} m`);
    }
});

test("a blow never pushes off the course: close to its edge it goes back towards the middle", () => {
    const beside = (at: { x: number }) => Math.max(0, Math.abs(at.x) - 30), at = (x: number) => ({ x, y: 0, z: 500 });
    assert.deepEqual(inward({ x: 8, z: 1 }, at(0), beside), { x: 8, z: 1 });
    assert.deepEqual(inward({ x: 8, z: 1 }, at(20), beside), { x: -8, z: 1 });
    assert.deepEqual(inward({ x: -8, z: 1 }, at(20), beside), { x: -8, z: 1 });
    assert.deepEqual(inward({ x: -8, z: 1 }, at(-26), beside), { x: 8, z: 1 });
    assert.deepEqual(inward({ x: 8, z: 1 }, at(5), () => 0), { x: 8, z: 1 }); // open country has no edge
});
