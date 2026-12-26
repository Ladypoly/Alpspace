// The air an act plays in on Moon Drop (as Shaders/AlpActAir.hlsl has it for the others): none, a white sun, black shade with a little of the snow's light
#include "../MoonKit.hlsl"
#define ACT_SUN MOON_SUN
#define ACT_SUNLIGHT MOON_SUNLIGHT
#define ACT_SHADE half3(.125, .115, .165)
half4 ActFog(float3 ws) { return MoonAir(ws); }
half3 ActOut(half3 c) { return MoonKnee(c, .8, .5); }
