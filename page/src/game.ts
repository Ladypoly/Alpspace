// One player's run: pick a mode, be carried to a board, count down, ride, land tricks, see the result, go again.
import type { ControlIntents, Mounts, TravelVeil } from "altspacevr-kit/features";
import type { DeviceStorage } from "altspacevr-kit/sdk";
import { GATE_PENALTY, Run, type Course, type P } from "./run.ts";
import { makeHud } from "./hud.ts";
import type { Maps } from "./maps.ts";
import { HUB, type World } from "./scene.ts";
import type { Travel } from "./travel.ts";
import {
    big, clock, DESIGN_NEEDS, DESIGNS, gearOpen, grabName, kindOf, MEDALS, nextUnlock, QUALITY, RACE_MEDALS, raceMedal, reachedGrab, readProgress,
    Scorer, specialFor, SPECIALS, TOP_COMBO, TRICK_MEDALS, trickMedal, unlocked, WORD, type Landed, type Medal, type Special, type Stick,
} from "./tricks.ts";

export type Mode = 0 | 1 | 2;
export const MODE_NAMES = ["RACE", "TRICKS", "FREERIDE"] as const;
type Phase = "hut" | "boarding" | "count" | "ride" | "done";
export interface Settings { steady: boolean; body: boolean; music: boolean }
export interface Wiring {
    world: World;
    course: Course;
    pace: { seconds: number; z: number[] };
    slots: number;
    mounts: Mounts;
    veil: TravelVeil;
    veilTiming: { closeMs: number; holdMs: number; openMs: number };
    maps: Maps;
    travel: Travel; // the cable car, for whatever is not here yet
    storage: DeviceStorage;
    settings: () => Settings;
    tell(message: string, value: number): Promise<void> | void; // straight to a graph on this machine
    shout(message: object): void; // to every page in the room
    others(): number;
    setGear(slot: number, gear: number): void;
    ranked(kind: "race" | "trick"): void;
}
export const LOOK = { tint: { r: .86, g: .92, b: 1 }, glow: { r: 1, g: 1, b: 1 } };
export const BLINK = { closeMs: 150, holdMs: 40, openMs: 480 }, CARRY = { closeMs: 420, holdMs: 420, openMs: 620 }; // sitting down on the spot; being taken somewhere else
const GATE_X = [-6, 0, 6], HUT_GONE = 150; // where the three gates stand; how far down the crest has long hidden the hut
const SAVE = "alpspace.progress.v1";
const HINTS = [
    ["Stick: turn    Forward: tuck    Back: brake", "Tap A: small jump    Hold A, let go: big jump"],
    ["In the air: stick spins you", "Hold grip and push the stick: flips and rolls"],
    ["Let go of the stick and you land straight", "Grip without the stick grabs the board"],
    ["Tricks fill your boost. Trigger burns it", "Full boost: grip + trigger in the air = special"],
];
const wait = (ms: number) => new Promise<void>(done => setTimeout(done, ms));
const stickOf = (x: number, y: number): Stick => (Math.max(Math.abs(x), Math.abs(y)) < .4 ? "none" : Math.abs(x) > Math.abs(y) ? (x > 0 ? "right" : "left") : y > 0 ? "up" : "down");

