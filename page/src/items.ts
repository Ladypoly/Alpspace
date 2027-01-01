// Mystery boxes on the way down. Ride through one: icons roll through the slot for a second, one stays, and the one button uses it; whom it goes for is found by itself.
// Rows of three all the way down, and snowmen beside the run, so that a snowball has a target on an empty mountain too. Places: Assets/Alpspace/Ride/items.json
// (tools/SnowBuild.cs SnowPlan, in straight metres). Everybody opens their own: a box one rider has broken still hangs there for the next.
// The scene's graph (AL_Snow, tools/SnowBuild.cs) looks for a target, lets things fly on every machine and says where they came down; the page of
// whoever it was meant for judges the hit and nobody else's. Fair: announced, to be dodged, never twice within four seconds, and the luck is with those behind.
import { SLOTS, type P } from "./run.ts";

export const KINDS = ["Ball", "Shield", "Rocket", "Double", "Big", "Flurry", "Patch", "Tow", "Kite"] as const;
export const BALL = 0, SHIELD = 1, ROCKET = 2, DOUBLES = 3, BIG = 4, FLURRY = 5, PATCH = 6, TOW = 7, KITE = 8;
export const OPEN = 4, MEN = 8, HAND = 3, PATCHES = 6; // rows of boxes that stand in the scene at once, snowmen, snowballs in one box, patches of ice on the mountain
export const MAN_BACK = 14, SAFE = 4, PAUSE = .45, DOUBLE = 12, ROLL = 1, JUMPED = 90, WIDE = 190; // seconds, but: from how many centimetres above the snow a ball flies through below, and how far beside a rider the big one still takes them along
export const HIT = .4, BIG_HIT = .5, FLURRY_HIT = .12, SLIP = .3; // how much of the speed goes
export const TOP = 37, ROCKET_FOR = 2.2, TOW_FOR = 3, KITE_FOR = 6, TOW_REACH = 120, PATCH_FOR = 20, WARNED = 1.3, KITE_GAP = 100, SPARE = .12; // m/s (above 0 the ride graph pushes as hard as a boost and a little more when slow), seconds, metres; how much boost a box is worth when the slot is taken
const REACH = 1.9, TOUCH = 1.7, TRADE = 4, TOLD = 2.5, BIG_TOLD = 6, PASSED = 25, EVERY = 1.5;
const SAYS: readonly (readonly [string, string])[] = [
    ["SNOWBALLS!", "throw at whoever is ahead"], ["SHIELD!", "the next hit bounces off"], ["ROCKET!", "off you go"], ["DOUBLE POINTS!", `for ${DOUBLE} seconds`], ["BIG SNOWBALL!", "it rolls after whoever is ahead"],
    ["FLURRY!", "snow on the goggles of all ahead"], ["ICE PATCH!", "drop it behind you"], ["TOW ROPE!", "pulls you to the one ahead"], ["STORM KITE!", "it carries you up, nothing hits you"]];
export interface Plan { rows: number[][][]; men: number[][] }
export interface Standing { place: number; of: number; gap: number; race: boolean } // place from 1, metres to the first, does the clock count

// How likely each kind is: for whoever leads, for the middle, for whoever is far behind; and alone on the mountain
const LUCK = [[3, 4, 0, 0, 0, 0, 4, 0, 0], [3, 2, 3, 0, 2, 1, 1, 2, 0], [1, 1, 3, 0, 3, 2, 0, 3, 3]], ALONE = [3, 1, 3, 0, 2, 0, 0, 0, 1];
// half the place, half the metres: second of two and close behind is no emergency
export const need = (s: Standing) => (s.of < 2 ? 0 : .5 * (s.place - 1) / (s.of - 1) + .5 * Math.min(1, Math.max(0, s.gap) / 250));
export function chances(s: Standing, last = -1): number[] {
    const t = need(s) * 2, i = Math.min(1, Math.floor(t)), all = s.of < 2 ? [...ALONE] : LUCK[i].map((v, k) => v + (LUCK[i + 1][k] - v) * (t - i));
    if (!s.race) all[DOUBLES] = 3; if (s.of > 1 && s.gap < KITE_GAP) all[KITE] = 0; if (last >= 0) all[last] = 0; return all; // never the same twice running
}
export function draw(s: Standing, last: number, r: number): number { const c = chances(s, last); let left = r * c.reduce((a, b) => a + b, 0); for (let k = 0; k < c.length; k++) { left -= c[k]; if (c[k] > 0 && left < 0) return k; } return BALL; }

