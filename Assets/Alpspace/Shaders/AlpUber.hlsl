// The specials, worked out in the vertex shader: where each point of the board (or the pair of skis) goes, and each point of the prop that belongs to the move. Nothing but one number, how far
// the move is, comes from outside, so everybody's own copy runs it by itself and always ends where it began: at 0 and at 1 the board is just a board under the feet and the prop has no size.
// Space of the board's own mesh: x right, y up, z to the nose, the deck at 0, the rider's hips at .85 over it. A board's own shape does not matter, only where its points are.
// m the move (page/src/tricks.ts), s how far it is, own 1 for the one who rides it, skis 1 for a pair, wind where the ride goes, as seen from the board, in turns.
// down is the way into the snow, square to it, as seen from the board, room how far the snow is that way from the middle of the deck; for the cable (4), which does not need that, how many times as thick it is drawn, so that it does not break into dots far away.
// One source for three readers: the shaders, the picture sheets and the check for clashes. tools/uber_hlsl.py turns it into Python, so: one statement a line, no ?:, no loops, ifs only on m or kind.
#define HIP .85

float3 RotX(float3 p, float a) {
    float c = cos(a);
    float n = sin(a);
    return float3(p.x, p.y * c - p.z * n, p.y * n + p.z * c);
}
float3 RotY(float3 p, float a) {
    float c = cos(a);
    float n = sin(a);
    return float3(p.x * c + p.z * n, p.y, p.z * c - p.x * n);
}
float3 RotZ(float3 p, float a) {
    float c = cos(a);
    float n = sin(a);
    return float3(p.x * c - p.y * n, p.x * n + p.y * c, p.z);
}
float Hold(float s, float a, float b, float c, float d) { // in, there, and out again
    return smoothstep(a, b, s) * (1.0 - smoothstep(c, d, s));
}
float Pop(float s, float a, float b) { // springs out a little too far and settles
    float t = saturate((s - a) / (b - a));
    return 1.0 - exp(t * -6.0) * cos(t * 9.0) - t * .0025 * cos(9.0);
}
float3 Bow(float3 a, float3 b, float3 c, float k) { // from a to c, bent towards b
    return a * ((1.0 - k) * (1.0 - k)) + b * (2.0 * k * (1.0 - k)) + c * (k * k);
}

// --- 7 Alphorn: the plank rolls up into a horn four metres long, from the mouth down over the snow and up again
float HornOpen(float s) {
    return Hold(s, .03, .22, .80, .97);
}
float3 HornLine(float u, float s, float own, float3 down, float room) { // whoever blows it sees it lying lower, so the way ahead stays free
    float far = 4.1 * (.35 + .65 * Pop(s, .10, .40)) * lerp(.5, 1.0, HornOpen(s));
    float t = saturate((u - .62) / .38);
    float toot = Hold(s, .40, .46, .46, .56) + Hold(s, .64, .70, .70, .80);
    float y = 1.36 - (.30 + .10 * own) * far * u + (.62 + .16 * toot) * (1.0 - .55 * own) * far * .38 * t * t * t - .25 * own;
    float z = .24 + .20 * own * (1.0 - u) + far * (.954 * u - .10 * t * t * t);
    float3 at = float3(.03 * sin(s * 40.0) * u * toot, y, z);
    float deep = dot(at, down) + .16 + .50 * smoothstep(.55, 1.0, u) - room;
    return at - down * (.5 * (deep + sqrt(deep * deep + .02))); // where the snow is too near it bends along over it
}
float HornWide(float u, float s, float own) { // two bulges run through it, one a toot
    float one = (u - lerp(-.1, 1.15, saturate((s - .26) / .20))) * 8.0;
    float two = (u - lerp(-.1, 1.15, saturate((s - .50) / .20))) * 8.0;
    float bell = smoothstep(.80, 1.0, u);
    float slim = 1.0 - .64 * own * (1.0 - smoothstep(.0, .35, u)); // thin where it is right before the eyes
    return slim * (.038 + .055 * u + .15 * bell * bell + (.09 + .05 * u) * (1.0 - own * (1.0 - u) * .75) * (exp(one * one * -1.0) + exp(two * two * -1.0)));
}
float3 HornPoint(float2 round, float u, float along, float s, float own, float3 down, float room) {
    float3 at = HornLine(u, s, own, down, room);
    float3 way = normalize(HornLine(u + .01, s, own, down, room) - HornLine(u - .01, s, own, down, room));
    float3 side = float3(1.0, 0.0, 0.0);
    float3 over = normalize(cross(way, side));
    return at + side * round.x + over * round.y + way * along;
}
// --- 4 Cable Car: over the outside up above the head, where it hangs on a rope and carries a seat
float CarUp(float s) {
    return Hold(s, .02, .26, .80, .98);
}
float CarSway(float s, float own) {
    return (.16 - .12 * own) * sin(s * 15.0) * Hold(s, .2, .3, .7, .8);
}
float3 CarHang(float3 p, float s, float own) { // all of it swings about the rope
    float3 q = p - float3(0.0, 2.12, 0.0);
    return RotX(q, CarSway(s, own)) + float3(0.0, 2.12, 0.0);
}

