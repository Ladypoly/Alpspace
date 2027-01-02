import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { makeGame, type Mode, type Wiring } from "../src/game.ts";
import { readCall } from "../src/call.ts";
import { readBeacon, type Beacon } from "../src/heat.ts";
import { ACTS, readAct } from "../src/acts.ts";
import { GROUND, readGround } from "../src/bare.ts";
import { readShove, SLOTS } from "../src/run.ts";
import { BOARD_YAW, getOff, makeTravel } from "../src/travel.ts";
import { FIRE, readFire } from "../src/fire.ts";
import { readUber, UBER } from "../src/uber.ts";
import { CONTROLLER, KEYS } from "../src/words.ts";
import { HUB } from "../src/scene.ts";
import { readWatch } from "../src/watch.ts";
import { HIDES } from "../src/special.ts";
import { placeOf, readCourse } from "../src/slopes.ts";
import { STRAIGHT } from "../src/bend.ts";
import { ABYSS_MEDALS, CITY_MEDALS, EMBER_MEDALS, RACE_MEDALS, RAILS_MEDALS, WAVE_MEDALS } from "../src/tricks.ts";

const file = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Village/course.json", import.meta.url), "utf8")), pace = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/pace.json", import.meta.url), "utf8"));
const ember = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ember/course.json", import.meta.url), "utf8"));
const thaw = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Thaw/course.json", import.meta.url), "utf8"));
const bare = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/bare.json", import.meta.url), "utf8"));
const city = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/City/course.json", import.meta.url), "utf8"));
const [rails, wave, abyss] = ["Rails", "Wave", "Abyss"].map(n => JSON.parse(readFileSync(new URL(`../../Assets/Alpspace/${n}/course.json`, import.meta.url), "utf8")));
const slopes = [{ id: "village", index: 0, name: "VILLAGE RUN", at: placeOf({}), course: readCourse(file), bend: STRAIGHT, pace, times: RACE_MEDALS, homes: [], ghosts: "Pace" }, { id: "ember", index: 1, name: "EMBER BOWL", at: placeOf(ember), course: readCourse(ember), bend: STRAIGHT, pace, times: EMBER_MEDALS, homes: [], ghosts: "PaceE" }, { id: "thaw", index: 2, name: "FIRST THAW", at: placeOf(thaw), course: readCourse(thaw, bare.thaw), bend: STRAIGHT, pace, times: RACE_MEDALS, homes: [], ghosts: "", free: true }, { id: "city", index: 3, name: "WHITEOUT CITY", at: placeOf(city), course: readCourse(city), bend: STRAIGHT, pace, times: CITY_MEDALS, homes: [], ghosts: "PaceC" },
    { id: "rails", index: 4, name: "RUNAWAY EXPRESS", at: placeOf(rails), course: readCourse(rails), bend: STRAIGHT, pace, times: RAILS_MEDALS, homes: [], ghosts: "PaceR" }, { id: "wave", index: 5, name: "FROZEN WAVE", at: placeOf(wave), course: readCourse(wave), bend: STRAIGHT, pace, times: WAVE_MEDALS, homes: [], ghosts: "PaceW" }, { id: "abyss", index: 6, name: "BLACK ABYSS", at: placeOf(abyss), course: readCourse(abyss), bend: STRAIGHT, pace, times: ABYSS_MEDALS, homes: [], ghosts: "PaceA" }];
const courses = [file, ember, thaw, city, rails, wave, abyss];
const still = { moveX: 0, moveY: 0, turn: 0, jump: false, action: false, exit: false };

// whole games side by side on one clock: real rules, real words, real travelling; only the app underneath is made up
async function together(n: number, play: (r: Awaited<ReturnType<typeof make>>) => Promise<void>) {
    const real = { setTimeout: globalThis.setTimeout, now: performance.now };
    let clock = 1000; const due: { at: number; go: () => void }[] = [];
    globalThis.setTimeout = ((go: () => void, ms = 0) => { due.push({ at: clock + ms, go }); return 0; }) as never; performance.now = () => clock;
    try { await play(await make(n, { due, get clock() { return clock; }, set clock(v) { clock = v; } })); } finally { globalThis.setTimeout = real.setTimeout; performance.now = real.now; }
}
async function make(n: number, time: { due: { at: number; go: () => void }[]; clock: number }) {
    const riders: (number | null)[] = Array(SLOTS).fill(null), later = (ms: number, go: () => void) => { time.due.push({ at: time.clock + ms, go }); };
    const all = Array.from({ length: n }, (_, i) => {
        const text = new Map<string, string>(), words = { ...KEYS }, buzzes: number[] = [], ticks: number[] = [], log: string[] = [], sounds: string[] = [], steps: number[] = [], shown: string[][] = []; let mine: number | null = null, away = false; const steered: (typeof still)[] = [];
        const hangs = new Set<string>(), dropped: string[] = []; // hangs: files that never come, until they are dropped and asked for again
        const slow = { ms: 0, from: 0 }, place = (name: string) => { const up = () => !hangs.has(name) && time.clock >= slow.from + slow.ms; return { ready: up, drop() { dropped.push(name); hangs.delete(name); }, progress: () => (up() ? 1 : hangs.has(name) ? 0 : (time.clock - slow.from) / slow.ms), load: () => (up() ? Promise.resolve(true) : hangs.has(name) ? new Promise<boolean>(() => {}) : new Promise<boolean>(done => later(slow.from + slow.ms - time.clock, () => done(true)))) }; };
        const maps = { hut: place("hut"), village: place("village"), ember: place("ember"), thaw: place("thaw"), city: place("city"), rails: place("rails"), wave: place("wave"), abyss: place("abyss"), fair: place("fair"), dragon: place("dragon"), moon: place("moon") };
        const world = { get: () => ({}), has: () => true, say(k: string, v: string) { if (text.get(k) === v) return; text.set(k, v); if (v) log.push(`${k}: ${v}`); }, sound: (s: string) => void sounds.push(s), burn() {}, show() {}, place: async () => {}, teleport: async () => {}, buzz: (amp: number) => void buzzes.push(amp), step: (n: number) => void ticks.push(n), music() {}, pinHands: async () => {} };
        const drop = () => { if (mine === null) return; const was = mine; mine = null; later(120, () => { riders[was] = null; }); game.left(); };
        const mounts = { ride(slot: number) { later(60 + i * 7, () => { if (riders[slot] === null && !away) { riders[slot] = i; later(60, () => { mine = slot; }); } }); }, dismount: () => { const was = mine; mine = null; if (was !== null) { later(120, () => { riders[was] = null; }); void game.left(); } }, steer: (s: typeof still) => void steered.push(s), riding: () => mine, view: (slot: number) => ({ mount: slot, ride: 0, rider: riders[slot] === null ? null : `u${riders[slot]}`, riderName: null, mine: riders[slot] === i, asking: false }) };
        const wait = (ms: number) => new Promise<void>(done => later(ms, done));
        const veil = { carry: async (_: unknown, move: () => Promise<void>) => { await wait(200); await move(); await wait(200); } };
        const teleports: [{ x: number; y: number; z: number }, number][] = [];
        const car: [string, number][] = [], warned: string[] = [], warn = (text: string) => void warned.push(text); // car: what the gondolas' graphs were told
        const travel = makeTravel({ maps, distant() {}, tell: (m: string, v: number) => void car.push([m, v]), warn, say: world.say, tips: ["A tip"], teleport: async (at: { x: number; y: number; z: number }, yaw: number) => void teleports.push([at, yaw]), wait, carry: (move: () => Promise<void>) => veil.carry(null, move) } as Parameters<typeof makeTravel>[0], false);
        const boards = { own: true, far: 9000, alone: false }, saved = new Map<string, unknown>(), told: [string, number][] = [];
        const game: ReturnType<typeof makeGame> = makeGame({
            together: { now: () => time.clock, at: (ms: number) => Math.round(time.clock + ms), until: (at: number) => at - time.clock },
            warn, world, slopes, slots: SLOTS, mounts, veil, veilTiming: { closeMs: 0, holdMs: 0, openMs: 0 }, maps, travel, storage: { read: (k: string) => saved.get(k) ?? null, write: (k: string, v: unknown) => { saved.set(k, JSON.parse(JSON.stringify(v))); return true; } }, settings: () => ({ steady: false, body: false, music: false }),
            tell: (m: string, v: number) => { told.push([m, v]); if (m.endsWith(":where")) later(25, () => game.hear(`where:${boards.own ? 1 : 0}:${boards.own ? 1 : boards.far}`)); }, words, alone: () => boards.alone, me: () => `u${i}`, myName: () => `Rider ${i}`, nameOf: (uid: string) => `Rider ${uid.slice(1)}`, turn: () => i, setGear() {}, ranked() {}, podium: { spot: (n: number) => { steps.push(n); return { x: n, y: 0, z: 0, yaw: 0 }; }, show: (names: string[]) => void shown.push(names) },
            shout: (b: object) => { if (away) return; const m = JSON.stringify(b); for (let k = 0; k < n; k++) if (k !== i) later(40 + ((time.clock * 7 + k * 31 + i * 17) % 90), () => { if (!all[k].gone()) { const got = JSON.parse(m), shove = readShove(got), act = got.tag === "alp:act" && readAct(got), it = all[k].game.items; if (got.tag === "alp:sled") all[k].game.sled(`u${i}`, got); else if (got.tag === "alp:ball") it.ball(`u${i}`, got); else if (got.tag === "alp:item") it.item(`u${i}`, got); else if (got.tag === "alp:struck") it.struck(`u${i}`, got); else if (got.tag === "alp:guard") it.guarded(`u${i}`, got); else if (got.tag === GROUND) { const g = readGround(got); if (g) all[k].game.grounded(`u${i}`, g); } else if (got.tag === FIRE) { const f = readFire(got); if (f) all[k].game.fired(`u${i}`, f); } else if (got.tag === UBER) { const u = readUber(got); if (u) all[k].game.ubered(`u${i}`, u); } else if (got.tag === "alp:watch") { const m = readWatch(got); if (m) all[k].game.watched(`u${i}`, m); } else if (act) all[k].game.acted(act.id); else if (got.tag === "alp:call") all[k].game.called(`u${i}`, `Rider ${i}`, readCall(got)!); else if (shove) all[k].game.shoved(`u${i}`, shove); else all[k].game.friend(`u${i}`, `Rider ${i}`, readBeacon(got) as Beacon); } }); },
        } as unknown as Wiring);
        return { words, buzzes, ticks, hangs, dropped, travel, car, warned, lose() { const was = mine; mine = null; if (was !== null) riders[was] = null; } /* off the board, and nobody says so */, late(slot: number) { riders[slot] = i; mine = slot; } /* a board asked for long ago */, slow, boards, teleports, game, text, log, steps, shown, sounds, told, steered, mounts, saved, drop, gone: () => away, vanish() { away = true; if (mine !== null) riders[mine] = null; mine = null; } };
    });
    const flush = async () => { for (let k = 0; k < 6; k++) await new Promise(d => setImmediate(d)); };
    async function run(ms: number, each?: (i: number) => void) {
        for (const end = time.clock + ms; time.clock < end;) {
            time.clock += 20;
            for (;;) { const k = time.due.findIndex(d => d.at <= time.clock); if (k < 0) break; const [d] = time.due.splice(k, 1); d.go(); }
            await flush();
            if (time.clock % 100 === 0) for (const [i, p] of all.entries()) if (!p.gone()) { each?.(i); p.game.tick(); }
        }
    }
    const press = async (i: number, what: "jump" | "exit", ms = 100) => { all[i].game.intents({ ...still, [what]: true }); await run(ms); all[i].game.intents(still); };
    // down the race line, each at a pace of their own, and through the air where it leaps over a gap
    const at = Array(n).fill(0), down = (speed: number[], until?: (i: number) => boolean) => (i: number) => {
        const { game } = all[i]; if (game.phase() !== "ride" || until?.(i)) return; at[i] += speed[i] / 10;
        const { line, at: off = [0, 0, 0], cracks = [] } = courses[game.slope()], gap = cracks.find((c: number[][]) => at[i] >= c[0][0] && at[i] < c.at(-1)![0] && c.at(-1)![0] - c[0][0] < 30), k = line.findIndex((p: number[]) => p[2] > at[i]), p = line[k < 0 ? line.length - 1 : k]; game.hear("s:200:30:0"); game.hear(`p:${Math.round((p[0] + off[0] + HUB.x) * 10)}:${Math.round((Math.max(p[1], gap?.[0][3] ?? -1e4) + off[1] + HUB.y) * 10)}:${Math.round((Math.max(at[i], 0) + HUB.z) * 10)}`);
    };
    // on until everyone is that far
    const reach = async (phase: string, most = 30_000, who = all.map((_, i) => i)) => { for (let t = 0; t < most && !who.every(i => all[i].game.phase() === phase); t += 200) await run(200); assert.deepEqual(who.map(i => all[i].game.phase()), who.map(() => phase)); };
    // down the hill until everyone named has crossed the line
    const finish = async (speed: number[], who = all.map((_, i) => i), most = 330_000) => { const seen = new Set<number>(); for (let t = 0; t < most && seen.size < who.length; t += 200) { await run(200, down(speed)); for (const i of who) if (all[i].game.phase() === "done") seen.add(i); } assert.deepEqual([...seen].sort((a, b) => a - b), who); };
    // held for the five seconds
    const leave = (i: number) => press(i, "exit", 5300);
    return { all, run, reach, press, leave, finish, down, at, phases: () => all.map(p => p.game.phase()), restart: () => at.fill(0), riders, time };
}
// what this player was told at the hut
const news = (p: { log: string[] }) => p.log.filter(l => l.startsWith("HudNews")).join("\n");
// through a gate and into the gondola
const start = (p: { game: ReturnType<typeof makeGame> }, mode: Mode) => { p.game.pickMode(mode); p.game.boarded(); };
const everyone = (n: number, phase: string) => Array(n).fill(phase);

