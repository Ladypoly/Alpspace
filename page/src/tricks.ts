// Names, points, combos, special moves and unlocks. No app calls in here, so the tests run the same rules.
export type Stick = "none" | "up" | "right" | "down" | "left";
export type Gear = "board" | "skis";

export interface Special {
    id: number; // the graph's number (RideGraph.Ubers), and what friends are told
    name: string;
    way: Exclude<Stick, "none">;
    spin: number; // degrees altogether; whole turns, so it always ends straight
    flip: number;
    roll: number;
    seconds: number;
    points: number;
    unlock: number; // career points
    line: string;
    oops: string; // what a crash in the middle of it is called
}

// Two for each stick direction: the second replaces the first once it is unlocked. How the body and the board move in them: tools/uber_moves.py, AlpUber.hlsl
export const SPECIALS: readonly Special[] = [
    { id: 1, name: "Yeti Roll", way: "up", spin: 0, flip: 360, roll: 0, seconds: 1.1, points: 3000, unlock: 0, line: "A snowball with a board, once over", oops: "The snowball fell apart" },
    { id: 2, name: "Cowbell Spin", way: "right", spin: 0, flip: 0, roll: 0, seconds: 1.1, points: 3500, unlock: 10000, line: "The board swings, ding ding ding", oops: "Ding. Dong. Ouch" },
    { id: 3, name: "Fondue Flip", way: "down", spin: 0, flip: -360, roll: 0, seconds: 1.2, points: 4500, unlock: 40000, line: "Stir the pot, once back over", oops: "You lost your bread" },
    { id: 4, name: "Cable Car", way: "left", spin: -360, flip: 0, roll: 0, seconds: 1.2, points: 5000, unlock: 100000, line: "Hanging under your own board", oops: "Out of service" },
    { id: 5, name: "Avalanche", way: "up", spin: 0, flip: 360, roll: 0, seconds: 1.5, points: 7500, unlock: 220000, line: "Running on the rolling board", oops: "It caught up with you" },
    { id: 6, name: "Edelweiss", way: "right", spin: 720, flip: 0, roll: 0, seconds: 1.5, points: 9000, unlock: 400000, line: "Your board blooms and flies", oops: "Picked too early" },
    { id: 7, name: "Alphorn", way: "down", spin: 0, flip: -720, roll: 0, seconds: 1.6, points: 11000, unlock: 700000, line: "Lie back and toot, twice over", oops: "Wrong note" },
    { id: 8, name: "Summit Storm", way: "left", spin: -720, flip: 0, roll: 360, seconds: 1.7, points: 15000, unlock: 1100000, line: "You are the twister", oops: "Gone with the wind" },
];
// The sled has its own two, for everybody on it; whoever steers sets them off
export const SLED_SPECIALS: readonly Special[] = [
    { id: 9, name: "Coffee Trip", way: "right", spin: 360, flip: 0, roll: 0, seconds: 1.1, points: 3000, unlock: 0, line: "Twice round, not a drop spilled", oops: "Coffee everywhere" },
    { id: 10, name: "Family Flag", way: "up", spin: 0, flip: 360, roll: 0, seconds: 1.4, points: 4500, unlock: 0, line: "One long scarf, once over", oops: "Man overboard" },
];
export const ALL_SPECIALS: readonly Special[] = [...SPECIALS, ...SLED_SPECIALS];
export const unlocked = (career: number) => SPECIALS.filter(s => career >= s.unlock);
export const nextUnlock = (career: number) => SPECIALS.find(s => career < s.unlock);
/** The one the stick picks. Without a direction, or where nothing is unlocked yet, the one done least in this run */
export function specialFor(career: number, way: Stick, used: ReadonlyMap<string, number> = new Map(), sled = false): Special {
    if (sled) return SLED_SPECIALS[way === "up" || way === "down" ? 1 : 0];
    const mine = unlocked(career), times = (s: Special) => used.get(s.name) ?? 0; return mine.filter(s => s.way === way).at(-1) ?? [...mine].sort((a, b) => times(a) - times(b))[0];
}

