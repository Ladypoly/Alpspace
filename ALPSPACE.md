# Alpspace: build spec

The shared contract for everyone (person or agent) who builds a part of the world. Change it here first, then build.

## World layout

- Metres, Unity axes (Y up, +Z forward). Blender is Z up: Blender (x, y, z) = Unity (x, z, y) after export.
- **Hub** origin: Unity world `(0, 560, -1250)`. The hub's own files use its origin at `(0,0,0)`: terrace floor height 0,
  the front of the hut faces +Z, towards the slope.
- **Start gate** at hub-local `(0, -0.6, 26)`. Everything from hub-local z = 22 onwards belongs to the mountain.
- The hut stands on the summit. The mountain below is a separate root (`Village`), so another mountain can take its place.
- The Village Run goes from the gate towards +Z: about 2.4 km long, 790 m drop. Its bends stay within 50 degrees of +Z.
- **Finish village** from hub-local z = 2378: boards, chalets and a snowman crowd round the run-out.

## The mountains

| | Village Run | Ember Bowl |
| --- | --- | --- |
| Look | golden day, village, ice arches | volcano at nightfall: lava, basalt, steam, ash |
| Length, drop | 2.4 km, 790 m | 2.2 km, 620 m |
| Stands at | hub origin | hub origin + (3000, 0, 0), so riders on two mountains never meet |
| Numbers / dress | `tools/village_course.py`, `village_dress.py` | `tools/ember_course.py`, `ember_dress.py` |
| Workshop / prefab | `Workshop.unity`, `Village/VillageRun.prefab` | `WorkshopEmber.unity`, `Ember/EmberBowl.prefab` |
| Race medals | 1:55, 2:15, 2:45 | 1:24, 1:38, 2:05 |

- **Choosing:** the red arrows on the rim of the hut's big table. The mountain on it turns into the next one, and its name rolls over on
  the plate. Both mountains are one mesh that knows both heights (`tools/table_map.py`, shader `Alpspace/TableMap`); the board is
  `tools/hub_table.py`, `HutBuild.Table` puts them into the hut, the `World` graph runs the change (message `Map:show`). A gate leads to
  the chosen one, or to the one where friends are already waiting. Records, cowbells and the leaderboard are kept per mountain (`page/src/slopes.ts`).
- **One mountain in memory at a time.** The hut belongs to the Village Run; for Ember both go, behind the cable car's snowstorm (`APART` in `page/src/travel.ts`).
- **Sky:** one number for every shader, `_AlpMood` (0 day, 1 ember). The `World` graph sets it on the page's message `World:slope`.
- **Set pieces of the Village Run:** `tools/village_sets.py`: old mine (Wolf Cut), viaduct with a train, frozen falls, balloons. What moves does so in
  the vertex shader `Alpspace/Mover`. Cave walls for both mountains: `tools/slope_caves.py`.
- **Red lines on the hut map** come from each mountain's `course.json` (`draw_run` in `tools/table_map.py`): run it again after moving a line.
- **Buildings:** `tools/chalet_build.py` makes five kinds; `barn` roofs are ridden, so their slope must stay as it is.
- Lava is never a punishment: riding on it gives speed and pays as a trick (`lava` in `course.json`).

## Look

Clear winter morning in the high Alps: low warm sun from the front left (Unity direction the light travels:
`(0.55, -0.42, -0.72)`), long blue shadows, rich blue sky, forested snowy mountains with haze in the valleys.
Shapes are bold and slightly exaggerated, like a modern SSX, but surfaces look real: cracked warm-grey cliffs with thick
snow on their ledges, turquoise ice arches growing out of the banks, heavy snowy firs. Mostly snow; ice only in patches.

| Use | Colour |
| --- | --- |
| Snow in sun | `#FFF1DC` |
| Snow in shade | `#7F9BDB` |
| Sky top / horizon | `#0A2A6E` / `#C5BEC6`, warmer towards the sun |
| Timber dark / light | `#4A2A1B` / `#B0713D` |
| Race | `#FF3D2E` red, icon: chequered flag |
| Tricks | `#FFC21A` yellow, icon: star |
| Freeride | `#1FB6FF` blue, icon: mountain |
| Alpspace accent | `#FF4FA0` magenta |