test("six friends race: all on boards, off together, places, one result, and all back at the hut by themselves", { timeout: 120000 }, () => together(6, async r => {
    for (const p of r.all) { start(p, 0); await r.run(300); }
    const boardedAt = r.time.clock; await r.reach("count"); assert.ok(r.time.clock - boardedAt < 17_000, `${r.time.clock - boardedAt} ms from the gondola to the start`); await r.run(300); assert.equal(new Set(r.riders.filter(x => x !== null)).size, 6);
    assert.ok(r.all[0].log.some(l => /HudTop: RACE {2}6 riders/.test(l)), r.all[0].log.slice(-6).join("\n"));
    await r.reach("ride", 9000); // nobody else can come: off they go
    r.restart(); const speed = [17, 18, 19, 20, 21, 22]; await r.run(60000, r.down(speed)); assert.match(r.all[0].text.get("HudTop")!, /6th of 6/); assert.match(r.all[5].text.get("HudTop")!, /1st of 6/);
    const help = (i: number) => r.all[i].told.filter(([m]) => m.endsWith(":assist")).map(([, v]) => v as number); assert.ok(help(0).length > 4 && Math.max(...help(0)) > .5 && Math.max(...help(0)) <= 1, `the last one is helped along: ${help(0)}`); assert.deepEqual(help(5), [], "nobody helps the leader"); assert.ok(help(0).every((v, k, a) => Math.abs(v - (a[k - 1] ?? 0)) < .13), "softly"); assert.ok(r.all[0].log.some(l => l.includes("CATCH UP")));
    await r.finish([20, 20.4, 20.8, 21.2, 21.6, 22]); assert.ok(r.phases().every(p => p === "done" || p === "watch"), "whoever is down waits for the others, in a lift chair if it takes longer");
    await r.run(9500); assert.equal(r.all[5].text.get("HudTrick"), "YOU WIN!"); assert.ok(r.all[5].game.progress.skins.includes(7) && r.all[5].log.some(l => l.includes("Moon Wolf")), "winning earns the wolf"); assert.ok(!r.all[0].game.progress.skins.includes(7)); assert.equal(r.all[0].text.get("HudTrick"), "6TH OF 6"); const board = r.all[0].text.get("HudCount")!; assert.equal((board.match(/Rider \d|You/g) ?? []).length, 6, board); assert.match(board, /1 {2}Rider 5/); assert.match(board, /1 win\b/);
    assert.match(board, /Back to the hut in \d/); await r.press(2, "jump"); await r.run(500); assert.ok(["done", "watch"].includes(r.phases()[2]), "no way to go again from here"); await r.run(12_000); assert.deepEqual(r.phases(), everyone(6, "hut")); assert.deepEqual(r.all.map(p => p.steps[0]), [6, 5, 4, 3, 2, 1]);
}));
test("a crowd in the gondola: twenty race, one who comes later takes the next one and rides at the same time", { timeout: 120000 }, () => together(21, async r => {
    const late = 20, twelve = r.all.map((_, i) => i).filter(i => i !== late); for (const i of twelve) { start(r.all[i], 0); await r.run(100); }
    await r.reach("count", 30_000, twelve); assert.ok(r.all[twelve[0]].log.some(l => /HudTop: RACE {2}20 riders/.test(l))); const boards = r.riders.filter(x => x !== null); assert.equal(new Set(boards).size, boards.length);
    await r.reach("ride", 9000, twelve); assert.deepEqual(twelve.map(i => r.all[i].game.heats.group().length), Array(20).fill(20));
    await r.run(12_000); start(r.all[late], 0); await r.reach("ride", 30_000, [late]); assert.equal(r.riders.filter(x => x !== null).length, 21);
    r.restart(); await r.finish(r.all.map((_, i) => 19 + i * .1), twelve); await r.run(6000);
    const last = r.all[twelve[0]], table = last.text.get("HudCount")!; assert.equal(last.text.get("HudTrick"), "20TH OF 20"); assert.equal((table.match(/Rider \d|You/g) ?? []).length, 7, table); assert.match(table, /\.\.\./); assert.match(table, /20 {2}You/);
}));
test("a friend with a slow line: the others wait in the gondola, see how far it is, and all get out together", { timeout: 60000 }, () => together(3, async r => {
    r.all[2].slow.ms = 40_000; r.all[2].slow.from = r.time.clock; for (const p of r.all) start(p, 0); await r.run(30_000); assert.deepEqual(r.phases(), everyone(3, "boarding"));
    const { text, log } = r.all[0]; assert.equal(text.get("Trip"), "WAITING FOR RIDER 2"); assert.match(text.get("CarLate")!, /^Still loading\nRider 2 <[^>]*>7\d%<[^>]*>$/, "nobody but who is late"); assert.match(r.all[2].text.get("CarLate")!, /You /);
    assert.equal(r.all[0].told.filter(([m]) => m === "Station:open").length, 0, "doors shut"); await r.reach("count", 25_000); await r.reach("ride", 9000); assert.equal(text.get("CarLate"), ""); assert.deepEqual(r.all.map(p => p.game.heats.group().length), [3, 3, 3]); assert.ok(!log.some(l => l.includes("on the way")));
}));
test("alone in the world every board is one's own, also where the app has no say in it", { timeout: 60000 }, () => together(1, async r => {
    r.all[0].boards.own = false; r.all[0].boards.far = 1; r.all[0].boards.alone = true; start(r.all[0], 0); await r.reach("ride", 24_000);
}));
test("nobody sits down on a board that is not theirs yet: the group waits, then all start together", { timeout: 60000 }, () => together(2, async r => {
    r.all[1].boards.own = false; for (const p of r.all) start(p, 0); await r.run(16_000); assert.deepEqual(r.phases(), ["count", "boarding"]); assert.match(r.all[0].text.get("HudCount") ?? "", /on the way|/); assert.ok(r.riders.every(x => x !== 1), "not seated");
    r.all[1].boards.own = true; await r.reach("ride", 40_000); assert.deepEqual(r.all.map(p => p.game.heats.group().length), [2, 2]);
}));
test("a rider who finds the board somewhere else altogether is put back on one, and the race goes on", { timeout: 60000 }, () => together(1, async r => {
    start(r.all[0], 0); await r.reach("ride", 24_000); await r.run(8000, r.down([20])); const { game } = r.all[0], at = r.at[0]; game.hear("there:0"); await r.run(100, r.down([20])); game.hear("there:0"); for (let i = 0; i < 4; i++) { game.hear(`p:${HUB.x * 10}:${HUB.y * 10}:${(HUB.z - 900) * 10}`); await r.run(100); }
    await r.run(300); assert.equal(game.phase(), "boarding"); await r.reach("ride", 13_000); r.at[0] = at; await r.run(4000, r.down([20])); assert.equal(game.phase(), "ride"); assert.ok(!r.all[0].log.some(l => l.includes("OUCH")));
}));
const sled = (p: { game: { laid(t: string): void; mountUp(): void } }) => { p.game.laid("lay:9:2:0:6000:-365:17500"); p.game.mountUp(); };
test("three on one sled: the second sits down behind the first, the third stands at the back, a fourth finds no place, and each gets off alone", { timeout: 60000 }, () => together(4, async r => {
    const [a, b, c, d] = r.all; sled(a); await r.reach("count", 20_000, [0]); const slot = a.game.slot(), told = (p: typeof a, m: string) => p.told.filter(([n]) => n === `Ride${slot}:${m}`).map(([, v]) => v);
    assert.equal(told(a, "gear").at(-1), 24); await r.run(3000); assert.equal(a.game.phase(), "count", "it waits for a friend"); await r.run(1200);
    b.game.behindFriend(0); await r.run(900); c.game.behindFriend(0); await r.run(1500); assert.deepEqual(r.phases().slice(0, 3), ["count", "guest", "guest"]); assert.deepEqual(told(b, "guest"), [1]); assert.deepEqual(told(c, "guest"), [2]); assert.equal(told(c, "comfort").length, 1, "the view as this one wants it"); d.game.behindFriend(0); await r.run(1500); assert.equal(told(d, "guest").length, 0, "two places, two friends"); assert.equal(d.game.phase(), "hut");
    await r.run(20_000); assert.equal(a.game.phase(), "count", "it stands until its rider wants to go"); await r.press(0, "jump"); await r.run(200); await edge(r, 0); await r.reach("ride", 1000, [0]); await r.run(9000); assert.equal(b.game.phase(), "guest"); assert.ok(a.log.some(l => l.includes("ALL ABOARD")));
    await r.press(1, "exit"); await r.run(1000); assert.equal(b.game.phase(), "guest", "one slip ends nothing"); await r.leave(1); await r.run(2500); assert.equal(b.game.phase(), "hut"); assert.deepEqual(told(b, "guest"), [1, 0]); assert.deepEqual([a.game.phase(), c.game.phase()], ["ride", "guest"], "the others ride on");
}));
test("the one who steers gets off: the friend behind is brought back too", { timeout: 60000 }, () => together(2, async r => {
    const [a, b] = r.all; sled(a); await r.reach("count", 20_000, [0]); await r.run(1200); b.game.behindFriend(0); await r.reach("guest", 4000, [1]); await r.press(0, "jump"); await r.run(200); await edge(r, 0); await r.reach("ride", 1000, [0]);
    a.drop(); await r.run(9000); assert.deepEqual(r.phases(), ["hut", "hut"]); sled(b); await r.reach("count", 20_000, [1]); await r.press(1, "jump"); await r.run(200); await edge(r, 1); await r.reach("ride", 3000, [1]);
}));
// rides over the edge of the yard, where the run begins
const edge = async (r: any, i: number, z = 30) => { r.all[i].game.hear(`p:${(HUB.x + 5) * 10}:${HUB.y * 10}:${(HUB.z + z) * 10}`); await r.run(150); };
const push = async (r: any, i: number, y = 1) => { const g = r.all[i].game; g.intents({ ...still }); await r.run(200); g.intents({ ...still, moveY: y }); await r.run(200); g.intents({ ...still }); };
test("a board laid in the snow and clicked: up on that one, at that place, still until pushed forward, and no countdown", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all, { game } = a, told = (m: string) => a.told.filter(([n]) => n === m).map(([, v]) => v);
    game.laid("took:77:1:0"); game.mountUp(); await r.run(500); assert.equal(game.phase(), "hut", "nothing lies there yet");
    game.laid('"lay:77:1:0:5000:-365:17500"'); game.intents({ ...still, moveY: 1 }); game.mountUp(); await r.reach("count", 20_000); assert.deepEqual(told("Lay:gone"), [77], "the copy makes way for the one ridden");
    const slot = game.slot(); assert.equal(told(`Ride${slot}:gear`).at(-1), 4, "skis, as laid down"); assert.equal(told(`Ride${slot}:hold`).at(-1), 1);
    await r.run(20_000); assert.equal(game.phase(), "count", "a stick still pushed from walking starts nothing"); assert.ok(!a.log.some(l => /^HudCount: .*([0-9]<|Infinity|GO)/.test(l)), "no countdown"); assert.ok(a.log.some(l => l.includes("PUSH FORWARD")));
    await push(r, 0); await edge(r, 0, 27); await r.run(5000); assert.equal(game.phase(), "count", "round the yard no clock runs"); assert.equal(told(`Ride${slot}:hold`).at(-1), 2); await edge(r, 0); await r.reach("ride", 1000); assert.equal(told(`Ride${slot}:hold`).at(-1), 0);
    a.drop(); await r.run(9000); assert.equal(game.phase(), "hut"); void game.wander(); await r.reach("count", 20_000); await r.run(20_000); assert.equal(game.phase(), "count", "the way over the edge waits for the push, too"); await push(r, 0); await edge(r, 0); await r.reach("ride", 1000);
}));
test("turning round on the free ride and riding onto wood: off the board, standing right there", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all, { game } = a, to = async (x: number, z: number, y = .94) => { game.hear(`p:${Math.round((HUB.x + x) * 10)}:${Math.round((HUB.y + y) * 10)}:${Math.round((HUB.z + z) * 10)}`); await r.run(150); };
    game.laid("lay:5:0:0:3000:-365:17500"); game.mountUp(); await r.reach("count", 20_000); await push(r, 0); await r.run(1500); game.hear("s:60:50:0"); for (const z of [14, 9, 4]) await to(3, z); assert.equal(game.phase(), "count", "snow in front of the hut is still snow");
    game.hear("s:60:50:1"); await to(3, 1.1); assert.equal(game.phase(), "count", "flying over the planks is no touch"); game.hear("s:60:50:0"); await to(3, .6); await r.run(3000); assert.equal(game.phase(), "hut"); const [at, yaw] = a.teleports.at(-1)!; assert.ok(Math.hypot(at.x - 3, at.z - .6) < .2, "where they were"); assert.ok(Math.abs(at.y - .14) < .1, "on the planks"); assert.equal(Math.abs(Math.round(yaw)), 180, "looking the way they came");
}));
test("riding into the trick ramp's tunnel on the free ride: brought back out onto the snow, once", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all, { game } = a, to = async (x: number, y: number, z: number) => { game.hear(`p:${Math.round((HUB.x + x) * 10)}:${Math.round((HUB.y + y) * 10)}:${Math.round((HUB.z + z) * 10)}`); await r.run(150); }, went = () => a.told.filter(([n]) => n === `Ride${game.slot()}:goto`).length;
    game.laid("lay:5:0:0:3000:-365:17500"); game.mountUp(); await r.reach("count", 20_000); await push(r, 0); await edge(r, 0); await r.reach("ride", 1000); game.hear("s:60:50:0"); await to(-28, -36, 78); const before = went(); assert.equal(game.phase(), "ride");
    await to(-28.3, -44, 97); await to(-27.2, -48.5, 108); assert.equal(went(), before + 1); const z = a.told.filter(([n]) => n === `Ride${game.slot()}:z`).at(-1)![1]; assert.ok(Number(z) - HUB.z > 95, "further down the mountain"); game.hear("there"); await to(-60, -58, 120); assert.equal(went(), before + 1); assert.equal(game.phase(), "ride");
}));
test("a sled laid in the snow: a friend clicks it, sits behind and rides along; the next one stands at the back, a fourth finds no place, and a sled does tricks", { timeout: 60000 }, () => together(4, async r => {
    const [a, b, c, d] = r.all; a.game.laid("lay:9:2:0:6000:-365:17500"); a.game.mountUp(); await r.reach("count", 20_000, [0]); await r.run(2500); const slot = a.game.slot();
    b.game.behindFriend(0); await r.reach("guest", 4000, [1]); assert.deepEqual(b.told.filter(([n]) => n === `Ride${slot}:guest`).map(([, v]) => v), [1]); assert.ok(a.log.some(l => l.includes("ALL ABOARD")));
    await r.run(1500); c.game.behindFriend(0); await r.run(4000); assert.equal(c.game.phase(), "guest"); d.game.behindFriend(0); await r.run(4000); assert.equal(d.game.phase(), "hut"); assert.equal(a.game.phase(), "count"); await push(r, 0); await edge(r, 0); await r.reach("ride", 1000, [0]); await r.run(3000); assert.equal(b.game.phase(), "guest");
    const g = a.game, told = (p: typeof a, m: string) => p.told.filter(([n]) => n === `Ride${slot}:${m}`).map(([, v]) => v); g.hear("s:200:50:0"); g.hear("jump:80"); g.hear("s:200:50:1"); await r.run(300); g.intents({ ...still, action: true }); await r.run(200); g.intents({ ...still }); await r.run(250); assert.deepEqual([a, b, c].map(p => told(p, "act").at(-1)), [1, 1, 1], "all three fly"); assert.ok(a.log.some(l => l.includes("SUPERMAN")));
    await r.run(1200); assert.deepEqual([a, b, c].map(p => told(p, "act").at(-1)), [0, 0, 0]); g.intents({ ...still, action: true }); await r.run(200); g.intents({ ...still }); await r.run(250); assert.equal(told(c, "act").at(-1), 2, "pressed again: another one"); await r.run(1200); g.hear("land:0:360:1802"); g.hear("s:200:50:0"); await r.run(200); assert.ok(a.log.some(l => l.includes("Frontflip + Superman + No Hands")), a.log.slice(-6).join(" | "));
    await r.run(2500); g.hear("s:200:100:0"); g.hear("s:200:100:1"); await r.run(200); g.grip(true, 0); g.intents({ ...still, action: true }); await r.run(200); g.intents({ ...still }); await r.run(250); assert.deepEqual([a, b, c].map(p => told(p, "act").at(-1)), [0, 0, 0]); assert.deepEqual([a, b, c].map(p => told(p, "uber").at(-1)), [9, 9, 9], "a special for all three, and for whoever looks on"); assert.equal(b.text.get("HudTrick"), "COFFEE TRIP");
    await r.run(1000); g.hear("land:360:0:12002"); g.hear("s:200:0:0"); g.grip(false, 0); await r.run(200); assert.deepEqual([a, b, c].map(p => told(p, "act").at(-1)), [0, 0, 0]); assert.equal(told(a, "count").at(-1), 1); assert.ok(a.log.some(l => l === "HudTrick: Coffee Trip")); await r.run(3200);
    g.grip(true, 0); g.intents({ ...still, moveY: -1 }); await r.run(1500); g.intents({ ...still }); await r.run(250); g.grip(false, 0); await r.run(300); assert.ok(a.log.some(l => l.includes("Wheelie")), "up on the tails"); await r.leave(2); await r.run(2500); assert.deepEqual([a, b, c].map(p => p.game.phase()), ["ride", "guest", "hut"]);
}));
test("what lies in the snow stays there, and what is carried over a cliff is ridden", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all, { game } = a; game.laid("lay:5:0:0:0:-365:17500"); game.laid("took:6:2:0"); void game.wander(); await r.reach("count", 20_000);
    assert.deepEqual(a.told.filter(([n]) => n === "Lay:gone").map(([, v]) => v), [6]); assert.equal(a.told.filter(([n]) => n === `Ride${game.slot()}:gear`).at(-1)![1], 24, "the sled");
}));
test("two at one gate in the same instant both get a board", { timeout: 60000 }, () => together(2, async r => { r.all[1].mounts.view = r.all[1].mounts.view; start(r.all[0], 2); start(r.all[1], 2); await r.run(20000); assert.deepEqual(r.phases(), ["ride", "ride"]); }));
test("a friend who vanishes in the race is shown as gone, and the others get their result", { timeout: 60000 }, () => together(3, async r => {
    for (const p of r.all) start(p, 0); await r.reach("ride");
    await r.run(20000, r.down([20, 21, 22])); r.all[2].vanish(); await r.run(8000, r.down([20, 21, 22])); assert.ok(r.all[0].log.some(l => l.includes("Rider 2 is out"))); await r.finish([20, 21, 22], [0, 1]); await r.run(9500); assert.equal(r.all[1].text.get("HudTrick"), "YOU WIN!"); assert.match(r.all[0].text.get("HudCount")!, /Rider 2 {2}left/);
}));
test("alone in the room the countdown is short, and a slip on the exit button ends nothing: five seconds do, with a bar, ticks and the hand", { timeout: 60000 }, () => together(1, async r => {
    const [p] = r.all, line = () => p.text.get("HudTrick")!, strokes = () => /<color=#FFD640>(\|*)</.exec(p.text.get("HudSub")!)![1].length;
    start(p, 0); await r.run(1000); p.game.goNow(); await r.reach("ride", 20_000); await r.run(5000, r.down([20]));
    p.ticks.length = p.buzzes.length = 0; await r.press(0, "exit", 300); await r.run(4000, r.down([20])); assert.equal(r.phases()[0], "ride"); assert.ok(!p.log.some(l => l.includes("BACK TO THE HUT"))); assert.deepEqual([p.ticks.length, p.buzzes.length], [0, 0], "a tap is no holding");
    p.game.intents({ ...still, exit: true }); await r.run(1100); assert.equal(line(), "BACK TO THE HUT"); assert.ok(p.text.get("HudSub")!.endsWith("4")); const few = strokes(); await r.run(3000); assert.ok(strokes() > few * 2); assert.ok(p.text.get("HudSub")!.endsWith("1")); assert.deepEqual(p.ticks, [1, 2, 3, 4]); assert.ok(p.buzzes.at(-1)! > p.buzzes[0] * 2, "the hand feels it more and more");
    p.game.intents(still); assert.notEqual(line(), "BACK TO THE HUT", "the bar is gone at once"); const quiet = p.buzzes.length; await r.run(3000); assert.equal(r.phases()[0], "ride", "let go: nothing happens"); assert.equal(p.buzzes.length, quiet);
    await r.press(0, "exit", 900); await r.press(0, "jump"); await r.run(500); assert.equal(r.phases()[0], "ride", "there is no question, so no yes");
    p.sounds.length = 0; p.game.intents({ ...still, exit: true }); await r.run(5200); assert.equal(p.buzzes.at(-1), 1, "one clear one at the end"); assert.equal(p.sounds.filter(q => q === "go").length, 1); const n = p.ticks.length; await r.run(9000); assert.equal(r.phases()[0], "hut"); assert.equal(p.ticks.length, n, "still held: not a second time"); assert.equal(p.sounds.filter(q => q === "go").length, 1); assert.notEqual(line(), "BACK TO THE HUT");
}));
test("five seconds lead back from the count, from the air and lying in the snow as well", { timeout: 60000 }, () => together(1, async r => {
    const [p] = r.all; start(p, 0); await r.run(1000); p.game.goNow(); await r.reach("count", 16_000); await r.run(600); p.game.intents({ ...still, exit: true }); await r.run(8000); p.game.intents(still); await r.reach("hut", 4000);
    for (const st of [1, 2]) { await r.run(9000); start(p, 0); await r.run(1000); p.game.goNow(); await r.reach("ride", 24_000); await r.run(2000, r.down([20])); const end = r.time.clock + 5400; p.game.intents({ ...still, exit: true }); while (r.time.clock < end) { p.game.hear(`s:100:30:${st}`); await r.run(200); } p.game.intents(still); await r.reach("hut", 4000); r.restart(); }
}));
test("with a controller a tap on B uses the item, a hold does not; the words change while one rides", { timeout: 60000 }, () => together(1, async r => {
    const plan = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/items.json", import.meta.url), "utf8")).village, hill = slopes[0] as { items?: unknown }, before = hill.items; hill.items = plan; try {
        const [p] = r.all; start(p, 0); await r.run(1000); p.game.goNow(); await r.reach("ride", 20_000); await r.run(1000, r.down([20]));
        p.game.items.give(1); assert.equal(p.text.get("HudUse"), "E"); Object.assign(p.words, CONTROLLER); p.game.device(); assert.equal(p.text.get("HudUse"), "B");
        await r.press(0, "exit", 1000); await r.run(200); assert.equal(p.game.items.holding(), 1, "held: nothing used"); p.game.hear("there"); await r.press(0, "exit", 100); assert.equal(p.game.items.holding(), null, "tapped: used"); assert.equal(r.phases()[0], "ride");
    } finally { hill.items = before; }
}));
test("someone in the hut is called to the waiting gondola, and joins it", { timeout: 60000 }, () => together(2, async r => {
    start(r.all[0], 0); await r.run(3000); assert.match(news(r.all[1]), /Rider 0: RACE/); start(r.all[1], 0); await r.run(34_000); assert.deepEqual(r.phases(), ["ride", "ride"]); assert.match(r.all[0].text.get("HudTop")!, / of 2/);
}));
test("friends on the other mountain are joined by stepping in with them, and everything there counts for that mountain", () => together(2, async r => {
    r.all[0].game.pickSlope(1); start(r.all[0], 0); await r.run(4000); assert.match(news(r.all[1]), /EMBER BOWL/);
    start(r.all[1], 0); await r.run(30_000, r.down([22, 20])); assert.deepEqual(r.phases(), everyone(2, "ride")); assert.deepEqual(r.all.map(p => p.game.slope()), [1, 1]);
    await r.finish([22, 21]); await r.run(1000);
    const p = r.all[0].game.progress; assert.ok(p.ember.race > 60); assert.equal(p.race, 0); assert.ok(r.all[0].log.some(l => l.includes("YOU WIN"))); assert.ok(r.all[0].told.some(([m, v]) => m === "World:slope" && v === 1)); assert.ok(!r.all[0].log.some(l => l.includes("BACK ON TRACK")));
}));
test("the first in the gondola sets where it goes; who wants to go elsewhere takes the next one", () => together(3, async r => {
    r.all[0].game.pickSlope(1); start(r.all[0], 0); await r.run(2000); r.all[1].game.pickMode(1); await r.run(200); assert.match(r.all[1].text.get("ModeInfo")!, /Bronze/); assert.match(r.all[1].text.get("DockSign")!, /EMBER BOWL.*\nRACE {3}1 on board\n.*Leaves in \d.*\n.*Take the next one/);
    r.all[2].game.boarded(); await r.run(6500); assert.deepEqual(r.phases(), ["boarding", "hut", "boarding"]); assert.match(r.all[1].text.get("DockSign")!, /next gondola/); assert.ok(r.all[1].told.some(([m]) => m === "Dock:away"));
    await r.run(10_000); r.all[1].game.boarded(); await r.run(200); assert.match(r.all[1].text.get("DockInfo")!, /VILLAGE RUN {3}TRICKS/); await r.run(1000); r.all[1].game.goNow(); await r.reach("ride", 20_000, [1]); assert.deepEqual(r.all.map(p => p.game.slope()), [1, 0, 1]); assert.deepEqual(r.all.map(p => p.game.heats.group().length), [2, 1, 2]);
}));
test("stepping out again calls it off, and friends who only want to ride share the gondola but no race", () => together(2, async r => {
    start(r.all[0], 0); await r.run(2000); r.all[0].game.steppedOut(); await r.run(9000); assert.deepEqual(r.phases(), ["hut", "hut"]); assert.equal(r.all[0].game.heats.on(), false);
    r.all[0].game.pickSlope(1); start(r.all[0], 2); start(r.all[1], 0); await r.reach("ride"); assert.deepEqual(r.all.map(p => [p.game.slope(), p.game.heats.on()]), [[1, false], [1, false]]);
}));
test("walking out of the hut is a free ride on First Thaw: no race opens, grass is felt, the lake ends it, and the table keeps its mountain", () => together(2, async r => {
    r.all[0].game.pickSlope(1); r.all[0].game.nextSlope(1); assert.equal(r.all[0].game.slope(), 3, "not on the table"); void r.all[0].game.wander(); await r.run(9000); assert.deepEqual(r.phases(), ["count", "hut"], "it stands still first"); await push(r, 0); await r.reach("ride", 1000, [0]); assert.deepEqual(r.phases(), ["ride", "hut"]); assert.doesNotMatch(news(r.all[1]), /RACE/);
    await r.finish([30, 0], [0]); const { told, log, game } = r.all[0]; const [x, y, z] = thaw.at; game.hear(`p:${Math.round((x + HUB.x) * 10)}:${Math.round((y - 1344.4 + HUB.y) * 10)}:${Math.round((z + 4300 + HUB.z) * 10)}`); // sliding on over the water
    assert.ok(told.some(([m, v]) => m === "World:slope" && v === 2)); assert.ok(told.some(([m, v]) => /:soft$/.test(m) && v === 1)); assert.ok(told.some(([m, v]) => /:soft$/.test(m) && v === 2)); assert.ok(r.all[0].sounds.includes("splash")); await r.run(200); assert.ok(r.all[1].told.some(([m, v]) => m === `Ride${game.slot()}:soft` && v === 2), "a friend sees the water too"); assert.ok(!r.all[1].sounds.includes("splash")); assert.ok(!told.some(([m]) => m === ":go"));
    assert.ok(log.some(l => l.includes("AT THE LAKE"))); assert.ok(!log.some(l => /MEDAL|MISSED|BACK ON TRACK|Cowbells 0/.test(l) && !l.startsWith("ModeInfo"))); assert.deepEqual(game.progress.feats, ["down:thaw"]); assert.equal(game.progress.race, 0);
    r.all[0].drop(); await r.run(3000); assert.deepEqual(r.phases(), ["hut", "hut"]); assert.equal(game.slope(), 3); assert.equal(game.progress.slope, 3); assert.match(r.all[0].text.get("DockSign")!, /WHITEOUT CITY/);
}));
for (const { id, index, name, ghosts, course } of slopes.slice(3)) test(`${name} is raced like the others: friends meet there, and its medals and light are its own`, () => together(2, async r => {
    r.all[0].game.pickSlope(index); start(r.all[0], 0); await r.run(4000); assert.ok((news(r.all[1])).includes(name)); start(r.all[1], 0); await r.run(30_000, r.down([26, 20])); assert.deepEqual(r.phases(), everyone(2, "ride"));
    await r.finish([26, 22], [0, 1], course.finish / 20 * 1100 + 60_000); await r.run(1000); const { game, told, log } = r.all[0]; // the slower one needs its time on a long mountain
    assert.ok(game.progress[id as "city"].race > 40); assert.equal(game.progress.race, 0); assert.ok(told.some(([m, v]) => m === "World:slope" && v === index)); assert.ok(!told.some(([m, v]) => m === `${ghosts}:go` && v > 0), "two friends race each other, no pace riders"); assert.ok(!log.some(l => l.includes("BACK ON TRACK")));
    const both = ACTS[id as "city"]!, act = [...both].sort((a, b) => a.at.z - b.at.z)[0]; /* the first on the way down: riders reach a late one far apart, and it goes off for both */ for (const p of r.all) { const seen = p.told.filter(([m]) => m === "Act:go").map(([, v]) => v); assert.deepEqual([...new Set(seen)].sort((a, b) => Number(a) - Number(b)), both.map(a => a.id), "all seen by both"); for (const a of both) assert.ok(seen.filter(v => v === a.id).length <= 2, "once, and once more for who comes by when it has rested"); }
    assert.ok(log.some(l => l.includes(act.sub))); assert.ok(!r.all[1].log.some(l => l.includes(act.sub)), "paid to the one who set it off");
}));
test("a special hides from everybody but the one who has done all the rest there; riding past it makes it theirs, and it waits on the wall", () => together(2, async r => {
    const [a, b] = r.all, hide = HIDES.find(h => h.slope === "city")!, { at } = slopes[3], put = (p: { game: typeof a.game }, x: number, y: number, z: number) => p.game.hear(`p:${Math.round((x + at.x + HUB.x) * 10)}:${Math.round((y + at.y + HUB.y) * 10)}:${Math.round((z + at.z + HUB.z) * 10)}`);
    a.game.progress.city = { race: 60, trick: 3e6, bells: [] }; a.game.pickSlope(3); start(a, 0); await r.run(4000); start(b, 0); await r.reach("ride", 40_000);
    assert.ok(a.told.some(([m, v]) => m === "Find:look" && v === 34)); assert.ok(!b.told.some(([m]) => m === "Find:look"));
    for (const p of [a, b]) { put(p, hide.at.x + 2, hide.at.y + 1, hide.at.z - 3); await r.run(100); put(p, hide.at.x + 1, hide.at.y, hide.at.z + 2); await r.run(100); }
    assert.ok(a.game.progress.feats.includes("found:aurora")); assert.ok(a.game.progress.skins.includes(13)); assert.ok(!b.game.progress.feats.some(f => f.startsWith("found:"))); assert.ok(a.log.some(l => l.includes("POLAR LIGHTS!"))); assert.deepEqual((a.saved.get("alpspace.progress.v1") as { feats: string[] }).feats, ["found:aurora"]);
    a.drop(); await r.run(5000); const last = (m: string) => a.told.filter(([k]) => k === m).at(-1)![1]; assert.equal(last("Rack:page"), 1); assert.equal(last("Rack:open"), 2); assert.equal(last("Rack:show"), 134, "its shape is not here: the picture");
    a.game.pickPlace(1); assert.equal(a.game.progress.gear, 34); assert.equal(last("Rack:take"), 13); assert.equal(last("Rack:pick"), 1); a.game.turnPage(); assert.deepEqual([last("Rack:page"), last("Rack:pick"), last("Rack:show")], [0, 13, 0]); a.game.pickPlace(10); assert.equal(a.game.progress.gear, 34, "not earned: only looked at"); a.game.turnPage(); assert.equal(last("Rack:show"), 134); a.game.pickKind("skis"); assert.equal(a.game.progress.gear, 35);
}));
test("who rode along to a friend's mountain finds the table at the hut as it was", () => together(2, async r => {
    const [a, b] = r.all; a.game.pickSlope(1); start(a, 0); await r.run(2000); b.game.boarded(); await r.reach("ride", 40_000); assert.equal(b.game.slope(), 1);
    b.drop(); await r.run(3000); assert.deepEqual([b.game.phase(), b.game.slope()], ["hut", 0]); assert.equal(b.game.progress.slope, 0); assert.deepEqual(b.told.filter(([m]) => m === "Map:show").map(([, v]) => v), [0]); assert.match(b.text.get("DockSign")!, /VILLAGE RUN/);
}));
test("a run on one mountain never meets a group on the other", () => together(2, async r => {
    r.all[0].game.pickSlope(1); start(r.all[0], 1); await r.run(17_000); r.all[1].game.pickSlope(0); start(r.all[1], 1); await r.reach("ride", 24_000); assert.deepEqual(r.all.map(p => p.game.heats.group().length), [1, 1]);
}));
test("after a race with others each one comes back to their own step on the podium, alone in no race", { timeout: 60000 }, () => together(3, async r => {
    for (const p of r.all) start(p, 0); await r.reach("ride");
    const speed = [20, 24, 22]; await r.finish(speed.map(v => 20 + (v - 20) / 2)); await r.run(4000);
    for (let i = 0; i < 3; i++) { await r.press(i, "exit"); await r.run(3500); }
    assert.deepEqual(r.phases(), everyone(3, "hut")); assert.deepEqual(r.all.map(p => p.steps), [[3], [1], [2]]);
    assert.deepEqual(r.all[0].shown[0], ["Rider 1", "Rider 2", "Rider 0"]);
}));
// what the page told the lift chair somebody sits in
const chair = (p: { told: [string, number][] }, what: string) => p.told.filter(([m]) => new RegExp(`^Watch\\d:${what}$`).test(m)).map(([m, v]) => [Number(m[5]), v]);
test("down first: into the lift chair behind the next one, over to the other and back, a last look at each, and with everybody down home to the podium", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, c] = r.all; for (const p of r.all) start(p, 0); await r.reach("ride"); const speed = [30, 21, 19]; await r.finish(speed, [0]); const on = (i: number) => r.riders.indexOf(i), down = r.down(speed), boards = [on(1), on(2)];
    await r.run(5000, down); assert.equal(a.game.phase(), "done", "first the result"); await r.run(4500, down); assert.equal(a.game.phase(), "watch"); assert.equal(on(0), -1, "off the board"); assert.ok(a.told.some(([m, v]) => m === "Ropes:map" && v === 0));
    assert.deepEqual(chair(a, "who").at(-1), [0, boards[0]]); assert.deepEqual(chair(a, "sit").at(-1), [0, 2], "in the middle"); assert.deepEqual(chair(b, "who").at(-1), [0, boards[0]], "everybody sees the chair"); assert.deepEqual(chair(b, "sit"), []); assert.match(a.text.get("WatchList")!, /2 {2}Rider 1.*\n3 {2}Rider 2/);
    a.game.intents({ ...still, turn: 1 }); await r.run(1500, down); assert.equal(chair(a, "who").at(-1)![1], boards[1], "the stick goes to the next, once"); a.game.intents({ ...still }); a.game.intents({ ...still, jump: true }); await r.run(300, down); a.game.intents({ ...still }); assert.equal(chair(c, "ring").length, 1, "the bell is heard");
    a.game.another(-1); await r.run(1500, down); assert.equal(chair(a, "who").at(-1)![1], boards[0]); const before = a.told.length; a.game.chairSays("watchfar:0"); await r.run(700, down); assert.deepEqual(a.told.slice(before).filter(([m]) => m.startsWith("Watch") && !m.endsWith(":at")), [["Watch0:jump", 1]]);
    await r.finish(speed, [1]); await r.run(1500, down); assert.equal(chair(a, "who").at(-1)![1], boards[0], "a last look"); await r.run(3000, down); assert.equal(chair(a, "who").at(-1)![1], boards[1]); await r.run(6000, down); assert.equal(b.game.phase(), "watch"); assert.notDeepEqual(chair(a, "sit").at(-1), chair(b, "sit").at(-1));
    await r.finish(speed, [2]); await r.run(6000, down); assert.ok(a.log.some(l => l.includes("YOU WIN!"))); assert.match(a.text.get("HudCount")!, /Rider 1[^]*Rider 2[^]*Back to the hut in/);
    await r.run(20_000); assert.deepEqual(r.phases(), everyone(3, "hut")); assert.deepEqual(r.all.map(p => p.steps[0]), [1, 2, 3]); for (const p of [a, b]) assert.equal(chair(p, "sit").at(-1)![1], 0, "got up"); assert.ok(chair(c, "who").at(-1)![1] === -1, "and the chair is gone");
}));
test("from the hut: the plaque says who rides, one looks on, leaves with the button, and a second time with B held; the riders are not held up", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, k] = r.all; assert.match(k.text.get("WatchInfo") ?? "", /^$|NOBODY/); k.game.lookOn(); await r.run(500); assert.equal(k.game.phase(), "hut"); assert.match(k.text.get("WatchInfo")!, /NOBODY IS RIDING/);
    start(a, 0); start(b, 0); await r.reach("ride", 40_000, [0, 1]); const down = r.down([20, 19, 0]); await r.run(4000, down); assert.match(k.text.get("WatchInfo")!, /VILLAGE RUN.*\n.*RACE {3}2 riders/); assert.ok(!r.all.some(p => p.game.heats.group().length > 2));
    k.game.lookOn(); await r.run(9000, down); assert.equal(k.game.phase(), "watch"); assert.equal(k.game.slope(), 0); assert.equal(chair(k, "who").at(-1)![1], r.riders.indexOf(0)); assert.ok(k.told.some(([m, v]) => m === "World:slope" && v === 0)); assert.ok(r.all.slice(0, 2).every(p => p.game.heats.group().length === 2), "no rider more");
    for (const p of [k, ...r.all.slice(0, 2)]) { const said = chair(p, "at").map(([, v]) => v); assert.ok(said.length > 3 && said.at(-1)! > said[0], "how far down the friend is reaches the chair again and again, on the riders' pages too"); assert.deepEqual(chair(p, "who").at(-1), chair(k, "who").at(-1), "riders see the chair"); }
    k.game.homeNow(); await r.run(9000, down); assert.equal(k.game.phase(), "hut"); assert.equal(chair(k, "sit").at(-1)![1], 0); k.game.lookOn(); await r.run(9000, down); assert.equal(k.game.phase(), "watch"); await r.leave(2); await r.run(9000, down); assert.equal(k.game.phase(), "hut");
    k.game.lookOn(); await r.run(9000, down); assert.equal(k.game.phase(), "watch"); await r.finish([20, 19, 0], [0, 1]); await r.run(30_000, down); assert.deepEqual(r.phases(), everyone(3, "hut")); assert.ok(k.log.some(l => l.includes("EVERYBODY IS DOWN"))); assert.deepEqual(k.steps, [], "no step on the podium");
}));
test("looking on while the riders have no board for good: one is not left hanging in the air, but brought back to the hut", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, k] = r.all; start(a, 0); start(b, 0); await r.reach("ride", 40_000, [0, 1]); const down = r.down([20, 19, 0]); await r.run(3000, down); const boards = [...r.riders]; r.riders.fill(null as never); k.game.lookOn(); await r.run(1500, down); assert.ok(!chair(k, "sit").some(([, v]) => v > 0));
    await r.run(20_000, down); assert.equal(k.game.phase(), "hut"); assert.ok(!chair(k, "sit").some(([, v]) => v > 0)); boards.forEach((u, i) => { r.riders[i] = u; }); k.game.lookOn(); await r.run(9000, down); assert.equal(k.game.phase(), "watch"); assert.ok(chair(k, "sit").at(-1)![1] > 0);
}));
test("one rider runs into another: the other one's board gets the other half, and nobody else can push it", { timeout: 60000 }, () => together(3, async r => {
    for (const p of r.all) { start(p, 0); await r.run(300); }
    await r.reach("count"); await r.run(100); const [a, b, c] = r.all, slot = (i: number) => r.riders.indexOf(i), pushes = (i: number) => r.all[i].told.filter(([m]) => m === `Ride${slot(i)}:push`).length;
    const bump = () => a.game.hear(`shove:${slot(1)}:450:-120`);
    bump(); await r.run(500); assert.equal(pushes(1), 0, "nobody is pushed at the start line");
    await r.reach("ride");
    bump(); await r.run(500); assert.equal(pushes(1), 1); assert.equal(pushes(2), 0);
    const [x, z] = ["px", "pz"].map(k => b.told.filter(([m]) => m === `Ride${slot(1)}:${k}`).at(-1)![1]); assert.deepEqual([x, z], [4.5, -1.2]);
    c.game.shoved("u1", { tag: "alp:shove", to: slot(2), by: slot(0), x: 5, z: 0 }); assert.equal(pushes(2), 0, "said by one who does not ride that board");
    for (const bad of [{ to: 1, by: 1, x: 0, z: 0 }, { to: SLOTS, by: 1, x: 0, z: 0 }, { to: 1, by: 2, x: 400, z: 0 }, { to: 1, by: 2, x: NaN, z: 0 }, { to: "1", by: 2, x: 0, z: 0 }, {}]) assert.equal(readShove(bad), null);
}));
test("a snowball in a race: the one hit is slowed and says so, the thrower is paid, a third sees it fly; a shield takes the next", { timeout: 60000 }, () => together(3, async r => {
    const plan = JSON.parse(readFileSync(new URL("../../Assets/Alpspace/Ride/items.json", import.meta.url), "utf8")).village, run = slopes[0] as { items?: unknown }; run.items = plan;
    try {
        for (const p of r.all) { start(p, 0); await r.run(300); }
        await r.reach("ride"); const [a, b, c] = r.all, slot = (i: number) => r.riders.indexOf(i), told = (i: number, m: string) => r.all[i].told.filter(([t]) => t === m).map(([, v]) => v);
        const at = (p: number[], dz = 0) => `p:${Math.round((p[0] + HUB.x) * 10)}:${Math.round((p[1] + HUB.y) * 10)}:${Math.round((p[2] + dz + HUB.z) * 10)}`;
        a.game.items.use(); assert.equal(told(0, "Snow:aim").length, 0, "nothing in the hand yet"); assert.equal(a.game.items.holding(), null);
        for (const dz of [-6, -2, 2]) a.game.hear(at(plan.rows[0][0], dz)); assert.equal(told(0, "Snow:pick").length, 1); await r.run(1500); assert.notEqual(a.game.items.holding(), null, "a box gives something");
        a.game.items.give(0); assert.equal(a.game.items.balls(), 3); b.game.items.give(1); b.game.use(); assert.equal(b.game.items.shielded(), true); await r.run(300); assert.deepEqual(told(0, "Snow:shield"), [slot(1) * 10 + 1]); assert.deepEqual(told(2, "Snow:shield"), [slot(1) * 10 + 1]);
        const shot = async (to: number, high = 90) => { a.game.items.use(); assert.equal(told(0, "Snow:aim").at(-1), slot(0)); a.game.items.hear(`aim:${slot(to)}`); await r.run(300); for (const p of r.all) p.game.items.hear(`land:${slot(0)}:${slot(to)}:${high}`); await r.run(700); };
        await r.run(2500); // its hint has been read
        a.game.grip(true, 1); await r.run(200); a.game.grip(false, 1); await r.press(0, "exit"); assert.equal(told(0, "Snow:aim").length, 0, "neither the grip nor Backspace throws"); a.game.use(); assert.equal(told(0, "Snow:aim").length, 1, "E does"); a.game.items.hear("aim:-1"); await r.run(1500); assert.deepEqual([a.game.items.balls(), a.game.items.holding()], [3, 0]);
        await shot(1); assert.equal(b.game.items.shielded(), false); assert.equal(told(1, "Snow:face").length, 0); assert.ok(a.log.some(l => l.includes("has a shield")), a.log.slice(-5).join("\n")); assert.deepEqual(told(2, "Snow:shield").at(-1), slot(1) * 10);
        await shot(2); assert.deepEqual(told(1, "Snow:fly").at(-1), slot(0) * 100 + slot(2)); assert.equal(told(2, "Snow:face").length, 1); assert.equal(told(1, "Snow:face").length, 0); assert.ok(a.log.some(l => l.includes("HIT RIDER 2!"))); assert.ok(c.log.some(l => l.includes("SPLAT!")));
        await r.run(4200); await shot(2, 200); assert.equal(told(2, "Snow:face").length, 1, "jumped over"); assert.ok(c.log.some(l => l.includes("DODGED!"))); assert.equal(a.game.items.balls(), 0);
    } finally { delete run.items; }
}));