// The first of each is what a still stick gives; reaching for the board with a real hand names it by where it lands.
export const GRABS: Record<Gear, Record<Stick, string>> = {
    board: { none: "Indy", up: "Nose Grab", right: "Mute", down: "Tail Grab", left: "Method" },
    skis: { none: "Safety", up: "Truck Driver", right: "Mute", down: "Tail Grab", left: "Japan" },
};
export const grabName = (gear: Gear, stick: Stick) => GRABS[gear][stick];
// x across the board (right positive), z along it, both in metres from its middle
export function reachedGrab(gear: Gear, x: number, z: number): string {
    if (z > .42) return grabName(gear, "up");
    if (z < -.42) return grabName(gear, "down");
    return x > 0 ? (z > .05 ? grabName(gear, "right") : grabName(gear, "none")) : grabName(gear, "left");
}

// The board leaves the feet and comes back to them: a tap on the boost button in the air, the stick picks which, a grip held gives the wilder half. The numbers are the graph's (RideGraph.Toys).
export interface Toy { id: number; name: string; points: number; line: string }
const TOYS: readonly Toy[] = [
    { id: 1, name: "Kickflip", points: 500, line: "Twice round under your feet" }, { id: 2, name: "Pizza Toss", points: 900, line: "Up it goes, spinning" },
    { id: 3, name: "Boomerang", points: 1000, line: "It always comes back" }, { id: 4, name: "Yo-Yo", points: 800, line: "Down, and up again" },
    { id: 5, name: "Helicopter", points: 1200, line: "Your own rotor" }, { id: 6, name: "Revolving Door", points: 1000, line: "Once round you" },
    { id: 7, name: "Fondue Fork", points: 1100, line: "Standing up and stirring" }, { id: 8, name: "Cuckoo Clock", points: 1300, line: "Out, in, out, in, out, in" },
];
const TOY_WAYS: Record<Stick, [number, number]> = { none: [1, 5], up: [3, 8], right: [2, 6], left: [2, 6], down: [4, 7] };
export const TOY_SECONDS = .96;
export const toyFor = (stick: Stick, gripped: boolean): Toy => TOYS[TOY_WAYS[stick][gripped ? 1 : 0] - 1];
// The sled stays under its riders: there the same button throws all three of them about, another way each time it is pressed in one jump. The numbers are those of Acting in tools/RideGraph.cs, their poses are SledAct in tools/RideBuild.cs
export const STUNTS: readonly Toy[] = [{ id: 1, name: "Superman", points: 900, line: "Hold on, everybody flies" }, { id: 2, name: "No Hands", points: 600, line: "Hands up, all of you" }];
// up on the tails of the runners, on the snow: what so many seconds of it pay
export const WHEELIE_FROM = .6, wheeliePoints = (seconds: number) => Math.round((150 + 300 * Math.min(4, seconds)) / 10) * 10;
// What the arms do in the air, for whoever has tracked hands
export const FLAP = 6;
export const POSES: Record<number, { name: string; points: number }> = {
    1: { name: "Eagle", points: 300 }, 2: { name: "Hands Up", points: 250 }, 3: { name: "Disco", points: 400 }, 4: { name: "Snow Monk", points: 400 }, 5: { name: "Facepalm", points: 350 },
    [FLAP]: { name: "Chicken", points: 700 }, 7: { name: "Oh No", points: 450 }, 8: { name: "Superhero", points: 400 }, 9: { name: "Penguin", points: 400 },
};

