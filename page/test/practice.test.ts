import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, readFileSync } from "node:fs";
import { makeGame, type Wiring } from "../src/game.ts";
import * as P from "../src/practice.ts";
import { STRAIGHT } from "../src/bend.ts";
import { HUB } from "../src/scene.ts";
import { placeOf, readCourse } from "../src/slopes.ts";
import { SLOTS } from "../src/run.ts";
import { makeTravel } from "../src/travel.ts";
import { grabName, POSES, RACE_MEDALS, toyFor } from "../src/tricks.ts";
import { KEYS } from "../src/words.ts";

const read = (f: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${f}`, import.meta.url), "utf8"));
const hands = (body: P.Body) => ({ w: KEYS, body, gear: "board" as const });
/** a try that does what the lesson asks for */
function perfect({ need }: P.Lesson): P.Try {
    return { ...P.blank(), charge: 1, quality: 3, air: 2.3, spin: need.special?.spin ? 360 : need.spin ?? 0, flip: need.flip ?? 0, roll: need.roll ? 360 : 0, gripped: !!need.grab, grabs: need.grab ? [grabName("board", need.grab)] : [], did: need.toy ? [toyFor(need.toy, false).name] : need.pose ? [POSES[need.pose].name] : [], special: need.special?.name ?? "" };
}
const plain = (s: string) => s.replace(/<[^>]*>/g, "");

test("the page and the builder mean the same ramp", { skip: !existsSync(new URL("../../Assets/Alpspace/Practice/places.json", import.meta.url)) }, () => {
    const s = read("Practice/places.json"); assert.equal(P.MIDDLE, s.mid); assert.equal(P.HALF, s.half); assert.equal(P.LIP, s.lip); assert.equal(P.BEND, s.bend); assert.equal(P.TURN, s.turn); assert.equal(P.PLACES.length, s.places.length);
    s.places.forEach((p: { x: number; y: number; z: number }, i: number) => { assert.equal(P.PLACES[i].x, p.x); assert.equal(P.PLACES[i].z, p.z); assert.ok(Math.abs(P.PLACES[i].y - p.y - .85) < .06, `${P.PLACES[i].y} over ${p.y}`); });
    s.boards.forEach((b: object, i: number) => assert.deepEqual(P.BOARDS[i], b)); assert.ok(Math.abs(P.runAt(s.lip) - s.lipY) < .02); assert.ok(Math.abs(P.runAt(s.start - 5) - s.padY) < .02);
});
test("nobody can reach the terrace: lanes outside the rail, neighbours clear of each other, boards out of the view down the run", () => {
    for (const p of P.PLACES) assert.ok(-21.94 - p.x > 1.23, "the tip of a ski stays clear of the timber"); for (let i = 1; i < P.PLACES.length; i++) assert.ok(P.PLACES[i - 1].x - P.PLACES[i].x >= 2 * .92);
    for (const [i, p] of P.PLACES.entries()) {
        const b = P.boardOf(i), away = Math.abs(Math.atan2(b.x - p.x, b.z - p.z)) * 180 / Math.PI, far = Math.hypot(b.x - p.x, b.z - p.z, b.y - p.y - .7); assert.ok(away > 35 && away < 60, `${away} degrees to the side`);
        assert.ok(Math.atan(.198 / far) * 180 / Math.PI > 2.9, "a line of the list is about three degrees high");
        const legs = P.wayBack(p); for (const q of legs.slice(1)) assert.ok(q.x === p.x && q.y < 24, "in under the eaves"); assert.ok(legs[0].y > 6, "over the edge");
    }
});
test("every lesson: three short steps with the player's own keys, done when it is done, one hint when it is not", () => {
    for (const body of [0, 1, 2] as const) for (const l of P.LESSONS) {
        const h = hands(body), s = P.steps(l, h); assert.equal(s.length, 3); for (const t of s) assert.ok(t.length < 62, t); assert.ok(P.keys(l, h).length < 34, P.keys(l, h));
        const v = P.judge(l, perfect(l), h); assert.ok(v.ok, `${l.name}: ${v.line} / ${v.sub}`);
        const no = P.judge(l, { ...P.blank(), charge: 1, quality: 3, air: 2.2, spin: l.id === "jump" ? 400 : 0 }, h); assert.ok(!no.ok, l.name); assert.ok(no.sub.length > 5 && no.sub.length < 75, `${l.name}: ${no.sub}`);
        for (const t of [{ quality: 0 }, { early: true, charge: null }, { spin: 90 }]) { const q = P.judge(l, { ...perfect(l), ...t }, h); assert.ok(q.line && !/fail|bad|wrong/i.test(q.line + q.sub), q.line); }
    }
    assert.equal(P.judge(P.LESSONS.find(l => l.id === "backflip")!, { ...P.blank(), charge: 1, flip: 360 }, hands(0)).line, "THE OTHER WAY ROUND");
    assert.ok(P.lessonsFor(true).every(l => !l.arms), "no arms without tracked hands"); assert.equal(P.LESSONS.length <= P.COLUMNS * P.ROWS, true);
});
test("one word at the right moment", () => {
    const jump = P.LESSONS[0], at = (z: number, loaded = false) => P.cue(jump, { z, speed: 17, air: null, loaded, pushed: 0 }, hands(0));
    assert.equal(at(P.LIP - 40), ""); assert.match(at(P.LIP - P.MARKS), /^HOLD .* NOW$/); assert.equal(at(P.LIP - 9, true), "HOLD IT"); assert.equal(at(P.LIP - 3, true), "LET GO!");
    const flip = P.LESSONS.find(l => l.id === "backflip")!, air = (s: number, pushed: number) => P.cue(flip, { z: 0, speed: 17, air: s, loaded: false, pushed }, hands(0)); assert.notEqual(air(.1, 0), ""); assert.equal(air(.5, .4), ""); assert.equal(air(1, .8), "LET GO"); assert.equal(air(1.8, 0), "");
});
test("what is kept is only what is known", () => {
    assert.deepEqual(P.readSaved(null), { done: [], at: "jump", easy: false }); assert.deepEqual(P.readSaved({ done: ["jump", "nonsense", 3, "jump"], at: "x", easy: true }), { done: ["jump"], at: "jump", easy: false });
});

const thaw = read("Thaw/course.json"), bare = read("Ride/bare.json"), still = { moveX: 0, moveY: 0, turn: 0, jump: false, action: false, exit: false };
/** a whole game on a clock of its own, with a board that answers as the graph does: rolls, flies, lands, is carried */
async function ramp(play: (r: Awaited<ReturnType<typeof make>>) => Promise<void>) {
    const real = { setTimeout: globalThis.setTimeout, now: performance.now }, time = { clock: 1000, due: [] as { at: number; go: () => void }[] };
    globalThis.setTimeout = ((go: () => void, ms = 0) => { time.due.push({ at: time.clock + ms, go }); return 0; }) as never; performance.now = () => time.clock;
    try { await play(await make(time)); } finally { globalThis.setTimeout = real.setTimeout; performance.now = real.now; }
}
async function make(time: { clock: number; due: { at: number; go: () => void }[] }) {
    const later = (ms: number, go: () => void) => { time.due.push({ at: time.clock + ms, go }); }, wait = (ms: number) => new Promise<void>(done => later(ms, done));
    const text = new Map<string, string>(), log: string[] = [], told: [string, number][] = [], shouts: Record<string, unknown>[] = [], shown = new Map<string, boolean>(), saved = new Map<string, unknown>(), steps: number[] = []; let mine: number | null = null, steered: typeof still = still; const veils: number[] = [], dims: { on: boolean; at: number }[] = [], lost = { yes: false };
    const place = () => ({ ready: () => true, drop() {}, progress: () => 1, load: () => Promise.resolve(true) }), maps = Object.fromEntries(["hut", "village", "ember", "thaw", "city", "rails", "wave", "abyss", "fair", "dragon", "moon"].map(n => [n, place()])), stood: { x: number; z: number }[] = [];
    const world = { get: () => ({}), has: () => true, say(k: string, v: string) { if (text.get(k) === v) return; text.set(k, v); if (v) log.push(`${k}: ${plain(v)}`); }, sound() {}, show(n: string, on: boolean) { shown.set(n, on); }, place: async () => {}, teleport: async (at: { x: number; z: number }) => void stood.push(at), buzz() {}, music() {}, pinHands: async () => {} };
    const veil = { carry: async (_: unknown, move: () => Promise<void>) => { const from = time.clock; await wait(200); await move(); await wait(200); veils.push(time.clock - from); } };
    const travel = makeTravel({ maps: maps as never, distant() {}, tell() {}, say: world.say, tips: ["A tip"], teleport: async at => void stood.push(at), wait, carry: move => veil.carry(null, move) }, false);
    const mounts = { ride(slot: number) { later(100, () => { mine = slot; }); }, dismount() { if (mine === null) return; mine = null; void game.left(); }, steer(s: typeof still) { steered = s; }, riding: () => mine, view: (slot: number) => ({ mount: slot, ride: 0, rider: mine === slot ? "u0" : null, riderName: null, mine: mine === slot, asking: false }) };
    // the board: where it is, and where it is being carried to
    const b = { x: 0, y: 0, z: 0, to: null as null | { x: number; y: number; z: number }, set: {} as Record<string, number> };
    const say = (p: { x: number; y: number; z: number }) => game.hear(`p:${Math.round((p.x + HUB.x) * 10)}:${Math.round((p.y + HUB.y) * 10)}:${Math.round((p.z + HUB.z) * 10)}`);
    const game: ReturnType<typeof makeGame> = makeGame({
        world, slopes: [{ id: "thaw", index: 2, name: "FIRST THAW", at: placeOf(thaw), course: readCourse(thaw, bare.thaw), bend: STRAIGHT, pace: [], times: RACE_MEDALS, homes: [], ghosts: "", free: true }], slots: SLOTS, mounts, veil, veilTiming: { closeMs: 0, holdMs: 0, openMs: 0 }, maps, travel, storage: { read: (k: string) => saved.get(k) ?? null, write: (k: string, v: unknown) => { saved.set(k, JSON.parse(JSON.stringify(v))); return true; } }, settings: () => ({ steady: false, body: 0, music: false }),
        tell(m: string, v: number) { told.push([m, v]); if (m === "Practice:dim") dims.push({ on: v > 0, at: time.clock }); const [, what] = m.split(":"); if (m.startsWith("Ride")) b.set[what] = v; if (what === "where") later(25, () => game.hear("where:1:1")); if (what === "goto") b.to = { x: b.set.x - HUB.x, y: b.set.y - HUB.y - 1.6, z: b.set.z - HUB.z }; }, words: KEYS, me: () => "u0", myName: () => "Rider 0", nameOf: () => "Rider 0", turn: () => 0, setGear() {}, ranked() {}, shout: (m: object) => void shouts.push(m as Record<string, unknown>), podium: { spot: (n: number) => { steps.push(n); return { x: 0, y: 0, z: 0, yaw: 0 }; }, show() {} },
    } as unknown as Wiring);
    const flush = async () => { for (let k = 0; k < 6; k++) await new Promise(d => setImmediate(d)); };
    async function run(ms: number, each?: () => void) {
        for (const end = time.clock + ms; time.clock < end;) {
            time.clock += 20; for (;;) { const k = time.due.findIndex(d => d.at <= time.clock); if (k < 0) break; const [d] = time.due.splice(k, 1); d.go(); } await flush();
            if (time.clock % 100) continue;
            if (b.to) { const w = b.to, d = Math.hypot(w.x - b.x, w.y - b.y, w.z - b.z), go = Math.min(1, Math.max(2, Math.min(55, d * 3)) / 10 / Math.max(d, .01)); b.x += (w.x - b.x) * go; b.y += (w.y - b.y) * go; b.z += (w.z - b.z) * go; game.hear("s:300:0:3"); say(b); if (b.to === w && d < 1.2 && !lost.yes) { b.to = null; game.hear("there:1"); } }
            each?.(); game.tick();
        }
    }
    const until = async (ok: () => boolean, most = 15_000) => { for (let t = 0; t < most && !ok(); t += 100) await run(100); assert.ok(ok(), `${game.phase()} ${game.practice.stage()}\n${log.slice(-8).join("\n")}`); };
    /** down the run, over the edge and onto the hill: 17 m/s and 2.3 s of air. What happens on the way is the test's */
    async function down(land: string, off = 0, during?: (z: number, air: number) => void) {
        const p = P.PLACES[0]; let z = P.LINE, air = -1, jumped = false; Object.assign(b, { x: p.x + off, y: p.y, z }); const seen: string[] = [];
        while (air < 2.3) {
            await run(100, () => { z += 1.7; if (z > P.LIP) { if (air < 0) air = 0; air += .1; } if (air > 0 && !jumped) { jumped = true; game.hear("jump:100"); } b.z = z; b.x += (steered.turn ?? 0) * .6; b.y = air < 0 ? P.runAt(z) + .85 : 2.85 + 8.5 * air - 5.9 * air * air; game.hear(`s:170:0:${air < 0 ? 0 : 1}`); say(b); during?.(z, air); }); const w = plain(text.get("HudTrick") ?? ""); if (w && w !== seen.at(-1)) seen.push(w);
        }
        game.hear(`land:${land}`); return seen;
    }
    return { game, run, until, down, text, log, told, shouts, shown, saved, steps, stood, veils, dims, lost, board: b, time, steer: () => steered, riding: () => mine, mounts };
}
test("a stay on the ramp: pick, go, one good and one bad try, back at the top each time, and out at the hut; nothing of it counts", { timeout: 60_000 }, () => ramp(async r => {
    const before = JSON.stringify(r.game.progress); void r.game.practise(); await r.until(() => r.game.practice.stage() === "pad"); assert.equal(r.shown.get("PracticeBoard"), true); assert.match(plain(r.text.get("PracticeHow")!), /^1 {2}JUMP/); assert.ok(r.told.some(([m, v]) => m.endsWith(":gap") && v === P.GAP));
    r.game.practice.choose(3); assert.match(plain(r.text.get("PracticeHow")!), /4 {2}BACKFLIP/); r.game.practice.choose(0); await r.run(300);
    r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); assert.equal(r.game.practice.stage(), "run"); assert.equal(r.game.phase(), "ride");
    const said = await r.down("0:0:2303", .6); assert.ok(said.some(s => s.startsWith("HOLD")) && said.includes("LET GO!"), said.join(" | ")); assert.ok(Math.abs(r.board.x - P.PLACES[0].x) < .45, `kept to its lane: ${r.board.x}`);
    await r.run(200); assert.equal(plain(r.text.get("HudTrick")!), "JUMP!"); assert.equal(r.steer().moveY, -1, "it brakes by itself"); const from = r.time.clock, veils = r.veils.length; assert.equal(r.dims.length, 0, "bright while the verdict comes");
    await r.until(() => r.game.practice.stage() === "back"); await r.run(1200); assert.equal(r.dims.length, 1); assert.ok(r.dims[0].on); assert.equal(plain(r.text.get("HudTrick")!), "JUMP!", "the verdict stays on the dimmed picture");
    await r.until(() => r.game.practice.stage() === "pad"); const back = r.time.clock - from; assert.ok(back < 6500, `back at the start after ${back} ms`); assert.equal(r.veils.length, veils, "the dark veil is not used"); assert.deepEqual(r.dims.map(d => d.on), [true, false]); const dim = r.dims[1].at - r.dims[0].at; assert.ok(dim < 4500, `dim for ${dim} ms`); console.log(`# way back ${back} ms after the verdict, dimmed ${dim} ms`);
    assert.ok(Math.hypot(r.board.x - P.PLACES[0].x, r.board.z - P.LINE) < 1.5); assert.deepEqual((r.saved.get(P.SAVE) as { done: string[] }).done, ["jump"]); assert.match(plain(r.text.get("PracticeHow")!), /2 {2}TURN RIGHT/, "the next one is offered"); assert.match(plain(r.text.get("PracticeHow")!), /Jump done/);
    // the hill turned with the flight, and is straight again for the next one
    const hills = r.told.filter(([m]) => m.endsWith(":hill")).map(([, v]) => v); assert.ok(hills.includes(P.TURN)); assert.equal(hills.at(-1), 0);
    await r.run(400); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:2302"); await r.run(200); assert.equal(plain(r.text.get("HudTrick")!), "NO TURN YET"); await r.until(() => r.game.practice.stage() === "pad"); assert.match(plain(r.text.get("PracticeHow")!), /2 {2}TURN RIGHT[^]*Last try: no turn yet/);
    r.mounts.dismount(); await r.until(() => r.game.phase() === "hut"); assert.equal(r.shown.get("PracticeBoard"), false); assert.equal(r.shouts.filter(m => m.tag === P.TAG).at(-1)!.place, -1);
    assert.equal(JSON.stringify(r.game.progress), before, "no points, no records, no career");
}));
async function carried(r: Awaited<ReturnType<typeof make>>) { void r.game.practise(); await r.until(() => r.game.practice.stage() === "pad"); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:2303"); await r.until(() => r.game.practice.stage() === "back"); await r.run(500); assert.deepEqual(r.dims.map(d => d.on), [true]); }
test("nobody stays in the dim: jumped off on the way back", { timeout: 60_000 }, () => ramp(async r => { await carried(r); r.mounts.dismount(); await r.until(() => r.game.phase() === "hut"); assert.equal(r.dims.at(-1)!.on, false); assert.equal(r.shown.get("PracticeBoard"), false); }));
test("nobody stays in the dim: the board never arrives", { timeout: 60_000 }, () => ramp(async r => { r.lost.yes = true; await carried(r); await r.run(10_000); assert.equal(r.dims.at(-1)!.on, false); assert.ok(r.dims.at(-1)!.at - r.dims[0].at < 9000); }));
test("a fall in the air: a word, the dim, and the next try", { timeout: 60_000 }, () => ramp(async r => {
    void r.game.practise(); await r.until(() => r.game.practice.stage() === "pad"); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:200:2300"); await r.until(() => r.game.practice.stage() === "pad"); assert.deepEqual(r.dims.map(d => d.on), [true, false]); assert.match(plain(r.text.get("PracticeHow")!), /Last try/);
}));
test("the others: a taken lane is left alone, their tricks stand at the rail and draw their streak", { timeout: 60_000 }, () => ramp(async r => {
    r.game.practice.heard("u7", { place: 0, slot: 4 }, "Mia"); r.game.practice.heard("u8", { place: 1, slot: 9 }, "Tom"); void r.game.practise(); await r.until(() => r.game.practice.stage() === "pad"); assert.equal(r.shouts.filter(m => m.tag === P.TAG).at(-1)!.place, 2);
    assert.ok(r.told.some(([m, v]) => m === "Practice:lane0" && v === 5) && r.told.some(([m, v]) => m === "Practice:lane1" && v === 10)); assert.ok(!r.told.some(([m, v]) => m === "Practice:lane2" && v > 0), "never one's own");
    r.game.practice.heard("u7", { place: 0, slot: 4, did: 3, clean: 1 }, "Mia"); assert.match(plain(r.text.get("PracticeShow")!), /BACKFLIP\nMia/); for (const bad of [{ place: 9 }, { place: "x" }, { did: 99 }, {}]) r.game.practice.heard("u9", bad as never);
}));
