// The board TRICK SCHOOL between the hut and the gondola: every trick and how it is done, in three columns, and under them the keys for how this player steers.
// Names and points come from tricks.ts, so the board never says anything else than the game does. Places: tools/hub_lesson.py, objects: tools/RideBuild.cs.
import { airName, big, COMBO_SECONDS, grabName, POSES, SLED_SPECIALS, SPECIALS, STUNTS, TOP_COMBO, toyFor, WORD, type Stick } from "./tricks.ts";
import { NEED, RACE_ENDLESS } from "./uber.ts";
import type { Words } from "./words.ts";

type Way = Exclude<Stick, "none">;
const WAYS: readonly Stick[] = ["none", "up", "right", "down", "left"];
// what the arms do, by the numbers of POSES (the graph tells them apart: RideGraph.cs)
export const ARMS: Record<number, string> = {
    1: "Both arms out to the sides", 2: "Both hands above your head", 3: "One hand up high, the other one low", 4: "Palms together in front of you", 5: "One hand on your face",
    6: "Flap both arms up and down", 7: "Both hands on your head", 8: "Both arms stretched out ahead", 9: "Both arms low behind your back",
};
const GOLD = (t: string) => `<color=#FFD640>${t}</color>`, ICE = (t: string) => `<color=#BFE2FF>${t}</color>`;
const head = (t: string) => `<size=125%>${GOLD(t)}</size>`, row = (...cells: [string, ...[number, string][]]) => cells.map(c => (typeof c === "string" ? c : `<pos=${c[0]}%>${c[1]}`)).join("");
const column = (...lines: string[]) => `<line-height=78%>${lines.join("\n")}`;

