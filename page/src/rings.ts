// THE OLD PICK-UPS, in play as long as BOXES in game.ts is off or the scene has no boxes. To be deleted with their test once the boxes (items.ts) are in.
// Things to pick up on the way down: snowballs to throw at whoever rides ahead, a shield, a rocket, double points. Six rows of three, so the way through
// a row is a choice, and snowmen beside the run, so that a snowball has a target on an empty mountain too. Places: Assets/Alpspace/Ride/items.json
// (tools/SnowBuild.cs SnowPlan, in straight metres). Everybody takes their own: what one rider has picked up still hangs there for the next.
// The scene's graph (AL_Snow, tools/SnowBuild.cs) looks for a target, lets the ball fly on every machine and says where it came down; the page of
// whoever it was meant for judges the hit and nobody else's. Fair: only ever forwards, announced, jumped over, and never twice within four seconds.
import { SLOTS, type P } from "./run.ts";

export const NAMES = ["Ball", "Shield", "Rocket", "Double"] as const, COUNT = [6, 4, 4, 4] as const, ROWS = 6, MEN = 8, HAND = 3;
export const BACK = 8, MAN_BACK = 14, SAFE = 4, PAUSE = .45, DOUBLE = 12, HIT = .4, JUMPED = 90; // seconds, but: how much of the speed a hit takes, and from how many centimetres above the snow it flies through below
const REACH = 2.6, TOUCH = 1.7, TOLD = 2.5;
export interface Plan { rows: number[][][]; men: number[][] }
// one of each row is snowballs, in turn on the left, in the middle and on the right; the others take turns
export const kindAt = (row: number, across: number) => { const ball = row % 3; return across === ball ? 0 : 1 + (2 * row + (across > ball ? across - 1 : across)) % 3; };
export const readBall = (m: Record<string, unknown>) => { const n = (v: unknown, hi: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v < hi; return n(m.by, SLOTS) && n(m.to, SLOTS + MEN) && n(m.course, 32) && m.by !== m.to ? { by: m.by as number, to: m.to as number, course: m.course as number } : null; };

export interface ItemWiring {
    tell(message: string, value: number): unknown;
    shout(message: object): void;
    now(): number; // seconds
    place(name: string, at: P): unknown; // in straight metres of the course
    show(name: string, on: boolean): void;
    rider(slot: number): string | null; // who rides that board
    name(uid: string): string;
    pop(line: string, sub: string, seconds: number, rank: number): void;
    sound(name: "beep" | "trick1" | "miss"): void;
    buzz(amp: number, seconds: number): void;
    boost(v: number): void;
    slow(v: number): void;
    pay(name: string, points: number): void;
    double(until: number): void;
    button: string; // what the one button is called
}
interface Thing { name: string; kind: number; at: P; back: number; row: number }

export function makeRings(w: ItemWiring) {
    let on = false, slot = -1, course = -1, balls = 0, shield = false, safe = -Infinity, thrown = -Infinity, taught = false, aiming = -Infinity, lastRow = -1, tookAt = -Infinity;
    let things: Thing[] = [], men: Thing[] = []; const heardAt = new Map<number, number>();
    const hand = () => { for (let i = 0; i < HAND; i++) w.show(`HudBall${i}`, i < balls); };
    const guard = (yes: boolean) => { if (yes === shield) return; shield = yes; w.show("HudShield", yes); w.shout({ tag: "alp:guard", by: slot, on: yes }); };
    // passed on the way between two reports; how far off to the side, and how high above it. A rider is reported at the hip, .9 m above the snow
    function by(from: P, to: P, q: P, reach: number, over = 1.6) {
        const dx = to.x - from.x, dz = to.z - from.z, l = dx * dx + dz * dz; if (l > 60 * 60) return Infinity; // carried
        const t = l ? Math.max(0, Math.min(1, ((q.x - from.x) * dx + (q.z - from.z) * dz) / l)) : 0, y = from.y + (to.y - from.y) * t - q.y;
        const off = Math.hypot(from.x + dx * t - q.x, from.z + dz * t - q.z); return y > -2.2 && y < over && off < reach ? off : Infinity;
    }
    function take(t: Thing) {
        t.back = w.now() + BACK; w.show(t.name, false); void w.tell("Snow:pick", t.kind); w.buzz(.4, .1);
        if (t.kind === 0) { balls = HAND; hand(); w.pop("SNOWBALLS!", taught ? "" : `${w.button}: throw at whoever is ahead`, taught ? 1 : 2.4, 2); taught = true; }
        else if (t.kind === 1) { guard(true); w.pop("SHIELD!", "The next hit bounces off", 1.3, 2); }
        else if (t.kind === 2) { w.boost(1); w.pop("ROCKET!", "Boost filled to the top", 1.3, 2); }
        else { w.double(w.now() + DOUBLE); w.pop("DOUBLE POINTS!", `For ${DOUBLE} seconds`, 1.3, 2); }
    }
    function burst(m: Thing) { m.back = w.now() + MAN_BACK; w.show(m.name, false); }
    function stop() { if (slot >= 0) guard(false); on = false; balls = 0; hand(); w.show("HudShield", false); for (const t of [...things, ...men]) w.show(t.name, false); }
    COUNT.forEach((n, kind) => { for (let i = 0; i < n; i++) w.show(`Item${NAMES[kind]}${i}`, false); }); for (let i = 0; i < MEN; i++) w.show(`Man${i}`, false); hand(); w.show("HudShield", false);
    return {
        // everything back in its place for a fresh run
        line(plan: Plan | undefined, mine: number, where: number, wanted: boolean) {
            stop(); slot = mine; course = where; safe = thrown = aiming = tookAt = -Infinity; heardAt.clear(); on = wanted && Boolean(plan); if (!on || !plan) { things = []; men = []; return; }
            const used = [0, 0, 0, 0], p = ([x, y, z]: number[]): P => ({ x, y, z });
            things = plan.rows.slice(0, ROWS).flatMap((row, r) => row.map((at, c) => { const kind = kindAt(r, c); return { name: `Item${NAMES[kind]}${used[kind]++}`, kind, at: p(at), back: 0, row: r }; }));
            men = plan.men.map((at, i) => ({ name: `Man${i}`, kind: -1, at: p(at), back: 0, row: -1 }));
            for (const t of [...things, ...men]) { void w.place(t.name, t.at); w.show(t.name, true); }
        },
        stop,
        moved(from: P, to: P) {
            if (!on) return;
            // of a row only one: the nearest
            let got: Thing | null = null, best = Infinity; for (const t of things) { const off = t.back ? Infinity : by(from, to, t.at, REACH); if (off < best) { best = off; got = t; } }
            if (got && !(got.row === lastRow && w.now() - tookAt < 2)) { lastRow = got.row; tookAt = w.now(); take(got); }
            men.forEach((m, i) => { if (m.back || by(from, to, m.at, TOUCH, 2.3) === Infinity) return; burst(m); void w.tell("Snow:burst", i); w.pay("Snowman", 200); w.buzz(.5, .1); });
        },
        // what is in the slot, by its kind; null: nothing
        holding: (): number | null => (on && balls ? 0 : null),
        // the one button. True: something was there to use. Is there anybody ahead? The graph knows where they all are
        use(): boolean {
            if (!on || !balls) return false; if (w.now() - thrown < PAUSE || w.now() - aiming < .3) return true;
            let mask = 0; men.forEach((m, i) => { if (!m.back) mask += 2 ** i; }); // riders the graph finds by itself: only their boards are switched on
            aiming = w.now(); void w.tell("Snow:mask", mask); void w.tell("Snow:aim", slot); return true;
        },
        hear(text: string) {
            const [what, ...rest] = text.replace(/"/g, "").split(":"), n = rest.map(Number); if (!on || n.some(v => !Number.isFinite(v))) return;
            if (what === "aim") {
                aiming = -Infinity; if (n[0] < 0) { w.sound("miss"); w.pop("NOBODY IN REACH", "", .9, 1); return; } if (!balls) return;
                balls--; hand(); thrown = w.now(); w.buzz(.35, .06); w.shout({ tag: "alp:ball", by: slot, to: n[0], course }); void w.tell("Snow:fly", slot * 100 + n[0]);
            } else if (what === "land") {
                const [from, to, high] = n;
                if (to >= SLOTS) { const m = men[to - SLOTS]; if (!m || m.back) return; burst(m); if (from === slot) { w.pay("Snowman", 300); w.boost(.1); w.pop("SNOWMAN!", "+300", 1.1, 2); } return; }
                if (to !== slot || w.now() < safe) return;
                const how = high > JUMPED ? 1 : shield ? 2 : 0, who = w.name(w.rider(from) ?? ""); safe = w.now() + (how === 1 ? 1 : SAFE);
                if (how === 1) { w.pay("Dodge", 300); w.boost(.06); w.sound("trick1"); w.pop("DODGED!", "+300", 1.1, 3); }
                else if (how === 2) { guard(false); void w.tell("Snow:pop", slot); w.pop("SHIELD!", `${who} got nothing`, 1.2, 3); }
                else { w.slow(HIT); void w.tell("Snow:face", 1); w.buzz(1, .25); w.pop("SPLAT!", who, 1.3, 3); }
                w.shout({ tag: "alp:struck", by: from, how });
            }
        },
        // somebody else threw. Believed only from the one who rides that board, on this mountain, and not faster than a hand can throw
        ball(uid: string, m: Record<string, unknown>) {
            const b = readBall(m); if (!b || !on || b.course !== course || w.rider(b.by) !== uid || w.now() - (heardAt.get(b.by) ?? -Infinity) < PAUSE * .6) return;
            heardAt.set(b.by, w.now()); void w.tell("Snow:fly", b.by * 100 + b.to);
            if (b.to === slot && w.now() > safe) { w.sound("beep"); w.buzz(.5, .15); w.pop("SNOWBALL!", "Jump!", .9, 3); }
        },
        struck(uid: string, m: Record<string, unknown>) {
            if (!on || m.by !== slot || w.now() - thrown > TOLD || ![0, 1, 2].includes(m.how as number)) return; const who = w.name(uid);
            if (m.how === 0) { w.pay("Bullseye", 500); w.boost(.12); w.sound("trick1"); w.pop(`HIT ${who.toUpperCase()}!`, "+500", 1.4, 3); } else w.pop(m.how === 1 ? `${who} jumped it` : `${who} has a shield`, "", 1.2, 2);
        },
        guarded(uid: string, m: Record<string, unknown>) { const i = m.by; if (typeof i === "number" && Number.isInteger(i) && i >= 0 && i < SLOTS && i !== slot && w.rider(i) === uid) void w.tell("Snow:shield", i * 10 + (m.on === true ? 1 : 0)); },
        // does the shield take this one? It is gone then
        block() { if (!on || !shield) return false; guard(false); safe = w.now() + 1; void w.tell("Snow:pop", slot); w.pop("SHIELD!", "Nothing happened", 1.2, 3); return true; },
        tick() { if (!on) return; const now = w.now(); for (const t of [...things, ...men]) if (t.back && now > t.back) { t.back = 0; w.show(t.name, true); } },
        item(_uid: string, _m: Record<string, unknown>) {}, give(_kind: number) {}, // the boxes' own (items.ts)
        balls: () => balls, shielded: () => shield,
    };
}
