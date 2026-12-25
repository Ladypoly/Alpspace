// Where a gate leads. The rule a player can rely on: what stands over the gate is where it goes, and nobody else can change a mountain
// that was picked at the table. Friends on another mountain are joined with the button beside the gate.
export interface Call { mode: number; course: number; riders: number; left: number; name: string }
export interface Lead { course: number; call?: Call; other?: Call } // call: friends waiting right there; other: friends waiting on another mountain
export function leads(mode: number, course: number, picked: boolean, calls: readonly Call[]): Lead {
    const mine = calls.filter(c => c.mode === mode).sort((a, b) => a.left - b.left), here = mine.find(c => c.course === course), other = mine.find(c => c.course !== course);
    if (here) return { course, call: here, other };
    if (!picked && other) return { course: other.course, call: other }; // who has picked nothing goes where the friends are
    return { course, other };
}
export const party = (c: Call) => (c.riders > 1 ? `${c.name} + ${c.riders - 1}` : c.name);
export const countdown = (ms: number) => { const s = Math.max(0, Math.ceil(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
