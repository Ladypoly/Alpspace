// The snowstorm round the cable car: one colour for every direction, so whatever drives into it is gone without an edge.
#ifndef ALP_MIST_INCLUDED
#define ALP_MIST_INCLUDED
#include "Alp.hlsl"
half3 AlpMist(half3 d)
{
    half up = d.y * .5 + .5, s = saturate(dot(d, ALP_SUN) * .5 + .5); s *= s; s *= s;
    return lerp(half3(.38, .46, .61), half3(.70, .775, .885), up) + half3(.20, .115, .02) * s * s; // a paler, warmer patch where the sun is
}
#define ALP_CAR_SPEED 6 // metres a second; everything outside goes by at this pace
#endif
