// Names, points, combos, special moves and unlocks. No app calls in here, so the tests run the same rules.
export type Stick = "none" | "up" | "right" | "down" | "left";
export type Gear = "board" | "skis";

export interface Special {
    name: string;
    way: Exclude<Stick, "none">;
    spin: number; // degrees a second; whole turns over its length, so it always ends straight
    flip: number;
    seconds: number;
    points: number;
    unlock: number; // career points
    line: string;
}

// Two for each stick direction: the second replaces the first once it is unlocked.
export const SPECIALS: readonly Special[] = [
    { name: "Yeti Roll", way: "up", spin: 0, flip: 720 / 1.3, seconds: 1.3, points: 3000, unlock: 0, line: "Two front flips, hugging your knees" },
    { name: "Cowbell Spin", way: "right", spin: 1080 / 1.4, flip: 0, seconds: 1.4, points: 3500, unlock: 10000, line: "Three flat turns, ding ding ding" },
    { name: "Fondue Flip", way: "down", spin: 360 / 1.4, flip: -720 / 1.4, seconds: 1.4, points: 4500, unlock: 40000, line: "Two back flips, stirred once" },
    { name: "Cable Car", way: "left", spin: -720 / 1.5, flip: 360 / 1.5, seconds: 1.5, points: 5000, unlock: 100000, line: "Two turns hanging upside down" },
    { name: "Avalanche", way: "up", spin: 360 / 1.7, flip: 1080 / 1.7, seconds: 1.7, points: 7500, unlock: 220000, line: "Three front flips and nobody can stop it" },
    { name: "Edelweiss", way: "right", spin: 1440 / 1.8, flip: 360 / 1.8, seconds: 1.8, points: 9000, unlock: 400000, line: "Four turns opening like a flower" },
    { name: "Alphorn", way: "down", spin: 720 / 1.9, flip: -1080 / 1.9, seconds: 1.9, points: 11000, unlock: 700000, line: "Three back flips you hear in the next valley" },
    { name: "Summit Storm", way: "left", spin: -1440 / 2.1, flip: 1080 / 2.1, seconds: 2.1, points: 15000, unlock: 1100000, line: "Everything at once" },
];
export const unlocked = (career: number) => SPECIALS.filter(s => career >= s.unlock);
export const nextUnlock = (career: number) => SPECIALS.find(s => career < s.unlock);
export const specialFor = (career: number, way: Stick) => unlocked(career).filter(s => s.way === way).at(-1) ?? unlocked(career)[0];

