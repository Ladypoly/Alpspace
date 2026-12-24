#ifndef ALP_INCLUDED
#define ALP_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
// One look for the whole mountain: baked light in, golden haze out. No realtime lights, no shadow maps.
#define ALP_SUN float3(-0.5505, 0.4204, 0.7206)
float _AlpWind; // extra wind in metres, 0 is normal

half3 AlpSky(float3 d)
{
    half up = saturate(d.y);
    half s = saturate(dot(d, ALP_SUN));
    half3 c = lerp(half3(1.0, .62, .38), half3(.42, .55, .82), smoothstep(-.02, .26, d.y));
    c = lerp(c, half3(.075, .15, .42), smoothstep(.12, .85, up));
    half2 az = normalize(half2(d.x, d.z) + 1e-4);
    half toward = saturate(dot(az, normalize(ALP_SUN.xz)) * .5 + .5);
    c = lerp(c, c * half3(.62, .66, .95), (1 - toward) * .75);
    s *= s; s *= s; s *= s;
    c += half3(1.0, .55, .24) * s * .55;
    return c;
}
half3 AlpHaze(float3 d) { d.y = d.y * .35 + .015; return AlpSky(normalize(d)) * half3(.94, .96, 1.0); }

// rgb haze colour, a amount
half4 AlpFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos;
    float l = length(v);
    half a = 1 - exp(-l * .00045 - l * l * 3.6e-7);
    // gone in the haze before the headset stops drawing at 1500 m, so nothing pops
    return half4(AlpHaze(v / max(l, .01)), lerp(a * .93, 1, smoothstep(950, 1450, l)));
}
float3 AlpSway(float3 ws, half w, float speed)
{
    float t = _Time.y * speed + dot(ws.xz, float2(.13, .09));
    float g = sin(t) + sin(t * 2.3 + ws.x) * .5;
    return ws + float3(.55, 0, .3) * (g * w * (.35 + _AlpWind));
}
struct AlpIn { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
#endif
