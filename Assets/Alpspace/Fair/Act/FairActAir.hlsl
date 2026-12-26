// The air an act plays in on this mountain (as Shaders/AlpActAir.hlsl has it for the others)
#include "../FairKit.hlsl"
#define ACT_SUN FAIR_MOON
#define ACT_SUNLIGHT (FAIR_MOONLIGHT * 1.1 + half3(.16, .10, .05))
#define ACT_SHADE (FAIR_SHADE + FAIR_LAMPLIGHT * .28)
half4 ActFog(float3 ws) { half4 f = FairFog(ws); f.a *= .7; return f; }
half3 ActOut(half3 c) { return c; }
