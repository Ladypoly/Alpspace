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
    const place = line.filter((uid) => uid !== host).indexOf(me);
    return place < 0 ? null : HOST_SILENT_MS + place * CLAIM_MS;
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
  var course_default = { hub: [0, 560, -1250], start: 28, finish: 2420, lip: 2085, line: [[0, -0.56, 20], [0, -0.661, 25], [0, -0.901, 30], [0, -1.493, 35], [0, -2.551, 40], [0, -4.528, 45], [0, -7.084, 50], [0, -9.707, 55], [0, -12.352, 60], [0, -15.014, 65], [0, -17.689, 70], [0, -20.375, 75], [0, -23.069, 80], [0, -25.766, 85], [0, -28.466, 90], [0, -31.146, 95], [0, -33.718, 100], [0, -36.103, 105], [0, -38.253, 110], [0.135, -40.151, 115], [0.526, -41.796, 120], [1.154, -43.115, 125], [1.999, -44.41, 130], [3.042, -45.889, 135], [4.261, -47.353, 140], [5.639, -48.721, 145], [7.154, -50.131, 150], [8.787, -51.389, 155], [10.518, -52.345, 160], [12.328, -53.205, 165], [14.197, -53.998, 170], [16.104, -54.62, 175], [18.031, -54.765, 180], [19.957, -55.19, 185], [21.863, -58.289, 190], [23.728, -61.289, 195], [25.534, -62.919, 200], [27.26, -70.659, 205], [28.886, -72.174, 210], [30.393, -73.263, 215], [31.761, -73.884, 220], [32.97, -73.578, 225], [34, -72.309, 230], [34.942, -71.748, 235], [35.895, -73.394, 240], [36.857, -75.117, 245], [37.823, -76.695, 250], [38.789, -78.305, 255], [39.751, -79.802, 260], [40.704, -81.254, 265], [41.646, -82.488, 270], [42.572, -83.614, 275], [43.478, -84.866, 280], [44.36, -86.182, 285], [45.215, -87.707, 290], [46.037, -89.363, 295], [46.823, -90.992, 300], [47.569, -92.664, 305], [48.272, -94.3, 310], [48.926, -95.844, 315], [49.529, -97.319, 320], [50.075, -97.701, 325], [50.562, -99.636, 330], [50.985, -102.232, 335], [51.34, -101.988, 340], [51.622, -101.743, 345], [51.83, -102.577, 350], [51.957, -103.426, 355], [52, -104.225, 360], [51.868, -105.049, 365], [51.484, -105.585, 370], [50.861, -109.198, 375], [50.017, -115.656, 380], [48.965, -117.052, 385], [47.721, -118.593, 390], [46.301, -120.113, 395], [44.72, -121.409, 400], [42.993, -122.448, 405], [41.135, -123.1, 410], [39.163, -123.544, 415], [37.09, -123.859, 420], [34.933, -124.035, 425], [32.706, -124.449, 430], [30.426, -125.215, 435], [28.107, -125.944, 440], [25.764, -126.462, 445], [23.414, -137.029, 450], [21.071, -138.416, 455], [18.75, -139.982, 460], [16.467, -141.591, 465], [14.238, -143.229, 470], [12.077, -144.911, 475], [10, -146.353, 480], [7.883, -147.389, 485], [5.605, -149.013, 490], [3.183, -152.243, 495], [0.638, -155.227, 500], [-2.014, -157.656, 505], [-4.754, -159.879, 510], [-7.563, -161.911, 515], [-10.422, -163.848, 520], [-13.314, -165.214, 525], [-16.219, -165.993, 530], [-19.12, -165.105, 535], [-21.997, -163.228, 540], [-24.833, -162.119, 545], [-27.609, -162.105, 550], [-30.306, -162.23, 555], [-32.906, -166.135, 560], [-35.391, -171.598, 565], [-37.742, -172.967, 570], [-39.94, -174.487, 575], [-41.968, -177.054, 580], [-43.806, -179.572, 585], [-45.436, -180.815, 590], [-46.841, -180.398, 595], [-48, -179.21, 600], [-49.026, -179.638, 605], [-50.04, -181.034, 610], [-51.041, -182.51, 615], [-52.027, -183.791, 620], [-52.995, -184.884, 625], [-53.944, -185.465, 630], [-54.872, -185.782, 635], [-55.776, -186.3, 640], [-56.656, -186.945, 645], [-57.508, -187.558, 650], [-58.332, -188.147, 655], [-59.124, -188.407, 660], [-59.883, -195.91, 665], [-60.608, -196.966, 670], [-61.296, -198.193, 675], [-61.945, -199.435, 680], [-62.553, -200.657, 685], [-63.119, -201.742, 690], [-63.64, -202.682, 695], [-64.115, -203.894, 700], [-64.541, -205.185, 705], [-64.916, -208.336, 710], [-65.239, -211.08, 715], [-65.508, -212.678, 720], [-65.72, -213.496, 725], [-65.874, -214.121, 730], [-65.968, -214.531, 735], [-66, -214.734, 740], [-65.873, -221.606, 745], [-65.502, -222.904, 750], [-64.9, -223.482, 755], [-64.081, -224.128, 760], [-63.057, -225.244, 765], [-61.842, -226.588, 770], [-60.45, -228.403, 775], [-58.895, -230.819, 780], [-57.188, -233.053, 785], [-55.345, -233.367, 790], [-53.378, -232.314, 795], [-51.3, -232.986, 800], [-49.126, -236.841, 805], [-46.868, -241.208, 810], [-44.54, -244.772, 815], [-42.155, -246.342, 820], [-39.727, -247.525, 825], [-37.27, -248.503, 830], [-34.795, -249.492, 835], [-32.318, -250.811, 840], [-29.851, -252.028, 845], [-27.408, -253.486, 850], [-25.002, -254.79, 855], [-22.647, -255.966, 860], [-20.356, -257.306, 865], [-18.142, -258.592, 870], [-16.019, -259.858, 875], [-14, -261.112, 880], [-11.989, -262.419, 885], [-9.887, -263.822, 890], [-7.705, -265.38, 895], [-5.454, -266.879, 900], [-3.144, -268.273, 905], [-0.786, -269.508, 910], [1.609, -270.798, 915], [4.031, -271.939, 920], [6.469, -272.643, 925], [8.912, -273.409, 930], [11.349, -274.7, 935], [13.771, -276.248, 940], [16.165, -277.607, 945], [18.523, -278.856, 950], [20.832, -280.17, 955], [23.082, -281.245, 960], [25.263, -281.887, 965], [27.364, -282.233, 970], [29.373, -282.516, 975], [31.281, -281.263, 980], [33.077, -277.509, 985], [34.75, -274.187, 990], [36.29, -273.571, 995], [37.685, -283.776, 1e3], [38.925, -285.004, 1005], [40, -286.204, 1010], [40.986, -287.592, 1015], [41.967, -289.576, 1020], [42.939, -291.716, 1025], [43.901, -293.566, 1030], [44.851, -294.622, 1035], [45.786, -295.26, 1040], [46.704, -295.731, 1045], [47.602, -295.981, 1050], [48.479, -296.04, 1055], [49.332, -296.811, 1060], [50.159, -297.908, 1065], [50.957, -299.307, 1070], [51.724, -300.608, 1075], [52.459, -301.721, 1080], [53.158, -302.764, 1085], [53.82, -303.705, 1090], [54.441, -304.753, 1095], [55.021, -305.951, 1100], [55.556, -307.129, 1105], [56.045, -308.443, 1110], [56.485, -309.715, 1115], [56.873, -310.884, 1120], [57.208, -312.281, 1125], [57.487, -313.638, 1130], [57.708, -314.595, 1135], [57.869, -315.356, 1140], [57.967, -316.157, 1145], [58, -316.884, 1150], [57.871, -317.543, 1155], [57.495, -318.187, 1160], [56.888, -318.629, 1165], [56.066, -319.257, 1170], [55.046, -320.136, 1175], [53.844, -320.364, 1180], [52.475, -324.441, 1185], [50.956, -326.722, 1190], [49.304, -329.599, 1195], [47.533, -331.616, 1200], [45.662, -333.349, 1205], [43.705, -334.894, 1210], [41.679, -336.262, 1215], [39.6, -337.33, 1220], [37.484, -337.972, 1225], [35.348, -338.414, 1230], [33.207, -338.833, 1235], [31.078, -339.402, 1240], [28.978, -339.854, 1245], [26.921, -339.866, 1250], [24.925, -339.297, 1255], [23.005, -337.943, 1260], [21.178, -343.518, 1265], [19.46, -344.358, 1270], [17.867, -345.987, 1275], [16.415, -347.616, 1280], [15.121, -349.105, 1285], [14, -350.57, 1290], [12.963, -351.949, 1295], [11.91, -353.146, 1300], [10.848, -354.14, 1305], [9.78, -354.918, 1310], [8.711, -355.551, 1315], [7.645, -356.478, 1320], [6.587, -358.005, 1325], [5.541, -358.152, 1330], [4.512, -357.491, 1335], [3.505, -357.035, 1340], [2.524, -356.999, 1345], [1.573, -356.745, 1350], [0.657, -363.893, 1355], [-0.219, -364.867, 1360], [-1.051, -365.842, 1365], [-1.834, -366.986, 1370], [-2.565, -368.229, 1375], [-3.237, -369.749, 1380], [-3.848, -371.674, 1385], [-4.392, -373.762, 1390], [-4.864, -375.729, 1395], [-5.261, -377.782, 1400], [-5.578, -379.925, 1405], [-5.809, -382.116, 1410], [-5.952, -384.316, 1415], [-6, -386.516, 1420], [-6, -388.716, 1425], [-6, -390.916, 1430], [-6, -393.116, 1435], [-6, -395.316, 1440], [-6, -397.516, 1445], [-6, -399.716, 1450], [-6, -401.916, 1455], [-6, -404.116, 1460], [-6, -406.316, 1465], [-6, -408.516, 1470], [-6, -410.716, 1475], [-6, -412.916, 1480], [-6, -415.116, 1485], [-6, -417.316, 1490], [-6, -419.516, 1495], [-6, -421.716, 1500], [-6, -423.916, 1505], [-6, -426.116, 1510], [-6, -428.251, 1515], [-6, -430.079, 1520], [-6, -431.631, 1525], [-6, -432.972, 1530], [-6, -434.162, 1535], [-6, -435.265, 1540], [-6, -436.343, 1545], [-6, -437.459, 1550], [-6, -438.674, 1555], [-6, -440.052, 1560], [-6, -441.342, 1565], [-6, -442.295, 1570], [-6, -454.887, 1575], [-6, -457.349, 1580], [-5.836, -459.291, 1585], [-5.359, -461.026, 1590], [-4.593, -462.516, 1595], [-3.563, -463.566, 1600], [-2.292, -464.423, 1605], [-0.805, -465.638, 1610], [0.875, -467.729, 1615], [2.723, -470.36, 1620], [4.715, -472.623, 1625], [6.828, -473.399, 1630], [9.037, -472.642, 1635], [11.318, -471.812, 1640], [13.647, -472.604, 1645], [16, -473.304, 1650], [18.353, -473.626, 1655], [20.682, -473.683, 1660], [22.963, -473.679, 1665], [25.172, -473.546, 1670], [27.285, -473.444, 1675], [29.277, -473.643, 1680], [31.125, -473.857, 1685], [32.805, -474.263, 1690], [34.292, -474.896, 1695], [35.563, -475.537, 1700], [36.593, -475.524, 1705], [37.359, -489.772, 1710], [37.836, -493.539, 1715], [38, -497.505, 1720], [37.975, -500.146, 1725], [37.9, -501.825, 1730], [37.778, -502.881, 1735], [37.609, -503.199, 1740], [37.396, -503.182, 1745], [37.14, -502.74, 1750], [36.842, -503.068, 1755], [36.506, -504.396, 1760], [36.131, -505.946, 1765], [35.72, -506.796, 1770], [35.275, -507.249, 1775], [34.796, -507.607, 1780], [34.286, -507.869, 1785], [33.747, -508.24, 1790], [33.179, -508.677, 1795], [32.585, -508.811, 1800], [31.966, -518.125, 1805], [31.325, -519.501, 1810], [30.662, -520.871, 1815], [29.979, -522.255, 1820], [29.277, -523.495, 1825], [28.56, -524.262, 1830], [27.827, -524.308, 1835], [27.082, -524.669, 1840], [26.324, -526.511, 1845], [25.557, -528.591, 1850], [24.782, -530.305, 1855], [24, -531.846, 1860], [23.08, -533.057, 1865], [21.91, -541.777, 1870], [20.519, -543.53, 1875], [18.938, -545.133, 1880], [17.195, -546.649, 1885], [15.322, -548.123, 1890], [13.347, -549.736, 1895], [11.3, -551.261, 1900], [9.211, -552.884, 1905], [7.111, -554.528, 1910], [5.028, -556.185, 1915], [2.993, -557.874, 1920], [1.035, -559.449, 1925], [-0.815, -561.136, 1930], [-2.529, -562.925, 1935], [-4.076, -562.831, 1940], [-5.426, -561.828, 1945], [-6.55, -562.171, 1950], [-7.418, -564.036, 1955], [-8, -565.858, 1960], [-8.424, -567.708, 1965], [-8.836, -569.675, 1970], [-9.235, -571.716, 1975], [-9.623, -573.645, 1980], [-9.997, -575.513, 1985], [-10.358, -577.636, 1990], [-10.705, -579.746, 1995], [-11.037, -581.573, 2e3], [-11.355, -583.425, 2005], [-11.657, -585.453, 2010], [-11.943, -587.481, 2015], [-12.213, -589.524, 2020], [-12.465, -591.537, 2025], [-12.701, -593.517, 2030], [-12.918, -595.522, 2035], [-13.117, -597.524, 2040], [-13.297, -599.477, 2045], [-13.458, -601.177, 2050], [-13.599, -602.443, 2055], [-13.719, -603.171, 2060], [-13.819, -603.336, 2065], [-13.897, -602.86, 2070], [-13.954, -601.649, 2075], [-13.988, -599.973, 2080], [-14, -598.011, 2085], [-14, -616.422, 2090], [-14, -621.647, 2095], [-14, -624.817, 2100], [-14, -627.293, 2105], [-14, -630.28, 2110], [-14, -633.282, 2115], [-14, -636.1, 2120], [-14, -638.809, 2125], [-14, -641.482, 2130], [-14, -644.191, 2135], [-14, -647.011, 2140], [-14, -649.91, 2145], [-14, -652.815, 2150], [-14, -655.738, 2155], [-14, -658.689, 2160], [-14, -661.681, 2165], [-14, -664.724, 2170], [-14, -667.83, 2175], [-14, -671.011, 2180], [-14, -674.284, 2185], [-14, -677.648, 2190], [-14, -681.088, 2195], [-14, -684.589, 2200], [-14, -688.135, 2205], [-14, -691.712, 2210], [-14, -695.303, 2215], [-14, -698.894, 2220], [-14, -702.468, 2225], [-14, -706.011, 2230], [-14, -709.563, 2235], [-14, -713.163, 2240], [-14, -716.543, 2245], [-14, -719.584, 2250], [-14, -722.49, 2255], [-14, -725.467, 2260], [-14, -728.721, 2265], [-14, -732.252, 2270], [-14, -735.728, 2275], [-14, -739.12, 2280], [-14, -742.411, 2285], [-14, -745.67, 2290], [-14, -748.946, 2295], [-14, -754.792, 2300], [-14, -757.965, 2305], [-14, -761.018, 2310], [-14, -763.907, 2315], [-14, -766.586, 2320], [-14, -769.011, 2325], [-14, -771.276, 2330], [-14, -773.477, 2335], [-14, -775.571, 2340], [-14, -777.515, 2345], [-14, -779.265, 2350], [-14, -780.778, 2355], [-14, -782.011, 2360], [-14, -783.071, 2365], [-14, -784.082, 2370], [-14, -785.023, 2375], [-14, -785.875, 2380], [-14, -786.62, 2385], [-14, -787.237, 2390], [-14, -787.707, 2395], [-14, -788.011, 2400], [-14, -788.211, 2405], [-14, -788.384, 2410], [-14, -788.533, 2415], [-14, -788.661, 2420], [-14, -788.77, 2425], [-14, -788.862, 2430], [-14, -788.942, 2435], [-14, -789.011, 2440], [-14, -789.072, 2445], [-14, -789.126, 2450], [-14, -789.175, 2455], [-14, -789.219, 2460], [-14, -789.259, 2465], [-14, -789.296, 2470], [-14, -789.331, 2475], [-14, -789.365, 2480], [-14, -789.399, 2485], [-14, -789.434, 2490], [-14, -789.471, 2495], [-14, -789.511, 2500]], halfWidth: [20, 20.79, 21.63, 22.5, 23.35, 24.16, 24.9, 25.52, 26, 26.39, 26.75, 27.1, 27.42, 27.73, 28.01, 28.28, 28.54, 28.77, 28.99, 29.19, 29.38, 29.56, 29.72, 29.86, 30, 30.12, 30.24, 30.34, 30.43, 30.52, 30.6, 30.67, 30.74, 30.81, 30.87, 30.93, 30.99, 31.05, 31.11, 31.17, 31.24, 31.31, 31.39, 31.47, 31.56, 31.65, 31.76, 31.87, 32, 32.16, 32.36, 32.61, 32.89, 33.21, 33.55, 33.91, 34.29, 34.67, 35.06, 35.45, 35.83, 36.2, 36.55, 36.88, 37.18, 37.45, 37.68, 37.86, 38, 38.11, 38.21, 38.32, 38.42, 38.52, 38.62, 38.71, 38.8, 38.89, 38.98, 39.06, 39.14, 39.22, 39.3, 39.37, 39.44, 39.5, 39.56, 39.62, 39.67, 39.72, 39.77, 39.81, 39.85, 39.89, 39.92, 39.94, 39.96, 39.98, 39.99, 40, 40, 39.87, 39.51, 38.95, 38.22, 37.35, 36.38, 35.34, 34.25, 33.16, 32.1, 31.08, 30.16, 29.36, 28.71, 28.25, 28, 27.87, 27.75, 27.64, 27.52, 27.42, 27.31, 27.21, 27.11, 27.02, 26.93, 26.85, 26.77, 26.69, 26.62, 26.55, 26.49, 26.43, 26.37, 26.32, 26.27, 26.23, 26.19, 26.15, 26.12, 26.09, 26.07, 26.05, 26.03, 26.02, 26.01, 26, 26, 26.02, 26.07, 26.16, 26.26, 26.38, 26.5, 26.62, 26.74, 26.84, 26.93, 26.98, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27.21, 27.79, 28.67, 29.77, 31.03, 32.36, 33.71, 34.99, 36.13, 37.06, 37.71, 38, 38.09, 38.18, 38.26, 38.34, 38.42, 38.5, 38.58, 38.65, 38.72, 38.79, 38.86, 38.92, 38.98, 39.04, 39.1, 39.15, 39.2, 39.26, 39.3, 39.35, 39.4, 39.44, 39.48, 39.52, 39.56, 39.59, 39.63, 39.66, 39.69, 39.72, 39.75, 39.77, 39.8, 39.82, 39.84, 39.86, 39.88, 39.89, 39.91, 39.92, 39.94, 39.95, 39.96, 39.97, 39.98, 39.98, 39.99, 39.99, 40, 40, 40, 40, 39.89, 39.59, 39.11, 38.49, 37.75, 36.92, 36.02, 35.08, 34.12, 33.17, 32.26, 31.41, 30.65, 30, 29.39, 28.73, 28.06, 27.4, 26.77, 26.2, 25.71, 25.33, 25.09, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25.12, 25.47, 26.02, 26.72, 27.55, 28.48, 29.47, 30.5, 31.53, 32.52, 33.45, 34.28, 34.98, 35.53, 35.88, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 35.98, 35.9, 35.78, 35.62, 35.42, 35.17, 34.9, 34.58, 34.24, 33.87, 33.47, 33.05, 32.6, 32.14, 31.66, 31.17, 30.66, 30.15, 29.63, 29.1, 28.58, 28.05, 27.53, 27.01, 26.5, 26, 25.44, 24.78, 24.02, 23.21, 22.36, 21.49, 20.64, 19.82, 19.06, 18.38, 17.81, 17.38, 17.1, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17.33, 18.26, 19.66, 21.42, 23.43, 25.56, 27.69, 29.72, 31.53, 32.99, 34, 34.72, 35.42, 36.09, 36.73, 37.35, 37.94, 38.51, 39.06, 39.58, 40.09, 40.57, 41.04, 41.49, 41.92, 42.34, 42.74, 43.13, 43.51, 43.87, 44.23, 44.57, 44.91, 45.24, 45.57, 45.88, 46.2, 46.51, 46.82, 47.13, 47.43, 47.74, 48.05, 48.36, 48.68, 49, 49.33, 49.66, 50, 50.34, 50.68, 51.01, 51.34, 51.66, 51.97, 52.28, 52.59, 52.9, 53.2, 53.49, 53.79, 54.08, 54.37, 54.65, 54.93, 55.22, 55.5, 55.78, 56.06, 56.33, 56.61, 56.89, 57.16, 57.44, 57.72, 58, 58.28, 58.56, 58.84, 59.13, 59.42, 59.71, 60], gates: [{ position: [0.526, -41.796, 120], half: 11, yaw: 5.8 }, { position: [30.018, -77.17, 240], half: 11, yaw: 10.84 }, { position: [46.303, -103.307, 330], half: 11, yaw: 5.19 }, { position: [45.274, -128.259, 430], half: 11, yaw: -24.25 }, { position: [-21.997, -163.228, 540], half: 11, yaw: -29.73 }, { position: [-63.77, -191.831, 640], half: 11, yaw: -10.11 }, { position: [-65.681, -213.498, 725], half: 11, yaw: -2.1 }, { position: [-24.792, -253.741, 850], half: 11, yaw: 25.86 }, { position: [23.99, -281.299, 960], half: 11, yaw: 23.89 }, { position: [57.57, -302.574, 1075], half: 11, yaw: 8.54 }, { position: [49.49, -332.087, 1200], half: 11, yaw: -20 }, { position: [4.512, -357.491, 1335], half: 11, yaw: -11.5 }, { position: [-6, -412.916, 1480], half: 11, yaw: 0 }, { position: [7.361, -473.498, 1625], half: 11, yaw: 22.3 }, { position: [30.218, -508.905, 1760], half: 11, yaw: -4.07 }, { position: [10.192, -552.976, 1905], half: 11, yaw: -22.71 }, { position: [-12.701, -593.517, 2030], half: 11, yaw: -2.59 }, { position: [-14, -754.792, 2300], half: 11, yaw: 0 }], checkpoints: [{ position: [0, -0.301, 30], yaw: 0 }, { position: [18.188, -51.752, 140], yaw: 14.54 }, { position: [26.252, -89.27, 280], yaw: 10.13 }, { position: [68.47, -124.459, 400], yaw: -18.29 }, { position: [6.528, -156.925, 500], yaw: -27.45 }, { position: [-39.94, -173.887, 575], yaw: -22.9 }, { position: [-76.543, -207.2, 690], yaw: -6.2 }, { position: [-44.157, -240.582, 810], yaw: 24.63 }, { position: [40, -285.604, 1010], yaw: 11.73 }, { position: [72.793, -313.143, 1120], yaw: 4.13 }, { position: [41.979, -335.668, 1215], yaw: -22.31 }, { position: [-3.237, -369.149, 1380], yaw: -7.31 }, { position: [-5.359, -460.426, 1590], yaw: 7.06 }, { position: [37.282, -501.273, 1730], yaw: -1.13 }, { position: [14.765, -530.331, 1830], yaw: -8.25 }, { position: [-4.076, -562.231, 1940], yaw: -16.13 }, { position: [-14, -646.411, 2140], yaw: 0 }], bells: [[10.095, -50.447, 196], [98.562, -82.317, 330], [53.349, -108.688, 404], [22.238, -136.027, 470], [-25.119, -182.465, 690], [0, -246.165, 880], [36.581, -259.507, 996], [33.74, -310.89, 1166], [-1.467, -312.286, 1200], [-6, -429.265, 1540], [83.506, -482.505, 1760], [-28, -618.411, 2170]], roofs: [{ id: "roof_a", z: 1128, u: -22, length: 30, width: 12, up: 5.2 }, { id: "roof_b", z: 1166, u: -23, length: 26, width: 11, up: 5 }, { id: "roof_c", z: 1214, u: 26, length: 30, width: 12, up: 5.4 }, { id: "roof_d", z: 1290, u: -22, length: 28, width: 12, up: 5.2 }, { id: "roof_e", z: 1326, u: -22, length: 24, width: 11, up: 4.6 }], houses: [[1062, 30, 9], [1096, 33, 14], [1140, 36, -6], [1070, -33, -12], [1218, -34, 10], [1250, 36, -8], [1282, 33, 6], [1316, 34, 12]], towers: [[112, -5, 6, 30], [258, 27, 5, 22], [330, -30, 6, 26], [404, 2, 5, 18], [520, -30, 7, 34], [590, 26, 5, 24], [700, 26, 7, 38], [760, -24, 6, 30], [1022, 24, 5, 20], [1376, 26, 6, 26], [1376, -26, 6, 24], [1618, 24, 7, 34], [1660, -32, 7, 40], [1766, 26, 6, 26], [1850, -30, 8, 44], [1932, -22, 7, 36], [1944, 25, 7, 40]], arches: [[832, 1], [880, 1], [926, 1], [970, 1], [1960, 0], [2e3, 0]], rails: [{ id: "red_1", kind: "cable", points: [[-4.846, -48.466, 150], [-4.006, -48.825, 153], [-3.139, -49.179, 156], [-2.248, -49.522, 159], [-1.334, -49.855, 162], [-0.398, -50.18, 165], [0.558, -50.502, 168], [1.531, -50.829, 171], [2.521, -51.168, 174], [3.526, -51.527, 177], [4.543, -51.915, 180], [5.572, -52.339, 183], [6.61, -52.807, 186], [7.657, -53.327, 189], [8.709, -53.901, 192], [9.766, -54.531, 195], [10.827, -55.215, 198], [11.9, -55.946, 201], [13.132, -56.714, 204], [14.545, -57.51, 207], [16.111, -58.324, 210], [17.802, -59.15, 213], [19.59, -59.984, 216], [21.447, -60.822, 219], [23.345, -61.664, 222], [25.255, -62.509, 225], [27.151, -63.355, 228], [29.009, -64.203, 231], [30.856, -65.051, 234], [32.687, -65.899, 237], [34.476, -66.746, 240], [36.199, -67.593, 243], [37.831, -68.439, 246], [39.347, -69.284, 249], [40.752, -70.13, 252], [42.122, -70.976, 255], [43.468, -71.823, 258], [44.79, -72.672, 261], [46.091, -73.524, 264], [47.373, -74.378, 267], [48.638, -75.236, 270], [49.888, -76.098, 273], [51.126, -76.965, 276], [52.353, -77.835, 279], [53.571, -78.71, 282], [54.783, -79.59, 285], [55.991, -80.472, 288], [57.197, -81.356, 291], [58.403, -82.237, 294], [59.611, -83.112, 297], [60.823, -83.974, 300], [62.047, -84.817, 303], [63.285, -85.636, 306], [64.528, -86.431, 309], [65.769, -87.202, 312], [66.998, -87.953, 315], [68.209, -88.692, 318], [69.394, -89.425, 321], [70.543, -90.161, 324], [71.649, -90.908, 327], [72.704, -91.672, 330], [73.7, -92.458, 333], [74.628, -93.268, 336], [75.483, -94.102, 339], [76.273, -94.956, 342], [77.008, -95.823, 345], [77.69, -96.696, 348], [78.324, -97.562, 351], [78.914, -98.403, 354], [79.463, -99.199, 357], [79.976, -99.928, 360], [80.424, -100.581, 363], [80.782, -101.165, 366], [81.059, -101.707, 369], [81.262, -103.886, 372]] }, { id: "red_2", kind: "cable", points: [[26.241, -116.046, 388], [25.781, -116.453, 391.031], [25.24, -116.854, 394.062], [24.623, -117.242, 397.092], [23.938, -117.617, 400.123], [23.194, -117.983, 403.154], [22.396, -118.343, 406.185], [21.553, -118.707, 409.215], [20.672, -119.084, 412.246], [19.76, -119.481, 415.277], [18.824, -119.909, 418.308], [17.873, -120.375, 421.338], [16.913, -120.888, 424.369], [15.952, -121.454, 427.4], [14.997, -122.074, 430.431], [14.056, -122.746, 433.462], [13.136, -123.462, 436.492], [12.244, -124.209, 439.523], [11.442, -124.973, 442.554], [10.817, -126.149, 445.585], [10.354, -127.328, 448.615], [10.032, -128.514, 451.646], [9.833, -129.709, 454.677], [9.738, -130.917, 457.708], [9.727, -132.137, 460.738], [9.781, -133.366, 463.769], [9.882, -134.596, 466.8], [10.011, -135.82, 469.831], [10.147, -137.029, 472.862], [10.273, -138.214, 475.892], [10.369, -139.366, 478.923], [10.394, -140.479, 481.954], [10.256, -141.545, 484.985], [9.93, -142.56, 488.015], [9.405, -143.525, 491.046], [8.782, -144.44, 494.077], [8.095, -145.308, 497.108], [7.347, -146.136, 500.138], [6.541, -146.929, 503.169], [5.68, -147.693, 506.2], [4.767, -148.434, 509.231], [3.805, -149.158, 512.262], [2.799, -149.87, 515.292], [1.749, -150.576, 518.323], [0.661, -151.279, 521.354], [-0.464, -151.983, 524.385], [-1.622, -152.691, 527.415], [-2.81, -153.406, 530.446], [-4.025, -154.132, 533.477], [-5.263, -154.874, 536.508], [-6.522, -155.639, 539.538], [-7.799, -156.434, 542.569], [-9.09, -157.269, 545.6], [-10.389, -158.152, 548.631], [-11.689, -159.088, 551.662], [-12.982, -160.081, 554.692], [-14.259, -161.128, 557.723], [-15.514, -162.223, 560.754], [-16.738, -163.36, 563.785], [-17.924, -164.527, 566.815], [-19.064, -165.715, 569.846], [-20.151, -166.913, 572.877], [-21.176, -168.112, 575.908], [-22.132, -169.306, 578.938], [-23.011, -170.494, 581.969], [-23.806, -171.677, 585]] }, { id: "high_wire", kind: "cable", points: [[92.72, -105.566, 400], [91.618, -106.45, 403.029], [90.472, -107.334, 406.057], [89.284, -108.217, 409.086], [88.055, -109.1, 412.114], [86.786, -109.983, 415.143], [85.48, -110.866, 418.171], [84.139, -111.753, 421.2], [82.762, -112.643, 424.229], [81.354, -113.539, 427.257], [79.914, -114.441, 430.286], [78.445, -115.351, 433.314], [76.948, -116.268, 436.343], [75.426, -117.191, 439.371], [73.852, -118.12, 442.4], [72.179, -119.054, 445.429], [70.416, -119.99, 448.457], [68.577, -120.927, 451.486], [66.673, -121.866, 454.514], [64.717, -122.804, 457.543], [62.722, -123.743, 460.571], [60.7, -124.682, 463.6], [58.664, -125.621, 466.629], [56.625, -126.56, 469.657], [54.596, -127.498, 472.686], [52.591, -128.437, 475.714], [50.621, -129.376, 478.743], [48.681, -130.315, 481.771], [46.707, -131.254, 484.8], [44.706, -132.194, 487.829], [42.688, -133.135, 490.857], [40.669, -134.079, 493.886], [38.66, -135.029, 496.914], [36.675, -135.988, 499.943], [34.683, -136.958, 502.971], [32.647, -137.944, 506], [30.574, -138.946, 509.029], [28.472, -139.966, 512.057], [26.348, -141, 515.086], [24.208, -142.047, 518.114], [22.062, -143.102, 521.143], [19.915, -144.159, 524.171], [17.775, -145.212, 527.2], [15.651, -146.256, 530.229], [13.548, -147.283, 533.257], [11.475, -148.289, 536.286], [9.438, -149.269, 539.314], [7.446, -150.219, 542.343], [5.505, -151.135, 545.371], [3.624, -152.016, 548.4], [1.808, -152.862, 551.429], [0.066, -153.671, 554.457], [-1.595, -154.443, 557.486], [-3.167, -155.179, 560.514], [-4.644, -155.88, 563.543], [-6.026, -156.547, 566.571], [-7.312, -157.181, 569.6], [-8.503, -157.786, 572.629], [-9.601, -158.364, 575.657], [-10.605, -158.919, 578.686], [-11.517, -159.455, 581.714], [-12.336, -159.976, 584.743], [-13.064, -160.485, 587.771], [-13.701, -160.986, 590.8], [-14.248, -161.484, 593.829], [-14.706, -161.981, 596.857], [-15.075, -162.481, 599.886], [-15.399, -162.987, 602.914], [-15.732, -163.499, 605.943], [-16.078, -164.017, 608.971], [-16.442, -164.538, 612]] }, { id: "red_3", kind: "cable", points: [[-47.567, -183.846, 628], [-47.812, -183.855, 631.018], [-48.014, -183.865, 634.035], [-48.182, -183.876, 637.053], [-48.327, -183.92, 640.07], [-48.459, -183.973, 643.088], [-48.587, -184.026, 646.105], [-48.722, -184.768, 649.123], [-48.873, -185.461, 652.14], [-49.049, -186.087, 655.158], [-49.262, -186.66, 658.175], [-49.52, -187.221, 661.193], [-49.834, -187.813, 664.211], [-50.214, -188.466, 667.228], [-50.68, -189.191, 670.246], [-51.26, -189.987, 673.263], [-51.941, -190.844, 676.281], [-52.713, -191.752, 679.298], [-53.561, -192.699, 682.316], [-54.474, -193.676, 685.333], [-55.439, -194.676, 688.351], [-56.442, -195.69, 691.368], [-57.473, -196.712, 694.386], [-58.517, -197.735, 697.404], [-59.562, -198.753, 700.421], [-60.596, -199.757, 703.439], [-61.606, -200.743, 706.456], [-62.58, -201.704, 709.474], [-63.504, -202.636, 712.491], [-64.366, -203.537, 715.509], [-65.154, -204.406, 718.526], [-65.864, -205.245, 721.544], [-66.541, -206.052, 724.561], [-67.194, -206.822, 727.579], [-67.821, -207.543, 730.596], [-68.423, -208.197, 733.614], [-69, -208.771, 736.632], [-69.552, -209.27, 739.649], [-70.05, -209.723, 742.667], [-70.456, -210.806, 745.684], [-70.772, -211.846, 748.702], [-71.001, -212.819, 751.719], [-71.146, -213.724, 754.737], [-71.211, -214.578, 757.754], [-71.198, -215.406, 760.772], [-71.112, -216.227, 763.789], [-70.954, -217.053, 766.807], [-70.726, -217.89, 769.825], [-70.431, -218.739, 772.842], [-70.071, -219.599, 775.86], [-69.652, -220.467, 778.877], [-69.175, -221.341, 781.895], [-68.644, -222.218, 784.912], [-68.063, -223.094, 787.93], [-67.434, -223.967, 790.947], [-66.762, -224.836, 793.965], [-66.05, -225.702, 796.982], [-65.3, -226.566, 800]] }, { id: "pipe_wire", kind: "cable", points: [[-59.238, -235.575, 826], [-56.857, -236.301, 829.014], [-54.46, -237.026, 832.028], [-52.052, -237.751, 835.042], [-49.636, -238.476, 838.056], [-47.218, -239.202, 841.07], [-44.804, -239.927, 844.085], [-42.397, -240.654, 847.099], [-40.002, -241.383, 850.113], [-37.626, -242.113, 853.127], [-35.272, -242.847, 856.141], [-32.945, -243.583, 859.155], [-30.65, -244.324, 862.169], [-28.393, -245.069, 865.183], [-26.178, -245.818, 868.197], [-24.009, -246.573, 871.211], [-21.893, -247.333, 874.225], [-19.833, -248.098, 877.239], [-17.834, -248.867, 880.254], [-15.812, -249.641, 883.268], [-13.713, -250.417, 886.282], [-11.547, -251.197, 889.296], [-9.328, -251.978, 892.31], [-7.065, -252.761, 895.324], [-4.772, -253.545, 898.338], [-2.46, -254.331, 901.352], [-0.14, -255.119, 904.366], [2.176, -255.907, 907.38], [4.476, -256.697, 910.394], [6.748, -257.489, 913.408], [8.981, -258.282, 916.423], [11.163, -259.076, 919.437], [13.282, -259.871, 922.451], [15.327, -260.666, 925.465], [17.286, -261.459, 928.479], [19.147, -262.244, 931.493], [20.898, -263.012, 934.507], [22.529, -263.75, 937.521], [24.028, -264.441, 940.535], [25.441, -265.068, 943.549], [26.798, -265.618, 946.563], [28.099, -266.084, 949.577], [29.346, -266.47, 952.592], [30.539, -266.784, 955.606], [31.681, -267.041, 958.62], [32.771, -267.258, 961.634], [33.811, -267.454, 964.648], [34.803, -267.648, 967.662], [35.747, -267.86, 970.676], [36.645, -268.109, 973.69], [37.498, -268.413, 976.704], [38.307, -268.787, 979.718], [39.073, -269.242, 982.732], [39.797, -269.781, 985.746], [40.481, -270.396, 988.761], [41.117, -271.073, 991.775], [41.67, -271.794, 994.789], [42.138, -272.535, 997.803], [42.522, -273.687, 1000.817], [42.823, -274.835, 1003.831], [43.042, -275.978, 1006.845], [43.18, -277.117, 1009.859], [43.267, -278.255, 1012.873], [43.34, -279.394, 1015.887], [43.402, -280.532, 1018.901], [43.456, -281.666, 1021.915], [43.506, -282.792, 1024.93], [43.554, -283.906, 1027.944], [43.602, -285.004, 1030.958], [43.655, -286.086, 1033.972], [43.716, -287.155, 1036.986], [43.786, -288.216, 1040]] }, { id: "market_wire", kind: "cable", points: [[32.227, -306.151, 1112], [33.284, -306.53, 1115.028], [34.318, -306.905, 1118.056], [35.328, -307.274, 1121.083], [36.316, -307.636, 1124.111], [37.282, -307.993, 1127.139], [38.227, -308.347, 1130.167], [39.15, -308.704, 1133.194], [40.053, -309.068, 1136.222], [40.935, -309.444, 1139.25], [41.797, -309.837, 1142.278], [42.641, -310.251, 1145.306], [43.465, -310.693, 1148.333], [44.264, -311.166, 1151.361], [44.986, -311.674, 1154.389], [45.625, -312.219, 1157.417], [46.184, -312.802, 1160.444], [46.67, -313.422, 1163.472], [47.089, -314.072, 1166.5], [47.466, -314.748, 1169.528], [47.802, -315.443, 1172.556], [48.096, -316.152, 1175.583], [48.345, -316.871, 1178.611], [48.55, -317.596, 1181.639], [48.707, -318.326, 1184.667], [48.815, -319.06, 1187.694], [48.873, -319.797, 1190.722], [48.879, -320.537, 1193.75], [48.83, -321.277, 1196.778], [48.726, -322.018, 1199.806], [48.565, -322.759, 1202.833], [48.345, -323.499, 1205.861], [48.064, -324.237, 1208.889], [47.722, -324.973, 1211.917], [47.315, -325.706, 1214.944], [46.842, -326.435, 1217.972], [46.303, -327.161, 1221], [45.694, -327.884, 1224.028], [45.028, -328.604, 1227.056], [44.344, -329.323, 1230.083], [43.645, -330.041, 1233.111], [42.932, -330.759, 1236.139], [42.204, -331.477, 1239.167], [41.461, -332.196, 1242.194], [40.705, -332.915, 1245.222], [39.934, -333.635, 1248.25], [39.149, -334.357, 1251.278], [38.351, -335.08, 1254.306], [37.539, -335.806, 1257.333], [36.714, -336.536, 1260.361], [35.88, -337.273, 1263.389], [35.062, -338.018, 1266.417], [34.27, -338.773, 1269.444], [33.509, -339.539, 1272.472], [32.784, -340.316, 1275.5], [32.099, -341.104, 1278.528], [31.459, -341.902, 1281.556], [30.87, -342.709, 1284.583], [30.335, -343.525, 1287.611], [29.857, -344.347, 1290.639], [29.39, -345.175, 1293.667], [28.912, -346.007, 1296.694], [28.425, -346.841, 1299.722], [27.931, -347.674, 1302.75], [27.433, -348.504, 1305.778], [26.933, -349.328, 1308.806], [26.432, -350.143, 1311.833], [25.933, -350.947, 1314.861], [25.438, -351.736, 1317.889], [24.949, -352.51, 1320.917], [24.469, -353.27, 1323.944], [23.999, -354.019, 1326.972], [23.541, -354.762, 1330]] }, { id: "mill_wire", kind: "cable", points: [[-15.764, -457.105, 1586], [-16.063, -457.807, 1589], [-16.306, -458.49, 1592], [-16.491, -459.139, 1595], [-16.611, -459.745, 1598], [-16.662, -460.306, 1601], [-16.638, -460.826, 1604], [-16.535, -461.312, 1607], [-16.347, -461.771, 1610], [-16.068, -462.213, 1613], [-15.695, -462.643, 1616], [-15.222, -463.065, 1619], [-14.644, -463.482, 1622], [-13.956, -463.894, 1625], [-13.152, -464.302, 1628], [-12.228, -464.704, 1631], [-11.178, -465.099, 1634], [-9.998, -465.482, 1637], [-8.682, -465.851, 1640], [-7.252, -466.202, 1643], [-5.74, -466.532, 1646], [-4.155, -466.84, 1649], [-2.506, -467.128, 1652], [-0.804, -467.395, 1655], [0.943, -467.644, 1658], [2.725, -467.869, 1661], [4.532, -468.063, 1664], [6.355, -468.214, 1667], [8.185, -468.309, 1670], [10.011, -468.344, 1673], [11.825, -468.325, 1676], [13.616, -468.264, 1679], [15.376, -468.181, 1682], [17.094, -468.283, 1685], [18.762, -469.399, 1688], [20.369, -470.464, 1691], [21.907, -471.449, 1694], [23.366, -472.356, 1697], [24.735, -473.208, 1700], [26.007, -474.032, 1703], [27.183, -474.847, 1706], [28.297, -475.888, 1709], [29.345, -476.954, 1712], [30.319, -478.062, 1715], [31.212, -479.219, 1718], [32.022, -480.425, 1721], [32.82, -481.672, 1724], [33.625, -482.952, 1727], [34.436, -484.255, 1730], [35.251, -485.569, 1733], [36.069, -486.884, 1736], [36.888, -488.191, 1739], [37.706, -489.477, 1742], [38.522, -490.734, 1745], [39.333, -491.952, 1748], [40.139, -493.122, 1751], [40.938, -494.241, 1754], [41.727, -495.306, 1757], [42.506, -496.319, 1760], [43.341, -497.288, 1763], [44.285, -498.219, 1766], [45.311, -499.119, 1769], [46.391, -499.996, 1772], [47.499, -500.852, 1775], [48.609, -501.692, 1778], [49.694, -502.517, 1781], [50.727, -503.331, 1784], [51.681, -504.137, 1787], [52.53, -504.938, 1790], [53.247, -505.74, 1793], [53.806, -506.55, 1796], [54.179, -507.378, 1799], [54.341, -508.235, 1802], [54.363, -509.13, 1805], [54.339, -510.072, 1808], [54.273, -511.066, 1811], [54.17, -512.113, 1814], [54.033, -513.21, 1817], [53.868, -514.352, 1820], [53.678, -515.533, 1823], [53.468, -516.745, 1826], [53.241, -517.981, 1829], [53.002, -519.232, 1832], [52.756, -520.492, 1835], [52.506, -521.754, 1838], [52.257, -523.011, 1841], [52.013, -524.262, 1844], [51.778, -525.507, 1847], [51.557, -526.746, 1850]] }, { id: "ledge_wire", kind: "cable", points: [[73.172, -508.227, 1846], [72.413, -509.205, 1849], [71.664, -510.18, 1852], [70.922, -511.149, 1855], [70.185, -512.106, 1858], [69.445, -513.047, 1861], [68.63, -513.967, 1864], [67.721, -514.865, 1867], [66.721, -515.746, 1870], [65.635, -516.616, 1873], [64.465, -517.479, 1876], [63.215, -518.723, 1879], [61.889, -519.945, 1882], [60.49, -521.132, 1885], [59.022, -522.289, 1888], [57.488, -523.429, 1891], [55.892, -524.568, 1894], [54.23, -525.723, 1897], [52.486, -526.901, 1900], [50.668, -528.107, 1903], [48.789, -529.344, 1906], [46.858, -530.612, 1909], [44.886, -531.908, 1912], [42.884, -533.232, 1915], [40.863, -534.582, 1918], [38.833, -535.954, 1921], [36.806, -537.348, 1924], [34.792, -538.763, 1927], [32.801, -540.195, 1930], [30.846, -541.645, 1933], [28.935, -543.111, 1936], [27.081, -544.593, 1939], [25.293, -546.091, 1942], [23.583, -547.605, 1945], [21.961, -549.133, 1948], [20.439, -550.677, 1951], [19.027, -552.238, 1954], [17.725, -553.816, 1957], [16.515, -555.413, 1960], [15.344, -557.027, 1963], [14.162, -558.66, 1966], [12.971, -560.308, 1969], [11.773, -561.97, 1972], [10.568, -563.642, 1975], [9.36, -565.322, 1978], [8.151, -567.007, 1981], [6.941, -568.696, 1984], [5.734, -570.386, 1987], [4.531, -572.078, 1990], [3.334, -573.769, 1993], [2.145, -575.459, 1996], [0.966, -577.148, 1999], [-0.201, -578.836, 2002], [-1.355, -580.524, 2005]] }, { id: "finish_l", kind: "steel", points: [[-28, -760.996, 2312], [-28, -762.596, 2315.042], [-28, -764.172, 2318.083], [-28, -765.708, 2321.125], [-28, -767.193, 2324.167], [-28, -768.625, 2327.208], [-28, -770.007, 2330.25], [-28, -771.34, 2333.292], [-28, -772.628, 2336.333], [-28, -773.866, 2339.375], [-28, -775.05, 2342.417], [-27.999, -776.173, 2345.458], [-27.941, -777.228, 2348.5], [-27.804, -778.209, 2351.542], [-27.596, -779.115, 2354.583], [-27.329, -779.947, 2357.625], [-27.013, -780.714, 2360.667], [-26.659, -781.423, 2363.708], [-26.278, -782.085, 2366.75], [-25.879, -782.709, 2369.792], [-25.474, -783.299, 2372.833], [-25.073, -783.861, 2375.875], [-24.687, -784.397, 2378.917], [-24.326, -784.914, 2381.958], [-24, -785.42, 2385]] }, { id: "finish_r", kind: "steel", points: [[0, -760.996, 2312], [-0, -762.596, 2315.042], [0, -764.172, 2318.083], [0, -765.708, 2321.125], [0, -767.193, 2324.167], [0, -768.625, 2327.208], [0, -770.007, 2330.25], [0, -771.34, 2333.292], [0, -772.628, 2336.333], [0, -773.866, 2339.375], [0, -775.05, 2342.417], [-1e-3, -776.173, 2345.458], [-0.059, -777.228, 2348.5], [-0.196, -778.209, 2351.542], [-0.404, -779.115, 2354.583], [-0.671, -779.947, 2357.625], [-0.987, -780.714, 2360.667], [-1.341, -781.423, 2363.708], [-1.722, -782.085, 2366.75], [-2.121, -782.709, 2369.792], [-2.526, -783.299, 2372.833], [-2.927, -783.861, 2375.875], [-3.313, -784.397, 2378.917], [-3.674, -784.914, 2381.958], [-4, -785.42, 2385]] }, { id: "log_a", kind: "log", points: [[15.271, -78.508, 268], [15.796, -80.184, 273.5], [16.299, -81.86, 279], [16.773, -83.536, 284.5], [17.215, -85.212, 290], [17.617, -86.888, 295.5], [17.976, -88.564, 301], [18.285, -90.24, 306.5], [18.539, -91.915, 312]] }, { id: "log_b", kind: "log", points: [[22.638, -151.672, 500], [20.611, -152.692, 505], [18.496, -153.712, 510], [16.312, -154.733, 515], [14.078, -155.753, 520], [11.811, -156.773, 525], [9.531, -157.793, 530], [7.255, -158.814, 535], [5.003, -159.834, 540]] }, { id: "log_c", kind: "log", points: [[-47.429, -197.876, 676], [-47.32, -199.244, 681], [-47.17, -200.613, 686], [-46.977, -201.982, 691], [-46.739, -203.35, 696], [-46.454, -204.719, 701], [-46.12, -206.088, 706], [-45.735, -207.456, 711], [-45.297, -208.825, 716]] }, { id: "log_d", kind: "log", points: [[-7.062, -537.415, 1880], [-8.032, -539.183, 1885.625], [-9.164, -540.95, 1891.25], [-10.414, -542.717, 1896.875], [-11.741, -544.485, 1902.5], [-13.102, -546.252, 1908.125], [-14.454, -548.019, 1913.75], [-15.756, -549.787, 1919.375], [-16.965, -551.554, 1925]] }, { id: "flume_0", kind: "steel", points: [[-19.761, -377.032, 1400], [-20.043, -378.907, 1404.385], [-20.26, -380.824, 1408.769], [-20.41, -382.754, 1413.154], [-20.488, -384.683, 1417.538], [-20.5, -386.612, 1421.923], [-20.5, -388.541, 1426.308], [-20.5, -390.47, 1430.692], [-20.5, -392.4, 1435.077], [-20.5, -394.329, 1439.462], [-20.5, -396.258, 1443.846], [-20.5, -398.187, 1448.231], [-20.5, -400.117, 1452.615], [-20.5, -402.046, 1457], [-20.5, -403.975, 1461.385], [-20.5, -405.904, 1465.769], [-20.5, -407.834, 1470.154], [-20.5, -409.763, 1474.538], [-20.5, -411.692, 1478.923], [-20.5, -413.621, 1483.308], [-20.5, -415.55, 1487.692], [-20.5, -417.48, 1492.077], [-20.5, -419.409, 1496.462], [-20.5, -421.338, 1500.846], [-20.5, -423.267, 1505.231], [-20.5, -425.197, 1509.615], [-20.5, -427.097, 1514], [-20.5, -428.771, 1518.385], [-20.5, -430.219, 1522.769], [-20.5, -431.481, 1527.154], [-20.5, -432.601, 1531.538], [-20.5, -433.621, 1535.923], [-20.5, -434.582, 1540.308], [-20.5, -435.526, 1544.692], [-20.5, -436.497, 1549.077], [-20.5, -437.536, 1553.462], [-20.5, -438.684, 1557.846], [-20.5, -439.923, 1562.231], [-20.5, -440.934, 1566.615], [-20.5, -441.685, 1571]] }, { id: "flume_1", kind: "steel", points: [[-13.961, -377.032, 1400], [-14.243, -378.907, 1404.385], [-14.46, -380.824, 1408.769], [-14.61, -382.754, 1413.154], [-14.688, -384.683, 1417.538], [-14.7, -386.612, 1421.923], [-14.7, -388.541, 1426.308], [-14.7, -390.47, 1430.692], [-14.7, -392.4, 1435.077], [-14.7, -394.329, 1439.462], [-14.7, -396.258, 1443.846], [-14.7, -398.187, 1448.231], [-14.7, -400.117, 1452.615], [-14.7, -402.046, 1457], [-14.7, -403.975, 1461.385], [-14.7, -405.904, 1465.769], [-14.7, -407.834, 1470.154], [-14.7, -409.763, 1474.538], [-14.7, -411.692, 1478.923], [-14.7, -413.621, 1483.308], [-14.7, -415.55, 1487.692], [-14.7, -417.48, 1492.077], [-14.7, -419.409, 1496.462], [-14.7, -421.338, 1500.846], [-14.7, -423.267, 1505.231], [-14.7, -425.197, 1509.615], [-14.7, -427.097, 1514], [-14.7, -428.771, 1518.385], [-14.7, -430.219, 1522.769], [-14.7, -431.481, 1527.154], [-14.7, -432.601, 1531.538], [-14.7, -433.621, 1535.923], [-14.7, -434.582, 1540.308], [-14.7, -435.526, 1544.692], [-14.7, -436.497, 1549.077], [-14.7, -437.536, 1553.462], [-14.7, -438.684, 1557.846], [-14.7, -439.923, 1562.231], [-14.7, -440.934, 1566.615], [-14.7, -441.695, 1571]] }, { id: "flume_2", kind: "steel", points: [[-8.161, -377.032, 1400], [-8.443, -378.907, 1404.385], [-8.66, -380.824, 1408.769], [-8.81, -382.754, 1413.154], [-8.888, -384.683, 1417.538], [-8.9, -386.612, 1421.923], [-8.9, -388.541, 1426.308], [-8.9, -390.47, 1430.692], [-8.9, -392.4, 1435.077], [-8.9, -394.329, 1439.462], [-8.9, -396.258, 1443.846], [-8.9, -398.187, 1448.231], [-8.9, -400.117, 1452.615], [-8.9, -402.046, 1457], [-8.9, -403.975, 1461.385], [-8.9, -405.904, 1465.769], [-8.9, -407.834, 1470.154], [-8.9, -409.763, 1474.538], [-8.9, -411.692, 1478.923], [-8.9, -413.621, 1483.308], [-8.9, -415.55, 1487.692], [-8.9, -417.48, 1492.077], [-8.9, -419.409, 1496.462], [-8.9, -421.338, 1500.846], [-8.9, -423.267, 1505.231], [-8.9, -425.197, 1509.615], [-8.9, -427.097, 1514], [-8.9, -428.771, 1518.385], [-8.9, -430.219, 1522.769], [-8.9, -431.481, 1527.154], [-8.9, -432.601, 1531.538], [-8.9, -433.621, 1535.923], [-8.9, -434.582, 1540.308], [-8.9, -435.526, 1544.692], [-8.9, -436.497, 1549.077], [-8.9, -437.536, 1553.462], [-8.9, -438.684, 1557.846], [-8.9, -439.923, 1562.231], [-8.9, -440.934, 1566.615], [-8.9, -441.691, 1571]] }, { id: "flume_3", kind: "steel", points: [[-2.361, -377.032, 1400], [-2.643, -378.907, 1404.385], [-2.86, -380.824, 1408.769], [-3.01, -382.754, 1413.154], [-3.088, -384.683, 1417.538], [-3.1, -386.612, 1421.923], [-3.1, -388.541, 1426.308], [-3.1, -390.47, 1430.692], [-3.1, -392.4, 1435.077], [-3.1, -394.329, 1439.462], [-3.1, -396.258, 1443.846], [-3.1, -398.187, 1448.231], [-3.1, -400.117, 1452.615], [-3.1, -402.046, 1457], [-3.1, -403.975, 1461.385], [-3.1, -405.904, 1465.769], [-3.1, -407.834, 1470.154], [-3.1, -409.763, 1474.538], [-3.1, -411.692, 1478.923], [-3.1, -413.621, 1483.308], [-3.1, -415.55, 1487.692], [-3.1, -417.48, 1492.077], [-3.1, -419.409, 1496.462], [-3.1, -421.338, 1500.846], [-3.1, -423.267, 1505.231], [-3.1, -425.197, 1509.615], [-3.1, -427.097, 1514], [-3.1, -428.771, 1518.385], [-3.1, -430.219, 1522.769], [-3.1, -431.481, 1527.154], [-3.1, -432.601, 1531.538], [-3.1, -433.621, 1535.923], [-3.1, -434.582, 1540.308], [-3.1, -435.526, 1544.692], [-3.1, -436.497, 1549.077], [-3.1, -437.536, 1553.462], [-3.1, -438.684, 1557.846], [-3.1, -439.923, 1562.231], [-3.1, -440.934, 1566.615], [-3.1, -441.74, 1571]] }, { id: "flume_4", kind: "steel", points: [[3.439, -377.032, 1400], [3.157, -378.907, 1404.385], [2.94, -380.824, 1408.769], [2.79, -382.754, 1413.154], [2.712, -384.683, 1417.538], [2.7, -386.612, 1421.923], [2.7, -388.541, 1426.308], [2.7, -390.47, 1430.692], [2.7, -392.4, 1435.077], [2.7, -394.329, 1439.462], [2.7, -396.258, 1443.846], [2.7, -398.187, 1448.231], [2.7, -400.117, 1452.615], [2.7, -402.046, 1457], [2.7, -403.975, 1461.385], [2.7, -405.904, 1465.769], [2.7, -407.834, 1470.154], [2.7, -409.763, 1474.538], [2.7, -411.692, 1478.923], [2.7, -413.621, 1483.308], [2.7, -415.55, 1487.692], [2.7, -417.48, 1492.077], [2.7, -419.409, 1496.462], [2.7, -421.338, 1500.846], [2.7, -423.267, 1505.231], [2.7, -425.197, 1509.615], [2.7, -427.097, 1514], [2.7, -428.771, 1518.385], [2.7, -430.219, 1522.769], [2.7, -431.481, 1527.154], [2.7, -432.601, 1531.538], [2.7, -433.621, 1535.923], [2.7, -434.582, 1540.308], [2.7, -435.526, 1544.692], [2.7, -436.497, 1549.077], [2.7, -437.536, 1553.462], [2.7, -438.684, 1557.846], [2.7, -439.923, 1562.231], [2.7, -440.934, 1566.615], [2.7, -441.688, 1571]] }, { id: "flume_5", kind: "steel", points: [[9.239, -377.032, 1400], [8.957, -378.907, 1404.385], [8.74, -380.824, 1408.769], [8.59, -382.754, 1413.154], [8.512, -384.683, 1417.538], [8.5, -386.612, 1421.923], [8.5, -388.541, 1426.308], [8.5, -390.47, 1430.692], [8.5, -392.4, 1435.077], [8.5, -394.329, 1439.462], [8.5, -396.258, 1443.846], [8.5, -398.187, 1448.231], [8.5, -400.117, 1452.615], [8.5, -402.046, 1457], [8.5, -403.975, 1461.385], [8.5, -405.904, 1465.769], [8.5, -407.834, 1470.154], [8.5, -409.763, 1474.538], [8.5, -411.692, 1478.923], [8.5, -413.621, 1483.308], [8.5, -415.55, 1487.692], [8.5, -417.48, 1492.077], [8.5, -419.409, 1496.462], [8.5, -421.338, 1500.846], [8.5, -423.267, 1505.231], [8.5, -425.197, 1509.615], [8.5, -427.097, 1514], [8.5, -428.771, 1518.385], [8.5, -430.219, 1522.769], [8.5, -431.481, 1527.154], [8.5, -432.601, 1531.538], [8.5, -433.621, 1535.923], [8.5, -434.582, 1540.308], [8.5, -435.526, 1544.692], [8.5, -436.497, 1549.077], [8.5, -437.536, 1553.462], [8.5, -438.684, 1557.846], [8.5, -439.923, 1562.231], [8.5, -440.934, 1566.615], [8.5, -441.688, 1571]] }, { id: "roof_a", kind: "ridge", points: [[35.382, -302.199, 1113], [35.382, -302.875, 1116.75], [35.382, -303.551, 1120.5], [35.382, -304.227, 1124.25], [35.382, -304.903, 1128], [35.382, -305.579, 1131.75], [35.382, -306.255, 1135.5], [35.382, -306.931, 1139.25], [35.382, -307.607, 1143]] }, { id: "roof_b", kind: "ridge", points: [[33.74, -311.577, 1153], [33.74, -312.174, 1156.25], [33.74, -312.771, 1159.5], [33.74, -313.368, 1162.75], [33.74, -313.964, 1166], [33.74, -314.561, 1169.25], [33.74, -315.158, 1172.5], [33.74, -315.755, 1175.75], [33.74, -316.352, 1179]] }, { id: "roof_c", kind: "ridge", points: [[68.089, -321.675, 1199], [68.089, -322.379, 1202.75], [68.089, -323.084, 1206.5], [68.089, -323.788, 1210.25], [68.089, -324.493, 1214], [68.089, -325.198, 1217.75], [68.089, -325.902, 1221.5], [68.089, -326.607, 1225.25], [68.089, -327.311, 1229]] }, { id: "roof_d", kind: "ridge", points: [[-8, -340.09, 1276], [-8, -340.761, 1279.5], [-8, -341.433, 1283], [-8, -342.105, 1286.5], [-8, -342.776, 1290], [-8, -343.448, 1293.5], [-8, -344.119, 1297], [-8, -344.791, 1300.5], [-8, -345.463, 1304]] }, { id: "roof_e", kind: "ridge", points: [[-15.624, -349.924, 1314], [-15.624, -350.424, 1317], [-15.624, -350.924, 1320], [-15.624, -351.424, 1323], [-15.624, -351.924, 1326], [-15.624, -352.424, 1329], [-15.624, -352.924, 1332], [-15.624, -353.424, 1335], [-15.624, -353.924, 1338]] }], lips: [{ position: [-9.239, -54.373, 192.3904640505539], side: -1 }, { position: [25.513, -62.905, 199.94002072498375], side: 1 }, { position: [38.731, -60.085, 216.18549087289998], side: -1 }, { position: [61.805, -58.188, 212.99882818389935], side: 1 }, { position: [13.885, -98.279, 351.7969258197755], side: -1 }, { position: [41.856, -99.795, 350.83319646209543], side: 1 }, { position: [46.964, -105.929, 374.2877781366619], side: -1 }, { position: [91.365, -99.47, 371.11619521283563], side: 1 }, { position: [-12.743, -123.31, 441.8186723836553], side: -1 }, { position: [32.02, -127.506, 448.70984269988827], side: 1 }, { position: [32.842, -139.79, 464.17167956797465], side: -1 }, { position: [56.698, -133.917, 464.49083193373633], side: 1 }, { position: [-68.164, -158.41, 551.0163456458561], side: -1 }, { position: [7.249, -159.068, 559.6954514329876], side: 1 }, { position: [-61.549, -188.137, 662.7711132028168], side: -1 }, { position: [-31.942, -186.381, 665.3947382483951], side: 1 }, { position: [-93.995, -208.364, 740.9833338254249], side: -1 }, { position: [-63.947, -215.552, 743.2121647092822], side: 1 }, { position: [8.358, -271.261, 995.2318331754263], side: -1 }, { position: [64.204, -271.171, 994.7077936415549], side: 1 }, { position: [16.747, -298.533, 1097.5908648292739], side: -1 }, { position: [46.606, -299.457, 1096.384679541732], side: 1 }, { position: [57.643, -319.946, 1180.7694004180335], side: -1 }, { position: [93.633, -316.195, 1180.8075749743994], side: 1 }, { position: [-16.863, -334.719, 1259.6490888555782], side: -1 }, { position: [28.882, -340.903, 1260.3286547411808], side: 1 }, { position: [-30.696, -355.754, 1351.445894093298], side: -1 }, { position: [32.755, -356.149, 1354.4541502579368], side: 1 }, { position: [-30, -442.477, 1573.0657362112952], side: -1 }, { position: [18, -442.648, 1574.4337287083806], side: 1 }, { position: [-2.284, -471.367, 1700.6745298742073], side: -1 }, { position: [75.436, -475.148, 1710.6359153100586], side: 1 }, { position: [28.621, -508.551, 1799.7058987297999], side: -1 }, { position: [70.14, -507.357, 1803.6196701050985], side: 1 }, { position: [-16.374, -525.768, 1871.0855501451595], side: -1 }, { position: [22.572, -533.543, 1867.2978554875542], side: 1 }, { position: [-29, -597.818, 2084.6], side: -1 }, { position: [1, -597.818, 2084.6], side: 1 }], sections: [{ name: "The Drop", start: 20, end: 118 }, { name: "Blue Gully", start: 118, end: 380 }, { name: "Broken Steps", start: 380, end: 572 }, { name: "Treetops", start: 572, end: 796 }, { name: "Ice Pipe", start: 796, end: 1010 }, { name: "Rooftops", start: 1010, end: 1370 }, { name: "Mill Chute", start: 1370, end: 1590 }, { name: "Frozen Falls", start: 1590, end: 1950 }, { name: "The Launch", start: 1950, end: 2500 }] };

  // ../Assets/Alpspace/Ride/pace.json
  var pace_default = { seconds: 90, z: [24, 33, 54, 79, 105, 108, 120, 136, 154, 171, 188, 208, 230, 256, 283, 310, 337, 364, 391, 419, 450, 482, 514, 544, 571, 600, 627, 661, 694, 732, 768, 804, 843, 884, 921, 955, 984, 1005, 1028, 1050, 1071, 1103, 1139, 1172, 1205, 1238, 1271, 1306, 1341, 1375, 1408, 1441, 1482, 1514, 1539, 1560, 1579, 1598, 1617, 1640, 1660, 1679, 1698, 1718, 1739, 1760, 1791, 1818, 1847, 1874, 1907, 1943, 1976, 2009, 2037, 2032, 2043, 2064, 2083, 2096, 2110, 2123, 2136, 2165, 2198, 2232, 2267, 2303, 2344, 2386, 2424, 2424] };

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
  function airName(spin, flip, grabs, special) {
    const turns = Math.round(Math.abs(spin) / 180) * 180, flips = Math.min(5, Math.round(Math.abs(flip) / 360));
    const parts = [];
    if (special) parts.push(special);
    else if (flips && turns >= 360) parts.push(`${TIMES[flips]}${flip > 0 ? "Front " : ""}Cork ${turns}`);
    else {
      if (flips) parts.push(`${TIMES[flips]}${flip > 0 ? "Frontflip" : "Backflip"}`);
      if (turns) parts.push(`${turns}`);
    }
    parts.push(...grabs);
    return parts.join(" + ");
  }
  __name(airName, "airName");
  function airPoints(spin, flip, air, grabbed, special) {
    const half = Math.round(Math.abs(spin) / 180), flips = Math.round(Math.abs(flip) / 360);
    if (!half && !flips && !grabbed && !special) return air > 1.2 ? Math.round(air * 80 / 10) * 10 : 0;
    const base = special ? special.points : 120 * half * (1 + 0.12 * Math.max(0, half - 1)) + 450 * flips * (1 + 0.35 * Math.max(0, flips - 1));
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
      const landed = { name, points: pay, quality, mult: this.mult, boost: Math.min(0.6, 0.05 + pay / 5500) * (quality === 3 ? 1.15 : 1) };
      if (special && this.letters < WORD.length) {
        landed.letter = WORD[this.letters++];
        landed.word = this.letters === WORD.length;
      }
      return landed;
    }
    air(spin, flip, air, quality, grabs, grabbed, now, special) {
      if (quality === 0) return this.crash();
      const points = airPoints(spin, flip, air, grabbed, special);
      if (!points) return null;
      return this.add(airName(spin, flip, grabs, special?.name) || (air > 3 ? "Huge Air" : "Big Air"), points, quality, now, Boolean(special));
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
  var RACE_MEDALS = [130, 108, 90];
  var TRICK_MEDALS = [4e4, 12e4, 25e4];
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
    const p = { career: n(r.career, 1e9), race: n(r.race, 3600), trick: n(r.trick, 1e9), bells, gear: Math.floor(n(r.gear, 7)) };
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
      show(`<color=#FF5A4A>RACE</color>
${rows("race", clock)}
<color=#FFC21A>TRICKS</color>
${rows("trick", big)}`);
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
        if (!hit) this.missed++;
        out.push({ kind: "gate", index: this.gate++, hit });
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
    // through the ground or out over the ridge: nothing down there leads back
    lost(at) {
      const { line } = this.course;
      const [x, y] = line.reduce((best, p) => Math.abs(p[2] - at.z) < Math.abs(best[2] - at.z) ? p : best, line[0]);
      return at.y < y - 70 || Math.abs(at.x - x) > 320 || at.z < -120;
    }
    // the next checkpoint below, never one already passed
    rescue() {
      const z = this.last?.z ?? 0;
      return this.course.checkpoints.find((c) => c.position.z > z + 5) ?? this.course.checkpoints.at(-1);
    }
  };
  __name(_Run, "Run");
  var Run = _Run;

  // src/hud.ts
  function makeHud(world) {
    let until = 0, weight = 0;
    const clear = /* @__PURE__ */ __name(() => {
      world.say("HudTrick", "");
      world.say("HudSub", "");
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
      tick(now = performance.now()) {
        if (weight && now > until) clear();
      },
      time(s) {
        world.say("HudTime", s === null ? "" : clock(Math.max(0, s)).slice(0, -1));
      },
      exact(s) {
        world.say("HudTime", clock(s));
      },
      place(text) {
        world.say("HudPlace", text);
      },
      score(n) {
        world.say("HudScore", n === null ? "" : big(n));
      },
      combo(pot, mult) {
        world.say("HudCombo", mult ? `${big(pot)} x${mult}` : "");
      },
      line(text) {
        world.say("HudCombo", text);
      },
      speed(kmh) {
        world.say("HudSpeed", `${Math.round(kmh)}`);
      },
      count(text) {
        world.say("HudCount", text);
      },
      word(letters) {
        world.say("HudWord", letters ? `<color=#FFD640>${WORD.slice(0, letters)}</color><color=#FFFFFF55>${WORD.slice(letters)}</color>` : "");
      },
      wipe() {
        clear();
        until = 0;
        for (const n of ["HudTime", "HudPlace", "HudScore", "HudCombo", "HudSpeed", "HudCount", "HudWord"]) world.say(n, "");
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

  // src/game.ts
  var MODE_NAMES = ["RACE", "TRICKS", "FREERIDE"];
  var LOOK = { tint: { r: 0.86, g: 0.92, b: 1 }, glow: { r: 1, g: 1, b: 1 } };
  var HOME = { x: 0, y: 0.05, z: 4.5 };
  var SAVE = "alpspace.progress.v1";
  var HINTS = [
    ["Stick: turn    Forward: tuck    Back: brake", "Tap A: small jump    Hold A, let go: big jump"],
    ["In the air: stick spins and flips", "Let go of the stick and you land straight"],
    ["Grip in the air grabs the board. Trigger burns boost", "Full boost: grip + trigger in the air = special"]
  ];
  var wait = /* @__PURE__ */ __name((ms) => new Promise((done) => setTimeout(done, ms)), "wait");
  var stickOf = /* @__PURE__ */ __name((x, y) => Math.max(Math.abs(x), Math.abs(y)) < 0.4 ? "none" : Math.abs(x) > Math.abs(y) ? x > 0 ? "right" : "left" : y > 0 ? "up" : "down", "stickOf");
  function makeGame(w) {
    const { world, course: course2, mounts } = w;
    const hud = makeHud(world);
    const progress = readProgress(w.storage.read(SAVE));
    let phase = "hut", mode = 0, slot = -1, busy = false, switching = false;
    let run = new Run(course2), scorer = new Scorer(), startAt = 0, goAt = 0, countShown = -1, hint = 0, doneAt = 0;
    let boost = 0, st = 0, speed = 0, launched = 0, endless = false, carried = false;
    let stick = { x: 0, y: 0 }, held = null;
    let grabs = [], grabAt = 0, grabbed = 0, grabHand = -1, asked = null;
    let special = null;
    let sharedGo = 0, railTurn = 0;
    const now = /* @__PURE__ */ __name(() => performance.now(), "now");
    const secs = /* @__PURE__ */ __name(() => now() / 1e3, "secs");
    const save = /* @__PURE__ */ __name(() => w.storage.write(SAVE, progress), "save");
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
      world.say("Specials", SPECIALS.map((s) => progress.career >= s.unlock ? `<color=#FFD640>${s.name}</color>  ${s.way}` : `<color=#FFFFFF66>${s.name}  ${big(s.unlock)}</color>`).join("\n") + `
<size=80%>Career ${big(progress.career)}${next ? "" : "  ALL YOURS"}</size>`);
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
    function freeSlot() {
      for (let i = 0; i < w.slots; i++) if (mounts.view(i).rider === null) return i;
      return -1;
    }
    __name(freeSlot, "freeSlot");
    async function board() {
      const s = w.settings();
      await toRide("home", 1);
      await toRide("comfort", s.level ? 1 : 0);
      await toRide("body", s.body ? 1 : 0);
      await toRide("hold", 1);
      await toRide("gear", progress.gear);
      w.setGear(slot, progress.gear);
      await wait(300);
      mounts.ride(slot);
      for (let i = 0; i < 70 && mounts.riding() !== slot; i++) await wait(100);
      return mounts.riding() === slot;
    }
    __name(board, "board");
    async function start(next) {
      if (busy || phase !== "hut") return;
      const free = freeSlot();
      if (free < 0) {
        world.sound("miss");
        world.say("Welcome", "All eight boards are out.\nOne is back in a minute.");
        return;
      }
      busy = true;
      mode = next;
      slot = free;
      phase = "boarding";
      world.sound("click");
      await ride();
      busy = false;
    }
    __name(start, "start");
    async function ride() {
      let on = false;
      await w.veil.carry(LOOK, async () => {
        on = await board();
        if (on) line();
      });
      if (on) return;
      phase = "hut";
      slot = -1;
      hud.wipe();
      world.show("Hud", false);
      await world.teleport(HOME, 0);
      world.say("Welcome", "That board was just taken.\nTry the gate again.");
    }
    __name(ride, "ride");
    function line() {
      run = new Run(course2, progress.bells);
      scorer = new Scorer();
      st = 1;
      launched = 0;
      endless = false;
      special = null;
      carried = false;
      grabs = [];
      grabbed = 0;
      grabHand = -1;
      countShown = -1;
      phase = "count";
      hud.wipe();
      world.show("Hud", true);
      hud.score(mode === 1 ? 0 : null);
      for (let i = 0; i < course2.bells.length; i++) world.show(`Bell${i}`, !progress.bells.includes(i));
      world.show("Next", mode === 0);
      if (mode === 0) nextGate();
      void w.tell("Pace:go", mode === 0 ? 1 : 0);
      const t = now();
      if (mode === 0 && sharedGo > t + 2500) goAt = sharedGo;
      else {
        goAt = t + (mode === 0 ? w.others() > 0 ? 9e3 : 5e3 : 3200);
        if (mode === 0 && w.others() > 0) w.shout({ tag: "alp:go", in: goAt - t });
      }
      hint = (hint + 1) % HINTS.length;
      hud.pop(MODE_NAMES[mode], mode === 0 && w.others() > 0 ? "Friends can join at the red gate" : HINTS[hint][0], 2.4, 2);
      setTimeout(() => {
        if (phase === "count") hud.pop(HINTS[hint][0], HINTS[hint][1], 4, 2);
      }, 1800);
    }
    __name(line, "line");
    function nextGate() {
      const g = course2.gates[run.gate];
      if (g) void world.place("Next", g.position, g.yaw);
      else world.show("Next", false);
    }
    __name(nextGate, "nextGate");
    function go() {
      phase = "ride";
      startAt = now();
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
        hud.exact(seconds);
        line2 = medal ? `${MEDALS[medal]} MEDAL` : "FINISH";
        sub = `${clock(seconds)}${run.missed ? `  (${run.missed} missed, +${run.missed * GATE_PENALTY} s)` : ""}${record ? "  NEW BEST" : ""}`;
        w.shout({ tag: "alp:done", seconds });
        w.ranked("race");
      } else if (mode === 1) {
        medal = trickMedal(scorer.score);
        const record = scorer.score > progress.trick;
        if (record) progress.trick = scorer.score;
        line2 = medal ? `${MEDALS[medal]} MEDAL` : big(scorer.score);
        sub = `${big(scorer.score)} points${record && scorer.score ? "  NEW BEST" : ""}${scorer.best.points ? `    Best: ${scorer.best.name}` : ""}`;
        w.ranked("trick");
      } else {
        line2 = "DOWN THE MOUNTAIN";
        sub = `Cowbells ${progress.bells.length} / ${course2.bells.length}    ${big(scorer.score)} trick points`;
      }
      save();
      hut();
      world.sound(medal ? "medal" : "go");
      hud.combo(0, 0);
      hud.score(scorer.score);
      hud.pop(line2, sub, 60, 4);
      hud.count("<size=30%>Jump: again\nB or Backspace: hut</size>");
      world.buzz(0.6, 0.3);
      unlocks(before, gear);
    }
    __name(finish, "finish");
    async function again() {
      if (busy) return;
      busy = true;
      switching = true;
      await w.veil.carry(LOOK, async () => {
        mounts.dismount();
        phase = "boarding";
        for (let i = 0; i < 40 && mounts.view(slot).rider !== null; i++) await wait(100);
        if (await board()) line();
        else {
          phase = "hut";
          hud.wipe();
          world.show("Hud", false);
          await world.teleport(HOME, 0);
        }
      });
      switching = false;
      busy = false;
    }
    __name(again, "again");
    async function left() {
      if (switching || phase === "hut" || phase === "boarding") return;
      if (phase === "ride") {
        const before = progress.career, gear = openNow();
        scorer.settle(secs(), true);
        progress.career += scorer.score;
        save();
        unlocks(before, gear);
      }
      phase = "hut";
      busy = true;
      const was = slot;
      hud.wipe();
      void w.tell("Pace:go", 0);
      world.show("Next", false);
      await w.veil.carry(LOOK, async () => {
        world.show("Hud", false);
        await world.teleport(HOME, 0);
        void w.tell(`Ride${was}:home`, 1);
      });
      slot = -1;
      busy = false;
      hut();
    }
    __name(left, "left");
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
      if (result.letter) {
        hud.word(scorer.letters);
        if (result.word) {
          endless = true;
          hud.pop("ALPSPACE!", "Endless boost to the bottom", 4, 5);
          world.sound("unlock");
        }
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
      const done = special;
      special = null;
      const result = phase === "ride" ? scorer.air(spin, flip, air, quality, grabs, grabbed, secs(), done ? done.move : void 0) : null;
      grabs = [];
      grabbed = 0;
      launched = 0;
      if (phase === "ride" && !(quality === 0 && air < 0.3)) landed(result, quality);
    }
    __name(touchdown, "touchdown");
    function carryBack() {
      const c = run.rescue();
      carried = true;
      hud.pop("BACK ON TRACK", "", 1.5, 3);
      for (const [k, v] of [["x", c.position.x + HUB.x], ["y", c.position.y + HUB.y + 1.6], ["z", c.position.z + HUB.z], ["goto", 1]]) void toRide(k, v);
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
        if (phase === "ride") hud.speed(speed * 3.6);
      } else if (what === "land") {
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
        grab(near2 ? reachedGrab(kindOf(progress.gear), x, z) : grabName(kindOf(progress.gear), stickOf(stick.x, stick.y)), asked.hand);
      }
    }
    __name(hear, "hear");
    function moved(at) {
      if (phase !== "ride") {
        run.last = at;
        return;
      }
      if (!carried && run.lost(at)) carryBack();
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
          world.sound(pass.hit ? "gate" : "miss");
          if (pass.hit) void toRide("boost", 0.04);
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
      if (!inAir() || special || boost < 0.95 && !endless || !(grabHand >= 0 || asked) || !held?.action) return;
      const move = specialFor(progress.career, stickOf(stick.x, stick.y));
      special = { move, until: now() + move.seconds * 1e3, whole: false };
      void toRide("spspin", move.spin);
      void toRide("spflip", move.flip);
      if (!endless) void toRide("boost", -1);
      world.sound("special");
      world.buzz(1, 0.4);
      hud.pop(move.name.toUpperCase(), move.line, 2.4, 4);
    }
    __name(trySpecial, "trySpecial");
    function grip(down, hand) {
      if (!down) {
        if (hand === grabHand || asked?.hand === hand) endGrab();
        return;
      }
      if (!inAir() || grabHand >= 0) return;
      asked = { hand, at: now() };
      void toRide("hand", hand);
      trySpecial();
    }
    __name(grip, "grip");
    let crouchAt = 0;
    function intents(i) {
      const jumped = i.jump && !held?.jump;
      if (jumped) crouchAt = now();
      const acted = i.action && !held?.action;
      held = i;
      stick = { x: i.turn, y: i.moveY };
      if (phase === "done" && jumped && now() - doneAt > 1500) {
        void again();
        return;
      }
      if (st === 2 && Math.abs(i.turn) > 0.5) railTurn = 90;
      mounts.steer(i);
      if (acted) {
        trySpecial();
        if (phase === "ride" && !special && boost > 0.05) {
          world.sound("boost");
          world.buzz(0.5, 0.12);
        }
      }
    }
    __name(intents, "intents");
    function tick() {
      const t = now();
      hud.tick(t);
      if (asked && t - asked.at > 350) grab(grabName(kindOf(progress.gear), stickOf(stick.x, stick.y)), asked.hand);
      if (phase === "count") {
        const left2 = Math.ceil((goAt - t) / 1e3);
        if (left2 !== countShown) {
          countShown = left2;
          if (left2 > 0 && left2 <= 3) {
            hud.count(`${left2}`);
            world.sound("beep");
            world.buzz(0.3, 0.06);
          } else if (left2 > 3) hud.count(`<size=50%>${left2}</size>`);
        }
        if (t >= goAt) go();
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
      if (endless && boost < 0.8) void toRide("boost", 1);
      if (st !== 0) scorer.hold(secs());
      const top = scorer.mult >= TOP_COMBO, won = scorer.settle(secs());
      if (won) {
        hud.pop(`+${big(won)}`, top ? "TOP COMBO" : scorer.longest > 2 ? "Combo landed" : "", 1.8, top ? 4 : 1);
        if (top) world.sound("medal");
      }
      if (mode === 0) {
        hud.time(s + run.missed * GATE_PENALTY);
        const z = run.last?.z ?? 0;
        let ahead = 0;
        for (const pace of RACE_MEDALS) {
          const at = Math.min(w.pace.z.length - 1, s * w.pace.seconds / pace), k = Math.floor(at);
          if (w.pace.z[k] > z) ahead++;
        }
        hud.place(["1st of 4", "2nd of 4", "3rd of 4", "4th of 4"][ahead]);
      } else hud.time(s);
      if (mode !== 0) hud.score(scorer.score);
      hud.combo(scorer.pot, scorer.mult);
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
      friendGo(inMs) {
        if (phase === "hut" || phase === "boarding") {
          sharedGo = now() + inMs;
          world.say("Welcome", "A race starts in a few seconds.\nRed gate to join!");
          setTimeout(hut, inMs);
        }
      },
      friendDone(name, seconds) {
        if (phase !== "hut") hud.pop(`${name} finished`, clock(seconds), 2.5, 2);
      },
      settings() {
        if (phase === "hut") return;
        const s = w.settings();
        void toRide("comfort", s.level ? 1 : 0);
        void toRide("body", s.body ? 1 : 0);
      }
    };
  }
  __name(makeGame, "makeGame");

  // src/main.ts
  var SLOTS2 = 8;
  var GRAPHS = Array.from({ length: SLOTS2 }, (_, i) => `Ride${i}`);
  var SCHEME = rebindControls(CONTROL_SCHEMES.steer, { buttons: { jump: [{ button: "PRIMARY" }] } });
  var point = /* @__PURE__ */ __name(([x, y, z]) => ({ x, y, z }), "point");
  var course = {
    start: course_default.start,
    finish: course_default.finish,
    gates: course_default.gates.map((g) => ({ ...g, position: point(g.position) })),
    checkpoints: course_default.checkpoints.map((c) => ({ ...c, position: point(c.position) })),
    bells: course_default.bells.map(point),
    line: course_default.line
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
    const settings = { level: true, body: false, music: true, ...storage.read("alpspace.settings.v2") ?? {} };
    if (store.shared) {
      const link = wireSnapshots(scene, room, { tag: "alp:room", read: /* @__PURE__ */ __name(() => null, "read") });
      const builds = await wireBuilds(store, room, { buildsPath: "alp.builds", build: { id: "alpspace-1", version: "1", compatibility: 1, builtAt: 1 } });
      await wireRoom(scene, store, room, link, { hostPath: "alp.host", alivePath: "alp.alive", builds, resetGame: /* @__PURE__ */ __name(async () => {
      }, "resetGame") });
      setInterval(() => {
        if (room.isHost()) link.beat({ id: "open", elapsedSeconds: 0 });
      }, 2e3);
    }
    const mounts = await wireMounts(scene, store, room, { path: "alp.rides", tag: "alp-rides", graphs: GRAPHS, bodies: GRAPHS.map((g) => world.get(g)), scheme: SCHEME, sendsPerSecond: 20 });
    const veil = await travelVeil(world.get("Veil"), { timing: { closeMs: 420, holdMs: 420, openMs: 620, stepMs: 33 } });
    const tell = /* @__PURE__ */ __name((message, value) => scene.SendToVisualScripting(message, value), "tell");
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
      storage,
      settings: /* @__PURE__ */ __name(() => settings, "settings"),
      tell,
      shout: /* @__PURE__ */ __name((message) => void scene.OneShot?.(message), "shout"),
      others: /* @__PURE__ */ __name(() => room.room().size - 1, "others"),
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
      const go = readTagged(detail.data, "alp:go"), done = readTagged(detail.data, "alp:done");
      if (go && typeof go.in === "number" && go.in > 0 && go.in < 15e3) game.friendGo(go.in);
      if (done && typeof done.seconds === "number" && done.seconds > 0) game.friendDone(from.name.replace(/[<>]/g, ""), done.seconds);
    });
    const menu = radialMenu(Promise.resolve(true));
    const choice = /* @__PURE__ */ __name((label, key, then) => menu.add({ label, toggle: { on: settings[key] }, press(on) {
      settings[key] = on;
      storage.write("alpspace.settings.v2", settings);
      then();
    } }), "choice");
    choice("Level view", "level", () => game.settings());
    choice("Lean to steer", "body", () => game.settings());
    const music = /* @__PURE__ */ __name(() => {
      world.music(settings.music ? 0.32 : 0);
      world.say("RadioText", settings.music ? "Music on" : "Music off");
    }, "music");
    if (world.has("Radio")) world.get("Radio").On("click", () => {
      settings.music = !settings.music;
      storage.write("alpspace.settings.v2", settings);
      world.sound("click");
      music();
    });
    music();
    if (location.hostname === "localhost") await world.teleport({ x: 0, y: 0.05, z: -12.2 }, 0);
    void world.pinHands();
    setInterval(() => game.tick(), 100);
    console.log(`Alpspace ready: ${store.shared ? "shared room" : "on your own"}`);
  }
  __name(boot, "boot");
  void boot().catch((error) => console.error("Alpspace could not start", error));
})();
