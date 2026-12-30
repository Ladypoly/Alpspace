// The trick ramp beside the hut's terrace: pick a trick, read it in three steps, ride down, do it past the people at the rail, hear what was right, and be back at the top a few seconds later.
// Nothing here counts for records, medals or the career. The places are the scene's (tools/PracticeBuild.cs, tools/practice_shape.py); what a rider did comes from the ride's own graph. No app calls in here.
import type { P } from "./run.ts";
import { type Gear, grabName, POSES, type Special, SPECIALS, type Stick, toyFor } from "./tricks.ts";
import type { Words } from "./words.ts";

// --- the ramp, in the hut's metres ---
export const MIDDLE = -28.4, HALF = 5.4, LINE = -48.4, LIP = -5.5, MARKS = 12; // the middle of the run, half its width, where the riders stand, the edge to jump from, and how far before it the blue marks lie
const PAD_Y = 21.5, LIP_Y = 2, ROUND = 16, SLOPE = 38 * Math.PI / 180, KICK = 32 * Math.PI / 180, RISE = .85, APART = 2; // the start's snow, the edge's, the curve between them, a board's middle above it, a lane's width
const FOOT = LIP - ROUND * (Math.sin(KICK) + Math.sin(SLOPE));
/** the height of the run's snow at a place along it */
export const runAt = (z: number) => (z < FOOT ? Math.min(PAD_Y, LIP_Y - ROUND * (Math.cos(SLOPE) - Math.cos(KICK)) + (FOOT - z) * Math.tan(SLOPE)) : LIP_Y - ROUND * (Math.cos(SLOPE) - Math.cos(KICK)) + ROUND * (Math.cos(SLOPE) - Math.sqrt(1 - Math.min(1, (z - FOOT) / ROUND - Math.sin(SLOPE)) ** 2)));
/** five lanes, the first one next to the terrace, 2.8 m outside its rail: friends jump side by side, and nobody waits for more than their own lane */
export const PLACES: readonly P[] = Array.from({ length: 5 }, (_, i) => ({ x: +(MIDDLE + (2 - i) * APART).toFixed(2), y: PAD_Y - .1 + RISE, z: LINE }));
/** the way back up: over the edge of one's own lane, up along the run and in under the eaves of the start house, never through its roof */
export const wayBack = (p: P): P[] => [{ x: p.x, y: LIP_Y + 9, z: LIP + 10 }, { x: p.x, y: p.y + 1.2, z: p.z + 8 }, { ...p, y: p.y - 1.3, z: p.z - 1.1 }];
export const BEND = 13.5, TURN = -22, GAP = 1.4; // past the terrace the hill falls away to the left, clear of the cliff's nose: the flight turns with it. GAP: the ground lies more than 30 m below the flight, and still nobody falls faster than anywhere else
export const EASY = 7; // m/s² instead of 9.8 for whoever wants more time in the air: only after the edge, so that the ramp throws as far as ever
export const RUNOUT = 52, RESULT = 1400, TIMEOUT = 17_000, DARKEST = 8500, FADE = 220; // RUNOUT: nobody slides on further than this, crags stand there. ms: how long a rider reads the verdict before being taken back, and how long a try may last
export const TAG = "alp:school", BEAT = 2500, GONE = 7000; // who stands where: said now and then

// --- the lessons ---
export type Way = Exclude<Stick, "none">;
interface Need { spin?: number; flip?: number; roll?: boolean; grab?: Stick; pose?: number; toy?: Way; special?: Special }
export interface Lesson { id: string; name: string; need: Need; arms?: boolean /* only with tracked hands */ }
const SPECIAL_LESSONS: Lesson[] = SPECIALS.map(s => ({ id: s.name.toLowerCase().replace(/ /g, "-"), name: s.name, need: { special: s } }));
export const LESSONS: readonly Lesson[] = [
    { id: "jump", name: "Jump", need: {} },
    { id: "right", name: "Turn right", need: { spin: 360 } }, { id: "left", name: "Turn left", need: { spin: -360 } },
    { id: "backflip", name: "Backflip", need: { flip: -360 } }, { id: "frontflip", name: "Frontflip", need: { flip: 360 } }, { id: "roll", name: "Barrel Roll", need: { roll: true } },
    { id: "grab", name: "Grab", need: { grab: "none" } }, { id: "tail", name: "Tail Grab", need: { grab: "down" } }, { id: "eagle", name: "Eagle", need: { pose: 1 }, arms: true },
    { id: "turngrab", name: "Turn + Grab", need: { spin: 360, grab: "none" } }, { id: "rodeo", name: "Rodeo", need: { spin: 180, flip: -360 } }, { id: "toy", name: "Pizza Toss", need: { toy: "right" } },
    ...SPECIAL_LESSONS,
];
export const lessonsFor = (flat: boolean) => LESSONS.filter(l => !flat || !l.arms);