export function lesson(w: Words): [string, string, string] {
    const stick = w.stick, keys = w.keys, way = (s: Stick) => (s === "none" ? "At rest" : w.way[s]), low = (s: Stick) => (keys ? way(s) : way(s).toLowerCase()), over = (s: Stick) => (keys ? `In the air ${way(s)}` : `Hold ${w.grip}, ${stick} ${low(s)}`);
    const sides = `${low("left")}, ${low("right")}`, along = `${low("up")}, ${low("down")}`, at = keys ? "" : `${stick}: `, air = keys ? "In the air " : `${stick} `;
    const how = (name: string, text: string) => row(name, [37, text]);
    const riding = column(
        head("RIDING"),
        how("Steer", `${at}${sides}`), how("Faster, brake", `${at}${along}`),
        how("Jump", `Hold ${w.jump}, let go at the edge`), how("Boost", `Hold ${w.boost}. Tricks fill it up`),
        how("Grind", "Land on a rail or a roof ridge"), how("Snowball", `Pick them up, tap ${w.use} to throw`),
        how("Back to the hut", `Hold ${w.leave} for 5 seconds`),
        how("Free ride", "Lay it in the snow, then click it"), how("Sled in the air", `Tap ${w.boost}: ${STUNTS[0].name}, ${STUNTS[1].name}`),
        how("Sled wheelie", `On snow: ${w.grip}, ${keys ? "" : `${stick} `}${low("down")}`),
        head("TURNS IN THE AIR"),
        how(airName(360, 0, []), `${air}${low("right")}. Skis: ${airName(360, 0, [], undefined, 0, true)}`), how(airName(-360, 0, []), `${air}${low("left")}. Skis: ${airName(-360, 0, [], undefined, 0, true)}`),
        how(airName(0, 360, []), over("up")), how(airName(0, -360, []), over("down")),
        how(airName(0, 0, [], undefined, 360), `Hold ${w.grip}, ${keys ? "A or D" : `${stick} ${sides}`}`),
        how(airName(360, 360, []), keys ? "In the air W with A or D" : `${over("up")} + side`), how(airName(360, -360, []), keys ? "In the air S with A or D" : `${over("down")} + side`),
        how(airName(720, 360, []), `${airName(720, -360, [])}: two turns or more`),
        "", ICE(`Let go of the ${w.low} and you land straight.`), ICE(`Hold ${w.jump} with ${keys ? "A or D" : `the ${w.low} to a side`}: a faster spin.`),
    );
    // both sides do the same with the board, so they share a line
    const toys = WAYS.filter(s => s !== "left" || toyFor("left", false).id !== toyFor("right", false).id), side = (s: Stick) => (s === "right" && toys.length < WAYS.length ? (keys ? "A or D" : "To a side") : way(s));
    const board = column(
        head("GRABS"), ICE(`In the air hold ${w.grip} with the ${w.low} at rest.`),
        ICE(keys ? `Another grab: tap its key first, then hold ${w.grip}.` : "Another grab: push the stick there first, or"), ...(keys ? [] : [ICE("reach for that side of the board with your hand.")]),
        row("", [30, GOLD("Board")], [62, GOLD("Skis")]), ...WAYS.map(s => row(way(s), [30, grabName("board", s)], [62, grabName("skis", s)])),
        "", head("THE BOARD FLIES OFF"), ICE(`In the air tap ${w.boost}. It comes back by itself.`),
        row(keys ? "Key" : stick, [30, GOLD(`Tap ${w.boost}`)], [62, GOLD(w.keys ? `With ${w.grip.toLowerCase()}` : `${w.grip} held as well`)]), ...toys.map(s => row(side(s), [30, toyFor(s, false).name], [62, toyFor(s, true).name])),
        "", head("POINTS"), how("Combo", `Next trick within ${COMBO_SECONDS} s: up to x${TOP_COMBO}`), how("Something new", "The same trick again pays less"), how(WORD, `${WORD.length} specials in one run`),
    );
    const earned = SPECIALS.filter(q => q.unlock).map(q => `${q.name} ${big(q.unlock)}`);
    const show = column(
        row(head("SPECIALS"), [30, `${NEED} in one run: ${GOLD("endless boost")} (race: ${RACE_ENDLESS} s)`]), ICE(`Boost full: ${w.grip} + ${w.boost} in the air. The ${w.low} pick${keys ? "" : "s"} one.`),
        ...(["up", "right", "down", "left"] as Way[]).flatMap(s => SPECIALS.filter(q => q.way === s).map((q, i) => row(i ? "" : way(s), [17, GOLD(q.name)], [41, `<size=84%>${q.line}</size>`]))),
        row("Sled", [17, SLED_SPECIALS.map(q => GOLD(q.name)).join(", ")]),
        ICE("Career points bring the others, the harder one takes over:"),
        ...[0, 3, 6].map(k => ICE(earned.slice(k, k + 3).join("   "))),
        "", row(head("WITH YOUR ARMS"), [44, ICE(keys ? "In a headset: hold it in the air" : "Hold it for a moment in the air")]),
        ...Object.keys(POSES).map(Number).map(id => row(GOLD(POSES[id].name), [30, ARMS[id] ?? ""])),
    );
    return [riding, board, show];
}
// the keys under the lessons: how this player steers, and whether the view stays level. Each one keeps their own
export const BODY = ["STICK", "LEAN", "ARMS"] as const;
export function steering(w: Words, body: number, flat: boolean): string {
    const keys = `${w.stick} steers, ${w.jump} jumps`;
    const [name, ...how] = [[w.keys ? "KEYS" : "STICK", keys, "Works sitting down and with one hand"], ["LEAN", "Lean to a side to steer", "Crouch: faster. Spring up: jump"], ["ARMS", "Your lower hand is the way you go", "Hands together in front: faster", "Throw both hands up: jump"]][body] ?? ["STICK", keys];
    return `<size=125%>${GOLD(name)}</size>\n${flat && body > 0 ? `Only in a headset. Here:\n${keys}` : how.join("\n")}`;
}
export const view = (steady: boolean) => `<size=125%>${GOLD(steady ? "VIEW STAYS LEVEL" : "VIEW TURNS ALONG")}</size>\n${steady ? "Flips turn only the board" : "You see every flip"}`;
