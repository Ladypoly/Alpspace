# Hut plan: real-looking, polished, full of things to touch

Brief for the hut subagent. Status: started 2026-12-24, on the creator's go. Read `AGENTS.md`, `RULES.md` and `ALPSPACE.md` first.

## Goal

The hut reads as a real, lived-in alpine lodge on a clear winter morning: cold blue light through the glass, warm lamps and
fire inside. Within one minute a new player has picked up, thrown or rung something. It holds the frame rate on a Quest 2.

## What is wrong today (pictures `output/hub/now.jpg`, 2026-12-24)

- One flat orange light everywhere: no cool daylight, no dark corners, weak shadows under furniture.
- Nothing shines. Floor, bar top, bottles and copper hood all look like matte paint.
- Straight, clean edges and evenly tiled wood; cushions, blankets and hide are flat shapes.
- The middle of the room is empty; the bar and shelves repeat the same few bottles and mugs.
- The table model shows a green meadow, not our mountain. The mode gates look like plastic toys.
- Only the gear wall and the mode pads react to a player.

## Keep

Room size, door, spawn, the sockets in `Assets/Alpspace/Hub/hub_layout.json` (names, meaning and positions), walkable floor
heights, and the colours and icons of the three modes. The page and the ride depend on them.

## Budget

| | Today | Allowed |
| --- | --- | --- |
| Hut itself, any one view | about 45k triangles, 11 draw calls | 75k triangles, 30 draw calls, toys included |
| Whole view from the hut | up to 204k, 136 draw calls | 200k, 100 draw calls |
| Hut textures | 6 at 2048 | 8 at 2048, ASTC, at most 30 MB in memory |
| Synced things to grab | 0 | 16 in the scene, spawned copies capped and cleaned up |

The mountain seen from the hut costs 87k triangles and 42 draw calls. The **main session** makes a light version for this view;
without it the hut budget does not fit. No realtime lights, no shadow maps, no mirrors, no second camera.

## Part A: look

1. **Light.** Baked in Unity with **Bakery** (see "Light and loading"), from two clear sources: low morning sun and blue sky
   through the front glass, and warm lamps and fire. Real bounce light, contact shadows under everything, a visible sun patch on the floor. Dark enough in the roof
   that the lamps count.
2. **Shine.** Extend the `Alpspace/Baked` shader: one small blurred cube picture of the finished room, box-corrected, plus a
   roughness value per surface (floor varnish, bar top, glass, copper, glazed mugs, ice). Highlights move with the head, which
   is what sells it in VR. One texture read more, only on materials that shine.
3. **Surface.** Hand-hewn beams with worn edges, splits, end grain and knots; floorboards of different width, slight gaps, a worn
   path from door to bar; stone with real depth; one shared close-up wood and cloth detail so nothing is blurry at 40 cm.
4. **Soft things.** Real folds: cushions with dents, knitted blankets, a sheepskin with fur cards, curtains, coats on hooks.
5. **Fire.** Layered moving flames, glowing logs and embers, sparks, heat glow on the hood and stones, all in shaders.
6. **Air.** Dust in the sun beams, steam from the cocoa machine, frost in the window corners, snow blown in at the door.
7. **Life.** Wet boot prints, skis drying by the door, gloves on the rail, a half-eaten pretzel, trail maps, stickers, team photos
   (generated faces are avoided: riders in helmets and goggles). No two shelves the same.
8. **Outside.** Mode gates rebuilt from timber, steel truss and printed cloth, same colours and icons. Deep snow on the roof with
   icicles, packed snow and tracks on the terrace.

## Part B: things to play with

Build in this order. Each one works seated, with one hand, on desktop and in VR, has a sound, and every player sees the same.

| # | Thing | What it does |
| --- | --- | --- |
| 1 | **Living mountain table** | The real slope as a model, with a small light for every rider moving down it live, and their name |
| 2 | **Snowballs** | Grab from a snow trough on the terrace and throw. They burst, leave a white splat, ring the gong, knock cans over |
| 3 | **Cocoa bar** | Take a mug, hold it under the machine, it fills and steams; drop in a marshmallow, drink with a tilt |
| 4 | **Campfire** | Toast a marshmallow on a stick: white, golden, burning. Throw a log in: sparks and a flare |
| 5 | **Jukebox** | Big buttons: next song, louder, quieter. Everyone hears the same song |
| 6 | **Bar curling** | Slide small stones down the long table to the target; it counts and resets by itself |
| 7 | **Summit bell** | Pull the rope: everyone hears it, snow falls off the roof edge |
| 8 | **Trophy shelf** | Your own medals stand there; empty places show what is missing |

