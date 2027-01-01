// Nothing asked of the app is waited for without an end: an answer can be lost, or come as an error, and somebody sits in a shut gondola meanwhile.
// Whatever was asked still happens if the app was only slow, and in the order it was asked.
export const ANSWER = 8_000, VEIL = 6_000; // ms: an app that unpacks a mountain can stand still for some seconds
export interface Clock { wait(ms: number): Promise<void>; warn(text: string): void }
const why = (e: unknown) => (e instanceof Error ? e.message : String(e));

/** the answer, or `or` if it does not come in time or is an error */
export async function sure<T, O = T>(c: Clock, what: string, ask: () => T | Promise<T>, or: O, ms = ANSWER): Promise<T | O> {
    let over = false;
    const answer = (async () => { try { return await ask(); } catch (e) { if (!over) c.warn(`${what} failed (${why(e)}), on without it`); return or; } })().then(v => { over = true; return v; });
    return Promise.race([answer, c.wait(ms).then(() => { if (!over) { over = true; c.warn(`no answer after ${ms / 1000} s to: ${what}. On without it`); } return or; })]);
}
/** moved behind shut eyes, or with open ones: a veil that is busy with something else leaves a move out, and one that fails never gets to it */
export async function covered(c: Clock, what: string, veil: (move: () => Promise<void>) => Promise<unknown>, move: () => Promise<void>): Promise<void> {
    let on: Promise<void> | null = null; const once = () => on ??= move();
    const over = (async () => { try { await veil(once); } catch (e) { c.warn(`${what}: the veil failed (${why(e)})`); } })();
    await Promise.race([over, c.wait(VEIL)]); await once(); await Promise.race([over, c.wait(VEIL)]);
}
/** Ways that can be broken off: whoever waits for something in one that was stopped never goes on, so that it changes nothing any more behind the new one's back */
export function ways() {
    let now = 0; const never = () => new Promise<never>(() => {});
    return { stop() { now++; }, async on<T>(p: T | Promise<T>): Promise<T> { const mine = now; try { const v = await p; return mine === now ? v : await never(); } catch (e) { if (mine !== now) return never(); throw e; } } };
}
