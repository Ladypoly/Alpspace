import assert from "node:assert/strict";
import test from "node:test";
import * as C from "../src/curling.ts";
import { rack, wireCurling } from "../src/curlplay.ts";
import { LOUD, PATH, RIDE, START, makeJukebox, readLevel } from "../src/jukebox.ts";
import { PLACES, makePodium, readNames } from "../src/podium.ts";
import { SONGS, after, forMode, idOf, songOf, urlOf, type Song } from "../src/songs.ts";
import { readStage, wireToys } from "../src/toys.ts";

const none = () => Array<C.Spot | null>(C.STONES).fill(null);
function shared() { // two pages looking at one room
    const kept = new Map<string, unknown>(), watchers: [string, object, (v: unknown, live: boolean) => void][] = [];
    const page = () => { const self = {}; return {
        watch: (path: string, run: (v: unknown, live: boolean) => void) => void watchers.push([path, self, run]),
        read: async (path: string) => kept.get(path),
        share: async (path: string, v: unknown) => { const copy = JSON.parse(JSON.stringify(v)); kept.set(path, copy); for (const [p, , run] of watchers) if (p === path) run(copy, true); return true; },
    }; };
    return { page, kept };
}

test("songs: names in small letters, no song twice, one for every way to ride", () => {
    assert.ok(SONGS.length); assert.equal(new Set(SONGS.map(idOf)).size, SONGS.length);
    for (const s of SONGS) { assert.ok(s.title); if (s.file) { assert.match(s.file, /^[a-z0-9-]+\.mp3$/); assert.match(urlOf(s.file), /^https:\/\/.+\.mp3$/); } }
    for (const m of [0, 1, 2]) assert.ok(forMode(m)?.file); assert.equal(forMode(null), null); assert.equal(songOf("nothing"), null); assert.equal(after("nothing"), SONGS[0]);
});

const three: Song[] = [{ title: "A" }, { title: "B", file: "b.mp3" }, { title: "C", file: "c.mp3", mode: 0 }];
function box(store: ReturnType<ReturnType<typeof shared>["page"]>, was: [string, unknown][] = []) {
    const log = { riding: null as number | null, loud: -1, built: -1, playing: "", pressed: [] as string[], level: 0 }; let clock = 0, tick = () => {}, track = "b.mp3", wanted = false;
    const player = { play: () => { wanted = true; log.playing = track; }, pause: () => { wanted = false; log.playing = ""; }, choose: (id: string) => { track = id; return true; }, volume: (v: number) => { log.level = v; }, update: async () => {}, next() {}, previous() {}, dispose: async () => {},
        view: () => ({ wanted, playing: wanted, loading: false, track: { id: track, url: "" } }) };
    const kept = new Map<string, unknown>(was);
    return { log, kept, runsOut() { track = track === "b.mp3" ? "c.mp3" : "b.mp3"; tick(); }, fails() { wanted = false; log.playing = ""; }, tick: () => tick(), wait(ms: number) { clock += ms; },
        made: makeJukebox({ store, riding: () => log.riding, loud: n => { log.loud = n; }, press: b => log.pressed.push(b), built: g => { log.built = g; }, streams: Promise.resolve(player), storage: { read: k => kept.get(k), write: (k, v) => kept.set(k, v) }, first: START, songs: three, now: () => clock, every: run => { tick = run; } }) };
}
test("jukebox: quiet behind the talk in the hut, louder on the way down, and off stays off", async () => {
    const a = box(shared().page()), A = await a.made; await new Promise(r => setTimeout(r)); assert.equal(a.log.level, LOUD[START]); assert.ok(LOUD[START] <= .05); assert.ok(RIDE.length === LOUD.length && RIDE.every((g, i) => i === 0 ? g === 0 : g > LOUD[i] && g > RIDE[i - 1]));
    a.log.riding = 0; a.tick(); assert.equal(a.log.level, RIDE[START]); a.log.riding = null; a.tick(); assert.equal(a.log.level, LOUD[START]); A.quieter(); assert.equal(a.kept.get("alpspace.loud.v2"), START - 1);
    const b = box(shared().page(), [["alpspace.loud", 0]]), B = await b.made; assert.equal(B.level(), 0, "whoever had it off keeps it off"); B.louder(); assert.equal(b.kept.get("alpspace.loud"), null);
    const c = box(shared().page(), [["alpspace.loud", 5]]); assert.equal((await c.made).level(), START, "the old steps were too loud: start afresh");
});
test("jukebox: next is for everybody, loudness for oneself, and a joiner hears the running song", async () => {
    const room = shared(), a = box(room.page()), b = box(room.page()), A = await a.made, B = await b.made; await Promise.resolve();
    assert.equal(a.log.built, LOUD[START]); a.wait(9000); A.next();
    assert.equal(B.song().title, "B"); assert.equal(b.log.playing, "b.mp3"); assert.equal(b.log.built, 0);
    A.next(); assert.equal(B.song().title, "B", "a second press right after is not another song");
    B.louder(); assert.equal(B.level(), START + 1); assert.equal(A.level(), START);
    for (let i = 0; i < 9; i++) B.quieter(); assert.equal(B.level(), 0); assert.equal(b.log.playing, ""); assert.equal(b.log.loud, 0, "the light is out");
    const late = box(room.page()); assert.equal((await late.made).song().title, "B");
    a.tick(); a.runsOut(); assert.equal(B.song().title, "C", "whoever hears the end takes everyone to the next song"); a.runsOut(); assert.equal(B.song().title, "B", "and past the last file back to the first"); assert.equal(room.kept.get(PATH), "b.mp3");
    a.log.riding = 0; a.tick(); assert.equal(a.log.playing, "c.mp3", "a race has its own song"); assert.equal(A.song().title, "B", "the hut keeps its own"); a.tick(); a.runsOut(); assert.equal(A.song().title, "B", "a ride never changes the song in the hut");
    a.log.riding = null; a.tick(); assert.equal(a.log.playing, "b.mp3", "back in the hut, its song again");
    assert.equal(readLevel(99, 3), 3); assert.equal(readLevel("2", 3), 3);
});

