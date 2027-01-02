import { linkOf, makeAccount } from "./account.ts";
import { GROUND, readGround } from "./bare.ts";
import { FIRE, readFire } from "./fire.ts";
import { readUber, UBER } from "./uber.ts";
import { GRAB } from "./tricks.ts";
import { musicPlayer, travelVeil, watchControls, wireMounts, CONTROL_SCHEMES, NEUTRAL_INTENTS, rebindControls, type ControlIntents, type Mounts } from "altspacevr-kit/features";
import { wireBuilds, wireRoom, wireSnapshots, type HostedRoom } from "altspacevr-kit/net";
import { audioStreamDeck, createStore, deviceStorage, localPlayer, readTagged, senderOf, sharedStateAvailable, watchLocalPresence } from "altspacevr-kit/sdk";
import abyssCourse from "../../Assets/Alpspace/Abyss/course.json" with { type: "json" };
import cityCourse from "../../Assets/Alpspace/City/course.json" with { type: "json" };
import railsCourse from "../../Assets/Alpspace/Rails/course.json" with { type: "json" };
import waveCourse from "../../Assets/Alpspace/Wave/course.json" with { type: "json" };
import emberCourse from "../../Assets/Alpspace/Ember/course.json" with { type: "json" };
import courseFile from "../../Assets/Alpspace/Village/course.json" with { type: "json" };
import abyssBend from "../../Assets/Alpspace/Abyss/bend.json" with { type: "json" };
import cityBend from "../../Assets/Alpspace/City/bend.json" with { type: "json" };
import emberBend from "../../Assets/Alpspace/Ember/bend.json" with { type: "json" };
import railsBend from "../../Assets/Alpspace/Rails/bend.json" with { type: "json" };
import villageBend from "../../Assets/Alpspace/Village/bend.json" with { type: "json" };
import waveBend from "../../Assets/Alpspace/Wave/bend.json" with { type: "json" };
import chalkPlan from "../../Assets/Alpspace/HutPlay/chalk.json" with { type: "json" };
import stations from "../../Assets/Alpspace/Ride/stations.json" with { type: "json" };
import homes from "../../Assets/Alpspace/Ride/homes.json" with { type: "json" };
import itemPlans from "../../Assets/Alpspace/Ride/items.json" with { type: "json" };
import fightPlan from "../../Assets/Alpspace/Hub/snowfight.json" with { type: "json" };
import fightMore from "../../Assets/Alpspace/Snow/fightmore.json" with { type: "json" };
import bareFile from "../../Assets/Alpspace/Ride/bare.json" with { type: "json" };
import thawCourse from "../../Assets/Alpspace/Thaw/course.json" with { type: "json" };
import paceFile from "../../Assets/Alpspace/Ride/pace.json" with { type: "json" };
import abyssPace from "../../Assets/Alpspace/Ride/pace_black_abyss.json" with { type: "json" };
import wavePace from "../../Assets/Alpspace/Ride/pace_frozen_wave.json" with { type: "json" };
import railsPace from "../../Assets/Alpspace/Ride/pace_runaway_express.json" with { type: "json" };
import cityPace from "../../Assets/Alpspace/Ride/pace_whiteout_city.json" with { type: "json" };
import emberPace from "../../Assets/Alpspace/Ride/pace_ember.json" with { type: "json" };
import fairCourse from "../../Assets/Alpspace/Fair/course.json" with { type: "json" };
import fairBend from "../../Assets/Alpspace/Fair/bend.json" with { type: "json" };
import fairPace from "../../Assets/Alpspace/Ride/pace_midnight_fair.json" with { type: "json" };
import dragonCourse from "../../Assets/Alpspace/Dragon/course.json" with { type: "json" };
import dragonBend from "../../Assets/Alpspace/Dragon/bend.json" with { type: "json" };
import dragonPace from "../../Assets/Alpspace/Ride/pace_dragon_rest.json" with { type: "json" };
import moonCourse from "../../Assets/Alpspace/Moon/course.json" with { type: "json" };
import moonBend from "../../Assets/Alpspace/Moon/bend.json" with { type: "json" };
import moonPace from "../../Assets/Alpspace/Ride/pace_moon_drop.json" with { type: "json" };
import { STRAIGHT, makeBend } from "./bend.ts";
import { wireBoard } from "./board.ts";
import { SEND_EVERY, TAG as CHALK, wireChalk } from "./chalk.ts";
import { chalkSheet } from "./chalkpaint.ts";
import { wireCurling } from "./curlplay.ts";
import { TAG as WATCH, readWatch } from "./watch.ts";
import { REST, makeKeys, type KeyIntents, type Keys } from "./keys.ts";
import { TAG as SNOW, makeFight } from "./fight.ts";
import { ANSWERS, HAND as CARDS, SEATS as STUMPS } from "./hah.ts";
import { TAG as HAH, wireCards } from "./hahplay.ts";
import type { Plan } from "./items.ts";
import { TAG as SCHOOL } from "./practice.ts";
import { makeRadio, spotOf } from "./radio.ts";
import { makeSchool, rampLesson, signFor } from "./school.ts";
import { CARRY, CUT, LOOK, makeGame, type Mode, type Settings } from "./game.ts";
import { readAct } from "./acts.ts";
import { readCall } from "./call.ts";
import { readBeacon } from "./heat.ts";
import { GATE_BONUS, readShove, SLOTS } from "./run.ts";
import { makeBoards } from "./boards.ts";
import { TAG as SLEDGE } from "./sled.ts";
import { makeCover, sees } from "./cover.ts";
import { LOUD, RIDE, START, makeJukebox } from "./jukebox.ts";
import { makeRideSong } from "./ridesong.ts";
import { makeTogether } from "./together.ts";
import { makeMaps, specialPlaces } from "./maps.ts";
import { makePodium } from "./podium.ts";
import { SONGS, coverOf, urlOf } from "./songs.ts";
import { wireToys } from "./toys.ts";
import { cabinAt, makeTravel, type Car } from "./travel.ts";
import { SEND_EVERY as PANE_EVERY, TAG as PANE, wirePanes } from "./window.ts";
import { HAND, HUB, readScene, type Scene } from "./scene.ts";
import { placeOf, readCourse, type Slope } from "./slopes.ts";
import { makeSpecials, PER_PAGE } from "./special.ts";
import { wireTable } from "./table.ts";
import { ABYSS_MEDALS, CITY_MEDALS, DRAGON_MEDALS, EMBER_MEDALS, FAIR_MEDALS, isGear, kindOf, LONG, MOON_MEDALS, RACE_MEDALS, RAILS_MEDALS, readProgress, SLED, WAVE_MEDALS } from "./tricks.ts";
import { makeDevice, readVr } from "./device.ts";
import { CONTROLLER, KEYS, tips, type Words } from "./words.ts";

