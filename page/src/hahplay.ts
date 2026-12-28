// The card game at the round table, as one player sees it. The cards are holograms of this page's own (tools/CardBuild.cs): each player has the question, the answers and
// their hand turned towards them, so one set of things serves everybody. Tap a card to lift it, tap it again to play it; the judge does the same with the answers.
import type { Store } from "altspacevr-kit/sdk";
import { ANSWERS, BLACK, GOAL, GUESTS, HAND, MIN, SEATS, SECONDS, WHITE, answering, ask, fresh, late, need, readAsk, readTable, seatOf, taken, told, waitingFor, without, type Ask, type Table } from "./hah.ts";
import type { P } from "./run.ts";

export const TAG = "alp:hah", PATH = "alp.hah", MIDDLE: P = { x: 0, y: .82, z: -7.2 };
const FAR = 1.62, REACH = .50, STEP = 13.5, OUT = .98, WIDE = 15; // metres from the eye and degrees between cards: hand, then answers
export interface CardWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    me(): string; isHost(): boolean; nameOf(uid: string): string; here(uid: string): boolean;
    free(): boolean; // in the hut and not on the way
    shout(message: object): void;
    say(name: string, text: string): void; show(name: string, on: boolean): void; place(name: string, at: P, yaw: number): unknown;
    sound(which: "click" | "trick1" | "medal" | "beep" | "miss"): void; buzz(): void;
    now?(): number;
}
export const chair = (seat: number) => { const a = (54 + 72 * seat) * Math.PI / 180; return { x: MIDDLE.x + FAR * Math.cos(a), z: MIDDLE.z + FAR * Math.sin(a) }; };
/** a spot in front of whoever sits there (or stands at the side of the door): so far away, so many degrees to the right, and the way it has to face to be read */
export function before(seat: number, away: number, degrees: number, y: number): [P, number] {
    const from = seat < 0 ? { x: MIDDLE.x, z: MIDDLE.z + FAR } : chair(seat), a = Math.atan2(MIDDLE.x - from.x, MIDDLE.z - from.z) + degrees * Math.PI / 180;
    return [{ x: from.x + Math.sin(a) * away, y, z: from.z + Math.cos(a) * away }, a * 180 / Math.PI];
}
/** long words get smaller letters */
export const fitted = (text: string) => { const n = text.replace(/<[^>]*>/g, "").length, s = n < 22 ? 100 : n < 40 ? 92 : n < 62 ? 84 : n < 85 ? 76 : 68; return s === 100 ? text : `<size=${s}%>${text}</size>`; };

