import assert from "node:assert/strict";
import { test } from "node:test";
import { STRAIGHT } from "../src/bend.ts";
import { makeGame, type Wiring } from "../src/game.ts";
import { alike, ECHO, OWN, PATH, readChoice, wireTable, type Choice } from "../src/table.ts";
import { KEYS } from "../src/words.ts";

const courses = [{}, {}, { free: true }, {}], first: Choice = { mode: 0, course: 0, items: true };
// one space for several pages: what is written reaches everyone, the writer too, a little later
function room(value?: unknown) {
    let kept = value; const heard: ((v: unknown) => void)[] = [], due: (() => void)[] = []; let clock = 0, writes = 0;
    const page = (host: boolean, own?: unknown) => {
        const saved = new Map<string, unknown>(own ? [[OWN, own]] : []);
        const store = { watch: (p: string, on: (v: unknown) => void) => { assert.equal(p, PATH); heard.push(on); }, read: async () => kept, share: async (_: string, v: unknown) => { writes++; const is = structuredClone(v); due.push(() => { kept = is; for (const on of heard) on(is); }); return true; } };
        return wireTable({ store: store as never, storage: { read: (k: string) => saved.get(k) ?? null, write: (k: string, v: unknown) => { saved.set(k, v); return true; } } as never, courses, first, isHost: () => host, now: () => clock }).then(t => ({ ...t, saved }));
    };
    return { page, arrive(n = due.length) { for (const go of due.splice(0, n)) go(); }, pass(ms: number) { clock += ms; }, writes: () => writes, put(v: unknown) { for (const on of heard) on(v); } };
}

test("only a real choice is believed: a mode, a mountain that stands on the table, power-ups on or off", () => {
    assert.deepEqual(readChoice({ mode: 2, course: 3, items: false, more: 1 }, courses), { mode: 2, course: 3, items: false });
    for (const bad of [null, undefined, 3, "x", [], {}, { mode: 3, course: 0, items: true }, { mode: "1", course: 0, items: true }, { mode: 1, course: 2, items: true }, { mode: 1, course: 4, items: true }, { mode: 1, course: -1, items: true }, { mode: 1, course: .5, items: true }, { mode: 1, course: NaN, items: true }, { mode: 1, course: "0", items: true }, { mode: 1, course: 0, items: 1 }]) assert.equal(readChoice(bad, courses), null, JSON.stringify(bad));
});
test("what one player presses shows on everyone's table, and is their own last choice", async () => {
    const r = room(), a = await r.page(true), b = await r.page(false); a.tick(true); r.arrive();
    b.choose({ mode: 1 }); b.choose({ course: 3 }); r.arrive();
    assert.deepEqual(a.tick(true), { mode: 1, course: 3, items: true }); assert.equal(a.tick(true), null, "told once"); assert.equal(b.tick(true), null, "one's own press is no news");
    assert.deepEqual(b.saved.get(OWN), { mode: 1, course: 3, items: true }); assert.equal(a.saved.has(OWN), false);
});
test("whoever is riding or on the way sees the newest choice when they are back", async () => {
    const r = room({ ...first }), a = await r.page(true), b = await r.page(false);
    a.choose({ course: 1 }); r.arrive(); assert.equal(b.tick(false), null); assert.equal(b.now().course, 0); a.choose({ course: 3 }); r.arrive(); assert.equal(b.tick(false), null);
    assert.equal(b.tick(true)?.course, 3); assert.equal(b.now().course, 3);
});
test("a latecomer finds the room's choice, else their own last one; nonsense in the room changes nothing", async () => {
    const own: Choice = { mode: 2, course: 1, items: false }; assert.deepEqual((await room({ mode: 1, course: 3, items: true }).page(false, own)).now(), { mode: 1, course: 3, items: true });
    const r = room({ mode: 9 }), a = await r.page(false, own); assert.deepEqual(a.now(), own); assert.equal(a.tick(true), null); assert.equal(r.writes(), 0, "only the host starts it");
    r.put({ mode: 1, course: 2, items: true }); r.put(undefined); assert.equal(a.tick(true), null); assert.ok(alike(a.now(), own));
    const h = await r.page(true, { mode: 1, course: 0, items: true }); h.tick(true); h.tick(true); assert.equal(r.writes(), 1); r.arrive(); assert.deepEqual(a.tick(true), { mode: 1, course: 0, items: true }, "everyone starts with the host's");
});
test("two quick presses never jump back when the first one comes round, and the last writer wins", async () => {
    const r = room({ ...first }), a = await r.page(true), b = await r.page(false);
    a.choose({ mode: 1 }); a.choose({ mode: 2 }); r.arrive(1); assert.equal(a.tick(true), null); assert.equal(a.now().mode, 2); r.arrive(); assert.equal(a.tick(true), null); assert.equal(b.tick(true)?.mode, 2);
    a.choose({ course: 1 }); b.choose({ course: 3 }); r.arrive(); r.pass(ECHO + 1); a.tick(true); b.tick(true); assert.deepEqual(a.now(), b.now()); assert.equal(a.now().course, 3);
});

