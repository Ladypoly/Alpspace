#ifndef ALP_INCLUDED
#define ALP_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
// Runaway Express: its own evening. The names are those of Shaders/Alp.hlsl, so that shaders written for that light work with this one: a low golden sun ahead and to the left, blue shade, a warm haze.
#define ALP_SUN float3(-.4305, .3003, .8510)
#define ALP_SUNLIGHT half3(1.30, .80, .40)
#define ALP_SHADELIGHT half3(.165, .225, .420)
#define ALP_FARLIGHT 1.5
float4 _RailClock; // x 1: pictures in the editor stop the clock at y
float _RailShift; // the room's second of the hour (0..3600) minus this player's Time.timeSinceLevelLoad: then every player sees the trains in the same place; 0 = own time
float RailTime() { return _RailClock.x > .5 ? _RailClock.y : _Time.y + _RailShift; }
half3 AlpSky(float3 d) {
    half s = saturate(dot(d, ALP_SUN)), up = saturate(d.y); half2 az = normalize(half2(d.x, d.z) + 1e-4);
    half toward = dot(az, half2(-.4514, .8923)) * .5 + .5; toward *= toward;
    half3 low = lerp(half3(.34, .30, .46), half3(1.28, .66, .27), toward), mid = lerp(half3(.22, .27, .50), half3(.62, .47, .46), toward);
    half3 c = lerp(low, mid, smoothstep(-.02, .20, d.y)); c = lerp(c, half3(.060, .120, .335), smoothstep(.12, .80, up));
    s *= s; s *= s; c += half3(.42, .20, .06) * s; s *= s; s *= s; return c + half3(.75, .42, .16) * s;
}
half3 AlpHaze(float3 d) { d.y = d.y * .30 + .02; return AlpSky(normalize(d)) * half3(.88, .88, .92); }
half4 AlpFog(float3 ws) { // rgb the haze's colour, a how much of it
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v); half a = 1 - exp(-l * .00021 - l * l * 3.2e-8); return half4(AlpHaze(v / max(l, .01)), a * .93);
}
// Headsets stop drawing at 1500 m. What lies further off is pulled closer along the line of sight: it covers the same place in the picture and keeps its order.
float3 RailReach(float3 ws) { float3 v = ws - _WorldSpaceCameraPos; float l = length(v); return l < 1000 ? ws : _WorldSpaceCameraPos + v * ((1000 + 440 * (1 - exp((1000 - l) * .0005))) / l); }
// bright light rolls off softly instead of burning out: gold stays gold
half3 RailTone(half3 c) { return 1 - exp(-c * 1.42); }
half4 RailOut(half3 c, half4 fog) { return half4(RailTone(max(lerp(c, fog.rgb, fog.a), 0)), 1); }
float2 AlpLightUV(float2 uv) { return uv * unity_LightmapST.xy + unity_LightmapST.zw; }
half3 AlpBakedLight(float2 uv) {
#if defined(LIGHTMAP_ON)
    #if defined(UNITY_LIGHTMAP_FULL_HDR)
    return SampleSingleLightmap(TEXTURE2D_LIGHTMAP_ARGS(unity_Lightmap, samplerunity_Lightmap), uv, half4(1, 1, 0, 0), false, half4(LIGHTMAP_HDR_MULTIPLIER, LIGHTMAP_HDR_EXPONENT, 0, 0));
    #else
    return SampleSingleLightmap(TEXTURE2D_LIGHTMAP_ARGS(unity_Lightmap, samplerunity_Lightmap), uv, half4(1, 1, 0, 0), true, half4(LIGHTMAP_HDR_MULTIPLIER, LIGHTMAP_HDR_EXPONENT, 0, 0));
    #endif
#else
    return half3(.55, .50, .52);
#endif
}
// Never normalize(half3(camera - place)): from 256 m on the square no longer fits into a half, and everything there comes out black.
// The lightmap knows the smooth shape, the picture every crack and ledge: how much of the sun's light lies in a baked colour, 0 in the shade
half RailSeen(half3 baked, half smooth) { return saturate((baked.r - .8 * baked.b - .03) / (max(smooth, .10) * .80)); }
float3 AlpSway(float3 ws, half w, float speed) { float t = RailTime() * speed + dot(ws.xz, float2(.13, .09)); return ws + float3(.55, 0, .3) * ((sin(t) + sin(t * 2.3 + ws.x) * .5) * w * .35); }
struct AlpIn { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
#endif