export async function wireCards(w: CardWiring) {
    const now = w.now ?? (() => performance.now()), shown = new Map<string, boolean>(), lies = new Map<string, string>();
    let t: Table = fresh(1), since = now(), picks: number[] = [], look = -1, asked = -Infinity;
    const mine = () => seatOf(t, w.me()), name = (i: number) => (i >= SEATS ? GUESTS[i - SEATS] : t.seats[i] === null ? "" : w.nameOf(t.seats[i] as string));
    const show = (n: string, on: boolean) => { if (shown.get(n) !== on) { shown.set(n, on); w.show(n, on); } };
    const lay = (n: string, [at, yaw]: [P, number]) => { const key = [at.x, at.y, at.z, yaw].map(v => v.toFixed(3)).join(); if (lies.get(n) !== key) { lies.set(n, key); void w.place(n, at, yaw); } };
    const left = () => Math.max(0, Math.ceil(SECONDS[t.phase] - (now() - since) / 1000));

    function words() {
        const me = mine(), at = taken(t), wait = waitingFor(t), judge = t.judge >= 0 ? name(t.judge) : ""; let line = "";
        if (t.phase === "wait") line = at.length < MIN ? (me < 0 ? "Sit down to play. Two are enough" : "Waiting for one more player") : `Starting in ${left()}`;
        else if (t.phase === "pick") line = me === t.judge ? `You judge. ${wait.length} still choosing  ${left()}` : me >= 0 && !t.played[me].length ? (picks.length === need(t) ? "Tap it again to play it" : need(t) > 1 ? `Choose ${need(t)} cards, in order  ${left()}` : `Choose your answer  ${left()}`) : `${wait.length} still choosing  ${left()}`;
        else if (t.phase === "judge") line = me === t.judge ? (look < 0 ? `Which is the best? Tap one  ${left()}` : `Tap it again: it wins  ${left()}`) : `${judge} is judging  ${left()}`;
        else line = t.winner === null ? "" : t.phase === "over" ? `<color=#FFD640>${name(t.winner)} WINS THE GAME!</color>` : `<color=#FFD640>${name(t.winner)} gets the point!</color>`;
        const list = at.map(i => `${i === t.judge && t.phase !== "wait" ? "<color=#FF6FD8>" : i === me ? "<color=#7FF6FF>" : "<color=#FFFFFF>"}${name(i)} ${t.score[i]}</color>`).join("   ");
        w.say("CardInfo", `${line}\n<size=62%>${list || "HOLOGRAMS AGAINST HUMANITY"}${at.length && t.phase !== "wait" ? `   <color=#FFFFFF88>first to ${GOAL}</color>` : ""}</size>`);
    }
    function draw() {
        const me = mine(), cards = me >= 0 ? t.hands[me] : [], on = t.phase !== "wait", open = t.phase === "judge" || t.phase === "show" || t.phase === "over", best = t.winner === null ? -1 : t.order.indexOf(t.winner);
        lay("CardBlack", before(me, FAR, 0, 1.63)); lay("CardInfo", before(me, FAR, 0, 1.95)); show("CardBlack", on);
        if (on) { const tell = best >= 0 ? t.played[t.order[best]] : look >= 0 && t.order[look] !== undefined ? t.played[t.order[look]] : null; w.say("CardBlackText", fitted(tell ? told(t.black, tell) : BLACK[t.black][0].replace(/____/g, "_____"))); }
        const choose = me >= 0 && me !== t.judge && t.phase === "pick" && !t.played[me].length;
        for (let i = 0; i < HAND; i++) {
            const c = cards[i], up = c !== undefined && picks.includes(c); show(`Card${i}`, c !== undefined && on && me !== t.judge); if (c === undefined) continue;
            w.say(`Card${i}Text`, fitted((up && need(t) > 1 ? `<color=#7FF6FF>${picks.indexOf(c) + 1}.</color> ` : "") + WHITE[c])); lay(`Card${i}`, before(me, REACH - (up ? .03 : 0), (i - (cards.length - 1) / 2) * STEP, up ? 1.075 : choose ? 1.01 : .965));
        }
        const down = t.phase === "pick" ? answering(t).filter(i => t.played[i].length) : [], n = open ? t.order.length : down.length;
        for (let i = 0; i < ANSWERS; i++) {
            const here = i < n; show(`Answer${i}`, here); if (!here) continue; w.say(`Answer${i}Text`, open ? fitted(t.played[t.order[i]].map(c => WHITE[c]).join("\n<color=#7FF6FF>+</color>\n")) : "<size=170%><color=#7FF6FF>?</color></size>");
            lay(`Answer${i}`, before(me, OUT - (i === best || i === look ? .10 : 0), (i - (n - 1) / 2) * WIDE, i === best || i === look ? 1.15 : 1.12));
        }
        show("CardStar", best >= 0); if (best >= 0) lay("CardStar", before(me, OUT - .13, (best - (n - 1) / 2) * WIDE, 1.15));
        words();
    }
    function take(next: Table, live: boolean) {
        const was = t, me = seatOf(next, w.me()); t = next; since = now(); if (was.at[0] !== t.at[0] || was.phase !== t.phase) look = -1; picks = me >= 0 && t.phase === "pick" && !t.played[me].length ? picks.filter(c => t.hands[me].includes(c)) : [];
        if (live && was.phase !== t.phase && (me >= 0 || taken(t).length)) {
            if (t.phase === "over") w.sound("medal"); else if (t.phase === "show" && me >= 0) w.sound(t.winner === me ? "trick1" : "click"); else if (me >= 0 && ((t.phase === "pick" && me !== t.judge) || (t.phase === "judge" && me === t.judge))) { w.sound("beep"); w.buzz(); }
        }
        draw();
    }
    const keep = (next: Table | null) => { if (!next) return false; take(next, true); void w.store.share(PATH, next, "Card game"); return true; };
    function want(q: Ask) { if (w.isHost()) { if (!keep(ask(t, w.me(), q))) draw(); return; } if (now() - asked < 400) return; asked = now(); w.shout({ tag: TAG, ...q }); }

    w.store.watch(PATH, (raw, live) => { const next = readTable(raw); if (next && (next.n !== t.n || next.seed !== t.seed)) take(next, live); });
    t = readTable(await w.store.read(PATH, "Card game")) ?? fresh(Math.floor(Math.random() * 2 ** 31) + 1); draw();
    return {
        sit(seat: number) { if (w.free() && mine() < 0) want({ do: "sit", seat }); },
        /** the question itself, or the words over the table: whoever stands there joins on the first free stump */
        join() { const k = t.seats.indexOf(null); if (w.free() && mine() < 0 && k >= 0) want({ do: "sit", seat: k }); },
        leave() { if (mine() >= 0) want({ do: "stand" }); },
        card(i: number) {
            const me = mine(), c = me < 0 ? undefined : t.hands[me][i]; if (c === undefined || t.phase !== "pick" || me === t.judge || t.played[me].length) return; const many = need(t); w.sound("click"); w.buzz();
            if (picks.includes(c)) { if (picks.length === many) { const cards = picks; want({ do: "play", round: t.at[0], cards }); return; } picks = picks.filter(q => q !== c); } else picks = [...(picks.length === many ? picks.slice(0, -1) : picks), c];
            draw();
        },
        answer(i: number) {
            if (t.phase !== "judge" || !(i in t.order)) return; if (mine() !== t.judge) { if (mine() >= 0) w.sound("miss"); return; } w.sound("click"); w.buzz();
            if (look === i) { want({ do: "pick", round: t.at[0], which: i }); return; } look = i; draw();
        },
        hear(m: Record<string, unknown>, from: string) { if (!w.isHost()) return; const q = readAsk(m); if (q) keep(ask(t, from, q)); },
        tick() {
            if (mine() >= 0 && !w.free()) this.leave(); words(); if (!w.isHost()) return;
            const gone = without(t, w.here); if (gone) { keep(gone); return; }
            if ((t.phase !== "wait" || taken(t).length >= MIN) && now() - since > SECONDS[t.phase] * 1000) keep(late(t));
        },
        table: () => t, picks: () => picks,
    };
}
