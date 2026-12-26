// What the controls are called on this player's device, and the tips that name them.
export interface Words { stick: string; jump: string; boost: string; grip: string; leave: string }
export const CONTROLLER: Words = { stick: "Stick", jump: "A", boost: "Trigger", grip: "Grip", leave: "B" };
export const KEYS: Words = { stick: "Arrow keys", jump: "Enter", boost: "F", grip: "G", leave: "Backspace" };

export const hints = (w: Words) => [
    [`${w.stick}: turn, tuck and brake`, `Tap ${w.jump}: small jump    Hold ${w.jump}, let go: big jump`],
    [`In the air: ${w.stick.toLowerCase()} sideways to spin`, `Hold ${w.grip} as well: flips and rolls`],
    [`Let go of the ${w.stick.toLowerCase()} and you land straight`, `${w.grip} alone grabs the board`],
    [`Tricks fill your boost. ${w.boost} burns it`, `Full boost: ${w.grip} + ${w.boost} in the air = special`],
    [`In the air tap ${w.boost}: the board flies off and comes back`, `${w.stick} and ${w.grip} pick which of eight ways`],
    ...(w === CONTROLLER ? [["Your arms can steer and jump", "Radial menu: Stick, lean or arms"], ["In the air your arms make tricks", "Eagle, disco, penguin, or flap like a chicken"]] : []),
] as const;
export const tips = (w: Words) => [
    `Hold ${w.jump}, let go: the longer, the higher`, `In the air the ${w.stick.toLowerCase()} spins you`, `Hold ${w.grip} and push the ${w.stick.toLowerCase()} for flips and rolls`,
    `Let go of the ${w.stick.toLowerCase()} and you land straight`, `${w.grip} alone grabs the board`, `Tricks fill your boost. ${w.boost} burns it`,
    `Full boost: ${w.grip} and ${w.boost} in the air`, `Hold ${w.leave} to start a run over`, `Pizza Toss: ${w.boost} in the air, ${w.stick.toLowerCase()} sideways`, `Helicopter: hold ${w.grip}, tap ${w.boost} in the air`, "Up to six friends race each other", "Behind the others your boost fills faster",
    "Cowbells hide all over the mountain", "Walk out of the hut past the gates: a free ride 4 km down to a lake", "Sitting down or one-handed, everything works",
];
