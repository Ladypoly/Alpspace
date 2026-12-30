// The card game at the round table, as one player sees it. The cards are holograms of this page's own (tools/CardBuild.cs): each player has the question, the answers and
// their hand turned towards them, so one set of things serves everybody. The hand stands on a holder that its player moves by its handle (AL_CardHolder; its graph keeps the place and
// the limits, the page only says what stands on it). Tap a card to choose it, again to put it back; the button on the holder plays it. The judge does the same with the answers.
import type { Store } from "altspacevr-kit/sdk";
import { ANSWERS, BLACK, GOAL, GUESTS, HAND, MIN, SEATS, SECONDS, WHITE, ask, fresh, late, need, readAsk, readTable, seatOf, taken, told, waitingFor, without, type Ask, type Table } from "./hah.ts";
import type { P } from "./run.ts";

export const TAG = "alp:hah", PATH = "alp.hah", MIDDLE: P = { x: 0, y: .82, z: -7.2 };
const EYE = 1.38, FAR = 1.62, OUT = .98, WIDE = 15, HIGH = 1.17; // how far from the middle a seated player's eye is (measured in Play, 1.12 m up); the question's and the answers' distance from it, degrees between the answers and how high they are
export interface CardWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    me(): string; isHost(): boolean; nameOf(uid: string): string; here(uid: string): boolean;
    free(): boolean; // in the hut and not on the way
    shout(message: object): void;
    say(name: string, text: string): void; show(name: string, on: boolean): void; place(name: string, at: P, yaw: number): unknown;
    hold(text: string): void; // to the holder's graph, see held()
    hint: string; // how one moves the holder
    sound(which: "click" | "trick1" | "medal" | "beep" | "miss"): void; buzz(): void;
    now?(): number;
}
export const chair = (seat: number) => { const a = (54 + 72 * seat) * Math.PI / 180; return { x: MIDDLE.x + EYE * Math.cos(a), z: MIDDLE.z + EYE * Math.sin(a) }; };
/** a spot in front of whoever sits there (or stands at the side of the door): so far away, so many degrees to the right, and the way it has to face to be read */
export function before(seat: number, away: number, degrees: number, y: number): [P, number] {
    const from = seat < 0 ? { x: MIDDLE.x, z: MIDDLE.z + FAR } : chair(seat), a = Math.atan2(MIDDLE.x - from.x, MIDDLE.z - from.z) + degrees * Math.PI / 180;
    return [{ x: from.x + Math.sin(a) * away, y, z: from.z + Math.cos(a) * away }, a * 180 / Math.PI];
}
/** long words get smaller letters */
export const fitted = (text: string) => { const n = text.replace(/<[^>]*>/g, "").length, s = n < 22 ? 100 : n < 40 ? 92 : n < 62 ? 84 : n < 85 ? 76 : 68; return s === 100 ? text : `<size=${s}%>${text}</size>`; };

/** what the holder's graph is told, one figure each: seat + 1 (0: nobody's), whether it is there, how many cards, each of the seven (1 chosen, 2 the first of two, 3 the second), the button lit, the answer that is marked + 1 */
export const held = (seat: number, on: boolean, cards: number, chosen: number[], lit: boolean, marked: number) => `h${seat + 1}${+on}${cards}${Array.from({ length: HAND }, (_, i) => chosen[i] ?? 0).join("")}${+lit}${marked + 1}`;

