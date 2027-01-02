import { RING } from "./words.ts";
// The board TRICK SCHOOL at the hut: picture keys on top, one large picture of the trick that is open, what to pick from beside it, and on a plank below how this player steers, the steady view and the mountain radio.
// Names and points come from tricks.ts alone, the names of keys and buttons from words.ts. No app calls in here: presses come in, texts and numbers go out.
// Everything that stands still (names on the tiles, where each thing is) is read from here by the model as well, so board and page can't drift apart: plan(), labels().
import { airName, airPoints, big, COMBO_SECONDS, type Gear, grabName, nextUnlock, POSES, SLED_SPECIALS, type Special, SPECIALS, type Stick, STUNTS, TOP_COMBO, type Toy, toyFor, WHEELIE_FROM, wheeliePoints, WORD } from "./tricks.ts";
import { NEED, RACE_ENDLESS } from "./uber.ts";
import type { Words } from "./words.ts";

// --- pictures of the controls, by their numbers in the sheet ---
export const ICONS = ["none", "rest", "up", "down", "left", "right", "sides", "along", "a", "b", "trigger", "grip", "hands", "w", "s", "a-key", "d", "ad", "ws", "wasd", "space", "shift", "mouse", "e", "backspace", "click", "snow", "clock", "star", "flame", "flag"] as const;
export type Icon = typeof ICONS[number];
/** what only one kind of player may ever see */
export const ONLY_VR: readonly Icon[] = ["rest", "up", "down", "left", "right", "sides", "along", "a", "b", "trigger", "grip", "hands"], ONLY_KEYS: readonly Icon[] = ["w", "s", "a-key", "d", "ad", "ws", "wasd", "space", "shift", "mouse", "e", "backspace"];
// what the arms do, by the numbers of POSES (the graph tells them apart: RideGraph.cs)
export const ARMS: Record<number, string> = {
    1: "Both arms out to the sides", 2: "Both hands above your head", 3: "One hand up high, the other one low", 4: "Palms together in front of you", 5: "One hand on your face",
    6: "Flap both arms up and down", 7: "Both hands on your head", 8: "Both arms stretched out ahead", 9: "Both arms low behind your back",
};
export const ARROWS = ["none", "right", "left", "front", "back", "roll"] as const;
export type Arrow = typeof ARROWS[number];
export interface Step { icon: Icon; word: string }
export interface Trick {
    id: string; name: string; points?: number; arrow?: Arrow; prop?: number; unlock?: number;
    clip: string; // the movement in the large picture
    when(w: Words): string; how(w: Words): Step[];
    way?: Stick; // shown small on its tile
}
export interface Page { id: string; name: string; vrOnly?: boolean; tricks: readonly Trick[] }

const upper = (t: string) => t.toUpperCase();
const WAY: Record<Exclude<Stick, "none">, [Icon, Icon]> = { up: ["up", "w"], down: ["down", "s"], left: ["left", "a-key"], right: ["right", "d"] };
const press = (w: Words, vr: Icon, key: Icon, word: string): Step => ({ icon: w.keys ? key : vr, word: upper(word) });
const grip = (w: Words, first = "Hold") => press(w, "grip", "mouse", `${first} ${w.grip}`), boost = (w: Words, first = "Tap") => press(w, "trigger", "shift", `${first} ${w.boost}`), jump = (w: Words, first = "Hold") => press(w, "a", "space", `${first} ${w.jump}`);
const stick = (w: Words, s: Exclude<Stick, "none">, first = "Hold") => press(w, ...WAY[s], w.keys ? `${first} ${w.way[s]}` : `${w.stick} ${w.way[s]}`);
const sides = (w: Words) => press(w, "sides", "ad", w.keys ? `Hold ${w.way.left} or ${w.way.right}` : `${w.stick} to a side`);
const arrowOf = (spin: number, flip: number, roll: number): Arrow => (flip ? (flip > 0 ? "front" : "back") : roll ? "roll" : spin ? (spin > 0 ? "right" : "left") : "none");

