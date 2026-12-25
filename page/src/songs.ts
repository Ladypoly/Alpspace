// Every song of Alpspace, in one place: the jukebox plays them and the rides can too.
// A new one: put the mp3 (name in small letters, no spaces) into Assets/WebRoot and add one line here, such as
//   { title: "First Chair", file: "village-run.mp3", slope: "village" },
export interface Song {
    title: string;
    file?: string; // in Assets/WebRoot. Without one it is the song built into the world, which is there before anything has loaded
    slope?: string; // the mountain it belongs to, for whoever wants to play that one while riding
}
export const SONGS: readonly Song[] = [
    { title: "Hut Beat" },
];

export const idOf = (song: Song) => song.file ?? "world";
export const songOf = (id: unknown, songs: readonly Song[] = SONGS) => songs.find(s => idOf(s) === id) ?? null;
export const after = (id: unknown, songs: readonly Song[] = SONGS) => songs[(songs.findIndex(s => idOf(s) === id) + 1) % songs.length]; // an unknown song leads to the first
export const forSlope = (slope: string, songs: readonly Song[] = SONGS) => songs.find(s => s.slope === slope) ?? null;