test("songs: rides of one mode take turns through its songs", () => {
    const of = SONGS.filter(s => s.mode === 1); assert.ok(of.length > 1); assert.deepEqual(of.map((_, i) => forMode(1, SONGS, i)), of); assert.equal(forMode(1, SONGS, of.length), of[0]); assert.equal(forMode(null, SONGS, 3), null);
});
test("jukebox: a stream that gives up is tried again, later each time, and never while muted", async () => {
    const a = box(shared().page()), A = await a.made; await Promise.resolve(); a.wait(9000); A.next(); assert.equal(a.log.playing, "b.mp3");
    for (const pause of [2000, 2000]) { a.tick(); a.fails(); a.tick(); assert.equal(a.log.playing, "", "not at once"); a.wait(pause + 1); a.tick(); assert.equal(a.log.playing, "b.mp3"); }
    a.tick(); for (let i = 0; i < 9; i++) A.quieter(); a.tick(); a.wait(90_000); a.tick(); a.tick(); assert.equal(a.log.playing, "", "muted stays muted");
});
test("curling: a straight shot at the right power reaches the rings, soft ones and hard ones stay on the table", () => {
    let best = 0;
    for (let p = 0; p <= 20; p++) { const s = C.run(none(), 0, ...C.aimed(0, p / 20)), at = s.rest[0]!; assert.ok(at[0] > .5 && at[0] <= C.END, `${at[0]}`); best = Math.max(best, C.pointsAt(at)); }
    assert.equal(best, 3);
});
test("curling: the legs sent to the graph end where the shot ends", () => {
    const lie = none(); lie[4] = [2.3, .02]; lie[1] = [2.45, -.05];
    const s = C.run(lie, 0, ...C.aimed(.05, .9)); assert.ok(s.knocks.length, "it hits something");
    for (const i of [0, 1, 4]) { const l = s.legs.filter(q => q.stone === i).at(-1)!, v = Math.hypot(l.vx, l.vz), d = v * v / 2 / C.FRICTION, u = v || 1; assert.ok(Math.hypot(l.x + l.vx / u * d - s.rest[i]![0], l.z + l.vz / u * d - s.rest[i]![1]) < .012); }
    for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) { const a = s.rest[i], b = s.rest[j]; if (a && b) assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) > 2 * C.R - .004); }
    assert.ok(s.legs.length < 60, `${s.legs.length} messages`);
});
test("curling: every shot of a full table stays on it, and is the same twice", () => {
    let g = C.empty(); let most = 0;
    for (let round = 0; round < 40; round++) { g = C.empty(round);
        for (let n = 0; n < 8; n++) { g = C.thrown(g, "a", C.aimed(Math.sin(round * 7 + n * 3), (Math.sin(round * 3 + n * 11) + 1) / 2)); const s = C.last(g)!; most = Math.max(most, s.legs.length); assert.deepEqual(C.last(C.unpack(JSON.parse(JSON.stringify(C.pack(g))))!), s);
            for (const p of s.rest) if (p) assert.ok(Math.abs(p[1]) <= C.SIDE + .002 && p[0] <= C.END + .002 && p[0] >= C.BACK - .002, `${p}`); } }
    assert.ok(most < 90, `${most} messages in one shot`);
});
test("curling: turns", () => {
    let g = C.empty(); assert.ok(C.mayThrow(g, "a", 0)); g = C.thrown(g, "a", [1.2, 0]);
    assert.ok(C.mayThrow(g, "a", 0), "alone, one plays both sides"); g = C.thrown(g, "b", [1.2, 0]);
    assert.ok(C.mayThrow(g, "a", 0)); assert.ok(!C.mayThrow(g, "b", 0)); assert.ok(C.mayThrow(g, "c", 0), "a third may join a side"); assert.ok(C.mayThrow(g, "b", C.WAIT + 1), "nobody blocks the table by leaving");
    assert.equal(C.unpack({ n: 99 }), null); assert.equal(C.unpack("x"), null);
});
test("curling on two pages: one plays, the other sees the same, a joiner too", async t => {
    t.mock.timers.enable({ apis: ["setTimeout"] });
    const room = shared(); let clock = 0;
    const page = async (me: string, host = false) => { const seen: Record<string, number | string> = {}, log = { text: "", asked: 0 }; const c = await wireCurling({ store: room.page(), me: () => me, isHost: () => host, nameOf: u => u.toUpperCase(), here: () => true, say: x => { log.text = x; }, tell: (m, v) => { seen[m] = v; if (m === "Curl:ask") log.asked = Number(v); }, sound() {}, now: () => clock }); return { c, seen, log }; };
    const at = (p: { seen: Record<string, number | string> }) => String(p.seen["Curl0:go"]).match(/.{9}/g)!.map(Number);
    const a = await page("a", true), b = await page("b");
    assert.equal(at(b)[0], rack(0)[0]);
    a.c.press(); assert.equal(at(a)[0], 0); a.c.press(); assert.equal(a.log.asked, 1); a.c.hear("aim:100"); a.c.press(); assert.equal(a.log.asked, 2); a.c.hear("power:620");
    clock += 12_000; t.mock.timers.tick(12_000);
    assert.equal(at(b)[0], at(a)[0]); assert.ok(at(b)[0] > 1); assert.match(b.log.text, /Blue/);
    const late = await page("c"); assert.equal(at(late)[0], at(a)[0]); assert.equal(at(late)[4], 0);
    clock += 100_000; a.c.tick(); assert.equal(b.c.game().n, 0, "left alone it clears itself");
});

