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
      submitted: /* @__PURE__ */ __name((station, run2) => `Station ${station}: run ${run2} is over and goes to the world's score server, which replays it to count the score.`, "submitted"),
      capped: /* @__PURE__ */ __name((station, run2, ticks) => `Station ${station}: run ${run2} reached the game's cap of ${ticks} ticks, so it ends where it stands and scores what it has, as the score server's replay does.`, "capped"),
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

  // node_modules/altspacevr-kit/dist/src/math/messages.js
  var MATH_TEXT = {
    badPathSpacing: "Path: emitter spacing must be a finite distance above zero. Set the world's spacing in metres before placing emitters.",
    badBound: /* @__PURE__ */ __name((bound) => `Random: asked for a number below ${bound}, which isn't a whole number from 1 to 2^32, so there is nothing to pick from fairly. Pass the count of choices, such as a list's length.`, "badBound"),
    wordsNeverFair: /* @__PURE__ */ __name((draws, unfair, bound) => `Random: the word source given drew ${draws} words in a row from the top ${unfair} that can't be shared fairly among ${bound} choices, so it never gives a fair pick. Give a source that fills its words with random bits, or leave it out for the platform's own.`, "wordsNeverFair"),
    noDay: /* @__PURE__ */ __name((milliseconds) => `Daily seed: ${milliseconds} isn't a time in milliseconds, so it has no UTC day. Pass Date.now(), or a time read from a shared record that holds a number.`, "noDay"),
    badRepeat: /* @__PURE__ */ __name((everySeconds) => `Shared event: a repeat every ${everySeconds} seconds has no runs to count, since the period must be a number of seconds above 0. Pass how far apart the runs start, such as 600 for every ten minutes.`, "badRepeat"),
    runsOverlap: /* @__PURE__ */ __name((lastsSeconds, everySeconds) => `Shared event: a run lasts ${lastsSeconds} seconds but a new one starts every ${everySeconds}, so each run would cut the last one short. Repeat it no more often than it lasts, or shorten its timeline.`, "runsOverlap"),
    notANumber: "Big number: the value is NaN, the result of sums such as 0/0 or Infinity - Infinity, so it has no digits to show. Find where the game's number first went NaN; a count read off the wire passes isNumber first.",
    notWholeText: /* @__PURE__ */ __name((text) => `Big number: "${text}" isn't a whole number written in digits, so it can't be read without losing it. Pass a string of digits such as "12500" (a leading minus is fine), a BigInt, or a number.`, "notWholeText")
  };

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
    const run2 = /* @__PURE__ */ __name(async (look, from, to, ms) => {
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
          await run2(look, 0, VEIL_SHUT_AT, timing.closeMs);
          reached = VEIL_SHUT_AT;
          if (mine === generation)
            await move();
          await run2(look, VEIL_SHUT_AT, VEIL_OPEN_FROM, timing.holdMs);
          reached = VEIL_OPEN_FROM;
        } finally {
          options.sounds?.PlayOneShot(1);
          await run2(look, reached, 1, timing.openMs).finally(() => shell.SetActive(false)).finally(() => {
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
        const last2 = keys.pop();
        built ?? (built = {});
        let node = built;
        for (const key of keys) {
          const next = Object.hasOwn(node, key) ? node[key] : void 0;
          if (!isPlainObject(next))
            node[key] = {};
          node = node[key];
        }
        node[last2] = value;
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
    const after2 = stamp.uid === me ? resumeWithinSeconds : staleAfterSeconds2;
    return now - stamp.at > after2 * 1e3;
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
  function stepInto(value, key) {
    return typeof value === "object" && value !== null || typeof value === "function" ? Reflect.get(value, key) : void 0;
  }
  __name(stepInto, "stepInto");
  function memberAt(sdk, path) {
    const [owner = "", method] = path.split("#");
    const holder = owner.split(".").reduce(stepInto, sdk);
    if (method === void 0)
      return holder;
    return stepInto(typeof holder === "function" ? holder.prototype : void 0, method);
  }
  __name(memberAt, "memberAt");
  function isThere(sdk, path) {
    const value = memberAt(sdk, path);
    return path.includes("#") || /^[A-Z]\w*$/.test(path) ? typeof value === "function" : value !== void 0;
  }
  __name(isThere, "isThere");
  function readCapabilities(sdk = Reflect.get(globalThis, "BS")) {
    const report = { present: [], missing: [] };
    for (const capability of Object.keys(CAPABILITIES)) {
      const absent = CAPABILITIES[capability].filter((path) => !isThere(sdk, path));
      if (absent.length === 0)
        report.present.push(capability);
      else
        report.missing.push({ capability, members: absent });
    }
    return report;
  }
  __name(readCapabilities, "readCapabilities");
  var hasCapability = /* @__PURE__ */ __name((report, capability) => report.present.includes(capability), "hasCapability");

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

  // node_modules/altspacevr-kit/dist/src/math/random.js
  var cryptoWords = /* @__PURE__ */ __name((words) => crypto.getRandomValues(words), "cryptoWords");
  var WORD_RANGE = 2 ** 32;
  var MOST_DRAWS = 64;
  function fairRandomInt(bound, randomWords = cryptoWords) {
    if (!Number.isInteger(bound) || bound < 1 || bound > WORD_RANGE)
      throw new RangeError(MATH_TEXT.badBound(bound));
    const usable = WORD_RANGE - WORD_RANGE % bound;
    const word = new Uint32Array(1);
    const mostDraws = randomWords === cryptoWords ? Number.POSITIVE_INFINITY : MOST_DRAWS;
    for (let draws = 0; draws < mostDraws; draws++) {
      const drawn = randomWords(word)[0];
      if (drawn < usable)
        return drawn % bound;
    }
    throw new Error(MATH_TEXT.wordsNeverFair(MOST_DRAWS, WORD_RANGE - usable, bound));
  }
  __name(fairRandomInt, "fairRandomInt");
  function shuffled(items, below = fairRandomInt) {
    const order = [...items];
    for (let last2 = order.length - 1; last2 > 0; last2--) {
      const swap = below(last2 + 1);
      [order[last2], order[swap]] = [order[swap], order[last2]];
    }
    return order;
  }
  __name(shuffled, "shuffled");

  // node_modules/altspacevr-kit/dist/src/math/shuffleBag.js
  function shuffleBag(items, below = fairRandomInt) {
    const choices = [...new Set(items)];
    let remaining = [];
    let previous;
    return {
      next() {
        if (remaining.length === 0) {
          remaining = shuffled(choices, below);
          if (remaining.length > 1 && remaining.at(-1) === previous) {
            const swap = below(remaining.length - 1);
            [remaining[swap], remaining[remaining.length - 1]] = [remaining.at(-1), remaining[swap]];
          }
        }
        previous = remaining.pop();
        return previous;
      },
      reset() {
        remaining = [];
        previous = void 0;
      }
    };
  }
  __name(shuffleBag, "shuffleBag");

  // node_modules/altspacevr-kit/dist/src/features/music/music.js
  function musicPlayer(decks, options) {
    if (!options.tracks.length || new Set(options.tracks.map((track) => track.id)).size !== options.tracks.length || !Number.isFinite(options.volume) || !Number.isFinite(options.fadeSeconds) || options.fadeSeconds < 0 || !Number.isFinite(options.loadTimeoutMs) || options.loadTimeoutMs <= 0 || options.tracks.some((track) => !track.id || !/^https?:\/\//.test(track.url) || track.seconds !== void 0 && (!Number.isFinite(track.seconds) || track.seconds <= 0)))
      throw new Error(TEXT.music.badSetup);
    const tracks = options.tracks.map((track) => ({ ...track }));
    const bag = shuffleBag(tracks, options.below ?? fairRandomInt);
    let chosen = options.order === "shuffled" ? bag.next() : tracks[0];
    let wanted = false;
    let disposed = false;
    let level = Math.max(0, Math.min(1, options.volume));
    let sentLevel = null;
    let current = null;
    let incoming = null;
    let lastAt = null;
    let work = null;
    const failed = /* @__PURE__ */ new Set();
    const history = [];
    const warn = options.warn ?? console.warn;
    const advance = /* @__PURE__ */ __name(() => {
      history.push(chosen);
      if (history.length > tracks.length)
        history.shift();
      chosen = options.order === "shuffled" ? bag.next() : tracks[(tracks.indexOf(chosen) + 1) % tracks.length];
    }, "advance");
    const discard = /* @__PURE__ */ __name(async (item) => {
      if (item)
        await item.deck.stop();
    }, "discard");
    const inspect = /* @__PURE__ */ __name(async (item, now, elapsed) => {
      const state = await item.deck.state();
      if (state === "failed" || !item.heard && now - item.requested >= options.loadTimeoutMs) {
        const reason = state === "failed" ? await item.deck.failure() : TEXT.music.loadingTimedOut;
        warn(TEXT.music.failed(item.track.id, reason));
        failed.add(item.track);
        if (failed.size === tracks.length) {
          wanted = false;
          warn(TEXT.music.exhausted);
        }
        return false;
      }
      if (item.playing && state === "playing")
        item.elapsed += elapsed;
      item.playing = state === "playing";
      if (item.playing)
        item.heard = true;
      return !(state === "stopped" && item.heard);
    }, "inspect");
    const step = /* @__PURE__ */ __name(async (now) => {
      const elapsed = lastAt === null ? 0 : Math.max(0, now - lastAt);
      lastAt = now;
      if (sentLevel !== level) {
        const sending = level;
        await Promise.all(decks.map((deck) => deck.volume(sending)));
        sentLevel = sending;
      }
      if (!wanted || disposed) {
        await discard(incoming);
        incoming = null;
        if (current) {
          await current.deck.fade(0, options.fadeSeconds);
          await discard(current);
          current = null;
        }
        return;
      }
      if (incoming && incoming.track !== chosen) {
        await discard(incoming);
        incoming = null;
      }
      if (current && !await inspect(current, now, elapsed)) {
        const ended = current.track;
        await discard(current);
        current = null;
        if (!incoming && chosen === ended)
          advance();
      }
      if (incoming && !await inspect(incoming, now, elapsed)) {
        await discard(incoming);
        incoming = null;
        advance();
      }
      if (!wanted || disposed)
        return;
      if (current && !incoming && // after a failure the playing track runs to its end, or the broken one would be asked for again on every update
      !failed.size && current.track === chosen && decks.length === 2 && current.track.seconds !== void 0 && current.elapsed >= Math.max(0, current.track.seconds - options.fadeSeconds) * 1e3)
        advance();
      if (!incoming && (!current || current.track !== chosen)) {
        if (decks.length === 1 && current) {
          await current.deck.fade(0, options.fadeSeconds);
          await discard(current);
          current = null;
        }
        if (!wanted || disposed)
          return;
        const deck = decks.find((candidate) => candidate !== current?.deck);
        await deck.fade(0, 0);
        incoming = { deck, track: chosen, requested: now, heard: false, playing: false, elapsed: 0 };
        await deck.start(chosen.url);
        return;
      }
      if (incoming?.playing) {
        const promoted = incoming;
        await Promise.all([
          promoted.deck.fade(1, options.fadeSeconds),
          ...current ? [current.deck.fade(0, options.fadeSeconds)] : []
        ]);
        await discard(current);
        current = promoted;
        incoming = null;
        failed.clear();
      }
    }, "step");
    const update = /* @__PURE__ */ __name((now) => {
      if (disposed)
        return Promise.resolve();
      if (work)
        return work;
      work = step(now).catch(async (error) => {
        wanted = false;
        if (!disposed)
          warn(TEXT.music.failed(chosen.id, errorCode(error)));
        await Promise.allSettled(decks.map((deck) => deck.stop()));
        current = incoming = null;
      }).finally(() => {
        work = null;
      });
      return work;
    }, "update");
    return {
      play() {
        if (!disposed) {
          wanted = true;
          failed.clear();
        }
      },
      pause() {
        wanted = false;
      },
      next: advance,
      previous() {
        chosen = history.pop() ?? tracks[(tracks.indexOf(chosen) + tracks.length - 1) % tracks.length];
      },
      choose(id) {
        const track = tracks.find((candidate) => candidate.id === id);
        if (!track || disposed)
          return false;
        chosen = track;
        failed.clear();
        return true;
      },
      volume(value) {
        if (Number.isFinite(value))
          level = Math.max(0, Math.min(1, value));
      },
      update,
      view: /* @__PURE__ */ __name(() => ({
        wanted,
        playing: wanted && Boolean(current?.playing || incoming?.playing),
        track: { ...chosen },
        loading: Boolean(incoming && !incoming.playing)
      }), "view"),
      async dispose() {
        if (disposed)
          return;
        disposed = true;
        wanted = false;
        await Promise.allSettled(decks.map((deck) => deck.dispose()));
        await work;
        await Promise.allSettled(decks.map((deck) => deck.stop()));
        current = incoming = null;
      }
    };
  }
  __name(musicPlayer, "musicPlayer");

  // node_modules/altspacevr-kit/dist/src/sdk/audioStream.js
  async function audioStreamDeck(scene, holder, { graph, acknowledgementMs = 5e3 }) {
    const capabilities = readCapabilities();
    if (!hasCapability(capabilities, "audioStreams") || !hasCapability(capabilities, "componentLookup"))
      throw new Error(TEXT.music.unavailable);
    const stream = await holder.GetComponentAsync(BS.Unity.AudioStream);
    if (!stream)
      throw new Error(TEXT.music.missing(holder.name ?? graph));
    await stream.SetPlayOnEnable(false);
    await stream.SetLoop(false);
    let sequence = 0;
    let disposed = false;
    const pending = /* @__PURE__ */ new Map();
    const hear = /* @__PURE__ */ __name((event) => {
      const prefix = `${graph}:faded:`;
      if (typeof event.detail !== "string" || !event.detail.startsWith(prefix))
        return;
      const serial = Number(event.detail.slice(prefix.length));
      const waiting = pending.get(serial);
      if (!waiting)
        return;
      pending.delete(serial);
      clearTimeout(waiting.timer);
      waiting.resolve();
    }, "hear");
    holder.On("browser-message", hear);
    const fade = /* @__PURE__ */ __name((gain, seconds) => {
      if (disposed)
        return Promise.reject(new Error(TEXT.music.disposed));
      const serial = ++sequence;
      return new Promise((resolve, reject) => {
        const fail = /* @__PURE__ */ __name((error) => {
          const waiting = pending.get(serial);
          if (!waiting)
            return;
          clearTimeout(waiting.timer);
          pending.delete(serial);
          reject(error);
        }, "fail");
        const timer = setTimeout(() => fail(new Error(TEXT.music.noEnvelope(graph))), seconds * 1e3 + acknowledgementMs);
        pending.set(serial, { resolve, reject, timer });
        void scene.SendToVisualScripting(`${graph}:fade`, `${serial}|${gain}|${seconds}`).catch(() => fail(new Error(TEXT.music.noEnvelope(graph))));
      });
    }, "fade");
    return {
      async start(url) {
        if (disposed)
          throw new Error(TEXT.music.disposed);
        await stream.Stop();
        await stream.SetUrl(url);
        if (!disposed)
          await stream.Play();
      },
      stop: /* @__PURE__ */ __name(() => stream.Stop(), "stop"),
      async state() {
        const state = await stream.GetState();
        const states = BS.Unity.BSAudioStreamState;
        return state === states.Playing ? "playing" : state === states.Stopped ? "stopped" : state === states.Failed ? "failed" : "loading";
      },
      failure: /* @__PURE__ */ __name(() => stream.GetFailureReason(), "failure"),
      fade,
      volume: /* @__PURE__ */ __name((value) => disposed ? Promise.resolve() : scene.SendToVisualScripting(`${graph}:volume`, value), "volume"),
      async dispose() {
        if (disposed)
          return;
        disposed = true;
        holder.Off("browser-message", hear);
        for (const waiting of pending.values()) {
          clearTimeout(waiting.timer);
          waiting.reject(new Error(TEXT.music.disposed));
        }
        pending.clear();
        await stream.Stop();
      }
    };
  }
  __name(audioStreamDeck, "audioStreamDeck");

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

  // ../Assets/Alpspace/Ember/course.json
  var course_default = { id: "ember_bowl", name: "Ember Bowl", hub: [0, 560, -1250], start: 28, finish: 2200, line: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.857, 30], [0, -1.337, 35], [0, -2.209, 40], [0, -3.881, 45], [0, -6.311, 50], [0, -9.322, 55], [0, -12.822, 60], [0, -16.516, 65], [0, -20.212, 70], [0, -23.895, 75], [0, -27.559, 80], [0, -31.198, 85], [0, -34.803, 90], [0, -38.37, 95], [0, -41.891, 100], [0, -45.36, 105], [0, -48.771, 110], [-0.033, -52.117, 115], [-0.131, -55.38, 120], [-0.289, -58.441, 125], [-0.503, -61.142, 130], [-0.771, -63.47, 135], [-1.089, -65.451, 140], [-1.453, -67.054, 145], [-1.86, -68.416, 150], [-2.305, -69.539, 155], [-2.786, -70.491, 160], [-3.299, -71.331, 165], [-3.839, -72.096, 170], [-4.404, -72.97, 175], [-4.991, -73.829, 180], [-5.594, -74.648, 185], [-6.212, -75.361, 190], [-6.839, -75.988, 195], [-7.473, -76.585, 200], [-8.11, -77.112, 205], [-8.746, -77.643, 210], [-9.39, -78.276, 215], [-10.084, -78.857, 220], [-10.834, -79.202, 225], [-11.638, -79.482, 230], [-12.494, -79.728, 235], [-13.403, -79.909, 240], [-14.363, -79.94, 245], [-15.372, -79.741, 250], [-16.431, -80.808, 255], [-17.538, -81.439, 260], [-18.692, -82.115, 265], [-19.891, -82.649, 270], [-21.136, -83.164, 275], [-22.425, -83.737, 280], [-23.757, -84.556, 285], [-25.13, -85.528, 290], [-26.545, -86.231, 295], [-28, -86.545, 300], [-29.623, -86.847, 305], [-31.494, -87.128, 310], [-33.541, -87.525, 315], [-35.689, -88.041, 320], [-37.867, -88.52, 325], [-40, -88.973, 330], [-42.167, -89.394, 335], [-44.462, -90.06, 340], [-46.841, -91.159, 345], [-49.258, -92.587, 350], [-51.668, -93.842, 355], [-54.023, -94.941, 360], [-56.28, -95.988, 365], [-58.392, -96.917, 370], [-60.314, -97.924, 375], [-62, -99.193, 380], [-63.593, -100.591, 385], [-65.234, -101.912, 390], [-66.869, -103.123, 395], [-68.447, -104.34, 400], [-69.913, -105.62, 405], [-71.212, -107.052, 410], [-72.288, -108.608, 415], [-73.081, -110.099, 420], [-73.535, -111.43, 425], [-73.592, -112.701, 430], [-73.29, -114.035, 435], [-72.724, -115.503, 440], [-71.913, -117.05, 445], [-70.884, -118.629, 450], [-69.661, -120.163, 455], [-68.271, -121.74, 460], [-66.74, -123.455, 465], [-65.098, -125.185, 470], [-63.37, -126.787, 475], [-61.585, -128.371, 480], [-59.429, -129.888, 485], [-56.652, -131.13, 490], [-53.379, -132.06, 495], [-49.732, -132.85, 500], [-45.829, -133.53, 505], [-41.786, -133.967, 510], [-37.713, -134.161, 515], [-33.72, -134.165, 520], [-29.914, -133.722, 525], [-26.404, -133.768, 530], [-23.302, -134.446, 535], [-20.727, -135.654, 540], [-18.441, -137.053, 545], [-16.122, -138.677, 550], [-13.769, -140.411, 555], [-11.381, -142.038, 560], [-8.961, -143.428, 565], [-6.513, -144.766, 570], [-4.041, -146.233, 575], [-1.549, -147.543, 580], [0.959, -148.706, 585], [3.479, -149.929, 590], [6.006, -151.349, 595], [8.536, -154.163, 600], [11.04, -156.082, 605], [13.481, -157.81, 610], [15.852, -159.258, 615], [18.146, -160.649, 620], [20.361, -162.181, 625], [22.5, -163.469, 630], [24.57, -164.577, 635], [26.584, -165.678, 640], [28.557, -166.977, 645], [30.505, -168.257, 650], [32.441, -169.69, 655], [34.375, -171.197, 660], [36.314, -173.072, 665], [38.258, -175.525, 670], [40.205, -178.05, 675], [42.15, -180.418, 680], [44.086, -182.903, 685], [46.006, -185.469, 690], [47.903, -187.926, 695], [49.767, -190.228, 700], [51.59, -192.213, 705], [53.365, -194.178, 710], [55.082, -196.152, 715], [56.756, -197.444, 720], [58.419, -198.223, 725], [60.049, -198.354, 730], [61.624, -204.577, 735], [63.123, -206.82, 740], [64.527, -208.895, 745], [65.821, -210.748, 750], [66.993, -212.75, 755], [68.035, -214.71, 760], [68.938, -216.47, 765], [69.701, -218.311, 770], [70.318, -220.263, 775], [70.785, -222.31, 780], [71.098, -224.521, 785], [71.25, -226.616, 790], [71.233, -228.502, 795], [71.039, -230.44, 800], [70.723, -232.386, 805], [70.345, -234.346, 810], [69.898, -236.301, 815], [69.38, -238.245, 820], [68.784, -240.198, 825], [68.108, -242.105, 830], [67.345, -243.996, 835], [66.492, -245.894, 840], [65.543, -247.752, 845], [63.94, -249.567, 850], [60.885, -251.411, 855], [56.98, -253.238, 860], [52.859, -254.817, 865], [49.049, -256.255, 870], [45.035, -257.5, 875], [40.731, -258.48, 880], [36.258, -259.054, 885], [31.738, -259.828, 890], [27.296, -260.852, 895], [23.061, -261.755, 900], [19.157, -262.681, 905], [15.339, -263.775, 910], [11.462, -264.798, 915], [7.542, -265.694, 920], [3.594, -266.671, 925], [-0.363, -267.67, 930], [-4.311, -268.598, 935], [-8.233, -269.572, 940], [-12.11, -270.582, 945], [-15.924, -271.539, 950], [-19.658, -272.373, 955], [-23.292, -273.104, 960], [-26.809, -273.897, 965], [-30.194, -274.812, 970], [-33.498, -275.821, 975], [-36.778, -276.909, 980], [-40.022, -277.89, 985], [-43.223, -278.72, 990], [-46.376, -279.435, 995], [-49.481, -279.986, 1e3], [-52.54, -280.388, 1005], [-55.556, -280.781, 1010], [-58.528, -281.349, 1015], [-61.453, -281.924, 1020], [-64.325, -282.389, 1025], [-67.133, -282.833, 1030], [-69.841, -285.081, 1035], [-72.423, -286.25, 1040], [-74.885, -287.369, 1045], [-77.233, -288.588, 1050], [-79.47, -289.845, 1055], [-81.602, -291.074, 1060], [-83.632, -292.383, 1065], [-85.564, -293.883, 1070], [-87.402, -295.516, 1075], [-89.152, -297.08, 1080], [-90.818, -298.423, 1085], [-92.405, -299.703, 1090], [-93.922, -301.108, 1095], [-95.378, -302.616, 1100], [-96.732, -304.105, 1105], [-97.941, -305.554, 1110], [-99.016, -306.977, 1115], [-99.972, -308.4, 1120], [-100.826, -309.826, 1125], [-101.596, -311.202, 1130], [-102.297, -312.499, 1135], [-102.939, -313.777, 1140], [-103.531, -315.13, 1145], [-104.076, -316.505, 1150], [-104.574, -317.79, 1155], [-105.022, -318.906, 1160], [-105.415, -319.933, 1165], [-105.75, -321.009, 1170], [-105.966, -322.139, 1175], [-106.01, -323.253, 1180], [-105.89, -324.38, 1185], [-105.612, -325.56, 1190], [-105.184, -326.773, 1195], [-104.612, -327.953, 1200], [-103.905, -329.069, 1205], [-103.071, -330.163, 1210], [-102.117, -331.284, 1215], [-101.055, -332.518, 1220], [-99.896, -333.821, 1225], [-98.654, -335.06, 1230], [-97.348, -336.106, 1235], [-95.998, -336.918, 1240], [-94.628, -337.9, 1245], [-93.261, -339.296, 1250], [-91.924, -340.801, 1255], [-90.603, -342.168, 1260], [-89.268, -343.584, 1265], [-87.883, -345.049, 1270], [-86.415, -346.451, 1275], [-84.829, -347.919, 1280], [-83.09, -349.311, 1285], [-81.161, -350.621, 1290], [-78.949, -351.957, 1295], [-76.492, -353.142, 1300], [-73.953, -354.245, 1305], [-71.492, -355.27, 1310], [-69.034, -356.289, 1315], [-66.438, -357.346, 1320], [-63.764, -358.331, 1325], [-61.071, -359.317, 1330], [-58.417, -360.334, 1335], [-55.857, -361.442, 1340], [-53.444, -363.258, 1345], [-51.226, -364.905, 1350], [-49.247, -365.722, 1355], [-47.548, -366.172, 1360], [-45.959, -366.592, 1365], [-44.271, -367.45, 1370], [-42.473, -369.036, 1375], [-40.558, -371.034, 1380], [-38.523, -372.803, 1385], [-36.372, -374.143, 1390], [-34.112, -374.82, 1395], [-31.752, -375.055, 1400], [-29.304, -375.164, 1405], [-26.781, -375.559, 1410], [-24.195, -376.394, 1415], [-21.56, -377.689, 1420], [-18.89, -379.146, 1425], [-16.197, -380.271, 1430], [-13.495, -380.939, 1435], [-10.797, -381.326, 1440], [-8.116, -381.432, 1445], [-5.463, -381.436, 1450], [-2.849, -381.935, 1455], [-0.282, -383.032, 1460], [2.234, -384.755, 1465], [4.696, -386.851, 1470], [7.111, -388.605, 1475], [9.484, -389.752, 1480], [11.826, -390.504, 1485], [14.147, -390.974, 1490], [16.458, -391.586, 1495], [18.764, -392.664, 1500], [21.07, -393.974, 1505], [23.374, -395.525, 1510], [25.675, -397.055, 1515], [27.967, -398.108, 1520], [30.242, -398.656, 1525], [32.496, -398.654, 1530], [34.719, -398.62, 1535], [36.903, -399.082, 1540], [39.042, -400.012, 1545], [41.128, -401.237, 1550], [43.151, -402.314, 1555], [45.106, -404.347, 1560], [46.984, -405.101, 1565], [48.779, -405.405, 1570], [50.486, -405.616, 1575], [52.101, -406.44, 1580], [53.624, -407.908, 1585], [55.057, -410.457, 1590], [56.275, -412.564, 1595], [57.178, -413.756, 1600], [57.811, -415.363, 1605], [58.216, -416.75, 1610], [58.438, -417.905, 1615], [58.518, -419.219, 1620], [58.492, -420.759, 1625], [58.395, -422.498, 1630], [58.26, -424.907, 1635], [58.117, -427.823, 1640], [57.995, -430.716, 1645], [57.924, -433.637, 1650], [57.931, -436.522, 1655], [58.046, -439.3, 1660], [58.176, -442.172, 1665], [58.223, -445.122, 1670], [58.203, -448.02, 1675], [58.131, -450.859, 1680], [58.022, -453.692, 1685], [57.894, -456.532, 1690], [57.76, -459.475, 1695], [57.638, -462.126, 1700], [57.544, -463.852, 1705], [57.494, -464.53, 1710], [57.504, -464.302, 1715], [57.538, -467.545, 1720], [57.486, -468.975, 1725], [57.347, -470.607, 1730], [57.12, -472.42, 1735], [56.809, -474.401, 1740], [56.418, -476.553, 1745], [55.949, -478.686, 1750], [55.408, -480.809, 1755], [54.799, -482.941, 1760], [54.128, -485.13, 1765], [53.4, -487.292, 1770], [52.619, -489.397, 1775], [51.792, -491.49, 1780], [50.923, -493.46, 1785], [50.018, -495.511, 1790], [49.081, -497.571, 1795], [48.118, -499.717, 1800], [47.134, -501.899, 1805], [46.133, -503.94, 1810], [45.119, -505.957, 1815], [44.094, -508.025, 1820], [43.06, -510.06, 1825], [42.015, -512.005, 1830], [40.927, -513.923, 1835], [39.763, -515.824, 1840], [38.521, -517.92, 1845], [37.199, -520.365, 1850], [35.796, -522.921, 1855], [34.312, -525.591, 1860], [32.748, -528.327, 1865], [31.107, -531.172, 1870], [29.395, -534.112, 1875], [27.618, -537.166, 1880], [25.783, -540.437, 1885], [23.895, -543.691, 1890], [21.963, -546.984, 1895], [19.994, -550.18, 1900], [17.995, -553.024, 1905], [15.974, -555.796, 1910], [13.938, -558.53, 1915], [11.894, -561.072, 1920], [9.849, -563.318, 1925], [7.809, -565.432, 1930], [5.781, -567.552, 1935], [3.767, -569.48, 1940], [1.772, -571.218, 1945], [-0.204, -572.801, 1950], [-2.164, -574.23, 1955], [-4.11, -575.62, 1960], [-6.045, -576.912, 1965], [-7.973, -578.17, 1970], [-9.923, -579.315, 1975], [-11.928, -580.147, 1980], [-13.987, -580.798, 1985], [-16.094, -581.489, 1990], [-18.242, -582.117, 1995], [-20.423, -582.672, 2e3], [-22.628, -583.199, 2005], [-24.845, -584.357, 2010], [-27.065, -585.313, 2015], [-29.276, -586.245, 2020], [-31.469, -587.174, 2025], [-33.631, -588.059, 2030], [-35.753, -588.855, 2035], [-37.824, -589.517, 2040], [-39.835, -590.163, 2045], [-41.774, -590.669, 2050], [-43.636, -591.094, 2055], [-45.414, -591.417, 2060], [-47.016, -592.085, 2065], [-48.37, -593.089, 2070], [-49.503, -594.265, 2075], [-50.45, -595.52, 2080], [-51.245, -598.53, 2085], [-51.924, -599.479, 2090], [-52.521, -600.739, 2095], [-53.069, -602.037, 2100], [-53.595, -602.644, 2105], [-54.125, -602.856, 2110], [-54.68, -603.18, 2115], [-55.282, -604.103, 2120], [-55.947, -605.587, 2125], [-56.695, -606.864, 2130], [-57.544, -607.558, 2135], [-58.51, -607.751, 2140], [-59.513, -607.888, 2145], [-60.459, -608.534, 2150], [-61.339, -609.758, 2155], [-62.15, -611.008, 2160], [-62.884, -611.596, 2165], [-63.538, -611.861, 2170], [-64.106, -612.467, 2175], [-64.585, -612.95, 2180], [-64.974, -613.384, 2185], [-65.273, -613.847, 2190], [-65.487, -614.281, 2195], [-65.621, -614.703, 2200], [-65.682, -615.089, 2205], [-65.681, -615.412, 2210], [-65.626, -615.737, 2215], [-65.524, -616.088, 2220], [-65.384, -616.403, 2225], [-65.211, -616.687, 2230], [-65.01, -616.947, 2235], [-64.785, -617.173, 2240], [-64.538, -617.389, 2245], [-64.273, -617.598, 2250], [-63.992, -617.807, 2255], [-63.698, -618.021, 2260], [-63.394, -618.243, 2265], [-63.082, -618.455, 2270], [-62.764, -618.65, 2275], [-62.445, -618.829, 2280], [-62.127, -618.991, 2285], [-61.815, -619.13, 2290], [-61.512, -619.235, 2295], [-61.225, -619.344, 2300], [-60.96, -619.478, 2305], [-60.724, -619.615, 2310], [-60.522, -619.732, 2315], [-60.358, -619.847, 2320]], ways: { vent: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.857, 30], [0, -1.337, 35], [0, -2.209, 40], [0, -3.881, 45], [0, -6.311, 50], [0, -9.322, 55], [0, -12.822, 60], [0, -16.516, 65], [0, -20.212, 70], [0, -23.895, 75], [0, -27.559, 80], [0, -31.198, 85], [0, -34.803, 90], [0, -38.37, 95], [0, -41.891, 100], [0, -45.36, 105], [0, -48.771, 110], [-0.033, -52.117, 115], [-0.131, -55.38, 120], [-0.289, -58.441, 125], [-0.503, -61.142, 130], [-0.771, -63.47, 135], [-1.089, -65.451, 140], [-1.453, -67.054, 145], [-1.86, -68.416, 150], [-2.305, -69.539, 155], [-2.786, -70.491, 160], [-3.299, -71.331, 165], [-3.839, -72.096, 170], [-4.404, -72.97, 175], [-4.991, -73.829, 180], [-5.594, -74.648, 185], [-6.212, -75.361, 190], [-6.839, -75.988, 195], [-7.473, -76.585, 200], [-8.11, -77.112, 205], [-8.746, -77.643, 210], [-9.39, -78.276, 215], [-10.084, -78.857, 220], [-10.834, -79.202, 225], [-11.638, -79.482, 230], [-12.494, -79.728, 235], [-13.403, -79.909, 240], [-14.363, -79.94, 245], [-15.372, -79.741, 250], [-16.431, -80.808, 255], [-17.538, -81.439, 260], [-18.692, -82.115, 265], [-19.891, -82.649, 270], [-21.136, -83.164, 275], [-22.425, -83.737, 280], [-23.757, -84.556, 285], [-25.13, -85.528, 290], [-26.545, -86.231, 295], [-28, -86.545, 300], [-29.623, -86.847, 305], [-31.494, -87.128, 310], [-33.541, -87.525, 315], [-35.689, -88.041, 320], [-37.867, -88.52, 325], [-40, -88.973, 330], [-42.167, -89.394, 335], [-44.462, -90.06, 340], [-46.841, -91.159, 345], [-49.258, -92.587, 350], [-51.668, -93.842, 355], [-54.023, -94.941, 360], [-56.28, -95.988, 365], [-58.392, -96.917, 370], [-60.314, -97.924, 375], [-62, -99.193, 380], [-63.593, -100.591, 385], [-65.234, -101.912, 390], [-66.869, -103.123, 395], [-68.447, -104.34, 400], [-69.913, -105.62, 405], [-71.212, -107.052, 410], [-72.288, -108.608, 415], [-73.081, -110.099, 420], [-73.535, -111.43, 425], [-73.592, -112.701, 430], [-73.29, -114.035, 435], [-72.724, -115.503, 440], [-71.913, -117.05, 445], [-70.884, -118.629, 450], [-69.661, -120.163, 455], [-68.271, -121.74, 460], [-66.74, -123.455, 465], [-65.098, -125.185, 470], [-63.37, -126.787, 475], [-61.585, -128.371, 480], [-59.429, -129.888, 485], [-56.652, -131.13, 490], [-53.379, -132.06, 495], [-49.732, -132.85, 500], [-45.829, -133.53, 505], [-41.786, -133.967, 510], [-37.713, -134.161, 515], [-33.72, -134.165, 520], [-29.914, -133.722, 525], [-26.404, -133.768, 530], [-23.302, -134.446, 535], [-20.727, -135.654, 540], [-18.441, -137.053, 545], [-16.122, -138.677, 550], [-13.769, -140.411, 555], [-11.381, -142.038, 560], [-8.961, -143.428, 565], [-6.513, -144.766, 570], [-4.041, -146.233, 575], [-1.549, -147.543, 580], [0.959, -148.706, 585], [3.479, -149.929, 590], [6.006, -151.349, 595], [8.536, -154.163, 600], [11.04, -156.082, 605], [13.481, -157.81, 610], [15.852, -159.258, 615], [18.146, -160.649, 620], [20.361, -162.181, 625], [22.5, -163.469, 630], [24.57, -164.577, 635], [26.584, -165.678, 640], [28.557, -166.977, 645], [30.505, -168.257, 650], [32.441, -169.69, 655], [34.375, -171.197, 660], [36.314, -173.072, 665], [38.258, -175.525, 670], [40.205, -178.05, 675], [42.15, -180.418, 680], [44.086, -182.903, 685], [46.006, -185.469, 690], [47.903, -187.926, 695], [49.767, -190.228, 700], [51.59, -192.213, 705], [53.365, -194.178, 710], [55.082, -196.152, 715], [56.756, -197.444, 720], [58.419, -198.223, 725], [60.049, -198.354, 730], [61.624, -204.577, 735], [63.123, -206.82, 740], [64.527, -208.895, 745], [65.821, -210.748, 750], [66.993, -212.75, 755], [68.035, -214.71, 760], [68.938, -216.47, 765], [69.701, -218.311, 770], [70.318, -220.263, 775], [70.785, -222.31, 780], [71.098, -224.521, 785], [71.25, -226.616, 790], [71.233, -228.502, 795], [71.039, -230.44, 800], [70.723, -232.386, 805], [70.345, -234.346, 810], [69.898, -236.301, 815], [69.38, -238.245, 820], [68.784, -240.198, 825], [68.108, -242.105, 830], [67.345, -243.996, 835], [66.492, -245.894, 840], [65.543, -247.752, 845], [63.94, -249.567, 850], [60.885, -251.411, 855], [56.98, -253.238, 860], [52.859, -254.817, 865], [49.049, -256.255, 870], [45.035, -257.5, 875], [40.731, -258.48, 880], [36.258, -259.054, 885], [31.738, -259.828, 890], [27.296, -260.852, 895], [23.061, -261.755, 900], [19.157, -262.681, 905], [15.339, -263.775, 910], [11.462, -264.798, 915], [7.542, -265.694, 920], [3.594, -266.671, 925], [-0.363, -267.67, 930], [-4.311, -268.598, 935], [-8.233, -269.572, 940], [-12.11, -270.582, 945], [-15.924, -271.539, 950], [-19.658, -272.373, 955], [-23.292, -273.104, 960], [-26.809, -273.897, 965], [-30.194, -274.812, 970], [-33.498, -275.821, 975], [-36.778, -276.909, 980], [-40.022, -277.89, 985], [-43.223, -278.72, 990], [-46.376, -279.435, 995], [-49.481, -279.986, 1e3], [-52.54, -280.388, 1005], [-55.556, -280.781, 1010], [-58.528, -281.349, 1015], [-61.453, -281.924, 1020], [-64.325, -282.389, 1025], [-67.133, -282.833, 1030], [-69.841, -285.081, 1035], [-72.423, -286.25, 1040], [-74.885, -287.369, 1045], [-77.233, -288.588, 1050], [-79.47, -289.845, 1055], [-81.602, -291.074, 1060], [-83.632, -292.383, 1065], [-85.564, -293.883, 1070], [-87.402, -295.516, 1075], [-89.152, -297.08, 1080], [-90.818, -298.423, 1085], [-92.405, -299.703, 1090], [-93.922, -301.108, 1095], [-95.378, -302.616, 1100], [-96.732, -304.105, 1105], [-97.941, -305.554, 1110], [-99.016, -306.977, 1115], [-99.972, -308.4, 1120], [-100.826, -309.826, 1125], [-101.596, -311.202, 1130], [-102.297, -312.499, 1135], [-102.939, -313.777, 1140], [-103.531, -315.13, 1145], [-104.076, -316.505, 1150], [-104.574, -317.79, 1155], [-105.022, -318.906, 1160], [-105.415, -319.933, 1165], [-105.75, -321.009, 1170], [-105.966, -322.139, 1175], [-106.01, -323.253, 1180], [-105.89, -324.38, 1185], [-105.612, -325.56, 1190], [-105.184, -326.773, 1195], [-104.612, -327.953, 1200], [-103.905, -329.069, 1205], [-103.071, -330.163, 1210], [-102.117, -331.284, 1215], [-101.055, -332.518, 1220], [-99.896, -333.821, 1225], [-98.654, -335.06, 1230], [-97.348, -336.106, 1235], [-95.998, -336.918, 1240], [-94.628, -337.9, 1245], [-93.261, -339.296, 1250], [-91.924, -340.801, 1255], [-90.603, -342.168, 1260], [-89.268, -343.584, 1265], [-87.883, -345.049, 1270], [-86.415, -346.451, 1275], [-84.829, -347.919, 1280], [-83.09, -349.311, 1285], [-81.161, -350.621, 1290], [-78.949, -351.957, 1295], [-76.492, -353.142, 1300], [-73.953, -354.245, 1305], [-71.492, -355.27, 1310], [-69.034, -356.289, 1315], [-66.438, -357.346, 1320], [-63.764, -358.331, 1325], [-61.071, -359.317, 1330], [-58.417, -360.334, 1335], [-55.857, -361.442, 1340], [-53.444, -363.258, 1345], [-51.226, -364.905, 1350], [-49.247, -365.722, 1355], [-47.548, -366.172, 1360], [-45.959, -366.592, 1365], [-44.271, -367.45, 1370], [-42.473, -369.036, 1375], [-40.558, -371.034, 1380], [-38.523, -372.803, 1385], [-36.372, -374.143, 1390], [-34.112, -374.82, 1395], [-31.752, -375.055, 1400], [-29.304, -375.164, 1405], [-26.781, -375.559, 1410], [-24.195, -376.394, 1415], [-21.56, -377.689, 1420], [-18.89, -379.146, 1425], [-16.197, -380.271, 1430], [-13.495, -380.939, 1435], [-10.797, -381.326, 1440], [-8.116, -381.432, 1445], [-5.463, -381.436, 1450], [-2.849, -381.935, 1455], [-0.282, -383.032, 1460], [2.234, -384.755, 1465], [4.696, -386.851, 1470], [7.111, -388.605, 1475], [9.484, -389.752, 1480], [11.826, -390.504, 1485], [14.147, -390.974, 1490], [16.458, -391.586, 1495], [18.764, -392.664, 1500], [21.07, -393.974, 1505], [23.374, -395.525, 1510], [25.675, -397.055, 1515], [27.967, -398.108, 1520], [30.242, -398.656, 1525], [32.496, -398.654, 1530], [34.719, -398.62, 1535], [36.903, -399.082, 1540], [39.042, -400.012, 1545], [41.128, -401.237, 1550], [43.151, -402.314, 1555], [45.106, -404.347, 1560], [46.984, -405.101, 1565], [48.779, -405.405, 1570], [50.486, -405.616, 1575], [52.101, -406.44, 1580], [53.624, -407.908, 1585], [55.057, -410.457, 1590], [56.275, -412.564, 1595], [57.178, -413.756, 1600], [57.811, -415.363, 1605], [58.216, -416.75, 1610], [58.438, -417.905, 1615], [58.518, -419.219, 1620], [58.492, -420.759, 1625], [58.395, -422.498, 1630], [58.26, -424.907, 1635], [58.117, -427.823, 1640], [57.995, -430.716, 1645], [57.924, -433.637, 1650], [57.931, -436.522, 1655], [58.046, -439.3, 1660], [58.176, -442.172, 1665], [58.223, -445.122, 1670], [58.203, -448.02, 1675], [58.131, -450.859, 1680], [58.022, -453.692, 1685], [57.894, -456.532, 1690], [57.76, -459.475, 1695], [57.638, -462.126, 1700], [57.544, -463.852, 1705], [57.494, -464.53, 1710], [57.504, -464.302, 1715], [57.538, -467.545, 1720], [57.486, -468.975, 1725], [57.347, -470.607, 1730], [57.12, -472.42, 1735], [56.809, -474.401, 1740], [56.418, -476.553, 1745], [55.949, -478.686, 1750], [55.408, -480.809, 1755], [54.799, -482.941, 1760], [54.128, -485.13, 1765], [53.4, -487.292, 1770], [52.619, -489.397, 1775], [51.792, -491.49, 1780], [50.923, -493.46, 1785], [50.018, -495.511, 1790], [49.081, -497.571, 1795], [48.118, -499.717, 1800], [47.134, -501.899, 1805], [46.133, -503.94, 1810], [45.119, -505.957, 1815], [44.094, -508.025, 1820], [43.06, -510.06, 1825], [42.015, -512.005, 1830], [40.927, -513.923, 1835], [39.763, -515.824, 1840], [38.521, -517.92, 1845], [37.199, -520.365, 1850], [35.796, -522.921, 1855], [34.312, -525.591, 1860], [32.748, -528.327, 1865], [31.107, -531.172, 1870], [29.395, -534.112, 1875], [27.618, -537.166, 1880], [25.783, -540.437, 1885], [23.895, -543.691, 1890], [21.963, -546.984, 1895], [19.994, -550.18, 1900], [17.995, -553.024, 1905], [15.974, -555.796, 1910], [13.938, -558.53, 1915], [11.894, -561.072, 1920], [9.849, -563.318, 1925], [7.809, -565.432, 1930], [5.781, -567.552, 1935], [3.767, -569.48, 1940], [1.772, -571.218, 1945], [-0.204, -572.801, 1950], [-2.164, -574.23, 1955], [-4.11, -575.62, 1960], [-6.045, -576.912, 1965], [-7.973, -578.17, 1970], [-9.923, -579.315, 1975], [-11.928, -580.147, 1980], [-13.987, -580.798, 1985], [-16.094, -581.489, 1990], [-18.242, -582.117, 1995], [-20.423, -582.672, 2e3], [-22.628, -583.199, 2005], [-24.845, -584.357, 2010], [-27.065, -585.313, 2015], [-29.276, -586.245, 2020], [-31.469, -587.174, 2025], [-33.631, -588.059, 2030], [-35.753, -588.855, 2035], [-37.824, -589.517, 2040], [-39.835, -590.163, 2045], [-41.774, -590.669, 2050], [-43.636, -591.094, 2055], [-45.414, -591.417, 2060], [-47.016, -592.085, 2065], [-48.37, -593.089, 2070], [-49.503, -594.265, 2075], [-50.45, -595.52, 2080], [-51.245, -598.53, 2085], [-51.924, -599.479, 2090], [-52.521, -600.739, 2095], [-53.069, -602.037, 2100], [-53.595, -602.644, 2105], [-54.125, -602.856, 2110], [-54.68, -603.18, 2115], [-55.282, -604.103, 2120], [-55.947, -605.587, 2125], [-56.695, -606.864, 2130], [-57.544, -607.558, 2135], [-58.51, -607.751, 2140], [-59.513, -607.888, 2145], [-60.459, -608.534, 2150], [-61.339, -609.758, 2155], [-62.15, -611.008, 2160], [-62.884, -611.596, 2165], [-63.538, -611.861, 2170], [-64.106, -612.467, 2175], [-64.585, -612.95, 2180], [-64.974, -613.384, 2185], [-65.273, -613.847, 2190], [-65.487, -614.281, 2195], [-65.621, -614.703, 2200], [-65.682, -615.089, 2205], [-65.681, -615.412, 2210], [-65.626, -615.737, 2215], [-65.524, -616.088, 2220], [-65.384, -616.403, 2225], [-65.211, -616.687, 2230], [-65.01, -616.947, 2235], [-64.785, -617.173, 2240], [-64.538, -617.389, 2245], [-64.273, -617.598, 2250], [-63.992, -617.807, 2255], [-63.698, -618.021, 2260], [-63.394, -618.243, 2265], [-63.082, -618.455, 2270], [-62.764, -618.65, 2275], [-62.445, -618.829, 2280], [-62.127, -618.991, 2285], [-61.815, -619.13, 2290], [-61.512, -619.235, 2295], [-61.225, -619.344, 2300], [-60.96, -619.478, 2305], [-60.724, -619.615, 2310], [-60.522, -619.732, 2315], [-60.358, -619.847, 2320]], ember: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.857, 30], [0, -1.337, 35], [0, -2.209, 40], [0, -3.881, 45], [0, -6.311, 50], [0, -9.322, 55], [0, -12.822, 60], [0, -16.516, 65], [0, -20.212, 70], [0, -23.895, 75], [0, -27.559, 80], [0, -31.198, 85], [0, -34.803, 90], [0, -38.37, 95], [0, -41.891, 100], [0, -45.36, 105], [0, -48.771, 110], [0.031, -52.117, 115], [0.121, -55.38, 120], [0.267, -58.441, 125], [0.468, -61.142, 130], [0.72, -63.47, 135], [1.02, -65.447, 140], [1.365, -67.043, 145], [1.753, -68.404, 150], [2.181, -69.528, 155], [2.646, -70.488, 160], [3.145, -71.339, 165], [3.676, -72.107, 170], [4.236, -73.01, 175], [4.822, -73.928, 180], [5.431, -74.779, 185], [6.06, -75.524, 190], [6.707, -76.19, 195], [7.368, -76.826, 200], [8.042, -77.309, 205], [8.725, -77.81, 210], [9.446, -78.378, 215], [10.324, -78.94, 220], [11.353, -79.403, 225], [12.512, -79.568, 230], [13.781, -79.536, 235], [15.139, -79.607, 240], [16.566, -79.723, 245], [18.04, -79.501, 250], [19.541, -80.569, 255], [21.048, -81.115, 260], [22.542, -81.662, 265], [24, -82.68, 270], [25.446, -83.679, 275], [26.917, -84.337, 280], [28.417, -84.697, 285], [29.95, -85.202, 290], [31.517, -85.81, 295], [33.123, -86.378, 300], [34.772, -86.92, 305], [36.465, -87.428, 310], [38.207, -87.769, 315], [40, -87.947, 320], [41.893, -88.22, 325], [43.912, -89.03, 330], [46.029, -90.561, 335], [48.215, -92.315, 340], [50.444, -93.707, 345], [52.686, -94.901, 350], [54.914, -96.116, 355], [57.098, -97.372, 360], [59.213, -98.724, 365], [61.228, -100.145, 370], [63.175, -101.469, 375], [65.257, -102.722, 380], [67.443, -104.04, 385], [69.673, -105.446, 390], [71.889, -106.983, 395], [74.036, -108.66, 400], [76.057, -110.257, 405], [77.898, -111.63, 410], [79.505, -112.938, 415], [80.827, -114.38, 420], [81.812, -115.887, 425], [82.408, -117.338, 430], [82.81, -118.856, 435], [83.247, -120.549, 440], [83.723, -122.362, 445], [84.237, -124.176, 450], [84.789, -125.948, 455], [85.377, -127.712, 460], [85.997, -129.491, 465], [86.646, -131.255, 470], [87.322, -132.979, 475], [88.021, -134.732, 480], [88.74, -136.578, 485], [89.478, -138.455, 490], [90.235, -140.219, 495], [91.011, -141.918, 500], [91.813, -143.619, 505], [92.65, -145.203, 510], [93.533, -146.535, 515], [94.479, -147.718, 520], [95.298, -148.948, 525], [95.827, -150.319, 530], [96.119, -151.7, 535], [96.221, -152.928, 540], [96.174, -153.957, 545], [96.016, -154.898, 550], [95.779, -155.838, 555], [95.493, -156.784, 560], [95.186, -157.702, 565], [94.885, -158.61, 570], [94.616, -159.523, 575], [94.407, -160.427, 580], [94.283, -161.288, 585], [94.27, -162.105, 590], [94.042, -162.803, 595], [93.346, -163.321, 600], [92.318, -163.698, 605], [91.097, -163.944, 610], [89.823, -164.051, 615], [88.639, -163.768, 620], [87.692, -162.496, 625], [87.134, -161.92, 630], [87.12, -162.821, 635], [87.813, -164.518, 640], [88.937, -166.261, 645], [90.111, -168.051, 650], [91.339, -169.67, 655], [92.621, -171.087, 660], [93.953, -172.672, 665], [95.326, -174.564, 670], [96.729, -176.469, 675], [98.146, -178.229, 680], [99.561, -179.99, 685], [100.957, -181.748, 690], [102.315, -183.488, 695], [103.619, -185.313, 700], [104.848, -187.119, 705], [105.986, -188.936, 710], [107.015, -190.677, 715], [107.915, -191.808, 720], [108.67, -192.034, 725], [109.262, -191.428, 730], [109.675, -197.282, 735], [109.894, -199.308, 740], [109.761, -201.525, 745], [109.167, -203.953, 750], [108.177, -206.455, 755], [106.859, -209.048, 760], [105.282, -211.733, 765], [103.519, -214.38, 770], [101.641, -216.816, 775], [99.723, -219.319, 780], [97.834, -221.784, 785], [96.044, -224.158, 790], [94.423, -226.494, 795], [93.039, -228.692, 800], [91.765, -230.814, 805], [90.443, -232.92, 810], [89.095, -234.997, 815], [87.739, -237.077, 820], [86.395, -239.121, 825], [85.085, -241.168, 830], [83.827, -243.21, 835], [82.641, -245.323, 840], [81.547, -247.341, 845], [81.092, -249.067, 850], [82.03, -250.511, 855], [83.756, -251.739, 860], [85.625, -252.823, 865], [87.096, -254.097, 870], [88.66, -255.693, 875], [90.374, -257.588, 880], [92.083, -259.527, 885], [93.638, -261.034, 890], [94.888, -262.496, 895], [95.689, -263.901, 900], [95.911, -265.318, 905], [95.788, -266.779, 910], [95.472, -268.191, 915], [94.968, -269.536, 920], [94.288, -270.865, 925], [93.438, -272.172, 930], [92.431, -273.464, 935], [91.275, -274.738, 940], [89.982, -276.013, 945], [88.562, -277.327, 950], [87.024, -278.63, 955], [85.379, -279.841, 960], [83.637, -280.94, 965], [81.806, -282.097, 970], [79.941, -283.386, 975], [78.089, -284.689, 980], [76.249, -285.965, 985], [74.413, -287.198, 990], [72.573, -288.369, 995], [70.713, -289.487, 1e3], [68.818, -290.599, 1005], [66.873, -291.732, 1010], [64.862, -292.905, 1015], [62.776, -294.095, 1020], [60.606, -295.267, 1025], [58.35, -296.452, 1030], [56.006, -297.639, 1035], [53.576, -298.808, 1040], [51.063, -299.98, 1045], [48.471, -301.172, 1050], [45.803, -302.417, 1055], [43.065, -303.687, 1060], [40.244, -304.859, 1065], [37.339, -305.878, 1070], [34.368, -306.875, 1075], [31.349, -307.787, 1080], [28.301, -308.589, 1085], [25.239, -309.258, 1090], [22.181, -309.792, 1095], [19.138, -310.313, 1100], [16.121, -310.943, 1105], [13.134, -311.495, 1110], [10.18, -313.213, 1115], [7.255, -314.39, 1120], [4.355, -315.402, 1125], [1.475, -316.511, 1130], [-1.388, -317.799, 1135], [-4.232, -319.043, 1140], [-7.162, -320.173, 1145], [-10.268, -321.171, 1150], [-13.522, -322.137, 1155], [-16.895, -323.254, 1160], [-20.355, -324.363, 1165], [-23.869, -325.286, 1170], [-27.407, -326.281, 1175], [-30.933, -327.394, 1180], [-34.416, -328.509, 1185], [-37.823, -329.62, 1190], [-41.12, -330.715, 1195], [-44.276, -331.79, 1200], [-47.482, -332.855, 1205], [-50.882, -333.836, 1210], [-54.367, -334.764, 1215], [-57.831, -335.776, 1220], [-61.167, -336.867, 1225], [-64.275, -337.893, 1230], [-67.054, -338.844, 1235], [-69.409, -339.925, 1240], [-71.244, -341.179, 1245], [-72.469, -342.235, 1250], [-72.991, -343.204, 1255], [-72.948, -344.229, 1260], [-72.773, -345.291, 1265], [-72.48, -346.408, 1270], [-72.072, -347.56, 1275], [-71.549, -348.681, 1280], [-70.912, -349.871, 1285], [-70.161, -351.126, 1290], [-68.298, -352.37, 1295], [-64.869, -353.6, 1300], [-60.681, -354.724, 1305], [-56.543, -355.67, 1310], [-52.989, -356.777, 1315], [-49.371, -358.323, 1320], [-45.65, -360.036, 1325], [-41.887, -361.455, 1330], [-38.14, -362.645, 1335], [-34.469, -363.839, 1340], [-30.925, -365.182, 1345], [-27.56, -366.434, 1350], [-24.42, -367.453, 1355], [-21.548, -368.398, 1360], [-18.78, -369.383, 1365], [-15.923, -370.479, 1370], [-12.978, -371.655, 1375], [-9.951, -372.783, 1380], [-6.854, -373.977, 1385], [-3.702, -375.342, 1390], [-0.517, -376.62, 1395], [2.679, -377.688, 1400], [5.862, -378.69, 1405], [9.004, -379.654, 1410], [12.081, -380.486, 1415], [15.065, -381.108, 1420], [17.93, -381.714, 1425], [20.65, -382.457, 1430], [23.292, -383.216, 1435], [25.932, -383.89, 1440], [28.559, -384.334, 1445], [31.159, -384.495, 1450], [33.723, -386.282, 1455], [36.243, -387.456, 1460], [38.714, -388.684, 1465], [41.134, -389.825, 1470], [43.508, -390.945, 1475], [45.843, -392.111, 1480], [48.149, -393.249, 1485], [50.437, -394.322, 1490], [52.717, -395.406, 1495], [54.994, -396.548, 1500], [57.116, -397.643, 1505], [58.949, -398.668, 1510], [60.528, -399.724, 1515], [61.883, -400.914, 1520], [63.044, -402.124, 1525], [64.039, -403.202, 1530], [64.897, -404.193, 1535], [65.647, -405.203, 1540], [66.317, -406.189, 1545], [66.934, -407.097, 1550], [67.529, -407.993, 1555], [68.128, -408.926, 1560], [68.617, -409.913, 1565], [68.876, -410.905, 1570], [68.926, -411.85, 1575], [68.792, -412.715, 1580], [68.499, -413.538, 1585], [68.078, -414.383, 1590], [67.56, -415.204, 1595], [66.984, -415.986, 1600], [66.387, -416.83, 1605], [65.809, -417.735, 1610], [65.286, -418.444, 1615], [64.854, -419.305, 1620], [64.546, -420.503, 1625], [64.391, -422.066, 1630], [64.297, -424.421, 1635], [64.159, -427.246, 1640], [63.986, -430.048, 1645], [63.785, -432.857, 1650], [63.561, -435.726, 1655], [63.322, -438.617, 1660], [63.073, -441.573, 1665], [62.822, -444.646, 1670], [62.574, -447.542, 1675], [62.337, -450.295, 1680], [62.115, -453.18, 1685], [61.917, -456.131, 1690], [61.748, -459.082, 1695], [61.616, -461.713, 1700], [61.526, -463.4, 1705], [61.486, -464.051, 1710], [61.504, -463.891, 1715], [61.538, -467.207, 1720], [61.486, -468.767, 1725], [61.347, -470.461, 1730], [61.12, -472.225, 1735], [60.809, -474.188, 1740], [60.418, -476.361, 1745], [59.949, -478.497, 1750], [59.408, -480.613, 1755], [58.799, -482.713, 1760], [58.128, -484.83, 1765], [57.4, -486.94, 1770], [56.619, -489.005, 1775], [55.792, -491.136, 1780], [54.923, -493.2, 1785], [54.018, -495.329, 1790], [53.081, -497.469, 1795], [52.118, -499.621, 1800], [51.134, -501.807, 1805], [50.133, -503.876, 1810], [49.119, -505.924, 1815], [48.094, -508.023, 1820], [47.06, -510.088, 1825], [46.015, -511.944, 1830], [44.965, -513.796, 1835], [43.911, -515.697, 1840], [42.848, -517.754, 1845], [41.769, -520.119, 1850], [40.667, -522.701, 1855], [39.54, -525.469, 1860], [38.383, -528.289, 1865], [37.195, -531.073, 1870], [35.978, -534.036, 1875], [34.733, -537.128, 1880], [33.462, -540.299, 1885], [32.168, -543.513, 1890], [30.853, -546.739, 1895], [29.521, -549.92, 1900], [28.173, -552.8, 1905], [26.814, -555.556, 1910], [25.446, -558.145, 1915], [24.072, -560.615, 1920], [22.695, -562.906, 1925], [21.315, -564.894, 1930], [19.935, -566.779, 1935], [18.555, -568.5, 1940], [17.172, -570.133, 1945], [15.783, -571.647, 1950], [14.381, -573.049, 1955], [12.96, -574.386, 1960], [11.511, -575.621, 1965], [10.027, -576.906, 1970], [8.829, -578.259, 1975], [8.108, -579.207, 1980], [7.671, -579.948, 1985], [7.327, -580.629, 1990], [6.89, -581.263, 1995], [6.172, -582.044, 2e3], [4.988, -582.779, 2005], [3.155, -583.346, 2010], [0.825, -584.971, 2015], [-1.698, -586.19, 2020], [-4.372, -587.374, 2025], [-7.157, -588.47, 2030], [-10.013, -589.649, 2035], [-12.9, -590.927, 2040], [-15.776, -592.003, 2045], [-18.604, -592.956, 2050], [-21.346, -593.775, 2055], [-23.965, -594.545, 2060], [-26.431, -595.341, 2065], [-28.713, -596.381, 2070], [-30.876, -597.446, 2075], [-32.998, -598.427, 2080], [-35.082, -599.357, 2085], [-37.131, -600.193, 2090], [-39.145, -600.981, 2095], [-41.122, -601.748, 2100], [-43.059, -602.452, 2105], [-44.947, -603.264, 2110], [-46.774, -603.974, 2115], [-48.528, -604.653, 2120], [-50.193, -605.452, 2125], [-51.756, -606.179, 2130], [-53.2, -606.909, 2135], [-54.51, -607.639, 2140], [-55.715, -608.295, 2145], [-56.851, -608.995, 2150], [-57.913, -609.804, 2155], [-58.896, -610.596, 2160], [-59.794, -611.217, 2165], [-60.602, -611.797, 2170], [-61.317, -612.452, 2175], [-61.935, -612.964, 2180], [-62.456, -613.408, 2185], [-62.882, -613.86, 2190], [-63.215, -614.282, 2195], [-63.463, -614.69, 2200], [-63.633, -615.069, 2205], [-63.735, -615.401, 2210], [-63.779, -615.732, 2215], [-63.773, -616.078, 2220], [-63.725, -616.393, 2225], [-63.641, -616.677, 2230], [-63.525, -616.939, 2235], [-63.384, -617.173, 2240], [-63.219, -617.391, 2245], [-63.034, -617.601, 2250], [-62.833, -617.811, 2255], [-62.619, -618.026, 2260], [-62.394, -618.24, 2265], [-62.162, -618.443, 2270], [-61.925, -618.64, 2275], [-61.688, -618.822, 2280], [-61.454, -618.986, 2285], [-61.227, -619.127, 2290], [-61.013, -619.233, 2295], [-60.818, -619.343, 2300], [-60.649, -619.48, 2305], [-60.512, -619.616, 2310], [-60.414, -619.731, 2315], [-60.358, -619.847, 2320]], tooth: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.857, 30], [0, -1.337, 35], [0, -2.209, 40], [0, -3.881, 45], [0, -6.311, 50], [0, -9.322, 55], [0, -12.822, 60], [0, -16.516, 65], [0, -20.212, 70], [0, -23.895, 75], [0, -27.559, 80], [0, -31.198, 85], [0, -34.803, 90], [0, -38.37, 95], [0, -41.891, 100], [0, -45.36, 105], [0, -48.771, 110], [0, -52.117, 115], [0, -55.38, 120], [0, -58.441, 125], [0, -61.142, 130], [0, -63.47, 135], [0, -65.45, 140], [0, -67.052, 145], [0, -68.42, 150], [0, -69.553, 155], [0, -70.527, 160], [0, -71.37, 165], [0, -72.089, 170], [0, -72.984, 175], [0, -73.895, 180], [0, -74.8, 185], [0, -75.624, 190], [0, -76.174, 195], [0, -76.686, 200], [0, -77.284, 205], [0, -77.878, 210], [0, -78.644, 215], [0, -79.323, 220], [0, -79.686, 225], [0, -80.006, 230], [0, -80.402, 235], [0, -80.674, 240], [0, -80.647, 245], [0, -80.32, 250], [0, -81.474, 255], [0, -81.967, 260], [0, -82.498, 265], [0, -83.101, 270], [0, -83.673, 275], [0, -84.256, 280], [0, -84.89, 285], [0, -85.554, 290], [0, -86.307, 295], [0, -87.229, 300], [0, -88.03, 305], [0, -88.38, 310], [0, -88.513, 315], [0, -88.576, 320], [0, -88.766, 325], [0, -89.085, 330], [0, -89.562, 335], [0, -90.147, 340], [0, -90.599, 345], [0, -90.905, 350], [0, -91.134, 355], [0, -91.238, 360], [0, -91.264, 365], [0, -91.262, 370], [0, -91.263, 375], [0, -91.089, 380], [1e-3, -90.776, 385], [2e-3, -90.542, 390], [6e-3, -90.466, 395], [0.013, -90.363, 400], [0.028, -91.078, 405], [0.055, -92.93, 410], [0.115, -94.438, 415], [0.274, -95.995, 420], [0.534, -97.631, 425], [0.884, -99.332, 430], [1.317, -101.114, 435], [1.821, -102.996, 440], [2.383, -104.971, 445], [2.988, -107.008, 450], [3.621, -109.161, 455], [4.264, -111.398, 460], [4.918, -113.6, 465], [5.596, -115.778, 470], [6.301, -117.998, 475], [7.033, -120.232, 480], [7.795, -122.381, 485], [8.589, -124.468, 490], [9.42, -126.577, 495], [10.295, -128.71, 500], [11.223, -131.141, 505], [12.217, -133.492, 510], [13.296, -135.446, 515], [14.479, -136.909, 520], [15.856, -138.262, 525], [17.499, -139.669, 530], [19.396, -141.174, 535], [21.529, -142.823, 540], [23.878, -144.449, 545], [26.414, -145.856, 550], [29.106, -147.111, 555], [31.919, -148.213, 560], [34.819, -149.154, 565], [37.768, -149.877, 570], [40.729, -150.436, 575], [43.664, -150.998, 580], [46.535, -151.625, 585], [49.305, -152.264, 590], [51.935, -152.881, 595], [54.389, -153.45, 600], [56.63, -153.833, 605], [58.584, -155.875, 610], [60.167, -157.151, 615], [61.399, -158.495, 620], [62.308, -159.989, 625], [62.926, -161.622, 630], [63.29, -163.276, 635], [63.442, -165.122, 640], [63.426, -166.972, 645], [63.286, -168.704, 650], [63.066, -170.425, 655], [62.806, -172.177, 660], [62.54, -174.212, 665], [62.3, -176.469, 670], [62.111, -178.74, 675], [61.998, -181.017, 680], [61.985, -183.22, 685], [62.092, -185.326, 690], [62.342, -187.427, 695], [62.755, -189.455, 700], [63.352, -191.481, 705], [64.154, -193.612, 710], [65.183, -195.64, 715], [66.424, -197.097, 720], [67.794, -197.767, 725], [69.251, -197.688, 730], [70.756, -203.894, 735], [72.273, -206.081, 740], [73.764, -208.14, 745], [75.199, -210.153, 750], [76.547, -211.887, 755], [77.784, -213.597, 760], [78.887, -215.478, 765], [79.834, -217.412, 770], [80.604, -219.458, 775], [81.177, -221.574, 780], [81.531, -223.707, 785], [81.642, -225.793, 790], [81.487, -227.794, 795], [81.039, -229.819, 800], [80.274, -231.862, 805], [79.229, -233.919, 810], [77.969, -236.024, 815], [76.558, -238.058, 820], [75.064, -240.01, 825], [73.55, -242.005, 830], [72.084, -243.991, 835], [70.729, -245.945, 840], [69.55, -247.823, 845], [68.624, -249.634, 850], [67.958, -251.351, 855], [67.473, -253.007, 860], [67.082, -254.533, 865], [66.694, -255.94, 870], [66.216, -257.196, 875], [65.552, -258.386, 880], [64.741, -259.485, 885], [63.869, -260.495, 890], [62.912, -261.478, 895], [61.855, -262.5, 900], [60.681, -263.435, 905], [59.384, -264.417, 910], [57.958, -265.514, 915], [56.399, -266.653, 920], [54.708, -267.674, 925], [52.883, -268.702, 930], [50.926, -269.869, 935], [48.836, -270.978, 940], [46.615, -271.99, 945], [44.263, -272.893, 950], [41.781, -273.443, 955], [39.169, -273.501, 960], [36.32, -273.573, 965], [33.162, -274.138, 970], [29.748, -275.169, 975], [26.127, -275.858, 980], [22.348, -276.989, 985], [18.453, -278.22, 990], [14.481, -279.006, 995], [10.468, -279.57, 1e3], [6.449, -280.98, 1005], [2.456, -281.351, 1010], [-1.474, -282.186, 1015], [-5.304, -283.598, 1020], [-8.991, -285.149, 1025], [-12.489, -286.056, 1030], [-15.749, -286.668, 1035], [-18.72, -287.634, 1040], [-21.364, -288.532, 1045], [-23.701, -289.424, 1050], [-25.765, -290.564, 1055], [-27.591, -292.453, 1060], [-29.213, -293.825, 1065], [-30.663, -295.047, 1070], [-31.977, -296.11, 1075], [-33.188, -297.099, 1080], [-34.332, -298.477, 1085], [-35.444, -299.686, 1090], [-36.56, -300.174, 1095], [-37.722, -300.839, 1100], [-38.97, -301.867, 1105], [-40.353, -303.122, 1110], [-41.922, -304.013, 1115], [-43.732, -304.121, 1120], [-45.792, -304.035, 1125], [-48.057, -305.231, 1130], [-50.505, -307.766, 1135], [-53.107, -309.033, 1140], [-55.832, -310.054, 1145], [-58.645, -310.756, 1150], [-61.505, -311.992, 1155], [-64.373, -312.958, 1160], [-67.203, -314.398, 1165], [-69.954, -315.255, 1170], [-72.579, -316.746, 1175], [-75.036, -318.354, 1180], [-77.278, -319.799, 1185], [-79.262, -320.845, 1190], [-80.943, -321.491, 1195], [-82.276, -322.605, 1200], [-83.274, -323.681, 1205], [-83.995, -324.975, 1210], [-84.466, -326.895, 1215], [-84.715, -329.482, 1220], [-84.771, -332.284, 1225], [-84.667, -335.017, 1230], [-84.437, -336.847, 1235], [-84.12, -337.443, 1240], [-83.756, -338.498, 1245], [-83.389, -340.327, 1250], [-83.06, -342.031, 1255], [-82.831, -343.227, 1260], [-82.738, -344.397, 1265], [-82.749, -345.607, 1270], [-82.831, -346.808, 1275], [-82.951, -348.061, 1280], [-83.072, -349.312, 1285], [-83.161, -350.494, 1290], [-83.422, -351.728, 1295], [-84.021, -352.915, 1300], [-84.858, -353.882, 1305], [-85.834, -354.724, 1310], [-86.85, -355.559, 1315], [-87.807, -356.416, 1320], [-88.606, -357.44, 1325], [-89.145, -358.444, 1330], [-89.578, -359.972, 1335], [-90.089, -362.261, 1340], [-90.629, -364.512, 1345], [-91.14, -366.017, 1350], [-91.565, -366.497, 1355], [-91.839, -366.758, 1360], [-91.899, -367.016, 1365], [-91.683, -367.375, 1370], [-91.132, -367.992, 1375], [-90.189, -368.86, 1380], [-88.807, -369.925, 1385], [-86.941, -371.215, 1390], [-84.589, -372.61, 1395], [-81.82, -374.043, 1400], [-78.697, -375.538, 1405], [-75.286, -377.058, 1410], [-71.652, -378.628, 1415], [-67.862, -380.244, 1420], [-63.98, -381.712, 1425], [-60.073, -383.156, 1430], [-56.207, -384.64, 1435], [-52.447, -386.155, 1440], [-48.858, -387.566, 1445], [-45.506, -388.769, 1450], [-42.452, -389.901, 1455], [-39.757, -391.109, 1460], [-37.491, -392.247, 1465], [-35.641, -393.144, 1470], [-34.145, -393.998, 1475], [-32.932, -394.789, 1480], [-31.932, -395.493, 1485], [-31.073, -396.088, 1490], [-30.283, -396.898, 1495], [-29.496, -397.853, 1500], [-28.646, -398.862, 1505], [-27.673, -399.98, 1510], [-26.518, -401.092, 1515], [-25.126, -402.313, 1520], [-23.441, -403.61, 1525], [-21.41, -404.924, 1530], [-18.998, -406.274, 1535], [-16.244, -407.548, 1540], [-13.205, -408.696, 1545], [-9.934, -409.929, 1550], [-6.488, -411.285, 1555], [-2.922, -412.7, 1560], [0.709, -414.035, 1565], [4.351, -415.371, 1570], [7.951, -416.446, 1575], [11.458, -417.472, 1580], [14.823, -418.361, 1585], [18.002, -419.059, 1590], [20.952, -419.024, 1595], [23.637, -418.704, 1600], [26.018, -418.431, 1605], [28.062, -418.729, 1610], [29.904, -419.631, 1615], [31.709, -420.538, 1620], [33.481, -421.628, 1625], [35.217, -423.195, 1630], [36.915, -425.578, 1635], [38.57, -428.549, 1640], [40.176, -431.499, 1645], [41.725, -434.318, 1650], [43.212, -437.259, 1655], [44.628, -440.112, 1660], [45.966, -442.987, 1665], [47.22, -446.066, 1670], [48.382, -448.907, 1675], [49.444, -451.566, 1680], [50.4, -454.38, 1685], [51.242, -457.226, 1690], [51.963, -460.032, 1695], [52.556, -462.559, 1700], [53.014, -464.215, 1705], [53.33, -464.823, 1710], [53.5, -464.567, 1715], [53.538, -467.782, 1720], [53.486, -469.211, 1725], [53.347, -470.856, 1730], [53.12, -472.658, 1735], [52.809, -474.633, 1740], [52.418, -476.797, 1745], [51.949, -478.919, 1750], [51.408, -480.962, 1755], [50.799, -483.109, 1760], [50.128, -485.394, 1765], [49.4, -487.586, 1770], [48.619, -489.7, 1775], [47.792, -491.724, 1780], [46.923, -493.614, 1785], [46.018, -495.622, 1790], [45.081, -497.652, 1795], [44.118, -499.754, 1800], [43.134, -501.862, 1805], [42.133, -503.854, 1810], [41.119, -505.843, 1815], [40.094, -507.916, 1820], [39.06, -509.975, 1825], [38.015, -512.037, 1830], [36.986, -514.005, 1835], [35.991, -515.923, 1840], [35.02, -518.038, 1845], [34.058, -520.442, 1850], [33.095, -522.951, 1855], [32.12, -525.572, 1860], [31.125, -528.313, 1865], [30.101, -531.183, 1870], [29.045, -534.116, 1875], [27.951, -537.157, 1880], [26.816, -540.401, 1885], [25.636, -543.656, 1890], [24.408, -546.935, 1895], [23.13, -550.119, 1900], [21.798, -552.96, 1905], [20.41, -555.677, 1910], [18.961, -558.353, 1915], [17.449, -560.868, 1920], [15.871, -563.151, 1925], [14.223, -565.224, 1930], [12.531, -567.254, 1935], [10.823, -569.104, 1940], [9.098, -570.755, 1945], [7.352, -572.373, 1950], [5.58, -573.903, 1955], [3.773, -575.308, 1960], [1.925, -576.579, 1965], [0.027, -577.872, 1970], [-1.923, -579.141, 1975], [-3.928, -580.061, 1980], [-5.987, -580.775, 1985], [-8.094, -581.557, 1990], [-10.242, -582.266, 1995], [-12.423, -582.772, 2e3], [-14.628, -583.232, 2005], [-16.845, -584.479, 2010], [-19.065, -585.451, 2015], [-21.276, -586.4, 2020], [-23.469, -587.46, 2025], [-25.631, -588.549, 2030], [-27.753, -589.594, 2035], [-29.824, -590.418, 2040], [-31.835, -591.215, 2045], [-33.774, -591.951, 2050], [-35.636, -592.705, 2055], [-37.414, -593.51, 2060], [-39.106, -594.445, 2065], [-40.713, -595.469, 2070], [-42.241, -596.451, 2075], [-43.7, -597.464, 2080], [-45.1, -598.863, 2085], [-46.455, -599.67, 2090], [-47.775, -600.874, 2095], [-49.069, -602.154, 2100], [-50.341, -602.73, 2105], [-51.594, -602.916, 2110], [-52.825, -603.209, 2115], [-54.032, -604.113, 2120], [-55.209, -605.586, 2125], [-56.352, -606.86, 2130], [-57.454, -607.557, 2135], [-58.51, -607.751, 2140], [-59.513, -607.888, 2145], [-60.459, -608.534, 2150], [-61.339, -609.758, 2155], [-62.15, -611.008, 2160], [-62.884, -611.596, 2165], [-63.538, -611.861, 2170], [-64.106, -612.467, 2175], [-64.585, -612.95, 2180], [-64.974, -613.384, 2185], [-65.273, -613.847, 2190], [-65.487, -614.281, 2195], [-65.621, -614.703, 2200], [-65.682, -615.089, 2205], [-65.681, -615.412, 2210], [-65.626, -615.737, 2215], [-65.524, -616.088, 2220], [-65.384, -616.403, 2225], [-65.211, -616.687, 2230], [-65.01, -616.947, 2235], [-64.785, -617.173, 2240], [-64.538, -617.389, 2245], [-64.273, -617.598, 2250], [-63.992, -617.807, 2255], [-63.698, -618.021, 2260], [-63.394, -618.243, 2265], [-63.082, -618.455, 2270], [-62.764, -618.65, 2275], [-62.445, -618.829, 2280], [-62.127, -618.991, 2285], [-61.815, -619.13, 2290], [-61.512, -619.235, 2295], [-61.225, -619.344, 2300], [-60.96, -619.478, 2305], [-60.724, -619.615, 2310], [-60.522, -619.732, 2315], [-60.358, -619.847, 2320]] }, ice: [[[1352, -92.1, 6.2], [1386.9, -88.2, 6.2], [1421.7, -66.5, 6.2], [1456.6, -41.6, 6.2], [1491.4, -30.8, 6.2], [1526.3, -23, 6.2], [1561.1, -3.1, 6.2], [1596, 20.3, 6.2]]], halfWidth: [20, 22.46, 24.86, 27.24, 29.63, 32.07, 34.59, 37.22, 40, 43.13, 46.69, 50.55, 54.56, 58.59, 62.49, 66.12, 69.34, 72.01, 74, 75.58, 77.12, 78.6, 80.03, 81.37, 82.63, 83.79, 84.83, 85.75, 86.53, 87.15, 87.61, 87.9, 88, 88, 87.99, 87.98, 87.97, 87.96, 87.94, 87.92, 87.89, 87.86, 87.82, 87.79, 87.74, 87.7, 87.65, 87.59, 87.54, 87.47, 87.41, 87.34, 87.26, 87.18, 87.1, 87.01, 86.92, 86.82, 86.72, 86.61, 86.5, 86.38, 86.26, 86.13, 86, 85.66, 84.93, 83.85, 82.49, 80.87, 79.06, 77.09, 75.01, 72.86, 70.7, 68.57, 66.52, 64.59, 62.83, 61.28, 60, 58.84, 57.66, 56.46, 55.25, 54.06, 52.9, 51.79, 50.72, 49.73, 48.83, 48.03, 47.33, 46.77, 46.35, 46.09, 46, 46.08, 46.3, 46.62, 47.04, 47.5, 48, 48.5, 48.96, 49.38, 49.7, 49.92, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 49.77, 49.11, 48.11, 46.83, 45.34, 43.7, 42, 40.3, 38.66, 37.17, 35.89, 34.89, 34.23, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34.2, 34.77, 35.66, 36.81, 38.17, 39.7, 41.32, 43, 44.68, 46.3, 47.83, 49.19, 50.34, 51.23, 51.8, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 51.9, 51.61, 51.15, 50.54, 49.81, 48.98, 48.06, 47.07, 46.05, 45, 43.95, 42.93, 41.94, 41.02, 40.19, 39.46, 38.85, 38.39, 38.1, 38, 38.01, 38.03, 38.06, 38.1, 38.16, 38.22, 38.3, 38.38, 38.48, 38.58, 38.7, 38.82, 38.94, 39.08, 39.22, 39.37, 39.52, 39.67, 39.84, 40, 40.21, 40.51, 40.88, 41.33, 41.82, 42.37, 42.96, 43.58, 44.22, 44.87, 45.52, 46.17, 46.8, 47.4, 47.97, 48.5, 48.98, 49.39, 49.74, 50, 50.22, 50.43, 50.64, 50.84, 51.04, 51.24, 51.43, 51.61, 51.8, 51.97, 52.15, 52.32, 52.49, 52.65, 52.81, 52.96, 53.12, 53.27, 53.41, 53.55, 53.69, 53.83, 53.96, 54.09, 54.22, 54.35, 54.47, 54.59, 54.71, 54.82, 54.94, 55.05, 55.16, 55.26, 55.37, 55.47, 55.58, 55.68, 55.77, 55.87, 55.97, 56.06, 56.15, 56.25, 56.34, 56.43, 56.52, 56.61, 56.69, 56.78, 56.87, 56.95, 57.04, 57.12, 57.21, 57.3, 57.38, 57.47, 57.55, 57.64, 57.72, 57.81, 57.9, 57.99, 58.07, 58.16, 58.25, 58.34, 58.44, 58.53, 58.62, 58.72, 58.82, 58.92, 59.02, 59.12, 59.22, 59.33, 59.43, 59.54, 59.65, 59.77, 59.88, 60], gates: [{ position: [0, -34.803, 90], half: 13, yaw: 0 }, { position: [-7e-3, -77.878, 210], half: 15.7, yaw: 0 }, { position: [75.581, -241.906, 830], half: 26.2, yaw: -10.3 }, { position: [-79.776, -348.233, 1280], half: 25.8, yaw: 7.72 }, { position: [57.018, -456.62, 1690], half: 23, yaw: 5.49 }, { position: [32.801, -531.152, 1870], half: 28.4, yaw: -14.86 }, { position: [-2.583, -580, 1980], half: 31.8, yaw: -22.11 }, { position: [-63.702, -612.957, 2180], half: 34.4, yaw: -4.96 }], checkpoints: [{ position: [0, -0.257, 30], yaw: 0 }, { position: [-0.503, -60.542, 130], yaw: 0 }, { position: [-17.538, -80.839, 260], yaw: 0 }, { position: [-49.258, -91.987, 350], yaw: 0 }, { position: [-68.271, -121.14, 460], yaw: 5.2 }, { position: [-11.381, -141.438, 560], yaw: 20.54 }, { position: [34.375, -170.597, 660], yaw: 18.16 }, { position: [68.108, -241.505, 830], yaw: -10.3 }, { position: [-15.924, -270.939, 950], yaw: -27.76 }, { position: [-89.152, -296.48, 1080], yaw: -27.26 }, { position: [-84.829, -347.319, 1280], yaw: 7.72 }, { position: [-31.752, -374.455, 1400], yaw: 24.93 }, { position: [36.903, -398.482, 1540], yaw: 23.24 }, { position: [57.894, -455.932, 1690], yaw: 5.49 }, { position: [31.107, -530.572, 1870], yaw: -14.86 }, { position: [-16.094, -580.889, 1990], yaw: -23.05 }, { position: [-54.125, -602.256, 2110], yaw: -13.95 }], bells: [[0.024, -81.363, 404], [87.262, -129.232, 470], [-72.406, -117.191, 452], [93.952, -151.71, 560], [-67.133, -276.833, 1030], [-59.232, -302.792, 1140], [43.065, -301.687, 1060], [41.134, -386.825, 1470], [55.291, -469.235, 1756]], towers: [[214, -58, 5, 16], [300, 66, 6, 20], [820, 47, 5, 22], [822, -46, 5, 24], [1290, -40, 5, 20], [1650, 34, 5, 24], [1648, -74, 5, 22], [1960, -40, 6, 26]], houses: [], arches: [], rails: [{ id: "lift_wreck", kind: "cable", points: [[30.48, -146.798, 556], [31.774, -147.33, 559.029], [33.097, -147.839, 562.057], [34.451, -148.301, 565.086], [35.839, -148.699, 568.114], [37.265, -149.02, 571.143], [38.74, -149.264, 574.171], [40.285, -149.44, 577.2], [41.884, -149.562, 580.229], [43.518, -149.649, 583.257], [45.168, -149.714, 586.286], [46.817, -149.77, 589.314], [48.446, -149.827, 592.343], [50.036, -149.897, 595.371], [51.57, -149.995, 598.4], [53.029, -150.141, 601.429], [54.395, -150.362, 604.457], [55.648, -150.684, 607.486], [56.768, -151.132, 610.514], [57.769, -151.721, 613.543], [58.671, -152.451, 616.571], [59.492, -153.313, 619.6], [60.254, -154.283, 622.629], [60.977, -155.338, 625.657], [61.682, -156.452, 628.686], [62.392, -157.609, 631.714], [63.129, -158.8, 634.743], [63.905, -160.025, 637.771], [64.683, -161.287, 640.8], [65.459, -162.589, 643.829], [66.234, -163.932, 646.857], [67.007, -165.31, 649.886], [67.779, -166.712, 652.914], [68.549, -168.13, 655.943], [69.317, -169.554, 658.971], [70.081, -170.98, 662]] }, { id: "crust_rail", kind: "steel", points: [[64.455, -258.725, 884], [63.58, -259.373, 887.034], [62.667, -260.015, 890.069], [61.711, -260.644, 893.103], [60.712, -261.255, 896.138], [59.667, -261.843, 899.172], [58.585, -262.406, 902.207], [57.485, -262.944, 905.241], [56.365, -263.46, 908.276], [55.224, -263.956, 911.31], [54.06, -264.435, 914.345], [52.871, -264.9, 917.379], [51.657, -265.353, 920.414], [50.417, -265.798, 923.448], [49.149, -266.235, 926.483], [47.854, -266.666, 929.517], [46.531, -267.094, 932.552], [45.178, -267.521, 935.586], [43.796, -267.948, 938.621], [42.384, -268.377, 941.655], [40.941, -268.811, 944.69], [39.466, -269.251, 947.724], [37.96, -269.698, 950.759], [36.421, -270.153, 953.793], [34.849, -270.616, 956.828], [33.243, -271.087, 959.862], [31.59, -271.565, 962.897], [29.879, -272.047, 965.931], [28.12, -272.533, 968.966], [26.319, -273.022, 972], [24.486, -273.514, 975.034], [22.627, -274.008, 978.069], [20.75, -274.506, 981.103], [18.86, -275.009, 984.138], [16.965, -275.516, 987.172], [15.07, -276.029, 990.207], [13.179, -276.548, 993.241], [11.297, -277.075, 996.276], [9.428, -277.609, 999.31], [7.576, -278.153, 1002.345], [5.745, -278.706, 1005.379], [3.939, -279.269, 1008.414], [2.162, -279.845, 1011.448], [0.419, -280.435, 1014.483], [-1.286, -281.04, 1017.517], [-2.947, -281.662, 1020.552], [-4.57, -282.303, 1023.586], [-6.166, -282.964, 1026.621], [-7.737, -283.645, 1029.655], [-9.29, -284.344, 1032.69], [-10.826, -285.059, 1035.724], [-12.349, -285.787, 1038.759], [-13.864, -286.524, 1041.793], [-15.372, -287.268, 1044.828], [-16.878, -288.014, 1047.862], [-18.384, -288.761, 1050.897], [-19.894, -289.506, 1053.931], [-21.41, -290.249, 1056.966], [-22.935, -290.991, 1060]] }, { id: "steam_pipe", kind: "steel", points: [[-55.743, -359.939, 1336], [-55.017, -360.704, 1339.031], [-54.279, -361.583, 1342.062], [-53.528, -362.432, 1345.094], [-52.761, -363.221, 1348.125], [-51.975, -363.92, 1351.156], [-51.196, -364.515, 1354.188], [-50.493, -365.003, 1357.219], [-49.852, -365.399, 1360.25], [-49.259, -365.731, 1363.281], [-48.697, -366.03, 1366.312], [-48.151, -366.47, 1369.344], [-47.606, -367.169, 1372.375], [-47.048, -367.904, 1375.406], [-46.463, -368.604, 1378.438], [-45.838, -369.247, 1381.469], [-45.161, -369.831, 1384.5], [-44.421, -370.366, 1387.531], [-43.607, -370.872, 1390.562], [-42.708, -371.369, 1393.594], [-41.714, -371.869, 1396.625], [-40.616, -372.378, 1399.656], [-39.437, -372.9, 1402.688], [-38.229, -373.431, 1405.719], [-36.993, -373.972, 1408.75], [-35.732, -374.521, 1411.781], [-34.447, -375.075, 1414.812], [-33.139, -375.635, 1417.844], [-31.812, -376.198, 1420.875], [-30.466, -376.767, 1423.906], [-29.103, -377.338, 1426.938], [-27.725, -377.914, 1429.969], [-26.335, -378.492, 1433], [-24.933, -379.074, 1436.031], [-23.522, -379.658, 1439.062], [-22.102, -380.245, 1442.094], [-20.677, -380.834, 1445.125], [-19.247, -381.425, 1448.156], [-17.814, -382.017, 1451.188], [-16.378, -382.611, 1454.219], [-14.94, -383.206, 1457.25], [-13.5, -383.801, 1460.281], [-12.059, -384.398, 1463.312], [-10.614, -384.996, 1466.344], [-9.166, -385.594, 1469.375], [-7.699, -386.195, 1472.406], [-6.192, -386.798, 1475.438], [-4.646, -387.403, 1478.469], [-3.064, -388.011, 1481.5], [-1.447, -388.621, 1484.531], [0.201, -389.234, 1487.562], [1.879, -389.849, 1490.594], [3.584, -390.466, 1493.625], [5.313, -391.085, 1496.656], [7.063, -391.705, 1499.688], [8.828, -392.327, 1502.719], [10.605, -392.948, 1505.75], [12.389, -393.571, 1508.781], [14.175, -394.193, 1511.812], [15.956, -394.816, 1514.844], [17.727, -395.437, 1517.875], [19.483, -396.059, 1520.906], [21.216, -396.679, 1523.938], [22.921, -397.3, 1526.969], [24.59, -397.919, 1530]] }, { id: "spa_rail", kind: "steel", points: [[-24.538, -597.205, 2076], [-25.435, -597.697, 2079.077], [-26.309, -598.185, 2082.154], [-27.163, -598.667, 2085.231], [-28.001, -599.14, 2088.308], [-28.843, -599.601, 2091.385], [-29.828, -600.051, 2094.462], [-30.953, -600.489, 2097.538], [-32.182, -600.919, 2100.615], [-33.48, -601.34, 2103.692], [-34.811, -601.757, 2106.769], [-36.138, -602.17, 2109.846], [-37.425, -602.582, 2112.923], [-38.635, -602.995, 2116], [-39.731, -603.408, 2119.077], [-40.708, -603.822, 2122.154], [-41.644, -604.237, 2125.231], [-42.548, -604.653, 2128.308], [-43.42, -605.07, 2131.385], [-44.264, -605.486, 2134.462], [-45.08, -605.903, 2137.538], [-45.871, -606.319, 2140.615], [-46.638, -606.736, 2143.692], [-47.384, -607.153, 2146.769], [-48.109, -607.569, 2149.846], [-48.816, -607.986, 2152.923], [-49.507, -608.402, 2156]] }], decks: [], lips: [{ position: [33.29, -198.779, 729.6], side: -1 }, { position: [127.29, -187.117, 729.6], side: 1 }, { position: [22.509, -465.257, 1715.6], side: -1 }, { position: [92.509, -458.984, 1715.6], side: 1 }, { position: [-62.669, -580.895, 2009.6037854744068], side: -1 }, { position: [29.159, -580.784, 2009.9913754406434], side: 1 }, { position: [-20, -79.167, 249.20908659860916], side: -1 }, { position: [20, -79.307, 250.85760894378626], side: 1 }, { position: [-7.979, -90.123, 403.0933300319534], side: -1 }, { position: [8.021, -89.818, 403.0100895306538], side: 1 }, { position: [-8.454, -150.805, 597.6654619851629], side: -1 }, { position: [20.7, -152.748, 595.6777819283909], side: 1 }, { position: [34.102, -155.05, 603.72326468823], side: -1 }, { position: [66.623, -152.907, 607.3868609880884], side: 1 }, { position: [-73.214, -282.384, 1030.1450500175251], side: -1 }, { position: [-61.004, -282.29, 1029.766379933948], side: 1 }, { position: [6.148, -310.756, 1111.515647210301], side: -1 }, { position: [17.599, -310.929, 1112.8549369596176], side: 1 }, { position: [-65.719, -305.391, 1130.4745796122788], side: -1 }, { position: [-45.834, -305.382, 1130.784185233559], side: 1 }, { position: [25.834, -384.369, 1451.3093387294227], side: -1 }, { position: [37.81, -384.341, 1451.2622523512935], side: 1 }, { position: [-41.44, -392.203, 1474.812429068763], side: -1 }, { position: [-27.788, -393.469, 1474.0742176206127], side: 1 }, { position: [31.434, -403.586, 1555.64031024462], side: -1 }, { position: [57.236, -405.897, 1555.1373336863003], side: 1 }], sections: [{ name: "The Rim", start: 20, end: 150 }, { name: "The Bowl", start: 150, end: 340 }, { name: "Three Breaches", start: 340, end: 560 }, { name: "Black Steps", start: 560, end: 840 }, { name: "Lava River", start: 840, end: 1284 }, { name: "Ash Dunes", start: 1284, end: 1640 }, { name: "Geyser Gap", start: 1640, end: 1930 }, { name: "Hot Springs", start: 1930, end: 2320 }], at: [3e3, 0, 0], lava: [[[909, 34.5, 1], [927, 22.9, 6.7], [945, 11.5, 8.1], [963, 0.8, 8.1], [981, -10.9, 8.1], [999, -20.2, 8.1], [1017, -31.3, 8.1], [1035, -41.1, 8.1], [1053, -50.8, 8.1], [1071, -59.3, 8.1], [1089, -67.5, 8.1], [1107, -73.4, 8.1], [1125, -78.6, 7.5], [1143, -83.4, 5.1], [1161, -87.8, 2.8], [1179, -92.1, 1], [1197, -96.5, 1], [1215, -100.9, 0.4]], [[909, 78.2, 1.2], [927, 74, 7.3], [945, 67.3, 8.1], [963, 58.9, 8.1], [981, 51.7, 8.1], [999, 42.6, 8.1], [1017, 35.2, 8.1], [1035, 26.1, 8.1], [1053, 16.6, 8.1], [1071, 6.5, 8.1], [1089, -3, 8.1], [1107, -13.4, 8.1], [1125, -22.6, 8.1], [1143, -30.8, 8.1], [1161, -39.5, 8.1], [1179, -48.3, 5.3], [1197, -57.4, 2], [1215, -61.5, 0.4]], [[196.7, -62, 5.2], [207.1, -62, 10.5], [217.6, -62, 12.7], [228, -62, 13.3], [238.4, -62, 12.7], [248.9, -62, 10.5], [259.3, -62, 5.2]], [[203, 64, 5.6], [214.7, 64, 11.3], [226.3, 64, 13.6], [238, 64, 14.2], [249.7, 64, 13.6], [261.3, 64, 11.3], [273, 64, 5.6]], [[1435.5, 4.9, 4.2], [1440, 4.9, 5.9], [1444.5, 4.9, 4.2]], [[1481.1, -61.4, 4.5], [1486, -61.4, 6.3], [1490.9, -61.4, 4.5]], [[1526.8, 41.6, 2.9], [1530, 41.6, 4], [1533.2, 41.6, 2.9]]] };

  // ../Assets/Alpspace/Village/course.json
  var course_default2 = { hub: [0, 560, -1250], start: 28, finish: 2420, lip: 2085, line: [[0, -0.56, 20], [0.403, -0.661, 25], [0.797, -0.9, 30], [1.184, -1.49, 35], [1.566, -2.547, 40], [1.943, -4.522, 45], [2.318, -7.075, 50], [2.692, -9.695, 55], [3.066, -12.337, 60], [3.443, -14.995, 65], [3.824, -17.666, 70], [4.211, -20.347, 75], [4.605, -23.035, 80], [5.007, -25.726, 85], [5.42, -28.419, 90], [5.845, -31.091, 95], [6.284, -33.655, 100], [6.737, -36.03, 105], [7.208, -38.17, 110], [7.916, -40.051, 115], [9.065, -41.804, 120], [10.716, -44.287, 125], [12.806, -47.152, 130], [15.238, -49.803, 135], [17.918, -51.593, 140], [20.75, -52.853, 145], [23.638, -54.224, 150], [26.487, -55.735, 155], [29.201, -57.428, 160], [31.684, -58.955, 165], [33.728, -60.273, 170], [35.463, -61.558, 175], [37.177, -62.673, 180], [38.917, -63.387, 185], [40.726, -63.832, 190], [42.648, -64.223, 195], [44.729, -63.038, 200], [47.012, -68.411, 205], [49.5, -71.3, 210], [51.841, -72.367, 215], [53.986, -73.708, 220], [55.979, -75.036, 225], [57.868, -76.374, 230], [59.698, -77.656, 235], [61.515, -79.086, 240], [63.365, -80.476, 245], [65.248, -81.731, 250], [67.023, -82.865, 255], [68.876, -83.952, 260], [70.872, -85.077, 265], [73.077, -85.115, 270], [75.555, -84.863, 275], [78.372, -85.46, 280], [81.593, -87.189, 285], [85.283, -88.559, 290], [89.156, -89.765, 295], [92.856, -91.083, 300], [96.341, -92.061, 305], [99.569, -92.683, 310], [102.499, -100.588, 315], [105.087, -101.566, 320], [107.294, -102.497, 325], [109.077, -103.451, 330], [110.627, -104.504, 335], [112.156, -105.751, 340], [113.65, -106.576, 345], [115.093, -107.129, 350], [116.472, -107.829, 355], [117.774, -108.677, 360], [118.983, -109.366, 365], [120.086, -109.965, 370], [121.069, -110.786, 375], [121.918, -111.571, 380], [122.618, -120.514, 385], [123.155, -122.593, 390], [123.516, -124.907, 395], [123.686, -127.075, 400], [123.527, -128.693, 405], [122.938, -130.245, 410], [121.96, -132.006, 415], [120.632, -133.402, 420], [119.309, -134.59, 425], [118.27, -135.628, 430], [117.448, -136.46, 435], [116.773, -137.047, 440], [116.177, -137.684, 445], [115.593, -139.094, 450], [114.951, -140.778, 455], [114.184, -142.24, 460], [113.223, -143.22, 465], [112, -143.925, 470], [110.458, -144.438, 475], [108.603, -144.806, 480], [106.455, -144.546, 485], [104.038, -151.987, 490], [101.372, -151.012, 495], [98.481, -152.562, 500], [95.387, -154.176, 505], [92.111, -155.957, 510], [88.676, -157.579, 515], [85.103, -159.179, 520], [81.416, -160.644, 525], [77.635, -162.015, 530], [73.783, -162.367, 535], [69.883, -164.458, 540], [65.956, -166.942, 545], [61.979, -168.149, 550], [57.953, -168.527, 555], [53.94, -168.676, 560], [49.873, -168.121, 565], [45.684, -166.122, 570], [41.43, -173.201, 575], [37.168, -174.13, 580], [32.956, -175.686, 585], [28.85, -177.368, 590], [25.3, -178.887, 595], [22.548, -180.261, 600], [20.341, -181.605, 605], [18.428, -182.763, 610], [16.555, -183.725, 615], [14.472, -184.947, 620], [11.924, -186.494, 625], [8.66, -187.028, 630], [4.455, -188.297, 635], [0, -189.77, 640], [-4.457, -190.983, 645], [-9.038, -192.535, 650], [-13.682, -194.409, 655], [-18.326, -196.075, 660], [-22.907, -197.477, 665], [-27.364, -198.949, 670], [-31.634, -199.93, 675], [-35.655, -203.462, 680], [-39.364, -205.56, 685], [-42.699, -207.279, 690], [-45.599, -208.355, 695], [-48, -209.185, 700], [-50.129, -210.189, 705], [-52.239, -211.043, 710], [-54.308, -211.832, 715], [-56.314, -213.005, 720], [-58.235, -214.674, 725], [-60.047, -216.36, 730], [-61.73, -218.053, 735], [-63.26, -220.136, 740], [-64.616, -221.997, 745], [-65.775, -223.593, 750], [-66.715, -225.138, 755], [-67.414, -226.571, 760], [-67.85, -227.896, 765], [-68.672, -228.96, 770], [-70.337, -231.118, 775], [-72.567, -231.322, 780], [-75.098, -232.633, 785], [-77.67, -232.65, 790], [-80.02, -233.04, 795], [-81.887, -233.379, 800], [-83.009, -233.854, 805], [-83.123, -234.545, 810], [-81.969, -236.064, 815], [-79.978, -239.495, 820], [-77.811, -243.797, 825], [-75.55, -247.67, 830], [-73.278, -249.833, 835], [-71.074, -251.192, 840], [-68.841, -252.633, 845], [-66.908, -253.976, 850], [-65.575, -255.104, 855], [-64.602, -255.907, 860], [-63.751, -256.697, 865], [-62.781, -257.775, 870], [-61.454, -258.864, 875], [-59.53, -260.05, 880], [-56.77, -261.218, 885], [-52.944, -262.299, 890], [-48.069, -263.835, 895], [-42.406, -265.712, 900], [-36.226, -267.655, 905], [-29.802, -268.973, 910], [-23.404, -270.442, 915], [-17.304, -271.53, 920], [-11.774, -272.692, 925], [-7.084, -273.868, 930], [-3.277, -274.974, 935], [0.104, -276.138, 940], [3.215, -277.44, 945], [6.173, -278.605, 950], [9.094, -279.943, 955], [12.096, -280.915, 960], [15.295, -281.408, 965], [18.81, -281.84, 970], [22.756, -282.078, 975], [27.047, -280.735, 980], [31.487, -277.268, 985], [36.037, -274.101, 990], [40.656, -273.398, 995], [45.303, -283.38, 1e3], [49.938, -284.363, 1005], [54.52, -285.547, 1010], [59.123, -286.958, 1015], [64.127, -288.065, 1020], [69.546, -288.939, 1025], [75.331, -289.805, 1030], [81.305, -290.838, 1035], [87.287, -291.876, 1040], [93.099, -293.314, 1045], [98.561, -294.996, 1050], [103.854, -296.723, 1055], [109.186, -297.807, 1060], [114.428, -298.246, 1065], [119.449, -298.436, 1070], [124.116, -298.687, 1075], [128.299, -299.251, 1080], [131.866, -299.926, 1085], [134.686, -300.73, 1090], [136.84, -301.906, 1095], [138.507, -303.357, 1100], [139.703, -305.049, 1105], [140.444, -306.915, 1110], [140.92, -308.893, 1115], [141.332, -310.82, 1120], [141.713, -312.66, 1125], [142.099, -314.328, 1130], [142.524, -315.586, 1135], [143.021, -316.685, 1140], [143.626, -317.856, 1145], [144.372, -318.925, 1150], [145.339, -319.856, 1155], [146.538, -320.348, 1160], [147.897, -320.513, 1165], [149.348, -320.345, 1170], [150.82, -319.924, 1175], [152.244, -319.298, 1180], [153.549, -318.494, 1185], [154.667, -317.712, 1190], [155.387, -316.724, 1195], [155.529, -323.465, 1200], [155.062, -324.457, 1205], [153.957, -325.688, 1210], [152.317, -327.132, 1215], [150.299, -328.911, 1220], [147.945, -330.83, 1225], [145.301, -332.804, 1230], [142.41, -334.863, 1235], [139.318, -336.872, 1240], [136.067, -338.806, 1245], [132.704, -340.36, 1250], [129.271, -341.813, 1255], [125.813, -343.374, 1260], [122.374, -344.617, 1265], [119, -345.491, 1270], [115.373, -346.305, 1275], [111.201, -346.927, 1280], [106.561, -348.053, 1285], [101.533, -349.9, 1290], [96.194, -352.045, 1295], [90.623, -354.013, 1300], [84.899, -356.147, 1305], [79.099, -357.958, 1310], [73.302, -358.425, 1315], [67.587, -358.117, 1320], [62.032, -358.195, 1325], [56.716, -358.182, 1330], [51.716, -358.49, 1335], [46.967, -358.705, 1340], [42.422, -358.492, 1345], [38.184, -357.773, 1350], [34.067, -364.957, 1355], [29.899, -365.636, 1360], [25.799, -366.253, 1365], [21.888, -367.346, 1370], [18.285, -368.522, 1375], [15.111, -369.875, 1380], [12.484, -371.72, 1385], [10.33, -373.763, 1390], [8.537, -375.729, 1395], [7.173, -377.782, 1400], [6.304, -379.925, 1405], [6, -382.116, 1410], [6, -384.316, 1415], [6, -386.516, 1420], [6, -388.716, 1425], [6, -390.916, 1430], [6, -393.116, 1435], [6, -395.316, 1440], [6, -397.516, 1445], [6, -399.716, 1450], [6, -401.916, 1455], [6, -404.116, 1460], [6, -406.316, 1465], [6, -408.516, 1470], [6, -410.716, 1475], [6, -412.916, 1480], [6, -415.116, 1485], [6, -417.316, 1490], [6, -419.516, 1495], [6, -421.716, 1500], [6, -423.916, 1505], [6, -426.116, 1510], [6, -428.251, 1515], [6, -430.079, 1520], [6, -431.631, 1525], [6, -432.972, 1530], [6, -434.162, 1535], [6, -435.265, 1540], [6, -436.343, 1545], [6, -437.459, 1550], [6, -438.674, 1555], [6, -440.052, 1560], [6, -441.342, 1565], [6, -442.295, 1570], [6, -454.73, 1575], [6, -457.058, 1580], [6, -459.264, 1585], [6, -460.91, 1590], [5.583, -462.238, 1595], [4.938, -463.347, 1600], [4.556, -464.077, 1605], [4.317, -464.882, 1610], [4.099, -465.71, 1615], [3.781, -466.319, 1620], [3.244, -467.309, 1625], [2.366, -469.441, 1630], [1.027, -472.047, 1635], [-0.895, -474.39, 1640], [-3.033, -475.821, 1645], [-4.924, -476.902, 1650], [-6.927, -477.852, 1655], [-9.418, -478.555, 1660], [-12.393, -479.037, 1665], [-15.85, -479.685, 1670], [-19.785, -480.729, 1675], [-24.196, -481.698, 1680], [-28.929, -482.286, 1685], [-33.762, -483.443, 1690], [-38.584, -484.189, 1695], [-43.285, -485.106, 1700], [-47.758, -485.791, 1705], [-51.891, -486.092, 1710], [-55.576, -486.179, 1715], [-58.704, -500.717, 1720], [-61.485, -501.631, 1725], [-64.164, -502.669, 1730], [-66.678, -503.802, 1735], [-68.966, -505.383, 1740], [-70.919, -507.372, 1745], [-72.487, -509.336, 1750], [-73.699, -511.29, 1755], [-74.583, -513.26, 1760], [-75.167, -514.992, 1765], [-75.48, -516.486, 1770], [-75.551, -517.851, 1775], [-75.408, -518.922, 1780], [-75.079, -519.925, 1785], [-74.593, -520.759, 1790], [-73.959, -521.465, 1795], [-73.23, -521.948, 1800], [-72.386, -522.162, 1805], [-71.364, -521.675, 1810], [-70.19, -529.757, 1815], [-68.89, -530.236, 1820], [-67.489, -530.842, 1825], [-66.014, -531.964, 1830], [-64.489, -533.187, 1835], [-62.942, -534.403, 1840], [-61.397, -535.759, 1845], [-59.88, -537.098, 1850], [-58.419, -538.646, 1855], [-57.037, -540.479, 1860], [-55.477, -542.191, 1865], [-53.814, -543.654, 1870], [-52.324, -544.853, 1875], [-50.931, -545.709, 1880], [-49.554, -546.507, 1885], [-48.116, -547.35, 1890], [-46.539, -548.275, 1895], [-44.744, -549.401, 1900], [-42.653, -550.66, 1905], [-40.187, -551.959, 1910], [-37.627, -553.029, 1915], [-35.333, -554.097, 1920], [-33.354, -555.241, 1925], [-31.737, -554.983, 1930], [-30.224, -553.906, 1935], [-28.542, -553.875, 1940], [-26.712, -554.66, 1945], [-24.755, -561.138, 1950], [-22.694, -563.352, 1955], [-20.665, -565.182, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]], ways: { low: [[0, -0.56, 20], [0.403, -0.661, 25], [0.797, -0.9, 30], [1.184, -1.49, 35], [1.566, -2.547, 40], [1.943, -4.522, 45], [2.318, -7.075, 50], [2.692, -9.695, 55], [3.066, -12.337, 60], [3.443, -14.995, 65], [3.824, -17.666, 70], [4.211, -20.347, 75], [4.605, -23.035, 80], [5.007, -25.726, 85], [5.42, -28.419, 90], [5.845, -31.091, 95], [6.284, -33.655, 100], [6.737, -36.03, 105], [7.208, -38.17, 110], [7.916, -40.051, 115], [9.065, -41.804, 120], [10.716, -44.287, 125], [12.806, -47.152, 130], [15.238, -49.803, 135], [17.918, -51.593, 140], [20.75, -52.853, 145], [23.638, -54.224, 150], [26.487, -55.735, 155], [29.201, -57.428, 160], [31.684, -58.955, 165], [33.728, -60.273, 170], [35.463, -61.558, 175], [37.177, -62.673, 180], [38.917, -63.387, 185], [40.726, -63.832, 190], [42.648, -64.223, 195], [44.729, -63.038, 200], [47.012, -68.411, 205], [49.5, -71.3, 210], [51.841, -72.367, 215], [53.986, -73.708, 220], [55.979, -75.036, 225], [57.868, -76.374, 230], [59.698, -77.656, 235], [61.515, -79.086, 240], [63.365, -80.476, 245], [65.248, -81.731, 250], [67.023, -82.865, 255], [68.876, -83.952, 260], [70.872, -85.077, 265], [73.077, -85.115, 270], [75.555, -84.863, 275], [78.372, -85.46, 280], [81.593, -87.189, 285], [85.283, -88.559, 290], [89.156, -89.765, 295], [92.856, -91.083, 300], [96.341, -92.061, 305], [99.569, -92.683, 310], [102.499, -100.588, 315], [105.087, -101.566, 320], [107.294, -102.497, 325], [109.077, -103.451, 330], [110.627, -104.504, 335], [112.156, -105.751, 340], [113.65, -106.576, 345], [115.093, -107.129, 350], [116.472, -107.829, 355], [117.774, -108.677, 360], [118.983, -109.366, 365], [120.086, -109.965, 370], [121.069, -110.786, 375], [121.918, -111.571, 380], [122.618, -120.514, 385], [123.155, -122.593, 390], [123.516, -124.907, 395], [123.686, -127.075, 400], [123.527, -128.693, 405], [122.938, -130.245, 410], [121.96, -132.006, 415], [120.632, -133.402, 420], [119.309, -134.59, 425], [118.27, -135.628, 430], [117.448, -136.46, 435], [116.773, -137.047, 440], [116.177, -137.684, 445], [115.593, -139.094, 450], [114.951, -140.778, 455], [114.184, -142.24, 460], [113.223, -143.22, 465], [112, -143.925, 470], [110.458, -144.438, 475], [108.603, -144.806, 480], [106.455, -144.546, 485], [104.038, -151.987, 490], [101.372, -151.012, 495], [98.481, -152.562, 500], [95.387, -154.176, 505], [92.111, -155.957, 510], [88.676, -157.579, 515], [85.103, -159.179, 520], [81.416, -160.644, 525], [77.635, -162.015, 530], [73.783, -162.367, 535], [69.883, -164.458, 540], [65.956, -166.942, 545], [61.979, -168.149, 550], [57.953, -168.527, 555], [53.94, -168.676, 560], [49.873, -168.121, 565], [45.684, -166.122, 570], [41.43, -173.201, 575], [37.168, -174.13, 580], [32.956, -175.686, 585], [28.85, -177.368, 590], [25.3, -178.887, 595], [22.548, -180.261, 600], [20.341, -181.605, 605], [18.428, -182.763, 610], [16.555, -183.725, 615], [14.472, -184.947, 620], [11.924, -186.494, 625], [8.66, -187.028, 630], [4.455, -188.297, 635], [0, -189.77, 640], [-4.457, -190.983, 645], [-9.038, -192.535, 650], [-13.682, -194.409, 655], [-18.326, -196.075, 660], [-22.907, -197.477, 665], [-27.364, -198.949, 670], [-31.634, -199.93, 675], [-35.655, -203.462, 680], [-39.364, -205.56, 685], [-42.699, -207.279, 690], [-45.599, -208.355, 695], [-48, -209.185, 700], [-50.129, -210.189, 705], [-52.239, -211.043, 710], [-54.308, -211.832, 715], [-56.314, -213.005, 720], [-58.235, -214.674, 725], [-60.047, -216.36, 730], [-61.73, -218.053, 735], [-63.26, -220.136, 740], [-64.616, -221.997, 745], [-65.775, -223.593, 750], [-66.715, -225.138, 755], [-67.414, -226.571, 760], [-67.85, -227.896, 765], [-68.672, -228.96, 770], [-70.337, -231.118, 775], [-72.567, -231.322, 780], [-75.098, -232.633, 785], [-77.67, -232.65, 790], [-80.02, -233.04, 795], [-81.887, -233.379, 800], [-83.009, -233.854, 805], [-83.123, -234.545, 810], [-81.969, -236.064, 815], [-79.978, -239.495, 820], [-77.811, -243.797, 825], [-75.55, -247.67, 830], [-73.278, -249.833, 835], [-71.074, -251.192, 840], [-68.841, -252.633, 845], [-66.908, -253.976, 850], [-65.575, -255.104, 855], [-64.602, -255.907, 860], [-63.751, -256.697, 865], [-62.781, -257.775, 870], [-61.454, -258.864, 875], [-59.53, -260.05, 880], [-56.77, -261.218, 885], [-52.944, -262.299, 890], [-48.069, -263.835, 895], [-42.406, -265.712, 900], [-36.226, -267.655, 905], [-29.802, -268.973, 910], [-23.404, -270.442, 915], [-17.304, -271.53, 920], [-11.774, -272.692, 925], [-7.084, -273.868, 930], [-3.277, -274.974, 935], [0.104, -276.138, 940], [3.215, -277.44, 945], [6.173, -278.605, 950], [9.094, -279.943, 955], [12.096, -280.915, 960], [15.295, -281.408, 965], [18.81, -281.84, 970], [22.756, -282.078, 975], [27.047, -280.735, 980], [31.487, -277.268, 985], [36.037, -274.101, 990], [40.656, -273.398, 995], [45.303, -283.38, 1e3], [49.938, -284.363, 1005], [54.52, -285.547, 1010], [59.123, -286.958, 1015], [64.127, -288.065, 1020], [69.546, -288.939, 1025], [75.331, -289.805, 1030], [81.305, -290.838, 1035], [87.287, -291.876, 1040], [93.099, -293.314, 1045], [98.561, -294.996, 1050], [103.854, -296.723, 1055], [109.186, -297.807, 1060], [114.428, -298.246, 1065], [119.449, -298.436, 1070], [124.116, -298.687, 1075], [128.299, -299.251, 1080], [131.866, -299.926, 1085], [134.686, -300.73, 1090], [136.84, -301.906, 1095], [138.507, -303.357, 1100], [139.703, -305.049, 1105], [140.444, -306.915, 1110], [140.92, -308.893, 1115], [141.332, -310.82, 1120], [141.713, -312.66, 1125], [142.099, -314.328, 1130], [142.524, -315.586, 1135], [143.021, -316.685, 1140], [143.626, -317.856, 1145], [144.372, -318.925, 1150], [145.339, -319.856, 1155], [146.538, -320.348, 1160], [147.897, -320.513, 1165], [149.348, -320.345, 1170], [150.82, -319.924, 1175], [152.244, -319.298, 1180], [153.549, -318.494, 1185], [154.667, -317.712, 1190], [155.387, -316.724, 1195], [155.529, -323.465, 1200], [155.062, -324.457, 1205], [153.957, -325.688, 1210], [152.317, -327.132, 1215], [150.299, -328.911, 1220], [147.945, -330.83, 1225], [145.301, -332.804, 1230], [142.41, -334.863, 1235], [139.318, -336.872, 1240], [136.067, -338.806, 1245], [132.704, -340.36, 1250], [129.271, -341.813, 1255], [125.813, -343.374, 1260], [122.374, -344.617, 1265], [119, -345.491, 1270], [115.373, -346.305, 1275], [111.201, -346.927, 1280], [106.561, -348.053, 1285], [101.533, -349.9, 1290], [96.194, -352.045, 1295], [90.623, -354.013, 1300], [84.899, -356.147, 1305], [79.099, -357.958, 1310], [73.302, -358.425, 1315], [67.587, -358.117, 1320], [62.032, -358.195, 1325], [56.716, -358.182, 1330], [51.716, -358.49, 1335], [46.967, -358.705, 1340], [42.422, -358.492, 1345], [38.184, -357.773, 1350], [34.067, -364.957, 1355], [29.899, -365.636, 1360], [25.799, -366.253, 1365], [21.888, -367.346, 1370], [18.285, -368.522, 1375], [15.111, -369.875, 1380], [12.484, -371.72, 1385], [10.33, -373.763, 1390], [8.537, -375.729, 1395], [7.173, -377.782, 1400], [6.304, -379.925, 1405], [6, -382.116, 1410], [6, -384.316, 1415], [6, -386.516, 1420], [6, -388.716, 1425], [6, -390.916, 1430], [6, -393.116, 1435], [6, -395.316, 1440], [6, -397.516, 1445], [6, -399.716, 1450], [6, -401.916, 1455], [6, -404.116, 1460], [6, -406.316, 1465], [6, -408.516, 1470], [6, -410.716, 1475], [6, -412.916, 1480], [6, -415.116, 1485], [6, -417.316, 1490], [6, -419.516, 1495], [6, -421.716, 1500], [6, -423.916, 1505], [6, -426.116, 1510], [6, -428.251, 1515], [6, -430.079, 1520], [6, -431.631, 1525], [6, -432.972, 1530], [6, -434.162, 1535], [6, -435.265, 1540], [6, -436.343, 1545], [6, -437.459, 1550], [6, -438.674, 1555], [6, -440.052, 1560], [6, -441.342, 1565], [6, -442.295, 1570], [6, -454.73, 1575], [6, -457.058, 1580], [6, -459.264, 1585], [6, -460.91, 1590], [5.583, -462.238, 1595], [4.938, -463.347, 1600], [4.556, -464.077, 1605], [4.317, -464.882, 1610], [4.099, -465.71, 1615], [3.781, -466.319, 1620], [3.244, -467.309, 1625], [2.366, -469.441, 1630], [1.027, -472.047, 1635], [-0.895, -474.39, 1640], [-3.033, -475.821, 1645], [-4.924, -476.902, 1650], [-6.927, -477.852, 1655], [-9.418, -478.555, 1660], [-12.393, -479.037, 1665], [-15.85, -479.685, 1670], [-19.785, -480.729, 1675], [-24.196, -481.698, 1680], [-28.929, -482.286, 1685], [-33.762, -483.443, 1690], [-38.584, -484.189, 1695], [-43.285, -485.106, 1700], [-47.758, -485.791, 1705], [-51.891, -486.092, 1710], [-55.576, -486.179, 1715], [-58.704, -500.717, 1720], [-61.485, -501.631, 1725], [-64.164, -502.669, 1730], [-66.678, -503.802, 1735], [-68.966, -505.383, 1740], [-70.919, -507.372, 1745], [-72.487, -509.336, 1750], [-73.699, -511.29, 1755], [-74.583, -513.26, 1760], [-75.167, -514.992, 1765], [-75.48, -516.486, 1770], [-75.551, -517.851, 1775], [-75.408, -518.922, 1780], [-75.079, -519.925, 1785], [-74.593, -520.759, 1790], [-73.959, -521.465, 1795], [-73.23, -521.948, 1800], [-72.386, -522.162, 1805], [-71.364, -521.675, 1810], [-70.19, -529.757, 1815], [-68.89, -530.236, 1820], [-67.489, -530.842, 1825], [-66.014, -531.964, 1830], [-64.489, -533.187, 1835], [-62.942, -534.403, 1840], [-61.397, -535.759, 1845], [-59.88, -537.098, 1850], [-58.419, -538.646, 1855], [-57.037, -540.479, 1860], [-55.477, -542.191, 1865], [-53.814, -543.654, 1870], [-52.324, -544.853, 1875], [-50.931, -545.709, 1880], [-49.554, -546.507, 1885], [-48.116, -547.35, 1890], [-46.539, -548.275, 1895], [-44.744, -549.401, 1900], [-42.653, -550.66, 1905], [-40.187, -551.959, 1910], [-37.627, -553.029, 1915], [-35.333, -554.097, 1920], [-33.354, -555.241, 1925], [-31.737, -554.983, 1930], [-30.224, -553.906, 1935], [-28.542, -553.875, 1940], [-26.712, -554.66, 1945], [-24.755, -561.138, 1950], [-22.694, -563.352, 1955], [-20.665, -565.182, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]], high: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.901, 30], [0, -1.493, 35], [0, -2.551, 40], [0, -4.528, 45], [0, -7.084, 50], [0, -9.707, 55], [0, -12.352, 60], [0, -15.014, 65], [0, -17.689, 70], [0, -20.375, 75], [0, -23.069, 80], [0, -25.766, 85], [0, -28.466, 90], [0, -31.146, 95], [0, -33.718, 100], [0, -36.103, 105], [0, -38.253, 110], [0.219, -40.151, 115], [0.861, -41.796, 120], [2.021, -43.131, 125], [3.671, -44.455, 130], [5.752, -45.915, 135], [8.202, -47.301, 140], [10.959, -48.648, 145], [13.963, -50.07, 150], [17.152, -51.402, 155], [20.465, -52.591, 160], [23.842, -53.535, 165], [27.22, -54.614, 170], [30.786, -58.684, 175], [34.725, -61.811, 180], [38.979, -63.394, 185], [43.487, -63.857, 190], [48.191, -63.06, 195], [53.031, -59.884, 200], [57.948, -60.225, 205], [62.906, -60.923, 210], [67.895, -60.688, 215], [72.895, -68.155, 220], [77.886, -68.93, 225], [82.847, -70.175, 230], [87.76, -71.438, 235], [92.603, -72.775, 240], [97.356, -74.222, 245], [102, -75.847, 250], [106.936, -77.468, 255], [112.438, -78.982, 260], [118.29, -80.367, 265], [124.277, -81.248, 270], [130.185, -81.624, 275], [135.798, -81.896, 280], [140.903, -81.93, 285], [145.283, -81.781, 290], [149.155, -82.065, 295], [152.852, -82.816, 300], [156.331, -82.175, 305], [159.551, -81.17, 310], [162.47, -81.561, 315], [165.045, -83.81, 320], [167.236, -86.332, 325], [169, -87.711, 330], [170.529, -87.918, 335], [172.033, -88.318, 340], [173.499, -90.4, 345], [174.911, -93.244, 350], [176.257, -95.08, 355], [177.521, -95.504, 360], [178.689, -95.665, 365], [179.748, -97.112, 370], [180.682, -99.714, 375], [181.479, -101.938, 380], [182.123, -102.451, 385], [182.601, -101.933, 390], [182.898, -102.235, 395], [183, -104.185, 400], [182.769, -106.932, 405], [182.104, -108.519, 410], [181.045, -108.893, 415], [179.632, -110.538, 420], [177.907, -112.32, 425], [175.909, -114.448, 430], [173.68, -125.72, 435], [171.02, -127.971, 440], [167.777, -130.227, 445], [164.059, -132.608, 450], [159.978, -134.672, 455], [155.643, -136.526, 460], [151.166, -137.858, 465], [146.654, -138.578, 470], [142.016, -138.248, 475], [137.144, -138.372, 480], [132.131, -139.678, 485], [127.07, -141.161, 490], [121.922, -142.909, 495], [116.601, -145.951, 500], [111.124, -149.815, 505], [105.511, -157.926, 510], [99.78, -159.454, 515], [93.95, -160.465, 520], [88.04, -161.642, 525], [82.068, -162.668, 530], [76.054, -163.831, 535], [70.016, -164.625, 540], [63.973, -165.261, 545], [57.943, -165.501, 550], [51.946, -165.812, 555], [46, -165.923, 560], [40.02, -165.631, 565], [33.909, -165.525, 570], [27.669, -174.008, 575], [21.3, -175.145, 580], [14.803, -176.519, 585], [8.179, -177.523, 590], [1.42, -178.368, 595], [-5.747, -179.482, 600], [-13.303, -180.272, 605], [-21.057, -181.301, 610], [-28.818, -182.794, 615], [-36.393, -184.637, 620], [-43.59, -187.021, 625], [-50.219, -188.235, 630], [-56.086, -188.847, 635], [-61, -189.679, 640], [-65.456, -190.162, 645], [-70.036, -190.453, 650], [-74.677, -190.203, 655], [-79.316, -189.466, 660], [-83.892, -188.418, 665], [-88.341, -187.296, 670], [-92.602, -186.343, 675], [-96.612, -185.656, 680], [-100.31, -185.096, 685], [-103.631, -185.119, 690], [-106.515, -185.476, 695], [-108.898, -191.446, 700], [-111.007, -195.324, 705], [-113.096, -197.503, 710], [-115.141, -199.516, 715], [-117.121, -200.99, 720], [-119.013, -202.236, 725], [-120.794, -203.414, 730], [-122.444, -204.169, 735], [-123.938, -204.662, 740], [-125.256, -205.178, 745], [-126.374, -205.873, 750], [-127.271, -206.831, 755], [-127.923, -208.187, 760], [-128.31, -209.849, 765], [-128.408, -211.481, 770], [-128.194, -212.827, 775], [-127.677, -213.838, 780], [-126.883, -213.61, 785], [-125.838, -213.684, 790], [-124.569, -214.915, 795], [-123.1, -216.683, 800], [-121.128, -226.82, 805], [-117.49, -229.079, 810], [-112.457, -231.377, 815], [-106.455, -233.575, 820], [-99.915, -235.164, 825], [-93.263, -237.164, 830], [-86.928, -243.401, 835], [-81.339, -247.503, 840], [-76.742, -250.024, 845], [-73.384, -251.995, 850], [-70.659, -253.713, 855], [-67.691, -255.158, 860], [-64.507, -256.507, 865], [-61.132, -258.095, 870], [-57.591, -259.249, 875], [-53.908, -260.104, 880], [-50.109, -260.762, 885], [-46.219, -261.99, 890], [-42.264, -263.778, 895], [-38.267, -265.965, 900], [-34.254, -267.718, 905], [-30.251, -268.968, 910], [-26.282, -270.326, 915], [-22.373, -271.346, 920], [-18.548, -272.114, 925], [-14.833, -273.011, 930], [-11.13, -273.943, 935], [-7.336, -275.127, 940], [-3.464, -276.573, 945], [0.469, -278.076, 950], [4.449, -279.552, 955], [8.461, -280.819, 960], [12.488, -281.438, 965], [16.517, -281.863, 970], [20.531, -282.201, 975], [24.517, -280.879, 980], [28.458, -277.369, 985], [32.339, -274.387, 990], [36.147, -273.819, 995], [39.864, -283.888, 1e3], [43.476, -284.941, 1005], [46.969, -286.079, 1010], [50.116, -287.392, 1015], [52.181, -288.57, 1020], [53.503, -289.642, 1025], [54.518, -290.713, 1030], [55.528, -291.809, 1035], [56.836, -293.116, 1040], [58.746, -294.583, 1045], [61.561, -295.802, 1050], [64.914, -296.913, 1055], [68.22, -297.768, 1060], [71.453, -298.23, 1065], [74.59, -298.771, 1070], [77.606, -299.281, 1075], [80.476, -299.737, 1080], [83.178, -303.337, 1085], [85.686, -303.432, 1090], [87.958, -303.241, 1095], [89.952, -302.89, 1100], [91.643, -302.458, 1105], [93.004, -301.864, 1110], [94.184, -307.454, 1115], [95.341, -307.94, 1120], [96.47, -308.684, 1125], [97.561, -309.551, 1130], [98.609, -310.416, 1135], [99.606, -311.385, 1140], [100.544, -312.421, 1145], [101.416, -313.562, 1150], [102.214, -315.005, 1155], [102.933, -316.427, 1160], [103.563, -317.544, 1165], [104.099, -318.807, 1170], [104.532, -320.284, 1175], [104.855, -321.789, 1180], [105.061, -323.377, 1185], [105.142, -324.87, 1190], [104.953, -326.224, 1195], [104.374, -327.562, 1200], [103.438, -328.812, 1205], [102.177, -329.865, 1210], [100.624, -330.865, 1215], [98.811, -331.617, 1220], [96.772, -331.95, 1225], [94.538, -332.281, 1230], [92.143, -332.526, 1235], [89.62, -332.721, 1240], [87, -332.959, 1245], [84.316, -333.166, 1250], [81.602, -333.461, 1255], [78.889, -333.47, 1260], [76.211, -340.457, 1265], [73.6, -342.019, 1270], [70.835, -343.459, 1275], [67.708, -344.944, 1280], [64.271, -346.239, 1285], [60.573, -347.211, 1290], [56.667, -348.139, 1295], [52.603, -348.937, 1300], [48.432, -349.367, 1305], [44.206, -349.686, 1310], [40.422, -350.074, 1315], [37.408, -350.488, 1320], [34.966, -355.745, 1325], [32.894, -355.984, 1330], [30.993, -356.209, 1335], [29.063, -356.396, 1340], [26.904, -356.571, 1345], [24.745, -356.499, 1350], [22.677, -363.32, 1355], [20.451, -364.271, 1360], [18.11, -365.38, 1365], [15.699, -366.524, 1370], [13.262, -367.632, 1375], [10.842, -369.022, 1380], [8.484, -370.941, 1385], [6.33, -372.976, 1390], [4.537, -375.48, 1395], [3.173, -377.782, 1400], [2.304, -379.925, 1405], [2, -382.116, 1410], [2, -384.316, 1415], [2, -386.516, 1420], [2, -388.716, 1425], [2, -390.916, 1430], [2, -393.116, 1435], [2, -395.316, 1440], [2, -397.516, 1445], [2, -399.716, 1450], [2, -401.916, 1455], [2, -404.116, 1460], [2, -406.316, 1465], [2, -408.516, 1470], [2, -410.716, 1475], [2, -412.916, 1480], [2, -415.116, 1485], [2, -417.316, 1490], [2, -419.516, 1495], [2, -421.716, 1500], [2, -423.916, 1505], [2, -426.116, 1510], [2, -428.251, 1515], [2, -430.079, 1520], [2, -431.631, 1525], [2, -432.972, 1530], [2, -434.162, 1535], [2, -435.265, 1540], [2, -436.343, 1545], [2, -437.459, 1550], [2, -438.674, 1555], [2, -440.052, 1560], [2, -441.342, 1565], [2, -442.295, 1570], [2, -454.945, 1575], [2, -457.575, 1580], [2, -459.956, 1585], [2, -461.728, 1590], [1.583, -463.166, 1595], [-0.061, -464.353, 1600], [-3.179, -465.488, 1605], [-7.499, -466.939, 1610], [-12.749, -468.294, 1615], [-18.657, -469.66, 1620], [-24.951, -470.608, 1625], [-31.36, -471.308, 1630], [-37.612, -472.131, 1635], [-43.434, -472.891, 1640], [-48.556, -474.361, 1645], [-53.118, -476.491, 1650], [-57.742, -476.667, 1655], [-62.699, -475.942, 1660], [-67.88, -476.148, 1665], [-73.179, -477.154, 1670], [-78.487, -477.428, 1675], [-83.696, -475.842, 1680], [-88.701, -473.058, 1685], [-93.391, -471.394, 1690], [-97.802, -471.542, 1695], [-101.988, -472.25, 1700], [-105.874, -472.417, 1705], [-109.386, -471.926, 1710], [-112.448, -472.09, 1715], [-114.987, -473.936, 1720], [-117.248, -476.179, 1725], [-119.511, -477.185, 1730], [-121.746, -477.201, 1735], [-123.928, -478.259, 1740], [-126.029, -479.098, 1745], [-128.022, -479.435, 1750], [-129.88, -480.163, 1755], [-131.576, -487.512, 1760], [-133.082, -488.522, 1765], [-134.372, -489.555, 1770], [-135.417, -490.679, 1775], [-136.192, -491.863, 1780], [-136.668, -493.145, 1785], [-136.819, -494.551, 1790], [-136.6, -495.989, 1795], [-136.005, -497.526, 1800], [-135.071, -499.115, 1805], [-133.832, -500.832, 1810], [-132.323, -502.677, 1815], [-130.58, -504.606, 1820], [-128.636, -506.54, 1825], [-126.527, -508.438, 1830], [-124.289, -510.35, 1835], [-121.955, -511.993, 1840], [-119.561, -513.54, 1845], [-117.142, -514.994, 1850], [-114.732, -516.25, 1855], [-112.368, -517.154, 1860], [-109.798, -518.478, 1865], [-106.8, -520.095, 1870], [-103.445, -521.712, 1875], [-99.805, -523.65, 1880], [-95.951, -526.076, 1885], [-91.956, -528.618, 1890], [-87.891, -542.573, 1895], [-83.173, -545.608, 1900], [-77.407, -548.219, 1905], [-70.946, -550.37, 1910], [-64.143, -551.574, 1915], [-57.352, -552.017, 1920], [-50.926, -552.143, 1925], [-45.218, -552.607, 1930], [-40.278, -553.254, 1935], [-36.137, -554.422, 1940], [-33.123, -555.241, 1945], [-30.814, -562.532, 1950], [-28.598, -564.19, 1955], [-26.522, -566.008, 1960], [-24.633, -567.995, 1965], [-22.976, -569.877, 1970], [-21.598, -571.762, 1975], [-20.546, -573.684, 1980], [-19.864, -575.559, 1985], [-19.6, -577.502, 1990], [-19.561, -579.463, 1995], [-19.523, -581.341, 2e3], [-19.485, -583.303, 2005], [-19.449, -585.392, 2010], [-19.414, -587.442, 2015], [-19.379, -589.448, 2020], [-19.345, -591.483, 2025], [-19.313, -593.487, 2030], [-19.281, -595.484, 2035], [-19.25, -597.479, 2040], [-19.22, -599.433, 2045], [-19.19, -601.134, 2050], [-19.162, -602.401, 2055], [-19.134, -603.129, 2060], [-19.107, -603.294, 2065], [-19.081, -602.819, 2070], [-19.055, -601.608, 2075], [-19.03, -599.933, 2080], [-19.006, -597.971, 2085], [-18.983, -616.383, 2090], [-18.96, -621.607, 2095], [-18.938, -624.778, 2100], [-18.917, -627.254, 2105], [-18.896, -630.241, 2110], [-18.876, -633.244, 2115], [-18.857, -636.063, 2120], [-18.838, -638.772, 2125], [-18.819, -641.444, 2130], [-18.802, -644.154, 2135], [-18.784, -646.974, 2140], [-18.768, -649.874, 2145], [-18.752, -652.779, 2150], [-18.736, -655.702, 2155], [-18.721, -658.654, 2160], [-18.706, -661.646, 2165], [-18.692, -664.689, 2170], [-18.678, -667.795, 2175], [-18.665, -670.976, 2180], [-18.652, -674.249, 2185], [-18.639, -677.58, 2190], [-18.627, -681.334, 2195], [-18.615, -685.455, 2200], [-18.604, -688.551, 2205], [-18.593, -691.228, 2210], [-18.582, -694.369, 2215], [-18.571, -698.41, 2220], [-18.561, -702.885, 2225], [-18.551, -706.878, 2230], [-18.542, -709.98, 2235], [-18.532, -712.68, 2240], [-18.523, -715.679, 2245], [-18.514, -719.335, 2250], [-18.505, -723.342, 2255], [-18.497, -726.944, 2260], [-18.488, -729.837, 2265], [-18.48, -732.47, 2270], [-18.472, -735.494, 2275], [-18.464, -739.333, 2280], [-18.456, -743.523, 2285], [-18.448, -747.23, 2290], [-18.44, -749.884, 2295], [-18.433, -754.727, 2300], [-18.425, -757.933, 2305], [-18.417, -760.987, 2310], [-18.41, -763.876, 2315], [-18.402, -766.555, 2320], [-18.394, -768.98, 2325], [-18.387, -771.245, 2330], [-18.379, -773.446, 2335], [-18.371, -775.54, 2340], [-18.364, -777.484, 2345], [-18.356, -779.234, 2350], [-18.348, -780.748, 2355], [-18.339, -781.981, 2360], [-18.331, -783.041, 2365], [-18.323, -784.052, 2370], [-18.314, -784.993, 2375], [-18.305, -785.846, 2380], [-18.296, -786.59, 2385], [-18.287, -787.208, 2390], [-18.278, -787.678, 2395], [-18.268, -787.982, 2400], [-18.258, -788.182, 2405], [-18.248, -788.355, 2410], [-18.237, -788.504, 2415], [-18.227, -788.632, 2420], [-18.215, -788.741, 2425], [-18.204, -788.834, 2430], [-18.192, -788.914, 2435], [-18.18, -788.983, 2440], [-18.168, -789.044, 2445], [-18.155, -789.099, 2450], [-18.141, -789.147, 2455], [-18.127, -789.191, 2460], [-18.113, -789.231, 2465], [-18.099, -789.269, 2470], [-18.083, -789.304, 2475], [-18.068, -789.338, 2480], [-18.052, -789.373, 2485], [-18.035, -789.408, 2490], [-18.018, -789.445, 2495], [-18, -789.485, 2500]], cuts: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.901, 30], [0, -1.493, 35], [0, -2.551, 40], [0, -4.528, 45], [0, -7.084, 50], [0, -9.707, 55], [0, -12.352, 60], [0, -15.014, 65], [0, -17.689, 70], [0, -20.375, 75], [0, -23.069, 80], [0, -25.766, 85], [0, -28.466, 90], [0, -31.146, 95], [0, -33.718, 100], [0, -36.103, 105], [0, -38.253, 110], [0.219, -40.151, 115], [0.846, -41.796, 120], [1.838, -43.149, 125], [3.152, -44.542, 130], [4.743, -45.983, 135], [6.569, -47.333, 140], [8.585, -48.643, 145], [10.748, -50.044, 150], [13.015, -51.312, 155], [15.342, -52.275, 160], [17.684, -53.204, 165], [20, -54.066, 170], [22.491, -54.623, 175], [25.362, -55.104, 180], [28.571, -55.19, 185], [32.076, -56.756, 190], [35.835, -60.3, 195], [39.806, -62.203, 200], [43.948, -69.901, 205], [47.805, -71.284, 210], [51.008, -72.369, 215], [53.65, -73.724, 220], [55.819, -75.054, 225], [57.607, -76.406, 230], [59.103, -77.686, 235], [60.4, -79.069, 240], [61.586, -80.379, 245], [62.753, -81.489, 250], [64.216, -82.474, 255], [66.289, -83.496, 260], [68.998, -84.689, 265], [72.068, -84.931, 270], [75.333, -84.841, 275], [78.648, -85.469, 280], [81.868, -87.204, 285], [84.85, -88.559, 290], [87.449, -89.76, 295], [89.363, -91.165, 300], [90.316, -92.487, 305], [90.511, -95.482, 310], [90.162, -96.121, 315], [89.484, -96.629, 320], [88.692, -97.639, 325], [88, -98.76, 330], [87.431, -100.051, 335], [86.879, -101.346, 340], [86.365, -102.569, 345], [85.909, -103.745, 350], [85.534, -104.931, 355], [85.259, -106.106, 360], [85.106, -107.297, 365], [85.096, -108.517, 370], [85.198, -109.717, 375], [85.202, -110.899, 380], [85.083, -112.102, 385], [84.835, -113.318, 390], [84.455, -114.596, 395], [83.938, -115.961, 400], [83.156, -117.334, 405], [82.018, -118.594, 410], [80.574, -119.777, 415], [78.874, -121.075, 420], [76.969, -122.518, 425], [74.909, -123.996, 430], [72.769, -125.531, 435], [70.604, -127.135, 440], [68.441, -128.692, 445], [66.306, -130.187, 450], [64.225, -131.73, 455], [62.226, -133.256, 460], [60.333, -134.777, 465], [58.573, -136.418, 470], [56.768, -138.146, 475], [54.728, -139.808, 480], [52.462, -141.443, 485], [50.119, -143.084, 490], [47.973, -144.659, 495], [45.993, -146.168, 500], [44.14, -147.67, 505], [42.373, -149.744, 510], [40.653, -152.379, 515], [38.94, -155.281, 520], [37.194, -158.277, 525], [35.411, -161.088, 530], [33.874, -163.32, 535], [32.605, -164.422, 540], [31.546, -164.67, 545], [30.635, -164.519, 550], [29.815, -164.662, 555], [29.206, -165.509, 560], [28.934, -166.205, 565], [28.713, -166.214, 570], [28.368, -174.168, 575], [27.726, -175.001, 580], [26.611, -176.23, 585], [24.85, -177.639, 590], [22.603, -178.99, 595], [20.167, -180.275, 600], [17.578, -181.584, 605], [14.868, -182.721, 610], [12.073, -183.888, 615], [9.226, -185.131, 620], [6.361, -186.011, 625], [3.512, -187.569, 630], [0.714, -188.293, 635], [-2, -190.622, 640], [-4.891, -191.009, 645], [-8.102, -192.92, 650], [-11.422, -193.631, 655], [-14.64, -195.387, 660], [-17.543, -197.834, 665], [-19.944, -199.255, 670], [-21.852, -200.534, 675], [-23.324, -199.926, 680], [-24.418, -199.077, 685], [-25.19, -199.093, 690], [-25.698, -199.495, 695], [-26, -200.001, 700], [-26.194, -200.578, 705], [-26.355, -201.299, 710], [-26.505, -202.288, 715], [-26.669, -203.562, 720], [-26.869, -204.92, 725], [-27.128, -206.293, 730], [-27.468, -207.655, 735], [-27.913, -208.974, 740], [-28.479, -210.268, 745], [-28.966, -211.59, 750], [-29.265, -212.868, 755], [-29.365, -214.082, 760], [-29.259, -215.357, 765], [-28.937, -216.712, 770], [-28.388, -218.063, 775], [-27.634, -219.38, 780], [-26.715, -220.729, 785], [-25.67, -222.098, 790], [-24.634, -223.384, 795], [-23.71, -224.525, 800], [-22.882, -225.64, 805], [-22.135, -226.851, 810], [-21.457, -228.224, 815], [-20.832, -229.661, 820], [-20.246, -231.002, 825], [-19.685, -232.287, 830], [-19.135, -233.613, 835], [-18.609, -234.919, 840], [-18.171, -236.045, 845], [-17.698, -237.048, 850], [-17.184, -238.175, 855], [-16.623, -239.443, 860], [-16.01, -240.839, 865], [-15.34, -242.967, 870], [-14.606, -245.697, 875], [-13.803, -248.698, 880], [-13.305, -251.554, 885], [-13.304, -253.857, 890], [-13.523, -255.482, 895], [-13.684, -256.874, 900], [-13.51, -258.056, 905], [-12.724, -259.337, 910], [-11.223, -267.06, 915], [-9.567, -270.553, 920], [-7.832, -272.446, 925], [-6.025, -273.828, 930], [-4.031, -274.983, 935], [-1.726, -276.097, 940], [0.891, -277.345, 945], [3.826, -278.551, 950], [7.026, -279.863, 955], [10.409, -280.95, 960], [13.933, -281.441, 965], [17.555, -281.855, 970], [21.23, -282.17, 975], [24.917, -280.855, 980], [28.572, -277.367, 985], [32.152, -274.402, 990], [35.613, -273.875, 995], [38.913, -283.897, 1e3], [42.009, -285.102, 1005], [44.857, -286.231, 1010], [47.334, -287.513, 1015], [49.379, -288.676, 1020], [51.168, -289.701, 1025], [52.87, -290.747, 1030], [54.523, -291.818, 1035], [56.164, -293.111, 1040], [57.831, -294.554, 1045], [59.561, -295.489, 1050], [61.324, -295.872, 1055], [63.025, -296.517, 1060], [64.611, -298.295, 1065], [66.027, -300.735, 1070], [67.219, -302.817, 1075], [68.133, -304.087, 1080], [68.709, -304.771, 1085], [68.751, -304.721, 1090], [68.26, -304.237, 1095], [67.346, -303.37, 1100], [66.118, -302.596, 1105], [64.682, -302.408, 1110], [63.322, -302.536, 1115], [62.332, -302.852, 1120], [61.561, -303.18, 1125], [60.789, -303.53, 1130], [60.034, -304.094, 1135], [59.314, -304.879, 1140], [58.649, -305.714, 1145], [58.057, -306.542, 1150], [57.557, -307.533, 1155], [57.166, -308.787, 1160], [56.905, -310.115, 1165], [56.77, -316.356, 1170], [56.594, -317.574, 1175], [56.332, -318.845, 1180], [55.987, -320.054, 1185], [55.559, -321.07, 1190], [54.912, -321.996, 1195], [53.935, -323.052, 1200], [52.668, -324.35, 1205], [51.153, -325.72, 1210], [49.431, -326.961, 1215], [47.543, -328.04, 1220], [45.558, -329.115, 1225], [43.528, -330.25, 1230], [41.472, -331.488, 1235], [39.411, -332.734, 1240], [37.362, -333.924, 1245], [35.346, -335.104, 1250], [33.383, -336.315, 1255], [31.49, -337.527, 1260], [29.689, -338.625, 1265], [27.997, -339.653, 1270], [26.182, -340.801, 1275], [24.021, -342.161, 1280], [21.686, -343.6, 1285], [19.344, -344.942, 1290], [17.02, -346.17, 1295], [14.742, -347.354, 1300], [12.536, -348.514, 1305], [10.428, -349.796, 1310], [8.446, -351.561, 1315], [6.616, -353.676, 1320], [4.965, -355.848, 1325], [3.52, -357.91, 1330], [2.62, -359.807, 1335], [2.477, -361.419, 1340], [2.932, -361.082, 1345], [3.822, -358.737, 1350], [4.697, -361.236, 1355], [5.12, -361.959, 1360], [5.127, -363.296, 1365], [5.311, -364.743, 1370], [5.594, -366.221, 1375], [5.817, -368.058, 1380], [5.821, -370.404, 1385], [5.448, -372.795, 1390], [4.537, -375.48, 1395], [3.516, -377.782, 1400], [2.962, -379.925, 1405], [2.944, -382.116, 1410], [3.204, -384.316, 1415], [3.44, -386.516, 1420], [3.653, -388.716, 1425], [3.845, -390.916, 1430], [4.017, -393.116, 1435], [4.17, -395.316, 1440], [4.306, -397.516, 1445], [4.427, -399.716, 1450], [4.534, -401.916, 1455], [4.628, -404.116, 1460], [4.711, -406.316, 1465], [4.786, -408.516, 1470], [4.852, -410.716, 1475], [4.912, -412.916, 1480], [4.967, -415.116, 1485], [5.018, -417.316, 1490], [5.068, -419.516, 1495], [5.117, -421.716, 1500], [5.168, -423.916, 1505], [5.221, -426.116, 1510], [5.279, -428.251, 1515], [5.342, -430.079, 1520], [5.412, -431.631, 1525], [5.491, -432.972, 1530], [5.581, -434.162, 1535], [5.682, -435.265, 1540], [5.796, -436.343, 1545], [5.925, -437.459, 1550], [6.071, -438.674, 1555], [6.234, -440.052, 1560], [6.416, -441.342, 1565], [6.619, -442.295, 1570], [6.845, -454.674, 1575], [7.094, -456.889, 1580], [7.369, -458.992, 1585], [7.67, -460.536, 1590], [7.583, -461.746, 1595], [7.161, -462.863, 1600], [6.8, -463.692, 1605], [6.442, -464.512, 1610], [6.03, -465.368, 1615], [5.504, -466.043, 1620], [4.807, -467.095, 1625], [3.88, -469.211, 1630], [2.666, -471.74, 1635], [1.105, -473.944, 1640], [-0.658, -475.254, 1645], [-2.338, -476.19, 1650], [-4.162, -477.025, 1655], [-6.373, -477.665, 1660], [-8.837, -477.884, 1665], [-11.419, -477.891, 1670], [-13.985, -477.923, 1675], [-16.347, -477.657, 1680], [-18.367, -478.544, 1685], [-20.096, -481.784, 1690], [-21.59, -483.991, 1695], [-22.907, -485.382, 1700], [-24.101, -486.217, 1705], [-25.23, -487.003, 1710], [-26.242, -487.936, 1715], [-26.722, -489.12, 1720], [-26.934, -490.345, 1725], [-27.221, -491.525, 1730], [-27.617, -492.814, 1735], [-28.16, -494.227, 1740], [-28.885, -495.803, 1745], [-29.83, -497.445, 1750], [-31.03, -499.046, 1755], [-32.376, -500.639, 1760], [-33.568, -502.264, 1765], [-34.573, -503.826, 1770], [-35.367, -505.283, 1775], [-35.925, -506.69, 1780], [-36.221, -508.094, 1785], [-36.232, -509.476, 1790], [-35.913, -510.831, 1795], [-35.264, -512.213, 1800], [-34.322, -513.554, 1805], [-33.233, -514.812, 1810], [-32.233, -516.1, 1815], [-31.316, -517.538, 1820], [-30.466, -519.045, 1825], [-29.67, -520.489, 1830], [-28.914, -521.801, 1835], [-28.183, -523.07, 1840], [-27.464, -524.399, 1845], [-26.742, -525.731, 1850], [-26.003, -527.014, 1855], [-25.327, -528.365, 1860], [-24.628, -529.792, 1865], [-23.676, -531.23, 1870], [-22.527, -532.685, 1875], [-21.241, -534.125, 1880], [-19.875, -535.64, 1885], [-18.49, -537.679, 1890], [-17.141, -540.262, 1895], [-15.889, -543.152, 1900], [-15.055, -545.907, 1905], [-14.836, -548.151, 1910], [-15.107, -549.58, 1915], [-15.743, -549.65, 1920], [-16.617, -549.327, 1925], [-17.604, -549.107, 1930], [-18.295, -550.081, 1935], [-18.943, -551.703, 1940], [-19.674, -553.01, 1945], [-20.257, -560.885, 1950], [-20.463, -563.077, 1955], [-20.061, -565.103, 1960], [-18.821, -567.1, 1965], [-17.209, -569.123, 1970], [-15.874, -571.213, 1975], [-14.864, -573.293, 1980], [-14.224, -575.296, 1985], [-14, -577.436, 1990], [-14, -579.557, 1995], [-14, -581.458, 2e3], [-14, -583.384, 2005], [-14, -585.446, 2010], [-14, -587.485, 2015], [-14, -589.515, 2020], [-14, -591.534, 2025], [-14, -593.52, 2030], [-14, -595.523, 2035], [-14, -597.524, 2040], [-14, -599.477, 2045], [-14, -601.177, 2050], [-14, -602.443, 2055], [-14, -603.171, 2060], [-14, -603.336, 2065], [-14, -602.86, 2070], [-14, -601.649, 2075], [-14, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.614, 2190], [-14, -681.369, 2195], [-14, -685.489, 2200], [-14, -688.585, 2205], [-14, -691.262, 2210], [-14, -694.403, 2215], [-14, -698.444, 2220], [-14, -702.918, 2225], [-14, -706.911, 2230], [-14, -710.013, 2235], [-14, -712.713, 2240], [-14, -715.643, 2245], [-14, -719.134, 2250], [-14, -722.94, 2255], [-14, -726.367, 2260], [-14, -729.171, 2265], [-14, -731.802, 2270], [-14, -734.828, 2275], [-14, -738.67, 2280], [-14, -742.861, 2285], [-14, -746.57, 2290], [-14, -749.226, 2295], [-14, -754.759, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]] }, ice: [[[874, -62.3, 8.4], [883.4, -58.7, 8.4], [892.9, -51.2, 8.4], [902.3, -40.1, 8.4], [911.7, -27.5, 8.4], [921.1, -15.3, 8.4], [930.6, -5.6, 8.4], [940, 1, 8.4]], [[1106, 140.5, 5.1], [1117.1, 141.2, 5.1], [1128.3, 141.6, 5.1], [1139.4, 142.1, 5.1], [1150.6, 143.5, 5.1], [1161.7, 146.2, 5.1], [1172.9, 149.8, 5.1], [1184, 153.5, 5.1]], [[1242, 138.1, 4.5], [1247.4, 134.3, 4.5], [1252.9, 130.4, 4.5], [1258.3, 126.4, 4.5], [1263.7, 122.4, 4.5], [1269.1, 118.6, 4.5], [1274.6, 114.6, 4.5], [1280, 110.1, 4.5]], [[1696, -39.7, 5.4], [1703.1, -46.5, 5.4], [1710.3, -52.6, 5.4], [1717.4, -57.9, 5.4], [1724.6, -62.1, 5.4], [1731.7, -66, 5.4], [1738.9, -69.5, 5.4], [1746, -72.2, 5.4]], [[398, 84.2, 4.2], [404.9, 83.2, 4.2], [411.7, 81.6, 4.2], [418.6, 79.4, 4.2], [425.4, 76.8, 4.2], [432.3, 73.9, 4.2], [439.1, 71, 4.2], [446, 68, 4.2]], [[1452, 6, 4.4], [1463.1, 6, 4.4], [1474.3, 6, 4.4], [1485.4, 6, 4.4], [1496.6, 6, 4.4], [1507.7, 6, 4.4], [1518.9, 6, 4.4], [1530, 6, 4.4]]], halfWidth: [20, 20.79, 21.63, 22.5, 23.35, 24.16, 24.9, 25.52, 26, 26.38, 26.72, 27.03, 27.3, 27.56, 27.8, 28.02, 28.22, 28.43, 28.62, 28.83, 29.03, 29.25, 29.48, 29.73, 30, 30.28, 30.55, 30.81, 31.06, 31.32, 31.57, 31.84, 32.11, 32.39, 32.69, 33.01, 33.34, 33.71, 34.1, 34.52, 34.97, 35.47, 36, 36.78, 37.96, 39.44, 41.14, 42.96, 44.83, 46.66, 48.35, 49.81, 50.97, 51.73, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 52, 51.78, 51.17, 50.24, 49.08, 47.74, 46.32, 44.87, 43.49, 42.23, 41.18, 40.41, 40, 39.79, 39.6, 39.41, 39.24, 39.07, 38.92, 38.78, 38.64, 38.52, 38.42, 38.32, 38.24, 38.17, 38.11, 38.06, 38.03, 38.01, 38, 38.24, 38.89, 39.88, 41.11, 42.51, 44, 45.49, 46.89, 48.12, 49.11, 49.76, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 49.41, 47.82, 45.46, 42.61, 39.5, 36.39, 33.54, 31.18, 29.59, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29.28, 30.05, 31.24, 32.77, 34.54, 36.48, 38.5, 40.52, 42.46, 44.23, 45.76, 46.95, 47.72, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 47.8, 47.25, 46.39, 45.27, 43.95, 42.47, 40.88, 39.24, 37.59, 35.98, 34.47, 33.1, 31.93, 31, 30.19, 29.37, 28.55, 27.75, 27.01, 26.36, 25.8, 25.37, 25.1, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25.34, 26.27, 27.72, 29.56, 31.71, 34.05, 36.5, 38.95, 41.29, 43.44, 45.28, 46.73, 47.66, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 48, 47.84, 47.4, 46.69, 45.75, 44.61, 43.31, 41.87, 40.33, 38.71, 37.06, 35.39, 33.75, 32.15, 30.64, 29.25, 28, 26.75, 25.37, 23.91, 22.45, 21.04, 19.75, 18.64, 17.77, 17.2, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17.33, 18.26, 19.66, 21.42, 23.43, 25.56, 27.69, 29.72, 31.53, 32.99, 34, 34.72, 35.42, 36.09, 36.73, 37.35, 37.94, 38.51, 39.06, 39.58, 40.09, 40.57, 41.04, 41.49, 41.92, 42.34, 42.74, 43.13, 43.51, 43.87, 44.23, 44.57, 44.91, 45.24, 45.57, 45.88, 46.2, 46.51, 46.82, 47.13, 47.43, 47.74, 48.05, 48.36, 48.68, 49, 49.33, 49.66, 50, 50.34, 50.68, 51.01, 51.34, 51.66, 51.97, 52.28, 52.59, 52.9, 53.2, 53.49, 53.79, 54.08, 54.37, 54.65, 54.93, 55.22, 55.5, 55.78, 56.06, 56.33, 56.61, 56.89, 57.16, 57.44, 57.72, 58, 58.28, 58.56, 58.84, 59.13, 59.42, 59.71, 60], gates: [{ position: [4.956, -41.85, 120], half: 13, yaw: 9.16 }, { position: [59.314, -74.321, 226], half: 13, yaw: 41.19 }, { position: [121.099, -140.863, 462], half: 13, yaw: -28.91 }, { position: [78.636, -161.541, 528], half: 13, yaw: -43.33 }, { position: [29.347, -175.824, 584], half: 13, yaw: -45.07 }, { position: [-80.516, -244.367, 826], half: 13, yaw: 21.86 }, { position: [-34.008, -267.984, 906], half: 13, yaw: 39.2 }, { position: [22.756, -282.078, 975], half: 13, yaw: 40.02 }, { position: [61.064, -288.221, 1020], half: 13, yaw: 35 }, { position: [35.092, -357.518, 1350], half: 13, yaw: -29.87 }, { position: [6, -412.916, 1480], half: 13, yaw: 0 }, { position: [3.551, -464.251, 1605], half: 13, yaw: -23.09 }, { position: [-33.633, -555.449, 1928], half: 13, yaw: 26.42 }, { position: [-14, -593.52, 2030], half: 13, yaw: 0 }, { position: [-14, -754.759, 2300], half: 13, yaw: 0 }], checkpoints: [{ position: [0.797, -0.3, 30], yaw: 0 }, { position: [17.918, -50.993, 140], yaw: 20.98 }, { position: [61.515, -78.486, 240], yaw: 39.21 }, { position: [109.077, -102.851, 330], yaw: 18.44 }, { position: [115.593, -138.494, 450], yaw: -28.48 }, { position: [85.103, -158.579, 520], yaw: -42.73 }, { position: [28.85, -176.768, 590], yaw: -45.35 }, { position: [-56.314, -212.405, 720], yaw: -21.42 }, { position: [-79.978, -238.895, 820], yaw: 21.28 }, { position: [54.52, -284.947, 1010], yaw: 36.51 }, { position: [141.332, -310.22, 1120], yaw: 12.83 }, { position: [152.317, -326.532, 1215], yaw: -18.82 }, { position: [15.111, -369.275, 1380], yaw: -27.07 }, { position: [6, -460.31, 1590], yaw: -2.84 }, { position: [-0.895, -473.79, 1640], yaw: -36.6 }, { position: [-75.48, -515.886, 1770], yaw: -13.29 }, { position: [-33.354, -554.641, 1925], yaw: 28.22 }, { position: [-14, -646.411, 2140], yaw: 0 }], bells: [[22.613, -47.99, 196], [174.909, -106.783, 430], [154, -77.639, 400], [74.909, -120.996, 430], [-54.553, -207.204, 706], [-94.359, -177.133, 744], [-32.028, -249.812, 890], [40.054, -259.443, 996], [86.908, -323.369, 1224], [47.543, -325.04, 1220], [6, -429.265, 1540], [-165.995, -460.985, 1758], [-28, -618.411, 2170]], roofs: [{ id: "roof_a", z: 1140, u: -29, length: 30, width: 12, up: 5.2 }, { id: "roof_b", z: 1180, u: -29, length: 26, width: 11, up: 5 }, { id: "roof_c", z: 1224, u: -29, length: 28, width: 12, up: 5.2 }, { id: "roof_d", z: 1294, u: -30, length: 26, width: 12, up: 5 }], houses: [[1094, 0, 9], [1132, -1, -8], [1172, 1, 12], [1212, 0, -6], [1252, -1, 8], [1290, 0, -10], [1066, 52, -12], [1120, 54, 14], [1170, 54, -8], [1232, 53, 10], [1284, 66, -14], [1076, -53, 12]], towers: [[298, 2, 5, 17], [332, 3, 6, 26], [364, 1, 5, 18], [398, 3, 6, 24], [548, -33, 7, 34], [644, 0, 5, 18], [676, -1, 6, 28], [712, 1, 5, 17], [756, 0, 6, 25], [1016, 50, 5, 20], [1376, 29, 6, 26], [1376, -29, 6, 24], [1668, 0, 6, 26], [1702, 1, 5, 18], [1752, -1, 7, 34], [1800, 1, 5, 20], [1846, 0, 4.4, 19], [1950, -36, 7, 36], [1950, 37, 7, 40]], arches: [[846, 1], [890, 1], [934, 1], [974, 1]], rails: [{ id: "red_1", kind: "cable", points: [[-1.252, -48.466, 150], [-0.014, -48.851, 153.034], [1.24, -49.231, 156.069], [2.504, -49.605, 159.103], [3.769, -49.971, 162.138], [5.03, -50.332, 165.172], [6.279, -50.691, 168.207], [7.524, -51.051, 171.241], [8.892, -51.415, 174.276], [10.41, -51.785, 177.31], [12.07, -52.162, 180.345], [13.865, -52.544, 183.379], [15.789, -52.93, 186.414], [17.835, -53.372, 189.448], [19.997, -53.825, 192.483], [22.267, -54.279, 195.517], [24.64, -54.733, 198.552], [27.169, -55.59, 201.586], [30.158, -56.427, 204.621], [33.592, -57.232, 207.655], [37.405, -58.006, 210.69], [41.528, -58.757, 213.724], [45.895, -59.498, 216.759], [50.438, -60.237, 219.793], [55.089, -60.983, 222.828], [59.78, -61.737, 225.862], [64.446, -62.501, 228.897], [69.017, -63.276, 231.931], [73.426, -64.063, 234.966], [77.607, -64.858, 238], [81.51, -65.663, 241.034], [85.318, -66.473, 244.069], [89.076, -67.287, 247.103], [92.764, -68.105, 250.138], [96.451, -68.923, 253.172], [100.191, -69.743, 256.207], [103.962, -70.564, 259.241], [107.743, -71.386, 262.276], [111.514, -72.21, 265.31], [115.254, -73.037, 268.345], [118.941, -73.867, 271.379], [122.553, -74.7, 274.414], [126.071, -75.533, 277.448], [129.473, -76.36, 280.483], [132.737, -77.175, 283.517], [135.854, -77.965, 286.552], [138.867, -78.719, 289.586], [141.782, -79.416, 292.621], [144.597, -80.034, 295.655], [147.309, -80.542, 298.69], [149.915, -80.914, 301.724], [152.413, -81.138, 304.759], [154.799, -81.232, 307.793], [157.071, -81.25, 310.828], [159.226, -81.347, 313.862], [161.262, -82.219, 316.897], [163.175, -83.496, 319.931], [164.964, -84.764, 322.966], [166.624, -86.026, 326]] }, { id: "bridge_1", kind: "cable", points: [[170.435, -87.646, 338], [170.29, -88.447, 341.042], [170.164, -89.183, 344.083], [170.041, -89.795, 347.125], [169.906, -90.249, 350.167], [169.742, -90.555, 353.208], [169.533, -90.763, 356.25], [169.265, -90.946, 359.292], [168.92, -91.174, 362.333], [168.483, -91.487, 365.375], [167.939, -91.891, 368.417], [167.27, -92.342, 371.458], [166.425, -92.752, 374.5], [165.348, -92.999, 377.542], [164.075, -92.968, 380.583], [162.649, -92.594, 383.625], [161.107, -91.907, 386.667], [159.491, -91.031, 389.708], [157.84, -91.883, 392.75], [156.194, -94.596, 395.792], [154.593, -97.163, 398.833], [153.017, -99.482, 401.875], [151.264, -101.526, 404.917], [149.338, -103.336, 407.958], [147.266, -104.994, 411], [145.075, -106.58, 414.042], [142.792, -108.155, 417.083], [140.445, -109.743, 420.125], [138.061, -111.348, 423.167], [135.666, -112.956, 426.208], [133.289, -114.555, 429.25], [130.956, -116.132, 432.292], [128.694, -117.681, 435.333], [126.495, -119.201, 438.375], [124.297, -120.697, 441.417], [122.099, -122.174, 444.458], [119.904, -123.639, 447.5], [117.717, -125.097, 450.542], [115.54, -126.549, 453.583], [113.376, -127.998, 456.625], [111.228, -129.445, 459.667], [109.101, -130.891, 462.708], [106.996, -132.336, 465.75], [104.917, -133.78, 468.792], [102.84, -135.224, 471.833], [100.656, -136.669, 474.875], [98.352, -138.114, 477.917], [95.927, -139.56, 480.958], [93.382, -141.006, 484]] }, { id: "red_2", kind: "cable", points: [[82.84, -150.146, 498], [80.985, -150.433, 501.02], [79.045, -150.715, 504.039], [77.033, -150.988, 507.059], [74.962, -151.255, 510.078], [72.844, -151.528, 513.098], [70.691, -151.819, 516.118], [68.515, -152.145, 519.137], [66.328, -152.522, 522.157], [64.144, -152.964, 525.176], [61.974, -153.483, 528.196], [59.83, -154.082, 531.216], [57.725, -154.758, 534.235], [55.692, -155.503, 537.255], [53.901, -156.301, 540.275], [52.336, -157.135, 543.294], [50.939, -157.991, 546.314], [49.652, -158.854, 549.333], [48.414, -159.716, 552.353], [47.166, -160.57, 555.373], [45.85, -161.412, 558.392], [44.396, -162.238, 561.412], [42.676, -163.043, 564.431], [40.617, -163.825, 567.451], [38.158, -164.582, 570.471], [35.253, -165.311, 573.49], [31.95, -166.014, 576.51], [28.306, -166.691, 579.529], [24.369, -167.345, 582.549], [20.188, -167.98, 585.569], [15.81, -168.599, 588.588], [11.284, -169.205, 591.608], [6.659, -169.804, 594.627], [1.983, -170.399, 597.647], [-2.695, -170.993, 600.667], [-7.327, -171.589, 603.686], [-11.866, -172.191, 606.706], [-16.261, -172.798, 609.725], [-20.471, -173.413, 612.745], [-24.589, -174.033, 615.765], [-28.663, -174.658, 618.784], [-32.689, -175.288, 621.804], [-36.668, -175.92, 624.824], [-40.596, -176.554, 627.843], [-44.471, -177.191, 630.863], [-48.292, -177.829, 633.882], [-52.057, -178.47, 636.902], [-55.763, -179.112, 639.922], [-59.469, -179.756, 642.941], [-63.234, -180.402, 645.961], [-67.045, -181.048, 648.98], [-70.892, -181.696, 652]] }, { id: "bridge_2", kind: "cable", points: [[-85.6, -186.776, 668], [-87.465, -186.586, 671], [-89.289, -186.394, 674], [-91.05, -186.199, 677], [-92.724, -186.148, 680], [-94.289, -186.226, 683], [-95.72, -186.401, 686], [-96.994, -186.705, 689], [-98.089, -187.016, 692], [-98.981, -187.344, 695], [-99.646, -187.7, 698], [-100.073, -188.098, 701], [-100.388, -188.543, 704], [-100.614, -189.039, 707], [-100.656, -189.58, 710], [-100.51, -190.154, 713], [-100.201, -190.74, 716], [-99.757, -191.305, 719], [-99.204, -191.799, 722], [-98.568, -192.162, 725], [-97.878, -192.333, 728], [-97.158, -192.282, 731], [-96.437, -192.034, 734], [-95.74, -191.667, 737], [-95.094, -193.648, 740], [-94.527, -195.531, 743], [-94.01, -197.259, 746], [-93.389, -198.833, 749], [-92.667, -200.305, 752], [-91.859, -201.739, 755], [-90.98, -203.187, 758], [-90.046, -204.679, 761], [-89.073, -206.216, 764], [-88.075, -207.785, 767], [-87.069, -209.366, 770], [-86.068, -210.936, 773], [-85.093, -212.475, 776], [-84.17, -213.969, 779], [-83.325, -215.409, 782], [-82.573, -216.794, 785], [-81.798, -218.13, 788], [-80.964, -219.423, 791], [-80.074, -220.685, 794], [-79.13, -221.923, 797], [-78.135, -223.144, 800], [-77.093, -224.352, 803], [-76.005, -225.551, 806], [-74.876, -226.745, 809], [-73.709, -227.934, 812], [-72.505, -229.122, 815], [-71.268, -230.31, 818], [-70.001, -231.499, 821], [-68.707, -232.691, 824], [-67.39, -233.885, 827], [-66.05, -235.08, 830]] }, { id: "pipe_wire", kind: "cable", points: [[-82.898, -241.591, 858], [-79.894, -242.938, 861.033], [-76.782, -244.194, 864.067], [-73.582, -245.305, 867.1], [-70.313, -246.27, 870.133], [-66.996, -247.122, 873.167], [-63.65, -247.909, 876.2], [-60.296, -248.67, 879.233], [-56.952, -249.426, 882.267], [-53.638, -250.189, 885.3], [-50.295, -250.961, 888.333], [-46.885, -251.739, 891.367], [-43.425, -252.523, 894.4], [-39.931, -253.31, 897.433], [-36.42, -254.1, 900.467], [-32.909, -254.892, 903.5], [-29.414, -255.686, 906.533], [-25.952, -256.48, 909.567], [-22.54, -257.277, 912.6], [-19.195, -258.074, 915.633], [-15.933, -258.873, 918.667], [-12.77, -259.673, 921.7], [-9.724, -260.473, 924.733], [-6.811, -261.272, 927.767], [-4.045, -262.064, 930.8], [-1.38, -262.841, 933.833], [1.194, -263.591, 936.867], [3.662, -264.297, 939.9], [6.06, -264.942, 942.933], [8.441, -265.512, 945.967], [10.805, -265.998, 949], [13.152, -266.402, 952.033], [15.483, -266.73, 955.067], [17.797, -266.998, 958.1], [20.095, -267.223, 961.133], [22.378, -267.423, 964.167], [24.645, -267.618, 967.2], [26.896, -267.828, 970.233], [29.133, -268.072, 973.267], [31.355, -268.369, 976.3], [33.562, -268.733, 979.333], [35.754, -269.171, 982.367], [37.933, -269.683, 985.4], [40.097, -270.257, 988.433], [42.243, -270.876, 991.467], [44.332, -271.521, 994.5], [46.359, -272.177, 997.533], [48.324, -273.224, 1000.567], [50.227, -274.255, 1003.6], [52.068, -275.259, 1006.633], [53.849, -276.235, 1009.667], [55.568, -277.187, 1012.7], [57.226, -278.123, 1015.733], [58.824, -279.047, 1018.767], [60.378, -279.961, 1021.8], [61.958, -280.864, 1024.833], [63.569, -281.755, 1027.867], [65.211, -282.634, 1030.9], [66.88, -283.502, 1033.933], [68.574, -284.362, 1036.967], [70.291, -285.216, 1040]] }, { id: "market_wire", kind: "cable", points: [[76.999, -288.856, 1052], [80.065, -289.247, 1055], [83.111, -289.635, 1058], [86.131, -290.017, 1061], [89.117, -290.392, 1064], [92.063, -290.762, 1067], [94.961, -291.13, 1070], [97.805, -291.5, 1073], [100.588, -291.876, 1076], [103.302, -292.263, 1079], [105.941, -292.665, 1082], [108.498, -293.087, 1085], [110.965, -293.534, 1088], [113.336, -294.011, 1091], [115.604, -294.52, 1094], [117.761, -295.068, 1097], [119.802, -295.658, 1100], [121.718, -296.292, 1103], [123.521, -296.972, 1106], [125.256, -297.698, 1109], [126.94, -298.468, 1112], [128.648, -299.279, 1115], [130.373, -300.127, 1118], [132.105, -301.007, 1121], [133.83, -301.914, 1124], [135.538, -302.841, 1127], [137.215, -303.783, 1130], [138.85, -304.735, 1133], [140.431, -305.691, 1136], [141.945, -306.645, 1139], [143.381, -307.591, 1142], [144.726, -308.524, 1145], [145.969, -309.438, 1148], [147.097, -310.328, 1151], [148.099, -311.187, 1154], [148.961, -312.01, 1157], [149.673, -312.792, 1160], [150.222, -313.528, 1163], [150.595, -314.214, 1166], [150.781, -314.845, 1169], [150.788, -315.409, 1172], [150.623, -315.885, 1175], [150.296, -316.236, 1178], [149.817, -316.411, 1181], [149.195, -316.362, 1184], [148.44, -316.069, 1187], [147.56, -315.564, 1190], [146.514, -314.935, 1193], [145.267, -315.508, 1196], [143.836, -316.915, 1199], [142.239, -318.18, 1202], [140.495, -319.218, 1205], [138.621, -320.03, 1208], [136.635, -320.674, 1211], [134.556, -321.229, 1214], [132.401, -321.759, 1217], [130.188, -322.304, 1220], [127.936, -322.881, 1223], [125.662, -323.495, 1226], [123.375, -324.142, 1229], [120.966, -324.814, 1232], [118.417, -325.505, 1235], [115.749, -326.206, 1238], [112.985, -326.914, 1241], [110.146, -327.625, 1244], [107.253, -328.338, 1247], [104.327, -329.051, 1250], [101.39, -329.766, 1253], [98.464, -330.481, 1256], [95.569, -331.196, 1259], [92.728, -331.912, 1262], [89.962, -332.629, 1265], [87.292, -333.346, 1268], [84.73, -334.064, 1271], [82.164, -334.783, 1274], [79.581, -335.503, 1277], [77.004, -336.227, 1280], [74.459, -336.959, 1283], [71.972, -337.705, 1286], [69.568, -338.476, 1289], [67.229, -339.281, 1292], [64.832, -340.131, 1295], [62.378, -341.034, 1298], [59.877, -341.992, 1301], [57.341, -343.005, 1304], [54.78, -344.066, 1307], [52.206, -345.169, 1310], [49.63, -346.305, 1313], [47.063, -347.464, 1316], [44.515, -348.636, 1319], [41.998, -349.805, 1322], [39.523, -350.952, 1325], [37.1, -352.044, 1328], [34.742, -353.041, 1331], [32.458, -353.9, 1334], [30.261, -354.589, 1337], [28.16, -355.105, 1340], [26.167, -355.478, 1343], [24.294, -355.771, 1346]] }, { id: "mill_wire", kind: "cable", points: [[-4, -457.105, 1586], [-4.686, -457.471, 1589], [-5.475, -457.814, 1592], [-6.571, -458.118, 1595], [-7.963, -458.374, 1598], [-9.625, -458.58, 1601], [-11.528, -458.742, 1604], [-13.643, -458.87, 1607], [-15.942, -458.976, 1610], [-18.398, -459.071, 1613], [-20.982, -459.164, 1616], [-23.666, -459.264, 1619], [-26.422, -459.376, 1622], [-29.221, -459.504, 1625], [-32.037, -459.653, 1628], [-34.84, -459.824, 1631], [-37.603, -460.02, 1634], [-40.297, -460.242, 1637], [-42.895, -460.489, 1640], [-45.408, -460.76, 1643], [-47.853, -461.053, 1646], [-50.207, -461.367, 1649], [-52.511, -461.699, 1652], [-54.942, -462.05, 1655], [-57.5, -462.417, 1658], [-60.167, -462.8, 1661], [-62.926, -463.199, 1664], [-65.76, -463.613, 1667], [-68.652, -464.041, 1670], [-71.584, -464.483, 1673], [-74.54, -464.938, 1676], [-77.502, -465.405, 1679], [-80.453, -465.885, 1682], [-83.376, -466.375, 1685], [-86.253, -466.876, 1688], [-89.068, -467.387, 1691], [-91.804, -467.905, 1694], [-94.443, -468.43, 1697], [-96.967, -468.958, 1700], [-99.361, -469.488, 1703], [-101.576, -470.018, 1706], [-103.506, -470.545, 1709], [-105.14, -471.071, 1712], [-106.476, -471.596, 1715], [-107.514, -472.126, 1718], [-108.264, -472.665, 1721], [-108.89, -473.219, 1724], [-109.452, -473.794, 1727], [-109.958, -474.398, 1730], [-110.416, -475.035, 1733], [-110.835, -475.712, 1736], [-111.224, -476.432, 1739], [-111.591, -477.197, 1742], [-111.944, -478.006, 1745], [-112.293, -478.853, 1748], [-112.587, -479.73, 1751], [-112.769, -480.628, 1754], [-112.841, -481.531, 1757], [-112.802, -482.417, 1760], [-112.653, -483.243, 1763], [-112.393, -483.943, 1766], [-112.023, -484.422, 1769], [-111.542, -484.59, 1772], [-110.951, -484.397, 1775], [-110.25, -483.877, 1778], [-109.439, -483.162, 1781], [-108.518, -483.65, 1784], [-107.488, -486.135, 1787], [-106.348, -488.453, 1790], [-105.09, -490.492, 1793], [-103.716, -492.226, 1796], [-102.173, -493.708, 1799], [-100.42, -495.036, 1802], [-98.483, -496.307, 1805], [-96.391, -497.594, 1808], [-94.171, -498.934, 1811], [-91.852, -500.337, 1814], [-89.461, -501.8, 1817], [-87.026, -503.307, 1820], [-84.576, -504.845, 1823], [-82.137, -506.398, 1826], [-79.738, -507.951, 1829], [-77.408, -509.489, 1832], [-75.172, -511.002, 1835], [-73.061, -512.483, 1838], [-71.1, -513.928, 1841], [-69.282, -515.34, 1844], [-67.497, -516.726, 1847], [-65.743, -518.091, 1850], [-64.022, -519.442, 1853], [-62.339, -520.786, 1856], [-60.698, -522.124, 1859], [-59.057, -523.46, 1862], [-57.274, -524.795, 1865], [-55.35, -526.132, 1868], [-53.295, -527.47, 1871], [-51.124, -528.811, 1874], [-48.847, -530.157, 1877], [-46.476, -531.508, 1880], [-44.024, -532.864, 1883], [-41.502, -534.226, 1886], [-38.923, -535.592, 1889], [-36.298, -536.961, 1892]] }, { id: "finish_l", kind: "steel", points: [[-28, -760.996, 2312], [-28, -762.596, 2315.042], [-28, -764.172, 2318.083], [-28, -765.708, 2321.125], [-28, -767.193, 2324.167], [-28, -768.625, 2327.208], [-28, -770.007, 2330.25], [-28, -771.34, 2333.292], [-28, -772.628, 2336.333], [-28, -773.866, 2339.375], [-28, -775.05, 2342.417], [-27.999, -776.173, 2345.458], [-27.941, -777.228, 2348.5], [-27.804, -778.209, 2351.542], [-27.596, -779.115, 2354.583], [-27.329, -779.947, 2357.625], [-27.013, -780.714, 2360.667], [-26.659, -781.423, 2363.708], [-26.278, -782.085, 2366.75], [-25.879, -782.709, 2369.792], [-25.474, -783.299, 2372.833], [-25.073, -783.861, 2375.875], [-24.687, -784.397, 2378.917], [-24.326, -784.914, 2381.958], [-24, -785.42, 2385]] }, { id: "finish_r", kind: "steel", points: [[0, -760.996, 2312], [-0, -762.596, 2315.042], [0, -764.172, 2318.083], [0, -765.708, 2321.125], [0, -767.193, 2324.167], [0, -768.625, 2327.208], [0, -770.007, 2330.25], [0, -771.34, 2333.292], [0, -772.628, 2336.333], [0, -773.866, 2339.375], [0, -775.05, 2342.417], [-1e-3, -776.173, 2345.458], [-0.059, -777.228, 2348.5], [-0.196, -778.209, 2351.542], [-0.404, -779.115, 2354.583], [-0.671, -779.947, 2357.625], [-0.987, -780.714, 2360.667], [-1.341, -781.423, 2363.708], [-1.722, -782.085, 2366.75], [-2.121, -782.709, 2369.792], [-2.526, -783.299, 2372.833], [-2.927, -783.861, 2375.875], [-3.313, -784.397, 2378.917], [-3.674, -784.914, 2381.958], [-4, -785.42, 2385]] }, { id: "log_a", kind: "log", points: [[112.624, -102.007, 326], [113.654, -102.807, 330.5], [114.529, -103.606, 335], [115.384, -104.406, 339.5], [116.21, -105.206, 344], [116.994, -106.005, 348.5], [117.728, -106.805, 353], [118.4, -107.605, 357.5], [119, -108.405, 362]] }, { id: "log_b", kind: "log", points: [[73.442, -158.763, 518], [68.76, -159.516, 522.25], [64.029, -160.269, 526.5], [59.261, -161.022, 530.75], [54.47, -161.775, 535], [49.672, -162.528, 539.25], [44.879, -163.281, 543.5], [40.106, -164.034, 547.75], [35.367, -164.787, 552]] }, { id: "log_c", kind: "log", points: [[-50.699, -204.805, 690], [-53.106, -206.098, 695.25], [-54.963, -207.391, 700.5], [-56.572, -208.684, 705.75], [-58.157, -209.976, 711], [-59.692, -211.269, 716.25], [-61.15, -212.562, 721.5], [-62.507, -213.854, 726.75], [-63.737, -215.147, 732]] }, { id: "log_d", kind: "log", points: [[-65.676, -549.037, 1908], [-62.164, -549.582, 1911.75], [-58.79, -550.127, 1915.5], [-55.584, -550.672, 1919.25], [-52.577, -551.218, 1923], [-49.799, -551.763, 1926.75], [-47.277, -552.308, 1930.5], [-44.832, -552.853, 1934.25], [-42.356, -553.398, 1938]] }, { id: "flume_0", kind: "steel", points: [[-7.327, -377.032, 1400], [-8.118, -378.907, 1404.385], [-8.481, -380.824, 1408.769], [-8.5, -382.754, 1413.154], [-8.5, -384.683, 1417.538], [-8.5, -386.612, 1421.923], [-8.5, -388.541, 1426.308], [-8.5, -390.47, 1430.692], [-8.5, -392.4, 1435.077], [-8.5, -394.329, 1439.462], [-8.5, -396.258, 1443.846], [-8.5, -398.187, 1448.231], [-8.5, -400.117, 1452.615], [-8.5, -402.046, 1457], [-8.5, -403.975, 1461.385], [-8.5, -405.904, 1465.769], [-8.5, -407.834, 1470.154], [-8.5, -409.763, 1474.538], [-8.5, -411.692, 1478.923], [-8.5, -413.621, 1483.308], [-8.5, -415.55, 1487.692], [-8.5, -417.48, 1492.077], [-8.5, -419.409, 1496.462], [-8.5, -421.338, 1500.846], [-8.5, -423.267, 1505.231], [-8.5, -425.197, 1509.615], [-8.5, -427.097, 1514], [-8.5, -428.771, 1518.385], [-8.5, -430.219, 1522.769], [-8.5, -431.481, 1527.154], [-8.5, -432.601, 1531.538], [-8.5, -433.621, 1535.923], [-8.5, -434.582, 1540.308], [-8.5, -435.526, 1544.692], [-8.5, -436.497, 1549.077], [-8.5, -437.536, 1553.462], [-8.5, -438.684, 1557.846], [-8.5, -439.923, 1562.231], [-8.5, -440.934, 1566.615], [-8.5, -441.712, 1571]] }, { id: "flume_1", kind: "steel", points: [[-1.527, -377.032, 1400], [-2.318, -378.907, 1404.385], [-2.681, -380.824, 1408.769], [-2.7, -382.754, 1413.154], [-2.7, -384.683, 1417.538], [-2.7, -386.612, 1421.923], [-2.7, -388.541, 1426.308], [-2.7, -390.47, 1430.692], [-2.7, -392.4, 1435.077], [-2.7, -394.329, 1439.462], [-2.7, -396.258, 1443.846], [-2.7, -398.187, 1448.231], [-2.7, -400.117, 1452.615], [-2.7, -402.046, 1457], [-2.7, -403.975, 1461.385], [-2.7, -405.904, 1465.769], [-2.7, -407.834, 1470.154], [-2.7, -409.763, 1474.538], [-2.7, -411.692, 1478.923], [-2.7, -413.621, 1483.308], [-2.7, -415.55, 1487.692], [-2.7, -417.48, 1492.077], [-2.7, -419.409, 1496.462], [-2.7, -421.338, 1500.846], [-2.7, -423.267, 1505.231], [-2.7, -425.197, 1509.615], [-2.7, -427.097, 1514], [-2.7, -428.771, 1518.385], [-2.7, -430.219, 1522.769], [-2.7, -431.481, 1527.154], [-2.7, -432.601, 1531.538], [-2.7, -433.621, 1535.923], [-2.7, -434.582, 1540.308], [-2.7, -435.526, 1544.692], [-2.7, -436.497, 1549.077], [-2.7, -437.536, 1553.462], [-2.7, -438.684, 1557.846], [-2.7, -439.923, 1562.231], [-2.7, -440.934, 1566.615], [-2.7, -441.71, 1571]] }, { id: "flume_2", kind: "steel", points: [[4.273, -377.032, 1400], [3.482, -378.907, 1404.385], [3.119, -380.824, 1408.769], [3.1, -382.754, 1413.154], [3.1, -384.683, 1417.538], [3.1, -386.612, 1421.923], [3.1, -388.541, 1426.308], [3.1, -390.47, 1430.692], [3.1, -392.4, 1435.077], [3.1, -394.329, 1439.462], [3.1, -396.258, 1443.846], [3.1, -398.187, 1448.231], [3.1, -400.117, 1452.615], [3.1, -402.046, 1457], [3.1, -403.975, 1461.385], [3.1, -405.904, 1465.769], [3.1, -407.834, 1470.154], [3.1, -409.763, 1474.538], [3.1, -411.692, 1478.923], [3.1, -413.621, 1483.308], [3.1, -415.55, 1487.692], [3.1, -417.48, 1492.077], [3.1, -419.409, 1496.462], [3.1, -421.338, 1500.846], [3.1, -423.267, 1505.231], [3.1, -425.197, 1509.615], [3.1, -427.097, 1514], [3.1, -428.771, 1518.385], [3.1, -430.219, 1522.769], [3.1, -431.481, 1527.154], [3.1, -432.601, 1531.538], [3.1, -433.621, 1535.923], [3.1, -434.582, 1540.308], [3.1, -435.526, 1544.692], [3.1, -436.497, 1549.077], [3.1, -437.536, 1553.462], [3.1, -438.684, 1557.846], [3.1, -439.923, 1562.231], [3.1, -440.934, 1566.615], [3.1, -441.695, 1571]] }, { id: "flume_3", kind: "steel", points: [[10.073, -377.032, 1400], [9.282, -378.907, 1404.385], [8.919, -380.824, 1408.769], [8.9, -382.754, 1413.154], [8.9, -384.683, 1417.538], [8.9, -386.612, 1421.923], [8.9, -388.541, 1426.308], [8.9, -390.47, 1430.692], [8.9, -392.4, 1435.077], [8.9, -394.329, 1439.462], [8.9, -396.258, 1443.846], [8.9, -398.187, 1448.231], [8.9, -400.117, 1452.615], [8.9, -402.046, 1457], [8.9, -403.975, 1461.385], [8.9, -405.904, 1465.769], [8.9, -407.834, 1470.154], [8.9, -409.763, 1474.538], [8.9, -411.692, 1478.923], [8.9, -413.621, 1483.308], [8.9, -415.55, 1487.692], [8.9, -417.48, 1492.077], [8.9, -419.409, 1496.462], [8.9, -421.338, 1500.846], [8.9, -423.267, 1505.231], [8.9, -425.197, 1509.615], [8.9, -427.097, 1514], [8.9, -428.771, 1518.385], [8.9, -430.219, 1522.769], [8.9, -431.481, 1527.154], [8.9, -432.601, 1531.538], [8.9, -433.621, 1535.923], [8.9, -434.582, 1540.308], [8.9, -435.526, 1544.692], [8.9, -436.497, 1549.077], [8.9, -437.536, 1553.462], [8.9, -438.684, 1557.846], [8.9, -439.923, 1562.231], [8.9, -440.934, 1566.615], [8.9, -441.732, 1571]] }, { id: "flume_4", kind: "steel", points: [[15.873, -377.032, 1400], [15.082, -378.907, 1404.385], [14.719, -380.824, 1408.769], [14.7, -382.754, 1413.154], [14.7, -384.683, 1417.538], [14.7, -386.612, 1421.923], [14.7, -388.541, 1426.308], [14.7, -390.47, 1430.692], [14.7, -392.4, 1435.077], [14.7, -394.329, 1439.462], [14.7, -396.258, 1443.846], [14.7, -398.187, 1448.231], [14.7, -400.117, 1452.615], [14.7, -402.046, 1457], [14.7, -403.975, 1461.385], [14.7, -405.904, 1465.769], [14.7, -407.834, 1470.154], [14.7, -409.763, 1474.538], [14.7, -411.692, 1478.923], [14.7, -413.621, 1483.308], [14.7, -415.55, 1487.692], [14.7, -417.48, 1492.077], [14.7, -419.409, 1496.462], [14.7, -421.338, 1500.846], [14.7, -423.267, 1505.231], [14.7, -425.197, 1509.615], [14.7, -427.097, 1514], [14.7, -428.771, 1518.385], [14.7, -430.219, 1522.769], [14.7, -431.481, 1527.154], [14.7, -432.601, 1531.538], [14.7, -433.621, 1535.923], [14.7, -434.582, 1540.308], [14.7, -435.526, 1544.692], [14.7, -436.497, 1549.077], [14.7, -437.536, 1553.462], [14.7, -438.684, 1557.846], [14.7, -439.923, 1562.231], [14.7, -440.934, 1566.615], [14.7, -441.667, 1571]] }, { id: "flume_5", kind: "steel", points: [[21.673, -377.032, 1400], [20.882, -378.907, 1404.385], [20.519, -380.824, 1408.769], [20.5, -382.754, 1413.154], [20.5, -384.683, 1417.538], [20.5, -386.612, 1421.923], [20.5, -388.541, 1426.308], [20.5, -390.47, 1430.692], [20.5, -392.4, 1435.077], [20.5, -394.329, 1439.462], [20.5, -396.258, 1443.846], [20.5, -398.187, 1448.231], [20.5, -400.117, 1452.615], [20.5, -402.046, 1457], [20.5, -403.975, 1461.385], [20.5, -405.904, 1465.769], [20.5, -407.834, 1470.154], [20.5, -409.763, 1474.538], [20.5, -411.692, 1478.923], [20.5, -413.621, 1483.308], [20.5, -415.55, 1487.692], [20.5, -417.48, 1492.077], [20.5, -419.409, 1496.462], [20.5, -421.338, 1500.846], [20.5, -423.267, 1505.231], [20.5, -425.197, 1509.615], [20.5, -427.097, 1514], [20.5, -428.771, 1518.385], [20.5, -430.219, 1522.769], [20.5, -431.481, 1527.154], [20.5, -432.601, 1531.538], [20.5, -433.621, 1535.923], [20.5, -434.582, 1540.308], [20.5, -435.526, 1544.692], [20.5, -436.497, 1549.077], [20.5, -437.536, 1553.462], [20.5, -438.684, 1557.846], [20.5, -439.923, 1562.231], [20.5, -440.934, 1566.615], [20.5, -441.656, 1571]] }, { id: "roof_a", kind: "ridge", points: [[89.577, -299.942, 1125], [89.577, -300.61, 1128.75], [89.577, -301.279, 1132.5], [89.577, -301.947, 1136.25], [89.577, -302.615, 1140], [89.577, -303.283, 1143.75], [89.577, -303.951, 1147.5], [89.577, -304.619, 1151.25], [89.577, -305.288, 1155]] }, { id: "roof_b", kind: "ridge", points: [[94.744, -309.785, 1167], [94.744, -310.386, 1170.25], [94.744, -310.987, 1173.5], [94.744, -311.588, 1176.75], [94.744, -312.189, 1180], [94.744, -312.79, 1183.25], [94.744, -313.391, 1186.5], [94.744, -313.992, 1189.75], [94.744, -314.593, 1193]] }, { id: "roof_c", kind: "ridge", points: [[86.908, -319.405, 1210], [86.908, -320.066, 1213.5], [86.908, -320.726, 1217], [86.908, -321.386, 1220.5], [86.908, -322.047, 1224], [86.908, -322.707, 1227.5], [86.908, -323.368, 1231], [86.908, -324.028, 1234.5], [86.908, -324.688, 1238]] }, { id: "roof_d", kind: "ridge", points: [[45.638, -336.443, 1281], [45.638, -337.066, 1284.25], [45.638, -337.689, 1287.5], [45.638, -338.313, 1290.75], [45.638, -338.936, 1294], [45.638, -339.559, 1297.25], [45.638, -340.183, 1300.5], [45.638, -340.806, 1303.75], [45.638, -341.429, 1307]] }], lips: [{ position: [1.844, -49.337, 192.3904640505539], side: -1 }, { position: [39.757, -62.188, 199.94002072498375], side: 1 }, { position: [61.723, -60.037, 216.30549087289998], side: -1 }, { position: [84.431, -59.84, 212.54762192357018], side: 1 }, { position: [83.985, -93.13, 309.087994532487], side: -1 }, { position: [115.678, -92.868, 315.3802338704247], side: 1 }, { position: [107.076, -113.961, 384.58679440571524], side: -1 }, { position: [134.624, -110.623, 381.03004536261386], side: 1 }, { position: [80.893, -143.677, 484.70454439727877], side: -1 }, { position: [113.196, -144.391, 487.0992324164774], side: 1 }, { position: [105.268, -151.249, 507.01564135493146], side: -1 }, { position: [130.126, -143.106, 508.3268311802263], side: 1 }, { position: [2.477, -163.807, 568.1011835648704], side: -1 }, { position: [71.73, -162.682, 575.098483953242], side: 1 }, { position: [-122.229, -179.986, 700.5371125680817], side: -1 }, { position: [-93.457, -185.156, 696.6649435092215], side: 1 }, { position: [11.44, -273.165, 995.2318331754263], side: -1 }, { position: [67.02, -269.348, 994.7077936415549], side: 1 }, { position: [68.493, -301.885, 1112.0847214773137], side: -1 }, { position: [98.072, -301.227, 1110.302868000586], side: 1 }, { position: [138.872, -317.687, 1193.9220736342263], side: -1 }, { position: [167.901, -309.137, 1193.4517378794947], side: 1 }, { position: [53.986, -332.826, 1258.8765868729145], side: -1 }, { position: [84.157, -332.989, 1258.565037902316], side: 1 }, { position: [-2.581, -356.775, 1351.06449251843], side: -1 }, { position: [63.527, -359.621, 1354.4440395764354], side: 1 }, { position: [-18, -443.715, 1573.0657362112952], side: -1 }, { position: [30, -441.132, 1574.4337287083806], side: 1 }, { position: [-63.466, -478.632, 1710.1137045641528], side: -1 }, { position: [-36.261, -483.503, 1712.9525564208884], side: 1 }, { position: [-143.394, -475.758, 1756.254975742859], side: -1 }, { position: [-114.917, -483.267, 1754.9127853736363], side: 1 }, { position: [-87.613, -514.9, 1811.7695603702691], side: -1 }, { position: [-57.772, -517.141, 1814.544189490649], side: 1 }, { position: [-49.409, -556.448, 1944.3769309387587], side: -1 }, { position: [-5.113, -550.945, 1945.0218586033816], side: 1 }, { position: [-29, -597.818, 2084.6], side: -1 }, { position: [1, -597.818, 2084.6], side: 1 }], sections: [{ name: "The Drop", start: 20, end: 118 }, { name: "Blue Gully", start: 118, end: 246 }, { name: "Red Fork", start: 246, end: 440 }, { name: "Broken Steps", start: 440, end: 596 }, { name: "Treetops", start: 596, end: 812 }, { name: "The Pipe", start: 812, end: 1010 }, { name: "Rooftops", start: 1010, end: 1370 }, { name: "Mill Chute", start: 1370, end: 1590 }, { name: "Frozen Falls", start: 1590, end: 1950 }, { name: "The Launch", start: 1950, end: 2500 }] };

  // ../Assets/Alpspace/Ride/homes.json
  var homes_default = { village: [[-7, 0.833, 12.6], [-5, 0.832, 12.6], [-3, 0.834, 12.6], [-1, 0.836, 12.6], [1, 0.836, 12.6], [3, 0.835, 12.6], [5, 0.833, 12.6], [7, 0.832, 12.6]], ember: [[-7, 0.339, 12.6], [-5, 0.318, 12.6], [-3, 0.301, 12.6], [-1, 0.298, 12.6], [1, 0.294, 12.6], [3, 0.289, 12.6], [5, 0.283, 12.6], [7, 0.279, 12.6]] };

  // ../Assets/Alpspace/Ride/pace.json
  var pace_default = { seconds: 115, z: [24, 29, 37, 48, 61, 80, 101, 126, 149, 172, 198, 224, 236, 250, 265, 282, 303, 327, 352, 377, 407, 423, 431, 437, 448, 463, 475, 486, 503, 519, 538, 557, 580, 604, 627, 645, 655, 669, 694, 716, 737, 760, 787, 816, 841, 869, 893, 915, 932, 950, 970, 987, 1e3, 1013, 1026, 1042, 1059, 1076, 1092, 1110, 1130, 1153, 1178, 1197, 1216, 1234, 1254, 1272, 1277, 1270, 1262, 1262, 1271, 1280, 1288, 1299, 1313, 1328, 1343, 1355, 1365, 1376, 1389, 1413, 1440, 1469, 1499, 1530, 1562, 1594, 1627, 1653, 1673, 1694, 1719, 1748, 1779, 1814, 1848, 1881, 1914, 1945, 1972, 2e3, 2035, 2071, 2100, 2128, 2155, 2183, 2211, 2238, 2266, 2314, 2369, 2420, 2420] };

  // ../Assets/Alpspace/Ride/pace_ember.json
  var pace_ember_default = { seconds: 84, z: [24, 28, 38, 51, 65, 82, 102, 125, 152, 180, 206, 230, 253, 275, 296, 319, 340, 359, 377, 395, 416, 438, 456, 477, 498, 518, 535, 551, 567, 585, 603, 623, 644, 667, 690, 715, 742, 769, 795, 822, 850, 883, 914, 944, 974, 1005, 1038, 1073, 1108, 1141, 1173, 1204, 1241, 1270, 1296, 1322, 1346, 1371, 1395, 1420, 1445, 1472, 1500, 1529, 1557, 1585, 1614, 1644, 1673, 1703, 1735, 1767, 1800, 1832, 1864, 1896, 1936, 1972, 2006, 2038, 2070, 2103, 2139, 2172, 2203, 2203] };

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
    lava(seconds, now) {
      return seconds < 0.35 ? null : this.add("Lava Surf", Math.round((120 + 380 * seconds) / 10) * 10, 2, now, false);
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
  var EMBER_MEDALS = [125, 98, 84];
  var TRICK_MEDALS = [2e4, 1e5, 25e4];
  var raceMedal = /* @__PURE__ */ __name((seconds, times = RACE_MEDALS) => seconds <= times[2] ? 3 : seconds <= times[1] ? 2 : seconds <= times[0] ? 1 : 0, "raceMedal");
  var trickMedal = /* @__PURE__ */ __name((score2) => score2 >= TRICK_MEDALS[2] ? 3 : score2 >= TRICK_MEDALS[1] ? 2 : score2 >= TRICK_MEDALS[0] ? 1 : 0, "trickMedal");
  var FEATS = ["word", "win", "down:village", "down:ember"];
  var BELLS = { village: 13, ember: 9 };
  var IBEX = 5e5;
  var rung = /* @__PURE__ */ __name((p) => [Math.min(BELLS.village, p.bells.length), Math.min(BELLS.ember, p.ember.bells.length)], "rung");
  var medals = /* @__PURE__ */ __name((p) => ({ race: [raceMedal(p.race || 1e9), raceMedal(p.ember.race || 1e9, EMBER_MEDALS)], trick: [trickMedal(p.trick), trickMedal(p.ember.trick)] }), "medals");
  var both = /* @__PURE__ */ __name((a, least) => a.filter((m) => m >= least).length, "both");
  var DESIGNS = [
    { name: "Glacier", need: "", open: /* @__PURE__ */ __name(() => true, "open") },
    { name: "Yeti", need: "Bronze in Tricks", open: /* @__PURE__ */ __name((p) => both(medals(p).trick, 1) > 0, "open") },
    { name: "Phoenix", need: "Gold in Race and Tricks", open: /* @__PURE__ */ __name((p) => both(medals(p).race, 3) > 0 && both(medals(p).trick, 3) > 0, "open"), far: /* @__PURE__ */ __name((p) => `${Math.min(1, both(medals(p).race, 3)) + Math.min(1, both(medals(p).trick, 3))} / 2`, "far") },
    { name: "Dragon", need: "Bronze in Race", open: /* @__PURE__ */ __name((p) => both(medals(p).race, 1) > 0, "open") },
    { name: "Marmot", need: "Finish on both mountains", open: /* @__PURE__ */ __name((p) => downs(p) === 2, "open"), far: /* @__PURE__ */ __name((p) => `${downs(p)} / 2`, "far") },
    { name: "Bella", need: "All cowbells of a mountain", open: /* @__PURE__ */ __name((p) => rung(p)[0] === BELLS.village || rung(p)[1] === BELLS.ember, "open"), far: /* @__PURE__ */ __name((p) => rung(p)[0] / BELLS.village > rung(p)[1] / BELLS.ember ? `${rung(p)[0]} / ${BELLS.village}` : `${rung(p)[1]} / ${BELLS.ember}`, "far") },
    { name: "Star Whale", need: "Spell ALPSPACE in one run", open: /* @__PURE__ */ __name((p) => p.feats.includes("word"), "open") },
    { name: "Moon Wolf", need: "Win against a friend", open: /* @__PURE__ */ __name((p) => p.feats.includes("win"), "open") },
    { name: "Lava Koi", need: "Gold in Race, Ember Bowl", open: /* @__PURE__ */ __name((p) => medals(p).race[1] === 3, "open") },
    { name: "Thunder Ibex", need: "500 000 career points", open: /* @__PURE__ */ __name((p) => p.career >= IBEX, "open"), far: /* @__PURE__ */ __name((p) => big(Math.min(IBEX, p.career)), "far") },
    { name: "Frost Fox", need: "Cowbells of both mountains", open: /* @__PURE__ */ __name((p) => rung(p)[0] + rung(p)[1] === BELLS.village + BELLS.ember, "open"), far: /* @__PURE__ */ __name((p) => `${rung(p)[0] + rung(p)[1]} / ${BELLS.village + BELLS.ember}`, "far") },
    { name: "Aurora", need: "All four gold medals", open: /* @__PURE__ */ __name((p) => golds(p) === 4, "open"), far: /* @__PURE__ */ __name((p) => `${golds(p)} / 4`, "far") }
  ];
  var downs = /* @__PURE__ */ __name((p) => Number(p.feats.includes("down:village") || p.race > 0 || p.trick > 0) + Number(p.feats.includes("down:ember") || p.ember.race > 0 || p.ember.trick > 0), "downs");
  var golds = /* @__PURE__ */ __name((p) => both(medals(p).race, 3) + both(medals(p).trick, 3), "golds");
  var GEARS = DESIGNS.length * 2;
  var SPOTS = 8;
  var RACKS = GEARS / SPOTS;
  var kindOf = /* @__PURE__ */ __name((gear) => gear > 15 || gear > 3 && gear < 8 ? "skis" : "board", "kindOf");
  var designOf = /* @__PURE__ */ __name((gear) => gear < 8 ? gear % 4 : 4 + gear % 8, "designOf");
  var gearAt = /* @__PURE__ */ __name((kind, design) => (design < 4 ? design : design + 4) + (kind === "board" ? 0 : design < 4 ? 4 : 8), "gearAt");
  var gearOn = /* @__PURE__ */ __name((rack2, spot) => gearAt(spot < 4 ? "board" : "skis", rack2 * 4 + spot % 4), "gearOn");
  var skinOpen = /* @__PURE__ */ __name((p, design) => p.skins.includes(design) || DESIGNS[design].open(p), "skinOpen");
  var gearOpen = /* @__PURE__ */ __name((p, gear) => skinOpen(p, designOf(gear)), "gearOpen");
  function readProgress(raw) {
    const r = typeof raw === "object" && raw ? raw : {};
    const n = /* @__PURE__ */ __name((v, hi) => typeof v === "number" && Number.isFinite(v) && v > 0 ? Math.min(hi, v) : 0, "n");
    const best = /* @__PURE__ */ __name((o) => ({ race: n(o.race, 3600), trick: n(o.trick, 1e9), bells: Array.isArray(o.bells) ? [...new Set(o.bells.filter((b) => Number.isInteger(b) && b >= 0 && b < 64))] : [] }), "best");
    const p = { career: n(r.career, 1e9), ...best(r), ember: best(typeof r.ember === "object" && r.ember ? r.ember : {}), slope: n(r.slope, 1) === 1 ? 1 : 0, gear: Math.floor(n(r.gear, GEARS - 1)), feats: Array.isArray(r.feats) ? FEATS.filter((f) => r.feats.includes(f)) : [], skins: Array.isArray(r.skins) ? r.skins.filter((s) => Number.isInteger(s) && s >= 0 && s < DESIGNS.length) : [], learned: Array.isArray(r.learned) ? r.learned.filter((s) => typeof s === "string").slice(0, 16) : [] };
    p.skins = DESIGNS.flatMap((_, i) => skinOpen(p, i) ? [i] : []);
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
  async function wireBoard(store, me, best, show, slope = "", title = "") {
    const lists = { race: [], trick: [] };
    const draw = /* @__PURE__ */ __name(() => {
      const rows = /* @__PURE__ */ __name((kind, form) => lists[kind].length ? lists[kind].map((e, i) => `${i + 1}  ${e.name}  <color=#FFD640>${form(e.best)}</color>`).join("\n") : "Nobody yet. Be the first!", "rows");
      const lines = 2 + (title ? 1 : 0) + Math.max(1, lists.race.length) + Math.max(1, lists.trick.length);
      show(`<size=${Math.min(170, Math.floor(1200 / lines))}%>${title ? `<b>${title}</b>
` : ""}<color=#FF5A4A>RACE</color>
${rows("race", clock)}
<color=#FFC21A>TRICKS</color>
${rows("trick", big)}</size>`);
    }, "draw");
    const offer = /* @__PURE__ */ __name((kind) => {
      const who = me(), score2 = best(kind);
      if (!who || !score2) return;
      const next = merged(kind, lists[kind], { ...who, best: score2 });
      if (!next) return;
      lists[kind] = next;
      draw();
      void store.share(`alp.best.${slope}${kind}`, next, "Leaderboard");
    }, "offer");
    for (const kind of ["race", "trick"]) {
      lists[kind] = readEntries(await store.read(`alp.best.${slope}${kind}`, "Leaderboard"));
      store.watch(`alp.best.${slope}${kind}`, (raw) => {
        lists[kind] = readEntries(raw);
        draw();
        setTimeout(() => offer(kind), 1500 + Math.random() * 2500);
      });
      offer(kind);
    }
    draw();
    return { offer, draw };
  }
  __name(wireBoard, "wireBoard");

  // src/curling.ts
  var R = 0.054;
  var HOUSE = 2.43;
  var SIDE = 0.33 - R;
  var END = 2.95 - R;
  var BACK = -0.3;
  var FRICTION = 0.3;
  var STONES = 8;
  var WAIT = 2e4;
  var SLOWEST = 0.98;
  var FASTEST = 1.42;
  var WIDEST = 0.13;
  var GAP = 0.1;
  var STEP = 1 / 240;
  var KNOCK = 0.92;
  var RAIL = 0.5;
  function run(before, stone, vx, vz) {
    const s = before.map((p, i) => i === stone ? { x: 0, z: 0, vx, vz } : p && { x: p[0], z: p[1], vx: 0, vz: 0 });
    const legs = [], knocks = [];
    const speed = /* @__PURE__ */ __name((b) => Math.sqrt(b.vx * b.vx + b.vz * b.vz), "speed");
    const leg = /* @__PURE__ */ __name((i, t) => {
      const b = s[i];
      legs.push({ stone: i, t, x: b.x, z: b.z, vx: b.vx, vz: b.vz, lasts: speed(b) / FRICTION });
    }, "leg");
    const told = s.map(() => -1), due = /* @__PURE__ */ new Set();
    leg(stone, 0);
    told[stone] = 0;
    let k = 0;
    for (; k < 240 * 12; k++) {
      const t = (k + 1) * STEP, hit = /* @__PURE__ */ new Set();
      let moving = false;
      for (const b of s) if (b) {
        const v = speed(b);
        if (v === 0) continue;
        const left = v - FRICTION * STEP;
        if (left <= 0) {
          b.x += b.vx * STEP * 0.5;
          b.z += b.vz * STEP * 0.5;
          b.vx = b.vz = 0;
          continue;
        }
        b.vx *= left / v;
        b.vz *= left / v;
        b.x += b.vx * STEP;
        b.z += b.vz * STEP;
        moving = true;
      }
      for (let i = 0; i < s.length; i++) {
        const b = s[i];
        if (!b) continue;
        if (Math.abs(b.z) > SIDE && b.z * b.vz > 0) {
          knocks.push({ t, hard: Math.abs(b.vz) });
          b.z = b.z > 0 ? SIDE : -SIDE;
          b.vz *= -RAIL;
          hit.add(i);
        }
        if (b.x > END && b.vx > 0) {
          knocks.push({ t, hard: b.vx });
          b.x = END;
          b.vx *= -RAIL * 0.5;
          hit.add(i);
        }
        if (b.x < BACK && b.vx < 0) {
          b.x = BACK;
          b.vx = 0;
          hit.add(i);
        }
        for (let j = i + 1; j < s.length; j++) {
          const c = s[j];
          if (!c) continue;
          const dx = c.x - b.x, dz = c.z - b.z, d2 = dx * dx + dz * dz;
          if (d2 >= 4 * R * R || d2 === 0) continue;
          const d = Math.sqrt(d2), nx = dx / d, nz = dz / d, closing = (b.vx - c.vx) * nx + (b.vz - c.vz) * nz, over = (2 * R - d) / 2;
          b.x -= nx * over;
          b.z -= nz * over;
          c.x += nx * over;
          c.z += nz * over;
          if (closing > 0) {
            const q = closing * (1 + KNOCK) / 2;
            b.vx -= q * nx;
            b.vz -= q * nz;
            c.vx += q * nx;
            c.vz += q * nz;
            if (closing > 0.04) knocks.push({ t, hard: closing });
          }
          hit.add(i);
          hit.add(j);
        }
      }
      for (const i of hit) due.add(i);
      for (const i of due) if (t - told[i] >= GAP || !moving) {
        leg(i, t);
        told[i] = t;
        due.delete(i);
      }
      if (!moving && !hit.size) break;
    }
    return { legs, knocks, rest: s.map((b) => b && [mm(b.x), mm(b.z)]), lasts: (k + 1) * STEP };
  }
  __name(run, "run");
  var mm = /* @__PURE__ */ __name((v) => Math.round(v * 1e3) / 1e3, "mm");
  var aimed = /* @__PURE__ */ __name((aim, power) => {
    const v = SLOWEST + (FASTEST - SLOWEST) * power;
    return [mm(v), mm(v * WIDEST * aim)];
  }, "aimed");
  var pointsAt = /* @__PURE__ */ __name((p) => {
    if (!p) return 0;
    const d = Math.sqrt((p[0] - HOUSE) ** 2 + p[1] ** 2);
    return d <= 0.12 ? 3 : d <= 0.195 ? 2 : d <= 0.27 + R ? 1 : 0;
  }, "pointsAt");
  var score = /* @__PURE__ */ __name((at) => [0, 4].map((from) => at.slice(from, from + 4).reduce((sum, p) => sum + pointsAt(p), 0)), "score");
  var empty = /* @__PURE__ */ __name((round = 0) => ({ n: 0, before: Array(STONES).fill(null), v: [0, 0], red: [], blue: [], round }), "empty");
  var stoneOf = /* @__PURE__ */ __name((n) => n % 2 * 4 + (n >> 1), "stoneOf");
  var last = /* @__PURE__ */ __name((g) => g.n ? run(g.before, stoneOf(g.n - 1), ...g.v) : null, "last");
  var lying = /* @__PURE__ */ __name((g) => last(g)?.rest ?? g.before, "lying");
  var sideOf = /* @__PURE__ */ __name((g, uid) => g.red.includes(uid) ? 0 : g.blue.includes(uid) ? 1 : -1, "sideOf");
  function mayThrow(g, uid, waited) {
    if (g.n >= STONES) return false;
    const turn = g.n % 2, side = sideOf(g, uid), other = turn ? g.red : g.blue, own = turn ? g.blue : g.red;
    return side === turn || side === -1 || !own.length && other.every((u) => u === uid) || waited > WAIT;
  }
  __name(mayThrow, "mayThrow");
  function thrown(g, uid, v) {
    const turn = g.n % 2, next = { ...g, n: g.n + 1, before: lying(g), v, red: [...g.red], blue: [...g.blue] };
    if (sideOf(g, uid) === -1) {
      const team = turn ? next.blue : next.red;
      if (team.length < 8) team.push(uid);
    }
    return next;
  }
  __name(thrown, "thrown");
  var pack = /* @__PURE__ */ __name((g) => ({ n: g.n, round: g.round, v: g.v.map((q) => Math.round(q * 1e3)), at: g.before.flatMap((p) => p ? [Math.round(p[0] * 1e3), Math.round(p[1] * 1e3)] : [-9999, 0]), red: g.red.join(" "), blue: g.blue.join(" ") }), "pack");
  function unpack(raw) {
    const r = raw;
    if (!r || typeof r !== "object") return null;
    const ints = /* @__PURE__ */ __name((v2, count, most) => Array.isArray(v2) && v2.length === count && v2.every((q) => Number.isInteger(q) && Math.abs(q) <= most) ? v2 : null, "ints");
    const at = ints(r.at, STONES * 2, 9999), v = ints(r.v, 2, 2e3), n = Number(r.n), round = Number(r.round), ids = /* @__PURE__ */ __name((q) => String(q ?? "").split(" ").filter(Boolean).slice(0, 8), "ids");
    if (!at || !v || !Number.isInteger(n) || n < 0 || n > STONES || !Number.isInteger(round)) return null;
    return { n, round, v: [v[0] / 1e3, v[1] / 1e3], before: Array.from({ length: STONES }, (_, i) => at[2 * i] === -9999 ? null : [at[2 * i] / 1e3, at[2 * i + 1] / 1e3]), red: ids(r.red), blue: ids(r.blue) };
  }
  __name(unpack, "unpack");

  // src/curlplay.ts
  var PATH = "alp.curl";
  var OVER = 9e3;
  var LEFT_ALONE = 9e4;
  var AIMING = 15e3;
  var COLUMN = 9;
  var rack = /* @__PURE__ */ __name((i) => [-0.18 - 0.15 * (i & 1), (i < 4 ? -1 : 1) * (0.13 + 0.125 * ((i & 3) >> 1))], "rack");
  async function wireCurling(w) {
    const now = w.now ?? (() => performance.now());
    let g = empty(), since = now(), step = "idle", stepAt = 0, aim = 0, rolling = 0, asked = false;
    const timers = /* @__PURE__ */ new Set();
    const later = /* @__PURE__ */ __name((ms, run2) => {
      const t = setTimeout(() => {
        timers.delete(t);
        run2();
      }, ms);
      timers.add(t);
    }, "later");
    const slide = /* @__PURE__ */ __name((i, x, z, vx = 0, vz = 0, lasts = 0) => void w.tell(`Curl${i}:go`, [x, z, vx, vz, lasts].map((v) => v.toFixed(4).padStart(COLUMN)).join("")), "slide");
    const put = /* @__PURE__ */ __name((i, p) => slide(i, p[0], p[1]), "put");
    const show = /* @__PURE__ */ __name((at) => at.forEach((p, i) => put(i, p ?? rack(i))), "show");
    function words(at) {
      const [red, blue] = score(at), top = `<color=#FF5A4A>RED ${red}</color>  :  <color=#5AB4FF>${blue} BLUE</color>`, side = g.n % 2 ? "<color=#5AB4FF>Blue</color>" : "<color=#FF5A4A>Red</color>";
      const team = (g.n % 2 ? g.blue : g.red).filter(w.here), who = team.length ? w.nameOf(team[(g.n >> 1) % team.length]) : "";
      const line = step === "aim" ? "Press: hold the direction" : step === "power" ? "Press: let it slide!" : g.n >= STONES ? red === blue ? "A DRAW!" : `${red > blue ? "RED" : "BLUE"} WINS!` : !g.n ? "Press the table to throw" : `${side}: ${who || "anyone"}, stone ${(g.n >> 1) + 1} of ${STONES / 2}`;
      w.say(`${top}
<size=58%>${line}</size>`);
    }
    __name(words, "words");
    function stop() {
      for (const t of timers) clearTimeout(t);
      timers.clear();
      rolling = 0;
    }
    __name(stop, "stop");
    function quiet() {
      step = "idle";
      void w.tell("Curl:aim", 0);
    }
    __name(quiet, "quiet");
    function take(next, live) {
      const newShot = live && next.round === g.round && next.n === g.n + 1;
      stop();
      if (step !== "idle") quiet();
      g = next;
      since = now();
      const shot = last(g);
      if (!shot || !newShot) {
        show(lying(g));
        words(lying(g));
        return;
      }
      show(g.before);
      words(g.before);
      rolling = now() + shot.lasts * 1e3;
      w.sound("slide", 1);
      for (const l of shot.legs) later(l.t * 1e3, () => slide(l.stone, l.x, l.z, l.vx, l.vz, l.lasts));
      for (const k of shot.knocks) if (k.hard > 0.04) later(k.t * 1e3, () => w.sound("knock", Math.min(1, 0.15 + k.hard)));
      later(shot.lasts * 1e3 + 100, () => {
        rolling = 0;
        since = now();
        show(shot.rest);
        words(shot.rest);
        if (g.n >= STONES) w.sound("win", 1);
      });
    }
    __name(take, "take");
    const share = /* @__PURE__ */ __name((next) => {
      take(next, true);
      void w.store.share(PATH, pack(next), "Curling");
    }, "share");
    w.store.watch(PATH, (raw, live) => {
      const next = unpack(raw);
      if (next && JSON.stringify(pack(next)) !== JSON.stringify(pack(g))) take(next, live);
    });
    take(unpack(await w.store.read(PATH, "Curling")) ?? empty(), false);
    return {
      press() {
        if (rolling || asked) return;
        if (step === "idle") {
          if (g.n >= STONES) {
            share(empty(g.round + 1));
            return;
          }
          if (!mayThrow(g, w.me(), now() - since)) {
            w.sound("no");
            return;
          }
          const i = stoneOf(g.n);
          put(i, [0, 0]);
          step = "aim";
          stepAt = now();
          w.sound("click");
          void w.tell("Curl:aim", 1);
          words(lying(g));
          return;
        }
        asked = true;
        setTimeout(() => {
          asked = false;
        }, 600);
        w.sound("click");
        void w.tell("Curl:ask", step === "aim" ? 1 : 2);
      },
      hear(message) {
        const [what, raw] = message.split(":"), v = Number(raw) / 1e3;
        if (!Number.isFinite(v)) return;
        asked = false;
        if (what === "aim" && step === "aim") {
          aim = Math.max(-1, Math.min(1, v));
          step = "power";
          stepAt = now();
          void w.tell("Curl:aim", 2);
          words(lying(g));
        } else if (what === "power" && step === "power") {
          quiet();
          share(thrown(g, w.me(), aimed(aim, Math.max(0, Math.min(1, v)))));
        }
      },
      // twice a second or so
      tick() {
        const t = now();
        if (step !== "idle" && t - stepAt > AIMING) {
          quiet();
          show(lying(g));
          words(lying(g));
        }
        if (!rolling && step === "idle" && w.isHost() && g.n && t - since > (g.n >= STONES ? OVER : LEFT_ALONE)) share(empty(g.round + 1));
      },
      game: /* @__PURE__ */ __name(() => g, "game")
    };
  }
  __name(wireCurling, "wireCurling");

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
    constructor(course, found = []) {
      __publicField(this, "gate", 0);
      __publicField(this, "missed", 0);
      __publicField(this, "done", false);
      __publicField(this, "last", null);
      __publicField(this, "bells");
      __publicField(this, "course");
      this.course = course;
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
      return this.within(this.course.ice, at);
    }
    onLava(at) {
      return this.within(this.course.lava, at);
    }
    // seven metres below the edge nobody climbs out again
    fell(at) {
      return this.within(this.course.cracks, at, 7);
    }
    within(patches, at, below) {
      return (patches ?? []).some((patch) => patch.some(([z, x, half, edge], i) => {
        const b = patch[i + 1];
        if (!b || at.z < z || at.z >= b[0]) return false;
        const t = (at.z - z) / (b[0] - z);
        return Math.abs(at.x - x - (b[1] - x) * t) < half && (below === void 0 || at.y < edge + (b[3] - edge) * t - below);
      }));
    }
    // through the ground or out over the ridge: nothing down there leads back
    lost(at) {
      const { line } = this.course;
      const [x, y] = line.reduce((best, p) => Math.abs(p[2] - at.z) < Math.abs(best[2] - at.z) ? p : best, line[0]);
      return this.fell(at) || at.y < y - 70 || Math.abs(at.x - x) > 320 || at.z < -120;
    }
    // past the finish the snow ends soon: sliding on over its edge, or through it
    over(at) {
      return at.z > this.course.line.at(-1)[2] - 25 || this.lost(at);
    }
    // the middle of the finish area, where a finished rider can stand
    home() {
      const { line, finish } = this.course, [x, y, z] = line.find((p) => p[2] >= finish + 20) ?? line.at(-1);
      return { position: { x, y, z }, yaw: 0 };
    }
    // the race line a little further down, on snow that carries on: beside where the rider was, never back uphill.
    // Whoever needs it again right away (again: how often) is put past the spot, not in front of it once more.
    rescue(again = 0) {
      const z = this.last?.z ?? 0, { line } = this.course;
      for (let i = line.findIndex((p) => p[2] > z + 15 + 35 * Math.min(again, 3)); i >= 0 && i + 6 < line.length; i++) {
        const [x, y, at] = line[i], [x2, y2, to] = line[i + 6];
        if (this.within(this.course.cracks, { x, y, z: at })) continue;
        if (y - y2 > 0 && y - y2 < (to - at) * 1.1) return { position: { x, y, z: at }, yaw: Math.atan2(x2 - x, to - at) * 180 / Math.PI };
      }
      return this.course.checkpoints.find((c) => c.position.z > z + 5) ?? this.course.checkpoints.at(-1);
    }
  };
  __name(_Run, "Run");
  var Run = _Run;

  // src/start.ts
  function leads(mode, course, picked, calls) {
    const mine = calls.filter((c) => c.mode === mode).sort((a, b) => a.left - b.left), here = mine.find((c) => c.course === course), other = mine.find((c) => c.course !== course);
    if (here) return { course, call: here, other };
    if (!picked && other) return { course: other.course, call: other };
    return { course, other };
  }
  __name(leads, "leads");
  var party = /* @__PURE__ */ __name((c) => c.riders > 1 ? `${c.name} + ${c.riders - 1}` : c.name, "party");
  var countdown = /* @__PURE__ */ __name((ms) => {
    const s = Math.max(0, Math.ceil(ms / 1e3));
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }, "countdown");

  // src/coach.ts
  var SKILLS = ["steer", "jump", "spin", "boost", "flip", "grab", "special"];
  var GAP2 = 13;
  var SHOWN = 4;
  var REACH = 45;
  function makeCoach(lips, w, learned, save) {
    const known = new Set(learned.filter((s) => SKILLS.includes(s))), shown = /* @__PURE__ */ new Map(), stick = w.stick.toLowerCase();
    let last2 = -99, begun = -1, cued = -1;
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
        if (m.t - last2 < GAP2) return null;
        const fits = /* @__PURE__ */ __name((s) => s === "steer" ? true : s === "boost" ? m.boost > 0.25 : s === "jump" ? to > 0.7 && to < 2 : to > 1 && to < 4 && (s !== "special" || m.boost >= 0.95), "fits");
        const next = SKILLS.filter((s) => !known.has(s)).slice(0, known.has("steer") ? 3 : 1).find(fits);
        if (!next) return null;
        last2 = m.t;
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
        last2 = -99;
      },
      done: /* @__PURE__ */ __name(() => SKILLS.every((s) => known.has(s)), "done")
    };
  }
  __name(makeCoach, "makeCoach");

  // src/heat.ts
  var GROUP = 6;
  var GATHER = 3e4;
  var FULL = 6e3;
  var QUICK = 3400;
  var SEATING = 5e3;
  var LONGEST = 75e3;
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
    return { tag: "alp:heat", id: m.id, mode: m.mode, course: Math.floor(num(m.course, 0, 31, 0)), phase: m.phase, left: num(m.left, 0, LONGEST, GATHER), here: m.here === true, ready: m.ready === true, z: num(m.z, -200, 1e5, 0), time: num(m.time, 0, 3600, 0), score: num(m.score, 0, 1e9, 0), wins: num(m.wins, 0, 999, 0), was };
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
    const heat = /* @__PURE__ */ __name((id, mode, course) => {
      let h = heats.get(id);
      if (!h) {
        h = { id, mode, course, riders: /* @__PURE__ */ new Map(), firstDone: 0, settled: false, told: /* @__PURE__ */ new Set() };
        heats.set(id, h);
      }
      return h;
    }, "heat");
    const own = /* @__PURE__ */ __name(() => mine?.riders.get(w.me()), "own");
    const waiting = /* @__PURE__ */ __name((h) => [...h.riders.values()].filter((r) => r.phase === "gather"), "waiting");
    const left = /* @__PURE__ */ __name(() => Math.max(0, goAt - w.now()), "left");
    const fresh = /* @__PURE__ */ __name((phase) => ({ uid: w.me(), name: "You", phase, here: false, ready: false, z: 0, time: 0, score: 0, wins, heard: w.now(), left: 0 }), "fresh");
    const leftOf = /* @__PURE__ */ __name((h) => Math.min(...waiting(h).map((r) => r.left - (w.now() - r.heard))), "leftOf");
    const open = /* @__PURE__ */ __name((mode, course) => [...heats.values()].filter((h) => h !== mine && h.mode === mode && h.course === course && h.riders.size < GROUP && ![...h.riders.values()].some((r) => r.phase === "ride" || r.phase === "done") && waiting(h).length && leftOf(h) > LOCK).sort((a, b) => leftOf(a) - leftOf(b) || (a.id < b.id ? -1 : 1))[0], "open");
    function speak(b) {
      const r = own();
      if (!mine || !r) return;
      said = w.now();
      w.say({ tag: "alp:heat", id: mine.id, mode: mine.mode, course: mine.course, phase: r.phase, left: Math.round(left()), here: r.here, ready: r.ready, z: Math.round(r.z), time: r.time, score: r.score, wins, ...was ? { was } : {}, ...b });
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
    function enter(mode, friends, course = 0) {
      leave(true);
      alone = friends <= 0;
      const h = open(mode, course);
      if (h) join(h, fresh("gather"), w.now() + leftOf(h));
      else join(heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? Date.now().toString(36)}.${count++}`, mode, course), fresh("gather"), w.now() + (friends > 0 ? GATHER : 0));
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
    function moved(z, score2) {
      const r = own();
      if (r && r.phase === "ride") {
        r.z = z;
        r.score = score2;
      }
    }
    __name(moved, "moved");
    function finish(time, score2) {
      const r = own();
      if (!mine || !r) return;
      r.phase = "done";
      r.time = Math.round(time * 1e3) / 1e3;
      r.score = score2;
      mine.firstDone || (mine.firstDone = w.now());
      was = [mine.id, r.time, score2];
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
    function once(kind, uid, name) {
      if (mine.told.has(kind + uid)) return;
      mine.told.add(kind + uid);
      news.push({ kind, name });
    }
    __name(once, "once");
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
        if (h2 === mine) once("gone", uid, r2.name);
      }
      const h = heat(b.id, b.mode, b.course), old = h.riders.get(uid);
      if (old?.phase === "done") {
        old.heard = now;
        old.wins = b.wins;
        return;
      }
      if (b.phase === "out") {
        if (!old || old.phase === "out") return;
        if (old.phase === "gather") h.riders.delete(uid);
        else old.phase = "out";
        if (h === mine) once("gone", uid, name);
        return;
      }
      const r = { uid, name, phase: b.phase === "done" ? "ride" : b.phase, here: b.here, ready: b.ready, z: b.z, time: 0, score: b.score, wins: b.wins, heard: now, left: b.left };
      h.riders.set(uid, r);
      if (h === mine && !old) once("joined", uid, name);
      if (b.phase === "done") result(h, r, b.time, b.score);
      if (h === mine) follow(r);
      else merge(h);
    }
    __name(hear, "hear");
    function result(h, r, time, score2) {
      r.phase = "done";
      r.time = time;
      r.score = score2;
      h.firstDone || (h.firstDone = w.now());
      if (h === mine) news.push({ kind: "finished", name: r.name, time, score: score2 });
    }
    __name(result, "result");
    const lead = /* @__PURE__ */ __name(() => waiting(mine).map((r) => r.uid).sort()[0], "lead");
    function follow(r) {
      const me = own();
      if (!me || me.phase !== "gather") return;
      if (r.phase === "ride") {
        if (me.here) goAt = Math.min(goAt, w.now());
        else enter(mine.mode, 1, mine.course);
        return;
      }
      if (r.uid === lead() && Math.abs(w.now() + r.left - goAt) > 200) goAt = w.now() + r.left;
    }
    __name(follow, "follow");
    function merge(h) {
      const me = own();
      if (!mine || !me || me.phase !== "gather" || h.mode !== mine.mode || h.course !== mine.course || h.id > mine.id || left() < LOCK) return;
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
          if (h === mine) once("gone", r.uid, r.name);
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
            const h = heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? now.toString(36)}.${count++}`, mine.mode, mine.course);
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
      calling: /* @__PURE__ */ __name(() => [0, 1].flatMap((mode) => [...new Set([...heats.values()].map((h) => h.course))].sort((a, b) => a - b).flatMap((course) => {
        const h = open(mode, course);
        return h ? [{ mode, course, riders: waiting(h).length, left: leftOf(h), name: waiting(h)[0].name }] : [];
      })), "calling")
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
    const { world, mounts } = w;
    const HINTS = hints(w.words), hud = makeHud(world, `${w.words.grip} + ${w.words.boost}`);
    const progress = readProgress(w.storage.read(SAVE));
    let stand = null;
    let slope = w.slopes[progress.slope] ?? w.slopes[0], course = slope.course, bellsOn = "";
    const best = /* @__PURE__ */ __name(() => slope.id === "ember" ? progress.ember : progress, "best");
    const seen = /* @__PURE__ */ __name((p) => ({ x: p.x + slope.at.x, y: p.y + slope.at.y, z: p.z + slope.at.z }), "seen");
    let phase = "hut", mode = 0, slot = -1, busy = false, switching = false;
    let run2 = new Run(course), scorer = new Scorer(), startAt = 0, goAt = 0, countShown = -1, hint = 0, doneAt = 0;
    let boost = 0, st = 0, speed = 0, launched = 0, carried = false, icy = false;
    let stick = { x: 0, y: 0 }, held = null;
    let grabs = [], grabAt = 0, grabbed = 0, grabHand = -1, asked = null;
    let rolled = 0, leaned = "none", stillAt = 0;
    const grips = /* @__PURE__ */ new Set();
    let special = null;
    let railTurn = 0, exitAt = -1e9, exitSince = 0, lent = 0, invited = "", picked = false, steered = 0, shown = 0, far2 = { z: 0, at: 0 };
    const now = /* @__PURE__ */ __name(() => performance.now(), "now");
    const secs = /* @__PURE__ */ __name(() => now() / 1e3, "secs");
    const save = /* @__PURE__ */ __name(() => w.storage.write(SAVE, progress), "save");
    const heats = makeHeats({ me: w.me, now, say: /* @__PURE__ */ __name((b) => w.shout(b), "say") });
    const teach = /* @__PURE__ */ __name(() => makeCoach(course.lips ?? [], w.words, progress.learned, (all) => {
      progress.learned = all;
      save();
    }), "teach");
    let coach = teach(), hot = 0;
    const did = /* @__PURE__ */ __name((skill) => {
      if (phase === "ride" && mode !== 1 && coach.did(skill)) hud.pop("GOT IT!", "", 1, 2);
      else if (phase === "ride") coach.did(skill);
    }, "did");
    const toRide = /* @__PURE__ */ __name((message, value) => w.tell(`Ride${slot}:${message}`, value), "toRide");
    function hut() {
      shelve();
      const mine = best(), r = raceMedal(mine.race || 1e9, slope.times), t = trickMedal(mine.trick);
      best3 = [
        mine.race ? `Best ${clock(mine.race)}  ${MEDALS[r]}` : `Bronze: ${clock(slope.times[0]).slice(0, -3)}`,
        mine.trick ? `Best ${big(mine.trick)}  ${MEDALS[t]}` : `Bronze: ${big(TRICK_MEDALS[0])}`,
        `Cowbells ${mine.bells.length} / ${course.bells.length}`
      ];
      signs(heats.calling());
      const next = nextUnlock(progress.career);
      world.say("Specials", "<size=128%>" + SPECIALS.map((s) => progress.career >= s.unlock ? `<color=#FFD640>${s.name}</color>  ${s.way}` : `<color=#FFFFFF66>${s.name}  ${big(s.unlock)}</color>`).join("\n") + `
<size=80%>Career ${big(progress.career)}${next ? "" : "  ALL YOURS"}</size></size>`);
      world.say("Welcome", `Pick a mountain at the table
Boards on the right, then through a gate`);
    }
    __name(hut, "hut");
    let rack2 = Math.floor(designOf(progress.gear) / 4);
    function shelve() {
      for (let i = 0; i < RACKS; i++) world.show(`GearSet${i}`, i === rack2);
      for (let i = 0; i < SPOTS; i++) {
        const g = gearOn(rack2, i), d = DESIGNS[designOf(g)];
        world.say(`GearName${i}`, progress.gear === g ? `<color=#FFD640>${d.name}
YOURS</color>` : gearOpen(progress, g) ? d.name : `<color=#C9D2E6>${d.name}${d.far ? `  <size=70%>${d.far(progress)}</size>` : ""}
<size=70%>${d.need}</size></color>`);
      }
      world.say("GearPage", `<b>MORE ></b>
${rack2 + 1} / ${RACKS}
<size=70%>${DESIGNS.filter((_, i) => skinOpen(progress, i)).length} of ${DESIGNS.length}
earned</size>`);
    }
    __name(shelve, "shelve");
    function moreGear() {
      rack2 = (rack2 + 1) % RACKS;
      world.sound("click");
      shelve();
    }
    __name(moreGear, "moreGear");
    const feat = /* @__PURE__ */ __name((f) => {
      if (!progress.feats.includes(f)) progress.feats.push(f);
    }, "feat");
    let best3 = ["", "", ""];
    const signed = [];
    function signs(calls) {
      for (const m of [0, 1, 2]) {
        const to = leads(m, slope.index, picked, calls), text = `<b>${w.slopes[to.course]?.name ?? ""}</b>
${to.call ? `<color=#FFD640>${party(to.call)}  ${countdown(to.call.left)}</color>` : best3[m]}`, join = to.other ? `<b>JOIN ${party(to.other)}</b>
${w.slopes[to.other.course]?.name ?? ""}  ${countdown(to.other.left)}` : "";
        if (signed[m] !== text) world.say(`ModeInfo${m}`, signed[m] = text);
        if (signed[m + 3] !== join && world.has(`Join${m}`)) {
          if (!signed[m + 3] !== !join) world.show(`Join${m}`, Boolean(join));
          signed[m + 3] = join;
          if (join) world.say(`JoinText${m}`, join);
        }
      }
    }
    __name(signs, "signs");
    function pickSlope(i, quiet = false) {
      const to = w.slopes[i];
      if (!to || phase !== "hut" || busy && !quiet) return;
      if (to !== slope) {
        slope = to;
        course = to.course;
        progress.slope = i;
        save();
        coach = teach();
        run2 = new Run(course);
        w.picked?.(i);
      }
      void w.tell("Map:show", i);
      if (!quiet) {
        picked = true;
        world.sound("click");
        hut();
      }
    }
    __name(pickSlope, "pickSlope");
    function pickGear(spot) {
      const g = gearOn(rack2, spot);
      if (!gearOpen(progress, g)) {
        world.sound("miss");
        world.say(`GearName${spot}`, `<color=#FF9A7A>Still to earn
<size=62%>${DESIGNS[designOf(g)].need}</size></color>`);
        setTimeout(shelve, 2600);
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
      const s = w.settings(), h = slope.homes[slot];
      if (h) await world.place(`Home${slot}`, seen({ x: h[0], y: h[1], z: h[2] }), 0);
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
    async function start(next, join = false) {
      if (busy || phase !== "hut") return;
      if (freeSlot(next) < 0) {
        world.sound("miss");
        world.say("Welcome", "All eight boards are out.\nOne is back in a minute.");
        return;
      }
      busy = true;
      mode = next;
      world.sound("click");
      const to = leads(next, slope.index, picked, heats.calling()), course2 = join && to.other ? to.other.course : to.course;
      if (course2 !== slope.index) pickSlope(course2, true);
      phase = "boarding";
      if (mode !== 2) heats.enter(mode, w.idle(), slope.index);
      const here = w.maps[slope.id].ready();
      if (!await w.travel.to(slope.id)) {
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
        if (on) {
          await w.tell("World:slope", slope.index);
          line();
        }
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
      stand = null;
      run2 = new Run(course, best().bells);
      hot = 0;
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
      if (bellsOn !== slope.id) {
        bellsOn = slope.id;
        course.bells.forEach((b, i) => {
          if (world.has(`Bell${i}`)) void world.place(`Bell${i}`, seen(b), 0);
        });
      }
      for (let i = 0; i < 16; i++) world.show(`Bell${i}`, i < course.bells.length && !best().bells.includes(i));
      world.show("Next", mode === 0);
      if (mode === 0) nextGate();
      void w.tell(`${slope.ghosts}:go`, mode === 0 ? 1 : 0);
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
      const g = course.gates[run2.gate];
      if (g) void world.place("Next", seen(g.position), g.yaw);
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
      if (mode === 0) void w.tell(`${slope.ghosts}:go`, 2);
    }
    __name(go, "go");
    function unlocks(before, gearBefore) {
      const won = DESIGNS.flatMap((_, i) => !gearBefore[i] && skinOpen(progress, i) ? [i] : []);
      if (won.length) {
        progress.skins.push(...won);
        save();
      }
      const news = [...unlocked(progress.career).filter((s) => s.unlock > before).map((s) => `New special: ${s.name}`), ...won.map((i) => `New board and skis: ${DESIGNS[i].name}`)];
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
    const openNow = /* @__PURE__ */ __name(() => DESIGNS.map((_, i) => skinOpen(progress, i)), "openNow");
    function earned(change) {
      const before = progress.career, gear = openNow();
      change();
      save();
      unlocks(before, gear);
    }
    __name(earned, "earned");
    function finish() {
      phase = "done";
      doneAt = now();
      void w.maps.hut.load();
      void toRide("hold", 1);
      void toRide("spspin", 0);
      void toRide("spflip", 0);
      special = null;
      const before = progress.career, gear = openNow(), seconds = (now() - startAt) / 1e3 + run2.missed * GATE_PENALTY;
      scorer.settle(secs(), true);
      progress.career += scorer.score;
      feat(`down:${slope.id}`);
      let medal = 0, line2 = "", sub = "";
      if (mode === 0) {
        medal = raceMedal(seconds, slope.times);
        const mine = best(), record = !mine.race || seconds < mine.race;
        if (record) mine.race = seconds;
        hud.top(clock(seconds));
        line2 = medal ? `${MEDALS[medal]} MEDAL` : "FINISH";
        sub = `${clock(seconds)}${run2.missed ? `  (${run2.missed} missed, +${run2.missed * GATE_PENALTY} s)` : ""}${record ? "  NEW BEST" : ""}`;
        if (medal < 3) sub += `    ${(seconds - slope.times[medal]).toFixed(1)} s to ${MEDALS[medal + 1]}`;
        w.ranked("race", slope.index);
      } else if (mode === 1) {
        medal = trickMedal(scorer.score);
        const mine = best(), record = scorer.score > mine.trick;
        if (record) mine.trick = scorer.score;
        line2 = medal ? `${MEDALS[medal]} MEDAL` : big(scorer.score);
        sub = `${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}${scorer.best.points ? `    Best: ${scorer.best.name}` : ""}`;
        if (medal < 3) sub += `    ${big(TRICK_MEDALS[medal] - scorer.score)} to ${MEDALS[medal + 1]}`;
        w.ranked("trick", slope.index);
      } else {
        line2 = "DOWN THE MOUNTAIN";
        sub = `Cowbells ${best().bells.length} / ${course.bells.length}    ${big(scorer.score)} trick points`;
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
        void w.tell(`${slope.ghosts}:go`, 0);
      }
      if (mode !== 2) {
        const mates = heats.group().filter((r) => r.uid !== w.me() && r.phase !== "out").length;
        heats.enter(mode, Math.max(w.idle(), mates), slope.index);
      }
      const off = /* @__PURE__ */ __name(async () => {
        mounts.dismount();
        phase = "boarding";
        for (let i = 0; i < 40 && slot >= 0 && mounts.view(slot).mine; i++) await wait(100);
      }, "off");
      if (slope.id === "village") await w.travel.to("hut", async () => {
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
      const won = stand, step = won && w.podium?.spot(won.place);
      stand = null;
      heats.leave();
      phase = "hut";
      picked = false;
      busy = true;
      const was = slot;
      hud.wipe();
      void w.tell(`${slope.ghosts}:go`, 0);
      world.show("Next", false);
      await w.travel.home(step || void 0, async () => {
        world.show("Hud", false);
        const h = w.slopes[0].homes[was];
        if (h && slope.index) await world.place(`Home${was}`, { x: h[0], y: h[1], z: h[2] }, 0);
        void w.tell(`Ride${was}:home`, 1);
      }, step?.yaw);
      slot = -1;
      busy = false;
      hut();
      if (won) w.podium?.show(won.names);
    }
    __name(left, "left");
    const TH = ["", "1st", "2nd", "3rd", "4th", "5th", "6th"];
    function results() {
      const all = mode === 2 ? [] : heats.group(), call = mode === 2 ? void 0 : heats.calling().find((c) => c.mode === mode && c.course === slope.index);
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
        earned(() => {
          progress.career += WIN_BONUS;
          feat("win");
        });
      }
      if (phase === "done") stand = { place: n.place, names: heats.group().filter((r) => r.phase === "done").map((r) => r.uid === w.me() ? w.myName?.() ?? "" : r.name) };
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
      const all = phase === "hut" ? heats.calling() : [], call = [...all].sort((a, b) => a.left - b.left)[0], to = call && leads(call.mode, slope.index, picked, all);
      const text = call ? `<b>${party(call)}: ${MODE_NAMES[call.mode]}</b>  ${w.slopes[call.course]?.name ?? ""}
${to?.course === call.course ? `Walk through the ${call.mode === 0 ? "red" : "yellow"} gate to join` : `JOIN button at the ${call.mode === 0 ? "red" : "yellow"} gate`}    ${countdown(call.left)}` : "";
      if (phase === "hut") signs(all);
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
        earned(() => feat("word"));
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
      const c = run2.rescue(rescues);
      far2 = { z: c.position.z, at: secs() + 2 };
      hud.pop("BACK ON TRACK", "", 1.5, 3);
      put(c);
    }
    __name(carryBack, "carryBack");
    function put(c) {
      carried = true;
      for (const [k, v] of [["yaw", c.yaw], ["x", seen(c.position).x + HUB.x], ["y", seen(c.position).y + HUB.y + 1.6], ["z", seen(c.position).z + HUB.z], ["goto", 1]]) void toRide(k, v);
    }
    __name(put, "put");
    function hear(text) {
      const [what, ...rest] = text.replace(/"/g, "").split(":");
      const n = rest.map(Number);
      if (n.some((v) => !Number.isFinite(v)) || phase === "hut") return;
      if (what === "p") return moved({ x: n[0] / 10 - HUB.x - slope.at.x, y: n[1] / 10 - HUB.y - slope.at.y, z: n[2] / 10 - HUB.z - slope.at.z });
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
        run2.last = at;
        if (phase === "done" && !busy && !carried && run2.over(at)) put(run2.home());
        return;
      }
      if (at.z > HUT_GONE && w.maps.hut.ready()) w.maps.hut.drop();
      if (!carried && run2.lost(at)) carryBack();
      if (at.z > far2.z + 12 || stick.y < -0.4 || mode === 2) far2 = { z: Math.max(at.z, mode === 2 ? at.z : far2.z), at: secs() };
      else if (!carried && secs() - far2.at > 5) carryBack();
      const ice = st === 0 && run2.onIce(at);
      if (ice !== icy) {
        icy = ice;
        void toRide("ice", ice ? 1 : 0);
      }
      if (st === 0 && run2.onLava(at)) {
        if (!hot) {
          hot = secs();
          world.sound("boost");
          hud.pop("HOT! HOT! HOT!", "", 1.2, 2);
        }
        void toRide("boost", 0.012);
        world.buzz(0.25, 0.06);
      } else if (hot) {
        const r = scorer.lava(secs() - hot, secs());
        hot = 0;
        if (r) landed(r, 2);
      }
      if (mode !== 2) heats.moved(at.z, scorer.score);
      for (const pass of run2.move(at, carried)) {
        if (pass.kind === "finish") {
          finish();
          return;
        }
        if (pass.kind === "bell") {
          earned(() => {
            best().bells.push(pass.index);
            if (best().bells.length === course.bells.length) progress.career += 1e4;
          });
          world.show(`Bell${pass.index}`, false);
          world.sound("cowbell");
          world.buzz(0.5, 0.15);
          const all = best().bells.length === course.bells.length;
          if (all) world.sound("unlock");
          hud.pop(all ? "ALL THE COWBELLS!" : "COWBELL!", all ? "+10 000 career points" : `${best().bells.length} of ${course.bells.length}`, 2.6, 4);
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
      if (!coach.done() && run2.last && !special) {
        const tip = coach.tip({ t: secs(), grounded: st === 0, at: run2.last, speed, boost, crouched: Boolean(held?.jump) });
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
        const z = run2.last?.z ?? 0;
        let ahead = 0;
        for (const time of slope.times) {
          const at = Math.min(slope.pace.z.length - 1, s * slope.pace.seconds / time), k = Math.floor(at);
          if (slope.pace.z[k] > z) ahead++;
        }
        hud.time(s + run2.missed * GATE_PENALTY, heats.group().length > 1 ? `${TH[heats.place().place]} of ${heats.place().of}` : TH[ahead + 1]);
      } else if (mode === 1) hud.top(big(scorer.score), scorer.mult ? `+${big(scorer.pot)} x${scorer.mult}` : "");
    }
    __name(tick, "tick");
    hut();
    world.show("Hud", false);
    world.show("Next", false);
    void w.tell("Map:show", slope.index);
    return {
      start,
      pickGear,
      moreGear,
      pickSlope: /* @__PURE__ */ __name((i) => pickSlope(i), "pickSlope"),
      nextSlope: /* @__PURE__ */ __name((by) => pickSlope((slope.index + by + w.slopes.length) % w.slopes.length), "nextSlope"),
      slope: /* @__PURE__ */ __name(() => slope.index, "slope"),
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

  // src/songs.ts
  var SONGS = [
    { title: "Hut Beat" }
  ];
  var idOf = /* @__PURE__ */ __name((song) => song.file ?? "world", "idOf");
  var songOf = /* @__PURE__ */ __name((id, songs = SONGS) => songs.find((s) => idOf(s) === id) ?? null, "songOf");
  var after = /* @__PURE__ */ __name((id, songs = SONGS) => songs[(songs.findIndex((s) => idOf(s) === id) + 1) % songs.length], "after");

  // src/jukebox.ts
  var PATH2 = "alp.song";
  var LOUD = [0, 0.1, 0.2, 0.32, 0.5, 0.75];
  var START = 3;
  var NEXT_EVERY = 1500;
  var POLL = 700;
  var readLevel = /* @__PURE__ */ __name((raw, first) => typeof raw === "number" && Number.isInteger(raw) && raw >= 0 && raw < LOUD.length ? raw : first, "readLevel");
  async function makeJukebox(w) {
    const songs = w.songs ?? SONGS, now = w.now ?? (() => performance.now());
    let level = readLevel(w.storage.read("alpspace.loud"), w.first), song = songs[0], pressed = -Infinity, streams = null, heard = "";
    const draw = /* @__PURE__ */ __name(() => w.say(`${song.title}
<size=62%><color=#FFD640>${level ? `VOLUME ${level} / ${LOUD.length - 1}` : "MUTED FOR YOU"}</color></size>`), "draw");
    function apply() {
      const file = song.file && streams;
      w.built(file ? 0 : LOUD[level]);
      if (streams) {
        streams.volume(LOUD[level]);
        if (file && level) {
          streams.choose(song.file);
          streams.play();
        } else streams.pause();
      }
      draw();
    }
    __name(apply, "apply");
    const take = /* @__PURE__ */ __name((raw) => {
      const s = songOf(raw, songs);
      if (s && s !== song) {
        song = s;
        apply();
      }
    }, "take");
    w.store.watch(PATH2, take);
    take(await w.store.read(PATH2, "Jukebox"));
    const share = /* @__PURE__ */ __name((s) => {
      song = s;
      apply();
      void w.store.share(PATH2, idOf(s), "Jukebox");
    }, "share");
    const louder = /* @__PURE__ */ __name((by) => {
      level = Math.max(0, Math.min(LOUD.length - 1, level + by));
      w.storage.write("alpspace.loud", level);
      w.press(by > 0 ? "Louder" : "Quieter");
      apply();
    }, "louder");
    apply();
    void w.streams.then((s) => {
      streams = s;
      if (s) apply();
    }, () => void 0);
    (w.every ?? setInterval)(() => {
      if (!streams) return;
      void streams.update(now());
      const v = streams.view(), id = v.track?.id ?? "";
      if (song.file && v.wanted && v.playing && id !== heard) {
        heard = id;
        if (id !== song.file && w.isHost()) {
          const s = after(song.file, songs);
          share(s);
        }
      }
    }, POLL);
    return {
      next() {
        const t = now();
        if (t - pressed < NEXT_EVERY) return;
        pressed = t;
        w.press("Next");
        share(after(idOf(song), songs));
      },
      louder: /* @__PURE__ */ __name(() => louder(1), "louder"),
      quieter: /* @__PURE__ */ __name(() => louder(-1), "quieter"),
      play(id) {
        const s = songOf(id, songs);
        if (s) share(s);
      },
      song: /* @__PURE__ */ __name(() => song, "song"),
      level: /* @__PURE__ */ __name(() => level, "level")
    };
  }
  __name(makeJukebox, "makeJukebox");

  // ../Assets/Alpspace/bundles.json
  var bundles_default = { host: "https://github.com/Ladypoly/Alpspace/releases/download/world-files/", hut: "Hut-2612251003.bee", slope: "VillageRun-2612250529.bee", ember: "EmberBowl-2612250615.bee" };

  // src/maps.ts
  var TRIES = 3;
  var STEP2 = 100;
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
        for (let t = 0; t < PATIENCE; t += STEP2) {
          await yard.wait(STEP2);
          if (tag !== mine) return false;
          come = Math.max(come, Math.min(1, yard.progress(mine)));
          const state = mine.getAttribute("data-bs-state");
          if (state === "mounted" && yard.ended(mine)) {
            if (await yard.there(marker)) {
              if (tag !== mine) return false;
              up = true;
              return true;
            }
            if ((late += STEP2) > GRACE) {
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
    const { host, hut, slope, ember } = bundles_default;
    const local = location.hostname === "localhost" ? "http://localhost:42170/" : null;
    return { hut: place("alpspace-hut", addressOf(hut, host, local), "AL_HutHere"), village: place("alpspace-village", addressOf(slope, host, local), "AL_SlopeHere"), ember: place("alpspace-ember", addressOf(ember, host, local), "AL_EmberHere") };
  }
  __name(makeMaps, "makeMaps");

  // ../Assets/Alpspace/Hub/hub_layout.json
  var hub_layout_default = {
    about: "Alpspace hub sockets. Unity hub-local metres, Y up, +Z out of the door towards the slope. Written by tools/hub_layout.py.",
    version: 1,
    spawn: {
      position: [0, 0, -12.2],
      forward: [0, 0, 1],
      clearRadius: 1.5
    },
    door: {
      position: [0, 0, -1.4],
      forward: [0, 0, 1],
      width: 3.2,
      height: 2.65
    },
    mapTable: {
      position: [0, 0.82, -7.6],
      forward: [0, 0, -1],
      topHeight: 0.82,
      radius: 1.25
    },
    specialsBoard: {
      position: [-2.75, 1.85, -14.42],
      forward: [0, 0, 1],
      width: 3,
      height: 1.7
    },
    leaderboard: {
      position: [2.45, 1.85, -14.42],
      forward: [0, 0, 1],
      width: 2.4,
      height: 1.7
    },
    trophyShelf: {
      position: [0, 1.12, -14.36],
      forward: [0, 0, 1],
      width: 1.9,
      height: 1.3,
      depth: 0.32
    },
    rackSnowboard: {
      position: [8.62, 1.15, -5.6],
      forward: [-1, 0, 0],
      width: 2.4,
      height: 2
    },
    rackSkis: {
      position: [8.62, 1.15, -3.1],
      forward: [-1, 0, 0],
      width: 2,
      height: 2
    },
    gearMounts: [
      {
        name: "board0",
        position: [8.877, 1.08, -6.515],
        forward: [-1, 0, 0],
        spacing: 0.56,
        label: {
          position: [8.655, 0.2, -6.515],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "board1",
        position: [8.877, 1.08, -5.955],
        forward: [-1, 0, 0],
        spacing: 0.56,
        label: {
          position: [8.655, 0.2, -5.955],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "board2",
        position: [8.877, 1.08, -5.395],
        forward: [-1, 0, 0],
        spacing: 0.56,
        label: {
          position: [8.655, 0.2, -5.395],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "board3",
        position: [8.877, 1.08, -4.835],
        forward: [-1, 0, 0],
        spacing: 0.56,
        label: {
          position: [8.655, 0.2, -4.835],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "skis0",
        position: [8.877, 1.16, -4.005],
        forward: [-1, 0, 0],
        spacing: 0.54,
        label: {
          position: [8.655, 0.2, -4.005],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "skis1",
        position: [8.877, 1.16, -3.465],
        forward: [-1, 0, 0],
        spacing: 0.54,
        label: {
          position: [8.655, 0.2, -3.465],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "skis2",
        position: [8.877, 1.16, -2.925],
        forward: [-1, 0, 0],
        spacing: 0.54,
        label: {
          position: [8.655, 0.2, -2.925],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      },
      {
        name: "skis3",
        position: [8.877, 1.16, -2.385],
        forward: [-1, 0, 0],
        spacing: 0.54,
        label: {
          position: [8.655, 0.2, -2.385],
          forward: [-1, 0, 0],
          width: 0.42,
          height: 0.13
        }
      }
    ],
    fire: {
      position: [-5.4, 0.55, -9.8],
      radius: 0.55
    },
    fireBowl: {
      position: [-6.9, 0.62, 3],
      radius: 0.38
    },
    chimneyTop: {
      position: [-5.4, 9.6, -9.8]
    },
    cableCar: {
      position: [10.3, 0, 2.6],
      forward: [1, 0, 0],
      gondola: [12.35, 0, 2.6],
      doorWidth: 1.2
    },
    slopeStart: {
      position: [0, -0.6, 22],
      forward: [0, 0, 1],
      width: 17
    },
    stringLights: [
      {
        start: [-8.8, 3.2, -3.6],
        end: [0, 3.32, -3.6],
        sag: 0.42,
        bulbs: [
          [-8.067, 3.082, -3.6],
          [-7.333, 2.987, -3.6],
          [-6.6, 2.915, -3.6],
          [-5.867, 2.867, -3.6],
          [-5.133, 2.842, -3.6],
          [-4.4, 2.84, -3.6],
          [-3.667, 2.862, -3.6],
          [-2.933, 2.907, -3.6],
          [-2.2, 2.975, -3.6],
          [-1.467, 3.067, -3.6],
          [-0.733, 3.182, -3.6]
        ]
      },
      {
        start: [0, 3.32, -3.6],
        end: [8.8, 3.2, -3.6],
        sag: 0.42,
        bulbs: [
          [0.733, 3.182, -3.6],
          [1.467, 3.067, -3.6],
          [2.2, 2.975, -3.6],
          [2.933, 2.907, -3.6],
          [3.667, 2.862, -3.6],
          [4.4, 2.84, -3.6],
          [5.133, 2.842, -3.6],
          [5.867, 2.867, -3.6],
          [6.6, 2.915, -3.6],
          [7.333, 2.987, -3.6],
          [8.067, 3.082, -3.6]
        ]
      },
      {
        start: [-8.8, 3.2, -6.6],
        end: [-2.2, 3.3, -6.6],
        sag: 0.38,
        bulbs: [
          [-8.067, 3.061, -6.6],
          [-7.333, 2.96, -6.6],
          [-6.6, 2.896, -6.6],
          [-5.867, 2.869, -6.6],
          [-5.133, 2.88, -6.6],
          [-4.4, 2.929, -6.6],
          [-3.667, 3.015, -6.6],
          [-2.933, 3.139, -6.6]
        ]
      },
      {
        start: [2.2, 3.3, -6.6],
        end: [8.8, 3.2, -6.6],
        sag: 0.38,
        bulbs: [
          [2.933, 3.139, -6.6],
          [3.667, 3.015, -6.6],
          [4.4, 2.929, -6.6],
          [5.133, 2.88, -6.6],
          [5.867, 2.869, -6.6],
          [6.6, 2.896, -6.6],
          [7.333, 2.96, -6.6],
          [8.067, 3.061, -6.6]
        ]
      },
      {
        start: [0, 3.32, -12.6],
        end: [8.8, 3.2, -12.6],
        sag: 0.42,
        bulbs: [
          [0.733, 3.182, -12.6],
          [1.467, 3.067, -12.6],
          [2.2, 2.975, -12.6],
          [2.933, 2.907, -12.6],
          [3.667, 2.862, -12.6],
          [4.4, 2.84, -12.6],
          [5.133, 2.842, -12.6],
          [5.867, 2.867, -12.6],
          [6.6, 2.915, -12.6],
          [7.333, 2.987, -12.6],
          [8.067, 3.082, -12.6]
        ]
      },
      {
        start: [-8.8, 3.2, -12.6],
        end: [0, 3.32, -12.6],
        sag: 0.42,
        bulbs: [
          [-8.067, 3.082, -12.6],
          [-7.333, 2.987, -12.6],
          [-6.6, 2.915, -12.6],
          [-5.867, 2.867, -12.6],
          [-5.133, 2.842, -12.6],
          [-4.4, 2.84, -12.6],
          [-3.667, 2.862, -12.6],
          [-2.933, 2.907, -12.6],
          [-2.2, 2.975, -12.6],
          [-1.467, 3.067, -12.6],
          [-0.733, 3.182, -12.6]
        ]
      },
      {
        start: [-9.7, 3.35, -1],
        end: [-9.75, 3.05, 5.2],
        sag: 0.5,
        bulbs: [
          [-9.705, 3.14, -0.38],
          [-9.71, 2.97, 0.24],
          [-9.715, 2.84, 0.86],
          [-9.72, 2.75, 1.48],
          [-9.725, 2.7, 2.1],
          [-9.73, 2.69, 2.72],
          [-9.735, 2.72, 3.34],
          [-9.74, 2.79, 3.96],
          [-9.745, 2.9, 4.58]
        ]
      },
      {
        start: [-9.75, 3.05, 5.2],
        end: [-9.75, 3.05, 10.7],
        sag: 0.45,
        bulbs: [
          [-9.75, 2.872, 5.811],
          [-9.75, 2.739, 6.422],
          [-9.75, 2.65, 7.033],
          [-9.75, 2.606, 7.644],
          [-9.75, 2.606, 8.256],
          [-9.75, 2.65, 8.867],
          [-9.75, 2.739, 9.478],
          [-9.75, 2.872, 10.089]
        ]
      },
      {
        start: [9.7, 3.35, -1],
        end: [9.75, 3.05, 5.2],
        sag: 0.5,
        bulbs: [
          [9.705, 3.14, -0.38],
          [9.71, 2.97, 0.24],
          [9.715, 2.84, 0.86],
          [9.72, 2.75, 1.48],
          [9.725, 2.7, 2.1],
          [9.73, 2.69, 2.72],
          [9.735, 2.72, 3.34],
          [9.74, 2.79, 3.96],
          [9.745, 2.9, 4.58]
        ]
      },
      {
        start: [9.75, 3.05, 5.2],
        end: [9.75, 3.05, 10.7],
        sag: 0.45,
        bulbs: [
          [9.75, 2.872, 5.811],
          [9.75, 2.739, 6.422],
          [9.75, 2.65, 7.033],
          [9.75, 2.606, 7.644],
          [9.75, 2.606, 8.256],
          [9.75, 2.65, 8.867],
          [9.75, 2.739, 9.478],
          [9.75, 2.872, 10.089]
        ]
      }
    ],
    summitFrontEdge: [
      [-22, -9.799, 22],
      [-20, -6.393, 22],
      [-18, -4.061, 22],
      [-16, -2.539, 22],
      [-14, -1.624, 22],
      [-12, -1.071, 22],
      [-10, -0.719, 22],
      [-8, -0.6, 22],
      [-6, -0.6, 22],
      [-4, -0.6, 22],
      [-2, -0.6, 22],
      [0, -0.6, 22],
      [2, -0.6, 22],
      [4, -0.6, 22],
      [6, -0.6, 22],
      [8, -0.6, 22],
      [10, -0.717, 22],
      [12, -1.077, 22],
      [14, -1.669, 22],
      [16, -2.593, 22],
      [18, -4.095, 22],
      [20, -6.4, 22],
      [22, -9.798, 22]
    ],
    podium: [
      {
        place: 1,
        position: [8.05, 0.62, 5],
        forward: [-1, 0, 0]
      },
      {
        place: 2,
        position: [8.05, 0.42, 5.97],
        forward: [-1, 0, 0]
      },
      {
        place: 3,
        position: [8.05, 0.28, 4.03],
        forward: [-1, 0, 0]
      },
      {
        place: 4,
        position: [8.03, 0.165, 7.02],
        forward: [-1, 0, 0]
      },
      {
        place: 5,
        position: [8.03, 0.145, 2.98],
        forward: [-1, 0, 0]
      },
      {
        place: 6,
        position: [8.47, 0.125, 7.72],
        forward: [-1, 0, 0]
      }
    ],
    solids: [
      {
        c: [-9.2, 1.65, -8.1],
        s: [0.44, 3.3, 13.8],
        rotY: 0,
        name: "wall_left"
      },
      {
        c: [9.2, 1.65, -8.1],
        s: [0.44, 3.3, 13.8],
        rotY: 0,
        name: "wall_right"
      },
      {
        c: [0, 2.75, -14.8],
        s: [18.8, 5.5, 0.44],
        rotY: 0,
        name: "wall_back"
      },
      {
        c: [-5.5, 2.25, -1.4],
        s: [7.8, 4.5, 0.4],
        rotY: 0,
        name: "wall_front"
      },
      {
        c: [5.5, 2.25, -1.4],
        s: [7.8, 4.5, 0.4],
        rotY: 0,
        name: "wall_front"
      },
      {
        c: [0, 3.575, -1.4],
        s: [3.2, 1.85, 0.4],
        rotY: 0,
        name: "door_head"
      },
      {
        c: [-5.4, 0.31, -9.8],
        s: [2.2, 0.62, 1.9],
        rotY: 0,
        name: "fireplace"
      },
      {
        c: [-5.4, 0.31, -9.8],
        s: [1.9, 0.62, 2.2],
        rotY: 0,
        name: "fireplace"
      },
      {
        c: [-5.4, 2.675, -9.8],
        s: [1.6, 1.45, 1.6],
        rotY: 0,
        name: "hood"
      },
      {
        c: [-7.197, 0.23, -7.524],
        s: [0.9, 0.46, 1.148],
        rotY: -128.29,
        name: "sofa_seat"
      },
      {
        c: [-7.882, 0.23, -8.3],
        s: [0.9, 0.46, 1.148],
        rotY: -148.86,
        name: "sofa_seat"
      },
      {
        c: [-8.251, 0.23, -9.268],
        s: [0.9, 0.46, 1.148],
        rotY: -169.43,
        name: "sofa_seat"
      },
      {
        c: [-8.256, 0.23, -10.304],
        s: [0.9, 0.46, 1.148],
        rotY: -190,
        name: "sofa_seat"
      },
      {
        c: [-7.897, 0.23, -11.275],
        s: [0.9, 0.46, 1.148],
        rotY: -210.57,
        name: "sofa_seat"
      },
      {
        c: [-7.219, 0.23, -12.058],
        s: [0.9, 0.46, 1.148],
        rotY: -231.14,
        name: "sofa_seat"
      },
      {
        c: [-6.31, 0.23, -12.554],
        s: [0.9, 0.46, 1.148],
        rotY: -251.71,
        name: "sofa_seat"
      },
      {
        c: [-7.389, 0.69, -7.28],
        s: [0.28, 0.46, 1.148],
        rotY: -128.29,
        name: "sofa_back"
      },
      {
        c: [-8.147, 0.69, -8.14],
        s: [0.28, 0.46, 1.148],
        rotY: -148.86,
        name: "sofa_back"
      },
      {
        c: [-8.556, 0.69, -9.211],
        s: [0.28, 0.46, 1.148],
        rotY: -169.43,
        name: "sofa_back"
      },
      {
        c: [-8.561, 0.69, -10.357],
        s: [0.28, 0.46, 1.148],
        rotY: -190,
        name: "sofa_back"
      },
      {
        c: [-8.164, 0.69, -11.433],
        s: [0.28, 0.46, 1.148],
        rotY: -210.57,
        name: "sofa_back"
      },
      {
        c: [-7.414, 0.69, -12.3],
        s: [0.28, 0.46, 1.148],
        rotY: -231.14,
        name: "sofa_back"
      },
      {
        c: [-6.407, 0.69, -12.848],
        s: [0.28, 0.46, 1.148],
        rotY: -251.71,
        name: "sofa_back"
      },
      {
        c: [0, 0.41, -7.6],
        s: [2.4, 0.82, 1],
        rotY: 0,
        name: "map_table"
      },
      {
        c: [0, 0.41, -7.6],
        s: [2.4, 0.82, 1],
        rotY: 90,
        name: "map_table"
      },
      {
        c: [0, 0.41, -7.6],
        s: [2.3, 0.82, 1],
        rotY: 45,
        name: "map_table"
      },
      {
        c: [0, 0.41, -7.6],
        s: [2.3, 0.82, 1],
        rotY: 135,
        name: "map_table"
      },
      {
        c: [6, 0.475, -11.1],
        s: [0.7, 0.95, 5],
        rotY: 0,
        name: "bar"
      },
      {
        c: [7.35, 0.475, -13.35],
        s: [2, 0.95, 0.5],
        rotY: 0,
        name: "bar_return"
      },
      {
        c: [8.72, 1.15, -11.1],
        s: [0.5, 2.3, 5],
        rotY: 0,
        name: "back_bar"
      },
      {
        c: [8.9, 1.15, -4.45],
        s: [0.2, 2.3, 5],
        rotY: 0,
        name: "rack"
      },
      {
        c: [0, 1.625, -14.35],
        s: [2, 1.35, 0.35],
        rotY: 0,
        name: "trophies"
      },
      {
        c: [-6.9, 0.475, -3.9],
        s: [0.8, 0.95, 0.8],
        rotY: 0,
        name: "barrel_table"
      },
      {
        c: [-7.85, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateRace_leg"
      },
      {
        c: [-4.15, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateRace_leg"
      },
      {
        c: [-1.85, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateTricks_leg"
      },
      {
        c: [1.85, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateTricks_leg"
      },
      {
        c: [4, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateFreeride_leg"
      },
      {
        c: [8, 1.5, 8.6],
        s: [0.6, 3, 0.7],
        rotY: 0,
        name: "gateFreeride_leg"
      },
      {
        c: [-9.9, 0.525, 4.9],
        s: [0.16, 1.05, 12],
        rotY: 0,
        name: "rail"
      },
      {
        c: [9.9, 0.525, 0.2],
        s: [0.16, 1.05, 2.6],
        rotY: 0,
        name: "rail"
      },
      {
        c: [9.9, 0.525, 7.3],
        s: [0.16, 1.05, 7.2],
        rotY: 0,
        name: "rail"
      },
      {
        c: [-9.9, 1, 11],
        s: [0.34, 2, 0.34],
        rotY: 0,
        name: "rail_post"
      },
      {
        c: [9.9, 1, 11],
        s: [0.34, 2, 0.34],
        rotY: 0,
        name: "rail_post"
      },
      {
        c: [-6.9, 0.31, 3],
        s: [1.05, 0.62, 1.05],
        rotY: 0,
        name: "fire_bowl"
      },
      {
        c: [-6.9, 0.31, 3],
        s: [1.05, 0.62, 1.05],
        rotY: 45,
        name: "fire_bowl"
      },
      {
        c: [-8.484, 0.23, 4.179],
        s: [0.45, 0.46, 1.329],
        rotY: -143.33,
        name: "bowl_bench"
      },
      {
        c: [-8.875, 0.23, 3],
        s: [0.45, 0.46, 1.329],
        rotY: -180,
        name: "bowl_bench"
      },
      {
        c: [-8.484, 0.23, 1.821],
        s: [0.45, 0.46, 1.329],
        rotY: -216.67,
        name: "bowl_bench"
      },
      {
        c: [5.6, 0.23, 0.05],
        s: [2.2, 0.46, 0.5],
        rotY: 0,
        name: "bench"
      },
      {
        c: [-3.4, 0.475, -0.55],
        s: [1, 0.95, 0.7],
        rotY: 8,
        name: "crates"
      },
      {
        c: [8.7, 0.5, -0.4],
        s: [1.1, 1, 0.8],
        rotY: -6,
        name: "crates"
      },
      {
        c: [12.35, 1.2, 2.6],
        s: [2.1, 2.4, 2],
        rotY: 0,
        name: "gondola"
      },
      {
        c: [11.4, 2.3, -0.1],
        s: [1.4, 5.4, 1.2],
        rotY: 0,
        name: "mast"
      },
      {
        c: [-13, 0.65, 7.2],
        s: [1.1, 1.9, 1.1],
        rotY: 0,
        name: "snowman"
      },
      {
        c: [4.7, 0.4, -6.9],
        s: [3.4, 0.8, 0.7],
        rotY: 0,
        name: "long_table"
      },
      {
        c: [4.7, 0.225, -7.6],
        s: [3.1, 0.45, 0.32],
        rotY: 0,
        name: "long_bench"
      },
      {
        c: [4.7, 0.225, -6.2],
        s: [3.1, 0.45, 0.32],
        rotY: 0,
        name: "long_bench"
      },
      {
        c: [-8.72, 0.78, -2.66],
        s: [0.5, 1.56, 0.9],
        rotY: 0,
        name: "jukebox"
      },
      {
        c: [-3.15, 0.76, -1.98],
        s: [1.75, 1.52, 0.5],
        rotY: 0,
        name: "drying_rack"
      },
      {
        c: [5.67, 0.225, -1.98],
        s: [2.1, 0.45, 0.46],
        rotY: 0,
        name: "window_bench"
      },
      {
        c: [8.76, 0.225, -7.76],
        s: [0.38, 0.45, 1.46],
        rotY: 0,
        name: "coat_bench"
      },
      {
        c: [3.05, 0.32, 5.5],
        s: [0.6, 0.64, 1.7],
        rotY: 0,
        name: "snow_trough"
      },
      {
        c: [-3.05, 1.05, 10.05],
        s: [1.1, 2.1, 0.3],
        rotY: 0,
        name: "bell_frame"
      },
      {
        c: [3.05, 1, 10.05],
        s: [1.2, 2, 0.3],
        rotY: 0,
        name: "gong_frame"
      },
      {
        c: [-10.7, -0.333, 20.45],
        s: [0.12, 1.95, 2.508],
        rotY: -175.43,
        name: "rim_fence"
      },
      {
        c: [-11.693, -0.178, 18.671],
        s: [0.12, 1.95, 2.076],
        rotY: -120.67,
        name: "rim_fence"
      },
      {
        c: [-14.518, -0.198, 16.774],
        s: [0.12, 1.95, 4.735],
        rotY: -125.28,
        name: "rim_fence"
      },
      {
        c: [-17.783, -0.04, 13.452],
        s: [0.12, 1.95, 4.728],
        rotY: -145.72,
        name: "rim_fence"
      },
      {
        c: [-19.801, -0.072, 9.277],
        s: [0.12, 1.95, 4.65],
        rotY: -162.82,
        name: "rim_fence"
      },
      {
        c: [-20.57, -0.03, 4.81],
        s: [0.12, 1.95, 4.495],
        rotY: -177.91,
        name: "rim_fence"
      },
      {
        c: [-20.649, -0.043, 0.476],
        s: [0.12, 1.95, 4.176],
        rotY: 179.93,
        name: "rim_fence"
      },
      {
        c: [-20.457, -0.073, -3.649],
        s: [0.12, 1.95, 4.092],
        rotY: 174.69,
        name: "rim_fence"
      },
      {
        c: [-19.704, 0.016, -7.65],
        s: [0.12, 1.95, 4.086],
        rotY: 164,
        name: "rim_fence"
      },
      {
        c: [-18.201, -0.124, -11.428],
        s: [0.12, 1.95, 4.086],
        rotY: 152.62,
        name: "rim_fence"
      },
      {
        c: [-15.982, -0.161, -14.836],
        s: [0.12, 1.95, 4.086],
        rotY: 141.23,
        name: "rim_fence"
      },
      {
        c: [-13.134, 3e-3, -17.738],
        s: [0.12, 1.95, 4.086],
        rotY: 129.85,
        name: "rim_fence"
      },
      {
        c: [-9.769, 0.033, -20.021],
        s: [0.12, 1.95, 4.086],
        rotY: 118.46,
        name: "rim_fence"
      },
      {
        c: [-6.019, -0.068, -21.595],
        s: [0.12, 1.95, 4.086],
        rotY: 107.08,
        name: "rim_fence"
      },
      {
        c: [-2.033, -0.048, -22.397],
        s: [0.12, 1.95, 4.086],
        rotY: 95.69,
        name: "rim_fence"
      },
      {
        c: [2.033, 0.046, -22.397],
        s: [0.12, 1.95, 4.086],
        rotY: 84.31,
        name: "rim_fence"
      },
      {
        c: [6.019, -0.07, -21.595],
        s: [0.12, 1.95, 4.086],
        rotY: 72.92,
        name: "rim_fence"
      },
      {
        c: [9.769, 0.018, -20.021],
        s: [0.12, 1.95, 4.086],
        rotY: 61.54,
        name: "rim_fence"
      },
      {
        c: [13.134, -0.046, -17.738],
        s: [0.12, 1.95, 4.086],
        rotY: 50.15,
        name: "rim_fence"
      },
      {
        c: [15.982, -0.202, -14.836],
        s: [0.12, 1.95, 4.086],
        rotY: 38.77,
        name: "rim_fence"
      },
      {
        c: [18.201, -0.079, -11.428],
        s: [0.12, 1.95, 4.086],
        rotY: 27.38,
        name: "rim_fence"
      },
      {
        c: [19.704, -0.111, -7.65],
        s: [0.12, 1.95, 4.086],
        rotY: 16,
        name: "rim_fence"
      },
      {
        c: [20.457, -0.183, -3.649],
        s: [0.12, 1.95, 4.092],
        rotY: 5.31,
        name: "rim_fence"
      },
      {
        c: [20.649, -0.031, 0.476],
        s: [0.12, 1.95, 4.176],
        rotY: 0.07,
        name: "rim_fence"
      },
      {
        c: [20.57, 0.011, 4.81],
        s: [0.12, 1.95, 4.495],
        rotY: -2.09,
        name: "rim_fence"
      },
      {
        c: [19.801, -0.097, 9.277],
        s: [0.12, 1.95, 4.65],
        rotY: -17.18,
        name: "rim_fence"
      },
      {
        c: [17.783, -0.035, 13.452],
        s: [0.12, 1.95, 4.728],
        rotY: -34.28,
        name: "rim_fence"
      },
      {
        c: [14.518, -0.06, 16.774],
        s: [0.12, 1.95, 4.735],
        rotY: -54.72,
        name: "rim_fence"
      },
      {
        c: [11.693, -0.169, 18.671],
        s: [0.12, 1.95, 2.076],
        rotY: -59.33,
        name: "rim_fence"
      },
      {
        c: [10.7, -0.335, 20.45],
        s: [0.12, 1.95, 2.508],
        rotY: -4.57,
        name: "rim_fence"
      }
    ],
    gateRace: {
      position: [-6, 0, 8.6],
      forward: [0, 0, -1],
      padSize: [2.6, 2.4],
      clearWidth: 2.7,
      clearHeight: 2.6,
      mode: "race"
    },
    gateTricks: {
      position: [0, 0, 8.6],
      forward: [0, 0, -1],
      padSize: [2.6, 2.4],
      clearWidth: 2.7,
      clearHeight: 2.6,
      mode: "tricks"
    },
    gateFreeride: {
      position: [6, 0, 8.6],
      forward: [0, 0, -1],
      padSize: [2.6, 2.4],
      clearWidth: 2.7,
      clearHeight: 2.6,
      mode: "freeride"
    }
  };

  // src/podium.ts
  var PLACES = 6;
  var STAYS = 75e3;
  var PARTY = 9e3;
  var PATH3 = "alp.podium";
  var BLANK = ["1ST", "2ND", "3RD", "", "", ""];
  var tidy = /* @__PURE__ */ __name((name) => name.replace(/[<>]/g, "").trim().slice(0, 16), "tidy");
  function readNames(raw) {
    const r = raw;
    if (!r || typeof r !== "object" || !Number.isInteger(r.n)) return null;
    const list = typeof r.names === "string" && r.names ? r.names.split("\n") : [];
    return { names: list.slice(0, PLACES).map(tidy), n: r.n };
  }
  __name(readNames, "readNames");
  var places = hub_layout_default.podium.map((p) => ({ x: p.position[0], y: p.position[1] + 0.03, z: p.position[2], yaw: Math.round(Math.atan2(p.forward[0], p.forward[2]) * 180 / Math.PI) }));
  function makePodium(world, link) {
    let n = 0, standing = "", down, calm;
    function draw(names, cheer) {
      for (let i = 0; i < PLACES; i++) world.say(`PodiumName${i + 1}`, names[i] || (names.length ? "" : BLANK[i]));
      if (cheer && names.length) {
        void link?.tell("Podium:cheer", 1);
        clearTimeout(calm);
        calm = setTimeout(() => void link?.tell("Podium:cheer", 0), PARTY);
      }
    }
    __name(draw, "draw");
    function take(raw, live) {
      const r = readNames(raw);
      if (!r || r.n === n) return;
      const same = r.names.join("\n") === standing;
      n = r.n;
      standing = r.names.join("\n");
      const here = new Set(link?.known().map(tidy));
      draw(r.names.map((q) => !q ? "" : here.has(q) ? q : "A rider"), live && !same);
      clearTimeout(down);
      if (r.names.length) down = setTimeout(() => {
        if (!link || link.isHost()) show([]);
        else {
          standing = "";
          draw([], false);
        }
      }, STAYS);
    }
    __name(take, "take");
    function show(names) {
      const list = names.slice(0, PLACES).map(tidy);
      while (list.length && !list[list.length - 1]) list.pop();
      if (list.length && list.join("\n") === standing) return;
      const record = { names: list.join("\n"), n: n + 1 + Math.floor(Math.random() * 1e3) };
      take(record, true);
      void link?.store.share(PATH3, record, "Podium");
    }
    __name(show, "show");
    draw([], false);
    if (link) {
      link.store.watch(PATH3, take);
      void link.store.read(PATH3, "Podium").then((raw) => take(raw, false));
    }
    return {
      spot(place2) {
        return { ...places[Math.max(1, Math.min(PLACES, Math.round(place2) || PLACES)) - 1] };
      },
      show
    };
  }
  __name(makePodium, "makePodium");

  // src/toys.ts
  var PRESS = ["Bell", "Gong", "Log"];
  var STICKS = 3;
  var MUGS = 3;
  var EATEN = 4;
  var FRESH_AFTER = 2500;
  var FORGOTTEN = 15e4;
  var REST = 700;
  var TAG = "alp:toy";
  var MOST = { Stick: EATEN, Mug: 2 };
  var readStage = /* @__PURE__ */ __name((raw, kind) => {
    const v = Number(raw);
    return raw !== null && raw !== void 0 && Number.isInteger(v) && v >= 0 && v <= MOST[kind] ? v : 0;
  }, "readStage");
  async function wireToys(w) {
    const now = w.now ?? (() => performance.now()), rang = PRESS.map(() => -Infinity);
    const ring = /* @__PURE__ */ __name((i) => {
      if (now() - rang[i] < REST) return false;
      rang[i] = now();
      void w.tell(`${PRESS[i]}:hit`, 1);
      return true;
    }, "ring");
    PRESS.forEach((name, i) => {
      if (w.has(name)) w.on(name, "click", () => {
        if (ring(i)) w.shout({ tag: TAG, i });
      });
    });
    const all = [...Array.from({ length: STICKS }, (_, i) => ["Stick", i]), ...Array.from({ length: MUGS }, (_, i) => ["Mug", i])];
    await Promise.all(all.map(async ([kind, i]) => {
      const name = `${kind}${i}`, path = `alp.${kind.toLowerCase()}.${i}`;
      if (!w.has(name)) return;
      let clean;
      const look = /* @__PURE__ */ __name((raw) => {
        const stage = readStage(raw, kind);
        void w.tell(`${name}:look`, stage);
        clearTimeout(clean);
        if (stage) clean = setTimeout(() => {
          if (w.isHost()) void w.store.share(path, 0, "Hut toys");
        }, FORGOTTEN);
      }, "look");
      w.store.watch(path, look);
      w.on(name, "browser-message", (detail) => {
        const [what, raw] = String(detail).split(":");
        if (what !== "stage") return;
        const stage = readStage(raw, kind);
        void w.store.share(path, stage, "Hut toys");
        if (kind === "Stick" && stage === EATEN) setTimeout(() => {
          look(0);
          void w.store.share(path, 0, "Hut toys");
        }, FRESH_AFTER);
      });
      look(await w.store.read(path, "Hut toys"));
    }));
    return { hear(message) {
      const i = Number(message.i);
      if (Number.isInteger(i) && i >= 0 && i < PRESS.length) ring(i);
    }, TAG };
  }
  __name(wireToys, "wireToys");

  // src/travel.ts
  var SEAT = { x: 0, y: 1940.05, z: 1249.65 };
  var HOME = { x: 0, y: 0.05, z: 4.5 };
  var ARRIVAL = { x: 0, y: 0.05, z: -12.2 };
  var SOON = 1200;
  var STAY = 2600;
  var LOOK2 = 200;
  var TIP = 5500;
  var AGAIN = 4e3;
  var NAMES = { hut: "SKI HUT", village: "VILLAGE RUN", ember: "EMBER BOWL" };
  var APART = { hut: ["ember"], village: ["ember"], ember: ["hut", "village"] };
  function makeTravel(w, aboard = true) {
    const clear = /* @__PURE__ */ __name((where) => {
      for (const other of APART[where]) w.maps[other].drop();
    }, "clear");
    let up = true;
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
      if (where !== "hut") {
        up = false;
        void w.distant(true);
      }
      const place2 = w.maps[where];
      if (place2.ready()) return true;
      trips++;
      try {
        if (!inside) {
          if (where !== "ember" && await Promise.race([place2.load(), w.wait(SOON).then(() => false)])) return true;
          w.say("Trip", name);
          void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
          await w.carry(async () => {
            await leave?.();
            await w.teleport(SEAT, 0);
            await w.tell("World:slope", 0);
          });
          inside = true;
          clear(where);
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
    async function home(at = HOME, leave, yaw = 0) {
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
          await w.teleport(at, yaw);
          await w.tell("World:slope", 0);
        });
        inside = false;
        up = true;
        clear("hut");
        void w.distant(false);
        void w.maps.village.load().then((ok) => {
          if (ok && up) void w.distant(false);
        });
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

  // src/slopes.ts
  var point = /* @__PURE__ */ __name(([x, y, z]) => ({ x, y, z }), "point");
  var readCourse = /* @__PURE__ */ __name((f) => ({
    start: f.start,
    finish: f.finish,
    line: f.line,
    ice: f.ice,
    lava: f.lava,
    cracks: f.cracks,
    gates: f.gates.map((g) => ({ ...g, position: point(g.position) })),
    checkpoints: f.checkpoints.map((c) => ({ ...c, position: point(c.position) })),
    bells: f.bells.map(point),
    lips: f.lips.map((l) => point(l.position))
  }), "readCourse");
  var placeOf = /* @__PURE__ */ __name((f) => point(f.at ?? [0, 0, 0]), "placeOf");

  // src/main.ts
  var SLOTS2 = 8;
  var GRAPHS = Array.from({ length: SLOTS2 }, (_, i) => `Ride${i}`);
  var SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] } });
  var none = { less: [], more: [] };
  var SILENT2 = rebindControls(SCHEME, { keyAxes: { moveX: none, moveY: none, turn: none }, keyButtons: { jump: [], action: [], exit: [] } });
  var nameOf = /* @__PURE__ */ __name((name) => name.replace(/[<>]/g, "").slice(0, 16) || "A rider", "nameOf");
  var slopes = [
    { id: "village", index: 0, name: "VILLAGE RUN", at: placeOf({}), course: readCourse(course_default2), pace: pace_default, times: RACE_MEDALS, homes: homes_default.village, ghosts: "Pace" },
    { id: "ember", index: 1, name: "EMBER BOWL", at: placeOf(course_default), course: readCourse(course_default), pace: pace_ember_default, times: EMBER_MEDALS, homes: homes_default.ember, ghosts: "PaceE" }
  ];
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
    const distant = /* @__PURE__ */ __name(async (on) => {
      if (maps.village.ready()) await (await scene.Find("AL_OutOfSight"))?.SetActive(on);
    }, "distant");
    const travel = makeTravel({ maps, tell, distant, say: world.say, tips: tips(words), teleport: world.teleport, wait: /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "wait"), carry: /* @__PURE__ */ __name((move) => {
      Object.assign(veilTiming, CARRY);
      return veil.carry(LOOK, move);
    }, "carry") });
    void travel.home(ARRIVAL);
    const gearPath = /* @__PURE__ */ __name((i) => `alp.gear.${i}`, "gearPath");
    const wear = /* @__PURE__ */ __name((i, raw) => {
      const g = Number(raw);
      if (Number.isInteger(g) && g >= 0 && g < GEARS) void tell(`Ride${i}:gear`, g);
    }, "wear");
    const boards = [];
    const podium = makePodium(world, { store, tell, isHost: room.isHost, known: /* @__PURE__ */ __name(() => Object.values(scene.users).flatMap((u) => u?.name ? [nameOf(u.name)] : []), "known") });
    const game = makeGame({
      world,
      slopes,
      slots: SLOTS2,
      mounts,
      veil,
      veilTiming,
      maps,
      travel,
      podium,
      storage,
      settings: /* @__PURE__ */ __name(() => settings, "settings"),
      tell,
      shout: /* @__PURE__ */ __name((message) => void scene.OneShot?.(message), "shout"),
      words,
      me: /* @__PURE__ */ __name(() => me()?.uid ?? "local", "me"),
      myName: /* @__PURE__ */ __name(() => nameOf(me()?.name ?? ""), "myName"),
      idle: /* @__PURE__ */ __name(() => {
        const out = new Set(GRAPHS.map((_, i) => mounts.view(i).rider));
        return [...room.room()].filter((uid) => uid !== me()?.uid && !out.has(uid)).length;
      }, "idle"),
      turn: /* @__PURE__ */ __name(() => Math.max(0, [...room.room()].sort().indexOf(me()?.uid ?? "")), "turn"),
      setGear: /* @__PURE__ */ __name((i, g) => void store.share(gearPath(i), g, "Boards"), "setGear"),
      ranked: /* @__PURE__ */ __name((kind, slope) => boards[slope]?.offer(kind), "ranked"),
      picked: /* @__PURE__ */ __name((slope) => boards[slope]?.draw(), "picked")
    });
    for (let i = 0; i < SLOTS2; i++) {
      store.watch(gearPath(i), (v) => {
        if (i !== game.slot()) wear(i, v);
      });
      wear(i, await store.read(gearPath(i), "Boards"));
    }
    const mine = /* @__PURE__ */ __name(() => {
      const u = me();
      return u?.uid ? { uid: u.uid, name: u.name, best: 0 } : null;
    }, "mine");
    for (const s of slopes) boards.push(await wireBoard(store, mine, (kind) => (s.id === "ember" ? game.progress.ember : game.progress)[kind], (text) => {
      if (game.slope() === s.index) world.say("Leaders", text);
    }, s.index ? `${s.id}.` : "", s.name));
    for (let i = 0; i < SPOTS; i++) world.get(`Gear${i}`).On("click", () => game.pickGear(i));
    if (world.has("GearMore")) world.get("GearMore").On("click", () => game.moreGear());
    for (const [n, by] of [["MapPrev", -1], ["MapNext", 1]]) if (world.has(n)) world.get(n).On("click", () => game.nextSlope(by));
    for (const m of [0, 1, 2]) {
      if (!world.has(`Mode${m}`)) continue;
      world.get(`Mode${m}`).On("click", () => void game.start(m));
      if (world.has(`Join${m}`)) world.get(`Join${m}`).On("click", () => void game.start(m, true));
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
    let toys = null;
    scene.On("one-shot", ({ detail }) => {
      const from = senderOf(scene, detail.fromId);
      if (!from || from.uid === me()?.uid) return;
      const m = readTagged(detail.data, "alp:heat"), beacon = m && readBeacon(m);
      if (beacon) game.friend(from.uid, nameOf(from.name), beacon);
      const toy = readTagged(detail.data, "alp:toy");
      if (toy) toys?.hear(toy);
    });
    const menu = radialMenu(Promise.resolve(true));
    const choice = /* @__PURE__ */ __name((label, key, then) => menu.add({ label, toggle: { on: settings[key] }, press(on) {
      settings[key] = on;
      storage.write("alpspace.settings.v3", settings);
      then();
    } }), "choice");
    choice("Steady view", "steady", () => game.settings());
    choice("Lean to steer", "body", () => game.settings());
    const files = SONGS.flatMap((s) => s.file ? [{ id: s.file, url: new URL(s.file, location.href).href }] : []);
    const jukebox = await makeJukebox({
      store,
      storage,
      isHost: room.isHost,
      first: settings.music ? START : 0,
      say: /* @__PURE__ */ __name((text) => world.say("RadioText", text), "say"),
      press: /* @__PURE__ */ __name((b) => void tell(`Juke:${b}`, 1), "press"),
      built: world.music,
      streams: files.length && world.has("Deck") ? audioStreamDeck(scene, world.get("Deck"), { graph: "Deck" }).then((deck) => musicPlayer([deck], { tracks: files, order: "in-order", fadeSeconds: 0.8, loadTimeoutMs: 2e4, volume: 0.32 })) : Promise.resolve(null)
    });
    for (const [n, press] of [["JukeNext", jukebox.next], ["JukeLouder", jukebox.louder], ["JukeQuieter", jukebox.quieter]]) if (world.has(n)) world.get(n).On("click", press);
    if (world.has("Curl")) {
      const curl = await wireCurling({
        store,
        me: /* @__PURE__ */ __name(() => me()?.uid ?? "local", "me"),
        isHost: room.isHost,
        nameOf: /* @__PURE__ */ __name((uid) => nameOf(room.nameOf(uid)), "nameOf"),
        here: /* @__PURE__ */ __name((uid) => room.room().has(uid), "here"),
        say: /* @__PURE__ */ __name((text) => world.say("CurlScore", text), "say"),
        tell: /* @__PURE__ */ __name((m, v) => scene.SendToVisualScripting(m, v), "tell"),
        sound: /* @__PURE__ */ __name((which, loud = 1) => void tell(`Curl:${which}`, loud), "sound")
      });
      world.get("Curl").On("click", curl.press);
      world.get("Curl").On("browser-message", (e) => curl.hear(String(e.detail)));
      setInterval(curl.tick, 500);
    }
    toys = await wireToys({ store, tell, isHost: room.isHost, has: world.has, shout: /* @__PURE__ */ __name((m) => void scene.OneShot?.(m), "shout"), on: /* @__PURE__ */ __name((n, event, run2) => {
      if (event === "click") world.get(n).On("click", run2);
      else world.get(n).On("browser-message", (e) => run2(e.detail));
    }, "on") });
    void world.pinHands();
    setInterval(() => game.tick(), 100);
    console.log(`Alpspace ready: ${store.shared ? "shared room" : "on your own"}`);
  }
  __name(boot, "boot");
  void boot().catch((error) => console.error("Alpspace could not start", error));
})();