// --- 2 Cowbell Spin: the board is the beam of a bell and swings right round the hips, one and a half times, stands still on its head, falls, and rings
float BellSwing(float s, float own) {
    float run = saturate((s - .14) / .44);
    float fall = saturate((s - .72) / .14);
    float still = saturate((s - .58) * 20.0) * exp(max(s - .58, 0.0) * -26.0) * sin(max(s - .58, 0.0) * 110.0);
    float ring = max(s - .86, 0.0);
    float a = -.6 * Hold(s, .0, .12, .12, .20) + 9.4247780 * run * sqrt(run) + .16 * still + 3.1415927 * fall * fall;
    a = a + .42 * exp(ring * -20.0) * sin(ring * 52.0) * (1.0 - smoothstep(.96, 1.0, s));
    return lerp(a, 1.08 * sin(s * 12.566371) * Hold(s, .0, .15, .85, 1.0), own) * -1.0; // the one who hangs in it sees it swing, not go over the head
}
float3 BellPoint(float3 p, float s, float own) {
    float a = BellSwing(s, own);
    float far = .16 * Hold(s, .06, .16, .90, 1.0) + .16 * saturate(cos(a) * -1.0);
    float3 q = RotY(p, 1.5707963 * own * Hold(s, .02, .12, .86, .98)); // the rider's own hangs across, so that the bell shows on both sides of the beam
    return RotX(q - float3(0.0, HIP + far, 0.0), a) + float3(0.0, HIP, 0.0);
}
// --- 3 Fondue Flip: the board stands between the knees as the handle of a fork and stirs a pot
float ForkIn(float s) {
    return Hold(s, .02, .24, .72, .95);
}
float3 ForkPoint(float3 p, float s, float own, float skis) { // p on the board, the tip of it at the tines
    float w = ForkIn(s);
    float stir = 20.0 * smoothstep(.16, .74, s);
    float tilt = .17 * Hold(s, .18, .30, .60, .72);
    float lift = (.55 - .37 * own) * smoothstep(.64, .78, s); // not before the rider's own eyes
    float size = lerp(1.0, .86 - .22 * own, w);
    float a = 1.5707963 * w;
    float3 q = float3(p.x * lerp(1.0, .42, w), p.y, p.z * size);
    float3 tip = float3(-.08 * (1.0 - skis), .36 + lift * w, .44);
    float3 middle = Bow(float3(0.0, 0.0, 0.0), float3(0.0, -.30, 1.35), tip + float3(0.0, .80 * size, 0.0), w);
    q = RotX(q, a);
    q = RotZ(RotX(q - float3(0.0, .3, 0.0), tilt * cos(stir)), tilt * sin(stir)) + float3(0.0, .3, 0.0);
    return q + middle;
}
// --- 5 Avalanche: the board curls up into a log across the way and rolls under the feet, faster and faster
float LogIn(float s) {
    return Hold(s, .02, .20, .82, .98);
}
float RunTurn(float s) {
    float t = saturate((s - .06) / .86);
    return t * t * (1.6 - .6 * t);
}
float3 LogPoint(float3 p, float s, float w, float skis) {
    float3 q = RotZ(p, -25.132741 * RunTurn(s));
    q.z *= 1.0 - .12 * w;
    q = RotY(q, 1.5707963 * w);
    return q + float3(-.08 * (1.0 - skis) * w, -.10 * w + .03 * w * sin(s * 70.0), 0.0);
}
// --- 6 Edelweiss: petals fan out from the board and turn below the splits
float FlowerOpen(float s) {
    return Pop(s, .10, .40) * (1.0 - smoothstep(.76, .90, s));
}
float3 FlowerPoint(float3 p, float s, float own) {
    float w = Hold(s, .04, .22, .80, .97);
    float r = length(float2(p.x, p.z));
    float3 q = p;
    q.y += w * (.34 * r * r - .10);
    q = RotY(q, -18.849556 * smoothstep(.06, .94, s));
    q = RotX(q, .60 * w * (1.0 - 1.5 * own));
    return q + float3(0.0, .45 * own - .20, 1.35 * own) * w; // the rider's own turns in front of the feet and shows its face
}
// --- 8 Summit Storm: round and round the rider and up, then down in one swoop and under the feet
float StormOut(float s) {
    return Hold(s, .02, .20, .78, .97);
}
float3 StormPoint(float3 p, float s, float own) {
    float w = StormOut(s);
    float a = 18.849556 * smoothstep(.04, .96, s);
    float high = 1.55 * smoothstep(.10, .58, s) * (1.0 - smoothstep(.66, .92, s));
    float3 q = RotZ(p, w * .9);
    q = RotY(q, 1.5707963 * w);
    q += float3(0.0, lerp(high, min(high, .30), own) - .25 * w * (1.0 - w) * 4.0, 1.22 * w);
    return RotY(q, a);
}
float2 Curl(float3 p, float r, float skis) { // a plank, or two, bent round into a tube
    float side = abs(p.x);
    float x = lerp(p.x / .178, sign(p.x) * saturate((side - .062) / .116), skis);
    float thick = r + clamp(p.y, -.02, .025);
    return float2(sin(x * 3.12) * thick, cos(x * 3.12) * thick);
}

