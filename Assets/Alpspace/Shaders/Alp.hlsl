#ifndef ALP_INCLUDED
#define ALP_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
// One look for the whole mountain: light from the lightmap Bakery made, golden haze out. No realtime lights, no shadow maps.
#define ALP_SUN float3(-0.5505, 0.4204, 0.7206)
float _AlpWind; // extra wind in metres, 0 is normal

half3 AlpSky(float3 d)
{
    half up = saturate(d.y);
    half s = saturate(dot(d, ALP_SUN));
    half3 c = lerp(half3(.74, .72, .78), half3(.30, .50, .86), smoothstep(-.02, .24, d.y));
    c = lerp(c, half3(.035, .125, .43), smoothstep(.10, .75, up));
    half2 az = normalize(half2(d.x, d.z) + 1e-4);
    half toward = saturate(dot(az, normalize(ALP_SUN.xz)) * .5 + .5);
    c = lerp(c * lerp(half3(.66, .74, .98), half3(1.22, 1.02, .82), toward), c, smoothstep(.05, .5, up)); // warm towards the sun, blue away from it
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
// The baked light. uv: the lightmap UV after AlpLightUV. Before a bake everything stands in even daylight.
float2 AlpLightUV(float2 uv) { return uv * unity_LightmapST.xy + unity_LightmapST.zw; }
half3 AlpBakedLight(float2 uv)
{
#if defined(LIGHTMAP_ON)
    #if defined(UNITY_LIGHTMAP_FULL_HDR)
    return SampleSingleLightmap(TEXTURE2D_LIGHTMAP_ARGS(unity_Lightmap, samplerunity_Lightmap), uv, half4(1, 1, 0, 0), false, half4(LIGHTMAP_HDR_MULTIPLIER, LIGHTMAP_HDR_EXPONENT, 0, 0));
    #else
    return SampleSingleLightmap(TEXTURE2D_LIGHTMAP_ARGS(unity_Lightmap, samplerunity_Lightmap), uv, half4(1, 1, 0, 0), true, half4(LIGHTMAP_HDR_MULTIPLIER, LIGHTMAP_HDR_EXPONENT, 0, 0));
    #endif
#else
    return half3(.62, .62, .66);
#endif
}
#define ALP_SUNLIGHT half3(.96, .77, .53)
#define ALP_FARLIGHT 1.5 // far meshes carry the lightmap's light in their vertex colours, divided by this
float3 AlpSway(float3 ws, half w, float speed)
{
    float t = _Time.y * speed + dot(ws.xz, float2(.13, .09));
    float g = sin(t) + sin(t * 2.3 + ws.x) * .5;
    return ws + float3(.55, 0, .3) * (g * w * (.35 + _AlpWind));
}
struct AlpIn { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
#endif