const TIMES = ["", "", "Double ", "Triple ", "Quad ", "Quint "];
export function airName(spin: number, flip: number, grabs: readonly string[], special?: string, roll = 0, skis = false): string {
    const turns = Math.round(Math.abs(spin) / 180) * 180, flips = Math.min(5, Math.round(Math.abs(flip) / 360)), rolls = Math.min(5, Math.round(Math.abs(roll) / 360));
    const parts: string[] = [];
    if (special) parts.push(special);
    else if (flips && turns) parts.push(`${TIMES[flips]}${turns > 540 ? (flip > 0 ? "Front Cork" : "Cork") : flip > 0 ? "Misty" : "Rodeo"} ${turns}`);
    else {
        if (flips) parts.push(`${TIMES[flips]}${flip > 0 ? "Frontflip" : "Backflip"}`);
        if (turns) parts.push(`${skis ? (spin > 0 ? "Right" : "Left") : spin > 0 ? "Backside" : "Frontside"} ${turns}`);
    }
    if (!special && rolls) parts.push(`${TIMES[rolls]}Barrel Roll`);
    parts.push(...grabs);
    return parts.join(" + ");
}
export function airPoints(spin: number, flip: number, air: number, grabbed: number, special?: Special, roll = 0, antics = 0): number {
    const half = Math.round(Math.abs(spin) / 180), flips = Math.round(Math.abs(flip) / 360), rolls = Math.round(Math.abs(roll) / 360);
    if (!half && !flips && !rolls && !grabbed && !special && !antics) return air > 1.2 ? Math.round(air * 80 / 10) * 10 : 0;
    const base = special ? special.points : 120 * half * (1 + .12 * Math.max(0, half - 1)) + 450 * flips * (1 + .35 * Math.max(0, flips - 1)) + 500 * rolls * (1 + .35 * Math.max(0, rolls - 1)) + (flips && half ? 90 * half * flips : 0); // both at once is the hard way
    return Math.round((base + (grabbed > 0 ? 200 : 0) + 350 * Math.min(3, grabbed) + 60 * Math.min(6, air) ** 1.4 + antics) / 10) * 10;
}
const REPEAT = [1, .7, .45, .25];
export const QUALITY = ["CRASH", "SKETCHY", "CLEAN", "PERFECT"] as const;
const QUALITY_PAY = [0, .5, 1, 1.3];
export const COMBO_SECONDS = 4.5;
export const GRIND_BOOST = .12, grindPoints = (seconds: number) => Math.round((200 + 600 * seconds) / 10) * 10; // boost a second, while it lasts, and what one so long pays
export const TOP_COMBO = 10;
export const WORD = "ALPSPACE";
/** how much of the boost a trick fills */
export const fillOf = (pay: number, quality = 2) => Math.min(.45, (.08 + pay / 5000) * (quality === 3 ? 1.15 : 1));

// mountains where three specials in one run come too hard fill quicker: 1.5 is half as much again. Nothing but this list has to change (tools/RideGraph.cs, RideTest.Ubers says how many a run gets)
export const FILL: Readonly<Record<string, number>> = {};

export interface Landed { name: string; points: number; quality: number; mult: number; boost: number; letter?: string; word?: boolean }

// One run's score. A trick joins the open combo; the combo banks when its time runs out or at once at the top multiplier.
// A crash loses the multiplier and keeps the plain points, so one fall never wipes out a whole run.
export class Scorer {
    fill = 1; // FILL of the mountain one rides
    skis = false; // a board stands sideways, so its turns have other names
    score = 0;
    pot = 0;
    mult = 0;
    letters = 0;
    best = { name: "", points: 0 };
    longest = 0;
    kept = 0; // what the last crash left of its combo
    double = 0; // until when everything pays twice: picked up on the way (items.ts)
    private until = 0;
    private seen = new Map<string, number>();

    open(now: number) { return this.mult > 0 && now < this.until; }
    left(now: number) { return this.open(now) ? (this.until - now) / COMBO_SECONDS : 0; }
    // held open while in the air or on a rail, as a long jump must not end a combo
    hold(now: number) { if (this.mult) this.until = Math.max(this.until, now + 2); }

