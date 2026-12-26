// The words on the gondola's sign. Nobody else can change a mountain picked at the table: whoever boards an empty gondola sets where it goes,
// and who wants to go somewhere else takes the next one.
export interface Dock { mode: number; course: number; riders: number; left: number; names: string[] }
export const party = (names: readonly string[]) => (names.length > 2 ? `${names[0]} + ${names.length - 1}` : names.join(" and "));
const GOLD = (t: string) => `<color=#FFD640>${t}</color>`;
export function sign(w: { dock: Dock | null; aboard: boolean; away: boolean; mine: { mode: number; course: number }; course(i: number): string; mode(i: number): string; most: number }): string {
    const d = w.dock, own = `<b>${w.course(w.mine.course)}</b>\n${w.mode(w.mine.mode)}`;
    if (w.away && !w.aboard) return `${own}\n${GOLD("The next gondola is coming")}`;
    if (!d) return `${own}\n${GOLD("Step in to ride")}`;
    const else_ = !w.aboard && (d.mode !== w.mine.mode || d.course !== w.mine.course);
    return `<b>${w.course(d.course)}</b>\n${w.mode(d.mode)}   ${d.riders} of ${w.most}\n${GOLD(`Leaves in ${Math.max(0, Math.ceil(d.left / 1000))}`)}\n<size=70%>${else_ ? "Going somewhere else? Take the next one" : party(d.names)}</size>`;
}
export const countdown = (ms: number) => { const s = Math.max(0, Math.ceil(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
