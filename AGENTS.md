# Alpspace

> A snowboard, ski and sled game for Altspace, built with AltspaceVR-Kit: a Unity project plus a page script.

Read `.agents/altspacevr-kit/RULES.md` first: the kit's rules for every world and its skill index. This file adds only
what this world needs.

## This world

- **Quality bar:** runs smoothly on Quest 2 and still looks spectacular. Neither is traded for the other. Get the look
  from baked light, shaders and staging, and measure on a Quest 2 after every big visual step.
- **Play:** easy to pick up in 2D and in VR, with VR controls of its own. Huge jumps, tricks, rails, dynamic snow.
- **Access:** everything works seated and one-handed. The view stays level by default.
- **Maps:** our own original mountains. A shared ski hut is the lobby; mountains load on demand, one at a time.
- **Modes:** free ride and defined tracks on every mountain.
- Idle movement and reactions run in the vertex shader wherever possible.

## Working here

- Use the `unity-alpspace` MCP server for this editor. Check that `editor_status` reports this project before changing
  anything; other Unity projects are often open on the same PC.
- One world per project: every scene shares `Assets/WebRoot/index.html`.
- `Assets/WebRoot/script.js` is built from `page/src`. Never edit it by hand; run `npm run build` in `page/`.
- After a fresh clone run `npm ci` and `npm run skills:sync` in `page/`.

## Third-party assets

This repository is public. Files in `Assets/ThirdParty/` stay out of git, only their `.meta` files are tracked. Record
name, author, URL and licence of each in `ASSET_CREDITS.md`. CC0 first, then CC BY; nothing non-commercial or unclear.
