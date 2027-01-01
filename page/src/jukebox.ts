// The jukebox: everybody in the hut hears the same song, everybody sets their own loudness. On the way down it is the song of the race, the tricks or the free ride.
// The kit's music player streams the mp3 files; the song built into the world is an ordinary sound in the scene and stands in when nothing can be streamed.
import type { MusicPlayer } from "altspacevr-kit/features";
import type { Store } from "altspacevr-kit/sdk";
import { SONGS, after, forMode, idOf, songOf, type Song } from "./songs.ts";

export const PATH = "alp.song", LOUD = [0, .025, .05, .1, .18, .3] as const, START = 2; // in the hut people talk: the music stays behind them
export const RIDE = [0, .28, .42, .54, .66, .8] as const; // the same steps on the way down, against wind and snow
const NEXT_EVERY = 1500, POLL = 700, PATIENCE = 12_000, AGAIN = [2000, 5000, 15_000, 60_000]; // ms without a sound from a stream until the built-in song stands in; ms until a stream that gave up is tried again, the last one for good
export interface JukeboxWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    riding?(): number | null; // the mode this player is riding in, null in the hut
    elsewhere?(): boolean; // the song of this ride comes from its own deck (ridesong.ts): silence here
    loud(step: number): void; // the light round the arch fills up to this step of LOUD
    cover?(song: Song): void; // the sleeve on the jukebox shows this song
    press(button: "Next" | "Louder" | "Quieter"): void; // the button goes in, with its click
    built(gain: number): void; // loudness of the song built into the world
    streams: Promise<MusicPlayer | null>; // null where the app cannot stream
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    first: number; // loudness step for someone who has never set one
    songs?: readonly Song[];
    turn?: number; // which of a mode's songs the first ride gets; any, if not said
    now?(): number;
    every?(run: () => void, ms: number): unknown;
}
export const readLevel = (raw: unknown, first: number) => (typeof raw === "number" && Number.isInteger(raw) && raw >= 0 && raw < LOUD.length ? raw : first);

export async function makeJukebox(w: JukeboxWiring) {
    const songs = w.songs ?? SONGS, now = w.now ?? (() => performance.now());
    let level = w.storage.read("alpspace.loud") === 0 ? 0 : readLevel(w.storage.read("alpspace.loud.v2"), w.first), song: Song = songs[0], ride: Song | null = null, pressed = -Infinity, streams: MusicPlayer | null = null, settled = false, heard = "", silent = now(), stand = false, tries = 0, retry = Infinity, way: number | null = null, mute = false, turn = w.turn ?? Math.floor(Math.random() * 60); // way: the mode of the ride under way; each ride, and each song that runs out on one, takes the next of its mode
    const gain = () => (way === null ? LOUD : RIDE)[level];
    const draw = () => (w.cover?.(song), w.loud(level));
    function apply() {
        const file = (ride ?? song).file;
        if (mute) { w.built(0); streams?.pause(); draw(); return; }
        w.built(file && !stand && (streams || !settled) ? 0 : gain()); // never silent by accident, and no snatch of the built-in song while the first stream starts
        if (streams) { streams.volume(gain()); if (file && level) { streams.choose(file); streams.play(); } else streams.pause(); }
        draw();
    }
    const take = (raw: unknown) => { const s = songOf(raw, songs); if (s && s !== song) { song = s; apply(); } };
    w.store.watch(PATH, take);
    take(await w.store.read(PATH, "Jukebox"));
    const share = (s: Song) => { song = s; apply(); void w.store.share(PATH, idOf(s), "Jukebox"); };
    const louder = (by: number) => { level = Math.max(0, Math.min(LOUD.length - 1, level + by)); if (level) w.storage.write("alpspace.loud", null); w.storage.write("alpspace.loud.v2", level); w.press(by > 0 ? "Louder" : "Quieter"); apply(); };
    apply();
    void w.streams.then(s => { streams = s; }, () => undefined).then(() => { settled = true; silent = now(); apply(); });
    (w.every ?? setInterval)(() => {
        const mode = w.riding?.() ?? null; if (mode !== way) { way = mode; ride = forMode(mode, songs, mode === null ? 0 : turn++); silent = now(); stand = false; apply(); }
        const quiet = w.elsewhere?.() ?? false; if (quiet !== mute) { mute = quiet; silent = now(); stand = false; apply(); }
        if (!streams || mute) { if (mute) void streams?.update(now()); return; }
        void streams.update(now()); const v = streams.view(), id = v.track?.id ?? "";
        const file = (ride ?? song).file; if (!file) return;
        // the player gives up for good when the deck is late with one answer, as it is now and then while the world is still loading: ask again
        if (v.playing) tries = 0; if (v.wanted || !level) retry = Infinity; else if (retry === Infinity) retry = now() + AGAIN[Math.min(tries, AGAIN.length - 1)]; else if (now() >= retry) { retry = Infinity; tries++; apply(); }
        if (v.playing || !level) { silent = now(); if (stand) { stand = false; apply(); } } else if (!stand && now() - silent > PATIENCE) { stand = true; apply(); }
        // a song has run out: the player went on to the next by itself. In the hut whoever hears it first says so to everyone; on the way down the next one of that mode plays
        if (v.wanted && v.playing && id !== heard) { heard = id; if (id !== file) { if (ride) { ride = forMode(way, songs, turn++) ?? ride; heard = ride.file ?? file; streams.choose(heard); draw(); } else { const s = songOf(id, songs); if (s) share(s); } } }
    }, POLL);
    return {
        next() { const t = now(); if (t - pressed < NEXT_EVERY) return; pressed = t; w.press("Next"); share(after(idOf(song), songs)); },
        louder: () => louder(1), quieter: () => louder(-1),
        play(id: string) { const s = songOf(id, songs); if (s) share(s); },
        song: () => song, level: () => level,
    };
}
export type Jukebox = Awaited<ReturnType<typeof makeJukebox>>;
