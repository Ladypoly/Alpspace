#ifndef ABYSS_KIT
#define ABYSS_KIT
// How the glacier looks. One text for Unity and for the quick pictures of output/abyss/look.py (GLSL), so only plain maths here. TEXC skin, TEXD what lies inside; both tile.
// soak: daylight that comes through the ice behind this spot. ao: how open it stands. rime: frost and blown snow on it. down: metres below the lip of a crack. lit: the light on its outside.
#define ABYSS_DARK half3(.0012, .0050, .014)
half3 AbyssGlow(half t) // what is left of daylight after its way through ice: white, turquoise, blue, night
{
    half3 c = lerp(half3(.0035, .018, .050), half3(.008, .105, .290), smoothstep(0.0, .22, t));
    c = lerp(c, half3(.030, .360, .640), smoothstep(.16, .50, t));
    c = lerp(c, half3(.230, .760, .900), smoothstep(.42, .95, t));
    return lerp(c, half3(.86, 1.02, 1.04), smoothstep(.85, 1.8, t));
}
// snow keeps some white of its own where only blue reaches it: the eye gets used to the blue in there
half3 AbyssSnow(float3 p, half3 lit, half grain)
{
    half l = dot(lit, half3(.35, .45, .20)); lit = lerp(lit, half3(.80, .97, 1.10) * l, .55); lit *= 1 + .45 * smoothstep(.02, .25, l) * (1 - smoothstep(.5, 1.1, l));
    return lit * lerp(half3(.66, .77, .97), half3(1.04, 1.02, 1.0), grain);
}
half3 AbyssIce(float3 p, half3 n, float3 toEye, half soak, half ao, half rime, half down, half3 lit, half3 sun, half3 sky)
{
    half dist = length(toEye); half3 v = toEye / max(dist, .001); half near = saturate(1.35 - dist / 95);
    half3 w = abs(n); w = w * w; w = w * w; w /= (w.x + w.y + w.z);
    // the skin, seen from the two sides that count most here
    float2 u0 = p.zy * .062, u1 = p.xz * .062, u2 = p.xy * .062;
    half4 s0 = TEXC(u0), s1 = TEXC(u1), s2 = TEXC(u2);
    half4 s = s0 * w.x + s1 * w.y + s2 * w.z;
    half2 b0 = (s0.xy * 2 - 1) * w.x, b1 = (s1.xy * 2 - 1) * w.y, b2 = (s2.xy * 2 - 1) * w.z;
    half3 m = normalize(n + (half3(0, b0.y, b0.x) + half3(b1.x, 0, b1.y) + half3(b2.x, b2.y, 0)) * (.20 + .42 * near));
    // the inside: looked into along the bent ray, two layers that slide past each other
    half side = step(abs(n.z), abs(n.x) + (s.b - .5) * .4); /* the change from one side to the other follows the scallops */ float2 q = lerp(p.xy, p.zy, side); half2 ray = lerp(v.xy, v.zy, side); half face = max(abs(lerp(v.z, v.x, side)), .35);
    float2 flat_ = p.xz; half roof = step(.68, abs(n.y) + (s.b - .5) * .3); q = lerp(q, flat_, roof); ray = lerp(ray, v.xz, roof); face = lerp(face, max(abs(v.y), .35), roof);
    half2 bend = ray / face * .62 + (s.xy - .5) * .55;
    half4 d1 = TEXD((q - bend * .55) * .085), d2 = TEXD((q - bend * 2.6) * .031 + .37);
    half4 far_ = TEXD(float2(p.x * .006 + p.z * .008, p.y * .021 + (d2.a - .5) * .06)); half band = far_.b, thin = smoothstep(.34, .68, far_.a); // old layers of snow run level through the whole glacier
    half t = (soak + .05 * thin) * lerp(lerp(.28, 1.45, thin), 1.25, smoothstep(.85, 1.35, soak)) * (.62 + .95 * band) * (.72 + .56 * d2.a) + .02;
    half open_ = saturate(dot(lit, half3(.4, .4, .2)) * 1.1 - .30); // out under the sky
    t *= (.80 + .55 * (1 - s.b)) * (1 - .55 * open_); // hollows are thinner ice
    t *= lerp(.50, 1.28, smoothstep(.08, .62, t)); // thick ice goes to night, thin ice to daylight
    t = t / (1 + max(t - .50, 0) * .80); // never burnt out: the layers stay visible in the brightest ice
    half3 c = AbyssGlow(t);
    half in_ = .03 + soak * .8 + dot(lit, half3(.3, .4, .3)) * .30;
    c += half3(.55, .88, 1.0) * (d1.r * .42 * near + d2.r * .30) * in_;
    c += half3(.75, .95, 1.0) * d1.g * near * near * in_ * .8;
    // its face: a little of the light on it is thrown back, frost on the ribs more than the bare hollows
    half frost = saturate(s.a * .75 + rime * 1.5 - .12 + open_ * .35) * (.35 + .65 * saturate(rime + .35));
    half shape = saturate(.55 + dot(m - n, half3(-.55, .62, .42)) * .7);
    half3 face_ = lit * lerp(.46, 1.10, thin) * lerp(half3(.10, .19, .26), half3(.66, .79, .92), frost) * (.55 + .9 * shape);
    c = c * (1 - frost * .55) + face_;
    half f = 1 - saturate(dot(m, v)); f *= f; f *= f;
    // only what stands under the sky mirrors the sky; inside, the ice mirrors the ice
    c += lerp(AbyssGlow(soak * .6 + .12), sky, open_) * (.03 + .50 * f) * ao * (1 - frost * .7);
    half g = saturate(dot(m, normalize(v + half3(-.5505, .4204, .7206)))); g *= g; g *= g; g *= g; g *= g; g *= g;
    c += half3(1, .84, .62) * g * dot(sun, half3(.4, .4, .2)) * 1.1;
    c *= .40 + .60 * ao;
    c = lerp(c, AbyssSnow(p, lit, .55 + (s.b - .5) * .25), smoothstep(.45, .8, rime + (s.a - .5) * .35 + (d2.a - .5) * .3)); // blown snow, no ice to be seen under it
    return lerp(c, ABYSS_DARK, smoothstep(3, 27, down) * .992);
}
// the air: golden haze outside, blue breath of the ice inside. inside: 1 under the ice
half AbyssIn(float z) { return smoothstep(312, 346, z) * (1 - smoothstep(1262, 1300, z)); }
half3 AbyssAir(half3 c, float3 p, float3 eye, half3 haze, half a)
{
    half in_ = AbyssIn(p.z), l = length(p - eye);
    half3 blue = half3(.012, .085, .175);
    return lerp(lerp(c, haze, a * (1 - in_)), blue, in_ * (1 - exp(-l * .0030)) * .80);
}
#endif
