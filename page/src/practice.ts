// The trick ramp beside the hut's terrace: pick a trick, read it in three steps, ride down, do it past the people at the rail, hear what was right, ride on down into the ice tunnel, and be back at the top a few seconds later.
// The rider steers all the way, nothing here ever does it for them. Whoever wants to stop steers right on the run and lands on the terrace.
// Nothing here counts for records, medals or the career. The places are the scene's (tools/PracticeBuild.cs, tools/practice_shape.py); what a rider did comes from the ride's own graph. No app calls in here.
import type { P } from "./run.ts";
import { facing, woodAt } from "./wood.ts";
import { type Gear, grabName, POSES, SLED_SPECIALS, type Special, SPECIALS, type Stick, STUNTS, toyFor } from "./tricks.ts";
import type { Words } from "./words.ts";

// --- the ramp, in the hut's metres ---
export const MIDDLE = -28.4, HALF = 5.4, LINE = -95, LIP = -40.6, MARKS = 14; // the middle of the run, half its width, where the riders stand, the edge to jump from, and how far before it the blue marks lie
const PAD_Y = 52, LIP_Y = 24, ROUND = 17, SLOPE = 44.968 * Math.PI / 180, KICK = 40 * Math.PI / 180, END = 2.5, RISE = .85, APART = 2; // the start's snow, the edge's, the curve between them, the straight end before the edge, a board's middle above the snow, a lane's width
const BOW = LIP - END * Math.cos(KICK), BOW_Y = LIP_Y - END * Math.sin(KICK), FOOT = BOW - ROUND * (Math.sin(KICK) + Math.sin(SLOPE)), FOOT_Y = BOW_Y - ROUND * (Math.cos(SLOPE) - Math.cos(KICK));
/** the height of the run's snow at a place along it */
export const runAt = (z: number) => (z > BOW ? BOW_Y + (z - BOW) * Math.tan(KICK) : z < FOOT ? Math.min(PAD_Y, FOOT_Y + (FOOT - z) * Math.tan(SLOPE)) : FOOT_Y + ROUND * (Math.cos(SLOPE) - Math.sqrt(1 - ((z - FOOT) / ROUND - Math.sin(SLOPE)) ** 2)));
/** five lanes, the first one next to the terrace, 2.8 m outside its rail: friends jump side by side, and nobody waits for more than their own lane */
export const PLACES: readonly P[] = Array.from({ length: 5 }, (_, i) => ({ x: +(MIDDLE + (2 - i) * APART).toFixed(2), y: PAD_Y - .1 + RISE, z: LINE }));
export const GAP = 1.4; // no snow within 30 m below: a board falls there as it does over snow, which is what a big jump on the mountains is like
export const TIMEOUT = 17_000, SHORT = 1100, LONGEST = 40_000, DARKEST = 9500, SAID = 1.3; // ms: how long a try may last, how long one lies in the crevasse, how long one may take up the tunnel, how long it may stay dim for whoever is brought out of it on the free ride; s: the verdict, gone before the tunnel's mouth
// --- the way back: down the landing, in at the ice gate at its foot, up the tunnel inside the mountain and out of the cave behind the start. All of it is ridden (RideGraph.cs InTunnel) ---
export const GATE = { x: MIDDLE, y: -43, z: 93.5 }; // the snow in the middle of its mouth (tools/practice_shape.py)
/** the ramp's surroundings: the run, the snow under it and the way into the tunnel. Whoever lies on the snow further out rides on as on the free ride, as long and as far as they like; nobody fetches them */
export const outside = (p: P) => Math.abs(p.x - MIDDLE) > 19 || p.z > GATE.z + 14, within = (p: P) => Math.abs(p.x - MIDDLE) < 14 && p.z > 10 && p.z < GATE.z + 4 && p.y < 3;
/** whoever jumps off the terrace sits on a board on the landing and rides down into the tunnel. Beside the gap in the rail they stand again */
export const dropAt = (place: number): P => ({ ...DROPS[place] }), exitAt = (place: number): P => ({ x: -15.2 - place * .45, y: .05, z: 8.7 - place * .5 });
/** in the crevasse before the glacier, or on the snow and rock before it: too short, and nothing down there leads on. Whoever lies there is set back by themselves, the only ones who are, whoever falls in before they are down */
export const lost = (p: P, lies: boolean) => p.z > LIP + 2 && p.z < 8 && p.x > -48 && p.x < -9.7 && (p.y < -12 || (lies && (p.y < -5.5 || (p.x > -23 && p.z < -5 && p.y < 1))));
const WEIGHT = 9.8, LIGHT = 5, HEAVY = 11, DECK = 1.9, OWN = .6; // m/s²: how everything falls, and how far from it fall() may go; a board's middle as it touches the boards; how much of what the graph wants arrives: the player's own body hangs on the board (measured in Play)
/** where somebody at b who flies like this comes down on the terrace's boards, if they fall this heavily: the graph's own flight (RideGraph.cs: 1.4 times the pull, 1.7 times that in a long flight, when the air holds them back as well) */
export function downAt(b: P, on: number, up: number, dx: number, dz: number, pull: number, flown = .35): P {
    let { x, y, z } = b, vx = on * dx, vz = on * dz; const d = .04;
    for (let t = flown; t < 9 && (y > DECK || up > 0); t += d) { const late = Math.max(0, Math.min(1, (t - 1.4) * .8)); up -= (OWN * pull * GAP * (1 + late * .7) + (1 - OWN) * 9.81) * d; vx -= OWN * vx * late * .9 * d; vz -= OWN * vz * late * .9 * d; vz += Math.max(0, Math.min(12, (3 - vz) * 3)) * d; x += vx * d; y += up * d; z += vz * d; }
    return { x, y, z };
}
/** how heavy whoever makes for the terrace falls, in m/s², from the way they took in the .3 s after the edge and how fast they are then. As heavy as anywhere else wherever that brings them onto the boards; else as near to it as will. It changes the fall only, never where they head. Further right the boards are reached further out, clear of the hut's eave */
export function fall(a: P, b: P, v: number): number {
    const along = Math.max(.1, Math.hypot(b.x - a.x, b.z - a.z)), rise = (b.y - a.y) / along, lost = 1.82 /* m/s the climb lost since the middle of that way */, on = (lost * rise + Math.sqrt(Math.max(0, (lost * rise) ** 2 - (1 + rise * rise) * (lost * lost - v * v)))) / (1 + rise * rise), up = on * rise - lost;
    const at = (pull: number) => downAt(b, on, up, (b.x - a.x) / along, (b.z - a.z) / along, pull), to = (x: number) => 4.5 + 3.5 * Math.max(0, Math.min(1, (x + 15) / 6)) + 2.4 * Math.max(0, Math.min(1, (x + 6) / 4));
    const off = (pull: number) => { const q = at(pull), d = q.z - to(q.x); return d < -2 ? d + 2 : d > 3.5 ? d - 3.5 : 0; }, as = off(WEIGHT); if (!as) return WEIGHT; // the boards are wide enough to both sides of the best place
    let near = WEIGHT, far = as < 0 ? LIGHT : HEAVY; if (off(far) * as > 0) return far; for (let i = 0; i < 12; i++) { const m = (near + far) / 2; if (off(m) * as > 0) near = m; else far = m; } return far;
}
/** for the terrace or straight on? Where a rider who left the edge like this is when they pass the terrace's back corner. Left of its rail everything is as on the mountains, towards it fall() says */
export const ahead = (a: { x: number; z: number }, b: { x: number; z: number }) => b.x + (b.x - a.x) / Math.max(.01, b.z - a.z) * (5 - b.z) < -22;
export const beside = (p: P) => p.x > -17.5 && p.x < 12 && p.z > -23 && p.z < (p.x > -12.5 ? 40 : 13) && p.y > -2.6 && p.y < 2.4;
export const ROLL = 9; // m/s: whoever holds or presses the jump button in the tunnel comes out of it like this and does not stop at the start. 0: the wind lets go, and the snow at the start brings them to a stop
const DROPS: readonly P[] = [{ x: -20.6, y: -7.23, z: 19 }, { x: -22.6, y: -7.23, z: 19 }, { x: -24.6, y: -7.23, z: 19 }, { x: -26.6, y: -7.23, z: 19 }, { x: -28.6, y: -7.23, z: 19 }]; // on the snow under the terrace's front edge (tools/practice_shape.py)
/** the grind rail over the gorge, left of the run: where it can be got on and where it ends (tools/practice_arc.py) */
export const ARC = { from: -86.6, to: 46 };
export const TAG = "alp:school", BEAT = 2500, GONE = 7000; // who stands where: said now and then

