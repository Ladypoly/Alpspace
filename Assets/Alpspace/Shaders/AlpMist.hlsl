// The snowstorm round the cable car: one colour for every direction, so whatever drives into it is gone without an edge.
#ifndef ALP_MIST_INCLUDED
#define ALP_MIST_INCLUDED
#include "Alp.hlsl"
half3 AlpMist(half3 d)
{
    half up = d.y * .5 + .5, s = saturate(dot(d, ALP_SUN) * .5 + .5); s *= s; s *= s;
    return lerp(half3(.38, .46, .61), half3(.70, .775, .885), up) + half3(.20, .115, .02) * s * s; // a paler, warmer patch where the sun is
}
// The storm that hides the change from one car to the other. All of it is set for all shaders at once by the graph of tools/TripBuild.cs
float _AlpMist; // how much of the car is in the storm: 0 none, 1 all of it, and no light of the place comes in
float4 _AlpTube; // where the storm begins and ends, seen from the middle of the car (metres, + is ahead), the way gone, how solid it is
float _AlpWay; // metres gone since the ride began: whatever goes by outside hangs on this, so it speeds up and brakes with the car. Starts again after 2200
float _AlpSway; // the car shaken by a mast or a jerk: how far the straps swing on top of what they always do
#define AlpWhite half3(.60, .68, .80) // what the windows let in inside the storm: as on the ride
// The fog and all that streams past in it exist only for who sits in the car. From a mountain the dome was a pale ball in the sky.
float4 AlpOnlyInside(float4 pos) { float3 o = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23) - _WorldSpaceCameraPos; return dot(o, o) > 110.0 * 110.0 ? float4(2, 2, 2, 1) : pos; }
#endif
