# Slope drafts: five new mountains, second round

Still drafts: Blender pictures and course files, nothing in Unity. The names link to sheets with pictures, map and height
profile; "before" shows the first round beside this one.

| Build order | Slope | Difficulty | Length, drop | Medals: gold, silver, bronze | Longest jump |
| --- | --- | --- | --- | --- | --- |
| 1 | [Ember Bowl](output/slopes/ember_bowl_sheet.jpg) ([before](output/slopes/ember_bowl_before_after.jpg)) | Medium | 2.17 km, 614 m | 110, 130, 160 s | 5.9 s |
| 2 | [Lantern Woods](output/slopes/lantern_woods_sheet.jpg) ([before](output/slopes/lantern_woods_before_after.jpg)) | Gentle | 1.81 km, 487 m | 105, 120, 150 s | 5.2 s |
| 3 | [The Spillway](output/slopes/the_spillway_sheet.jpg) ([before](output/slopes/the_spillway_before_after.jpg)) | Hard | 2.15 km, 743 m | 95, 115, 140 s | 5.4 s |
| 4 | [Blue Hollow](output/slopes/blue_hollow_sheet.jpg) ([before](output/slopes/blue_hollow_before_after.jpg)) | Medium to hard | 2.25 km, 705 m | 110, 130, 155 s | 5.2 s |
| 5 | [Cloudbreak Ridge](output/slopes/cloudbreak_ridge_sheet.jpg) ([before](output/slopes/cloudbreak_ridge_before_after.jpg)) | Extreme | 2.33 km, 780 m | 110, 125, 155 s | 5.6 s |

All times come from a test rider in Python, not from the game. The medals stand in the same proportion to that rider's
time as the Village Run's 115, 135 and 165 s do. Correct them after the first real rides.

**Why this order.** Ember Bowl is furthest from the Village Run in look, and its big moment comes after 10 seconds.
Lantern Woods gives beginners a home. The Spillway has the most rails but needs many hard-edged models. Blue Hollow needs
caves, which a height map cannot hold. Cloudbreak Ridge should wait until players know the game.

## What the review found, and what changed

I rode each first draft at eye height, one picture every 3.5 seconds.

| Slope | Weak in round one | Now |
| --- | --- | --- |
| All | Smooth blank snow, thin gates, a jump was only a pink line, empty last 5 to 8 s | Groomed ridges and ski tracks, the Village Run's rocks and firs, one-piece arches, flags at every big lip, bends and lights before the finish |
| Ember Bowl | Grey snow, lava gone after half the way | Brighter snow, lava falls on the crater walls, lava to the lower slope, warm night sky |
| Lantern Woods | All one blue, flat empty lake, high routes too slow | Lanterns on every bend, a pink dusk sky, wide trunk with roots and lights, routes 2.4 s apart |
| The Spillway | Dam looked like a snow slope, pipe riders slipped under the pipe, bare harbour | Concrete side walls, crest bridge with two gate houses, a pipe that is really ridden, lattice pylons |
| Blue Hollow | White on white outside the caves | Blue ice walls, rough shining cave ice, icicles, dark rocks |
| Cloudbreak Ridge | The Blade was a flat field, clouds and snow the same colour, grey valley | A narrow crest with falling sides and rock teeth, pink cloud sea, sun in the valley under the clouds |

Arches and gates come from `tools/arch_build.py`, the Village Run's own generator. The route signs are one turned form
with a raised rim and a snow cap. Each route keeps its colour and shape: yellow disc, blue diamond, red square.

## Big jumps for everybody

Every slope has two or three **throwing lips**. They throw a rider who presses nothing, and a held jump gives clearly more.
Only the snow is shaped; the ride is unchanged.

| Slope | Throwing lips at z | No button | Tuck only | Tuck, boost and held jump |
| --- | --- | --- | --- | --- |
| Ember Bowl | 730, 1716 | 2.2 to 2.8 s | 2.4 to 3.3 s | 4.4 to 5.9 s |
| Lantern Woods | 142, 1512 | 2.0 to 2.9 s | 2.8 to 3.3 s | 4.8 to 5.2 s |
| The Spillway | 146, 764, 1830 | 2.1 to 3.0 s | 2.5 to 3.5 s | 3.9 to 5.4 s |
| Blue Hollow | 132, 1976 | 1.9 to 2.7 s | 2.9 to 3.1 s | 4.9 to 5.2 s |
| Cloudbreak Ridge | 592, 1880 | 1.9 to 2.8 s | 2.3 to 3.3 s | 4.3 to 5.6 s |