// --- the lessons ---
export type Way = Exclude<Stick, "none">;
interface Need { spin?: number; flip?: number; roll?: boolean; grab?: Stick; pose?: number; toy?: Way; special?: Special; rail?: boolean; stunt?: string /* what everybody on a sled does, by name */ }
export interface Lesson { id: string; name: string; need: Need; arms?: boolean /* only with tracked hands */ }
const SPECIAL_LESSONS: Lesson[] = SPECIALS.map(s => ({ id: s.name.toLowerCase().replace(/ /g, "-"), name: s.name, need: { special: s } }));
export const LESSONS: readonly Lesson[] = [
    { id: "jump", name: "Jump", need: {} },
    { id: "right", name: "Turn right", need: { spin: 360 } }, { id: "left", name: "Turn left", need: { spin: -360 } },
    { id: "backflip", name: "Backflip", need: { flip: -360 } }, { id: "frontflip", name: "Frontflip", need: { flip: 360 } }, { id: "roll", name: "Barrel Roll", need: { roll: true } },
    { id: "grab", name: "Grab", need: { grab: "none" } }, { id: "tail", name: "Tail Grab", need: { grab: "down" } }, { id: "eagle", name: "Eagle", need: { pose: 1 }, arms: true },
    { id: "turngrab", name: "Turn + Grab", need: { spin: 360, grab: "none" } }, { id: "rodeo", name: "Rodeo", need: { spin: 180, flip: -360 } }, { id: "toy", name: "Pizza Toss", need: { toy: "right" } },
    ...SPECIAL_LESSONS,
    { id: "arc", name: "Grind the Arc", need: { rail: true } },
];
/** on a sled: what a sled can do. Nobody grabs its edge, and it slides past the rail */
const ON_SLED: readonly Lesson[] = [
    ...STUNTS.map(s => ({ id: `sled-${s.name.toLowerCase().replace(/ /g, "-")}`, name: s.name, need: { stunt: s.name } })),
    ...SLED_SPECIALS.map(s => ({ id: s.name.toLowerCase().replace(/ /g, "-"), name: s.name, need: { special: s } })),
];
export const ALL_LESSONS: readonly Lesson[] = [...LESSONS, ...ON_SLED];
export const lessonsFor = (flat: boolean, sled = false) => (sled ? ["jump", "right", "left", "backflip", "frontflip", "roll"].map(id => LESSONS.find(l => l.id === id)!).concat(ON_SLED) : LESSONS.filter(l => !flat || !l.arms));