const turn = (id: string, spin: number, flip: number, roll: number, how: Trick["how"]): Trick => {
    const skis = airName(spin, flip, [], undefined, roll, true), name = airName(spin, flip, [], undefined, roll);
    return { id, name, points: airPoints(spin, flip, 0, 0, undefined, roll), arrow: arrowOf(spin, flip, roll), clip: id, how, when: () => (id === "cork" ? `In the air, two turns. Forwards: ${airName(spin, -flip, [])}` : skis === name ? "In the air" : `In the air. On skis: ${skis}`) };
};
const over = (s: "up" | "down") => (w: Words): Step[] => (w.keys ? [stick(w, s)] : [stick(w, s), grip(w, "Then hold")]); // on a keyboard W and S turn over by themselves
const both = (s: "up" | "down") => (w: Words): Step[] => (w.keys ? [stick(w, s), sides(w)] : [stick(w, s), { icon: "sides", word: "AND TO A SIDE" }, grip(w, "Then hold")]);
const WAYS: readonly Stick[] = ["none", "up", "right", "down", "left"], HELD = 1e-6; // a grab let go at once: what every grab pays at least
const grab = (gear: Gear, way: Stick): Trick => ({
    id: `${gear}-${way}`, name: grabName(gear, way), points: airPoints(0, 0, 0, HELD), clip: `${gear}-${way}`, way,
    when: w => `${gear === "board" ? "On a board" : "On skis"}, in the air. ${way === "none" ? `${w.keys ? "No other key" : "Stick at rest"}` : w.keys ? `${w.grip} first, then its key` : `Hand into the ring ${RING[way]}`}`,
    how: w => (!w.keys ? [grip(w, "In its ring")] : way === "none" ? [grip(w)] : [grip(w), stick(w, way, "Then push")]),
});
const toy = (t: Toy, way: Stick, gripped: boolean): Trick => ({
    id: `toy-${t.id}`, name: t.name, points: t.points, clip: `toy-${t.id}`, way, when: () => `In the air. ${t.line}`,
    how: w => [...(gripped ? [grip(w)] : []), ...(way === "none" ? [] : [way === "right" ? sides(w) : stick(w, way)]), boost(w)],
});
const special = (s: Special): Trick => ({
    id: `special-${s.id}`, name: s.name, points: s.points, arrow: arrowOf(s.spin, s.flip, s.roll), prop: s.id, unlock: s.unlock, clip: `special-${s.id}`, way: s.way, when: () => "Boost full, in the air",
    how: w => [grip(w), s.id > SPECIALS.length && s.way === "right" ? sides(w) : stick(w, s.way), boost(w)],
});
const said = (id: string, name: string, clip: string, when: (w: Words) => string, how: Trick["how"], more: Partial<Trick> = {}): Trick => ({ id, name, clip, when, how, ...more });
const stunt = (t: Toy): Trick => said(`stunt-${t.id}`, t.name, `stunt-${t.id}`, w => `Sled in the air. Each ${w.boost.toLowerCase()} does another one`, w => [boost(w)], { points: t.points, prop: 11 });