test("who comes back in the gondola and presses RIDE from there rides again, without stepping out first", () => together(1, async r => {
    const [a] = r.all; start(a, 2); await r.run(25_000); assert.equal(r.phases()[0], "ride");
    a.drop(); await r.run(300); a.game.boarded(); await r.run(6000); assert.deepEqual([r.phases()[0], a.game.aboard()], ["hut", false]); // arriving in the car is no wish to leave again
    a.game.ride(); assert.equal(a.game.aboard(), true); await r.run(9000); assert.notEqual(r.phases()[0], "hut");
    a.drop(); await r.run(300); a.game.boarded(); await r.run(6000); a.game.steppedOut(); a.game.pickMode(1); assert.equal(a.game.aboard(), false);
}));

test("RIDE keeps the gondola for ten seconds: another trip waits in line and gets the next one, the same trip rides along", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, c] = r.all; a.game.pickSlope(1); a.game.ride(); await r.run(400); assert.match(a.text.get("RideInfo")!, /yours: 10/); assert.match(b.text.get("RideInfo")!, /Kept for Rider 0/); assert.match(b.text.get("DockSign")!, /EMBER BOWL[^]*Kept for Rider 0/); assert.match(news(b), /Rider 0: RACE/);
    b.game.pickMode(1); b.game.ride(); await r.run(200); assert.match(b.text.get("RideInfo")!, /next gondola is yours/i);
    c.game.pickSlope(1); c.game.ride(); await r.run(200); assert.match(c.text.get("RideInfo")!, /Ride with Rider 0/);
    c.game.boarded(); await r.run(6500); assert.deepEqual(r.phases(), ["hut", "hut", "hut"]); // it stands until the one who called it is in, or the ten seconds are over
    a.game.boarded(); await r.run(6000); assert.deepEqual(r.phases(), ["boarding", "hut", "boarding"]); assert.equal(a.game.heats.group().length, 2);
    await r.run(12_000); assert.match(b.text.get("RideInfo")!, /yours/); b.game.boarded(); await r.run(6000); assert.equal(r.phases()[1], "boarding"); assert.deepEqual(r.all.map(p => p.game.slope()), [1, 0, 1]);
}));
test("a gondola nobody gets into is free again after ten seconds, for whoever stands in line", () => together(2, async r => {
    const [a, b] = r.all; a.game.ride(); await r.run(300); b.game.pickSlope(1); b.game.ride(); await r.run(8000); assert.match(b.text.get("RideInfo")!, /next/); await r.run(2500); assert.match(b.text.get("RideInfo")!, /yours: \d/); assert.match(a.text.get("RideInfo")!, /Kept for Rider 1/);
    await r.run(11_000); assert.match(a.text.get("RideInfo")!, /Press to call/); assert.match(b.text.get("RideInfo")!, /Press to call/); assert.deepEqual(r.phases(), ["hut", "hut"]);
}));
test("RIDE pressed twice carries this player in, and what is changed at the table goes along", () => together(1, async r => {
    const [a] = r.all; a.game.ride(); await r.run(300); a.game.pickMode(1); a.game.pickSlope(1); await r.run(300); assert.match(a.text.get("DockSign")!, /EMBER BOWL.*\nTRICKS\n.*Yours for/); a.game.ride(); await r.run(1500); a.game.boarded(); await r.run(200); assert.equal(a.game.aboard(), true); await r.run(6000); assert.equal(r.phases()[0], "boarding"); assert.deepEqual([a.game.mode(), a.game.slope()], [1, 1]);
}));

