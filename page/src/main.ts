import { travelVeil, watchControls, wireMounts, CONTROL_SCHEMES, NEUTRAL_INTENTS, rebindControls, type ControlIntents } from "altspacevr-kit/features";
import { wireBuilds, wireRoom, wireSnapshots, type HostedRoom } from "altspacevr-kit/net";
import { createStore, deviceStorage, localPlayer, readTagged, senderOf, sharedStateAvailable } from "altspacevr-kit/sdk";
import { radialMenu } from "altspacevr-kit/ui";
import courseFile from "../../Assets/Alpspace/Village/course.json" with { type: "json" };
import paceFile from "../../Assets/Alpspace/Ride/pace.json" with { type: "json" };
import { wireBoard } from "./board.ts";
import { makeGame, type Mode, type Settings } from "./game.ts";
import { makeMaps } from "./maps.ts";
import type { Course, P } from "./run.ts";
import { HAND, readScene, type Scene } from "./scene.ts";

const SLOTS = 8;
const GRAPHS = Array.from({ length: SLOTS }, (_, i) => `Ride${i}`);
// one stick, any jump button: the right stick is added below, so either hand alone can ride
const SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] } });
const point = ([x, y, z]: number[]): P => ({ x, y, z });
const course: Course = {
    start: courseFile.start, finish: courseFile.finish,
    gates: courseFile.gates.map(g => ({ ...g, position: point(g.position) })),
    checkpoints: courseFile.checkpoints.map(c => ({ ...c, position: point(c.position) })),
    bells: courseFile.bells.map(point),
    line: courseFile.line, ice: courseFile.ice,
};

// the SDK arrives after this script, and the scene's objects after the SDK
const sdkReady = () => new Promise<void>(done => { if (typeof BS !== "undefined" && BS.Scene) done(); else window.addEventListener("bs-loaded", () => done(), { once: true }); });
const sceneReady = (scene: Scene) => new Promise<void>(done => { if ((scene as unknown as { unityLoaded?: boolean }).unityLoaded) done(); else scene.On("unity-loaded", () => done()); });