export const PAGES: readonly Page[] = [
    { id: "ride", name: "Ride", tricks: [
        said("steer", "Steer", "steer", () => "On the snow", w => [sides(w)]),
        said("faster", "Faster", "faster", () => "On the snow", w => [stick(w, "up")]),
        said("brake", "Brake", "brake", () => "On the snow", w => [stick(w, "down")]),
        said("jump", "Jump", "jump", () => "At the edge. The longer, the higher", w => [jump(w), { icon: "clock", word: "THEN LET GO" }]),
        said("boost", "Boost", "boost", () => "Tricks fill it up", w => [boost(w, "Hold")]),
        said("grind", "Grind", "grind", () => "Jump up and land along it", w => [jump(w), { icon: "flag", word: "LAND ON A RAIL OR ROOF" }]),
        said("snowball", "Snowball", "snowball", () => "Ride through snowballs to pick them up", w => [press(w, "b", "e", `Tap ${w.use}`)]),
        said("home", "To the hut", "home", () => "Ends the ride and brings you back", w => [press(w, "b", "backspace", `Hold ${w.leave}`), { icon: "clock", word: "FOR 5 SECONDS" }]),
        said("free", "Free ride", "free", () => "With a board, skis or a sled from the hut", () => [{ icon: "snow", word: "LAY IT IN THE SNOW" }, { icon: "click", word: "THEN CLICK IT" }]),
        said("ramp", "Trick ramp", "ramp", () => "Every trick, over and over again", w => [{ icon: "flag", word: "BESIDE THE TERRACE" }, press(w, "b", "e", `${w.use}: back to the start`)]),
    ] },
    { id: "turns", name: "Turns", tricks: [
        turn("right", 360, 0, 0, w => [stick(w, "right")]), turn("left", -360, 0, 0, w => [stick(w, "left")]), turn("frontflip", 0, 360, 0, over("up")), turn("backflip", 0, -360, 0, over("down")),
        turn("roll", 0, 0, 360, w => [sides(w), grip(w, "Then hold")]), turn("misty", 360, 360, 0, both("up")), turn("rodeo", 360, -360, 0, both("down")), turn("cork", 720, -360, 0, both("down")),
        said("whip", "Faster spin", "whip", () => "Before you take off", w => [jump(w), sides(w)], { arrow: "right" }),
        said("straight", "Land straight", "straight", () => "In the air. The board lines up by itself", w => [press(w, "rest", "wasd", `Let go of the ${w.low}`)]),
    ] },
    { id: "grabs", name: "Grabs", tricks: [...WAYS.map(s => grab("board", s)), ...WAYS.map(s => grab("skis", s))] },
    { id: "off", name: "Board off", tricks: [false, true].flatMap(g => (["none", "up", "right", "down"] as const).map(s => toy(toyFor(s, g), s, g))) }, // both sides do the same
    { id: "specials", name: "Specials", tricks: SPECIALS.map(special) },
    { id: "arms", name: "Arms", vrOnly: true, tricks: [
        ...Object.keys(POSES).map(Number).map(id => said(`pose-${id}`, POSES[id].name, `pose-${id}`, () => "In the air, for a moment", () => [{ icon: "hands", word: upper(ARMS[id] ?? "") }], { points: POSES[id].points })),
        said("reach", "Real grab", "reach", () => "In the air. Where you touch it names the grab", () => [{ icon: "hands", word: "TOUCH YOUR BOARD WITH ONE HAND" }], { points: airPoints(0, 0, 0, HELD) }),
    ] },
    { id: "sled", name: "Sled", tricks: [
        ...STUNTS.map(stunt), said("wheelie", "Wheelie", "wheelie", () => "Sled on the snow. Longer pays more", w => [grip(w), stick(w, "down")], { points: wheeliePoints(WHEELIE_FROM), prop: 11 }),
        ...SLED_SPECIALS.map(s => ({ ...special(s), when: () => "Sled in the air, boost full" })),
    ] },
    { id: "points", name: "Points", tricks: [
        said("combo", `Combo x${TOP_COMBO}`, "right", () => "Every trick in a row multiplies all of them", () => [{ icon: "clock", word: `NEXT TRICK WITHIN ${COMBO_SECONDS} SECONDS` }], { arrow: "right" }),
        said("new", "Something new", "toy-2", () => "The same trick again pays less", () => [{ icon: "star", word: "ANOTHER TRICK EVERY TIME" }]),
        said("word", WORD, "backflip", () => "Each special brings a letter", () => [{ icon: "star", word: `${WORD.length} SPECIALS IN ONE RUN` }], { arrow: "back" }),
        said("endless", "Endless boost", "boost", () => "Until the run is over", () => [{ icon: "flame", word: `${NEED} SPECIALS IN ONE RUN` }]),
        said("race", "In a race", "faster", () => `${NEED} specials, and the boost lasts a while`, () => [{ icon: "flag", word: `${RACE_ENDLESS} SECONDS OF ENDLESS BOOST` }]),
    ] },
];
export const ALL: readonly Trick[] = PAGES.flatMap(p => p.tricks);
/** the movements, in the order they have in the movement picture */
export const CLIPS: readonly string[] = [...new Set(ALL.map(t => t.clip))];
const byId = new Map(ALL.map(t => [t.id, t])), pageOf = (id: string) => PAGES.findIndex(p => p.tricks.some(t => t.id === id));
export const pagesFor = (w: Words) => PAGES.filter(p => !(w.keys && p.vrOnly));

