// What the controls are called on this player's device, and the tips that name them.
export interface Words {
    stick: string; low: string; // its name, and what it is called within a sentence
    way: Record<"up" | "down" | "left" | "right", string>; keys: boolean; // on a keyboard W and S turn over by themselves, without the grip
    jump: string; boost: string; grip: string; use: string; leave: string;
}
/** where to reach for each grab in a headset */
export const RING = { left: "at your left side", up: "in front of you", down: "behind you", right: "at your right side", none: "between your feet" } as const;
export const CONTROLLER: Words = { stick: "Stick", low: "stick", way: { up: "Forward", down: "Back", left: "Left", right: "Right" }, keys: false, jump: "A", boost: "Trigger", grip: "Grip", use: "B", leave: "B" };
export const KEYS: Words = { stick: "WASD", low: "keys", way: { up: "W", down: "S", left: "A", right: "D" }, keys: true, jump: "Space", boost: "Shift", grip: "Left mouse", use: "E", leave: "Backspace" };

export const hints = (w: Words) => [
    [w.keys ? "A and D: turn    W: faster    S: brake" : `${w.stick}: turn, tuck and brake`, `Tap ${w.jump}: small jump    Hold ${w.jump}, let go: big jump`],
    w.keys ? ["In the air: A and D spin, W and S flip", `Hold ${w.grip} as well: A and D roll`] : [`In the air: ${w.low} sideways to spin`, `Hold ${w.grip} as well: flips and rolls`],
    [`Let go of the ${w.low} and you land straight`, w.keys ? `${w.grip} alone grabs the board` : `Hand in a ring + ${w.grip} grabs the board`],
    [`Tricks fill your boost. ${w.boost} burns it`, `Full boost: ${w.grip} + ${w.boost} in the air = special`], ["Three specials in one run", "Boost without end"],
    [`In the air tap ${w.boost}: the board flies off and comes back`, `${w.stick} and ${w.grip} pick which of eight ways`],
    [`Ride through a box with a glowing question mark`, `Tap ${w.use}: use what is in it`],
    ...(!w.keys ? [["Your arms can steer and jump", "Pick it on the board TRICK SCHOOL, beside the gondola"], ["In the air your arms make tricks", "Eagle, disco, penguin, or flap like a chicken"]] : []),
] as const;
export const tips = (w: Words) => [
    `Hold ${w.jump}, let go: the longer, the higher`, ...(w.keys ? ["In the air A and D spin you", "In the air W and S flip you", `Hold ${w.grip} and press A or D: a roll`] : [`In the air the ${w.low} spins you`, `Hold ${w.grip} and push the ${w.low} for flips and rolls`]),
    `Let go of the ${w.low} and you land straight`, w.keys ? `${w.grip} alone grabs the board` : `Hand in a ring + ${w.grip} grabs the board`, `Tricks fill your boost. ${w.boost} burns it`,
    `Full boost: hold ${w.grip}, tap ${w.boost} in the air`, "Three specials in one run: endless boost", `Hold ${w.leave} for 5 seconds to go back to the hut`, `Pizza Toss: ${w.boost} in the air${w.keys ? " with A or D" : `, ${w.low} sideways`}`, `Helicopter: hold ${w.grip}, tap ${w.boost} in the air`, "Everybody in the gondola races", "Behind the others your boost fills faster",
    `Snowballs: tap ${w.use}, and jump when one comes for you`, "A snowball fight waits on the terrace of the hut", "Cowbells hide all over the mountain", `Rail beside you? Hold ${w.jump}, let go and land on it`, "Roof ridges grind like rails: jump up and land along them", "Lay a board, skis or a sled in the snow and click it: a free ride 4 km down to a lake", "Sitting down or one-handed, everything works",
];
