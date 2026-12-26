// The page is the boards' chalk: one black sheet with both drawings on it, shown on two faces in the hut (tools/ChalkBuild.cs, Alpspace/Chalk).
import { pinSheet, type SheetSize } from "altspacevr-kit/features";
import { ERASER, type Spot, type Stroke } from "./chalk.ts";

export interface ChalkRect { x: number; y: number; width: number; height: number }
const INKS = ["#F4F1E6", "#FFD23C", "#79C6FF", "#FF8272"], WIDE = 13, RUB = 95;

// a stick leaves grains, not a line: every pixel is chalk or it isn't, so crossing one's own line doesn't thicken it
function grain(ink: string, share: number) {
    const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d")!, im = g.createImageData(256, 256), [r, gr, b] = [1, 3, 5].map(i => parseInt(ink.slice(i, i + 2), 16));
    for (let i = 0; i < 65536; i++) { const on = Math.random() < share; im.data.set([r, gr, b, on ? 170 + Math.random() * 85 : 0], i * 4); } g.putImageData(im, 0, 0); return c;
}
export function chalkSheet(scene: Pick<BS.Scene, "SendToVisualScripting">, size: SheetSize, rects: ChalkRect[], metres: { width: number }[]) {
    document.documentElement.style.background = document.body.style.background = "#000";
    Object.assign(document.body.style, { width: `${size.width}px`, height: `${size.height}px` }); // an empty body would cut the sheet off
    const { root } = pinSheet(size, { scene, name: "Chalk:sheet" }), canvas = document.createElement("canvas"); root.style.background = "#000"; canvas.width = size.width; canvas.height = size.height; canvas.style.position = "absolute"; canvas.style.left = canvas.style.top = "0"; root.append(canvas);
    const g = canvas.getContext("2d")!, inks = INKS.map(i => g.createPattern(grain(i, .80), "repeat")!), rub = g.createPattern(grain("#FFFFFF", .95), "repeat")!, dots = rects.map(() => { const d = document.createElement("div"); Object.assign(d.style, { position: "absolute", left: "0", top: "0", borderRadius: "50%", boxSizing: "border-box", display: "none", willChange: "transform" }); root.append(d); return d; });
    const per = rects.map((r, i) => r.width / (metres[i].width * 1000)); // pixels in a millimetre
    function paint(s: Stroke, from: number) {
        const r = rects[s.board], k = per[s.board], X = (i: number) => r.x + s.pts[i * 2] * k, Y = (i: number) => r.y + s.pts[i * 2 + 1] * k, n = s.pts.length / 2;
        g.save(); g.beginPath(); g.rect(r.x, r.y, r.width, r.height); g.clip(); g.lineCap = g.lineJoin = "round"; g.lineWidth = (s.pen === ERASER ? RUB : WIDE) * k; g.beginPath();
        if (s.pen === ERASER) { let h = 7; for (const c of s.id) h = (h * 31 + c.charCodeAt(0)) >>> 0; rub.setTransform(new DOMMatrix([1, 0, 0, 1, h % 251, (h >> 8) % 241])); g.globalCompositeOperation = "destination-out"; g.strokeStyle = rub; } else g.strokeStyle = inks[s.pen] ?? inks[0];
        const a = Math.max(0, from - 1); g.moveTo(X(a), Y(a)); if (n - a < 2) g.lineTo(X(a) + .01, Y(a)); for (let i = a + 1; i < n; i++) g.lineTo(X(i), Y(i)); g.stroke(); g.restore();
    }
    return {
        paint,
        redraw(board: number, strokes: Stroke[]) { const r = rects[board]; g.clearRect(r.x, r.y, r.width, r.height); for (const s of strokes) paint(s, 0); },
        cursor(board: number, pen: number, at: Spot | null) {
            const d = dots[board], r = rects[board], k = per[board], w = (pen === ERASER ? RUB : WIDE * 1.5) * k; if (!at) { d.style.display = "none"; return; }
            Object.assign(d.style, { display: "block", width: `${w}px`, height: `${w}px`, border: `${pen === ERASER ? 2 : 1.5}px solid ${INKS[pen] ?? "#B9B4A6"}`, transform: `translate(${r.x + at.x * k - w / 2}px,${r.y + at.y * k - w / 2}px)` });
        },
    };
}