// --- what a player has landed: one bit a trick, thirty to a number. Saved: new ones go to the end, none ever moves ---
export const LANDABLE: readonly string[] = [
    "right", "left", "frontflip", "backflip", "roll", "misty", "rodeo", "cork",
    "board-none", "board-up", "board-right", "board-down", "board-left", "skis-none", "skis-up", "skis-right", "skis-down", "skis-left",
    "toy-1", "toy-2", "toy-3", "toy-4", "toy-5", "toy-6", "toy-7", "toy-8",
    "special-1", "special-2", "special-3", "special-4", "special-5", "special-6", "special-7", "special-8", "special-9", "special-10",
    "stunt-1", "stunt-2", "wheelie", "pose-1", "pose-2", "pose-3", "pose-4", "pose-5", "pose-6", "pose-7", "pose-8", "pose-9",
];
const PER = 30, bit = (i: number) => 2 ** (i % PER);
export const hasLanded = (set: readonly number[], id: string) => { const i = LANDABLE.indexOf(id); return i >= 0 && ((set[Math.floor(i / PER)] ?? 0) & bit(i)) !== 0; };
/** the same set when nothing is new, so a save is only written when there is */
export function withLanded(set: readonly number[], ids: readonly string[]): readonly number[] {
    const fresh = ids.filter(id => LANDABLE.includes(id) && !hasLanded(set, id)); if (!fresh.length) return set;
    const next = [...set]; for (const id of fresh) { const i = LANDABLE.indexOf(id), k = Math.floor(i / PER); while (next.length <= k) next.push(0); next[k] |= bit(i); } return next;
}
export interface Landing { spin: number; flip: number; roll: number; quality: number; grabs: readonly string[]; did: readonly string[]; special: string }
/** Which tricks of the board one landing was. A crash was none. */
export function landedIn(l: Landing, on: Gear | "sled"): string[] {
    if (l.quality <= 0) return []; const out: string[] = [], named = (name: string, from: readonly Trick[]) => { const t = from.find(q => q.name === name); if (t) out.push(t.id); }, page = (id: string) => PAGES.find(p => p.id === id)!.tricks;
    if (on === "sled") { named(l.special, page("sled")); l.did.forEach(d => named(d, page("sled"))); return out; }
    if (l.special) named(l.special, page("specials"));
    else {
        const turns = Math.round(Math.abs(l.spin) / 180) * 180, flips = Math.round(Math.abs(l.flip) / 360), rolls = Math.round(Math.abs(l.roll) / 360);
        if (flips && turns) out.push(turns > 540 ? "cork" : l.flip > 0 ? "misty" : "rodeo"); else if (flips) out.push(l.flip > 0 ? "frontflip" : "backflip"); else if (turns >= 360) out.push(l.spin > 0 ? "right" : "left");
        if (rolls) out.push("roll");
    }
    for (const g of l.grabs) named(g, page("grabs").filter(t => t.id.startsWith(on))); for (const d of l.did) named(d, [...page("off"), ...page("arms")]);
    return out;
}
/** The lesson of the trick ramp (practice.ts) that teaches this trick. */
export function rampLesson(id: string): string | null {
    const same: Record<string, string> = { jump: "jump", right: "right", left: "left", backflip: "backflip", frontflip: "frontflip", roll: "roll", rodeo: "rodeo", "board-none": "grab", "skis-none": "grab", "board-down": "tail", "skis-down": "tail", "toy-2": "toy", "pose-1": "eagle", grind: "arc" };
    const s = [...SPECIALS, ...SLED_SPECIALS].find(q => `special-${q.id}` === id), sled = STUNTS.find(q => `stunt-${q.id}` === id); return sled ? `sled-${sled.name.toLowerCase().replace(/ /g, "-")}` : s ? s.name.toLowerCase().replace(/ /g, "-") : same[id] ?? null;
}
/** And the other way round: what the sign shows for a lesson. Turn + Grab has no picture of its own, it shows the turn */
export function signFor(lesson: string, gear: Gear): string | null {
    const all = ALL.filter(t => rampLesson(t.id) === lesson); return lesson === "turngrab" ? "right" : (all.find(t => t.id.startsWith(gear)) ?? all[0])?.id ?? null;
}
/** where it stands at the hut (tools/SchoolBuild.cs) */
export const SCHOOL_AT = { x: 9.20, y: 1.917, z: 3.05, yaw: 97 } as const;

