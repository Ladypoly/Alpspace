#ifndef ALP_GLACIER
#define ALP_GLACIER
// Deep glacier ice. One text for Unity and for the quick pictures of output/glacier/look.py (GLSL), so only plain maths here. Everything in the wall's own directions: x along it, y up it, z out of it; lengths in metres.
// Pictures (tools/glacier_tex.py): ICE(uv, a, b) 8 m: R and A how far to the next crack, on its one side or its other, G bubbles, B milk. SKIN 4 m: RG the face's hollows, B frost, A hair cracks. THING: R light and dark, G 0 grey .5 brown 1 red, B how near, A cut-out.
// Only the one hidden thing that shows is marched into, and only its own pixels pay for it. A crack is a sheet that goes straight into the ice. Where the ray starts on its one side and ends on its other it went through, and the two distances say how deep.
#define ICE_NEAR .10
#define ICE_DEEP 1.15
half3 IceDim(half d) { return exp(-d * half3(1.55, .52, .30)); }   // what is left of light after so many metres: red goes first
half IceSheet(half a, half b, half px, out half t) { half s = a > b ? 1. : -1.; t = saturate(a / (a - b + s * .0005)); return saturate(min(a * s, -b * s) / px + .5); }
// into the ice: how far along the wall the ray goes for every metre in. Ice bends it, so this stays below 1.18 at any angle
float2 IceRay(float3 v) { return -v.xy * .763 / sqrt(1. - .583 * (1. - v.z * v.z)); }

struct IceIn {
    float2 uv, dx, dy;      // place, and how it changes to the next pixels
    float3 v;               // to the eye, length 1
    float3 sun;             // to the sun
    half thick, sunny;      // 1 deep clear ice, 0 opaque; sunlight that comes through thin ice
    half3 lit, sky;         // light on the face; what the face mirrors
    half shade;             // 1 open, less in hollows
    half3 glow;             // lamplight from within, under cracks and frost
    half far;               // 0 near, 1 far: two pictures are enough
    float3 p, eye;          // the place and the eye, both where the hidden things' planes are given
    // the one hidden thing that is there now
    half on, kind;          // how much it shows; 0 just stands there, 2 an eye that opens, 3 comes from its one end to its other
    float4 look;            // where on the wall it is looked for: middle u, v, halves, with room for a slanting look and for its light
    float3 at, right, up;   // the plane it stands on: its middle; its two directions, divided by half its width and height
    float4 cell, lamp;      // in the picture: middle and half. Its own lamp: where (in halves from the middle), 1 / reach squared, how bright now
    half3 hue;              // the lamp's colour
    half3 body;             // metres from its foremost point to its back; the same as it breathes; how deep its lamp sits
};

#ifdef SHADER_API_MOBILE
#define ICE_STEPS 6      // a headset: at most so many steps through the body, then so many exact crossings
#define ICE_EXACT 1
#else
#define ICE_STEPS 13
#define ICE_EXACT 2
#endif
// Where the ray meets the body of a hidden thing: metres behind the plane its foremost point touches, below 0 past it. The body is the picture's B, 1 on that plane, 0 at its back. e: where the ray goes through the plane, in halves; de: how far it goes sideways with every metre in; from_: where the ice begins.
// Looked at straight nothing moves sideways and three steps are enough; only a slanting look pays for more. Then twice the exact crossing between the last two places.
float IceBody(float2 e, float2 de, float2 bend, float4 cell, half3 body, float2 sz, float lod, float from_)
{
    float2 k = (step(float2(0., 0.), de) * 2. - 1.) / (abs(de) + 1e-4), a = (-1. - e) * k, b = (1. - e) * k; float s0 = max(from_, max(min(a.x, b.x), min(a.y, b.y))), end = min(body.x, min(max(a.x, b.x), max(a.y, b.y)));
    if (end <= s0) return -1.;
    float n = clamp(ceil(length(de / sz) * (end - s0) * 3.2), 3., ICE_STEPS + 0.), st = (end - s0) / n, s = s0, f0 = -body.x, f = f0;
    for (int j = 0; j <= ICE_STEPS; j++) { f = s - body.x + body.y * THING_B(cell.xy + clamp(e + de * s + bend, -1., 1.) * cell.zw, lod); if (f >= 0. || s >= end - .001) break; f0 = f; s0 = s; s = min(s + st, end); }
    if (f < 0.) return -1.;
    UNITY_UNROLL for (int m = 0; m < ICE_EXACT; m++) { float t = lerp(s0, s, saturate(f0 / (f0 - f - 1e-5))), g = t - body.x + body.y * THING_B(cell.xy + clamp(e + de * t + bend, -1., 1.) * cell.zw, lod); if (g >= 0.) { s = t; f = g; } else { s0 = t; f0 = g; } }
    return lerp(s0, s, saturate(f0 / (f0 - f - 1e-5)));
}