/** how this player steers: the sticks (or keys), leaning, or the arms */
export type Body = 0 | 1 | 2;
interface Hands { w: Words; body: Body; gear: Gear }
const low = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
const arrows = (w: Words) => w.stick !== "Stick";
// "the stick back", or the one key of the four that does it
const to = (w: Words, way: Way) => (arrows(w) ? `the ${way} arrow` : `the stick ${{ up: "forward", down: "back", left: "left", right: "right" }[way]}`);
const push = (w: Words, way: Way) => `${arrows(w) ? "press" : "push"} ${to(w, way)}`;
const letGo = (w: Words) => `let go of the ${arrows(w) ? "arrow" : "stick"}`;
const upper = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

export function jumpStep({ w, body }: Hands) {
    if (body === 2) return "At the blue edge throw both hands up";
    if (body === 1) return "Crouch at the blue marks, spring up at the edge";
    return `Hold ${w.jump} at the blue marks, let go at the blue edge`;
}
const side = (n: number): Way => (n > 0 ? "right" : "left");
/** three short steps, with the real keys of this player */
export function steps(l: Lesson, h: Hands): [string, string, string] {
    const { w, body } = h, { need } = l, jump = jumpStep(h), end = `Once round, ${letGo(w)}: you land straight`;
    if (need.special) return [jump, `In the air hold ${w.grip}, ${push(w, need.special.way)}`, `Then tap ${w.boost}. It ends straight by itself`];
    if (need.toy) return [jump, `In the air ${push(w, need.toy)} and tap ${w.boost}`, `The board comes back: ${letGo(w)}`];
    if (need.pose) return [jump, "In the air stretch both arms out to the sides", "Hold them still for a moment"];
    if (need.spin && need.flip) return [jump, arrows(w) ? `In the air hold ${w.grip} and the down and right arrows` : `In the air hold ${w.grip}, push the stick back and right`, `Once over, ${letGo(w)}${arrows(w) ? "s" : ""}: you land straight`];
    if (need.spin && need.grab) return [jump, `In the air ${push(w, side(need.spin))} for one turn`, `${upper(letGo(w))}, then hold ${w.grip}`];
    if (need.spin) return [jump, body === 2 ? `In the air ${need.spin > 0 ? "right" : "left"} hand low, the other one high` : `In the air ${push(w, side(need.spin))} and hold it`, body === 2 ? "Once round, both hands level again" : end];
    if (need.flip) return body === 2 ? [jump, need.flip > 0 ? "In the air stretch both arms ahead" : "In the air both arms low behind your back", "Once over, arms down: you land straight"] : [jump, `In the air hold ${w.grip} and ${push(w, need.flip > 0 ? "up" : "down")}`, `Once over, ${letGo(w)}: you land straight`];
    if (need.roll) return [jump, arrows(w) ? `In the air hold ${w.grip} and the right arrow` : `In the air hold ${w.grip} and push the stick right`, `Once over, ${letGo(w)}: you land straight`];
    if (need.grab === "none") return [jump, `In the air hold ${w.grip}, leave the ${arrows(w) ? "arrows" : "stick"} alone`, `Let go of ${w.grip} before you land`];
    if (need.grab) return [jump, `In the air tap ${to(w, need.grab)}, let go of it`, `Then hold ${w.grip}: your hand goes there`];
    return [jump, "In the air do nothing at all", "You land straight by yourself"];
}
/** what the ghost beside the board has written under it: only the keys */
export function keys(l: Lesson, { w, body }: Hands, short = false): string {
    const { need } = l, way = (s: Way) => (arrows(w) ? { up: "UP", down: "DOWN", left: "LEFT", right: "RIGHT" }[s] : `${short ? "" : "STICK "}${{ up: "FORWARD", down: "BACK", left: "LEFT", right: "RIGHT" }[s]}`), grip = w.grip.toUpperCase(), boost = w.boost.toUpperCase();
    if (need.special) return `${grip} + ${way(need.special.way)} + ${boost}`; if (need.toy) return `${way(need.toy)} + ${boost}`; if (need.pose) return "ARMS OUT";
    if (need.spin && need.flip) return `${grip} + ${arrows(w) ? "DOWN + RIGHT" : "STICK BACK + RIGHT"}`; if (need.spin && need.grab) return `${way(side(need.spin))}, THEN ${grip}`;
    if (need.spin) return body === 2 ? `${need.spin > 0 ? "RIGHT" : "LEFT"} HAND LOW` : way(side(need.spin)); if (need.flip) return body === 2 ? (need.flip > 0 ? "ARMS AHEAD" : "ARMS BACK") : `${grip} + ${way(need.flip > 0 ? "up" : "down")}`;
    if (need.roll) return `${grip} + ${way("right")}`; if (need.grab === "none") return grip; if (need.grab) return `${way(need.grab)}, THEN ${grip}`; return body === 2 ? "HANDS UP" : body === 1 ? "SPRING UP" : w.jump.toUpperCase();
}

