// The song of a race or a tricks run: one for the whole group, and for everybody at the same place. It is known from the group's name alone, so nobody has to be told. It loads while the gondola still flies,
// waits silent, and begins with GO: the last seconds before it are quiet but for the beeps, and the first beat is the start. One song later the next one begins at a moment everybody can work out as well.
// The deck's graph does the timing (tools/HutPlay.cs, RideDeck). Where that deck, the stream or the room's clock is missing, or the stream gives up, the jukebox plays its own song of the mode, as it always did.
import { forMode, type Song, SONGS, urlOf } from "./songs.ts";
import { type Together, wrap } from "./together.ts";

export interface Deck { start(url: string): Promise<void>; stop(): Promise<void>; state(): Promise<string>; fade(gain: number, seconds: number): Promise<void>; volume(value: number): Promise<unknown> | unknown }
export const PAUSE = 4000, LATE = 20_000; // ms between two songs, in which the next one loads; how long after its moment a song may still be loading
export interface Riding { trip: { id: string; mode: number } | null; phase: string; at: number | null /* the room's clock at GO */; gliding: boolean }
/** the same number on every page */
export const pick = (id: string) => { let h = 5381; for (let i = 0; i < id.length; i++) h = (h * 33 + id.charCodeAt(i)) % 1_000_003; return h; };

export function makeRideSong(w: { deck: Promise<Deck | null>; tell(message: string, value: number): unknown; clock: Pick<Together, "until">; volume(): number; songs?: readonly Song[]; warn?(text: string): void }) {
    const songs = w.songs ?? SONGS; let deck: Deck | null = null, id = "", mode = 0, turn = 0, song: Song | null = null, at: number | null = null, sent: number | null = null, loud = -1, lost = false, looked = false, over = false, serial = 0, phase = "hut", gliding = false;
    void w.deck.then(d => { deck = d; }, () => undefined);
    const fail = (why: unknown) => { if (lost) return; lost = true; w.warn?.(`Alpspace: the song of the ride: ${String(why)}`); void quiet(0); };
    async function quiet(seconds: number) { const mine = ++serial, d = deck; if (!d) return; try { if (seconds) await d.fade(0, seconds); if (mine !== serial) return; await d.stop(); void w.tell("RideDeck:hold", 0); } catch { /* it is silent anyway */ } }
    async function load() {
        const mine = ++serial, d = deck, next = song = forMode(mode, songs, pick(id) + turn); if (!d || !next?.file) { lost = true; return; }
        try { await d.stop(); if (mine !== serial) return; sent = null; await w.tell("RideDeck:hold", 1); void d.fade(1, 0).catch(fail); loud = -1; await d.start(urlOf(next.file)); } catch (e) { if (mine === serial) fail(e); }
    }
    return {
        tick(r: Riding) {
            phase = r.phase; gliding = r.gliding; const on = Boolean(r.trip && r.trip.mode !== 2 && ["boarding", "count", "ride", "done", "watch"].includes(phase) && w.volume() > 0);
            if (!on) { if (id) { id = ""; song = null; if (!lost) void quiet(.8); } return; }
            if (!deck) return; if (r.trip!.id !== id) { id = r.trip!.id; mode = r.trip!.mode; turn = 0; at = null; lost = over = false; void load(); }
            if (lost) return; if (phase === "count") at = r.at; else if (at === null && phase === "ride") { fail("no common moment to start at"); return; }
            if (at !== sent) void w.tell("RideDeck:at", (sent = at) === null ? -1 : at! / 1000);
            if (w.volume() !== loud) void deck.volume(loud = w.volume());
            const since = at === null ? null : w.clock.until(at); if (since === null || phase === "count" || !song?.seconds) return;
            if (-since > song.seconds * 1000) { at = wrap(at! + song.seconds * 1000 + PAUSE); turn++; over = false; void load(); return; }
            if (-since > LATE && !over && !looked) { const mine = serial; looked = true; void deck.state().then(s => { looked = false; if (mine !== serial) return; if (s === "playing") over = true; else fail(s); }, () => { looked = false; }); }
        },
        /** the hut's song is to be silent: from the glide to the line on */
        on: () => Boolean(id) && !lost && (phase === "ride" || phase === "done" || phase === "watch" || gliding),
        /** it will take the ride over: until then the hut's song plays on, as in the gondola */
        coming: () => Boolean(id) && !lost && phase === "count" && !gliding,
        song: () => song,
    };
}