export function makeGame(w: Wiring) {
    const { world, course, mounts } = w;
    const hud = makeHud(world);
    const progress = readProgress(w.storage.read(SAVE));
    let phase: Phase = "hut", mode: Mode = 0, slot = -1, busy = false, switching = false;
    let run = new Run(course), scorer = new Scorer(), startAt = 0, goAt = 0, countShown = -1, hint = 0, doneAt = 0;
    let boost = 0, st = 0, speed = 0, launched = 0, carried = false, icy = false;
    let stick = { x: 0, y: 0 }, held: ControlIntents | null = null;
    let grabs: string[] = [], grabAt = 0, grabbed = 0, grabHand = -1, asked: { hand: number; at: number } | null = null;
    let rolled = 0, leaned: Stick = "none", stillAt = 0; const grips = new Set<number>();
    let special: { move: Special; until: number; whole: boolean } | null = null;
    let sharedGo = 0, railTurn = 0;

    const now = () => performance.now();
    const secs = () => now() / 1000;
    const save = () => w.storage.write(SAVE, progress);
    const toRide = (message: string, value: number) => w.tell(`Ride${slot}:${message}`, value);

    // --- the hut's words ---
    function hut() {
        for (let g = 0; g < 8; g++) {
            const open = gearOpen(progress, g);
            world.say(`GearName${g}`, progress.gear === g ? `<color=#FFD640>${DESIGNS[g % 4]}\nYOURS</color>` : open ? DESIGNS[g % 4] : `<color=#FFFFFF77>${DESIGNS[g % 4]}\nLOCKED</color>`);
        }
        const r = raceMedal(progress.race || 1e9), t = trickMedal(progress.trick);
        world.say("ModeInfo0", progress.race ? `Best ${clock(progress.race)}  ${MEDALS[r]}` : `Bronze: ${clock(RACE_MEDALS[0]).slice(0, -3)}`);
        world.say("ModeInfo1", progress.trick ? `Best ${big(progress.trick)}  ${MEDALS[t]}` : `Bronze: ${big(TRICK_MEDALS[0])}`);
        world.say("ModeInfo2", `Cowbells ${progress.bells.length} / ${course.bells.length}`);
        const next = nextUnlock(progress.career);
        world.say("Specials", SPECIALS.map(s => (progress.career >= s.unlock ? `<color=#FFD640>${s.name}</color>  ${s.way}` : `<color=#FFFFFF66>${s.name}  ${big(s.unlock)}</color>`)).join("\n") + `\n<size=80%>Career ${big(progress.career)}${next ? "" : "  ALL YOURS"}</size>`);
        world.say("Welcome", "<b>Pick a board or skis on the right</b>\nthen walk through a gate outside");
    }
    function pickGear(g: number) {
        if (!gearOpen(progress, g)) { world.sound("miss"); world.say(`GearName${g}`, `<color=#FF9A7A>${DESIGN_NEEDS[g % 4]}</color>`); setTimeout(hut, 2600); return; }
        progress.gear = g; save(); world.sound("click"); hut();
    }

    // --- getting on ---
    // the free board nearest to the gate just walked through; they stand two metres apart
    function freeSlot(gate: number) {
        const off = (i: number) => Math.abs((i - (w.slots - 1) / 2) * 2 - GATE_X[gate]);
        return Array.from({ length: w.slots }, (_, i) => i).filter(i => mounts.view(i).rider === null).sort((a, b) => off(a) - off(b))[0] ?? -1;
    }
    const carry = (how: typeof BLINK, move: () => Promise<void>) => { Object.assign(w.veilTiming, how); return w.veil.carry(LOOK, move); };
    async function ready() {
        const s = w.settings();
        await toRide("home", 1); await toRide("comfort", s.steady ? 1 : 0); await toRide("body", s.body ? 1 : 0); await toRide("hold", 1); await toRide("gear", progress.gear);
        w.setGear(slot, progress.gear);
        await wait(300);
    }
    async function board() {
        mounts.ride(slot);
        for (let i = 0; i < 70 && mounts.riding() !== slot; i++) await wait(100);
        return mounts.riding() === slot;
    }
    async function start(next: Mode) {
        if (busy || phase !== "hut") return;
        const free = freeSlot(next);
        if (free < 0) { world.sound("miss"); world.say("Welcome", "All eight boards are out.\nOne is back in a minute."); return; }
        busy = true; mode = next; slot = free; phase = "boarding"; world.sound("click");
        const here = w.maps.slope.ready();
        if (!await w.travel.to("slope")) { phase = "hut"; slot = -1; await w.travel.home(); busy = false; world.say("Welcome", "The slope did not arrive.\nPlease try the gate again."); return; }
        if (!here && mounts.view(slot).rider !== null) slot = Math.max(0, freeSlot(next)); // taken by a friend meanwhile
        await ride(here ? BLINK : CARRY);
        w.travel.out();
        busy = false;
    }
    async function ride(how: typeof BLINK) {
        let on = false;
        await ready(); // the board is dressed and waiting before the eyes close
        await carry(how, async () => { on = await board(); if (on) line(); });
        if (on) return;
        phase = "hut"; slot = -1; hud.wipe(); world.show("Hud", false);
        await w.travel.home();
        world.say("Welcome", "That board was just taken.\nTry the gate again.");
    }
    // everything a fresh run starts from
    function line() {
        run = new Run(course, progress.bells); scorer = new Scorer(); st = 1; launched = 0; special = null; carried = false; rolled = 0; leaned = "none"; if (icy) { icy = false; void toRide("ice", 0); } void toRide("boost", -1); void toRide("boost", .15); grabs = []; grabbed = 0; grabHand = -1; countShown = -1;
        phase = "count"; hud.wipe(); world.show("Hud", true); if (mode === 1) hud.top("0");
        for (let i = 0; i < course.bells.length; i++) world.show(`Bell${i}`, !progress.bells.includes(i));
        world.show("Next", mode === 0);
        if (mode === 0) nextGate();
        void w.tell("Pace:go", mode === 0 ? 1 : 0);
        const t = now();
        if (mode === 0 && sharedGo > t + 2500) goAt = sharedGo;
        else {
            goAt = t + (mode === 0 ? (w.others() > 0 ? 9000 : 6000) : 4400);
            if (mode === 0 && w.others() > 0) w.shout({ tag: "alp:go", in: goAt - t });
        }
        hint = (hint + 1) % HINTS.length;
        hud.pop(MODE_NAMES[mode], mode === 0 && w.others() > 0 ? "Friends can join at the red gate" : HINTS[hint][0], 2.4, 2);
        setTimeout(() => { if (phase === "count") hud.pop(HINTS[hint][0], HINTS[hint][1], 4, 2); }, 1800);
    }
    function nextGate() {
        const g = course.gates[run.gate];
        if (g) void world.place("Next", g.position, g.yaw); else world.show("Next", false);
    }
    function go() {
        phase = "ride"; startAt = now(); void toRide("hold", 0); world.sound("go"); hud.count("GO!"); setTimeout(() => hud.count(""), 900); world.buzz(.7, .15);
        if (mode === 0) void w.tell("Pace:go", 2);
    }

    // --- the end of a run ---
    function unlocks(before: number, gearBefore: boolean[]) {
        const news = [...unlocked(progress.career).filter(s => s.unlock > before).map(s => `New special: ${s.name}`), ...[0, 1, 2, 3].filter(g => !gearBefore[g] && gearOpen(progress, g)).map(g => `New board and skis: ${DESIGNS[g]}`)];
        if (news.length) setTimeout(() => {
            world.sound("unlock"); const text = news.slice(0, 2);
            if (phase !== "hut") { hud.pop("UNLOCKED", text.join("    "), 6, 5); return; }
            world.say("Welcome", `<color=#FFD640><b>UNLOCKED</b></color>\n${text.join("\n")}`); setTimeout(() => { if (phase === "hut") hut(); }, 7000);
        }, 3200);
    }
    const openNow = () => [0, 1, 2, 3].map(g => gearOpen(progress, g));
    function finish() {
        phase = "done"; doneAt = now(); void w.maps.hut.load(); // back in place by the time anyone asks for it
        void toRide("hold", 1); void toRide("spspin", 0); void toRide("spflip", 0); special = null;
        const before = progress.career, gear = openNow(), seconds = (now() - startAt) / 1000 + run.missed * GATE_PENALTY;
        scorer.settle(secs(), true); progress.career += scorer.score;
        let medal: Medal = 0, line = "", sub = "";
        if (mode === 0) {
            medal = raceMedal(seconds); const record = !progress.race || seconds < progress.race; if (record) progress.race = seconds;
            hud.top(clock(seconds)); line = medal ? `${MEDALS[medal]} MEDAL` : "FINISH"; sub = `${clock(seconds)}${run.missed ? `  (${run.missed} missed, +${run.missed * GATE_PENALTY} s)` : ""}${record ? "  NEW BEST" : ""}`;
            w.shout({ tag: "alp:done", seconds }); w.ranked("race");
        } else if (mode === 1) {
            medal = trickMedal(scorer.score); const record = scorer.score > progress.trick; if (record) progress.trick = scorer.score;
            line = medal ? `${MEDALS[medal]} MEDAL` : big(scorer.score); sub = `${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}${scorer.best.points ? `    Best: ${scorer.best.name}` : ""}`; w.ranked("trick");
        } else { line = "DOWN THE MOUNTAIN"; sub = `Cowbells ${progress.bells.length} / ${course.bells.length}    ${big(scorer.score)} trick points`; }
        save(); hut(); world.sound(medal ? "medal" : "go"); if (mode === 1) hud.top(big(scorer.score)); hud.pop(line, sub, 60, 4);
        hud.count("<size=30%>Jump: again\nB or Backspace: hut</size>"); world.buzz(.6, .3); unlocks(before, gear);
    }
    async function again() {
        if (busy) return;
        busy = true; switching = true;
        const off = async () => { mounts.dismount(); phase = "boarding"; for (let i = 0; i < 40 && mounts.view(slot).rider !== null; i++) await wait(100); };
        await w.travel.to("hut", async () => { world.show("Hud", false); await off(); }, "BACK TO THE TOP"); // the start is at the hut's door
        let on = false; await carry(CARRY, async () => { if (phase !== "boarding") await off(); await ready(); on = await board(); if (on) line(); });
        w.travel.out(); if (!on) { phase = "hut"; hud.wipe(); world.show("Hud", false); await w.travel.home(); }
        switching = false; busy = false;
    }
    // off the board for any reason but a restart: back to the hut's terrace, points kept
    async function left() {
        if (switching || phase === "hut" || phase === "boarding") return;
        if (phase === "ride") { const before = progress.career, gear = openNow(); scorer.settle(secs(), true); progress.career += scorer.score; save(); unlocks(before, gear); }
        phase = "hut"; busy = true; const was = slot; hud.wipe();
        void w.tell("Pace:go", 0); world.show("Next", false);
        await w.travel.home(undefined, async () => { world.show("Hud", false); void w.tell(`Ride${was}:home`, 1); });
        slot = -1; busy = false; hut();
    }

    // --- what the ride's graph reports ---
    const kept = () => (scorer.kept ? `Combo lost, ${big(scorer.kept)} kept` : "");
    function landed(result: Landed | "crash" | null, quality: number) {
        if (result === "crash") { world.sound("crash"); world.buzz(1, .35); hud.pop("CRASH!", kept(), 1.6, 3); return; }
        world.sound("land"); world.buzz(quality === 3 ? .3 : .6, .1);
        if (!result) return;
        world.sound(result.points >= 3000 ? "trick3" : result.points >= 1200 ? "trick2" : "trick1");
        hud.pop(result.name, `${quality === 2 ? "" : `${QUALITY[quality]}  `}${big(result.points)}${result.mult > 1 ? `  x${result.mult}` : ""}`, 2.6, 2);
        void toRide("boost", result.boost);
        if (result.letter) hud.pop(result.name, `${big(result.points)}  <color=#FFD640>${WORD.slice(0, scorer.letters)}</color><color=#FFFFFF66>${WORD.slice(scorer.letters)}</color>`, 2.6, 3);
        if (result.word) { void toRide("boost", 1); hud.pop("ALPSPACE!", "Boost filled to the top", 4, 5); world.sound("unlock"); }
    }
    function endGrab() { if (grabAt) { grabbed += secs() - grabAt; grabAt = 0; } grabHand = -1; asked = null; }
    function touchdown(spin: number, flip: number, air: number, quality: number) {
        endGrab();
        const done = special; special = null;
        const result = phase === "ride" ? scorer.air(spin, flip, air, quality, grabs, grabbed, secs(), done ? done.move : undefined, rolled) : null;
        grabs = []; grabbed = 0; launched = 0; rolled = 0; leaned = "none";
        if (phase === "ride" && !(quality === 0 && air < .3)) landed(result, quality);
    }
    function carryBack() {
        const c = run.rescue(); carried = true; hud.pop("BACK ON TRACK", "", 1.5, 3);
        for (const [k, v] of [["x", c.position.x + HUB.x], ["y", c.position.y + HUB.y + 1.6], ["z", c.position.z + HUB.z], ["goto", 1]] as const) void toRide(k, v);
    }
    function hear(text: string) {
        const [what, ...rest] = text.replace(/"/g, "").split(":"); const n = rest.map(Number);
        if (n.some(v => !Number.isFinite(v)) || phase === "hut") return;
        if (what === "p") return moved({ x: n[0] / 10 - HUB.x, y: n[1] / 10 - HUB.y, z: n[2] / 10 - HUB.z });
        if (what === "s") {
            speed = n[0] / 10; boost = n[1] / 100; const was = st; st = n[2];
            if (st === 1 && was !== 1) launched = secs();
            if (phase === "ride") hud.boost(boost >= .95);
        } else if (what === "roll") rolled = n[0];
        else if (what === "land") { const q = n[2] % 10; touchdown(n[0], n[1], (n[2] - q) / 1000, q); }
        else if (what === "rail") { touchdown(n[0], n[1], n[2] / 100, 2); railTurn = 0; world.buzz(.4, .1); }
        else if (what === "grind") { const r = phase === "ride" ? scorer.rail(n[0] / 100, railTurn, secs()) : null; if (r) landed(r, 2); }
        else if (what === "jump") { world.sound("jump"); world.buzz(.25 + n[0] / 200, .08); launched = secs(); }
        else if (what === "hit") { world.sound("crash"); world.buzz(1, .3); if (phase === "ride") { scorer.crash(); hud.pop("OUCH!", kept(), 1.4, 3); } }
        else if (what === "stuck" && phase === "ride") carryBack();
        else if (what === "there") carried = false;
        else if (what === "hand" && asked) {
            const [x, y, z] = n.map(v => v / 100), near = Math.abs(x) < .5 && Math.abs(z) < 1.1 && y > -1.15 && y < -.45;
            grab(near ? reachedGrab(kindOf(progress.gear), x, z) : grabName(kindOf(progress.gear), leaned), asked.hand);
        }
    }
    function moved(at: P) {
        if (phase !== "ride") { run.last = at; return; }
        if (at.z > HUT_GONE && w.maps.hut.ready()) w.maps.hut.drop();
        if (!carried && run.lost(at)) carryBack();
        const ice = st === 0 && run.onIce(at); if (ice !== icy) { icy = ice; void toRide("ice", ice ? 1 : 0); }
        for (const pass of run.move(at, carried)) {
            if (pass.kind === "finish") { finish(); return; }
            if (pass.kind === "bell") {
                progress.bells.push(pass.index); save(); world.show(`Bell${pass.index}`, false); world.sound("cowbell"); world.buzz(.5, .15);
                const all = progress.bells.length === course.bells.length; if (all) { progress.career += 10000; world.sound("unlock"); }
                hud.pop(all ? "ALL THE COWBELLS!" : "COWBELL!", all ? "+10 000 career points" : `${progress.bells.length} of ${course.bells.length}`, 2.6, 4);
            } else if (mode === 0) {
                nextGate(); world.sound(pass.hit ? "gate" : "miss");
                if (pass.hit) void toRide("boost", .015); else hud.pop("GATE MISSED", `+${GATE_PENALTY} seconds`, 1.6, 3);
            }
        }
    }

    // --- grabs and specials ---
    function grab(name: string, hand: number) {
        asked = null; if (!special) { if (!grabs.includes(name)) grabs.push(name); hud.pop(name, "", 1, 1); } grabAt ||= secs(); grabHand = hand; world.buzz(.35, .06, hand < 0 ? undefined : hand);
    }
    const inAir = () => phase === "ride" && st === 1 && launched > 0;
    function trySpecial() {
        if (!inAir() || special || boost < .95 || !grips.size || !held?.action) return;
        const move = specialFor(progress.career, stickOf(stick.x, stick.y));
        special = { move, until: now() + move.seconds * 1000, whole: false };
        void toRide("spspin", move.spin); void toRide("spflip", move.flip); void toRide("boost", -1);
        world.sound("special"); world.buzz(1, .4); hud.pop(move.name.toUpperCase(), move.line, 2.4, 4);
    }
    function grip(down: boolean, hand: number) {
        const was = grips.size; if (down) grips.add(hand); else grips.delete(hand);
        if (slot >= 0 && !was !== !grips.size) void toRide("grip", grips.size ? 1 : 0); // held, the stick throws the whole body: flips and rolls
        if (!down) { if (hand === grabHand || asked?.hand === hand) endGrab(); return; }
        stillAt = now(); if (inAir()) trySpecial();
    }
    let crouchAt = 0;
    // the kit's intents with either stick, so one hand is enough whichever it is
    function intents(i: ControlIntents) {
        const jumped = i.jump && !held?.jump; if (jumped) crouchAt = now(); const acted = i.action && !held?.action; held = i; stick = { x: i.turn, y: i.moveY };
        const way = stickOf(i.turn, i.moveY); if (way !== "none") { stillAt = now(); if (inAir()) leaned = way; }
        if (phase === "done" && jumped && now() - doneAt > 1500) { void again(); return; }
        if (st === 2 && Math.abs(i.turn) > .5) railTurn = 90;
        mounts.steer(i);
        if (acted) { trySpecial(); if (phase === "ride" && !special && boost > .05) { world.sound("boost"); world.buzz(.5, .12); } }
    }

    // ten times a second: clocks, countdown, combos, and a special that has run its turns
    function tick() {
        const t = now(); hud.tick(t);
        // a grip with the stick at rest takes hold of the board; with the stick pushed it is a flip or a roll instead
        if (grips.size && inAir() && !special && stickOf(stick.x, stick.y) === "none") {
            if (grabHand < 0 && !asked && t - stillAt > 180) { const hand = [...grips][0]; asked = { hand, at: t }; void toRide("hand", hand); }
        } else if (grabHand >= 0 || asked) endGrab();
        if (asked && t - asked.at > 300) grab(grabName(kindOf(progress.gear), leaned), asked.hand);
        if (phase === "count") {
            const left = Math.ceil((goAt - t) / 1000);
            if (left !== countShown) { countShown = left; if (left > 0 && left <= 3) { hud.count(`${left}`); world.sound("beep"); world.buzz(.3, .06); } else if (left > 3) hud.count(`<size=50%>${left}</size>`); }
            if (t >= goAt) go();
        }
        if (phase !== "ride") return;
        const s = (t - startAt) / 1000;
        if (held?.jump && st === 0) { const load = Math.min(1, (t - crouchAt) / 620); if (load > .25) world.buzz(.08 + load * .42, .05); } // the jump building up, felt in both hands
        if (special && t >= special.until && !special.whole) { special.whole = true; void toRide("spspin", 0); void toRide("spflip", 0); }
        if (st !== 0) scorer.hold(secs());
        const top = scorer.mult >= TOP_COMBO, won = scorer.settle(secs());
        if (won) { hud.pop(`+${big(won)}`, top ? "TOP COMBO" : scorer.longest > 2 ? "Combo landed" : "", 1.8, top ? 4 : 1); if (top) world.sound("medal"); }
        if (mode === 0) {
            const z = run.last?.z ?? 0; let ahead = 0;
            for (const pace of RACE_MEDALS) { const at = Math.min(w.pace.z.length - 1, (s * w.pace.seconds) / pace), k = Math.floor(at); if (w.pace.z[k] > z) ahead++; }
            hud.time(s + run.missed * GATE_PENALTY, ["1st", "2nd", "3rd", "4th"][ahead]);
        } else if (mode === 1) hud.top(big(scorer.score), scorer.mult ? `+${big(scorer.pot)} x${scorer.mult}` : "");
    }
    hut(); world.show("Hud", false); world.show("Next", false);
    return {
        start, pickGear, hear, grip, intents, tick, left, hut,
        phase: () => phase, progress,
        slot: () => slot,
        friendGo(inMs: number) { if (phase === "hut" || phase === "boarding") { sharedGo = now() + inMs; world.say("Welcome", "A race starts in a few seconds.\nRed gate to join!"); setTimeout(hut, inMs); } },
        friendDone(name: string, seconds: number) { if (phase !== "hut") hud.pop(`${name} finished`, clock(seconds), 2.5, 2); },
        settings() { if (phase === "hut") return; const s = w.settings(); void toRide("comfort", s.steady ? 1 : 0); void toRide("body", s.body ? 1 : 0); },
    };
}