// --- where everything is: metres on the board's face, right and up from its middle ---
type Box = readonly [x: number, z: number, w: number, h: number];
const R = { x: .71, w: 1.70, top: .338, gap: .022, h: .565 }, SETS = [[2, 2], [4, 4], [5, 5], [3, 2]] as const, BAR = .092, EDGE = .011;
const slots = (rows: readonly number[]): Box[] => rows.flatMap((n, r) => { const w = (R.w - (n - 1) * R.gap) / n; return Array.from({ length: n }, (_, i): Box => [R.x - R.w / 2 + w / 2 + i * (w + R.gap), R.top - R.h / 2 - r * (R.h + R.gap), w, R.h]); });
const TABS = { z: .665, h: .335, span: [-1.5565, 1.5555], gap: .024 }, tabsOf = (n: number): Box[] => { const w = (TABS.span[1] - TABS.span[0] - (n - 1) * TABS.gap) / n; return Array.from({ length: n }, (_, i): Box => [TABS.span[0] + w / 2 + i * (w + TABS.gap), TABS.z, w, TABS.h]); };
/** which arrangement a page has: cards, 4 + 4, 5 + 5, 3 + 2 */
export const setOf = (page: number) => (page === 0 ? 0 : { 8: 1, 10: 2, 5: 3 }[PAGES[page - 1].tricks.length] ?? 2);
const BODY_AT = [-.80, -.395, .01], INFO_AT = [-.79, -.29, .32];
const CAPTION: Box = [-.88, -.593, 1.36, .475], STEER: Box = [0, -1.267, 2.92, .42];
export const CARDS = [{ name: "Jump", opens: "jump" }, { name: "Spin", opens: "right" }, { name: "Flip", opens: "backflip" }, { name: "Grab", opens: "board-none" }] as const;
const cardHow = (w: Words): Step[][] => [[{ ...jump(w), word: "HOLD, LET GO" }], [sides(w)], w.keys ? [press(w, "along", "ws", `Hold ${w.way.up} or ${w.way.down}`)] : [{ icon: "along", word: "" }, grip(w, "Then hold")], [grip(w)]];
export const plan = () => ({
    w: 3.2, h: 1.72, tabs: { vr: tabsOf(PAGES.length), keys: tabsOf(PAGES.filter(p => !p.vrOnly).length) }, sets: SETS.map(slots), bar: BAR, edge: EDGE, picture: [-.88, .058, 1.30, .74] as Box, caption: CAPTION,
    icons: { z: -.650, h: .205 }, landed: [-.262, -.508, .035], career: { box: [R.x, .408, R.w, .095] as Box, from: R.x - .24, to: R.x + .10 },
    steer: { box: STEER, keys: BODY_AT.map((x): Box => [x, -1.267, .385, .365]), steady: [.815, -1.267, .42, .365] as Box, radio: [1.235, -1.267, .385, .365] as Box, info: INFO_AT },
    card: { well: [.200, -.072, .394, .385] as Box, icon: .030 }, texts: TEXTS,
});
/** The lines the page writes: middle, width and height in metres, size in the font's own measure. */
const TEXTS = {
    SchoolName: { x: -.88, z: -.425, w: 1.26, h: .13, size: 1.03 }, SchoolWhen: { x: -.935, z: -.508, w: 1.15, h: .065, size: .475 }, SchoolHow: { x: -.88, z: -.795, w: 1.28, h: .065, size: .475 },
    SchoolCareer: { x: R.x, z: .408, w: R.w - .06, h: .075, size: .56 }, SchoolToGo0: { x: R.x, z: .338 - .565 + BAR + .058, w: R.w, h: .075, size: .56 }, SchoolToGo1: { x: R.x, z: .338 - .565 * 2 - .022 + BAR + .058, w: R.w, h: .075, size: .56 },
    SchoolSteer: { x: .408, z: -1.267, w: .36, h: .20, size: .50 },
} as const;
export type Line = keyof typeof TEXTS;
// how far each letter goes, of 72, from a space to Z: the font's own numbers (the tests hold them against its file)
const WIDE = [16.88, 17.86, 30.34, 40.44, 34.53, 76.86, 35.52, 14.91, 21.77, 21.8, 33.27, 26.44, 17.33, 22.72, 16.7, 29.92, 37.77, 24.97, 36.17, 36.36, 37.48, 36.53, 37.52, 32.34, 37.12, 37.44, 18.67, 19.12, 24.97, 24.27, 25.0, 36.59, 64.77, 33.3, 34.73, 34.91, 35.86, 30.31, 28.97, 35.27, 36.56, 18.08, 33.92, 34.53, 28.44, 54.36, 36.5, 35.16, 33.75, 35.19, 35.05, 33.44, 28.52, 35.86, 32.77, 50.31, 33.47, 30.2, 31.16], M = .1 / 72, CAPS = 56;
export const width = (text: string, size: number) => [...text].reduce((s, c) => s + (WIDE[c.charCodeAt(0) - 32] ?? 40), 0) * M * size;
/** capitals this high, in metres, are this size */
export const sizeFor = (cap: number) => cap / (CAPS * M);

