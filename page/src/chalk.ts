// Drawing with chalk on the two boards of the hut. A stick taken from the ledge draws where its end touches a board (its graph says so, tools/ChalkBuild.cs);
// with one in the hand, or picked with a press on the ledge from afar, one can also point at a board and hold the trigger or the mouse button. The sponge
// rubs, and a press on the sponge's place wipes the whole board while one has it. Points are millimetres from a board's
// upper left corner. Every page keeps all strokes; whoever comes later asks, and the host's page answers. A board nobody touches is wiped after a while.
import { aimFilter } from "altspacevr-kit/math";

export const PENS = 5, ERASER = 4, TAG = "alp:chalk", MOST_POINTS = 6000, LONGEST = 600, FORGOTTEN = 20 * 60_000, PUT_DOWN = 90_000, SEND_EVERY = 100, SAME_PRESS = 600; // what is held in earnest is never put down for its owner; one press can take a stick and press the ledge
const STEP = 4, CHARS = 3300, TAP = 400, ASK_AGAIN = 3000, PER_SENDER = 24_000, WINDOW = 10_000;
export interface Spot { x: number; y: number }
export interface Stroke { id: string; board: number; pen: number; pts: number[] }
export interface Slate { x: number; y: number; z: number; width: number; height: number; pieces: { x: number; y: number; z: number }[] }
type Bit = [id: string, board: number, pen: number, from: number, points: string];

const ABC = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_";
export const packPoints = (pts: number[]) => pts.map(v => ABC[v >> 6] + ABC[v & 63]).join("");
export function readPoints(raw: unknown): number[] | null {
    if (typeof raw !== "string" || !raw.length || raw.length % 4 || raw.length > LONGEST * 4 || /[^\w-]/.test(raw)) return null;
    const out: number[] = []; for (let i = 0; i < raw.length; i += 2) out.push(ABC.indexOf(raw[i]) * 64 + ABC.indexOf(raw[i + 1])); return out;
}
export function readBit(raw: unknown, boards: number): Bit | null {
    if (!Array.isArray(raw) || raw.length !== 5) return null; const [id, board, pen, from, points] = raw as unknown[];
    const whole = (v: unknown, below: number) => Number.isInteger(v) && (v as number) >= 0 && (v as number) < below;
    return typeof id === "string" && /^[\w-]{1,24}$/.test(id) && whole(board, boards) && whole(pen, PENS) && whole(from, LONGEST * 2) && typeof points === "string" ? [id, board as number, pen as number, from as number, points] : null;
}
/** where a point in the world lies on a board, seen from the room (which looks along -z at it) */
export const onSlate = (s: Slate, p: { x: number; y: number }): Spot | null => {
    const x = Math.round((s.x + s.width / 2 - p.x) * 1000), y = Math.round((s.y + s.height / 2 - p.y) * 1000);
    return x < 0 || y < 0 || x > s.width * 1000 || y > s.height * 1000 ? null : { x, y };
};
export const nearestPiece = (s: Slate, x: number) => s.pieces.reduce((best, p, i) => (Math.abs(p.x - x) < Math.abs(s.pieces[best].x - x) ? i : best), 0);

