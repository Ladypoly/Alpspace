#ifndef DRAGON_KIT
#define DRAGON_KIT
// The air over Dragon's Rest: the last of an orange sun under a violet sky. The same sky without clouds is painted by tools/dragon_sky.py (air).
#include "../Shaders/Alp.hlsl"
#define DR_SUN float3(-0.669, 0.208, 0.7135)
#define DR_SUNLIGHT half3(1.62, .98, .58)
#define DR_SHADELIGHT half3(.175, .180, .425)
#define DR_GREEN half3(.16, 1.0, .62)
half3 DragonSkyColour(float3 d)
{
    half to = saturate(dot(d, DR_SUN)), up = saturate(d.y); half2 az = normalize(half2(d.x, d.z) + 1e-4); half t = saturate(dot(az, half2(-.684, .7295)) * .5 + .5); t = t * t * t;
    half3 c = lerp(lerp(half3(.165, .110, .235), half3(.92, .345, .130), t), lerp(half3(.080, .048, .155), half3(.34, .125, .175), t), smoothstep(0, .17, up));
    c = lerp(c, half3(.013, .009, .050), smoothstep(.09, .62, up)); half s = to * to * to; s *= s; s *= s; s *= s; return c + half3(.42, .22, .085) * s;
}
half3 DragonHaze(float3 d) { d.y = abs(d.y) * .3 + .012; return DragonSkyColour(normalize(d)) * half3(.92, .94, 1.0); }
half4 DragonFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v); half a = 1 - exp(-l * .00022 - l * min(l, 1200) * 1.6e-7); // one air for near and far: a section and the big faces that stand in for it from a kilometre on have the same haze
    return half4(DragonHaze(v / max(l, .01)), a);
}
// Headsets stop drawing at 1500 m: what lies further off is pulled closer along the line of sight and keeps its order.
float3 DragonReach(float3 ws) { return AlpReach(ws, 1180, 285, .00030); }
half4 DragonFarFog(float3 ws) { float3 v = ws - _WorldSpaceCameraPos; return DragonFog(ws); }
half3 DragonLight(float2 uv, half3 n) // the baked light; before a bake what it will be about like
{
#if defined(LIGHTMAP_ON)
    return AlpBakedLight(uv);
#else
    return DR_SUNLIGHT * saturate(dot(n, DR_SUN)) + DR_SHADELIGHT * (.75 + .35 * n.y);
#endif
}
half3 DragonKnee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); } // bright light bends over softly instead of burning out
// the light with a finer relief than the bake knows: how much of it is sun, and turned by the relief
half3 DragonRelief(half3 baked, half3 plain, half3 n)
{
    half p = saturate(dot(plain, DR_SUN)), seen = saturate((baked.r - DR_SHADELIGHT.r * 1.15) / (max(p, .14) * DR_SUNLIGHT.r * .80));
    return max(baked - DR_SUNLIGHT * (seen * p), baked * .22) * (.86 + .28 * (n.y - plain.y)) + DR_SUNLIGHT * (saturate(dot(n, DR_SUN)) * seen);
}
// how much of this light is the sun's, 0 to 1
#define DRIFTS_BAKED 0 // 1: the light maps have seen the raised drifts (DragonBuild.Light sets it)
// a drift raised after the bake lies in the light of the ground under it: left how much of the sun (x) and of the shade (y) its own slope gets; ground without colours has 1
half3 DragonDrift(half3 lit, half2 left)
{
#if DRIFTS_BAKED
    return lit;
#else
    return (lit - max(0, lit - DR_SHADELIGHT) * (1 - left.x)) * left.y;
#endif
}
half DragonSeen(half3 lit, half plain) { return saturate((lit.r - DR_SHADELIGHT.r * 1.15) / (max(plain, .14) * DR_SUNLIGHT.r * .80)); }
half3 DragonSnow(half3 lit, half4 d, half4 e, half3 v)
{
    half warm = smoothstep(-.14, .50, lit.r - lit.b * .72); lit *= lerp(half3(.90, .97, 1.12), half3(1.15, 1.12, .95), warm); // sunlit snow goes to cream, the shade to blue
    half lum = dot(lit, half3(.3, .5, .2)); half g = saturate(.62 + ((d.r - .5) * .42 + (e.r - .5) * .50) * (.45 + lum * .6));
    half3 c = DragonKnee(lit * half3(.93, .92, .96), .55, .36) * lerp(half3(.74, .76, .90), half3(1.10, 1.07, 1.02), g);
    half glint = frac(d.a * 7 + dot(v, half3(31, 17, 23))); c += half3(1, .80, .60) * (d.a * smoothstep(.86, 1, glint) * lum * 2.0);
    half back = saturate(dot(-v, DR_SUN)); back *= back; back *= back; return c + half3(1, .50, .22) * back * lum * .16;
}
half DragonBeat(float t) { t = frac(t / 5) * 5; float a = t * 7, b = max(t - .42, 0) * 7; return saturate(a * exp(1 - a) + .7 * b * exp(1 - b)); } // twice, close together, then a long rest
#endif
