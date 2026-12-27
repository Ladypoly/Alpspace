// The snowstorm round the cable car: one colour for every direction, so whatever drives into it is gone without an edge.
#ifndef ALP_MIST_INCLUDED
#define ALP_MIST_INCLUDED
#include "Alp.hlsl"
half3 AlpMist(half3 d)
{
    half up = d.y * .5 + .5, s = saturate(dot(d, ALP_SUN) * .5 + .5); s *= s; s *= s;
    return lerp(half3(.38, .46, .61), half3(.70, .775, .885), up) + half3(.20, .115, .02) * s * s; // a paler, warmer patch where the sun is
}
float _AlpMist; // the fog right outside the panes while the car changes place: 0 none, 1 nothing else to see. Set for all shaders at once by the graphs
#define AlpWhite half3(.80, .86, .95)
#define ALP_CAR_SPEED 6 // metres a second; everything outside goes by at this pace
// The fog and all that streams past in it exist only for who sits in the car. From a mountain the dome was a pale ball in the sky.
float4 AlpOnlyInside(float4 pos) { float3 o = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23) - _WorldSpaceCameraPos; return dot(o, o) > 110.0 * 110.0 ? float4(2, 2, 2, 1) : pos; }
#endif