half3 GlacierIce(IceIn i, out half frost, out half window_)      // window_: how much of a hidden thing one looks at here
{
    float2 ray = IceRay(i.v), S = float2(.125, .125);
    half near = 1. - i.far; window_ = 0.; half4 a = ICE((i.uv + ray * ICE_NEAR) * S, i.dx * S, i.dy * S), b = a, skin = half4(.5, .5, .5, 0.);
    UNITY_BRANCH if (i.far < .99) { b = lerp(ICE((i.uv + ray * ICE_DEEP) * S, i.dx * S, i.dy * S), a, i.far); skin = lerp(SKIN(i.uv * .25, i.dx * .25, i.dy * .25), skin, i.far); }
    half px = clamp(length(i.dx) + length(i.dy), .004, .4) * 1.3;
    half light = dot(i.lit, half3(.3, .5, .2)) * (.45 + .55 * i.shade); light = light * 2. / (1. + light * 1.1);
    float3 n = normalize(float3((skin.xy * 2. - 1.) * .9, 1.));

    // what shines back out of the depth: nearly nothing where the ice is thick and clear, and that is the menace of it
    half deep = i.thick, milk = smoothstep(.46, .95, b.z * .75 + a.z * .25);
    half3 c = lerp(half3(.15, .30, .48), half3(.0026, .019, .060), smoothstep(.05, .80, deep)) * (.30 + .95 * light);
    // the far inside, 4 m in: great slow shapes of lighter and darker ice, or what is hidden there
        // a hidden thing stands on a plane of its own behind the face: looked at straight through the ice, so no bump and no edge of the face bends it out of shape
    half3 thing = half3(0., 0., 0.), spill = thing; half body = 0., upto = 9.;      // upto: metres to what one looks at, which hides the cracks behind it. spill: light of the thing's own lamp, caught by the ice round it
    UNITY_BRANCH if (i.on > .004 && abs(i.uv.x - i.look.x) < i.look.z && abs(i.uv.y - i.look.y) < i.look.w) {
        float3 out_ = cross(i.right, i.up), w = i.p - i.eye; float off = dot(i.at - i.eye, out_), side = dot(w, out_), long_ = length(w); half show = i.on; float2 sz = float2(length(i.right), length(i.up));
        float go = off / side, in_ = length(out_) / abs(side);      // go: 1 at the face; in_: how much it grows with every metre in
        float3 hit = i.eye + w * go - i.at; float2 e0 = float2(dot(hit, i.right), dot(hit, i.up)), de = float2(dot(w, i.right), dot(w, i.up)) * in_, e = e0 + de * (i.body.x * .3), bend = float2(0., 0.); half opened = 1., lid = 1., on_ = show;
#ifndef ICE_LAMP
        show *= saturate(4.5 - abs(off * (1. - 1. / go)) / (sz.x * sz.y)); on_ = show;      // a tower further in front of it is ice of its own and shows nothing
        UNITY_BRANCH if (i.kind > 1.5) {
            if (i.kind > 3.5) bend.y = (.018 + .030 * i.lamp.w) * smoothstep(.06, -.42, e.y);      // a jaw that hangs, and moves as it breathes
            else if (i.kind < 2.5) {      // the eye: its picture is open. The lids' skin is drawn over it along two curves; of the ball only the pupil follows whoever looks, a little
                opened = smoothstep(.58, 1., show); half x2 = e.x * e.x, mid = .0315 + .040 * x2, high = max(.3765 - .660 * x2, 0.), shut = mid - high * .55, top = lerp(shut, mid + high, opened), low = lerp(shut, mid - high, opened);
                if (e.y > top) bend.y = (mid + high - top) * saturate((.96 - e.y) / (.96 - top)); else if (e.y < low) bend.y = (mid - high - low) * saturate((e.y + .96) / (low + .96));
                else { float2 r = (e - float2(.212, .102)) / float2(.176, .200); bend = float2(dot(w, i.right) / sz.x, dot(w, i.up) / sz.y) / long_ * (.085 * saturate(1. - dot(r, r))); lid = .25 + .75 * smoothstep(0., .20, top - e.y); }
            }
        }
#endif
        float2 cut = sz * i.cell.zw * go, gx = i.dx * cut, gy = i.dy * cut, big = max(abs(gx), abs(gy)) * THING_SIZE; float face_ = max((1. - go) / in_, 0.), s = go > .2 ? IceBody(e0, de, bend, i.cell, i.body, sz, max(log2(max(big.x, big.y)), 0.), face_) : -1.; half4 t = half4(0., 0., 0., 0.);
        if (s >= 0.) { e = e0 + de * s; t = THING(i.cell.xy + clamp(e + bend, -1., 1.) * i.cell.zw, gx, gy); if (s > face_ + .01) t.rg *= saturate(1.7 - abs(s - i.body.x + i.body.y * t.b) * 3.5); }      // where the ray slips in behind an edge there is nothing to see but dark
        s = max(s, 0.); float way = clamp((go - 1. + s * in_) * long_, 0., 12.);      // metres of ice from the face to the very point one looks at
#ifdef ICE_LAMP
        half shape = smoothstep(0., .5, show), inside_ = step(max(abs(e0.x), abs(e0.y)), 1.) * step(.2, go); body = t.a * shape * (.55 + .45 * t.b); half near_ = smoothstep(.45, .9, t.b); thing = lerp(half3(.95, .92, .50), half3(.68, .82, .82), near_) * (t.r * (.35 + .65 * t.r) * t.a * (.34 + 1.45 * light) * smoothstep(.3, .8, show)) * IceDim(way * .18 + (1. - t.b) * .22);
        e = e0 + de * (i.body.x * .5); float2 e4 = e * e; window_ = saturate(1.6 - 1.6 * dot(e4, e4)) * shape * inside_;
        // daylight from the open side behind it, and its lamp: fire, and what the ice around catches of it
        half round_ = saturate(1. - dot(e, e)); thing += half3(.010, .062, .130) * ((1. - t.a) * round_ * round_ * shape * (.35 + 1.3 * light)) + i.hue * (t.g * shape * inside_ * 1.6);
        float2 m = (e - i.lamp.xy) / sz; half fall = saturate(1. - dot(m, m) * i.lamp.z); spill = i.hue * (fall * fall * fall * shape * i.lamp.w * step(0., go)); thing += spill * (t.r * t.a * .55);      // its lamp: the cracks and clouds of the ice round it catch the glow
#else
        if (i.kind > 2.5 && i.kind < 3.5) { show = saturate(on_ * 2.4 - (e.y * .5 + .5) * 1.4); on_ = saturate(on_ * 2.4 - .53); }      // the dragon: from its head to its tail (it lies on its side in the picture)
        t.rg *= lid;
        // first a darkness; then what touches the face gets clear, and what stands further in stays dark, blue and soft: as much ice as there really is in front of each point
        half far_ = 1. - t.b; body = t.a * smoothstep(0., .35, show) * exp(-s * .07); half3 col = half3(.66, .74, .94) * t.r;
        thing = col * IceDim(.22 + way * .30) * ((.15 + 1.16 * light) * smoothstep(0., .42, show - .22 - far_ * .22) * t.a * exp(-s * .10));
        // its own lamp lights the thing itself, and the ice round it even where the thing ends
        half beat = smoothstep(.34, .92, on_) * opened * i.lamp.w; float2 m = (e0 + de * i.body.z - i.lamp.xy) / sz, m2 = (e - i.lamp.xy) / sz; half fall = saturate(1. - dot(m, m) * i.lamp.z), fall2 = saturate(1. - (dot(m2, m2) + (s - i.body.z) * (s - i.body.z)) * i.lamp.z); spill = i.hue * (fall * fall * fall * beat * step(.2, go) * .6 * (1. - .85 * t.a));
        thing += i.hue * (t.g * t.a * beat * (.85 + .95 * t.g)) + col * i.hue * (fall2 * fall2 * beat * .40 * t.a);
#endif
        // ice between its near and its far parts: a sparser layer of cracks and haze of its own
        float s1 = .42 * i.body.x; half4 v = ICE((e0 + de * s1) / sz * .105 + .23, i.dx * (.105 * go), i.dy * (.105 * go)); half past = smoothstep(0., .35, s - s1) * t.a, haze = smoothstep(.42, .85, v.z) * past; thing = thing * (1. - .38 * haze) + half3(.008, .026, .055) * (haze * (.15 + .85 * light));
        thing += half3(.20, .42, .60) * (saturate(1. - abs(v.x - .5) / (px * 1.2 + .010)) * past * .10 * (.15 + .85 * light)) * saturate(.045 / px); upto = lerp(9., way, t.a);
    }
    half clouds = .5; UNITY_BRANCH if (body < .97) clouds = ICE((i.uv + ray * 4.2) * .031 + .37, i.dx * .031, i.dy * .031).z;
    half torn = smoothstep(.38, .66, clouds) * .85 + .15;      // broken in some places, whole in others
    // light wanders in it: deep blue where it is dense, green blue and pale where it is thinner or broken
    half thin = smoothstep(.44, .98, clouds * .8 + (1. - deep) * .35 + (b.z - .5) * .25); c += (half3(.009, .085, .185) * thin + half3(.19, .36, .47) * thin * thin * thin) * (.20 + light);
    c *= 1. - body * .96; c += thing + i.glow + spill * ((.07 + .42 * clouds * torn) * (1. - body));
    // old winters: dust that lay on the snow of each, pressed to thin dark bands
    float level = i.uv.y + ray.y * .5 + (b.z - .5) * .9 + i.uv.x * .11; half band = sin(level * 2.3) * .58 + sin(level * 6.7 + 1.7) * .42; half dust = smoothstep(.42, .80, band) * (.35 + .65 * a.z); c *= 1. - .62 * dust * (1. - body * .6); c += half3(.020, .017, .013) * dust * light;
    // milk: ice full of the finest air
    c = lerp(c, half3(.18, .36, .54) * (.15 + .85 * light) * IceDim(.5), milk * (.30 - .16 * body) * (.45 + .55 * (1. - deep * .6)));
    // cracks: sheets of them, silver where they are near, gone in the dark further in
    half3 silver = half3(.42, .68, .90) * (.10 + .90 * light) + spill * (.85 - .85 * body);
    half line0 = saturate(1. - abs(a.x - .5) / (px + .012)), line1 = saturate(1. - abs(a.w - .5) / (px + .008)); half way = smoothstep(.30, .70, b.z); c += silver * (line0 * .42 * way + line1 * .30 * (1. - way)) * torn * saturate(.045 / px);
    UNITY_BRANCH if (i.far < .99) {
        half t0, t1; half s0 = IceSheet(a.x - .5, b.x - .5, px, t0), s1 = IceSheet(a.w - .5, b.w - .5, px, t1); s0 *= saturate((upto - .1 - 1.05 * t0) * 6. + .5); s1 *= saturate((upto - .1 - 1.05 * t1) * 6. + .5); half flake = (.25 + 1.1 * a.z * a.z) * torn * near;
        c += silver * (s0 * (1. - t0) * (1. - t0) * flake * .72 + s1 * (1. - t1) * (1. - t1) * flake * .50) * IceDim(.3 + t0);
        c += silver * (a.y * .55 + b.y * .22 * IceDim(1.)) * near * (.4 + .6 * milk);      // bubbles
    }
    c += (half3(.10, .38, .66) * (.45 + .55 * clouds) + half3(.40, .62, .78) * i.sunny * .5) * i.sunny * (.30 + .70 * light);
    // its face
    half rib = smoothstep(.66, 1.0, skin.z * .6 + clouds * .55); frost = saturate(rib * .13 * near + smoothstep(.55, .15, i.thick) * .75 * (.4 + skin.z)); half form = saturate(.62 + dot(n.xy, i.sun.xy) * .9); c = lerp(c, i.lit * half3(.62, .78, .90) * form, frost * .62); c += i.lit * half3(.010, .032, .050) * form; c += silver * skin.w * .07;
    UNITY_BRANCH if (i.far < .99) {
        half f = 1. - saturate(dot(n, i.v)); f *= f; f *= f * (1. - saturate(dot(n, i.v)) * .5); half up = saturate(n.y * .8 + i.v.y * -.3 + .55); c = lerp(c, i.sky * half3(.55, .85, 1.) * (.35 + .65 * up), (.012 + .30 * f) * (1. - frost * .6) * (.3 + .7 * light) * near);
        half s = exp2((dot(normalize(float3(n.xy * .30, n.z)), normalize(i.v + i.sun)) - 1.) * 370.); c += half3(.90, .97, 1.) * (s * .30 * near * smoothstep(.78, .95, skin.z)) * light;      // a small cold glint of the sun
    }
    return c;
}
#endif