// --- one try ---
export interface Try {
    charge: number | null; early: boolean; // how far the jump was loaded, 0 to 1; let go of well before the edge
    spin: number; flip: number; roll: number; quality: number; air: number;
    grabs: string[]; did: string[]; special: string; // arm poses and the board's own tricks by name
    gripped: boolean; // the grip was held in the air
}
export const blank = (): Try => ({ charge: null, early: false, spin: 0, flip: 0, roll: 0, quality: 2, air: 0, grabs: [], did: [], special: "", gripped: false });
export interface Verdict { ok: boolean; line: string; sub: string }
export const lacks = (want: number, got: number): "wrong" | "none" | "half" | "over" | "" => {
    const g = got * Math.sign(want), w = Math.abs(want); return g < -90 ? "wrong" : g < 90 && w >= 180 ? "none" : g < w - 65 ? "half" : g > w + 250 ? "over" : "";
};
const PRAISE = ["", "ALMOST CLEAN", "CLEAN", "PERFECT"];
/** what was right, and the one thing to change. Failing costs nothing, so it never scolds */
export function judge(l: Lesson, t: Try, h: Hands): Verdict {
    const { w, body, gear } = h, { need } = l, no = (line: string, sub: string): Verdict => ({ ok: false, line, sub }), stick = body === 2 ? "arms" : arrows(w) ? "arrow" : "stick", pushed = body === 2 ? "Use your arms" : arrows(w) ? "Press the arrow" : "Push the stick";
    const turned = Math.abs(t.spin) + Math.abs(t.flip), good = (t.charge ?? 0) >= .4 ? "Good jump. " : "", sooner = body === 2 ? "Throw both hands up at the edge" : body === 1 ? "Crouch at the blue marks" : `Hold ${w.jump} at the blue marks`;
    // the trick itself, first what is missing altogether
    const missing = ((): Verdict | null => {
        if (need.special) return t.special === need.special.name ? null : t.special ? no(`THAT WAS ${t.special.toUpperCase()}`, `This one needs ${to(w, need.special.way)}`) : no("NO SPECIAL YET", t.gripped ? `${good}Tap ${w.boost} while you hold ${w.grip}` : `${good}Hold ${w.grip} first, then tap ${w.boost}`);
        if (need.toy) { const { name } = toyFor(need.toy, false); return t.did.includes(name) ? null : t.did.length ? no(`THAT WAS ${t.did[0].toUpperCase()}`, `This one: ${to(w, need.toy)}, no ${w.grip}`) : no("THE BOARD STAYED ON", `${good}Tap ${w.boost} sooner in the air`); }
        if (need.pose) return t.did.includes(POSES[need.pose].name) ? null : no("NO EAGLE YET", `${good}Arms out level, hold them a little longer`);
        if (need.flip) {
            const f = lacks(need.flip, t.flip);
            if (f === "none") return !t.gripped && body !== 2 && turned > 90 ? no("YOU TURNED", `Hold ${w.grip} before you ${arrows(w) ? "press the arrow" : "push the stick"}`) : no("NO FLIP YET", body === 2 ? `${good}Move your arms right after the edge` : `${good}Hold ${w.grip} and ${push(w, need.flip > 0 ? "up" : "down")}`);
            if (f === "wrong") return no("THE OTHER WAY ROUND", body === 2 ? `Arms ${need.flip > 0 ? "ahead" : "behind you"} for this one` : `This one: ${to(w, need.flip > 0 ? "up" : "down")}`);
            if (f === "half") return no("HALF A FLIP MISSING", `${pushed} sooner and hold ${body === 2 ? "them" : "it"} longer`);
            if (f === "over") return no("TOO FAR ROUND", body === 2 ? "Arms down again a little sooner" : `Let go of the ${stick} a little sooner`);
        }
        if (need.spin) {
            const s = Math.abs(need.spin) < 360 ? (Math.abs(t.spin) < 115 ? "none" : "") : lacks(need.spin, t.spin), way = side(need.spin);
            if (need.flip && s) return no("A FLIP, BUT NO TURN", arrows(w) ? "Hold the down and right arrows together" : "Push the stick back and to the side");
            if (s === "none") return t.gripped && Math.abs(t.flip) + Math.abs(t.roll) > 90 ? no("YOU TIPPED OVER", `Leave ${w.grip} alone for a turn`) : no("NO TURN YET", body === 2 ? `${good}${upper(way)} hand low, right after the edge` : `${good}${upper(push(w, way))} right after the edge`);
            if (s === "wrong") return no("THE OTHER WAY ROUND", body === 2 ? `${upper(way)} hand low for this one` : `This one: ${to(w, way)}`);
            if (s === "half") return no("HALF A TURN MISSING", `${pushed} sooner and hold ${body === 2 ? "them" : "it"} longer`);
            if (s === "over") return no("TOO FAR ROUND", body === 2 ? "Hands level again a little sooner" : `Let go of the ${stick} a little sooner`);
        }
        if (need.roll && Math.abs(t.roll) < 295) return Math.abs(t.roll) > 90 ? no("HALF A ROLL MISSING", `${arrows(w) ? "Press the arrow" : "Push the stick"} sooner and hold it longer`) : no("NO ROLL YET", t.gripped ? `${good}${arrows(w) ? "Press the right arrow" : "Push the stick to the side"} as well` : `${good}Hold ${w.grip} before you ${arrows(w) ? "press the arrow" : "push the stick"}`);
        if (need.grab) {
            const name = grabName(gear, need.grab); if (!t.grabs.length) return no(need.spin ? "TURN DONE, GRAB MISSING" : "NO GRAB YET", t.gripped ? `${upper(letGo(w))} while you hold ${w.grip}` : `${good}Hold ${w.grip} ${need.spin ? "after the turn" : "sooner in the air"}`);
            if (need.grab !== "none" && !t.grabs.includes(name)) return no(`THAT WAS ${t.grabs[0].toUpperCase()}`, `Tap ${to(w, need.grab)} first, then hold ${w.grip}`);
        }
        return null;
    })();
    if (t.quality === 0) return missing ? { ...missing, line: missing.line === "NO SPECIAL YET" ? "CRASH!" : missing.line } : no("SO CLOSE: CRASH!", turned + Math.abs(t.roll) > 150 ? (body === 2 ? "All right but the landing: arms level sooner" : `All right but the landing: ${low(letGo(w))} sooner`) : "All right but the landing: steer straight");
    if (missing) return t.early ? no("JUMPED TOO SOON", `Wait for the blue edge, then ${body === 0 ? `let go of ${w.jump}` : "jump"}`) : t.charge === null && missing.line !== "THE OTHER WAY ROUND" ? { ...missing, sub: `${sooner}: more time in the air` } : missing;
    if (!Object.keys(need).length) {
        if (t.early) return no("JUMPED TOO SOON", `Wait for the blue edge, then ${body === 0 ? `let go of ${w.jump}` : "jump"}`);
        if (t.charge === null) return no("NO JUMP YET", sooner); if (body !== 2 && t.charge < .4) return no("A SMALL JUMP", body === 1 ? "Crouch sooner, at the blue marks" : `Hold ${w.jump} sooner, at the blue marks`);
        if (turned > 150) return no("GOOD JUMP, BUT YOU TURNED", `Leave the ${arrows(w) ? "arrows" : "stick"} alone in the air`);
    }
    return { ok: true, line: `${l.name.toUpperCase()}!`, sub: t.quality === 1 ? `Done. Even better: ${body === 2 ? "arms level" : letGo(w)} sooner` : PRAISE[t.quality] };
}

