// The air and light of the mountain an act plays on (AlpAct, AlpActSoft, AlpActRing). One keyword per mountain that has its own; the others share Alp.hlsl.
#if defined(_AIR_RAILS)
    #include "../Rails/Shaders/RailsKit.hlsl"
    #define ACT_SUN ALP_SUN
    #define ACT_SUNLIGHT ALP_SUNLIGHT
    #define ACT_SHADE ALP_SHADELIGHT
    half4 ActFog(float3 ws) { return AlpFog(ws); }
    half3 ActOut(half3 c) { return RailTone(max(c, 0)); }
#elif defined(_AIR_WAVE)
    #include "../Wave/WaveKit.hlsl"
    #define ACT_SUN WAVE_SUN
    #define ACT_SUNLIGHT WAVE_SUNLIGHT
    #define ACT_SHADE (WAVE_SHADELIGHT * 1.25)
    half4 ActFog(float3 ws) { return WaveFog(ws); }
    half3 ActOut(half3 c) { return c; }
#elif defined(_AIR_ABYSS)
    #include "Alp.hlsl"
    #define ACT_SUN normalize(float3(-.35, .90, .25)) // under the ice light comes down from the cracks
    #define ACT_SUNLIGHT half3(.30, .62, .78)
    #define ACT_SHADE half3(.080, .22, .36)
    half4 ActFog(float3 ws) { float l = length(ws - _WorldSpaceCameraPos); return half4(.012, .085, .175, (1 - exp(-l * .0030)) * .80); } // AbyssAir, inside
    half3 ActOut(half3 c) { return c; }
#else
    #include "Alp.hlsl"
    #define ACT_SUN ALP_SUN
    #define ACT_SUNLIGHT ALP_SUNLIGHT
    #define ACT_SHADE ALP_SHADELIGHT
    half4 ActFog(float3 ws) { return AlpFog(ws); }
    half3 ActOut(half3 c) { return c; }
#endif