const int = (v: unknown, hi: number): v is number => typeof v === "number" && Number.isInteger(v) && v >= 0 && v < hi;
export const readBall = (m: Record<string, unknown>) => (int(m.by, SLOTS) && int(m.to, SLOTS + MEN) && int(m.course, 32) && m.by !== m.to ? { by: m.by, to: m.to, course: m.course, big: m.big === true } : null);
// what else riders tell each other: a flurry, a patch and where, a rope and to whom, a kite
export function readItem(m: Record<string, unknown>): { by: number; what: number; course: number; to: number; at: P } | null {
    if (!int(m.by, SLOTS) || !int(m.course, 32) || ![FLURRY, PATCH, TOW, KITE].includes(m.what as number)) return null;
    const at = Array.isArray(m.at) && m.at.length === 3 && m.at.every(v => typeof v === "number" && Math.abs(v) < 20_000) ? m.at as number[] : null;
    if ((m.what === PATCH && !at) || (m.what === TOW && (!int(m.to, SLOTS) || m.to === m.by))) return null;
    return { by: m.by, what: m.what as number, course: m.course, to: m.what === TOW ? m.to as number : -1, at: { x: at?.[0] ?? 0, y: at?.[1] ?? 0, z: at?.[2] ?? 0 } };
}

export interface ItemWiring {
    tell(message: string, value: number): unknown;
    shout(message: object): void;
    now(): number; // seconds
    random(): number;
    place(name: string, at: P): unknown; // in straight metres of the course
    show(name: string, on: boolean): void;
    label(text: string): void; // beside the slot: the button
    rider(slot: number): string | null; // who rides that board
    name(uid: string): string;
    standing(): Standing;
    gap(uid: string): number | null; // how many metres further down than me that rider is; null: not in my group
    ahead(reach: number): number | null; // the board of the next one ahead, no further than that
    ducking(): boolean;
    pop(line: string, sub: string, seconds: number, rank: number): void;
    sound(name: "beep" | "trick1" | "miss" | "click" | "boost" | "special"): void;
    buzz(amp: number, seconds: number): void;
    boost(v: number): void;
    pull(speed: number): void; // drawn along up to that speed, 0: no more
    slow(v: number): void;
    slip(): void; // ice under the board for a moment
    pay(name: string, points: number): void;
    double(until: number): void;
    readonly button: string; // what the one button is called
}
interface Thing { name: string; at: P; back: number }
interface Ice { at: P; ends: number; by: number }

