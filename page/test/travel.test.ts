import assert from "node:assert/strict";
import { test } from "node:test";
import type { Place } from "../src/maps.ts";
import { GROUP } from "../src/heat.ts";
import { cabinAt, cabOf, boardAt, gateAt, getOff, makeTravel, SEAT, stationAt } from "../src/travel.ts";

const same = (a: unknown, b: { x: number; y: number; z: number }) => { const p = a as typeof b; return p.x === b.x && p.y === b.y && p.z === b.z; }, STEP = { x: 8, y: 1, z: 5, yaw: 90 };
// time only moves when everyone waits, so a minute's download is over at once
function world(needs: { hut: number; village?: number; ember?: number; thaw?: number; city?: number; rails?: number; wave?: number; abyss?: number; fair?: number; dragon?: number; moon?: number }, fails: Record<string, number> = { hut: 0, village: 0, ember: 0, thaw: 0, city: 0, rails: 0, wave: 0, abyss: 0 }) {
    let clock = 0; const due: { at: number; go: () => void }[] = [];
    const wait = (ms: number) => new Promise<void>(go => { due.push({ at: clock + ms, go }); });
    const run = async <T>(job: Promise<T>) => { let over = false; void job.finally(() => { over = true; }); while (!over) { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(d => setImmediate(d)); if (over) break; due.sort((a, b) => a.at - b.at); const next = due.shift(); if (next) { clock = Math.max(clock, next.at); next.go(); } } return job; };
    const place = (which: "hut" | "village" | "ember" | "thaw" | "city" | "rails" | "wave" | "abyss" | "fair" | "dragon" | "moon"): Place => { const need = needs[which] ?? 30_000; let up = need === 0, since = -1, on: Promise<boolean> | null = null;
        return { ready: () => up, drop() { up = false; }, progress: () => (up ? 1 : since < 0 ? 0 : Math.min(1, (clock - since) / need)),
            load() { if (up) return Promise.resolve(true); if (!on) { since = clock; on = wait(need).then(() => { on = null; if (fails[which]-- > 0) return false; up = true; return true; }); } return on; } }; };
    const went: string[] = [], said: string[] = [], told: [string, number][] = [];
    const name = (at: unknown) => (at === SEAT ? "cabin" : same(at, boardAt(0)) ? "home" : same(at, boardAt(4)) ? "arrival" : at === STEP ? "podium" : "?");
    const maps = { hut: place("hut"), village: place("village"), ember: place("ember"), thaw: place("thaw"), city: place("city"), rails: place("rails"), wave: place("wave"), abyss: place("abyss"), fair: place("fair"), dragon: place("dragon"), moon: place("moon") };
    const far: boolean[] = [], cabins: number[] = [];
    const wiring = { maps, wait, cabin: (at: { x: number }) => void cabins.push(at.x), distant: (on: boolean) => void far.push(on), tips: ["A tip"], say: (n: string, t: string) => void said.push(`${n}: ${t}`), tell: (m: string, v: number) => void told.push([m, v]), teleport: async (at: unknown) => void went.push(name(at)), carry: async (move: () => Promise<void>) => { went.push("("); await move(); went.push(")"); }, swap: async (from: string, to: string) => { went.push(`${from}>${to}`); told.push([`${from}>${to}`, clock]); return true; } };
    return { maps, wiring, run, went, said, told, far, cabins, clock: () => clock };
}
test("arriving: the cabin waits for the hut, the board climbs to the end, and with nothing over the eyes you are there", async () => {
    const w = world({ hut: 30_000, village: 0 }), t = makeTravel(w.wiring); await w.run(t.home(4));
    assert.equal(w.went.join(" "), "Cabin>Dock"); const go = w.told.filter(m => m[0] === "Cabin:go").map(m => m[1]);
    assert.ok(go.length > 50); assert.ok(go.every((v, i) => !i || v > go[i - 1])); assert.equal(go.at(-1), 1); assert.deepEqual(w.told[0], ["Cabin:goal", 0]); assert.equal(t.busy(), false);
});
test("a slope that is there needs no cable car", async () => {
    const w = world({ hut: 0, thaw: 0 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("thaw")), true); assert.equal(w.went.length, 0); assert.equal(w.clock(), 0);
});
test("one that is a moment away is waited for on the spot", async () => {
    const w = world({ hut: 0, thaw: 800 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("thaw")), true); assert.equal(w.went.length, 0);
});
test("one that takes longer is reached through the cabin", async () => {
    const w = world({ hut: 0, thaw: 40_000 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("thaw")), true); assert.equal(w.went.join(" "), "( cabin )"); assert.ok(w.said.includes("Trip: FIRST THAW   100%"));
});
test("a slope that fails ends back at the hut", async () => {
    const w = world({ hut: 0, thaw: 5000 }, { hut: 0, thaw: 1 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("thaw")), false); await w.run(t.home()); assert.equal(w.went.join(" "), "( cabin ) Cabin>Dock"); assert.ok(w.said.includes("Trip: HELD UP BY THE STORM"));
});
test("a hut that fails is tried until it comes, as there is nowhere else to go", async () => {
    const w = world({ hut: 3000, thaw: 0 }, { hut: 3, thaw: 0 }), t = makeTravel(w.wiring); await w.run(t.home()); assert.equal(w.maps.hut.ready(), true); assert.equal(w.went.join(" "), "Cabin>Dock");
});
test("getting off the board is done once, behind closed eyes", async () => {
    for (const hut of [0, 20_000]) { let left = 0; const w = world({ hut, thaw: 0 }), t = makeTravel(w.wiring, false); await w.run(t.home(undefined, async () => { left++; assert.equal(w.went.at(-1), "("); })); assert.equal(left, 1); }
});
test("the second mountain comes when the first and the hut have gone, and the other way round", async () => {
    const w = world({ hut: 0, thaw: 0, ember: 300 }), t = makeTravel(w.wiring, false); assert.equal(await w.run(t.to("ember")), true); assert.equal(w.went.join(" "), "( cabin )");
    assert.deepEqual([w.maps.hut.ready(), w.maps.thaw.ready(), w.maps.ember.ready()], [false, false, true]); t.out();
    await w.run(t.home()); assert.deepEqual([w.maps.hut.ready(), w.maps.ember.ready()], [true, false]); assert.equal(w.told.filter(m => m[0] === "World:slope").at(-1)?.[1], 2);
});
test("what the hut cannot see is off up there and on for every ride", async () => {
    const w = world({ hut: 0, thaw: 9000 }), t = makeTravel(w.wiring); await w.run(t.home(4)); await w.run(w.wiring.wait(10_000)); assert.equal(w.far.at(-1), false);
    await w.run(t.to("thaw")); assert.equal(w.far.at(-1), true); t.out(); await w.run(t.home()); assert.equal(w.far.at(-1), false);
    const q = world({ hut: 0, thaw: 9000 }), r = makeTravel(q.wiring); await q.run(r.home(4)); await q.run(r.to("thaw")); await q.run(q.wiring.wait(10_000)); assert.equal(q.far.at(-1), true);
});
test("the doors stay shut until the mountain behind the hut is there, too, and the board counts both", async () => {
    const w = world({ hut: 10_000, thaw: 20_000 }), t = makeTravel(w.wiring); let out = -1; w.wiring.swap = async () => { out = w.clock(); assert.equal(w.maps.thaw.ready(), true); return true; };
    await w.run(t.home(4)); assert.ok(out >= 30_000 && out < 34_000, `${out} ms`); const go = w.told.filter(m => m[0] === "Cabin:go").map(m => m[1]); assert.ok(go.every((v, i) => !i || v > go[i - 1])); assert.equal(go.at(-1), 1); assert.equal(w.far.at(-1), false);
});
test("a mountain that fails or never ends locks nobody in, and is fetched again behind their backs", async () => {
    const f = world({ hut: 5000, thaw: 5000 }, { hut: 0, thaw: 1 }), a = makeTravel(f.wiring); await f.run(a.home(4)); assert.ok(f.clock() < 16_000, `${f.clock()} ms`); assert.equal(a.inside(), false); await f.run(f.wiring.wait(6000)); assert.equal(f.maps.thaw.ready(), true); assert.equal(f.far.at(-1), false);
    const s = world({ hut: 5000, thaw: 400_000 }), b = makeTravel(s.wiring); await s.run(b.home(4)); assert.ok(s.clock() > 95_000 && s.clock() < 100_000, `${s.clock()} ms`); assert.equal(b.inside(), false);
    const at = s.clock(), went = s.went.length; await s.run(b.home(4)); assert.ok(s.clock() - at < 5000, "who is off already is not put back into the car"); assert.ok(!s.went.slice(went).includes("cabin"));
});
test("back from another mountain with the hut fetched ahead: into the car first, that mountain goes, then the one behind the hut comes", async () => {
    const w = world({ hut: 300, thaw: 8000, ember: 300 }), t = makeTravel(w.wiring, false); await w.run(t.to("ember")); t.out(); await w.run(w.maps.hut.load()); let gone = true; const load = w.maps.thaw.load; w.maps.thaw.load = () => { gone &&= !w.maps.ember.ready(); return load(); };
    w.went.length = 0; await w.run(t.home(4, undefined, STEP)); assert.equal(w.went.join(" "), "( cabin ) Cabin>Dock ( podium )"); assert.equal(gone, true, "never two mountains in memory"); assert.equal(w.maps.thaw.ready(), true);
});
test("a group from the gondola rides together in a cabin of its own, even to a slope that is there, and the cabin goes back", async () => {
    const w = world({ hut: 0, thaw: 0, ember: 0 }), t = makeTravel(w.wiring, false), cab = cabOf("g.anna.1.0", 2, "With Anna"); assert.equal(await w.run(t.to("ember", undefined, undefined, cab)), true);
    assert.equal(w.went.join(" "), "Dock>Cabin"); assert.ok(w.clock() >= 4500, `${w.clock()} ms`); assert.ok(w.said.includes("Tip: With Anna")); assert.deepEqual(w.cabins, [cabinAt(cab.no).x]); assert.ok(cab.no >= 1); t.out(); assert.equal(w.cabins.at(-1), 0);
    assert.deepEqual(cabOf("g.anna.1.0", 0, "").no, cab.no, "the same for every one of them"); assert.notEqual(new Set(["g.a", "g.b", "g.c", "g.d"].map(g => cabOf(g, 0, "").no)).size, 1);
});
test("whoever has arrived sits in the cabin until the others have, too, and the board says for whom", async () => {
    const w = world({ hut: 0, thaw: 0, ember: 0 }), t = makeTravel(w.wiring, false), cab = { ...cabOf("g.anna.1.0", 2, "With Anna"), hold: () => (w.clock() < 20_000 ? "WAITING FOR BEN" : "") };
    assert.equal(await w.run(t.to("ember", undefined, undefined, cab)), true); assert.ok(w.clock() >= 20_000 && w.clock() < 22_000, `${w.clock()} ms`); assert.equal(w.said.filter(s => s === "Trip: WAITING FOR BEN").length, 1);
});
test("a ride ends in a tunnel: in it the car becomes the one in the station, with shut doors; the tunnel goes by, the doors open", async () => {
    const w = world({ hut: 9000, village: 0 }), t = makeTravel(w.wiring); await w.run(t.home(4, undefined, STEP)); assert.equal(w.went.join(" "), "Cabin>Dock ( podium )"); assert.equal(t.inside(), false);
    const near = world({ hut: 0, thaw: 0 }), n = makeTravel(near.wiring, false); await near.run(near.maps.hut.load()); await near.run(n.home(4, undefined, STEP)); assert.equal(near.went.join(" "), "( podium )", "off in front of the hut: no trip, only the few steps");
    assert.deepEqual(w.told.filter(m => /^(Mist|Dock):/.test(m[0])), [["Mist:to", 1], ["Dock:shut", 1], ["Dock>Cabin", 0], ["Mist:to", 0], ["Dock:open", 1]].filter(m => !String(m[0]).includes(">")));
});
test("on a mountain it stands behind the start, and is put there while nobody sees anything", async () => {
    const put: string[] = [], w = world({ hut: 0, village: 9000 }), t = makeTravel({ ...w.wiring, station: at => void put.push(`${at.x} after ${w.went.at(-1)}`) }, false), stop = stationAt({ x: 5, y: 1, z: 3 });
    assert.equal(await w.run(t.to("village", undefined, undefined, cabOf("a1", 2, "Race"))), true); assert.equal(t.inside(), true); await w.run(t.alight(stop, 2, 0));
    assert.deepEqual(put, ["5 after Dock>Cabin"]); assert.equal(t.inside(), false); assert.deepEqual(w.told.filter(m => m[0].startsWith("Station")).map(m => m[0]), ["Station:shut", "Station:open"]); assert.equal(w.told.filter(m => m[0] === "World:slope").at(-1)?.[1], 0);
    const seats = Array.from({ length: GROUP }, (_, i) => stop.seat(i)); for (const [i, a] of seats.entries()) { assert.ok(Math.abs(a.x - 5) < .7 /* between the benches */ && Math.abs(a.z - 3) < 1.75); for (const [k, b] of seats.entries()) if (k > i) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > (k < 12 ? .75 : .28), `${i} ${k}`); }
    const off = Array.from({ length: 9 }, (_, i) => getOff(i)); for (const [i, a] of off.entries()) for (const b of off.slice(i + 1)) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > .69);
});
test("from the hut to a mountain and back nothing ever lies over the eyes, and each change of cars waits until the tunnel covers the windows", async () => {
    const w = world({ hut: 0, village: 9000 }), t = makeTravel(w.wiring, false), tunnel: number[] = [], tell = w.wiring.tell; w.wiring.tell = (m, v) => { if (m === "Mist:to" && v === 1) tunnel.push(w.clock()); tell(m, v); };
    assert.equal(await w.run(t.to("village", undefined, undefined, cabOf("a1", 0, "Race"))), true); await w.run(t.alight(stationAt({ x: 0, y: 0, z: 3.6 }), 0, 0)); assert.equal(w.went.join(" "), "Dock>Cabin Cabin>Station");
    const at = w.told.filter(m => m[0].includes(">")).map(m => m[1]); assert.equal(at.length, 2); for (const [i, when] of at.entries()) assert.ok(when - tunnel[i] >= 1000, `${when - tunnel[i]} ms`);
    const pace = w.told.filter(m => m[0] === "Cabin:pace").map(m => m[1]); assert.ok(pace.every(v => v >= 0 && v <= 1)); assert.equal(pace.at(-1), 0); assert.equal(Math.max(...pace), 1);
});
test("where the app will not change the car, the tunnel stays and they are put into the same car by hand", async () => {
    const w = world({ hut: 0, village: 0 }), t = makeTravel({ ...w.wiring, swap: async () => false }, false); assert.equal(await w.run(t.to("village", undefined, undefined, cabOf("a1", 0, "Race"))), true); assert.equal(w.went.join(" "), "?");
    assert.deepEqual(w.told.filter(m => m[0].startsWith("Mist")), [["Mist:to", 1], ["Mist:set", 1], ["Mist:to", 0]]);
});
test("the boards wait right where one steps down, side by side, and none in another", () => {
    const all = Array.from({ length: 15 }, (_, i) => gateAt([0, .15, 3.6], [0, .3, 12.6], i)); assert.equal(all[0].x, 0); assert.ok(all[0].z - 3.6 > 4.2 && all[0].z - 3.6 < 5.6); assert.equal(all[0].row, 0);
    for (const [i, a] of all.entries()) { assert.ok(a.y > .15 && a.y < .31); for (const b of all.slice(i + 1)) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > 1.25); }
});
// --- what the app never answers, or answers with an error ---
const never = () => new Promise<never>(() => {});
// done within so many ms of the made-up clock, or not at all
async function within(w: ReturnType<typeof world>, job: Promise<unknown>, ms: number) { let done = false; void job.then(() => { done = true; }, () => {}); await w.run(w.wiring.wait(ms)); await new Promise(d => setImmediate(d)); return done; }
const asks = ["swap", "teleport", "station", "cabin"] as const;
for (const ask of asks) for (const [how, dead] of [["never answers", never], ["fails", () => Promise.reject(new Error("no such object"))]] as const) test(`the app ${how} at "${ask}": the doors open all the same, and nobody waits for ever`, async () => {
    const warned: string[] = [], w = world({ hut: 0, thaw: 0, ember: 0 }), t = makeTravel({ ...w.wiring, station() {}, ...(ask === "teleport" ? { swap: async () => false } : {}), [ask]: dead, warn: (text: string) => void warned.push(text) } as never, ask === "swap");
    if (ask === "cabin") { assert.equal(await within(w, t.to("ember", undefined, undefined, cabOf("g.a", 0, "")), 40_000), true); return; }
    if (ask === "station") { assert.equal(await within(w, t.alight(stationAt(STEP), 0, 1), 30_000), true); assert.equal(w.told.filter(([m]) => m === "Station:open").length, 1); }
    else { assert.equal(await within(w, t.home(4), 40_000), true); assert.equal(w.told.filter(([m]) => m === "Dock:open").length, 1); }
    assert.equal(t.busy(), false); assert.ok(warned.length >= 1);
});
test("getting off the board fails or hangs: home all the same", async () => {
    for (const leave of [never, () => Promise.reject(new Error("x"))]) for (const hut of [0, 9000]) { const w = world({ hut, thaw: 0 }), t = makeTravel({ ...w.wiring, warn() {} } as never, false); assert.equal(await within(w, t.home(4, leave), 60_000), true); assert.equal(t.busy(), false); assert.equal(w.told.filter(([m]) => m === "Dock:open").length, 1); }
});
test("the picture is black for something else already, or never gets black: the player is carried there nevertheless, once", async () => {
    for (const carry of [async () => {}, never, () => Promise.reject(new Error("x"))]) { const w = world({ hut: 0, thaw: 0 }), t = makeTravel({ ...w.wiring, carry, warn() {} } as never, false); assert.equal(await within(w, t.home(4), 40_000), true); assert.equal(w.went.join(" "), "arrival"); }
});
test("a download that ends with an error is a failed one: tried again for the hut", async () => {
    const w = world({ hut: 300, thaw: 0 }), load = w.maps.hut.load; let n = 0; w.maps.hut.load = () => (n++ ? load() : Promise.reject(new Error("x"))); const t = makeTravel({ ...w.wiring, warn() {} } as never); assert.equal(await within(w, t.home(4), 30_000), true); assert.equal(w.maps.hut.ready(), true);
});
test("the app's Respawn on the way: back to the place they have in the car; where Respawn leads anyway they are left alone", async () => {
    const at: unknown[] = [], w = world({ hut: 0, thaw: 0, ember: 20_000 }), t = makeTravel({ ...w.wiring, teleport: async (p: unknown) => void at.push(p) } as never, false); t.respawned(); assert.equal(at.length, 0, "nobody is on the way");
    const on = t.to("ember", undefined, undefined, cabOf("g.anna.1.0", 2, "")); await w.run(w.wiring.wait(5000)); t.respawned(); assert.equal(at.length, 1); assert.ok((at[0] as { x: number }).x > 100, "the group's own cabin"); await w.run(on); t.out(); t.respawned(); assert.equal(at.length, 1);
    const q = world({ hut: 20_000, thaw: 0 }), p: unknown[] = [], r = makeTravel({ ...q.wiring, teleport: async (x: unknown) => void p.push(x) } as never), home = r.home(4); await q.run(q.wiring.wait(3000)); r.respawned(); await q.run(home); assert.equal(p.length, 0);
});
test("taken out of it: what was waited for changes nothing any more, and the next ride works", async () => {
    const warned: string[] = [], w = world({ hut: 0, thaw: 0, ember: 400_000, village: 0 }), t = makeTravel({ ...w.wiring, warn: (x: string) => void warned.push(x) } as never, false); let back = false; void t.to("ember").then(() => { back = true; }); await w.run(w.wiring.wait(9000)); assert.equal(t.inside(), true); assert.match(t.waits()!.what, /EMBER BOWL, \d+% here/); assert.equal(t.waits()!.where, "ember");
    await w.run(t.rescue(0)); assert.deepEqual([t.busy(), t.inside(), t.waits()], [false, false, null]); await w.run(w.wiring.wait(500_000)); assert.equal(back, false); assert.equal(t.busy(), false); w.went.length = 0; assert.equal(await w.run(t.to("village", undefined, undefined, cabOf("g.a", 0, ""))), true); assert.equal(w.went.join(" "), "Dock>Cabin");
});
