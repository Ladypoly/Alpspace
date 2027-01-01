// The scene's own objects, by the names the builder gave them, and the few things the page does to them.
import type { P } from "./run.ts";
import { type Clock, sure } from "./sure.ts";

export const HUB: P = { x: 0, y: 2560, z: -1250 };
export const HAND = { LEFT: 0, RIGHT: 1 } as const;
export const SOUND = { land: 0, crash: 1, jump: 2, boost: 3, trick1: 4, trick2: 5, trick3: 6, special: 7, unlock: 8, medal: 9, beep: 10, go: 11, gate: 12, miss: 13, click: 14, cowbell: 15, splash: 16, toy: 24, boostEnd: 25, yeti: 26, alphorn: 27, edelweiss: 28, storm: 29, train: 30, dragon: 31 } as const;
// more takes of the sounds heard most often, played in turn
const TAKES: Partial<Record<keyof typeof SOUND, readonly number[]>> = { trick1: [4, 17, 18], trick2: [5, 19, 20], trick3: [6, 21, 22], special: [7, 23] };

const BURN = .75; // how loud a boost burns
const CLOCK: Clock = { wait: ms => new Promise(done => setTimeout(done, ms)), warn: text => console.warn(text) };

type Extra = { SendHapticImpulse?(amp: number, seconds: number, side: unknown): Promise<void>; IsVR?(): Promise<boolean> };
export type Scene = BS.Scene & Extra;
type Words = { text: string };
type Pinned = { Attach(uid: string): Promise<void> };
type Chair = { Stand(): unknown };
type Picture = { texture: string; On(event: string, run: () => void, options?: { once?: boolean }): void };
type Loop = BS.AudioSource & { volume: number };

export async function readScene(scene: Scene) {
    await scene.WaitForUnityLoaded();
    const all = new Map<string, BS.GameObject>();
    for (const o of Object.values(scene.objects ?? {})) if (o?.name?.startsWith("AL_")) all.set(o.name.slice(3), o);
    const get = (name: string) => { const o = all.get(name); if (!o) throw new Error(`the scene has no AL_${name}`); return o; };
    const types = BS.CT as unknown as Record<string, never>;
    const part = <T>(name: string, type: string) => get(name).GetComponent(types[type]) as unknown as T | null;
    const said = new Map<string, string>(), faint = new Set<string>();
    // words half wiped off a board: every colour in them thins, too
    const thin = (text: string) => `<color=#FFF5DB1C>${text.replace(/<color=(#[0-9A-Fa-f]{6})>/g, "<color=$11C>")}</color>`;
    const write = (name: string, text: string) => { const words = all.has(name) ? part<Words>(name, "Text") : null; if (words) words.text = faint.has(name) && text ? thin(text) : text; };
    const sounds = part<BS.AudioSource>("Sounds", "AudioSource"), flame = all.has("BoostFire") ? part<Loop>("BoostFire", "AudioSource") : null, turns = new Map<string, number>();
    const vec = (p: P) => new BS.Vector3(p.x, p.y, p.z);
    // the seats of the hut and the gondola (tools/SeatBuild.cs): the last one clicked on
    let sat: Chair | null = null; for (const [name, o] of all) if (/^Sit\d/.test(name)) o.On("click", () => { sat = part<Chair>(name, "Seat"); });
    const stand = () => { if (sat) { sat.Stand(); sat = null; } }; // up from a bench, if they sit on one
    return {
        get, has: (name: string) => all.has(name), names: (like: RegExp) => [...all.keys()].filter(n => like.test(n)).sort((a, b) => a.localeCompare(b, "en", { numeric: true })),
        say(name: string, text: string) {
            if (said.get(name) === text) return;
            said.set(name, text);
            for (const n of [name, `${name}Front`]) write(n, text); // some signs have the same words on both sides
        },
        faint(name: string, on: boolean) { if (on === faint.has(name)) return; if (on) faint.add(name); else faint.delete(name); write(name, said.get(name) ?? ""); },
        sound(which: keyof typeof SOUND) { const takes = TAKES[which], n = turns.get(which) ?? 0; if (takes) turns.set(which, n + 1); sounds?.PlayOneShot(takes ? takes[n % takes.length] : SOUND[which]); },
        // a soft tick, higher each time: 0, 1, 2 ...
        step(n: number) { if (!sounds) return; const s = sounds as Loop & { pitch: number }; s.pitch = .8 + n * .15; s.PlayOneShot(SOUND.click); setTimeout(() => { s.pitch = 1; }, 250); },
        // what a boost sounds like for as long as it burns
        burn(on: boolean) { if (flame) flame.volume = on ? BURN : 0; },
        show(name: string, on: boolean) { void all.get(name)?.SetActive(on); },
        async place(name: string, at: P, yaw: number) {
            const o = get(name), h = yaw * Math.PI / 360;
            await sure(CLOCK, `placing ${name}`, () => o.SetPosition(vec({ x: at.x + HUB.x, y: at.y + HUB.y, z: at.z + HUB.z })), undefined);
            await sure(CLOCK, `turning ${name}`, () => o.SetRotation(new BS.Quaternion(0, Math.sin(h), 0, Math.cos(h))), undefined);
        },
        // whoever sits gets up first, or the seat would hold on to them
        stand,
        async teleport(at: P, yaw: number) { stand(); await sure<unknown>(CLOCK, "a teleport", () => scene.TeleportTo(vec({ x: at.x + HUB.x, y: at.y + HUB.y, z: at.z + HUB.z }), yaw, true), undefined); },
        async pinHands() { for (const h of ["HandL", "HandR", "HudNewsAt"]) if (all.has(h)) await part<Pinned>(h, "AttachedObject")?.Attach("me"); },
        // the sleeve on the jukebox (tools/HutPlay.cs): resolves once the app says that the picture is there
        async picture(url: string, patience = 6000) {
            const m = all.has("Cover") ? part<Picture>("Cover", "Material") : null; if (!m) return false;
            return new Promise<boolean>(done => { const there = () => done(true); m.On("loaded", there, { once: true }); setTimeout(() => done(false), patience); m.texture = url; });
        },
        music(volume: number) { const m = part<Loop>("Music", "AudioSource"); if (m) m.volume = volume; },
        buzz(amp: number, seconds: number, hand?: number) {
            for (const h of hand === undefined ? [HAND.LEFT, HAND.RIGHT] : [hand]) void scene.SendHapticImpulse?.(amp, seconds, h);
        },
    };
}
export type World = Awaited<ReturnType<typeof readScene>>;