export function makeItems(w: ItemWiring) {
    let on = false, slot = -1, course = -1, item = -1, last = -1, balls = 0, shield = false, safe = -Infinity, thrown = -Infinity, threw = BALL, aiming = -Infinity, first = 0, rolling = 0, shown = -1, pullEnds = 0, kiteEnds = -Infinity, flurryAt = 0, flurryBy = "", missed = -Infinity;
    let rows: number[][][] = [], broken = new Set<number>(), men: Thing[] = [], here: P | null = null; const taught = new Set<number>(), heardAt = new Map<number, number>(), ice: (Ice | null)[] = Array(PATCHES).fill(null);
    const icon = (k: number) => { if (k === shown) return; if (shown >= 0) w.show(`HudItem${shown}`, false); shown = k; if (k >= 0) w.show(`HudItem${k}`, true); };
    const hand = () => { for (let i = 0; i < HAND; i++) w.show(`HudBall${i}`, item === BALL && !rolling && i < balls); };
    const guard = (yes: boolean) => { if (yes === shield) return; shield = yes; w.show("HudShield", yes); w.shout({ tag: "alp:guard", by: slot, on: yes }); };
    const empty = () => { item = -1; balls = 0; icon(-1); hand(); w.label(""); };
    const pull = (speed: number, seconds: number) => { pullEnds = w.now() + seconds; w.pull(speed); };
    const flying = () => w.now() < kiteEnds;
    const box = (row: number, c: number) => `Box${(row % OPEN) * 3 + c}`, p = ([x, y, z]: number[]): P => ({ x, y, z });
    // passed on the way between two reports; how far off to the side, and how high above it. A rider is reported at the hip, .9 m above the snow
    function by(from: P, to: P, q: P, reach: number, over = 1.6) {
        const dx = to.x - from.x, dz = to.z - from.z, l = dx * dx + dz * dz; if (l > 60 * 60) return Infinity; // carried
        const t = l ? Math.max(0, Math.min(1, ((q.x - from.x) * dx + (q.z - from.z) * dz) / l)) : 0, y = from.y + (to.y - from.y) * t - q.y;
        const off = Math.hypot(from.x + dx * t - q.x, from.z + dz * t - q.z); return y > -2.2 && y < over && off < reach ? off : Infinity;
    }
    function open(row: number) { rows[row]?.forEach((at, c) => { void w.place(box(row, c), p(at)); w.show(box(row, c), true); }); }
    function take(row: number, c: number) {
        broken.add(row); w.show(box(row, c), false); void w.tell("Snow:pick", (row % OPEN) * 3 + c + 1); w.buzz(.4, .1);
        if (item >= 0) { w.boost(SPARE); w.pop("BOOST!", "Your slot is full", 1, 1); return; } // what somebody saves up is never lost, and no box is for nothing
        item = draw(w.standing(), last, w.random()); last = item; rolling = w.now() + ROLL;
    }
    function ready() { rolling = 0; icon(item); balls = item === BALL ? HAND : 0; hand(); w.label(w.button); w.sound("trick1"); w.buzz(.3, .08); const [line, sub] = SAYS[item]; w.pop(line, `${w.button}: ${sub}`, taught.has(item) ? 1.2 : 2.6, 2); taught.add(item); }
    function burst(m: Thing) { m.back = w.now() + MAN_BACK; w.show(m.name, false); }
    // does it get through to me? One rule for everything that is thrown, laid or blown
    function struck(who: string): boolean {
        if (w.now() < safe || flying()) return false; safe = w.now() + SAFE; if (!shield) return true;
        guard(false); void w.tell("Snow:pop", slot); w.pop("SHIELD!", `${who} got nothing`, 1.2, 3); return false;
    }
    function lay(at: P, from: number) { let i = ice.findIndex(q => !q); if (i < 0) i = ice.reduce((a, q, k) => (q!.ends < ice[a]!.ends ? k : a), 0); ice[i] = { at, ends: w.now() + PATCH_FOR, by: from }; void w.place(`Patch${i}`, at); w.show(`Patch${i}`, true); void w.tell("Snow:lay", i); }
    function melt(i: number) { if (!ice[i]) return; ice[i] = null; w.show(`Patch${i}`, false); }
    function stop() {
        if (slot >= 0) guard(false); if (pullEnds) { pullEnds = 0; w.pull(0); } on = false; rolling = flurryAt = 0; kiteEnds = -Infinity; empty(); w.show("HudShield", false);
        for (let i = 0; i < OPEN * 3; i++) w.show(`Box${i}`, false); for (let i = 0; i < MEN; i++) w.show(`Man${i}`, false); for (let i = 0; i < PATCHES; i++) { ice[i] = null; w.show(`Patch${i}`, false); }
    }
    KINDS.forEach((_, i) => w.show(`HudItem${i}`, false)); stop();
    const say = (what: number, more: object = {}) => w.shout({ tag: "alp:item", by: slot, what, course, ...more });
    function aim() {
        if (w.now() - thrown < PAUSE || w.now() - aiming < .3) return;
        let mask = 0; men.forEach((m, i) => { if (!m.back) mask += 2 ** i; }); // riders the graph finds by itself: only their boards are switched on
        aiming = w.now(); void w.tell("Snow:mask", mask); void w.tell("Snow:aim", slot);
    }
    function rocket() { empty(); pull(TOP, ROCKET_FOR); w.sound("boost"); w.buzz(.8, .3); }
    return {
        // everything back in its place for a fresh run
        line(plan: Plan | undefined, mine: number, where: number, wanted: boolean) {
            stop(); slot = mine; course = where; last = -1; first = 0; here = null; safe = thrown = aiming = missed = -Infinity; broken = new Set(); heardAt.clear(); on = wanted && Boolean(plan); if (!on || !plan) { rows = []; men = []; return; }
            rows = plan.rows; for (let r = 0; r < OPEN; r++) open(r);
            men = plan.men.map((at, i) => ({ name: `Man${i}`, at: p(at), back: 0 })); for (const t of men) { void w.place(t.name, t.at); w.show(t.name, true); }
        },
        stop,
        moved(from: P, to: P) {
            if (!on) return; here = to;
            for (let r = first; r < Math.min(rows.length, first + OPEN); r++) { if (broken.has(r)) continue; let got = -1, best = REACH; rows[r].forEach((at, c) => { const off = by(from, to, p(at), REACH); if (off < best) { best = off; got = c; } }); if (got >= 0) take(r, got); } // of a row only one: the nearest
            while (first < rows.length && to.z > rows[first][1][2] + PASSED) { for (let c = 0; c < 3; c++) w.show(box(first, c), false); open(first + OPEN); first++; } // the boxes behind me are the next ones ahead
            men.forEach((m, i) => { if (m.back || by(from, to, m.at, TOUCH, 2.3) === Infinity) return; burst(m); void w.tell("Snow:burst", i); w.pay("Snowman", 200); w.buzz(.5, .1); });
            ice.forEach((q, i) => { if (!q || q.by === slot || by(from, to, q.at, 1.5, 1.5) === Infinity) return; const who = w.name(w.rider(q.by) ?? ""); melt(i); if (!struck(who)) return; w.slow(SLIP); w.slip(); w.buzz(1, .25); w.sound("miss"); w.pop("SLIPPERY!", who, 1.3, 3); });
        },
        // what is in the slot, by its kind; null: nothing, or still rolling
        holding: (): number | null => (on && item >= 0 && !rolling ? item : null),
        relabel() { if (on && item >= 0 && !rolling) w.label(w.button); }, // the button has another name now
        // the one button. True: there was something to use
        use(): boolean {
            if (!on || item < 0) return false; if (rolling) return true;
            if (item === BALL || item === BIG) aim();
            else if (item === SHIELD) { if (shield) { w.pop("SHIELD IS UP", "Keep this one", 1, 1); return true; } empty(); guard(true); w.sound("click"); }
            else if (item === ROCKET) rocket();
            else if (item === DOUBLES) { empty(); w.double(w.now() + DOUBLE); w.sound("special"); w.pop("DOUBLE POINTS!", `For ${DOUBLE} seconds`, 1.3, 2); }
            else if (item === FLURRY) { empty(); say(FLURRY); w.sound("special"); w.buzz(.5, .15); w.pop("FLURRY!", "Off it goes", 1, 2); }
            else if (item === PATCH) { if (!here) return true; const at = { x: here.x, y: here.y - .9, z: here.z - 3 }; empty(); lay(at, slot); say(PATCH, { at: [at.x, at.y, at.z].map(v => Math.round(v * 10) / 10) }); w.sound("click"); }
            else if (item === TOW) { const to = w.ahead(TOW_REACH); if (to === null) { w.pop("ROCKET!", "Nobody near enough for the rope", 1.2, 2); rocket(); return true; } empty(); say(TOW, { to }); void w.tell("Snow:rope", slot * 100 + to); pull(TOP, TOW_FOR); w.sound("boost"); w.buzz(.6, .2); }
            else { empty(); kiteEnds = w.now() + KITE_FOR; say(KITE); void w.tell("Snow:kite", slot); pull(TOP, KITE_FOR); w.sound("special"); w.buzz(.8, .3); }
            return true;
        },
        hear(text: string) {
            const [what, ...rest] = text.replace(/"/g, "").split(":"), n = rest.map(Number); if (!on || n.some(v => !Number.isFinite(v))) return;
            if (what === "aim") {
                aiming = -Infinity; if (rolling || (item !== BALL && item !== BIG)) return;
                if (n[0] < 0) { // nobody to throw at must not block the slot for the rest of the way: the second press trades it in
                    if (w.now() - missed < TRADE) { missed = -Infinity; empty(); w.boost(SPARE); w.sound("boost"); w.pop("BOOST!", "Traded in", 1.1, 2); return; }
                    missed = w.now(); w.sound("miss"); w.pop("NOBODY IN REACH", `${w.button} again: trade it for boost`, 1.6, 2); return;
                }
                const big = item === BIG; threw = item; thrown = w.now(); w.buzz(.35, .06); w.shout({ tag: "alp:ball", by: slot, to: n[0], course, ...(big ? { big } : {}) }); void w.tell(big ? "Snow:big" : "Snow:fly", slot * 100 + n[0]);
                if (big || --balls < 1) empty(); else hand();
            } else if (what === "land" || what === "roll") { // the big one also says how far beside its aim the rider was, in centimetres
                const [from, to, high, off = 0] = n, big = what === "roll";
                if (to >= SLOTS) { const m = men[to - SLOTS]; if (!m || m.back) return; burst(m); if (from === slot) { w.pay("Snowman", 300); w.boost(.1); w.pop("SNOWMAN!", "+300", 1.1, 2); } return; }
                if (to !== slot || w.now() < safe || flying()) return;
                const away = high > JUMPED || off > WIDE, who = w.name(w.rider(from) ?? "");
                if (away) { safe = w.now() + 1; w.pay("Dodge", 300); w.boost(.06); w.sound("trick1"); w.pop("DODGED!", "+300", 1.1, 3); w.shout({ tag: "alp:struck", by: from, how: 1 }); return; }
                const hit = struck(who); if (hit) { w.slow(big ? BIG_HIT : HIT); void w.tell("Snow:face", 1); w.buzz(1, .25); w.pop("SPLAT!", who, 1.3, 3); }
                w.shout({ tag: "alp:struck", by: from, how: hit ? 0 : 2 });
            }
        },
        // somebody else threw. Believed only from the one who rides that board, on this mountain, and not faster than a hand can throw
        ball(uid: string, m: Record<string, unknown>) {
            const b = readBall(m); if (!b || !on || b.course !== course || w.rider(b.by) !== uid || w.now() - (heardAt.get(b.by) ?? -Infinity) < PAUSE * .6) return;
            heardAt.set(b.by, w.now()); void w.tell(b.big ? "Snow:big" : "Snow:fly", b.by * 100 + b.to);
            if (b.to === slot && w.now() > safe && !flying()) { w.sound("beep"); w.buzz(.5, .15); w.pop(b.big ? "BIG SNOWBALL!" : "SNOWBALL!", b.big ? "Steer aside or jump!" : "Jump!", b.big ? 1.8 : .9, 3); }
        },
        // or used something else
        item(uid: string, m: Record<string, unknown>) {
            const q = readItem(m), key = 100 + (q?.by ?? 0); if (!q || !on || q.course !== course || q.by === slot || w.rider(q.by) !== uid || w.now() - (heardAt.get(key) ?? -Infinity) < EVERY) return; const gap = w.gap(uid); heardAt.set(key, w.now());
            if (q.what === TOW) void w.tell("Snow:rope", q.by * 100 + q.to); else if (q.what === KITE) void w.tell("Snow:kite", q.by);
            else if (q.what === PATCH) { if (gap === null || !here || Math.abs(q.at.z - here.z - gap) < 90) lay(q.at, q.by); } // where they ride, not anywhere on the mountain
            else if (gap !== null && gap < 0 && w.now() > safe && !flying() && !flurryAt) { flurryAt = w.now() + WARNED; flurryBy = w.name(uid); w.sound("beep"); w.buzz(.4, .12); w.pop("FLURRY COMING!", "Push forward and duck", WARNED, 3); }
        },
        struck(uid: string, m: Record<string, unknown>) {
            if (!on || m.by !== slot || w.now() - thrown > (threw === BIG ? BIG_TOLD : TOLD) || ![0, 1, 2].includes(m.how as number)) return; const who = w.name(uid);
            if (m.how === 0) { w.pay("Bullseye", 500); w.boost(.12); w.sound("trick1"); w.pop(`HIT ${who.toUpperCase()}!`, "+500", 1.4, 3); } else w.pop(m.how === 1 ? `${who} dodged it` : `${who} has a shield`, "", 1.2, 2);
        },
        guarded(uid: string, m: Record<string, unknown>) { const i = m.by; if (int(i, SLOTS) && i !== slot && w.rider(i) === uid) void w.tell("Snow:shield", i * 10 + (m.on === true ? 1 : 0)); },
        // does the shield take this one? It is gone then. Under the kite nothing gets through
        block() { if (!on) return false; if (flying()) return true; if (!shield) return false; guard(false); safe = w.now() + 1; void w.tell("Snow:pop", slot); w.pop("SHIELD!", "Nothing happened", 1.2, 3); return true; },
        // ten times a second: the roll, slower and slower, and whatever has run its time
        tick() {
            if (!on) return; const now = w.now();
            if (rolling) { if (now >= rolling) ready(); else { const left = (rolling - now) / ROLL, k = Math.floor((1 - left * left) * 11) % KINDS.length; if (k !== shown) { icon(k); w.sound("click"); } } }
            if (pullEnds && now > pullEnds) { pullEnds = 0; w.pull(0); }
            if (flurryAt && now > flurryAt) { flurryAt = 0; if (w.ducking()) { w.pay("Dodge", 300); w.sound("trick1"); w.pop("DUCKED!", "+300", 1.1, 3); } else if (struck(flurryBy)) { w.slow(FLURRY_HIT); void w.tell("Snow:flurry", 1); w.buzz(.6, .2); w.pop("FLURRY!", flurryBy, 1.2, 3); } }
            ice.forEach((q, i) => { if (q && now > q.ends) melt(i); }); for (const t of men) if (t.back && now > t.back) { t.back = 0; w.show(t.name, true); }
        },
        give(kind: number) { if (!on) return; item = kind; ready(); }, // tests
        balls: () => balls, shielded: () => shield,
    };
}
