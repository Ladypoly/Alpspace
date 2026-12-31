// A special under way: what the board's graph says about it (tools/RideGraph.cs, Board) and where that puts a point of the board or of its prop (AlpUber.hlsl).
// The object's scale carries the numbers and the shader takes them out again, as in AlpBoost.shader: x = 8 + the move + (2 for its own rider + 1 for skis + the slope from -1 to 1 as 0 to .98) / 4,
// y = 6 + how far it is, z = 5 + for the cable car where the ride goes in turns, for the others how far the snow is, in eighths of a metre. Any object of an ordinary size has no special.
#ifndef ALP_STUNT_INCLUDED
#define ALP_STUNT_INCLUDED
#include "AlpUber.hlsl"
struct Stunt { float m, s, own, skis, wind, room; float3 down; float3x3 turn; float3 at; };
bool StuntOn(out Stunt q) {
    float4x4 w = GetObjectToWorldMatrix(); float3 X = float3(w._m00, w._m10, w._m20), Y = float3(w._m01, w._m11, w._m21), Z = float3(w._m02, w._m12, w._m22), size = max(float3(length(X), length(Y), length(Z)), 1e-4);
    X /= size.x; Y /= size.y; Z /= size.z; q.turn = float3x3(X.x, Y.x, Z.x, X.y, Y.y, Z.y, X.z, Y.z, Z.z); q.at = float3(w._m03, w._m13, w._m23);
    q.m = floor(size.x - 8); float k = frac(size.x) * 4, e = saturate((size.z - 5.01) / .98); q.own = step(2, k); k -= q.own * 2; q.skis = step(1, k); k = (k - q.skis) / .98 * 2 - 1; q.s = saturate(size.y - 6);
    bool cable = abs(q.m - 4) < .5; q.wind = cable ? e : 0; q.room = cable ? max(1, distance(GetCameraPositionWS(), q.at) / 28) : e * 8;
    float3 up = float3(X.y, Y.y, Z.y), way = cable ? float3(sin(e * 6.2831853), 0, cos(e * 6.2831853)) : float3(0, -up.z, up.y); way -= up * dot(way, up); way /= max(length(way), 1e-3); // seen from the board: the world's up, and level ahead
    q.down = -(up * sqrt(saturate(1 - k * k)) + way * k);
    return size.x > 8.5 && size.y > 5.5 && size.z > 4.5;
}
void Beside(float3 n, out float3 t, out float3 u) { t = normalize(cross(n, abs(n.x) < .7 ? float3(1, 0, 0) : float3(0, 1, 0))) * .004; u = cross(n, t); }
float3 Facing(float3 o, float3 x, float3 y, float3 n) { float3 c = cross(x - o, y - o); float l = length(c); return l > 1e-12 ? c / l : n; }
void StuntBoard(Stunt q, inout float3 p, inout float3 n, bool lit) {
    float3 o = AlpUberBoard(p, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room);
    if (lit) { float3 t, u; Beside(n, t, u); n = Facing(o, AlpUberBoard(p + t, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room), AlpUberBoard(p + u, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room), n); }
    p = o;
}
void StuntProp(Stunt q, float2 a, float2 b, float2 c, inout float3 p, inout float3 n, bool lit) {
    float3 o = AlpUberProp(p, a, b, c, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room);
    if (lit) { float3 t, u; Beside(n, t, u); n = Facing(o, AlpUberProp(p + t, a, b, c, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room), AlpUberProp(p + u, a, b, c, q.m, q.s, q.own, q.skis, q.wind, q.down, q.room), n);
        if (q.m < 1.5 && q.own > .5 && abs(a.x - 2) > .5) n = n * .3 + float3(0, .7, 0); } // the fur right before one's own eyes: soft light from above
    p = o;
}
float3 StuntWorld(Stunt q, float3 p) { return mul(q.turn, p) + q.at; }
#endif
