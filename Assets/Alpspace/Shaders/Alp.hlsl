#ifndef ALP_INCLUDED
#define ALP_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
// One look for the whole mountain: light from the lightmap Bakery made, golden haze out. No realtime lights, no shadow maps.
float _AlpWind; // extra wind in metres, 0 is normal
float _AlpMood; // the air: 0 golden day, 1 the volcano at nightfall, 2 a clear spring noon. Set for all shaders at once by the graph in Game/AL_Air
float AlpSpring() { return saturate(_AlpMood - 1); }
float AlpDusk() { return saturate(1 - abs(_AlpMood - 1)); }
#define _AlpMood AlpDusk() // every shader that asks how much night there is hears 0 on a spring day, and what it always heard on the others
float3 AlpSun() { return lerp(float3(-0.5505, 0.4204, 0.7206), float3(-0.6219, 0.6019, 0.5015), AlpSpring()); }
#define ALP_SUN AlpSun()
half3 AlpMix(half3 day, half3 ember) { return lerp(day, ember, _AlpMood); }

half3 AlpSky(float3 d)
{
    half up = saturate(d.y);
    half s = saturate(dot(d, ALP_SUN));
    half3 c = lerp(AlpMix(half3(.74, .72, .78), half3(.40, .115, .085)), AlpMix(half3(.30, .50, .86), half3(.135, .048, .105)), smoothstep(-.02, .24, d.y));
    c = lerp(c, AlpMix(half3(.035, .125, .43), half3(.020, .015, .052)), smoothstep(.10, .75, up));
    half2 az = normalize(half2(d.x, d.z) + 1e-4);
    half toward = saturate(dot(az, normalize(ALP_SUN.xz)) * .5 + .5);
    c = lerp(c * AlpMix(lerp(half3(.66, .74, .98), half3(1.22, 1.02, .82), toward), lerp(half3(.50, .52, .92), half3(1.55, 1.15, .72), toward)), c, smoothstep(.05, .5, up)); // warm towards the sun, blue away from it
    s *= s; s *= s; s *= s;
    c += AlpMix(half3(.55, .3025, .132), half3(.42, .13, .035)) * s;
    UNITY_BRANCH if (AlpSpring() > 0) { // washed blue, light and a little warm low down
        half3 b = lerp(half3(.60, .75, .92), half3(.215, .455, .84), smoothstep(-.02, .30, d.y)); b = lerp(b, half3(.050, .170, .53), smoothstep(.18, .95, up));
        b *= lerp(half3(.93, .97, 1.02), half3(1.08, 1.03, .97), toward); b += half3(.34, .30, .22) * s; c = lerp(c, b, AlpSpring());
    }
    return c;
}
half3 AlpHaze(float3 d) { d.y = d.y * .35 + .015; return AlpSky(normalize(d)) * AlpMix(half3(.94, .96, 1.0), half3(.80, .80, .92)); }

#include "Assets/Alpspace/Shaders/AlpView.hlsl"
// rgb haze colour, a amount
half4 AlpFog(float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos;
    float l = length(v);
    half a = 1 - exp((-l * .00045 - l * l * 3.6e-7) * (1 - .85 * AlpSpring()));
    // gone in the haze before the headset stops drawing at 1500 m, so nothing pops
    return half4(AlpHaze(v / max(l, .01)), lerp(a * .93, 1, smoothstep(950, 1450, l / AlpShort())));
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
// The same always from the finest picture: snow that lies on many small patches of the lightmap would else take the dark between them, as lines close by and as black patches far off.
half3 AlpBakedLightFine(float2 uv)
{
#if defined(LIGHTMAP_ON)
    half4 t = SAMPLE_TEXTURE2D_LOD(unity_Lightmap, samplerunity_Lightmap, uv, 0);
    #if defined(UNITY_LIGHTMAP_FULL_HDR)
    return t.rgb;
    #else
    return DecodeLightmap(t, half4(LIGHTMAP_HDR_MULTIPLIER, LIGHTMAP_HDR_EXPONENT, 0, 0));
    #endif
#else
    return half3(.62, .62, .66);
#endif
}
#define ALP_SUNLIGHT lerp(AlpMix(half3(.96, .77, .53), half3(.70, .335, .165)), half3(.86, .775, .64), AlpSpring())
#define ALP_SHADELIGHT lerp(AlpMix(half3(.17, .24, .43), half3(.105, .105, .235)), half3(.175, .245, .40), AlpSpring())
#define ALP_FARLIGHT 1.5 // far meshes carry the lightmap's light in their vertex colours, divided by this
float3 AlpSway(float3 ws, half w, float speed)
{
    float t = _Time.y * speed + dot(ws.xz, float2(.13, .09));
    float g = sin(t) + sin(t * 2.3 + ws.x) * .5;
    return ws + float3(.55, 0, .3) * (g * w * (.35 + _AlpWind));
}
struct AlpIn { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
#endif
