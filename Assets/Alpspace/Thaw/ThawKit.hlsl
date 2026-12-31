#ifndef THAW_KIT
#define THAW_KIT
// First Thaw: the one height field everything stands on, and the long view. Heights and places are metres in the course's own space; its zero is where _ThawAt says.
#include "../Shaders/Alp.hlsl"
TEXTURE2D_FLOAT(_Height); TEXTURE2D_FLOAT(_FarHeight);
TEXTURE2D(_Cover); SAMPLER(sampler_Cover); TEXTURE2D(_Light); SAMPLER(sampler_Light);
#define FIELD float2(-1536, -768)
#define FIELD_N int2(769, 1537)
#define FIELD_SIZE float2(3072, 6144)
#define FARLAND float2(-16384, -14080)
#define FARLAND_SIZE (32.0 * 1023)
#define THAW_LIGHT 1.25
#define PEAK_R0 47.0
#define PEAK_R1 690.0
#define PEAK_TURN 1.466
#define LAKE_Y -1345.0

float3 ThawAt() { return float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23); }
// between the eyes, so both eyes get the same ground
float3 ThawHead() {
#if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
#else
    return _WorldSpaceCameraPos;
#endif
}
// a point written 4000 m too low is open: a tunnel goes in there (tools/ThawBuild.cs Dug). Everybody still gets its real height
float FieldAt(int2 p) { float y = _Height.Load(int3(clamp(p, 0, FIELD_N - 1), 0)).r; return y < -3000 ? y + 4000 : y; }
bool FieldOpen(float2 xz) { return _Height.Load(int3(clamp((int2)round((xz - FIELD) / 4), 0, FIELD_N - 1), 0)).r < -3000; }
// the ground exactly as its collider has it
float Field(float2 xz) {
    float2 u = (xz - FIELD) / 4; int2 i = floor(u); float2 f = u - i;
    float a = FieldAt(i), d = FieldAt(i + 1), b = FieldAt(i + (f.x > f.y ? int2(1, 0) : int2(0, 1)));
    return f.x > f.y ? a + (b - a) * f.x + (d - b) * f.y : a + (b - a) * f.y + (d - b) * f.x;
}
float Farland(float2 xz) {
    float2 u = clamp((xz - FARLAND) / 32, 0, 1022.99); int2 i = floor(u); float2 f = u - i;
    float a = _FarHeight.Load(int3(i, 0)).r, b = _FarHeight.Load(int3(i + int2(1, 0), 0)).r, c = _FarHeight.Load(int3(i + int2(0, 1), 0)).r, d = _FarHeight.Load(int3(i + 1, 0)).r;
    return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
}
float Ground(float2 xz) {
    float2 u = (xz - FIELD) / 4;
    float y; if (all(u >= 0) && all(u <= FIELD_N - 1)) y = FieldAt((int2)round(u)); else y = Farland(xz);
    return y;
}
// The peak behind the hut is a mesh of its own (tools/thaw_peak.py): under it the ground stays far below. The same line stands in that file.
float PeakRoom(float2 xz) { float r = length(xz), turn = abs(atan2(xz.x, -xz.y)); return smoothstep(PEAK_R0 + 10, PEAK_R0 + 34, r) * (1 - smoothstep(PEAK_R1 - 60, PEAK_R1 - 20, r)) * (1 - smoothstep(PEAK_TURN - .10, PEAK_TURN - .03, turn)); }
float2 FieldUV(float2 xz) { return (xz - FIELD) / FIELD_SIZE; }
// Headsets stop drawing at 1500 m. What lies further off is pulled closer along the line of sight: it covers the same place in the picture and keeps its order.
float3 ThawReach(float3 ws) { return AlpReach(ws, 900, 540, .00028); }
half4 ThawFog(float3 ws) {
    float3 v = ws - _WorldSpaceCameraPos; float l = length(v);
    half a = 1 - exp(-l * .000040 - l * l * 3.6e-9);
    return half4(AlpHaze(v / max(l, .01)), a * .92);
}
half3 ThawLight(float2 xz) { return SAMPLE_TEXTURE2D(_Light, sampler_Light, FieldUV(xz)).rgb * THAW_LIGHT; }
half3 ThawLightV(float2 xz) { return SAMPLE_TEXTURE2D_LOD(_Light, sampler_Light, FieldUV(xz), 0).rgb * THAW_LIGHT; }
float2 Hash2(float2 p) { float3 q = frac(p.xyx * float3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return frac((q.xx + q.yz) * q.zy); }
#endif
