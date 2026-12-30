// What the controls are called on this player's device, and the tips that name them.
export interface Words { stick: string; jump: string; boost: string; grip: string; use: string; leave: string }
export const CONTROLLER: Words = { stick: "Stick", jump: "A", boost: "Trigger", grip: "Grip", use: "B", leave: "B" };
export const KEYS: Words = { stick: "Arrow keys", jump: "Enter", boost: "F", grip: "G", use: "E", leave: "Backspace" };

export const hints = (w: Words) => [
    [`${w.stick}: turn, tuck and brake`, `Tap ${w.jump}: small jump    Hold ${w.jump}, let go: big jump`],
    [`In the air: ${w.stick.toLowerCase()} sideways to spin`, `Hold ${w.grip} as well: flips and rolls`],
    [`Let go of the ${w.stick.toLowerCase()} and you land straight`, `${w.grip} alone grabs the board`],
    [`Tricks fill your boost. ${w.boost} burns it`, `Full boost: ${w.grip} + ${w.boost} in the air = special`],
    [`In the air tap ${w.boost}: the board flies off and comes back`, `${w.stick} and ${w.grip} pick which of eight ways`],
    [`Ride through the glowing rings: snowballs, shield, rocket`, `Tap ${w.use}: throw at whoever is ahead`],
    ...(w === CONTROLLER ? [["Your arms can steer and jump", "Pick it on the board TRICK SCHOOL, beside the gondola"], ["In the air your arms make tricks", "Eagle, disco, penguin, or flap like a chicken"]] : []),
] as const;
export const tips = (w: Words) => [
    `Hold ${w.jump}, let go: the longer, the higher`, `In the air the ${w.stick.toLowerCase()} spins you`, `Hold ${w.grip} and push the ${w.stick.toLowerCase()} for flips and rolls`,
    `Let go of the ${w.stick.toLowerCase()} and you land straight`, `${w.grip} alone grabs the board`, `Tricks fill your boost. ${w.boost} burns it`,
    `Full boost: ${w.grip} and ${w.boost} in the air`, `Hold ${w.leave} to go back to the hut`, `Pizza Toss: ${w.boost} in the air, ${w.stick.toLowerCase()} sideways`, `Helicopter: hold ${w.grip}, tap ${w.boost} in the air`, "Everybody in the gondola races", "Behind the others your boost fills faster",
    `Snowballs: tap ${w.use}, and jump when one comes for you`, "A snowball fight waits on the terrace of the hut", "Cowbells hide all over the mountain", `Rail beside you? Hold ${w.jump}, let go and land on it`, "Roof ridges grind like rails: jump up and land along them", "Lay a board, skis or a sled in the snow and click it: a free ride 4 km down to a lake", "Sitting down or one-handed, everything works",
];