// --- the sled for three. 9 Coffee Trip: it drops away and whirls like a plate on a stick, the three stay sitting in the air. 10 Family Flag: it shoots ahead and loops, and pulls all three behind it on one long scarf
float3 Rope(float3 p, float w) { // nobody holds its rope now: it falls onto the deck
    float front = smoothstep(.05, .20, p.z) * smoothstep(.40, .55, p.y) * w;
    return float3(p.x, lerp(p.y, .40 + (p.y - .40) * .15, front), p.z);
}
float3 TripPoint(float3 p, float s, float room) {
    float w = Hold(s, .0, .17, .80, .94);
    float stop = max(s - .74, 0.0);
    float a = 12.566371 * smoothstep(.10, .74, s) + .30 * saturate(stop * 60.0) * exp(stop * -16.0) * sin(stop * 60.0);
    float3 q = Rope(p, w) - float3(0.0, .30, -.10);
    q = RotZ(RotX(q, .13 * sin(s * 27.0) * w), .13 * cos(s * 27.0) * w);
    q = RotY(q, a) + float3(0.0, .30, -.10);
    q.y -= 1.0 * w * saturate(room / 1.3);
    return q;
}
float3 KitePoint(float3 p, float s, float own, float room) {
    float w = Hold(s, .02, .24, .735, .912);
    float a = 6.2831853 * smoothstep(.20, .769, s);
    float3 q = Rope(p, w) - float3(0.0, .35, -.10);
    q = RotX(q, a * -1.0) + float3(0.0, .35, -.10);
    q.y += lerp(.40, max(-.45, .95 - room), own) * w; // whoever sits behind it looks out over it
    q.z += 2.75 * w;
    return q;
}

