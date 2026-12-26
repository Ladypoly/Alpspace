// Every song of Alpspace, in one place: the jukebox plays them and the rides do too.
// They are not part of the world: like the mountains they lie on the GitHub release and are streamed when they play, so the base game stays small.
// A new one: tools/song.sh "<file.wav>" "<Title>" <name-in-small-letters>, upload the mp3 it makes to the release, add one line here.
import bundles from "../../Assets/Alpspace/bundles.json" with { type: "json" };

export interface Song {
    title: string;
    file?: string; // on the release. Without one it is the song built into the world, which is there when nothing can be streamed
    mode?: number; // whoever rides in this mode (0 race, 1 tricks, 2 free) hears this one on the way down
}
export const SONGS: readonly Song[] = [
    { title: "Meet Me on the Mountain", file: "meet-me-on-the-mountain.mp3" },
    { title: "Fresh Snow, Good Friends", file: "fresh-snow-good-friends.mp3" },
    { title: "Ride Together", file: "ride-together.mp3", mode: 2 },
    { title: "Fast on the Snow", file: "fast-on-the-snow.mp3", mode: 1 },
    { title: "Race Downhill", file: "race-downhill.mp3", mode: 0 },
    { title: "Hut Beat" },
];

export const urlOf = (file: string) => bundles.host + file;
export const idOf = (song: Song) => song.file ?? "world";
export const songOf = (id: unknown, songs: readonly Song[] = SONGS) => songs.find(s => idOf(s) === id) ?? null;
export const after = (id: unknown, songs: readonly Song[] = SONGS) => songs[(songs.findIndex(s => idOf(s) === id) + 1) % songs.length]; // an unknown song leads to the first
export const forMode = (mode: number | null, songs: readonly Song[] = SONGS) => (mode === null ? null : songs.find(s => s.mode === mode) ?? null);
