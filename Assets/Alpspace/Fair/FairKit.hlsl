#ifndef FAIR_KIT
#define FAIR_KIT
// Midnight Fair's own air: a clear night with a big moon. The moon stands where the sun stands on every winter mountain, so boards and riders are lit from the right side.
#include "../Shaders/Alp.hlsl"
#define FAIR_MOON float3(-0.5505, 0.4204, 0.7206)
#define FAIR_MOONLIGHT half3(.30, .42, .74)
#define FAIR_SHADE half3(.075, .115, .245)
half3 FairNoBlack(half3 l) { return l + half3(.105, .150, .275) * saturate(1 - dot(l, half3(.3, .5, .2)) * 6); } // under tents and floors the bake is black: there it is as light as shade in moonlight
#define FAIR_LAMPLIGHT half3(.62, .40, .20)
// what the night shows in a direction, without stars: deep blue above, a paler band over the sea of clouds, silver round the moon
half3 FairSkyColour(float3 d)
{
    half to = saturate(dot(d, FAIR_MOON)); half t4 = to * to; t4 *= t4; half up = saturate(d.y);
    half3 c = lerp(half3(.074, .118, .250), half3(.024, .042, .125), smoothstep(-.02, .30, d.y)); c = lerp(c, half3(.0075, .0125, .046), smoothstep(.18, .95, up));
    return c + half3(.060, .105, .225) * t4 * t4 * t4 * t4;
}
half3 FairHaze(float3 d) { d.y = abs(d.y) * .30 + .01; return FairSkyColour(normalize(d)) * .93; }
half4 FairFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v);
    half a = 1 - exp(-l * .00034 - l * l * 5.5e-7);
    return half4(FairHaze(v / max(l, .01)), lerp(a * .93, 1, smoothstep(1050, 1460, l / AlpShort())));
}
half3 FairKnee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); } // bright light bends over softly instead of burning out
// Snow at night: it takes all the colour the lamps throw on it. Detail: snow R, ice G, glint A.
half3 FairSnow(half3 white, half3 lit, float3 ws, half3 n, half3 v, TEXTURE2D_PARAM(det, smp))
{
    float2 p = n.y > .6 ? ws.xz : n.x * n.x > n.z * n.z ? ws.zy : ws.xy;
    half4 d = SAMPLE_TEXTURE2D(det, smp, p * .21); half4 e = SAMPLE_TEXTURE2D(det, smp, p * .037 + .31);
    half3 a = white * FairKnee(lit, .50, .42); half lum = dot(a, half3(.3, .5, .2));
    half g = saturate(.62 + ((d.r - .5) * 1.0 + (e.r - .5) * .55) * (.62 + lum * .7));
    half3 c = a * lerp(half3(.62, .74, .92), half3(1.12, 1.09, 1.05), g);
    half glint = frac(d.a * 7 + dot(v, half3(31, 17, 23))); c += (a * .6 + .4 * lum) * (d.a * smoothstep(.86, 1, glint) * saturate(1.3 - length(_WorldSpaceCameraPos - ws) * .025) * 2.6);
    half back = saturate(dot(-v, FAIR_MOON)); back *= back; back *= back; return c + half3(.55, .72, 1) * (back * lum * .16);
}
// The rides. _Ride 0: stands. 1: the giant wheel, turns round its z axis; what hangs keeps hanging, and it eases a gap towards whoever comes flying. 2: turns round its upright axis.
float3 FairEye()
{
#if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
#else
    return _WorldSpaceCameraPos;
#endif
}
float FairAngle(float ride, float pace)
{
    float a = _Time.y * pace;
    if (ride > 1.5) return radians(a);
    float z = TransformWorldToObject(FairEye()).z, near = smoothstep(-110, -30, z) * (1 - smoothstep(6, 30, z)); // gaps between spokes point straight down at 15, 45, 75 degrees
    return radians(a + near * 4.7 * sin(radians(12 * a)));
}
float3 FairRide(float3 p, float2 hang, float ride, float pace, inout float3 n)
{
    if (ride < .5) return p;
    float s, c; sincos(FairAngle(ride, pace), s, c);
    if (ride > 1.5) { n = float3(n.x * c + n.z * s, n.y, n.z * c - n.x * s); return float3(p.x * c + p.z * s, p.y, p.z * c - p.x * s); }
    if (dot(hang, hang) > .01) { float2 h = float2(hang.x * c - hang.y * s, hang.x * s + hang.y * c); return float3(p.xy - hang + h, p.z); }
    n = float3(n.x * c - n.y * s, n.x * s + n.y * c, n.z); return float3(p.x * c - p.y * s, p.x * s + p.y * c, p.z);
}
#endif
