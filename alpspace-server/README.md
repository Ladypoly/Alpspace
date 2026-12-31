# Alpspace save server

Keeps every player's progress (finds, medals, best runs) with their SideQuest account, so it follows them to every headset.
It is built on the AltspaceVR-Kit world server; the page talks to it through `page/src/account.ts`.

- **Who is who:** the server checks the SideQuest sign-in token the app gives the page. Guests and Play mode have none; their progress stays on the device.
- **Nothing gets lost:** a save only ever adds. The page reads before it writes, and keeps a copy of each of the last seven days.
- **Data:** in the folder `data/`. Never delete it, never restore an old version of the app over it.

## Run it

Node 22.18 or newer. Settings (environment):

| Name | Value |
|---|---|
| `WORLD_ID` | `7423` |
| `WORLD_ORIGIN` | `https://e11d8d.worldspace.host` |
| `DATA_DIR` | `data` |
| `HOST` | `0.0.0.0` |
| `TRUST_PROXY` | `1` behind one proxy (Bonto) |

`npm ci`, `npm test`, `npm run build`, then `node dist/server.js`.

## Put a new version online

Build, then replace `server.js` in the Bonto app `alpspace-saves` with `dist/server.js`. The app restarts by itself; `data/` stays as it is.