z is the distance down the mountain in metres. All other lips roll softly without a button.

## The five slopes

On all five: the start, hut and cable car stay as they are. Race gates stand only where the routes meet. Tricks mode scores
the rails and big jumps. Freeride has 8 or 9 cowbells, each off the fastest line. Heights of side routes are against the
middle floor.

### 1. Ember Bowl

*Drop into a glowing crater, leave it by one of three breaches, and race the lava down.* **Big picture:** the rim after
10 s, with all three ways out in view.

| z | Section | What happens |
| --- | --- | --- |
| 20–340 | The Rim, The Bowl | Steep drop into a floor 170 m wide, soft kicker at 250 |
| 340–560 | Three Breaches | **Vent slot** (left, −4 m), **Tooth** (middle, +6 m, ramp over the ring), **lava tube** (right, −9 m, cave) |
| 560–840 | Black Steps | Staggered ledges, fallen lift cable, **throwing lip** at 730 |
| 840–1284 | Lava River | **West wall** (+3 m), **crust island** with its rail between two streams, **ember run** (−5 m, banked) |
| 1284–1640 | Ash Dunes | Rollers, half-pipe gully, fumarole terrace |
| 1640–1930 | Geyser Gap | **Throwing lip** between two geysers |
| 1930–2320 | Hot Springs | Last kicker, steaming pools, finish at 2200 |

- **Rails:** lift cable 118 m, crust rail 200 m, steam pipe 215 m, spa rail 85 m.
- **Moves in shaders:** lava flow and pulse, steam, ash flakes, flicker. Keep the steam thin and off the riding line.
- **New to make:** dark basalt rock, lava strip, cones, tube interior, lift pylons.

### 2. Lantern Woods

*Lanterns lead you through a silent giant forest, and through the heart of a fallen giant.* **Big picture:** the root
crown of the fallen tree, lights shining inside.

| z | Section | What happens |
| --- | --- | --- |
| 20–200 | First Light | Easy opening, **throwing lip** at 142 |
| 200–548 | Lantern Fork | **Fox gully** (−8 m), **lantern lane** with rope rail, **owl bank** (+3 m, two small jumps) |
| 548–790 | Fallen Giant | **Through** the trunk, **over** it by the root ramp, or **past** it on the meadow (−6 m) |
| 790–1010 | Frozen Lake | Ice in the middle, shore path (+3 m), pier rail |
| 1010–1405 | Treehouses | **Brook** (−6 m), **tree-house bridges**, **terraces** |
| 1405–1640 | Comet Jump | **Throwing lip** at 1512, wide and safe |
| 1640–1960 | Long Glade | Bending run through lights, garland rail, finish at 1840 |

- **Rails:** ropes 163 and 178 m, pier 89 m, garland 116 m, two logs.
- **Moves in shaders:** falling snow, swaying lanterns and tips of the firs, fireflies.
- **New to make:** giant trunks, hollow fallen tree with roots, lanterns, tree houses, bridges, pier.

### 3. The Spillway

*Plunge down the face of an old dam and fly off the lip at its foot.* **Big picture:** the gate houses on the crest,
then the wall below you.

| z | Section | What happens |
| --- | --- | --- |
| 20–290 | Forest Road | Fast start, **throwing lip** at 146 |
| 290–480 | The Reservoir | Frozen lake, two rails, three gates in the crest bridge |
| 480–760 | The Wall | **Face**, **chute** (left, −6 m, banked), **pipe** (right, on its back) |
| 760–950 | Powerhouse Leap | **Throwing lip** at 764, steep landing |
| 950–1264 | Switchyard | Three rails and two girders under the pylons, kickers on both sides |
| 1264–1690 | The Gorge | **Low road** (−8 m), **cable and broken bridge**, **old road** (+12 m, through a rock tunnel) |
| 1690–1990 | Three Weirs | Two smaller steps and a **throwing lip** at 1830 |
| 1990–2260 | The Quay | S-bend to the harbour, quay rail, finish at 2180 |

