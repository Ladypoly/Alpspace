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

## Look

Late golden hour in the high Alps: low warm sun from the front left (Unity direction the light travels:
`(0.55, -0.42, -0.72)`), long blue-violet shadows, cloud sea in the valleys, first stars and a faint aurora high up.
Shapes are chunky, bold and slightly exaggerated, like a modern SSX: real materials, strong silhouettes, saturated
sign colours. Not low-poly flat shading, not photo scans.

| Use | Colour |
| --- | --- |
| Snow in sun | `#FFF1DC` |
| Snow in shade | `#7F9BDB` |
| Sky top / horizon | `#1B2F6B` / `#FFB27A` |
| Timber dark / light | `#4A2A1B` / `#B0713D` |
| Race | `#FF3D2E` red, icon: chequered flag |
| Tricks | `#FFC21A` yellow, icon: star |
| Freeride | `#1FB6FF` blue, icon: mountain |
| Alpspace accent | `#FF4FA0` magenta |

Colour never carries meaning alone: every mode also has its icon and its word.

## Quest 2 budget, whole view

100 draw calls and 200k triangles including avatars, so the hub gets 60k triangles, 12 materials and 25 draw calls, and
the mountain 120k visible triangles. Textures at most 2048. All light is baked into textures; no realtime lights.
Every 100 m of mountain switches to a light version 260 m away, loses its trees at 1.1 km, and is gone in the haze before
the 1500 m draw limit. Measured with `tools/AlpCost.cs` on 2026-12-24: riding at most 136k triangles and 67 draw calls,
the hut at most 198k and 110. Not yet measured on a headset.

## Modes

- **Race:** countdown, gates, clock, three pace riders (bronze, silver, gold). Tricks fill the boost meter.
- **Tricks:** one run for points. Combos multiply; repeating a trick pays less. Medals by score.
- **Freeride:** no clock. Cowbells to find, lines to explore, everything still counts towards unlocks.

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
- The snow is felt by four rays and soft legs, never by one triangle's tilt.
- While riding, the player's own body stops touching the snow (`Physics.IgnoreLayerCollision` on layer 23).

## Testing

- Play mode uses its own page port, 42168, so it can run beside another open project.
- `tools/AlpPlay.cs` rides the whole course through the real page with keys only: `Click AL_Mode0..2`, then `Pilot`.
  Its log is `output/ride/pilot.log`.
- `tools/AlpShake.cs` measures what shakes in view while a ride runs: `AlpShake.Watch [40, 72, "output/ride/shake.txt"]`.
  Calm on 2026-12-24: arms 0.2 cm a frame, board 0.5 cm on snow.
- `tools/AlpCheck.cs` runs the SDK checklist, `tools/AlpCost.cs` counts what a headset would draw.

## Rebuilding

1. `tools/village_build.py` in Blender 5.2 (4 minutes), then `tools/village_far.py` (light distant versions) and
   `tools/hub_join.py` (fades the hut's snow into the slope's) on `output/village/village.blend`, then `AlpAll.Redo` in Unity.
2. `sh tools/ride.sh`, then `RideBuild.All` from `output/RideAll.cs`. For a change to the riding alone, `RideBuild.Graphs` is enough.
3. `HubBuild.All` from the same file for the hut. `npm run build` in `page/` for the page.

## Files

| Path | Owner |
| --- | --- |
| `Assets/Alpspace/Hub/`, `tools/hub_*.py`, `output/hub/` | hub builder |
| everything else | main session |
