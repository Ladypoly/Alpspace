// The air an act plays in on this mountain (as Shaders/AlpActAir.hlsl has it for the others)
#include "../DragonKit.hlsl"
#define ACT_SUN DR_SUN
#define ACT_SUNLIGHT DR_SUNLIGHT
#define ACT_SHADE DR_SHADELIGHT
half4 ActFog(float3 ws) { return DragonFog(ws); }
half3 ActOut(half3 c) { return DragonKnee(c, .8, .5); }