float3 AlpUberBoard(float3 p, float m, float s, float own, float skis, float wind, float3 down, float room) {
    float3 q = p;
    if (m < 1.5) { // Yeti Roll: pulled up into the ball, both ends flap like the feet of something swallowed
        float w = Hold(s, .0, .18, .84, 1.0);
        q.y += .43 * w + .34 * w * p.z * p.z * sin(s * 44.0);
        q.z *= 1.0 + .26 * w;
        return q;
    }
    if (m < 2.5) { // Cowbell Spin
        q = BellPoint(p, s, own);
        return q;
    }
    if (m < 3.5) { // Fondue Flip
        q = ForkPoint(p, s, own, skis);
        return q;
    }
    if (m < 4.5) { // Cable Car
        float a = 3.14159265 * CarUp(s);
        float load = Hold(s, .20, .34, .70, .82);
        q.y += (p.z * p.z * (.24 - .60 * own) - .10 * own) * load + abs(p.z) * .02 * sin(s * 60.0) * load;
        q = RotZ(q, a);
        q += float3(1.05 * sin(a), .85 - .85 * cos(a) + .08 * (1.0 - cos(a)), 0.0);
        return lerp(q, CarHang(q, s, own), load);
    }
    if (m < 5.5) { // Avalanche
        float w = LogIn(s);
        float2 bark = Curl(p, .115 - .035 * smoothstep(.62, .80, abs(p.z)), skis);
        q.xy = lerp(p.xy, bark, w);
        q = LogPoint(q, s, w, skis);
        return q;
    }
    if (m < 6.5) { // Edelweiss
        q = FlowerPoint(p, s, own);
        return q;
    }
    if (m > 9.5) { // Family Flag
        q = KitePoint(p, s, own, room);
        return q;
    }
    if (m > 8.5) { // Coffee Trip
        q = TripPoint(p, s, room);
        return q;
    }
    if (m > 7.5) { // Summit Storm
        q = StormPoint(p, s, own);
        return q;
    }
    float open = HornOpen(s); // Alphorn
    float roll = smoothstep(.35, .9, open);
    float u = .03 + .95 * saturate(p.z / 1.64 + .5);
    float low = clamp(p.y, -.02, .025);
    float inside = smoothstep(.865, .90, u) + (1.0 - smoothstep(.07, .105, u)); // both ends sit well inside the wood
    float r = HornWide(u, s, own) * (1.0 - .42 * inside);
    float2 pipe = Curl(p, r, skis);
    float2 plank = float2(p.x, lerp(p.y, low, open));
    float3 horn = HornPoint(lerp(plank, pipe, roll), u, 0.0, s, own, down, room) + float3(-.08 * (1.0 - skis), 0.0, 0.0);
    float3 way = float3(p.x * (1.0 - open * .6), .06 + p.y * (1.0 - open), 1.9 + p.z * 1.5);
    return Bow(p, way, horn, open);
}