// --- specials ---
type Player = Awaited<ReturnType<typeof make>>["all"][number];
const rideTold = (p: Player, m: string) => p.told.filter(([k]) => k === `Ride${p.game.slot()}:${m}`).map(([, v]) => v);
const fly = (p: Player, boost = 100) => { p.game.hear(`s:200:${boost}:0`); p.game.hear(`s:200:${boost}:1`); }, press_ = (p: Player, more: Partial<typeof still> = {}) => { p.game.intents({ ...still, ...more, action: true }); p.game.intents({ ...still, ...more }); };
/** one whole special: up, a grip, a fresh press, round and down again */
async function special(r: Awaited<ReturnType<typeof make>>, p: Player, more: Partial<typeof still> = {}, quality = 2, ms = 1500) {
    fly(p); await r.run(200); p.game.grip(true, 0); press_(p, more); await r.run(ms, i => { if (r.all[i] === p) p.game.hear("s:200:0:1"); }); p.game.hear(`land:0:360:${ms * 10 + quality}`); p.game.hear("s:200:0:0"); p.game.grip(false, 0); p.game.intents(still); await r.run(200);
}
const riding = async (r: Awaited<ReturnType<typeof make>>, mode: Mode, who = r.all) => { for (const p of who) start(p, mode); await r.reach("ride", 40_000, who.map(p => r.all.indexOf(p))); await r.run(1000); };
test("special: only a button pressed in the air starts one, with a grip, and the boost is gone at once", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); const started = () => rideTold(p, "uber").filter(v => v > 0).length;
    p.game.intents({ ...still, action: true }); fly(p); await r.run(200); p.game.grip(true, 0); await r.run(400); assert.equal(started(), 0, "held since before the edge"); p.game.intents(still); p.game.grip(false, 0);
    press_(p); await r.run(400); assert.equal(started(), 0, "without a grip the board flies off instead"); p.game.grip(true, 0); await r.run(100); assert.equal(started(), 0, "a grip long after the button is a grab"); p.game.grip(false, 0); p.game.hear("land:0:0:15002"); p.game.hear("s:200:100:0"); await r.run(200);
    fly(p, 90); await r.run(200); p.game.grip(true, 0); press_(p); assert.equal(started(), 0, "not full"); p.game.grip(false, 0); p.game.hear("land:0:0:9002"); p.game.hear("s:200:100:0"); await r.run(1500);
    fly(p); await r.run(200); press_(p); await r.run(80); p.game.grip(true, 0); assert.equal(started(), 1, "the hand just after the button is enough"); assert.equal(rideTold(p, "boost").at(-1), -1); assert.equal(p.text.get("HudTrick"), "YETI ROLL");
    press_(p); await r.run(200); assert.equal(started(), 1, "one at a time"); assert.equal(rideTold(p, "toy").length, 3, "and the board stays with it");
}));
test("special: three in one run and the boost never ends; all eight letters are still the word", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; p.game.progress.career = 2e6; await riding(r, 1); assert.equal(rideTold(p, "endless").at(-1), 0);
    await special(r, p); assert.equal(rideTold(p, "count").at(-1), 1); assert.match(p.text.get("HudSub")!, /2 more: endless boost/); await r.run(1500); await special(r, p); assert.equal(rideTold(p, "count").at(-1), 2); assert.equal(rideTold(p, "endless").at(-1), 0); await r.run(1500);
    await special(r, p); assert.equal(rideTold(p, "count").at(-1), 3); assert.equal(rideTold(p, "endless").at(-1), 1); assert.equal(p.text.get("HudTrick"), "ENDLESS BOOST!"); assert.deepEqual(rideTold(p, "uber").filter(v => v > 0), [1, 2, 3], "without a direction another one each time");
    for (let i = 0; i < 5; i++) { await r.run(1500); await special(r, p); } assert.ok(p.log.some(l => l.includes("ALPSPACE!"))); assert.ok(p.game.progress.feats.includes("word")); await r.run(60_000); assert.equal(rideTold(p, "endless").at(-1), 1, "all the way down");
    await r.leave(0); await r.reach("hut", 20_000); await r.run(9000); start(p, 1); await r.reach("ride", 40_000); assert.equal(rideTold(p, "endless").at(-1), 0, "a new run starts from nothing"); assert.equal(rideTold(p, "count").at(-1), 0);
}));
test("special: in a race the endless boost lasts twenty seconds and three more bring it back", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 0); for (let i = 0; i < 3; i++) await special(r, p); assert.equal(rideTold(p, "endless").at(-1), 1); assert.ok(p.log.some(l => l.includes("For 20 seconds")));
    await r.run(5000); await special(r, p); assert.equal(rideTold(p, "count").at(-1), 3, "one in the meantime pays but is not saved up"); await r.run(12_000); assert.equal(rideTold(p, "endless").at(-1), 1); await r.run(3000); assert.equal(rideTold(p, "endless").at(-1), 0); assert.equal(rideTold(p, "count").at(-1), 0);
    for (let i = 0; i < 2; i++) await special(r, p); assert.equal(rideTold(p, "endless").at(-1), 0); await special(r, p); assert.equal(rideTold(p, "endless").at(-1), 1);
}));
test("special: a crash costs this letter and the boost but not the letters before; too short pays nothing, nearly through is sketchy", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); await special(r, p); await r.run(3000); await special(r, p, {}, 0, 500); assert.equal(rideTold(p, "count").at(-1), 1); assert.equal(p.text.get("HudTrick"), "CRASH!"); assert.equal(p.text.get("HudSub"), "The snowball fell apart");
    await r.run(3000); await special(r, p, {}, 2, 600); assert.equal(rideTold(p, "count").at(-1), 1, "half of it, on to a rail"); assert.ok(!p.text.get("HudTrick")!.includes("Yeti")); await r.run(3000); await special(r, p, {}, 3, 960); assert.equal(rideTold(p, "count").at(-1), 2); assert.match(p.text.get("HudSub")!, /^SKETCHY/); // nearly
    await r.run(3000); fly(p); await r.run(200); p.game.grip(true, 0); press_(p); await r.run(300); p.game.hear("hit:12"); await r.run(100); assert.equal(rideTold(p, "uber").at(-1), 0, "against a rock"); assert.equal(p.text.get("HudSub"), "The snowball fell apart");
}));
test("special: friends hear what it was, whoever comes later sees the endless glow, and nobody can say it of another's board", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, c] = r.all; await riding(r, 0, [a, b]); r.restart(); await r.run(1500, r.down([18, 18, 0])); const slot = a.game.slot(), seen = (p: Player) => p.told.filter(([k]) => k === `Ride${slot}:fire`).map(([, v]) => v);
    await special(r, a); assert.ok(b.log.some(l => l === "HudSub: RIDER 0: YETI ROLL!"), b.log.slice(-5).join(" | ")); assert.ok(!c.log.some(l => l.includes("YETI"))); assert.ok(seen(b).includes(2)); assert.equal(seen(b).at(-1), 0); await special(r, a); await special(r, a); const calm = (i: number) => { if (i === 0) a.game.hear("s:200:30:0"); }; await r.run(1600, calm);
    assert.equal(seen(b).at(-1), 3); const before = seen(c).length; await r.run(1500, calm); assert.ok(seen(c).length > before && seen(c).at(-1) === 3, "said again and again"); await r.run(20_000, calm); assert.equal(seen(b).at(-1), 0);
    const n = b.log.length; b.game.ubered("u2", readUber({ slot, move: 1 })!); assert.equal(b.log.length, n); for (const m of [{}, { slot: 1, move: 0 }, { slot: 1, move: 11 }, { slot: 99, move: 1 }, { slot: 1, move: "1" }, { slot: .5, move: 1 }]) assert.equal(readUber(m), null);
}));

