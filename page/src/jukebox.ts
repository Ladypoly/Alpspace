// The jukebox: everybody hears the same song, everybody sets their own loudness. It goes on while riding.
// The kit's music player streams the mp3 files; the song built into the world is an ordinary sound in the scene.
import type { MusicPlayer } from "altspacevr-kit/features";
import type { Store } from "altspacevr-kit/sdk";
import { SONGS, after, idOf, songOf, type Song } from "./songs.ts";

export const PATH = "alp.song", LOUD = [0, .1, .2, .32, .5, .75] as const, START = 3;
const NEXT_EVERY = 1500, POLL = 700;
export interface JukeboxWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    isHost(): boolean;
    say(text: string): void;
    press(button: "Next" | "Louder" | "Quieter"): void; // the button goes in, with its click
    built(gain: number): void; // loudness of the song built into the world
    streams: Promise<MusicPlayer | null>; // null where the app cannot stream
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    first: number; // loudness step for someone who has never set one
    songs?: readonly Song[];
    now?(): number;
    every?(run: () => void, ms: number): unknown;
}
export const readLevel = (raw: unknown, first: number) => (typeof raw === "number" && Number.isInteger(raw) && raw >= 0 && raw < LOUD.length ? raw : first);

export async function makeJukebox(w: JukeboxWiring) {
    const songs = w.songs ?? SONGS, now = w.now ?? (() => performance.now());
    let level = readLevel(w.storage.read("alpspace.loud"), w.first), song: Song = songs[0], pressed = -Infinity, streams: MusicPlayer | null = null, heard = "";
    const draw = () => w.say(`${song.title}\n<size=62%><color=#FFD640>${level ? `VOLUME ${level} / ${LOUD.length - 1}` : "MUTED FOR YOU"}</color></size>`);
    function apply() {
        const file = song.file && streams; // without streaming the built-in song stands in, so the hut is never silent by accident
        w.built(file ? 0 : LOUD[level]);
        if (streams) { streams.volume(LOUD[level]); if (file && level) { streams.choose(song.file!); streams.play(); } else streams.pause(); }
        draw();
    }
    const take = (raw: unknown) => { const s = songOf(raw, songs); if (s && s !== song) { song = s; apply(); } };
    w.store.watch(PATH, take);
    take(await w.store.read(PATH, "Jukebox"));
    const share = (s: Song) => { song = s; apply(); void w.store.share(PATH, idOf(s), "Jukebox"); };
    const louder = (by: number) => { level = Math.max(0, Math.min(LOUD.length - 1, level + by)); w.storage.write("alpspace.loud", level); w.press(by > 0 ? "Louder" : "Quieter"); apply(); };
    apply();
    void w.streams.then(s => { streams = s; if (s) apply(); }, () => undefined);
    // a song has run out: the player went on to the next by itself, and the room's host says so to everyone
    (w.every ?? setInterval)(() => {
        if (!streams) return;
        void streams.update(now()); const v = streams.view(), id = v.track?.id ?? "";
        if (song.file && v.wanted && v.playing && id !== heard) { heard = id; if (id !== song.file && w.isHost()) { const s = after(song.file, songs); share(s); } }
    }, POLL);
    return {
        next() { const t = now(); if (t - pressed < NEXT_EVERY) return; pressed = t; w.press("Next"); share(after(idOf(song), songs)); },
        louder: () => louder(1), quieter: () => louder(-1),
        play(id: string) { const s = songOf(id, songs); if (s) share(s); },
        song: () => song, level: () => level,
    };
}
export type Jukebox = Awaited<ReturnType<typeof makeJukebox>>;