Small extras, only when the eight work and budget is left: husky asleep by the fire that wags when petted, snow globe to shake,
cuckoo clock with the real time, swinging lamps, seats on the sofa, bar stools and terrace, a photo wall with a helmet cut-out.

Not in this round: hot tub, playable cable car, second room.

## Light and loading

The creator's rules: light is baked in Unity with Bakery, and the hut is fully unloaded while a player is on a slope.

- **No light in textures.** Colour pictures hold surface colour only (light dirt and crevice shade are fine). Every mesh has UV0 for
  colour and a second UV set for the lightmap: no overlaps, nothing outside 0 to 1, at least 4 texels between islands at 2048.
- **Shaders** multiply colour by the lightmap (`LIGHTMAP_ON`, `unity_Lightmap`, second UV). The main session puts one shared
  function for it in `Alp.hlsl`: `half3 AlpBakedLight(float2 lightmapUV)`. No directional, SH or shadow-mask modes.
- **Lamps** are listed in a data file, `hub_lights.json`: kind, place, colour, strength, size, reach. The main session turns them into
  Bakery lights and runs the bake, once per finished batch. Cycles is only for quick previews of that same list.
- **The hut is one prefab** with the SDK's Baked Lighting component on its root, shipped as its own bundle, loaded when a player
  comes to the hut and removed when the ride starts. Nothing outside it may point into it.
- **Toys live inside that prefab.** `hut.ts` has one entry that finds them after each load and returns one function that stops every
  timer and listener before an unload. Shared state (scores, song) lives in the page and survives the unload.

## How

- **Skills to open first:** light-a-world, use-the-blender-pipeline, place-furniture-and-props, generate-geometry,
  optimize-meshes-and-materials, make-grabbables-and-seats, build-game-props-and-effects, author-creator-graphs,
  share-state-and-sessions, make-sounds, write-the-page-script, design-for-comfort-and-access. Look for a kit feature before
  writing one.
- **Physics, throwing, fire and motion** are Visual Scripting graphs with allowed nodes or shaders. **Shared state** (song, mug
  fill, curling score, table lights, own medals) is the page. No custom C# at runtime.
- **Assets:** made in Blender by script, CC0 textures already in `output/tex`, pictures with `tools/art_generate.sh` (Z-Image
  Turbo). No new download without the creator's yes. Record everything in `ASSET_CREDITS.md`.
- **Sounds and songs** are made by our own scripts; no licensed music.

## Who owns what

| Hut subagent | Main session |
| --- | --- |
| contents of `Assets/Alpspace/Hub/`, `tools/hub_*.py`, `output/hub/` | slope, riding, `Assets/Alpspace/Shaders/Alp.hlsl`, `tools/HubBuild.cs`, Bakery |
| new `Assets/Alpspace/Shaders/AlpHut*.shader` | existing shaders |
| new `page/src/hut.ts` and `page/test/hut.test.ts` | the call to it in `page/src/main.ts` |
| new `tools/HutToys.cs` (places toys and their graphs under `Hub/Toys`) | the scene file, Play mode, commits, uploads |

The subagent never uses the Unity editor, bakes, commits or uploads, and writes nothing under `Assets/` itself: an import during a
Bakery bake breaks it. It puts finished files in `output/hub/deliver/`, laid out as they belong under `Assets/`, with a short
`README.md`. The main session copies them in, bakes, places, tests and commits.

## Steps and proof

1. **One finished corner** (fireplace with sofa, floor and one window) in the new light and shine. Cycles previews from sitting
   and standing height beside today's, plus the files for a real Bakery bake. Stop: the creator says yes or what to change.
2. **Whole hut and terrace** in that quality. Four fixed views as in `output/hub/now.jpg`, plus four close-ups at 40 cm.
3. **Toys 1 to 4**, then **5 to 8**. For each: one picture, the page tests, the allowed-node check.
4. **Hand-over:** `AlpCheck` 0 forbidden nodes, `AlpCost` inside the budget, collision walk with `tools/hub_check.py`, page types
   and tests pass, credits written.
5. **Main session:** place, Play test, two players with `test-multiplayer-locally`, then a Quest 2 before any release.

## Done when

- The four views stand up beside photos of a real lodge: light has direction, wood shines where it is worn, no blurry or empty spot.
- All eight things work for two players at once and put themselves back when left alone.
- Budget table holds, and a Quest 2 keeps its frame rate in the hut's heaviest view.
