import { travelVeil, watchControls, wireMounts, CONTROL_SCHEMES, NEUTRAL_INTENTS, rebindControls, type ControlIntents } from "altspacevr-kit/features";
import { wireBuilds, wireRoom, wireSnapshots, type HostedRoom } from "altspacevr-kit/net";
import { createStore, deviceStorage, localPlayer, readTagged, senderOf, sharedStateAvailable } from "altspacevr-kit/sdk";
import { radialMenu } from "altspacevr-kit/ui";
import emberCourse from "../../Assets/Alpspace/Ember/course.json" with { type: "json" };
import courseFile from "../../Assets/Alpspace/Village/course.json" with { type: "json" };
import homes from "../../Assets/Alpspace/Ride/homes.json" with { type: "json" };
import paceFile from "../../Assets/Alpspace/Ride/pace.json" with { type: "json" };
import emberPace from "../../Assets/Alpspace/Ride/pace_ember.json" with { type: "json" };
import { wireBoard } from "./board.ts";
import { CARRY, LOOK, makeGame, type Mode, type Settings } from "./game.ts";
import { readBeacon } from "./heat.ts";
import { makeMaps } from "./maps.ts";
import { ARRIVAL, makeTravel } from "./travel.ts";
import { HAND, readScene, type Scene } from "./scene.ts";
import { placeOf, readCourse, type Slope } from "./slopes.ts";
import { EMBER_MEDALS, RACE_MEDALS } from "./tricks.ts";
import { CONTROLLER, KEYS, tips } from "./words.ts";

const SLOTS = 8;
const GRAPHS = Array.from({ length: SLOTS }, (_, i) => `Ride${i}`);
// one stick, any jump button: the right stick is added below, so either hand alone can ride
const SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] } });
// the ride gets everything from this page, so that a start line, a finish and a slip of the thumb can be told apart
const none = { less: [], more: [] }, SILENT = rebindControls(SCHEME, { keyAxes: { moveX: none, moveY: none, turn: none }, keyButtons: { jump: [], action: [], exit: [] } });
const nameOf = (name: string) => name.replace(/[<>]/g, "").slice(0, 16) || "A rider";
const slopes: Slope[] = [
    { id: "village", index: 0, name: "VILLAGE RUN", at: placeOf({}), course: readCourse(courseFile), pace: paceFile, times: RACE_MEDALS, homes: homes.village, ghosts: "Pace" },
    { id: "ember", index: 1, name: "EMBER BOWL", at: placeOf(emberCourse), course: readCourse(emberCourse), pace: emberPace, times: EMBER_MEDALS, homes: homes.ember, ghosts: "PaceE" },
];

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
    const mounts = await wireMounts(scene, store, room, { path: "alp.rides", tag: "alp-rides", graphs: GRAPHS, bodies: GRAPHS.map(g => world.get(g)), scheme: SILENT, sendsPerSecond: 20 });
    const veilTiming = { closeMs: 1, holdMs: 1, openMs: 900, stepMs: 33 };
    const veil = await travelVeil(world.get("Veil"), { timing: veilTiming });
    const maps = makeMaps(), words = await scene.IsVR?.().catch(() => true) === false ? KEYS : CONTROLLER;
    // in Play mode the page load puts the player back at the origin after the spawn has fired; in the app it doesn't
    const tell = (message: string, value: number) => scene.SendToVisualScripting(message, value);
    // a mountain that is not here has none; one that has only just come shows all of itself
    const distant = async (on: boolean) => { if (maps.village.ready()) await (await scene.Find("AL_OutOfSight") as BS.GameObject | null)?.SetActive(on); };
    // everyone arrives in the cable car, which is part of the small base world, and gets off at the hut; the slope follows quietly
    const travel = makeTravel({ maps, tell, distant, say: world.say, tips: tips(words), teleport: world.teleport, wait: ms => new Promise(done => setTimeout(done, ms)), carry: move => { Object.assign(veilTiming, CARRY); return veil.carry(LOOK, move); } });
    void travel.home(ARRIVAL);

    const gearPath = (i: number) => `alp.gear.${i}`;
    const wear = (i: number, raw: unknown) => { const g = Number(raw); if (Number.isInteger(g) && g >= 0 && g < 8) void tell(`Ride${i}:gear`, g); };
    const boards: Awaited<ReturnType<typeof wireBoard>>[] = [];
    const game = makeGame({
        world, slopes, slots: SLOTS, mounts, veil, veilTiming, maps, travel, storage, settings: () => settings, tell,
        shout: message => void scene.OneShot?.(message),
        words, me: () => me()?.uid ?? "local",
        idle: () => { const out = new Set(GRAPHS.map((_, i) => mounts.view(i).rider)); return [...room.room()].filter(uid => uid !== me()?.uid && !out.has(uid)).length; },
        turn: () => Math.max(0, [...room.room()].sort().indexOf(me()?.uid ?? "")),
        setGear: (i, g) => void store.share(gearPath(i), g, "Boards"),
        ranked: (kind, slope) => boards[slope]?.offer(kind),
        picked: slope => boards[slope]?.draw(),
    });
    for (let i = 0; i < SLOTS; i++) { store.watch(gearPath(i), v => { if (i !== game.slot()) wear(i, v); }); wear(i, await store.read(gearPath(i), "Boards")); }
    // one list of the best for each mountain; the board on the wall shows the chosen one's
    const mine = () => { const u = me(); return u?.uid ? { uid: u.uid, name: u.name, best: 0 } : null; };
    for (const s of slopes) boards.push(await wireBoard(store, mine, kind => (s.id === "ember" ? game.progress.ember : game.progress)[kind], text => { if (game.slope() === s.index) world.say("Leaders", text); }, s.index ? `${s.id}.` : "", s.name));

    // --- hands on things ---
    for (let g = 0; g < 8; g++) world.get(`Gear${g}`).On("click", () => game.pickGear(g));
    for (const [n, by] of [["MapPrev", -1], ["MapNext", 1]] as const) if (world.has(n)) world.get(n).On("click", () => game.nextSlope(by));
    for (const m of [0, 1, 2] as Mode[]) {
        if (!world.has(`Mode${m}`)) continue;
        world.get(`Mode${m}`).On("click", () => void game.start(m));
        world.get(`Pad${m}`).On("trigger-enter", e => { const who = (e.detail as { user?: { uid?: string } }).user; if (who?.uid && who.uid === me()?.uid) void game.start(m); });
    }
    // the app's own Respawn leads into the cabin too: with nothing to wait for, it goes straight on
    if (world.has("CabinIn")) world.get("CabinIn").On("trigger-enter", e => {
        const who = (e.detail as { user?: { uid?: string } }).user; if (!who?.uid || who.uid !== me()?.uid) return;
        setTimeout(() => { if (!travel.busy() && game.phase() === "hut") void travel.home(ARRIVAL); }, 900);
    });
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
        const m = readTagged(detail.data, "alp:heat"), beacon = m && readBeacon(m);
        if (beacon) game.friend(from.uid, nameOf(from.name), beacon);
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