// one player at the hut: real rules, everything round them made up
function hut(first?: { mode: 0 | 1 | 2; course: number }) {
    const text = new Map<string, string>(), lit = new Map<string, boolean>(), sounds: string[] = [], told: [string, number][] = [], chosen: object[] = [], drawn: number[] = [], saved = new Map<string, unknown>(), at = { table: true, way: false };
    const line = [[0, 0, 0], [0, -100, 1000]], course = { start: 0, finish: 1000, line, gates: [], checkpoints: [], bells: [], lips: [] }, slopes = ["village", "ember", "thaw", "city"].map((id, index) => ({ id, index, name: id.toUpperCase(), at: { x: 0, y: 0, z: 0 }, course, bend: STRAIGHT, pace: { seconds: 1, z: [0] }, times: [300, 200, 100], homes: [], ghosts: "", free: id === "thaw" }));
    const world = { has: () => true, say: (k: string, v: string) => void text.set(k, v), show: (k: string, on: boolean) => void lit.set(k, on), sound: (s: string) => void sounds.push(s), buzz() {}, place: async () => {}, teleport: async () => {} };
    const game = makeGame({
        world, slopes, slots: 16, mounts: { view: () => ({ rider: null, mine: false }), riding: () => null }, veil: { carry: (_: unknown, move: () => Promise<void>) => move() }, veilTiming: {}, maps: {}, travel: { busy: () => at.way, inside: () => false, waits: () => null }, storage: { read: (k: string) => saved.get(k) ?? null, write: (k: string, v: unknown) => { saved.set(k, structuredClone(v)); return true; } },
        settings: () => ({ steady: false, body: 0, music: false }), tell: (m: string, v: number) => void told.push([m, v]), shout() {}, words: KEYS, me: () => "me", turn: () => 0, setGear() {}, ranked() {}, first, picked: (i: number) => void drawn.push(i), atTable: () => at.table, chosen: (c: object) => void chosen.push(c),
    } as unknown as Wiring);
    return { game, text, lit, sounds, chosen, drawn, saved, at, maps: () => told.filter(([m]) => m === "Map:show").map(([, v]) => v), mode: () => [0, 1, 2].filter(m => lit.get(`ModeLit${m}`)) };
}
test("only who stands in front of the table works it; the others are told so", () => {
    const h = hut(); h.at.table = false; h.game.pickMode(1); h.game.nextSlope(1); h.game.ride();
    assert.deepEqual([h.mode(), h.game.slope(), h.chosen, h.game.calls.held()], [[0], 0, [], null]); assert.deepEqual(h.sounds, ["miss", "miss", "miss"]); assert.equal(h.text.get("RideInfo"), "Stand in front of the table");
    h.at.table = true; h.game.pickMode(1); h.game.nextSlope(1); h.game.nextSlope(1); assert.deepEqual([h.mode(), h.game.slope()], [[1], 3]); assert.deepEqual(h.chosen, [{ mode: 1 }, { course: 1 }, { course: 3 }]); h.game.ride(); assert.equal(h.game.calls.held()?.course, 3);
});
test("what the room chose stands there on arrival, and a change by somebody else is shown without a sound or a word back", () => {
    const h = hut({ mode: 2, course: 1 }); assert.deepEqual([h.mode(), h.game.slope(), h.maps()], [[2], 1, [1]]);
    h.game.shows({ mode: 0, course: 3 }); assert.deepEqual([h.mode(), h.game.slope(), h.maps(), h.drawn], [[0], 3, [1, 3], [3]]); assert.deepEqual([h.sounds, h.chosen], [[], []]); assert.equal(h.saved.has("alpspace.progress.v1"), false, "not this player's own choice");
    h.at.way = true; assert.equal(h.game.idle(), false); h.game.shows({ mode: 1, course: 0 }); assert.deepEqual([h.mode(), h.game.slope()], [[0], 3], "not while on the way");
});
test("a gondola this player called keeps its trip when somebody else changes the table", () => {
    const h = hut(); h.game.pickSlope(1); h.game.ride(); h.game.shows({ mode: 1, course: 3 }); const held = h.game.calls.held(); assert.deepEqual([held?.mode, held?.course], [0, 1]); assert.match(h.text.get("DockSign")!, /EMBER[^]*RACE[^]*Yours for/); assert.deepEqual(h.mode(), [1]);
});
test("a press on the gondola while still arriving is not lost: the player steps in as soon as they stand at the hut", async () => {
    const h = hut(); h.at.way = true; await h.game.stepIn(); h.game.tick(); assert.equal(h.game.aboard(), false); assert.deepEqual(h.sounds, ["click"]);
    h.at.way = false; h.game.tick(); for (let i = 0; i < 100 && !h.game.aboard(); i++) await new Promise(r => setTimeout(r, 20)); assert.equal(h.game.aboard(), true);
});
