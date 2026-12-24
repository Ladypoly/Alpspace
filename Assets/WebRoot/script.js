/*! Built with AltspaceVR-Kit v0.73.0 - github.com/Guappa/AltspaceVR-Kit */
/*! Built against com.sidequest.creator-sdk 4.0.49 */
"use strict";
(() => {
  var __defProp = Object.defineProperty;
  var __defNormalProp = (obj, key, value) => key in obj ? __defProp(obj, key, { enumerable: true, configurable: true, writable: true, value }) : obj[key] = value;
  var __name = (target, value) => __defProp(target, "name", { value, configurable: true });
  var __publicField = (obj, key, value) => __defNormalProp(obj, typeof key !== "symbol" ? key + "" : key, value);

  // node_modules/altspacevr-kit/dist/src/text.js
  var TEXT = {
    music: {
      unavailable: "Music: this app has no audio stream bridge. Update the app and rejoin to enable the world's music controls.",
      missing: /* @__PURE__ */ __name((name) => `Music: "${name}" has no Audio Stream component. Add the stream and its envelope graph in Unity, keep the holder active at load, and upload the scene.`, "missing"),
      disposed: "Music: this deck has been disposed and cannot play again. Bind a new deck when rebuilding the player's controls.",
      noEnvelope: /* @__PURE__ */ __name((graph) => `Music: "${graph}" did not confirm its fade. Check its Return ID, completion message and active graph holder, then rejoin.`, "noEnvelope"),
      badSetup: "Music: supply a non-empty playlist with unique ids, HTTP(S) URLs and positive durations where known; use non-negative fade seconds and a positive load timeout. Check the world's music configuration.",
      loadingTimedOut: "the stream did not start before the load timeout",
      exhausted: "Music stopped because every attempted track failed. Check the uploaded audio URLs and supported formats, then press Play to retry.",
      failed: /* @__PURE__ */ __name((track, reason) => `Music could not play "${track}" (${reason}). Check the connection, uploaded URL and audio format; press Play to retry.`, "failed")
    },
    pageControls: {
      badRange: "Page slider: the minimum must be below the maximum and the step must be positive, all finite numbers. Check the world's slider range."
    },
    soundGroups: {
      feature: "Sound groups",
      badGroups: "Sound groups: provide at least one group, each with a unique non-empty name. Use the same names in the world's controls and sound bindings."
    },
    audioCues: {
      badSetup: "Sound cues: ids must be unique, durations positive, and gaps and cooldowns non-negative finite seconds. Check the world's cue table before scheduling sounds."
    },
    ambience: {
      badChannels: "Ambience: channels need unique names, graph names and gains from 0 to 1. Check the world's channel table and graph Return IDs.",
      badChannel: /* @__PURE__ */ __name((name) => `Ambience: "${name}" is unknown or its gain is outside 0 to 1. Use a configured channel and a finite gain in that range.`, "badChannel")
    },
    localSession: {
      cancelled: /* @__PURE__ */ __name((purpose) => `${purpose} stopped while multiplayer was joining. Rejoin the room to start it again.`, "cancelled"),
      timeout: /* @__PURE__ */ __name((purpose) => `${purpose} could not find a joined multiplayer identity before the wait ended. Check the connection and rejoin the room.`, "timeout")
    },
    pageScreens: {
      noTransform: "the screen has no Transform bridge handle",
      unavailable: /* @__PURE__ */ __name((name, reason) => `Screen ${name} cannot map clicks (${reason}). Check its BS Object Id and update the app, then rejoin.`, "unavailable")
    },
    scene: {
      missingObject: /* @__PURE__ */ __name((name, purpose) => `Scene: no "${name}" object in the scene (${purpose}).`, "missingObject"),
      missingObjects: /* @__PURE__ */ __name((missing, total, first, purpose) => `Scene: ${missing} of ${total} objects missing, the first is "${first}" (${purpose}).`, "missingObjects"),
      otherBuild: /* @__PURE__ */ __name((stampName) => `Scene: this page was built for the scene that carries "${stampName}", and the loaded one doesn't (the app keeps a built scene cached for a few minutes after an upload, or the scene generator didn't run before the build). Rejoin in a few minutes; if it stays, stamp the scene with the world's generator, rebuild the page and upload both.`, "otherBuild")
    },
    sceneExport: {
      otherFormat: /* @__PURE__ */ __name((found, expected) => `Scene export: the page's sceneExport module is format ${found} and this kit reads format ${expected}, so its objects can't be trusted. Rerun the export from the kit's Unity tools at the same tag the page pins (Tools > AltspaceVR-Kit > Export scene objects to the page) and rebuild the page.`, "otherFormat"),
      unknownKind: /* @__PURE__ */ __name((name, kind) => `Scene export: "${name}" has kind "${kind}", which the page can't bind. Fix the marker's kind in Unity and rerun the export rather than editing the generated file.`, "unknownKind"),
      badPose: /* @__PURE__ */ __name((name) => `Scene export: "${name}" carries a position or rotation that isn't a finite number, so the file was edited by hand or written by another tool. Rerun the export from Unity.`, "badPose"),
      unsorted: "Scene export: the objects aren't sorted by name, so the file wasn't written by the kit's export and its diffs won't read cleanly. Rerun the export from Unity rather than editing the file.",
      sharedName: /* @__PURE__ */ __name((name) => `Scene export: two objects are named "${name}", so one(name) can't tell them apart. Give one marker its own name in Unity and rerun the export.`, "sharedName"),
      sharedPath: /* @__PURE__ */ __name((path) => `Scene export: two entries point at "${path}", so the page would bind both names to one object. Rerun the export from Unity, which refuses that.`, "sharedPath"),
      notExported: /* @__PURE__ */ __name((name) => `Scene export: the page asks for "${name}", which the export doesn't hold (renamed or unmarked in Unity since). Mark the object again or change the page's name, then rerun the export.`, "notExported"),
      missingObject: /* @__PURE__ */ __name((name, path) => `Scene export: "${name}" is exported at "${path}", and the loaded scene has no object there carrying a BS Object Id. The scene changed after the export, or the object is switched off at load: rerun the export from Unity, rebuild the page and upload both.`, "missingObject"),
      missingAtRuntime: /* @__PURE__ */ __name((missing, total, firstPath, sceneFile) => `Scene export: ${missing} of ${total} exported objects aren't in the loaded scene, the first at "${firstPath}" (exported from ${sceneFile}). The scene changed since the export, or the app still has the previous upload cached: rerun the export, rebuild and upload both, and rejoin in a few minutes.`, "missingAtRuntime"),
      ambiguousObject: /* @__PURE__ */ __name((name, path) => `Scene export: "${name}" is exported at "${path}", and more than one object in the loaded scene sits at that path carrying a BS Object Id, so the page won't guess which is meant. The scene changed after the export, which refuses a shared path: rename one in Unity, rerun the export, rebuild the page and upload both.`, "ambiguousObject"),
      ambiguousAtRuntime: /* @__PURE__ */ __name((ambiguous, total, firstPath, sceneFile) => `Scene export: ${ambiguous} of ${total} exported objects share their path with another object in the loaded scene, the first at "${firstPath}" (exported from ${sceneFile}), so the page binds none of them. The scene changed since the export, or the app still has the previous upload cached: rerun the export, which names the clash, rebuild and upload both, and rejoin in a few minutes.`, "ambiguousAtRuntime")
    },
    placement: {
      moveFailed: /* @__PURE__ */ __name((name, reason) => `Object ${name}: the app wouldn't move it (${reason}), so it stays where it was until the next move. Check it carries a BS Object Id and isn't removed from the scene, then rejoin.`, "moveFailed")
    },
    shows: {
      badStart: /* @__PURE__ */ __name((startedAt) => `Show: its start (${startedAt}) isn't a time in milliseconds, so there is no moment to play from. Pass timelineStartedAt's result, built from a record whose stampedAt is Date.now() and whose leadSeconds is a number.`, "badStart")
    },
    checks: {
      bundleMissing: /* @__PURE__ */ __name((bundlePath) => `Build stamp (optional report): no page bundle at ${bundlePath}, so its build stamp wasn't checked. Build the page (npm run build in page/) or pass the path of the script.js the Builder uploads.`, "bundleMissing"),
      bundleUnstamped: /* @__PURE__ */ __name((name, firstLine) => `Build stamp (optional report): ${name} starts with "${firstLine.slice(0, 60)}" rather than the kit's build banner, so a copy of this page a player still runs from cache can't tell it is stale: it keeps hosting beside the new upload and takes requests meant for it, and watchForUpdates never asks its players to rejoin. Have the world's build script write buildBanner(stamp) as the bundle's first line, with a new id and builtAt each build (docs/page-package.md, Each build knows itself), then build again.`, "bundleUnstamped"),
      bundleStampUnreadable: /* @__PURE__ */ __name((name, firstLine) => `Build stamp (optional report): ${name} starts with a build banner whose stamp doesn't read ("${firstLine.slice(0, 80)}"), so pages treat it as unstamped and a stale cached copy can keep hosting. A stamp needs an id of 1 to 64 characters, builtAt as a number and compatibility as a whole number: write it with buildBanner(stamp) and build again.`, "bundleStampUnreadable"),
      kitFeatureReimplemented: /* @__PURE__ */ __name((lines) => `Kit features (optional suggestion): ${lines.length} line(s) do by hand what a kit feature already does (an owner check beside SetActive, a one-shot request loop that writes shared state). The feature also handles what a hand-written version usually misses: a room not yet known, a private instance's creator, a host that changes, lost or repeated presses. Tell the creator the kit has one, what it does and how it is wired (the skill named on the line says), and let them choose. A line that stays as it is takes a "kit-feature-exception: <why>" comment.
${lines.map((line) => `  ${line}`).join("\n")}`, "kitFeatureReimplemented"),
      deviceClockTiming: /* @__PURE__ */ __name((lines) => `Shared clock (optional report): ${lines.length} line(s) share or schedule a time read off this device's clock (Date.now, performance.now, new Date), which can be seconds or minutes off another player's, so players fall out of step or skip the event. Pages have no shared clock: time a one-off event with the kit's shared-event record (newSharedEvent, onMyClock, runSharedEvent; write-the-page-script, Shared time), and run a loop every player sees in the scene on Sync Loop or Spline Clock Rider. A line that is right as it is takes a "shared-clock-exception: <why>" comment.
${lines.map((line) => `  ${line}`).join("\n")}`, "deviceClockTiming")
    },
    store: {
      retrying: /* @__PURE__ */ __name((feature, path) => `${feature}: the server is limiting writes to "${path}" (rate_limited); the latest value waits and retries while this page may still write it. Give the connection a moment to catch up.`, "retrying"),
      readFailed: /* @__PURE__ */ __name((feature, path, reason) => `${feature}: could not read "${path}" (${reason}); it starts empty.`, "readFailed"),
      writeFailed: /* @__PURE__ */ __name((feature, path, reason) => `${feature}: the app refused to share "${path}" (${reason}), so the change is dropped for everyone; the SDK's space-state Errors list what the code means.`, "writeFailed"),
      writeLocal: /* @__PURE__ */ __name((feature, path) => `${feature}: no shared state here (Play mode without local multiplayer), so "${path}" changes on this client only.`, "writeLocal"),
      unavailable: /* @__PURE__ */ __name((reason, keptLocally) => `Shared state unavailable (${reason}), so ${keptLocally} stay on this client.`, "unavailable"),
      keyRefused: /* @__PURE__ */ __name((feature, path, problem) => `${feature}: "${path}" is not a key the app accepts (${problem}), so this write is dropped here and on every page, and further writes to it are dropped without another line. Build the part from keyPart(text), which turns text too long for a part into the same short hash on every page, and keep the original in the value.`, "keyRefused")
    },
    stateKeys: {
      emptyPart: "a dotted part is empty, from a doubled or trailing dot or an empty name",
      prototypePart: /* @__PURE__ */ __name((part) => `the part "${part}" names a JavaScript object's prototype, which every page would read back as part of every object; pass a player-chosen name through keyPart`, "prototypePart"),
      partTooLong: /* @__PURE__ */ __name((part, limit) => `the part "${part}" has ${part.length} characters, over the ${limit} a part may hold`, "partTooLong"),
      encodedPartTooLong: /* @__PURE__ */ __name((part, bytes, limit) => `the part "${part}" holds characters the app encodes and takes ${bytes} UTF-8 bytes, over the ${limit} such a part may hold`, "encodedPartTooLong"),
      tooManyParts: /* @__PURE__ */ __name((count, limit) => `the key has ${count} dotted parts, over the ${limit} a key may hold`, "tooManyParts"),
      unpairedSurrogate: /* @__PURE__ */ __name((part) => `the part "${part}" holds half of a UTF-16 surrogate pair, which the app cannot encode apart from any other half`, "unpairedSurrogate"),
      keyTooLong: /* @__PURE__ */ __name((length, limit) => `the key takes ${length} characters as the app sends it (a part with characters outside A-Z a-z 0-9 _ - @ goes as ':' and the base64url of its UTF-8, a third longer), over the ${limit} a whole key may hold`, "keyTooLong")
    },
    savedChoices: {
      resetNotCount: /* @__PURE__ */ __name((key, field, value) => `savedChoices "${key}": resetAt.${field} is ${String(value)}, not a whole count. resetAt names the settings version at which saved choices of a field reset, so give it a whole number, one above the highest version used so far (2 for the first reset).`, "resetNotCount")
    },
    requests: {
      choosingHost: "Requests: the room is still choosing who runs the game; this press goes to them once they're chosen.",
      ownershipSlow: /* @__PURE__ */ __name((seconds) => `Requests: the app hasn't said within ${seconds} s whether this page owns the world (its room info and role token are slow or failing), so this page's own owner-only presses, while it hosts, are served as a non-owner's and refused. Rejoin the world if the owner's controls should work here.`, "ownershipSlow"),
      hostUnreachable: /* @__PURE__ */ __name((reason) => `Requests: could not reach the host (${reason}); press again in a moment.`, "hostUnreachable"),
      resent: /* @__PURE__ */ __name((seconds) => `Requests: what a press asked for hasn't appeared within ${seconds} s (a lost message or a slow host), so it goes to the host again.`, "resent"),
      tooMany: /* @__PURE__ */ __name((name, uid, perSecond) => `Requests: ${name} (${uid}) is sending more than ${perSecond} presses a second, faster than the world's own pages pace them; the host drops the extra ones and logs this once until they go quiet.`, "tooMany"),
      watchOnly: "Requests: this page only watches, as the world was updated to a build it can't play along with; rejoin the world to play."
    },
    pools: {
      effectFailed: /* @__PURE__ */ __name((name, reason) => `Effect ${name}: the app wouldn't switch it on or off (${reason}), so this burst may not show, or may stay on until the pool comes round to it again. Check it carries a BS Object Id and is switched on in the scene at load.`, "effectFailed"),
      soundFailed: /* @__PURE__ */ __name((name, reason) => `Sound ${name}: the app wouldn't move the pooled source (${reason}), so this sound wasn't played. Check the source carries a BS Object Id, and the page's capabilities line for missing placement or sound members.`, "soundFailed")
    },
    comfort: {
      label: "Comfort settings",
      watcherFailed: /* @__PURE__ */ __name((reason) => `Comfort settings: one part of the world threw while taking a player's new choices (${reason}), so that part may still follow the old ones; the rest were told. Look for the watch callback that throws in the page's own code.`, "watcherFailed")
    },
    presence: {
      callbackTaken: /* @__PURE__ */ __name((callback) => `Zone reports: the callback "${callback}" is already reserved by another script. Choose a different callback name in the page and its graph.`, "callbackTaken"),
      recheckFailed: /* @__PURE__ */ __name((name, reason) => `Zone ${name}: the app wouldn't switch it off and on to find a player already standing in it (${reason}), so one standing there counts only once they step out and back in. Check the zone's BS Object Id, then rejoin.`, "recheckFailed")
    },
    roles: {
      noToken: /* @__PURE__ */ __name((reason) => `Role: the app gave this page no role token (${reason}; a guest, SDK Play mode or a space still loading gets none), so this player isn't taken as the world's owner here. The owner's controls show in the published world, signed in to SideQuest.`, "noToken")
    },
    scores: {
      // the app's own words when SDK Play mode refuses a role token, which the page reads to tell Play mode apart
      appPlayModeWords: "not available in this build",
      playMode: "Scores: SDK Play mode gives the page no role token, so runs and saves aren't sent to the world's server here; the game plays on. Publish the world to try them.",
      noToken: /* @__PURE__ */ __name((reason) => `Scores: the app gave this page no role token (${reason}; a guest or a space still loading gets none), so the world's server can't tell who this player is and keeps nothing for them. Sign in to SideQuest, or try again once the space has loaded.`, "noToken"),
      unreachable: /* @__PURE__ */ __name((url, reason) => `Scores: could not reach the world's server at ${url} (${reason}; no connection, the server asleep or down, or its allowed address not this world's). Try again in a moment; if it stays, check the server is running and its WORLD_ORIGIN.`, "unreachable"),
      refused: /* @__PURE__ */ __name((code, detail, reason) => `Scores: the world's server turned the request down (${code}): ${detail}${reason ? ` Reason: ${reason}.` : ""}`, "refused"),
      serverError: /* @__PURE__ */ __name((status) => `Scores: the world's server answered HTTP ${status} without saying why (a crash or a proxy in front of it). Try again in a moment; if it stays, read the server's log.`, "serverError"),
      unreadableAnswer: /* @__PURE__ */ __name((path) => `Scores: the world's server answered ${path} in a shape this page can't read (a server and page from different kit versions). Deploy the server from the kit tag the page pins.`, "unreadableAnswer"),
      unreadableSave: /* @__PURE__ */ __name((slot) => `Scores: the save in "${slot}" is no longer valid JSON, so it loads as empty; the next save replaces it.`, "unreadableSave"),
      unsavable: /* @__PURE__ */ __name((slot) => `Scores: the data for save slot "${slot}" has no JSON form (undefined, a function or a symbol), so nothing is sent; save an object, array, string, number or boolean.`, "unsavable"),
      savingCrashed: /* @__PURE__ */ __name((reason) => `Scores: a save failed on an error in the page (${reason}); later saves still go up. The error follows this line.`, "savingCrashed"),
      saveFailed: "Your progress wasn't saved just now. It saves again the next time it changes, so keep playing.",
      saveOffInPlayMode: "Saving is off in Play mode; publish the world to keep progress.",
      saveRefused: "The world didn't accept that progress, so your last save stands. Rejoin to carry on from it."
    },
    room: {
      hostRuns: /* @__PURE__ */ __name((who, uid) => `Host: ${who} (${uid}) runs the game`, "hostRuns"),
      thisPlayer: "this player",
      hostSilent: /* @__PURE__ */ __name((name, seconds) => `Host: nothing heard from ${name} for ${seconds} s (a stalled page or a headset taken off); this player takes over running the game.`, "hostSilent"),
      leftBehind: /* @__PURE__ */ __name((name, uid) => `Room: nobody here is running the game ${name} (${uid}) last ran, and it has gone quiet (a crash or a closed app leaves it behind), so this player starts a fresh game.`, "leftBehind"),
      neverRun: "Room: nobody else is here and no host has stamped this room yet, so this player starts a fresh game.",
      resetLeftToNewer: "Room: this page can't follow the room's build, so it leaves the game as it stands for a page that can rather than starting a fresh one.",
      claimLost: /* @__PURE__ */ __name((name, uid) => `Host: ${name} (${uid}) ran the game too (a split connection healing, or a stall long enough to be taken over from) and holds the last claim, so this player hands over and follows their game.`, "claimLost"),
      noHost: "no host",
      claimRefused: /* @__PURE__ */ __name((name, uid) => `Host: a claim naming ${name} (${uid}) was refused while this player runs the game; a cheat or a broken page is the likely cause. This player writes its own uid back; rejoin if the page keeps claiming.`, "claimRefused"),
      handoverMissed: /* @__PURE__ */ __name((reason) => `Host: could not send the handover (${reason}; a lost connection or a closing page). The current host keeps running; rejoin if the room stops responding.`, "handoverMissed"),
      newerBuildHosts: /* @__PURE__ */ __name((name, uid) => `Host: ${name} (${uid}) is on a newer build of this world and has caught up with the game, so they run it and this player follows.`, "newerBuildHosts")
    },
    updates: {
      kitCredit: /* @__PURE__ */ __name((version, link) => `/*! Built with AltspaceVR-Kit v${version} - ${link} */`, "kitCredit"),
      sdkLine: /* @__PURE__ */ __name((sdkPackage, version) => `/*! Built against ${sdkPackage} ${version} */`, "sdkLine"),
      compatible: /* @__PURE__ */ __name((buildId) => `Update: this world was updated (build ${buildId}) and the room can carry on with it, so this page plays on. A page never reloads itself, as the app would reload the whole space; rejoin the world to pick the update up.`, "compatible"),
      incompatible: /* @__PURE__ */ __name((buildId) => `Update: this world was updated (build ${buildId}) in a way this page's build can't follow (shared state or rules changed), so it only watches. Rejoin the world to keep playing.`, "incompatible"),
      noBanner: /* @__PURE__ */ __name((url) => `Update check: the first line of ${url} carries no build stamp, so this page can't tell when the world is updated. Build the world with a build script that writes the kit's build banner.`, "noBanner"),
      unstreamed: "Update check: this app hands the page the live script without a readable body, so the page can't read its build stamp and never learns of an update, as a newer player's announcement alone proves nothing. Rejoin the world to pick an update up.",
      storedNewer: /* @__PURE__ */ __name((stored, mine) => `Update: this world's stored game was written by a newer build (compatibility ${stored}, this page has ${mine}), so this page only watches. Rejoin the world to keep playing.`, "storedNewer"),
      checkFailed: /* @__PURE__ */ __name((url, reason) => `Update check: could not read ${url} (${reason}); this page carries on and tries again at the next check.`, "checkFailed")
    },
    versions: {
      notLines: /* @__PURE__ */ __name((version) => `Version board: the notes for ${version} aren't a list of one-line texts (a patch's line written as a list, or a line break inside a note). Write each note as one line, and a patch's as a single text, then build again.`, "notLines"),
      noNotes: /* @__PURE__ */ __name((version) => `Version board: there are no notes for ${version}, so its board would show the version alone. Add an entry for its minor to the world's notes file (what players see or can do since the last one, in their words), then build again.`, "noNotes"),
      tooManyNotes: /* @__PURE__ */ __name((version, lines, fit) => `Version board: ${version} has ${lines} notes and its board holds ${fit}. Keep the ones players notice most, then build again.`, "tooManyNotes"),
      noteTooLong: /* @__PURE__ */ __name((line, fit) => `Version board: the note "${line}" runs past the ${fit} characters a board line holds. Say it shorter, then build again.`, "noteTooLong")
    },
    owned: {
      watchOnly: /* @__PURE__ */ __name((feature, path) => `${feature}: this page only watches, as it can't follow the room's build, so it leaves "${path}" to the room's host. Rejoin the world to play.`, "watchOnly"),
      restored: /* @__PURE__ */ __name((feature, path) => `${feature}: "${path}" was changed by someone other than the host (a broken or modified page, or a second host as a split connection heals), so the host writes its own value back. During a host dispute it writes each key back at most once a second; rejoin if the game stays out of sync.`, "restored")
    },
    ui: {
      radialFull: /* @__PURE__ */ __name((label, taken, slots) => `Radial menu: no slot left for "${label}"; the app gives a world ${slots} and ${taken.map((name) => `"${name}"`).join(" and ")} hold them. Move one of these jobs onto a panel's button, as players can hide radial buttons anyway.`, "radialFull"),
      radialFailed: /* @__PURE__ */ __name((label, reason) => `Radial menu: the app turned down the "${label}" button (${reason}), so the radial menu may not show it as the page asks. Check the page's capabilities line for a missing world-option or object API, and Player.log for the app's own error.`, "radialFailed"),
      fitStepTooSmall: /* @__PURE__ */ __name((step) => `Theme: fit.step is ${step}, so a board that doesn't fit would never shrink its text to the readable size. Set fit.step to a share of full size of at least 0.01, such as the default 0.1.`, "fitStepTooSmall"),
      notRemembered: /* @__PURE__ */ __name((label, reason) => `${label}: this device won't keep the setting (${reason}), so it starts from its default on each visit.`, "notRemembered"),
      titleTooWide: /* @__PURE__ */ __name((title, width) => `Offer card: the title "${title}" runs past the ${width} px a card's title row holds and would be cut short. Say it in fewer or shorter words.`, "titleTooWide"),
      wordTooWide: /* @__PURE__ */ __name((word, words, width) => `Offer card: "${word}" in "${words}" is wider than the card's ${width} px and can't wrap. Use a shorter word.`, "wordTooWide"),
      wordsTooTall: /* @__PURE__ */ __name((title, rows, limit) => `Offer card: "${title}"'s line and notes wrap to ${rows} rows, past the ${limit} its menu's panel holds, so the last would hang below the panel. Shorten them, or raise the theme's sizes.offerWordRows together with the menu panel's height.`, "wordsTooTall")
    },
    capabilities: {
      line: /* @__PURE__ */ __name((present, missing) => `[capabilities] present: ${present.join(", ") || "none"}; missing: ${missing.join(", ") || "none"}`, "line"),
      missing: /* @__PURE__ */ __name((capability, members, without) => `[capabilities] ${capability}: this app's page API has no ${members.join(", ")}, so ${without} An app or SDK update changed it; check the world's SDK watch report.`, "missing"),
      // what a player loses, or what the page does instead, when the app lacks a capability
      without: {
        vectors: "nothing the page places, turns or colours can be built, and the page stops.",
        roomEvents: "the page hears nothing from the room: no joins, no shared state, no messages.",
        sceneObjects: "the page finds none of the world's objects, so nothing in the scene moves or changes.",
        objectPaths: "the page can't find an object by its place in the hierarchy, so objects sharing a name can't be told apart.",
        spaceState: "shared state stays on each player's own screen and nothing is kept for a joiner.",
        spaceStateListing: "a page can't read all shared keys at once or clear one, so claims and queues built on them stay off; update the app.",
        userState: "the page can't publish or read players' own values, so no dealer can seal a hand to anyone.",
        oneShots: "players' presses never reach the host, so only the host's own presses act.",
        roleToken: "nobody is taken as the world's owner, so owner controls stay hidden.",
        roomInfo: "the page can't tell which room this is or who runs it, so objects shown only to some players or rooms stay hidden.",
        teleport: "the page can't move a player, so a player stays where they stand.",
        spawnPoint: "the page can't move the spawn point, so arrivals land where the world's altvr.app settings put them.",
        graphMessages: "the page can't hand work to the scene's graphs, so it does that work itself, call by call.",
        toasts: "the page's notices (a player arriving) go through the scene's toast graph, or don't show where the world has none.",
        xpGrants: "the world's XP rewards are never sent, so players earn no XP here.",
        xpStatus: "the page can't read what a player can still earn, so no reward reads as earnable, while grants still go out.",
        inputNames: "the page can't read the app's numbers for those keys, buttons or hands, so control bindings that name them do nothing and a rider steers with the rest.",
        inputBlocking: "the page blocks only the controls it can, so a rider's stick, buttons, stick clicks or trigger may also do the app's own moving, turning, running, jumping, teleporting, recentring or grappling.",
        objectPlacement: "the page can't move, turn, show or hide anything in the scene.",
        grabRelease: "the page can't make a player let go of a held object, so someone who grabs a mount's steering wheel without riding it keeps hold of their own copy; it still steers nothing.",
        clickTargets: "the page can't move an object onto the UI layer or give it a collider, so an object it makes clickable takes no click.",
        syncedOwnership: "the page can't tell whether this player owns a synced object, so work it leaves to the object's owner never runs.",
        objectComponents: "the page can't reach sounds and bodies or add its own parts, so they stay silent or missing.",
        lights: "scene lights keep their built colour and brightness, so a player's light settings don't change them.",
        objectEvents: "zones, clicks and world options never reach the page.",
        componentLookup: "colour tints and animation controls are skipped, and particle effects switch off at once instead of dying down.",
        screenTransforms: "page-drawn screens cannot map world clicks to their controls.",
        rendererColours: "colour tints are skipped.",
        particleStops: "particle effects switch off at once instead of dying down.",
        animatorBools: "animations keep their default controller state; update the app to enable page-controlled transitions.",
        animatorFades: "animations can't be crossfaded to a shared moment, so page-driven characters stay in their default state; update the app.",
        sounds: "no sound the page plays is heard.",
        audioStreams: "streamed music controls are unavailable; update the app and rejoin.",
        playerPhysics: "areas that change how a player moves (ice, mud) feel like ordinary ground.",
        bodies: "a moving body set going by the page doesn't keep its place.",
        headAttachments: "notices pinned to a player's view don't show.",
        headWear: "things a player puts on their head (headphones, hats) stay in the hand.",
        sceneSettings: "the world can't change what a player hears or may do, such as how far voices carry.",
        billboards: "a menu that orbits its spot doesn't turn to face a viewer.",
        worldOptions: "the radial menu's options don't show.",
        panels: "boards and menus don't show.",
        panelWidgets: "panel words, buttons, toggles, sliders, bars or cards don't show."
      }
    },
    snapshots: {
      updateMissed: /* @__PURE__ */ __name((reason) => `Snapshot: the other players missed one update (${reason}); the next one carries it all.`, "updateMissed"),
      tooLarge: /* @__PURE__ */ __name((bytes, limit) => `Snapshot: an update of ${bytes} bytes is over the app's ${limit}-byte limit for one message, so it was kept back and the other players' copies stop following the host. Split the world's snapshot into parts that each fit, or send less in it.`, "tooLarge"),
      unreadable: /* @__PURE__ */ __name((field) => `Snapshot: the host packed a "${field}" its readers reject, so every other player's copy stops at the last good snapshot. Find what puts a value of the wrong kind in "${field}" (a NaN, a negative count, text outside its list) and fix it at its source.`, "unreadable"),
      beatMissed: /* @__PURE__ */ __name((reason) => `Snapshot: the other players missed one heartbeat from the host (${reason}); the next one follows shortly.`, "beatMissed")
    },
    sessions: {
      tooLarge: /* @__PURE__ */ __name((kind, bytes, limit) => `Session: a ${kind} message of ${bytes} bytes is over the app's ${limit}-byte limit for one message, so it was kept back and the watching pages will ask again. Keep the game's inputs small (a number or a short list).`, "tooLarge"),
      sendMissed: /* @__PURE__ */ __name((reason) => `Session: a message to the watching pages didn't go out (${reason}); they notice the gap and ask for what they missed.`, "sendMissed"),
      tooLate: /* @__PURE__ */ __name((session) => `Session ${session}: an input arrived for a tick older than any state this page kept, so it asks the player's page for a snapshot.`, "tooLate"),
      diverged: /* @__PURE__ */ __name((session, tick) => `Session ${session}: this page's copy differs from the player's at tick ${tick} (a game step that isn't deterministic, or a lost input), so it asks for a snapshot. If this repeats, run the game's determinism test.`, "diverged"),
      farBehind: /* @__PURE__ */ __name((session, ticks) => `Session ${session}: this page is ${ticks} ticks behind the player (a stalled page or a slow device), so it asks for a snapshot rather than replaying them all.`, "farBehind"),
      snapshotUnreadable: /* @__PURE__ */ __name((session) => `Session ${session}: the player's snapshot didn't load (a page on another build of the game), so this page keeps its own copy and asks again.`, "snapshotUnreadable"),
      snapshotTooLarge: /* @__PURE__ */ __name((session, parts, most) => `Session ${session}: the game's saved state needs ${parts} one-shot parts, over the ${most} a snapshot may take, so pages joining late can't load it. Keep the game's save small (whole numbers in a flat list).`, "snapshotTooLarge")
    },
    stations: {
      turnedDown: /* @__PURE__ */ __name((want, station, name) => `Station ${station}: the host turned down ${name}'s ${want} (the machine is busy, the player holds another one, or the request names a run that has moved on).`, "turnedDown"),
      freed: /* @__PURE__ */ __name((station, name) => `Station ${station}: the host frees the machine ${name === "" ? "" : `${name} held `}(game over long enough, the player gone, silent or idle).`, "freed"),
      submitted: /* @__PURE__ */ __name((station, run) => `Station ${station}: run ${run} is over and goes to the world's score server, which replays it to count the score.`, "submitted"),
      capped: /* @__PURE__ */ __name((station, run, ticks) => `Station ${station}: run ${run} reached the game's cap of ${ticks} ticks, so it ends where it stands and scores what it has, as the score server's replay does.`, "capped"),
      holdsAnother: /* @__PURE__ */ __name((station, held) => `Station ${station}: this player already holds machine ${held}, and the host serves one machine a player, so the claim wasn't sent. Leave that machine first.`, "holdsAnother"),
      inUse: /* @__PURE__ */ __name((station) => `Station ${station}: the machine is in use, so the claim wasn't sent. Claim it once it is free; its own player starts over with again().`, "inUse"),
      unannounced: /* @__PURE__ */ __name((station, code) => `Station ${station}: the host's word on the machine's run didn't go out (${code}), so pages that missed it wait for the next, a few seconds on.`, "unannounced"),
      unscored: /* @__PURE__ */ __name((reason) => `Station: the world's score server didn't start a run (${reason}), so this one plays from a seed of the page's own and isn't sent for the board.`, "unscored")
    },
    tables: {
      atTable: /* @__PURE__ */ __name((name, table) => `${name} at table ${table + 1}`, "atTable"),
      turnedDown: /* @__PURE__ */ __name((want, table, name) => `Table ${table + 1}: the host turned down ${name}'s ${want} (the seat is taken, the player already sits here, it isn't their turn, or the action names a move that has passed).`, "turnedDown"),
      timeUp: /* @__PURE__ */ __name((table, name, seconds) => `Table ${table + 1}: ${name}'s turn ran past ${seconds} s, so the table acts for them and passes the turn on.`, "timeUp"),
      stoodUp: /* @__PURE__ */ __name((table, name, turns) => `Table ${table + 1}: ${name} let ${turns} turns in a row run out (a stalled page, a headset taken off or a player who walked away), so the host stands them up and the table plays on. They can sit again.`, "stoodUp"),
      left: /* @__PURE__ */ __name((table, name) => `Table ${table + 1}: ${name} left the world, so the host frees their seat and the table plays on.`, "left")
    },
    sealed: {
      storedKeysUnreadable: /* @__PURE__ */ __name((reason) => `Sealed seats: this device's saved sealing keys don't load (${reason}), so the page makes new ones; anything sealed to the old ones can't be opened here, and the dealer has to deal this seat again.`, "storedKeysUnreadable"),
      notPublished: /* @__PURE__ */ __name((reason) => `Sealed seats: the app didn't publish this page's sealing key (${reason}; SDK Play mode without local multiplayer has no user state), so no dealer can seal a hand to this player. Rejoin, or test with local multiplayer.`, "notPublished")
    },
    words: {
      missingRow: /* @__PURE__ */ __name((key, language) => `Words: no row "${key}" in ${language} or the fallback language, so the key shows as it is. Add the row to every language's file; the world's test runs catalogProblems to catch it.`, "missingRow"),
      missingValue: /* @__PURE__ */ __name((key, name) => `Words: the row "${key}" has a {${name}} the page didn't fill, so it shows as it is. Pass ${name} with the row.`, "missingValue"),
      noFallback: /* @__PURE__ */ __name((fallback) => `Words: the catalog has no file for the fallback language "${fallback}", which every other language is checked against. Add it, or name a language the catalog has.`, "noFallback"),
      notALanguage: /* @__PURE__ */ __name((language) => `Words: "${language}" isn't a language tag (such as en, sv or pt-BR), so no player's language can match it. Rename its file to the tag.`, "notALanguage"),
      keyMissing: /* @__PURE__ */ __name((language, key) => `Words: ${language} has no row "${key}", so its players read the fallback language there. Translate it.`, "keyMissing"),
      keyExtra: /* @__PURE__ */ __name((language, key, fallback) => `Words: ${language} has a row "${key}" that ${fallback} lacks (a renamed or removed key), so nothing says it. Rename or remove it.`, "keyExtra"),
      placeholdersDiffer: /* @__PURE__ */ __name((language, key, expected, found) => `Words: ${language}'s "${key}" fills {${found.join("}, {")}} where the fallback fills {${expected.join("}, {")}}, so a value would go missing or show as braces. Use the same names.`, "placeholdersDiffer"),
      formsMissing: /* @__PURE__ */ __name((language, key, forms) => `Words: ${language}'s "${key}" counts things but lacks the ${forms.join(", ")} form${forms.length === 1 ? "" : "s"} the language needs, so those counts read the other form. Add them.`, "formsMissing")
    },
    controls: {
      unknownName: /* @__PURE__ */ __name((kind, name) => `Controls: the app has no ${kind} named "${name}", so that binding does nothing. Check the spelling against BS.KeyCode, BS.ButtonType and BS.HandSide on the SDK's enums page.`, "unknownName"),
      appDesktopKeys: {
        M: "mute",
        W: "walk",
        A: "walk",
        S: "walk",
        D: "walk",
        LeftShift: "run",
        RightShift: "run",
        Space: "jump",
        C: "crouch",
        X: "stand back up",
        Tab: "teleport",
        E: "pick up and put down",
        G: "grab with the left hand",
        H: "grab with the right hand",
        R: "raise the left hand",
        T: "raise the right hand",
        Q: "a held object's left primary button",
        Z: "a held object's left secondary button",
        Alpha1: "the left trigger",
        Alpha3: "the right trigger"
      },
      appKeys: /* @__PURE__ */ __name((found) => `Controls: ${found.map(({ key, binding, appUse }) => `"${key}" (bound to ${binding}) is the app's own desktop key for ${appUse}`).join("; ")}, so pressing it would also do that in the app, and nothing was wired. Pick another key for each, such as an arrow key, I, J, K, L, F, Return or Backspace. The app's desktop keys: https://github.com/SideQuestVR/BanterSDK/blob/main/Docs/getting-started/testing-in-play-mode.md`, "appKeys")
    },
    mounts: {
      turnedDown: /* @__PURE__ */ __name((want, mount, name) => `Mount ${mount}: the host turned down ${name}'s ${want} (someone else rides it, the player rides another one, or the request names a ride that has moved on).`, "turnedDown"),
      taken: /* @__PURE__ */ __name((mount, name) => `Mount ${mount}: ${name} is riding it, so this page didn't ask for it. Try again once they get off.`, "taken"),
      ridesAnother: /* @__PURE__ */ __name((mount, riding) => `Mount ${mount}: this player already rides mount ${riding}, and a player rides one mount at a time. Get off that one first.`, "ridesAnother"),
      released: /* @__PURE__ */ __name((mount, name) => `Mount ${mount}: the host frees it from ${name} (they left the world, or their page sent nothing for a while), so anyone can ride it.`, "released"),
      notAsked: /* @__PURE__ */ __name((mount) => `Mount ${mount}: the room shows this player riding it from before this page loaded (a reload mid-ride), so the page stands them up and lets it go; ride it again to get back on.`, "notAsked"),
      movedOff: /* @__PURE__ */ __name((mount) => `Mount ${mount}: the player was teleported (a portal, a respawn or the seat's own exit), so they are off it and it is free again.`, "movedOff"),
      leftSeat: /* @__PURE__ */ __name((mount) => `Mount ${mount}: its graph says the rider left the seat (they jumped off, or the seat stood them up), so they are off it, the app's controls are theirs again and it is free.`, "leftSeat"),
      oneScheme: /* @__PURE__ */ __name((count) => `Mounts: scheme is a list of ${count}, and one wireMounts takes one control scheme, as the controls it blocks and the keys it reads are that scheme's. Give mounts steered another way their own wireMounts (its own path, tag, graphs and bodies) with that scheme.`, "oneScheme"),
      bodiesPerGraph: /* @__PURE__ */ __name((bodies, graphs) => `Mounts: bodies holds ${bodies} objects for ${graphs} graphs, and each mount needs its body (the root carrying its drive graph, whose Send Page Message tells the page the rider left) in the order of graphs. Find each with scene.Find or lookUp before wiring.`, "bodiesPerGraph"),
      badSendsPerSecond: /* @__PURE__ */ __name((value) => `Mounts: sendsPerSecond is ${value}, and it must be a positive finite number of intent sends a second. Leave it out for the default of 10, or pass something like 10.`, "badSendsPerSecond"),
      notYours: /* @__PURE__ */ __name((mount) => `Mount ${mount}: the world lets only certain players ride it (its mayRide option, such as whoever spawned it), and this player isn't one, so the page didn't ask. Ride a mount of your own.`, "notYours"),
      neverLetOn: /* @__PURE__ */ __name((mount) => `Mount ${mount}: the host never let this player on (the world's mayRide may not let them ride it, or the host had not yet heard who spawned it), so the page stopped asking. Ride it again to retry.`, "neverLetOn"),
      resetting: /* @__PURE__ */ __name((mount) => `Mount ${mount}: the world is resetting its visit, so no ride starts until every mount is free and home; ride it once the reset ends.`, "resetting"),
      notTheirs: /* @__PURE__ */ __name((mount, name) => `Mount ${mount}: the host turned down ${name}'s ride, as the world's mayRide option doesn't let them ride it (it may be someone else's).`, "notTheirs"),
      sentHome: /* @__PURE__ */ __name((mount, seconds) => `Mount ${mount}: nobody has ridden it for ${seconds} s, so its graph takes it back to its home marker.`, "sentHome"),
      newVisit: /* @__PURE__ */ __name((count) => `Mounts: a new visit began (the room was empty), so all ${count} go back to their home markers and nobody rides them.`, "newVisit"),
      resetUnwritten: /* @__PURE__ */ __name((unwritten) => `Mounts: the app turned down the free record of mount ${unwritten.join(", ")} twice during the new visit's reset, so shared state may still name the last rider and the mount may stay held until the next host's resend.`, "resetUnwritten"),
      resetHostless: /* @__PURE__ */ __name((seconds) => `Mounts: no host settled in the room within ${seconds} s of the new visit's reset (the election is still running, or no page may host), so no free record was written and shared state may still name the last rider until a host frees it.`, "resetHostless")
    },
    wheels: {
      badShape: /* @__PURE__ */ __name((problems) => `Steering wheels: the shape can't map a wheel's angle to steering, so nothing was wired. ${problems.join(" ")}`, "badShape"),
      badRange: /* @__PURE__ */ __name((value) => `rangeDegrees is ${value}; it must be above 0 and under 180, the hinge's limit each way (135 for a wheel that turns three eighths of a turn each way).`, "badRange"),
      badDeadZone: /* @__PURE__ */ __name((value) => `deadZoneDegrees is ${value}; it must be 0 or more and less than rangeDegrees (5 keeps a resting hand from steering).`, "badDeadZone"),
      badSteps: /* @__PURE__ */ __name((value) => `stepsPerUnit is ${value}; it must be a whole number above 0 (10, as the control schemes use, sends steering in tenths).`, "badSteps"),
      notRider: /* @__PURE__ */ __name((mount) => `Mount ${mount}: this player grabbed its steering wheel without riding it, so the page let go of it. Ride the mount first, then take the wheel.`, "notRider")
    },
    environments: {
      badLabel: /* @__PURE__ */ __name((preset, field) => `${preset}: ${field} must be a non-empty name. Give it a name chosen by the world, or omit it for no ${field}.`, "badLabel"),
      listenerFailed: /* @__PURE__ */ __name((reason) => `Environment: a subscriber could not apply the current season or weather (${reason}). The look still changes; check the world's subscription callback and resubscribe to apply the current state again.`, "listenerFailed"),
      effectFailed: /* @__PURE__ */ __name((effect, reason) => `Environment: the world's onEffect threw on "${effect}" (${reason}). The effect still plays in the scene; check that callback.`, "effectFailed"),
      badLooks: /* @__PURE__ */ __name((problems) => `Environment: the options can't be shown by the graph, so nothing was wired. ${problems.join(" ")}`, "badLooks"),
      badNumber: /* @__PURE__ */ __name((where, field, value) => `${where}: ${field} is ${JSON.stringify(value)}, which isn't a finite number (a rotation is three of them).`, "badNumber"),
      badColour: /* @__PURE__ */ __name((where, field, value) => `${where}: ${field} is ${JSON.stringify(value)}, which isn't a colour; write it as "#rrggbb" or "#rrggbbaa".`, "badColour"),
      badShaderName: /* @__PURE__ */ __name((where, name) => `${where}: "${name}" isn't a shader property name (letters, digits and _, not starting with a digit), so no graph could set it.`, "badShaderName"),
      badSwitch: /* @__PURE__ */ __name((where, name, value) => `${where}: particles "${name}" is ${JSON.stringify(value)}; give true to play it or false to stop it.`, "badSwitch"),
      badFade: /* @__PURE__ */ __name((where, value) => `${where}: fadeSeconds is ${JSON.stringify(value)}; give 0 or more seconds.`, "badFade"),
      unknownName: /* @__PURE__ */ __name((where, what, name, known) => `${where}: no ${what} named "${name}" (the world has ${known.length > 0 ? known.join(", ") : "none"}). Add it to the options' list in the graph's order, or fix the name.`, "unknownName"),
      notInBase: /* @__PURE__ */ __name((preset, channel) => `${preset}: sets ${channel}, which the base look doesn't, so a page wouldn't know what to fade it back to. Give it a starting value in base.`, "notInBase"),
      noPresets: "Environment: there are no presets, so there is nothing to switch to. Add at least one under presets.",
      badHours: /* @__PURE__ */ __name((where, hours) => `${where}: hours ${JSON.stringify(hours)} must be two "HH:MM" times from 00:00 to 24:00.`, "badHours"),
      emptyHours: /* @__PURE__ */ __name((where, hours) => `${where}: hours ${JSON.stringify(hours)} start and end at the same minute, so the entry never holds. Leave hours out for the whole day.`, "emptyHours"),
      badDays: /* @__PURE__ */ __name((where, days) => `${where}: days ${JSON.stringify(days)} must be two "MM-DD" dates of the year.`, "badDays"),
      openEntry: /* @__PURE__ */ __name((where) => `${where}: has neither hours nor days, so it would hold at every moment and hide every entry after it. Use otherwise for that.`, "openEntry"),
      refusals: {
        unknownPreset: "the preset isn't one this build knows",
        unknownEffect: "the effect isn't one this build knows",
        showing: "the room already shows that preset",
        notAllowed: "the player isn't the world's owner, a named switcher or one the owner granted",
        ownerOnly: "only the world's owner may change who switches",
        noGrants: "the world doesn't let its owner grant switching in play (switchers.ownerGrants)",
        tooMany: "the owner has already granted the most players a record holds",
        stale: "the request names a change the room has moved past (another switch landed first)"
      },
      turnedDown: /* @__PURE__ */ __name((want, name, reason) => `Environment: the host turned down ${name}'s ${want}, as ${reason}.`, "turnedDown"),
      unknownPreset: /* @__PURE__ */ __name((preset, known) => `Environment: there is no preset "${preset}", so nothing was sent. The world has ${known.join(", ")}.`, "unknownPreset"),
      unknownEffect: /* @__PURE__ */ __name((effect, known) => `Environment: there is no effect "${effect}", so nothing was sent. The world has ${known.length > 0 ? known.join(", ") : "none"}.`, "unknownEffect"),
      showing: /* @__PURE__ */ __name((preset) => `Environment: the room already shows ${preset}, so there is nothing to switch.`, "showing"),
      notAllowed: "Environment: this player may not switch the look, so nothing was sent. The world's owner can switch it, and can let others in the world's switchers options or, where the world allows it, grant them in play.",
      ownerOnly: "Environment: only the world's owner may change who switches the look, and the app doesn't report this player as the owner (SDK Play mode never does). Ask the owner, in the published world.",
      noGrants: "Environment: this world doesn't let its owner grant switching in play. Set switchers.ownerGrants in the world's environment options, or name the players in switchers.uids.",
      scheduled: /* @__PURE__ */ __name((preset) => `Environment: the schedule has reached ${preset}, so the host switches the room to it until the next boundary.`, "scheduled"),
      newsMissed: /* @__PURE__ */ __name((reason) => `Environment: the other players missed an effect or a change to who may switch (${reason}). A missed effect is gone; a missed grant or revoke still holds while this host runs the room, but a page that missed it hosts next with no granted switchers, and the owner grants them again.`, "newsMissed")
    },
    areaTravel: {
      badOptions: /* @__PURE__ */ __name((problems) => `Area travel: the options have ${problems.length === 1 ? "a problem" : `${problems.length} problems`}, so nothing was wired: ${problems.join(" ")}`, "badOptions"),
      problems: {
        noPath: "path is empty; name the space-state key the room's current area is kept under.",
        noTag: "tag is empty; name the one-shot tag the host's decisions travel under.",
        noAreas: "areas is empty; name each area with its arrival point, yaw and presence zone.",
        unknownInitial: /* @__PURE__ */ __name((initial, areas) => `initial is "${initial}", which isn't one of the areas (${areas.join(", ")}); name the area whose arrival the world's spawn matches.`, "unknownInitial"),
        badArrival: /* @__PURE__ */ __name((area) => `${area}'s arrival point or yaw isn't a finite number; give its point in metres and its yaw in degrees.`, "badArrival"),
        noZone: /* @__PURE__ */ __name((area) => `${area} has no presence zone; find the trigger zone covering it in the scene and pass it as zone.`, "noZone"),
        badSettle: /* @__PURE__ */ __name((value) => `settleMs is ${String(value)}, and it must be a finite number of milliseconds, 0 or more; leave it out for the room's own settle time.`, "badSettle")
      },
      cannotMove: /* @__PURE__ */ __name((members) => `Area travel: this app's page API has no ${members.join(", ")}, so the page neither moves the spawn point nor carries this player between areas; players walk or respawn on their own. An app or SDK update changed it; check the world's SDK watch report.`, "cannotMove"),
      spawnFailed: /* @__PURE__ */ __name((area, reason) => `Area travel: the spawn point didn't move to ${area} (${reason}), so a respawn lands at the last arrival point that took. Rejoin; if it stays, read the app's log for the error.`, "spawnFailed"),
      moveFailed: /* @__PURE__ */ __name((area, reason) => `Area travel: carrying this player to ${area} failed (${reason}), so they stay where they stand. Press Respawn to land at ${area}'s arrival point, or rejoin the world; if it keeps failing, turn on "Scripts may move players" in the world's altvr.app settings.`, "moveFailed"),
      newsMissed: /* @__PURE__ */ __name((area, reason) => `Area travel: the other players didn't hear the move to ${area} (${reason}), so players standing elsewhere aren't carried there; their spawn point still follows the record. Decide again to resend it.`, "newsMissed")
    },
    visibility: {
      badOptions: /* @__PURE__ */ __name((problems) => `Visibility: the rules have ${problems.length === 1 ? "a problem" : `${problems.length} problems`}, so nothing was wired: ${problems.join(" ")}`, "badOptions"),
      problems: {
        noRules: "rules is empty; list each object with who sees it and where.",
        noName: "a rule has no name; give each rule a name, which current() and warnings use.",
        sameName: /* @__PURE__ */ __name((name) => `two rules are named "${name}"; give each rule its own name.`, "sameName"),
        badWho: /* @__PURE__ */ __name((name, who) => `${name}'s who is ${who}; use "owner", "roomAdmins", "granted", "everyone" or { access: "<list>" } naming a list in the server's src/world/access.ts.`, "badWho"),
        badWhere: /* @__PURE__ */ __name((name, where) => `${name}'s where holds "${where}"; use "any", or "public", "private" and "event", alone or as a list.`, "badWhere"),
        noPlaces: /* @__PURE__ */ __name((name) => `${name}'s where is an empty list, so it would never show; list the instances it shows in, or use "any".`, "noPlaces"),
        oneTarget: /* @__PURE__ */ __name((name) => `${name} needs exactly one of object (a scene object or its hierarchy path) and apply (a function given true or false).`, "oneTarget"),
        emptyPath: /* @__PURE__ */ __name((name) => `${name}'s object is an empty path; give the object's full path, such as "Admin/Panel".`, "emptyPath"),
        badPlayMode: /* @__PURE__ */ __name((value) => `playMode is "${value}"; use "hidden" or "shown", or leave it out for "hidden".`, "badPlayMode")
      },
      missingObject: /* @__PURE__ */ __name((name, path) => `Visibility: no object at "${path}" for ${name}, so nothing is switched for it. Check the path from the scene's top object down, and that each object on it carries a BS Object Id.`, "missingObject"),
      switchFailed: /* @__PURE__ */ __name((name, allowed, reason) => `Visibility: ${allowed ? "showing" : "hiding"} ${name} failed (${reason}), so it stays as it was until the room changes. Check the object still carries its BS Object Id; rejoin if it stays.`, "switchFailed"),
      noRoomInfo: "Visibility: this app's page API has no GetRoomInfo, so the page never learns which room this is or who runs it, and every rule stays hidden. Update the app; the room event alone still shows rules if the app raises it.",
      roomRefused: /* @__PURE__ */ __name((error) => `Visibility: the app didn't say which room this is (${error}), so every rule stays hidden until the app's room event says. Rejoin if it stays.`, "roomRefused"),
      playMode: /* @__PURE__ */ __name((playMode) => `Visibility: SDK Play mode has no room, so every rule is ${playMode === "shown" ? 'shown, as playMode "shown" asks; an app too old for room info answers the same, so drop it before publishing' : 'hidden; pass playMode "shown" while testing in the editor'}.`, "playMode")
    },
    xp: {
      noKeys: "XP: the world named no event keys, so no XP reward was wired. List every key the world grants, as its rules on altvr.app name them.",
      badKey: /* @__PURE__ */ __name((key) => `XP: "${key}" isn't an event key the app accepts (1 to 64 characters of lowercase letters, digits, _ . and -), so no XP reward was wired. Rename it here and in its rule on altvr.app.`, "badKey"),
      tooManyKeys: /* @__PURE__ */ __name((count, most) => `XP: the world names ${count} event keys and the app takes at most ${most}, so no XP reward was wired. Fold near-identical rewards into fewer keys.`, "tooManyKeys"),
      unnamedKey: /* @__PURE__ */ __name((key, named) => `XP: "${key}" isn't one of the world's keys (${named.join(", ")}), so it wasn't sent. Add it to the list the rewards were wired with, or fix the name.`, "unnamedKey"),
      holderPurpose: "the Grant XP component every XP reward goes through; add it in Unity with Tools > AltspaceVR-Kit > Add the XP rewards holder, so no XP reward is sent",
      noComponent: /* @__PURE__ */ __name((holder) => `XP: "${holder}" carries no Grant XP component the page can reach, so no XP reward is sent. Run Tools > AltspaceVR-Kit > Add the XP rewards holder in Unity, which adds it with a BS Object Id, and upload the scene.`, "noComponent"),
      statusRefused: /* @__PURE__ */ __name((error) => `XP: the app didn't say what this player can earn (${error}), so every reward reads as not earnable until it sends a status. SDK Play mode never loads one; in the app, rejoin if it stays.`, "statusRefused"),
      grantFailed: /* @__PURE__ */ __name((key, reason) => `XP: the grant of "${key}" didn't reach the scene's Grant XP component (${reason}), so it paid nothing. Check the holder still carries its BS Object Id, then rejoin.`, "grantFailed")
    }
  };

  // node_modules/altspacevr-kit/dist/src/math/readers.js
  var isCount = /* @__PURE__ */ __name((value) => Number.isSafeInteger(value) && value >= 0, "isCount");

  // node_modules/altspacevr-kit/dist/src/sdk/errors.js
  function errorCode(error) {
    if (error !== null && typeof error === "object" && "code" in error)
      return String(error.code);
    return error instanceof Error ? error.message : String(error);
  }
  __name(errorCode, "errorCode");

  // node_modules/altspacevr-kit/dist/src/sdk/deviceStorage.js
  function deviceStorage(unavailable, unreadable = () => void 0) {
    let warned = false;
    const refused = /* @__PURE__ */ __name((error) => {
      if (!warned)
        unavailable(errorCode(error));
      warned = true;
    }, "refused");
    return {
      read(key) {
        let saved;
        try {
          saved = localStorage.getItem(key);
        } catch (error) {
          refused(error);
          return null;
        }
        if (saved === null)
          return null;
        try {
          return JSON.parse(saved);
        } catch {
          unreadable(key);
          return null;
        }
      },
      write(key, value) {
        try {
          localStorage.setItem(key, JSON.stringify(value));
        } catch (error) {
          refused(error);
        }
      },
      remove(key) {
        try {
          localStorage.removeItem(key);
        } catch (error) {
          refused(error);
        }
      }
    };
  }
  __name(deviceStorage, "deviceStorage");

  // node_modules/altspacevr-kit/dist/src/features/travelVeil.js
  var VEIL_SHUT_AT = 0.4;
  var VEIL_OPEN_FROM = 0.62;
  var VEIL_TIMING = { closeMs: 1280, holdMs: 700, openMs: 1220, stepMs: 33 };
  var sleep = /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "sleep");
  async function travelVeil(shell, options = {}) {
    const timing = options.timing ?? VEIL_TIMING;
    const wait2 = options.wait ?? sleep;
    const pin = await shell.AddComponent(new BS.AttachedObject({ avatarAttachmentPoint: BS.AvatarBoneName.HEAD, attachmentPosition: new BS.Vector3(0, 0, 0) }));
    await pin.Attach("me");
    const renderers = await shell.GetComponentsInChildrenAsync(BS.Unity.Renderer, true);
    await shell.SetActive(false);
    let busy = false;
    let generation = 0;
    const paint = /* @__PURE__ */ __name((look, progress) => Promise.all(renderers.flatMap((renderer) => [
      renderer.SetMaterialColor("_Tint", { ...look.tint, a: progress }),
      renderer.SetMaterialColor("_Glow", { ...look.glow, a: 1 })
    ])), "paint");
    const run = /* @__PURE__ */ __name(async (look, from, to, ms) => {
      const steps = Math.max(1, Math.ceil(ms / timing.stepMs));
      for (let step = 1; step <= steps; step++) {
        await wait2(timing.stepMs);
        await paint(look, from + (to - from) * step / steps);
      }
    }, "run");
    return {
      async carry(look, move) {
        generation += 1;
        const mine = generation;
        if (busy)
          return move();
        busy = true;
        let reached = 0;
        try {
          await paint(look, 0);
          await shell.SetActive(true);
          options.sounds?.PlayOneShot(0);
          await run(look, 0, VEIL_SHUT_AT, timing.closeMs);
          reached = VEIL_SHUT_AT;
          if (mine === generation)
            await move();
          await run(look, VEIL_SHUT_AT, VEIL_OPEN_FROM, timing.holdMs);
          reached = VEIL_OPEN_FROM;
        } finally {
          options.sounds?.PlayOneShot(1);
          await run(look, reached, 1, timing.openMs).finally(() => shell.SetActive(false)).finally(() => {
            busy = false;
          });
        }
      }
    };
  }
  __name(travelVeil, "travelVeil");

  // node_modules/altspacevr-kit/dist/src/sdk/oneShots.js
  function readTagged(data, tag) {
    let message;
    try {
      message = JSON.parse(data);
    } catch {
      return null;
    }
    if (message === null || typeof message !== "object")
      return null;
    const fields = message;
    return fields.tag === tag ? fields : null;
  }
  __name(readTagged, "readTagged");
  function senderOf(scene, fromId) {
    return Object.values(scene.users).find((user) => user?.id === fromId);
  }
  __name(senderOf, "senderOf");
  var ONE_SHOT_BYTES = 4089;
  function oneShotBytes(message) {
    let bytes = 0;
    for (const character of JSON.stringify(message)) {
      const code = character.codePointAt(0);
      bytes += code < 128 ? 1 : code < 2048 ? 2 : code < 65536 ? 3 : 4;
    }
    return bytes;
  }
  __name(oneShotBytes, "oneShotBytes");

  // node_modules/altspacevr-kit/dist/src/sdk/stateKeys.js
  var STATE_KEY_LIMITS = { partCharacters: 64, encodedPartBytes: 47, keyCharacters: 256, parts: 64 };
  var PLAIN_PART = /^[A-Za-z0-9_\-@]*$/;
  var UNPAIRED_SURROGATE = /\p{Surrogate}/u;
  var PROTOTYPE_PARTS = /* @__PURE__ */ new Set(["__proto__", "prototype", "constructor"]);
  var reachesPrototype = /* @__PURE__ */ __name((parts) => parts.some((part) => PROTOTYPE_PARTS.has(part)), "reachesPrototype");
  function isPlainObject(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }
  __name(isPlainObject, "isPlainObject");
  var utf8Bytes = /* @__PURE__ */ __name((text) => new TextEncoder().encode(text).length, "utf8Bytes");
  var encodedPartLength = /* @__PURE__ */ __name((part) => PLAIN_PART.test(part) ? part.length : 1 + Math.ceil(utf8Bytes(part) * 4 / 3), "encodedPartLength");
  function partProblem(part) {
    if (part === "")
      return TEXT.stateKeys.emptyPart;
    if (PROTOTYPE_PARTS.has(part))
      return TEXT.stateKeys.prototypePart(part);
    if (PLAIN_PART.test(part)) {
      return part.length > STATE_KEY_LIMITS.partCharacters ? TEXT.stateKeys.partTooLong(part, STATE_KEY_LIMITS.partCharacters) : null;
    }
    if (UNPAIRED_SURROGATE.test(part))
      return TEXT.stateKeys.unpairedSurrogate(part);
    const bytes = utf8Bytes(part);
    return bytes > STATE_KEY_LIMITS.encodedPartBytes ? TEXT.stateKeys.encodedPartTooLong(part, bytes, STATE_KEY_LIMITS.encodedPartBytes) : null;
  }
  __name(partProblem, "partProblem");
  function partsProblem(parts) {
    if (parts.length > STATE_KEY_LIMITS.parts)
      return TEXT.stateKeys.tooManyParts(parts.length, STATE_KEY_LIMITS.parts);
    for (const part of parts) {
      const problem = partProblem(part);
      if (problem)
        return problem;
    }
    const encodedLength = parts.reduce((length, part) => length + encodedPartLength(part), parts.length - 1);
    return encodedLength > STATE_KEY_LIMITS.keyCharacters ? TEXT.stateKeys.keyTooLong(encodedLength, STATE_KEY_LIMITS.keyCharacters) : null;
  }
  __name(partsProblem, "partsProblem");
  function writeProblem(parts, value) {
    const problem = partsProblem(parts);
    if (problem || !isPlainObject(value))
      return problem;
    for (const [member, memberValue] of Object.entries(value)) {
      if (memberValue === void 0)
        continue;
      const memberProblem = writeProblem([...parts, member], memberValue);
      if (memberProblem)
        return memberProblem;
    }
    return null;
  }
  __name(writeProblem, "writeProblem");
  function stateWriteProblem(path, value) {
    return writeProblem(path.split("."), value);
  }
  __name(stateWriteProblem, "stateWriteProblem");

  // node_modules/altspacevr-kit/dist/src/sdk/stateWrites.js
  var WRITE_RETRY_MS = 500;
  var LONGEST_WRITE_RETRY_MS = 4e3;
  var RETRIED = /* @__PURE__ */ new Set(["rate_limited", "timeout", "not_connected", "session_not_found"]);
  var LOCAL_ONLY = "app_unavailable";
  var NO_VALUE = /* @__PURE__ */ Symbol("no value");
  function valueWorkedOut(value, path, feature) {
    try {
      return value();
    } catch (error) {
      console.warn(TEXT.store.writeFailed(feature, path, errorCode(error)));
      return NO_VALUE;
    }
  }
  __name(valueWorkedOut, "valueWorkedOut");
  function queueStateWrites(send, keepLocally, refuses) {
    const queues = /* @__PURE__ */ new Map();
    const drain = /* @__PURE__ */ __name(async (path, queue) => {
      for (; ; ) {
        const entry = queue.latest;
        if (!entry.allowed()) {
          entry.resolve(false);
          queues.delete(path);
          return;
        }
        const value = valueWorkedOut(entry.value, path, entry.feature);
        if (value === NO_VALUE || refuses(path, value, entry.feature))
          entry.resolve(false);
        else {
          queue.inFlight = entry;
          try {
            await send(path, value);
            delete queue.inFlight;
            entry.resolve(true);
          } catch (error) {
            delete queue.inFlight;
            const code = errorCode(error);
            if (RETRIED.has(code)) {
              if (queue.latest !== entry)
                entry.resolve(false);
              if (!queue.reported)
                console.warn(TEXT.store.retrying(entry.feature, path));
              queue.reported = true;
              await new Promise((resolve) => setTimeout(resolve, queue.delay));
              queue.delay = Math.min(LONGEST_WRITE_RETRY_MS, queue.delay * 2);
              continue;
            }
            if (queue.latest === entry && entry.allowed()) {
              if (code === LOCAL_ONLY) {
                console.warn(TEXT.store.writeLocal(entry.feature, path));
                keepLocally(path, value);
              } else
                console.warn(TEXT.store.writeFailed(entry.feature, path, code));
            }
            entry.resolve(false);
          }
        }
        if (queue.latest !== entry)
          continue;
        queues.delete(path);
        return;
      }
    }, "drain");
    return {
      pending: /* @__PURE__ */ __name(() => queues.size > 0, "pending"),
      share(path, value, feature, allowed) {
        return new Promise((resolve) => {
          const entry = { value, feature, allowed, resolve };
          const queue = queues.get(path);
          if (queue) {
            if (queue.latest !== queue.inFlight)
              queue.latest.resolve(false);
            queue.latest = entry;
            return;
          }
          const next = { latest: entry, delay: WRITE_RETRY_MS, reported: false };
          queues.set(path, next);
          void drain(path, next);
        });
      }
    };
  }
  __name(queueStateWrites, "queueStateWrites");

  // node_modules/altspacevr-kit/dist/src/sdk/store.js
  var SETTLE_MS = 80;
  function storedForm(value) {
    if (!isPlainObject(value))
      return value;
    const members = Object.entries(value).flatMap(([key, member]) => {
      const stored = storedForm(member);
      return stored === void 0 ? [] : [[key, stored]];
    });
    return members.length === 0 ? void 0 : Object.fromEntries(members);
  }
  __name(storedForm, "storedForm");
  function sameShape(left, right) {
    if (left === right)
      return true;
    if (left === null || right === null || typeof left !== "object" || typeof right !== "object")
      return false;
    if (Array.isArray(left) !== Array.isArray(right))
      return false;
    const leftMembers = Object.entries(left);
    const rightMembers = right;
    return leftMembers.length === Object.keys(right).length && leftMembers.every(([key, member]) => key in rightMembers && sameShape(member, rightMembers[key]));
  }
  __name(sameShape, "sameShape");
  function sameStoredValue(left, right) {
    return sameShape(storedForm(left), storedForm(right));
  }
  __name(sameStoredValue, "sameStoredValue");
  var under = /* @__PURE__ */ __name((path, parent) => path === parent || path.startsWith(`${parent}.`), "under");
  function createStore(scene) {
    const leaves = /* @__PURE__ */ new Map();
    const watchers = /* @__PURE__ */ new Map();
    const screens = /* @__PURE__ */ new Map();
    const pending = /* @__PURE__ */ new Map();
    const refusedPaths = /* @__PURE__ */ new Set();
    const setLeaves = /* @__PURE__ */ __name((path, value) => {
      if (!isPlainObject(value)) {
        if (!reachesPrototype(path.split(".")))
          leaves.set(path, value);
        return;
      }
      for (const [key, member] of Object.entries(value))
        setLeaves(`${path}.${key}`, member);
    }, "setLeaves");
    const valueAt = /* @__PURE__ */ __name((path) => {
      if (leaves.has(path))
        return leaves.get(path);
      let built;
      for (const [leaf, value] of leaves) {
        if (!leaf.startsWith(`${path}.`))
          continue;
        const keys = leaf.slice(path.length + 1).split(".");
        const last = keys.pop();
        built ?? (built = {});
        let node = built;
        for (const key of keys) {
          const next = Object.hasOwn(node, key) ? node[key] : void 0;
          if (!isPlainObject(next))
            node[key] = {};
          node = node[key];
        }
        node[last] = value;
      }
      return built;
    }, "valueAt");
    const settle = /* @__PURE__ */ __name((watched, live) => {
      const waiting = pending.get(watched);
      if (waiting)
        clearTimeout(waiting.timer);
      const anyLive = live || (waiting?.live ?? false);
      const timer = setTimeout(() => {
        pending.delete(watched);
        const value = valueAt(watched);
        if (!(screens.get(watched) ?? []).every((admits) => admits(value, anyLive)))
          return;
        for (const onChange of watchers.get(watched) ?? [])
          onChange(value, anyLive);
      }, SETTLE_MS);
      pending.set(watched, { live: anyLive, timer });
    }, "settle");
    const apply = /* @__PURE__ */ __name((changes, full) => {
      if (full)
        leaves.clear();
      for (const { path, value, deleted } of changes) {
        for (const leaf of [...leaves.keys()])
          if (under(leaf, path))
            leaves.delete(leaf);
        if (!deleted)
          setLeaves(path, value);
      }
      for (const watched of /* @__PURE__ */ new Set([...watchers.keys(), ...screens.keys()])) {
        if (full || changes.some(({ path }) => under(path, watched) || under(watched, path)))
          settle(watched, !full);
      }
    }, "apply");
    scene.On("space-state", (event) => apply(event.detail.changes, event.detail.full));
    const keepLocally = /* @__PURE__ */ __name((path, value) => apply([{ path, value, deleted: value === void 0 }], false), "keepLocally");
    const refuses = /* @__PURE__ */ __name((path, value, feature) => {
      const problem = stateWriteProblem(path, value);
      if (!problem)
        return false;
      if (!refusedPaths.has(path))
        console.warn(TEXT.store.keyRefused(feature, path, problem));
      refusedPaths.add(path);
      return true;
    }, "refuses");
    const writes = queueStateWrites((path, value) => scene.SpaceStateSet(path, value), keepLocally, refuses);
    const store = {
      shared: false,
      writing: writes.pending,
      watch(path, onChange) {
        watchers.set(path, [...watchers.get(path) ?? [], onChange]);
      },
      screen(path, admits) {
        screens.set(path, [...screens.get(path) ?? [], admits]);
      },
      async read(path, feature) {
        const known = valueAt(path);
        if (known !== void 0 || !store.shared)
          return known;
        try {
          const value = await scene.SpaceStateGet(path);
          return valueAt(path) ?? value;
        } catch (error) {
          console.warn(TEXT.store.readFailed(feature, path, errorCode(error)));
          return void 0;
        }
      },
      async write(path, value, feature, allowed) {
        await store.share(path, value, feature, allowed);
      },
      async share(path, value, feature, allowed = () => true) {
        if (!allowed())
          return false;
        if (typeof value !== "function" && refuses(path, value, feature))
          return false;
        const valueNow = /* @__PURE__ */ __name(() => typeof value === "function" ? value() : value, "valueNow");
        if (store.shared)
          return writes.share(path, valueNow, feature, () => store.shared && allowed());
        const local = valueWorkedOut(valueNow, path, feature);
        if (local !== NO_VALUE && !refuses(path, local, feature))
          keepLocally(path, local);
        return false;
      }
    };
    return store;
  }
  __name(createStore, "createStore");
  async function sharedStateAvailable(scene, probePath, keptLocally) {
    try {
      await scene.SpaceStateGet(probePath);
      return true;
    } catch (error) {
      console.warn(TEXT.store.unavailable(errorCode(error), keptLocally));
      return false;
    }
  }
  __name(sharedStateAvailable, "sharedStateAvailable");

  // node_modules/altspacevr-kit/dist/src/net/owned.js
  var ECHO_MS = 3e3;
  var PREDECESSOR_WRITE_MS = 3e3;
  function hostTenure(room) {
    let since = null;
    const mark = /* @__PURE__ */ __name(() => {
      if (!room.isHost())
        since = null;
      else
        since ?? (since = Date.now());
    }, "mark");
    return {
      mark,
      justTookOver() {
        mark();
        return since !== null && Date.now() - since <= PREDECESSOR_WRITE_MS;
      }
    };
  }
  __name(hostTenure, "hostTenure");
  var RESTORE_EVERY_MS = 1e3;
  function guardOwned(store, game, owned) {
    const written = /* @__PURE__ */ new Map();
    const reported = /* @__PURE__ */ new Set();
    const recentWrites = /* @__PURE__ */ __name((path, now) => (written.get(path) ?? []).filter((entry) => now - entry.at < ECHO_MS), "recentWrites");
    const leftToHost = /* @__PURE__ */ new Set();
    const restoredAt = /* @__PURE__ */ new Map();
    const standing = /* @__PURE__ */ new Set();
    const waiting = /* @__PURE__ */ new Set();
    const conflictSeenAfter = /* @__PURE__ */ new Map();
    let issued = 0;
    let disposed = false;
    const mayWrite = /* @__PURE__ */ __name(() => !disposed && game.isHost() && !game.watchOnly, "mayWrite");
    const writeLanded = /* @__PURE__ */ __name((key, value) => {
      if (game.watchOnly) {
        if (!leftToHost.has(key.path))
          console.warn(TEXT.owned.watchOnly(key.feature, key.path));
        leftToHost.add(key.path);
        return Promise.resolve(false);
      }
      if (!mayWrite())
        return Promise.resolve(false);
      const now = Date.now();
      issued += 1;
      const entry = { value, at: now, order: issued };
      written.set(key.path, [...recentWrites(key.path, now), entry]);
      return store.share(key.path, value, key.feature, mayWrite).then((shared) => {
        if (!shared)
          written.set(key.path, (written.get(key.path) ?? []).filter((pending) => pending !== entry));
        return shared;
      });
    }, "writeLanded");
    const write = /* @__PURE__ */ __name(async (key, value) => {
      await writeLanded(key, value);
    }, "write");
    const restore = /* @__PURE__ */ __name((key) => {
      standing.delete(key.path);
      restoredAt.set(key.path, Date.now());
      void write(key, key.current());
    }, "restore");
    const restoreInTurn = /* @__PURE__ */ __name((key) => {
      const since = Date.now() - (restoredAt.get(key.path) ?? Number.NEGATIVE_INFINITY);
      if (since >= RESTORE_EVERY_MS) {
        restore(key);
        return;
      }
      if (waiting.has(key.path))
        return;
      waiting.add(key.path);
      setTimeout(() => {
        waiting.delete(key.path);
        if (mayWrite() && standing.has(key.path))
          restore(key);
      }, RESTORE_EVERY_MS - since);
    }, "restoreInTurn");
    for (const key of owned) {
      store.screen(key.path, (value, live) => {
        if (!live || !mayWrite())
          return true;
        const pending = recentWrites(key.path, Date.now());
        let echoed = pending.length - 1;
        while (echoed >= 0 && !sameStoredValue(pending[echoed].value, value))
          echoed -= 1;
        written.set(key.path, echoed < 0 ? pending : pending.slice(echoed + 1));
        if (echoed >= 0) {
          if (pending[echoed].order > (conflictSeenAfter.get(key.path) ?? 0))
            standing.delete(key.path);
          return true;
        }
        if (sameStoredValue(value, key.current()) || key.adopts?.(value)) {
          standing.delete(key.path);
          return true;
        }
        conflictSeenAfter.set(key.path, issued);
        standing.add(key.path);
        if (!reported.has(key.path)) {
          reported.add(key.path);
          console.warn(TEXT.owned.restored(key.feature, key.path));
        }
        restoreInTurn(key);
        return false;
      });
    }
    return {
      write,
      writeLanded,
      dispose() {
        disposed = true;
      }
    };
  }
  __name(guardOwned, "guardOwned");

  // node_modules/altspacevr-kit/dist/src/net/alive.js
  var ALIVE_EVERY_SECONDS = 2;
  var RESUME_WITHIN_SECONDS = 120;
  var MISSED_BEATS = 2.5;
  function staleAfterSeconds(aliveEverySeconds) {
    return Math.max(RESUME_WITHIN_SECONDS, aliveEverySeconds * MISSED_BEATS);
  }
  __name(staleAfterSeconds, "staleAfterSeconds");
  var STALE_AFTER_SECONDS = staleAfterSeconds(ALIVE_EVERY_SECONDS);
  function readAliveStamp(value) {
    if (value === null || typeof value !== "object")
      return null;
    const { uid, at } = value;
    if (typeof uid !== "string" || typeof at !== "number" || !Number.isFinite(at))
      return null;
    return { uid, at };
  }
  __name(readAliveStamp, "readAliveStamp");
  function roomWasEmpty(stamp, me, othersPresent, now, staleAfterSeconds2 = STALE_AFTER_SECONDS, resumeWithinSeconds = RESUME_WITHIN_SECONDS) {
    if (othersPresent)
      return false;
    if (stamp === null)
      return true;
    const after = stamp.uid === me ? resumeWithinSeconds : staleAfterSeconds2;
    return now - stamp.at > after * 1e3;
  }
  __name(roomWasEmpty, "roomWasEmpty");
  var FEATURE = "Alive stamp";
  async function wireAliveStamp(store, game, alivePath, aliveEverySeconds = ALIVE_EVERY_SECONDS) {
    let found = readAliveStamp(await store.read(alivePath, FEATURE));
    store.watch(alivePath, (value, live) => {
      const stamp = readAliveStamp(value);
      if (live && stamp?.uid === game.me())
        return;
      found = stamp && live ? { uid: stamp.uid, at: Date.now() } : stamp;
    });
    setInterval(() => {
      const me = game.me();
      if (me && game.isHost())
        void store.write(alivePath, { uid: me, at: Date.now() }, FEATURE, () => game.isHost() && !game.watchOnly);
    }, aliveEverySeconds * 1e3);
    return () => found;
  }
  __name(wireAliveStamp, "wireAliveStamp");

  // node_modules/altspacevr-kit/dist/src/net/builds.js
  var TEXT_LENGTH_LIMIT = 64;
  function isRecord(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }
  __name(isRecord, "isRecord");
  var shortText = /* @__PURE__ */ __name((value) => typeof value === "string" && value.length <= TEXT_LENGTH_LIMIT ? value : "", "shortText");
  function readBuildStamp(value) {
    if (!isRecord(value))
      return null;
    const { id, builtAt, compatibility, version } = value;
    if (typeof id !== "string" || id.length === 0 || id.length > TEXT_LENGTH_LIMIT)
      return null;
    if (typeof builtAt !== "number" || !Number.isFinite(builtAt))
      return null;
    if (typeof compatibility !== "number" || !Number.isInteger(compatibility) || compatibility < 0)
      return null;
    return { id, builtAt, compatibility, version: shortText(version) };
  }
  __name(readBuildStamp, "readBuildStamp");
  function newerBuild(stamp, than) {
    if (stamp.compatibility !== than.compatibility)
      return stamp.compatibility > than.compatibility;
    if (stamp.builtAt !== than.builtAt)
      return stamp.builtAt > than.builtAt;
    return stamp.id > than.id;
  }
  __name(newerBuild, "newerBuild");
  var sameBuild = /* @__PURE__ */ __name((left, right) => !newerBuild(left, right) && !newerBuild(right, left), "sameBuild");
  function readAnnouncement(value) {
    const stamp = readBuildStamp(value);
    return stamp && isRecord(value) ? { ...stamp, watchOnly: value.watchOnly === true } : null;
  }
  __name(readAnnouncement, "readAnnouncement");
  function roomBuilds(value) {
    const builds = /* @__PURE__ */ new Map();
    if (!isRecord(value))
      return builds;
    for (const [uid, entry] of Object.entries(value)) {
      const announced = readAnnouncement(entry);
      if (announced)
        builds.set(uid, announced);
    }
    return builds;
  }
  __name(roomBuilds, "roomBuilds");
  function newestOf(builds, room) {
    let newest = null;
    for (const [uid, stamp] of builds)
      if (room.has(uid) && (newest === null || newerBuild(stamp, newest)))
        newest = stamp;
    return newest;
  }
  __name(newestOf, "newestOf");
  function hostLine(builds, room, storedCompatibility = null, vouched = null) {
    const sorted = [...room].sort();
    const ceiling = Math.max(vouched?.compatibility ?? Number.POSITIVE_INFINITY, storedCompatibility ?? 0);
    const present = sorted.flatMap((uid) => {
      const announced = builds.get(uid);
      return announced && announced.compatibility <= ceiling ? [{ uid, announced }] : [];
    });
    if (present.length === 0 && storedCompatibility === null)
      return sorted;
    const highest = Math.max(storedCompatibility ?? 0, ...present.map(({ announced }) => announced.compatibility));
    const unvouched = /* @__PURE__ */ __name((stamp) => Number(vouched !== null && newerBuild(stamp, vouched)), "unvouched");
    const order = /* @__PURE__ */ __name((left, right) => {
      if (unvouched(left) || unvouched(right))
        return unvouched(left) - unvouched(right);
      return newerBuild(left, right) ? -1 : newerBuild(right, left) ? 1 : 0;
    }, "order");
    return present.filter(({ announced }) => announced.compatibility === highest && !announced.watchOnly).sort((left, right) => order(left.announced, right.announced)).map(({ uid }) => uid);
  }
  __name(hostLine, "hostLine");
  var FEATURE2 = "Builds";
  var ANNOUNCE_RETRY_MS = 5e3;
  async function wireBuilds(store, game, { buildsPath, build, storedCompatibility = /* @__PURE__ */ __name(() => null, "storedCompatibility") }) {
    let entries = {};
    let builds = /* @__PURE__ */ new Map();
    let live = null;
    let mine = null;
    const listeners = [];
    const take = /* @__PURE__ */ __name((value) => {
      entries = isRecord(value) ? { ...value } : {};
      builds = roomBuilds(entries);
    }, "take");
    let retrying = false;
    const announceAs = /* @__PURE__ */ __name(async (entry) => {
      mine = entry;
      const me = game.me();
      const path = me ? `${buildsPath}.${me}` : null;
      if (path && await store.share(path, entry, FEATURE2) || retrying || !store.shared)
        return;
      if (path && stateWriteProblem(path, entry))
        return;
      retrying = true;
      setTimeout(() => {
        retrying = false;
        if (mine)
          void announceAs(mine);
      }, ANNOUNCE_RETRY_MS);
    }, "announceAs");
    take(await store.read(buildsPath, FEATURE2));
    store.watch(buildsPath, (value) => {
      take(value);
      const me = game.me();
      if (mine && me && !sameStoredValue(entries[me], mine))
        void announceAs(mine);
      for (const listener of listeners)
        listener();
    });
    return {
      mine: build,
      announce: /* @__PURE__ */ __name(() => announceAs({ ...build, watchOnly: mine?.watchOnly ?? false }), "announce"),
      announceWatchOnly() {
        const announced = announceAs({ ...build, watchOnly: true });
        for (const listener of listeners)
          listener();
        return announced;
      },
      hostLine: /* @__PURE__ */ __name(() => hostLine(builds, game.room(), storedCompatibility(), live ?? build), "hostLine"),
      confirmLive(stamp) {
        live = stamp;
      },
      liveBuild: /* @__PURE__ */ __name(() => live, "liveBuild"),
      storedCompatibility,
      buildOf: /* @__PURE__ */ __name((uid) => builds.get(uid), "buildOf"),
      newestInRoom: /* @__PURE__ */ __name(() => newestOf(builds, game.room()), "newestInRoom"),
      async prune() {
        const room = game.room();
        if (Object.keys(entries).every((uid) => room.has(uid)))
          return;
        await store.write(buildsPath, Object.fromEntries(Object.entries(entries).filter(([uid]) => room.has(uid))), FEATURE2);
      },
      onChange(listener) {
        listeners.push(listener);
      }
    };
  }
  __name(wireBuilds, "wireBuilds");

  // node_modules/altspacevr-kit/dist/src/net/room.js
  function chooseHost(current, room, line) {
    if (current !== null && room.has(current) && line.includes(current))
      return current;
    return line.find((uid) => room.has(uid)) ?? null;
  }
  __name(chooseHost, "chooseHost");
  function hostMissing(current, room) {
    return current === null || !room.has(current);
  }
  __name(hostMissing, "hostMissing");
  var readHost = /* @__PURE__ */ __name((value) => typeof value === "string" ? value : null, "readHost");
  var ROOM_SETTLE_MS = 5e3;
  var CLAIM_MS = 3e3;
  var LONGEST_CLAIM_BACKOFF_MS = 6e4;
  var HOST_SILENT_MS = 5e3;
  var LONGEST_DISPUTE_MS = 3e4;
  var SILENCE_CHECK_MS = 1e3;
  var STALLED_MS = 3 * SILENCE_CHECK_MS;
  var LEAVE_SETTLE_MS = 2e3;
  var LEAVE_POLL_MS = 100;
  function waitUntilGone(leaver, room, then, waited = 0) {
    if (leaver === null || !room().has(leaver) || waited >= LEAVE_SETTLE_MS) {
      then();
      return;
    }
    setTimeout(() => waitUntilGone(leaver, room, then, waited + LEAVE_POLL_MS), LEAVE_POLL_MS);
  }
  __name(waitUntilGone, "waitUntilGone");
  function claimAfter(host, me, line) {
    if (host === null || !me || me === host)
      return null;
    const place2 = line.filter((uid) => uid !== host).indexOf(me);
    return place2 < 0 ? null : HOST_SILENT_MS + place2 * CLAIM_MS;
  }
  __name(claimAfter, "claimAfter");
  function noteDispute(game) {
    game.claimEpisode ?? (game.claimEpisode = { startedAt: Date.now(), activityAt: Date.now() });
    game.claimEpisode.activityAt = Date.now();
  }
  __name(noteDispute, "noteDispute");
  function claimsOn(store, game, hostPath) {
    let claimedAt = Number.NEGATIVE_INFINITY;
    let pending = false;
    let lostClaims = 0;
    let backOffUntil = 0;
    let challenged = null;
    let wonAt = Number.NEGATIVE_INFINITY;
    let revision = 0;
    return {
      claim() {
        const me = game.me();
        const now = Date.now();
        if (!me || game.watchOnly || now < backOffUntil || now - claimedAt < CLAIM_MS)
          return;
        claimedAt = now;
        pending = true;
        if (game.host !== me)
          challenged = game.host !== null && game.room().has(game.host) ? game.host : null;
        if (challenged)
          noteDispute(game);
        const attempt = ++revision;
        void store.write(hostPath, me, "Host", () => revision === attempt && !game.watchOnly);
      },
      abandon() {
        pending = false;
        challenged = null;
        revision += 1;
        claimedAt = Date.now();
      },
      pending: /* @__PURE__ */ __name(() => pending, "pending"),
      // a challenged host that answers no sooner than a silence after the claim landed was silent indeed
      challenged: /* @__PURE__ */ __name(() => pending || Date.now() - wonAt < HOST_SILENT_MS ? challenged : null, "challenged"),
      follow(host) {
        if (pending && host === game.me())
          wonAt = Date.now();
        pending = false;
        if (host !== game.me()) {
          challenged = null;
          revision += 1;
        }
        if (host === null || host === game.me())
          return;
        const now = Date.now();
        if (now - claimedAt >= CLAIM_MS) {
          lostClaims = 0;
          return;
        }
        lostClaims += 1;
        backOffUntil = now + Math.min(LONGEST_CLAIM_BACKOFF_MS, CLAIM_MS * 2 ** (lostClaims - 1));
      }
    };
  }
  __name(claimsOn, "claimsOn");
  function silenceOf(heardAt, awakeSince, now) {
    return now - Math.max(heardAt, awakeSince);
  }
  __name(silenceOf, "silenceOf");
  async function wireRoom(scene, store, game, link, { hostPath, handoverTag = `${hostPath}:handover`, alivePath, builds, resetGame, aliveEverySeconds, staleAfterSeconds: staleAfterSeconds2, resumeWithinSeconds }) {
    const loadedAt = Date.now();
    const settled = /* @__PURE__ */ __name(() => Date.now() - loadedAt >= ROOM_SETTLE_MS, "settled");
    const { claim, follow, abandon, pending, challenged } = claimsOn(store, game, hostPath);
    let awakeSince = loadedAt;
    let checkedAt = loadedAt;
    let resumingUntil = 0;
    const deferSilence = /* @__PURE__ */ __name(() => {
      awakeSince = Date.now();
    }, "deferSilence");
    const observePause = /* @__PURE__ */ __name((now) => {
      if (now - checkedAt > STALLED_MS || store.writing())
        awakeSince = now;
    }, "observePause");
    let hostedHere = false;
    const resetIfFollowing = /* @__PURE__ */ __name(() => {
      const me = game.me();
      if (!game.watchOnly && me && builds.hostLine().includes(me))
        return resetGame();
      console.log(TEXT.room.resetLeftToNewer);
      return Promise.resolve();
    }, "resetIfFollowing");
    let claiming = false;
    const claimIfStillMissing = /* @__PURE__ */ __name(() => {
      if (claiming)
        return;
      claiming = true;
      setTimeout(() => {
        claiming = false;
        const me = game.me();
        if (me && hostMissing(game.host, game.room()) && builds.hostLine().includes(me))
          claim();
      }, CLAIM_MS);
    }, "claimIfStillMissing");
    let handingOver = false;
    const passHost = /* @__PURE__ */ __name(async (host) => {
      if (!game.isHost() || handingOver)
        return;
      handingOver = true;
      try {
        await scene.OneShot({ tag: handoverTag, host });
        takeHost(host, true);
        await store.write(hostPath, host, "Host", () => game.host === host);
      } catch (error) {
        console.warn(TEXT.room.handoverMissed(errorCode(error)));
      } finally {
        handingOver = false;
      }
    }, "passHost");
    const handOver = /* @__PURE__ */ __name(() => {
      const me = game.me();
      const others = new Set([...game.room()].filter((uid) => uid !== me));
      return passHost(chooseHost(null, others, builds.hostLine()));
    }, "handOver");
    let waiting = false;
    const elect = /* @__PURE__ */ __name(() => {
      const settling = ROOM_SETTLE_MS - (Date.now() - loadedAt);
      if (game.host !== null && settling > 0) {
        if (!waiting) {
          waiting = true;
          setTimeout(() => {
            waiting = false;
            elect();
          }, settling);
        }
        return;
      }
      if (game.isHost() && game.watchOnly) {
        void handOver();
        return;
      }
      const chosen = chooseHost(game.host, game.room(), builds.hostLine());
      if (chosen === game.host)
        return;
      if (chosen === null) {
        if (game.isHost())
          void passHost(null);
        return;
      }
      const me = game.me();
      if (chosen === me)
        claim();
      else if (game.isHost() && me && !builds.hostLine().includes(me))
        void handOver();
      else if (!game.isHost())
        claimIfStillMissing();
    }, "elect");
    let handoverAskedAt = Number.NEGATIVE_INFINITY;
    const takeOverForNewerBuild = /* @__PURE__ */ __name(() => {
      const me = game.me();
      const host = game.host;
      if (!me || hostedHere || !settled() || host === null || host === me)
        return;
      const line = builds.hostLine();
      if (line[0] !== me || !line.includes(host) || !link.caughtUp())
        return;
      const mine = builds.buildOf(me);
      const theirs = builds.buildOf(host);
      if (!mine || !theirs || !newerBuild(mine, theirs) || Date.now() - handoverAskedAt < CLAIM_MS)
        return;
      handoverAskedAt = Date.now();
      void scene.OneShot({ tag: handoverTag, request: true, host }).catch((error) => console.warn(TEXT.room.handoverMissed(errorCode(error))));
    }, "takeOverForNewerBuild");
    const lostRole = /* @__PURE__ */ __name((host, handedOver) => {
      const hostBuild = builds.buildOf(host);
      const newer = hostBuild !== void 0 && newerBuild(hostBuild, builds.mine);
      if (newer)
        console.log(TEXT.room.newerBuildHosts(game.nameOf(host), host));
      else if (!handedOver)
        console.warn(TEXT.room.claimLost(game.nameOf(host), host));
    }, "lostRole");
    const refused = /* @__PURE__ */ new Set();
    const takeHost = /* @__PURE__ */ __name((host, handedOver = false, resuming = false) => {
      if (handedOver) {
        abandon();
        delete game.claimEpisode;
      }
      if (host === game.host)
        return;
      const me = game.me();
      if (host === me && game.host !== null && !handedOver && !pending())
        return;
      const now = Date.now();
      observePause(now);
      const silent = silenceOf(link.heardAt(), awakeSince, now) >= HOST_SILENT_MS;
      const woke = now < resumingUntil || now - checkedAt > HOST_SILENT_MS;
      const missing = hostMissing(game.host, game.room());
      const successor = chooseHost(null, new Set([...game.room()].filter((uid) => uid !== game.host)), builds.hostLine());
      const expected = host === null || host === successor || !settled();
      const refusedClaim = host !== null && host === challenged() && game.room().has(host);
      const mayFollow = handedOver || refusedClaim || (game.isHost() ? missing || woke || resuming && silent : (missing || silent) && expected);
      if (!mayFollow) {
        if (game.isHost() && me) {
          if (!refused.has(host))
            console.warn(TEXT.room.claimRefused(host === null ? TEXT.room.noHost : game.nameOf(host), host));
          refused.add(host);
          noteDispute(game);
          void store.write(hostPath, me, "Host", () => game.isHost() && !game.watchOnly);
        }
        return;
      }
      follow(host);
      if (host !== me)
        delete game.claimEpisode;
      if (host === me && me)
        hostedHere = true;
      if (game.isHost() && host !== null)
        lostRole(host, handedOver);
      if (host !== null)
        console.log(TEXT.room.hostRuns(host === me ? TEXT.room.thisPlayer : game.nameOf(host), host));
      game.host = host;
      if (refusedClaim)
        awakeSince = now;
      resumingUntil = 0;
    }, "takeHost");
    const mayPassTo = /* @__PURE__ */ __name((uid) => {
      const candidate = builds.buildOf(uid);
      const live = builds.liveBuild();
      if (!candidate || !live || builds.hostLine()[0] !== uid)
        return false;
      return sameBuild(candidate, live) && newerBuild(candidate, builds.mine);
    }, "mayPassTo");
    link.onHeartbeat((uid) => {
      if (game.isHost() && refused.has(uid) && game.room().has(uid) && mayPassTo(uid)) {
        void passHost(uid);
        return;
      }
      if (game.claimEpisode && refused.has(uid))
        noteDispute(game);
      if (uid !== challenged() || !game.room().has(uid))
        return;
      const restoring = game.isHost() || pending();
      if (game.host === uid) {
        follow(uid);
        delete game.claimEpisode;
        deferSilence();
      } else
        takeHost(uid);
      if (restoring)
        void store.write(hostPath, uid, "Host", () => game.host === uid);
    });
    scene.On("one-shot", (event) => {
      const message = readTagged(event.detail.data, handoverTag);
      const sender = senderOf(scene, event.detail.fromId);
      if (!message || !sender)
        return;
      if (message.request === true) {
        if (game.isHost() && message.host === game.host && mayPassTo(sender.uid))
          void passHost(sender.uid);
        return;
      }
      if (sender.uid !== game.host && sender.uid !== challenged())
        return;
      if (message.host !== null && typeof message.host !== "string")
        return;
      takeHost(message.host, true);
    });
    takeHost(readHost(await store.read(hostPath, "Host")));
    scene.On("space-state", (event) => {
      if (!event.detail.full || game.host === null)
        return;
      abandon();
      const now = Date.now();
      if (game.isHost() && silenceOf(link.heardAt(), awakeSince, now) >= HOST_SILENT_MS)
        resumingUntil = now + CLAIM_MS;
    });
    store.watch(hostPath, (value, live) => {
      takeHost(readHost(value), false, !live);
      elect();
    });
    scene.On("user-joined", elect);
    const afterLeaving = /* @__PURE__ */ __name(() => {
      if (challenged() !== null && !game.room().has(challenged()))
        abandon();
      for (const host of refused)
        if (host === null || !game.room().has(host))
          refused.delete(host);
      if (refused.size === 0)
        delete game.claimEpisode;
      elect();
    }, "afterLeaving");
    scene.On("user-left", (event) => {
      const leaver = event.detail?.uid;
      waitUntilGone(typeof leaver === "string" ? leaver : null, () => game.room(), afterLeaving);
    });
    scene.On("user-leaving", (event) => {
      const { isLastUser, waitUntil } = event.detail;
      if (isLastUser) {
        waitUntil(resetIfFollowing());
        return;
      }
      if (game.isHost())
        waitUntil(handOver());
    });
    builds.onChange(elect);
    const foundAlive = await wireAliveStamp(store, game, alivePath, aliveEverySeconds);
    let silenceClaimedAt = 0;
    setInterval(() => {
      const now = Date.now();
      observePause(now);
      if (now - checkedAt > STALLED_MS) {
        if (game.isHost() && now - checkedAt > HOST_SILENT_MS) {
          resumingUntil = now + CLAIM_MS;
          void store.read(hostPath, "Host").then((value) => takeHost(readHost(value), false, true));
        }
        awakeSince = now;
      }
      checkedAt = now;
      const episode = game.claimEpisode;
      const quiet = episode && challenged() === null && now - episode.activityAt >= CLAIM_MS;
      if (episode && (quiet || now - episode.startedAt >= LONGEST_DISPUTE_MS))
        delete game.claimEpisode;
      if (game.isHost() && settled())
        void builds.prune();
      takeOverForNewerBuild();
      const me = game.me();
      const wait2 = claimAfter(game.host, me, builds.hostLine());
      const silent = silenceOf(link.heardAt(), awakeSince, now);
      if (!me || wait2 === null || silent < wait2 || now - silenceClaimedAt < CLAIM_MS)
        return;
      silenceClaimedAt = now;
      const silentHost = game.host;
      void store.read(hostPath, "Host").then((value) => {
        observePause(Date.now());
        if (game.host !== silentHost || silenceOf(link.heardAt(), awakeSince, Date.now()) < wait2)
          return;
        takeHost(readHost(value));
        if (game.host !== silentHost)
          return;
        console.warn(TEXT.room.hostSilent(game.nameOf(silentHost), Math.round(silent / 1e3)));
        claim();
      });
    }, SILENCE_CHECK_MS);
    void builds.announce();
    elect();
    setTimeout(() => {
      const me = game.me();
      const othersPresent = [...game.room()].some((uid) => uid !== me);
      const found = foundAlive();
      if (!roomWasEmpty(found, me, othersPresent, Date.now(), staleAfterSeconds2, resumeWithinSeconds))
        return;
      console.log(found ? TEXT.room.leftBehind(game.nameOf(found.uid), found.uid) : TEXT.room.neverRun);
      void resetIfFollowing();
    }, ROOM_SETTLE_MS);
    return { handOver, deferSilence };
  }
  __name(wireRoom, "wireRoom");

  // node_modules/altspacevr-kit/dist/src/sdk/capabilities.js
  var CAPABILITIES = {
    vectors: ["Vector2", "Vector3", "Vector4", "Quaternion"],
    roomEvents: ["Scene.GetInstance", "Scene#On"],
    sceneObjects: ["Scene#Find"],
    objectPaths: ["Scene#FindByPath"],
    spaceState: ["Scene#SpaceStateGet", "Scene#SpaceStateSet"],
    spaceStateListing: ["Scene#SpaceStateGetAll", "Scene#SpaceStateDelete", "Scene#Off"],
    userState: ["Scene#UserStateSet", "Scene#UserStateGet"],
    oneShots: ["Scene#OneShot"],
    roleToken: ["Scene#GetRoleToken"],
    roomInfo: ["Scene#GetRoomInfo"],
    teleport: ["Scene#TeleportTo"],
    spawnPoint: ["Scene#SetSpawnPoint"],
    graphMessages: ["Scene#SendToVisualScripting"],
    toasts: ["Scene#ShowToast"],
    xpGrants: ["Unity.GrantXP#GrantKey"],
    xpStatus: ["Scene#HostExtension"],
    inputNames: ["KeyCode.Space", "ButtonType.PRIMARY", "HandSide.LEFT"],
    inputBlocking: [
      "Scene#SetBlockLeftThumbstick",
      "Scene#SetBlockRightThumbstick",
      "Scene#SetBlockRightPrimary",
      "Scene#SetBlockRightSecondary",
      "Scene#SetBlockLeftTrigger",
      "Scene#SetBlockRightTrigger",
      "Scene#SetBlockLeftThumbstickClick",
      "Scene#SetBlockRightThumbstickClick"
    ],
    objectPlacement: [
      "GameObject#SetActive",
      "GameObject#SetPosition",
      "GameObject#SetRotation",
      "GameObject#SetLocalPosition",
      "GameObject#SetLocalRotation",
      "GameObject#SetLocalScale",
      "GameObject#SetParent",
      "GameObject#WatchTransform",
      "PN.position",
      "PN.rotation"
    ],
    grabRelease: ["GameObject#ReleaseGrab"],
    clickTargets: ["GameObject#SetLayer", "L.UI", "BoxCollider"],
    syncedOwnership: ["CT.SyncedObject", "SyncedObject#DoIOwn"],
    objectComponents: ["GameObject#AddComponent", "GameObject#GetComponent", "CT.AudioSource", "CT.Rigidbody"],
    lights: ["CT.Light"],
    objectEvents: ["GameObject#On"],
    componentLookup: ["GameObject#GetComponentAsync", "GameObject#GetComponentsInChildrenAsync"],
    screenTransforms: ["Unity.Transform#TransformPoint", "PN.localScale"],
    rendererColours: ["Unity.Renderer#SetMaterialColor", "Unity.Renderer#ClearMaterialProperties"],
    particleStops: ["Unity.ParticleSystem#Play", "Unity.ParticleSystem#Stop"],
    animatorBools: ["Unity.Animator#SetBool"],
    animatorFades: ["Unity.Animator#CrossFadeInFixedTime"],
    sounds: ["AudioSource#PlayOneShot", "AudioSource#Play"],
    audioStreams: [
      "Unity.AudioStream#SetUrl",
      "Unity.AudioStream#SetLoop",
      "Unity.AudioStream#SetPlayOnEnable",
      "Unity.AudioStream#Play",
      "Unity.AudioStream#Stop",
      "Unity.AudioStream#GetState",
      "Unity.AudioStream#GetFailureReason",
      "Unity.BSAudioStreamState.Playing",
      "Unity.BSAudioStreamState.Stopped",
      "Unity.BSAudioStreamState.Failed"
    ],
    playerPhysics: ["PlayerPhysics"],
    bodies: ["Rigidbody#MovePosition", "Rigidbody#MoveRotation"],
    headAttachments: ["AttachedObject#Attach", "AvatarBoneName.HEAD"],
    headWear: [
      "AttachedObject#Attach",
      "AttachedObject#Detach",
      "AvatarBoneName.HEAD",
      "ColliderEvents",
      "IsPlayerTag",
      "PlayerTag.HEAD"
    ],
    sceneSettings: ["SceneSettings", "Scene#SetSettings"],
    billboards: ["Billboard"],
    worldOptions: ["WorldOption"],
    // looked for on the element the kit builds: the app defines AddClass on each concrete element, not on their UIElement base
    panels: [
      "UIPanel",
      "UIPanel#SetBackgroundColor",
      "UIVisualElement",
      "UIVisualElement#AddClass",
      "UIVisualElement#SetStyles",
      "UIVisualElement#OnClick",
      "UIVisualElement#Destroy"
    ],
    panelWidgets: [
      "UIKitText",
      "UIKitButton#OnClick",
      "UIKitToggle#OnChange",
      "UIKitSlider#OnChange",
      "UIKitProgressBar",
      "UIKitCard#OnChange",
      "UIKitCard#OnClick"
    ]
  };

  // node_modules/altspacevr-kit/dist/src/sdk/localPlayer.js
  var NOT_JOINED_ID = "local";
  var joined = /* @__PURE__ */ __name((user) => Boolean(user?.uid && user.id && user.id !== NOT_JOINED_ID), "joined");
  function localPlayer(scene) {
    const own = scene.localUser;
    if (own && joined(own))
      return own;
    const sessionId = own?.id && own.id !== NOT_JOINED_ID ? own.id : void 0;
    const entry = Object.values(scene.users).find((user) => user !== void 0 && joined(user) && (user.isLocal || own?.uid && user.uid === own.uid || user.id === sessionId));
    return entry ?? (own?.uid ? own : void 0);
  }
  __name(localPlayer, "localPlayer");

  // node_modules/altspacevr-kit/dist/src/sdk/roles.js
  var ASK_AGAIN_MS = 2e3;
  var ASKS = 30;
  var pause = /* @__PURE__ */ __name((ms) => new Promise((resolve) => setTimeout(resolve, ms)), "pause");
  async function ownsWorld(scene, wait2 = pause) {
    let room = await scene.GetRoomInfo?.();
    for (let ask = 1; ; ask++) {
      if (room?.ok && room.roomKind !== "")
        return room.world?.isOwner === true;
      try {
        return (await scene.GetRoleToken()).role === "owner";
      } catch (error) {
        if (ask >= ASKS) {
          console.log(TEXT.roles.noToken(errorCode(error)));
          return false;
        }
        await wait2(ASK_AGAIN_MS);
        if (room?.ok)
          room = await scene.GetRoomInfo?.();
      }
    }
  }
  __name(ownsWorld, "ownsWorld");

  // node_modules/altspacevr-kit/dist/src/net/requests.js
  var CONFIRM_WITHIN_SECONDS = 2;
  var RESENDS_TO_SAME_HOST = 2;
  var REQUESTS_PER_SECOND = 8;
  var IN_FLIGHT_MS = 1e3;
  var HOST_CHECK_MS = 500;
  var PRESS_KEPT_MS = 3e4;
  var SECOND_MS = 1e3;
  function capPerSender(game, perSecond, rememberMs, freeRepeats) {
    const senders = /* @__PURE__ */ new Map();
    const warned = /* @__PURE__ */ new Set();
    return (uid, pressId, request, now) => {
      for (const [known, kept] of senders) {
        if (now - kept.lastAt < rememberMs)
          continue;
        senders.delete(known);
        warned.delete(known);
      }
      const sender = senders.get(uid) ?? { seen: /* @__PURE__ */ new Map(), counted: [], lastAt: now };
      sender.lastAt = now;
      senders.set(uid, sender);
      for (const [press2, first] of sender.seen)
        if (now - first.at >= rememberMs)
          sender.seen.delete(press2);
      const press = typeof pressId === "string" ? pressId : null;
      const firstSeen = press === null ? void 0 : sender.seen.get(press);
      const repeat = firstSeen !== void 0 && sameStoredValue(firstSeen.request, request);
      if (repeat && firstSeen.repeats < freeRepeats) {
        firstSeen.repeats += 1;
        return true;
      }
      sender.counted = sender.counted.filter((at) => now - at < SECOND_MS);
      if (sender.counted.length < perSecond) {
        sender.counted.push(now);
        if (press !== null && !repeat)
          sender.seen.set(press, { at: now, request, repeats: 0 });
        return true;
      }
      if (!warned.has(uid)) {
        warned.add(uid);
        console.warn(TEXT.requests.tooMany(game.nameOf(uid), uid, perSecond));
      }
      return false;
    };
  }
  __name(capPerSender, "capPerSender");
  function wireRequests(scene, game, channel, { confirmWithinSeconds = CONFIRM_WITHIN_SECONDS, resendsToSameHost = RESENDS_TO_SAME_HOST, requestsPerSecond = REQUESTS_PER_SECOND, heartbeat } = {}) {
    let disposed = false;
    let handler = null;
    let pressed = [];
    const loadId = Date.now().toString(36);
    let pressCount = 0;
    let firstSends = [];
    let askedHost = game.host;
    let lastHeard = Date.now();
    let ownsHere = null;
    const asksOwnership = channel.needsAdmin === true || channel.ownership !== void 0;
    const hostPressReady = /* @__PURE__ */ __name(() => !channel.needsAdmin || ownsHere !== null, "hostPressReady");
    const hostPressFromAdmin = /* @__PURE__ */ __name(() => asksOwnership ? ownsHere ?? false : null, "hostPressFromAdmin");
    const resendHorizonMs = (confirmWithinSeconds * (resendsToSameHost + 1) + 1) * 1e3;
    const settleOwnership = /* @__PURE__ */ __name((owns) => {
      if (disposed)
        return;
      ownsHere = owns;
      if (!game.isHost())
        return;
      catchUpHost(Date.now());
      serveQueuedHere();
    }, "settleOwnership");
    const ownershipDeadline = channel.needsAdmin ? setTimeout(() => {
      console.warn(TEXT.requests.ownershipSlow(PRESS_KEPT_MS / SECOND_MS));
      settleOwnership(false);
    }, PRESS_KEPT_MS - HOST_CHECK_MS) : null;
    if (asksOwnership)
      void (channel.ownership ?? ownsWorld(scene)).then((owns) => {
        if (ownershipDeadline !== null)
          clearTimeout(ownershipDeadline);
        settleOwnership(owns);
      });
    const withinCap = capPerSender(game, requestsPerSecond, resendHorizonMs, resendsToSameHost);
    const hear = /* @__PURE__ */ __name((event) => {
      if (!game.isHost() || !handler)
        return;
      const message = readTagged(event.detail.data, channel.tag);
      const request = message ? channel.read(message) : null;
      const sender = senderOf(scene, event.detail.fromId);
      if (request && sender && withinCap(sender.uid, message?.pressId, request, Date.now()))
        handler(request, sender.uid, event.detail.fromAdmin === true);
    }, "hear");
    scene.On("one-shot", hear);
    const deliver = /* @__PURE__ */ __name((entry, host) => {
      entry.sentTo = host;
      entry.sentAt = Date.now();
      scene.OneShot({ ...entry.request, tag: channel.tag, pressId: entry.pressId }).catch((error) => console.warn(TEXT.requests.hostUnreachable(errorCode(error))));
    }, "deliver");
    const deliverPaced = /* @__PURE__ */ __name((entry, host, now) => {
      firstSends = firstSends.filter((at) => now - at < SECOND_MS);
      if (firstSends.length >= requestsPerSecond)
        return;
      firstSends.push(now);
      entry.resends = 0;
      deliver(entry, host);
    }, "deliverPaced");
    const letGo = /* @__PURE__ */ __name((keep) => {
      const dropped = pressed.filter((entry) => !keep(entry));
      pressed = pressed.filter(keep);
      for (const entry of dropped)
        channel.dropped?.(entry.request);
    }, "letGo");
    const handleHere = /* @__PURE__ */ __name((request) => {
      const me = game.me();
      if (me && handler)
        handler(request, me, hostPressFromAdmin());
    }, "handleHere");
    const stillWanted = /* @__PURE__ */ __name((now) => (entry) => !game.watchOnly && now - entry.pressedAt < PRESS_KEPT_MS && !channel.answered(entry.request), "stillWanted");
    const serveQueuedHere = /* @__PURE__ */ __name(() => {
      letGo(stillWanted(Date.now()));
      for (const entry of pressed)
        handleHere(entry.request);
      letGo(() => false);
    }, "serveQueuedHere");
    const send = /* @__PURE__ */ __name((request) => {
      if (disposed)
        return;
      if (game.watchOnly) {
        console.warn(TEXT.requests.watchOnly);
        return;
      }
      if (game.isHost() && hostPressReady()) {
        handleHere(request);
        return;
      }
      const now = Date.now();
      pressCount += 1;
      const entry = {
        request,
        pressId: `${loadId}.${pressCount}`,
        pressedAt: now,
        sentTo: null,
        sentAt: 0,
        resends: 0
      };
      letGo((kept) => now - kept.pressedAt < PRESS_KEPT_MS);
      pressed = [...pressed, entry];
      if (game.isHost())
        return;
      if (game.host === null)
        console.warn(TEXT.requests.choosingHost);
      else
        deliverPaced(entry, game.host, now);
    }, "send");
    const followHostChange = /* @__PURE__ */ __name(() => {
      const before = lastHeard - IN_FLIGHT_MS;
      letGo((entry) => entry.sentTo === null || entry.pressedAt >= before);
      for (const entry of pressed)
        entry.sentTo = null;
    }, "followHostChange");
    const catchUpHost = /* @__PURE__ */ __name((now) => {
      letGo(stillWanted(now));
      const host = game.host;
      if (host !== askedHost) {
        askedHost = host;
        followHostChange();
      } else if (host !== null)
        lastHeard = heartbeat ? heartbeat.heardAt() : now;
    }, "catchUpHost");
    const recheck = setInterval(() => {
      const now = Date.now();
      catchUpHost(now);
      const host = game.host;
      if (host === null)
        return;
      if (game.isHost()) {
        if (hostPressReady())
          serveQueuedHere();
        return;
      }
      for (const entry of pressed) {
        if (entry.sentTo !== host)
          deliverPaced(entry, host, now);
        else if (now - entry.sentAt >= confirmWithinSeconds * 1e3 && entry.resends < resendsToSameHost) {
          entry.resends += 1;
          console.log(TEXT.requests.resent(confirmWithinSeconds));
          deliver(entry, host);
        }
      }
    }, HOST_CHECK_MS);
    return {
      send,
      serve(next) {
        if (disposed)
          return;
        handler = next;
      },
      dispose() {
        disposed = true;
        handler = null;
        pressed = [];
        clearInterval(recheck);
        if (ownershipDeadline !== null)
          clearTimeout(ownershipDeadline);
        scene.Off("one-shot", hear);
      }
    };
  }
  __name(wireRequests, "wireRequests");

  // node_modules/altspacevr-kit/dist/src/net/snapshotLink.js
  var PHASE_ID_LENGTH_LIMIT = 64;
  var BEAT_CURRENT_MS = 2500;
  function readPhase(message) {
    const { phase, elapsed } = message;
    if (typeof phase !== "string" || phase.length === 0 || phase.length > PHASE_ID_LENGTH_LIMIT)
      return null;
    if (typeof elapsed !== "number" || !Number.isFinite(elapsed) || elapsed < 0)
      return null;
    return { id: phase, elapsedSeconds: elapsed };
  }
  __name(readPhase, "readPhase");
  function wireSnapshots(scene, room, channel) {
    let handler = null;
    let phase = null;
    let heardFrom = null;
    let heardSnapshot = false;
    let heard = Date.now();
    let lastHost = room.host;
    let heartbeat = null;
    scene.On("one-shot", (event) => {
      const message = readTagged(event.detail.data, channel.tag);
      if (!message)
        return;
      const sender = senderOf(scene, event.detail.fromId);
      if (!sender)
        return;
      const clock2 = message.beat === 1 ? readPhase(message) : null;
      const snapshot = clock2 ? null : channel.read(message);
      if (!clock2 && !snapshot)
        return;
      heartbeat?.(sender.uid);
      if (sender.uid !== room.host)
        return;
      heard = Date.now();
      heardFrom = sender.uid;
      heardSnapshot = clock2 === null;
      if (clock2) {
        phase = { ...clock2, heardAt: heard };
        return;
      }
      if (snapshot && handler)
        handler(snapshot);
    });
    return {
      onHeartbeat(next) {
        heartbeat = next;
      },
      send(packed) {
        const message = { ...packed, tag: channel.tag };
        const bytes = oneShotBytes(message);
        if (bytes > ONE_SHOT_BYTES) {
          console.warn(TEXT.snapshots.tooLarge(bytes, ONE_SHOT_BYTES));
          return;
        }
        scene.OneShot(message).catch((error) => console.warn(TEXT.snapshots.updateMissed(errorCode(error))));
      },
      beat({ id, elapsedSeconds }) {
        scene.OneShot({ tag: channel.tag, beat: 1, phase: id, elapsed: Math.round(elapsedSeconds * 100) / 100 }).catch((error) => console.warn(TEXT.snapshots.beatMissed(errorCode(error))));
      },
      onSnapshot(next) {
        handler = next;
      },
      heardPhase: /* @__PURE__ */ __name(() => phase, "heardPhase"),
      caughtUp: /* @__PURE__ */ __name(() => heardFrom !== null && heardFrom === room.host && (heardSnapshot || Date.now() - heard < BEAT_CURRENT_MS), "caughtUp"),
      heardAt() {
        if (room.host !== lastHost) {
          lastHost = room.host;
          heard = Date.now();
        }
        return heard;
      }
    };
  }
  __name(wireSnapshots, "wireSnapshots");

  // node_modules/altspacevr-kit/dist/src/features/controls/schemes.js
  var CONTROL_AXES = ["moveX", "moveY", "turn"];
  var CONTROL_BUTTONS = ["jump", "action", "exit"];
  var NEUTRAL_INTENTS = { moveX: 0, moveY: 0, turn: 0, jump: false, action: false, exit: false };
  var SHARED_BUTTONS = {
    jump: [{ button: "PRIMARY", hand: "RIGHT" }],
    action: [{ button: "TRIGGER_ACTION" }],
    exit: [{ button: "SECONDARY" }]
  };
  var APP_DESKTOP_KEYS = TEXT.controls.appDesktopKeys;
  var SHARED_KEY_BUTTONS = { jump: ["Return"], action: ["F"], exit: ["Backspace"] };
  var NO_TRIGGERS = { moveX: null, moveY: null, turn: null };
  var STEER_KEYS = {
    moveX: { less: [], more: [] },
    moveY: { less: ["DownArrow"], more: ["UpArrow"] },
    turn: { less: ["LeftArrow"], more: ["RightArrow"] }
  };
  var STEER = {
    sticks: { moveX: null, moveY: { hand: "LEFT", along: "y" }, turn: { hand: "LEFT", along: "x" } },
    triggers: NO_TRIGGERS,
    buttons: SHARED_BUTTONS,
    keyAxes: STEER_KEYS,
    keyButtons: SHARED_KEY_BUTTONS,
    deadZone: 0.15,
    stepsPerUnit: 10
  };
  var CONTROL_SCHEMES = {
    steer: STEER,
    "twin-stick": {
      ...STEER,
      sticks: { moveX: { hand: "LEFT", along: "x" }, moveY: { hand: "LEFT", along: "y" }, turn: { hand: "RIGHT", along: "x" } },
      keyAxes: {
        moveX: { less: ["J"], more: ["L"] },
        moveY: { less: ["K"], more: ["I"] },
        turn: { less: ["LeftArrow"], more: ["RightArrow"] }
      }
    },
    throttle: {
      ...STEER,
      triggers: { ...NO_TRIGGERS, moveY: "LEFT" },
      buttons: { ...SHARED_BUTTONS, action: [{ button: "TRIGGER_ACTION", hand: "RIGHT" }] }
    }
  };
  var DEFAULT_CONTROL_SCHEME = "steer";
  var resolveScheme = /* @__PURE__ */ __name((scheme) => typeof scheme === "string" ? CONTROL_SCHEMES[scheme] : scheme, "resolveScheme");
  var SIDES = { LEFT: "Left", RIGHT: "Right" };
  function takenControls(scheme) {
    const taken = /* @__PURE__ */ new Set();
    for (const axis of CONTROL_AXES) {
      const stick = scheme.sticks[axis];
      const trigger = scheme.triggers[axis];
      if (stick !== null)
        taken.add(`${SIDES[stick.hand]}Thumbstick`);
      if (trigger !== null)
        taken.add(`${SIDES[trigger]}Trigger`);
    }
    for (const intent of CONTROL_BUTTONS) {
      for (const { button, hand } of scheme.buttons[intent]) {
        if (button === "THUMBSTICKCLICK") {
          if (hand !== "RIGHT")
            taken.add("LeftThumbstickClick");
          if (hand !== "LEFT")
            taken.add("RightThumbstickClick");
        }
        if (hand === "LEFT")
          continue;
        if (button === "PRIMARY")
          taken.add("RightPrimary");
        if (button === "SECONDARY")
          taken.add("RightSecondary");
      }
    }
    return [...taken];
  }
  __name(takenControls, "takenControls");
  function appKeyBindings(scheme) {
    const bindings = [
      ...CONTROL_AXES.flatMap((axis) => [...scheme.keyAxes[axis].less, ...scheme.keyAxes[axis].more].map((key) => ({ key, binding: axis }))),
      ...CONTROL_BUTTONS.flatMap((button) => scheme.keyButtons[button].map((key) => ({ key, binding: button })))
    ];
    return bindings.flatMap(({ key, binding }) => {
      const appUse = Object.hasOwn(APP_DESKTOP_KEYS, key) ? APP_DESKTOP_KEYS[key] : void 0;
      return appUse === void 0 ? [] : [{ key, binding, appUse }];
    });
  }
  __name(appKeyBindings, "appKeyBindings");
  function rebindControls(scheme, changes) {
    return {
      sticks: { ...scheme.sticks, ...changes.sticks },
      triggers: { ...scheme.triggers, ...changes.triggers },
      buttons: { ...scheme.buttons, ...changes.buttons },
      keyAxes: { ...scheme.keyAxes, ...changes.keyAxes },
      keyButtons: { ...scheme.keyButtons, ...changes.keyButtons },
      deadZone: changes.deadZone ?? scheme.deadZone,
      stepsPerUnit: changes.stepsPerUnit ?? scheme.stepsPerUnit
    };
  }
  __name(rebindControls, "rebindControls");

  // node_modules/altspacevr-kit/dist/src/features/controls/mapper.js
  var clamp = /* @__PURE__ */ __name((value) => Math.max(-1, Math.min(1, value)), "clamp");
  var sameIntents = /* @__PURE__ */ __name((left, right) => CONTROL_AXES.every((axis) => left[axis] === right[axis]) && CONTROL_BUTTONS.every((button) => left[button] === right[button]), "sameIntents");
  function createIntentMapper(scheme, names) {
    const onAppKeys = appKeyBindings(scheme);
    if (onAppKeys.length > 0)
      throw new Error(TEXT.controls.appKeys(onAppKeys));
    const unknown = [];
    const known = /* @__PURE__ */ __name((kind, name, value) => {
      if (value !== void 0)
        return value;
      if (!unknown.some((entry) => entry.kind === kind && entry.name === name))
        unknown.push({ kind, name });
      return null;
    }, "known");
    const handOf = /* @__PURE__ */ __name((name) => known("hand", name, names.hand(name)), "handOf");
    const keysOf = /* @__PURE__ */ __name((keyNames) => keyNames.flatMap((name) => known("key", name, names.key(name)) ?? []), "keysOf");
    const keyAxes = Object.fromEntries(CONTROL_AXES.map((axis) => [axis, { less: keysOf(scheme.keyAxes[axis].less), more: keysOf(scheme.keyAxes[axis].more) }]));
    const keyButtons = Object.fromEntries(CONTROL_BUTTONS.map((button) => [button, keysOf(scheme.keyButtons[button])]));
    const buttons = Object.fromEntries(CONTROL_BUTTONS.map((intent) => [
      intent,
      scheme.buttons[intent].flatMap((binding) => {
        const button = known("button", binding.button, names.button(binding.button));
        const hand = binding.hand === void 0 ? null : handOf(binding.hand);
        return button === null || binding.hand !== void 0 && hand === null ? [] : [{ button, hand }];
      })
    ]));
    const sticks = Object.fromEntries(CONTROL_AXES.map((axis) => {
      const stick = scheme.sticks[axis];
      const hand = stick === null ? null : handOf(stick.hand);
      return [axis, stick === null || hand === null ? null : { hand, along: stick.along }];
    }));
    const triggers = Object.fromEntries(CONTROL_AXES.map((axis) => {
      const hand = scheme.triggers[axis];
      return [axis, hand === null ? null : handOf(hand)];
    }));
    const stickAt = /* @__PURE__ */ new Map();
    const triggerAt = /* @__PURE__ */ new Map();
    const keysDown = /* @__PURE__ */ new Set();
    const buttonsDown = /* @__PURE__ */ new Set();
    let intents = { ...NEUTRAL_INTENTS };
    const stickPart = /* @__PURE__ */ __name((axis) => {
      const stick = sticks[axis];
      const value = stick === null ? 0 : stickAt.get(stick.hand)?.[stick.along] ?? 0;
      return Math.abs(value) < scheme.deadZone ? 0 : value;
    }, "stickPart");
    const keyPart = /* @__PURE__ */ __name((axis) => (keyAxes[axis].more.some((key) => keysDown.has(key)) ? 1 : 0) - (keyAxes[axis].less.some((key) => keysDown.has(key)) ? 1 : 0), "keyPart");
    const triggerPart = /* @__PURE__ */ __name((axis) => {
      const hand = triggers[axis];
      return hand === null ? 0 : triggerAt.get(hand) ?? 0;
    }, "triggerPart");
    const axisValue = /* @__PURE__ */ __name((axis) => {
      const stepped = Math.round(clamp(stickPart(axis) + triggerPart(axis) + keyPart(axis)) * scheme.stepsPerUnit);
      return stepped === 0 ? 0 : stepped / scheme.stepsPerUnit;
    }, "axisValue");
    const buttonHeld = /* @__PURE__ */ __name((intent) => keyButtons[intent].some((key) => keysDown.has(key)) || buttons[intent].some(({ button, hand }) => [...buttonsDown].some((held) => held === `${button}:${hand}` || hand === null && held.startsWith(`${button}:`))), "buttonHeld");
    const record = /* @__PURE__ */ __name((event) => {
      switch (event.kind) {
        case "stick":
          stickAt.set(event.hand, { x: event.x, y: event.y });
          return;
        case "trigger":
          triggerAt.set(event.hand, event.value);
          return;
        case "button":
          if (event.down)
            buttonsDown.add(`${event.button}:${event.side}`);
          else
            buttonsDown.delete(`${event.button}:${event.side}`);
          return;
        case "key":
          if (event.down)
            keysDown.add(event.key);
          else
            keysDown.delete(event.key);
      }
    }, "record");
    return {
      unknown,
      current: /* @__PURE__ */ __name(() => intents, "current"),
      input(event) {
        record(event);
        const next = {
          moveX: axisValue("moveX"),
          moveY: axisValue("moveY"),
          turn: axisValue("turn"),
          jump: buttonHeld("jump"),
          action: buttonHeld("action"),
          exit: buttonHeld("exit")
        };
        if (sameIntents(next, intents))
          return null;
        intents = next;
        return next;
      }
    };
  }
  __name(createIntentMapper, "createIntentMapper");

  // node_modules/altspacevr-kit/dist/src/features/controls/controls.js
  function inputNamesOf(sdk) {
    return {
      key: /* @__PURE__ */ __name((name) => sdk.KeyCode?.[name], "key"),
      button: /* @__PURE__ */ __name((name) => sdk.ButtonType?.[name], "button"),
      hand: /* @__PURE__ */ __name((name) => sdk.HandSide?.[name], "hand")
    };
  }
  __name(inputNamesOf, "inputNamesOf");
  var missingInputNames = /* @__PURE__ */ __name((sdk) => CAPABILITIES.inputNames.filter((path) => {
    const [owner = "", member = ""] = path.split(".");
    return Reflect.get(Reflect.get(sdk, owner) ?? {}, member) === void 0;
  }), "missingInputNames");
  function appInputNames() {
    const missing = missingInputNames(BS);
    if (missing.length > 0)
      console.warn(TEXT.capabilities.missing("inputNames", missing, TEXT.capabilities.without.inputNames));
    return { names: inputNamesOf(BS), warned: missing.length > 0 };
  }
  __name(appInputNames, "appInputNames");
  function watchControls(scene, { scheme = DEFAULT_CONTROL_SCHEME, onChange, names, devices = "all" }) {
    const app = names ? { names, warned: false } : appInputNames();
    const mapper = createIntentMapper(resolveScheme(scheme), app.names);
    if (!app.warned)
      for (const { kind, name } of mapper.unknown)
        console.warn(TEXT.controls.unknownName(kind, name));
    const feed = /* @__PURE__ */ __name((event) => {
      const changed = mapper.input(event);
      if (changed)
        onChange(changed);
    }, "feed");
    const handlers = {
      "key-press": /* @__PURE__ */ __name((event) => feed({ kind: "key", key: event.detail.key, down: true }), "key-press"),
      "key-release": /* @__PURE__ */ __name((event) => feed({ kind: "key", key: event.detail.key, down: false }), "key-release"),
      "button-pressed": /* @__PURE__ */ __name((event) => feed({ kind: "button", ...event.detail, down: true }), "button-pressed"),
      "button-released": /* @__PURE__ */ __name((event) => feed({ kind: "button", ...event.detail, down: false }), "button-released"),
      "controller-axis-update": /* @__PURE__ */ __name((event) => feed({ kind: "stick", ...event.detail }), "controller-axis-update"),
      "trigger-axis-update": /* @__PURE__ */ __name((event) => feed({ kind: "trigger", ...event.detail }), "trigger-axis-update")
    };
    scene.On("key-press", handlers["key-press"]);
    scene.On("key-release", handlers["key-release"]);
    if (devices === "all") {
      scene.On("button-pressed", handlers["button-pressed"]);
      scene.On("button-released", handlers["button-released"]);
      scene.On("controller-axis-update", handlers["controller-axis-update"]);
      scene.On("trigger-axis-update", handlers["trigger-axis-update"]);
    }
    return {
      current: mapper.current,
      dispose() {
        for (const [event, handler] of Object.entries(handlers))
          scene.Off(event, handler);
      }
    };
  }
  __name(watchControls, "watchControls");

  // node_modules/altspacevr-kit/dist/src/features/controls/wheel.js
  var withWheel = /* @__PURE__ */ __name((intents, wheelTurn) => wheelTurn === null ? intents : { ...intents, turn: wheelTurn }, "withWheel");

  // node_modules/altspacevr-kit/dist/src/features/mounts/record.js
  var WANTS = ["ride", "leave"];
  var RIDER_LENGTH_LIMIT = 128;
  var freeMount = /* @__PURE__ */ __name((ride = 0) => ({ ride, rider: null }), "freeMount");
  function readMountRecord(value) {
    if (value === null || typeof value !== "object")
      return null;
    const { ride, rider } = value;
    if (!isCount(ride))
      return null;
    if (rider === void 0 || rider === null)
      return freeMount(ride);
    return typeof rider === "string" && rider.length > 0 && rider.length <= RIDER_LENGTH_LIMIT ? { ride, rider } : null;
  }
  __name(readMountRecord, "readMountRecord");
  function readMountRequest(message, mounts) {
    const { mount, want, ride } = message;
    if (!isCount(mount) || mount >= mounts || !WANTS.includes(want) || !isCount(ride))
      return null;
    return { mount, want, ride };
  }
  __name(readMountRequest, "readMountRequest");
  function mountAnswered(request, record, { me, ridesAnother, riderPresent }) {
    if (request.want === "leave")
      return record.ride !== request.ride || record.rider !== me;
    return ridesAnother || record.ride >= request.ride || record.rider !== null && record.rider !== me && riderPresent;
  }
  __name(mountAnswered, "mountAnswered");

  // node_modules/altspacevr-kit/dist/src/features/mounts/host.js
  var MOUNT_TIMING = {
    beatSeconds: 5,
    silentReleaseAfterSeconds: 20,
    homeAfterSeconds: 90,
    resendSeconds: 10
  };
  var SECOND_MS2 = 1e3;
  function servedMount(record, request, by, ridesAnother) {
    if (request.want === "leave")
      return record.rider === by && request.ride === record.ride ? freeMount(record.ride) : null;
    if (record.rider !== null || ridesAnother || request.ride !== record.ride + 1)
      return null;
    return { ride: request.ride, rider: by };
  }
  __name(servedMount, "servedMount");
  function releaseDue(record, facts, timing) {
    if (record.rider === null)
      return false;
    return !facts.present || facts.silentMs >= timing.silentReleaseAfterSeconds * SECOND_MS2;
  }
  __name(releaseDue, "releaseDue");
  function homeDue(record, facts, timing) {
    if (record.rider !== null || record.ride === 0 || facts.sentHomeAfter === record.ride)
      return false;
    return facts.freeForMs >= timing.homeAfterSeconds * SECOND_MS2;
  }
  __name(homeDue, "homeDue");

  // node_modules/altspacevr-kit/dist/src/features/mounts/intentLink.js
  var DRIVE_INTENTS = ["moveX", "moveY", "turn", "jump", "action"];
  var INTENT_SENDS_PER_SECOND = 10;
  var sentValue = /* @__PURE__ */ __name((intents, intent) => {
    const value = intents[intent];
    return typeof value === "number" ? value : value ? 1 : 0;
  }, "sentValue");
  function linkIntents(send, sendsPerSecond = INTENT_SENDS_PER_SECOND) {
    const spacingMs = 1e3 / sendsPerSecond;
    const fields = new Map(DRIVE_INTENTS.map((intent) => [
      intent,
      { sent: 0, wanted: 0, sentAt: Number.NEGATIVE_INFINITY, timer: null }
    ]));
    const flush = /* @__PURE__ */ __name((intent) => {
      const field = fields.get(intent);
      field.timer = null;
      if (field.wanted === field.sent)
        return;
      const now = Date.now();
      const waitMs = field.sentAt + spacingMs - now;
      if (waitMs > 0) {
        field.timer = setTimeout(() => flush(intent), waitMs);
        return;
      }
      field.sent = field.wanted;
      field.sentAt = now;
      send(intent, field.wanted);
    }, "flush");
    const cancel = /* @__PURE__ */ __name(() => {
      for (const field of fields.values())
        if (field.timer !== null)
          clearTimeout(field.timer);
    }, "cancel");
    return {
      set(intents) {
        for (const intent of DRIVE_INTENTS) {
          const field = fields.get(intent);
          field.wanted = sentValue(intents, intent);
          if (field.timer === null)
            flush(intent);
        }
      },
      reset() {
        cancel();
        for (const [intent, field] of fields) {
          field.timer = null;
          field.sent = sentValue(NEUTRAL_INTENTS, intent);
          field.wanted = field.sent;
        }
      },
      dispose: cancel
    };
  }
  __name(linkIntents, "linkIntents");

  // node_modules/altspacevr-kit/dist/src/features/mounts/mounts.js
  var RIDER_LEFT = "left";
  var FEATURE3 = "Mount";
  var CHECK_MS = 1e3;
  var CLAIM_EVERY_MS = 1e3;
  var SIT_SETTLE_MS = 2e3;
  var SEAT_REACH_METRES = 1.5;
  var RESTORE_WAIT_MS = 2e3;
  var HOST_SETTLE_MS = ROOM_SETTLE_MS + 2 * CLAIM_MS;
  var distance = /* @__PURE__ */ __name((from, to) => Math.hypot(from.x - to.x, from.y - to.y, from.z - to.z), "distance");
  async function wireMounts(scene, store, room, options) {
    const timing = { ...MOUNT_TIMING, ...options.timing };
    const sendsPerSecond = options.sendsPerSecond ?? INTENT_SENDS_PER_SECOND;
    if (!(Number.isFinite(sendsPerSecond) && sendsPerSecond > 0))
      throw new Error(TEXT.mounts.badSendsPerSecond(sendsPerSecond));
    if (Array.isArray(options.scheme))
      throw new Error(TEXT.mounts.oneScheme(options.scheme.length));
    const bodies = options.bodies ?? options.graphs.map(() => null);
    if (bodies.length !== options.graphs.length)
      throw new Error(TEXT.mounts.bodiesPerGraph(bodies.length, options.graphs.length));
    const scheme = options.scheme ?? DEFAULT_CONTROL_SCHEME;
    const blocking = options.blockWhileRiding ?? true;
    const blockers = takenControls(resolveScheme(scheme)).filter((control) => !control.endsWith("Trigger")).map((control) => `SetBlock${control}`);
    const app = scene;
    const mounts = [...options.graphs.keys()];
    const records = mounts.map(() => freeMount());
    const bootedAt = Date.now();
    const heardAt = mounts.map(() => bootedAt);
    const freeSince = mounts.map(() => bootedAt);
    const sentHomeAfter = mounts.map(() => null);
    let riding = null;
    let unseated = Promise.resolve();
    const ridingListeners = /* @__PURE__ */ new Set();
    let asked = null;
    const cancelledAsks = /* @__PURE__ */ new Map();
    let exitHeld = false;
    let controls = NEUTRAL_INTENTS;
    let heldTurn = null;
    let doubtedAt = null;
    let dropped = null;
    const tenure = hostTenure(room);
    let blockWarned = false;
    let hostlessWarned = false;
    let disposed = false;
    const send = /* @__PURE__ */ __name(() => {
      if (riding)
        link.set(withWheel(controls, heldTurn));
    }, "send");
    const steer = /* @__PURE__ */ __name((intents) => {
      const exitPressed = intents.exit && !exitHeld;
      exitHeld = intents.exit;
      controls = intents;
      if (exitPressed && riding) {
        leave(getOff());
        return;
      }
      send();
    }, "steer");
    const keyboard = watchControls(scene, { scheme, devices: "keyboard", onChange: steer });
    const tell = /* @__PURE__ */ __name((mount, message, value) => app.SendToVisualScripting(`${options.graphs[mount]}:${message}`, value), "tell");
    const zeroIntents = /* @__PURE__ */ __name((mount) => {
      for (const intent of DRIVE_INTENTS)
        void tell(mount, intent, 0);
    }, "zeroIntents");
    const mayRide = /* @__PURE__ */ __name((mount, uid) => uid !== void 0 && (options.mayRide?.(mount, uid) ?? true), "mayRide");
    const link = linkIntents((intent, value) => {
      if (riding)
        void tell(riding.mount, intent, value);
    }, sendsPerSecond);
    const block = /* @__PURE__ */ __name((blocked) => {
      if (!blocking)
        return;
      const missing = blockers.filter((setter) => typeof app[setter] !== "function");
      if (missing.length > 0 && !blockWarned) {
        blockWarned = true;
        const members = missing.map((setter) => `Scene#${setter}`);
        console.warn(TEXT.capabilities.missing("inputBlocking", members, TEXT.capabilities.without.inputBlocking));
      }
      for (const setter of blockers)
        void app[setter]?.(blocked);
    }, "block");
    const fromPredecessor = /* @__PURE__ */ __name((mount, value) => {
      if (!tenure.justTookOver())
        return false;
      const record = readMountRecord(value);
      const own = records[mount];
      return record !== null && (record.ride > own.ride || record.rider === null && record.ride === own.ride);
    }, "fromPredecessor");
    const keys = mounts.map((mount) => ({
      path: `${options.path}.${mount}`,
      feature: FEATURE3,
      current: /* @__PURE__ */ __name(() => records[mount], "current"),
      adopts: /* @__PURE__ */ __name((value) => fromPredecessor(mount, value), "adopts")
    }));
    const owned = guardOwned(store, room, keys);
    const ridesAnother = /* @__PURE__ */ __name((uid, mount) => records.some((record, index) => index !== mount && record.rider !== null && record.rider === uid), "ridesAnother");
    const askerFacts = /* @__PURE__ */ __name((mount) => {
      const { rider } = records[mount];
      return {
        me: room.me(),
        // the room's record still seats a rider who has just got off, so this page's own ride decides
        ridesAnother: riding !== null && riding.mount !== mount,
        riderPresent: rider !== null && room.room().has(rider)
      };
    }, "askerFacts");
    const endAsk = /* @__PURE__ */ __name((request) => {
      if (request !== asked)
        return;
      asked = null;
      console.log(TEXT.mounts.neverLetOn(request.mount));
    }, "endAsk");
    const requests = wireRequests(scene, room, {
      tag: `${options.tag}:ask`,
      read: /* @__PURE__ */ __name((message) => readMountRequest(message, mounts.length), "read"),
      // a ride asked for again replaces the earlier press, which then needs sending no more
      answered: /* @__PURE__ */ __name((request) => request.want === "ride" && request !== asked || mountAnswered(request, records[request.mount], askerFacts(request.mount)), "answered"),
      // a ride the host turned down changes no record, so the ask ends when its press leaves the queue unanswered; the host's own ends as it serves it
      dropped: /* @__PURE__ */ __name((request) => {
        if (!room.isHost())
          endAsk(request);
      }, "dropped")
    });
    const beat = /* @__PURE__ */ __name(() => {
      if (!riding)
        return;
      heardAt[riding.mount] = Date.now();
      void app.OneShot({ tag: `${options.tag}:beat`, mount: riding.mount, ride: riding.ride });
    }, "beat");
    const ask = /* @__PURE__ */ __name((mount, ride) => {
      asked = { mount, want: "ride", ride };
      requests.send(asked);
    }, "ask");
    const getOn = /* @__PURE__ */ __name((mount, ride) => {
      riding = { mount, ride, since: Date.now(), seatedAt: null };
      asked = null;
      doubtedAt = null;
      dropped = null;
      link.reset();
      zeroIntents(mount);
      void tell(mount, "ride", 1);
      block(true);
      beat();
      for (const listener of ridingListeners)
        listener(mount);
    }, "getOn");
    const getOff = /* @__PURE__ */ __name(() => {
      const was = riding;
      if (!was)
        return null;
      riding = null;
      doubtedAt = null;
      link.reset();
      unseated = tell(was.mount, "ride", 0);
      zeroIntents(was.mount);
      block(false);
      for (const listener of ridingListeners)
        listener(null);
      return was;
    }, "getOff");
    const leave = /* @__PURE__ */ __name((was) => {
      if (was)
        requests.send({ mount: was.mount, want: "leave", ride: was.ride });
    }, "leave");
    const letGoFromBefore = /* @__PURE__ */ __name((mount, ride) => {
      console.log(TEXT.mounts.notAsked(mount));
      unseated = tell(mount, "ride", 0);
      zeroIntents(mount);
      requests.send({ mount, want: "leave", ride });
    }, "letGoFromBefore");
    const followOwnRide = /* @__PURE__ */ __name((record, ride, source, now) => {
      if (record.rider === room.me() && record.ride === ride.ride)
        doubtedAt = null;
      else if (source === "room")
        doubtedAt ?? (doubtedAt = now);
      else
        getOff();
    }, "followOwnRide");
    const followAsk = /* @__PURE__ */ __name((mount, record, previous, request) => {
      const me = room.me();
      if (record.rider === me && record.ride === request.ride)
        getOn(mount, record.ride);
      else if (record.ride >= request.ride || record.rider !== null && record.rider !== me && room.room().has(record.rider))
        asked = null;
      else if (record.rider === null && previous.rider !== null)
        ask(mount, request.ride);
    }, "followAsk");
    const followUnasked = /* @__PURE__ */ __name((mount, ride, source) => {
      if (cancelledAsks.get(mount) === ride) {
        cancelledAsks.delete(mount);
        requests.send({ mount, want: "leave", ride });
      } else if (dropped?.mount === mount && dropped.ride === ride)
        getOn(mount, ride);
      else if (source === "boot")
        letGoFromBefore(mount, ride);
    }, "followUnasked");
    const sync = /* @__PURE__ */ __name((mount, previous, source) => {
      if (disposed)
        return;
      const record = records[mount];
      const now = Date.now();
      if (record.rider !== previous.rider || record.ride !== previous.ride) {
        heardAt[mount] = now;
        if (record.rider === null)
          freeSince[mount] = now;
      }
      if (dropped?.mount === mount && record.ride !== dropped.ride)
        dropped = null;
      if (record.ride > (cancelledAsks.get(mount) ?? Number.POSITIVE_INFINITY))
        cancelledAsks.delete(mount);
      if (riding?.mount === mount)
        followOwnRide(record, riding, source, now);
      if (asked?.mount === mount)
        followAsk(mount, record, previous, asked);
      if (record.rider === room.me() && riding?.mount !== mount)
        followUnasked(mount, record.ride, source);
    }, "sync");
    const settleDoubt = /* @__PURE__ */ __name((now) => {
      if (!riding || doubtedAt === null || now - doubtedAt < RESTORE_WAIT_MS)
        return;
      dropped = { mount: riding.mount, ride: riding.ride };
      getOff();
    }, "settleDoubt");
    const apply = /* @__PURE__ */ __name((mount, next) => {
      const previous = records[mount];
      records[mount] = next;
      sync(mount, previous, "host");
      return owned.writeLanded(keys[mount], next);
    }, "apply");
    block(false);
    for (const mount of mounts) {
      const path = keys[mount].path;
      records[mount] = readMountRecord(await store.read(path, FEATURE3)) ?? freeMount();
      sync(mount, freeMount(), "boot");
      store.watch(path, (value) => {
        if (disposed)
          return;
        const adopted = room.isHost() && fromPredecessor(mount, value);
        if (room.isHost() && !adopted)
          return;
        const previous = records[mount];
        records[mount] = readMountRecord(value) ?? freeMount();
        sync(mount, previous, adopted ? "host" : "room");
      });
    }
    requests.serve((request, by) => {
      if (disposed)
        return;
      if (resetting && request.want === "ride") {
        console.log(TEXT.mounts.resetting(request.mount));
        if (by === room.me())
          endAsk(request);
        return;
      }
      if (request.want === "ride" && !mayRide(request.mount, by)) {
        console.log(TEXT.mounts.notTheirs(request.mount, room.nameOf(by)));
        if (by === room.me())
          endAsk(request);
        return;
      }
      const next = servedMount(records[request.mount], request, by, ridesAnother(by, request.mount));
      if (next === null) {
        console.log(TEXT.mounts.turnedDown(request.want, request.mount, room.nameOf(by)));
        return;
      }
      void apply(request.mount, next);
    });
    const hearBeat = /* @__PURE__ */ __name((event) => {
      const message = readTagged(event.detail.data, `${options.tag}:beat`);
      const sender = senderOf(scene, event.detail.fromId);
      if (!message || !sender)
        return;
      const record = records[message.mount];
      if (record && record.rider === sender.uid && record.ride === message.ride)
        heardAt[message.mount] = Date.now();
    }, "hearBeat");
    app.On("one-shot", hearBeat);
    const leftSeat = bodies.map((body, mount) => {
      const heard = /* @__PURE__ */ __name((event) => {
        if (event.detail !== `${options.graphs[mount]}:${RIDER_LEFT}` || riding?.mount !== mount)
          return;
        console.log(TEXT.mounts.leftSeat(mount));
        leave(getOff());
      }, "heard");
      body?.On("browser-message", heard);
      return { body, heard };
    });
    const movedOff = /* @__PURE__ */ __name((event) => {
      if (!riding)
        return;
      const landed = event.detail.position;
      if (Date.now() - riding.since < SIT_SETTLE_MS) {
        if (riding.seatedAt === null) {
          riding.seatedAt = landed;
          return;
        }
        if (distance(landed, riding.seatedAt) <= SEAT_REACH_METRES)
          return;
      }
      console.log(TEXT.mounts.movedOff(riding.mount));
      leave(getOff());
    }, "movedOff");
    app.On("player-teleported", movedOff);
    const tend = /* @__PURE__ */ __name((now) => {
      for (const mount of mounts) {
        const record = records[mount];
        const facts = { present: record.rider !== null && room.room().has(record.rider), silentMs: now - heardAt[mount] };
        if (releaseDue(record, facts, timing)) {
          console.log(TEXT.mounts.released(mount, room.nameOf(record.rider)));
          void apply(mount, freeMount(record.ride));
          continue;
        }
        if (!homeDue(record, { freeForMs: now - freeSince[mount], sentHomeAfter: sentHomeAfter[mount] }, timing))
          continue;
        sentHomeAfter[mount] = record.ride;
        console.log(TEXT.mounts.sentHome(mount, timing.homeAfterSeconds));
        void tell(mount, "home", 1);
      }
    }, "tend");
    let resentAt = bootedAt;
    let resetting = null;
    const resend = /* @__PURE__ */ __name((now) => {
      if (resetting || tenure.justTookOver() || now - resentAt < timing.resendSeconds * 1e3)
        return;
      resentAt = now;
      for (const mount of mounts)
        void owned.write(keys[mount], records[mount]);
    }, "resend");
    const checkTimer = setInterval(() => {
      const now = Date.now();
      tenure.mark();
      settleDoubt(now);
      if (!room.isHost())
        return;
      tend(now);
      resend(now);
    }, CHECK_MS);
    const beatTimer = setInterval(beat, timing.beatSeconds * 1e3);
    const claimTimer = setInterval(() => {
      if (riding)
        void tell(riding.mount, "claim", 1);
    }, CLAIM_EVERY_MS);
    const freed = /* @__PURE__ */ __name(async (mount) => await apply(mount, freeMount(records[mount].ride)) || owned.writeLanded(keys[mount], records[mount]), "freed");
    const hostSettles = /* @__PURE__ */ __name(async () => {
      const until = Date.now() + HOST_SETTLE_MS;
      while (room.host === null || !room.room().has(room.host)) {
        if (Date.now() >= until)
          return false;
        await new Promise((resolve) => setTimeout(resolve, CHECK_MS));
      }
      return true;
    }, "hostSettles");
    const release = /* @__PURE__ */ __name(async () => {
      if (!await hostSettles())
        return null;
      if (!room.isHost())
        return mounts.map(() => true);
      return Promise.all(mounts.map(freed));
    }, "release");
    const resetVisit = /* @__PURE__ */ __name(async () => {
      console.log(TEXT.mounts.newVisit(mounts.length));
      leave(getOff());
      if (asked)
        cancelledAsks.set(asked.mount, asked.ride);
      asked = null;
      dropped = null;
      const sentHome = mounts.map((mount) => unseated.then(() => tell(mount, "home", 1)));
      const [landed] = await Promise.all([release(), Promise.all(sentHome)]);
      if (landed === null) {
        if (!hostlessWarned)
          console.warn(TEXT.mounts.resetHostless(HOST_SETTLE_MS / 1e3));
        hostlessWarned = true;
        return false;
      }
      const unwritten = mounts.filter((mount) => landed[mount] === false);
      if (unwritten.length === 0)
        return true;
      console.warn(TEXT.mounts.resetUnwritten(unwritten));
      return false;
    }, "resetVisit");
    return {
      ride(mount) {
        if (resetting) {
          console.log(TEXT.mounts.resetting(mount));
          return;
        }
        const record = records[mount];
        if (riding) {
          console.log(TEXT.mounts.ridesAnother(mount, riding.mount));
          return;
        }
        if (record.rider !== null && room.room().has(record.rider)) {
          console.log(TEXT.mounts.taken(mount, room.nameOf(record.rider)));
          return;
        }
        if (!mayRide(mount, room.me())) {
          console.log(TEXT.mounts.notYours(mount));
          return;
        }
        if (asked && asked.mount !== mount)
          cancelledAsks.set(asked.mount, asked.ride);
        cancelledAsks.delete(mount);
        ask(mount, record.ride + 1);
      },
      dismount() {
        leave(getOff());
      },
      steer,
      holdTurn(turn) {
        if (turn === heldTurn)
          return;
        heldTurn = turn;
        send();
      },
      view(mount) {
        const record = records[mount];
        return {
          mount,
          ride: record.ride,
          rider: record.rider,
          riderName: record.rider === null ? null : room.nameOf(record.rider),
          mine: riding?.mount === mount,
          asking: asked?.mount === mount
        };
      },
      riding: /* @__PURE__ */ __name(() => riding?.mount ?? null, "riding"),
      onRidingChange(listener) {
        ridingListeners.add(listener);
        return () => ridingListeners.delete(listener);
      },
      newVisit() {
        if (disposed)
          return Promise.resolve(true);
        resetting ?? (resetting = resetVisit().finally(() => {
          resetting = null;
        }));
        return resetting;
      },
      dispose() {
        leave(getOff());
        asked = null;
        disposed = true;
        clearInterval(checkTimer);
        clearInterval(beatTimer);
        clearInterval(claimTimer);
        link.dispose();
        keyboard.dispose();
        owned.dispose();
        for (const { body, heard } of leftSeat)
          body?.Off("browser-message", heard);
        app.Off("one-shot", hearBeat);
        app.Off("player-teleported", movedOff);
      }
    };
  }
  __name(wireMounts, "wireMounts");

  // node_modules/altspacevr-kit/dist/src/ui/radial.js
  var SLOTS = [1, 2];
  function radialMenu(owner) {
    const taken = [];
    return {
      add(spec) {
        const slot = SLOTS[taken.length];
        if (slot === void 0)
          throw new Error(TEXT.ui.radialFull(spec.label, taken, SLOTS.length));
        taken.push(spec.label);
        let wanted = true;
        const failed = /* @__PURE__ */ __name((error) => {
          console.warn(TEXT.ui.radialFailed(spec.label, errorCode(error)));
          return null;
        }, "failed");
        const holder = (async () => {
          if (spec.ownerOnly && !await owner)
            return null;
          const made = new BS.GameObject(`Radial option ${slot}`);
          const isToggle = spec.toggle !== void 0;
          await made.AddComponent(new BS.WorldOption({ slot, label: spec.label, isToggle, isOn: spec.toggle?.on ?? false }));
          made.On("world-option", (event) => spec.press(event.detail.isOn));
          if (!wanted)
            await made.SetActive(false);
          return made;
        })().catch(failed);
        return {
          show(shown) {
            if (shown === wanted)
              return;
            wanted = shown;
            void holder.then((made) => made?.SetActive(shown)).catch(failed);
          }
        };
      }
    };
  }
  __name(radialMenu, "radialMenu");

  // ../Assets/Alpspace/Village/course.json
  var course_default = { hub: [0, 560, -1250], start: 28, finish: 2420, lip: 2085, line: [[0, -0.56, 20], [0.403, -0.661, 25], [0.797, -0.9, 30], [1.184, -1.49, 35], [1.566, -2.547, 40], [1.943, -4.522, 45], [2.318, -7.075, 50], [2.692, -9.695, 55], [3.066, -12.337, 60], [3.443, -14.995, 65], [3.824, -17.666, 70], [4.211, -20.347, 75], [4.605, -23.035, 80], [5.007, -25.726, 85], [5.42, -28.419, 90], [5.845, -31.091, 95], [6.284, -33.655, 100], [6.737, -36.03, 105], [7.208, -38.17, 110], [7.916, -40.051, 115], [9.065, -41.804, 120], [10.716, -44.293, 125], [12.806, -47.173, 130], [15.238, -49.859, 135], [17.918, -51.645, 140], [20.75, -52.846, 145], [23.638, -54.08, 150], [26.487, -55.334, 155], [29.201, -56.609, 160], [31.684, -57.962, 165], [33.728, -60.549, 170], [35.463, -62.29, 175], [37.177, -63.301, 180], [38.917, -63.938, 185], [40.726, -64.351, 190], [42.648, -64.605, 195], [44.729, -63.208, 200], [47.012, -68.469, 205], [49.5, -71.31, 210], [51.841, -72.368, 215], [53.986, -73.747, 220], [55.979, -75.189, 225], [57.868, -76.779, 230], [59.698, -78.522, 235], [61.515, -80.688, 240], [63.365, -82.423, 245], [65.248, -81.731, 250], [67.023, -80.404, 255], [68.876, -81.323, 260], [70.872, -83.167, 265], [73.077, -83.861, 270], [75.555, -84.153, 275], [78.372, -85.186, 280], [81.593, -87.287, 285], [85.283, -89.034, 290], [89.156, -90.69, 295], [92.856, -92.48, 300], [96.341, -92.927, 305], [99.569, -93.088, 310], [102.499, -101.773, 315], [105.087, -102.973, 320], [107.294, -104.309, 325], [109.077, -105.78, 330], [110.627, -102.519, 335], [112.156, -103.338, 340], [113.65, -104.94, 345], [115.093, -106.098, 350], [116.472, -107.226, 355], [117.774, -108.346, 360], [118.983, -109.19, 365], [120.086, -109.862, 370], [121.069, -110.705, 375], [121.918, -111.49, 380], [122.618, -120.428, 385], [123.155, -122.523, 390], [123.516, -125.633, 395], [123.686, -127.838, 400], [123.527, -129.255, 405], [122.938, -130.716, 410], [121.96, -132.511, 415], [120.632, -134.079, 420], [119.309, -135.563, 425], [118.27, -136.986, 430], [117.448, -137.192, 435], [116.773, -137.229, 440], [116.177, -137.369, 445], [115.593, -138.291, 450], [114.951, -139.473, 455], [114.184, -140.433, 460], [113.223, -141.5, 465], [112, -143.783, 470], [110.458, -145.43, 475], [108.603, -145.533, 480], [106.455, -145.091, 485], [104.038, -152.334, 490], [101.372, -151.185, 495], [98.481, -152.64, 500], [95.387, -154.206, 505], [92.111, -155.967, 510], [88.676, -157.581, 515], [85.103, -159.178, 520], [81.416, -160.646, 525], [77.635, -162.027, 530], [73.783, -162.405, 535], [69.883, -164.552, 540], [65.956, -167.134, 545], [61.979, -168.494, 550], [57.953, -168.938, 555], [53.94, -168.695, 560], [49.873, -167.662, 565], [45.684, -165.637, 570], [41.43, -172.851, 575], [37.168, -173.895, 580], [32.956, -175.54, 585], [28.85, -177.285, 590], [25.3, -178.849, 595], [22.548, -180.268, 600], [20.341, -181.68, 605], [18.428, -182.968, 610], [16.555, -184.173, 615], [14.472, -185.809, 620], [11.924, -187.971, 625], [8.66, -189.287, 630], [4.455, -190.318, 635], [0, -188.475, 640], [-4.457, -186.842, 645], [-9.038, -189.006, 650], [-13.682, -192.37, 655], [-18.326, -195.312, 660], [-22.907, -197.863, 665], [-27.364, -200.243, 670], [-31.634, -201.533, 675], [-35.655, -205.171, 680], [-39.364, -207.098, 685], [-42.699, -208.868, 690], [-45.599, -210.215, 695], [-48, -211.455, 700], [-50.129, -207.998, 705], [-52.239, -208.212, 710], [-54.308, -209.914, 715], [-56.314, -211.806, 720], [-58.235, -214.001, 725], [-60.047, -216.055, 730], [-61.73, -218.014, 735], [-63.26, -220.322, 740], [-64.616, -222.417, 745], [-65.775, -224.297, 750], [-66.715, -225.878, 755], [-67.414, -227.068, 760], [-67.85, -228.25, 765], [-68.672, -229.264, 770], [-70.337, -231.457, 775], [-72.567, -231.763, 780], [-75.098, -233.211, 785], [-77.67, -233.188, 790], [-80.02, -233.306, 795], [-81.887, -233.482, 800], [-83.009, -233.861, 805], [-83.123, -234.488, 810], [-81.969, -235.938, 815], [-79.978, -239.258, 820], [-77.811, -243.394, 825], [-75.55, -247.037, 830], [-73.278, -249.161, 835], [-71.074, -251.246, 840], [-68.841, -253.217, 845], [-66.908, -254.423, 850], [-65.575, -255.411, 855], [-64.602, -256.062, 860], [-63.751, -256.719, 865], [-62.781, -257.746, 870], [-61.454, -258.829, 875], [-59.53, -260.026, 880], [-56.77, -261.21, 885], [-52.944, -262.306, 890], [-48.069, -263.858, 895], [-42.406, -265.75, 900], [-36.226, -267.694, 905], [-29.802, -268.973, 910], [-23.404, -270.328, 915], [-17.304, -271.202, 920], [-11.774, -272.212, 925], [-7.084, -273.797, 930], [-3.277, -275.403, 935], [0.104, -276.536, 940], [3.215, -277.669, 945], [6.173, -278.718, 950], [9.094, -279.99, 955], [12.096, -280.93, 960], [15.295, -281.411, 965], [18.81, -281.84, 970], [22.756, -282.078, 975], [27.047, -280.734, 980], [31.487, -277.266, 985], [36.037, -274.094, 990], [40.656, -273.376, 995], [45.303, -283.322, 1e3], [49.938, -284.235, 1005], [54.52, -285.301, 1010], [59.123, -286.65, 1015], [64.127, -288.133, 1020], [69.546, -289.626, 1025], [75.331, -290.618, 1030], [81.305, -291.496, 1035], [87.287, -292.352, 1040], [93.099, -293.62, 1045], [98.561, -295.166, 1050], [103.854, -296.797, 1055], [109.186, -297.805, 1060], [114.428, -298.164, 1065], [119.449, -298.232, 1070], [124.116, -298.28, 1075], [128.299, -298.513, 1080], [131.866, -298.688, 1085], [134.686, -299.488, 1090], [136.84, -300.57, 1095], [138.507, -301.723, 1100], [139.703, -302.954, 1105], [140.444, -305.777, 1110], [140.92, -310.755, 1115], [141.332, -312.808, 1120], [141.713, -313.966, 1125], [142.099, -315.124, 1130], [142.524, -316.036, 1135], [143.021, -316.92, 1140], [143.626, -317.976, 1145], [144.372, -318.999, 1150], [145.339, -319.933, 1155], [146.538, -320.475, 1160], [147.897, -320.743, 1165], [149.348, -320.738, 1170], [150.82, -320.547, 1175], [152.244, -320.208, 1180], [153.549, -318.868, 1185], [154.667, -316.122, 1190], [155.387, -315.512, 1195], [155.529, -322.529, 1200], [155.062, -323.648, 1205], [153.957, -324.83, 1210], [152.317, -326.038, 1215], [150.299, -327.489, 1220], [147.945, -329.956, 1225], [145.301, -332.361, 1230], [142.41, -334.793, 1235], [139.318, -337.191, 1240], [136.067, -339.618, 1245], [132.704, -341.838, 1250], [129.271, -344.176, 1255], [125.813, -346.829, 1260], [122.374, -347.863, 1265], [119, -344.408, 1270], [115.373, -343.578, 1275], [111.201, -344.58, 1280], [106.561, -345.845, 1285], [101.533, -348.053, 1290], [96.194, -350.986, 1295], [90.623, -353.464, 1300], [84.899, -355.918, 1305], [79.099, -357.946, 1310], [73.302, -358.592, 1315], [67.587, -358.475, 1320], [62.032, -358.785, 1325], [56.716, -359.058, 1330], [51.716, -359.505, 1335], [46.967, -359.594, 1340], [42.422, -359.309, 1345], [38.184, -357.778, 1350], [34.067, -364.148, 1355], [29.899, -365.086, 1360], [25.799, -366.038, 1365], [21.888, -367.301, 1370], [18.285, -368.536, 1375], [15.111, -369.888, 1380], [12.484, -371.72, 1385], [10.33, -373.763, 1390], [8.537, -375.729, 1395], [7.173, -377.782, 1400], [6.304, -379.925, 1405], [6, -382.116, 1410], [6, -384.316, 1415], [6, -386.516, 1420], [6, -388.716, 1425], [6, -390.916, 1430], [6, -393.116, 1435], [6, -395.316, 1440], [6, -397.516, 1445], [6, -399.716, 1450], [6, -401.916, 1455], [6, -404.116, 1460], [6, -406.316, 1465], [6, -408.516, 1470], [6, -410.716, 1475], [6, -412.916, 1480], [6, -415.116, 1485], [6, -417.316, 1490], [6, -419.516, 1495], [6, -421.716, 1500], [6, -423.916, 1505], [6, -426.116, 1510], [6, -428.251, 1515], [6, -430.079, 1520], [6, -431.631, 1525], [6, -432.972, 1530], [6, -434.162, 1535], [6, -435.265, 1540], [6, -436.343, 1545], [6, -437.459, 1550], [6, -438.674, 1555], [6, -440.052, 1560], [6, -441.342, 1565], [6, -442.295, 1570], [6, -454.73, 1575], [6, -457.058, 1580], [6, -459.264, 1585], [6, -460.91, 1590], [5.583, -462.238, 1595], [4.938, -463.317, 1600], [4.556, -463.981, 1605], [4.317, -464.668, 1610], [4.099, -465.268, 1615], [3.781, -465.477, 1620], [3.244, -466.603, 1625], [2.366, -469.793, 1630], [1.027, -473.963, 1635], [-0.895, -478.35, 1640], [-3.033, -480.582, 1645], [-4.924, -477.014, 1650], [-6.927, -474.148, 1655], [-9.418, -474.718, 1660], [-12.393, -475.002, 1665], [-15.85, -477.116, 1670], [-19.785, -479.396, 1675], [-24.196, -481.435, 1680], [-28.929, -482.86, 1685], [-33.762, -485.119, 1690], [-38.584, -487.022, 1695], [-43.285, -487.357, 1700], [-47.758, -487.604, 1705], [-51.891, -487.785, 1710], [-55.576, -487.998, 1715], [-58.704, -502.806, 1720], [-61.485, -499.596, 1725], [-64.164, -500.101, 1730], [-66.678, -502.088, 1735], [-68.966, -504.331, 1740], [-70.919, -506.807, 1745], [-72.487, -509.133, 1750], [-73.699, -511.384, 1755], [-74.583, -513.65, 1760], [-75.167, -515.73, 1765], [-75.48, -517.319, 1770], [-75.551, -518.407, 1775], [-75.408, -519.274, 1780], [-75.079, -520.152, 1785], [-74.593, -520.94, 1790], [-73.959, -521.682, 1795], [-73.23, -522.293, 1800], [-72.386, -522.739, 1805], [-71.364, -522.598, 1810], [-70.19, -531.133, 1815], [-68.89, -531.105, 1820], [-67.489, -531.201, 1825], [-66.014, -531.829, 1830], [-64.489, -532.498, 1835], [-62.942, -533.032, 1840], [-61.397, -533.538, 1845], [-59.88, -533.87, 1850], [-58.419, -535.841, 1855], [-57.037, -542.332, 1860], [-55.477, -544.554, 1865], [-53.814, -545.816, 1870], [-52.324, -547.003, 1875], [-50.931, -547.635, 1880], [-49.554, -547.493, 1885], [-48.116, -547.724, 1890], [-46.539, -548.259, 1895], [-44.744, -549.126, 1900], [-42.653, -550.193, 1905], [-40.187, -551.32, 1910], [-37.627, -552.543, 1915], [-35.333, -553.739, 1920], [-33.354, -554.96, 1925], [-31.737, -554.834, 1930], [-30.224, -554.088, 1935], [-28.542, -553.988, 1940], [-26.712, -554.693, 1945], [-24.755, -561.142, 1950], [-22.694, -563.352, 1955], [-20.665, -565.182, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]], ways: { low: [[0, -0.56, 20], [0.403, -0.661, 25], [0.797, -0.9, 30], [1.184, -1.49, 35], [1.566, -2.547, 40], [1.943, -4.522, 45], [2.318, -7.075, 50], [2.692, -9.695, 55], [3.066, -12.337, 60], [3.443, -14.995, 65], [3.824, -17.666, 70], [4.211, -20.347, 75], [4.605, -23.035, 80], [5.007, -25.726, 85], [5.42, -28.419, 90], [5.845, -31.091, 95], [6.284, -33.655, 100], [6.737, -36.03, 105], [7.208, -38.17, 110], [7.916, -40.051, 115], [9.065, -41.804, 120], [10.716, -44.293, 125], [12.806, -47.173, 130], [15.238, -49.859, 135], [17.918, -51.645, 140], [20.75, -52.846, 145], [23.638, -54.08, 150], [26.487, -55.334, 155], [29.201, -56.609, 160], [31.684, -57.962, 165], [33.728, -60.549, 170], [35.463, -62.29, 175], [37.177, -63.301, 180], [38.917, -63.938, 185], [40.726, -64.351, 190], [42.648, -64.605, 195], [44.729, -63.208, 200], [47.012, -68.469, 205], [49.5, -71.31, 210], [51.841, -72.368, 215], [53.986, -73.747, 220], [55.979, -75.189, 225], [57.868, -76.779, 230], [59.698, -78.522, 235], [61.515, -80.688, 240], [63.365, -82.423, 245], [65.248, -81.731, 250], [67.023, -80.404, 255], [68.876, -81.323, 260], [70.872, -83.167, 265], [73.077, -83.861, 270], [75.555, -84.153, 275], [78.372, -85.186, 280], [81.593, -87.287, 285], [85.283, -89.034, 290], [89.156, -90.69, 295], [92.856, -92.48, 300], [96.341, -92.927, 305], [99.569, -93.088, 310], [102.499, -101.773, 315], [105.087, -102.973, 320], [107.294, -104.309, 325], [109.077, -105.78, 330], [110.627, -102.519, 335], [112.156, -103.338, 340], [113.65, -104.94, 345], [115.093, -106.098, 350], [116.472, -107.226, 355], [117.774, -108.346, 360], [118.983, -109.19, 365], [120.086, -109.862, 370], [121.069, -110.705, 375], [121.918, -111.49, 380], [122.618, -120.428, 385], [123.155, -122.523, 390], [123.516, -125.633, 395], [123.686, -127.838, 400], [123.527, -129.255, 405], [122.938, -130.716, 410], [121.96, -132.511, 415], [120.632, -134.079, 420], [119.309, -135.563, 425], [118.27, -136.986, 430], [117.448, -137.192, 435], [116.773, -137.229, 440], [116.177, -137.369, 445], [115.593, -138.291, 450], [114.951, -139.473, 455], [114.184, -140.433, 460], [113.223, -141.5, 465], [112, -143.783, 470], [110.458, -145.43, 475], [108.603, -145.533, 480], [106.455, -145.091, 485], [104.038, -152.334, 490], [101.372, -151.185, 495], [98.481, -152.64, 500], [95.387, -154.206, 505], [92.111, -155.967, 510], [88.676, -157.581, 515], [85.103, -159.178, 520], [81.416, -160.646, 525], [77.635, -162.027, 530], [73.783, -162.405, 535], [69.883, -164.552, 540], [65.956, -167.134, 545], [61.979, -168.494, 550], [57.953, -168.938, 555], [53.94, -168.695, 560], [49.873, -167.662, 565], [45.684, -165.637, 570], [41.43, -172.851, 575], [37.168, -173.895, 580], [32.956, -175.54, 585], [28.85, -177.285, 590], [25.3, -178.849, 595], [22.548, -180.268, 600], [20.341, -181.68, 605], [18.428, -182.968, 610], [16.555, -184.173, 615], [14.472, -185.809, 620], [11.924, -187.971, 625], [8.66, -189.287, 630], [4.455, -190.318, 635], [0, -188.475, 640], [-4.457, -186.842, 645], [-9.038, -189.006, 650], [-13.682, -192.37, 655], [-18.326, -195.312, 660], [-22.907, -197.863, 665], [-27.364, -200.243, 670], [-31.634, -201.533, 675], [-35.655, -205.171, 680], [-39.364, -207.098, 685], [-42.699, -208.868, 690], [-45.599, -210.215, 695], [-48, -211.455, 700], [-50.129, -207.998, 705], [-52.239, -208.212, 710], [-54.308, -209.914, 715], [-56.314, -211.806, 720], [-58.235, -214.001, 725], [-60.047, -216.055, 730], [-61.73, -218.014, 735], [-63.26, -220.322, 740], [-64.616, -222.417, 745], [-65.775, -224.297, 750], [-66.715, -225.878, 755], [-67.414, -227.068, 760], [-67.85, -228.25, 765], [-68.672, -229.264, 770], [-70.337, -231.457, 775], [-72.567, -231.763, 780], [-75.098, -233.211, 785], [-77.67, -233.188, 790], [-80.02, -233.306, 795], [-81.887, -233.482, 800], [-83.009, -233.861, 805], [-83.123, -234.488, 810], [-81.969, -235.938, 815], [-79.978, -239.258, 820], [-77.811, -243.394, 825], [-75.55, -247.037, 830], [-73.278, -249.161, 835], [-71.074, -251.246, 840], [-68.841, -253.217, 845], [-66.908, -254.423, 850], [-65.575, -255.411, 855], [-64.602, -256.062, 860], [-63.751, -256.719, 865], [-62.781, -257.746, 870], [-61.454, -258.829, 875], [-59.53, -260.026, 880], [-56.77, -261.21, 885], [-52.944, -262.306, 890], [-48.069, -263.858, 895], [-42.406, -265.75, 900], [-36.226, -267.694, 905], [-29.802, -268.973, 910], [-23.404, -270.328, 915], [-17.304, -271.202, 920], [-11.774, -272.212, 925], [-7.084, -273.797, 930], [-3.277, -275.403, 935], [0.104, -276.536, 940], [3.215, -277.669, 945], [6.173, -278.718, 950], [9.094, -279.99, 955], [12.096, -280.93, 960], [15.295, -281.411, 965], [18.81, -281.84, 970], [22.756, -282.078, 975], [27.047, -280.734, 980], [31.487, -277.266, 985], [36.037, -274.094, 990], [40.656, -273.376, 995], [45.303, -283.322, 1e3], [49.938, -284.235, 1005], [54.52, -285.301, 1010], [59.123, -286.65, 1015], [64.127, -288.133, 1020], [69.546, -289.626, 1025], [75.331, -290.618, 1030], [81.305, -291.496, 1035], [87.287, -292.352, 1040], [93.099, -293.62, 1045], [98.561, -295.166, 1050], [103.854, -296.797, 1055], [109.186, -297.805, 1060], [114.428, -298.164, 1065], [119.449, -298.232, 1070], [124.116, -298.28, 1075], [128.299, -298.513, 1080], [131.866, -298.688, 1085], [134.686, -299.488, 1090], [136.84, -300.57, 1095], [138.507, -301.723, 1100], [139.703, -302.954, 1105], [140.444, -305.777, 1110], [140.92, -310.755, 1115], [141.332, -312.808, 1120], [141.713, -313.966, 1125], [142.099, -315.124, 1130], [142.524, -316.036, 1135], [143.021, -316.92, 1140], [143.626, -317.976, 1145], [144.372, -318.999, 1150], [145.339, -319.933, 1155], [146.538, -320.475, 1160], [147.897, -320.743, 1165], [149.348, -320.738, 1170], [150.82, -320.547, 1175], [152.244, -320.208, 1180], [153.549, -318.868, 1185], [154.667, -316.122, 1190], [155.387, -315.512, 1195], [155.529, -322.529, 1200], [155.062, -323.648, 1205], [153.957, -324.83, 1210], [152.317, -326.038, 1215], [150.299, -327.489, 1220], [147.945, -329.956, 1225], [145.301, -332.361, 1230], [142.41, -334.793, 1235], [139.318, -337.191, 1240], [136.067, -339.618, 1245], [132.704, -341.838, 1250], [129.271, -344.176, 1255], [125.813, -346.829, 1260], [122.374, -347.863, 1265], [119, -344.408, 1270], [115.373, -343.578, 1275], [111.201, -344.58, 1280], [106.561, -345.845, 1285], [101.533, -348.053, 1290], [96.194, -350.986, 1295], [90.623, -353.464, 1300], [84.899, -355.918, 1305], [79.099, -357.946, 1310], [73.302, -358.592, 1315], [67.587, -358.475, 1320], [62.032, -358.785, 1325], [56.716, -359.058, 1330], [51.716, -359.505, 1335], [46.967, -359.594, 1340], [42.422, -359.309, 1345], [38.184, -357.778, 1350], [34.067, -364.148, 1355], [29.899, -365.086, 1360], [25.799, -366.038, 1365], [21.888, -367.301, 1370], [18.285, -368.536, 1375], [15.111, -369.888, 1380], [12.484, -371.72, 1385], [10.33, -373.763, 1390], [8.537, -375.729, 1395], [7.173, -377.782, 1400], [6.304, -379.925, 1405], [6, -382.116, 1410], [6, -384.316, 1415], [6, -386.516, 1420], [6, -388.716, 1425], [6, -390.916, 1430], [6, -393.116, 1435], [6, -395.316, 1440], [6, -397.516, 1445], [6, -399.716, 1450], [6, -401.916, 1455], [6, -404.116, 1460], [6, -406.316, 1465], [6, -408.516, 1470], [6, -410.716, 1475], [6, -412.916, 1480], [6, -415.116, 1485], [6, -417.316, 1490], [6, -419.516, 1495], [6, -421.716, 1500], [6, -423.916, 1505], [6, -426.116, 1510], [6, -428.251, 1515], [6, -430.079, 1520], [6, -431.631, 1525], [6, -432.972, 1530], [6, -434.162, 1535], [6, -435.265, 1540], [6, -436.343, 1545], [6, -437.459, 1550], [6, -438.674, 1555], [6, -440.052, 1560], [6, -441.342, 1565], [6, -442.295, 1570], [6, -454.73, 1575], [6, -457.058, 1580], [6, -459.264, 1585], [6, -460.91, 1590], [5.583, -462.238, 1595], [4.938, -463.317, 1600], [4.556, -463.981, 1605], [4.317, -464.668, 1610], [4.099, -465.268, 1615], [3.781, -465.477, 1620], [3.244, -466.603, 1625], [2.366, -469.793, 1630], [1.027, -473.963, 1635], [-0.895, -478.35, 1640], [-3.033, -480.582, 1645], [-4.924, -477.014, 1650], [-6.927, -474.148, 1655], [-9.418, -474.718, 1660], [-12.393, -475.002, 1665], [-15.85, -477.116, 1670], [-19.785, -479.396, 1675], [-24.196, -481.435, 1680], [-28.929, -482.86, 1685], [-33.762, -485.119, 1690], [-38.584, -487.022, 1695], [-43.285, -487.357, 1700], [-47.758, -487.604, 1705], [-51.891, -487.785, 1710], [-55.576, -487.998, 1715], [-58.704, -502.806, 1720], [-61.485, -499.596, 1725], [-64.164, -500.101, 1730], [-66.678, -502.088, 1735], [-68.966, -504.331, 1740], [-70.919, -506.807, 1745], [-72.487, -509.133, 1750], [-73.699, -511.384, 1755], [-74.583, -513.65, 1760], [-75.167, -515.73, 1765], [-75.48, -517.319, 1770], [-75.551, -518.407, 1775], [-75.408, -519.274, 1780], [-75.079, -520.152, 1785], [-74.593, -520.94, 1790], [-73.959, -521.682, 1795], [-73.23, -522.293, 1800], [-72.386, -522.739, 1805], [-71.364, -522.598, 1810], [-70.19, -531.133, 1815], [-68.89, -531.105, 1820], [-67.489, -531.201, 1825], [-66.014, -531.829, 1830], [-64.489, -532.498, 1835], [-62.942, -533.032, 1840], [-61.397, -533.538, 1845], [-59.88, -533.87, 1850], [-58.419, -535.841, 1855], [-57.037, -542.332, 1860], [-55.477, -544.554, 1865], [-53.814, -545.816, 1870], [-52.324, -547.003, 1875], [-50.931, -547.635, 1880], [-49.554, -547.493, 1885], [-48.116, -547.724, 1890], [-46.539, -548.259, 1895], [-44.744, -549.126, 1900], [-42.653, -550.193, 1905], [-40.187, -551.32, 1910], [-37.627, -552.543, 1915], [-35.333, -553.739, 1920], [-33.354, -554.96, 1925], [-31.737, -554.834, 1930], [-30.224, -554.088, 1935], [-28.542, -553.988, 1940], [-26.712, -554.693, 1945], [-24.755, -561.142, 1950], [-22.694, -563.352, 1955], [-20.665, -565.182, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]], high: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.901, 30], [0, -1.493, 35], [0, -2.551, 40], [0, -4.528, 45], [0, -7.084, 50], [0, -9.707, 55], [0, -12.352, 60], [0, -15.014, 65], [0, -17.689, 70], [0, -20.375, 75], [0, -23.069, 80], [0, -25.766, 85], [0, -28.466, 90], [0, -31.146, 95], [0, -33.718, 100], [0, -36.103, 105], [0, -38.253, 110], [0.219, -40.151, 115], [0.861, -41.796, 120], [2.021, -43.131, 125], [3.671, -44.456, 130], [5.752, -45.92, 135], [8.202, -47.309, 140], [10.959, -48.647, 145], [13.963, -50.035, 150], [17.152, -51.279, 155], [20.465, -52.288, 160], [23.842, -53.098, 165], [27.22, -54.759, 170], [30.786, -59.152, 175], [34.725, -62.308, 180], [38.979, -63.949, 185], [43.487, -64.541, 190], [48.191, -63.752, 195], [53.031, -60.34, 200], [57.948, -60.491, 205], [62.906, -61.035, 210], [67.895, -60.657, 215], [72.895, -67.949, 220], [77.886, -68.461, 225], [82.847, -69.298, 230], [87.76, -69.953, 235], [92.603, -70.452, 240], [97.356, -71.708, 245], [102, -75.847, 250], [106.936, -80.246, 255], [112.438, -81.852, 260], [118.29, -82.415, 265], [124.277, -82.584, 270], [130.185, -82.378, 275], [135.798, -82.188, 280], [140.903, -81.826, 285], [145.283, -81.273, 290], [149.155, -81.076, 295], [152.852, -81.195, 300], [156.331, -80.638, 305], [159.551, -79.897, 310], [162.47, -80.292, 315], [165.045, -82.304, 320], [167.236, -84.392, 325], [169, -85.214, 330], [170.529, -90.048, 335], [172.033, -90.908, 340], [173.499, -92.157, 345], [174.911, -94.353, 350], [176.257, -95.73, 355], [177.521, -95.861, 360], [178.689, -95.856, 365], [179.748, -97.225, 370], [180.682, -99.801, 375], [181.479, -102.026, 380], [182.123, -102.546, 385], [182.601, -102.009, 390], [182.898, -101.442, 395], [183, -103.35, 400], [182.769, -106.315, 405], [182.104, -108.001, 410], [181.045, -108.335, 415], [179.632, -109.789, 420], [177.907, -111.226, 425], [175.909, -112.868, 430], [173.68, -124.822, 435], [171.02, -127.732, 440], [167.777, -130.668, 445], [164.059, -133.81, 450], [159.978, -136.761, 455], [155.643, -139.616, 460], [151.166, -140.975, 465], [146.654, -138.846, 470], [142.016, -136.32, 475], [137.144, -136.907, 480], [132.131, -138.524, 485], [127.07, -140.372, 490], [121.922, -142.475, 495], [116.601, -145.731, 500], [111.124, -149.714, 505], [105.511, -157.886, 510], [99.78, -159.445, 515], [93.95, -160.475, 520], [88.04, -161.669, 525], [82.068, -162.719, 530], [76.054, -163.907, 535], [70.016, -164.723, 540], [63.973, -165.358, 545], [57.943, -165.552, 550], [51.946, -165.764, 555], [46, -165.916, 560], [40.02, -165.871, 565], [33.909, -165.854, 570], [27.669, -174.292, 575], [21.3, -175.36, 580], [14.803, -176.666, 585], [8.179, -177.611, 590], [1.42, -178.409, 595], [-5.747, -179.475, 600], [-13.303, -180.196, 605], [-21.057, -181.099, 610], [-28.818, -182.359, 615], [-36.393, -183.802, 620], [-43.59, -185.583, 625], [-50.219, -186.001, 630], [-56.086, -186.79, 635], [-61, -191.017, 640], [-65.456, -194.441, 645], [-70.036, -194.099, 650], [-74.677, -192.31, 655], [-79.316, -190.255, 660], [-83.892, -188.018, 665], [-88.341, -185.712, 670], [-92.602, -184.052, 675], [-96.612, -183.852, 680], [-100.31, -183.511, 685], [-103.631, -183.481, 690], [-106.515, -183.56, 695], [-108.898, -189.108, 700], [-111.007, -197.58, 705], [-113.096, -200.415, 710], [-115.141, -201.487, 715], [-117.121, -202.221, 720], [-119.013, -202.927, 725], [-120.794, -203.726, 730], [-122.444, -204.208, 735], [-123.938, -204.472, 740], [-125.256, -204.749, 745], [-126.374, -205.154, 750], [-127.271, -206.077, 755], [-127.923, -207.68, 760], [-128.31, -209.489, 765], [-128.408, -211.166, 770], [-128.194, -212.453, 775], [-127.677, -213.3, 780], [-126.883, -212.798, 785], [-125.838, -212.782, 790], [-124.569, -214.36, 795], [-123.1, -216.407, 800], [-121.128, -226.795, 805], [-117.49, -229.314, 810], [-112.457, -231.894, 815], [-106.455, -234.373, 820], [-99.915, -236.183, 825], [-93.263, -238.255, 830], [-86.928, -244.09, 835], [-81.339, -247.477, 840], [-76.742, -249.949, 845], [-73.384, -251.995, 850], [-70.659, -253.712, 855], [-67.691, -255.157, 860], [-64.507, -256.506, 865], [-61.132, -258.094, 870], [-57.591, -259.248, 875], [-53.908, -260.104, 880], [-50.109, -260.762, 885], [-46.219, -261.991, 890], [-42.264, -263.779, 895], [-38.267, -265.967, 900], [-34.254, -267.725, 905], [-30.251, -268.981, 910], [-26.282, -270.352, 915], [-22.373, -271.392, 920], [-18.548, -272.172, 925], [-14.833, -273.02, 930], [-11.13, -273.884, 935], [-7.336, -275.06, 940], [-3.464, -276.522, 945], [0.469, -278.04, 950], [4.449, -279.53, 955], [8.461, -280.806, 960], [12.488, -281.431, 965], [16.517, -281.86, 970], [20.531, -282.201, 975], [24.517, -280.883, 980], [28.458, -277.38, 985], [32.339, -274.411, 990], [36.147, -273.869, 995], [39.864, -283.982, 1e3], [43.476, -285.104, 1005], [46.969, -286.34, 1010], [50.116, -287.683, 1015], [52.181, -288.505, 1020], [53.503, -288.962, 1025], [54.518, -289.882, 1030], [55.528, -291.127, 1035], [56.836, -292.625, 1040], [58.746, -294.276, 1045], [61.561, -295.641, 1050], [64.914, -296.848, 1055], [68.22, -297.769, 1060], [71.453, -298.293, 1065], [74.59, -298.918, 1070], [77.606, -299.558, 1075], [80.476, -300.22, 1080], [83.178, -304.128, 1085], [85.686, -304.219, 1090], [87.958, -304.091, 1095], [89.952, -303.941, 1100], [91.643, -303.827, 1105], [93.004, -302.624, 1110], [94.184, -306.179, 1115], [95.341, -306.542, 1120], [96.47, -307.74, 1125], [97.561, -308.959, 1130], [98.609, -310.074, 1135], [99.606, -311.202, 1140], [100.544, -312.326, 1145], [101.416, -313.504, 1150], [102.214, -314.945, 1155], [102.933, -316.33, 1160], [103.563, -317.373, 1165], [104.099, -318.525, 1170], [104.532, -319.854, 1175], [104.855, -321.187, 1180], [105.061, -323.138, 1185], [105.142, -325.847, 1190], [104.953, -326.947, 1195], [104.374, -328.107, 1200], [103.438, -329.275, 1205], [102.177, -330.353, 1210], [100.624, -331.488, 1215], [98.811, -332.43, 1220], [96.772, -332.453, 1225], [94.538, -332.539, 1230], [92.143, -332.568, 1235], [89.62, -332.53, 1240], [87, -332.464, 1245], [84.316, -332.246, 1250], [81.602, -331.961, 1255], [78.889, -331.225, 1260], [76.211, -338.298, 1265], [73.6, -342.757, 1270], [70.835, -345.371, 1275], [67.708, -346.651, 1280], [64.271, -347.917, 1285], [60.573, -348.691, 1290], [56.667, -349.039, 1295], [52.603, -349.437, 1300], [48.432, -349.591, 1305], [44.206, -349.699, 1310], [40.422, -349.884, 1315], [37.408, -350.07, 1320], [34.966, -355.058, 1325], [32.894, -354.996, 1330], [30.993, -355.122, 1335], [29.063, -355.478, 1340], [26.904, -355.702, 1345], [24.745, -356.492, 1350], [22.677, -364.408, 1355], [20.451, -365.168, 1360], [18.11, -365.842, 1365], [15.699, -366.67, 1370], [13.262, -367.542, 1375], [10.842, -368.731, 1380], [8.484, -370.703, 1385], [6.33, -372.776, 1390], [4.537, -375.417, 1395], [3.173, -377.782, 1400], [2.304, -379.925, 1405], [2, -382.116, 1410], [2, -384.316, 1415], [2, -386.516, 1420], [2, -388.716, 1425], [2, -390.916, 1430], [2, -393.116, 1435], [2, -395.316, 1440], [2, -397.516, 1445], [2, -399.716, 1450], [2, -401.916, 1455], [2, -404.116, 1460], [2, -406.316, 1465], [2, -408.516, 1470], [2, -410.716, 1475], [2, -412.916, 1480], [2, -415.116, 1485], [2, -417.316, 1490], [2, -419.516, 1495], [2, -421.716, 1500], [2, -423.916, 1505], [2, -426.116, 1510], [2, -428.251, 1515], [2, -430.079, 1520], [2, -431.631, 1525], [2, -432.972, 1530], [2, -434.162, 1535], [2, -435.265, 1540], [2, -436.343, 1545], [2, -437.459, 1550], [2, -438.674, 1555], [2, -440.052, 1560], [2, -441.342, 1565], [2, -442.295, 1570], [2, -454.777, 1575], [2, -457.224, 1580], [2, -459.836, 1585], [2, -462.11, 1590], [1.583, -463.453, 1595], [-0.061, -464.599, 1600], [-3.179, -465.761, 1605], [-7.499, -467.328, 1610], [-12.749, -468.935, 1615], [-18.657, -470.741, 1620], [-24.951, -471.454, 1625], [-31.36, -470.903, 1630], [-37.612, -469.966, 1635], [-43.434, -468.428, 1640], [-48.556, -469.053, 1645], [-53.118, -476.37, 1650], [-57.742, -480.618, 1655], [-62.699, -479.973, 1660], [-67.88, -480.345, 1665], [-73.179, -479.816, 1670], [-78.487, -478.814, 1675], [-83.696, -476.141, 1680], [-88.701, -472.337, 1685], [-93.391, -469.58, 1690], [-97.802, -468.429, 1695], [-101.988, -469.731, 1700], [-105.874, -470.346, 1705], [-109.386, -469.946, 1710], [-112.448, -469.911, 1715], [-114.987, -471.377, 1720], [-117.248, -478.723, 1725], [-119.511, -480.45, 1730], [-121.746, -479.403, 1735], [-123.928, -479.617, 1740], [-126.029, -479.821, 1745], [-128.022, -479.691, 1750], [-129.88, -480.047, 1755], [-131.576, -487.049, 1760], [-133.082, -487.678, 1765], [-134.372, -488.636, 1770], [-135.417, -490.087, 1775], [-136.192, -491.5, 1780], [-136.668, -492.917, 1785], [-136.819, -494.373, 1790], [-136.6, -495.779, 1795], [-136.005, -497.194, 1800], [-135.071, -498.56, 1805], [-133.832, -499.939, 1810], [-132.323, -501.333, 1815], [-130.58, -503.747, 1820], [-128.636, -506.179, 1825], [-126.527, -508.576, 1830], [-124.289, -511.07, 1835], [-121.955, -513.463, 1840], [-119.561, -515.989, 1845], [-117.142, -518.661, 1850], [-114.732, -519.544, 1855], [-112.368, -514.899, 1860], [-109.798, -515.494, 1865], [-106.8, -517.214, 1870], [-103.445, -518.602, 1875], [-99.805, -520.545, 1880], [-95.951, -524.253, 1885], [-91.956, -527.802, 1890], [-87.891, -542.615, 1895], [-83.173, -546.489, 1900], [-77.407, -549.969, 1905], [-70.946, -553.007, 1910], [-64.143, -553.665, 1915], [-57.352, -553.614, 1920], [-50.926, -553.45, 1925], [-45.218, -553.348, 1930], [-40.278, -552.229, 1935], [-36.137, -553.568, 1940], [-33.123, -554.76, 1945], [-30.814, -562.295, 1950], [-28.598, -564.162, 1955], [-26.522, -566.175, 1960], [-24.633, -568.351, 1965], [-22.976, -570.17, 1970], [-21.598, -572.029, 1975], [-20.546, -573.956, 1980], [-19.864, -575.849, 1985], [-19.6, -577.762, 1990], [-19.561, -579.338, 1995], [-19.523, -581.229, 2e3], [-19.485, -583.257, 2005], [-19.449, -585.379, 2010], [-19.414, -587.44, 2015], [-19.379, -589.448, 2020], [-19.345, -591.483, 2025], [-19.313, -593.487, 2030], [-19.281, -595.484, 2035], [-19.25, -597.479, 2040], [-19.22, -599.433, 2045], [-19.19, -601.134, 2050], [-19.162, -602.401, 2055], [-19.134, -603.129, 2060], [-19.107, -603.294, 2065], [-19.081, -602.819, 2070], [-19.055, -601.608, 2075], [-19.03, -599.933, 2080], [-19.006, -597.971, 2085], [-18.983, -616.383, 2090], [-18.96, -621.607, 2095], [-18.938, -624.778, 2100], [-18.917, -627.254, 2105], [-18.896, -630.241, 2110], [-18.876, -633.244, 2115], [-18.857, -636.063, 2120], [-18.838, -638.772, 2125], [-18.819, -641.444, 2130], [-18.802, -644.154, 2135], [-18.784, -646.974, 2140], [-18.768, -649.874, 2145], [-18.752, -652.779, 2150], [-18.736, -655.702, 2155], [-18.721, -658.654, 2160], [-18.706, -661.646, 2165], [-18.692, -664.689, 2170], [-18.678, -667.795, 2175], [-18.665, -670.976, 2180], [-18.652, -674.249, 2185], [-18.639, -677.58, 2190], [-18.627, -681.334, 2195], [-18.615, -685.455, 2200], [-18.604, -688.551, 2205], [-18.593, -691.228, 2210], [-18.582, -694.369, 2215], [-18.571, -698.41, 2220], [-18.561, -702.885, 2225], [-18.551, -706.878, 2230], [-18.542, -709.98, 2235], [-18.532, -712.68, 2240], [-18.523, -715.679, 2245], [-18.514, -719.335, 2250], [-18.505, -723.342, 2255], [-18.497, -726.944, 2260], [-18.488, -729.837, 2265], [-18.48, -732.47, 2270], [-18.472, -735.494, 2275], [-18.464, -739.333, 2280], [-18.456, -743.523, 2285], [-18.448, -747.23, 2290], [-18.44, -749.884, 2295], [-18.433, -754.727, 2300], [-18.425, -757.933, 2305], [-18.417, -760.987, 2310], [-18.41, -763.876, 2315], [-18.402, -766.555, 2320], [-18.394, -768.98, 2325], [-18.387, -771.245, 2330], [-18.379, -773.446, 2335], [-18.371, -775.54, 2340], [-18.364, -777.484, 2345], [-18.356, -779.234, 2350], [-18.348, -780.748, 2355], [-18.339, -781.981, 2360], [-18.331, -783.041, 2365], [-18.323, -784.052, 2370], [-18.314, -784.993, 2375], [-18.305, -785.846, 2380], [-18.296, -786.59, 2385], [-18.287, -787.208, 2390], [-18.278, -787.678, 2395], [-18.268, -787.982, 2400], [-18.258, -788.182, 2405], [-18.248, -788.355, 2410], [-18.237, -788.504, 2415], [-18.227, -788.632, 2420], [-18.215, -788.741, 2425], [-18.204, -788.834, 2430], [-18.192, -788.914, 2435], [-18.18, -788.983, 2440], [-18.168, -789.044, 2445], [-18.155, -789.099, 2450], [-18.141, -789.147, 2455], [-18.127, -789.191, 2460], [-18.113, -789.231, 2465], [-18.099, -789.269, 2470], [-18.083, -789.304, 2475], [-18.068, -789.338, 2480], [-18.052, -789.373, 2485], [-18.035, -789.408, 2490], [-18.018, -789.445, 2495], [-18, -789.485, 2500]], cuts: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.901, 30], [0, -1.493, 35], [0, -2.551, 40], [0, -4.528, 45], [0, -7.084, 50], [0, -9.707, 55], [0, -12.352, 60], [0, -15.014, 65], [0, -17.689, 70], [0, -20.375, 75], [0, -23.069, 80], [0, -25.766, 85], [0, -28.466, 90], [0, -31.146, 95], [0, -33.718, 100], [0, -36.103, 105], [0, -38.253, 110], [0.219, -40.151, 115], [0.846, -41.796, 120], [1.838, -43.149, 125], [3.152, -44.542, 130], [4.743, -45.983, 135], [6.569, -47.333, 140], [8.585, -48.643, 145], [10.748, -50.044, 150], [13.015, -51.312, 155], [15.342, -52.275, 160], [17.684, -53.204, 165], [20, -54.066, 170], [22.491, -54.623, 175], [25.362, -55.104, 180], [28.571, -55.19, 185], [32.076, -56.756, 190], [35.835, -60.3, 195], [39.806, -62.203, 200], [43.948, -69.901, 205], [47.805, -71.281, 210], [51.008, -72.373, 215], [53.65, -73.767, 220], [55.819, -75.212, 225], [57.607, -76.824, 230], [59.103, -78.602, 235], [60.4, -80.813, 240], [61.586, -82.56, 245], [62.753, -81.489, 250], [64.216, -79.644, 255], [66.289, -80.54, 260], [68.998, -82.622, 265], [72.068, -83.626, 270], [75.333, -84.125, 275], [78.648, -85.198, 280], [81.868, -87.301, 285], [84.85, -89.041, 290], [87.449, -90.739, 295], [89.363, -92.732, 300], [90.316, -93.557, 305], [90.511, -95.554, 310], [90.162, -95.068, 315], [89.484, -94.594, 320], [88.692, -94.956, 325], [88, -95.466, 330], [87.431, -96.238, 335], [86.879, -97.155, 340], [86.365, -98.193, 345], [85.909, -99.428, 350], [85.534, -100.948, 355], [85.259, -102.526, 360], [85.106, -104.12, 365], [85.096, -105.739, 370], [85.198, -107.33, 375], [85.202, -108.889, 380], [85.083, -110.452, 385], [84.835, -112.004, 390], [84.455, -113.592, 395], [83.938, -115.233, 400], [83.156, -116.845, 405], [82.018, -118.302, 410], [80.574, -119.635, 415], [78.874, -121.032, 420], [76.969, -122.517, 425], [74.909, -123.996, 430], [72.769, -125.531, 435], [70.604, -127.135, 440], [68.441, -128.692, 445], [66.306, -130.187, 450], [64.225, -131.73, 455], [62.226, -133.256, 460], [60.333, -134.777, 465], [58.573, -136.418, 470], [56.768, -138.146, 475], [54.728, -139.808, 480], [52.462, -141.443, 485], [50.119, -143.084, 490], [47.973, -144.659, 495], [45.993, -146.168, 500], [44.14, -147.67, 505], [42.373, -149.744, 510], [40.653, -152.379, 515], [38.94, -155.281, 520], [37.194, -158.277, 525], [35.411, -161.088, 530], [33.874, -163.317, 535], [32.605, -164.239, 540], [31.546, -163.939, 545], [30.635, -162.94, 550], [29.815, -162.934, 555], [29.206, -165.447, 560], [28.934, -167.231, 565], [28.713, -166.901, 570], [28.368, -174.419, 575], [27.726, -175.035, 580], [26.611, -176.186, 585], [24.85, -177.589, 590], [22.603, -178.961, 595], [20.167, -180.28, 600], [17.578, -181.646, 605], [14.868, -182.889, 610], [12.073, -184.249, 615], [9.226, -185.817, 620], [6.361, -187.197, 625], [3.512, -189.435, 630], [0.714, -190.061, 635], [-2, -189.414, 640], [-4.891, -186.928, 645], [-8.102, -189.281, 650], [-11.422, -191.438, 655], [-14.64, -194.53, 660], [-17.543, -198.289, 665], [-19.944, -200.868, 670], [-21.852, -202.19, 675], [-23.324, -200.565, 680], [-24.418, -199.176, 685], [-25.19, -199.093, 690], [-25.698, -199.495, 695], [-26, -200.001, 700], [-26.194, -200.578, 705], [-26.355, -201.299, 710], [-26.505, -202.288, 715], [-26.669, -203.562, 720], [-26.869, -204.92, 725], [-27.128, -206.293, 730], [-27.468, -207.655, 735], [-27.913, -208.974, 740], [-28.479, -210.268, 745], [-28.966, -211.59, 750], [-29.265, -212.868, 755], [-29.365, -214.082, 760], [-29.259, -215.357, 765], [-28.937, -216.712, 770], [-28.388, -218.063, 775], [-27.634, -219.38, 780], [-26.715, -220.729, 785], [-25.67, -222.098, 790], [-24.634, -223.384, 795], [-23.71, -224.525, 800], [-22.882, -225.64, 805], [-22.135, -226.851, 810], [-21.457, -228.224, 815], [-20.832, -229.661, 820], [-20.246, -231.002, 825], [-19.685, -232.287, 830], [-19.135, -233.613, 835], [-18.609, -234.919, 840], [-18.171, -236.045, 845], [-17.698, -237.048, 850], [-17.184, -238.175, 855], [-16.623, -239.443, 860], [-16.01, -240.839, 865], [-15.34, -242.967, 870], [-14.606, -245.697, 875], [-13.803, -248.698, 880], [-13.305, -251.554, 885], [-13.304, -253.857, 890], [-13.523, -255.468, 895], [-13.684, -256.784, 900], [-13.51, -257.797, 905], [-12.724, -258.844, 910], [-11.223, -266.356, 915], [-9.567, -269.656, 920], [-7.832, -271.652, 925], [-6.025, -273.745, 930], [-4.031, -275.365, 935], [-1.726, -276.381, 940], [0.891, -277.477, 945], [3.826, -278.603, 950], [7.026, -279.879, 955], [10.409, -280.952, 960], [13.933, -281.44, 965], [17.555, -281.854, 970], [21.23, -282.17, 975], [24.917, -280.858, 980], [28.572, -277.377, 985], [32.152, -274.428, 990], [35.613, -273.933, 995], [38.913, -284.017, 1e3], [42.009, -285.33, 1005], [44.857, -286.634, 1010], [47.334, -287.99, 1015], [49.379, -288.58, 1020], [51.168, -288.823, 1025], [52.87, -289.785, 1030], [54.523, -291.084, 1035], [56.164, -292.6, 1040], [57.831, -294.231, 1045], [59.561, -295.309, 1050], [61.324, -295.795, 1055], [63.025, -296.518, 1060], [64.611, -298.381, 1065], [66.027, -300.948, 1070], [67.219, -303.247, 1075], [68.133, -304.885, 1080], [68.709, -306.158, 1085], [68.751, -305.976, 1090], [68.26, -305.21, 1095], [67.346, -303.966, 1100], [66.118, -302.734, 1105], [64.682, -302.408, 1110], [63.322, -302.536, 1115], [62.332, -302.852, 1120], [61.561, -303.18, 1125], [60.789, -303.53, 1130], [60.034, -304.094, 1135], [59.314, -304.879, 1140], [58.649, -305.714, 1145], [58.057, -306.542, 1150], [57.557, -307.533, 1155], [57.166, -308.787, 1160], [56.905, -310.115, 1165], [56.77, -316.356, 1170], [56.594, -317.574, 1175], [56.332, -318.845, 1180], [55.987, -320.054, 1185], [55.559, -321.07, 1190], [54.912, -321.996, 1195], [53.935, -323.052, 1200], [52.668, -324.35, 1205], [51.153, -325.72, 1210], [49.431, -326.961, 1215], [47.543, -328.04, 1220], [45.558, -329.115, 1225], [43.528, -330.25, 1230], [41.472, -331.488, 1235], [39.411, -332.734, 1240], [37.362, -333.924, 1245], [35.346, -335.104, 1250], [33.383, -336.315, 1255], [31.49, -337.527, 1260], [29.689, -338.625, 1265], [27.997, -339.653, 1270], [26.182, -340.801, 1275], [24.021, -342.161, 1280], [21.686, -343.6, 1285], [19.344, -344.942, 1290], [17.02, -346.17, 1295], [14.742, -347.354, 1300], [12.536, -348.514, 1305], [10.428, -349.796, 1310], [8.446, -351.561, 1315], [6.616, -353.676, 1320], [4.965, -355.848, 1325], [3.52, -357.91, 1330], [2.62, -359.807, 1335], [2.477, -361.419, 1340], [2.932, -360.625, 1345], [3.822, -358.726, 1350], [4.697, -364.342, 1355], [5.12, -365.127, 1360], [5.127, -364.9, 1365], [5.311, -365.211, 1370], [5.594, -365.972, 1375], [5.817, -367.408, 1380], [5.821, -370.006, 1385], [5.448, -372.551, 1390], [4.537, -375.417, 1395], [3.516, -377.782, 1400], [2.962, -379.925, 1405], [2.944, -382.116, 1410], [3.204, -384.316, 1415], [3.44, -386.516, 1420], [3.653, -388.716, 1425], [3.845, -390.916, 1430], [4.017, -393.116, 1435], [4.17, -395.316, 1440], [4.306, -397.516, 1445], [4.427, -399.716, 1450], [4.534, -401.916, 1455], [4.628, -404.116, 1460], [4.711, -406.316, 1465], [4.786, -408.516, 1470], [4.852, -410.716, 1475], [4.912, -412.916, 1480], [4.967, -415.116, 1485], [5.018, -417.316, 1490], [5.068, -419.516, 1495], [5.117, -421.716, 1500], [5.168, -423.916, 1505], [5.221, -426.116, 1510], [5.279, -428.251, 1515], [5.342, -430.079, 1520], [5.412, -431.631, 1525], [5.491, -432.972, 1530], [5.581, -434.162, 1535], [5.682, -435.265, 1540], [5.796, -436.343, 1545], [5.925, -437.459, 1550], [6.071, -438.674, 1555], [6.234, -440.052, 1560], [6.416, -441.342, 1565], [6.619, -442.295, 1570], [6.845, -454.71, 1575], [7.094, -456.985, 1580], [7.369, -459.034, 1585], [7.67, -460.377, 1590], [7.583, -461.603, 1595], [7.161, -462.711, 1600], [6.8, -463.489, 1605], [6.442, -464.189, 1610], [6.03, -464.801, 1615], [5.504, -465.054, 1620], [4.807, -466.302, 1625], [3.88, -469.596, 1630], [2.666, -473.829, 1635], [1.105, -478.3, 1640], [-0.658, -480.539, 1645], [-2.338, -476.314, 1650], [-4.162, -472.905, 1655], [-6.373, -473.378, 1660], [-8.837, -473.321, 1665], [-11.419, -474.918, 1670], [-13.985, -476.321, 1675], [-16.347, -477.323, 1680], [-18.367, -479.174, 1685], [-20.096, -482.715, 1690], [-21.59, -484.5, 1695], [-22.907, -485.382, 1700], [-24.101, -486.217, 1705], [-25.23, -487.003, 1710], [-26.242, -487.936, 1715], [-26.722, -489.12, 1720], [-26.934, -490.345, 1725], [-27.221, -491.525, 1730], [-27.617, -492.814, 1735], [-28.16, -494.227, 1740], [-28.885, -495.803, 1745], [-29.83, -497.445, 1750], [-31.03, -499.046, 1755], [-32.376, -500.639, 1760], [-33.568, -502.264, 1765], [-34.573, -503.826, 1770], [-35.367, -505.283, 1775], [-35.925, -506.69, 1780], [-36.221, -508.094, 1785], [-36.232, -509.476, 1790], [-35.913, -510.831, 1795], [-35.264, -512.213, 1800], [-34.322, -513.554, 1805], [-33.233, -514.812, 1810], [-32.233, -516.1, 1815], [-31.316, -517.538, 1820], [-30.466, -519.045, 1825], [-29.67, -520.489, 1830], [-28.914, -521.801, 1835], [-28.183, -523.07, 1840], [-27.464, -524.399, 1845], [-26.742, -525.731, 1850], [-26.003, -527.014, 1855], [-25.327, -528.365, 1860], [-24.628, -529.792, 1865], [-23.676, -531.23, 1870], [-22.527, -532.685, 1875], [-21.241, -534.125, 1880], [-19.875, -535.64, 1885], [-18.49, -537.679, 1890], [-17.141, -540.262, 1895], [-15.889, -543.152, 1900], [-15.055, -545.907, 1905], [-14.836, -548.151, 1910], [-15.107, -549.444, 1915], [-15.743, -549.02, 1920], [-16.617, -548.188, 1925], [-17.604, -548.118, 1930], [-18.295, -551.695, 1935], [-18.943, -553.039, 1940], [-19.674, -553.607, 1945], [-20.257, -561.068, 1950], [-20.463, -563.087, 1955], [-20.061, -565.086, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]] }, ice: [[[874, -62.3, 8.4], [883.4, -58.7, 8.4], [892.9, -51.2, 8.4], [902.3, -40.1, 8.4], [911.7, -27.5, 8.4], [921.1, -15.3, 8.4], [930.6, -5.6, 8.4], [940, 1, 8.4]], [[1106, 140.5, 5.1], [1117.1, 141.2, 5.1], [1128.3, 141.6, 5.1], [1139.4, 142.1, 5.1], [1150.6, 143.5, 5.1], [1161.7, 146.2, 5.1], [1172.9, 149.8, 5.1], [1184, 153.5, 5.1]], [[1242, 138.1, 4.5], [1247.4, 134.3, 4.5], [1252.9, 130.4, 4.5], [1258.3, 126.4, 4.5], [1263.7, 122.4, 4.5], [1269.1, 118.6, 4.5], [1274.6, 114.6, 4.5], [1280, 110.1, 4.5]], [[1696, -39.7, 5.4], [1703.1, -46.5, 5.4], [1710.3, -52.6, 5.4], [1717.4, -57.9, 5.4], [1724.6, -62.1, 5.4], [1731.7, -66, 5.4], [1738.9, -69.5, 5.4], [1746, -72.2, 5.4]], [[398, 84.2, 4.2], [404.9, 83.2, 4.2], [411.7, 81.6, 4.2], [418.6, 79.4, 4.2], [425.4, 76.8, 4.2], [432.3, 73.9, 4.2], [439.1, 71, 4.2], [446, 68, 4.2]], [[1452, 6, 4.4], [1463.1, 6, 4.4], [1474.3, 6, 4.4], [1485.4, 6, 4.4], [1496.6, 6, 4.4], [1507.7, 6, 4.4], [1518.9, 6, 4.4], [1530, 6, 4.4]]], halfWidth: [20, 20.79, 21.63, 22.5, 23.35, 24.16, 24.9, 25.52, 26, 26.38, 26.72, 27.03, 27.3, 27.56, 27.8, 28.02, 28.22, 28.43, 28.62, 28.83, 29.03, 29.25, 29.48, 29.73, 30, 30.28, 30.55, 30.81, 31.06, 31.32, 31.57, 31.84, 32.11, 32.39, 32.69, 33.01, 33.34, 33.71, 34.1, 34.52, 34.97, 35.47, 36, 36.78, 37.96, 39.44, 41.14, 42.96, 44.83, 46.66, 48.35, 49.81, 50.97, 51.73, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 51.78, 51.17, 50.24, 49.08, 47.74, 46.32, 44.87, 43.49, 42.23, 41.18, 40.41, 40, 39.79, 39.6, 39.41, 39.24, 39.07, 38.92, 38.78, 38.64, 38.52, 38.42, 38.32, 38.24, 38.17, 38.11, 38.06, 38.03, 38.01, 38, 38.24, 38.89, 39.88, 41.11, 42.51, 44, 45.49, 46.89, 48.12, 49.11, 49.76, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 49.41, 47.82, 45.46, 42.61, 39.5, 36.39, 33.54, 31.18, 29.59, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29.28, 30.05, 31.24, 32.77, 34.54, 36.48, 38.5, 40.52, 42.46, 44.23, 45.76, 46.95, 47.72, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 47.8, 47.25, 46.39, 45.27, 43.95, 42.47, 40.88, 39.24, 37.59, 35.98, 34.47, 33.1, 31.93, 31, 30.19, 29.37, 28.55, 27.75, 27.01, 26.36, 25.8, 25.37, 25.1, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25.34, 26.27, 27.72, 29.56, 31.71, 34.05, 36.5, 38.95, 41.29, 43.44, 45.28, 46.73, 47.66, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 47.84, 47.4, 46.69, 45.75, 44.61, 43.31, 41.87, 40.33, 38.71, 37.06, 35.39, 33.75, 32.15, 30.64, 29.25, 28, 26.75, 25.37, 23.91, 22.45, 21.04, 19.75, 18.64, 17.77, 17.2, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17.33, 18.26, 19.66, 21.42, 23.43, 25.56, 27.69, 29.72, 31.53, 32.99, 34, 34.72, 35.42, 36.09, 36.73, 37.35, 37.94, 38.51, 39.06, 39.58, 40.09, 40.57, 41.04, 41.49, 41.92, 42.34, 42.74, 43.13, 43.51, 43.87, 44.23, 44.57, 44.91, 45.24, 45.57, 45.88, 46.2, 46.51, 46.82, 47.13, 47.43, 47.74, 48.05, 48.36, 48.68, 49, 49.33, 49.66, 50, 50.34, 50.68, 51.01, 51.34, 51.66, 51.97, 52.28, 52.59, 52.9, 53.2, 53.49, 53.79, 54.08, 54.37, 54.65, 54.93, 55.22, 55.5, 55.78, 56.06, 56.33, 56.61, 56.89, 57.16, 57.44, 57.72, 58, 58.28, 58.56, 58.84, 59.13, 59.42, 59.71, 60], gates: [{ position: [4.956, -41.85, 120], half: 13, yaw: 9.16 }, { position: [59.314, -74.416, 226], half: 13, yaw: 41.19 }, { position: [121.099, -139.88, 462], half: 13, yaw: -28.91 }, { position: [78.636, -161.544, 528], half: 13, yaw: -43.33 }, { position: [29.347, -175.743, 584], half: 13, yaw: -45.07 }, { position: [-80.516, -244.145, 826], half: 13, yaw: 21.86 }, { position: [-34.008, -268.002, 906], half: 13, yaw: 39.2 }, { position: [22.756, -282.078, 975], half: 13, yaw: 40.02 }, { position: [61.064, -288.255, 1020], half: 13, yaw: 35 }, { position: [35.092, -357.52, 1350], half: 13, yaw: -29.87 }, { position: [6, -412.916, 1480], half: 13, yaw: 0 }, { position: [3.551, -464.203, 1605], half: 13, yaw: -23.09 }, { position: [-33.633, -555.327, 1928], half: 13, yaw: 26.42 }, { position: [-14, -593.52, 2030], half: 13, yaw: 0 }, { position: [-14, -754.759, 2300], half: 13, yaw: 0 }], checkpoints: [{ position: [0.797, -0.3, 30], yaw: 0 }, { position: [17.918, -51.045, 140], yaw: 20.98 }, { position: [61.515, -80.088, 240], yaw: 39.21 }, { position: [109.077, -105.18, 330], yaw: 18.44 }, { position: [115.593, -137.691, 450], yaw: -28.48 }, { position: [85.103, -158.578, 520], yaw: -42.73 }, { position: [28.85, -176.685, 590], yaw: -45.35 }, { position: [-56.314, -211.206, 720], yaw: -21.42 }, { position: [-79.978, -238.658, 820], yaw: 21.28 }, { position: [54.52, -284.701, 1010], yaw: 36.51 }, { position: [141.332, -312.208, 1120], yaw: 12.83 }, { position: [152.317, -325.438, 1215], yaw: -18.82 }, { position: [15.111, -369.288, 1380], yaw: -27.07 }, { position: [6, -460.31, 1590], yaw: -2.84 }, { position: [-0.895, -477.75, 1640], yaw: -36.6 }, { position: [-75.48, -516.719, 1770], yaw: -13.29 }, { position: [-33.354, -554.36, 1925], yaw: 28.22 }, { position: [-14, -646.411, 2140], yaw: 0 }], bells: [[22.613, -47.274, 196], [174.909, -105.253, 430], [154, -77.585, 400], [74.909, -120.996, 430], [-54.553, -204.854, 706], [-94.359, -177.133, 744], [-32.028, -249.798, 890], [40.054, -259.443, 996], [86.908, -324.236, 1224], [47.543, -325.04, 1220], [6, -429.265, 1540], [-165.995, -460.985, 1758], [-28, -618.411, 2170]], roofs: [{ id: "roof_a", z: 1140, u: -29, length: 30, width: 12, up: 5.2 }, { id: "roof_b", z: 1180, u: -29, length: 26, width: 11, up: 5 }, { id: "roof_c", z: 1224, u: -29, length: 28, width: 12, up: 5.2 }, { id: "roof_d", z: 1294, u: -30, length: 26, width: 12, up: 5 }], houses: [[1094, 0, 9], [1132, -1, -8], [1172, 1, 12], [1212, 0, -6], [1252, -1, 8], [1290, 0, -10], [1066, 52, -12], [1120, 54, 14], [1170, 54, -8], [1232, 53, 10], [1284, 53, -14], [1076, -53, 12]], towers: [[298, 2, 5, 17], [332, 3, 6, 26], [364, 1, 5, 18], [398, 3, 6, 24], [548, -33, 7, 34], [644, 0, 5, 18], [676, -1, 6, 28], [712, 1, 5, 17], [756, 0, 6, 25], [1016, 27, 5, 20], [1376, 29, 6, 26], [1376, -29, 6, 24], [1668, 0, 6, 26], [1702, 1, 5, 18], [1752, -1, 7, 34], [1800, 1, 5, 20], [1846, 0, 6, 26], [1950, -27, 7, 36], [1950, 28, 7, 40]], arches: [[846, 1], [890, 1], [934, 1], [974, 1], [1990, 0], [2044, 0]], rails: [{ id: "red_1", kind: "cable", points: [[-1.252, -48.466, 150], [-0.014, -48.847, 153.034], [1.24, -49.22, 156.069], [2.504, -49.578, 159.103], [3.769, -49.914, 162.138], [5.03, -50.225, 165.172], [6.279, -50.512, 168.207], [7.524, -50.783, 171.241], [8.892, -51.044, 174.276], [10.41, -51.32, 177.31], [12.07, -51.599, 180.345], [13.865, -51.883, 183.379], [15.789, -52.181, 186.414], [17.835, -52.557, 189.448], [19.997, -52.961, 192.483], [22.267, -53.566, 195.517], [24.64, -54.171, 198.552], [27.169, -55.202, 201.586], [30.158, -56.189, 204.621], [33.592, -57.103, 207.655], [37.405, -57.946, 210.69], [41.528, -58.733, 213.724], [45.895, -59.49, 216.759], [50.438, -60.235, 219.793], [55.089, -60.982, 222.828], [59.78, -61.737, 225.862], [64.446, -62.501, 228.897], [69.017, -63.276, 231.931], [73.426, -64.063, 234.966], [77.607, -64.858, 238], [81.51, -65.663, 241.034], [85.318, -66.473, 244.069], [89.076, -67.287, 247.103], [92.764, -68.105, 250.138], [96.451, -68.923, 253.172], [100.191, -69.743, 256.207], [103.962, -70.564, 259.241], [107.743, -71.386, 262.276], [111.514, -72.21, 265.31], [115.254, -73.037, 268.345], [118.941, -73.867, 271.379], [122.553, -74.7, 274.414], [126.071, -75.532, 277.448], [129.473, -76.359, 280.483], [132.737, -77.171, 283.517], [135.854, -77.952, 286.552], [138.867, -78.681, 289.586], [141.782, -79.328, 292.621], [144.597, -79.856, 295.655], [147.309, -80.229, 298.69], [149.915, -80.424, 301.724], [152.413, -80.442, 304.759], [154.799, -80.318, 307.793], [157.071, -80.115, 310.828], [159.226, -80.204, 313.862], [161.262, -80.983, 316.897], [163.175, -82.12, 319.931], [164.964, -83.254, 322.966], [166.624, -84.383, 326]] }, { id: "bridge_1", kind: "cable", points: [[170.435, -90.429, 338], [170.29, -90.592, 341.042], [170.164, -90.724, 344.083], [170.041, -90.808, 347.125], [169.906, -90.847, 350.167], [169.742, -90.867, 353.208], [169.533, -90.905, 356.25], [169.265, -91.003, 359.292], [168.92, -91.193, 362.333], [168.483, -91.493, 365.375], [167.939, -91.893, 368.417], [167.27, -92.344, 371.458], [166.425, -92.757, 374.5], [165.348, -93.008, 377.542], [164.075, -92.98, 380.583], [162.649, -92.61, 383.625], [161.107, -91.925, 386.667], [159.491, -91.051, 389.708], [157.84, -91.861, 392.75], [156.194, -94.56, 395.792], [154.593, -97.12, 398.833], [153.017, -99.443, 401.875], [151.264, -101.498, 404.917], [149.338, -103.319, 407.958], [147.266, -104.985, 411], [145.075, -106.577, 414.042], [142.792, -108.154, 417.083], [140.445, -109.743, 420.125], [138.061, -111.348, 423.167], [135.666, -112.956, 426.208], [133.289, -114.555, 429.25], [130.956, -116.132, 432.292], [128.694, -117.681, 435.333], [126.495, -119.201, 438.375], [124.297, -120.697, 441.417], [122.099, -122.174, 444.458], [119.904, -123.639, 447.5], [117.717, -125.097, 450.542], [115.54, -126.549, 453.583], [113.376, -127.998, 456.625], [111.228, -129.445, 459.667], [109.101, -130.891, 462.708], [106.996, -132.336, 465.75], [104.917, -133.78, 468.792], [102.84, -135.224, 471.833], [100.656, -136.669, 474.875], [98.352, -138.114, 477.917], [95.927, -139.56, 480.958], [93.382, -141.006, 484]] }, { id: "red_2", kind: "cable", points: [[82.84, -150.146, 498], [80.985, -150.433, 501.02], [79.045, -150.715, 504.039], [77.033, -150.988, 507.059], [74.962, -151.255, 510.078], [72.844, -151.528, 513.098], [70.691, -151.819, 516.118], [68.515, -152.145, 519.137], [66.328, -152.522, 522.157], [64.144, -152.964, 525.176], [61.974, -153.483, 528.196], [59.83, -154.082, 531.216], [57.725, -154.758, 534.235], [55.692, -155.503, 537.255], [53.901, -156.301, 540.275], [52.336, -157.135, 543.294], [50.939, -157.991, 546.314], [49.652, -158.854, 549.333], [48.414, -159.716, 552.353], [47.166, -160.57, 555.373], [45.85, -161.412, 558.392], [44.396, -162.238, 561.412], [42.676, -163.043, 564.431], [40.617, -163.825, 567.451], [38.158, -164.582, 570.471], [35.253, -165.311, 573.49], [31.95, -166.014, 576.51], [28.306, -166.691, 579.529], [24.369, -167.345, 582.549], [20.188, -167.98, 585.569], [15.81, -168.599, 588.588], [11.284, -169.205, 591.608], [6.659, -169.804, 594.627], [1.983, -170.399, 597.647], [-2.695, -170.993, 600.667], [-7.327, -171.589, 603.686], [-11.866, -172.191, 606.706], [-16.261, -172.798, 609.725], [-20.471, -173.413, 612.745], [-24.589, -174.033, 615.765], [-28.663, -174.658, 618.784], [-32.689, -175.288, 621.804], [-36.668, -175.92, 624.824], [-40.596, -176.554, 627.843], [-44.471, -177.191, 630.863], [-48.292, -177.829, 633.882], [-52.057, -178.47, 636.902], [-55.763, -179.112, 639.922], [-59.469, -179.756, 642.941], [-63.234, -180.402, 645.961], [-67.045, -181.048, 648.98], [-70.892, -181.696, 652]] }, { id: "bridge_2", kind: "cable", points: [[-85.6, -186.197, 668], [-87.465, -185.085, 671], [-89.289, -184.209, 674], [-91.05, -184.346, 677], [-92.724, -184.57, 680], [-94.289, -184.83, 683], [-95.72, -185.095, 686], [-96.994, -185.382, 689], [-98.089, -185.672, 692], [-98.981, -185.964, 695], [-99.646, -186.259, 698], [-100.073, -187.128, 701], [-100.388, -187.958, 704], [-100.614, -188.727, 707], [-100.656, -189.435, 710], [-100.51, -190.096, 713], [-100.201, -190.72, 716], [-99.757, -191.3, 719], [-99.204, -191.799, 722], [-98.568, -192.163, 725], [-97.878, -192.334, 728], [-97.158, -192.282, 731], [-96.437, -192.031, 734], [-95.74, -191.661, 737], [-95.094, -193.644, 740], [-94.527, -195.528, 743], [-94.01, -197.256, 746], [-93.389, -198.832, 749], [-92.667, -200.304, 752], [-91.859, -201.738, 755], [-90.98, -203.187, 758], [-90.046, -204.679, 761], [-89.073, -206.216, 764], [-88.075, -207.785, 767], [-87.069, -209.366, 770], [-86.068, -210.936, 773], [-85.093, -212.475, 776], [-84.17, -213.969, 779], [-83.325, -215.409, 782], [-82.573, -216.794, 785], [-81.798, -218.13, 788], [-80.964, -219.423, 791], [-80.074, -220.685, 794], [-79.13, -221.923, 797], [-78.135, -223.144, 800], [-77.093, -224.352, 803], [-76.005, -225.551, 806], [-74.876, -226.745, 809], [-73.709, -227.934, 812], [-72.505, -229.122, 815], [-71.268, -230.31, 818], [-70.001, -231.499, 821], [-68.707, -232.691, 824], [-67.39, -233.885, 827], [-66.05, -235.08, 830]] }, { id: "pipe_wire", kind: "cable", points: [[-98, -237.45, 840], [-95.64, -236.721, 843.03], [-93.148, -237.558, 846.061], [-90.536, -238.38, 849.091], [-87.812, -239.183, 852.121], [-84.988, -239.972, 855.152], [-82.074, -241.208, 858.182], [-79.08, -242.637, 861.212], [-76.016, -243.969, 864.242], [-72.892, -245.146, 867.273], [-69.719, -246.163, 870.303], [-66.508, -247.057, 873.333], [-63.267, -247.876, 876.364], [-60.008, -248.662, 879.394], [-56.741, -249.437, 882.424], [-53.474, -250.212, 885.455], [-50.157, -250.991, 888.485], [-46.767, -251.774, 891.515], [-43.322, -252.559, 894.545], [-39.84, -253.347, 897.576], [-36.337, -254.137, 900.606], [-32.832, -254.928, 903.636], [-29.34, -255.72, 906.667], [-25.879, -256.515, 909.697], [-22.466, -257.31, 912.727], [-19.119, -258.107, 915.758], [-15.854, -258.905, 918.788], [-12.689, -259.704, 921.818], [-9.641, -260.504, 924.848], [-6.727, -261.301, 927.879], [-3.96, -262.092, 930.909], [-1.294, -262.868, 933.939], [1.278, -263.617, 936.97], [3.741, -264.32, 940], [6.136, -264.962, 943.03], [8.514, -265.529, 946.061], [10.875, -266.012, 949.091], [13.22, -266.413, 952.121], [15.548, -266.739, 955.152], [17.859, -267.005, 958.182], [20.155, -267.228, 961.212], [22.435, -267.428, 964.242], [24.699, -267.623, 967.273], [26.948, -267.833, 970.303], [29.182, -268.078, 973.333], [31.401, -268.375, 976.364], [33.606, -268.738, 979.394], [35.796, -269.174, 982.424], [37.972, -269.679, 985.455], [40.134, -270.239, 988.485], [42.277, -270.834, 991.515], [44.363, -271.445, 994.545], [46.387, -272.062, 997.576], [48.349, -273.148, 1000.606], [50.249, -274.212, 1003.636], [52.088, -275.24, 1006.667], [53.866, -276.23, 1009.697], [55.583, -277.19, 1012.727], [57.239, -278.129, 1015.758], [58.835, -279.053, 1018.788], [60.387, -279.966, 1021.818], [61.966, -280.868, 1024.848], [63.576, -281.759, 1027.879], [65.216, -282.637, 1030.909], [66.883, -283.504, 1033.939], [68.576, -284.362, 1036.97], [70.291, -285.216, 1040]] }, { id: "market_wire", kind: "cable", points: [[76.999, -288.856, 1052], [80.065, -289.247, 1055], [83.111, -289.635, 1058], [86.131, -290.017, 1061], [89.117, -290.392, 1064], [92.063, -290.762, 1067], [94.961, -291.13, 1070], [97.805, -291.5, 1073], [100.588, -291.876, 1076], [103.302, -292.263, 1079], [105.941, -292.665, 1082], [108.498, -293.087, 1085], [110.965, -293.534, 1088], [113.336, -294.011, 1091], [115.604, -294.52, 1094], [117.761, -295.068, 1097], [119.802, -295.658, 1100], [121.718, -296.292, 1103], [123.521, -296.972, 1106], [125.256, -297.698, 1109], [126.94, -298.468, 1112], [128.648, -299.279, 1115], [130.373, -300.127, 1118], [132.105, -301.007, 1121], [133.83, -301.914, 1124], [135.538, -302.841, 1127], [137.215, -303.783, 1130], [138.85, -304.735, 1133], [140.431, -305.691, 1136], [141.945, -306.645, 1139], [143.381, -307.591, 1142], [144.726, -308.524, 1145], [145.969, -309.438, 1148], [147.097, -310.328, 1151], [148.099, -311.187, 1154], [148.961, -312.01, 1157], [149.673, -312.792, 1160], [150.222, -313.527, 1163], [150.595, -314.212, 1166], [150.781, -314.836, 1169], [150.788, -315.383, 1172], [150.623, -315.818, 1175], [150.296, -316.089, 1178], [149.817, -316.134, 1181], [149.195, -315.911, 1184], [148.44, -315.427, 1187], [147.56, -314.744, 1190], [146.514, -313.956, 1193], [145.267, -314.729, 1196], [143.836, -316.377, 1199], [142.239, -317.849, 1202], [140.495, -319.04, 1205], [138.621, -319.946, 1208], [136.635, -320.641, 1211], [134.556, -321.218, 1214], [132.401, -321.756, 1217], [130.188, -322.303, 1220], [127.936, -322.881, 1223], [125.662, -323.495, 1226], [123.375, -324.142, 1229], [120.966, -324.814, 1232], [118.417, -325.505, 1235], [115.749, -326.206, 1238], [112.985, -326.914, 1241], [110.146, -327.625, 1244], [107.253, -328.338, 1247], [104.327, -329.051, 1250], [101.39, -329.766, 1253], [98.464, -330.481, 1256], [95.569, -331.196, 1259], [92.728, -331.912, 1262], [89.962, -332.629, 1265], [87.292, -333.346, 1268], [84.73, -334.064, 1271], [82.164, -334.783, 1274], [79.581, -335.503, 1277], [77.004, -336.227, 1280], [74.459, -336.959, 1283], [71.972, -337.705, 1286], [69.568, -338.476, 1289], [67.229, -339.281, 1292], [64.832, -340.131, 1295], [62.378, -341.034, 1298], [59.877, -341.992, 1301], [57.341, -343.005, 1304], [54.78, -344.066, 1307], [52.206, -345.169, 1310], [49.63, -346.304, 1313], [47.063, -347.461, 1316], [44.515, -348.624, 1319], [41.998, -349.773, 1322], [39.523, -350.875, 1325], [37.1, -351.888, 1328], [34.742, -352.764, 1331], [32.458, -353.465, 1334], [30.261, -353.977, 1337], [28.16, -354.315, 1340], [26.167, -354.524, 1343], [24.294, -354.664, 1346]] }, { id: "mill_wire", kind: "cable", points: [[-4, -457.105, 1586], [-4.686, -457.471, 1589], [-5.475, -457.814, 1592], [-6.571, -458.118, 1595], [-7.963, -458.374, 1598], [-9.625, -458.58, 1601], [-11.528, -458.742, 1604], [-13.643, -458.87, 1607], [-15.942, -458.976, 1610], [-18.398, -459.071, 1613], [-20.982, -459.164, 1616], [-23.666, -459.264, 1619], [-26.422, -459.376, 1622], [-29.221, -459.504, 1625], [-32.037, -459.653, 1628], [-34.84, -459.824, 1631], [-37.603, -460.02, 1634], [-40.297, -460.242, 1637], [-42.895, -460.489, 1640], [-45.408, -460.76, 1643], [-47.853, -461.053, 1646], [-50.207, -461.367, 1649], [-52.511, -461.699, 1652], [-54.942, -462.05, 1655], [-57.5, -462.417, 1658], [-60.167, -462.8, 1661], [-62.926, -463.199, 1664], [-65.76, -463.613, 1667], [-68.652, -464.041, 1670], [-71.584, -464.483, 1673], [-74.54, -464.938, 1676], [-77.502, -465.405, 1679], [-80.453, -465.885, 1682], [-83.376, -466.375, 1685], [-86.253, -466.876, 1688], [-89.068, -467.386, 1691], [-91.804, -467.904, 1694], [-94.443, -468.428, 1697], [-96.967, -468.955, 1700], [-99.361, -469.48, 1703], [-101.576, -470, 1706], [-103.506, -470.512, 1709], [-105.14, -471.017, 1712], [-106.476, -471.516, 1715], [-107.514, -472.072, 1718], [-108.264, -472.632, 1721], [-108.89, -473.201, 1724], [-109.452, -473.786, 1727], [-109.958, -474.394, 1730], [-110.416, -475.034, 1733], [-110.835, -475.711, 1736], [-111.224, -476.432, 1739], [-111.591, -477.197, 1742], [-111.944, -478.006, 1745], [-112.293, -478.853, 1748], [-112.587, -479.73, 1751], [-112.769, -480.628, 1754], [-112.841, -481.531, 1757], [-112.802, -482.416, 1760], [-112.653, -483.241, 1763], [-112.393, -483.937, 1766], [-112.023, -484.412, 1769], [-111.542, -484.573, 1772], [-110.951, -484.371, 1775], [-110.25, -483.843, 1778], [-109.439, -483.119, 1781], [-108.518, -483.628, 1784], [-107.488, -486.12, 1787], [-106.348, -488.443, 1790], [-105.09, -490.486, 1793], [-103.716, -492.223, 1796], [-102.173, -493.707, 1799], [-100.42, -495.035, 1802], [-98.483, -496.307, 1805], [-96.391, -497.594, 1808], [-94.171, -498.934, 1811], [-91.852, -500.337, 1814], [-89.461, -501.8, 1817], [-87.026, -503.307, 1820], [-84.576, -504.845, 1823], [-82.137, -506.398, 1826], [-79.738, -507.951, 1829], [-77.408, -509.489, 1832], [-75.172, -511.002, 1835], [-73.061, -512.483, 1838], [-71.1, -513.928, 1841], [-69.282, -515.34, 1844], [-67.497, -516.726, 1847], [-65.743, -518.091, 1850], [-64.022, -519.442, 1853], [-62.339, -520.786, 1856], [-60.698, -522.124, 1859], [-59.057, -523.46, 1862], [-57.274, -524.795, 1865], [-55.35, -526.132, 1868], [-53.295, -527.47, 1871], [-51.124, -528.811, 1874], [-48.847, -530.157, 1877], [-46.476, -531.508, 1880], [-44.024, -532.864, 1883], [-41.502, -534.226, 1886], [-38.923, -535.592, 1889], [-36.298, -536.961, 1892]] }, { id: "finish_l", kind: "steel", points: [[-28, -760.996, 2312], [-28, -762.596, 2315.042], [-28, -764.172, 2318.083], [-28, -765.708, 2321.125], [-28, -767.193, 2324.167], [-28, -768.625, 2327.208], [-28, -770.007, 2330.25], [-28, -771.34, 2333.292], [-28, -772.628, 2336.333], [-28, -773.866, 2339.375], [-28, -775.05, 2342.417], [-27.999, -776.173, 2345.458], [-27.941, -777.228, 2348.5], [-27.804, -778.209, 2351.542], [-27.596, -779.115, 2354.583], [-27.329, -779.947, 2357.625], [-27.013, -780.714, 2360.667], [-26.659, -781.423, 2363.708], [-26.278, -782.085, 2366.75], [-25.879, -782.709, 2369.792], [-25.474, -783.299, 2372.833], [-25.073, -783.861, 2375.875], [-24.687, -784.397, 2378.917], [-24.326, -784.914, 2381.958], [-24, -785.42, 2385]] }, { id: "finish_r", kind: "steel", points: [[0, -760.996, 2312], [-0, -762.596, 2315.042], [0, -764.172, 2318.083], [0, -765.708, 2321.125], [0, -767.193, 2324.167], [0, -768.625, 2327.208], [0, -770.007, 2330.25], [0, -771.34, 2333.292], [0, -772.628, 2336.333], [0, -773.866, 2339.375], [0, -775.05, 2342.417], [-1e-3, -776.173, 2345.458], [-0.059, -777.228, 2348.5], [-0.196, -778.209, 2351.542], [-0.404, -779.115, 2354.583], [-0.671, -779.947, 2357.625], [-0.987, -780.714, 2360.667], [-1.341, -781.423, 2363.708], [-1.722, -782.085, 2366.75], [-2.121, -782.709, 2369.792], [-2.526, -783.299, 2372.833], [-2.927, -783.861, 2375.875], [-3.313, -784.397, 2378.917], [-3.674, -784.914, 2381.958], [-4, -785.42, 2385]] }, { id: "log_a", kind: "log", points: [[112.624, -101.52, 326], [113.654, -102.154, 330.5], [114.529, -102.789, 335], [115.384, -103.423, 339.5], [116.21, -104.058, 344], [116.994, -104.693, 348.5], [117.728, -105.327, 353], [118.4, -105.962, 357.5], [119, -106.596, 362]] }, { id: "log_b", kind: "log", points: [[73.442, -158.763, 518], [68.76, -159.346, 522.25], [64.029, -159.929, 526.5], [59.261, -160.512, 530.75], [54.47, -161.095, 535], [49.672, -161.678, 539.25], [44.879, -162.261, 543.5], [40.106, -162.844, 547.75], [35.367, -163.427, 552]] }, { id: "log_c", kind: "log", points: [[-50.699, -204.495, 690], [-53.106, -205.526, 695.25], [-54.963, -206.557, 700.5], [-56.572, -207.588, 705.75], [-58.157, -208.619, 711], [-59.692, -209.65, 716.25], [-61.15, -210.68, 721.5], [-62.507, -211.711, 726.75], [-63.737, -212.742, 732]] }, { id: "log_d", kind: "log", points: [[-65.676, -550.95, 1908], [-62.164, -551.077, 1911.75], [-58.79, -551.205, 1915.5], [-55.584, -551.332, 1919.25], [-52.577, -551.46, 1923], [-49.799, -551.587, 1926.75], [-47.277, -551.714, 1930.5], [-44.832, -551.842, 1934.25], [-42.356, -551.969, 1938]] }, { id: "flume_0", kind: "steel", points: [[-7.327, -377.032, 1400], [-8.118, -378.907, 1404.385], [-8.481, -380.824, 1408.769], [-8.5, -382.754, 1413.154], [-8.5, -384.683, 1417.538], [-8.5, -386.612, 1421.923], [-8.5, -388.541, 1426.308], [-8.5, -390.47, 1430.692], [-8.5, -392.4, 1435.077], [-8.5, -394.329, 1439.462], [-8.5, -396.258, 1443.846], [-8.5, -398.187, 1448.231], [-8.5, -400.117, 1452.615], [-8.5, -402.046, 1457], [-8.5, -403.975, 1461.385], [-8.5, -405.904, 1465.769], [-8.5, -407.834, 1470.154], [-8.5, -409.763, 1474.538], [-8.5, -411.692, 1478.923], [-8.5, -413.621, 1483.308], [-8.5, -415.55, 1487.692], [-8.5, -417.48, 1492.077], [-8.5, -419.409, 1496.462], [-8.5, -421.338, 1500.846], [-8.5, -423.267, 1505.231], [-8.5, -425.197, 1509.615], [-8.5, -427.097, 1514], [-8.5, -428.771, 1518.385], [-8.5, -430.219, 1522.769], [-8.5, -431.481, 1527.154], [-8.5, -432.601, 1531.538], [-8.5, -433.621, 1535.923], [-8.5, -434.582, 1540.308], [-8.5, -435.526, 1544.692], [-8.5, -436.497, 1549.077], [-8.5, -437.536, 1553.462], [-8.5, -438.684, 1557.846], [-8.5, -439.923, 1562.231], [-8.5, -440.934, 1566.615], [-8.5, -441.684, 1571]] }, { id: "flume_1", kind: "steel", points: [[-1.527, -377.032, 1400], [-2.318, -378.907, 1404.385], [-2.681, -380.824, 1408.769], [-2.7, -382.754, 1413.154], [-2.7, -384.683, 1417.538], [-2.7, -386.612, 1421.923], [-2.7, -388.541, 1426.308], [-2.7, -390.47, 1430.692], [-2.7, -392.4, 1435.077], [-2.7, -394.329, 1439.462], [-2.7, -396.258, 1443.846], [-2.7, -398.187, 1448.231], [-2.7, -400.117, 1452.615], [-2.7, -402.046, 1457], [-2.7, -403.975, 1461.385], [-2.7, -405.904, 1465.769], [-2.7, -407.834, 1470.154], [-2.7, -409.763, 1474.538], [-2.7, -411.692, 1478.923], [-2.7, -413.621, 1483.308], [-2.7, -415.55, 1487.692], [-2.7, -417.48, 1492.077], [-2.7, -419.409, 1496.462], [-2.7, -421.338, 1500.846], [-2.7, -423.267, 1505.231], [-2.7, -425.197, 1509.615], [-2.7, -427.097, 1514], [-2.7, -428.771, 1518.385], [-2.7, -430.219, 1522.769], [-2.7, -431.481, 1527.154], [-2.7, -432.601, 1531.538], [-2.7, -433.621, 1535.923], [-2.7, -434.582, 1540.308], [-2.7, -435.526, 1544.692], [-2.7, -436.497, 1549.077], [-2.7, -437.536, 1553.462], [-2.7, -438.684, 1557.846], [-2.7, -439.923, 1562.231], [-2.7, -440.934, 1566.615], [-2.7, -441.694, 1571]] }, { id: "flume_2", kind: "steel", points: [[4.273, -377.032, 1400], [3.482, -378.907, 1404.385], [3.119, -380.824, 1408.769], [3.1, -382.754, 1413.154], [3.1, -384.683, 1417.538], [3.1, -386.612, 1421.923], [3.1, -388.541, 1426.308], [3.1, -390.47, 1430.692], [3.1, -392.4, 1435.077], [3.1, -394.329, 1439.462], [3.1, -396.258, 1443.846], [3.1, -398.187, 1448.231], [3.1, -400.117, 1452.615], [3.1, -402.046, 1457], [3.1, -403.975, 1461.385], [3.1, -405.904, 1465.769], [3.1, -407.834, 1470.154], [3.1, -409.763, 1474.538], [3.1, -411.692, 1478.923], [3.1, -413.621, 1483.308], [3.1, -415.55, 1487.692], [3.1, -417.48, 1492.077], [3.1, -419.409, 1496.462], [3.1, -421.338, 1500.846], [3.1, -423.267, 1505.231], [3.1, -425.197, 1509.615], [3.1, -427.097, 1514], [3.1, -428.771, 1518.385], [3.1, -430.219, 1522.769], [3.1, -431.481, 1527.154], [3.1, -432.601, 1531.538], [3.1, -433.621, 1535.923], [3.1, -434.582, 1540.308], [3.1, -435.526, 1544.692], [3.1, -436.497, 1549.077], [3.1, -437.536, 1553.462], [3.1, -438.684, 1557.846], [3.1, -439.923, 1562.231], [3.1, -440.934, 1566.615], [3.1, -441.69, 1571]] }, { id: "flume_3", kind: "steel", points: [[10.073, -377.032, 1400], [9.282, -378.907, 1404.385], [8.919, -380.824, 1408.769], [8.9, -382.754, 1413.154], [8.9, -384.683, 1417.538], [8.9, -386.612, 1421.923], [8.9, -388.541, 1426.308], [8.9, -390.47, 1430.692], [8.9, -392.4, 1435.077], [8.9, -394.329, 1439.462], [8.9, -396.258, 1443.846], [8.9, -398.187, 1448.231], [8.9, -400.117, 1452.615], [8.9, -402.046, 1457], [8.9, -403.975, 1461.385], [8.9, -405.904, 1465.769], [8.9, -407.834, 1470.154], [8.9, -409.763, 1474.538], [8.9, -411.692, 1478.923], [8.9, -413.621, 1483.308], [8.9, -415.55, 1487.692], [8.9, -417.48, 1492.077], [8.9, -419.409, 1496.462], [8.9, -421.338, 1500.846], [8.9, -423.267, 1505.231], [8.9, -425.197, 1509.615], [8.9, -427.097, 1514], [8.9, -428.771, 1518.385], [8.9, -430.219, 1522.769], [8.9, -431.481, 1527.154], [8.9, -432.601, 1531.538], [8.9, -433.621, 1535.923], [8.9, -434.582, 1540.308], [8.9, -435.526, 1544.692], [8.9, -436.497, 1549.077], [8.9, -437.536, 1553.462], [8.9, -438.684, 1557.846], [8.9, -439.923, 1562.231], [8.9, -440.934, 1566.615], [8.9, -441.737, 1571]] }, { id: "flume_4", kind: "steel", points: [[15.873, -377.032, 1400], [15.082, -378.907, 1404.385], [14.719, -380.824, 1408.769], [14.7, -382.754, 1413.154], [14.7, -384.683, 1417.538], [14.7, -386.612, 1421.923], [14.7, -388.541, 1426.308], [14.7, -390.47, 1430.692], [14.7, -392.4, 1435.077], [14.7, -394.329, 1439.462], [14.7, -396.258, 1443.846], [14.7, -398.187, 1448.231], [14.7, -400.117, 1452.615], [14.7, -402.046, 1457], [14.7, -403.975, 1461.385], [14.7, -405.904, 1465.769], [14.7, -407.834, 1470.154], [14.7, -409.763, 1474.538], [14.7, -411.692, 1478.923], [14.7, -413.621, 1483.308], [14.7, -415.55, 1487.692], [14.7, -417.48, 1492.077], [14.7, -419.409, 1496.462], [14.7, -421.338, 1500.846], [14.7, -423.267, 1505.231], [14.7, -425.197, 1509.615], [14.7, -427.097, 1514], [14.7, -428.771, 1518.385], [14.7, -430.219, 1522.769], [14.7, -431.481, 1527.154], [14.7, -432.601, 1531.538], [14.7, -433.621, 1535.923], [14.7, -434.582, 1540.308], [14.7, -435.526, 1544.692], [14.7, -436.497, 1549.077], [14.7, -437.536, 1553.462], [14.7, -438.684, 1557.846], [14.7, -439.923, 1562.231], [14.7, -440.934, 1566.615], [14.7, -441.684, 1571]] }, { id: "flume_5", kind: "steel", points: [[21.673, -377.032, 1400], [20.882, -378.907, 1404.385], [20.519, -380.824, 1408.769], [20.5, -382.754, 1413.154], [20.5, -384.683, 1417.538], [20.5, -386.612, 1421.923], [20.5, -388.541, 1426.308], [20.5, -390.47, 1430.692], [20.5, -392.4, 1435.077], [20.5, -394.329, 1439.462], [20.5, -396.258, 1443.846], [20.5, -398.187, 1448.231], [20.5, -400.117, 1452.615], [20.5, -402.046, 1457], [20.5, -403.975, 1461.385], [20.5, -405.904, 1465.769], [20.5, -407.834, 1470.154], [20.5, -409.763, 1474.538], [20.5, -411.692, 1478.923], [20.5, -413.621, 1483.308], [20.5, -415.55, 1487.692], [20.5, -417.48, 1492.077], [20.5, -419.409, 1496.462], [20.5, -421.338, 1500.846], [20.5, -423.267, 1505.231], [20.5, -425.197, 1509.615], [20.5, -427.097, 1514], [20.5, -428.771, 1518.385], [20.5, -430.219, 1522.769], [20.5, -431.481, 1527.154], [20.5, -432.601, 1531.538], [20.5, -433.621, 1535.923], [20.5, -434.582, 1540.308], [20.5, -435.526, 1544.692], [20.5, -436.497, 1549.077], [20.5, -437.536, 1553.462], [20.5, -438.684, 1557.846], [20.5, -439.923, 1562.231], [20.5, -440.934, 1566.615], [20.5, -441.684, 1571]] }, { id: "roof_a", kind: "ridge", points: [[89.577, -299.942, 1125], [89.577, -300.61, 1128.75], [89.577, -301.279, 1132.5], [89.577, -301.947, 1136.25], [89.577, -302.615, 1140], [89.577, -303.283, 1143.75], [89.577, -303.951, 1147.5], [89.577, -304.619, 1151.25], [89.577, -305.288, 1155]] }, { id: "roof_b", kind: "ridge", points: [[94.744, -309.785, 1167], [94.744, -310.386, 1170.25], [94.744, -310.987, 1173.5], [94.744, -311.588, 1176.75], [94.744, -312.189, 1180], [94.744, -312.79, 1183.25], [94.744, -313.391, 1186.5], [94.744, -313.992, 1189.75], [94.744, -314.593, 1193]] }, { id: "roof_c", kind: "ridge", points: [[86.908, -319.405, 1210], [86.908, -320.066, 1213.5], [86.908, -320.726, 1217], [86.908, -321.386, 1220.5], [86.908, -322.047, 1224], [86.908, -322.707, 1227.5], [86.908, -323.368, 1231], [86.908, -324.028, 1234.5], [86.908, -324.688, 1238]] }, { id: "roof_d", kind: "ridge", points: [[45.638, -336.443, 1281], [45.638, -337.066, 1284.25], [45.638, -337.689, 1287.5], [45.638, -338.313, 1290.75], [45.638, -338.936, 1294], [45.638, -339.559, 1297.25], [45.638, -340.183, 1300.5], [45.638, -340.806, 1303.75], [45.638, -341.429, 1307]] }], lips: [{ position: [1.844, -47.221, 192.3904640505539], side: -1 }, { position: [39.757, -62.188, 199.94002072498375], side: 1 }, { position: [61.723, -60, 216.30549087289998], side: -1 }, { position: [84.431, -59.931, 212.54762192357018], side: 1 }, { position: [83.985, -93.513, 309.087994532487], side: -1 }, { position: [115.678, -93.528, 315.3802338704247], side: 1 }, { position: [107.076, -113.827, 384.58679440571524], side: -1 }, { position: [134.624, -110.577, 381.03004536261386], side: 1 }, { position: [80.893, -145.944, 484.70454439727877], side: -1 }, { position: [113.196, -144.391, 487.0992324164774], side: 1 }, { position: [105.268, -151.199, 507.01564135493146], side: -1 }, { position: [130.126, -142.936, 508.3268311802263], side: 1 }, { position: [2.477, -166.765, 568.1011835648704], side: -1 }, { position: [71.73, -160.949, 575.098483953242], side: 1 }, { position: [-122.229, -176.585, 700.5371125680817], side: -1 }, { position: [-93.457, -184.03, 696.6649435092215], side: 1 }, { position: [11.44, -273.626, 995.2318331754263], side: -1 }, { position: [67.02, -268.914, 994.7077936415549], side: 1 }, { position: [68.493, -301.885, 1112.0847214773137], side: -1 }, { position: [98.072, -301.656, 1110.302868000586], side: 1 }, { position: [138.872, -317.072, 1193.9220736342263], side: -1 }, { position: [167.901, -307.281, 1193.4517378794947], side: 1 }, { position: [53.986, -327.913, 1258.8765868729145], side: -1 }, { position: [84.157, -331.463, 1258.565037902316], side: 1 }, { position: [-2.581, -357.644, 1351.06449251843], side: -1 }, { position: [63.527, -354.273, 1354.4440395764354], side: 1 }, { position: [-18, -442.451, 1573.0657362112952], side: -1 }, { position: [30, -442.547, 1574.4337287083806], side: 1 }, { position: [-63.466, -479.592, 1710.1137045641528], side: -1 }, { position: [-36.261, -485.084, 1712.9525564208884], side: 1 }, { position: [-143.394, -475.47, 1756.254975742859], side: -1 }, { position: [-114.917, -483.21, 1754.9127853736363], side: 1 }, { position: [-87.613, -515.408, 1811.7695603702691], side: -1 }, { position: [-57.772, -519.002, 1814.544189490649], side: 1 }, { position: [-49.409, -554.563, 1944.3769309387587], side: -1 }, { position: [-5.113, -552.704, 1945.0218586033816], side: 1 }, { position: [-29, -597.818, 2084.6], side: -1 }, { position: [1, -597.818, 2084.6], side: 1 }], sections: [{ name: "The Drop", start: 20, end: 118 }, { name: "Blue Gully", start: 118, end: 246 }, { name: "Red Fork", start: 246, end: 440 }, { name: "Broken Steps", start: 440, end: 596 }, { name: "Treetops", start: 596, end: 812 }, { name: "The Pipe", start: 812, end: 1010 }, { name: "Rooftops", start: 1010, end: 1370 }, { name: "Mill Chute", start: 1370, end: 1590 }, { name: "Frozen Falls", start: 1590, end: 1950 }, { name: "The Launch", start: 1950, end: 2500 }] };

  // ../Assets/Alpspace/Ride/pace.json
  var pace_default = { seconds: 115, z: [24, 29, 37, 48, 61, 80, 101, 126, 149, 172, 198, 224, 236, 250, 265, 282, 303, 327, 352, 377, 407, 423, 431, 437, 448, 463, 475, 486, 503, 519, 538, 557, 580, 604, 627, 645, 655, 669, 694, 716, 737, 760, 787, 816, 841, 869, 893, 915, 932, 950, 970, 987, 1e3, 1013, 1026, 1042, 1059, 1076, 1092, 1110, 1130, 1153, 1178, 1197, 1216, 1234, 1254, 1272, 1277, 1270, 1262, 1262, 1271, 1280, 1288, 1299, 1313, 1328, 1343, 1355, 1365, 1376, 1389, 1413, 1440, 1469, 1499, 1530, 1562, 1594, 1627, 1653, 1673, 1694, 1719, 1748, 1779, 1814, 1848, 1881, 1914, 1945, 1972, 2e3, 2035, 2071, 2100, 2128, 2155, 2183, 2211, 2238, 2266, 2314, 2369, 2420, 2420] };

  // src/tricks.ts
  var SPECIALS = [
    { name: "Yeti Roll", way: "up", spin: 0, flip: 720 / 1.3, seconds: 1.3, points: 3e3, unlock: 0, line: "Two front flips, hugging your knees" },
    { name: "Cowbell Spin", way: "right", spin: 1080 / 1.4, flip: 0, seconds: 1.4, points: 3500, unlock: 1e4, line: "Three flat turns, ding ding ding" },
    { name: "Fondue Flip", way: "down", spin: 360 / 1.4, flip: -720 / 1.4, seconds: 1.4, points: 4500, unlock: 4e4, line: "Two back flips, stirred once" },
    { name: "Cable Car", way: "left", spin: -720 / 1.5, flip: 360 / 1.5, seconds: 1.5, points: 5e3, unlock: 1e5, line: "Two turns hanging upside down" },
    { name: "Avalanche", way: "up", spin: 360 / 1.7, flip: 1080 / 1.7, seconds: 1.7, points: 7500, unlock: 22e4, line: "Three front flips and nobody can stop it" },
    { name: "Edelweiss", way: "right", spin: 1440 / 1.8, flip: 360 / 1.8, seconds: 1.8, points: 9e3, unlock: 4e5, line: "Four turns opening like a flower" },
    { name: "Alphorn", way: "down", spin: 720 / 1.9, flip: -1080 / 1.9, seconds: 1.9, points: 11e3, unlock: 7e5, line: "Three back flips you hear in the next valley" },
    { name: "Summit Storm", way: "left", spin: -1440 / 2.1, flip: 1080 / 2.1, seconds: 2.1, points: 15e3, unlock: 11e5, line: "Everything at once" }
  ];
  var unlocked = /* @__PURE__ */ __name((career) => SPECIALS.filter((s) => career >= s.unlock), "unlocked");
  var nextUnlock = /* @__PURE__ */ __name((career) => SPECIALS.find((s) => career < s.unlock), "nextUnlock");
  var specialFor = /* @__PURE__ */ __name((career, way) => unlocked(career).filter((s) => s.way === way).at(-1) ?? unlocked(career)[0], "specialFor");
  var GRABS = {
    board: { none: "Indy", up: "Nose Grab", right: "Mute", down: "Tail Grab", left: "Method" },
    skis: { none: "Safety", up: "Truck Driver", right: "Mute", down: "Tail Grab", left: "Japan" }
  };
  var grabName = /* @__PURE__ */ __name((gear, stick) => GRABS[gear][stick], "grabName");
  function reachedGrab(gear, x, z) {
    if (z > 0.42) return grabName(gear, "up");
    if (z < -0.42) return grabName(gear, "down");
    return x > 0 ? z > 0.05 ? grabName(gear, "right") : grabName(gear, "none") : grabName(gear, "left");
  }
  __name(reachedGrab, "reachedGrab");
  var TIMES = ["", "", "Double ", "Triple ", "Quad ", "Quint "];
  function airName(spin, flip, grabs, special, roll = 0) {
    const turns = Math.round(Math.abs(spin) / 180) * 180, flips = Math.min(5, Math.round(Math.abs(flip) / 360)), rolls = Math.min(5, Math.round(Math.abs(roll) / 360));
    const parts = [];
    if (special) parts.push(special);
    else if (flips && turns >= 360) parts.push(`${TIMES[flips]}${flip > 0 ? "Front " : ""}Cork ${turns}`);
    else {
      if (flips) parts.push(`${TIMES[flips]}${flip > 0 ? "Frontflip" : "Backflip"}`);
      if (turns) parts.push(`${turns}`);
    }
    if (!special && rolls) parts.push(`${TIMES[rolls]}Barrel Roll`);
    parts.push(...grabs);
    return parts.join(" + ");
  }
  __name(airName, "airName");
  function airPoints(spin, flip, air, grabbed, special, roll = 0) {
    const half = Math.round(Math.abs(spin) / 180), flips = Math.round(Math.abs(flip) / 360), rolls = Math.round(Math.abs(roll) / 360);
    if (!half && !flips && !rolls && !grabbed && !special) return air > 1.2 ? Math.round(air * 80 / 10) * 10 : 0;
    const base = special ? special.points : 120 * half * (1 + 0.12 * Math.max(0, half - 1)) + 450 * flips * (1 + 0.35 * Math.max(0, flips - 1)) + 500 * rolls * (1 + 0.35 * Math.max(0, rolls - 1));
    return Math.round((base + (grabbed > 0 ? 200 : 0) + 350 * Math.min(3, grabbed) + 60 * Math.min(6, air) ** 1.4) / 10) * 10;
  }
  __name(airPoints, "airPoints");
  var REPEAT = [1, 0.7, 0.45, 0.25];
  var QUALITY = ["CRASH", "SKETCHY", "CLEAN", "PERFECT"];
  var QUALITY_PAY = [0, 0.5, 1, 1.3];
  var COMBO_SECONDS = 4.5;
  var TOP_COMBO = 10;
  var WORD = "ALPSPACE";
  var _Scorer = class _Scorer {
    constructor() {
      __publicField(this, "score", 0);
      __publicField(this, "pot", 0);
      __publicField(this, "mult", 0);
      __publicField(this, "letters", 0);
      __publicField(this, "best", { name: "", points: 0 });
      __publicField(this, "longest", 0);
      __publicField(this, "kept", 0);
      // what the last crash left of its combo
      __publicField(this, "until", 0);
      __publicField(this, "seen", /* @__PURE__ */ new Map());
    }
    open(now) {
      return this.mult > 0 && now < this.until;
    }
    left(now) {
      return this.open(now) ? (this.until - now) / COMBO_SECONDS : 0;
    }
    // held open while in the air or on a rail, as a long jump must not end a combo
    hold(now) {
      if (this.mult) this.until = Math.max(this.until, now + 2);
    }
    add(name, points, quality, now, special) {
      const times = this.seen.get(name) ?? 0;
      this.seen.set(name, times + 1);
      const pay = Math.round(points * QUALITY_PAY[quality] * REPEAT[Math.min(times, 3)] / 10) * 10;
      this.mult = Math.min(TOP_COMBO, this.mult + 1);
      this.longest = Math.max(this.longest, this.mult);
      this.pot += pay;
      this.until = now + COMBO_SECONDS;
      if (pay > this.best.points) this.best = { name, points: pay };
      const landed = { name, points: pay, quality, mult: this.mult, boost: Math.min(0.3, 0.03 + pay / 1e4) * (quality === 3 ? 1.15 : 1) };
      if (special && this.letters < WORD.length) {
        landed.letter = WORD[this.letters++];
        landed.word = this.letters === WORD.length;
      }
      return landed;
    }
    air(spin, flip, air, quality, grabs, grabbed, now, special, roll = 0) {
      if (quality === 0) return this.crash();
      const points = airPoints(spin, flip, air, grabbed, special, roll);
      if (!points) return null;
      return this.add(airName(spin, flip, grabs, special?.name, roll) || (air > 3 ? "Huge Air" : "Big Air"), points, quality, now, Boolean(special));
    }
    rail(seconds, spin, now) {
      if (seconds < 0.35) return null;
      const side = Math.abs((spin % 180 + 180) % 180 - 90) < 45;
      const name = (side ? "Boardslide" : "50-50") + (seconds > 3 ? " Marathon" : "");
      return this.add(name, Math.round((150 + 420 * seconds) / 10) * 10, 2, now, false);
    }
    crash() {
      this.kept = this.pot;
      this.score += this.pot;
      this.pot = this.mult = 0;
      return "crash";
    }
    // points banked by a combo that has just ended, else 0
    settle(now, end = false) {
      if (!this.mult || !end && this.mult < TOP_COMBO && now < this.until) return 0;
      const won = this.pot * this.mult;
      this.score += won;
      this.pot = this.mult = 0;
      return won;
    }
  };
  __name(_Scorer, "Scorer");
  var Scorer = _Scorer;
  var MEDALS = ["", "BRONZE", "SILVER", "GOLD"];
  var RACE_MEDALS = [165, 135, 115];
  var TRICK_MEDALS = [2e4, 1e5, 25e4];
  var raceMedal = /* @__PURE__ */ __name((seconds) => seconds <= RACE_MEDALS[2] ? 3 : seconds <= RACE_MEDALS[1] ? 2 : seconds <= RACE_MEDALS[0] ? 1 : 0, "raceMedal");
  var trickMedal = /* @__PURE__ */ __name((score) => score >= TRICK_MEDALS[2] ? 3 : score >= TRICK_MEDALS[1] ? 2 : score >= TRICK_MEDALS[0] ? 1 : 0, "trickMedal");
  var DESIGNS = ["Glacier", "Yeti", "Phoenix", "Dragon"];
  var DESIGN_NEEDS = ["", "A bronze medal in Tricks", "Gold in Race and Tricks", "A bronze medal in Race"];
  var gearOpen = /* @__PURE__ */ __name((p, gear) => [true, trickMedal(p.trick) > 0, p.race > 0 && raceMedal(p.race) === 3 && trickMedal(p.trick) === 3, p.race > 0 && raceMedal(p.race) > 0][gear % 4], "gearOpen");
  var kindOf = /* @__PURE__ */ __name((gear) => gear > 3 ? "skis" : "board", "kindOf");
  function readProgress(raw) {
    const r = typeof raw === "object" && raw ? raw : {};
    const n = /* @__PURE__ */ __name((v, hi) => typeof v === "number" && Number.isFinite(v) && v > 0 ? Math.min(hi, v) : 0, "n");
    const bells = Array.isArray(r.bells) ? [...new Set(r.bells.filter((b) => Number.isInteger(b) && b >= 0 && b < 64))] : [];
    const p = { career: n(r.career, 1e9), race: n(r.race, 3600), trick: n(r.trick, 1e9), bells, gear: Math.floor(n(r.gear, 7)), learned: Array.isArray(r.learned) ? r.learned.filter((s) => typeof s === "string").slice(0, 16) : [] };
    if (!gearOpen(p, p.gear)) p.gear = 0;
    return p;
  }
  __name(readProgress, "readProgress");
  var clock = /* @__PURE__ */ __name((s) => `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, "0")}`, "clock");
  var big = /* @__PURE__ */ __name((n) => Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, " "), "big");

  // src/board.ts
  var ROWS = 5;
  var better = /* @__PURE__ */ __name((kind) => (a, b) => kind === "race" ? a.best - b.best : b.best - a.best, "better");
  function readEntries(raw) {
    if (!Array.isArray(raw)) return [];
    return raw.filter((e) => Boolean(e) && typeof e.uid === "string" && typeof e.name === "string" && Number.isFinite(e.best) && e.best > 0).slice(0, ROWS).map((e) => ({ uid: e.uid, name: e.name.replace(/[<>]/g, "").slice(0, 18), best: e.best }));
  }
  __name(readEntries, "readEntries");
  function merged(kind, list, mine) {
    const own = list.find((e) => e.uid === mine.uid);
    if (own && better(kind)(own, mine) <= 0) return null;
    const next = [...list.filter((e) => e.uid !== mine.uid), mine].sort(better(kind)).slice(0, ROWS);
    return next.some((e) => e.uid === mine.uid) ? next : null;
  }
  __name(merged, "merged");
  async function wireBoard(store, me, best, show) {
    const lists = { race: [], trick: [] };
    const draw = /* @__PURE__ */ __name(() => {
      const rows = /* @__PURE__ */ __name((kind, form) => lists[kind].length ? lists[kind].map((e, i) => `${i + 1}  ${e.name}  <color=#FFD640>${form(e.best)}</color>`).join("\n") : "Nobody yet. Be the first!", "rows");
      const lines = 2 + Math.max(1, lists.race.length) + Math.max(1, lists.trick.length);
      show(`<size=${Math.min(170, Math.floor(1200 / lines))}%><color=#FF5A4A>RACE</color>
${rows("race", clock)}
<color=#FFC21A>TRICKS</color>
${rows("trick", big)}</size>`);
    }, "draw");
    const offer = /* @__PURE__ */ __name((kind) => {
      const who = me(), score = best(kind);
      if (!who || !score) return;
      const next = merged(kind, lists[kind], { ...who, best: score });
      if (!next) return;
      lists[kind] = next;
      draw();
      void store.share(`alp.best.${kind}`, next, "Leaderboard");
    }, "offer");
    for (const kind of ["race", "trick"]) {
      lists[kind] = readEntries(await store.read(`alp.best.${kind}`, "Leaderboard"));
      store.watch(`alp.best.${kind}`, (raw) => {
        lists[kind] = readEntries(raw);
        draw();
        setTimeout(() => offer(kind), 1500 + Math.random() * 2500);
      });
      offer(kind);
    }
    draw();
    return { offer };
  }
  __name(wireBoard, "wireBoard");

  // src/run.ts
  var GATE_PENALTY = 2;
  var BELL_REACH = 4;
  var near = /* @__PURE__ */ __name((a, b, q) => {
    const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z };
    const l = d.x * d.x + d.y * d.y + d.z * d.z;
    const t = l ? Math.max(0, Math.min(1, ((q.x - a.x) * d.x + (q.y - a.y) * d.y + (q.z - a.z) * d.z) / l)) : 0;
    return Math.hypot(a.x + d.x * t - q.x, a.y + d.y * t - q.y, a.z + d.z * t - q.z);
  }, "near");
  var _Run = class _Run {
    constructor(course2, found = []) {
      __publicField(this, "gate", 0);
      __publicField(this, "missed", 0);
      __publicField(this, "done", false);
      __publicField(this, "last", null);
      __publicField(this, "bells");
      __publicField(this, "course");
      this.course = course2;
      this.bells = new Set(found);
    }
    // Positions come ten times a second, metres apart, so everything is judged along the line between two of them.
    move(at, carried = false) {
      const from = this.last, out = [];
      this.last = at;
      if (!from || this.done) return out;
      while (this.gate < this.course.gates.length) {
        const { position: g, half, yaw } = this.course.gates[this.gate];
        const s = Math.sin(yaw * Math.PI / 180), c = Math.cos(yaw * Math.PI / 180);
        const ahead = /* @__PURE__ */ __name((p) => (p.x - g.x) * s + (p.z - g.z) * c, "ahead");
        const a = ahead(from), b = ahead(at);
        if (b < 0) break;
        const t = a < 0 ? a / (a - b) : 0;
        const x = from.x + (at.x - from.x) * t - g.x, z = from.z + (at.z - from.z) * t - g.z;
        const hit = !carried && Math.abs(x * c - z * s) <= half + 0.6;
        if (!hit && !carried) this.missed++;
        out.push({ kind: "gate", index: this.gate++, hit, carried });
      }
      if (!carried) {
        for (const [index, b] of this.course.bells.entries())
          if (!this.bells.has(index) && near(from, at, b) < BELL_REACH) {
            this.bells.add(index);
            out.push({ kind: "bell", index });
          }
      }
      if (at.z >= this.course.finish) {
        this.done = true;
        out.push({ kind: "finish" });
      }
      return out;
    }
    // on bare ice? Judged by where the rider is, as the snow has no other way to say it
    onIce(at) {
      return (this.course.ice ?? []).some((patch) => patch.some(([z, x, half], i) => {
        const b = patch[i + 1];
        if (!b || at.z < z || at.z >= b[0]) return false;
        const t = (at.z - z) / (b[0] - z);
        return Math.abs(at.x - x - (b[1] - x) * t) < half;
      }));
    }
    // through the ground or out over the ridge: nothing down there leads back
    lost(at) {
      const { line } = this.course;
      const [x, y] = line.reduce((best, p) => Math.abs(p[2] - at.z) < Math.abs(best[2] - at.z) ? p : best, line[0]);
      return at.y < y - 70 || Math.abs(at.x - x) > 320 || at.z < -120;
    }
    // the race line a little further down, on snow that carries on: beside where the rider was, never back uphill.
    // Whoever needs it again right away (again: how often) is put past the spot, not in front of it once more.
    rescue(again = 0) {
      const z = this.last?.z ?? 0, { line } = this.course;
      for (let i = line.findIndex((p) => p[2] > z + 15 + 35 * Math.min(again, 3)); i >= 0 && i + 6 < line.length; i++) {
        const [x, y, at] = line[i], [x2, y2, to] = line[i + 6];
        if (y - y2 > 0 && y - y2 < (to - at) * 1.1) return { position: { x, y, z: at }, yaw: Math.atan2(x2 - x, to - at) * 180 / Math.PI };
      }
      return this.course.checkpoints.find((c) => c.position.z > z + 5) ?? this.course.checkpoints.at(-1);
    }
  };
  __name(_Run, "Run");
  var Run = _Run;

  // src/coach.ts
  var SKILLS = ["steer", "jump", "spin", "boost", "flip", "grab", "special"];
  var GAP = 13;
  var SHOWN = 4;
  var REACH = 45;
  function makeCoach(lips, w, learned, save) {
    const known = new Set(learned.filter((s) => SKILLS.includes(s))), shown = /* @__PURE__ */ new Map(), stick = w.stick.toLowerCase();
    let last = -99, begun = -1, cued = -1;
    const words = {
      steer: [`${w.stick.toUpperCase()}: STEER`, "Forward is faster, back brakes"],
      jump: [`HOLD ${w.jump.toUpperCase()} NOW`, "Let go at the edge"],
      spin: ["NEXT JUMP: SPIN", `In the air push the ${stick} sideways, then let go`],
      boost: [`${w.boost.toUpperCase()}: BOOST`, "Hold it to go faster"],
      flip: ["NEXT JUMP: FLIP", `In the air hold ${w.grip} and push the ${stick} back`],
      grab: ["NEXT JUMP: GRAB", `In the air hold ${w.grip} and leave the ${stick} alone`],
      special: ["NEXT JUMP: SPECIAL", `${w.grip} + ${w.boost} in the air`]
    };
    const learn = /* @__PURE__ */ __name((s) => {
      known.add(s);
      save([...known]);
    }, "learn");
    function edge(m) {
      const z = lips.filter((l) => l.z > m.at.z && Math.abs(l.x - m.at.x) < REACH).reduce((a, l) => Math.min(a, l.z), Infinity);
      return m.speed > 4 ? (z - m.at.z) / m.speed : Infinity;
    }
    __name(edge, "edge");
    return {
      tip(m) {
        if (begun < 0) begun = m.t;
        if (!m.grounded || m.t - begun < 1) return null;
        const to = edge(m);
        if (!known.has("jump") && known.has("steer") && m.crouched && to < 0.3 && m.t - cued > 2) {
          cued = m.t;
          return { line: "LET GO!", sub: "", seconds: 0.7 };
        }
        if (m.t - last < GAP) return null;
        const fits = /* @__PURE__ */ __name((s) => s === "steer" ? true : s === "boost" ? m.boost > 0.25 : s === "jump" ? to > 0.7 && to < 2 : to > 1 && to < 4 && (s !== "special" || m.boost >= 0.95), "fits");
        const next = SKILLS.filter((s) => !known.has(s)).slice(0, known.has("steer") ? 3 : 1).find(fits);
        if (!next) return null;
        last = m.t;
        const n = (shown.get(next) ?? 0) + 1;
        shown.set(next, n);
        if (n >= SHOWN) learn(next);
        return { line: words[next][0], sub: words[next][1], seconds: next === "jump" ? 1.8 : 3.2 };
      },
      // true when it was the first time, and a tip had asked for it
      did(s) {
        if (known.has(s)) return false;
        learn(s);
        return shown.has(s);
      },
      fresh() {
        begun = -1;
        last = -99;
      },
      done: /* @__PURE__ */ __name(() => SKILLS.every((s) => known.has(s)), "done")
    };
  }
  __name(makeCoach, "makeCoach");

  // src/heat.ts
  var GROUP = 6;
  var GATHER = 15e3;
  var FULL = 6e3;
  var QUICK = 3400;
  var SEATING = 5e3;
  var LONGEST = 45e3;
  var LOCK = 3e3;
  var SAY = 500;
  var SILENT = 6e3;
  var WAIT_FOR_LAST = 6e4;
  var CLEAR = 8;
  var TOLD = 8e3;
  var num = /* @__PURE__ */ __name((v, lo, hi, or) => typeof v === "number" && Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : or, "num");
  function readBeacon(m) {
    if (typeof m.id !== "string" || !m.id || m.id.length > 40 || m.mode !== 0 && m.mode !== 1 || !["gather", "ride", "done", "out"].includes(m.phase)) return null;
    const w = m.was, was = Array.isArray(w) && typeof w[0] === "string" && w[0].length <= 40 ? [w[0], num(w[1], 0, 3600, 0), num(w[2], 0, 1e9, 0)] : void 0;
    return { tag: "alp:heat", id: m.id, mode: m.mode, phase: m.phase, left: num(m.left, 0, LONGEST, GATHER), here: m.here === true, ready: m.ready === true, z: num(m.z, -200, 1e5, 0), time: num(m.time, 0, 3600, 0), score: num(m.score, 0, 1e9, 0), wins: num(m.wins, 0, 999, 0), was };
  }
  __name(readBeacon, "readBeacon");
  function standings(mode, riders) {
    const rank = /* @__PURE__ */ __name((r) => r.phase === "out" ? 2 : mode === 0 && r.phase !== "done" ? 1 : 0, "rank");
    return [...riders].sort((a, b) => rank(a) - rank(b) || (mode === 1 ? b.score - a.score : rank(a) === 0 ? a.time - b.time : b.z - a.z) || (a.uid < b.uid ? -1 : 1));
  }
  __name(standings, "standings");
  function makeHeats(w) {
    const heats = /* @__PURE__ */ new Map();
    let mine = null, goAt = 0, opened = 0, said = -1e9, wins = 0, was, passed = /* @__PURE__ */ new Map(), told = /* @__PURE__ */ new Map(), count = 0, alone = true, news = [];
    const heat = /* @__PURE__ */ __name((id, mode) => {
      let h = heats.get(id);
      if (!h) {
        h = { id, mode, riders: /* @__PURE__ */ new Map(), firstDone: 0, settled: false };
        heats.set(id, h);
      }
      return h;
    }, "heat");
    const own = /* @__PURE__ */ __name(() => mine?.riders.get(w.me()), "own");
    const waiting = /* @__PURE__ */ __name((h) => [...h.riders.values()].filter((r) => r.phase === "gather"), "waiting");
    const left = /* @__PURE__ */ __name(() => Math.max(0, goAt - w.now()), "left");
    const fresh = /* @__PURE__ */ __name((phase) => ({ uid: w.me(), name: "You", phase, here: false, ready: false, z: 0, time: 0, score: 0, wins, heard: w.now(), left: 0 }), "fresh");
    const leftOf = /* @__PURE__ */ __name((h) => Math.min(...waiting(h).map((r) => r.left - (w.now() - r.heard))), "leftOf");
    const open = /* @__PURE__ */ __name((mode) => [...heats.values()].filter((h) => h !== mine && h.mode === mode && h.riders.size < GROUP && ![...h.riders.values()].some((r) => r.phase === "ride" || r.phase === "done") && waiting(h).length && leftOf(h) > LOCK).sort((a, b) => leftOf(a) - leftOf(b) || (a.id < b.id ? -1 : 1))[0], "open");
    function speak(b) {
      const r = own();
      if (!mine || !r) return;
      said = w.now();
      w.say({ tag: "alp:heat", id: mine.id, mode: mine.mode, phase: r.phase, left: Math.round(left()), here: r.here, ready: r.ready, z: Math.round(r.z), time: r.time, score: r.score, wins, ...was ? { was } : {}, ...b });
    }
    __name(speak, "speak");
    function join(h, r, to) {
      mine?.riders.delete(w.me());
      mine = h;
      h.riders.set(w.me(), r);
      goAt = to;
      opened = w.now();
      passed = /* @__PURE__ */ new Map();
    }
    __name(join, "join");
    function enter(mode, friends) {
      leave(true);
      alone = friends <= 0;
      const h = open(mode);
      if (h) join(h, fresh("gather"), w.now() + leftOf(h));
      else join(heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? Date.now().toString(36)}.${count++}`, mode), fresh("gather"), w.now() + (friends > 0 ? GATHER : 0));
      speak();
    }
    __name(enter, "enter");
    function seated() {
      const r = own();
      if (!r || r.phase !== "gather") return;
      r.here = true;
      if (waiting(mine).length === 1 && (alone || left() < QUICK)) goAt = w.now() + QUICK;
      speak();
    }
    __name(seated, "seated");
    function ready() {
      const r = own();
      if (!r || r.phase !== "gather" || !r.here || r.ready) return;
      r.ready = true;
      speak();
    }
    __name(ready, "ready");
    function moved(z, score) {
      const r = own();
      if (r && r.phase === "ride") {
        r.z = z;
        r.score = score;
      }
    }
    __name(moved, "moved");
    function finish(time, score) {
      const r = own();
      if (!mine || !r) return;
      r.phase = "done";
      r.time = Math.round(time * 1e3) / 1e3;
      r.score = score;
      mine.firstDone || (mine.firstDone = w.now());
      was = [mine.id, r.time, score];
      speak();
    }
    __name(finish, "finish");
    function leave(quiet = false) {
      const r = own();
      if (!mine || !r) {
        mine = null;
        return;
      }
      if (r.phase !== "done") {
        r.phase = "out";
        speak();
      } else if (!quiet) speak();
      if (r.phase === "out") mine.riders.delete(w.me());
      mine = null;
    }
    __name(leave, "leave");
    function hear(uid, name, b) {
      if (uid === w.me()) return;
      const now = w.now();
      if (b.was) {
        const h2 = heats.get(b.was[0]), r2 = h2?.riders.get(uid);
        if (h2 && r2 && r2.phase !== "done") result(h2, r2, b.was[1], b.was[2]);
      }
      for (const h2 of heats.values()) {
        if (h2.id === b.id) continue;
        const r2 = h2.riders.get(uid);
        if (!r2 || r2.phase === "done" || r2.phase === "out") continue;
        if (r2.phase === "gather") h2.riders.delete(uid);
        else r2.phase = "out";
        if (h2 === mine) news.push({ kind: "gone", name: r2.name });
      }
      const h = heat(b.id, b.mode), old = h.riders.get(uid);
      if (old?.phase === "done") {
        old.heard = now;
        old.wins = b.wins;
        return;
      }
      if (b.phase === "out") {
        if (!old || old.phase === "out") return;
        if (old.phase === "gather") h.riders.delete(uid);
        else old.phase = "out";
        if (h === mine) news.push({ kind: "gone", name });
        return;
      }
      const r = { uid, name, phase: b.phase === "done" ? "ride" : b.phase, here: b.here, ready: b.ready, z: b.z, time: 0, score: b.score, wins: b.wins, heard: now, left: b.left };
      h.riders.set(uid, r);
      if (h === mine && !old) news.push({ kind: "joined", name });
      if (b.phase === "done") result(h, r, b.time, b.score);
      if (h === mine) follow(r);
      else merge(h);
    }
    __name(hear, "hear");
    function result(h, r, time, score) {
      r.phase = "done";
      r.time = time;
      r.score = score;
      h.firstDone || (h.firstDone = w.now());
      if (h === mine) news.push({ kind: "finished", name: r.name, time, score });
    }
    __name(result, "result");
    const lead = /* @__PURE__ */ __name(() => waiting(mine).map((r) => r.uid).sort()[0], "lead");
    function follow(r) {
      const me = own();
      if (!me || me.phase !== "gather") return;
      if (r.phase === "ride") {
        if (me.here) goAt = Math.min(goAt, w.now());
        else enter(mine.mode, 1);
        return;
      }
      if (r.uid === lead() && Math.abs(w.now() + r.left - goAt) > 200) goAt = w.now() + r.left;
    }
    __name(follow, "follow");
    function merge(h) {
      const me = own();
      if (!mine || !me || me.phase !== "gather" || h.mode !== mine.mode || h.id > mine.id || left() < LOCK) return;
      if (!waiting(h).length || [...h.riders.values()].some((r) => r.phase !== "gather") || leftOf(h) < LOCK || h.riders.size + waiting(mine).length > GROUP) return;
      join(h, me, w.now() + leftOf(h));
      speak();
    }
    __name(merge, "merge");
    function tick() {
      const now = w.now();
      for (const h of heats.values()) {
        for (const r of h.riders.values()) if (r.uid !== w.me() && r.phase !== "done" && r.phase !== "out" && now - r.heard > SILENT) {
          if (r.phase === "gather") h.riders.delete(r.uid);
          else r.phase = "out";
          if (h === mine) news.push({ kind: "gone", name: r.name });
        }
        settle(h, now);
        if (h !== mine && (!h.riders.size || [...h.riders.values()].every((r) => now - r.heard > WAIT_FOR_LAST * 2))) heats.delete(h.id);
      }
      const me = own();
      if (mine && me) {
        me.heard = now;
        me.wins = wins;
        if (me.phase === "gather") {
          const all = waiting(mine), ids = all.map((r) => r.uid).sort();
          if (ids.indexOf(w.me()) >= GROUP) {
            mine.riders.delete(w.me());
            const h = heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? now.toString(36)}.${count++}`, mine.mode);
            mine = null;
            join(h, me, now + GATHER);
            speak();
          } else if (ids[0] === w.me() && left() > LOCK || !me.here) {
            const coming = all.some((r) => !r.here);
            if (ids[0] === w.me()) {
              const to = goAt;
              if (coming) {
                if (now - opened < LONGEST) goAt = Math.max(goAt, now + SEATING);
              } else if (all.every((r) => r.ready)) goAt = Math.min(goAt, now + QUICK);
              else if (all.length === GROUP) goAt = Math.min(goAt, now + FULL);
              if (Math.abs(goAt - to) > 1e3) speak();
            }
          }
          if (me.here && now >= goAt && own()?.phase === "gather") {
            me.phase = "ride";
            me.time = 0;
            news.push({ kind: "go" });
            speak();
          }
        } else if (me.phase === "ride") for (const r of mine.riders.values()) {
          if (r === me || r.phase !== "ride") continue;
          const gap = mine.mode === 0 ? me.z - r.z : 0, was2 = passed.get(r.uid);
          if (Math.abs(gap) < CLEAR) continue;
          if (was2 !== void 0 && was2 !== gap > 0 && now - (told.get(r.uid) ?? -1e9) > TOLD) {
            told.set(r.uid, now);
            news.push({ kind: gap > 0 ? "ahead" : "behind", name: r.name });
          }
          passed.set(r.uid, gap > 0);
        }
        if (now - said >= SAY) speak();
      }
      const out = news;
      news = [];
      return out;
    }
    __name(tick, "tick");
    function settle(h, now) {
      if (h.settled || !h.firstDone) return;
      const all = [...h.riders.values()];
      if (all.some((r) => r.phase === "ride" || r.phase === "gather") && now - h.firstDone < WAIT_FOR_LAST) return;
      h.settled = true;
      const order = standings(h.mode, all.filter((r) => r.phase === "done")), place2 = order.findIndex((r) => r.uid === w.me());
      if (place2 < 0 || order.length < 2) return;
      if (place2 === 0) wins++;
      news.push({ kind: "final", place: place2 + 1, of: order.length, winner: order[0].name, mode: h.mode });
    }
    __name(settle, "settle");
    return {
      enter,
      seated,
      ready,
      moved,
      finish,
      leave,
      hear,
      tick,
      left,
      on: /* @__PURE__ */ __name(() => mine !== null, "on"),
      wins: /* @__PURE__ */ __name(() => wins, "wins"),
      // everyone in my group, best first; while waiting, everyone who has come
      group: /* @__PURE__ */ __name(() => !mine ? [] : own()?.phase === "gather" ? waiting(mine).sort((a, b) => a.uid < b.uid ? -1 : 1) : standings(mine.mode, mine.riders.values()), "group"),
      place() {
        const all = this.group();
        return { place: all.findIndex((r) => r.uid === w.me()) + 1, of: all.length };
      },
      // how far down the hill the first rider is in front of me
      behind() {
        const me = own();
        if (!mine || !me || me.phase !== "ride") return 0;
        return Math.max(0, ...[...mine.riders.values()].filter((r) => r.phase === "ride").map((r) => r.z - me.z));
      },
      // groups still waiting that someone in the hut could join
      calling: /* @__PURE__ */ __name(() => [0, 1].flatMap((mode) => {
        const h = open(mode);
        return h ? [{ mode, riders: waiting(h).length, left: leftOf(h), name: waiting(h)[0].name }] : [];
      }), "calling")
    };
  }
  __name(makeHeats, "makeHeats");

  // src/hud.ts
  var small = /* @__PURE__ */ __name((text) => `  <size=65%><color=#FFD640>${text}</color></size>`, "small");
  function makeHud(world, special = "grip + trigger") {
    let until = 0, weight = 0, base = ["", ""];
    const clear = /* @__PURE__ */ __name(() => {
      world.say("HudTrick", base[0]);
      world.say("HudSub", base[1]);
      weight = 0;
    }, "clear");
    return {
      pop(line, sub, seconds, importance = 1, now = performance.now()) {
        if (now < until && importance < weight) return;
        world.say("HudTrick", line);
        world.say("HudSub", sub);
        until = now + seconds * 1e3;
        weight = importance;
      },
      rest(line, sub) {
        base = [line, sub];
        if (!weight) clear();
      },
      // what is there whenever nothing else is, like the result of a run
      hold(line, sub) {
        world.say("HudTrick", line);
        world.say("HudSub", sub);
        until = 0;
        weight = 9;
      },
      // stays until the next pop, wipe or free()
      free() {
        if (weight === 9) clear();
      },
      // only a held line
      tick(now = performance.now()) {
        if (weight && weight < 9 && now > until) clear();
      },
      top(text, extra = "") {
        world.say("HudTop", text + (extra ? small(extra) : ""));
      },
      time(s, extra = "") {
        this.top(clock(Math.max(0, s)).slice(0, -1), extra);
      },
      count(text) {
        world.say("HudCount", text);
      },
      boost(ready) {
        world.say("HudBoost", ready ? `<color=#FFD640>SPECIAL READY</color>  ${special} in the air` : "BOOST");
      },
      wipe() {
        base = ["", ""];
        clear();
        until = 0;
        for (const n of ["HudTop", "HudCount"]) world.say(n, "");
        this.boost(false);
      }
    };
  }
  __name(makeHud, "makeHud");

  // src/scene.ts
  var HUB = { x: 0, y: 560, z: -1250 };
  var HAND = { LEFT: 0, RIGHT: 1 };
  var SOUND = { land: 0, crash: 1, jump: 2, boost: 3, trick1: 4, trick2: 5, trick3: 6, special: 7, unlock: 8, medal: 9, beep: 10, go: 11, gate: 12, miss: 13, click: 14, cowbell: 15 };
  async function readScene(scene) {
    await scene.WaitForUnityLoaded();
    const all = /* @__PURE__ */ new Map();
    for (const o of Object.values(scene.objects ?? {})) if (o?.name?.startsWith("AL_")) all.set(o.name.slice(3), o);
    const get = /* @__PURE__ */ __name((name) => {
      const o = all.get(name);
      if (!o) throw new Error(`the scene has no AL_${name}`);
      return o;
    }, "get");
    const types = BS.CT;
    const part = /* @__PURE__ */ __name((name, type) => get(name).GetComponent(types[type]), "part");
    const said = /* @__PURE__ */ new Map();
    const sounds = part("Sounds", "AudioSource");
    const vec = /* @__PURE__ */ __name((p) => new BS.Vector3(p.x, p.y, p.z), "vec");
    return {
      get,
      has: /* @__PURE__ */ __name((name) => all.has(name), "has"),
      say(name, text) {
        if (said.get(name) === text) return;
        said.set(name, text);
        const words = all.has(name) ? part(name, "Text") : null;
        if (words) words.text = text;
      },
      sound(which) {
        sounds?.PlayOneShot(SOUND[which]);
      },
      show(name, on) {
        void all.get(name)?.SetActive(on);
      },
      async place(name, at, yaw) {
        const o = get(name), h = yaw * Math.PI / 360;
        await o.SetPosition(vec({ x: at.x + HUB.x, y: at.y + HUB.y, z: at.z + HUB.z }));
        await o.SetRotation(new BS.Quaternion(0, Math.sin(h), 0, Math.cos(h)));
      },
      teleport: /* @__PURE__ */ __name((at, yaw) => scene.TeleportTo(vec({ x: at.x + HUB.x, y: at.y + HUB.y, z: at.z + HUB.z }), yaw, true), "teleport"),
      async pinHands() {
        for (const h of ["HandL", "HandR"]) await part(h, "AttachedObject")?.Attach("me");
      },
      music(volume) {
        const m = part("Music", "AudioSource");
        if (m) m.volume = volume;
      },
      buzz(amp, seconds, hand) {
        for (const h of hand === void 0 ? [HAND.LEFT, HAND.RIGHT] : [hand]) void scene.SendHapticImpulse?.(amp, seconds, h);
      }
    };
  }
  __name(readScene, "readScene");

  // src/words.ts
  var CONTROLLER = { stick: "Stick", jump: "A", boost: "Trigger", grip: "Grip", leave: "B" };
  var KEYS = { stick: "Arrow keys", jump: "Enter", boost: "F", grip: "G", leave: "Backspace" };
  var hints = /* @__PURE__ */ __name((w) => [
    [`${w.stick}: turn, tuck and brake`, `Tap ${w.jump}: small jump    Hold ${w.jump}, let go: big jump`],
    [`In the air: ${w.stick.toLowerCase()} sideways to spin`, `Hold ${w.grip} as well: flips and rolls`],
    [`Let go of the ${w.stick.toLowerCase()} and you land straight`, `${w.grip} alone grabs the board`],
    [`Tricks fill your boost. ${w.boost} burns it`, `Full boost: ${w.grip} + ${w.boost} in the air = special`]
  ], "hints");
  var tips = /* @__PURE__ */ __name((w) => [
    `Hold ${w.jump}, let go: the longer, the higher`,
    `In the air the ${w.stick.toLowerCase()} spins you`,
    `Hold ${w.grip} and push the ${w.stick.toLowerCase()} for flips and rolls`,
    `Let go of the ${w.stick.toLowerCase()} and you land straight`,
    `${w.grip} alone grabs the board`,
    `Tricks fill your boost. ${w.boost} burns it`,
    `Full boost: ${w.grip} and ${w.boost} in the air`,
    `Hold ${w.leave} to start a run over`,
    "Up to six friends race each other",
    "Behind the others your boost fills faster",
    "Cowbells hide all over the mountain",
    "Sitting down or one-handed, everything works"
  ], "tips");

  // src/game.ts
  var MODE_NAMES = ["RACE", "TRICKS", "FREERIDE"];
  var LOOK = { tint: { r: 0.86, g: 0.92, b: 1 }, glow: { r: 1, g: 1, b: 1 } };
  var BLINK = { closeMs: 150, holdMs: 40, openMs: 480 };
  var CARRY = { closeMs: 420, holdMs: 420, openMs: 620 };
  var GATE_X = [-6, 0, 6];
  var HUT_GONE = 150;
  var SAVE = "alpspace.progress.v1";
  var ALONE = 3400;
  var WIN_BONUS = 5e3;
  var LEAVE_TWICE = 2600;
  var HOLD_OVER = 900;
  var wait = /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "wait");
  var stickOf = /* @__PURE__ */ __name((x, y) => Math.max(Math.abs(x), Math.abs(y)) < 0.4 ? "none" : Math.abs(x) > Math.abs(y) ? x > 0 ? "right" : "left" : y > 0 ? "up" : "down", "stickOf");
  function makeGame(w) {
    const { world, course: course2, mounts } = w;
    const HINTS = hints(w.words), hud = makeHud(world, `${w.words.grip} + ${w.words.boost}`);
    const progress = readProgress(w.storage.read(SAVE));
    let phase = "hut", mode = 0, slot = -1, busy = false, switching = false;
    let run = new Run(course2), scorer = new Scorer(), startAt = 0, goAt = 0, countShown = -1, hint = 0, doneAt = 0;
    let boost = 0, st = 0, speed = 0, launched = 0, carried = false, icy = false;
    let stick = { x: 0, y: 0 }, held = null;
    let grabs = [], grabAt = 0, grabbed = 0, grabHand = -1, asked = null;
    let rolled = 0, leaned = "none", stillAt = 0;
    const grips = /* @__PURE__ */ new Set();
    let special = null;
    let railTurn = 0, exitAt = -1e9, exitSince = 0, lent = 0, invited = "", steered = 0, shown = 0, far2 = { z: 0, at: 0 };
    const now = /* @__PURE__ */ __name(() => performance.now(), "now");
    const secs = /* @__PURE__ */ __name(() => now() / 1e3, "secs");
    const save = /* @__PURE__ */ __name(() => w.storage.write(SAVE, progress), "save");
    const heats = makeHeats({ me: w.me, now, say: /* @__PURE__ */ __name((b) => w.shout(b), "say") });
    const coach = makeCoach(course2.lips ?? [], w.words, progress.learned, (all) => {
      progress.learned = all;
      save();
    });
    const did = /* @__PURE__ */ __name((skill) => {
      if (phase === "ride" && mode !== 1 && coach.did(skill)) hud.pop("GOT IT!", "", 1, 2);
      else if (phase === "ride") coach.did(skill);
    }, "did");
    const toRide = /* @__PURE__ */ __name((message, value) => w.tell(`Ride${slot}:${message}`, value), "toRide");
    function hut() {
      for (let g = 0; g < 8; g++) {
        const open = gearOpen(progress, g);
        world.say(`GearName${g}`, progress.gear === g ? `<color=#FFD640>${DESIGNS[g % 4]}
YOURS</color>` : open ? DESIGNS[g % 4] : `<color=#FFFFFF77>${DESIGNS[g % 4]}
LOCKED</color>`);
      }
      const r = raceMedal(progress.race || 1e9), t = trickMedal(progress.trick);
      world.say("ModeInfo0", progress.race ? `Best ${clock(progress.race)}  ${MEDALS[r]}` : `Bronze: ${clock(RACE_MEDALS[0]).slice(0, -3)}`);
      world.say("ModeInfo1", progress.trick ? `Best ${big(progress.trick)}  ${MEDALS[t]}` : `Bronze: ${big(TRICK_MEDALS[0])}`);
      world.say("ModeInfo2", `Cowbells ${progress.bells.length} / ${course2.bells.length}`);
      const next = nextUnlock(progress.career);
      world.say("Specials", "<size=128%>" + SPECIALS.map((s) => progress.career >= s.unlock ? `<color=#FFD640>${s.name}</color>  ${s.way}` : `<color=#FFFFFF66>${s.name}  ${big(s.unlock)}</color>`).join("\n") + `
<size=80%>Career ${big(progress.career)}${next ? "" : "  ALL YOURS"}</size></size>`);
      world.say("Welcome", "<b>Pick a board or skis on the right</b>\nthen walk through a gate outside");
    }
    __name(hut, "hut");
    function pickGear(g) {
      if (!gearOpen(progress, g)) {
        world.sound("miss");
        world.say(`GearName${g}`, `<color=#FF9A7A>${DESIGN_NEEDS[g % 4]}</color>`);
        setTimeout(hut, 2600);
        return;
      }
      progress.gear = g;
      save();
      world.sound("click");
      hut();
    }
    __name(pickGear, "pickGear");
    function freeSlot(gate, tried) {
      const off = /* @__PURE__ */ __name((i) => Math.abs((i - (w.slots - 1) / 2) * 2 - GATE_X[gate]), "off");
      const free = Array.from({ length: w.slots }, (_, i) => i).filter((i) => mounts.view(i).rider === null && !tried?.has(i)).sort((a, b) => off(a) - off(b));
      return free.length ? free[(gate === 2 ? 0 : w.turn()) % free.length] : -1;
    }
    __name(freeSlot, "freeSlot");
    const carry = /* @__PURE__ */ __name((how, move) => {
      Object.assign(w.veilTiming, how);
      return w.veil.carry(LOOK, move);
    }, "carry");
    async function ready() {
      const s = w.settings();
      await toRide("home", 1);
      await toRide("comfort", s.steady ? 1 : 0);
      await toRide("body", s.body ? 1 : 0);
      await toRide("hold", 1);
      await toRide("gear", progress.gear);
      w.setGear(slot, progress.gear);
      await wait(300);
    }
    __name(ready, "ready");
    async function board() {
      mounts.ride(slot);
      for (let i = 0; i < 70 && mounts.riding() !== slot; i++) {
        const v = mounts.view(slot);
        if (v.rider !== null && !v.mine) return false;
        await wait(100);
      }
      return mounts.riding() === slot;
    }
    __name(board, "board");
    async function start(next) {
      if (busy || phase !== "hut") return;
      if (freeSlot(next) < 0) {
        world.sound("miss");
        world.say("Welcome", "All eight boards are out.\nOne is back in a minute.");
        return;
      }
      busy = true;
      mode = next;
      phase = "boarding";
      world.sound("click");
      if (mode !== 2) heats.enter(mode, w.idle());
      const here = w.maps.slope.ready();
      if (!await w.travel.to("slope")) {
        heats.leave();
        phase = "hut";
        await w.travel.home();
        busy = false;
        world.say("Welcome", "The slope did not arrive.\nPlease try the gate again.");
        return;
      }
      const on = await seat(here ? BLINK : CARRY);
      w.travel.out();
      if (!on) await ashore();
      busy = false;
    }
    __name(start, "start");
    async function seat(how, before) {
      const tried = /* @__PURE__ */ new Set();
      let on = false;
      slot = freeSlot(mode);
      if (slot >= 0 && !before) await ready();
      await carry(how, async () => {
        if (before) {
          await before();
          slot = freeSlot(mode);
          if (slot >= 0) await ready();
        }
        for (let i = 0; i < 5 && slot >= 0 && !on; i++) {
          on = await board();
          if (on) break;
          tried.add(slot);
          slot = freeSlot(mode, tried);
          if (slot >= 0) await ready();
        }
        if (on) line();
      });
      return on;
    }
    __name(seat, "seat");
    async function ashore() {
      heats.leave();
      phase = "hut";
      slot = -1;
      hud.wipe();
      world.show("Hud", false);
      await w.travel.home();
      hut();
      world.say("Welcome", "All boards were taken.\nTry the gate again.");
    }
    __name(ashore, "ashore");
    function line() {
      run = new Run(course2, progress.bells);
      scorer = new Scorer();
      st = 1;
      launched = 0;
      special = null;
      carried = false;
      rolled = 0;
      leaned = "none";
      if (icy) {
        icy = false;
        void toRide("ice", 0);
      }
      void toRide("boost", -1);
      void toRide("boost", 0.15);
      grabs = [];
      grabbed = 0;
      grabHand = -1;
      countShown = -1;
      phase = "count";
      hud.wipe();
      world.show("HudMeter", true);
      world.show("Hud", true);
      if (mode === 1) hud.top("0");
      for (let i = 0; i < course2.bells.length; i++) world.show(`Bell${i}`, !progress.bells.includes(i));
      world.show("Next", mode === 0);
      if (mode === 0) nextGate();
      void w.tell("Pace:go", mode === 0 ? 1 : 0);
      goAt = now() + ALONE;
      if (mode !== 2) heats.seated();
      hint = (hint + 1) % HINTS.length;
      lent = 0;
      exitSince = 0;
      coach.fresh();
      hud.pop(MODE_NAMES[mode], HINTS[hint][0], 2.4, 2);
      setTimeout(() => {
        if (phase === "count" && heats.group().length < 2) hud.pop(HINTS[hint][0], HINTS[hint][1], 4, 2);
      }, 1800);
    }
    __name(line, "line");
    const names = /* @__PURE__ */ __name((all) => {
      const f = all.filter((r) => r.uid !== w.me()).map((r) => r.name);
      return f.length > 2 ? `${f.slice(0, 2).join(", ")} and ${f.length - 2} more` : f.join(" and ");
    }, "names");
    function waiting(ms) {
      const all = heats.group(), me = all.find((r) => r.uid === w.me());
      if (!me || all.length < 2 && ms < ALONE + 200) return;
      const late = all.filter((r) => !r.here), set = all.filter((r) => r.ready).length;
      hud.top(`${MODE_NAMES[mode]}  ${all.length} of ${GROUP}`);
      hud.hold(all.length < 2 ? "WAITING FOR FRIENDS" : `WITH ${names(all).toUpperCase()}`, late.length ? `${names(late)} ${late.length > 1 ? "are" : "is"} on the way` : me.ready ? all.length > 1 ? `Ready: ${set} of ${all.length}` : "" : `${w.words.jump}: ${all.length > 1 ? "I am ready" : "start now"}`);
    }
    __name(waiting, "waiting");
    function nextGate() {
      const g = course2.gates[run.gate];
      if (g) void world.place("Next", g.position, g.yaw);
      else world.show("Next", false);
    }
    __name(nextGate, "nextGate");
    function go() {
      if (mode !== 2) {
        hud.free();
        if (mode === 0) hud.top("");
        else hud.top("0");
      }
      phase = "ride";
      startAt = now();
      far2 = { z: 0, at: secs() };
      void toRide("hold", 0);
      world.sound("go");
      hud.count("GO!");
      setTimeout(() => hud.count(""), 900);
      world.buzz(0.7, 0.15);
      if (mode === 0) void w.tell("Pace:go", 2);
    }
    __name(go, "go");
    function unlocks(before, gearBefore) {
      const news = [...unlocked(progress.career).filter((s) => s.unlock > before).map((s) => `New special: ${s.name}`), ...[0, 1, 2, 3].filter((g) => !gearBefore[g] && gearOpen(progress, g)).map((g) => `New board and skis: ${DESIGNS[g]}`)];
      if (news.length) setTimeout(() => {
        world.sound("unlock");
        const text = news.slice(0, 2);
        if (phase !== "hut") {
          hud.pop("UNLOCKED", text.join("    "), 6, 5);
          return;
        }
        world.say("Welcome", `<color=#FFD640><b>UNLOCKED</b></color>
${text.join("\n")}`);
        setTimeout(() => {
          if (phase === "hut") hut();
        }, 7e3);
      }, 3200);
    }
    __name(unlocks, "unlocks");
    const openNow = /* @__PURE__ */ __name(() => [0, 1, 2, 3].map((g) => gearOpen(progress, g)), "openNow");
    function finish() {
      phase = "done";
      doneAt = now();
      void w.maps.hut.load();
      void toRide("hold", 1);
      void toRide("spspin", 0);
      void toRide("spflip", 0);
      special = null;
      const before = progress.career, gear = openNow(), seconds = (now() - startAt) / 1e3 + run.missed * GATE_PENALTY;
      scorer.settle(secs(), true);
      progress.career += scorer.score;
      let medal = 0, line2 = "", sub = "";
      if (mode === 0) {
        medal = raceMedal(seconds);
        const record = !progress.race || seconds < progress.race;
        if (record) progress.race = seconds;
        hud.top(clock(seconds));
        line2 = medal ? `${MEDALS[medal]} MEDAL` : "FINISH";
        sub = `${clock(seconds)}${run.missed ? `  (${run.missed} missed, +${run.missed * GATE_PENALTY} s)` : ""}${record ? "  NEW BEST" : ""}`;
        if (medal < 3) sub += `    ${(seconds - RACE_MEDALS[medal]).toFixed(1)} s to ${MEDALS[medal + 1]}`;
        w.ranked("race");
      } else if (mode === 1) {
        medal = trickMedal(scorer.score);
        const record = scorer.score > progress.trick;
        if (record) progress.trick = scorer.score;
        line2 = medal ? `${MEDALS[medal]} MEDAL` : big(scorer.score);
        sub = `${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}${scorer.best.points ? `    Best: ${scorer.best.name}` : ""}`;
        if (medal < 3) sub += `    ${big(TRICK_MEDALS[medal] - scorer.score)} to ${MEDALS[medal + 1]}`;
        w.ranked("trick");
      } else {
        line2 = "DOWN THE MOUNTAIN";
        sub = `Cowbells ${progress.bells.length} / ${course2.bells.length}    ${big(scorer.score)} trick points`;
      }
      save();
      hut();
      world.sound(medal ? "medal" : "go");
      if (mode === 1) hud.top(big(scorer.score));
      hud.pop(line2, sub, 3, 4);
      hud.rest(line2, sub);
      if (mode !== 2) heats.finish(seconds, scorer.score);
      results();
      world.buzz(0.6, 0.3);
      unlocks(before, gear);
    }
    __name(finish, "finish");
    function bank() {
      const before = progress.career, gear = openNow();
      scorer.settle(secs(), true);
      progress.career += scorer.score;
      save();
      unlocks(before, gear);
    }
    __name(bank, "bank");
    async function again() {
      if (busy) return;
      busy = true;
      switching = true;
      exitSince = 0;
      if (phase === "ride") {
        bank();
        world.show("Next", false);
        void w.tell("Pace:go", 0);
      }
      if (mode !== 2) {
        const mates = heats.group().filter((r) => r.uid !== w.me() && r.phase !== "out").length;
        heats.enter(mode, Math.max(w.idle(), mates));
      }
      const off = /* @__PURE__ */ __name(async () => {
        mounts.dismount();
        phase = "boarding";
        for (let i = 0; i < 40 && slot >= 0 && mounts.view(slot).mine; i++) await wait(100);
      }, "off");
      await w.travel.to("hut", async () => {
        world.show("Hud", false);
        await off();
      }, "BACK TO THE TOP");
      const on = await seat(CARRY, async () => {
        if (phase !== "boarding") await off();
      });
      w.travel.out();
      if (!on) await ashore();
      switching = false;
      busy = false;
    }
    __name(again, "again");
    async function left() {
      if (switching || phase === "hut" || phase === "boarding") return;
      if (phase === "ride") bank();
      heats.leave();
      phase = "hut";
      busy = true;
      const was = slot;
      hud.wipe();
      void w.tell("Pace:go", 0);
      world.show("Next", false);
      await w.travel.home(void 0, async () => {
        world.show("Hud", false);
        void w.tell(`Ride${was}:home`, 1);
      });
      slot = -1;
      busy = false;
      hut();
    }
    __name(left, "left");
    const TH = ["", "1st", "2nd", "3rd", "4th", "5th", "6th"];
    function results() {
      const all = mode === 2 ? [] : heats.group(), call = mode === 2 ? void 0 : heats.calling().find((c) => c.mode === mode);
      const keys = `${call ? `<color=#FFD640>${call.name} goes again! ${w.words.jump}: join  ${Math.ceil(call.left / 1e3)}</color>` : `${w.words.jump}: again`}    ${w.words.leave}: hut`;
      if (call && !invited) world.sound("beep");
      invited = call ? "again" : "";
      const row = /* @__PURE__ */ __name((r, i) => `${r.uid === w.me() ? "<color=#FFD640>" : ""}${r.phase === "done" ? i + 1 : "-"}  ${r.name}  ${r.phase === "done" ? mode === 0 ? clock(r.time) : big(r.score) : r.phase === "out" ? "left" : "riding"}${r.wins ? `  ${r.wins} ${r.wins > 1 ? "wins" : "win"}` : ""}${r.uid === w.me() ? "</color>" : ""}`, "row");
      if (all.length > 1) {
        hud.top("");
        world.say("HudBoost", "");
        world.show("HudMeter", false);
      }
      hud.count(`<size=${[30, 30, 24, 22, 21, 20, 19][all.length] ?? 19}%>${all.length > 1 ? `

${all.map(row).join("\n")}
` : ""}${keys}</size>`);
    }
    __name(results, "results");
    function heard(n) {
      if (n.kind === "go") {
        if (phase === "count") go();
        return;
      }
      if (n.kind === "joined") {
        if (phase === "count") world.sound("click");
        return;
      }
      if (n.kind === "gone") {
        if (phase === "ride") hud.pop(`${n.name} is out`, "", 1.4, 1);
        return;
      }
      if (n.kind === "ahead" || n.kind === "behind") {
        if (phase !== "ride" || st === 1) return;
        hud.pop(n.kind === "ahead" ? `PASSED ${n.name.toUpperCase()}!` : `${n.name} passed you`, "", 1.4, 1);
        if (n.kind === "ahead") world.sound("trick1");
        return;
      }
      if (n.kind === "finished") {
        if (phase === "ride") hud.pop(`${n.name} is down`, n.time && mode === 0 ? clock(n.time) : big(n.score), 2, 1);
        else if (phase === "done") results();
        return;
      }
      if (n.place === 1) {
        world.sound("medal");
        progress.career += WIN_BONUS;
        save();
      }
      if (phase === "done") {
        const at = doneAt, line2 = n.place === 1 ? "YOU WIN!" : `${TH[n.place].toUpperCase()} OF ${n.of}`, sub = n.place === 1 ? `+${big(WIN_BONUS)} career points` : `${n.winner} wins this one`;
        results();
        setTimeout(() => {
          if (phase === "done" && doneAt === at) {
            hud.pop(line2, sub, 5, 5);
            hud.rest(line2, sub);
          }
        }, Math.max(0, 3500 - (now() - at)));
      } else if (n.place === 1) hud.pop("YOU WON THE LAST ONE!", `+${big(WIN_BONUS)} career points`, 3, 4);
    }
    __name(heard, "heard");
    function invite() {
      const call = phase === "hut" ? heats.calling()[0] : void 0, text = call ? `<b>${call.riders > 1 ? `${call.name} and ${call.riders - 1} more` : call.name}: ${MODE_NAMES[call.mode]}</b>
${call.mode === 0 ? "Red" : "Yellow"} gate to join    ${Math.ceil(call.left / 1e3)}` : "";
      if (call && !invited) world.sound("beep");
      if (text) world.say("Welcome", text);
      else if (invited && phase === "hut") hut();
      invited = text;
    }
    __name(invite, "invite");
    const turned = /* @__PURE__ */ __name((spin, flip, quality) => {
      if (quality < 1) return;
      if (Math.abs(spin) >= 170) did("spin");
      if (Math.abs(flip) >= 300) did("flip");
      if (grabs.length) did("grab");
    }, "turned");
    const kept = /* @__PURE__ */ __name(() => scorer.kept ? `Combo lost, ${big(scorer.kept)} kept` : "", "kept");
    function landed(result, quality) {
      if (result === "crash") {
        world.sound("crash");
        world.buzz(1, 0.35);
        hud.pop("CRASH!", kept(), 1.6, 3);
        return;
      }
      world.sound("land");
      world.buzz(quality === 3 ? 0.3 : 0.6, 0.1);
      if (!result) return;
      world.sound(result.points >= 3e3 ? "trick3" : result.points >= 1200 ? "trick2" : "trick1");
      hud.pop(result.name, `${quality === 2 ? "" : `${QUALITY[quality]}  `}${big(result.points)}${result.mult > 1 ? `  x${result.mult}` : ""}`, 2.6, 2);
      void toRide("boost", result.boost);
      if (result.letter) hud.pop(result.name, `${big(result.points)}  <color=#FFD640>${WORD.slice(0, scorer.letters)}</color><color=#FFFFFF66>${WORD.slice(scorer.letters)}</color>`, 2.6, 3);
      if (result.word) {
        void toRide("boost", 1);
        hud.pop("ALPSPACE!", "Boost filled to the top", 4, 5);
        world.sound("unlock");
      }
    }
    __name(landed, "landed");
    function endGrab() {
      if (grabAt) {
        grabbed += secs() - grabAt;
        grabAt = 0;
      }
      grabHand = -1;
      asked = null;
    }
    __name(endGrab, "endGrab");
    function touchdown(spin, flip, air, quality) {
      endGrab();
      turned(spin, flip, quality);
      const done = special;
      special = null;
      const result = phase === "ride" ? scorer.air(spin, flip, air, quality, grabs, grabbed, secs(), done ? done.move : void 0, rolled) : null;
      grabs = [];
      grabbed = 0;
      launched = 0;
      rolled = 0;
      leaned = "none";
      if (phase === "ride" && !(quality === 0 && air < 0.3)) landed(result, quality);
    }
    __name(touchdown, "touchdown");
    let rescued = -99, rescues = 0;
    function carryBack() {
      rescues = secs() - rescued < 15 ? rescues + 1 : 0;
      rescued = secs();
      const c = run.rescue(rescues);
      carried = true;
      far2 = { z: c.position.z, at: secs() + 2 };
      hud.pop("BACK ON TRACK", "", 1.5, 3);
      for (const [k, v] of [["yaw", c.yaw], ["x", c.position.x + HUB.x], ["y", c.position.y + HUB.y + 1.6], ["z", c.position.z + HUB.z], ["goto", 1]]) void toRide(k, v);
    }
    __name(carryBack, "carryBack");
    function hear(text) {
      const [what, ...rest] = text.replace(/"/g, "").split(":");
      const n = rest.map(Number);
      if (n.some((v) => !Number.isFinite(v)) || phase === "hut") return;
      if (what === "p") return moved({ x: n[0] / 10 - HUB.x, y: n[1] / 10 - HUB.y, z: n[2] / 10 - HUB.z });
      if (what === "s") {
        speed = n[0] / 10;
        boost = n[1] / 100;
        const was = st;
        st = n[2];
        if (st === 1 && was !== 1) launched = secs();
        if (phase === "ride") hud.boost(boost >= 0.95);
      } else if (what === "roll") rolled = n[0];
      else if (what === "land") {
        const q = n[2] % 10;
        touchdown(n[0], n[1], (n[2] - q) / 1e3, q);
      } else if (what === "rail") {
        touchdown(n[0], n[1], n[2] / 100, 2);
        railTurn = 0;
        world.buzz(0.4, 0.1);
      } else if (what === "grind") {
        const r = phase === "ride" ? scorer.rail(n[0] / 100, railTurn, secs()) : null;
        if (r) landed(r, 2);
      } else if (what === "jump") {
        world.sound("jump");
        world.buzz(0.25 + n[0] / 200, 0.08);
        launched = secs();
        if (n[0] >= 40) did("jump");
      } else if (what === "hit") {
        world.sound("crash");
        world.buzz(1, 0.3);
        if (phase === "ride") {
          scorer.crash();
          hud.pop("OUCH!", kept(), 1.4, 3);
        }
      } else if (what === "stuck" && phase === "ride") carryBack();
      else if (what === "there") carried = false;
      else if (what === "hand" && asked) {
        const [x, y, z] = n.map((v) => v / 100), near2 = Math.abs(x) < 0.5 && Math.abs(z) < 1.1 && y > -1.15 && y < -0.45;
        grab(near2 ? reachedGrab(kindOf(progress.gear), x, z) : grabName(kindOf(progress.gear), leaned), asked.hand);
      }
    }
    __name(hear, "hear");
    function moved(at) {
      if (phase !== "ride") {
        run.last = at;
        return;
      }
      if (at.z > HUT_GONE && w.maps.hut.ready()) w.maps.hut.drop();
      if (!carried && run.lost(at)) carryBack();
      if (at.z > far2.z + 12 || stick.y < -0.4 || mode === 2) far2 = { z: Math.max(at.z, mode === 2 ? at.z : far2.z), at: secs() };
      else if (!carried && secs() - far2.at > 5) carryBack();
      const ice = st === 0 && run.onIce(at);
      if (ice !== icy) {
        icy = ice;
        void toRide("ice", ice ? 1 : 0);
      }
      if (mode !== 2) heats.moved(at.z, scorer.score);
      for (const pass of run.move(at, carried)) {
        if (pass.kind === "finish") {
          finish();
          return;
        }
        if (pass.kind === "bell") {
          progress.bells.push(pass.index);
          save();
          world.show(`Bell${pass.index}`, false);
          world.sound("cowbell");
          world.buzz(0.5, 0.15);
          const all = progress.bells.length === course2.bells.length;
          if (all) {
            progress.career += 1e4;
            world.sound("unlock");
          }
          hud.pop(all ? "ALL THE COWBELLS!" : "COWBELL!", all ? "+10 000 career points" : `${progress.bells.length} of ${course2.bells.length}`, 2.6, 4);
        } else if (mode === 0) {
          nextGate();
          if (pass.carried) continue;
          world.sound(pass.hit ? "gate" : "miss");
          if (pass.hit) void toRide("boost", 0.015);
          else hud.pop("GATE MISSED", `+${GATE_PENALTY} seconds`, 1.6, 3);
        }
      }
    }
    __name(moved, "moved");
    function grab(name, hand) {
      asked = null;
      if (!special) {
        if (!grabs.includes(name)) grabs.push(name);
        hud.pop(name, "", 1, 1);
      }
      grabAt || (grabAt = secs());
      grabHand = hand;
      world.buzz(0.35, 0.06, hand < 0 ? void 0 : hand);
    }
    __name(grab, "grab");
    const inAir = /* @__PURE__ */ __name(() => phase === "ride" && st === 1 && launched > 0, "inAir");
    function trySpecial() {
      if (!inAir() || special || boost < 0.95 || !grips.size || !held?.action) return;
      const move = specialFor(progress.career, stickOf(stick.x, stick.y));
      special = { move, until: now() + move.seconds * 1e3, whole: false };
      void toRide("spspin", move.spin);
      void toRide("spflip", move.flip);
      void toRide("boost", -1);
      world.sound("special");
      world.buzz(1, 0.4);
      hud.pop(move.name.toUpperCase(), move.line, 2.4, 4);
      did("special");
    }
    __name(trySpecial, "trySpecial");
    function grip(down, hand) {
      const was = grips.size;
      if (down) grips.add(hand);
      else grips.delete(hand);
      if (slot >= 0 && !was !== !grips.size) void toRide("grip", grips.size ? 1 : 0);
      if (!down) {
        if (hand === grabHand || asked?.hand === hand) endGrab();
        return;
      }
      stillAt = now();
      if (inAir()) trySpecial();
    }
    __name(grip, "grip");
    let crouchAt = 0;
    function leaving(down, was) {
      if (!down) {
        exitSince = 0;
        return;
      }
      if (was || phase === "hut" || phase === "boarding") return;
      if (phase !== "ride" || now() - exitAt < LEAVE_TWICE) {
        exitAt = -1e9;
        mounts.dismount();
        return;
      }
      exitAt = exitSince = now();
      hud.pop(`${w.words.leave.toUpperCase()} AGAIN: HUT`, `Hold ${w.words.leave}: start over`, LEAVE_TWICE / 1e3, 6);
    }
    __name(leaving, "leaving");
    function intents(i) {
      const jumped = i.jump && !held?.jump;
      if (jumped) crouchAt = now();
      const acted = i.action && !held?.action;
      leaving(i.exit, held?.exit ?? false);
      held = i;
      stick = { x: i.turn, y: i.moveY };
      const way = stickOf(i.turn, i.moveY);
      if (way !== "none") {
        stillAt = now();
        if (inAir()) leaned = way;
      }
      if (phase === "done" && jumped && now() - doneAt > 1500) {
        void again();
        return;
      }
      if (phase === "count" && jumped && mode !== 2) heats.ready();
      if (st === 2 && Math.abs(i.turn) > 0.5) railTurn = 90;
      mounts.steer({ ...i, exit: false, jump: i.jump && phase === "ride" });
      if (acted) {
        trySpecial();
        if (phase === "ride" && !special && boost > 0.05) {
          world.sound("boost");
          world.buzz(0.5, 0.12);
          did("boost");
        }
      }
    }
    __name(intents, "intents");
    function tick() {
      const t = now();
      hud.tick(t);
      for (const n of heats.tick()) heard(n);
      if (phase === "hut") invite();
      else if (phase === "done" && !busy && t - shown > 500) {
        shown = t;
        results();
      }
      if (exitSince && t - exitSince > HOLD_OVER) {
        exitSince = 0;
        exitAt = -1e9;
        if (phase === "ride") {
          world.sound("click");
          void again();
          return;
        }
      }
      if (grips.size && inAir() && !special && stickOf(stick.x, stick.y) === "none") {
        if (grabHand < 0 && !asked && t - stillAt > 180) {
          const hand = [...grips][0];
          asked = { hand, at: t };
          void toRide("hand", hand);
        }
      } else if (grabHand >= 0 || asked) endGrab();
      if (asked && t - asked.at > 300) grab(grabName(kindOf(progress.gear), leaned), asked.hand);
      if (phase === "count") {
        const ms = mode === 2 ? goAt - t : heats.left(), left2 = Math.ceil(ms / 1e3);
        if (mode !== 2 && ms > 3e3) waiting(ms);
        else if (left2 !== countShown && mode !== 2) hud.free();
        if (left2 !== countShown) {
          countShown = left2;
          if (left2 > 0 && left2 <= 3) {
            hud.count(`${left2}`);
            world.sound("beep");
            world.buzz(0.3, 0.06);
          } else if (left2 > 3) hud.count(`<size=50%>${left2}</size>`);
        }
        if (mode === 2 && t >= goAt) go();
      }
      if (phase !== "ride") return;
      const s = (t - startAt) / 1e3;
      if (held?.jump && st === 0) {
        const load = Math.min(1, (t - crouchAt) / 620);
        if (load > 0.25) world.buzz(0.08 + load * 0.42, 0.05);
      }
      if (special && t >= special.until && !special.whole) {
        special.whole = true;
        void toRide("spspin", 0);
        void toRide("spflip", 0);
      }
      if (st === 0 && Math.abs(stick.x) > 0.4 && (steered += 0.1) > 0.8) did("steer");
      if (!coach.done() && run.last && !special) {
        const tip = coach.tip({ t: secs(), grounded: st === 0, at: run.last, speed, boost, crouched: Boolean(held?.jump) });
        if (tip) hud.pop(tip.line, tip.sub, tip.seconds, 1);
      }
      const behind = mode === 0 ? heats.behind() : 0;
      if (behind > 40 && t - lent > 1e3) {
        if (!lent) hud.pop("CATCH UP!", "Your boost fills faster", 2, 1);
        lent = t;
        void toRide("boost", 0.045 * Math.min(1, (behind - 40) / 160));
      }
      if (st !== 0) scorer.hold(secs());
      const top = scorer.mult >= TOP_COMBO, won = scorer.settle(secs());
      if (won) {
        hud.pop(`+${big(won)}`, top ? "TOP COMBO" : scorer.longest > 2 ? "Combo landed" : "", 1.8, top ? 4 : 1);
        if (top) world.sound("medal");
      }
      if (mode === 0) {
        const z = run.last?.z ?? 0;
        let ahead = 0;
        for (const pace of RACE_MEDALS) {
          const at = Math.min(w.pace.z.length - 1, s * w.pace.seconds / pace), k = Math.floor(at);
          if (w.pace.z[k] > z) ahead++;
        }
        hud.time(s + run.missed * GATE_PENALTY, heats.group().length > 1 ? `${TH[heats.place().place]} of ${heats.place().of}` : TH[ahead + 1]);
      } else if (mode === 1) hud.top(big(scorer.score), scorer.mult ? `+${big(scorer.pot)} x${scorer.mult}` : "");
    }
    __name(tick, "tick");
    hut();
    world.show("Hud", false);
    world.show("Next", false);
    return {
      start,
      pickGear,
      hear,
      grip,
      intents,
      tick,
      left,
      hut,
      phase: /* @__PURE__ */ __name(() => phase, "phase"),
      progress,
      slot: /* @__PURE__ */ __name(() => slot, "slot"),
      friend(uid, name, b) {
        heats.hear(uid, name, b);
      },
      heats,
      settings() {
        if (phase === "hut") return;
        const s = w.settings();
        void toRide("comfort", s.steady ? 1 : 0);
        void toRide("body", s.body ? 1 : 0);
      }
    };
  }
  __name(makeGame, "makeGame");

  // ../Assets/Alpspace/bundles.json
  var bundles_default = { host: "https://github.com/Ladypoly/Alpspace/releases/download/world-files/", hut: "Hut-2612241906.bee", slope: "VillageRun-2612241903.bee" };

  // src/maps.ts
  var TRIES = 3;
  var STEP = 100;
  var PATIENCE = 24e4;
  var GRACE = 5e3;
  var partsOf = /* @__PURE__ */ __name((tag) => {
    const { objects } = BS.Scene.GetInstance();
    return Object.values(Object.values(objects).find((o) => o.meta?.el === tag)?.components ?? {});
  }, "partsOf");
  var kinds = /* @__PURE__ */ __name(() => BS.CT, "kinds");
  var far = /* @__PURE__ */ new WeakMap();
  var page = {
    make: /* @__PURE__ */ __name(() => document.createElement("bs-snippet"), "make"),
    add: /* @__PURE__ */ __name((tag) => void document.body.appendChild(tag), "add"),
    there: /* @__PURE__ */ __name(async (marker) => !!await BS.Scene.GetInstance().Find(marker), "there"),
    ended: /* @__PURE__ */ __name((tag) => partsOf(tag).some((c) => c.componentType === kinds().KitItem && c.isLoaded), "ended"),
    progress(tag) {
      const part = far.has(tag) ? null : partsOf(tag).find((c) => c.componentType === kinds().AssetBundle);
      if (part) {
        const it = { part, at: 0 };
        far.set(tag, it);
        part.On?.("progress", (e) => {
          it.at = Math.max(it.at, Number(e.detail?.progress) || 0);
        });
      }
      return far.get(tag)?.at ?? 0;
    },
    wait: /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "wait"),
    warn: /* @__PURE__ */ __name((text) => console.warn(text), "warn")
  };
  var addressOf = /* @__PURE__ */ __name((file, host, local) => file ? (local ?? host) + file : "", "addressOf");
  function place(name, asset, marker, yard = page) {
    let tag = null, loading = null, up = !asset, come = 0;
    const mount = /* @__PURE__ */ __name(async () => {
      for (let i = 0; i < TRIES; i++) {
        const mine = yard.make();
        tag = mine;
        for (const [k, v] of [["name", name], ["title", name], ["asset", asset], ["position", "0 0 0"]]) mine.setAttribute(k, v);
        yard.add(mine);
        let late = 0, slow = true;
        for (let t = 0; t < PATIENCE; t += STEP) {
          await yard.wait(STEP);
          if (tag !== mine) return false;
          come = Math.max(come, Math.min(1, yard.progress(mine)));
          const state = mine.getAttribute("data-bs-state");
          if (state === "mounted" && yard.ended(mine)) {
            if (await yard.there(marker)) {
              if (tag !== mine) return false;
              up = true;
              return true;
            }
            if ((late += STEP) > GRACE) {
              slow = false;
              break;
            }
          }
          if (state === "failed") {
            slow = false;
            break;
          }
        }
        mine.remove();
        tag = null;
        yard.warn(`${name} did not load, try ${i + 1} of ${TRIES}`);
        if (slow) return false;
        await yard.wait(800 * (i + 1));
      }
      return false;
    }, "mount");
    return {
      ready: /* @__PURE__ */ __name(() => up, "ready"),
      progress: /* @__PURE__ */ __name(() => up ? 1 : come, "progress"),
      load() {
        if (up) return Promise.resolve(true);
        come = loading ? come : 0;
        return loading ?? (loading = mount().finally(() => {
          loading = null;
        }));
      },
      drop() {
        if (!asset || !tag) return;
        tag.remove();
        tag = null;
        up = false;
      }
    };
  }
  __name(place, "place");
  function makeMaps() {
    const { host, hut, slope } = bundles_default;
    const local = location.hostname === "localhost" ? "http://localhost:42170/" : null;
    return { hut: place("alpspace-hut", addressOf(hut, host, local), "AL_HutHere"), slope: place("alpspace-village", addressOf(slope, host, local), "AL_SlopeHere") };
  }
  __name(makeMaps, "makeMaps");

  // src/travel.ts
  var SEAT = { x: 0, y: 1940.05, z: 1249.65 };
  var HOME = { x: 0, y: 0.05, z: 4.5 };
  var ARRIVAL = { x: 0, y: 0.05, z: -12.2 };
  var SOON = 1200;
  var STAY = 2600;
  var LOOK2 = 200;
  var TIP = 5500;
  var AGAIN = 4e3;
  var NAMES = { hut: "SKI HUT", slope: "VILLAGE RUN" };
  function makeTravel(w, aboard = true) {
    let trips = 0, inside = aboard, tip = Math.floor(Math.random() * w.tips.length);
    async function ride(place2, where, name) {
      let over = false, shown = -1, stayed = 0, ok = false;
      void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
      const load = place2.load().then((done) => {
        ok = done;
        over = true;
      });
      const show = /* @__PURE__ */ __name((to2) => {
        if (to2 === shown) return;
        shown = to2;
        w.say("Trip", `${name}   ${to2}%`);
        void w.tell("Cabin:go", to2 / 100);
      }, "show");
      for (; ; ) {
        if (stayed % TIP < LOOK2) w.say("Tip", w.tips[tip++ % w.tips.length]);
        if (over && (!ok || stayed >= STAY)) break;
        show(Math.max(shown, over ? 100 : Math.min(98, Math.floor(place2.progress() * 100))));
        await w.wait(LOOK2);
        stayed += LOOK2;
      }
      await load;
      if (ok) {
        show(100);
        await w.wait(700);
      }
      return ok;
    }
    __name(ride, "ride");
    async function to(where, leave, name = NAMES[where]) {
      const place2 = w.maps[where];
      if (place2.ready()) return true;
      trips++;
      try {
        if (!inside) {
          if (await Promise.race([place2.load(), w.wait(SOON).then(() => false)])) return true;
          w.say("Trip", name);
          void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
          await w.carry(async () => {
            await leave?.();
            await w.teleport(SEAT, 0);
          });
          inside = true;
        }
        while (!await ride(place2, where, name)) {
          w.say("Trip", "HELD UP BY THE STORM");
          w.say("Tip", where === "hut" ? "Trying again in a moment" : "No way through. Back to the hut");
          await w.wait(AGAIN);
          if (where !== "hut") return false;
        }
        return true;
      } finally {
        trips--;
      }
    }
    __name(to, "to");
    async function home(at = HOME, leave) {
      trips++;
      try {
        let left = false;
        const once = /* @__PURE__ */ __name(async () => {
          if (!left) {
            left = true;
            await leave?.();
          }
        }, "once");
        await to("hut", once);
        await w.carry(async () => {
          await once();
          await w.teleport(at, 0);
        });
        inside = false;
      } finally {
        trips--;
      }
    }
    __name(home, "home");
    return { to, home, busy: /* @__PURE__ */ __name(() => trips > 0, "busy"), out() {
      inside = false;
    } };
  }
  __name(makeTravel, "makeTravel");

  // src/main.ts
  var SLOTS2 = 8;
  var GRAPHS = Array.from({ length: SLOTS2 }, (_, i) => `Ride${i}`);
  var SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] } });
  var none = { less: [], more: [] };
  var SILENT2 = rebindControls(SCHEME, { keyAxes: { moveX: none, moveY: none, turn: none }, keyButtons: { jump: [], action: [], exit: [] } });
  var nameOf = /* @__PURE__ */ __name((name) => name.replace(/[<>]/g, "").slice(0, 16) || "A rider", "nameOf");
  var point = /* @__PURE__ */ __name(([x, y, z]) => ({ x, y, z }), "point");
  var course = {
    start: course_default.start,
    finish: course_default.finish,
    gates: course_default.gates.map((g) => ({ ...g, position: point(g.position) })),
    checkpoints: course_default.checkpoints.map((c) => ({ ...c, position: point(c.position) })),
    bells: course_default.bells.map(point),
    lips: course_default.lips.map((l) => point(l.position)),
    line: course_default.line,
    ice: course_default.ice
  };
  var sdkReady = /* @__PURE__ */ __name(() => new Promise((done) => {
    if (typeof BS !== "undefined" && BS.Scene) done();
    else window.addEventListener("bs-loaded", () => done(), { once: true });
  }), "sdkReady");
  var sceneReady = /* @__PURE__ */ __name((scene) => new Promise((done) => {
    if (scene.unityLoaded) done();
    else scene.On("unity-loaded", () => done());
  }), "sceneReady");
  async function boot() {
    await sdkReady();
    const scene = BS.Scene.GetInstance();
    await sceneReady(scene);
    const world = await readScene(scene);
    if (!world.has("Hud")) return;
    const me = /* @__PURE__ */ __name(() => localPlayer(scene), "me");
    const store = createStore(scene);
    store.shared = await sharedStateAvailable(scene, "alp.host", "Alpspace");
    const room = {
      host: store.shared ? null : me()?.uid ?? "local",
      watchOnly: false,
      me: /* @__PURE__ */ __name(() => me()?.uid ?? (store.shared ? void 0 : "local"), "me"),
      isHost: /* @__PURE__ */ __name(() => !store.shared || room.host !== null && room.host === me()?.uid, "isHost"),
      nameOf: /* @__PURE__ */ __name((uid) => scene.users[uid]?.name ?? "A rider", "nameOf"),
      room() {
        const ids = new Set(Object.values(scene.users).flatMap((u) => u?.uid ? [u.uid] : []));
        const own = room.me();
        if (own) ids.add(own);
        return ids;
      }
    };
    const storage = deviceStorage((reason) => console.warn(`Progress stays for this visit only: ${reason}`), (key) => console.warn(`Saved ${key} could not be read`));
    const settings = { steady: false, body: false, music: true, ...storage.read("alpspace.settings.v3") ?? {} };
    if (store.shared) {
      const link = wireSnapshots(scene, room, { tag: "alp:room", read: /* @__PURE__ */ __name(() => null, "read") });
      const builds = await wireBuilds(store, room, { buildsPath: "alp.builds", build: { id: "alpspace-1", version: "1", compatibility: 1, builtAt: 1 } });
      await wireRoom(scene, store, room, link, { hostPath: "alp.host", alivePath: "alp.alive", builds, resetGame: /* @__PURE__ */ __name(async () => {
      }, "resetGame") });
      setInterval(() => {
        if (room.isHost()) link.beat({ id: "open", elapsedSeconds: 0 });
      }, 2e3);
    }
    const mounts = await wireMounts(scene, store, room, { path: "alp.rides", tag: "alp-rides", graphs: GRAPHS, bodies: GRAPHS.map((g) => world.get(g)), scheme: SILENT2, sendsPerSecond: 20 });
    const veilTiming = { closeMs: 1, holdMs: 1, openMs: 900, stepMs: 33 };
    const veil = await travelVeil(world.get("Veil"), { timing: veilTiming });
    const maps = makeMaps(), words = await scene.IsVR?.().catch(() => true) === false ? KEYS : CONTROLLER;
    const tell = /* @__PURE__ */ __name((message, value) => scene.SendToVisualScripting(message, value), "tell");
    const travel = makeTravel({ maps, tell, say: world.say, tips: tips(words), teleport: world.teleport, wait: /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "wait"), carry: /* @__PURE__ */ __name((move) => {
      Object.assign(veilTiming, CARRY);
      return veil.carry(LOOK, move);
    }, "carry") });
    void travel.home(ARRIVAL).then(() => maps.slope.load());
    const gearPath = /* @__PURE__ */ __name((i) => `alp.gear.${i}`, "gearPath");
    const wear = /* @__PURE__ */ __name((i, raw) => {
      const g = Number(raw);
      if (Number.isInteger(g) && g >= 0 && g < 8) void tell(`Ride${i}:gear`, g);
    }, "wear");
    let board = null;
    const game = makeGame({
      world,
      course,
      pace: pace_default,
      slots: SLOTS2,
      mounts,
      veil,
      veilTiming,
      maps,
      travel,
      storage,
      settings: /* @__PURE__ */ __name(() => settings, "settings"),
      tell,
      shout: /* @__PURE__ */ __name((message) => void scene.OneShot?.(message), "shout"),
      words,
      me: /* @__PURE__ */ __name(() => me()?.uid ?? "local", "me"),
      idle: /* @__PURE__ */ __name(() => {
        const out = new Set(GRAPHS.map((_, i) => mounts.view(i).rider));
        return [...room.room()].filter((uid) => uid !== me()?.uid && !out.has(uid)).length;
      }, "idle"),
      turn: /* @__PURE__ */ __name(() => Math.max(0, [...room.room()].sort().indexOf(me()?.uid ?? "")), "turn"),
      setGear: /* @__PURE__ */ __name((i, g) => void store.share(gearPath(i), g, "Boards"), "setGear"),
      ranked: /* @__PURE__ */ __name((kind) => board?.offer(kind), "ranked")
    });
    for (let i = 0; i < SLOTS2; i++) {
      store.watch(gearPath(i), (v) => {
        if (i !== game.slot()) wear(i, v);
      });
      wear(i, await store.read(gearPath(i), "Boards"));
    }
    board = await wireBoard(store, () => {
      const u = me();
      return u?.uid ? { uid: u.uid, name: u.name, best: 0 } : null;
    }, (kind) => kind === "race" ? game.progress.race : game.progress.trick, (text) => world.say("Leaders", text));
    for (let g = 0; g < 8; g++) world.get(`Gear${g}`).On("click", () => game.pickGear(g));
    for (const m of [0, 1, 2]) {
      if (!world.has(`Mode${m}`)) continue;
      world.get(`Mode${m}`).On("click", () => void game.start(m));
      world.get(`Pad${m}`).On("trigger-enter", (e) => {
        const who = e.detail.user;
        if (who?.uid && who.uid === me()?.uid) void game.start(m);
      });
    }
    if (world.has("CabinIn")) world.get("CabinIn").On("trigger-enter", (e) => {
      const who = e.detail.user;
      if (!who?.uid || who.uid !== me()?.uid) return;
      setTimeout(() => {
        if (!travel.busy() && game.phase() === "hut") void travel.home(ARRIVAL);
      }, 900);
    });
    GRAPHS.forEach((g, i) => world.get(g).On("browser-message", (e) => {
      if (i === game.slot()) game.hear(String(e.detail));
    }));
    mounts.onRidingChange((mount) => {
      void scene.SetBlockRightThumbstick?.(mount !== null);
      if (mount === null) void game.left();
    });
    const other = { x: 0, y: 0 };
    let kit = NEUTRAL_INTENTS;
    const calm = /* @__PURE__ */ __name((v) => Math.abs(v) < 0.15 ? 0 : Math.round(v * 10) / 10, "calm");
    const push = /* @__PURE__ */ __name(() => game.intents({ ...kit, turn: Math.max(-1, Math.min(1, kit.turn + other.x)), moveY: Math.max(-1, Math.min(1, kit.moveY + other.y)) }), "push");
    watchControls(scene, { scheme: SCHEME, onChange: /* @__PURE__ */ __name((i) => {
      kit = i;
      push();
    }, "onChange") });
    scene.On("controller-axis-update", ({ detail }) => {
      if (detail.hand !== HAND.RIGHT) return;
      const x = calm(detail.x), y = calm(detail.y);
      if (x === other.x && y === other.y) return;
      other.x = x;
      other.y = y;
      push();
    });
    const isGrab = /* @__PURE__ */ __name((b) => b === BS.ButtonType.GRAB_ACTION, "isGrab");
    scene.On("button-pressed", ({ detail }) => {
      if (isGrab(detail.button)) game.grip(true, Number(detail.side));
    });
    scene.On("button-released", ({ detail }) => {
      if (isGrab(detail.button)) game.grip(false, Number(detail.side));
    });
    scene.On("one-shot", ({ detail }) => {
      const from = senderOf(scene, detail.fromId);
      if (!from || from.uid === me()?.uid) return;
      const m = readTagged(detail.data, "alp:heat"), beacon = m && readBeacon(m);
      if (beacon) game.friend(from.uid, nameOf(from.name), beacon);
    });
    const menu = radialMenu(Promise.resolve(true));
    const choice = /* @__PURE__ */ __name((label, key, then) => menu.add({ label, toggle: { on: settings[key] }, press(on) {
      settings[key] = on;
      storage.write("alpspace.settings.v3", settings);
      then();
    } }), "choice");
    choice("Steady view", "steady", () => game.settings());
    choice("Lean to steer", "body", () => game.settings());
    const music = /* @__PURE__ */ __name(() => {
      world.music(settings.music ? 0.32 : 0);
      world.say("RadioText", settings.music ? "Music on" : "Music off");
    }, "music");
    if (world.has("Radio")) world.get("Radio").On("click", () => {
      settings.music = !settings.music;
      storage.write("alpspace.settings.v3", settings);
      world.sound("click");
      music();
    });
    music();
    void world.pinHands();
    setInterval(() => game.tick(), 100);
    console.log(`Alpspace ready: ${store.shared ? "shared room" : "on your own"}`);
  }
  __name(boot, "boot");
  void boot().catch((error) => console.error("Alpspace could not start", error));
})();