test("podium: six places, names for everyone, only names of players here, no confetti for a joiner", async t => {
    t.mock.timers.enable({ apis: ["setTimeout"] });
    const room = shared(), page = () => { const said: Record<string, string> = {}, told: string[] = []; return { said, told, p: makePodium({ say: (n: string, x: string) => { said[n] = x; } } as never, { store: room.page(), isHost: () => false, known: () => ["Anna", "Ben"], tell: m => told.push(m) }) }; };
    const a = page(), b = page(); await Promise.resolve(); a.p.show(["Anna", "Ben", "Rude words"]);
    assert.equal(b.said.PodiumName1, "Anna"); assert.equal(b.said.PodiumName3, "A rider"); assert.equal(b.told.length, 1); b.p.show(["Anna", "Ben", "Rude words"]); assert.equal(a.told.length, 1, "twice the same is one party");
    const late = page(); await new Promise(done => setImmediate(done)); assert.equal(late.said.PodiumName2, "Ben"); assert.equal(late.told.length, 0);
    a.p.show([]); assert.equal(b.said.PodiumName1, "1ST");
    const spots = Array.from({ length: PLACES }, (_, i) => a.p.spot(i + 1)!); for (const s of spots) assert.ok([s.x, s.y, s.z, s.yaw].every(Number.isFinite)); assert.ok(spots[0].y > spots[1].y && spots[1].y > spots[2].y); assert.equal(a.p.spot(PLACES + 1), null, "the seventh has no step");
    assert.equal(readNames(7), null); assert.equal(readNames({ names: "<b>x</b>", n: 1 })?.names[0], "bx/b");
});
test("toys: only stages that exist, and a ring goes to everyone once", async t => {
    t.mock.timers.enable({ apis: ["setTimeout"] });
    for (const bad of [null, undefined, -1, 9, 1.5, "x", {}]) assert.equal(readStage(bad, "Stick"), 0); assert.equal(readStage(3, "Stick"), 3); assert.equal(readStage(3, "Mug"), 0);
    const told: string[] = [], out: object[] = [], hooks = new Map<string, (d: unknown) => void>();
    const toys = await wireToys({ store: shared().page(), has: () => true, isHost: () => false, tell: (m, v) => told.push(`${m}=${v}`), shout: m => out.push(m), on: (n, e, run) => void hooks.set(`${n} ${e}`, run), now: () => 0 });
    hooks.get("Bell click")!(null); hooks.get("Bell click")!(null); assert.equal(out.length, 1); toys.hear({ i: 1 }); toys.hear({ i: "9" }); assert.ok(told.includes("Gong:hit=1"));
    hooks.get("Stick1 browser-message")!("stage:2"); assert.ok(told.includes("Stick1:look=2"));
});

