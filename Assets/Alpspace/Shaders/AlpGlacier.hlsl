#ifndef ALP_GLACIER
#define ALP_GLACIER
// Deep glacier ice. One text for Unity and for the quick pictures of output/glacier/look.py (GLSL), so only plain maths here. Everything in the wall's own directions: x along it, y up it, z out of it; lengths in metres.
// Pictures (tools/glacier_tex.py): ICE(uv, a, b) 8 m: R and A how far to the next crack, on its one side or its other, G bubbles, B milk. SKIN 4 m: RG the face's hollows, B frost, A hair cracks. THING: R light and dark, G 0 grey .5 brown 1 red, B how near, A cut-out.
// No march: a crack is a sheet that goes straight into the ice. Where the ray starts on its one side and ends on its other it went through, and the two distances say how deep.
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
};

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
    half3 thing = half3(0., 0., 0.), spill = thing; half body = 0.;      // spill: light of the thing's own lamp, caught by the ice round it
    UNITY_BRANCH if (i.on > .004 && abs(i.uv.x - i.look.x) < i.look.z && abs(i.uv.y - i.look.y) < i.look.w) {
        float3 out_ = cross(i.right, i.up), w = i.p - i.eye; float off = dot(i.at - i.eye, out_), long_ = length(w); half show = i.on; float2 sz = float2(length(i.right), length(i.up));
        float go = off / dot(w, out_), d = (go - 1.) * long_;      // go: 1 at the face
        float3 hit = i.eye + w * go - i.at; float2 e = float2(dot(hit, i.right), dot(hit, i.up)), q = e; half inside_ = step(max(abs(e.x), abs(e.y)), 1.) * step(0., d); d = clamp(d, 0., 5.);      // a face that looks away from the plane would get a depth beyond all numbers
#ifdef ICE_LAMP
        float2 cut = sz * i.cell.zw * go; half4 t = THING(i.cell.xy + clamp(e, -1., 1.) * i.cell.zw, i.dx * cut, i.dy * cut) * inside_;
        half shape = smoothstep(0., .5, show); body = t.a * shape * (.55 + .45 * t.b); thing = half3(.68, .80, .92) * (t.r * (.35 + .65 * t.r) * t.a * (.34 + 1.45 * light) * smoothstep(.3, .8, show)) * IceDim(d * .26 + (1. - t.b) * 1.5);
        float2 e4 = e * e; window_ = saturate(1.6 - 1.6 * dot(e4, e4)) * shape * inside_;
        // daylight from the open side behind it, and its lamp: fire, and what the ice around catches of it
        half round_ = saturate(1. - dot(e, e)); thing += half3(.010, .062, .130) * ((1. - t.a) * round_ * round_ * shape * (.35 + 1.3 * light)) + i.hue * (t.g * shape * inside_ * 1.6);
        float2 m = (e - i.lamp.xy) / sz; half fall = saturate(1. - dot(m, m) * i.lamp.z); spill = i.hue * (fall * fall * fall * shape * i.lamp.w * step(0., go)); thing += spill * (t.r * t.a * .55);      // its lamp: the cracks and clouds of the ice round it catch the glow
#else
        show *= saturate(4.5 - abs(off * (1. - 1. / go)) / (sz.x * sz.y));      // a tower further in front of it is ice of its own and shows nothing
        half opened = 1., lid = 1., on_ = show;
        UNITY_BRANCH if (i.kind > 1.5) {
            if (i.kind > 2.5) { show = saturate(on_ * 2.4 - (e.y * .5 + .5) * 1.4); on_ = saturate(on_ * 2.4 - .53); }      // the dragon: from its head to its tail (it lies on its side in the picture)
            else {      // the eye: its picture is open. The lids' skin is drawn over it along two curves; of the ball only the pupil follows whoever looks, a little
                opened = smoothstep(.58, 1., show); half x2 = e.x * e.x, mid = .0315 + .040 * x2, high = max(.3765 - .660 * x2, 0.), shut = mid - high * .55, top = lerp(shut, mid + high, opened), low = lerp(shut, mid - high, opened);
                if (e.y > top) q.y += (mid + high - top) * saturate((.96 - e.y) / (.96 - top)); else if (e.y < low) q.y -= (low - mid + high) * saturate((e.y + .96) / (low + .96));
                else { float2 r = (e - float2(.212, .102)) / float2(.176, .200); q += float2(dot(w, i.right) / sz.x, dot(w, i.up) / sz.y) / long_ * (.085 * saturate(1. - dot(r, r))); lid = .25 + .75 * smoothstep(0., .20, top - e.y); }
            }
        }
        float2 cut = sz * i.cell.zw * go; half4 t = THING(i.cell.xy + clamp(q, -1., 1.) * i.cell.zw, i.dx * cut, i.dy * cut) * inside_; t.rg *= lid;
        // first a darkness; then what touches the face gets clear, and what stands further in stays dark, blue and soft
        half far_ = 1. - t.b; body = t.a * smoothstep(0., .35, show) * (.50 + .50 * t.b); half3 col = half3(.55, .78, .88) * t.r;
        thing = col * IceDim(far_ * 2.2 + d * .16) * ((.16 + 1.25 * light) * smoothstep(0., .42, show - .22 - far_ * .30) * t.a * (.45 + .75 * t.b));
        // its own lamp lights the thing itself, and the ice round it even where the thing ends
        half beat = smoothstep(.34, .92, on_) * opened * i.lamp.w; float2 m = (e - i.lamp.xy) / sz; half fall = saturate(1. - dot(m, m) * i.lamp.z); spill = i.hue * (fall * fall * beat * step(0., go));
        thing += i.hue * (t.g * beat * (1.1 + 1.4 * t.g)) + col * spill * (.35 * t.a);
#endif
    }
    half clouds = .5; UNITY_BRANCH if (body < .97) clouds = ICE((i.uv + ray * 4.2) * .031 + .37, i.dx * .031, i.dy * .031).z;
    half torn = smoothstep(.38, .66, clouds) * .85 + .15;      // broken in some places, whole in others
    // light wanders in it: deep blue where it is dense, green blue and pale where it is thinner or broken
    half thin = smoothstep(.44, .98, clouds * .8 + (1. - deep) * .35 + (b.z - .5) * .25); c += (half3(.009, .085, .185) * thin + half3(.19, .36, .47) * thin * thin * thin) * (.20 + light);
    c *= 1. - body * .92; c += thing + i.glow + spill * ((.07 + .42 * clouds * torn) * (1. - body * .9));
    // old winters: dust that lay on the snow of each, pressed to thin dark bands
    float level = i.uv.y + ray.y * .5 + (b.z - .5) * .9 + i.uv.x * .11; half band = sin(level * 2.3) * .58 + sin(level * 6.7 + 1.7) * .42; half dust = smoothstep(.42, .80, band) * (.35 + .65 * a.z); c *= 1. - .62 * dust * (1. - body * .6); c += half3(.020, .017, .013) * dust * light;
    // milk: ice full of the finest air
    c = lerp(c, half3(.18, .36, .54) * (.15 + .85 * light) * IceDim(.5), milk * (.30 + .12 * body) * (.45 + .55 * (1. - deep * .6)));
    // cracks: sheets of them, silver where they are near, gone in the dark further in
    half3 silver = half3(.42, .68, .90) * (.10 + .90 * light) + spill * .85;
    half line0 = saturate(1. - abs(a.x - .5) / (px + .012)), line1 = saturate(1. - abs(a.w - .5) / (px + .008)); half way = smoothstep(.30, .70, b.z); c += silver * (line0 * .42 * way + line1 * .30 * (1. - way)) * torn * saturate(.045 / px);
    UNITY_BRANCH if (i.far < .99) {
        half t0, t1; half s0 = IceSheet(a.x - .5, b.x - .5, px, t0), s1 = IceSheet(a.w - .5, b.w - .5, px, t1); half flake = (.25 + 1.1 * a.z * a.z) * torn * near;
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
