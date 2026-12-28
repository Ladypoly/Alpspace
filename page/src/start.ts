// The words on the gondola's sign and on the table with the mountains. Nobody else can change a mountain picked at the table: whoever presses RIDE, or boards an
// empty gondola, sets where it goes, and who wants to go somewhere else takes the next one.
import type { Held } from "./call.ts";
export interface Dock { mode: number; course: number; riders: number; left: number; names: string[] }
export const party = (names: readonly string[]) => (names.length > 2 ? `${names[0]} + ${names.length - 1}` : names.join(" and "));
const GOLD = (t: string) => `<color=#FFD640>${t}</color>`;
export function sign(w: { dock: Dock | null; held?: Held | null; aboard: boolean; away: boolean; mine: { mode: number; course: number }; course(i: number): string; mode(i: number): string }): string {
    const d = w.dock, own = `<b>${w.course(w.mine.course)}</b>\n${w.mode(w.mine.mode)}`;
    if (w.away && !w.aboard) return `${own}\n${GOLD("The next gondola is coming")}`;
    const h = w.held;
    if (!d && h && !h.mine) { const with_ = h.mode === w.mine.mode && h.course === w.mine.course; return `<b>${w.course(h.course)}</b>\n${w.mode(h.mode)}\n${GOLD(`Kept for ${h.name}  ${secs(h.left)}`)}\n<size=70%>${with_ ? "Step in, you ride together" : "Step in to ride along, or take the next one"}</size>`; }
    if (!d) return `${own}\n${GOLD(h ? `Yours for ${secs(h.left)}  Step in!` : "Step in to ride")}`;
    const else_ = !w.aboard && (d.mode !== w.mine.mode || d.course !== w.mine.course);
    return `<b>${w.course(d.course)}</b>\n${w.mode(d.mode)}   ${d.riders} on board\n${GOLD(`Leaves in ${Math.max(0, Math.ceil(d.left / 1000))}`)}\n<size=70%>${else_ ? "Going somewhere else? Take the next one" : party(d.names)}</size>`;
}
const secs = (ms: number) => Math.max(0, Math.ceil(ms / 1000));
// the line above the big RIDE button
export function button(w: { dock: Dock | null; held: Held | null; line: boolean; aboard: boolean; away: boolean; mine: { mode: number; course: number }; full?: boolean }): string {
    const same = (t: { mode: number; course: number }) => t.mode === w.mine.mode && t.course === w.mine.course, cut = (n: string) => (n.length > 14 ? `${n.slice(0, 13)}…` : n), d = w.dock, h = w.held;
    if (w.aboard) return "You are in the gondola";
    if (w.line) return GOLD("The next gondola is yours");
    if (d) return same(d) ? GOLD(`${cut(party(d.names))}: get in!  ${secs(d.left)}`) : `Gondola leaves in ${secs(d.left)}`;
    if (h?.mine) return GOLD(`Gondola is yours: ${secs(h.left)}`);
    if (h) return same(h) ? GOLD(`Ride with ${cut(h.name)}!  ${secs(h.left)}`) : `Kept for ${cut(h.name)}: ${secs(h.left)}`;
    return w.away ? "The next gondola is coming" : "Press to call the gondola";
}
export const countdown = (ms: number) => { const s = Math.max(0, Math.ceil(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
// the small list on the wall of the travelling cabin: only who is still loading, and only once that takes long. Two lines of three names under a heading
export const LATE = 10_000;
export function late(riders: readonly { uid: string; name: string; here: boolean; load?: number }[], me: string): string {
    const all = riders.length > 1 ? riders.filter(r => !r.here && (r.load ?? 0) < 100) : []; if (!all.length) return "";
    const cut = (n: string) => (n.length > 14 ? `${n.slice(0, 13)}…` : n), cells = all.slice(0, all.length > 6 ? 5 : 6).map(r => `${r.uid === me ? "You" : cut(r.name)} ${GOLD(`${Math.floor(r.load ?? 0)}%`)}`); if (all.length > 6) cells.push(`+ ${all.length - 5} more`);
    return ["Still loading", cells.slice(0, 3).join("    "), cells.slice(3).join("    ")].filter(Boolean).join("\n");
}
