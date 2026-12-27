#ifndef ALP_VIEW
#define ALP_VIEW
// How far this camera draws. The game asks for 40 km (HubBuild, page): then everything stands where it stands. But the app's own slider starts at 1000 m and a hand camera has its own end,
// so in a short view the far lands are pulled closer along the line of sight, and the sky with them, to wherever this camera really ends. Nothing may ever reach the far plane: the plain day sky is behind it.
bool AlpLongView() { return _ProjectionParams.z > 5000; }
float AlpShort() { return min(1, _ProjectionParams.z / 1500); } // the short view as a share of the 1500 m the numbers below were made for
float AlpSkyAt(float before) { float f = _ProjectionParams.z; return f > 5000 ? f * .6 : before * min(1, f / 1500); } // where a sky of our own hangs: behind all land, well before the end
// Headsets keep depth in whole steps of 24 bits: 24 km away one step is hundreds of metres, and stars a little in front of their sky take turns with it at every move of the head. So a sky's parts get a depth of their own,
// behind all land (it starts at 35 steps), apart from each other, and well before the game's day sky, which Unity puts at 10.
float4 AlpSkyClip(float4 pos, float steps)
{
#if UNITY_REVERSED_Z
    pos.z = pos.w * steps * 5.9605e-8;
#endif
    return pos;
}
float3 AlpReach(float3 ws, float start, float room, float rate)
{
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v), s = AlpShort(); start *= s;
    return l < start || AlpLongView() ? ws : _WorldSpaceCameraPos + v * ((start + room * s * (1 - exp((start - l) * rate))) / l);
}
#endif
