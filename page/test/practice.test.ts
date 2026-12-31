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
import { CONTROLLER, KEYS } from "../src/words.ts";

const read = (f: string) => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${f}`, import.meta.url), "utf8"));
const hands = (body: P.Body) => ({ w: KEYS, body, gear: "board" as const });
/** a try that does what the lesson asks for */
function perfect({ need }: P.Lesson): P.Try {
    return { ...P.blank(), charge: 1, quality: 3, air: 4.1, spin: need.special?.spin ? 360 : need.spin ?? 0, flip: need.flip ?? 0, roll: need.roll ? 360 : 0, gripped: !!need.grab, grabs: need.grab ? [grabName("board", need.grab)] : [], did: need.toy ? [toyFor(need.toy, false).name] : need.pose ? [POSES[need.pose].name] : [], special: need.special?.name ?? "" };
}
const plain = (s: string) => s.replace(/<[^>]*>/g, "");

test("the page and the builder mean the same ramp", { skip: !existsSync(new URL("../../Assets/Alpspace/Practice/places.json", import.meta.url)) }, () => {
    const s = read("Practice/places.json"); assert.equal(P.MIDDLE, s.mid); assert.equal(P.HALF, s.half); assert.equal(P.LIP, s.lip); assert.equal(P.PLACES.length, s.places.length);
    s.places.forEach((p: { x: number; y: number; z: number }, i: number) => { assert.equal(P.PLACES[i].x, p.x); assert.ok(Math.abs(P.PLACES[i].z - p.z) < 1e-9); assert.ok(Math.abs(P.PLACES[i].y - p.y - .85) < .06, `${P.PLACES[i].y} over ${p.y}`); });
    s.boards.forEach((b: object, i: number) => assert.deepEqual(P.BOARDS[i], b)); assert.ok(Math.abs(P.runAt(s.lip) - s.lipY) < .02); assert.ok(Math.abs(P.runAt(s.start - 5) - s.padY) < .02);
    assert.ok(Math.abs(P.GATE.z - s.gate[0]) < .01 && Math.abs(P.GATE.y - s.gate[2]) < .01 && Math.abs(s.gate[1]) < .01, "the mouth lies straight ahead"); s.drops.forEach((d: object, i: number) => assert.deepEqual(P.dropAt(i), d));
});
test("nobody can reach the terrace: lanes outside the rail, neighbours clear of each other, boards out of the view down the run", () => {
    for (const p of P.PLACES) assert.ok(-21.94 - p.x > 1.23, "the tip of a ski stays clear of the timber"); for (let i = 1; i < P.PLACES.length; i++) assert.ok(P.PLACES[i - 1].x - P.PLACES[i].x >= 2 * .92);
    for (const [i, p] of P.PLACES.entries()) {
        const b = P.boardOf(i), away = Math.abs(Math.atan2(b.x - p.x, b.z - p.z)) * 180 / Math.PI, far = Math.hypot(b.x - p.x, b.z - p.z, b.y - p.y - .7); assert.ok(away > 35 && away < 60, `${away} degrees to the side`);
        assert.ok(Math.atan(.198 / far) * 180 / Math.PI > 2.9, "a line of the list is about three degrees high");
        const quick = P.wayBack(p); assert.deepEqual(quick.at(-1)!.at, p); assert.deepEqual(quick.map(l => !!l.dim), [true, true, false]); assert.ok(quick.at(-2)!.at.z < -86.5 && Math.abs(quick.at(-2)!.at.y - p.y) < .3, "straight out of the cave");
    }
});
/** the tunnel's middle line, as the graph follows it: a point every `step` metres, how fast the wind blows there */
const WAY = read("Practice/places.json").way as { step: number; first: number; end: number; stop: number; knots: [number, number, number, number, number][] };
const wayAt = (s: number) => { const q = Math.max(0, Math.min(WAY.knots.length - 1.001, (s - WAY.first) / WAY.step)), i = Math.floor(q), a = WAY.knots[i], b = WAY.knots[i + 1]; return a.map((v, k) => v + (b[k] - v) * (q - i)) as typeof a; };
test("the tunnel: straight on from the landing, no bend tighter than a board holds, out behind the start", () => {
    const start = wayAt(WAY.first), mouth = wayAt(0), end = wayAt(WAY.stop); for (const p of [start, mouth]) assert.ok(Math.abs(p[0] - P.MIDDLE) < .6, "straight on from the landing"); assert.ok(Math.abs(mouth[2] - P.GATE.z) < .8 && Math.abs(mouth[1] - P.GATE.y) < .6);
    assert.ok(Math.abs(end[2] - P.LINE) < .3 && Math.abs(end[0] - P.MIDDLE) < .01, JSON.stringify(end)); assert.ok(wayAt(WAY.end)[2] < P.LINE - 3, "it lets go behind the line"); let top = 0, tight = 999;
    for (let s = 0; s < WAY.stop - 16; s += 4) { const [a, b, c] = [wayAt(s), wayAt(s + 8), wayAt(s + 16)], d = [0, 1, 2].map(k => (b[k] - a[k]) / 8), e = [0, 1, 2].map(k => (c[k] - b[k]) / 8); assert.ok(Math.abs(Math.hypot(...d) - 1) < .06, `${Math.hypot(...d)} at ${s}`); top = Math.max(top, a[3]); tight = Math.min(tight, 8 / Math.max(1e-6, Math.hypot(e[0] - d[0], e[1] - d[1], e[2] - d[2]))); }
    assert.ok(top > 50 && top < 60, `${top} m/s`); assert.ok(tight > 30, `${tight} m`);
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
test("nothing is said on the run: the board at the start says when to jump, on every device", () => {
    const jump = P.LESSONS[0]; for (const w of [KEYS, CONTROLLER]) for (const body of (w === KEYS ? [0] : [0, 1, 2]) as (0 | 1 | 2)[]) {
        const how = plain(P.howText(jump, 1, { w, body, gear: "board" }, false, "")); assert.match(how, body === 2 ? /blue edge/ : /blue marks.*edge/, how); if (!body) assert.ok(how.includes(`Hold ${w.jump} `), how);
    }
});
test("what is kept is only what is known", () => {
    assert.deepEqual(P.readSaved(null), { done: [], at: "jump" }); assert.deepEqual(P.readSaved({ done: ["jump", "nonsense", 3, "jump"], at: "x", easy: true }), { done: ["jump"], at: "jump" });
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
    const text = new Map<string, string>(), log: string[] = [], told: [string, number][] = [], shouts: Record<string, unknown>[] = [], shown = new Map<string, boolean>(), saved = new Map<string, unknown>(), steps: number[] = [], homes: { x: number; y: number; z: number }[] = []; let mine: number | null = null, steered: typeof still = still; const veils: number[] = [], dims: { on: boolean; at: number }[] = [], lost = { yes: false }, kept: { x: number | null } = { x: null }, out: { flow: number; hold: number; at: number }[] = [];
    const place = () => ({ ready: () => true, drop() {}, progress: () => 1, load: () => Promise.resolve(true) }), maps = Object.fromEntries(["hut", "village", "ember", "thaw", "city", "rails", "wave", "abyss", "fair", "dragon", "moon"].map(n => [n, place()])), stood: { x: number; z: number }[] = [];
    const world = { get: () => ({}), has: () => true, say(k: string, v: string) { if (text.get(k) === v) return; text.set(k, v); if (v) log.push(`${k}: ${plain(v)}`); }, sound() {}, show(n: string, on: boolean) { shown.set(n, on); }, place: async (n: string, at: { x: number; y: number; z: number }) => void (n.startsWith("Home") && homes.push(at)), teleport: async (at: { x: number; z: number }) => void stood.push(at), buzz() {}, music() {}, pinHands: async () => {} };
    const veil = { carry: async (_: unknown, move: () => Promise<void>) => { const from = time.clock; await wait(200); await move(); await wait(200); veils.push(time.clock - from); } };
    const travel = makeTravel({ maps: maps as never, distant() {}, tell() {}, say: world.say, tips: ["A tip"], teleport: async at => void stood.push(at), wait, carry: move => veil.carry(null, move) }, false);
    const mounts = { ride(slot: number) { later(100, () => { mine = slot; }); }, dismount() { if (mine === null) return; mine = null; void game.left(); }, steer(s: typeof still) { steered = s; }, riding: () => mine, view: (slot: number) => ({ mount: slot, ride: 0, rider: mine === slot ? "u0" : null, riderName: null, mine: mine === slot, asking: false }) };
    // the board: where it is, and where it is being carried to
    const b = { x: 0, y: 0, z: 0, to: null as null | { x: number; y: number; z: number }, s: null as null | number, down: false, out: false, side: P.PLACES[0].x - P.MIDDLE, v: 0, set: {} as Record<string, number> };
    const say = (p: { x: number; y: number; z: number }) => game.hear(`p:${Math.round((p.x + HUB.x) * 10)}:${Math.round((p.y + HUB.y) * 10)}:${Math.round((p.z + HUB.z) * 10)}`);
    const game: ReturnType<typeof makeGame> = makeGame({
        world, slopes: [{ id: "thaw", index: 2, name: "FIRST THAW", at: placeOf(thaw), course: readCourse(thaw, bare.thaw), bend: STRAIGHT, pace: [], times: RACE_MEDALS, homes: [], ghosts: "", free: true }], slots: SLOTS, mounts, veil, veilTiming: { closeMs: 0, holdMs: 0, openMs: 0 }, maps, travel, storage: { read: (k: string) => saved.get(k) ?? null, write: (k: string, v: unknown) => { saved.set(k, JSON.parse(JSON.stringify(v))); return true; } }, settings: () => ({ steady: false, body: 0, music: false }),
        tell(m: string, v: number) { told.push([m, v]); if (m === "Practice:dim") dims.push({ on: v > 0, at: time.clock }); const [, what] = m.split(":"); if (m.startsWith("Ride")) b.set[what] = v; if (what === "where") later(25, () => game.hear("where:1:1")); if (what === "goto") { b.s = null; b.down = b.out = false; } if (what === "goto") b.to = { x: b.set.x - HUB.x, y: b.set.y - HUB.y - 1.6, z: b.set.z - HUB.z }; }, words: KEYS, me: () => "u0", myName: () => "Rider 0", nameOf: () => "Rider 0", turn: () => 0, setGear() {}, ranked() {}, shout: (m: object) => void shouts.push(m as Record<string, unknown>), podium: { spot: (n: number) => { steps.push(n); return { x: 0, y: 0, z: 0, yaw: 0 }; }, show() {} },
    } as unknown as Wiring);
    const flush = async () => { for (let k = 0; k < 6; k++) await new Promise(d => setImmediate(d)); };
    async function run(ms: number, each?: () => void) {
        for (const end = time.clock + ms; time.clock < end;) {
            time.clock += 20; for (;;) { const k = time.due.findIndex(d => d.at <= time.clock); if (k < 0) break; const [d] = time.due.splice(k, 1); d.go(); } await flush();
            if (time.clock % 100) continue;
            if (b.to) { const w = b.to, d = Math.hypot(w.x - b.x, w.y - b.y, w.z - b.z), go = Math.min(1, Math.max(2, Math.min(b.set.haste ?? 55, d * 3)) / 10 / Math.max(d, .01)); b.x += (w.x - b.x) * go; b.y += (w.y - b.y) * go; b.z += (w.z - b.z) * go; game.hear("s:300:0:3"); say(b); if (b.to === w && d < (b.set.flow > .5 ? 1.7 : 1.2) && !lost.yes) { b.to = null; out.push({ flow: b.set.flow ?? 0, hold: b.set.hold ?? 0, at: time.clock }); game.hear("there:1"); } }
            if (b.down) { b.z += 1.6; b.y = P.GATE.y + .9 + (P.GATE.z - b.z) * .45; game.hear("s:160:0:0"); say(b); if (b.z > P.GATE.z - 1) { b.down = false; b.s = 0; b.v = 18; game.hear("in:0"); } }
            else if (b.s !== null) { // up the tunnel, as RideGraph.cs InTunnel does it
                const rolls = b.set.flow > .5, want = Math.min(wayAt(b.s)[3], Math.sqrt((rolls ? b.set.flow : 4.5) ** 2 + 24 * Math.max(0, WAY.end - 9 - b.s))); b.v += Math.max(-1.4, Math.min(5, want - b.v)); b.s = Math.min(WAY.end + .1, b.s + b.v / 10); const p = wayAt(b.s); b.x = p[0] + b.side; b.y = p[1] + .9; b.z = p[2]; game.hear(`s:${Math.round(b.v * 10)}:0:0`); say(b);
                if (b.s > WAY.end) { b.s = null; b.out = true; out.push({ flow: b.set.flow ?? 0, hold: b.set.hold ?? 0, at: time.clock }); game.hear("there:0"); }
            } else if (b.out && b.set.hold > .5) { b.z = Math.min(P.LINE, b.z + .5); game.hear(`s:${b.z < P.LINE ? 50 : 0}:0:0`); say(b); if (b.z >= P.LINE) b.out = false; }
            each?.(); game.tick();
        }
    }
    const until = async (ok: () => boolean, most = 15_000) => { for (let t = 0; t < most && !ok(); t += 100) await run(100); assert.ok(ok(), `${game.phase()} ${game.practice.stage()}\n${log.slice(-8).join("\n")}`); };
    /** down the run, over the edge and onto the hill: 17 m/s and 4.1 s of air, and there it rides on by itself. What happens on the way is the test's */
    async function down(land: string, off = 0, during?: (z: number, air: number) => void, from?: number, stop?: () => boolean) {
        const p = { ...P.PLACES[0], x: P.MIDDLE + b.side }; b.out = false; let z = from ?? P.LINE, air = -1, jumped = false; Object.assign(b, { x: p.x + off, y: p.y, z }); const seen: string[] = [];
        while (air < 4.1 && !stop?.()) {
            await run(100, () => { z += 1.7; if (z > P.LIP) { if (air < 0) air = 0; air += .1; } if (air > 0 && !jumped) { jumped = true; game.hear("jump:100"); } if (air > 0) { kept.x ??= b.x; b.z = z = P.LIP + 21 * air; } else { b.z = z; b.x += (steered.turn ?? 0) * .6; } b.y = air < 0 ? P.runAt(z) + .85 : 8.85 + 12 * air - 4.2 * air * air; game.hear(`s:170:0:${air < 0 ? 0 : 1}`); say(b); during?.(z, air); }); const w = plain(text.get("HudTrick") ?? ""); if (w && w !== seen.at(-1)) seen.push(w);
        }
        if (!stop?.()) { game.hear(`land:${land}`); b.down = true; } return seen;
    }
    return { homes, kept, out, game, run, until, down, text, log, told, shouts, shown, saved, steps, stood, veils, dims, lost, board: b, time, steer: () => steered, riding: () => mine, mounts };
}
test("a stay on the ramp: pick, go, one good and one bad try, back at the top each time, and out at the hut; nothing of it counts", { timeout: 60_000 }, () => ramp(async r => {
    const before = JSON.stringify(r.game.progress); await up(r); assert.equal(r.shown.get("PracticeBoard"), true); assert.match(plain(r.text.get("PracticeHow")!), /^1 {2}JUMP/); assert.ok(r.told.some(([m, v]) => m.endsWith(":gap") && v === P.GAP));
    r.game.practice.choose(3); assert.match(plain(r.text.get("PracticeHow")!), /4 {2}BACKFLIP/); r.game.practice.choose(0); await r.run(300);
    r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); assert.equal(r.game.practice.stage(), "run"); assert.equal(r.game.phase(), "ride");
    const said = await r.down("0:0:4103", .6); assert.deepEqual(said, [], "no words between the start and the landing"); assert.ok(Math.abs(r.kept.x! - P.PLACES[0].x - .6) < .01, `nobody steers it: ${r.kept.x}`);
    await r.run(200); assert.equal(plain(r.text.get("HudTrick")!), "JUMP!"); assert.deepEqual([r.steer().turn, r.steer().moveY], [0, 0], "it rolls on by itself"); const from = r.time.clock, veils = r.veils.length;
    await r.until(() => r.game.practice.stage() === "back"); assert.ok(r.game.practice.inTunnel()); await quiet(r, () => r.game.practice.stage() === "pad"); const back = r.time.clock - from; assert.ok(back < 19_000, `back at the start after ${back} ms`); assert.equal(r.veils.length, veils, "the dark veil is not used"); assert.equal(r.dims.length, 0, "nothing dims: one sees the whole way"); console.log(`# way back ${back} ms after the verdict`); await r.run(1500);
    assert.ok(Math.hypot(r.board.x - P.PLACES[0].x, r.board.z - P.LINE) < 1.5); assert.deepEqual((r.saved.get(P.SAVE) as { done: string[] }).done, ["jump"]); assert.match(plain(r.text.get("PracticeHow")!), /2 {2}TURN RIGHT/, "the next one is offered"); assert.match(plain(r.text.get("PracticeHow")!), /Jump done/);
    assert.ok(!r.told.some(([m, v]) => /:(ease|x|goto|tunnel)$/.test(m) || (m.endsWith(":hill") && v !== 0)), "nothing carries or turns it"); assert.equal(r.text.get("HudTrick") ?? "", "", "nothing in front of the eyes at the start: it stands on the board");
    await r.run(400); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:4102"); await r.run(200); assert.equal(plain(r.text.get("HudTrick")!), "NO TURN YET"); await r.until(() => r.game.practice.stage() === "pad", 25_000); assert.match(plain(r.text.get("PracticeHow")!), /2 {2}TURN RIGHT[^]*Last try: no turn yet/);
    r.mounts.dismount(); await r.until(() => r.game.phase() === "hut"); assert.equal(r.shown.get("PracticeBoard"), false); assert.equal(r.shouts.filter(m => m.tag === P.TAG).at(-1)!.place, -1);
    assert.equal(JSON.stringify(r.game.progress), before, "no points, no records, no career");
}));
/** off the terrace, down the landing, through the tunnel and up to the start for the first time */
async function up(r: Awaited<ReturnType<typeof make>>) { void r.game.practise(); await r.until(() => r.game.phase() === "ride", 45_000); Object.assign(r.board, P.dropAt(0)); r.board.down = true; await r.until(() => r.game.practice.stage() === "pad", 45_000); await r.run(1500); r.dims.length = 0; r.out.length = 0; }
/** nothing stands in front of the eyes all the way up */
async function quiet(r: Awaited<ReturnType<typeof make>>, ok: () => boolean) { await r.run(100); for (let k = 0; k < 200 && !ok(); k++) { for (const n of ["HudTrick", "HudSub", "HudCount", "HudTop"]) assert.equal(r.text.get(n) ?? "", "", `${n}: ${r.text.get(n)}`); await r.run(100); } assert.ok(ok()); }
async function carried(r: Awaited<ReturnType<typeof make>>) { await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:4103"); await r.until(() => r.game.practice.inTunnel()); await r.run(3000); r.game.intents({ ...still, exit: true }); await r.run(100); r.game.intents(still); await r.run(300); assert.deepEqual(r.dims.map(d => d.on), [true]); }
test("nobody stays in the dim: jumped off on the way back", { timeout: 60_000 }, () => ramp(async r => { await carried(r); r.mounts.dismount(); await r.until(() => r.game.phase() === "hut"); assert.equal(r.dims.at(-1)!.on, false); assert.equal(r.shown.get("PracticeBoard"), false); }));
test("nobody stays in the dim: the board never arrives", { timeout: 60_000 }, () => ramp(async r => { r.lost.yes = true; await carried(r); await r.run(10_000); assert.equal(r.dims.at(-1)!.on, false); assert.ok(r.dims.at(-1)!.at - r.dims[0].at < 9000); }));
test("a fall in the air: a word, the dim, and the next try", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:200:4100"); await r.until(() => r.game.practice.stage() === "pad", 25_000); assert.ok(r.dims.length === 0 || !r.dims.at(-1)!.on); assert.match(plain(r.text.get("PracticeHow")!), /Last try/);
}));
test("the others: a taken lane is left alone, their tricks stand at the rail and draw their streak", { timeout: 60_000 }, () => ramp(async r => {
    r.game.practice.heard("u7", { place: 0, slot: 4 }, "Mia"); r.game.practice.heard("u8", { place: 1, slot: 9 }, "Tom"); r.board.side = P.PLACES[2].x - P.MIDDLE; await up(r); assert.equal(r.shouts.filter(m => m.tag === P.TAG).at(-1)!.place, 2);
    assert.ok(r.told.some(([m, v]) => m === "Practice:lane0" && v === 5) && r.told.some(([m, v]) => m === "Practice:lane1" && v === 10)); assert.ok(!r.told.some(([m, v]) => m === "Practice:lane2" && v > 0), "never one's own");
    r.game.practice.heard("u7", { place: 0, slot: 4, did: 3, clean: 1 }, "Mia"); assert.match(plain(r.text.get("PracticeShow")!), /BACKFLIP\nMia/); for (const bad of [{ place: 9 }, { place: "x" }, { did: 99 }, {}]) r.game.practice.heard("u9", bad as never);
}));
const press = { ...still, jump: true }, leave = { ...still, exit: true };
/** from the hut to the first run, over the edge and down again */
async function landed(r: Awaited<ReturnType<typeof make>>) { await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:4103"); }
test("the jump button in the tunnel: out of the cave without a stop and straight into the next run, and it is no jump until the marks", { timeout: 60_000 }, () => ramp(async r => {
    await landed(r); const n = r.out.length; await r.until(() => r.game.practice.inTunnel()); await r.run(4000); r.game.intents(press); await quiet(r, () => r.out.length === n + 1); const { flow, hold, at } = r.out[n]; assert.equal(flow, P.ROLL); assert.equal(hold, 0, "nothing holds the board"); await r.until(() => r.game.practice.stage() === "run"); assert.ok(r.time.clock - at < 250, `${r.time.clock - at} ms until the run counts`); assert.equal(r.game.phase(), "ride"); assert.equal(r.dims.length, 0); assert.equal(r.steer().jump, false, "held since the tunnel");
    const jumps: [number, boolean][] = []; await r.down("0:360:4103", 0, z => jumps.push([z, r.steer().jump]), P.LINE + 1);  assert.ok(jumps.filter(([z]) => z < P.LIP - P.MARKS - 6).every(([, on]) => !on)); assert.ok(jumps.some(([z, on]) => z > P.LIP - P.MARKS && z < P.LIP && on), "held up to the marks it is the jump"); await r.until(() => r.game.practice.stage() !== "run");
    // not pressed: it stands at the start
    r.game.intents(still); await r.until(() => r.out.length === n + 2, 25_000); assert.equal(r.out[n + 1].flow, 0); assert.equal(r.out[n + 1].hold, 1); await r.until(() => r.game.practice.stage() === "pad"); await r.run(1500); assert.equal(r.game.practice.stage(), "pad");
}));
test("held since before the gate counts, too; tapped it is no hop on the way down", { timeout: 60_000 }, () => ramp(async r => {
    await landed(r); const n = r.out.length; r.game.intents(press); await r.until(() => r.out.length === n + 1, 25_000); assert.equal(r.out[n].flow, P.ROLL); await r.until(() => r.game.practice.stage() === "run"); r.game.intents(still); await r.run(100); assert.equal(r.steer().jump, false); r.game.intents(press); await r.run(100); assert.equal(r.steer().jump, true, "a new press is a jump again");
}));
test("the leave button: under way straight to the top, in the tunnel as well, and at the top it asks", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); const { clock } = r.time; r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.run(400); Object.assign(r.board, { x: P.PLACES[0].x, y: 14, z: 0 });
    r.game.intents(leave); await r.run(100); r.game.intents(still); assert.equal(r.game.practice.stage(), "back"); assert.equal(r.dims.length, 1); assert.ok(r.dims[0].on); await r.until(() => r.game.practice.stage() === "pad"); assert.ok(r.time.clock - clock < 7000, `${r.time.clock - clock}`); assert.equal(r.riding() !== null, true); assert.equal(r.dims.at(-1)!.on, false);
    r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); await r.down("0:0:4103"); await r.until(() => r.game.practice.inTunnel()); await r.run(4000); assert.equal(r.dims.length, 2); r.game.intents(leave); await r.run(100); r.game.intents(still); const from = r.time.clock; await r.until(() => r.game.practice.stage() === "pad"); assert.ok(r.time.clock - from < 6500); assert.equal(r.out.at(-1)!.flow, 0, "it stops there");
    await r.run(500); r.game.intents(leave); await r.run(100); r.game.intents(still); assert.match(plain(r.text.get("HudTrick")!), /BACK TO THE HUT/); assert.notEqual(r.riding(), null); r.game.intents(leave); await r.run(100); r.game.intents(still); assert.equal(r.game.practice.stage(), "pad", "no: it stays"); r.game.intents(leave); await r.run(100); r.game.intents(still); await r.run(100); r.game.intents(press); await r.until(() => r.game.phase() === "hut");
}));
test("in from the terrace: a board on the landing right away, down into the gate and up the tunnel, no sign and no veil in between", { timeout: 60_000 }, () => ramp(async r => {
    const seen: string[] = []; void r.game.practise(); await r.until(() => { seen.push(r.game.practice.stage()); return r.game.phase() === "ride"; }); assert.ok(!seen.includes("pad"), "never the start first"); const on = r.homes[0], at = placeOf(thaw), d = P.dropAt(0); assert.ok(Math.hypot(on.x - d.x - at.x, on.z - d.z - at.z) < .1, JSON.stringify(on)); assert.ok(d.z < P.GATE.z - 60);
    assert.equal(r.told.filter(([m]) => m.endsWith(":hold")).at(-1)![1], 0); assert.ok(Math.abs(r.told.filter(([m]) => m.endsWith(":atz")).at(-1)![1] - (at.z + P.PLACES[0].z - 27)) < .1, "held at the top it stands there, and does not roll off to where it began"); const veils = r.veils.length;
    r.game.intents({ ...still, turn: .7 }); await r.run(100); assert.equal(r.steer().turn, .7, "the stick is the rider's"); r.game.intents(still); Object.assign(r.board, d); r.board.down = true; await quiet(r, () => r.game.practice.stage() === "pad");
    assert.equal(r.dims.length, 0); assert.equal(r.veils.length, veils); await r.run(1500); assert.ok(Math.hypot(r.board.x - P.PLACES[0].x, r.board.z - P.LINE) < 1.5); assert.equal(r.shown.get("PracticeBoard"), true);
}));
test("the stick is the rider's own everywhere: on the run, in the air, on the landing and in the tunnel, and the lane one comes out in is one's own", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); const same = (turn: number) => { r.game.intents({ ...still, turn }); assert.equal(r.steer().turn, turn, `${r.game.practice.stage()} ${r.board.z}`); };
    await r.down("0:0:4103", 0, z => same(z > P.LIP - 10 ? -.6 : .8)); await r.until(() => { same(-1); return r.game.practice.inTunnel(); }); r.board.side = P.PLACES[3].x - P.MIDDLE; for (const turn of [1, -.4, 0, .9]) { same(turn); await r.run(700); assert.equal(r.steer().turn, turn); } r.game.intents(still);
    r.game.intents({ ...still, action: true }); assert.equal(r.steer().action, false, "no boost is burnt in there"); r.game.intents(still); await r.until(() => r.game.practice.stage() === "pad", 25_000); assert.equal(r.shouts.filter(m => m.tag === P.TAG).at(-1)!.place, 3);
}));
test("whoever falls out of the tunnel is taken to the start", { timeout: 60_000 }, () => ramp(async r => { await landed(r); await r.until(() => r.game.practice.inTunnel()); await r.run(2000); r.board.s = null; r.game.hear("there:1"); await r.run(100); await r.until(() => r.game.practice.stage() === "pad", 25_000); assert.ok(Math.hypot(r.board.x - P.PLACES[0].x, r.board.z - P.LINE) < 1.5); }));
test("over to the terrace: the shoulder beside the run is no fall, and the snow beside the hut is home as well", { timeout: 60_000 }, () => ramp(async r => {
    const before = JSON.stringify(r.game.progress); await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents({ ...still, turn: 1 });
    const on = { x: -19, y: 5.5, z: -30 }; Object.assign(r.board, on); await r.run(1200, says(r, on, 0)); assert.equal(r.game.practice.stage(), "run", "still on the way"); const air = { x: -15, y: 4, z: -8 }; Object.assign(r.board, air); await r.run(300, says(r, air, 1)); assert.equal(r.game.phase(), "ride");
    const down = { x: -4, y: .8, z: -6 }; Object.assign(r.board, down); await r.run(100, says(r, down, 0)); await r.until(() => r.game.phase() === "hut"); await r.run(1500); const at = r.stood.at(-1)!; assert.ok(Math.hypot(at.x - down.x, at.z - down.z) < .6, JSON.stringify(at)); assert.equal(r.riding(), null); assert.equal(r.game.practice.stage(), "off"); assert.equal(JSON.stringify(r.game.progress), before);
}));
test("a rider who jumps over and comes down in the snow beside the hut is home: no verdict, the ride ends, even when the landing is told first", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); const air = { x: -15.5, y: 4, z: -8 }; Object.assign(r.board, air); await r.run(300, says(r, air, 1));
    const down = { x: -15.2, y: .3, z: -3.1 }; Object.assign(r.board, down); says(r, down, 1)(); r.game.hear("land:0:0:1503"); assert.notEqual(r.game.practice.stage(), "told"); await r.run(100, says(r, down, 0)); await r.until(() => r.game.phase() === "hut"); assert.equal(r.game.practice.stage(), "off");
}));
test("whoever steers off to the right in the air falls like anywhere else, and the yard behind the terrace is home too", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); const pulls = () => r.told.filter(([m]) => /^Ride\d*:pull/.test(m)).at(-1)?.[1];
    const mid = { x: -24.4, y: 9, z: -20 }; Object.assign(r.board, mid); await r.run(200, says(r, mid, 1)); const soft = pulls(); assert.ok(soft! < 9); const right = { x: -21, y: 11, z: -10 }; Object.assign(r.board, right); await r.run(200, says(r, right, 1)); assert.equal(pulls(), 9.8);
    const down = { x: -7.8, y: -.9, z: 34 }; Object.assign(r.board, down); await r.run(100, says(r, down, 0)); await r.until(() => r.game.phase() === "hut"); assert.equal(r.game.practice.stage(), "off");
}));
test("three at once: everyone drops in and gets off at a place of their own, all of it inside the terrace", () => {
    for (let i = 0; i < P.PLACES.length; i++) { const e = P.exitAt(i), d = P.dropAt(i); assert.ok(e.x > -21 && e.x < -14.5 && e.z < 10.4 && e.z > 1, JSON.stringify(e)); for (let k = 0; k < i; k++) { assert.ok(Math.hypot(e.x - P.exitAt(k).x, e.z - P.exitAt(k).z) > .6); assert.ok(Math.hypot(d.x - P.dropAt(k).x, d.z - P.dropAt(k).z) > 1.2); } }
});
/** the board says where it is and what it does (0 on the ground, 1 in the air), as its graph does */
const says = (r: Awaited<ReturnType<typeof make>>, q: { x: number; y: number; z: number }, state: number) => () => { r.game.hear(`s:120:0:${state}`); r.game.hear(`p:${Math.round((q.x + HUB.x) * 10)}:${Math.round((q.y + HUB.y) * 10)}:${Math.round((q.z + HUB.z) * 10)}`); };
test("planks end the ride: a board that comes down on the terrace leaves its rider standing there, one that flies over it does not", { timeout: 60_000 }, () => ramp(async r => {
    await up(r); await r.run(300); r.game.intents({ ...still, moveY: 1 }); await r.run(200); r.game.intents(still); assert.equal(r.game.practice.stage(), "run");
    const over = { x: -19, y: 3.4, z: 3 }; Object.assign(r.board, over); await r.run(400, says(r, over, 1)); assert.equal(r.game.phase(), "ride", "over the boards in the air is no touch");
    const on = { x: -18.6, y: 1.2, z: 5 }; Object.assign(r.board, on); await r.run(100, says(r, on, 0)); await r.until(() => r.game.phase() === "hut"); await r.run(1500);
    const at = r.stood.at(-1)!; assert.ok(Math.hypot(at.x - on.x, at.z - on.z) < .6, JSON.stringify(at)); assert.equal(r.riding(), null); assert.equal(r.game.practice.stage(), "off");
}));
