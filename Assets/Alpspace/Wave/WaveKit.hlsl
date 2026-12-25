#ifndef WAVE_KIT
#define WAVE_KIT
// The Frozen Wave's own air: a storm with one hole in it. The sun stands where it stands on every winter mountain, so boards and riders are lit from the right side.
#include "../Shaders/Alp.hlsl"
#define WAVE_SUN float3(-0.5505, 0.4204, 0.7206)
#define WAVE_SUNLIGHT half3(1.02, .84, .58)
#define WAVE_SHADELIGHT half3(.20, .285, .335)
// what the sky shows in a direction, without its picture: slate above, a pale green gap over the sea, gold round the sun
half3 WaveSkyColour(float3 d)
{
    half to = saturate(dot(d, WAVE_SUN)); half t3 = to * to * to, up = saturate(d.y);
    half3 c = lerp(half3(.17, .27, .30) + t3 * half3(.50, .34, .16), half3(.085, .125, .15), smoothstep(0, .42, up));
    half t9 = t3 * t3 * t3; return c + half3(1.0, .80, .50) * t9 * (.35 + .9 * t9);
}
half3 WaveHaze(float3 d) { d.y = abs(d.y) * .25 + .01; return WaveSkyColour(normalize(d)) * .94; }
half4 WaveFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v);
    half a = 1 - exp(-l * .00030 - l * l * 4.2e-7);
    return half4(WaveHaze(v / max(l, .01)), lerp(a * .92, 1, smoothstep(1150, 1470, l)));
}
// Snow stays snow: it takes only a little of the colour of the light that falls on it, green under a wave or gold by a lantern.
half3 WaveSnowLight(half3 lit) { half l = dot(lit, half3(.30, .50, .20)); half warm = saturate((lit.r - lit.b) / (l + .02) - .25); return lerp(l * half3(.95, 1.0, 1.05), lit, .07 + .53 * warm); }
// Headsets stop drawing at 1500 m. The sea goes on to the horizon: what lies further off is pulled closer along the line of sight and keeps its order.
float3 WaveReach(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v);
    return l < 1180 ? ws : _WorldSpaceCameraPos + v * ((1180 + 285 * (1 - exp((1180 - l) * .00030))) / l);
}
half4 WaveFarFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v);
    half a = 1 - exp(-l * .00016 - l * l * 1.1e-8);
    return half4(WaveHaze(v / max(l, .01)), a);
}
#endif
