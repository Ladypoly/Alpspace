// The big things riders set off on their way down: an avalanche, a volcano, a flying train. Ride through the ring of light beside the run and everyone on
// that mountain sees and hears it at the same moment. What happens stands in the mountain's own prefab and is played by its graph on "Act:go"
// (tools/ActBuild.cs); this only knows where the rings are, who went through one, and when it is ready again.
import abyss from "../../Assets/Alpspace/Abyss/acts.json" with { type: "json" };
import city from "../../Assets/Alpspace/City/acts.json" with { type: "json" };
import ember from "../../Assets/Alpspace/Ember/acts.json" with { type: "json" };
import rails from "../../Assets/Alpspace/Rails/acts.json" with { type: "json" };
import village from "../../Assets/Alpspace/Village/acts.json" with { type: "json" };
import wave from "../../Assets/Alpspace/Wave/acts.json" with { type: "json" };
import fair from "../../Assets/Alpspace/Fair/acts.json" with { type: "json" };
import dragon from "../../Assets/Alpspace/Dragon/acts.json" with { type: "json" };
import moon from "../../Assets/Alpspace/Moon/acts.json" with { type: "json" };
import type { Hit, Loose } from "./hazard.ts";
import type { P } from "./run.ts";
import type { SlopeId } from "./slopes.ts";

export interface Act { id: number; at: P; radius: number; word: string; sub: string; seconds: number; hits: readonly Hit[] } // hits: what it sets loose on the run (hazard.ts)
interface ActFile { acts: { at: number[]; radius: number; word: string; sub: string; seconds: number; hits?: Hit[] }[] }
export const REST = 25, POINTS = 1500, BOOST = .25; // seconds until it is ready again; what it pays
const TOGETHER = 2, TALL = 10, KNOWN = 20; // seconds in which a second rider earns it too; how high above the ring still counts; how soon others may set it off again, as clocks differ a little
// numbered by mountain (its index in main.ts, times ten): the graph on each knows its own number
const read = (index: number, f: ActFile): Act[] => f.acts.map((a, i) => ({ id: index * 10 + i, at: { x: a.at[0], y: a.at[1], z: a.at[2] }, radius: a.radius, word: a.word, sub: a.sub, seconds: a.seconds, hits: a.hits ?? [] }));
export const ACTS: Partial<Record<SlopeId, readonly Act[]>> = { village: read(0, village), ember: read(1, ember), city: read(3, city), rails: read(4, rails), wave: read(5, wave), abyss: read(6, abyss), fair: read(7, fair), dragon: read(8, dragon), moon: read(9, moon) };
const IDS = new Set(Object.values(ACTS).flat().map(a => a.id));

export interface ActCall { tag: "alp:act"; id: number }
export const readAct = (m: Record<string, unknown>): ActCall | null => (typeof m.id === "number" && IDS.has(m.id) ? { tag: "alp:act", id: m.id } : null);

// a rider covers three metres and more between two reports: what counts is the way between them
const GRACE = 4; // metres: passing close by the ring counts too
export function through(from: P, to: P, a: Act): boolean {
    const dx = to.x - from.x, dz = to.z - from.z, l = dx * dx + dz * dz, t = l ? Math.max(0, Math.min(1, ((a.at.x - from.x) * dx + (a.at.z - from.z) * dz) / l)) : 0;
    const y = from.y + (to.y - from.y) * t - a.at.y;
    return l < 60 * 60 && y > -3 && y < TALL && Math.hypot(from.x + dx * t - a.at.x, from.z + dz * t - a.at.z) < a.radius + GRACE; // further than that is no ride: they were carried
}

export function makeActs(w: { tell(message: string, value: number): unknown; shout(message: object): void; now(): number }) {
    const went = new Map<number, { at: number; mine: boolean; paid: boolean }>();
    const since = (id: number) => { const l = went.get(id); return l ? w.now() - l.at : Infinity; };
    function go(id: number, mine: boolean) { went.set(id, { at: w.now(), mine, paid: mine }); void w.tell("Act:go", id); }
    return {
        // the act this rider has just set off, for the reward
        moved(slope: SlopeId, from: P, to: P): Act | null {
            for (const a of ACTS[slope] ?? []) {
                if (!through(from, to, a)) continue;
                const ago = since(a.id), last = went.get(a.id);
                if (ago >= REST) { go(a.id, true); w.shout({ tag: "alp:act", id: a.id } satisfies ActCall); return a; }
                if (last && !last.paid && ago < TOGETHER) { last.paid = true; return a; } // side by side with whoever was first
            }
            return null;
        },
        // somebody else did. Nobody can make it go off more often than it is ready; the act, if it now does
        heard(id: number): Act | null { if (since(id) < KNOWN) return null; go(id, false); return Object.values(ACTS).flat().find(a => a.id === id) ?? null; },
        // what is loose on this mountain now
        loose(slope: SlopeId): Loose[] { return (ACTS[slope] ?? []).flatMap(a => { const s = since(a.id); return s < a.seconds && a.hits.length ? [{ id: a.id, since: s, hits: a.hits }] : []; }); },
    };
}
