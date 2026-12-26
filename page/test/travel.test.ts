import assert from "node:assert/strict";
import { test } from "node:test";
import type { Place } from "../src/maps.ts";
import { ARRIVAL, HOME, makeTravel, SEAT } from "../src/travel.ts";

// time only moves when everyone waits, so a minute's download is over at once
function world(needs: { hut: number; village: number; ember?: number; thaw?: number; city?: number; rails?: number; wave?: number; abyss?: number; fair?: number; dragon?: number; moon?: number }, fails: Record<string, number> = { hut: 0, village: 0, ember: 0, thaw: 0, city: 0, rails: 0, wave: 0, abyss: 0 }) {
    let clock = 0; const due: { at: number; go: () => void }[] = [];
    const wait = (ms: number) => new Promise<void>(go => { due.push({ at: clock + ms, go }); });
    const run = async <T>(job: Promise<T>) => { let over = false; void job.finally(() => { over = true; }); while (!over) { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(d => setImmediate(d)); if (over) break; due.sort((a, b) => a.at - b.at); const next = due.shift(); if (next) { clock = Math.max(clock, next.at); next.go(); } } return job; };
    const place = (which: "hut" | "village" | "ember" | "thaw" | "city" | "rails" | "wave" | "abyss" | "fair" | "dragon" | "moon"): Place => { const need = needs[which] ?? 30_000; let up = need === 0, since = -1, on: Promise<boolean> | null = null;
        return { ready: () => up, drop() { up = false; }, progress: () => (up ? 1 : since < 0 ? 0 : Math.min(1, (clock - since) / need)),
            load() { if (up) return Promise.resolve(true); if (!on) { since = clock; on = wait(need).then(() => { on = null; if (fails[which]-- > 0) return false; up = true; return true; }); } return on; } }; };
    const went: string[] = [], said: string[] = [], told: [string, number][] = [];
    const name = (at: unknown) => (at === SEAT ? "cabin" : at === HOME ? "home" : at === ARRIVAL ? "arrival" : "?");
    const maps = { hut: place("hut"), village: place("village"), ember: place("ember"), thaw: place("thaw"), city: place("city"), rails: place("rails"), wave: place("wave"), abyss: place("abyss"), fair: place("fair"), dragon: place("dragon"), moon: place("moon") };
    const far: boolean[] = [];
    const wiring = { maps, wait, distant: (on: boolean) => void far.push(on), tips: ["A tip"], say: (n: string, t: string) => void said.push(`${n}: ${t}`), tell: (m: string, v: number) => void told.push([m, v]), teleport: async (at: unknown) => void went.push(name(at)), carry: async (move: () => Promise<void>) => { went.push("("); await move(); went.push(")"); } };
    return { maps, wiring, run, went, said, told, far, clock: () => clock };
}
test("arriving: the cabin waits for the hut, the board climbs to the end, and one veil later you are there", async () => {
    const w = world({ hut: 30_000, village: 0 }), t = makeTravel(w.wiring); await w.run(t.home(ARRIVAL));
    assert.equal(w.went.join(" "), "( arrival )"); const go = w.told.filter(m => m[0] === "Cabin:go").map(m => m[1]);
    assert.ok(go.length > 50); assert.ok(go.every((v, i) => !i || v > go[i - 1])); assert.equal(go.at(-1), 1); assert.deepEqual(w.told[0], ["Cabin:goal", 0]); assert.equal(t.busy(), false);
});
test("a slope that is there needs no cable car", async () => {
    const w = world({ hut: 0, village: 0 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("village")), true); assert.equal(w.went.length, 0); assert.equal(w.clock(), 0);
});
test("one that is a moment away is waited for on the spot", async () => {
    const w = world({ hut: 0, village: 800 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("village")), true); assert.equal(w.went.length, 0);
});
test("one that takes longer is reached through the cabin", async () => {
    const w = world({ hut: 0, village: 40_000 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("village")), true); assert.equal(w.went.join(" "), "( cabin )"); assert.ok(w.said.includes("Trip: VILLAGE RUN   100%"));
});
test("a slope that fails ends back at the hut", async () => {
    const w = world({ hut: 0, village: 5000 }, { hut: 0, village: 1 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("village")), false); await w.run(t.home()); assert.equal(w.went.join(" "), "( cabin ) ( home )"); assert.ok(w.said.includes("Trip: HELD UP BY THE STORM"));
});
test("a hut that fails is tried until it comes, as there is nowhere else to go", async () => {
    const w = world({ hut: 3000, village: 0 }, { hut: 3, village: 0 }), t = makeTravel(w.wiring); await w.run(t.home()); assert.equal(w.maps.hut.ready(), true); assert.equal(w.went.join(" "), "( home )");
});
test("getting off the board is done once, behind closed eyes", async () => {
    for (const hut of [0, 20_000]) { let left = 0; const w = world({ hut, village: 0 }), t = makeTravel(w.wiring, false); await w.run(t.home(undefined, async () => { left++; assert.equal(w.went.at(-1), "("); })); assert.equal(left, 1); }
});
test("the second mountain comes when the first and the hut have gone, and the other way round", async () => {
    const w = world({ hut: 0, village: 0, ember: 300 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("ember")), true); assert.equal(w.went.join(" "), "( cabin )");
    assert.deepEqual([w.maps.hut.ready(), w.maps.village.ready(), w.maps.ember.ready()], [false, false, true]); t.out();
    await w.run(t.home()); assert.deepEqual([w.maps.hut.ready(), w.maps.ember.ready()], [true, false]); assert.equal(w.told.filter(m => m[0] === "World:slope").at(-1)?.[1], 0);
});
test("what the hut cannot see is off up there and on for every ride", async () => {
    const w = world({ hut: 0, village: 9000 }), t = makeTravel(w.wiring); await w.run(t.home(ARRIVAL)); await w.run(w.wiring.wait(10_000)); assert.equal(w.far.at(-1), false);
    await w.run(t.to("village")); assert.equal(w.far.at(-1), true); t.out(); await w.run(t.home()); assert.equal(w.far.at(-1), false);
    const q = world({ hut: 0, village: 9000 }), r = makeTravel(q.wiring); await q.run(r.home(ARRIVAL)); await q.run(r.to("village")); await q.run(q.wiring.wait(10_000)); assert.equal(q.far.at(-1), true); // boarded before the mountain had come
});