Colour never carries meaning alone: every mode also has its icon and its word.

## Quest 2 budget, whole view

100 draw calls and 200k triangles including avatars, so the hub gets 60k triangles, 12 materials and 25 draw calls, and
the mountain 120k visible triangles. Textures at most 2048, except the one atlas all rock and ice share (4096). All light is baked by Bakery; no realtime lights.
Every 100 m of mountain switches to a light version 260 m away, loses its trees at 1.1 km, and is gone in the haze before
the 1500 m draw limit. Measured with `tools/AlpCost.cs` on 2026-12-25 (what the camera could see, nothing hidden counted off): riding the
Village Run at most 192k triangles and 103 draw calls, Ember 210k and 132 (from its start), the hut at most 183k and 121.
What nobody can see from the hut (119 pieces, found by `tools/AlpSeen.cs`, listed in `Village/unseen.txt`) stands under `AL_OutOfSight`;
the page switches it off up there and on for every ride (`distant` in `page/src/travel.ts`). Run AlpSeen again after changing the mountain.
Slope file 124 MB, hut file 68 MB for both platforms together; each player loads one platform's part (the PC one is the larger). Not yet measured on a headset.

## Two scenes, and what loads when

- `Assets/Scenes/Alpspace.unity` ships: rides, gates, signs, HUD, and the hut's unseen floor and walls (`HubGround`), so
  nobody falls while the hut is loading or gone.
- `Assets/Alpspace/Workshop.unity` never ships. The slope (`Village`) and the hut (`Hub`) stand there to be built and lit,
  and leave it as prefabs: `Village/VillageRun.prefab` and `Hub/Hut.prefab`, each with **BS Baked Lighting** on its root.
- `tools/AlpBundle.cs` makes one `.bee` file of each. The page (`page/src/maps.ts`) loads and removes them, for each player
  alone: the hut on arrival, the slope right after; the hut goes 150 m below the start, where the crest hides it, and comes
  back when the finish is reached or the rider gets off. `Assets/Alpspace/bundles.json` names the files and their host.
- **Host:** the GitHub release [`world-files`](https://github.com/Ladypoly/Alpspace/releases/tag/world-files), public. After
  `AlpBundle.Make`, add the new file before the page goes up: `gh release upload world-files SnippetBundles/<file>.bee`.
  Never remove a file the uploaded page still names. Checked in Play from GitHub on 2026-12-24: hut 6 s, slope 17 s.
- **From hut to slope:** the boards wait just outside the gates. Walking through one seats the player with a blink, and the
  board rolls up to the start line by itself during the countdown (`Hold` in `tools/RideGraph.cs`).

## Light

- Bakery, set up by `tools/AlpLight.cs`; its settings are held by `Assets/Alpspace/Editor/BakerySettingsGuard.cs`.
- `AlpLight.Setup [false]` is the quick draft for testing, `[true]` the high quality, for the final bake only, on the
  creator's word.
- **Signs:** every arch and board is one swept form (`tools/arch_build.py`), never boxes put together. Its faces bring their own lightmap
  sheets, and a section with an arch has a lightmap of its own (`Signs_xx`), or the boards get a pixel or two and turn black.
- **Hut:** `tools/HutBuild.cs`: `Import`, `Place`, then `Bake ["in"|"out", false]`, `Render ["in"|"out"]`, `Baked`, `Light`, `Cube`. The hut is lit
  in two scenes of its own (`BakeIn`, `BakeOut`); `Light` puts the maps on the hut in the workshop, `Cube` takes what metal and glass mirror.
  Lamps come from `hub_lights.json`. Bake the hut first and the slope last: reopening the workshop drops lightmaps set by script.
  `AlpLight.Finish` hands the slope its stored maps out again first, so it can be run alone, without a new bake.
- **Things to play with in the hut** (jukebox, curling table, sticks, mugs, bell, gong, fire, podium names and confetti) stand in the game scene, not in
  the hut's bundle: shapes `tools/hub_play.py`, scene and graphs `tools/HutPlay.cs` (`sh tools/hutplay.sh`, then `RideBuild.HutPlay` from
  `output/HutPlayAll.cs`; `RideBuild.All` does not touch them), sounds `tools/make_hut_sounds.py`, page `jukebox`, `curlplay`, `toys`, `podium`.
  Songs: one line each in `page/src/songs.ts`. Loose parts in the hut: `tools/hub_float.py` measures what touches nothing.