    private add(name: string, points: number, quality: number, now: number, special: boolean, tires = true): Landed { // tires: the same one again pays less
        const times = tires ? this.seen.get(name) ?? 0 : 0;
        this.seen.set(name, times + 1);
        const pay = Math.round(points * QUALITY_PAY[quality] * REPEAT[Math.min(times, 3)] / 10) * 10 * (now < this.double ? 2 : 1);
        this.mult = Math.min(TOP_COMBO, this.mult + 1);
        this.longest = Math.max(this.longest, this.mult);
        this.pot += pay;
        this.until = now + COMBO_SECONDS;
        if (pay > this.best.points) this.best = { name, points: pay };
        const landed: Landed = { name, points: pay, quality, mult: this.mult, boost: Math.min(.45, fillOf(pay, quality) * this.fill) };
        if (special && this.letters < WORD.length) {
            landed.letter = WORD[this.letters++];
            landed.word = this.letters === WORD.length;
        }
        return landed;
    }
    air(spin: number, flip: number, air: number, quality: number, grabs: readonly string[], grabbed: number, now: number, special?: Special, roll = 0, antics = 0): Landed | "crash" | null {
        if (quality === 0) return this.crash();
        const points = airPoints(spin, flip, air, grabbed, special, roll, antics);
        if (!points) return null;
        return this.add(airName(spin, flip, grabs, special?.name, roll, this.skis) || (air > 3 ? "Huge Air" : "Big Air"), points, quality, now, Boolean(special));
    }
    rail(seconds: number, now: number): Landed | null { // always crosswise: the graph turns the board
        if (seconds < .2) return null;
        return this.add((this.skis ? "Rail Slide" : "Boardslide") + (seconds > 6 ? " Marathon" : seconds > 3 ? " Deluxe" : ""), grindPoints(seconds), 2, now, false, false);
    }
    act(name: string, points: number, now: number): Landed { return this.add(name, points, 2, now, false); } // something big set off on the way: acts.ts
    lava(seconds: number, now: number): Landed | null { return seconds < .35 ? null : this.add("Lava Surf", Math.round((120 + 380 * seconds) / 10) * 10, 2, now, false); }
    crash(): "crash" { this.kept = this.pot; this.score += this.pot; this.pot = this.mult = 0; return "crash"; }
    // points banked by a combo that has just ended, else 0
    settle(now: number, end = false): number {
        if (!this.mult || (!end && this.mult < TOP_COMBO && now < this.until)) return 0;
        const won = this.pot * this.mult;
        this.score += won;
        this.pot = this.mult = 0;
        return won;
    }
}

export type Medal = 0 | 1 | 2 | 3;
export const MEDALS = ["", "BRONZE", "SILVER", "GOLD"] as const;
export const RACE_MEDALS = [335, 275, 235] as const; // seconds: the pace riders keep exactly these
export const EMBER_MEDALS = [270, 220, 185] as const;
export const CITY_MEDALS = [255, 210, 175] as const;
export const RAILS_MEDALS = [260, 215, 180] as const;
export const WAVE_MEDALS = [285, 235, 195] as const;
export const ABYSS_MEDALS = [250, 200, 165] as const;
export const FAIR_MEDALS = [270, 220, 185] as const;
export const DRAGON_MEDALS = [260, 215, 180] as const;
export const MOON_MEDALS = [310, 255, 215] as const;
export const TRICK_MEDALS = [20000, 100000, 250000] as const;
export const raceMedal = (seconds: number, times: readonly [number, number, number] = RACE_MEDALS): Medal => (seconds <= times[2] ? 3 : seconds <= times[1] ? 2 : seconds <= times[0] ? 1 : 0);
export const trickMedal = (score: number): Medal => (score >= TRICK_MEDALS[2] ? 3 : score >= TRICK_MEDALS[1] ? 2 : score >= TRICK_MEDALS[0] ? 1 : 0);