test("special: a bump in the snow starts none, and a hop too short for one gives back what was left of the boost", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); const started = () => rideTold(p, "uber").filter(v => v > 0).length;
    fly(p); await r.run(60); p.game.grip(true, 0); press_(p); await r.run(60); p.game.hear("land:0:0:122"); p.game.hear("s:200:100:0"); await r.run(400); assert.equal(started(), 0, "down again before it counted as a jump"); p.game.grip(false, 0); await r.run(600);
    fly(p); await r.run(60); p.game.grip(true, 0); press_(p); assert.equal(started(), 0); await r.run(300); assert.equal(started(), 1, "still up: now it goes"); await r.run(400); p.game.hear("land:0:0:761"); p.game.hear("s:200:0:0"); await r.run(100);
    const back = rideTold(p, "boost"), given = back[back.lastIndexOf(-1) + 1]; assert.ok(given > .3 && given < .8, `${back} comes back`); p.game.grip(false, 0); p.game.intents(still); await r.run(1500);
    await special(r, p); const all = rideTold(p, "boost"), after = all.slice(all.lastIndexOf(-1) + 1); assert.equal(after.length, 1, `${after}: a whole one gives nothing back, only what a landing pays`);
}));

// --- nobody stays in the gondola ---
const goes = (p: { told: [string, number][] }) => p.told.filter(([m]) => m === "Dock:go" || m === "Dock:away").length;
const onPlatform = (p: { teleports: [{ x: number; y: number; z: number }, number][] }, i: number) => { const [at, yaw] = p.teleports.at(-1) ?? [{ x: 0, y: 0, z: 0 }, 0]; assert.deepEqual([at.x, at.y, at.z, yaw], [getOff(i).x, getOff(i).y, getOff(i).z, BOARD_YAW], "on the platform in front of the hut"); };
test("just back and still in the gondola when another group leaves: it does not shut on them and fly off, and takes them along at once", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, c] = r.all; start(a, 1); start(b, 1); void c.travel.home(2); await r.run(500); c.game.boarded(); await r.run(3000); assert.equal(c.travel.busy(), false); assert.equal(c.game.aboard(), false);
    await r.reach("boarding", 12_000, [0, 1]); await r.run(1000); assert.equal(c.game.phase(), "hut"); assert.equal(goes(a), 1); assert.equal(goes(c), 0); c.game.ride(); assert.equal(c.game.aboard(), true);
}));
test("another group leaves while somebody is arriving: the car stays for them", { timeout: 60000 }, () => together(3, async r => {
    const [a, b, c] = r.all; start(a, 1); start(b, 1); await r.run(4200); void c.travel.home(2); await r.reach("boarding", 9000, [0, 1]); await r.run(1000); assert.equal(goes(c), 0); await r.run(4000); assert.equal(c.travel.busy(), false); assert.equal(c.car.at(-1)![0] === "Dock:shut", false);
}));
test("whoever stands outside still sees the gondola of the others go", { timeout: 60000 }, () => together(2, async r => { start(r.all[0], 1); await r.reach("boarding", 12_000, [0]); await r.run(1000); assert.equal(goes(r.all[1]), 1); }));
test("shut in by a gondola that left with others: out on the platform after a moment", { timeout: 60000 }, () => together(2, async r => {
    start(r.all[0], 1); await r.reach("boarding", 12_000, [0]); await r.run(300); const b = r.all[1]; assert.equal(goes(b), 1); r.riders.forEach((x, i) => { if (x === null) r.riders[i] = 9; }); // slipped in while the doors shut, and no board is free for a ride of their own
    b.game.boarded(); assert.equal(b.game.aboard(), false); await r.run(6000); onPlatform(b, 1); assert.equal(b.warned.length, 1, b.warned.join("\n")); assert.match(b.warned[0], /left with others/);
}));
test("down at the finish and off the board without a word: back at the hut all the same", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all; start(a, 1); await r.reach("ride", 25_000); await r.finish([40]); a.lose(); await r.run(30_000); assert.equal(a.game.phase(), "hut"); assert.equal(a.travel.busy(), false);
}));
test("the gondola leaves in the one moment its rider is busy: they are still in the group a moment later", { timeout: 60000 }, () => together(2, async r => {
    const [a, b] = r.all; start(a, 1); start(b, 1); await r.run(4000); assert.equal(b.game.aboard(), true);
    r.riders.fill(9); for (let t = 0; t < 2500; t += 20) { void b.game.practise(); await r.run(20); } /* over the railing, and no board free down there: the picture is black for a moment */ r.riders.fill(null); await r.run(1000); assert.deepEqual(r.phases(), ["boarding", "boarding"]); await r.reach("ride", 30_000);
}));
test("a board granted long after it was given up does not take its rider out of the gondola", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all; void a.travel.home(0); await r.run(600); a.late(7); await r.run(500); assert.equal(a.mounts.riding(), null); await r.run(4000); assert.equal(a.travel.busy(), false); assert.equal(a.game.phase(), "hut");
    a.late(7); await r.run(1500); assert.equal(a.mounts.riding(), null); onPlatform(a, 0);
}));
test("a mountain that never comes: out of the gondola after a minute, and told so; the friend rides", { timeout: 120000 }, () => together(2, async r => {
    const [a, b] = r.all; for (const p of r.all) { p.game.pickMode(1); p.game.boarded(); } b.hangs.add("village"); await r.reach("boarding", 12_000); await r.run(75_000); assert.equal(b.game.phase(), "hut"); onPlatform(b, 1); assert.equal(b.travel.busy(), false); assert.equal(b.travel.inside(), false);
    assert.equal(b.warned.length, 1, b.warned.join("\n")); assert.match(b.warned[0], /VILLAGE RUN/); assert.match(news(b), /THE SLOPE DID NOT ARRIVE/); assert.ok(b.dropped.includes("village")); await r.reach("ride", 10_000, [0]); start(b, 1); await r.reach("ride", 40_000, [1]);
}));
test("a slow line that moves is never thrown out, however long it takes", { timeout: 120000 }, () => together(1, async r => {
    const [a] = r.all; a.slow.ms = 220_000; a.slow.from = r.time.clock; start(a, 1); await r.run(200_000); assert.equal(a.game.phase(), "boarding"); assert.deepEqual(a.warned, []); await r.reach("ride", 50_000); assert.deepEqual(a.warned, []);
}));
test("on the way home and the hut never comes: it is fetched afresh, and they get out", { timeout: 120000 }, () => together(1, async r => {
    const [a] = r.all; start(a, 1); await r.reach("ride", 25_000); a.hangs.add("hut"); a.drop(); await r.run(50_000); assert.equal(a.travel.busy(), true); await r.run(40_000); assert.equal(a.travel.busy(), false); assert.equal(a.game.phase(), "hut"); onPlatform(a, 0); assert.equal(a.warned.length, 1, a.warned.join("\n")); assert.match(a.warned[0], /SKI HUT/);
}));
test("Respawn while still on the way: back to the place in the car, and whoever is left in the travelling cabin is taken home", { timeout: 60000 }, () => together(1, async r => {
    const [a] = r.all, g = a.game as unknown as { respawned(): void; cabin(on: boolean): void }; void a.travel.home(0); await r.run(1500); const seat = a.teleports.at(-1); g.respawned(); await r.run(40); assert.equal(a.teleports.length, 2); assert.deepEqual(a.teleports.at(-1), seat);
    g.cabin(true); await r.run(1000); assert.equal(a.teleports.length, 2, "nothing while the way still goes on"); await r.run(6000); assert.equal(a.teleports.length, 3, "nobody is left in there"); assert.deepEqual(a.teleports.at(-1), seat); await r.run(6000); assert.equal(a.teleports.length, 3); assert.equal(a.travel.busy(), false);
}));
test("down at the lake the hut that was fetched for the guest stays", { timeout: 60000 }, () => together(2, async r => {
    const [a, b] = r.all; sled(a); await r.reach("count", 20_000, [0]); await r.run(1200); b.game.behindFriend(0); await r.reach("guest", 4000, [1]); await r.press(0, "jump"); await r.run(200); await edge(r, 0); await r.reach("ride", 1000, [0]); await r.finish([40], [0]); await r.run(1500); b.dropped.length = 0; await r.run(4000); assert.deepEqual(b.dropped, []);
}));
test("the app gives no board at all: back at the hut after a minute, not after fifty boards", { timeout: 120000 }, () => together(1, async r => {
    const [a] = r.all; a.boards.own = false; start(a, 1); await r.reach("boarding", 9000); await r.run(85_000); assert.equal(a.game.phase(), "hut"); assert.equal(a.travel.busy(), false); assert.match(news(a), /ALL BOARDS WERE TAKEN/);
}));