export interface ChalkWiring {
    boards: Slate[];
    me: string; // starts the names of my strokes
    isHost(): boolean;
    shout(message: Record<string, unknown>): void;
    tell(message: string, value: number): unknown;
    paint(stroke: Stroke, from: number): void; // the points from this one on are new
    redraw(board: number, strokes: Stroke[]): void;
    cursor(board: number, pen: number, at: Spot | null): void;
    open(board: number, on: boolean): void; // drawing shows and the words behind it fade
    hint(board: number, pen: number | null): void;
    buzz?(side: number): void;
    now?(): number;
}
export function wireChalk(w: ChalkWiring) {
    const now = w.now ?? (() => performance.now()), all: Stroke[][] = w.boards.map(() => []), touched = w.boards.map(() => now()), heardAt = w.boards.map(() => -Infinity), loud = w.boards.map(() => 0), shown = w.boards.map(() => false);
    const filter = aimFilter(), held = new Set<number>(), spent = new Map<string, { since: number; points: number }>();
    let pen: { board: number; kind: number; side: number; used: number; real: number | null } | null = null, aimed: { board: number; at: Spot; raw: Spot; side: number } | null = null, line: Stroke | null = null, sent = 0, count = 0, lastPress = -Infinity, touching = false, asked = 0, askedAt = -Infinity, answered = false, answer: Bit[] = [];

    const look = (b: number) => { const on = all[b].length > 0 || pen?.board === b; if (on !== shown[b]) { shown[b] = on; w.open(b, on); } };
    const sound = (b: number, v: number) => { if (loud[b] !== v) { loud[b] = v; void w.tell(`Chalk:draw${b}`, v); } };
    function add([id, board, kind, from, points]: Bit): boolean {
        const pts = readPoints(points); if (!pts) return false; const s = w.boards[board], most = [s.width * 1000, s.height * 1000]; if (pts.some((v, i) => v > most[i & 1])) return false;
        let stroke = all[board].find(q => q.id === id); if (!stroke) all[board].push(stroke = { id, board, pen: kind, pts: [] });
        const have = stroke.pts.length / 2, news = pts.slice(Math.max(0, have - from) * 2); if (!news.length) return false;
        stroke.pts.push(...news); w.paint(stroke, have); trim(board); touched[board] = now(); look(board); return true;
    }
    function trim(b: number) { // the oldest go first, chalk and rubbing alike
        let n = all[b].reduce((sum, s) => sum + s.pts.length / 2, 0), dropped = false;
        while (n > MOST_POINTS && all[b].length > 1) { n -= all[b].shift()!.pts.length / 2; dropped = true; } if (dropped) w.redraw(b, all[b]);
    }
    function clean(b: number) { all[b] = []; answer = answer.filter(q => q[1] !== b); if (line?.board === b) { line = null; sent = 0; } w.redraw(b, all[b]); touched[b] = now(); look(b); }
    function wipe(b: number) { clean(b); w.shout({ tag: TAG, wipe: b }); }

    // ---- my own hand ----
    function send() { if (!line || line.pts.length / 2 <= sent) return; w.shout({ tag: TAG, live: 1, s: [[line.id, line.board, line.pen, sent, packPoints(line.pts.slice(sent * 2))]] }); sent = line.pts.length / 2; }
    function end() { if (!line) return; send(); sound(line.board, 0); line = null; sent = 0; }
    function put(at: Spot) {
        if (!pen) return; const b = pen.board; pen.used = touched[b] = now();
        if (line && line.pts.length / 2 >= LONGEST) { const p = line.pts.slice(-2); end(); start(b, p); }
        if (!line) { start(b, [at.x, at.y]); return; }
        const n = line.pts.length; if (Math.hypot(at.x - line.pts[n - 2], at.y - line.pts[n - 1]) < STEP) return;
        line.pts.push(at.x, at.y); w.paint(line, n / 2); trim(b); if (n % 10 === 0) w.buzz?.(pen.side);
    }
    function start(b: number, pts: number[]) { line = { id: `${w.me}-${(count++).toString(36)}`, board: b, pen: pen!.kind, pts }; sent = 0; all[b].push(line); w.paint(line, 0); sound(b, pen!.kind === ERASER ? .5 : 1); look(b); }
    function show() { w.boards.forEach((_, b) => { look(b); w.hint(b, pen?.board === b ? pen.kind : null); }); }
    function away() { if (!pen) return; end(); touching = false; w.cursor(pen.board, pen.kind, null); pen = null; show(); }
    function drop() { if (pen?.real != null) void w.tell("Chalk:drop", 1); away(); }
    function grip(board: number, kind: number, side: number) { if (line && pen?.side !== side) return false; if (pen?.real != null && pen.kind === kind && pen.side === side) return true; end(); if (pen) w.cursor(pen.board, pen.kind, null); pen = { board, kind, side, used: now(), real: now() }; filter.reset(); show(); return true; }
    function take(board: number, kind: number, side: number) {
        if (pen?.board === board && pen.kind === kind) { if (kind === ERASER && all[board].length) { end(); wipe(board); pen.used = now(); return; } drop(); return; }
        end(); if (pen) w.cursor(pen.board, pen.kind, null); pen = { board, kind, side, used: now(), real: null }; filter.reset(); show();
    }
    // one part of the answer to a page that came late; a message holds 4 KB
    function reply() { const s: Bit[] = []; let n = 0; while (answer.length && n + answer[0][4].length + 60 < CHARS) { const q = answer.shift()!; n += q[4].length + 60; s.push(q); } w.shout({ tag: TAG, s }); }
    function carry(board: number) { if (!pen || pen.board === board) return; end(); w.cursor(pen.board, pen.kind, null); pen.board = board; filter.reset(); show(); } // the same stick on the other board
    const drawing = () => pen && aimed && aimed.board === pen.board && held.has(aimed.side);

    return {
        take, drop, pen: () => pen, strokes: (b: number) => all[b],
        tray(board: number, x: number, side = aimed?.side ?? 1) {
            if (pen?.real != null) { if (pen.kind === ERASER && nearestPiece(w.boards[board], x) === ERASER && now() - pen.real > SAME_PRESS && all[board].length) { end(); wipe(board); pen.used = now(); } return; }
            take(board, nearestPiece(w.boards[board], x), side);
        },
        aim(board: number, p: { x: number; y: number } | null, side: number) {
            const raw = p && onSlate(w.boards[board], p);
            if (!raw) { if (aimed?.board === board) { aimed = null; if (!touching) end(); if (pen?.board === board) w.cursor(board, pen.kind, null); } filter.reset(); return; }
            if (aimed && (aimed.board !== board || aimed.side !== side)) { filter.reset(); if (!touching) end(); }
            const f = filter.next(raw, now()), s = w.boards[board], at = { x: Math.min(Math.round(s.width * 1000), Math.max(0, Math.round(f.x))), y: Math.min(Math.round(s.height * 1000), Math.max(0, Math.round(f.y))) }; aimed = { board, at, raw, side };
            if (pen?.board !== board || touching) return; w.cursor(board, pen.kind, at); if (drawing()) put(at);
        },
        press(side: number, on: boolean) { if (on) { held.add(side); lastPress = now(); if (pen && aimed?.side === side) carry(aimed.board); if (!touching && drawing()) { pen!.side = side; filter.reset(); filter.next(aimed!.raw, now()); aimed!.at = aimed!.raw; put(aimed!.raw); } } else if (held.delete(side) && !touching) end(); },
        /** a press on the board itself: takes the white chalk; where a device tells nothing about holding, it leaves a dot */
        click(board: number, p: { x: number; y: number }) {
            const at = onSlate(w.boards[board], p); if (!at) return; if (!pen) { take(board, 0, aimed?.side ?? 1); return; } carry(board);
            if (now() - lastPress > TAP && !line) { put(at); end(); }
        },
        /** the stick in the hand touches the board (VR); null once it lets go */
        touch(board: number, at: Spot | null) { if (at && pen) { carry(board); if (!touching) end(); touching = true; put(at); } else if (touching) { touching = false; end(); } },
        /** what a stick in my hand says: took:<board>:<kind>:<hand>, touch:<board>:<x in mm>:<y>:<kind>:<hand>, lift:<hand>, gone:<board>:<kind>:<hand>. With one in each hand they take turns */
        said(text: string) {
            const [what, ...rest] = text.replace(/"/g, "").split(":"), n = rest.map(Number); if (n.some(v => !Number.isFinite(v))) return; if (what === "lift") { if (pen?.side === n[0]) this.touch(0, null); return; }
            if (!w.boards[n[0]]) return; const [kind, side] = what === "touch" ? n.slice(3) : n.slice(1); if (!(kind >= 0 && kind < PENS) || side === undefined) return;
            if (what === "took") grip(n[0], kind, side); else if (what === "gone") { if (pen?.real != null && pen.side === side) away(); }
            else if (what === "touch" && grip(n[0], kind, side)) this.touch(n[0], onSlate(w.boards[n[0]], { x: n[1] / 1000, y: n[2] / 1000 }));
        },
        hear(m: Record<string, unknown>, from: string) {
            if (m.need) { if (w.isHost()) { answer = all.flat().flatMap(s => { const out: Bit[] = []; for (let i = 0; i < s.pts.length / 2; i += 400) out.push([s.id, s.board, s.pen, i, packPoints(s.pts.slice(i * 2, (i + 400) * 2))]); return out; }); w.shout({ tag: TAG, s: [] }); } return; }
            if (Number.isInteger(m.wipe) && w.boards[m.wipe as number]) { clean(m.wipe as number); return; }
            if (!Array.isArray(m.s)) return; answered = true; const t = now(); let budget = spent.get(from); if (!budget || t - budget.since > WINDOW) spent.set(from, budget = { since: t, points: 0 });
            for (const raw of m.s.slice(0, 200)) { const bit = readBit(raw, w.boards.length); if (!bit) continue; budget.points += bit[4].length / 4; if (budget.points > PER_SENDER) return; if (add(bit) && m.live) { heardAt[bit[1]] = t; if (line?.board !== bit[1]) sound(bit[1], .7); } }
        },
        tick() {
            const t = now(); send(); if (answer.length) reply();
            if (!answered && asked < 4 && t - askedAt > ASK_AGAIN && !w.isHost()) { asked++; askedAt = t; w.shout({ tag: TAG, need: 1 }); }
            w.boards.forEach((_, b) => { if (loud[b] && line?.board !== b && t - heardAt[b] > 260) sound(b, 0); if (all[b].length && w.isHost() && t - touched[b] > FORGOTTEN) wipe(b); });
            if (pen && pen.real === null && !line && t - pen.used > PUT_DOWN) drop();
        },
    };
}
