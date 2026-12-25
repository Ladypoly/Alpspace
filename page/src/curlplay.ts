// The curling table: one button does it all, so it plays the same with a mouse, seated and with one hand.
// First press: the arrow swings, second: it holds and the power runs, third: the stone goes. The graph on the table moves things.
import type { Store } from "altspacevr-kit/sdk";
import { STONES, aimed, empty, last, lying, mayThrow, pack, score, stoneOf, thrown, unpack, type Game, type Spot } from "./curling.ts";

const PATH = "alp.curl", OVER = 9000, LEFT_ALONE = 90_000, AIMING = 15_000, COLUMN = 9;
export interface CurlWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    me(): string; isHost(): boolean; nameOf(uid: string): string; here(uid: string): boolean;
    say(text: string): void;
    tell(message: string, value: number | string): unknown;
    sound(which: "knock" | "slide" | "win" | "click" | "no", loud?: number): void;
    now?(): number;
}
// where a stone waits that has not been thrown: behind the starting spot, red on one side, blue on the other
export const rack = (i: number): Spot => [-.18 - .15 * (i & 1), (i < 4 ? -1 : 1) * (.13 + .125 * ((i & 3) >> 1))];

export async function wireCurling(w: CurlWiring) {
    const now = w.now ?? (() => performance.now());
    let g: Game = empty(), since = now(), step: "idle" | "aim" | "power" = "idle", stepAt = 0, aim = 0, rolling = 0, asked = false;
    const timers = new Set<ReturnType<typeof setTimeout>>();
    const later = (ms: number, run: () => void) => { const t = setTimeout(() => { timers.delete(t); run(); }, ms); timers.add(t); };
    const slide = (i: number, x: number, z: number, vx = 0, vz = 0, lasts = 0) => void w.tell(`Curl${i}:go`, [x, z, vx, vz, lasts].map(v => v.toFixed(4).padStart(COLUMN)).join("")); // where from, how fast, for how long: the graph cuts the text into columns
    const put = (i: number, p: Spot) => slide(i, p[0], p[1]);
    const show = (at: readonly (Spot | null)[]) => at.forEach((p, i) => put(i, p ?? rack(i)));
    function words(at: readonly (Spot | null)[]) {
        const [red, blue] = score(at), top = `<color=#FF5A4A>RED ${red}</color>  :  <color=#5AB4FF>${blue} BLUE</color>`, side = g.n % 2 ? "<color=#5AB4FF>Blue</color>" : "<color=#FF5A4A>Red</color>";
        const team = (g.n % 2 ? g.blue : g.red).filter(w.here), who = team.length ? w.nameOf(team[(g.n >> 1) % team.length]) : "";
        const line = step === "aim" ? "Press: hold the direction" : step === "power" ? "Press: let it slide!" : g.n >= STONES ? (red === blue ? "A DRAW!" : `${red > blue ? "RED" : "BLUE"} WINS!`)
            : !g.n ? "Press the table to throw" : `${side}: ${who || "anyone"}, stone ${(g.n >> 1) + 1} of ${STONES / 2}`;
        w.say(`${top}\n<size=58%>${line}</size>`);
    }
    function stop() { for (const t of timers) clearTimeout(t); timers.clear(); rolling = 0; }
    function quiet() { step = "idle"; void w.tell("Curl:aim", 0); }
    function take(next: Game, live: boolean) {
        const newShot = live && next.round === g.round && next.n === g.n + 1; stop(); if (step !== "idle") quiet();
        g = next; since = now(); const shot = last(g);
        if (!shot || !newShot) { show(lying(g)); words(lying(g)); return; }
        show(g.before); words(g.before); rolling = now() + shot.lasts * 1000; w.sound("slide", 1);
        for (const l of shot.legs) later(l.t * 1000, () => slide(l.stone, l.x, l.z, l.vx, l.vz, l.lasts));
        for (const k of shot.knocks) if (k.hard > .04) later(k.t * 1000, () => w.sound("knock", Math.min(1, .15 + k.hard)));
        later(shot.lasts * 1000 + 100, () => { rolling = 0; since = now(); show(shot.rest); words(shot.rest); if (g.n >= STONES) w.sound("win", 1); }); // everyone ends on the very same spots
    }
    const share = (next: Game) => { take(next, true); void w.store.share(PATH, pack(next), "Curling"); };
    w.store.watch(PATH, (raw, live) => { const next = unpack(raw); if (next && JSON.stringify(pack(next)) !== JSON.stringify(pack(g))) take(next, live); });
    take(unpack(await w.store.read(PATH, "Curling")) ?? empty(), false);
    return {
        press() {
            if (rolling || asked) return;
            if (step === "idle") {
                if (g.n >= STONES) { share(empty(g.round + 1)); return; }
                if (!mayThrow(g, w.me(), now() - since)) { w.sound("no"); return; }
                const i = stoneOf(g.n); put(i, [0, 0]); step = "aim"; stepAt = now(); w.sound("click"); void w.tell("Curl:aim", 1); words(lying(g)); return;
            }
            asked = true; setTimeout(() => { asked = false; }, 600); w.sound("click"); void w.tell("Curl:ask", step === "aim" ? 1 : 2); // the graph answers with what the arrow shows
        },
        hear(message: string) {
            const [what, raw] = message.split(":"), v = Number(raw) / 1000; if (!Number.isFinite(v)) return; asked = false;
            if (what === "aim" && step === "aim") { aim = Math.max(-1, Math.min(1, v)); step = "power"; stepAt = now(); void w.tell("Curl:aim", 2); words(lying(g)); }
            else if (what === "power" && step === "power") { quiet(); share(thrown(g, w.me(), aimed(aim, Math.max(0, Math.min(1, v))))); }
        },
        // twice a second or so
        tick() {
            const t = now();
            if (step !== "idle" && t - stepAt > AIMING) { quiet(); show(lying(g)); words(lying(g)); }
            if (!rolling && step === "idle" && w.isHost() && g.n && t - since > (g.n >= STONES ? OVER : LEFT_ALONE)) share(empty(g.round + 1));
        },
        game: () => g,
    };
}