async function boot() {
    await sdkReady();
    const scene = BS.Scene.GetInstance() as Scene;
    await sceneReady(scene);
    const world = await readScene(scene);
    if (!world.has("Hud")) return;
    const me = () => localPlayer(scene);
    const store = createStore(scene);
    store.shared = await sharedStateAvailable(scene, "alp.host", "Alpspace");
    const room: HostedRoom = {
        host: store.shared ? null : me()?.uid ?? "local", watchOnly: false,
        me: () => me()?.uid ?? (store.shared ? undefined : "local"),
        isHost: () => !store.shared || (room.host !== null && room.host === me()?.uid),
        nameOf: uid => scene.users[uid]?.name ?? "A rider",
        room() { const ids = new Set(Object.values(scene.users).flatMap(u => (u?.uid ? [u.uid] : []))); const own = room.me(); if (own) ids.add(own); return ids; },
    };
    const storage = deviceStorage(reason => console.warn(`Progress stays for this visit only: ${reason}`), key => console.warn(`Saved ${key} could not be read`));
    const settings: Settings = { steady: false, body: false, music: true, ...(storage.read("alpspace.settings.v3") as Partial<Settings> | null ?? {}) };

    if (store.shared) {
        const link = wireSnapshots(scene, room, { tag: "alp:room", read: () => null });
        const builds = await wireBuilds(store, room, { buildsPath: "alp.builds", build: { id: "alpspace-1", version: "1", compatibility: 1, builtAt: 1 } });
        await wireRoom(scene, store, room, link, { hostPath: "alp.host", alivePath: "alp.alive", builds, resetGame: async () => {} });
        setInterval(() => { if (room.isHost()) link.beat({ id: "open", elapsedSeconds: 0 }); }, 2000);
    }
    const mounts = await wireMounts(scene, store, room, { path: "alp.rides", tag: "alp-rides", graphs: GRAPHS, bodies: GRAPHS.map(g => world.get(g)), scheme: SCHEME, sendsPerSecond: 20 });
    const veilTiming = { closeMs: 1, holdMs: 1, openMs: 900, stepMs: 33 };
    const veil = await travelVeil(world.get("Veil"), { timing: veilTiming });
    const maps = makeMaps();
    // in Play mode the page load puts the player back at the origin after the spawn has fired; in the app it doesn't
    if (location.hostname === "localhost") await world.teleport({ x: 0, y: .05, z: -12.2 }, 0);
    // the hut first, as that is where everyone arrives; its floor and walls are in the scene, so nobody falls meanwhile
    await veil.carry({ tint: { r: .86, g: .92, b: 1 }, glow: { r: 1, g: 1, b: 1 } }, async () => {
        const hut = maps.hut.load().then(ok => { if (!ok) console.warn("The hut did not load"); });
        await Promise.race([hut, new Promise(done => setTimeout(done, 20_000))]); // on a slow line the view opens and the hut appears when it is there
    });
    void maps.slope.load();

    const tell = (message: string, value: number) => scene.SendToVisualScripting(message, value);
    const gearPath = (i: number) => `alp.gear.${i}`;
    const wear = (i: number, raw: unknown) => { const g = Number(raw); if (Number.isInteger(g) && g >= 0 && g < 8) void tell(`Ride${i}:gear`, g); };
    let board: Awaited<ReturnType<typeof wireBoard>> | null = null;
    const game = makeGame({
        world, course, pace: paceFile, slots: SLOTS, mounts, veil, veilTiming, maps, storage, settings: () => settings, tell,
        shout: message => void scene.OneShot?.(message),
        others: () => room.room().size - 1,
        setGear: (i, g) => void store.share(gearPath(i), g, "Boards"),
        ranked: kind => board?.offer(kind),
    });
    for (let i = 0; i < SLOTS; i++) { store.watch(gearPath(i), v => { if (i !== game.slot()) wear(i, v); }); wear(i, await store.read(gearPath(i), "Boards")); }
    board = await wireBoard(store, () => { const u = me(); return u?.uid ? { uid: u.uid, name: u.name, best: 0 } : null; }, kind => (kind === "race" ? game.progress.race : game.progress.trick), text => world.say("Leaders", text));

    // --- hands on things ---
    for (let g = 0; g < 8; g++) world.get(`Gear${g}`).On("click", () => game.pickGear(g));
    for (const m of [0, 1, 2] as Mode[]) {
        if (!world.has(`Mode${m}`)) continue;
        world.get(`Mode${m}`).On("click", () => void game.start(m));
        world.get(`Pad${m}`).On("trigger-enter", e => { const who = (e.detail as { user?: { uid?: string } }).user; if (who?.uid && who.uid === me()?.uid) void game.start(m); });
    }
    GRAPHS.forEach((g, i) => world.get(g).On("browser-message", e => { if (i === game.slot()) game.hear(String(e.detail)); }));
    mounts.onRidingChange(mount => { void scene.SetBlockRightThumbstick?.(mount !== null); if (mount === null) void game.left(); });

    // --- controls: the kit's intents plus the other stick ---
    const other = { x: 0, y: 0 }; let kit: ControlIntents = NEUTRAL_INTENTS;
    const calm = (v: number) => (Math.abs(v) < .15 ? 0 : Math.round(v * 10) / 10);
    const push = () => game.intents({ ...kit, turn: Math.max(-1, Math.min(1, kit.turn + other.x)), moveY: Math.max(-1, Math.min(1, kit.moveY + other.y)) });
    watchControls(scene, { scheme: SCHEME, onChange: i => { kit = i; push(); } });
    scene.On("controller-axis-update", ({ detail }) => { if (detail.hand !== HAND.RIGHT) return; const x = calm(detail.x), y = calm(detail.y); if (x === other.x && y === other.y) return; other.x = x; other.y = y; push(); });
    const isGrab = (b: number) => b === (BS.ButtonType as unknown as { GRAB_ACTION: number }).GRAB_ACTION;
    scene.On("button-pressed", ({ detail }) => { if (isGrab(detail.button)) game.grip(true, Number(detail.side)); });
    scene.On("button-released", ({ detail }) => { if (isGrab(detail.button)) game.grip(false, Number(detail.side)); });

    // --- friends ---
    scene.On("one-shot", ({ detail }) => {
        const from = senderOf(scene, detail.fromId);
        if (!from || from.uid === me()?.uid) return;
        const go = readTagged(detail.data, "alp:go"), done = readTagged(detail.data, "alp:done");
        if (go && typeof go.in === "number" && go.in > 0 && go.in < 15000) game.friendGo(go.in);
        if (done && typeof done.seconds === "number" && done.seconds > 0) game.friendDone(from.name.replace(/[<>]/g, ""), done.seconds);
    });

    // --- comfort and sound, on the radial menu ---
    const menu = radialMenu(Promise.resolve(true));
    const choice = (label: string, key: keyof Settings, then: () => void) => menu.add({ label, toggle: { on: settings[key] }, press(on) { settings[key] = on; storage.write("alpspace.settings.v3", settings); then(); } });
    choice("Steady view", "steady", () => game.settings()); // the view stays upright through flips
    choice("Lean to steer", "body", () => game.settings());
    // the app gives a world two radial slots, so music is the hut's radio
    const music = () => { world.music(settings.music ? .32 : 0); world.say("RadioText", settings.music ? "Music on" : "Music off"); };
    if (world.has("Radio")) world.get("Radio").On("click", () => { settings.music = !settings.music; storage.write("alpspace.settings.v3", settings); world.sound("click"); music(); });
    music();

    void world.pinHands();
    setInterval(() => game.tick(), 100);
    console.log(`Alpspace ready: ${store.shared ? "shared room" : "on your own"}`);
}
void boot().catch(error => console.error("Alpspace could not start", error));