// --- what stands still on the board: names, drawn with the model ---
export interface Label { text: string; x: number; z: number; cap: number; page: number /* -1: always */; slot: number /* the tile, tab or key that turns its ink when chosen */; kind: "tab" | "tile" | "card" | "steer" | "steady" | "radio" /* slot 1: while it is on, 0: while it is off */ | "plain"; keys: boolean | null; ink: "cream" | "gold" }
const shrunk = (text: string, cap: number, room: number) => cap * Math.min(1, room / width(text, sizeFor(cap)));
export function labels(vr: Words, kb: Words): Label[] {
    const out: Label[] = [], put = (text: string, x: number, z: number, cap: number, room: number, more: Partial<Label> = {}) => { if (text) out.push({ text: upper(text), x, z, cap: shrunk(upper(text), cap, room), page: -1, slot: -1, kind: "plain", keys: null, ink: "cream", ...more }); };
    for (const w of [vr, kb]) pagesFor(w).forEach((p, i, all) => { const [x, z, wide, h] = tabsOf(all.length)[i]; put(p.name, x, z - h / 2 + .045, .048, wide - .05, { kind: "tab", slot: PAGES.indexOf(p) + 1, keys: w.keys }); });
    PAGES.forEach((p, k) => p.tricks.forEach((t, i) => { const [x, z, w, h] = slots(SETS[setOf(k + 1)])[i]; put(t.name, x, z - h / 2 + BAR / 2, .046, w - .034, { kind: "tile", page: k + 1, slot: i }); }));
    CARDS.forEach((c, i) => {
        const [x, z] = slots(SETS[0])[i]; put(c.name, x + .2, z + .2, .09, .36, { kind: "card", page: 0, slot: i });
        for (const w of [vr, kb]) { const how = cardHow(w)[i]; put(how.length > 1 ? `Hold ${w.grip} + ${w.stick}` : how[0].word, x + .2, z - .222, .044, .37, { kind: "card", page: 0, slot: i, keys: w.keys }); }
    });
    const z = STEER[1]; put("How", -1.215, z + .078, .078, .4, { ink: "gold" }); put("You steer", -1.215, z - .055, .062, .40, { ink: "gold" });
    ["Stick", "Lean", "Arms"].forEach((n, i) => put(n, BODY_AT[i], z - .125, .052, .33, { kind: "steer", slot: i, keys: false })); put("Steady view", .815, z - .125, .048, .38, { kind: "steady", slot: 0 }); ["Radio off", "Radio on"].forEach((n, i) => put(n, 1.235, z - .125, .048, .35, { kind: "radio", slot: i }));
    [[`${kb.way.left} ${kb.way.right}: turn`, INFO_AT[0]], [`${kb.way.up}: faster  ${kb.way.down}: brake`, INFO_AT[1]], [`${kb.jump}: jump`, INFO_AT[2]]].forEach(([t, x]) => put(String(t), Number(x), z - .140, .044, .48, { keys: true }));
    return out;
}
/** the control pictures on the cards and on the plank, for both kinds of player */
export const cardIcons = (w: Words): number[][] => cardHow(w).map(s => s.map(q => ICONS.indexOf(q.icon)));

