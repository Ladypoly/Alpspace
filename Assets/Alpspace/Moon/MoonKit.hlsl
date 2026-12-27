#ifndef MOON_KIT
#define MOON_KIT
// Moon Drop's own light: no air, a hard white sun, and from the other side the shine of the ringed planet. The sun stands where it stands on every winter mountain, so boards and riders are lit from the right side.
#include "../Shaders/Alp.hlsl"
// Everything on the moon is reckoned in full numbers. Headsets reckon "half" with sixteen bits, a PC with thirty-two: so nothing may look different there from what was checked here.
#undef half
#undef half2
#undef half3
#undef half4
#define half float
#define half2 float2
#define half3 float3
#define half4 float4
#define MOON_SUN float3(-0.5505, 0.4204, 0.7206)
#define MOON_PLANET float3(0.6556, 0.3746, 0.6556)
#define MOON_SUNLIGHT half3(1.12, 1.06, .98)
#define MOON_SHINE half3(.150, .118, .235)
// what a smooth thing mirrors here: black, the planet's glow, lit snow below
half3 MoonMirror(float3 d)
{
    half p = saturate(dot(d, MOON_PLANET) * 1.25 - .25); p *= p;
    return half3(.012, .012, .022) + p * half3(.42, .30, .46) + smoothstep(.10, -.25, d.y) * half3(.30, .31, .36);
}
// No fog: far ground only loses a little of its contrast to the planet's glow, so that one sees how far it is.
half4 MoonAir(float3 ws) { float l = length(ws - _WorldSpaceCameraPos); return half4(.085, .072, .135, (1 - exp(-l * .00055)) * .42); }
// Headsets stop drawing at 1500 m: what lies further off is pulled closer along the line of sight and keeps its order.
float3 MoonReach(float3 ws) { return AlpReach(ws, 1180, 280, .00030); }
half3 MoonKnee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); } // bright light bends over softly instead of burning out
half MoonLum(half3 c) { return dot(c, half3(.3, .5, .2)); }
#endif
