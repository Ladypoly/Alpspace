// The board TRICK SCHOOL (tools/school/, tools/SchoolBuild.cs): what the page said, where everything lies, and the light on it. No bake: light from above and below, the sun from one side, the two lamps.
// The graph sets the numbers (RideGraph.SaveSchool), page/src/school.ts sends them; _Table says where each thing lies for a page and a kind of player.
#ifndef ALP_SCHOOL_INCLUDED
#define ALP_SCHOOL_INCLUDED
#include "Alp.hlsl"
float _SchoolPage, _SchoolPick, _SchoolDone, _SchoolShut, _SchoolKeys, _SchoolClip, _SchoolArrow, _SchoolMine, _SchoolIcons, _SchoolSteer, _SchoolSteady, _SchoolRadio, _SchoolCareer;
float _SchoolAt; // 0 to 2: the trick runs, twice; from 2 on it runs to its resting moment and stands
TEXTURE2D_FLOAT(_Table);
float4 Tab(float x, float y) { return LOAD_TEXTURE2D_LOD(_Table, int2(x + .5, y + .5), 0); }
float Bit(float set, float n) { return fmod(floor((set + .5) / exp2(n)), 2); }
#define GOLD half3(1, .552, .0296)
#define CREAM half3(1, .905, .730)
#define INK half3(.0052, .0070, .0176)
half3 SchoolLight(float3 p, float3 n) {
    half3 l = lerp(half3(.52, .50, .52), half3(.86, .90, 1.0), n.y * .5 + .5) + half3(.44, .38, .28) * saturate(dot(n, float3(-.3792, .6187, -.6886)));
    for (int i = 0; i < 2; i++) { float3 d = p - float3(i ? 1.43 : -1.43, .93, -.33); float r = dot(d, d); l += half3(.34, .22, .09) * saturate(-dot(d, n)) / (sqrt(r + 1e-6) * (1 + r * 9)); }
    return lerp(l, l * half3(.62, .44, .46), _AlpMood);
}
#endif