export interface Best { race: number; trick: number; bells: number[] }
// the mountains after the first, by the names their records are kept under
export const LATER = ["ember", "thaw", "city", "rails", "wave", "abyss", "fair", "dragon", "moon"] as const;
export type Later = typeof LATER[number];
const perMountain = (of: (id: Later) => Best) => Object.fromEntries(LATER.map(id => [id, of(id)])) as Record<Later, Best>;
export interface Progress extends Best, Record<Later, Best> { career: number; gear: number; learned: string[]; slope: number; feats: Feat[]; skins: number[]; ran: Record<string, number>; past: Record<string, { race: number; bells: number[] }>; landed: number[] } // ran: how long each track was when its bests were set, past: the bests of a track that is gone; skins: every design ever earned, so a mountain that changes later never takes one away // the first mountain's bests lie at the top, where they were before there was a second
export const FRESH: Progress = { career: 0, race: 0, trick: 0, bells: [], gear: 0, learned: [], ...perMountain(() => ({ race: 0, trick: 0, bells: [] })), slope: 0, feats: [], skins: [0], ran: {}, past: {}, landed: [] }; // landed: every trick ever landed, one bit each (school.ts, LANDABLE)
// what a rider has done once and for all, for the skins no record can tell of
export const FEATS = ["word", "win", "down:village", "down:ember", "down:thaw", "down:city", "down:rails", "down:wave", "down:abyss", "down:fair", "down:dragon", "down:moon", "found:galaxy", "found:aurora", "found:yeti", "found:bell"] as const;
export type Feat = typeof FEATS[number];
// Every design comes as a board and as skis, and both open together. Only the first is there from the start.
// A gear number is one of the two in one design: 0-3 boards, 4-7 skis, then 8-15 boards, 16-23 skis (the first eight keep the numbers players have saved).
export const BELLS = { village: 26, ember: 13, city: 14, rails: 20, wave: 22, abyss: 16, fair: 30, dragon: 28, moon: 24 } as const, IBEX = 500000; // the tests hold these against the courses
// the mountains with gates and bells; a new one makes every skin easier to earn, never harder
const TRACKS = [{ id: "village", times: RACE_MEDALS }, { id: "ember", times: EMBER_MEDALS }, { id: "city", times: CITY_MEDALS }, { id: "rails", times: RAILS_MEDALS }, { id: "wave", times: WAVE_MEDALS }, { id: "abyss", times: ABYSS_MEDALS }, { id: "fair", times: FAIR_MEDALS }, { id: "dragon", times: DRAGON_MEDALS }, { id: "moon", times: MOON_MEDALS }] as const;
const bestOn = (p: Progress, id: typeof TRACKS[number]["id"]): Best => (id === "village" ? p : p[id]);
const rung = (p: Progress) => TRACKS.map(t => ({ got: Math.min(BELLS[t.id], bestOn(p, t.id).bells.length), of: BELLS[t.id] })).sort((a, b) => b.got / b.of - a.got / a.of); // the fullest first
const allRung = (p: Progress) => rung(p).filter(r => r.got === r.of).length;
const medals = (p: Progress) => ({ race: TRACKS.map(t => raceMedal(bestOn(p, t.id).race || 1e9, t.times)), trick: TRACKS.map(t => trickMedal(bestOn(p, t.id).trick)) });
const both = (a: readonly number[], least: number) => a.filter(m => m >= least).length;
export type SpecialKey = "galaxy" | "aurora" | "yeti" | "bell";
interface Design { name: string; need: string; open(p: Progress): boolean; far?(p: Progress): string; special?: { key: SpecialKey; slope: TrackId; finds: readonly number[] } } // far: how much of it is done. finds: the ordinary designs hidden on its mountain, which come first
type TrackId = typeof TRACKS[number]["id"];
// A special waits on its own mountain, and only for riders with gold in Race and in Tricks there and with everything else that is hidden there (special.ts says where).
// Those ordinary finds are not in the game yet: their numbers go into the empty lists.
const goldsOn = (p: Progress, id: TrackId) => { const i = TRACKS.findIndex(t => t.id === id), m = medals(p); return Number(m.race[i] === 3) + Number(m.trick[i] === 3); };
const hidden = (name: string, key: SpecialKey, slope: TrackId, mountain: string, place: string, finds: readonly number[] = []): Design => ({ name, need: `Gold in Race and Tricks, ${mountain}`, open: p => p.feats.includes(`found:${key}`), far: p => { const had = goldsOn(p, slope) + finds.filter(d => skinOpen(p, d)).length, of = 2 + finds.length; return had < of ? `${had} / ${of}` : `<color=#FFD640>Now find it: ${place}</color>`; }, special: { key, slope, finds } });
/** Everything for it is done but finding it. */
export function secretOut(p: Progress, design: number): boolean { const s = DESIGNS[design]?.special; return !!s && !skinOpen(p, design) && goldsOn(p, s.slope) === 2 && s.finds.every(d => skinOpen(p, d)); }
export const DESIGNS: readonly Design[] = [
    { name: "Glacier", need: "", open: () => true },
    { name: "Yeti", need: "Bronze in Tricks", open: p => both(medals(p).trick, 1) > 0 },
    { name: "Phoenix", need: "Gold in Race and Tricks", open: p => both(medals(p).race, 3) > 0 && both(medals(p).trick, 3) > 0, far: p => `${Math.min(1, both(medals(p).race, 3)) + Math.min(1, both(medals(p).trick, 3))} / 2` },
    { name: "Dragon", need: "Bronze in Race", open: p => both(medals(p).race, 1) > 0 },
    { name: "Marmot", need: "Ride down two mountains", open: p => downs(p) > 1, far: p => `${downs(p)} / 2` },
    { name: "Bella", need: "All cowbells of a mountain", open: p => allRung(p) > 0, far: p => `${rung(p)[0].got} / ${rung(p)[0].of}` },
    { name: "Star Whale", need: "Spell ALPSPACE in one run", open: p => p.feats.includes("word") },
    { name: "Moon Wolf", need: "Win against a friend", open: p => p.feats.includes("win") },
    { name: "Lava Koi", need: "Gold in Race, Ember Bowl", open: p => medals(p).race[1] === 3 },
    { name: "Thunder Ibex", need: "500 000 career points", open: p => p.career >= IBEX, far: p => big(Math.min(IBEX, p.career)) },
    { name: "Frost Fox", need: "Cowbells of two mountains", open: p => allRung(p) > 1, far: p => `${rung(p)[0].got + rung(p)[1].got} / ${rung(p)[0].of + rung(p)[1].of}` },
    { name: "Aurora", need: "Four gold medals", open: p => golds(p) > 3, far: p => `${golds(p)} / 4` },
    // from here on: specials (special.ts). Their places in this list are saved numbers, new ones go to the end
    hidden("Galaxy", "galaxy", "moon", "Moon Drop", "the Floating Rocks"),
    hidden("Polar Lights", "aurora", "city", "Whiteout City", "the Toppled Tower"),
    hidden("Yeti Feet", "yeti", "abyss", "Black Abyss", "the Crystal Steps"),
    hidden("The Great Bell", "bell", "village", "Village Run", "the Launch"),
];
const downs = (p: Progress) => Number(p.feats.includes("down:thaw")) + TRACKS.filter(({ id }) => p.feats.includes(`down:${id}`) || bestOn(p, id).race > 0 || bestOn(p, id).trick > 0).length;
const golds = (p: Progress) => both(medals(p).race, 3) + both(medals(p).trick, 3);
// What a design is called as a board and as skis, in the graphs and in everybody's saved progress: these numbers never move. 0 to 23 are the first twelve designs, sheet by sheet;
// 24 is the sled; from 32 on every further design has two, the board first.
export const SLED = 24, FIRST_SHEETS = 12, LATER_ON = 32;
export const isGear = (gear: number, designs = DESIGNS.length) => Number.isInteger(gear) && gear >= 0 && (gear < SLED ? designOf(gear) < designs : gear >= LATER_ON && designOf(gear) < designs);
export const kindOf = (gear: number): Gear => ((gear >= LATER_ON ? gear % 2 === 1 : gear > 15 || (gear > 3 && gear < 8)) ? "skis" : "board");
export const designOf = (gear: number) => (gear >= LATER_ON ? FIRST_SHEETS + ((gear - LATER_ON) >> 1) : gear < 8 ? gear % 4 : 4 + gear % 8);
export const gearAt = (kind: Gear, design: number) => (design >= FIRST_SHEETS ? LATER_ON + (design - FIRST_SHEETS) * 2 + (kind === "board" ? 0 : 1) : (design < 4 ? design : design + 4) + (kind === "board" ? 0 : design < 4 ? 4 : 8));
/** the designs earned on one page of the wall in the hut, one bit each of its twelve places: more would not fit into one of the graph's numbers */
export const earnedSet = (p: Progress, page = 0) => DESIGNS.reduce((set, _, i) => set + (Math.floor(i / 12) === page && skinOpen(p, i) ? 2 ** (i % 12) : 0), 0);
export const skinOpen = (p: Progress, design: number) => p.skins.includes(design) || DESIGNS[design].open(p);
export const gearOpen = (p: Progress, gear: number) => skinOpen(p, designOf(gear));