const GRAPHS = Array.from({ length: SLOTS }, (_, i) => `Ride${i}`);
// one stick, any jump button: the right stick is added below, so either hand alone can ride. Keyboard and mouse have a layer of their own (keys.ts), which winds the steering in softly
const none = { less: [], more: [] }, SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] }, keyAxes: { moveX: none, moveY: none, turn: none }, keyButtons: { jump: [], action: [], exit: [] } });
const nameOf = (name: string) => name.replace(/[<>]/g, "").slice(0, 16) || "A rider";
const slopes: Slope[] = [
    { id: "village", index: 0, name: "VILLAGE RUN", at: placeOf(courseFile), course: readCourse(courseFile, bareFile.village), bend: makeBend(villageBend), pace: paceFile, times: RACE_MEDALS, homes: homes.village, ghosts: "Pace" },
    { id: "ember", index: 1, name: "EMBER BOWL", at: placeOf(emberCourse), course: readCourse(emberCourse, bareFile.ember), bend: makeBend(emberBend), pace: emberPace, times: EMBER_MEDALS, homes: homes.ember, ghosts: "PaceE" },
    { id: "thaw", index: 2, name: "FIRST THAW", at: placeOf(thawCourse), course: readCourse(thawCourse, bareFile.thaw), bend: STRAIGHT, pace: { seconds: 1, z: [0] }, times: RACE_MEDALS, homes: homes.thaw, ghosts: "", free: true },
    { id: "city", index: 3, name: "WHITEOUT CITY", at: placeOf(cityCourse), course: readCourse(cityCourse, bareFile.city), bend: makeBend(cityBend), pace: cityPace, times: CITY_MEDALS, homes: homes.city, ghosts: "PaceC" },
    { id: "rails", index: 4, name: "RUNAWAY EXPRESS", at: placeOf(railsCourse), course: readCourse(railsCourse, bareFile.rails), bend: makeBend(railsBend), pace: railsPace, times: RAILS_MEDALS, homes: homes.rails, ghosts: "PaceR" },
    { id: "wave", index: 5, name: "FROZEN WAVE", at: placeOf(waveCourse), course: readCourse(waveCourse, bareFile.wave), bend: makeBend(waveBend), pace: wavePace, times: WAVE_MEDALS, homes: homes.wave, ghosts: "PaceW" },
    { id: "abyss", index: 6, name: "BLACK ABYSS", at: placeOf(abyssCourse), course: readCourse(abyssCourse, bareFile.abyss), bend: makeBend(abyssBend), pace: abyssPace, times: ABYSS_MEDALS, homes: homes.abyss, ghosts: "PaceA" },
    { id: "fair", index: 7, name: "MIDNIGHT FAIR", at: placeOf(fairCourse), course: readCourse(fairCourse, bareFile.fair), bend: makeBend(fairBend), pace: fairPace, times: FAIR_MEDALS, homes: homes.fair, ghosts: "PaceF" },
    { id: "dragon", index: 8, name: "DRAGON'S REST", at: placeOf(dragonCourse), course: readCourse(dragonCourse, bareFile.dragon), bend: makeBend(dragonBend), pace: dragonPace, times: DRAGON_MEDALS, homes: homes.dragon, ghosts: "PaceD" },
    { id: "moon", index: 9, name: "MOON DROP", at: placeOf(moonCourse), course: readCourse(moonCourse, bareFile.moon), bend: makeBend(moonBend), pace: moonPace, times: MOON_MEDALS, homes: homes.moon, ghosts: "PaceM", pull: 5.4 },
];