float3 AlpUberProp(float3 p, float2 a, float2 b, float2 c, float m, float s, float own, float skis, float wind, float3 down, float room) {
    float3 hips = float3(-.08 * (1.0 - skis), HIP, -.04);
    float kind = a.x;
    if (m < 1.5) { // the yeti: 0 its body, 1 its shag (t from root to tip), 2 its face, 3 fine hair. b.xy and c.x the middle of the piece it bursts into, c.y a number of its own
        float grow = .92 * smoothstep(.02, .30, s) * (.82 + .18 * Pop(s, .20, .50));
        float gone = smoothstep(.84, 1.0, s);
        float look = 1.40 * (smoothstep(.05, .15, s) - 2.0 * smoothstep(.36, .45, s) + 2.0 * smoothstep(.60, .69, s)); // it rolls past with its face to the people on one side, on the other, and back again
        float3 piece = float3(b.x, b.y, c.x);
        float3 out1 = normalize(piece);
        float3 q = piece + (p - piece) * (1.0 - gone);
        float wave = sin(s * 50.0 + c.y * 6.28);
        q += cross(float3(1.0, 0.0, 0.0), out1) * (a.y * a.y * (.12 + .07 * wave)) * (1.0 - gone);
        q += cross(float3(0.0, 1.0, 0.0), out1) * (a.y * a.y * .05 * sin(s * 37.0 + c.y * 11.0)) * (1.0 - gone);
        q += out1 * gone * (.9 + .7 * c.y);
        q *= grow * (1.0 + .05 * sin(s * 38.0));
        q = RotY(RotX(q, .16 * sin(s * 44.0)), look);
        q.y -= gone * gone * .5;
        q = q * lerp(float3(1.0, 1.0, 1.0), float3(1.15, .50, 1.15), own); // the rider looks out over it as over a thick fur collar, and does not see its face
        q += hips + float3(0.0, .12 - .34 * own, 0.0);
        float hair = step(2.5, kind);
        float shag = step(.5, kind) * step(kind, 1.5);
        q.y -= own * saturate(kind - 1.0) * (1.0 - hair) * .5;
        q = q * (1.0 - lerp(hair, shag, own)); // long locks for the others, fine hair for the one inside
        return q * step(.002, s) * step(s, .998);
    }
    if (m < 2.5) { // 0 the bell on its strap, 1 the clapper
        float grow = Pop(s, .06, .22) * (1.0 - smoothstep(.90, .99, s)) * saturate((room - .16) / 1.06); // near the snow it has less room
        float ring = exp(max(s - .86, 0.0) * -14.0) * step(.86, s) + exp(max(s - .58, 0.0) * -14.0) * step(.58, s) * (1.0 - step(.86, s));
        float3 q = p;
        float low = saturate(p.y * -1.4);
        float wide = .16 * ring * sin(s * 120.0) * low;
        q.x *= (1.0 + wide) * lerp(1.0, 1.0 + .22 * skis, saturate(p.y * 20.0 + 1.2));
        q.z *= 1.0 - wide;
        float lag = (.17 * sin(s * 40.0) * (1.0 - .4 * ring) + .10 * ring) * saturate(kind);
        q = RotX(q + float3(0.0, .14, 0.0), lag) - float3(0.0, .14, 0.0);
        q = q * grow;
        return BellPoint(q, s, own) * step(.001, grow);
    }
    if (m < 3.5) { // 0 the pot, 1 threads that trail behind it, 2 threads from the cheese to the fork, 3 the fork's head and the bread
        float up = Pop(s, .08, .26) * (1.0 - smoothstep(.86, .98, s));
        float3 pot = float3(hips.x, -.12, .44);
        float off = smoothstep(.80, .98, s);
        pot = pot + float3(0.0, -.95 * off, .35 * off);
        if (kind < .5) {
            float3 q = p;
            q.y += .025 * sin(p.x * 14.0 + s * 50.0) * saturate(1.0 - length(float2(p.x, p.z)) * 4.4) * step(.0, p.y);
            q = RotY(q, .25 * sin(s * 30.0));
            return q * up + pot;
        }
        if (kind < 1.5) { // b.xy its root on the rim (angle, length), c.y a number of its own
            float t = a.y;
            float snap = smoothstep(.70 + .08 * c.y, .82 + .08 * c.y, s);
            float reach = b.y * smoothstep(.16, .55, s) * (1.0 - snap);
            float3 q = float3(sin(b.x) * .30, .20 - .10 * t * t, cos(b.x) * .30) * up;
            q.z -= reach * t;
            q.y += reach * reach * t * t * .30 + .07 * t * sin(t * 9.0 - s * 40.0 + c.y * 6.0);
            q.x += .06 * t * sin(t * 7.0 - s * 34.0 + c.y * 9.0);
            float thin = up * (1.0 - .55 * t + .5 * smoothstep(.86, .95, t)) * (1.0 - snap);
            return q + pot + p * thin;
        }
        float3 tip = ForkPoint(float3(0.0, 0.0, 1.02), s, own, skis);
        if (kind < 2.5) {
            float t = a.y;
            float snap = smoothstep(.74 + .04 * c.y, .79 + .04 * c.y, s);
            float3 root = pot + float3(b.x, .17, b.y);
            float upto = lerp(1.0, .12, snap);
            float3 q = lerp(tip, root, t * upto);
            float slack = t * (1.0 - t);
            q.x += slack * .16 * sin(s * 46.0 + c.y * 9.0);
            q.z += slack * .16 * cos(s * 41.0 + c.y * 5.0);
            return q + p * (.35 + abs(t - .5) * 1.5) * up * (1.0 - smoothstep(.86, .93, s));
        }
        float w = smoothstep(.45, .95, ForkIn(s));
        float3 q = float3(p.x / .42, p.y, lerp(.70, p.z, w));
        q.xy = q.xy * w;
        return ForkPoint(q, s, own, skis);
    }
    if (m < 4.5) { // 0 the rope (t along it), 1 the wheels, t which, b the axle, 2 the hanger, 3 the seat and its ropes
        float up = Hold(s, .24, .34, .72, .80);
        float gone = smoothstep(.72, .96, s);
        if (kind < .5) {
            float grow = smoothstep(.12, .30, s);
            float3 q = p;
            float far = p.z * grow * (1.0 - smoothstep(.45, .85, gone)) - gone * gone * 7.0;
            float2 ride = float2(sin(wind * 6.2831853), cos(wind * 6.2831853));
            q.xy *= (1.0 - .4 * gone) * step(.121, s) * step(gone, .85) * room; // never thinner than half of itself, it gets shorter instead
            q.z = far;
            q.y += (sqrt(far * far + .08) - .28) * .055 + sin(abs(far) * 5.0 - s * 60.0) * .012 * exp(abs(far) * -.8);
            q.y += far * (ride.x * down.x + ride.y * down.z) / max(down.y * -1.0, .3);
            q = RotY(q, wind * 6.2831853);
            return q + float3(0.0, 2.12, 0.0);
        }
        float3 q = p;
        if (kind < 1.5) {
            float3 axle = float3(b.x, b.y, c.x);
            q = RotX(p - axle, s * 34.0) + axle;
        }
        if (kind < 2.5) {
            q = RotY(q, wind * 6.2831853);
            return q * up + float3(0.0, lerp(1.88, 2.12, up), 0.0);
        }
        float drop = Pop(s, .20, .40) * (1.0 - smoothstep(.70, .80, s));
        q.y = lerp(1.86, q.y, drop);
        q.xz *= smoothstep(.0, .25, drop);
        q.x += hips.x * saturate((1.86 - q.y) * 1.2);
        q.z += .42 * own * drop; // both ropes at the edge of the rider's view
        return CarHang(q, s, own);
    }
    if (m < 5.5) { // 0 boots, a whole wheel of them, b.xy the middle of each (y, z), 1 lumps of snow that come after, b.xy and c.x where each hangs, c.y a number of its own
        float w = Hold(s, .10, .26, .80, .92);
        if (kind < .5) {
            float turn = 25.132741 * RunTurn(s) + a.y;
            float3 q = float3(p.x, p.y, p.z) * w;
            q.y -= .335 * lerp(.4, 1.0, w);
            q = RotX(q, turn);
            return q * step(.001, w) + float3(hips.x, .43, 0.0);
        }
        if (kind > 1.5) { // 2 the sawn ends of the log
            float shut = smoothstep(.75, 1.0, LogIn(s));
            return LogPoint(float3(p.x * shut, p.y * shut, p.z), s, LogIn(s), skis) * step(.001, shut);
        }
        float come = smoothstep(.10 + .10 * c.y, .40 + .10 * c.y, s);
        float gone = smoothstep(.80 + .08 * c.y, .92 + .08 * c.y, s);
        float3 at = float3(b.x, b.y, c.x);
        float3 q = RotX(p, s * 20.0 + c.y * 6.0) * come * (1.0 - gone);
        at.y += .22 * abs(sin(s * 16.0 + c.y * 6.0)) - gone * .3;
        at.z = at.z * lerp(1.7, 1.0, come) + .35 * gone;
        float past = saturate((s - .05 - .48 * c.y) / .36); // the rider's own overtake on both sides, one after the other, low, in an arc
        float side = step(0.0, at.x) * 2.0 - 1.0;
        float3 burst = float3(side * (1.05 + .50 * abs(at.x) + .5 * past), -.50 + .45 * sin(past * 3.14159265) - .4 * past * past, 5.6 * past - .5);
        q = lerp(q, RotX(p, s * 14.0 + c.y * 6.0) * sqrt(max(sin(past * 3.14159265), 0.0)) * .85, own) + lerp(at, burst, own);
        return RotX(q, -6.2831853 * s * (1.0 - own)) + hips;
    }
    if (m < 6.5) { // 0 a petal, a.y which way it points when open, 1 the yellow heart
        float open = FlowerOpen(s);
        float w = smoothstep(.06, .16, s) * (1.0 - smoothstep(.86, .94, s));
        float3 q = p;
        q.xz *= lerp(lerp(.75, 1.0, saturate(open)), 1.0, saturate(kind));
        q.y += .02 * sin(length(float2(p.x, p.z)) * 9.0 - s * 60.0) * (1.0 - saturate(kind));
        q = RotY(q * w, a.y * open * (1.0 - saturate(kind)));
        return FlowerPoint(q, s, own) * step(.001, w);
    }
    if (m > 9.5) { // one long knitted scarf, a.y along it, p.x across, p.y its thickness; 1 the fringe at its end
        float w = Hold(s, .05, .24, .752, .895);
        float t = a.y;
        float3 tied = KitePoint(float3(0.0, .92, -1.02), s, own, room);
        float3 held = float3(.16, HIP - .02, 1.02);
        float lead = saturate(t / .22);
        float tail = saturate((t - .22) / .78);
        float free = saturate((tail - .55) / .45);
        float3 q = lerp(tied, held, lead);
        q.y += (.10 * sin(lead * 3.14159) + .06 * sin(lead * 6.3 - s * 40.0) * lead * (1.0 - lead) * 4.0);
        q.z -= 5.9 * tail * w;
        q.x += .20 * smoothstep(.0, .12, tail) * (1.0 - free) + .30 * free * sin(tail * 13.0 - s * 26.0);
        q.y += (.05 + .20 * tail + .30 * free) * sin(tail * 11.0 - s * 34.0) + .20 * tail;
        float turn = .5 + 1.0 * sin(tail * 9.0 - s * 23.0) * saturate(tail * 3.0);
        float wide = p.x * (1.0 - .5 * own);
        q.x += (wide * cos(turn) - p.y * sin(turn)) * w;
        q.y += (wide * sin(turn) + p.y * cos(turn)) * w;
        q.z -= p.z * w;
        q.y = max(q.y, .10 - room); // never in the snow
        return lerp(float3(0.0, HIP, -.6), q, saturate(w * 20.0));
    }
    if (m > 8.5) { // 0 a cup on its saucer, b.xy and c.x where, c.y whose, 1 the coffee: out of the cup, about in the air, and back
        float w = Pop(s, .08 + .03 * c.y, .24 + .03 * c.y) * (1.0 - smoothstep(.84, .94, s));
        float3 at = float3(b.x, b.y - .10 * own, c.x);
        float up = saturate((s - .22 - .05 * c.y) / .54);
        float high = sin(up * 3.14159265);
        float tip = .35 * sin(s * 27.0 + c.y * 2.0);
        if (kind < .5) {
            return RotZ(p, tip) * w + at;
        }
        float ball = smoothstep(.0, .25, high);
        float3 q = p * float3(1.0, lerp(.12, 1.0, ball), 1.0) * (1.0 - .35 * own * ball);
        float wob = sin(s * 70.0 + c.y * 3.0) * .28 * ball;
        q.y *= 1.0 + wob;
        q.xz *= 1.0 - wob * .5;
        q.y += .10 + .40 * high * (1.0 - .45 * own);
        q.x += .10 * sin(up * 6.2831853) * ball;
        return RotZ(q, tip * (1.0 - ball)) * w + at;
    }
    if (m > 7.5) { // 0 the twister's bands, a.y along each, b.x where it starts, 1 what it carries along: b.x, b.y, c.x where, c.y a number
        float w = StormOut(s);
        float spin = 25.0 * smoothstep(.02, .98, s);
        float tall = lerp(1.95, .62, own);
        if (kind < .5) {
            float t = a.y * smoothstep(.06, .40, s);
            float bottom = smoothstep(.66, .92, s);
            t = lerp(t, 1.0, bottom);
            float r = lerp(.14, 1.02, t * sqrt(t)) * lerp(.6, 1.0, w) + .05 * sin(t * 11.0 - s * 30.0);
            float round_ = b.x + t * 8.5 + spin;
            float edge = sin(round_) * sin(round_);
            float thin = lerp(1.0, .30 + 1.5 * edge, own);
            float3 q = float3(0.0, p.y * w * thin, r + p.x * w * thin);
            q = RotY(q, round_);
            q = q * float3(1.0 + .85 * own, 1.0, 1.0 + .85 * own);
            q.y += lerp(-.42 + tall * t, -.60 + .20 * t + 2.3 * edge * t, own); // the rider's own runs low in front and rises at both edges of the view
            q.x += .10 * sin(t * 5.0 - s * 18.0);
            return q + float3(hips.x, 0.0, 0.0);
        }
        float3 q = RotX(p, s * 17.0 + c.y * 6.0) * w;
        q += float3(0.0, b.y * lerp(1.0, .3, own) * smoothstep(.05, .5, s) - .3, c.x * lerp(.3, 1.0, w) * (1.0 + .7 * own));
        q = RotY(q, b.x + spin * (.8 + .2 * c.y));
        return q * step(.001, w) + float3(hips.x, 0.0, 0.0) * step(.001, w);
    }
    float open = HornOpen(s); // 0 the bell's rim and 1 the bands, t where along the horn, p.xy round it, p.z along; 2 the rings of snow it toots, t which
    float there = smoothstep(.985, 1.0, open);
    if (kind < 1.5) {
        float swell = HornWide(a.y, s, own) / HornWide(a.y, .2, own);
        return HornPoint(p.xy * swell * there, a.y, p.z * there, s, own, down, room) + float3(hips.x, 0.0, 0.0);
    }
    float t = saturate((s - lerp(.44, .68, a.y)) / .30);
    float size = (.16 + .62 * sqrt(t));
    float3 ring = float3(b.x, b.y, 0.0) * size;
    float3 thick = (p - float3(b.x, b.y, 0.0)) * (1.0 - t * t) * (.5 + 1.2 * t);
    float3 q = ring + thick;
    return HornPoint(q.xy, 1.0, .10 + 2.3 * t * (1.4 - .4 * t) + q.z, s, own, down, room) * step(.001, t) * step(t, .999) + float3(hips.x, 0.0, 0.0);
}
