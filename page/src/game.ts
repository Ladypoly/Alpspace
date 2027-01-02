// One player's run: pick a mode, be carried to a board, count down, ride, land tricks, see the result, and back to the hut.
import { SAVE } from "./account.ts";
import { ahead, GROUND, LAKE } from "./bare.ts";
import { type Hot, makeFire, says } from "./fire.ts";
import type { ControlIntents, Mounts, TravelVeil } from "altspacevr-kit/features";
import type { DeviceStorage } from "altspacevr-kit/sdk";
import { Astray, GATE_BONUS, raced, Headway, Run, Spot, type P, type Shove } from "./run.ts";
import type { Slope } from "./slopes.ts";
import { covered, ways } from "./sure.ts";
import { BOOST as ACT_BOOST, POINTS as ACT_POINTS, makeActs } from "./acts.ts";
import { makeYields, TAKES as GIVES, yieldsOf } from "./yields.ts";
import { CRAWL, DEEP, SLOWED, SUNK, makeHazards, type Met, inward } from "./hazard.ts";
import { button, LATE, late, party, sign } from "./start.ts";
import { makeCoach } from "./coach.ts";
import { makeCalls, type Call } from "./call.ts";
import { makeStow } from "./stow.ts";
import { type Beacon, type HeatMode, makeHeats, type News, type Rider, ROLL, shortlist } from "./heat.ts";
import { credit, LINE, order, spot as place_ } from "./line.ts";
import type { Together } from "./together.ts";
import { makeHud } from "./hud.ts";
import { makeItems } from "./items.ts";
import { EDGE, makeLay, PADS, readLay, startOf, type Thing } from "./lay.ts";
import { inCave } from "./cave.ts";
import { facing, woodAt } from "./wood.ts";
import { makeSleds, readSled } from "./sled.ts";
import type { Maps } from "./maps.ts";
import { exitAt, makePractice, SIGN } from "./practice.ts";
import { SCHOOL_AT } from "./school.ts";
import { landedIn, type Landing, withLanded } from "./school.ts";
import { HUB, type World } from "./scene.ts";
import type { Choice } from "./table.ts";
import { BOARD_DOOR, BOARD_YAW, boardAt, cabOf, DOCK_STOP, gateAt, getOff, stationAt, type Travel } from "./travel.ts";
import {
    big, clock, designOf, DESIGNS, earnedSet, freshTracks, type Gear, type Progress, gearAt, secretOut, skinOpen, grabName, kindOf, MEDALS, nextUnlock, QUALITY, raceMedal, reachedGrab, readProgress,
    FILL, FLAP, POSES, SLED, STUNTS, WHEELIE_FROM, wheeliePoints, Scorer, TOY_SECONDS, toyFor, type Toy, specialFor, SPECIALS, TOP_COMBO, TRICK_MEDALS, trickMedal, unlocked, WORD, type Feat, type Landed, type Medal, GRIND_BOOST, grindPoints, type Special, type Stick,
} from "./tricks.ts";
import { HIDES, type Hide, hiddenOn, PAGES, pageOf, passed, PER_PAGE, PICTURE, type Specials as SpecialBoards } from "./special.ts";
import { GRAB, GRABS } from "./tricks.ts";
import { ENOUGH, FRESH_FOR, FULL, NEED, RACE_ENDLESS, Specials, UBER, WHOLE } from "./uber.ts";
import { hints, type Words } from "./words.ts";
import { CARS, type Cheer, LOOK as SEEN, makeWatch, type Race, type Seat, type Solo } from "./watch.ts";

export type Mode = 0 | 1 | 2;
export const MODE_NAMES = ["RACE", "TRICKS", "FREERIDE"] as const;
// Catch-up in a race: nothing up to 30 m behind the leader, the whole help from 200 m on. The ride graph fills the boost faster by it and pushes harder, never past what a boost always did
export const helpFor = (behind: number) => Math.max(0, Math.min(1, (behind - 30) / 170));
type Phase = "hut" | "boarding" | "count" | "ride" | "done" | "guest" | "watch" | "fan"; // fan: in the air of the wind tunnel; guest: sitting behind a friend on a sled; watch: in a lift chair behind friends who still ride
export interface Settings { steady: boolean; body: number /* 0 stick, 1 leaning, 2 arms */; music: boolean; items?: boolean /* things to pick up and snowballs; not said is yes */ }
export interface Wiring {
    world: World;
    slopes: readonly Slope[];
    slots: number;
    park?: readonly (readonly number[])[]; // where each board waits at the hut while nobody rides it
    mounts: Mounts;
    veil: TravelVeil;
    veilTiming: { closeMs: number; holdMs: number; openMs: number };
    maps: Maps;
    travel: Travel; // the cable car, for whatever is not here yet
    storage: DeviceStorage;
    settings: () => Settings;
    tell(message: string, value: number): Promise<void> | void; // straight to a graph on this machine
    shout(message: object): void; // to every page in the room
    sign?(lesson: string | null): void; // the sign TRICK SCHOOL stands at the trick ramp and shows this lesson; null: it is back at the hut
    specials?: SpecialBoards; // the boards and skis with a shape of their own, which come one by one
    words: Words;
    me(): string;
    nameOf?(uid: string): string;
    myName?(): string; // as the others see it
    present?(uid: string): boolean; // still in the room
    together?: Together; // the clock everybody shares
    alone?(): boolean; // nobody else in it: every board is this player's, whatever the app says
    turn(): number; // this player's place in the room's list: friends at one gate each reach for another board
    setGear(slot: number, gear: number): void;
    ranked(kind: "race" | "trick", slope: number): void;
    picked?(slope: number): void; // another mountain was chosen
    first?: Pick<Choice, "mode" | "course">; // what the table shows on arrival (table.ts)
    atTable?(): boolean; // in front of the table: only who stands there works it
    flown?(): void; // the board has left the feet: the key that picked the trick is no flip any more (keys.ts)
    warn?(text: string): void;
    saved?(): void; // progress was written down on this device: the account wants to hear of it (account.ts)
    chosen?(change: Partial<Choice>): void; // this player pressed a key on it
    podium?: { spot(place: number): (P & { yaw: number }) | null; show(names: string[]): void }; // where a race with others ends
}
export const LOOK = { tint: { r: .86, g: .92, b: 1 }, glow: { r: 1, g: 1, b: 1 } };
export const BLACK = { tint: { r: 0, g: 0, b: 0 }, glow: { r: 0, g: 0, b: 0 } }, SWITCH = { closeMs: 150, holdMs: 0, openMs: 280 }, TWICE = 1200; // back to the trick ramp's start: a black picture, no longer than the change takes; ms: a second press within it leads to the hut
export const CUT = { closeMs: 60, holdMs: 40, openMs: 140 }, BLINK = { closeMs: 110, holdMs: 40, openMs: 230 }, CARRY = { closeMs: 150, holdMs: 80, openMs: 280 }; // sitting down on the spot; being taken somewhere else
const SLIPS = 1.2; // seconds of ice under the board after a slippery patch
const STILL: ControlIntents = { moveX: 0, moveY: 0, turn: 0, jump: false, action: false, exit: false }; // a stick at rest
const HUT_GONE = 150; // how far down the crest has long hidden the hut
const NEAR_BY = 90; // metres along the hill in which a friend's special is told
const ECHO: Record<number, readonly (readonly [number, "cowbell" | "yeti" | "alphorn" | "edelweiss" | "storm"])[]> = { 1: [[.44, "yeti"]], 2: [[.22, "cowbell"], [.95, "cowbell"]], 6: [[.3, "edelweiss"]], 7: [[.75, "alphorn"]], 8: [[.1, "storm"]] }; // seconds into a special, and what sounds then
const VOICE: Record<string, "train" | "dragon"> = { "MIND THE TRAIN!": "train", "THE DRAGON BREATHES!": "dragon" }; // acts with a voice of their own
const SURE = .18; // s in the air after which a hop counts as a jump, for a special
const HOP = 250; // ms without a boost that are not yet its end
const NEXT_CAR = 6700; // ms before the gondola is back at the hut: until then the one that left is still going up the rope
const ALONE = 3400, CROWD = 3 /* riders from which on the medals' pace riders ride along: two friends race each other, and who is alone rides against the clock */, WIN_BONUS = 5000, TAP = 400, SHORT = 300, LEAVE = 5000, RESULT = 13_000, FRIENDS = 60_000, /* ms: how short a press on B still is a tap, how long it is held to go back to the hut, how long the result does, and how long at most it waits for friends still riding */ DOORS = 1500, FETCH = 30, NEAR = 1.5, STRAY = 90, /* tries for a board, metres from its place that are near enough, and metres nobody rides between two reports */ STROLL = 3500, AWAY = 16_000, START = 27; // START: where the graph has a board stop at the start (RideGraph.Line); // the gondola's doors, and how long until the next one stands there (tools/DockBuild.cs)
const pause = (ms: number) => new Promise<void>(done => setTimeout(done, ms));
const TRYING = 60_000, HELD = 45_000, LEFT_IN = 1500, BOXED = 3000, ADRIFT = 2000; // ms: how long boards are tried for somebody at the start; no step of getting on or off takes this long; alone in the travelling cabin; in the hut's with another group's gone; on no board in the middle of a run
const stickOf = (x: number, y: number): Stick => (Math.max(Math.abs(x), Math.abs(y)) < .4 ? "none" : Math.abs(x) > Math.abs(y) ? (x > 0 ? "right" : "left") : y > 0 ? "up" : "down");