// --- what is said on the way, one thing at a time ---
export interface Moment { z: number; speed: number; air: number | null /* s since leaving the ramp */; loaded: boolean; pushed: number /* s the stick has been held in the air */ }
const LATENCY = .16; // s between a place on the snow and the words about it in front of the eyes
export function cue(l: Lesson, m: Moment, { w, body }: Hands): string {
    const key = w.jump.toUpperCase(), { need } = l, ahead = LIP - m.z - m.speed * LATENCY;
    if (m.air === null) {
        if (ahead > MARKS + 3 || ahead < -4) return "";
        if (ahead < 2.6) return body === 2 ? "HANDS UP!" : body === 1 ? "SPRING UP!" : "LET GO!";
        return body === 2 ? "HANDS LOW" : body === 1 ? "CROUCH NOW" : m.loaded ? "HOLD IT" : `HOLD ${key} NOW`;
    }
    if (m.air > 1.5) return ""; const round = need.special ? 9 : need.spin && !need.flip ? .62 : need.flip || need.roll ? .70 : 9; // s the stick is held for once round, less the time it takes to react
    if (m.pushed > round) return need.grab ? `NOW ${w.grip.toUpperCase()}` : body === 2 ? "ARMS LEVEL" : "LET GO";
    if (m.pushed > .1 && !need.special && !need.toy) return ""; return Object.keys(need).length ? keys(l, { w, body, gear: "board" }, true) : "";
}