/** how this player steers: the sticks (or keys), leaning, or the arms */
export type Body = 0 | 1 | 2;
interface Hands { w: Words; body: Body; gear: Gear }
const low = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
// "the stick back", or the one key of the four that does it. On a keyboard W and S turn over by themselves
const to = (w: Words, way: Way) => (w.keys ? w.way[way] : `the stick ${{ up: "forward", down: "back", left: "left", right: "right" }[way]}`);
const push = (w: Words, way: Way) => `${w.keys ? "press" : "push"} ${to(w, way)}`;
const letGo = (w: Words) => `let go of the ${w.keys ? "key" : "stick"}`;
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
    if (need.rail) return ["No jump needed: just ride down", body === 2 ? "Left hand low: steer onto the rail on the left edge" : body === 1 ? "Lean left, onto the rail on the left edge" : `${upper(push(w, "left"))}, onto the rail on the left edge`, `Leave ${w.jump} alone until the rail ends`];
    if (need.special) return [jump, `In the air hold ${w.grip}, ${push(w, need.special.way)}`, `Then tap ${w.boost}. It ends straight by itself`];
    if (need.stunt) return need.stunt === STUNTS[0].name ? [jump, `In the air tap ${w.boost}: everybody flies`, "Steer nowhere: you land straight"] : [jump, `In the air tap ${w.boost}, then tap it again`, "Hands up, all of you, until you land"];
    if (need.toy) return [jump, `In the air ${push(w, need.toy)} and tap ${w.boost}`, `The board comes back: ${letGo(w)}`];
    if (need.pose) return [jump, "In the air stretch both arms out to the sides", "Hold them still for a moment"];
    if (need.spin && need.flip) return [jump, w.keys ? "In the air hold S and D" : `In the air hold ${w.grip}, push the stick back and right`, `Once over, ${letGo(w)}${w.keys ? "s" : ""}: you land straight`];
    if (need.spin && need.grab) return [jump, `In the air ${push(w, side(need.spin))} for one turn`, `${upper(letGo(w))}, then hold ${w.grip}`];
    if (need.spin) return [jump, body === 2 ? `In the air ${need.spin > 0 ? "right" : "left"} hand low, the other one high` : `In the air ${push(w, side(need.spin))} and hold it`, body === 2 ? "Once round, both hands level again" : end];
    if (need.flip) return body === 2 ? [jump, need.flip > 0 ? "In the air stretch both arms ahead" : "In the air both arms low behind your back", "Once over, arms down: you land straight"] : [jump, w.keys ? `In the air hold ${w.way[need.flip > 0 ? "up" : "down"]}` : `In the air hold ${w.grip} and ${push(w, need.flip > 0 ? "up" : "down")}`, `Once over, ${letGo(w)}: you land straight`];
    if (need.roll) return [jump, w.keys ? `In the air hold ${w.grip} and D` : `In the air hold ${w.grip} and push the stick right`, `Once over, ${letGo(w)}: you land straight`];
    if (need.grab === "none") return [jump, `In the air hold ${w.grip}, leave the ${w.low} alone`, `Let go of ${w.grip} before you land`];
    if (need.grab) return [jump, w.keys ? `In the air just tap ${to(w, need.grab)}` : `In the air tap ${to(w, need.grab)}, let go of it`, `Then hold ${w.grip}: your hand goes there`];
    return [jump, "In the air do nothing at all", "You land straight by yourself"];
}