test("three friends glide to one line, are let go at one moment, and the pace riders ride along only as long as there are three", { timeout: 60000 }, () => together(3, async r => {
    for (const p of r.all) { start(p, 0); await r.run(300); } await r.reach("ride", 40_000); const last = (p: typeof r.all[0], m: string) => p.told.filter(([k]) => k.endsWith(`:${m}`)).at(-1)?.[1];
    assert.equal(new Set(r.all.map(p => last(p, "goat"))).size, 1); assert.ok(last(r.all[0], "goat")! > 0); assert.deepEqual(r.all.map(p => last(p, "atx")).sort((a, b) => a! - b!), [-2, 0, 2]); assert.deepEqual(r.all.map(p => last(p, "lane")), [1, 1, 1]);
    for (const p of r.all) assert.deepEqual(p.told.filter(([k]) => k === "Pace:go").map(([, v]) => v).filter(v => v > 0), [1, 2]);
    await r.run(3000, r.down([20, 20, 20])); await r.leave(2); await r.run(3000, r.down([20, 20, 20])); for (const i of [0, 1]) assert.equal(last(r.all[i], "go"), 0, "gone with the third"); await r.run(2000, r.down([20, 20, 20])); assert.equal(last(r.all[0], "go"), 0);
}));
test("alone one glides to the line, too, with nobody else on it", { timeout: 60000 }, () => together(1, async r => {
    start(r.all[0], 0); await r.reach("ride", 24_000); const { told } = r.all[0]; assert.ok(told.some(([m, v]) => m.endsWith(":lane") && v === 1)); assert.ok(!told.some(([m, v]) => m === "Pace:go" && v > 0));
}));
test("B held from the glide past GO: the others start on time and in their places, the one who leaves is taken home and gets into the next gondola as if new", { timeout: 120000 }, () => together(4, async r => {
    for (const p of r.all) { start(p, 0); await r.run(200); } const of = (i: number, m: string) => r.all[i].told.filter(([k]) => k.endsWith(`:${m}`)).at(-1)?.[1];
    for (let k = 0; k < 400 && of(3, "lane") !== 1; k++) await r.run(100); await r.run(2500); const before = [0, 1, 2].map(i => [of(i, "atx"), of(i, "goat")]); assert.deepEqual(r.phases(), everyone(4, "count"));
    r.all[3].game.intents({ ...still, exit: true }); const at = before[0][1]! * 1000; while (r.time.clock < at + 150) await r.run(50); assert.deepEqual(r.phases(), everyone(4, "ride"), "the bar holds nothing up"); assert.deepEqual([0, 1, 2].map(i => [of(i, "atx"), of(i, "goat")]), before);
    await r.run(3000, r.down([20, 20, 20, 0])); r.all[3].game.intents(still); await r.reach("hut", 20_000, [3]); await r.run(1500, r.down([20, 20, 20, 0])); assert.deepEqual(r.phases().slice(0, 3), everyone(3, "ride")); assert.equal(r.all[0].game.heats.group().filter(q => q.phase !== "out").length, 3);
    for (let k = 0; k < 200 && !r.all[3].game.aboard(); k++) { start(r.all[3], 0); await r.run(200, r.down([20, 20, 20, 0])); } const old = r.all[0].game.heats.trip()!.id; assert.notEqual(r.all[3].game.heats.trip()!.id, old); await r.reach("ride", 40_000, [3]); assert.equal(r.all[3].game.heats.group().length, 1); assert.equal(of(3, "atx"), 0, "alone in the middle"); assert.notEqual(of(3, "goat"), before[0][1]);
}));
test("five seconds on B inside the glide: off before GO, the others keep line and moment, and no graph keeps an old one for the next ride", { timeout: 120000 }, () => together(3, async r => {
    for (const p of r.all) { start(p, 0); await r.run(200); } const of = (i: number, m: string) => r.all[i].told.filter(([k]) => k.endsWith(`:${m}`)).at(-1)?.[1];
    for (let k = 0; k < 400 && of(0, "lane") !== 1; k++) await r.run(100); const before = [1, 2].map(i => [of(i, "atx"), of(i, "goat")]); void before; await r.run(700); const set = [1, 2].map(i => [of(i, "atx"), of(i, "goat")]);
    await r.press(0, "exit", 5200); await r.run(300); assert.notEqual(r.all[0].game.phase(), "ride"); assert.notEqual(r.all[0].game.phase(), "count"); await r.reach("ride", 3000, [1, 2]); assert.deepEqual([1, 2].map(i => [of(i, "atx"), of(i, "goat")]), set); assert.equal(of(1, "go"), 0, "two are left: no pace riders");
    await r.reach("hut", 20_000, [0]); for (let k = 0; k < 200 && !r.all[0].game.aboard(); k++) { start(r.all[0], 1); await r.run(200); } await r.reach("count", 40_000, [0]); const told = r.all[0].told.map(([m, v]) => `${m.split(":")[1]}${v}`); assert.ok(told.lastIndexOf("lane0") > told.lastIndexOf("lane1"), "the board waits where it is got on"); assert.equal(of(0, "goat"), -1);
}));
test("what came first counts: a grip onto a resting stick takes a grab, a grip onto a pushed stick turns the rider", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); fly(p); await r.run(200); const grabs = () => rideTold(p, "grab");
    p.game.grip(true, 0); p.game.intents({ ...still, moveY: 1 }); await r.run(300); assert.deepEqual(grabs(), [1], "the stick now picks which grab, and turns nothing");
    p.game.grip(false, 0); await r.run(100); assert.equal(grabs().at(-1), 0); p.game.grip(true, 0); await r.run(100); assert.deepEqual(grabs(), [1, 0], "the stick was pushed first: a flip, as before"); p.game.grip(false, 0); p.game.intents(still);
}));
test("the button's trick is a short tap: held down it does nothing but boost", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); const toys = () => rideTold(p, "toy").length;
    fly(p); await r.run(200); p.game.intents({ ...still, action: true }); await r.run(700); p.game.intents(still); await r.run(100); assert.equal(toys(), 0, "held");
    p.game.intents({ ...still, action: true }); await r.run(100); assert.equal(toys(), 0, "not before letting go"); p.game.intents(still); await r.run(100); assert.equal(toys(), 1, "a tap");
}));
test("a stick held since the snow does not turn a grab into a flip", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); p.game.intents({ ...still, moveY: 1 }); await r.run(200); fly(p); await r.run(200);
    p.game.grip(true, 0); await r.run(100); assert.equal(rideTold(p, "grab").at(-1), 1); p.game.grip(false, 0); p.game.intents(still);
}));
test("in a headset a ring takes the board: the hand asks, the ring names the grab, letting go drops it", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; Object.assign(p.words, CONTROLLER); await riding(r, 1); fly(p); await r.run(200); p.game.grip(true, 0); await r.run(100); assert.equal(rideTold(p, "reach").at(-1), 0, "the hand asks for a ring");
    p.game.hear("reach:2:0"); await r.run(100); p.game.grip(false, 0); await r.run(100); assert.deepEqual(rideTold(p, "take"), [2, 0], "the legs take it and give it back"); assert.deepEqual(rideTold(p, "grab"), [2, 0], "the stick spins and flips while it is held"); p.game.grip(false, 0); p.game.intents(still);
}));
test("on a keyboard the first direction picks the grab, and the next one turns with it held", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); fly(p); await r.run(200); p.game.grip(true, 0); await r.run(250); p.game.intents({ ...still, moveY: 1 }); await r.run(400); p.game.intents({ ...still }); await r.run(50);
    assert.equal(rideTold(p, "grab").at(-1), 2, "let go of the key: the stick is free"); const takes = rideTold(p, "take").length; p.game.intents({ ...still, turn: 1 }); await r.run(50); assert.equal(rideTold(p, "take").length, takes, "turning keeps the same grab"); p.game.grip(false, 0); p.game.intents(still);
}));
test("a grip while already turning takes the grab of that way, and the turn goes on", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; await riding(r, 1); fly(p); await r.run(200); p.game.intents({ ...still, moveY: 1 }); await r.run(50); p.game.grip(true, 0); await r.run(400);
    assert.equal(rideTold(p, "take").at(-1), 2, "nose"); assert.ok(!rideTold(p, "grab").length || rideTold(p, "grab").at(-1) === 0, "nothing holds the turn"); p.game.grip(false, 0); p.game.intents(still);
}));
test("in a headset one grab after another in the same flight", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; Object.assign(p.words, CONTROLLER); await riding(r, 1); fly(p); await r.run(200);
    for (const [k, hand] of [[2, 0], [2, 0], [4, 1]]) { p.game.grip(true, hand); await r.run(60); p.game.hear(`reach:${k}:${hand}`); await r.run(150); p.game.grip(false, hand); await r.run(150); }
    assert.deepEqual(rideTold(p, "take"), [2, 0, 2, 0, 4, 0]);
}));
test("in a headset a grip pressed again with its release lost still takes a new grab", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; Object.assign(p.words, CONTROLLER); await riding(r, 1); fly(p); await r.run(200);
    p.game.grip(true, 0); await r.run(60); p.game.hear("reach:2:0"); await r.run(150); p.game.grip(true, 0); await r.run(60); p.game.hear("reach:4:0"); await r.run(150); p.game.grip(false, 0);
    assert.deepEqual(rideTold(p, "take"), [2, 0, 4, 0]);
}));
test("the wind tunnel: tricks in its air; and the switch that sets the grab places by hand, kept, and off again by itself or by a jump", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; Object.assign(p.words, CONTROLLER);
    const press = (jump: boolean) => p.game.intents({ moveX: 0, moveY: 0, turn: 0, jump, action: false, exit: false });
    p.game.flyIn(); await r.run(6000);
    assert.equal(p.game.phase(), "fan"); assert.equal(p.game.inAir(), true); assert.equal(p.game.setting(), false); assert.deepEqual(rideTold(p, "fan"), [1]);
    p.game.grip(true, 0); await r.run(60); p.game.hear("reach:2:0"); await r.run(150); p.game.grip(false, 0); assert.deepEqual(rideTold(p, "take"), [2, 0]);
    press(true); press(false); await r.run(200); assert.equal(p.game.phase(), "fan", "a jump is only a jump in the fan"); p.game.offBoard(); await r.run(8000); assert.equal(p.game.phase(), "hut");
    p.game.configure(); await r.run(6000); assert.equal(p.game.setting(), true); assert.equal(rideTold(p, "fanset").at(-1), 1);
    p.game.grip(true, 1); p.game.grip(false, 1); assert.deepEqual(rideTold(p, "drag"), [1, 3]);
    p.game.hear("ringk:1"); p.game.hear("ringat:3:12:45"); press(true); press(false); await r.run(8000); assert.equal(p.game.phase(), "hut"); assert.equal(p.game.setting(), false);
    p.game.configure(); await r.run(6000); assert.deepEqual([rideTold(p, "ringx").at(-1), rideTold(p, "ringput").at(-1)], [.03, 1]);
    p.game.configure(); await r.run(8000); assert.equal(p.game.phase(), "hut");
}));
test("the wind tunnel: jumping in starts it, and whoever jumps in on someone else lands back on the terrace", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; p.game.flown(); p.game.flyIn(true); await r.run(3000); assert.equal(p.game.phase(), "hut");
    await r.run(3000); p.game.flyIn(true); await r.run(6000); assert.equal(p.game.phase(), "fan");
}));
test("the wind tunnel: one special after another, nothing waits for a landing that never comes", { timeout: 60000 }, () => together(1, async r => {
    const p = r.all[0]; Object.assign(p.words, CONTROLLER); p.game.flyIn(); await r.run(6000);
    const special = async () => { p.game.hear("s:0:100:1"); p.game.grip(true, 0); const i = { moveX: 0, moveY: 1, turn: 0, jump: false, exit: false }; p.game.intents({ ...i, action: true }); await r.run(1500); p.game.intents({ ...i, moveY: 0, action: false }); p.game.grip(false, 0); await r.run(9000); };
    await special(); const first = rideTold(p, "uber").filter(v => v > 0).length; assert.equal(first, 1); await special(); assert.equal(rideTold(p, "uber").filter(v => v > 0).length, 2);
}));