export function readProgress(raw: unknown): Progress {
    const r = (typeof raw === "object" && raw ? raw : {}) as Record<string, unknown>;
    const n = (v: unknown, hi: number) => (typeof v === "number" && Number.isFinite(v) && v > 0 ? Math.min(hi, v) : 0);
    const best = (o: Record<string, unknown>): Best => ({ race: n(o.race, 3600), trick: n(o.trick, 1e9), bells: Array.isArray(o.bells) ? [...new Set(o.bells.filter((b): b is number => Number.isInteger(b) && b >= 0 && b < 64))] : [] });
    const other = (o: unknown) => best((typeof o === "object" && o ? o : {}) as Record<string, unknown>);
    const p: Progress = { landed: [], career: n(r.career, 1e9), ...best(r), ...perMountain(id => other(r[id])), slope: Math.floor(n(r.slope, LATER.length)), gear: isGear(Number(r.gear)) ? Number(r.gear) : 0, feats: Array.isArray(r.feats) ? FEATS.filter(f => (r.feats as unknown[]).includes(f)) : [], skins: Array.isArray(r.skins) ? r.skins.filter((s): s is number => Number.isInteger(s) && s >= 0 && s < DESIGNS.length) : [], ran: {}, past: {}, learned: Array.isArray(r.learned) ? r.learned.filter((s): s is string => typeof s === "string").slice(0, 16) : [] };
    p.ran = Object.fromEntries(Object.entries(typeof r.ran === "object" && r.ran ? r.ran : {}).filter(([id, v]) => (id === "village" || LATER.includes(id as Later)) && n(v, 1e5) > 0)) as Record<string, number>;
    p.past = Object.fromEntries(Object.entries(typeof r.past === "object" && r.past ? r.past : {}).filter(([id]) => id === "village" || LATER.includes(id as Later)).map(([id, o]) => { const { race, bells } = other(o); return [id, { race, bells }]; }));
    p.landed = Array.isArray(r.landed) ? r.landed.slice(0, 8).map(v => (Number.isInteger(v) && v >= 0 && v < 2 ** 30 ? v as number : 0)) : []; // bits a newer page has set stay, known here or not
    p.skins = DESIGNS.flatMap((_, i) => (skinOpen(p, i) ? [i] : []));
    if (!gearOpen(p, p.gear)) p.gear = 0;
    return p;
}
export const LONG = 3000; // metres: a track from here on is one of the long ones, which replaced the short ones of the first days
/** A track that got a new shape starts afresh: nobody could ever beat the time of the short one, and its bells hang elsewhere now. What was earned stays earned, the old bests stay in the save. */
export function freshTracks(p: Progress, finishes: Readonly<Record<string, number>>) {
    for (const [id, finish] of Object.entries(finishes)) {
        const b: Best = id === "village" ? p : p[id as Later], was = p.ran[id];
        const gone = was === undefined ? finish > LONG && b.race < 140 : Math.abs(was - finish) > finish * .1; // saved before this was kept: a time under 140 s can only be from a short track
        if (gone && (b.race || b.bells.length)) { p.past[id] = { race: b.race, bells: b.bells }; b.race = 0; b.bells = []; }
        p.ran[id] = finish;
    }
    return p;
}
export const clock = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, "0")}`;
export const big = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, " ");

/** a rider's grab, said to every page so it shows on that board there */
export const GRAB = "alp:grab";