- **Rails:** nine, the longest is the gorge cable with 308 m.
- **Moves in shaders:** crane hook, humming wires, snow blowing off the crest.
- **New to make:** dam walls and concrete, gate houses, crane, pipe, pylons, bridge, powerhouse.

### 4. Blue Hollow

*From bright noon into the blue heart of a glacier, and out again with a leap.* **Big picture:** the last cave's mouth,
from blue dusk into full sun.

| z | Section | What happens |
| --- | --- | --- |
| 20–270 | Bright Field | Open snow, **throwing lip** at 132 |
| 270–600 | The Cracks | **Left crevasse** (−10 m), **plateau** with rope rail, **right crevasse** (−8 m) |
| 600–944 | Blue Hall | Jump into a wide ice hall: **river** of ice, **ledge** (+11 m), rail between them |
| 944–1262 | The Sieve | Rock towers to weave through, three staggered jumps |
| 1262–1646 | Whale's Throat | **Low tunnel** (−9 m), **ice rib** in the open, **high gallery** (+9 m) |
| 1646–1900 | Icefall | Two big steps, icefall rail |
| 1900–2360 | Sunlight | Last cave, **throwing lip** at 1976, bending run-out, finish at 2280 |

- **Rails:** crack rope 178 m, hall rail 173 m, sieve rope 191 m, icefall rail 110 m.
- **Moves in shaders:** light shafts, ripples on the ice, drips, glitter. Baked light and a fake reflection, no
  see-through ice.
- **New to make:** cave shells in three sizes, icicles. The ice pieces exist.

### 5. Cloudbreak Ridge

*Ride a knife-edge above a sea of clouds, then jump through it.* **Big picture:** the Blade in the first sun with cloud on
both sides.

| z | Section | What happens |
| --- | --- | --- |
| 20–180 | Summit | Short steep start, first jump |
| 180–590 | The Blade | **The edge** (16 m wide, cable on top), **sunny bench** (left, −20 m), **shade** (right, −26 m, icy) |
| 590–1050 | The Needles | **Throwing lip** at 592, then **under the arch**, **between the needles**, or along the **spire ledge** (+11 m) |
| 1050–1440 | Avalanche Bowl | Wide open face, four staggered steps |
| 1440–1800 | The Cornice | **Rim** (+13 m), **fence rail**, **lee gully** (−6 m) |
| 1800–2160 | Cloud Leap | **Throwing lip** at 1880; the clouds open over the landing |
| 2160–2440 | Valley | Long bend in the sun, hut rail, finish at 2360 |

- **Rails:** summit cable 312 m, needle rope 175 m, fence 181 m, hut rail 104 m.
- **Moves in shaders:** drifting clouds, snow blown off the ridge. The cloud sheet must be solid, soft only at the hole.
- **New to make:** needle rocks, cloud sheet, cornice edge. Height may be uncomfortable for some; the bench avoids most of it.

## Checks

Three routes per slope, four riding styles, three lines each, plus six riders side by side on every route and 300 riders
per slope put down at random. The forces are those of `tools/RideGraph.cs`.

| Check | Result |
| --- | --- |
| Every route can be ridden to the end | Passes on all five |
| Time between routes, no boost | 1.2 to 4.5 s. Largest: Ember Bowl, 4.5 s for a rider who presses nothing |
| Every branch in view 2.5 s before its fork | Passes. Tightest: Blue Hall, 2.5 s |
| Six side by side, 11 m wide | Passes: nobody hits a wall, stops or is pushed off a deck or landing |
| Rails | All can be reached and left. Hardest: quay rail and second girder, 6 of 33 tries; the worst was 3 |
| Permanent boost, which players cannot have | Every run still finishes; no landing above 44 m/s |
| Hidden landings | Each has two tall lights and flags that show above the lip |
| Longest quiet stretch | 14 to 20 s for the boosted rider. My aim was 15 s; Lantern Woods, Blue Hollow and Cloudbreak miss it |

**Exceptions**

