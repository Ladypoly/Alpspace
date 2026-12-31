// The record sleeve on the jukebox shows the cover of the song. The pictures lie on the GitHub release beside the songs; only one of them, the hut's own, is part of the world.
// That one lies in front whenever the right one is not there: while it loads, when it cannot be loaded, and for the song that is built in.
export interface CoverWiring {
    sees(url: string): Promise<boolean>; // the page fetches it first, so an address with nothing behind it never blanks the sleeve
    put(url: string): Promise<boolean>; // onto the sleeve; true once it is there
    home(on: boolean): void;
}
export const sees = (url: string) => new Promise<boolean>(done => { const i = new Image(); i.onload = () => done(true); i.onerror = () => done(false); i.src = url; });
export function makeCover(w: CoverWiring) {
    let wanted: string | null | undefined, turn = 0;
    return {
        async show(url: string | null) {
            if (url === wanted) return;
            wanted = url; const mine = ++turn; w.home(true);
            if (!url) return;
            const there = await w.sees(url).catch(() => false) && mine === turn && await w.put(url).catch(() => false);
            if (mine !== turn) return; // another song by now
            if (there) w.home(false); else wanted = undefined; // asked for again with the next word from the jukebox
        },
    };
}