// --- the words on the board at the start ---
const GOLD = (t: string) => `<color=#FFD640>${t}</color>`, ICE = (t: string) => `<color=#BFE2FF>${t}</color>`, PALE = (t: string) => `<color=#FFFFFFA0>${t}</color>`;
export const COLUMNS = 4, ROWS = 5;
/** the lesson board hangs from the eaves beside one's own lane, never in the view down the run (tools/practice_shape.py). Everybody has their own and sees no other. yaw: the way one looks at it */
export const BOARDS: readonly (P & { yaw: number })[] = PLACES.map((p, i) => { const e = i ? 1 : -1; return { x: +(p.x + e * 2.6).toFixed(2), y: 23.7, z: -45.72, yaw: e * 45 }; });
export const boardOf = (place: number) => BOARDS[place];
/** where the figure shows the trick: ahead of the start on the other side */
export const teacherOf = (place: number): P & { yaw: number } => ({ x: PLACES[place].x - 1.8, y: 20.6, z: -41.2, yaw: -14 });
const UNIT = .3, ROW = .66, TOP = .78; // tools/PracticeSigns.cs
/** where a line of the list is, for the lit frame round it */
export function cellAt(i: number, b = BOARDS[0]): P & { yaw: number } { const u = (-3.8 + (Math.floor(i / ROWS) + .5) * 1.9) * UNIT, a = b.yaw * Math.PI / 180; return { x: b.x + u * Math.cos(a) + .006 * Math.sin(a), y: b.y + (TOP - (i % ROWS + .5) * ROW) * UNIT, z: b.z - u * Math.sin(a) + .006 * Math.cos(a), yaw: b.yaw }; }
/** the lessons in columns, the done ones marked with a word and not only with a colour */
export function listText(all: readonly Lesson[], done: ReadonlySet<string>, at: number): string {
    return Array.from({ length: ROWS }, (_, r) => Array.from({ length: COLUMNS }, (_, c) => { const i = c * ROWS + r, l = all[i]; if (!l) return ""; const no = done.has(l.id) ? GOLD("OK") : PALE(`${i + 1}`), name = i === at ? GOLD(l.name) : l.name; return `<pos=${c * 100 / COLUMNS + 1.2}%>${no}<pos=${c * 100 / COLUMNS + 5.4}%>${name}`; }).join("")).join("\n").replace(/^/, "<line-height=173.25%>"); // the rows of the keys behind it
}
export function howText(l: Lesson, no: number, h: Hands, done: boolean, last: string): string {
    return [`<size=140%>${GOLD(`${no}  ${l.name.toUpperCase()}`)}</size>${done ? `   ${GOLD("OK")}` : ""}${l.need.special ? `<pos=42%><size=88%>${ICE(l.need.special.line)}</size>` : ""}`, ...(last ? [`<size=80%>${last}</size>`] : []), ...steps(l, h).map((s, i) => `${ICE(`${i + 1}`)}  ${s}`)].join("\n");
}
export const footText = (w: Words) => `${arrows(w) ? "Left / right arrow" : "Stick left / right"}: another trick    ${arrows(w) ? "Up arrow" : "Forward"}: go    Hold ${w.leave}: hut`;
/** the same in front of the eyes, for whoever does not look at the board */
export const goText = (w: Words) => `${arrows(w) ? "Up arrow" : "Forward"}: go`;

export const showText = (name: string, l: Lesson) => `${GOLD(l.name.toUpperCase())}\n<size=62%>${name.length > 18 ? `${name.slice(0, 17)}…` : name}</size>`;
/** before anybody did anything */
export const SHOW = `${GOLD("TRICK RAMP")}\n<size=62%>Click here to try it</size>`;

// --- what the ghost beside the board does: the graph's own numbers (tools/PracticeBuild.cs) ---
export const GHOST = { ride: 0, grab: 1, tail: 2, eagle: 3 } as const;
export function ghostOf({ need }: Lesson): { spin: number; flip: number; roll: number; pose: number; toy: number } {
    const s = need.special, whole = (perSecond: number, seconds: number) => Math.round(perSecond * seconds / 180) * 180;
    return { spin: s ? whole(s.spin, s.seconds) : need.spin ? (need.flip ? 360 : need.spin) : 0, flip: s ? whole(s.flip, s.seconds) : need.flip ?? 0, roll: need.roll ? 360 : 0, pose: need.grab === "none" ? GHOST.grab : need.grab ? GHOST.tail : need.pose ? GHOST.eagle : GHOST.ride, toy: need.toy ? 1 : 0 };
}