export function makeGame(w: Wiring) {
    const { world, mounts } = w, way = ways(), wait = (ms: number) => way.on(pause(ms)), warn = (text: string) => (w.warn ?? console.warn)(text);
    let HINTS = hints(w.words); const hud = makeHud(world, () => `${w.words.keys ? "Mouse" : w.words.grip} + ${w.words.boost}`);
    const progress = freshTracks(readProgress(w.storage.read(SAVE)), Object.fromEntries(w.slopes.filter(s => !s.free).map(s => [s.id, s.course.finish])));
    let stand: { place: number; names: string[] } | null = null; // the step on the podium the last race earned
    let table = w.first?.course ?? (w.slopes[progress.slope]?.free ? 0 : w.slopes[progress.slope] ? progress.slope : 0); // the mountain on the table; the free ride has no place there: it is where you get to by just walking out
    let slope = w.slopes[table], course = slope.course, bellsOn = "";
    const best = () => (slope.id === "village" ? progress : progress[slope.id]);
    const ghosts = (v: number) => { if (slope.ghosts) void w.tell(`${slope.ghosts}:go`, v); };
    // the pace riders of the three medals: on the line while enough ride, off with them at GO. They go when the group gets small, and never turn up in the middle of a race
    let paced = 0; function pacers() {
        const many = mode === 0 && !slope.free && !practice.on() && heats.group().filter(r => r.phase !== "out").length >= CROWD, to = !many ? 0 : phase === "count" ? 1 : paced === 1 || paced === 2 ? 2 : 0;
        if (to !== paced) ghosts(paced = to);
    }
    // The start of a race and of a tricks run. Everybody stays where they got on until all stand on a board; then each one glides to a place of their own on the line, side by side, and waits there.
    // The graph steers the glide and lets go by itself at the agreed moment of the room's clock (tools/RideGraph.cs): no message has to arrive in time for that
    let stood = { x: 0, z: 0 }, lane: { x: number; back: number } | null = null, goat = -1, soon = false;
    const lined = () => mode !== 2 && !slope.free && !practice.on();
    function glide() {
        const at = heats.line(); if (!at || !lined() || busy || slot < 0) { if (goat >= 0 && !at) void toRide("goat", goat = -1); return; }
        if (!lane && heats.left() <= ROLL) { const p = lane = place_(slope.id, at.place, at.of); void toRide("atx", slope.at.x + p.x); void toRide("atz", slope.at.z - p.back); void toRide("lane", 1); world.sound("cowbell"); }
        const to = at.at === null ? -1 : at.at / 1000; if (lane && to !== goat) void toRide("goat", goat = to); // somebody got off their board: all wait on the line until it is settled anew
        if (!soon && heats.left() < 160) { soon = true; setTimeout(() => { soon = false; if (phase === "count") for (const n of heats.tick()) heard(n); if (phase === "count") glide(); if (phase === "count" || phase === "ride") pacers(); }, heats.left()); } // on the dot, not at the next look
    }
    const there = (p: P): P => ({ x: p.x + slope.at.x, y: p.y + slope.at.y, z: p.z + slope.at.z }); // as seen from the hut
    const seen = (p: P): P => there(slope.bend.at(p)); // the same for a place on the course, which is kept in straight metres
    let phase: Phase = "hut", mode: Mode = 0, slot = -1, busy = false, switching = false;
    const roams = () => mode === 2 && !!course.open; // a whole mountain to stand still on
    let run = new Run(course), scorer = new Scorer(), startAt = 0, goAt = 0, countShown = -1, hint = 0, doneAt = 0;
    let boost = 0, st = 0, speed = 0, launched = 0, carried = false, icy = false, slipEnds = 0, lifted = 0, soft = 0, seenAt: P | null = null, clear = 0; // clear: reports of snow since the last bare spot, so small gaps in the rock never flicker
    let topSpeed = 0;
    let stick = { x: 0, y: 0 }, held: ControlIntents | null = null;
    let grabs: string[] = [], grabAt = 0, grabbed = 0, grabHand = -1, asked: { hand: number; at: number } | null = null;
    let rolled = 0, leaned: Stick = "none", stillAt = 0; const grips = new Set<number>();
    let special: { move: Special; from: number; whole: boolean } | null = null, pressedAt = -Infinity, cues = 0, cued = false; // pressedAt: the boost button went down in the air; cued: this jump has already said that a special is ready
    const specials = new Specials();
    /** how much of the special is done */
    const done = () => (special ? (now() - special.from) / (special.move.seconds * 1000) : 0);
    const counted = () => { void toRide("count", specials.count); void toRide("endless", specials.endless(secs()) ? 1 : 0); }; // the dots beside the bolt, and a boost that costs nothing
    const noSpecial = () => { special = null; void toRide("uber", 0); };
    let exitSince = 0, exitTicks = 0, homeAt = 0, slide = 0, helped = 0, helping = 0, cheeredOn = false, invited = "", steered = 0, shown = 0; const spot = new Spot(), headway = new Headway(), astray = new Astray(); let hill = 0, beside = 0;

    const now = () => performance.now();
    const secs = () => now() / 1000;
    const save = () => { w.storage.write(SAVE, progress); w.saved?.(); };
    let handed: { next: (now: Progress) => Progress; news: boolean } | null = null; // what the account knows, until its rider stands at the hut
    const calls = makeCalls({ me: w.me, now, say: c => w.shout(c) });
    const heats = makeHeats({ me: w.me, now, counts: uid => watch.rides(uid), say: b => w.shout(b), ...(w.together ? { room: w.together } : {}), line: (on, all) => order(w.slopes[on]?.id ?? "", all), present: w.present, hold: aboard => calls.hold(aboard), gear: () => progress.gear });
    const watch = makeWatch({ me: w.me, now, say: m => w.shout(m), name: uid => w.nameOf?.(uid) ?? "A rider", races: () => heats.under(), finish: c => w.slopes[c]?.course.finish ?? 0, present: w.present });
    // the racks in the gondola (stow.ts): the gear of all who ride along, and one's own wherever one stands in a car. A car that has just left takes along what stood in it
    const stow = makeStow((place, gear) => { w.specials?.wantGear(gear); void w.tell("CarGear:put", place * 100 + gear + 1); });
    function rack() {
        const all = heats.racked(), mine = w.travel.inside() || inCar; if (!all.length && !mine && phase === "hut" && now() < awayUntil - NEXT_CAR) return;
        stow.show(mine && !all.some(r => r.uid === w.me()) ? [...all, { uid: w.me(), gear: progress.gear }] : all, w.me());
    }
    const teach = () => makeCoach(course.lips ?? [], w.words, progress.learned, all => { progress.learned = all; save(); });
    let coach = teach(), hot = 0;
    const did = (skill: Parameters<typeof coach.did>[0]) => { if (practice.on()) return; if (phase === "ride" && mode !== 1 && coach.did(skill)) hud.pop("GOT IT!", "", 1, 2); else if (phase === "ride") coach.did(skill); };
    const acts = makeActs({ tell: w.tell, shout: w.shout, now: () => secs() });
    let yields = makeYields(course.line), hazards = makeHazards(course), deep = 0; // until when this rider ploughs through deep snow
    const toRide = (message: string, value: number) => w.tell(`Ride${slot}:${message}`, value);
    const th = (n: number) => `${n}${n % 100 > 10 && n % 100 < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] ?? "th"}`; // 1st, 2nd …
    // a free ride from a place in the snow: where it starts, on a sled or not, and whether it had to be moved there. Every free ride stands still until its rider pushes forward; eased: the stick was let go of since sitting down
    let from: P | null = null, sled = false, shifted = false, eased = false, yard = false; // yard: riding about in front of the hut, the run has not begun
    let planks: number | null = null; // came onto wood on the free ride and gets off right there, looking this way
    const lay = makeLay({ now, tell: (m, v) => void w.tell(m, v), sign(i, at, kind) {
        const pad = `LayPad${i || ""}`, text = `LayText${i || ""}`; if (!world.has(pad)) return; world.show(pad, !!at); world.show(text, !!at); if (!at) return;
        void world.place(pad, { ...at, y: at.y + .45 }, 0); void world.place(text, { x: at.x, y: at.y + 1.05, z: at.z + .2 }, 0); world.say(text, `<b>CLICK IT AND RIDE</b>${kind === 2 ? "\n<size=62%>Two friends can ride along</size>" : ""}`);
    } });
    let spots = 0; while (spots < w.slots && world.has(`SledSpot${spots}`)) spots++;
    const sleds = makeSleds({ me: w.me, now, shout: w.shout, present: w.present, rides: i => mounts.view(i).rider, spots, spot(i, at) { world.show(`SledSpot${i}`, !!at); if (at) void world.place(`SledSpot${i}`, { ...at, y: at.y - .49 }, 0); }, hop() { if (phase === "guest" && !busy) void carry(SWITCH, async () => { for (let i = 0; i < 20 && sleds.with() && (i < 3 || !sleds.stands()); i++) await wait(100); }, BLACK); }, act: n => { if (phase === "guest" && seatedAt >= 0) void w.tell(`Ride${seatedAt}:act`, n); } });

    // the trick ramp beside the terrace: practice.ts
    const practice = makePractice({
        w: w.words, get flat() { return w.words.keys; }, get sled() { return sled; }, body: () => Number(w.settings().body) || 0, gear: () => kindOf(progress.gear), storage: w.storage, now, say: world.say, show: world.show, ghost: w.tell, ride: toRide, pop: hud.pop, rest: hud.rest, sound: world.sound, shout: w.shout, me: w.me, slot: () => slot, present: uid => w.present?.(uid) ?? true,
        sign: lesson => w.sign?.(lesson),
        // one sign for both places: on posts beside this player's lane while they are at the ramp, at the hut for the rest of the time. Everybody has their own
        board(at) { if (at && world.has("PracticeBoard")) void world.place("PracticeBoard", at, at.yaw); if (!world.has("School")) return; const to = at ?? SCHOOL_AT; void world.place("School", to, to.yaw); void w.tell("School:size", at ? SIGN : 1); },
        hush: () => hud.wipe(), back: () => void backUp(), there: atTop, off: () => mounts.dismount(),
    });
    // what is picked up on the way, and the snowballs that riders throw
    const items = makeItems({
        tell: w.tell, shout: w.shout, now: () => secs(), place: (name, at) => (world.has(name) ? world.place(name, seen(at), slope.bend.yaw(at)) : undefined), show: (name, on) => { if (world.has(name)) world.show(name, on); },
        rider: i => mounts.view(i).rider, name: uid => w.nameOf?.(uid) ?? "A rider", pop: hud.pop, sound: world.sound, buzz: world.buzz, boost: v => void toRide("boost", v), slow: v => void toRide("blow", v),
        pay: (name, points) => { if (phase === "ride") scorer.act(name, points, secs()); }, double: until => { scorer.double = until; }, get button() { return w.words.use; },
        random: Math.random, label: text => world.say("HudUse", text), pull: v => void toRide("haul", v), slip: () => { slipEnds = secs() + SLIPS; }, ducking: () => stick.y > .5,
        standing: () => { const { place, of } = heats.place(); return { place: Math.max(1, place), of: Math.max(1, of), gap: heats.behind(), race: mode === 0 }; },
        gap: uid => { const all = heats.group(), me = all.find(r => r.uid === w.me()), r = all.find(q => q.uid === uid); return r && me && r.phase === "ride" ? r.z - me.z : null; },
        ahead: reach => { const all = heats.group(), me = all.find(r => r.uid === w.me()); if (!me) return null; const next = all.filter(r => r.uid !== me.uid && r.phase === "ride" && r.z > me.z + 4 && r.z < me.z + reach).sort((a, b) => a.z - b.z)[0]; if (!next) return null; for (let i = 0; i < w.slots; i++) if (mounts.view(i).rider === next.uid) return i; return null; },
    });

    // --- the hut's words ---
    function hut() {
        shelve();
        const mine = best(), r = raceMedal(mine.race || 1e9, slope.times), t = trickMedal(mine.trick);
        best3 = [mine.race ? `Best ${clock(raced(mine.race, course.gates.length))}  ${MEDALS[r]}` : `Bronze: ${clock(raced(slope.times[0], course.gates.length)).slice(0, -3)}`,
            mine.trick ? `Best ${big(mine.trick)}  ${MEDALS[t]}` : `Bronze: ${big(TRICK_MEDALS[0])}`, `Cowbells ${mine.bells.length} / ${course.bells.length}`];
        signs();
        const next = nextUnlock(progress.career);
        world.say("Specials", "<size=128%>" + SPECIALS.map(s => (progress.career >= s.unlock ? `<color=#FFD640>${s.name}</color>  ${s.way}` : `<color=#FFFFFF66>${s.name}  ${big(s.unlock)}</color>`)).join("\n") + `\n<size=80%>Career ${big(progress.career)}${next ? "" : "  ALL YOURS"}</size></size>`);
    }
    // the wall of boards and skis: all designs side by side, and the one looked at turning large in the frame next to it
    let look = designOf(progress.gear), kind: Gear = kindOf(progress.gear), fresh = false, page = pageOf(look); const shaped = (design: number) => w.specials?.ready(design) ?? design < PER_PAGE;
    function shelve() {
        const d = DESIGNS[look], open = skinOpen(progress, look), mine = open && designOf(progress.gear) === look;
        page = pageOf(look); void w.tell("Rack:page", page); void w.tell("Rack:open", earnedSet(progress, page)); void w.tell("Rack:kind", kind === "skis" ? 1 : 0); void w.tell("Rack:pick", designOf(progress.gear) - page * PER_PAGE); void w.tell("Rack:take", designOf(progress.gear)); /* only what is chosen comes off the wall */ void w.tell("Rack:show", gearAt(kind, look) + (shaped(look) ? 0 : PICTURE));
        if (open && !shaped(look)) { const it = look; void w.specials?.want(it).then(ok => { if (ok && look === it && phase === "hut") shelve(); }); } // its shape is on its way
        world.say("RackPage", PAGES > 1 ? `<b>${page ? "SPECIALS" : "BOARDS AND SKIS"}</b>\n<size=70%>${page + 1} / ${PAGES}   Click for more</size>` : ""); world.show("KindBoardLit", kind === "board"); world.show("KindSkisLit", kind === "skis");
        const below = mine ? `<color=#FFD640>${fresh ? "NEW!  " : "YOURS"}</color>   Grab it, right here` : open ? `<color=#FFD640>${fresh ? "NEW!  " : ""}Click it to choose it</color>` : `<color=#BFE2FF>To earn: ${d.need}${d.far ? `   ${d.far(progress)}` : ""}</color>`;
        world.say("GearCard", `<b>${d.name}</b>\n<size=52%>${below}</size>`);
    }
    // boards or skis: the wall turns round, and who already rides this design goes on riding it
    function pickKind(to: Gear) {
        if (phase !== "hut") return;
        kind = to; if (kindOf(progress.gear) !== to) { progress.gear = gearAt(to, designOf(progress.gear)); save(); }
        world.sound("click"); shelve();
    }
    // every trick landed, on a mountain or the ramp, gets its mark on the board TRICK SCHOOL
    const marked = (l: Landing) => { const next = withLanded(progress.landed, landedIn(l, sled ? "sled" : kindOf(progress.gear))); if (next !== progress.landed) { progress.landed = [...next]; save(); } };
    const feat = (f: Feat) => { if (!progress.feats.includes(f)) progress.feats.push(f); };
    // the keys on the table set what this player wants to ride, RIDE calls the gondola: it is theirs for ten seconds (call.ts). Its sign says where it goes, who is in it and when it leaves
    let best3 = ["", "", ""], want: Mode = w.first?.mode ?? 0, aboard = false, awayUntil = 0;
    // the table answers only who stands in front of it, and says so to the others
    let tableSays = { text: "", until: 0 }; const onTable = (text: string) => { world.sound("miss"); tableSays = { text, until: now() + 3500 }; signs(); };
    const touch = () => { if (w.atTable?.() ?? true) return true; onTable("Stand in front of the table"); return false; };
    // news for this player alone at the hut, in front of their eyes for a moment
    let newsEnds = 0, newsStays = false; const tellMe = (line: string, sub = "", seconds = 4, stays = false /* on the mountain as well */) => { newsStays = stays; world.say("HudNews", `<b>${line}</b>${sub ? `\n<size=62%>${sub}</size>` : ""}`); newsEnds = now() + seconds * 1000; };
    const NO_BOARD = ["ALL BOARDS ARE OUT", "One is back in a minute"] as const;
    function signs() {
        const dock = heats.docked(), away = now() < awayUntil, held = calls.held();
        world.say("ModeInfo", best3[want]); for (const m of [0, 1, 2]) world.show(`ModeLit${m}`, want === m);
        world.say("RideInfo", now() < tableSays.until ? tableSays.text : button({ dock, held, line: calls.waiting(), aboard, away, mine: trip() }));
        world.say("DockSign", sign({ dock, held, aboard, away, mine: held?.mine ? held : trip() /* a called gondola goes where it was called for, whatever others choose since */, course: i => w.slopes[i]?.name ?? "", mode: i => MODE_NAMES[i] ?? "" }));
        world.say("DockInfo", aboard && dock ? `<b>${w.slopes[dock.course]?.name ?? ""}   ${MODE_NAMES[dock.mode]}</b>\n${dock.riders} on board   <color=#FFD640>Leaves in ${Math.ceil(dock.left / 1000)}</color>` : "");
    }
    let pointed = false, inCar = false;
    const trip = () => ({ mode: want, course: table }), here = () => now() >= awayUntil;
    const point = (on: boolean) => { if (on !== pointed) world.show("DockArrow", pointed = on); };
    function pickMode(m: Mode) { if (phase !== "hut" || busy || aboard || !touch()) return; world.sound("click"); want = m; other(); signs(); w.chosen?.({ mode: m }); }
    // another choice at the table: a gondola that waits for this player follows it, one that others called does not
    function other() { if (!heats.docked()) calls.change(trip()); if (!calls.held()?.mine) point(false); }
    // the big button. Pressed once more it carries this player into the gondola: nobody has to walk
    function ride() {
        if (phase !== "hut" || busy || aboard || w.travel.busy() || !touch()) return;
        if (inCar) { boarded(); return; } // whoever came back and still stands in the gondola rides from there
        if (freeSlot() < 0) { onTable("All boards are out. One is back soon"); return; }
        const got = calls.press(trip(), heats.docked(), here()); if (got === "in" || (got === "join" && pointed)) { void stepIn(); return; }
        world.sound(got === "line" ? "beep" : "gate"); point(got !== "line"); signs();
    }
    function called() {
        const is = calls.tick(heats.docked() !== null, here()); if (is === "yours") { world.sound("gate"); point(true); } else if (is === "over") { point(false); world.sound("miss"); }
    }
    // stepping in, and out again before it leaves
    function boarded() {
        inCar = true; if (phase !== "hut" || busy || aboard || w.travel.busy()) return;
        if (freeSlot() < 0) { world.sound("miss"); tellMe(...NO_BOARD); return; }
        const to = calls.held() ?? trip(); aboard = true; heats.dock(to.mode as HeatMode, to.course); calls.drop(); world.sound("click"); world.show("DockLeave", true); point(false); signs();
    }
    function steppedOut() { inCar = false; if (!aboard) return; aboard = false; world.show("DockLeave", false); if (heats.aboard()) heats.leave(); signs(); }
    // a click on the gondola or its sign does the same, from anywhere on the terrace, seated and with one hand
    let early = false; // pressed while still arriving: it counts once the player stands at the hut
    async function stepIn() {
        if (phase !== "hut" || busy || aboard) return; if (w.travel.busy()) { early = true; world.sound("click"); return; } if (now() < awayUntil) { world.sound("miss"); return; }
        busy = true; await carry(BLINK, async () => { await world.teleport(boardAt(w.turn()), BOARD_DOOR); }); busy = false; boarded();
    }
    function goNow() { if (!aboard) return; if (calls.hold(heats.group().map(r => r.uid)) > 0) { world.sound("miss"); return; } world.sound("click"); heats.push(); } // not without the one who called it
    // everyone at the hut sees it go and the next one come
    // mine: this player rides in it. One that leaves with others stays for whoever stands in it or is just arriving in it: it would shut on them and fly off without them. The graph looks for itself, too (Dock:away)
    function leaves(mine = true) { if (!mine && (inCar || w.travel.busy())) return; awayUntil = now() + AWAY; void w.tell(mine ? "Dock:go" : "Dock:away", 1); }
    let due = false; // it left in a moment in which this player was busy
    async function depart() {
        const trip = heats.trip(); if (!trip) return; if (busy) { due = true; return; } if (phase !== "hut") { heats.leave(); return; }
        const mates = heats.group(), place = mates.map(r => r.uid).sort().indexOf(w.me()); if (trip.course !== slope.index) pickSlope(trip.course, true);
        busy = true; aboard = false; inCar = false; mode = trip.mode; phase = "boarding"; offAt = now(); world.show("DockLeave", false); world.sound("go"); leaves(); await wait(DOORS); world.sound("cowbell");
        if (!await w.travel.to(slope.id, undefined, undefined, { ...cabOf(trip.id, place, mates.length > 1 ? `With ${names(mates)}` : MODE_NAMES[mode]), hold: () => { const late = heats.missing(); return late.length ? `WAITING FOR ${late.length > 1 ? `${late.length} RIDERS` : short(late[0].name).toUpperCase()}` : ""; } })) { heats.leave(); phase = "hut"; await homeward(); indoors(); busy = false; hut(); tellMe("THE SLOPE DID NOT ARRIVE", "Please try the gondola again"); return; }
        const at = slope.station; if (!at) { await mount(CARRY); return; } gate = gateAt(at, slope.homes[0] ?? at, Math.max(0, place)); // their board waits where they step down
        world.say("StationSign", `<b>${slope.name}</b>\n${MODE_NAMES[mode]}`); world.say("StationTrip", "ARRIVING"); await w.travel.alight(stationAt(there({ x: at[0], y: at[1], z: at[2] })), place, slope.index, async () => { laid = lay_(); });
        const walked = await new Promise<boolean>(done => { offCar = done; void wait(STROLL).then(() => done(false)); }); offCar = () => {}; if (walked) { world.sound("land"); world.buzz(.4, .1); } await mount(!walked ? BLINK : gate && Math.abs(gate.x - at[0]) < 1 ? null : CUT); gate = null; // whoever steps out is on the board at once, the others a moment later
    }
    let offCar = (_walked: boolean) => {}, gate: { x: number; y: number; z: number; row: number } | null = null, laid: Promise<void> | null = null; // the board in front of the gondola, and getting it there while the car still arrives
    let trying = 0; // until when
    const lay_ = async () => { const tried = new Set<number>(); trying = now() + TRYING; for (slot = freeSlot(); slot >= 0 && now() < trying; slot = freeSlot(tried)) { if (await ready()) return; tried.add(slot); } };
    const short = (name: string) => (name.length > 16 ? `${name.slice(0, 15)}…` : name);
    let offAt = 0; // when the gondola left. The small list on its wall says who is still loading, once that takes long
    function roster() { world.say("CarLate", phase === "boarding" && w.travel.inside() && !slope.free && now() - offAt > LATE ? late(heats.group(), w.me()) : ""); }
    const homeward = (leave?: () => Promise<void>, step?: P & { yaw: number; here?: boolean }) => { awayUntil = 0; return w.travel.home(w.turn(), leave, step); };
    // from here on the board: in the cabin, or at the hut's door
    async function mount(how: typeof BLINK | null) { const on = await seat(how); w.travel.out(); if (!on) await ashore(); else if (mode === 2) heats.leave(); busy = false; if (on) await jumpedOff(); }
    function pickSlope(i: number, quiet = false) {
        const to = w.slopes[i]; if (!to || phase !== "hut" || (!quiet && (busy || aboard || to.free || !touch()))) return;
        if (to !== slope) { slope = to; course = to.course; coach = teach(); run = new Run(course); w.picked?.(i); }
        if (quiet) return; // a trip: the table keeps what was chosen on it
        table = progress.slope = i; save(); void w.tell("Map:show", i); world.sound("click"); other(); hut(); w.chosen?.({ course: i });
    }
    // somebody else pressed a key on the table: it shows that here, too. A gondola this player called keeps its trip
    function shows(c: Pick<Choice, "mode" | "course">) {
        if (!idle()) return; want = c.mode; if (c.course !== table) { table = c.course; pickSlope(table, true); void w.tell("Map:show", table); } hut();
    }
    const idle = () => phase === "hut" && !busy && !aboard && !w.travel.busy(); // at the hut, and not on the way
    function pickGear(design: number) {
        if (phase !== "hut" || !DESIGNS[design]) return;
        look = design; fresh = false; const open = skinOpen(progress, design); if (open) { progress.gear = gearAt(kind, design); save(); }
        world.sound(open ? "click" : "miss"); shelve();
    }

    // the wall has twelve places: which design hangs there depends on the page
    const pickPlace = (place: number) => pickGear(page * PER_PAGE + place);
    function turnPage() {
        if (phase !== "hut" || PAGES < 2) return; const to = (page + 1) % PAGES, own = designOf(progress.gear);
        look = pageOf(own) === to ? own : to * PER_PAGE; fresh = false; world.sound("click"); shelve();
    }

    // --- getting on ---
    // the free board nearest to the middle of the first row (RideBuild.Stand)
    function freeSlot(tried?: Set<number>) {
        const row = Array.from({ length: w.slots }, (_, i) => i), first = w.turn() % w.slots; // each player has a board of their own to try first, however the others come and go
        return [...row.slice(first), ...row.slice(0, first)].find(i => mounts.view(i).rider === null && !tried?.has(i)) ?? -1;
    }
    const carry = (how: typeof BLINK | null, move: () => Promise<void>, look = LOOK) => { if (!how) return way.on(move()); /* a step away: nothing to hide */ Object.assign(w.veilTiming, how); return way.on(covered({ wait: pause, warn }, "a change of place", m => w.veil.carry(look, m), move)); };
    // The boards belong to whoever was in the room first, and stand where that player's app has them: at the hut. So nobody sits down before the board
    // is theirs and has stood at the start twice in a row. Sitting down sooner, the rider was pulled back to the hut's place, with no hut there.
    let where: { own: boolean; far: number } | null = null;
    async function fetched() {
        for (let i = 0, good = 0; i < FETCH; i++) {
            const { rider, mine } = mounts.view(slot); if (rider !== null && !mine) return false; // never pull a board from under somebody
            if (!good && i % 4 === 0) await toRide("home", 1);
            await wait(90); where = null; await toRide("where", 1); for (let k = 0; k < 6 && !where; k++) await wait(30);
            const w_ = where as { own: boolean; far: number } | null; good = w_ && (w_.own || w.alone?.()) && w_.far < NEAR ? good + 1 : 0; if (good > 1) return true;
        }
        return false;
    }
    async function ready(at?: { position: P; yaw: number }) {
        const s = w.settings(), h = gate && !at ? [gate.x, gate.y, gate.z] : from && !at ? [from.x, from.y, from.z] : slope.homes[slot], gear = sled ? SLED : progress.gear, way = at ? slope.bend.yaw(at.position) : 0; if (at) await world.place(`Home${slot}`, seen(at.position), at.yaw + way); else if (h) await world.place(`Home${slot}`, there({ x: h[0], y: h[1], z: h[2] }), 0);
        if (blown) await world.place(`Home${slot}`, blown, blown.yaw);
        if (!await fetched()) return false;
        hill = way; await toRide("hill", way); await toRide("comfort", s.steady ? 1 : 0); await toRide("pull", slope.pull ?? 9.8); await toRide("gap", course.cracks?.length ? .9 : 2.2); await toRide("pad", 0); await toRide("atz", slope.at.z + (gate ? gate.row : from ? from.z - START : (h?.[2] ?? 0) - (slope.homes[0]?.[2] ?? h?.[2] ?? 0))); /* every row rolls forward by as much as the first one */ lane = null; goat = -1; await toRide("lane", 0); await toRide("goat", -1); if (lined() && !at && h) { stood = { x: h[0], z: h[2] }; await toRide("atz", slope.at.z + h[2] - LINE); } /* until all are here */ await toRide("twod", w.words.keys ? 1 : 0); await toRide("body", s.body); await toRide("hold", at ? 0 : 1); await toRide("gear", gear); for (const [k, p] of rings().entries()) if (p) { await toRide("ringx", p[0] / 100); await toRide("ringy", p[1] / 100); await toRide("ringz", p[2] / 100); await toRide("ringput", k); } // the grab places where this player put them
        w.setGear(slot, gear); w.specials?.wantGear(gear);
        await wait(120); return true;
    }
    async function board() {
        mounts.ride(slot);
        for (let i = 0; i < 70 && mounts.riding() !== slot; i++) { const v = mounts.view(slot); if (v.rider !== null && !v.mine) return false; await wait(100); } // someone was quicker
        return mounts.riding() === slot;
    }
    // The wind tunnel behind the terrace: on one's own board in its air for as long as one likes, every trick and grab, one rider at a time. The jump button there
    // switches to putting the five grab places where this player's hands want them (kept on the device), and back
    const FAN = { x: -14, y: 4.2, z: -7, yaw: 0 }, SETUP = { x: 7.4, y: 1, z: 3.27, yaw: 97 } /* before the trick board */, RINGS = "alp.rings", PLACE = ["LEFT", "NOSE", "TAIL", "RIGHT", "BETWEEN"];
    let blown: typeof FAN | null = null, setting = false /* the switch on the trick board: on the board, the rings out */, flownBy = -Infinity, beat = -Infinity, ring_ = 0;
    const rings = (): (number[] | null)[] => { const r = w.storage.read(RINGS); return Array.isArray(r) ? r.slice(0, 5).map(p => (Array.isArray(p) && p.length === 3 && p.every(Number.isFinite) ? p : null)) : []; };
    const where_ = (p: number[] | null | undefined) => (p ? `${p[0]} ${p[1]} ${p[2]}` : "as it was");
    const inFan = (line: string, sub: string, seconds = 900) => tellMe(line, sub, seconds, true);
    function card() { inFan(setting ? "PLACE YOUR GRAB POINTS" : "WIND TUNNEL", setting ? `Grip a ring, move it, let go.  ${w.words.jump}: done` : `Hold ${w.words.leave}: get off`, setting ? 900 : 7); }
    function setRings(on: boolean) { endGrab(); setting = on; void toRide("fanset", on ? 1 : 0); world.sound("click"); card(); }
    function ringPut(k: number, p: number[]) { const all = Array.from({ length: 5 }, (_, i) => rings()[i] ?? null); all[k] = p; w.storage.write(RINGS, all); world.sound("click"); inFan(`${PLACE[k]}: ${where_(p)}`, all.map((q, i) => `${PLACE[i]} ${where_(q)}`).join("  |  ")); }
    async function bounce() { busy = true; await carry(BLINK, async () => { await world.teleport(exitAt(0), 0); }); busy = false; } // back up on the terrace
    async function flyIn(jumped = false /* they are in the air over it, not clicking it from the terrace */, setup = false /* not into the fan: before the trick board, to put the grab places */) {
        if (busy || phase !== "hut" || aboard || w.travel.busy()) return; if (!setup && now() - flownBy < 3000) { world.sound("miss"); tellMe("SOMEONE IS FLYING", "One at a time in the wind tunnel"); if (jumped) await bounce(); return; } if (freeSlot() < 0) { world.sound("miss"); tellMe(...NO_BOARD); if (jumped) await bounce(); return; }
        steppedOut(); calls.drop(); busy = true; mode = 2; const h = lay.held(); shifted = false; sled = false; from = null; if (h && h.kind !== 2) wears(h); lay.away(true); point(false); world.sound("click"); phase = "boarding"; blown = setup ? SETUP : FAN;
        const on = await seat(BLINK); blown = null; if (!on) { await ashore(); busy = false; return; }
        phase = "fan"; st = 1; launched = secs(); setting = false; noSpecial(); grabs = []; grabHand = -1; items.stop(); await toRide("fan", 1); await toRide("boost", 1); await toRide("endless", 1); await toRide("hold", 1);
        hud.wipe(); world.show("Hud", true); if (setup) setRings(true); else card(); busy = false; await jumpedOff();
    }
    // out of the hut on foot, past the gates: no track, no clock, one big mountain down to the lake
    // on a place in the snow, or from the gates; whoever carries something over the edge rides that
    async function wander(place: P | null = null, two = false, moved = false) { const wild = w.slopes.find(s => s.free); if (!wild || busy || phase !== "hut" || w.travel.busy()) return; if (freeSlot() < 0) { world.sound("miss"); tellMe(...NO_BOARD); return; }
        steppedOut(); calls.drop(); pickSlope(wild.index, true); busy = true; mode = 2; const h = place ? null : lay.held(); if (h?.kind === 2) { place = startOf({ x: 6.6, y: 0, z: 19 }).at; two = true; } else if (h) wears(h); from = place; sled = two; shifted = moved; lay.away(true); point(false); world.sound("click"); phase = "boarding"; const here = w.maps[slope.id].ready();
        if (!await w.travel.to(slope.id)) { phase = "hut"; sled = false; from = null; await homeward(); indoors(); busy = false; tellMe("THE SLOPE DID NOT ARRIVE", "Please try again"); return; }
        const rode = w.travel.inside(); if (rode) await w.travel.alight(DOCK_STOP, w.turn()); await mount(here || rode ? BLINK : CARRY);
    }
    // whoever jumps off the terrace into the run-out of the trick ramp lands on a board there: a free ride that stays on the ramp and counts for nothing
    async function practise() {
        const wild = w.slopes.find(s => s.free); if (!wild || busy || phase !== "hut" || w.travel.busy()) return; if (freeSlot() < 0) { world.sound("miss"); tellMe(...NO_BOARD); busy = true; await carry(BLINK, async () => { await world.teleport(exitAt(0), 0); }); busy = false; return; }
        steppedOut(); calls.drop(); pickSlope(wild.index, true); busy = true; mode = 2; const h = lay.held(); shifted = false; sled = h?.kind === 2; if (h && !sled) wears(h); /* whoever carries something over the rail rides that */ from = practice.enter(w.turn()); lay.away(true); point(false); world.sound("click"); phase = "boarding";
        if (!await w.travel.to(slope.id)) { practice.leave(); phase = "hut"; sled = false; from = null; await homeward(); indoors(); busy = false; tellMe("THE RAMP DID NOT ARRIVE", "Please try again"); return; }
        if (w.travel.inside()) await w.travel.alight(DOCK_STOP, w.turn()); await mount(BLINK);
        if (practice.dropping() && slot >= 0 && mounts.riding() === slot) { phase = "ride"; launched = 0; startAt = now(); practice.slide(); from = practice.place(); /* from here on the stopping line is the one at the top */ void toRide("atz", slope.at.z + from.z - START); void toRide("hold", 0); }
    }
    // back to the trick ramp's start (the leave button, or whoever lies in the crevasse), or to the hut: the picture goes black, off the board, the same board at its place, on again, and the picture comes back.
    // Nothing moves in front of the eyes. A second press on the way there turns it into the way to the hut, in the same black
    let pressedB = -Infinity, hopping = false, hutward = false;
    async function backUp(toHut = false) {
        if (busy || (phase !== "ride" && !(toHut && phase === "count"))) return; busy = switching = hopping = true; hutward = toHut; if (!practice.on() && phase === "ride") bank(); noSpecial(); toy = null; endGrab(); roar(false, true); items.stop();
        if (sled) sleds.hop(); practice.again(); from = practice.place(); let on = true, gone: Promise<void> | null = null; const own = slot;
        await carry(SWITCH, async () => {
            if (hutward) await letGo(); else on = await seat(null, letGo, undefined, own, () => hutward);
            if (!hutward) return; if (mounts.riding() !== null) await letGo();
            gone = left(true); let there = false; const over = () => { there = true; }; void gone.then(over, over); while (!there && !w.travel.inside()) await wait(30); // the hut has gone meanwhile: the rest of that way is the gondola's
        }, BLACK);
        switching = hopping = false; lost = 0; if (gone) return; if (!on && !hutward) await ashore(); busy = false; if (!on) return; if (hutward) { void backUp(true); return; } await jumpedOff();
    }
    // out of the ice tunnel, on one's own board: on into the next run, or it has come to a stop at the start
    function atTop() { if (busy || phase !== "ride" || mounts.riding() !== slot) return; noSpecial(); toy = null; endGrab(); phase = "count"; goAt = Infinity; launched = 0; hud.wipe(); from = practice.place(); if (sled) sleds.again(from, slot); practice.ready(); if (practice.rolls()) go(); }
    // the leave button on the trick ramp, and for whoever rode off from it: once to the start, twice to the hut. At the start the first press only says so
    function leaveRamp() {
        const twice = now() - pressedB < TWICE; if (hopping) { if (!hutward) world.sound("click"); hutward = true; return; } if (busy || (phase !== "ride" && phase !== "count")) return;
        world.sound("click"); pressedB = twice ? -Infinity : now(); if (twice) void backUp(true); else if (phase === "ride") void backUp(); else hud.pop(`${w.words.leave} again: back to the hut`, "", TWICE / 1000, 8);
    }
    function wears(t: Thing) { if (t.kind === 2) return; look = skinOpen(progress, t.design) ? t.design : 0; kind = t.kind ? "skis" : "board"; progress.gear = gearAt(kind, look); save(); shelve(); }
    // a click on what this player laid into the snow: up on it, and off when they push forward
    function mountUp(pad = 0) {
        const it = lay.lying(pad); if (!it || phase !== "hut" || busy || aboard || w.travel.busy()) return;
        if (freeSlot() >= 0) { wears(it); lay.ridden(it.id); } const { at, moved } = startOf(it.at); void wander(at, it.kind === 2, moved); // without a free board it stays where it lies
    }
    // a click on the sled a friend waits on
    function behindFriend(i: number) {
        const pad = phase === "count" && practice.on() && !(sled && sleds.guests().length); /* beside it at the ramp's start, on a board of one's own */ if ((phase !== "hut" && !pad) || busy || aboard || w.travel.busy()) return; if (!w.slopes.some(s => s.free && w.maps[s.id].ready())) { world.sound("miss"); return; }
        world.sound(sleds.join(i) ? "click" : "miss");
    }
    async function getOn(at: number) {
        const wild = w.slopes.find(s => s.free); const pad = phase === "count" && practice.on(); if (!wild || busy || (phase !== "hut" && !pad)) { sleds.off(); return; }
        if (pad) { const own = sleds.with(); practice.leave(); sleds.release(); sled = false; from = null; busy = true; await letGo(); busy = false; slot = -1; if (!own || sleds.with() !== own) { phase = "hut"; await homeward(); indoors(); hut(); return; } }
        steppedOut(); calls.drop(); pickSlope(wild.index, true); busy = true; mode = 2; point(false); phase = "boarding";
        const s = w.settings(), place = sleds.with()?.place ?? 1; // sitting behind or standing at the back. The view follows this player's own choice, as the one who steers has theirs
        await carry(BLINK, async () => { await w.tell(`Ride${at}:guest`, place); await views(at, s.steady); await w.tell("World:slope", slope.index); });
        phase = "guest"; unhold(); busy = false; hud.wipe(); world.show("Hud", true); world.sound("gate"); hud.pop("SLED FOR THREE", `Hold ${w.words.leave} for 5 seconds: get off`, 4, 3);
    }
    const views = async (at: number, steady: boolean) => { await w.tell(`Ride${at}:comfort`, steady ? 1 : 0); await w.tell(`Ride${at}:twod`, w.words.keys ? 1 : 0); };
    async function getOff_() {
        if (phase !== "guest" || busy) return; const at = seatedAt; sleds.off(); seatedAt = -1; busy = true; hud.wipe(); phase = "hut";
        await homeward(async () => { world.show("Hud", false); if (at >= 0) await w.tell(`Ride${at}:guest`, 0); }); indoors(); busy = false; hut();
    }
    let seatedAt = -1; // the sled this player rides along on
    function sledding() {
        if (phase === "guest" && !busy && !sleds.with()) { void getOff_(); return; } // the one who steers was gone before this player sat down
        const news = sleds.tick(); if (sled && slot >= 0 && phase !== "boarding" && phase !== "hut") sleds.now(phase === "count" && !yard ? 1 : phase === "ride" ? 2 : 3, run.last?.z ?? from?.z ?? 0, slot);
        if (phase === "guest" && sleds.z() > HUT_GONE && !sleds.with()?.down /* then it is fetched for the way back */ && w.maps.hut.ready()) w.maps.hut.drop();
        if (!news) return;
        if (news.kind === "on") { seatedAt = news.slot; void getOn(news.slot); }
        else if (news.kind === "taken") { if (phase === "hut") world.sound("miss"); }
        else if (news.kind === "off") void getOff_();
        else if (news.kind === "slot") { seatedAt = news.slot; void Promise.resolve(w.tell(`Ride${news.was}:guest`, 0)).then(() => w.tell(`Ride${news.slot}:guest`, sleds.with()?.place ?? 1)).then(() => views(news.slot, w.settings().steady)); }
        else { world.sound("go"); hud.pop("DOWN AT THE LAKE", `${w.words.leave}: back to the hut`, 5, 4); void w.maps.hut.load(); }
    }
    const indoors = () => pickSlope(table, true); // back at the hut it is about the mountain on the table again
    // on a board: this one, or the next one that is free when a friend was quicker
    async function seat(how: typeof BLINK | null, before?: () => Promise<void>, at?: { position: P; yaw: number }, own = -1 /* this board first: two who go back at once never reach for the same one */, stop = () => false) {
        const tried = new Set<number>(); let on = false; if (!laid) trying = now() + TRYING;
        const next = async () => { for (slot = own >= 0 && !tried.has(own) && mounts.view(own).rider === null ? own : freeSlot(tried); slot >= 0 && !stop() && now() < trying; slot = freeSlot(tried)) { if (await ready(at)) return; tried.add(slot); } slot = stop() ? slot : -1; };
        if (!before) { if (laid) { await laid; laid = null; if (slot < 0 || (mounts.view(slot).rider !== null && !mounts.view(slot).mine)) await next(); } else await next(); } // the board is dressed and waiting before anyone gets on
        await carry(how, async () => {
            if (before) { await before(); await next(); }
            for (let i = 0; i < 5 && slot >= 0 && !on && !stop(); i++) { on = await board(); if (on) break; tried.add(slot); await next(); }
            if (on) { await w.tell("World:slope", slope.index); if (!at && !blown) line(); }
        });
        return on;
    }
    const letGo = async () => { mounts.dismount(); phase = "boarding"; for (let i = 0; i < 40 && slot >= 0 && mounts.view(slot).mine; i++) await wait(100); };
    // the board is somewhere it cannot have been ridden to: back onto one at the start, or where the ride was. The clock and the points go on
    async function reseat() {
        if (busy) return; const riding = phase === "ride" && !practice.on(), at = riding ? run.rescue(0, astray.from ?? undefined) : undefined; console.warn("The board was not where its rider is: getting on again");
        busy = switching = true; items.stop(); if (!riding && mode !== 2) heats.unseated();
        const on = await seat(CARRY, letGo, at); lost = 0;
        if (on && at) { phase = "ride"; st = 1; launched = 0; carried = false; seenAt = null; astray.leave(secs()); beside = 0; headway.leave(at.position.z, secs() + 2); spot.leave(secs()); run.last = null; special = null; counted(); items.line(slope.items, slot, slope.index, w.settings().items !== false); }
        if (!on) await ashore(); switching = busy = false; if (on) await jumpedOff();
    }
    let lost = 0; // reports in a row from far away
    async function ashore() { practice.leave(); heats.leave(); sleds.release(); sled = false; from = null; phase = "hut"; slot = -1; hud.wipe(); world.show("Hud", false); await homeward(); indoors(); hut(); tellMe("ALL BOARDS WERE TAKEN", "Please try again"); }
    // everything a fresh run starts from
    function line() {
        stand = null; bonusAt = -Infinity; hazards = makeHazards(course); deep = 0; { const mine = yields = makeYields(course.line); if (!slope.free) void yieldsOf(slope.id).then(mine.fill); } run = new Run(course, best().bells); hot = 0; scorer = new Scorer(); scorer.fill = FILL[slope.id] ?? 1; scorer.skis = sled || kindOf(progress.gear) === "skis"; wheel = 0; st = 1; launched = 0; noSpecial(); specials.reset(); counted(); carried = false; rolled = 0; leaned = "none"; if (icy) { icy = false; void toRide("ice", 0); } if (lifted) { lifted = 0; void toRide("lift", 0); } seenAt = null; ground(0); topSpeed = 0; void toRide("boost", -1); void toRide("boost", .15); grabs = []; grabbed = 0; grabHand = -1; countShown = -1;
        phase = "count"; hud.wipe(); world.show("Hud", true); if (mode === 1) hud.top("0");
        if (bellsOn !== slope.id) { bellsOn = slope.id; course.bells.forEach((b, i) => { if (world.has(`Bell${i}`)) void world.place(`Bell${i}`, seen(b), 0); }); }
        for (let i = 0; i < 64 && world.has(`Bell${i}`); i++) world.show(`Bell${i}`, i < course.bells.length && !best().bells.includes(i));
        hides(); world.show("Next", mode === 0); world.show("Flags", mode === 0); // gates are for races only, the finish flags always stand
        if (mode === 0) nextGate();
        paced = 0; pacers();
        goAt = slope.free ? Infinity : now() + ALONE; eased = yard = false; if (mode !== 2) heats.seated(stood.x, stood.z); if (sled && from) { if (practice.on()) sleds.again(from, slot); else sleds.drive(from, slot); }
        items.line(slope.items, slot, slope.index, w.settings().items !== false);
        hint = (hint + 1) % HINTS.length; helped = helping = 0; cheeredOn = false; unhold(); slide = 0; coach.fresh();
        if (practice.on()) { practice.ready(); return; }
        if (slope.free) { hud.rest("PUSH FORWARD TO GO", shifted ? "Moved to free snow" : sled ? "Two friends can click the sled to get on" : ""); return; }
        hud.pop(MODE_NAMES[mode], HINTS[hint][0], 2.4, 2);
        setTimeout(() => { if (phase === "count" && heats.group().length < 2) hud.pop(HINTS[hint][0], HINTS[hint][1], 4, 2); }, 1800);
    }
    const names = (all: Rider[]) => { const f = all.filter(r => r.uid !== w.me()).map(r => r.name); return f.length > 2 ? `${f.slice(0, 2).join(", ")} and ${f.length - 2} more` : f.join(" and "); };
    // sitting at the start: who is here, who is still coming
    function waiting(ms: number) {
        const all = heats.group(), me = all.find(r => r.uid === w.me()); if (!me || (all.length < 2 && (ms < ALONE + 200 || heats.line()))) return;
        const late = all.filter(r => !r.here), set = all.filter(r => r.ready).length;
        hud.top(`${MODE_NAMES[mode]}  ${all.length} rider${all.length > 1 ? "s" : ""}`);
        if (heats.line()) { hud.hold("TO THE START LINE", all.length > 1 ? `With ${names(all)}` : ""); return; }
        hud.hold(all.length < 2 ? "WAITING FOR FRIENDS" : `WITH ${names(all).toUpperCase()}`, late.length ? `${names(late)} ${late.length > 1 ? "are" : "is"} on the way${late.some(r => r.load) ? `   ${Math.min(...late.map(r => r.load ?? 0))}%` : ""}` : me.ready ? (all.length > 1 ? `Ready: ${set} of ${all.length}` : "") : `${w.words.jump}: ${all.length > 1 ? "I am ready" : "start now"}`);
    }
    let bonusAt = -Infinity; // when the last gate was hit: what it took off shows beside the clock
    function nextGate() {
        const g = course.gates[run.gate];
        if (g) void world.place("Next", seen(g.position), g.yaw + slope.bend.yaw(g.position)); else world.show("Next", false);
    }
    // the free ride: first round the yard as slowly as one likes, and over its edge the mountain and its clock begin
    function setOut(t: number) {
        if (busy || t < goAt) return; const at = run.last ?? from; if (!at || at.z >= EDGE || at.y < -3) { go(); return; } /* over the front, or down one of its sides */ if (yard) return;
        yard = true; void toRide("hold", 2); world.sound("click"); hud.rest("", ""); hud.pop("OVER THE EDGE!", "The run starts down there", 3, 2);
    }
    function go() {
        if (mode !== 2) { hud.free(); if (mode === 0) hud.top(""); else hud.top("0"); }
        phase = "ride"; yard = false; startAt = now(); if (lined() && Math.abs(startAt - heats.went()) < 2000) startAt = heats.went(); /* to the ms the same for all */ practice.go(); headway.leave(0, secs()); astray.leave(secs()); beside = 0; spot.leave(secs()); void toRide("hold", 0); world.sound("go"); if (from) hud.rest("", ""); else hud.count("GO!"); setTimeout(() => hud.count(""), 900); world.buzz(.7, .15);
        pacers();
    }

    // --- the end of a run ---
    function unlocks(before: number, gearBefore: boolean[], hidBefore: readonly number[]) {
        const won = DESIGNS.flatMap((_, i) => (!gearBefore[i] && skinOpen(progress, i) ? [i] : [])); if (won.length) { progress.skins.push(...won); look = won[0]; fresh = true; save(); }
        const news = [...unlocked(progress.career).filter(s => s.unlock > before).map(s => `New special: ${s.name}`), ...won.map(i => `New board and skis: ${DESIGNS[i].name}`), ...secrets().filter(i => !hidBefore.includes(i)).map(i => `Something hides on this mountain now: ${DESIGNS[i].name}`)];
        if (news.length) setTimeout(() => {
            world.sound("unlock"); const text = news.slice(0, 2);
            if (phase !== "hut") { hud.pop("UNLOCKED", text.join("    "), 6, 5); return; }
            tellMe("<color=#FFD640>UNLOCKED</color>", text.join("\n"), 7);
        }, 3200);
    }
    const secrets = () => HIDES.filter(h => secretOut(progress, h.design)).map(h => h.design);
    const openNow = () => DESIGNS.map((_, i) => skinOpen(progress, i));
    // something that opens a skin at once, in the middle of a run or after it
    function earned(change: () => void) { const before = progress.career, gear = openNow(), hid = secrets(); change(); save(); unlocks(before, gear, hid); }
    function finish() {
        phase = "done"; doneAt = now(); homeAt = doneAt + RESULT; unhold(); items.stop(); void w.maps.hut.load(); // back in place by the time anyone asks for it
        if (slope.free) setTimeout(() => { if (phase === "done") void toRide("hold", 1); }, 2600); else void toRide("hold", 1); // out onto the lake first
        noSpecial(); specials.reset(); counted(); fire(now(), false); roar(false, true);
        const before = progress.career, gear = openNow(), hid = secrets(), seconds = (now() - startAt) / 1000 - credit(lane?.back ?? 0, speed) + (mode === 0 ? GATE_BONUS * (course.gates.length - run.hits) : 0);
        scorer.settle(secs(), true); progress.career += scorer.score; feat(`down:${slope.id}`);
        let medal: Medal = 0, line = "", sub = "";
        if (mode === 0) {
            medal = raceMedal(seconds, slope.times); const mine = best(), record = !mine.race || seconds < mine.race; if (record) mine.race = seconds;
            const shown = clock(raced(seconds, course.gates.length)); hud.top(shown); line = medal ? `${MEDALS[medal]} MEDAL` : "FINISH"; sub = `${shown}  (${run.hits} of ${course.gates.length} gates, -${run.hits * GATE_BONUS} s)${record ? "  NEW BEST" : ""}`;
            if (medal < 3) sub += `    ${(seconds - slope.times[medal as 0 | 1 | 2]).toFixed(1)} s to ${MEDALS[medal + 1]}`; w.ranked("race", slope.index);
        } else if (mode === 1) {
            medal = trickMedal(scorer.score); const mine = best(), record = scorer.score > mine.trick; if (record) mine.trick = scorer.score;
            line = medal ? `${MEDALS[medal]} MEDAL` : big(scorer.score); sub = `${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}${scorer.best.points ? `    Best: ${scorer.best.name}` : ""}`; if (medal < 3) sub += `    ${big(TRICK_MEDALS[medal as 0 | 1 | 2] - scorer.score)} to ${MEDALS[medal + 1]}`; w.ranked("trick", slope.index);
        } else if (slope.free) {
            const mine = best(), record = scorer.score > mine.trick; if (record) mine.trick = scorer.score;
            line = "DOWN AT THE LAKE"; sub = `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}    ${topSpeed} km/h    ${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}`; w.ranked("trick", slope.index);
        } else { line = "DOWN THE MOUNTAIN"; sub = `Cowbells ${best().bells.length} / ${course.bells.length}    ${big(scorer.score)} trick points`; }
        save(); hut(); world.sound(medal ? "medal" : "go"); if (mode === 1) hud.top(big(scorer.score)); hud.pop(line, sub, 3, 4); hud.rest(line, sub);
        if (mode !== 2) heats.finish(seconds, scorer.score); results(); world.buzz(.6, .3); unlocks(before, gear, hid);
    }
    // points of a run that was broken off still count
    function bank() { const before = progress.career, gear = openNow(), hid = secrets(); scorer.settle(secs(), true); progress.career += scorer.score; save(); unlocks(before, gear, hid); }
    // a board nobody rides any more goes back to its place at the hut
    async function parked(was: number) { const h = w.park?.[was]; if (h) await world.place(`Home${was}`, { x: h[0], y: h[1], z: h[2] }, 0); const next = was < 0 || mounts.view(was); if (next === true || (next.rider !== null && !next.mine)) return; /* a friend has it already */ void w.tell(`Ride${was}:home`, 1); }
    // whoever got off while they were still being put on the board: nobody heard it then, and the clock would run on without them
    async function jumpedOff() { if (slot >= 0 && mounts.riding() !== slot) await left(); }
    // off the board for any reason: back to the hut's terrace, points kept
    async function left(now_ = false) { // now_: from the trick ramp, behind the black picture
        if (phase === "guest") { await getOff_(); return; }
        if (!now_ && (switching || phase === "hut" || phase === "boarding")) return; roar(false, true);
        const flown = phase === "fan", placed = setting; setting = false; if (flown) { void toRide("endless", 0); newsEnds = 0; world.say("HudNews", ""); } const school = flown ? (placed ? { ...SETUP, y: .1 } : { ...exitAt(0), yaw: 180 }) : practice.on() || (now_ && practice.tied()) ? practice.exit() : null; if (phase === "ride" && !school) bank(); practice.leave(); items.stop();
        const won = school ? null : stand, step = school ? school : won ? w.podium?.spot(won.place) : (yard || planks !== null) && run.last ? { ...seen(run.last), y: seen(run.last).y - .8, yaw: planks ?? 0 } : undefined; stand = null; yard = false; planks = null; // whoever gets off in the yard stands where they stopped
        sleds.release(); sled = false; from = null; heats.leave(); watch.leave(); phase = "hut"; busy = true; const was = slot; hud.wipe();
        ghosts(paced = 0); world.show("Next", false);
        await homeward(async () => { world.show("Hud", false); await getUp(); await parked(was); }, step || undefined);
        slot = -1; indoors(); busy = false; hut(); if (won) w.podium?.show(won.names); // everyone who comes back sets off the cheer once more
    }

    // --- looking on from a lift chair: watch.ts and tools/WatchBuild.cs ---
    // Everybody's page flies the chairs for itself, behind the boards it sees. On which board somebody rides only the page knows: it says so, and how far down that is, whenever it changes
    const chairs = Array.from({ length: CARS }, () => ({ uid: "", slot: -1, row: 0, rest: 0, z: NaN, told: 0 })); let sat = -1, seatIn = 0, roped = -1, gone = false, listed = 0, homeAsked = false, moveOn = false, triedAt = -Infinity, wantRace = "";
    const boardOf = (uid: string) => { for (let i = 0; i < w.slots; i++) if (mounts.view(i).rider === uid) return i; return -1; };
    const toChair = (c: number, message: string, value: number) => w.tell(`Watch${c}:${message}`, value);
    async function fly(own = false) { // own: the chair this player sits in may go behind somebody else, as the picture is black
        const on = !slope.free && !practice.on() && ["count", "ride", "done", "guest", "watch"].includes(phase) ? slope.index : -1, all = on < 0 ? [] : watch.cars(on);
        if (on >= 0 && on !== roped) { roped = on; await w.tell("Ropes:map", on); }
        for (let c = 0; c < CARS; c++) {
            const is = chairs[c], to = all.find(q => q.car === c);
            if (!to) { if (is.uid && c !== sat) { Object.assign(is, { uid: "", slot: -1, row: 0, rest: 0 }); await toChair(c, "who", -1); } continue; }
            if (c === sat && !own && to.who !== is.uid) continue;
            // how far down they say they are themselves: the chair goes by that whenever the board on this page is somewhere else
            if (is.uid === to.who) { const z = watch.z(to.who); if (z > 0 /* 0: nothing heard of them */ && (z !== is.z || now() - is.told > 2500)) { is.z = z; is.told = now(); await toChair(c, "at", z); } }
            const slot = boardOf(to.who);
            if (slot < 0) { if (is.uid === to.who && !is.rest) { is.rest = 1; await toChair(c, "rest", 1); } continue; } // between two boards, or down and off it: the chair waits where it is
            if (is.uid !== to.who || is.slot !== slot) { const other = is.uid !== to.who; is.uid = to.who; is.slot = slot; await toChair(c, "who", slot); if (other) { is.row = to.row; await toChair(c, "row", to.row); is.z = watch.z(to.who); is.told = now(); await toChair(c, "from", is.z); } }
            if (is.rest) { is.rest = 0; await toChair(c, "rest", 0); } if (is.row !== to.row) { is.row = to.row; await toChair(c, "row", to.row); }
        }
    }
    let flying = false; const flies = () => { if (flying) return; flying = true; void fly().finally(() => { flying = false; }); };
    // down in the chair this player has now, or over into it. Only while the picture is black
    async function sitDown(): Promise<boolean> {
        const at = watch.on(); if (!at) return false; const from_ = sat, seat = at.seat + 1; sat = at.on; await fly(true);
        // a chair flies behind a board: whoever is just between two of them is waited for, whoever has none is passed over
        const flown = () => chairs[sat].uid !== "" && watch.cars(slope.index).some(q => q.car === sat && q.who === chairs[sat].uid);
        for (let n = 1; !flown() && n <= 30; n++) { await wait(100); if (n % 10 === 0) { watch.next(1); const now_ = watch.on(); if (now_) sat = now_.on; } await fly(true); }
        if (!flown()) { sat = from_; return false; } await toChair(sat, "steady", w.settings().steady ? 1 : 0); await toChair(sat, "jump", 1);
        if (from_ === sat && seatIn === seat) { await wait(60); return true; } if (from_ >= 0 && from_ !== sat) await toChair(from_, "sit", 0);
        await wait(120); await toChair(sat, "sit", seatIn = seat); await wait(80); return true;
    }
    async function getUp() { const c = sat; sat = -1; seatIn = 0; if (c >= 0) await toChair(c, "sit", 0); }
    function seated_(sits: boolean) { phase = "watch"; gone = moveOn = false; homeAsked = !sits; /* nobody to fly behind after all */ homeAt = Infinity; hud.wipe(); world.show("Hud", true); desk(true); said(); }
    const said = () => { const l = watch.list().find(q => q.watched); if (l) hud.pop(l.name.toUpperCase(), watch.list().length > 1 ? (w.words.keys ? "A and D: the others" : "Stick left or right: the others") : "", 2.6, 2); };
    // down before the others: off the board and behind whoever leads of them
    async function climb() {
        const trip = heats.trip(); if (!trip || !world.has("Ropes") || now() - triedAt < 3000) return; triedAt = now(); if (!watch.may(trip.id) || !watch.board(trip.id)) return;
        busy = switching = true; const was = slot; world.show("Next", false); world.sound("cowbell");
        let sits = false; await carry(SWITCH, async () => { await letGo(); await parked(was); slot = -1; phase = "watch"; sits = await sitDown(); }, BLACK); seated_(sits); busy = switching = false;
    }
    // from the hut: the plaque beside the table says who rides where
    let several: boolean | null = null; const toWatch = (): { race: Race | undefined; of: number; no: number } => { const all = watch.races().filter(q => !w.slopes[q.course]?.free), no = Math.max(0, all.findIndex(q => q.id === wantRace)); return { race: all[no], of: all.length, no }; };
    function plaque() {
        if (!world.has("WatchInfo")) return; const { race, of, no } = toWatch(), n = race?.riders.filter(r => r.phase === "ride").length ?? 0;
        world.say("WatchInfo", race ? `<b>${w.slopes[race.course].name}</b>\n<size=80%>${MODE_NAMES[race.mode]}   ${n} ${n === 1 ? "rider" : "riders"}</size>` : `<color=#FFFFFF77>NOBODY IS RIDING</color>`);
        world.say("WatchGoText", race ? "WATCH" : "<color=#FFFFFF77>WATCH</color>"); world.say("WatchOf", of > 1 ? `${no + 1} / ${of}` : ""); if (of > 1 !== several) { several = of > 1; world.show("WatchPrev", several); world.show("WatchNext", several); }
    }
    function otherRace(by: 1 | -1) { const all = watch.races().filter(q => !w.slopes[q.course]?.free); if (phase !== "hut" || all.length < 2) return; wantRace = all[(toWatch().no + by + all.length) % all.length].id; world.sound("click"); plaque(); }
    async function lookOn() {
        if (phase !== "hut" || busy || w.travel.busy()) { world.sound("miss"); return; } const { race } = toWatch(); if (!race) { world.sound("miss"); return; }
        steppedOut(); calls.drop(); const to = watch.aim(race.id); if (to === null) return; pickSlope(to, true); mode = race.mode; busy = true; phase = "boarding"; point(false); world.sound("gate"); const here = w.maps[slope.id].ready();
        const back = async (line: string, sub: string) => { watch.leave(); phase = "hut"; await homeward(); indoors(); busy = false; hut(); tellMe(line, sub, 5); };
        if (!await w.travel.to(slope.id)) { await back("THE SLOPE DID NOT ARRIVE", "Please try again"); return; }
        const got = watch.arrive(); if (!got.on) { await back(got.why === "late" ? "THEY ARE ALL DOWN" : "ALL LIFT CHAIRS ARE TAKEN", got.next ? `${w.slopes[got.next.course]?.name ?? ""} is still being ridden` : "Please try again later"); return; }
        let sits = false; await carry(here ? SWITCH : CARRY, async () => { await w.tell("World:slope", slope.index); phase = "watch"; sits = await sitDown(); }, BLACK); w.travel.out(); seated_(sits); busy = false; if (w.maps.hut.ready()) w.maps.hut.drop(); // as for everybody on a mountain
    }
    // behind another one, or into another place: black for a blink, never a flight across
    async function shift() { busy = true; await carry(SWITCH, async () => { if (!await sitDown()) homeAsked = true; }, BLACK); busy = false; said(); desk(true); }
    function another(by: 1 | -1) { if (phase !== "watch") return; if (busy || gone || !watch.next(by)) { world.sound("miss"); return; } world.sound("click"); void shift(); }
    function ring() { if (phase !== "watch" || sat < 0) return; watch.cheer(0); void toChair(sat, "ring", 1); world.buzz(.3, .1); }
    function homeNow() { if (phase !== "watch") return; world.sound("click"); homeAsked = true; }
    // the graph of a chair asks for a blink: its friend was carried somewhere else, or is far off to the side while the view stays as it is
    function chairSays(text: string) { const m = /watch(?:far|turn):(\d+)/.exec(text); if (!m || Number(m[1]) !== sat || phase !== "watch" || busy) return; busy = true; void carry(SWITCH, async () => { await toChair(sat, "jump", 1); await wait(60); }, BLACK).then(() => { busy = false; }); }
    // the small board on the bar: who still rides, the first on top
    function desk(at_once = false) {
        const t = now(); if (!at_once && t - listed < 400) return; listed = t; if (gone) { world.say("WatchList", "<color=#FFD640>EVERYBODY IS DOWN</color>"); return; }
        const all = watch.list(), at = Math.max(0, all.findIndex(l => l.watched)), from_ = Math.max(0, Math.min(all.length - 4, at - 1)), far = (m: number) => (m >= 1000 ? `${(m / 1000).toFixed(1)} km` : `${Math.round(m / 10) * 10} m`);
        world.say("WatchList", all.slice(from_, from_ + 4).map(l => { const name = l.name.length > 11 ? `${l.name.slice(0, 10)}…` : l.name, text = `${l.mode === 2 ? "" : `${l.place}  `}${name}  ${far(l.left)}`; return l.watched ? `<color=#FFD640>${text}</color>` : text; }).join("\n"));
    }
    function looking(t: number) {
        for (const n of watch.tick()) if (phase === "watch") { if (n.kind === "over") { gone = true; homeAt = t + RESULT; if (watch.guest()) { homeAt = t + 6000; hud.rest("EVERYBODY IS DOWN", ""); } void w.maps.hut.load(); desk(true); } else moveOn = true; }
        if (mode === 2 && phase === "ride" && !slope.free && !practice.on()) watch.solo(slope.index, run.last?.z ?? 0); else watch.solo(null);
        if (phase === "done" && !busy && mode !== 2 && !slope.free && t - doneAt > SEEN && homeAt > t) void climb();
        if (phase === "hut") plaque(); if (!busy || phase !== "watch") flies(); if (phase !== "watch" || busy) return; desk();
        if (homeAsked || gone && t > homeAt) { homeAsked = false; homeAt = Infinity; void left(); return; } if (gone) { if (t - shown > 500) { shown = t; results(); } return; } if (moveOn) { moveOn = false; void shift(); }
    }

    // --- friends ---
    // after a run: everyone in the group, best first, and what can be done now
    function results() {
        const all = mode === 2 ? [] : heats.group(), left = Math.max(0, Math.ceil((homeAt - now()) / 1000));
        const keys = `Back to the hut in ${left}    ${w.words.leave}: now`;
        const row = (r: Rider, i: number) => `${r.uid === w.me() ? "<color=#FFD640>" : ""}${r.phase === "done" ? i + 1 : "-"}  ${short(r.name)}  ${r.phase === "done" ? (mode === 0 ? clock(raced(r.time, course.gates.length)) : big(r.score)) : r.phase === "out" ? "left" : "riding"}${r.wins ? `  ${r.wins} ${r.wins > 1 ? "wins" : "win"}` : ""}${r.uid === w.me() ? "</color>" : ""}`;
        if (all.length > 1) hud.top(""); // the table has everybody's result, and needs the room
        const list = shortlist(all.length, all.findIndex(r => r.uid === w.me()));
        hud.count(`<size=${[30, 30, 24, 22, 21, 20, 19, 17][list.length] ?? 16}%>${all.length > 1 ? `\n\n${list.map(i => (i < 0 ? "..." : row(all[i], i))).join("\n")}\n` : ""}${keys}</size>`);
    }
    function heard(n: News) {
        if (n.kind === "depart") { void depart(); return; }
        if (n.kind === "away") { if (phase === "hut") leaves(false); return; }
        if (n.kind === "full") { steppedOut(); if (phase === "hut" && !busy) { busy = true; world.sound("miss"); void carry(BLINK, async () => { await world.teleport(getOff(w.turn()), BOARD_YAW); }).then(() => { busy = false; }); } return; } // every board is taken: the next one is theirs
        if (n.kind === "go") { if (phase === "count") go(); return; }
        if (n.kind === "joined") { if (phase === "count") world.sound("click"); return; }
        if (n.kind === "gone") { if (phase === "ride") hud.pop(`${n.name} is out`, "", 1.4, 1); return; }
        if (n.kind === "ahead" || n.kind === "behind") { if (phase !== "ride" || st === 1) return; hud.pop(n.kind === "ahead" ? `PASSED ${n.name.toUpperCase()}!` : `${n.name} passed you`, "", 1.4, 1); if (n.kind === "ahead") world.sound("trick1"); return; }
        if (n.kind === "finished") { if (phase === "ride") hud.pop(`${n.name} is down`, n.time && mode === 0 ? clock(raced(n.time, course.gates.length)) : big(n.score), 2, 1); else if (phase === "done") results(); else if (phase === "watch") hud.pop(`${n.name} is down`, n.time && mode === 0 ? clock(raced(n.time, course.gates.length)) : big(n.score), 2, 1); return; }
        if (n.place === 1) { world.sound("medal"); earned(() => { progress.career += WIN_BONUS; feat("win"); }); }
        const looks = phase === "watch"; if (phase === "done" || looks) stand = { place: n.place, names: heats.group().filter(r => r.phase === "done").map(r => (r.uid === w.me() ? w.myName?.() ?? "" : r.name)) };
        if (phase === "done" || looks) {
            if (!looks) homeAt = Math.max(homeAt, now() + RESULT); const at = doneAt, line = n.place === 1 ? "YOU WIN!" : `${th(n.place).toUpperCase()} OF ${n.of}`, sub = n.place === 1 ? `+${big(WIN_BONUS)} career points` : `${n.winner} wins this one`;
            if (!looks) results(); setTimeout(() => { if ((phase === "done" || phase === "watch") && doneAt === at) { hud.pop(line, sub, 5, 5); hud.rest(line, sub); } }, Math.max(0, 3500 - (now() - at))); // the rider's own medal is read first
        } else if (n.place === 1) hud.pop("YOU WON THE LAST ONE!", `+${big(WIN_BONUS)} career points`, 3, 4);
    }
    // the hut's table calls everyone who is not riding
    function invite() {
        if (early && !w.travel.busy()) { early = false; void stepIn(); }
        called(); const call = aboard ? null : heats.docked(), kept = aboard || call ? null : calls.held(); signs();
        const to = kept && !kept.mine ? { who: kept.name, ...kept } : call ? { who: party(call.names), ...call } : null; // how long it still stands is on the gondola and above RIDE
        if (to && !invited) { world.sound("beep"); if (!busy) tellMe(`${to.who}: ${MODE_NAMES[to.mode]}`, `${w.slopes[to.course]?.name ?? ""}   Join at the gondola`); }
        invited = to ? "called" : "";
    }

    // --- what the ride's graph reports --- (landing, jump, crash and rail are heard from the graph itself: RideGraph.cs, Hit)
    const turned = (spin: number, flip: number, quality: number) => { if (quality < 1) return; if (Math.abs(spin) >= 170) did("spin"); if (Math.abs(flip) >= 300) did("flip"); if (grabs.length) did("grab"); };
    const kept = () => (scorer.kept ? `Combo lost, ${big(scorer.kept)} kept` : "");
    function landed(result: Landed | "crash" | null, quality: number, of?: Special) {
        if (result === "crash") { world.buzz(1, .35); hud.pop("CRASH!", of?.oops ?? kept(), of ? 2.2 : 1.6, 3); return; }
        world.buzz(quality === 3 ? .3 : .6, .1);
        void w.tell("Own:hit", result ? quality / 3 : .15); // a special under one's own feet answers a landing, the better the more: rings of light, the bell's chime (tools/RideGraph.cs, Board)
        if (!result) return;
        cheered = secs(); world.sound(result.points >= 3000 ? "trick3" : result.points >= 1200 ? "trick2" : "trick1");
        hud.pop(result.name, `${quality === 2 ? "" : `${QUALITY[quality]}  `}${big(result.points)}${result.mult > 1 ? `  x${result.mult}` : ""}`, 2.6, 2);
        void toRide("boost", result.boost);
        if (!of) return;
        const race = mode === 0, before = specials.endless(secs()), won = specials.land(secs(), race), n = scorer.letters, rest = NEED - specials.count, said = quality === 2 ? "" : `${QUALITY[quality]}  `, lit = (from: number, to: number) => { const at = Math.min(to, Math.max(from, n)), part = (text: string, color: string) => (text ? `<color=${color}>${text}</color>` : ""); return part(WORD.slice(from, at), "#FFD640") + part(WORD.slice(at, to), "#FFFFFF66"); }; counted();
        // the first three letters are the boost that never runs out, all eight are for the long run
        if (result.letter) hud.pop(result.name, `${said}${big(result.points)}  ${lit(0, NEED)} <color=#FFFFFF66>|</color> ${lit(NEED, WORD.length)}${specials.count === 1 && !before ? `  ${rest} more: endless boost` : ""}`, 3, 3);
        if (won) { hud.pop("ENDLESS BOOST!", race ? `For ${RACE_ENDLESS} seconds` : "All the way down", 3.2, 4); world.sound("unlock"); world.buzz(.8, .3); }
        if (result.word) { void toRide("boost", 1); hud.pop("ALPSPACE!", "Boost filled to the top", 4, 5); world.sound("unlock"); earned(() => feat("word")); }
    }
    // a grind pays while it lasts: the points count up in front of the rider and the boost fills; what the graph says at its end only settles it
    function sliding(on: boolean) {
        if (phase !== "ride") { slide = 0; return; } const s = secs() - slide; if (!on) { if (s > .3) slid(s); return; } // knocked off it, or the end was never said
        if (s < .2) return; void toRide("boost", GRIND_BOOST / 10); world.buzz(.18, .05); if (!practice.on()) /* no words on the ramp */ hud.pop("GRIND!", `+${big(grindPoints(s))}`, .4, 2);
    }
    function slid(seconds: number) { if (!slide) return; slide = 0; if (practice.on()) { practice.slid(seconds); return; } const r = phase === "ride" ? scorer.rail(seconds, secs()) : null; if (r) landed(r, 2); }
    const CHEER = .7; let cheered = -99; // a landing that was just called good is not taken back by the rock right behind it
    function endGrab() { if (grabAt) { grabbed += secs() - grabAt; grabAt = 0; } grabHand = -1; asked = null; ringed = named = turnable = false; show(0); tellGrab(); }
    // the board off its rider's feet, and what the arms are up to: each counts once a jump
    let toy: { is: Toy; until: number } | null = null, antics: string[] = [], wild = 0, pose = 0, poseAt = 0;
    function antic(name: string, points: number, line = "") { if (antics.includes(name)) return; antics.push(name); wild += points; world.sound("trick1"); world.buzz(.4, .1); hud.pop(name.toUpperCase(), line || (practice.on() ? "" : `+${big(points)}`), 1.1, 2); }
    function tryToy() {
        if (!inAir() || special || toy || secs() - launched < .12) return false;
        const is = sled ? STUNTS.find(s => !antics.includes(s.name)) : toyFor(stickOf(stick.x, stick.y), grips.size > 0); if (!is) return false; toy = { is, until: now() + TOY_SECONDS * 1000 }; if (sled) stunt(is.id); else void toRide("toy", is.id); w.flown?.(); world.sound("toy"); world.buzz(.5, .1); hud.pop(is.name.toUpperCase(), is.line, 1.1, 2); did("toy"); return true;
    }
    const stunt = (n: number) => { void toRide("act", n); sleds.act(n); }; // all three do it
    // a sled pulled up on its tails: a grip held and the stick back on the snow. It pays by how long it stood
    let wheel = 0;
    function wheelie() {
        const up = sled && phase === "ride" && st === 0 && !carried && speed > 4 && grips.size > 0 && stick.y < -.3;
        if (up) { wheel ||= secs(); const s = secs() - wheel; if (s >= WHEELIE_FROM) { hud.pop("WHEELIE!", `+${big(wheeliePoints(s))}`, .4, 2); world.buzz(.15, .05); } return; }
        if (!wheel) return; const s = secs() - wheel; wheel = 0; if (s >= WHEELIE_FROM && phase === "ride" && !carried) marked({ spin: 0, flip: 0, roll: 0, quality: 2, grabs: [], did: ["Wheelie"], special: "" }); if (s >= WHEELIE_FROM && phase === "ride" && !carried) landed(scorer.act("Wheelie", wheeliePoints(s), secs()), 2);
    }
    function antix(t: number, landing = false) {
        if (toy && t >= toy.until - (landing ? 160 : 0)) { const { is } = toy; toy = null; if (sled) stunt(0); antic(is.name, is.points); }
        if (pose && t - poseAt > 260 && POSES[pose]) { const { name, points } = POSES[pose]; pose = 0; antic(name, points); }
        if (landing && toy) { toy = null; if (sled) stunt(0); } // not back in time: no points, and no harm
    }
    function touchdown(spin: number, flip: number, air: number, quality: number) {
        endGrab(); antix(now(), true);
        // a special that was not nearly through pays nothing, wherever it came down; nearly through is a sketchy one
        if (ringed || now() - slipped < 600) quality = Math.min(quality, 1); slipped = -Infinity; // still holding the board on touching down: a poor landing
        const move = special?.move, far = done(), full = move && far >= ENOUGH ? move : undefined; if (move && far < WHOLE) quality = Math.min(quality, 1); special = null; if (!move) turned(spin, flip, quality);
        if (move && !full && air < move.seconds + .2 && phase === "ride") void toRide("boost", 1 - far); // the hop was too short for it from the start: what it did not use comes back
        if (practice.on()) {
            const got = { spin, flip, air, quality, grabs: [...grabs], did: [...antics], special: full?.name ?? "", roll: rolled }; if (phase === "ride") marked(got); antics = []; wild = 0; pose = 0; grabs = []; grabbed = 0; launched = 0; rolled = 0; leaned = "none";
            if (phase === "ride") { world.sound(quality ? "land" : "crash"); world.buzz(quality === 3 ? .3 : .6, .1); practice.landed(got); } return;
        }
        if (phase === "ride") marked({ spin, flip, roll: rolled, quality, grabs: [...grabs], did: [...antics], special: full?.name ?? "" });
        const result = phase === "ride" ? scorer.air(spin, flip, air, quality, [...grabs, ...antics.slice(-3)], grabbed, secs(), full, rolled, wild) : null;
        antics = []; wild = 0; pose = 0; grabs = []; grabbed = 0; launched = 0; rolled = 0; leaned = "none";
        if (phase === "ride" && !(quality === 0 && air < .3)) landed(result, quality, quality ? full : move);
    }
    let rescued = -99, rescues = 0;
    function carryBack(past?: number) {
        rescues = secs() - rescued < 15 ? rescues + 1 : 0; rescued = secs();
        const c = run.rescue(rescues, past ?? astray.from ?? undefined, past !== undefined); astray.leave(secs()); beside = 0; headway.leave(c.position.z, secs() + 2); spot.leave(secs()); hud.pop("BACK ON TRACK", "", 1.5, 3); put(c);
    }
    /** carried there, or up the trick ramp's tunnel to there */
    function put(c: { position: P; yaw: number }, tunnel = false) {
        carried = true; lifted = 0; if (special) noSpecial();
        const to = seen(c.position), way = slope.bend.yaw(c.position); hill = way;
        for (const [k, v] of [["hill", way], ["yaw", c.yaw + way], ["x", to.x + HUB.x], ["y", to.y + HUB.y + 1.6], ["z", to.z + HUB.z], [tunnel ? "tunnel" : "goto", 1]] as const) void toRide(k, v);
    }
    const fire = makeFire(hot => w.shout(says(slot, hot)));
    let burning = false, burnt = -Infinity; // what one's own boost sounds like: on while it burns, and its last breath once it is out. A hop over a bump is no end of it
    function roar(on: boolean, hush = false) {
        if (on) burnt = now(); if (on === burning || (!on && !hush && now() - burnt < HOP)) return;
        burning = on; world.burn(on); if (!on && !hush) world.sound("boostEnd");
    }
    function hear(text: string) {
        const [what, ...rest] = text.replace(/"/g, "").split(":"); const n = rest.map(Number);
        if (n.some(v => !Number.isFinite(v)) || phase === "hut") return;
        if (what === "where") { where = { own: n[0] > 0, far: n[1] / 10 }; return; }
        if (what === "p" && strayed({ x: n[0] / 10 - HUB.x, y: n[1] / 10 - HUB.y, z: n[2] / 10 - HUB.z })) return;
        if (what === "p") return moved(slope.bend.back({ x: n[0] / 10 - HUB.x - slope.at.x, y: n[1] / 10 - HUB.y - slope.at.y, z: n[2] / 10 - HUB.z - slope.at.z }));
        if (what === "s") {
            speed = n[0] / 10; if (phase === "ride") topSpeed = Math.max(topSpeed, Math.round(speed * 3.6)); boost = n[1] / 100; const was = st; st = n[2] % 10; fire(now(), n[2] >= 10, special !== null && !special.whole, phase === "ride" && specials.endless(secs())); roar(phase === "ride" && n[2] >= 10); // ten more: it burns
            if (st === 1 && was !== 1) { launched = secs(); cued = false; pushed = false; } if (st !== was && practice.on() && phase === "ride") steer(held ?? STILL); if (slide) sliding(st === 2);
            if (phase === "ride" && hud.boost(boost)) world.buzz(.5, .15);
        } else if (what === "pose") { if (n[0] === FLAP && inAir()) antic(POSES[FLAP].name, POSES[FLAP].points, "Flap, flap, flap"); else { pose = inAir() ? n[0] : 0; poseAt = now(); } }
        else if (what === "roll") rolled = n[0];
        else if (what === "land") { const q = n[2] % 10; touchdown(n[0], n[1], (n[2] - q) / 1000, q); }
        else if (what === "rail") { if (practice.on()) practice.railed(); touchdown(n[0], n[1], n[2] / 100, 2); slide = secs(); world.buzz(.4, .1); }
        else if (what === "grind") slid(n[0] / 100);
        else if (what === "jump") { world.buzz(.25 + n[0] / 200, .08); launched = secs(); practice.jumped(n[0] / 100); if (n[0] >= 40) did("jump"); }
        else if (what === "ringk") ring_ = n[0]; else if (what === "ringat") { if (setting && ring_ >= 0 && ring_ < 5) ringPut(ring_, [n[0], n[1], n[2]]); }
        else if (what === "kick") { world.buzz(1, .22); if (boost <= .05) world.sound("boost"); if (phase === "ride" && !practice.on()) { hud.pop("KICKSTART!", "", 1, 2); did("boost"); } } // thrown forward out of a standstill (RideGraph)
        else if (what === "hit") { world.buzz(1, .3); if (practice.on()) practice.fell(); else if (phase === "ride" && secs() - cheered > CHEER && !items.block()) { const move = special?.move; if (move) noSpecial(); scorer.crash(); hud.pop("OUCH!", move?.oops ?? kept(), move ? 2.2 : 1.4, 3); } }
        else if (what === "shove" && phase === "ride") w.shout({ tag: "alp:shove", to: n[0], by: slot, x: n[1] / 100, z: n[2] / 100 }); // the other half of the bump
        else if (what === "bump") { world.buzz(Math.min(1, .3 + n[0] / 120), .12); }
        else if (what === "stuck" && phase === "ride" && !practice.on() && stick.y > -.4 && !roams()) carryBack(); // who brakes to a stop means it
        else if (what === "in") practice.inside(Boolean(held?.jump)); // into the ice tunnel, riding (RideGraph InTunnel)
        else if (what === "there" && practice.inTunnel()) { if (n[0]) void backUp(); else practice.out(); }
        else if (what === "there") { carried = false; practice.shade(false); }
        else if (what === "reach") { if (!ringed && grips.has(n[1]) && inAir() && !special && n[0] >= 1 && n[0] <= 5) { ringed = true; grab(grabName(kindOf(progress.gear), (["left", "up", "down", "right", "none"] as const)[n[0] - 1]), n[1]); tellGrab(); } }
        else if (what === "hand" && asked) {
            const [x, y, z] = n.map(v => v / 100), near = Math.abs(x) < .5 && Math.abs(z) < 1.1 && y > -1.15 && y < -.45;
            grab(near ? reachedGrab(kindOf(progress.gear), x, z) : grabName(kindOf(progress.gear), leaned), asked.hand);
        }
    }
    // what lies under the board, for its own graph and for everyone else's picture of it
    function ground(under: number) {
        if (under === LAKE && soft !== LAKE && speed > 6) { world.sound("splash"); world.buzz(.8, .25); }
        clear = 0; soft = under; void toRide("soft", under); w.shout({ tag: GROUND, slot, under });
    }
    // while waiting: far from this board's own place. While riding: a jump between two reports that nobody can ride
    let wasAt: P | null = null;
    function strayed(p: P) {
        if (busy || carried || (phase !== "count" && phase !== "ride")) { wasAt = null; lost = 0; return false; }
        const h = slope.homes[slot], from = phase === "count" ? practice.on() ? practice.place() : h && there({ x: h[0], y: h[1], z: h[2] }) : wasAt, off = from ? Math.hypot(p.x - from.x, p.z - from.z) : 0;
        if (off < STRAY) { wasAt = p; lost = 0; return false; }
        if (++lost > 2) void reseat(); return true;
    }
    // ridden out of the trick ramp's surroundings everything is as on the free ride, and back in them as on the ramp. B leads to its start from out there, too
    function surroundings() {
        ground(0); if (icy) { icy = false; void toRide("ice", 0); } if (lifted) { lifted = 0; void toRide("lift", 0); } noSpecial(); hill = 0; if (practice.on()) return;
        void toRide("pull", slope.pull ?? 9.8); void toRide("gap", course.cracks?.length ? .9 : 2.2); hill = 999; seenAt = null; beside = 0; startAt = now(); scorer = new Scorer(); scorer.fill = FILL[slope.id] ?? 1; scorer.skis = kindOf(progress.gear) === "skis"; astray.leave(secs()); spot.leave(secs());
    }
    function moved(at: P) {
        if (!busy && practice.border(at, st)) surroundings(); if (practice.on()) { run.last = at; practice.moved(at, speed, st); return; }
        // whoever turns round and rides back to the hut gets off as soon as the board touches wood: the porch, the terrace, the podium, the gondola's steps
        if (slope.free && !busy && !carried && (yard || phase === "ride") && (st === 0 || st === 2) && woodAt(at)) { planks = facing(run.last, at); run.last = at; world.sound("land"); world.buzz(.3, .1); mounts.dismount(); return; }
        // which way down the hill is, a third of a second further on: the board swings back to that by itself
        const way = slope.bend.yaw({ ...at, z: at.z + speed * .35 }); if (Math.abs(way - hill) > 3) { hill = way; void toRide("hill", way); }
        const under = phase === "ride" || phase === "done" ? run.under(ahead(at, seenAt)) || (phase === "ride" && secs() < deep ? DEEP : 0) : 0; seenAt = at; if (under !== soft && (under || ++clear > 1)) ground(under); // rock, grass and water brake, and none of them takes a track
        if (phase !== "ride") { run.last = at; if (phase === "done" && !busy && !carried && run.over(at)) put(run.home()); return; } // finished high on the wall and slid on, off the end of the snow
        if (at.z > HUT_GONE && !practice.tied() && w.maps.hut.ready()) w.maps.hut.drop(); // the trick ramp is part of it, and B leads back there
        if (!carried && slope.free && inCave(at)) { practice.shade(true); carryBack(at.z + 5); } // the trick ramp's tunnel leads nowhere else
        if (!carried && run.lost(at)) carryBack();
        if (mode === 0 && !carried) { // no way round the outside in a race
            const was = beside; beside = astray.out(at, run.beside(at), secs(), st === 1);
            if (beside === 2) carryBack(); else if (beside > was) { hud.pop("OFF THE TRACK!", "Back to the course, quickly", 1.6, 3); world.buzz(.5, .2); }
        }
        if (stick.y < -.4 || mode === 2 || carried) headway.leave(at.z, secs()); // a long carry back is no standing still
        else if (headway.lost(at.z, secs(), st === 1 && speed > 10, 4) && !carried) carryBack();
        if (spot.held(at, secs(), carried || (roams() ? stick.y < .4 : stick.y < -.4), roams() ? 8 : mode === 2 ? 4 : 3.3)) carryBack(); // rocking in a pocket under a wave
        const wind = carried || st > 1 ? 0 : run.short(at, lifted > 0), up = wind === 2 && st === 0 ? 0 : wind; if (up !== lifted) { lifted = up; void toRide("lift", up); if (up) world.buzz(.3, .15); }
        const ice = st === 0 && (run.onIce(at) || secs() < slipEnds); if (ice !== icy) { icy = ice; void toRide("ice", ice ? 1 : 0); }
        if (st === 0 && run.onLava(at)) { // the crust carries whoever is quick: it is the fast way, and it pays
            if (!hot) { hot = secs(); world.sound("boost"); hud.pop("HOT! HOT! HOT!", "", 1.2, 2); }
            void toRide("boost", .012); world.buzz(.25, .06);
        } else if (hot) { const r = scorer.lava(secs() - hot, secs()); hot = 0; if (r) landed(r, 2); }
        if (mode !== 2) heats.moved(at.z + (lane?.back ?? 0), scorer.score);
        if (!carried && run.last) items.moved(run.last, at);
        const act = carried || !run.last ? null : acts.moved(slope.id, run.last, at);
        if (act) { // everyone sees it; who set it off is paid for it
            const paid = scorer.act(act.word, ACT_POINTS, secs()); void toRide("boost", ACT_BOOST); world.sound(VOICE[act.word] ?? "special"); world.buzz(.6, .25);
            hud.pop(act.word, `${act.sub}   ${big(paid.points)}${paid.mult > 1 ? `  x${paid.mult}` : ""}`, 2.8, 4);
        }
        const into = yields.met(at, secs(), speed, carried); if (into) { void toRide("px", 0); void toRide("pz", 0); void toRide("blow", GIVES[into]); world.sound("land"); world.buzz(into === 1 ? .6 : .25, .1); } // through a fence, a sign, branches
        const met = hazards.judge(acts.loose(slope.id), at, secs(), { speed, carried }); if (met && !(met.kind !== "close" && items.block())) meet(met, way, at);
        if (hide && !carried && run.last && passed(run.last, at, hide.at)) found(hide);
        for (const pass of run.move(at, carried)) {
            if (pass.kind === "finish") { finish(); return; }
            if (pass.kind === "bell") {
                earned(() => { best().bells.push(pass.index); if (best().bells.length === course.bells.length) progress.career += 10000; }); world.show(`Bell${pass.index}`, false); world.sound("cowbell"); world.buzz(.5, .15);
                const all = best().bells.length === course.bells.length; if (all) world.sound("unlock");
                hud.pop(all ? "ALL THE COWBELLS!" : "COWBELL!", all ? "+10 000 career points" : `${best().bells.length} of ${course.bells.length}`, 2.6, 4);
            } else if (mode === 0) {
                nextGate(); if (pass.carried) continue; world.sound(pass.hit ? "gate" : "miss");
                if (pass.hit) { void toRide("boost", .015); bonusAt = now(); } else hud.pop("GATE MISSED", "No time off", 1.2, 1);
            }
        }
    }

    // the special of this mountain, for riders who have done all the rest there
    let hide: Hide | null = null;
    function hides() {
        hide = practice.on() || sled ? null : hiddenOn(progress, slope.id); if (!world.has("Find")) return; world.show("Find", !!hide); if (!hide) return;
        const { at, yaw, design } = hide; void world.place("Find", seen(at), yaw + slope.bend.yaw(at)); void w.specials?.want(design); void w.tell("Find:look", gearAt(kindOf(progress.gear), design));
    }
    function found(h: Hide) {
        hide = null; world.show("Find", false); const d = DESIGNS[h.design]; earned(() => feat(`found:${d.special!.key}` as Feat));
        world.sound("special"); world.buzz(1, .4); hud.pop(`${d.name.toUpperCase()}!`, "Yours, as a board and as skis", 5, 6);
    }

    // something an act set loose: it got this rider, or only just didn't
    function meet(m: Met, way: number, at: P) {
        if (m.kind === "close") { const paid = scorer.act("Close Call", 300, secs()); void toRide("boost", .06); world.sound("trick1"); world.buzz(.45, .12); hud.pop("CLOSE CALL!", `+${big(paid.points)}`, 1.1, 2); return; }
        const a = way * Math.PI / 180, { hit } = m, { x, z } = inward(m, at, p => run.beside(p)); void toRide("px", x * Math.cos(a) + z * Math.sin(a)); void toRide("pz", z * Math.cos(a) - x * Math.sin(a)); void toRide("blow", (hit.deep ? SUNK : SLOWED) * (m.speed < CRAWL ? .3 : 1));
        if (hit.deep) deep = secs() + hit.deep; if (hit.drain) void toRide("boost", -hit.drain);
        world.sound("crash"); world.buzz(1, .25); hud.pop(hit.say, "", 1.3, 3);
    }

    // --- grabs and specials ---
    function grab(name: string, hand: number) {
        asked = null; if (!special) { if (!grabs.includes(name)) grabs.push(name); hud.pop(name, "", 1, 1); } grabAt ||= secs(); grabHand = hand; if (!special) { const of = GRABS[kindOf(progress.gear)]; const k = (["left", "up", "down", "right", "none"] as const).findIndex(d => of[d] === name); show(k + 1); if (k >= 0 && k < 4) named = true; } world.buzz(.35, .06, hand < 0 ? undefined : hand);
    }
    const inAir = () => (phase === "ride" || phase === "fan") && st === 1 && launched > 0;
    // Only the button pressed in the air starts one, never one held since before: with an endless boost it is held all the time. The boost is gone at once, whatever becomes of the trick
    function trySpecial(waited = false) {
        if (!inAir() || special || boost < FULL || !grips.size || (!waited && now() - pressedAt > FRESH_FOR)) return false;
        const up = secs() - launched; if (up < SURE) { const from = launched; void wait((SURE - up) * 1000 + 5).then(() => { if (launched === from) trySpecial(true); }); return true; } // a bump in the snow is no jump: it waits a blink, and does nothing if they are down again by then
        const way = stickOf(stick.x, stick.y), move = practice.special(way) ?? specialFor(progress.career, way, specials.used, sled);
        special = { move, from: now(), whole: false }; pressedAt = -Infinity; toy = null; specials.start(move.name); boost = 0; endGrab(); w.flown?.(); // the direction picked this one and is no flip any more
        void toRide("boost", -1); void toRide("uber", move.id); if (sled) stunt(0); w.shout({ tag: UBER, slot, move: move.id });
        world.sound("special"); world.buzz(1, .4); hud.pop(move.name.toUpperCase(), move.line, 1.6, 2); did("special");
        for (const [at, sound] of ECHO[move.id] ?? []) setTimeout(() => { if (special?.move === move) world.sound(sound); }, at * 1000);
        return true;
    }
    // off the snow with a full boost: two short knocks in the hands, and the first times the buttons
    function cue() {
        if (cued || !inAir() || special || boost < FULL || secs() - launched < .2) return; cued = true; world.buzz(.6, .06); setTimeout(() => world.buzz(.6, .06), 130);
        if (cues < 3 && !practice.on() && !progress.learned.includes("special")) { cues++; hud.pop("NOW: SPECIAL", `${w.words.grip} + ${w.words.boost}`, 1.2, 2); }
    }
    const toldOf = new Map<string, number>();
    let over = false, sentGrip = false; // a key that turns the rider over does so without a hand on the board
    // what was first counts: the grip with the stick at rest takes a grab, and the stick then only picks which. The stick first, then the grip, flips and rolls
    let grabbing = false, pushed = false /* the stick was newly pushed in this flight: one held since the snow does not count */, tapFrom = 0, ringed = false /* in a headset: a hand took the board at one of the places around the rider (RideGraph, Grabs) */, slipped = -Infinity, reached = 0;
    // what the graph hears of a grab. 1: on a keyboard the stick is picking which, and turns nothing; 2: one is held and the stick spins and flips; 0: none, or a second grip as well, and the stick does all with it, rolls too
    let named = false /* a direction has named it */, turnable = false /* and was let go: the next push turns */, level = 0, drawn = 0;
    function tellGrab() { const to = ringed ? (grips.size > 1 ? 0 : 2) : !grabbing ? 0 : turnable ? 2 : 1; if (to === level) return; level = to; if (slot >= 0) void toRide("grab", to); }
    function holds(on: boolean) { grabbing = on; if (!on) named = turnable = false; tellGrab(); }
    // the board and the legs take the grab: one's own, and for everybody else
    function show(k: number) { if (k === drawn) return; drawn = k; if (slot < 0) return; void toRide("take", k); void w.tell("Board:grab", slot * 100 + k); w.shout({ tag: GRAB, slot, k }); }
    function thrown() { const on = over || grips.size > 0; if (slot < 0) { sentGrip = false; return; } if (on !== sentGrip) { sentGrip = on; void toRide("grip", on ? 1 : 0); } }
    function flip(on: boolean) { over = on; thrown(); }
    function grip(down: boolean, hand: number) {
        const was = grips.size; if (down) grips.add(hand); else grips.delete(hand);
        if (!grips.size) holds(false); else if (!was && !sled && !over && w.words.keys && !(inAir() && pushed)) holds(true); else tellGrab();
        if (!was !== !grips.size) thrown(); // held after the stick was pushed, it throws the whole body: flips and rolls
        if (setting) { void toRide("drag", down ? hand : 2 + hand); return; }
        if (!down) { if (hand === grabHand || asked?.hand === hand || (ringed && !grips.size)) endGrab(); return; }
        if (ringed && hand === grabHand) endGrab(); // pressed again with no release heard: the old grab is over
        if (!w.words.keys && !sled && !special && !ringed && inAir()) void toRide("reach", hand);
        stillAt = now(); if (inAir() && !practice.inTunnel()) trySpecial(); // the hand may come a moment after the button
    }
    let crouchAt = 0;
    // A tap on the button uses what the rider carries; held down for five seconds it leads back to the hut, and a bar, ticks and the hand say how far that is. Letting go stops it.
    // After a run everybody goes back to the hut by themselves; there the button only makes it sooner
    const use = () => phase === "ride" && !carried && items.use();
    function leaving(down: boolean, was: boolean) {
        if (!down) { const tapped = exitSince && now() - exitSince < TAP; unhold(); if (tapped && !w.words.keys) use(); return; } // on the keyboard E does that
        if (!was && practice.tied() && phase !== "done") { leaveRamp(); return; } // down at the lake the ride is over, as for everybody
        if (was || phase === "hut" || phase === "boarding") return;
        if (phase === "done" || (phase === "watch" && gone)) { if (now() - doneAt > 1500) homeAt = 0; return; }
        unhold(); exitSince = now();
    }
    function unhold() { exitSince = exitTicks = 0; hud.bar(null); }
    function holding(t: number) {
        if (!exitSince) return; if (phase === "hut" || phase === "boarding" || phase === "done" || (phase === "watch" && gone)) { unhold(); return; }
        const held_ = t - exitSince; if (held_ < TAP) return; const full = Math.min(1, held_ / LEAVE), rest = Math.ceil((LEAVE - held_) / 1000);
        if (held_ < LEAVE || busy || switching) { // at the end while they are just put on another board: as soon as that is done
            hud.bar(phase === "guest" ? "GET OFF THE SLED" : phase === "fan" ? "GET OFF" : "BACK TO THE HUT", full, Math.max(0, rest)); const n = Math.floor(held_ / 1000); if (held_ < LEAVE && n > exitTicks) world.step(exitTicks = n); if (held_ < LEAVE) world.buzz(.1 + full * .5, .09); return;
        }
        unhold(); world.sound("go"); world.buzz(1, .35); if (phase === "guest") void getOff_(); else if (mounts.riding() !== null) mounts.dismount(); else void left();
    }
    // the kit's intents with either stick, so one hand is enough whichever it is
    const steer = (i: ControlIntents) => mounts.steer({ ...i, exit: false, jump: !practice.deaf(i.jump) && i.jump && (phase === "ride" || yard) && !practice.inTunnel(), action: i.action && (!practice.on() || (inAir() && !practice.inTunnel())) });
    function intents(i: ControlIntents) {
        const jumped = i.jump && !held?.jump; if (jumped) crouchAt = now(); const acted = i.action && !held?.action; leaving(i.exit, held?.exit ?? false); held = i; const before = stickOf(stick.x, stick.y); stick = { x: i.turn, y: i.moveY };
        if (phase === "watch") { const to = stickOf(i.turn, i.moveY); if (to !== before && (to === "left" || to === "right")) another(to === "left" ? -1 : 1); if (jumped) ring(); return; } // a flick of the stick, not a stick held
        const way = stickOf(i.turn, i.moveY); if (way === "none" || !inAir()) pushed = false; else if (way !== before) pushed = true; if (way !== "none") { stillAt = now(); if (inAir()) { leaned = way; } }
        if (grabbing && grabHand >= 0 && !special && inAir()) { if (named && (way === "none" || before === "none")) { turnable = true; tellGrab(); } else if (!turnable && way !== "none" && way !== before) grab(grabName(kindOf(progress.gear), way), grabHand); }
        if (jumped && phase === "fan" && setting) void left(); // done: the places are kept as they were let go
        if (jumped && practice.on()) practice.onward();
        if (phase === "count" && jumped && mode !== 2) heats.ready(); if (phase === "count" && slope.free && jumped) goAt = now(); // kept, should the getting on not be over yet
        steer(i); // at the start and at the end the button says something else
        if (acted && !practice.inTunnel()) { pressedAt = inAir() ? now() : -Infinity; tapFrom = inAir() ? now() : 0; if (!trySpecial() && !inAir() && phase === "ride" && !special && (boost > .05 || specials.endless(secs()))) { world.sound("boost"); world.buzz(.5, .12); did("boost"); } }
        // the button's own trick is a short tap and comes on letting go: held down it is the boost and nothing else
        if (!i.action && tapFrom) { if (now() - tapFrom < SHORT && !special && !practice.inTunnel()) tryToy(); tapFrom = 0; }
    }

    /** The account's own save has come: nothing moves under a rider on the way down, so it waits until they are at the hut. */
    function takeOver() {
        const { next, news } = handed!; handed = null; const gear = progress.gear; Object.assign(progress, next(progress)); w.storage.write(SAVE, progress);
        if (progress.gear !== gear) { look = designOf(progress.gear); kind = kindOf(progress.gear); }
        hut(); for (const s of w.slopes) for (const k of ["race", "trick"] as const) w.ranked?.(k, s.index);
        if (news) tellMe("WELCOME BACK", "Your boards and records are here", 5);
    }
    // --- nobody is left in a gondola ---
    let cabin = false, alone = 0, boxed = 0, adrift = 0, still = { mark: "", at: 0 }; // cabin: in the travelling one, where the app's Respawn leads; since when something is as it should not stay
    function net(t: number) {
        // a board that was asked for long ago and is granted only now would carry them off
        if (phase === "hut" && mounts.riding() !== null) { mounts.dismount(); if (w.travel.busy()) w.travel.respawned(); else void rescue("a board that came after it was given up"); return; }
        adrift = !busy && !switching && (phase === "count" || phase === "ride" || phase === "done" || phase === "fan") && mounts.riding() !== slot ? adrift || t : 0; if (adrift && t - adrift > ADRIFT) { adrift = 0; warn("The rider was on no board any more, and nobody had said so: back to the hut"); void left(); return; }
        const idle = !busy && !w.travel.busy();
        alone = cabin && idle && (phase === "hut" || phase === "guest" || phase === "watch") ? alone || t : 0; if (alone && t - alone > LEFT_IN) { alone = 0; cabin = false; if (phase === "guest") void getOff_(); else if (phase === "watch") void left(); else void homeward(); return; }
        boxed = inCar && idle && !aboard && phase === "hut" && t < awayUntil ? boxed || t : 0; if (boxed && t - boxed > BOXED) { boxed = 0; void rescue("the hut's gondola, which had left with others"); return; }
        // the last one: whatever it is, when nothing moves for longer than that can take, it ends
        const on = w.travel.waits(), mark = on || busy || phase === "boarding" ? `${phase} ${slot} ${on?.mark ?? ""}` : ""; if (mark !== still.mark) still = { mark, at: t };
        if (mark && t - still.at > (on?.most ?? HELD)) { still = { mark: "", at: t }; void rescue(on?.what ?? (phase === "boarding" ? "a board at the start" : "getting on or off"), on?.where ?? null); }
    }
    // whatever this player waited for: it ends here, everything is as at the hut again, and they stand on the platform in front of it
    async function rescue(why: string, where: string | null = null) {
        warn(`Out of the gondola, in front of the hut. It waited for: ${why}`); const was = phase, sat = seatedAt; way.stop(); busy = true; phase = "hut"; switching = hopping = hutward = due = aboard = inCar = cabin = early = false; laid = gate = null; offCar = () => {}; awayUntil = 0;
        heats.leave(); watch.leave(); void getUp(); sleds.release(); sleds.off(); sled = false; from = null; seatedAt = -1; practice.leave(); items.stop(); noSpecial(); roar(false, true); if (was === "guest" && sat >= 0) void w.tell(`Ride${sat}:guest`, 0); if (mounts.riding() !== null) mounts.dismount(); slot = -1;
        hud.wipe(); for (const n of ["Hud", "Next", "DockLeave"]) world.show(n, false); ghosts(paced = 0); await w.travel.rescue(w.turn()); indoors(); busy = false; hut(); if (where && where !== "hut") tellMe("THE SLOPE DID NOT ARRIVE", "Please try the gondola again");
    }

    // ten times a second: clocks, countdown, combos, and a special that has run its turns
    function tick() {
        if (handed && phase === "hut" && !busy) takeOver();
        const t = now(); if (newsEnds && (t > newsEnds || (!newsStays && phase !== "hut" && phase !== "boarding"))) { newsEnds = 0; world.say("HudNews", ""); } hud.tick(t); items.tick(); sledding(); if (phase === "boarding") { const place = w.maps[slope.id]; heats.loading(place.ready() ? 100 : Math.min(98, place.progress() * 100)); } roster(); rack();
        for (const n of heats.tick()) heard(n); if (phase === "count") glide(); if (phase === "count" || phase === "ride") pacers(); looking(t); if (due && !busy) { due = false; void depart(); } net(t);
        if (phase === "hut") invite(); else if (phase === "done" && !busy && t - shown > 500) { shown = t; results(); }
        holding(t);
        if (phase === "done" && !busy) { // friends still on their way down are waited for, but not for ever
            if (homeAt && t - doneAt < FRIENDS && mode !== 2 && heats.group().some(r => r.uid !== w.me() && r.phase === "ride")) homeAt = Math.max(homeAt, t + RESULT); if (t > homeAt) { homeAt = Infinity; mounts.dismount(); return; }
        }
        // a grip that came first takes hold of the board, wherever the stick goes after it; a grip onto a pushed stick is a flip or a roll instead
        // nothing is ever landed in the fan: what a landing would clear is cleared as soon as a trick is through, or it would stand in the way of the next one
        if (phase === "fan" && !ringed && (special ? done() >= 1 : !toy || t > toy.until)) { if (special) { special = null; specials.reset(); } toy = null; grabs = []; antics = []; wild = 0; pose = 0; cued = false; }
        if (phase === "fan" && !setting && t - beat > 1000) { beat = t; w.shout({ tag: "alp:fan" }); } // so nobody else steps into the same air
        if (!setting && !w.words.keys && grips.size && !ringed && !sled && !special && inAir() && t - reached > 120) { reached = t; for (const hand of grips) void toRide("reach", hand); } // a hand may come to its place with the grip already closed
        if (ringed) { if (!inAir() || special) { slipped = now(); endGrab(); } }
        else if (w.words.keys && grips.size && !sled && inAir() && !special) {
            const way = stickOf(stick.x, stick.y), hand = [...grips][0];
            if (grabHand < 0 && !asked) { if (!grabbing && pushed) grab(grabName(kindOf(progress.gear), way), hand); /* turning already: grabbed as it goes */ else if ((grabbing || way === "none") && t - stillAt > 180) { asked = { hand, at: t }; void toRide("hand", hand); } }
        } else if (grabHand >= 0 || asked) endGrab();
        if (asked && t - asked.at > 300) grab(grabName(kindOf(progress.gear), leaned), asked.hand);
        lay.away(phase !== "hut"); lay.tick();
        if (over || grips.size > 0) practice.gripped(); practice.tick(Boolean(held?.jump)); if (practice.on() && phase === "ride") steer(held ?? STILL); // the hands are only heard when they move, and what the jump button is for changes on the way
        if (phase === "count" && practice.on()) { if (!busy && practice.steer(stick.x, stick.y, t >= goAt)) go(); }
        else if (phase === "count" && slope.free) { if (stick.y < .3) eased = true; else if (eased && stick.y > .4) goAt = Math.min(goAt, t); setOut(t); }
        else if (phase === "count") {
            const ms = mode === 2 ? goAt - t : heats.left(), left = Math.ceil(ms / 1000); if (mode !== 2 && ms > 3000) waiting(ms); else if (left !== countShown && mode !== 2) hud.free();
            if (left !== countShown) { countShown = left; if (left > 0 && left <= 3) { hud.count(`${left}`); world.sound("beep"); world.buzz(.3, .06); } else if (left > 3) hud.count(`<size=50%>${left}</size>`); }
            if (mode === 2 && t >= goAt) go();
        }
        if (phase !== "ride") return;
        antix(t); wheelie();
        const s = (t - startAt) / 1000;
        if (held?.jump && st === 0) { const load = Math.min(1, (t - crouchAt) / 620); if (load > .25) world.buzz(.08 + load * .42, .05); } // the jump building up, felt in both hands
        if (special && !special.whole && done() >= 1) { special.whole = true; world.buzz(.35, .08); } cue();
        if (practice.on()) return;
        if (specials.over(secs())) { counted(); hud.pop("ENDLESS BOOST IS OVER", `${NEED} specials bring it back`, 2, 2); world.sound("beep"); }
        if (st === 0 && Math.abs(stick.x) > .4 && (steered += .1) > .8) did("steer");
        if (!coach.done() && run.last && !special) { const tip = coach.tip({ t: secs(), grounded: st === 0, at: run.last, speed, boost, crouched: Boolean(held?.jump) }); if (tip) hud.pop(tip.line, tip.sub, tip.seconds, 1); }
        const help = mode === 0 && heats.group().length > 1 ? helpFor(heats.behind()) : 0; // comes and goes softly: no jolt when somebody ahead finishes or gets off
        helped += Math.max(-.1, Math.min(.06, help - helped)); if (Math.abs(helped - helping) >= .05 || (!help && helping && helped < .01)) { helping = helped < .01 ? 0 : Math.round(helped * 100) / 100; void toRide("assist", helping); }
        if (helping > .15 && !cheeredOn) { cheeredOn = true; hud.pop("CATCH UP!", "Your boost fills faster and pushes harder", 2, 1); }
        if (st !== 0) scorer.hold(secs());
        const top = scorer.mult >= TOP_COMBO, won = scorer.settle(secs());
        if (won) { hud.pop(`+${big(won)}`, top ? "TOP COMBO" : scorer.longest > 2 ? "Combo landed" : "", 1.8, top ? 4 : 1); if (top) world.sound("medal"); }
        if (mode === 0) {
            const z = run.last?.z ?? 0; let ahead = 0;
            for (const time of slope.times) { const at = Math.min(slope.pace.z.length - 1, (s * slope.pace.seconds) / time), k = Math.floor(at); if (slope.pace.z[k] > z) ahead++; }
            hud.time(s - run.hits * GATE_BONUS, now() - bonusAt < 1300 ? `<color=#7CFF6B>-${GATE_BONUS} s</color>` : heats.group().length > 1 ? `${th(heats.place().place)} of ${heats.place().of}` : ahead < 3 ? `${MEDALS[3 - ahead]} PACE` : "");
        } else if (mode === 1) hud.top(big(scorer.score), scorer.mult ? `+${big(scorer.pot)} x${scorer.mult}` : "");
    }
    practice.off(); hut(); world.show("Hud", false); world.show("Next", false); world.show("DockLeave", false); world.show("DockArrow", false); void w.tell("Map:show", table);
    return {
        lookOn: () => void lookOn(), otherRace, another, ring, homeNow, chairSays, offBoard: () => (phase === "watch" ? undefined : left()), watched(uid: string, m: Seat | Cheer | Solo) { const c = watch.hear(uid, m); if (c && c.course === roped) void toChair(c.on, "ring", 1); }, grip, flip, inAir, pickMode, ride, boarded, steppedOut, stepIn, goNow, offCar: (walked: boolean) => offCar(walked), aboard: () => aboard, pickGear, pickPlace, turnPage, pickKind, pickSlope: (i: number) => pickSlope(i), wander, shows, idle, touch, nextSlope: (by: number) => { let i = table; do i = (i + by + w.slopes.length) % w.slopes.length; while (w.slopes[i].free); pickSlope(i); }, slope: () => slope.index, hear, use, intents, tick, left, hut,
        cabin(on: boolean) { cabin = on; }, respawned: () => w.travel.respawned(), // the travelling cabin's own trigger, and the app's Respawn
        phase: () => phase, mode: () => mode, news: tellMe, progress, join(next: (now: Progress) => Progress, news: boolean) { handed = { next, news }; },
        slot: () => slot, sat: (i: number) => sleds.sat(i), device() { HINTS = hints(w.words); hint = 0; coach = teach(); if (slot >= 0) void views(slot, w.settings().steady); items.relabel(); practice.device(); signs(); }, // w.words say other keys now
        flyIn: (jumped = false) => void flyIn(jumped), configure: () => { if (phase === "fan" && setting) void left(); else if (!w.words.keys) void flyIn(false, true); }, setting: () => setting, flown: () => { flownBy = now(); },
        practise, practice: { choose: practice.choose, take: practice.take, heard: practice.heard, on: practice.on, stage: practice.stage, inTunnel: practice.inTunnel },
        mountUp, behindFriend, laid(text: string) { const seen = /^"?look:(\d+)"?$/.exec(text); if (seen) { void w.specials?.want(Number(seen[1])); return; } /* somebody carries a special about */ const s = readLay(text, DESIGNS.length); if (!s) return; lay.hear(s); if (s.what === "lay" && phase === "hut") world.sound("land"); },
        sled(uid: string, m: Record<string, unknown>) { const s = readSled(m), place = s && sleds.hear(uid, s); if (place && phase === "count") { world.sound("gate"); hud.pop("ALL ABOARD!", `${w.nameOf?.(uid) ?? "A rider"} ${place === 1 ? "sits behind you" : "stands at the back"}. Push forward to go`, 4, 4); } },
        friend(uid: string, name: string, b: Beacon) { heats.hear(uid, name, b); },
        called(uid: string, name: string, c: Call) { calls.hear(uid, name, c); }, calls,
        // believed only from the one who rides that board; the graph then checks that somebody is close by
        shoved(uid: string, s: Shove) { if (phase !== "ride" || carried || s.to !== slot || mounts.view(s.by).rider !== uid) return; void toRide("px", s.x); void toRide("pz", s.z); void toRide("push", s.by); },
        // what lies under a friend's board, for the sparks and the water on this screen
        grounded(uid: string, g: { slot: number; under: number }) { if (g.slot !== slot && mounts.view(g.slot).rider === uid) void w.tell(`Ride${g.slot}:soft`, g.under); },
        fired(uid: string, f: { slot: number; hot: Hot }) { if (f.slot !== slot && mounts.view(f.slot).rider === uid) void w.tell(`Ride${f.slot}:fire`, f.hot); },
        // what a friend near by just did, small and only while nothing of one's own stands there; whoever sits behind on the sled is part of it
        gripped(uid: string, g: { slot: number; k: number }) { if (g.slot !== slot && mounts.view(g.slot).rider === uid) void w.tell("Board:grab", g.slot * 100 + g.k); },
        ubered(uid: string, u: { slot: number; move: Special }) {
            if (mounts.view(u.slot).rider !== uid) return; if (u.slot !== slot) void w.tell(`Ride${u.slot}:uber`, u.move.id); /* their board does it here, too */ if (phase === "guest" && u.slot === seatedAt) { hud.pop(u.move.name.toUpperCase(), u.move.line, 1.8, 3); world.sound("special"); world.buzz(.6, .2); return; }
            const all = heats.group(), me = all.find(r => r.uid === w.me()), r = all.find(q => q.uid === uid), t = now(); if (phase !== "ride" || special || practice.on() || !me || !r || Math.abs(r.z - me.z) > NEAR_BY || t - (toldOf.get(uid) ?? -Infinity) < 1000) return;
            toldOf.set(uid, t); hud.pop("", `${short(r.name).toUpperCase()}: ${u.move.name.toUpperCase()}!`, 1.6, .5);
        },
        // another rider set something off: whoever comes down towards it is told what is coming
        acted(id: number) { const a = acts.heard(id), ahead = a && run.last && acts.loose(slope.id).some(l => l.id === id) ? a.at.z - run.last.z : NaN; if (a && phase === "ride" && ahead > -250 && ahead < 400) { hud.pop("LOOK OUT!", a.word, 1.8, 3); world.sound("beep"); world.buzz(.5, .2); } },
        heats, items,
        song: () => ({ trip: heats.trip(), phase, at: heats.line()?.at ?? null, gliding: lane !== null }), // for the song of the ride (ridesong.ts)
        settings() { const s = w.settings(); if (phase === "guest" && seatedAt >= 0) void views(seatedAt, s.steady); if (phase === "watch" && sat >= 0) void toChair(sat, "steady", s.steady ? 1 : 0); if (phase === "watch" || phase === "hut" || phase === "guest") return; void toRide("comfort", s.steady ? 1 : 0); void toRide("body", s.body); },
    };
}