- Textures hold colour only. The second UV set of every mesh is its lightmap. Distant versions carry the same light in their
  vertex colours (`AlpLight.Finish`).

## Modes

- **Race:** countdown, gates, clock, three pace riders (bronze, silver, gold). Tricks fill the boost meter.
- **Tricks:** one run for points. Combos multiply; repeating a trick pays less. Medals by score.
- **Freeride:** no clock. Cowbells to find, lines to explore, everything still counts towards unlocks.

## Six players

- Whoever picks the same mode within a gathering of 15 s rides one heat of up to six (`page/src/heat.ts`): one shared start, live places while
  riding, one result board. Tricks mode ranks the heat by points. Whoever quits or drops out never holds the others up.
- `page/src/coach.ts` teaches one skill at a time at the moment it can be tried, and never again once it was done.
- Tested with six simulated players (`page/test/group.test.ts`, `Evening` runs in Play); not yet with real ones.

## Tricks

Spins, flips, grabs, rails and manuals. A clean landing adds to the combo and pays boost. A combo banks when its time runs out,
or at once at x10; a crash loses the multiplier and keeps the plain points. A full meter opens **special moves**, which
unlock one after another by career points. The numbers live in `page/src/tricks.ts`; the pace riders in
`tools/RideBuild.cs` must keep the same three race times.

## Riding

- First person, seated on the board (SDK seat on a physics body), driven by one Script Machine per ride
  (`tools/RideGraph.cs`). The page only sends intents and keeps score.
- **The physics body never turns.** The rider's own body is locked to it and their arms hang on springs, so every turn of it
  shakes the arms. Only the picture turns (`Rig`, `A`, `B`), written once a drawn frame in Update. `AL_Twin0..7` carries no
  player and sends that turn to everyone else. The ride is flown back on track, never teleported.
- **Jump:** tap A for a small jump, hold A and let go for a strong one (full after 0.6 s). A bump never fires it.
- **Lean to steer** is off by default (menu switch). The head is read in LateUpdate; any earlier it is off by half a metre.
- **Walls:** brushing along one costs a little speed and is no crash; only going straight into one is. A rider who stalls falls back to the
  slope's fall line, and one who is stuck for half a second is pushed off sideways.
- The snow is felt by four rays and soft legs, never by one triangle's tilt.
- **Grip** held in the air lets the rider flip and roll freely; gravity turns with the board, so the app tilts the view (its
  Gravity Tilting comfort setting still decides). Without grip the view stays level.
- **Snow deformation:** every ride lays its own groove, snow bank, thrown snow and powder cloud, worked out on each player's screen from
  where the board is, so nothing extra is sent. The groove is a hair-thin trail that `AlpTrack.shader` lays out flat with
  `Tilt.png` (which way the snow faces; `RideBuild.All` makes it from the placed slope, so run it after every new slope).
  A trail can't be broken, so during a jump it runs 150 m under the mountain (`Line` in the ride graph): nothing shows in the air.
- **Thrown snow** is one mesh per rider (`Ride/Wing.asset`, 320 triangles). `AlpWing.shader` flies the lumps and puffs; the graph only
  sets how much goes left and right, through the object's scale, from the turn, the ploughing and the last landing.
- While riding, the player's own body stops touching the snow (`Physics.IgnoreLayerCollision` on layers 23 and 24). The slope lies on layer 14,
  which the app does not count as ground: over ground it keeps lifting the seated body while its fall goes on gathering speed, and the
  first long jump then ended in a false crash.