// --- a player's stay on the ramp ---
export interface Wiring {
    w: Words; flat: boolean; body(): number; gear(): Gear;
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    now(): number; // ms
    say(name: string, text: string): void; show(name: string, on: boolean): void; mark(at: (P & { yaw: number }) | null): void; // the lit frame round the chosen trick
    board(at: P & { yaw: number }, teacher: P & { yaw: number }): void; // this player's board and figure stand here now
    rest(line: string, sub: string): void; slot(): number; // which board this player rides
    ghost(message: string, value: number): unknown; // to the ghost's graph
    ride(message: string, value: number): unknown; // to the board under this player
    pop(line: string, sub: string, seconds: number, importance: number): void; sound(which: "click" | "trick2" | "miss" | "unlock"): void;
    shout(message: object): void; me(): string; present(uid: string): boolean;
    brake(): void; // send the steering again: the board slows down by itself while the verdict is read, rocks lie further down
    back(): void; // the picture dims, no snow over it; flown to the start; bright again
}
export const SAVE = "alpspace.practice.v1";
interface Saved { done: string[]; at: string; easy: boolean }
export function readSaved(raw: unknown): Saved {
    const r = (typeof raw === "object" && raw ? raw : {}) as Record<string, unknown>, known = (s: unknown): s is string => typeof s === "string" && LESSONS.some(l => l.id === s);
    return { done: Array.isArray(r.done) ? [...new Set(r.done.filter(known))] : [], at: known(r.at) ? r.at : LESSONS[0].id, easy: false }; // more time in the air is asked for each time
}
type Stage = "off" | "pad" | "run" | "told" | "back";
export function makePractice(w: Wiring) {
    const all = lessonsFor(w.flat), kept = readSaved(w.storage.read(SAVE)), done = new Set(kept.done), taken = new Map<string, { place: number; at: number; slot: number }>(), seen = Array(PLACES.length).fill(0) as number[];
    let stage: Stage = "off", at = Math.max(0, all.findIndex(l => l.id === kept.at)), easy = false, place = 0, said = "", last = "", beat = -1e9;
    let t = blank(), z = LINE, y = PAD_Y, speed = 0, st = 1, left = 0, went = 0, pushedAt = 0, x = 0, drift = 0, turned = false, still = false, toldAt = 0, light = false, leg: P[] = [];
    const hands = (): Hands => ({ w: w.w, body: (w.flat ? 0 : Math.max(0, Math.min(2, w.body()))) as Body, gear: w.gear() }), lesson = () => all[at], keep = () => { w.storage.write(SAVE, { done: [...done], at: lesson().id }); };
    const winds = (on: boolean) => { if (on !== turned) { turned = on; void w.ride("hill", on ? TURN : 0); } };
    const line = (text: string) => { if (text !== said) { said = text; if (text) w.pop(text, "", 1.1, 5); } };
    const pull = (soft: boolean) => { if (soft !== light) { light = soft; w.ride("pull", soft ? EASY : 9.8); } };
    function draw() {
        w.say("PracticeList", listText(all, done, stage === "off" ? -1 : at)); w.say("PracticeEasy", `EASY AIR: ${easy ? GOLD("ON") : "OFF"}`);
        w.show("PracticeBoard", stage !== "off"); w.say("PracticeHow", stage === "off" ? "" : howText(lesson(), at + 1, hands(), done.has(lesson().id), last)); w.say("PracticeFoot", footText(w.w));
        w.say("PracticeKeys", stage === "off" ? "" : keys(lesson(), hands())); w.mark(stage === "off" ? null : cellAt(at, boardOf(place))); if (stage === "pad") w.rest(lesson().name.toUpperCase(), `${keys(lesson(), hands())}    ${goText(w.w)}`);
    }
    function ghost(on: boolean) { if (on) for (const [k, v] of Object.entries(ghostOf(lesson()))) void w.ghost(`Practice:${k}`, v); void w.ghost("Practice:on", on ? 1 : 0); w.show("PracticeKeys", on); }
    // whose board draws a streak in which lane, on this screen. One's own never does: nothing in front of the eyes
    const streaks = () => { for (let i = 0; i < seen.length; i++) { const who = [...taken.values()].filter(q => q.place === i).sort((a, b) => b.at - a.at)[0], v = who && who.slot >= 0 && !(stage !== "off" && who.slot === w.slot()) ? who.slot + 1 : 0; if (v !== seen[i]) void w.ghost(`Practice:lane${i}`, seen[i] = v); } };
    let swept = 0, cheered = -1e9; const cheer = () => { if (w.now() - cheered < 3500) return; cheered = w.now(); void w.ghost("Practice:cheer", .55); }; // from the terrace, for everybody who can hear it
    const fresh = () => { for (const [uid, q] of taken) if (w.now() - q.at > GONE || !w.present(uid)) taken.delete(uid); streaks(); };
    const tell = () => { beat = w.now(); w.shout({ tag: TAG, place: stage === "off" ? -1 : place, slot: w.slot() }); };
    // the picture dims while the board is carried back up, never shut, and the verdict stays bright on it. Only "back" is dim: whatever else happens, it clears
    let dark = 0; const dim = (on: boolean) => { if (on === dark > 0) return; dark = on ? w.now() : 0; void w.ghost("Practice:dim", on ? 1 : 0); };
    function choose(i: number) { if (stage !== "pad" || !all[i] || i === at) return; at = i; last = ""; keep(); w.sound("click"); draw(); ghost(true); }
    function told(v: Verdict, clean = false) {
        const doing = lesson(), { name } = doing, first = v.ok && !done.has(lesson().id); if (v.ok) { done.add(lesson().id); keep(); }
        stage = "told"; toldAt = w.now(); line(""); pull(false); w.brake(); const next = all.findIndex((l, i) => i > at && !done.has(l.id)), then = next >= 0 ? next : all.findIndex(l => !done.has(l.id));
        const offer = v.ok && then >= 0 ? `Next: ${all[then].name}` : v.ok && first ? "That was the last one: you can do them all" : ""; w.pop(v.line, v.ok ? [v.sub, offer].filter(Boolean).join(". ") : v.sub, 4, 5); w.sound(v.ok ? (first ? "unlock" : "trick2") : "miss"); if (v.ok) { w.shout({ tag: TAG, place, slot: w.slot(), did: LESSONS.indexOf(doing), clean: clean ? 1 : 0 }); if (clean) cheer(); } // the plank at the terrace's rail tells everybody
        last = v.ok ? GOLD(`${name} done! ${v.sub.split(".")[0]}`) : ICE(`Last try: ${low(v.line.replace(/[!:].*$/, "").toLowerCase())}. ${v.sub}`); if (v.ok && then >= 0) { at = then; keep(); }
    }
    return {
        on: () => stage !== "off", stage: () => stage, lesson, done: () => [...done],
        /** takes a place at the start that nobody has said is theirs: true while there is room */
        enter(turn: number): P { fresh(); const busy = new Set([...taken.values()].map(q => q.place)), free = PLACES.findIndex((_, i) => !busy.has(i)); place = free >= 0 ? free : turn % PLACES.length; stage = "back"; last = ""; tell(); return PLACES[place]; },
        place: () => PLACES[place],
        /** on the board at the start, for the first time or again */
        ready() { stage = "pad"; w.board(boardOf(place), teacherOf(place)); still = false; said = ""; z = PLACES[place].z; x = PLACES[place].x; drift = 0; st = 1; pull(false); turned = false; void w.ride("hill", 0); void w.ride("gap", GAP); void w.ride("pad", 1); draw(); ghost(true); },
        choose, step(by: number) { choose((at + by + all.length) % all.length); },
        easy: () => easy, toggleEasy() { if (stage !== "pad") return; easy = !easy; w.sound("click"); draw(); },
        /** the stick at the start: sideways picks, forward goes. True: off now */
        steer(sx: number, sy: number, jump: boolean): boolean {
            if (stage !== "pad") return false; const calm = Math.abs(sx) < .3 && Math.abs(sy) < .3; if (calm) { still = true; return jump; }
            if (!still) return jump; if (Math.abs(sx) > .6 && Math.abs(sx) > Math.abs(sy)) { still = false; choose((at + (sx > 0 ? 1 : -1) + all.length) % all.length); return false; }
            if (sy > .4) { still = false; return true; } return jump;
        },
        go() { if (stage !== "pad") return; stage = "run"; t = blank(); went = w.now(); left = 0; pushedAt = 0; said = ""; ghost(false); void w.ride("boost", lesson().need.special ? 1 : -1); },
        /** ten times a second from the board's own graph */
        moved(p: P, v: number, state: number) {
            drift = (p.x - x) * 10; x = p.x; z = p.z; y = p.y; speed = v; if (stage === "run" || stage === "told") winds(z > BEND); if (state === 1 && st !== 1) left = w.now(); st = state;
            if (stage === "run" && easy && z > LIP - 1 && st === 1) pull(true);
            if (stage === "back" && leg.length > 1 && Math.hypot(p.x - leg[0].x, p.y - leg[0].y, p.z - leg[0].z) < 9) { leg.shift(); return leg[0]; } return null; // near enough: on to the next bit without slowing down
        },
        /** the way back to one's own place: up the own lane, then down on it */
        way(): P { const p = PLACES[place]; stage = "back"; dim(true); w.brake(); pull(false); turned = false; leg = wayBack(p); return leg[0]; },
        /** there, or no longer on the board */
        bright: () => dim(false),
        flying: () => leg.length > 1,
        /** what the board does by itself. On the snow it keeps to its own lane, so nobody rides into a neighbour and the stick is only for the trick; it lets go before the blue marks, where a held stick would wind up a turn. It brakes while the verdict is read */
        drive(state = st): { turn?: number; moveY?: number } {
            if (stage === "told") return { turn: 0, moveY: -1 }; if (stage !== "run" || state !== 0) return {};
            return { turn: z > LIP - MARKS - 2 ? 0 : Math.max(-.5, Math.min(.5, -((x - PLACES[place].x) * .22 + drift * .1))), moveY: 0 };
        },
        braking: () => stage === "told",
        steered(way: Stick, gripped: boolean) { if (stage !== "run" || st !== 1 || z < LIP - 2) return; if (gripped) t.gripped = true; if (way === "none") pushedAt = 0; else pushedAt ||= w.now(); },
        jumped(charge: number) { if (stage === "run" && z > LIP - 40) { t.charge = charge; t.early = z < LIP - 9; } },
        rolled(deg: number) { t.roll = deg; },
        /** one special can be tried here whether it is earned or not */
        special(way: Stick): Special | null { const s = lesson().need.special; return stage === "run" && s?.way === way ? s : null; },
        landed(l: { spin: number; flip: number; air: number; quality: number; grabs: readonly string[]; did: readonly string[]; special: string; roll: number }) {
            if (stage !== "run") return; if (z < LIP + 3) { if (t.early) t.charge = null; return; } // hops on the run-in
            const { charge, early, gripped } = t; told(judge(lesson(), { ...l, grabs: [...l.grabs], did: [...l.did], charge: early ? null : charge, early, gripped: gripped || l.grabs.length > 0 }, hands()), l.quality >= 2);
        },
        fell() { if (stage === "run" && z > LIP + 3) told({ ok: false, line: "CRASH!", sub: "Keep the board straight and try again" }); },
        tick(loaded: boolean) {
            const now = w.now(); if (dark && (stage !== "back" || now - dark > DARKEST)) dim(false); if (now - swept > 1000) { swept = now; fresh(); } if (stage === "off") return; if (now - beat > BEAT) tell();
            if (stage === "run") {
                const beside = st === 0 && (z > LIP + 6 || (z < LIP - 1 && z > LINE + 4 && y < runAt(z) - 2.2)); // off its side, or past the edge without a landing being told
                if (beside) told({ ok: false, line: "OFF THE RAMP", sub: "Steer for the middle of the run" });
                else if (now - went > TIMEOUT || (now - went > 6000 && speed < 2 && st === 0)) told({ ok: false, line: "TOO SLOW", sub: "Don't brake: just let it run" });
                else line(cue(lesson(), { z, speed, air: st === 1 && z > LIP - 1 ? (now - left) / 1000 : null, loaded, pushed: pushedAt ? (now - pushedAt) / 1000 : 0 }, hands()));
            } else if (stage === "told" && (now - toldAt > RESULT || (z > RUNOUT && now - toldAt > 500))) { stage = "back"; w.back(); }
        },
        heard(uid: string, m: Record<string, unknown>, name = "") { const d = Number(m.did); if (m.did !== undefined && LESSONS[d]) { w.say("PracticeShow", showText(name || "A rider", LESSONS[d])); if (Number(m.clean) > 0) cheer(); } const p = Number(m.place); if (!Number.isInteger(p) || p < -1 || p >= PLACES.length) return; if (p < 0) taken.delete(uid); else { const slot = Number(m.slot); taken.set(uid, { place: p, at: w.now(), slot: Number.isInteger(slot) && slot >= 0 && slot < 50 ? slot : -1 }); } streaks(); },
        leave() { dim(false); if (stage === "off") return; pull(false); winds(false); w.brake(); easy = false; stage = "off"; last = ""; said = ""; ghost(false); draw(); tell(); },
        draw, off() { dim(false); draw(); ghost(false); },
    };
}
export type Practice = ReturnType<typeof makePractice>;