test("the dog: a click near its nose, a hand from its own graph, a marshmallow, and what friends do", async () => {
    const hooks = new Map<string, (d: unknown) => void>(), told: string[] = [], out: Record<string, unknown>[] = []; let t = 10_000;
    const toys = await wireToys({ store: shared().page(), has: n => n === "Dog", isHost: () => false, tell: (m, v) => told.push(`${m}=${v}`), shout: m => out.push(m as Record<string, unknown>), on: (n, e, run) => void hooks.set(`${n} ${e}`, run), now: () => t, origin: { x: 0, z: -1250 } });
    const click = (x: number, z: number) => hooks.get("Dog click")!({ point: { x, z } }), says = (s: string) => hooks.get("Dog browser-message")!(s), last = () => out.at(-1)?.k;
    click(-1.5, -1260.3); assert.equal(told.at(-1), "Dog:hit=2"); assert.equal(last(), 2);
    t += 1000; click(-1.5, -1260.3); assert.equal(told.at(-1), "Dog:hit=1", "awake it is only stroked");
    t += 100; says("s:1"); assert.equal(out.length, 2, "not every move goes round"); t += 1000; says("s:1"); assert.equal(out.length, 3); assert.equal(told.length, 2, "its graph has done that already");
    says("f:1"); assert.equal(told.at(-1), "Dog:hit=3"); assert.equal(last(), 3);
    t += 1000; toys.hear({ i: 5, k: 3 }); assert.equal(told.at(-1), "Dog:hit=3"); t += 1000; toys.hear({ i: 5, k: "x" }); assert.equal(told.at(-1), "Dog:hit=1"); toys.hear({ i: 1, k: 3 }); assert.equal(told.at(-1), "Gong:hit=1");
});