// --- what the board says now ---
export interface Me { career: number; landed: readonly number[]; body: number; steady: boolean; radio: boolean /* radio.ts, wanted() */ }
export interface At { page: number /* 0: the start */; pick: number }
const GOLD = "#FFC430", CREAM = "#FFF4DE";
type Piece = { text: string; at: number /* metres from the box's left edge */; to?: "l" | "m" | "r"; ink?: string; size?: number };
/** pieces of one line, each where it belongs: the font's widths are known, so it can stand right or centred as well */
function row(box: { w: number; size: number }, pieces: readonly Piece[]): string {
    return pieces.filter(p => p.text).map(p => { const s = p.size ?? 1, w = width(p.text, box.size * s), x = p.at - (p.to === "m" ? w / 2 : p.to === "r" ? w : 0); return `<pos=${(x / box.w * 100).toFixed(2)}%><size=${Math.round(s * 100)}%><color=${p.ink ?? CREAM}>${p.text}</color></size>`; }).join("");
}
const FIRST = ["right", "backflip", "board-none", "toy-2", "special-1"];
/** the next trick this player has never landed; null when there is none left */
export function nextFor(w: Words, me: Me): Trick | null {
    if (!me.career && !me.landed.some(Boolean)) return byId.get("jump")!;
    const may = (id: string) => { const t = byId.get(id)!; return !hasLanded(me.landed, id) && (t.unlock ?? 0) <= me.career && !(w.keys && PAGES[pageOf(id)].vrOnly); };
    const id = [...FIRST, ...LANDABLE].find(may); return id ? byId.get(id)! : null;
}
const cardDone = (me: Me) => { const any = (...ids: string[]) => ids.some(id => hasLanded(me.landed, id)); return [me.career > 0 || me.landed.some(Boolean), any("right", "left"), any("frontflip", "backflip", "roll", "misty", "rodeo", "cork"), any(...LANDABLE.filter(id => /^(board|skis)-/.test(id)))]; };
const cardOf = (t: Trick) => (t.id === "jump" ? 0 : /^(right|left)$/.test(t.id) ? 1 : /flip$|^(roll|misty|rodeo|cork)$/.test(t.id) ? 2 : /^(board|skis)-/.test(t.id) ? 3 : -1);
export interface Shown { texts: Record<Line, string>; numbers: Record<string, number>; trick: Trick }
const set = (on: readonly boolean[]) => on.reduce((s, b, i) => s + (b ? 2 ** i : 0), 0);
/** stand: how the steps of a trick share the caption, in metres from its middle */
export const stand = (n: number) => { const step = n < 2 ? 1.24 : Math.min(.56, 1.27 / n); return Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * step); };
export function look(w: Words, at: At, me: Me): Shown {
    const start = at.page === 0, next = start ? nextFor(w, me) : null, page = start ? null : PAGES[at.page - 1], trick = page ? page.tricks[at.pick] : next ?? byId.get("combo")!, steps = trick.how(w), T = TEXTS;
    const shut = (t: Trick) => (t.unlock ?? 0) > me.career, upNext = nextUnlock(me.career), before = upNext ? SPECIALS[SPECIALS.indexOf(upNext) - 1]?.unlock ?? 0 : 0, tiles = page?.tricks ?? [];
    const toGo = (r: number) => (page?.id !== "specials" ? "" : row(T.SchoolToGo0, page.tricks.slice(r * 4, r * 4 + 4).map((t, i) => ({ text: shut(t) ? `${big(t.unlock! - me.career)} TO GO` : "", at: slots(SETS[1])[i][0] - (R.x - R.w / 2), to: "m" as const, ink: GOLD }))));
    const when = shut(trick) ? `Opens at ${big(trick.unlock!)} career points` : trick.when(w);
    return {
        trick,
        texts: {
            SchoolName: row(T.SchoolName, [{ text: upper(trick.name), at: 0, ink: GOLD }, { text: trick.points ? `${big(trick.points)} POINTS` : "", at: T.SchoolName.w, to: "r", size: .6 }]),
            SchoolWhen: `<color=#AAD6FF>${start && !next ? "You have landed every trick there is" : `${start ? "Next for you. " : ""}${when}`}</color>`,
            SchoolHow: row(T.SchoolHow, stand(steps.length).map((x, i) => ({ text: steps[i].word, at: T.SchoolHow.w / 2 + x, to: "m" as const }))),
            SchoolCareer: row(T.SchoolCareer, [{ text: `CAREER ${big(me.career)}`, at: 0, ink: GOLD }, { text: upNext ? `${upper(upNext.name)} IN ${big(upNext.unlock - me.career)}` : "ALL SPECIALS OPEN", at: T.SchoolCareer.w, to: "r" }]),
            SchoolToGo0: toGo(0), SchoolToGo1: toGo(1),
            SchoolSteer: w.keys ? "" : [`<line-height=63%>STICK STEERS\n${upper(w.jump)} JUMPS`, "<line-height=63%>LEAN TO A SIDE\nSPRING UP: JUMP", "<line-height=63%>LOWER HAND LEADS\nHANDS UP: JUMP"][me.body] ?? "",
        },
        numbers: {
            page: at.page, pick: start ? (next ? cardOf(next) : -1) : at.pick, done: set(start ? cardDone(me) : tiles.map(t => hasLanded(me.landed, t.id))), shut: set(tiles.map(shut)), keys: Number(w.keys),
            clip: CLIPS.indexOf(trick.clip), arrow: ARROWS.indexOf(trick.arrow ?? "none"), prop: trick.prop ?? 0, mine: Number(hasLanded(me.landed, trick.id)),
            icons: steps.reduce((s, q, i) => s + ICONS.indexOf(q.icon) * 32 ** i, 0), steer: me.body, steady: Number(me.steady), radio: Number(me.radio), career: upNext ? Math.max(0, Math.min(1, (me.career - before) / (upNext.unlock - before))) : 1,
        },
    };
}