for (const s of slopes) if (!s.free) { s.station = (stations as Partial<Record<string, number[]>>)[s.id]; s.items = (itemPlans as unknown as Partial<Record<string, Plan>>)[s.id]; }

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
    const settings: Settings = { steady: false, body: 0, music: true, items: true, ...(storage.read("alpspace.settings.v3") as Partial<Settings> | null ?? {}) }; settings.body = Number(settings.body) || 0; // it was a yes or no once
    const keep = () => { storage.write("alpspace.settings.v3", settings); };

    if (store.shared) {
        const link = wireSnapshots(scene, room, { tag: "alp:room", read: () => null });
        const builds = await wireBuilds(store, room, { buildsPath: "alp.builds", build: { id: "alpspace-1", version: "1", compatibility: 1, builtAt: 1 } });
        await wireRoom(scene, store, room, link, { hostPath: "alp.host", alivePath: "alp.alive", builds, resetGame: async () => {} });
        setInterval(() => { if (room.isHost()) link.beat({ id: "open", elapsedSeconds: 0 }); }, 2000);
    }
    // The fifty boards share one graph for riding (boards.ts), and the mounts speak to it through this. A method of the scene has to be called on the scene itself
    let rideOf: Mounts | null = null, slotOf = () => -1, satOn = (_slot: number) => false; const boardsOn = makeBoards({ tell: (m, v) => scene.SendToVisualScripting(m, v), now: Date.now, rider: i => rideOf?.view(i).rider ?? null, own: () => slotOf(), sat: i => satOn(i) });
    const spoken = new Proxy(scene, { get(it, key) { if (key === "SendToVisualScripting") return async (m: string, v: number) => { await boardsOn.kit(m, v); }; const own = Reflect.get(it, key, it) as unknown; return typeof own === "function" ? (own as (...a: unknown[]) => unknown).bind(it) : own; } });
    const mounts = rideOf = await wireMounts(spoken, store, room, { path: "alp.rides", tag: "alp-rides", graphs: GRAPHS, scheme: SCHEME, sendsPerSecond: 20 });
    const veilTiming = { closeMs: 1, holdMs: 1, openMs: 900, stepMs: 33 };
    const veil = await travelVeil(world.get("Veil"), { timing: veilTiming });
    // what the controls are called: always the same object, filled anew when the player turns out to hold keys or controllers (device.ts); renamed writes again what names one
    const maps = makeMaps(), words: Words = { ...CONTROLLER }, said = [...tips(words)], renamed: (() => void)[] = [];
    const device = makeDevice({ now: () => performance.now(), ask: async () => readVr(await (scene as unknown as { DeviceInfo?(): Promise<unknown> }).DeviceInfo?.()), changed: on => {
        Object.assign(words, on ? KEYS : CONTROLLER); said.splice(0, said.length, ...tips(words)); for (const again of renamed) again();
    } });
    await Promise.race([device.ask(), new Promise(go => setTimeout(go, 1500))]); setInterval(() => device.tick(), 500);
    // in Play mode the page load puts the player back at the origin after the spawn has fired; in the app it doesn't
    const tell = async (message: string, value: number) => { await boardsOn.tell(message, value); };
    // a mountain that is not here has none; one that has only just come shows all of itself
    const distant = async (on: boolean) => { if (maps.thaw.ready()) await (await scene.Find("AL_OutOfSight") as BS.GameObject | null)?.SetActive(on); };
    // everyone arrives in the cable car, which is part of the small base world, and gets off at the hut; the slope follows quietly
    let cabinNo = 0; // which cabin this player sits in: each group has one of its own
    // from one gondola into the same place in the next, while the snowstorm covers the windows: the graph of tools/TripBuild.cs does it and says whether it worked
    const CARS: Car[] = ["Dock", "Cabin", "Station"]; let swapped = (_ok: boolean) => {}; if (world.has("Ropeway")) world.get("Ropeway").On("browser-message", e => { const m = /^swap:([01])$/.exec(String(e.detail)); if (m) { swapped(m[1] === "1"); if (m[1] === "1") inCabin(false); } });
    let inCabin = (_on: boolean) => {}; // the app does not always say that a player has left a place they were taken out of
    const swapCar = (from: Car, to: Car) => new Promise<boolean>(done => { if (!world.has("Ropeway")) { done(false); return; } world.stand(); swapped = done; setTimeout(() => done(false), 900); void tell("Swap:go", CARS.indexOf(from) * 10 + CARS.indexOf(to)); });
    const travel = makeTravel({ maps, tell, distant, say: world.say, tips: said, cabin: at => { cabinNo = Math.round(at.x / cabinAt(1).x); return world.has("Cabin") ? world.place("Cabin", at, 0) : undefined; }, station: at => (world.has("Station") ? world.place("Station", at, 180) : undefined), teleport: async (at, yaw) => { await world.teleport(at, yaw); inCabin(false); }, swap: swapCar, wait: ms => new Promise(done => setTimeout(done, ms)), carry: move => { Object.assign(veilTiming, CARRY); return veil.carry(LOOK, move); } });
    const myTurn = () => Math.max(0, [...room.room()].sort().indexOf(me()?.uid ?? ""));
    void travel.home(myTurn());

    // the special boards come one by one when they are wanted; what stands in for them until then, the scene knows itself
    const specials = makeSpecials({ places: specialPlaces(), tell, wait: ms => new Promise(done => setTimeout(done, ms)), warn: text => console.warn(text) });
    const gearPath = (i: number) => `alp.gear.${i}`;
    // a board is seen only under a rider: none lies about in front of the hut
    const gears: number[] = Array(SLOTS).fill(0), worn: number[] = Array(SLOTS).fill(-2);
    const wear = (i: number, raw: unknown) => { const g = Number(raw); if (raw !== null && raw !== undefined && (g === SLED || isGear(g))) gears[i] = g; };
    const dress = () => { boardsOn.tick(); for (let i = 0; i < SLOTS; i++) { if (i === game.slot() || !boardsOn.lit(i)) { worn[i] = -2; continue; } const g = mounts.view(i).rider === null && !satOn(i) ? -1 : gears[i]; if (g !== worn[i]) specials.wantGear(g); if (g !== worn[i]) void tell(`Ride${i}:gear`, worn[i] = g); } };
    // the table with the mountains shows one choice to everyone, and only who stands in front of it changes it: table.ts
    const last = readProgress(storage.read("alpspace.progress.v1")).slope, table = await wireTable({ store, storage, courses: slopes, first: { mode: 0, course: slopes[last]?.free ? 0 : last, items: settings.items !== false }, isHost: room.isHost });
    settings.items = table.now().items; let atTable = false; const spot = world.has("TableSpot") ? watchLocalPresence(world.get("TableSpot"), on => { atTable = on; }) : null;
    const boards: Awaited<ReturnType<typeof wireBoard>>[] = [];
    // the end of a race calls podium.show(names, first to sixth) and lands its rider at podium.spot(place)
    const podium = makePodium(world, { store, tell, isHost: room.isHost, known: () => Object.values(scene.users).flatMap(u => (u?.name ? [nameOf(u.name)] : [])) });
    let keysOf: Keys | null = null, account: ReturnType<typeof makeAccount> | null = null;
    // the clock everybody in the room shares: the start, the song of the ride, and by its own graph the things in the ice (together.ts, tools/HutPlay.cs)
    const together = makeTogether({ now: () => performance.now(), ask: n => { if (world.has("Clock")) void tell("Clock:ask", n); } });
    if (world.has("Clock")) world.get("Clock").On("browser-message", e => together.hear(String(e.detail))); setInterval(together.tick, 50);
    let board: ReturnType<typeof makeSchool> | null = null; // made further down; the trick ramp shows its lesson on it
    const game = makeGame({
        together,
        world, slopes, slots: SLOTS, park: homes.park, mounts, veil, veilTiming, maps, travel, podium, specials, storage, settings: () => settings, tell,
        shout: message => void scene.OneShot?.(message),
        sign: lesson => board?.show(lesson && signFor(lesson, kindOf(game.progress.gear))),
        words, me: () => me()?.uid ?? "local", nameOf: uid => nameOf(room.nameOf(uid)), myName: () => nameOf(me()?.name ?? ""),
        turn: myTurn, present: uid => room.room().has(uid), alone: () => room.room().size < 2,
        setGear: (i, g) => { gears[i] = g; void store.share(gearPath(i), g, "Boards"); },
        ranked: (kind, slope) => boards[slope]?.offer(kind),
        picked: slope => boards[slope]?.draw(),
        first: table.now(), atTable: () => atTable || !spot, chosen: change => table.choose(change), saved: () => account?.changed(), flown: () => keysOf?.spent(),
    });
    // the same progress on every headset: account.ts
    account = makeAccount({ link: linkOf(scene), storage, uid: () => me()?.uid, playing: () => game.progress, take: game.join, finishes: Object.fromEntries(slopes.filter(s => !s.free).map(s => [s.id, s.course.finish])) });
    void account.start().catch(e => console.error("Alpspace: the account's progress did not come", e));
    slotOf = () => game.slot(); satOn = game.sat; inCabin = game.cabin;
    await Promise.all(gears.map(async (_, i) => { store.watch(gearPath(i), v => wear(i, v)); wear(i, await store.read(gearPath(i), "Boards")); }));
    // one list of the best for each mountain; the board on the wall shows the chosen one's
    const mine = () => { const u = me(); return u?.uid ? { uid: u.uid, name: u.name, best: 0 } : null; };
    for (const s of slopes) boards.push(await wireBoard(store, mine, kind => (s.id === "village" ? game.progress : game.progress[s.id])[kind], text => { if (game.slope() === s.index) world.say("Leaders", text); }, `${s.index ? `${s.id}.` : ""}${!s.free && s.course.finish > LONG ? "long." : ""}`, s.name, s.free, GATE_BONUS * s.course.gates.length)); // the long tracks have lists of their own

    // --- hands on things ---
    for (let i = 0; i < PER_PAGE; i++) world.get(`Gear${i}`).On("click", () => game.pickPlace(i)); if (world.has("RackPage")) world.get("RackPage").On("click", game.turnPage); if (world.has("Find")) world.show("Find", false);
    world.get("KindBoard").On("click", () => game.pickKind("board")); world.get("KindSkis").On("click", () => game.pickKind("skis"));
    for (const [n, by] of [["MapPrev", -1], ["MapNext", 1]] as const) if (world.has(n)) world.get(n).On("click", () => game.nextSlope(by));
    const isMe = (e: { detail: unknown }) => { const who = (e.detail as { user?: { uid?: string } }).user; return Boolean(who?.uid && who.uid === me()?.uid); };
    for (const m of [0, 1, 2] as Mode[]) {
        if (!world.has(`Mode${m}`)) continue;
        world.get(`Mode${m}`).On("click", () => game.pickMode(m));
    }

    // boards, skis and sleds taken in the hand and laid in the snow: lay.ts and tools/LayBuild.cs
    if (world.has("Lay")) {
        world.get("Lay").On("browser-message", e => game.laid(String(e.detail))); world.names(/^LayPad\d*$/).forEach(n => { world.show(n, false); world.get(n).On("click", () => game.mountUp(Number(n.slice(6)))); }); for (const n of world.names(/^LayText\d*$/)) world.show(n, false);
        world.names(/^SledSpot\d+$/).forEach((n, i) => { world.show(n, false); world.get(n).On("click", () => game.behindFriend(i)); });
    }
    // the trick ramp: practice.ts, tools/PracticeSigns.cs
    if (world.has("Practice")) {
        let fell = false; const jumpIn = () => { if (fell && game.phase() === "hut") void game.practise(); if (game.phase() !== "hut") fell = false; };
        world.get("PracticeIn").On("trigger-enter", e => { if (isMe(e) && game.phase() === "hut") { fell = true; jumpIn(); } }); world.get("PracticeIn").On("trigger-exit", e => { if (isMe(e)) fell = false; }); setInterval(jumpIn, 1000); // again while something else is just going on: nobody is left standing down there
    }
    if (world.has("RideGo")) world.get("RideGo").On("click", game.ride);
    if (world.has("DockIn")) {
        world.get("DockIn").On("trigger-enter", e => { if (isMe(e)) game.boarded(); }); world.get("DockIn").On("trigger-exit", e => { if (isMe(e)) game.steppedOut(); });
        for (const n of ["DockGo", "DockBoard"]) world.get(n).On("click", () => void game.stepIn()); world.get("DockLeave").On("click", game.goNow);
    }
    if (world.has("StationOut")) { world.get("StationOut").On("trigger-enter", e => { if (isMe(e)) game.offCar(true); }); world.get("StationGo").On("click", () => game.offCar(false)); }
    // the lift chairs of those who look on: watch.ts, tools/WatchBuild.cs
    if (world.has("Ropes")) {
        world.names(/^Watch\d$/).forEach(n => world.get(n).On("browser-message", e => game.chairSays(String(e.detail)))); const press = (n: string, run: () => void) => { if (world.has(n)) world.get(n).On("click", run); };
        for (const i of [0, 1]) { press(`WatchLeft${i}`, () => game.another(-1)); press(`WatchRight${i}`, () => game.another(1)); press(`WatchHome${i}`, game.homeNow); } press("WatchRing", game.ring);
        press("WatchGo", game.lookOn); press("WatchPrev", () => game.otherRace(-1)); press("WatchNext", () => game.otherRace(1));
        let blocked = false; setInterval(() => { const on = game.phase() === "watch"; if (on !== blocked) { blocked = on; void scene.SetBlockRightThumbstick?.(on || mounts.riding() !== null); } }, 200); // the stick picks a friend there, it does not turn
    }
    if (world.has("PadOut")) world.get("PadOut").On("trigger-enter", e => { if (isMe(e)) void game.wander(); });
    // the app's own Respawn leads into the cabin too: with nothing to wait for, it goes straight on; on the way somewhere, back to the place they had (game.ts, net)
    if (world.has("CabinIn")) { world.get("CabinIn").On("trigger-enter", e => { if (isMe(e)) game.cabin(true); }); world.get("CabinIn").On("trigger-exit", e => { if (isMe(e)) game.cabin(false); }); }
    scene.On("player-teleported", ({ detail }) => { if (detail.isSpawn) game.respawned(); });
    world.get("Ride").On("browser-message", e => { if (game.slot() >= 0) game.hear(String(e.detail)); });
    mounts.onRidingChange(mount => { void scene.SetBlockRightThumbstick?.(mount !== null); if (mount === null) void game.offBoard(); });

    // --- controls: the kit's intents plus the other stick ---
    const other = { x: 0, y: 0 }; let kit: ControlIntents = NEUTRAL_INTENTS;
    const calm = (v: number) => (Math.abs(v) < .15 ? 0 : Math.round(v * 10) / 10);
    let typed: KeyIntents = REST; const push = () => game.intents({ ...kit, turn: Math.max(-1, Math.min(1, kit.turn + other.x + typed.turn)), moveY: Math.max(-1, Math.min(1, kit.moveY + other.y + typed.moveY)), jump: kit.jump || typed.jump, action: kit.action || typed.action, exit: kit.exit || typed.exit });
    watchControls(scene, { scheme: SCHEME, onChange: i => { kit = i; push(); } });
    scene.On("controller-axis-update", ({ detail }) => { if (detail.hand !== HAND.RIGHT) return; const x = calm(detail.x), y = calm(detail.y); if (x === other.x && y === other.y) return; other.x = x; other.y = y; push(); });
    const MOUSE_HAND = HAND.RIGHT, keys = keysOf = makeKeys({ now: () => performance.now(), codes: BS.KeyCode as unknown as Record<string, number>, riding: () => game.slot() >= 0 || game.phase() === "guest" || game.phase() === "watch", air: () => game.inAir(), push: i => { typed = i; push(); }, grip: down => game.grip(down, MOUSE_HAND), flip: on => game.flip(on), use: () => void game.use() });
    const isGrab = (b: number) => b === (BS.ButtonType as unknown as { GRAB_ACTION: number }).GRAB_ACTION;
    scene.On("button-pressed", ({ detail }) => { if (isGrab(detail.button) && !keys.ownGrab()) game.grip(true, Number(detail.side)); });
    scene.On("button-released", ({ detail }) => { if (isGrab(detail.button)) game.grip(false, Number(detail.side)); });
    // who presses what: only the left and right hand's sticks and the buttons A, B, X and Y prove a controller, for the mouse sends "grab" as well
    const pushed = ({ detail }: { detail: { x: number; y: number } }) => { if (Math.hypot(detail.x, detail.y) > .5) device.stick(); }; scene.On("controller-axis-update", pushed);
    scene.On("button-pressed", ({ detail }) => { const b = BS.ButtonType as unknown as Record<string, number>; if (Number(detail.button) === b.PRIMARY || Number(detail.button) === b.SECONDARY) device.stick(); });
    scene.On("key-press", ({ detail }) => { if (Number(detail.key) < 323) device.key(); }); renamed.push(() => game.device());
    scene.On("key-press", ({ detail }) => keys.press(Number(detail.key))); scene.On("key-release", ({ detail }) => keys.release(Number(detail.key))); setInterval(() => keys.tick(), 50);

    // --- friends ---
    let switched = () => {}, toys: Awaited<ReturnType<typeof wireToys>> | null = null, chalk: ReturnType<typeof wireChalk> | null = null, fight: ReturnType<typeof makeFight> | null = null, cards: Awaited<ReturnType<typeof wireCards>> | null = null, panes: ReturnType<typeof wirePanes> | null = null;
    scene.On("one-shot", ({ detail }) => {
        const from = senderOf(scene, detail.fromId);
        if (!from || from.uid === me()?.uid) return;
        const m = readTagged(detail.data, "alp:heat"), beacon = m && readBeacon(m);
        if (beacon) game.friend(from.uid, nameOf(from.name), beacon);
        const c = readTagged(detail.data, "alp:call"), call = c && readCall(c); if (call) game.called(from.uid, nameOf(from.name), call);
        const push = readTagged(detail.data, "alp:shove"), shove = push && readShove(push); if (shove) game.shoved(from.uid, shove);
        const set = readTagged(detail.data, "alp:act"), act = set && readAct(set); if (act) game.acted(act.id);
        if (readTagged(detail.data, "alp:fan")) game.flown();
        const ball = readTagged(detail.data, "alp:ball"); if (ball) game.items.ball(from.uid, ball);
        const used = readTagged(detail.data, "alp:item"); if (used) game.items.item(from.uid, used);
        const struck = readTagged(detail.data, "alp:struck"); if (struck) game.items.struck(from.uid, struck);
        const floor = readTagged(detail.data, GROUND), under = floor && readGround(floor); if (under) game.grounded(from.uid, under);
        const blaze = readTagged(detail.data, FIRE), burns = blaze && readFire(blaze); if (burns) game.fired(from.uid, burns);
        const flies = readTagged(detail.data, UBER), uber = flies && readUber(flies); if (uber) game.ubered(from.uid, uber);
        const held = readTagged(detail.data, GRAB); if (held && Number.isInteger(held.slot) && Number.isInteger(held.k)) game.gripped(from.uid, { slot: Number(held.slot), k: Number(held.k) });
        const sledge = readTagged(detail.data, SLEDGE); if (sledge) game.sled(from.uid, sledge);
        const looks = readTagged(detail.data, WATCH), watches = looks && readWatch(looks); if (watches) game.watched(from.uid, watches);
        const learns = readTagged(detail.data, SCHOOL); if (learns) game.practice.heard(from.uid, learns, nameOf(from.name));
        const guard = readTagged(detail.data, "alp:guard"); if (guard) game.items.guarded(from.uid, guard);
        const snow = readTagged(detail.data, SNOW); if (snow) fight?.heard(from.uid, snow);
        const toy = readTagged(detail.data, "alp:toy"); if (toy) toys?.hear(toy);
        const drawn = readTagged(detail.data, CHALK); if (drawn) chalk?.hear(drawn, from.uid);
        const asks = readTagged(detail.data, HAH); if (asks) cards?.hear(asks, from.uid);
        const wiped = readTagged(detail.data, PANE); if (wiped) panes?.hear(wiped, from.uid);
    });


    // --- the hut: jukebox, curling table, things to pick up (scene parts: tools/HutPlay.cs) ---
    // the app gives a world two radial slots, so music is the jukebox's. Songs: songs.ts
    const files = SONGS.flatMap(s => (s.file ? [{ id: s.file, url: urlOf(s.file) }] : []));
    const cover = makeCover({ sees, put: world.picture, home: on => world.show("CoverHome", on) });
    let step = 0; const rideSong = makeRideSong({
        deck: files.length && world.has("RideDeck") && world.has("Clock") ? audioStreamDeck(scene, world.get("RideDeck"), { graph: "RideDeck", acknowledgementMs: 12_000 }) : Promise.resolve(null),
        tell: (m, v) => tell(m, v), clock: together, volume: () => RIDE[step] ?? 0, warn: text => console.warn(text),
    });
    setInterval(() => rideSong.tick(game.song()), 200);
    const jukebox = await makeJukebox({
        elsewhere: rideSong.on,
        cover: s => void cover.show(coverOf(s)),
        store, storage, riding: () => (rideSong.coming() ? null : ["count", "ride", "done", "guest", "watch"].includes(game.phase()) ? game.mode() : null), first: settings.music ? START : 0, loud: to => { step = to; void tell("Juke:loud", to); }, press: b => void tell(`Juke:${b}`, 1), built: world.music,
        streams: files.length && world.has("Deck") ? audioStreamDeck(scene, world.get("Deck"), { graph: "Deck", acknowledgementMs: 12_000 }).then(deck => musicPlayer([deck], { tracks: files, order: "in-order", fadeSeconds: .8, loadTimeoutMs: 20_000, volume: LOUD[START] })) : Promise.resolve(null),
    });
    for (const [n, press] of [["JukeNext", jukebox.next], ["JukeLouder", jukebox.louder], ["JukeQuieter", jukebox.quieter]] as const) if (world.has(n)) world.get(n).On("click", press);
    if (world.has("Curl")) {
        const curl = await wireCurling({
            store, me: () => me()?.uid ?? "local", isHost: room.isHost, nameOf: uid => nameOf(room.nameOf(uid)), here: uid => room.room().has(uid),
            say: text => world.say("CurlScore", text), tell: (m, v) => scene.SendToVisualScripting(m, v as number), sound: (which, loud = 1) => void tell(`Curl:${which}`, loud),
        });
        world.get("Curl").On("click", curl.press); if (world.has("Fan")) { world.get("Fan").On("click", () => game.flyIn()); world.get("Fan").On("trigger-enter", e => { if (isMe(e)) game.flyIn(true); }); } // jumping into its air switches it on world.get("Curl").On("browser-message", e => curl.hear(String(e.detail))); setInterval(curl.tick, 500);
    }
    toys = await wireToys({ store, tell, origin: HUB, buzz: side => { if (!words.keys) world.buzz(.16, .05, side); }, isHost: room.isHost, has: world.has, shout: m => void scene.OneShot?.(m), on: (n, event, run) => { if (event === "click") world.get(n).On("click", run); else world.get(n).On("browser-message", e => run(e.detail)); } });

    // --- cards at the round table: hahplay.ts and tools/CardBuild.cs ---
    if (world.has("CardBox")) {
        const c = cards = await wireCards({
            store, me: () => me()?.uid ?? "local", isHost: room.isHost, nameOf: uid => nameOf(room.nameOf(uid)), here: uid => room.room().has(uid), free: () => game.phase() === "hut" && !game.aboard() && !travel.busy(),
            shout: m => void scene.OneShot?.(m), say: world.say, show: world.show, place: (n, at, yaw) => world.place(n, at, yaw), sound: which => world.sound(which), buzz: () => { if (!words.keys) world.buzz(.15, .04); },
            hold: text => void scene.SendToVisualScripting("Hand:lay", text), get hint() { return !words.keys ? "Grab the handle to move your cards" : "Point at the handle and press E to move your cards"; },
        });
        world.get("CardConfirm").On("click", c.confirm); world.get("CardHolder").On("browser-message", e => { if (String(e.detail).includes("moved")) c.moved(); });
        world.names(/^Sit\d+_Round$/).slice(0, STUMPS).forEach((n, seat) => world.get(n).On("click", () => c.sit(seat)));
        for (let i = 0; i < CARDS; i++) world.get(`Card${i}`).On("click", () => c.card(i)); for (let i = 0; i < ANSWERS; i++) world.get(`Answer${i}`).On("click", () => c.answer(i));
        world.get("CardBox").On("click", c.join); world.get("CardBox").On("browser-message", e => { if (String(e.detail).includes("far")) c.leave(); });
        setInterval(() => c.tick(), 500);
    }

    // --- the misted panes of the travelling cabin, drawn on with a finger: window.ts and tools/MistBuild.cs ---
    if (world.has("Panes")) {
        const { TRIGGER_ACTION } = BS.ButtonType as unknown as Record<string, number>, MOUSE = 323;
        const p = panes = wirePanes({ shout: m => void scene.OneShot?.(m), tell: (m, v) => scene.SendToVisualScripting(m, v as number), buzz: side => { if (!words.keys) world.buzz(.10, .02, side); } });
        const press = (on: boolean) => (e: { detail: { button: number; side: number } }) => { if (Number(e.detail.button) === TRIGGER_ACTION) p.press(Number(e.detail.side), on); };
        world.get("Panes").On("browser-message", e => p.said(String(e.detail))); const hands = () => void tell("Pane:vr", words.keys ? 0 : 1); hands(); renamed.push(hands);
        scene.On("button-pressed", press(true) as never); scene.On("button-released", press(false) as never);
        scene.On("key-press", e => { if (Number(e.detail.key) === MOUSE) p.press(HAND.RIGHT, true); }); scene.On("key-release", e => { if (Number(e.detail.key) === MOUSE) p.press(HAND.RIGHT, false); });
        setInterval(() => p.tick(travel.inside() ? cabinNo : null), PANE_EVERY);
    }
    // --- chalk on both boards: chalk.ts; the drawings are this page's own picture (tools/ChalkBuild.cs) ---
    if (world.has("Chalk0")) {
        const { sheet, boards: slates } = chalkPlan, local = (p: { x: number; y: number }) => ({ x: p.x - HUB.x, y: p.y - HUB.y }), sheetOf = chalkSheet(scene, sheet, slates.map(s => s.rect), slates);
        const hold = () => !words.keys ? "Write on the board, or hold the trigger" : "Hold the mouse button and draw";
        chalk = wireChalk({
            boards: slates, me: `${(me()?.uid ?? "local").replace(/[^\w-]/g, "").slice(0, 8)}${Math.random().toString(36).slice(2, 6)}`, isHost: room.isHost, ...sheetOf,
            shout: m => void scene.OneShot?.(m), tell, open: (b, on) => { world.show(`ChalkFace${b}`, on); world.faint(slates[b].words, on); },
            hint: (b, pen) => world.say(`ChalkHint${b}`, pen === null ? "Take a stick and draw" : pen === 4 ? "Rub, or press the ledge to wipe all" : hold()),
            buzz: side => { if (!words.keys) world.buzz(.12, .02, side); },
        });
        const c = chalk;
        slates.forEach((_, b) => {
            const board = world.get(`Chalk${b}`), aim = (e: { detail: { point: { x: number; y: number }; side: number } }) => c.aim(b, local(e.detail.point), Number(e.detail.side));
            board.On("pointer-enter", aim); board.On("pointer-move", aim); board.On("pointer-exit", e => c.aim(b, null, Number(e.detail.side))); board.On("click", e => c.click(b, local(e.detail.point)));
            world.get(`ChalkTray${b}`).On("click", e => c.tray(b, local(e.detail.point).x)); world.show(`ChalkFace${b}`, false); world.say(`ChalkHint${b}`, "Take a stick and draw");
        });
        world.get("Chalk0").On("browser-message", e => c.said(String(e.detail)));
        const { TRIGGER_ACTION } = BS.ButtonType as unknown as Record<string, number>, MOUSE = 323, press = (on: boolean) => (e: { detail: { button: number; side: number } }) => {
            if (Number(e.detail.button) === TRIGGER_ACTION) c.press(Number(e.detail.side), on);
        };
        scene.On("button-pressed", press(true) as never); scene.On("button-released", press(false) as never);
        scene.On("key-press", e => { if (Number(e.detail.key) === MOUSE) c.press(HAND.RIGHT, true); }); scene.On("key-release", e => { if (Number(e.detail.key) === MOUSE) c.press(HAND.RIGHT, false); });
        setInterval(() => { if (c.pen() && game.phase() !== "hut") c.drop(); c.tick(); }, SEND_EVERY);
    }

    // --- snowballs: on the terrace fight.ts, on the way down items.ts; both fly in the graph of AL_Snow (tools/SnowBuild.cs) ---
    if (world.has("Snow")) {
        const MOUSE = 323;
        const f = fight = makeFight({
            plan: { heaps: [...fightPlan.heaps, ...fightMore.balls], targets: [...fightPlan.targets, ...fightMore.targets] }, ring: toy => toys?.ring(toy), cheer: name => { world.say("FightHit", `HIT!\n<size=55%><color=#FFFFFF>${name}</color></size>`); world.sound("trick1"); }, tell: (m, v) => scene.SendToVisualScripting(m, v as number), shout: m => void scene.OneShot?.(m), me: () => me()?.uid ?? "local", name: uid => nameOf(room.nameOf(uid)), now: () => performance.now() / 1000,
            others: () => Object.values(scene.users).flatMap(u => (u?.uid && u.uid !== me()?.uid ? [u.uid] : [])), free: () => game.phase() === "hut" && !game.aboard() && !travel.busy(), on: () => settings.items !== false, say: text => world.say("FightSign", text), buzz: (amp, s, side) => world.buzz(amp, s, side), took: () => { if (chalk?.pen()?.real === null) chalk.drop(); }, vr: () => !words.keys,
        });
        world.get("Snow").On("browser-message", e => { const text = String(e.detail); f.hear(text); game.items.hear(text); });
        for (const i of [0, 1]) if (world.has(`ChalkTray${i}`)) world.get(`ChalkTray${i}`).On("click", () => f.drop());
        scene.On("key-press", e => { if (Number(e.detail.key) === MOUSE) f.click(); });
        setInterval(f.tick, 100);
        // a room that wants none of it plays without: nothing to pick up, and nobody's snowball hits. The switch belongs to the table
        const shown = switched = () => world.say("ItemSwitchText", `POWER-UPS + SNOWBALLS\n<b><color=${settings.items === false ? "#FFFFFF88>OFF" : "#FFD640>ON"}</color></b>`); shown();
        if (world.has("ItemSwitch")) world.get("ItemSwitch").On("click", () => { if (!game.idle() || !game.touch()) return; settings.items = settings.items === false; keep(); table.choose({ items: settings.items }); world.sound("click"); shown(); });
    }

    void world.pinHands();
    // --- the mountain radio: radio.ts, tools/RadioBuild.cs ---
    const radio = world.has("Radio") ? makeRadio({ tell, storage, say: (a, b) => game.news(a, b, 6, true), warn: text => console.warn(text) }) : null; let onAir: number | null = null;
    // --- the board TRICK SCHOOL: every trick, and this player's own way to steer, kept on their device (school.ts, tools/SchoolBuild.cs). Nobody else sees what they press ---
    board = world.has("SchoolName") ? makeSchool({
        say: world.say, show: world.show, tell: (what, v) => tell(`School:${what}`, v), now: Date.now, me: () => ({ career: game.progress.career, landed: game.progress.landed, body: settings.body, steady: settings.steady, radio: !!radio?.wanted() }),
        steer(body) { settings.body = body; keep(); game.settings(); }, steady(on) { settings.steady = on; keep(); game.settings(); } /* the view stays upright through flips */, radio: on => radio?.set(on),
    }, words) : null;
    if (board) for (const name of world.names(/^School(Tab|Key|Tile|Body|Steady|Radio)\d*(_\d+)?$/)) world.get(name).On("click", () => { if (!board.press(name)) return; world.sound("click"); const lesson = board.at().page ? rampLesson(board.trick().id) : null; if (lesson) game.practice.take(lesson); }); // the trick ramp begins with the trick picked here
    if (board) renamed.push(() => board.words(words));
    // the switch on its plank, headset only: on, the player stands on their board before it with the five grab places out, to be put by hand; off or a jump ends it (tools/GrabKeyBuild.cs)
    if (world.has("SchoolGrab")) { const write = (on: boolean) => world.say("SchoolGrabText", `SET GRAB\nPOINTS\n<color=${on ? "#7CFF8A>ON" : "#FFC430>OFF"}</color>`); let lit = false; write(lit); setInterval(() => { if (game.setting() !== lit) write(lit = !lit); }, 200); world.get("SchoolGrab").On("click", () => { world.sound("click"); game.configure(); }); }
    let schoolUp = true; setInterval(() => {
        game.tick(); dress(); board?.tick(); radio?.tick(onAir = spotOf(game.phase(), game.slope(), game.practice.on() || game.practice.inTunnel(), onAir)); if (schoolUp !== maps.hut.ready()) { world.show("Practice", schoolUp = !schoolUp); world.show("Fan", schoolUp); } if (game.phase() !== "hut") spot?.forget(); // carried away from the table
        const chosen = table.tick(game.idle()); if (chosen) { settings.items = chosen.items; switched(); game.shows(chosen); }
    }, 100);
    console.log(`Alpspace ready: ${store.shared ? "shared room" : "on your own"}`);
}
void boot().catch(error => console.error("Alpspace could not start", error));
