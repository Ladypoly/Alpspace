// The snowball fight on the hut's terrace. A ball is taken from a heap like anything else (a spawner), and thrown with the arm; without VR with the app's own grab
// key, or a click that throws it at what one looks at. The ball in the hand (BallGraph, tools/SnowBuild.cs) says from where and how fast, and every machine lets the same ball fly.
// What it hits is judged where it matters: each player's own machine knows whether they were hit; cans, hats and bells answer on every machine alike. So that everybody sees
// a hit at once, each machine also has a body standing where the others are (FOES, moved by the graph): a ball bursts on it, snow sticks to it, and who threw it reads HIT!
export interface FightPlan { heaps: number[][]; targets: { name: string; at: number[]; middle?: number[]; r: number; toy?: string }[] } // toy: a thing of the hut that answers, by its name in toys.ts
export const TAG = "alp:snow", BALLS = 10, REST = 3.5, PAUSE = .3, FASTEST = 36, WIDE = 40, POWER = .7, FOES = 9, QUIET = 6;
const READY = .3, SPLAT = 1.2, G = 9.81, STEP = 1000, MIDDLE = 50_000; // seconds after taking it in which a click is still the one that took it; millimetres
export interface FightWiring {
    plan: FightPlan;
    tell(message: string, value: number | string): unknown;
    shout(message: object): void;
    me(): string;
    others?(): string[]; // everybody else in the room
    name(uid: string): string;
    now(): number;
    free(): boolean; // in the hut and on foot
    on(): boolean; // wants to be thrown at
    say(text: string): void;
    buzz(amp: number, seconds: number, side?: number): void;
    took(): void;
    vr(): boolean;
    ring?(toy: string): void;
    cheer?(name: string): void; // the words over whoever this player has hit
}
// An arm in a headset throws without a weight in the hand and lets go early: a real swing gets as much again as it lacks, a ball that is only dropped stays a drop
export function strong(v: readonly number[]): number[] { const k = 1 + POWER * Math.min(1, Math.max(0, (Math.hypot(v[0], v[1], v[2]) - 2) / 3)); return v.map(a => a * k); }
// seven numbers for the graph, each six digits wide
export const pack = (ball: number, v: readonly number[]) => `${ball}${v.map(n => String(Math.round(n) + MIDDLE).padStart(6, "0")).join("")}`;
export function readThrow(m: Record<string, unknown>, heaps: readonly number[][]): number[] | null {
    const v = m.v; if (!Array.isArray(v) || v.length !== 6 || !v.every(n => typeof n === "number" && Number.isFinite(n) && Math.abs(n) < MIDDLE)) return null;
    return Math.hypot(v[3], v[4], v[5]) <= FASTEST * STEP && heaps.some(h => Math.hypot(h[0] - v[0] / STEP, h[2] - v[2] / STEP) < WIDE) ? v as number[] : null;
}
// Help with aiming, as every throwing game gives it: a throw that all but goes there is bent onto a head or a can. from, v: metres, metres a second; cone: degrees
// to the side within which it helps in full, none at twice that. A toss too weak to get there is left as weak as it is.
export function assist(from: readonly number[], v: readonly number[], marks: readonly (readonly number[])[], cone: number): number[] {
    const flat = Math.hypot(v[0], v[2]); let best = Infinity, out = [...v]; if (flat < 2.5) return out;
    for (const m of marks) {
        const x = m[0] - from[0], y = m[1] - from[1], z = m[2] - from[2], d = Math.hypot(x, z); if (d < 1.2 || d > WIDE) continue;
        const off = Math.abs(Math.atan2(v[0] * z - v[2] * x, v[0] * x + v[2] * z)) * 180 / Math.PI, score = off + d * .15; if (off > cone * 2 || score >= best) continue;
        const t = d / Math.min(Math.max(flat, 9), 26), to = [x / t, y / t + G * t / 2, z / t]; if (flat < d * .34 || Math.hypot(to[0], to[1], to[2]) > FASTEST - .5) continue;
        const k = Math.min(1, 2 - off / cone); best = score; out = v.map((a, i) => a + (to[i] - a) * k);
    }
    return best < Infinity || out[1] > -2 || flat < -out[1] ? out : [out[0], out[1] * .45, out[2]]; // a hand opened late sends it into the ground: half of that is forgiven
}
export function makeFight(w: FightWiring) {
    let next = 0, struck = -Infinity, seen = -Infinity, flown = -Infinity, foes: string[] = []; const held = new Map<number, number>(); // hand: since when
    const heads = new Map<number, { at: number[]; when: number }>();
    const owner: string[] = [], last = new Map<string, number>(), knocked = w.plan.targets.map(() => -Infinity), hits = new Map<string, number>();
    const HINT = "SNOWBALL FIGHT\n<size=70%>Grab one from the heap</size>";
    function board() { const top = [...hits].sort((a, b) => b[1] - a[1]).slice(0, 4); w.say(top.length ? `SNOWBALL FIGHT\n<size=80%>${top.map(([uid, n]) => `${w.name(uid)}  ${n}`).join("\n")}</size>` : HINT); }
    const count = (uid: string) => { hits.set(uid, (hits.get(uid) ?? 0) + 1); board(); };
    function drop() { if (!held.size) return; held.clear(); void w.tell("Fight:let", 2); }
    const shown = new Map<string, number>(); // when snow was last seen to burst on somebody
    function cheer(uid: string) { const i = foes.indexOf(uid); if (i < 0) return; w.cheer?.(w.name(uid)); void w.tell("Fight:cheer", i); w.buzz(.8, .15); }
    function fly(uid: string, v: readonly number[]) { look(); flown = w.now(); const n = next++ % BALLS; owner[n] = uid; void w.tell("Fight:fly", pack(n, v)); }
    function look() { // who else is there: told to the graph while a ball is in a hand or in the air, which answers where they stand
        if (w.now() - seen < .4) return; seen = w.now(); stand((w.others?.() ?? []).slice(0, FOES));
    }
    function stand(who: string[]) {
        const were = foes.length; foes = who;
        for (let i = 0; i < Math.max(were, foes.length); i++) void w.tell("Fight:foe", `${i}${foes[i] ?? ""}`);
    }
    const marks = () => [...[...heads.values()].filter(h => w.now() - h.when < 1.5).map(h => h.at), ...w.plan.targets.filter((_, i) => w.now() - knocked[i] > REST).map(t => t.middle ?? [t.at[0], t.at[1] + .08, t.at[2]])];
    board();
    return {
        /** the mouse button, for who plays without VR; the press that took the ball doesn't throw it */
        click() { const at = [...held.values()][0]; if (at !== undefined && !w.vr() && w.now() - at > READY) void w.tell("Fight:let", 1); },
        hear(text: string) {
            const [what, ...rest] = text.replace(/"/g, "").split(":"), n = rest.map(Number); if (n.some(v => !Number.isFinite(v))) return;
            if (what === "foe" && n.length === 4) { if (n[1] || n[2] || n[3]) heads.set(n[0], { at: [n[1] / STEP, n[2] / STEP - .15, n[3] / STEP], when: w.now() }); return; }
            if (what === "scoop") {
                held.set(n[0], w.now()); if (!w.free()) { drop(); return; } w.took(); void w.tell("Fight:ball", w.vr() ? 0 : 1); w.buzz(.3, .06, n[0]);
            } else if (what === "go" && n.length === 7) {
                const side = n[6]; if (!held.delete(side) || !w.free() || w.now() - (last.get(w.me()) ?? -Infinity) < PAUSE) return; last.set(w.me(), w.now());
                const v = assist(n.slice(0, 3).map(a => a / STEP), w.vr() ? strong(n.slice(3, 6).map(a => a / STEP)) : n.slice(3, 6).map(a => a / STEP), marks(), w.vr() ? 8 : 3), fast = Math.hypot(v[0], v[1], v[2]), most = Math.min(1, (FASTEST - .1) / Math.max(fast, .1)), out = [...n.slice(0, 3), ...v.map(a => Math.round(a * most * STEP))];
                if (!readThrow({ v: out }, w.plan.heaps)) return; // carried too far away
                w.buzz(Math.min(1, .25 + fast * .035), .06, side); w.shout({ tag: TAG, do: "throw", v: out }); fly(w.me(), out);
            } else if (what === "hit") {
                const uid = owner[n[0]]; if (!uid) return; let k = -1, best = .2;
                w.plan.targets.forEach((t, i) => { const d = Math.hypot(t.at[0] - n[1] / STEP, t.at[1] - n[2] / STEP, t.at[2] - n[3] / STEP) - t.r; if (d < best) { best = d; k = i; } });
                if (k >= 0 && w.now() - knocked[k] > REST) { knocked[k] = w.now(); const { toy } = w.plan.targets[k]; if (toy) w.ring?.(toy); else void w.tell("Fight:knock", k); count(uid); if (uid === w.me()) w.buzz(.4, .1); }
            } else if (what === "got") { // it has burst on somebody else, as far as this machine sees
                const uid = owner[n[0]], who = foes[n[1]]; if (!uid || !who || uid === who) return; shown.set(who, w.now()); if (uid === w.me()) cheer(who);
            } else if (what === "me") {
                const uid = owner[n[0]]; if (!uid || uid === w.me() || !w.on() || !w.free() || w.now() - struck < SPLAT) return;
                struck = w.now(); void w.tell("Snow:face", 1); w.buzz(1, .2); count(uid); w.shout({ tag: TAG, do: "splat", by: uid });
            }
        },
        heard(uid: string, m: Record<string, unknown>) {
            if (m.do === "splat") { if (typeof m.by === "string" && m.by !== uid && [...owner].includes(m.by) && w.now() - (last.get(`${uid} hit`) ?? -Infinity) > SPLAT * .8) { last.set(`${uid} hit`, w.now()); count(m.by); if (w.now() - (shown.get(uid) ?? -Infinity) > SPLAT * .8) { const i = foes.indexOf(uid); shown.set(uid, w.now()); if (i >= 0) void w.tell("Fight:struck", i); if (m.by === w.me()) cheer(uid); } } return; }
            const v = m.do === "throw" ? readThrow(m, w.plan.heaps) : null; if (!v || w.now() - (last.get(uid) ?? -Infinity) < PAUSE * .6) return; last.set(uid, w.now()); fly(uid, v);
        },
        tick() {
            if (foes.length && !held.size && w.now() - flown > QUIET) stand([]); // the fight is over: the graph need not ask for anybody
            else if (foes.length) { const here = w.others?.() ?? []; if (foes.some(u => !here.includes(u))) stand(here.slice(0, FOES)); } // somebody has left
            if (!held.size) return; if (!w.free()) drop(); else look(); },
        drop, holding: () => held.size > 0,
    };
}