// --- one try ---
export interface Try {
    charge: number | null; early: boolean; // how far the jump was loaded, 0 to 1; let go of well before the edge
    spin: number; flip: number; roll: number; quality: number; air: number;
    grabs: string[]; did: string[]; special: string; // arm poses and the board's own tricks by name
    gripped: boolean; // the grip was held in the air
    rail: number; through: boolean; // seconds on the rail over the gorge, and whether it was left at its end
}
export const blank = (): Try => ({ charge: null, early: false, spin: 0, flip: 0, roll: 0, quality: 2, air: 0, grabs: [], did: [], special: "", gripped: false, rail: 0, through: false });
export interface Verdict { ok: boolean; line: string; sub: string }
export const lacks = (want: number, got: number): "wrong" | "none" | "half" | "over" | "" => {
    const g = got * Math.sign(want), w = Math.abs(want); return g < -90 ? "wrong" : g < 90 && w >= 180 ? "none" : g < w - 65 ? "half" : g > w + 250 ? "over" : "";
};
const PRAISE = ["", "ALMOST CLEAN", "CLEAN", "PERFECT"];
/** what was right, and the one thing to change. Failing costs nothing, so it never scolds */
export function judge(l: Lesson, t: Try, h: Hands): Verdict {
    const { w, body, gear } = h, { need } = l, no = (line: string, sub: string): Verdict => ({ ok: false, line, sub }), stick = body === 2 ? "arms" : w.keys ? "key" : "stick", pushed = body === 2 ? "Use your arms" : w.keys ? "Press the key" : "Push the stick";
    const turned = Math.abs(t.spin) + Math.abs(t.flip), good = (t.charge ?? 0) >= .4 ? "Good jump. " : "", sooner = body === 2 ? "Throw both hands up at the edge" : body === 1 ? "Crouch at the blue marks" : `Hold ${w.jump} at the blue marks`;
    if (need.rail && !t.through) return t.rail > .3 ? no("OFF TOO SOON", `Leave ${w.jump} alone until the rail ends`) : no("NOT ON THE RAIL YET", body === 2 ? "Left hand low sooner: it begins at the left edge" : body === 1 ? "Lean left sooner: it begins at the left edge" : `${upper(push(w, "left"))} sooner: it begins at the left edge`);
    if (!need.rail && t.rail > .3) return no("NICE GRIND!", "This one is a jump: stay on the run");
    // the trick itself, first what is missing altogether
    const missing = ((): Verdict | null => {
        if (need.special) return t.special === need.special.name ? null : t.special ? no(`THAT WAS ${t.special.toUpperCase()}`, `This one needs ${to(w, need.special.way)}`) : no("NO SPECIAL YET", t.gripped ? `${good}Tap ${w.boost} while you hold ${w.grip}` : `${good}Hold ${w.grip} first, then tap ${w.boost}`);
        if (need.stunt) return t.did.includes(need.stunt) ? null : t.did.length ? no(`THAT WAS ${t.did[0].toUpperCase()}`, `Tap ${w.boost} once more in the air`) : no("NO TRICK YET", `${good}Tap ${w.boost} sooner in the air`);
        if (need.toy) { const { name } = toyFor(need.toy, false); return t.did.includes(name) ? null : t.did.length ? no(`THAT WAS ${t.did[0].toUpperCase()}`, `This one: ${to(w, need.toy)}, no ${w.grip}`) : no("THE BOARD STAYED ON", `${good}Tap ${w.boost} sooner in the air`); }
        if (need.pose) return t.did.includes(POSES[need.pose].name) ? null : no("NO EAGLE YET", `${good}Arms out level, hold them a little longer`);
        if (need.flip) {
            const f = lacks(need.flip, t.flip);
            if (f === "none") return !t.gripped && body !== 2 && turned > 90 ? no("YOU TURNED", w.keys ? `Press ${w.way[need.flip > 0 ? "up" : "down"]}, not A or D` : `Hold ${w.grip} before you push the stick`) : no("NO FLIP YET", body === 2 ? `${good}Move your arms right after the edge` : w.keys ? `${good}Press ${w.way[need.flip > 0 ? "up" : "down"]} once you are in the air` : `${good}Hold ${w.grip} and ${push(w, need.flip > 0 ? "up" : "down")}`);
            if (f === "wrong") return no("THE OTHER WAY ROUND", body === 2 ? `Arms ${need.flip > 0 ? "ahead" : "behind you"} for this one` : `This one: ${to(w, need.flip > 0 ? "up" : "down")}`);
            if (f === "half") return no("HALF A FLIP MISSING", `${pushed} sooner and hold ${body === 2 ? "them" : "it"} longer`);
            if (f === "over") return no("TOO FAR ROUND", body === 2 ? "Arms down again a little sooner" : `Let go of the ${stick} a little sooner`);
        }
        if (need.spin) {
            const s = Math.abs(need.spin) < 360 ? (Math.abs(t.spin) < 115 ? "none" : "") : lacks(need.spin, t.spin), way = side(need.spin);
            if (need.flip && s) return no("A FLIP, BUT NO TURN", w.keys ? "Hold S and D together" : "Push the stick back and to the side");
            if (s === "none") return t.gripped && Math.abs(t.flip) + Math.abs(t.roll) > 90 ? no("YOU TIPPED OVER", w.keys ? "Only A or D for a turn, not W or S" : `Leave ${w.grip} alone for a turn`) : no("NO TURN YET", body === 2 ? `${good}${upper(way)} hand low, right after the edge` : `${good}${upper(push(w, way))} right after the edge`);
            if (s === "wrong") return no("THE OTHER WAY ROUND", body === 2 ? `${upper(way)} hand low for this one` : `This one: ${to(w, way)}`);
            if (s === "half") return no("HALF A TURN MISSING", `${pushed} sooner and hold ${body === 2 ? "them" : "it"} longer`);
            if (s === "over") return no("TOO FAR ROUND", body === 2 ? "Hands level again a little sooner" : `Let go of the ${stick} a little sooner`);
        }
        if (need.roll && Math.abs(t.roll) < 295) return Math.abs(t.roll) > 90 ? no("HALF A ROLL MISSING", `${w.keys ? "Press the key" : "Push the stick"} sooner and hold it longer`) : no("NO ROLL YET", t.gripped ? `${good}${w.keys ? "Press D" : "Push the stick to the side"} as well` : `${good}Hold ${w.grip} before you ${w.keys ? "press the key" : "push the stick"}`);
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
        if (turned > 150) return no("GOOD JUMP, BUT YOU TURNED", `Leave the ${w.low} alone in the air`);
    }
    return { ok: true, line: `${l.name.toUpperCase()}!`, sub: t.quality === 1 ? `Done. Even better: ${body === 2 ? "arms level" : letGo(w)} sooner` : PRAISE[t.quality] };
}

// --- the words on the board at the start ---
const GOLD = (t: string) => `<color=#FFD640>${t}</color>`, ICE = (t: string) => `<color=#BFE2FF>${t}</color>`, PALE = (t: string) => `<color=#FFFFFFA0>${t}</color>`;
export const COLUMNS = 3, ROWS = 7;
/** the lesson board, a slab of ice in the snow beside one's own lane, never in the view down the run (tools/practice_shape.py). Everybody has their own and sees no other. yaw: the way one looks at it */
export const BOARDS: readonly (P & { yaw: number })[] = PLACES.map((p, i) => { const e = i ? 1 : -1; return { x: +(p.x + e * 2.6).toFixed(2), y: 53.95, z: -92.32, yaw: e * 45 }; });
export const boardOf = (place: number) => BOARDS[place];
const UNIT = .3, WIDE = 8, ROW = .68, TOP = -2.05; // tools/PracticeSigns.cs: how wide the writing is, how high a line of the list, where the list begins
/** where a line of the list is, for the lit frame round it */
export function cellAt(i: number, b = BOARDS[0]): P & { yaw: number } { const u = WIDE * ((Math.floor(i / ROWS) + .5) / COLUMNS - .5) * UNIT, a = b.yaw * Math.PI / 180; return { x: b.x + u * Math.cos(a) + .006 * Math.sin(a), y: b.y + (TOP - (i % ROWS + .5) * ROW) * UNIT, z: b.z - u * Math.sin(a) + .006 * Math.cos(a), yaw: b.yaw }; }
/** the lessons in columns, the done ones marked with a word and not only with a colour */
export function listText(all: readonly Lesson[], done: ReadonlySet<string>, at: number): string {
    return Array.from({ length: ROWS }, (_, r) => Array.from({ length: COLUMNS }, (_, c) => { const i = c * ROWS + r, l = all[i]; if (!l) return ""; const no = done.has(l.id) ? GOLD("OK") : PALE(`${i + 1}`), name = i === at ? GOLD(l.name) : l.name; return `<pos=${(c * 100 / COLUMNS + 1.3).toFixed(1)}%>${no}<pos=${(c * 100 / COLUMNS + 7).toFixed(1)}%>${name}`; }).join("")).join("\n").replace(/^/, "<line-height=125.4%>"); // the rows of the keys behind it
}
/** a step too long for the board goes on in a second line, under its own beginning */
const FITS = 45, wrapped = (s: string, fits = FITS) => { if (s.replace(/<[^>]*>/g, "").length <= fits) return s; const comma = s.lastIndexOf(", ", fits), at = comma > s.length * .35 ? comma + 1 : s.lastIndexOf(" ", Math.min(fits, Math.ceil(s.length * .62))); return `${s.slice(0, at)}\n<pos=4%>${s.slice(at + 1)}`; };
export function howText(l: Lesson, no: number, h: Hands, done: boolean, last: string): string {
    return [`<size=140%>${GOLD(`${no}  ${l.name.toUpperCase()}`)}</size>${done ? `   ${GOLD("OK")}` : ""}`, ...(last || l.need.special ? [`<size=65%>${last ? wrapped(last, 68) : ICE(l.need.special!.line)}</size>`] : []), ...steps(l, h).map((s, i) => `${ICE(`${i + 1}`)}<pos=4%>${wrapped(s)}`)].join("\n");
}
export const footText = (w: Words) => `${w.keys ? "A / D" : "Stick left / right"}: another trick    ${w.way.up}: go\n${w.leave}: back to the start    ${w.leave} twice: hut\nIn the tunnel ${w.jump}: ride on    To the right: terrace`;

// --- a player's stay on the ramp ---
export interface Wiring {
    w: Words; readonly flat: boolean /* may change while they play */; readonly sled?: boolean; body(): number; gear(): Gear;
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    now(): number; // ms
    say(name: string, text: string): void; show(name: string, on: boolean): void; mark(at: (P & { yaw: number }) | null): void; // the lit frame round the chosen trick
    board(at: P & { yaw: number }): void; // this player's board stands here now
    rest(line: string, sub: string): void; slot(): number; // which board this player rides
    ghost(message: string, value: number): unknown; // to the ramp's own graph: streaks, cheer, dim
    ride(message: string, value: number): unknown; // to the board under this player
    pop(line: string, sub: string, seconds: number, importance: number): void; sound(which: "click" | "trick2" | "miss" | "unlock"): void;
    shout(message: object): void; me(): string; present(uid: string): boolean;
    hush(): void; // nothing in front of the eyes any more
    back(): void; // set back to the start
    there(): void; // out of the tunnel, at the start
    off(): void; // off the board, right where it is
}
export const SAVE = "alpspace.practice.v1";
interface Saved { done: string[]; at: string }
export function readSaved(raw: unknown): Saved {
    const r = (typeof raw === "object" && raw ? raw : {}) as Record<string, unknown>, known = (s: unknown): s is string => typeof s === "string" && ALL_LESSONS.some(l => l.id === s);
    return { done: Array.isArray(r.done) ? [...new Set(r.done.filter(known))] : [], at: known(r.at) ? r.at : LESSONS[0].id };
}
type Stage = "off" | "pad" | "run" | "told" | "back" | "away" /* ridden off, out of the surroundings */;
export function makePractice(w: Wiring) {
    let all = lessonsFor(w.flat, w.sled); const kept = readSaved(w.storage.read(SAVE)), done = new Set(kept.done), taken = new Map<string, { place: number; at: number; slot: number }>(), seen = Array(PLACES.length).fill(0) as number[];
    let stage: Stage = "off", at = Math.max(0, all.findIndex(l => l.id === kept.at)), place = 0, last = "", beat = -1e9;
    let t = blank(), z = LINE, y = PAD_Y, speed = 0, st = 1, went = 0, x = 0, still = false, weight = WEIGHT, flew = 0, off: P = { x, y, z: 0 }, rolling = false, deaf = false, tunnel = false, wentIn = 0, dropping = false, quiet = false, lostAt = 0;
    const hands = (): Hands => ({ w: w.w, body: (w.flat ? 0 : Math.max(0, Math.min(2, w.body()))) as Body, gear: w.gear() }), lesson = () => all[at], keep = () => { w.storage.write(SAVE, { done: [...done], at: lesson().id }); };
    const listed = () => { const id = lesson().id; all = lessonsFor(w.flat, w.sled); at = Math.max(0, all.findIndex(l => l.id === id)); };
    const pull = (much: number) => { if (much !== weight) { weight = much; w.ride("pull", +much.toFixed(2)); } };
    function draw() {
        w.say("PracticeList", listText(all, done, stage === "off" ? -1 : at));
        w.show("PracticeBoard", stage !== "off"); w.say("PracticeHow", stage === "off" ? "" : howText(lesson(), at + 1, hands(), done.has(lesson().id), last)); w.say("PracticeFoot", footText(w.w));
        w.mark(stage === "off" ? null : cellAt(at, boardOf(place)));
    }
    // whose board draws a streak in which lane, on this screen. One's own never does: nothing in front of the eyes
    const streaks = () => { for (let i = 0; i < seen.length; i++) { const who = [...taken.values()].filter(q => q.place === i).sort((a, b) => b.at - a.at)[0], v = who && who.slot >= 0 && !(stage !== "off" && who.slot === w.slot()) ? who.slot + 1 : 0; if (v !== seen[i]) void w.ghost(`Practice:lane${i}`, seen[i] = v); } };
    let grinding = false; // on the rail over the gorge right now
    let planks: (P & { yaw: number; here: boolean }) | null = null; // the wood that ended it
    let swept = 0, cheered = -1e9; const cheer = () => { if (w.now() - cheered < 3500) return; cheered = w.now(); void w.ghost("Practice:cheer", .55); }; // from the terrace, for everybody who can hear it
    const fresh = () => { for (const [uid, q] of taken) if (w.now() - q.at > GONE || !w.present(uid)) taken.delete(uid); streaks(); };
    const tell = () => { beat = w.now(); w.shout({ tag: TAG, place: stage === "off" ? -1 : place, slot: w.slot() }); };
    // the picture dims for whoever is brought out of the tunnel on the free ride (PracticeDim.shader, cave.ts)
    let dark = 0; const dim = (on: boolean) => { if (on === dark > 0) return; dark = on ? w.now() : 0; void w.ghost("Practice:dim", on ? 1 : 0); };
    function choose(i: number) { if (stage !== "pad" || !all[i] || i === at) return; at = i; last = ""; keep(); w.sound("click"); draw(); }
    function told(v: Verdict, clean = false) {
        const doing = lesson(), { name } = doing, first = v.ok && !done.has(lesson().id); if (v.ok) { done.add(lesson().id); keep(); }
        stage = "told"; quiet = z > GATE.z - 30; pull(9.8); const next = all.findIndex((l, i) => i > at && !done.has(l.id)), then = next >= 0 ? next : all.findIndex(l => !done.has(l.id));
        if (!quiet) w.pop(v.line, v.sub.split(".")[0], SAID, 5); w.sound(v.ok ? (first ? "unlock" : "trick2") : "miss"); if (v.ok) { w.shout({ tag: TAG, place, slot: w.slot(), did: ALL_LESSONS.indexOf(doing), clean: clean ? 1 : 0 }); if (clean) cheer(); } // the plank at the terrace's rail tells everybody
        last = v.ok ? GOLD(`${name} done! ${v.sub.split(".")[0]}`) : ICE(`Last try: ${low(v.line.replace(/[!:].*$/, "").toLowerCase())}. ${v.sub}`); if (v.ok && then >= 0) { at = then; keep(); } draw(); // what comes next stands on the board at the start
    }
    // the jump button in the tunnel: the wind does not slow this rider down, and no stop at the start
    function onward(): boolean { if (stage !== "back" || !tunnel) return false; if (!rolling) { rolling = deaf = true; w.sound("click"); void w.ride("flow", ROLL); void w.ride("hold", 0); } return true; }
    const nearest = () => PLACES.reduce((b, q, i) => (Math.abs(q.x - x) < Math.abs(PLACES[b].x - x) ? i : b), 0);
    return {
        on: () => stage !== "off" && stage !== "away", /** B leads back to the start, from out there as well */ tied: () => stage !== "off", stage: () => stage, lesson, done: () => [...done],
        /** takes a place at the start that nobody has said is theirs: true while there is room */
        enter(turn: number): P { listed(); fresh(); const busy = new Set([...taken.values()].map(q => q.place)), free = PLACES.findIndex((_, i) => !busy.has(i)); place = free >= 0 ? free : turn % PLACES.length; stage = "back"; tunnel = false; last = ""; planks = null; dropping = true; tell(); return dropAt(place); },
        place: () => (dropping ? dropAt(place) : PLACES[place]), exit: () => planks ?? { ...exitAt(place), yaw: 0, here: false }, /* stopped by wood, or fetched from anywhere else */ dropping: () => dropping,
        /** just jumped in from the terrace: down the landing and into the tunnel */
        slide() { dropping = false; },
        /** on the board at the start, for the first time or again */
        ready() { stage = dropping ? "told" : "pad"; tunnel = false; lostAt = 0; w.board(boardOf(place)); still = false; const p = dropping ? dropAt(place) : PLACES[place]; z = p.z; x = p.x; y = p.y; st = 1; pull(9.8); void w.ride("hill", 0); void w.ride("gap", GAP); void w.ride("calm", 0); void w.ride("pad", 1); draw(); },
        /** keys instead of controllers, or the other way round: other words, and the tricks for the arms only in a headset */
        device() { listed(); last = ""; draw(); },
        /** the board TRICK SCHOOL at the hut: what is picked there is what the ramp begins with. Nobody's lesson changes while they are out there */
        take(id: string) { if (stage !== "off") return; listed(); const i = all.findIndex(l => l.id === id); if (i < 0 || i === at) return; at = i; keep(); },
        choose, step(by: number) { choose((at + by + all.length) % all.length); },
        /** the stick at the start: sideways picks, forward goes. True: off now */
        steer(sx: number, sy: number, jump: boolean): boolean {
            if (stage !== "pad" || z < LINE - 4) return false; /* still rolling out of the cave, up to the edge of the drop */ const calm = Math.abs(sx) < .3 && Math.abs(sy) < .3; if (calm) { still = true; return jump; }
            if (!still) return jump; if (Math.abs(sx) > .6 && Math.abs(sx) > Math.abs(sy)) { still = false; choose((at + (sx > 0 ? 1 : -1) + all.length) % all.length); return false; }
            if (sy > .4) { still = false; return true; } return jump;
        },
        go() { if (stage !== "pad") return; stage = "run"; lostAt = 0; grinding = false; t = blank(); went = w.now(); void w.ride("boost", lesson().need.special ? 1 : -1); },
        /** ten times a second from the board's own graph */
        moved(p: P, v: number, state: number): void {
            const lies = state === 0 || state === 2, wood = (stage === "run" || stage === "told") && lies && (woodAt(p) !== "" || beside(p)); if (wood) { planks ??= { x: p.x, y: Math.max(.05, p.y - RISE + .05), z: p.z, yaw: facing({ x, y, z }, p), here: true }; w.off(); return; } // wood.ts: planks end the ride, and so does the snow beside the hut
            const was = { x, z }; x = p.x; z = p.z; y = p.y; speed = v; st = state; if (stage === "told" && !quiet && z > GATE.z - 12) { quiet = true; w.hush(); } // the verdict is gone before the mouth
            if (stage === "run" && z > LIP - 1 && st === 1) { if (!flew && z > was.z) { flew = ahead(was, p) ? 9 : 1; off = { ...p }; } else if (flew && flew < 4 && ++flew === 4) pull(fall(off, p, v)); } else if (z < LIP - 1) flew = 0; // told once: it changes how heavy they fall, never where they head
            if (!lostAt && (stage === "run" || stage === "told") && lost(p, lies)) { lostAt = w.now(); if (stage === "run") told(t.rail > .3 || grinding ? { ok: false, line: "OFF TOO SOON", sub: `Leave ${w.w.jump} alone until the rail ends` } : { ok: false, line: "TOO SHORT", sub: `${hands().body === 2 ? "Throw both hands up" : hands().body === 1 ? "Spring up" : `Let go of ${w.w.jump}`} right at the blue edge` }); }
            if (deaf && stage === "run" && z > LIP - MARKS - 4 && z < LIP) deaf = false;
        },
        /** B: back to one's own place, behind a picture that is black (game.ts backUp) */
        again() { stage = "back"; lostAt = 0; tunnel = rolling = deaf = false; void w.ride("flow", 0); pull(9.8); },
        /** out of the surroundings, or back in them: true when that just changed. Out there on() is false and the game treats them as on the free ride */
        border(p: P, state: number): boolean {
            const lies = state === 0 || state === 2; if (!lies) return false;
            if ((stage === "run" || stage === "told") && outside(p) && !beside(p) && !woodAt(p)) { stage = "away"; lostAt = flew = 0; deaf = false; void w.ride("pad", 0); return true; }
            if (stage === "away" && (within(p) || lost(p, true))) { stage = "told"; quiet = true; lostAt = 0; weight = WEIGHT; x = p.x; y = p.y; z = p.z; void w.ride("pull", WEIGHT); void w.ride("hill", 0); void w.ride("gap", GAP); void w.ride("pad", 1); return true; }
            return false;
        },
        /** in at the tunnel's mouth. Nothing stands in front of the eyes from here on */
        inside(loaded: boolean) { if (stage !== "run" && stage !== "told") return; if (stage === "run") told({ ok: false, line: "NO JUMP YET", sub: "Ride over the edge of the ramp" }); stage = "back"; tunnel = true; rolling = deaf = false; wentIn = w.now(); w.hush(); pull(9.8); void w.ride("flow", 0); void w.ride("hold", 1); if (loaded) onward(); },
        /** out of it, at the start: the lane one came out in is one's own now */
        out() { if (stage !== "back" || !tunnel) return; tunnel = false; place = nearest(); tell(); w.there(); },
        /** pressed in the tunnel: no stop at the top. True: heard */
        onward,
        rolls: () => rolling,
        /** the button that brought them out of the tunnel is no jump until the blue marks */
        deaf(jump: boolean): boolean { if (!jump) deaf = false; return deaf; },
        /** the picture dims while somebody is brought out of the tunnel on the free ride (cave.ts) */
        shade: (on: boolean) => dim(on && (stage === "off" || stage === "away")),
        /** on the ride up the tunnel, which the graph does by itself */
        inTunnel: () => stage === "back" && tunnel,
        gripped() { if (stage === "run" && st === 1 && z >= LIP - 2) t.gripped = true; },
        jumped(charge: number) { if (stage === "run" && z > LIP - 40) { t.charge = charge; t.early = z < LIP - 9; } },
        rolled(deg: number) { t.roll = deg; },
        /** on the rail over the gorge, and off it again after so many seconds */
        railed() { grinding = true; }, slid(seconds: number) { grinding = false; if (stage !== "run") return; t.rail += seconds; t.through = z > ARC.to - 7; /* heard ten times a second */ },
        /** one special can be tried here whether it is earned or not */
        special(way: Stick): Special | null { const s = lesson().need.special; return stage === "run" && s?.way === way ? s : null; },
        landed(l: { spin: number; flip: number; air: number; quality: number; grabs: readonly string[]; did: readonly string[]; special: string; roll: number }) {
            if (stage !== "run" || grinding || lost({ x, y, z }, true)) return; if (z < LIP + 3 || beside({ x, y, z })) { if (t.early) t.charge = null; return; } // hops on the run-in
            const { charge, early, gripped, rail, through } = t; told(judge(lesson(), { ...l, rail, through, grabs: [...l.grabs], did: [...l.did], charge: early ? null : charge, early, gripped: gripped || l.grabs.length > 0 }, hands()), l.quality >= 2);
        },
        fell() { if (stage === "run" && z > LIP + 3 && !beside({ x, y, z })) told({ ok: false, line: "CRASH!", sub: "Keep the board straight and try again" }); },
        tick(loaded: boolean) {
            const now = w.now(); if (dark && now - dark > DARKEST) dim(false); if (now - swept > 1000) { swept = now; fresh(); } if (stage === "off") return; if (now - beat > BEAT) tell(); if (planks) return;
            if (stage === "back" && tunnel && loaded && now - wentIn < 500) onward(); // held since before the gate
            if (stage === "back" && tunnel && now - wentIn > LONGEST) w.back(); // nobody stays in there
            if (stage === "run") {
                const off = st === 0 && (z > LIP + 6 || (z < LIP - 1 && z > LINE + 4 && y < runAt(z) - 2.2)); // off its side, or past the edge without a landing being told
                if (off) told({ ok: false, line: "OFF THE RAMP", sub: "Steer for the middle of the run" });
                else if (now - went > TIMEOUT || (now - went > 6000 && speed < 2 && st === 0)) told({ ok: false, line: "TOO SLOW", sub: "Don't brake: just let it run" });
                // nothing else is said on the way: the blue marks and the blue edge lie on the snow, the arrows under the board show how far the jump is loaded, and the board at the start explains both
            } else if (stage === "told" && lostAt && now - lostAt > SHORT) { lostAt = now; w.back(); } // out of the crevasse nobody gets by themselves. Everywhere else one stands or rides as long as one likes
        },
        heard(uid: string, m: Record<string, unknown>, _name = "") { const d = Number(m.did); if (m.did !== undefined && ALL_LESSONS[d]) { if (Number(m.clean) > 0) cheer(); } const p = Number(m.place); if (!Number.isInteger(p) || p < -1 || p >= PLACES.length) return; if (p < 0) taken.delete(uid); else { const slot = Number(m.slot); taken.set(uid, { place: p, at: w.now(), slot: Number.isInteger(slot) && slot >= 0 && slot < 50 ? slot : -1 }); } streaks(); },
        leave() { dim(false); if (stage === "off") return; pull(9.8); void w.ride("calm", 0); void w.ride("flow", 0); stage = "off"; tunnel = false; last = ""; draw(); tell(); },
        draw, off() { dim(false); draw(); },
    };
}
export type Practice = ReturnType<typeof makePractice>;
