// The racks in the gondola: eight places, two in every corner, those by the door first. Whoever has one keeps it as long as they are aboard, so nothing changes places when somebody gets in or out.
// More riders than places: everyone sees their own gear all the same, on their own screen in the last place.
export const PLACES = 8;
export interface Stowed { uid: string; gear: number }
export function makeStow(put: (place: number, gear: number) => void, places = PLACES) {
    const at: (string | null)[] = Array(places).fill(null), shown: number[] = Array(places).fill(-1);
    return {
        // all: whose gear is aboard, in the same order for everybody
        show(all: readonly Stowed[], me: string) {
            const by = new Map(all.map(r => [r.uid, r.gear])); at.forEach((uid, i) => { if (uid !== null && !by.has(uid)) at[i] = null; });
            for (const { uid } of all) if (!at.includes(uid)) { const free = at.indexOf(null); if (free >= 0) at[free] = uid; else if (uid === me) at[places - 1] = uid; }
            at.forEach((uid, i) => { const gear = uid === null ? -1 : by.get(uid)!; if (gear !== shown[i]) put(i, shown[i] = gear); });
        },
    };
}