export async function wireCards(w: CardWiring) {
    const now = w.now ?? (() => performance.now()), shown = new Map<string, boolean>(), lies = new Map<string, string>();
    let t: Table = fresh(1), since = now(), picks: number[] = [], look = -1, asked = -Infinity, sent = "", moved = false;
    const mine = () => seatOf(t, w.me()), name = (i: number) => (i >= SEATS ? GUESTS[i - SEATS] : t.seats[i] === null ? "" : w.nameOf(t.seats[i] as string));
    const show = (n: string, on: boolean) => { if (shown.get(n) !== on) { shown.set(n, on); w.show(n, on); } };
    const lay = (n: string, [at, yaw]: [P, number]) => { const key = [at.x, at.y, at.z, yaw].map(v => v.toFixed(3)).join(); if (lies.get(n) !== key) { lies.set(n, key); void w.place(n, at, yaw); } };
    const left = () => Math.max(0, Math.ceil(SECONDS[t.phase] - (now() - since) / 1000));

    function words() {
        const me = mine(), at = taken(t), wait = waitingFor(t), judge = t.judge >= 0 ? name(t.judge) : ""; let line = "";
        if (t.phase === "wait") line = at.length < MIN ? (me < 0 ? "Sit down to play. Two are enough" : "Waiting for one more player") : `Starting in ${left()}`;
        else if (t.phase === "pick") line = me === t.judge ? `You judge. ${wait.length} still choosing  ${left()}` : me >= 0 && !t.played[me].length ? (picks.length === need(t) ? `Press PLAY  ${left()}` : need(t) > 1 ? `Choose ${need(t)} cards, in order  ${left()}` : `Choose your answer  ${left()}`) : `${wait.length} still choosing  ${left()}`;
        else if (t.phase === "judge") line = me === t.judge ? (look < 0 ? `Which is the best? Tap one  ${left()}` : `Press THIS ONE WINS  ${left()}`) : `${judge} is judging  ${left()}`;
        else line = t.winner === null ? "" : t.phase === "over" ? `<color=#FFD640>${name(t.winner)} WINS THE GAME!</color>` : `<color=#FFD640>${name(t.winner)} gets the point!</color>`;
        const list = at.map(i => `${i === t.judge && t.phase !== "wait" ? "<color=#FF6FD8>" : i === me ? "<color=#7FF6FF>" : "<color=#FFFFFF>"}${name(i)} ${t.score[i]}</color>`).join("   ");
        w.say("CardInfo", `${line}\n<size=62%>${list || "HOLOGRAMS AGAINST HUMANITY"}${at.length && t.phase !== "wait" ? `   <color=#FFFFFF88>first to ${GOAL}</color>` : ""}${!moved && me >= 0 && t.phase === "pick" ? `\n<color=#FFFFFFAA>${w.hint}</color>` : ""}</size>`);
    }
    /** the button on the holder: what is missing, or what it does. Lit when it can be pressed */
    function button(): [text: string, lit: boolean] {
        const me = mine(), more = need(t) - picks.length;
        if (t.phase === "pick") return me === t.judge ? ["You are the judge", false] : t.played[me]?.length ? ["Played", false] : more > 0 ? [picks.length ? `Pick ${more} more` : more > 1 ? `Pick ${more} cards` : "Pick a card", false] : ["PLAY", true];
        if (t.phase === "judge") return me !== t.judge ? ["The judge decides", false] : look < 0 ? ["Pick the best", false] : ["THIS ONE WINS", true];
        return ["Well played", false];
    }
    function draw() {
        const me = mine(), cards = me >= 0 && t.phase === "pick" ? t.hands[me] : [], /* the hand while choosing, the answers afterwards: never one in front of the other */ on = t.phase !== "wait", open = t.phase === "judge" || t.phase === "show" || t.phase === "over", best = t.winner === null ? -1 : t.order.indexOf(t.winner);
        lay("CardBlack", before(me, FAR, 0, 1.74)); lay("CardInfo", before(me, FAR, 0, 2.06)); show("CardBlack", on);
        if (on) { const tell = best >= 0 ? t.played[t.order[best]] : look >= 0 && t.order[look] !== undefined ? t.played[t.order[look]] : null; w.say("CardBlackText", fitted(tell ? told(t.black, tell) : BLACK[t.black][0].replace(/____/g, "_____"))); }
        for (let i = 0; i < HAND; i++) {
            const c = cards[i]; show(`Card${i}`, c !== undefined && on && me !== t.judge); if (c !== undefined) w.say(`Card${i}Text`, fitted(WHITE[c]));
        }
        const n = open ? t.order.length : 0;
        for (let i = 0; i < ANSWERS; i++) {
            const here = i < n; show(`Answer${i}`, here); if (!here) continue; w.say(`Answer${i}Text`, fitted(t.played[t.order[i]].map(c => WHITE[c]).join("\n<color=#7FF6FF>+</color>\n")));
            lay(`Answer${i}`, before(me, OUT - (i === best || i === look ? .10 : 0), (i - (n - 1) / 2) * WIDE, i === best || i === look ? HIGH - .02 : HIGH));
        }
        const [text, lit] = button(), chosen = cards.map(c => (picks.includes(c) ? (need(t) > 1 ? picks.indexOf(c) + 2 : 1) : 0)), say = held(me, on && me >= 0, me === t.judge ? 0 : cards.length, chosen, lit, best >= 0 ? best : look);
        w.say("CardConfirmText", lit ? text : `<color=#B9C7D2>${text}</color>`); if (say !== sent) w.hold(sent = say);
        show("CardStar", best >= 0); if (best >= 0) lay("CardStar", before(me, OUT - .13, (best - (n - 1) / 2) * WIDE, HIGH - .02));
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
            if (picks.includes(c)) picks = picks.filter(q => q !== c); else picks = [...(picks.length === many ? picks.slice(0, -1) : picks), c];
            draw();
        },
        answer(i: number) {
            if (t.phase !== "judge" || !(i in t.order)) return; if (mine() !== t.judge) { if (mine() >= 0) w.sound("miss"); return; } w.sound("click"); w.buzz();
            look = look === i ? -1 : i; draw();
        },
        /** the button on the holder */
        confirm() {
            if (mine() < 0) return; if (!button()[1]) { w.sound("miss"); return; } w.sound("click"); w.buzz();
            want(t.phase === "judge" ? { do: "pick", round: t.at[0], which: look } : { do: "play", round: t.at[0], cards: [...picks] });
        },
        /** it has been moved for the first time: nobody has to be told how any more */
        moved() { moved = true; words(); },
        hear(m: Record<string, unknown>, from: string) { if (!w.isHost()) return; const q = readAsk(m); if (q) keep(ask(t, from, q)); },
        tick() {
            if (mine() >= 0 && !w.free()) this.leave(); words(); if (!w.isHost()) return;
            const gone = without(t, w.here); if (gone) { keep(gone); return; }
            if ((t.phase !== "wait" || taken(t).length >= MIN) && now() - since > SECONDS[t.phase] * 1000) keep(late(t));
        },
        table: () => t, picks: () => picks,
    };
}