// --- presses ---
export const REST = 60_000; // ms after the last press until the board shows its start again
export interface Wiring {
    say(name: string, text: string): unknown; show(name: string, on: boolean): unknown; tell(what: string, value: number): unknown; // tell: to the board's graph
    me(): Me; steer(body: number): void; steady(on: boolean): void; radio(on: boolean): void; now(): number;
}
/** what can be pressed, by object: the tabs of each kind of player, the tiles of each arrangement, the plank */
export const GROUPS = ["SchoolTabsVr", "SchoolTabsKeys", "SchoolSet0", "SchoolSet1", "SchoolSet2", "SchoolSet3", "SchoolBody"] as const;
export function makeSchool(w: Wiring, words: Words) {
    let at: At = { page: 0, pick: 0 }, last = -Infinity, held = false, was: Pick<Me, "career" | "landed"> = w.me(); const sent = new Map<string, string | number | boolean>();
    const once = (key: string, v: string | number | boolean, go: () => unknown) => { if (sent.get(key) !== v) { sent.set(key, v); void go(); } };
    function draw(again = false) {
        const s = look(words, at, w.me()), set = setOf(at.page), open: Record<typeof GROUPS[number], boolean> = { SchoolTabsVr: !words.keys, SchoolTabsKeys: words.keys, SchoolSet0: set === 0, SchoolSet1: set === 1, SchoolSet2: set === 2, SchoolSet3: set === 3, SchoolBody: !words.keys };
        for (const g of GROUPS) once(g, open[g], () => w.show(g, open[g])); for (const [n, t] of Object.entries(s.texts)) once(n, t, () => w.say(n, t)); for (const [n, v] of Object.entries(s.numbers)) once(`#${n}`, v, () => w.tell(n, v));
        if (again) w.tell("play", 1); // the trick moves, twice, and rests again
    }
    /** opens a page on the first trick not landed yet */
    function open(page: number, id?: string) { const list = PAGES[page - 1].tricks, me = w.me(), fresh = list.findIndex(t => LANDABLE.includes(t.id) && !hasLanded(me.landed, t.id) && (t.unlock ?? 0) <= me.career); at = { page, pick: id ? list.findIndex(t => t.id === id) : Math.max(0, fresh) }; }
    draw();
    return {
        /** at the trick ramp: this trick, and it stays open. null: back at the hut, where it goes to rest after a while */
        show(id: string | null) { held = id !== null; last = w.now(); if (id === null || at.page && look(words, at, w.me()).trick.id === id) return; const page = pageOf(id) + 1; if (!page || (words.keys && PAGES[page - 1].vrOnly)) return; open(page, id); draw(true); },
        at: () => at, trick: () => look(words, at, w.me()).trick, changed: () => draw(),
        /** the player's device turned out to be another one, or was changed while playing (device.ts) */
        words(to: Words) { words = to; if (at.page && words.keys && PAGES[at.page - 1].vrOnly) at = { page: 0, pick: 0 }; draw(); },
        tick() { const { career, landed } = w.me(), more = career !== was.career || landed !== was.landed; if (at.page && !held && w.now() - last > REST) at = { page: 0, pick: 0 }; else if (!more) return; was = { career, landed }; draw(); }, // many times a second: new marks and points by themselves
        /** SchoolTab3, SchoolKey3 (the same for keyboards), SchoolTile1_4 (arrangement and place), SchoolBody1, SchoolSteady, SchoolRadio. True when it did something */
        press(name: string): boolean {
            const m = /^School(Tab|Key|Tile|Body|Steady|Radio)(\d*)(?:_(\d+))?$/.exec(name); if (!m) return false; const n = Number(m[2]), k = Number(m[3]);
            if (m[1] === "Steady") w.steady(!w.me().steady); else if (m[1] === "Radio") w.radio(!w.me().radio);
            else if (m[1] === "Body") { if (words.keys || n > 2) return false; w.steer(n); }
            else if (m[1] === "Tile") {
                if (n !== setOf(at.page)) return false;
                if (at.page === 0) { const c = CARDS[k]; if (!c) return false; open(pageOf(c.opens) + 1, c.opens); } else if (k < PAGES[at.page - 1].tricks.length) at = { ...at, pick: k }; else return false;
            } else { const p = pagesFor(words)[n]; if (!p || (m[1] === "Key") !== words.keys) return false; const page = PAGES.indexOf(p) + 1; if (page === at.page) at = { page: 0, pick: 0 }; else open(page); }
            last = w.now(); draw(!/Body|Steady|Radio/.test(m[1])); return true;
        },
    };
}