## Testing

- Play mode uses its own page port, 42168, so it can run beside another open project.
- Before Play: `AlpStage.Only` (from `output/RideAll.cs`) opens the game scene alone, and `python tools/bundle_server.py`
  hands out the slope and hut files from `SnippetBundles/`. Without it nothing loads: the app needs a host that answers
  byte-range requests, which Unity's own page server does not.
- `tools/RockBacks.cs` lists every spot along the run where the open inside of a rock shows.
- `tools/AlpPlay.cs` rides the whole course through the real page with keys only: `Click AL_Mode0..2`, then `Pilot`.
  Its log is `output/ride/pilot.log`.
- `tools/AlpShake.cs` measures what shakes in view while a ride runs: `AlpShake.Watch [40, 72, "output/ride/shake.txt"]`.
  On 2026-12-24, a clean run: board median 0.2 cm a frame, arms 0.4 cm on snow (they lean with the board, smoothly).
- `tools/AlpTracks.cs` lays tracks along recorded test rides in the editor and takes pictures of them.
- `tools/AlpCheck.cs` runs the SDK checklist, `tools/AlpCost.cs` counts what a headset would draw.

## Rebuilding

0. A fresh clone has no baked light (`Assets/Alpspace/Village/Light/` stays out of git): do step 2 first. Rock and ice: `tools/crag_sculpt.py <piece>` for each piece, then `tools/crag_bake.py` in Blender. Pictures:
   `tools/village_trim.py`, `tools/snow_crumbs.py`. Only needed when those change.
1. In Blender 5.2: `tools/slope_build.py -- village|ember` (4 minutes; `--quick` for a look), then `tools/slope_far.py -- Village|Ember` on
   `output/<id>/<id>.blend` (light distant versions), and for the Village `tools/hub_join.py` (fades the hut's snow into the slope's).
   In Unity choose the mountain first, `AlpSlope.Use ["village"|"ember"]`, then from `output/LightAll.cs`: `AlpBuild.Import`, `AlpBuild.Place`.
2. Light, from `output/LightAll.cs` (`sh tools/light.sh`), with the workshop open: `AlpLight.Setup [false]`, `AlpLight.Bake`,
   wait until `AlpLight.State` is no longer busy, `AlpLight.Finish`, then `AlpBundle.Make ["slope"]`, or `["ember"]` (watch
   `output/bundle_state.txt`). After a change of shape run `AlpSeen.Run` between the two (needs `AlpStage.Both`), then `AlpStage.Shop` and
   `AlpLight.Finish` once more: it lists what the hut can't see, and a stale list leaves holes in the view from the terrace.
3. `RideTest.Run ["low", 200, false, "output/ride_mid.csv"]` (Ember: `["mid", 240, false, "output/ride_ember.csv"]`), and `RideMany.Go ["hands,wild1,wild2"]`
   for riders who do nothing or anything, and `new1` to `new8` for beginners (know the way, but late, oversteering, jumping at random).
   `pro1` to `pro8` know the best line and drift up to 7 m off it. `output/way_<name>.json` gives any rider a line of its own.
   State on 2026-12-25, rescues: Village none for eight beginners and eight good riders, 3 for the rest (all `wild1`, `wild2`); Ember none for
   the beginners and for `hands` (nothing solid stands in the bottom of a gully any more: the snow leads riders there), 1 for `wild4`. Village times: good riders 117 s, beginners 169 s on average.
   Then `RideBuild.All [false]` from `output/RideAll.cs`. For a change to the riding alone, `RideBuild.Graphs` is enough.
4. The hut: see Light, then `AlpBundle.Make ["hut"]` (it calls `HutBuild.Light` itself). `npm run build` in `page/` for the page.

## Files

| Path | Owner |
| --- | --- |
| `Assets/Alpspace/Hub/`, `tools/hub_*.py`, `output/hub/` | hub builder |
| everything else | main session |