// The first of each is what a still stick gives; reaching for the board with a real hand names it by where it lands.
const GRABS: Record<Gear, Record<Stick, string>> = {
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

const TIMES = ["", "", "Double ", "Triple ", "Quad ", "Quint "];
export function airName(spin: number, flip: number, grabs: readonly string[], special?: string, roll = 0): string {
    const turns = Math.round(Math.abs(spin) / 180) * 180, flips = Math.min(5, Math.round(Math.abs(flip) / 360)), rolls = Math.min(5, Math.round(Math.abs(roll) / 360));
    const parts: string[] = [];
    if (special) parts.push(special);
    else if (flips && turns >= 360) parts.push(`${TIMES[flips]}${flip > 0 ? "Front " : ""}Cork ${turns}`);
    else {
        if (flips) parts.push(`${TIMES[flips]}${flip > 0 ? "Frontflip" : "Backflip"}`);
        if (turns) parts.push(`${turns}`);
    }
    if (!special && rolls) parts.push(`${TIMES[rolls]}Barrel Roll`);
    parts.push(...grabs);
    return parts.join(" + ");
}
export function airPoints(spin: number, flip: number, air: number, grabbed: number, special?: Special, roll = 0): number {
    const half = Math.round(Math.abs(spin) / 180), flips = Math.round(Math.abs(flip) / 360), rolls = Math.round(Math.abs(roll) / 360);
    if (!half && !flips && !rolls && !grabbed && !special) return air > 1.2 ? Math.round(air * 80 / 10) * 10 : 0;
    const base = special ? special.points : 120 * half * (1 + .12 * Math.max(0, half - 1)) + 450 * flips * (1 + .35 * Math.max(0, flips - 1)) + 500 * rolls * (1 + .35 * Math.max(0, rolls - 1));
    return Math.round((base + (grabbed > 0 ? 200 : 0) + 350 * Math.min(3, grabbed) + 60 * Math.min(6, air) ** 1.4) / 10) * 10;
}
const REPEAT = [1, .7, .45, .25];
export const QUALITY = ["CRASH", "SKETCHY", "CLEAN", "PERFECT"] as const;
const QUALITY_PAY = [0, .5, 1, 1.3];
export const COMBO_SECONDS = 4.5;
export const TOP_COMBO = 10;
export const WORD = "ALPSPACE";

export interface Landed { name: string; points: number; quality: number; mult: number; boost: number; letter?: string; word?: boolean }

// One run's score. A trick joins the open combo; the combo banks when its time runs out or at once at the top multiplier.
// A crash loses the multiplier and keeps the plain points, so one fall never wipes out a whole run.
export class Scorer {
    score = 0;
    pot = 0;
    mult = 0;
    letters = 0;
    best = { name: "", points: 0 };
    longest = 0;
    kept = 0; // what the last crash left of its combo
    private until = 0;
    private seen = new Map<string, number>();

    open(now: number) { return this.mult > 0 && now < this.until; }
    left(now: number) { return this.open(now) ? (this.until - now) / COMBO_SECONDS : 0; }
    // held open while in the air or on a rail, as a long jump must not end a combo
    hold(now: number) { if (this.mult) this.until = Math.max(this.until, now + 2); }

    private add(name: string, points: number, quality: number, now: number, special: boolean): Landed {
        const times = this.seen.get(name) ?? 0;
        this.seen.set(name, times + 1);
        const pay = Math.round(points * QUALITY_PAY[quality] * REPEAT[Math.min(times, 3)] / 10) * 10;
        this.mult = Math.min(TOP_COMBO, this.mult + 1);
        this.longest = Math.max(this.longest, this.mult);
        this.pot += pay;
        this.until = now + COMBO_SECONDS;
        if (pay > this.best.points) this.best = { name, points: pay };
        const landed: Landed = { name, points: pay, quality, mult: this.mult, boost: Math.min(.3, .03 + pay / 10000) * (quality === 3 ? 1.15 : 1) };
        if (special && this.letters < WORD.length) {
            landed.letter = WORD[this.letters++];
            landed.word = this.letters === WORD.length;
        }
        return landed;
    }
    air(spin: number, flip: number, air: number, quality: number, grabs: readonly string[], grabbed: number, now: number, special?: Special, roll = 0): Landed | "crash" | null {
        if (quality === 0) return this.crash();
        const points = airPoints(spin, flip, air, grabbed, special, roll);
        if (!points) return null;
        return this.add(airName(spin, flip, grabs, special?.name, roll) || (air > 3 ? "Huge Air" : "Big Air"), points, quality, now, Boolean(special));
    }
    rail(seconds: number, spin: number, now: number): Landed | null {
        if (seconds < .35) return null;
        const side = Math.abs(((spin % 180) + 180) % 180 - 90) < 45;
        const name = (side ? "Boardslide" : "50-50") + (seconds > 3 ? " Marathon" : "");
        return this.add(name, Math.round((150 + 420 * seconds) / 10) * 10, 2, now, false);
    }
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
export const RACE_MEDALS = [165, 135, 115] as const; // seconds: the pace riders keep exactly these
export const EMBER_MEDALS = [125, 98, 84] as const;
export const TRICK_MEDALS = [20000, 100000, 250000] as const;
export const raceMedal = (seconds: number, times: readonly [number, number, number] = RACE_MEDALS): Medal => (seconds <= times[2] ? 3 : seconds <= times[1] ? 2 : seconds <= times[0] ? 1 : 0);
export const trickMedal = (score: number): Medal => (score >= TRICK_MEDALS[2] ? 3 : score >= TRICK_MEDALS[1] ? 2 : score >= TRICK_MEDALS[0] ? 1 : 0);

export interface Best { race: number; trick: number; bells: number[] }
export interface Progress extends Best { career: number; gear: number; learned: string[]; ember: Best; slope: number } // the first mountain's bests lie at the top, where they were before there was a second
export const FRESH: Progress = { career: 0, race: 0, trick: 0, bells: [], gear: 0, learned: [], ember: { race: 0, trick: 0, bells: [] }, slope: 0 };
// gear 0-3 boards, 4-7 skis; the design is gear % 4: Free, Trick, Gold, Race
export const DESIGNS = ["Glacier", "Yeti", "Phoenix", "Dragon"] as const;
export const DESIGN_NEEDS = ["", "A bronze medal in Tricks", "Gold in Race and Tricks", "A bronze medal in Race"] as const;
export function gearOpen(p: Progress, gear: number) { // medals count from any mountain
    const race = Math.max(raceMedal(p.race || 1e9), raceMedal(p.ember.race || 1e9, EMBER_MEDALS)), trick = Math.max(trickMedal(p.trick), trickMedal(p.ember.trick));
    return [true, trick > 0, race === 3 && trick === 3, race > 0][gear % 4];
}
export const kindOf = (gear: number): Gear => (gear > 3 ? "skis" : "board");

export function readProgress(raw: unknown): Progress {
    const r = (typeof raw === "object" && raw ? raw : {}) as Record<string, unknown>;
    const n = (v: unknown, hi: number) => (typeof v === "number" && Number.isFinite(v) && v > 0 ? Math.min(hi, v) : 0);
    const best = (o: Record<string, unknown>): Best => ({ race: n(o.race, 3600), trick: n(o.trick, 1e9), bells: Array.isArray(o.bells) ? [...new Set(o.bells.filter((b): b is number => Number.isInteger(b) && b >= 0 && b < 64))] : [] });
    const p: Progress = { career: n(r.career, 1e9), ...best(r), ember: best((typeof r.ember === "object" && r.ember ? r.ember : {}) as Record<string, unknown>), slope: n(r.slope, 1) === 1 ? 1 : 0, gear: Math.floor(n(r.gear, 7)), learned: Array.isArray(r.learned) ? r.learned.filter((s): s is string => typeof s === "string").slice(0, 16) : [] };
    if (!gearOpen(p, p.gear)) p.gear = 0;
    return p;
}
export const clock = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, "0")}`;
export const big = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, " ");