1. **Ember Bowl, Tooth:** the boosted rider lands at 28.3 m/s into the snow after the jump at z 946; the limit is 28.
2. **Ember Bowl:** 1 of 1,500 random riders over all slopes needs carrying (3 before), on the face between two breaches at
   z 396. The page puts such riders back on the line after 5 s.
3. **Cloudbreak Ridge, the edge:** a boosted rider 3.5 m off the line with a held jump at z 588 flies 5.1 s and lands at
   43 m/s. The usual line lands at 22.

**Two rules I loosened, please judge them.** The landing limits are now 17 m/s without boost and 28 with it; round one had
12 to 16. Bigger throws need it, and the Village Run's own hardest landings are 28 to 44 in the same test. The 4.5 s between
routes holds without boost only (your aim was under 4 s). With earned boost the routes end up to 13 s apart, on Lantern Woods and
Cloudbreak Ridge, because the harder routes give more jumps and so more boost.

**Cost on Quest 2**

| | Village Run | Five drafts |
| --- | --- | --- |
| Near pieces of mountain in view, average | 3.0 | 3.1 to 3.3 |
| Far pieces in view, average | 1.1 | 1.0 to 1.1, Blue Hollow 1.3 |
| Most pieces at once | 19 | 18 |
| Rock triangles in the densest 100 m | 8,600 | 7,600 to 10,200 |

Three near and two far pieces come to 62,000 to 74,000 triangles at the worst spot and 42,000 to 50,000 on average, against a
budget of 120,000. That leaves out hut, riders, sky and distant mountain, and the landmarks in it are estimates. Real
numbers need a build and a headset.

**Not checked:** the real game, comfort, other riders in the way, early and half jumps, rides with real players.

## What still bothers me

- The Spillway's snow is one cream tone on the face; it needs light and shade from the bake.
- The cloud sea turns cream far out, and the picture cards of the far mountains show their lower edge.
- Lantern Woods' trunk is very brown inside; cooler light from the exit would help.
- Steep rock walls are painted snow mesh in the drafts. Built slopes need the Village Run's rock pieces there.
- Ember Bowl and Lantern Woods depend on their night and dusk light.

## What the designs rest on

Three routes that keep meeting, falls that lead to a lower route instead of a reset, landings that slope like the flight,
one hidden view per slope that opens at once, and calm after hard parts. Read for this: the SSX 3 guide,
[SSX looked back on](https://www.gameinformer.com/b/features/archive/2012/05/16/afterwords-ssx.aspx),
[FIS on ski cross](https://fis-ski.com/inside-fis/news/2024-25/the-appliance-of-science-to-ski-cross),
[safe jump shapes](https://ar5iv.labs.arxiv.org/html/1611.04448),
[WSL on snow parks](https://wsl.ch/en/news/improving-safety-at-snow-parks),
[SuperTuxKart's track guide](https://supertuxkart.net/Making_Tracks:_Gameplay_Fundamentals),
[racing track design](https://gamedeveloper.com/design/a-rational-approach-to-racing-game-track-design) and
[Meta on comfort](https://developers.meta.com/horizon/design/locomotion-comfort-usability/). Layouts, shapes and names are our own.

## Building one

- `tools/slope_build.py` builds any mountain from a course file and a dress file; Ember Bowl was the first (see ALPSPACE.md, The mountains).
- Caves, bridges, pipes and the trunk need ridden surfaces of their own beside the height map.
- The world allows about 790 m of drop. Cloudbreak Ridge uses 780.
- Nothing was downloaded. Make models and textures with our own scripts first, then CC0, then CC BY.

## Decisions

1. **Which slope first?** I advise Ember Bowl.
2. **May the sky change per slope?** The hut's light is baked for morning; the cable car's snowstorm could hide the change.
   Without it Ember Bowl and Lantern Woods lose most of their look.
3. **Are landings of up to 28 m/s with boost fine?** They match the Village Run. A softer limit means smaller throws.

## Files

`tools/slopes/<slope>.py` holds each course. `python tools/slopes/slopes.py ember_bowl --map` checks one again,
`slope_render.py` makes the pictures in Blender, `slope_sheet.py` the sheets. Pictures and course numbers are in
`output/slopes/`, which git ignores.
