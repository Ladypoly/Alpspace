// The cable car's picture sheet: colour, and a second picture with red roughness, green and alpha the slope, blue metal. No tangents in the mesh: they come from the screen.
#ifndef ALP_SHEET_INCLUDED
#define ALP_SHEET_INCLUDED
TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Surface); SAMPLER(sampler_Surface);
#define ALP_GLOW .9883 // the sheet's topmost strip shines by itself
struct AlpSurface { half3 color, n; half rough, metal; };
AlpSurface AlpSheet(float2 uv, float3 at, half3 n)
{
    AlpSurface s; s.color = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv).rgb; half4 t = SAMPLE_TEXTURE2D(_Surface, sampler_Surface, uv); s.rough = t.r; s.metal = t.b;
    half2 k = t.ag * 2 - 1; float3 px = ddx(at), py = ddy(at); float2 ux = ddx(uv), uy = ddy(uv);
    float3 a = cross(py, n), b = cross(n, px), T = a * ux.x + b * uy.x, B = a * ux.y + b * uy.y; float m = rsqrt(max(max(dot(T, T), dot(B, B)), 1e-20)) * (dot(cross(px, py), n) < 0 ? -1 : 1);
    s.n = normalize(n * sqrt(saturate(1 - dot(k, k))) + T * m * k.x + B * m * k.y); return s;
}
// How much a surface mirrors, by angle and roughness (Karis' fit)
half3 AlpMirror(half3 f0, half rough, half nv) { half4 r = rough * half4(-1, -.0275, -.572, .022) + half4(1, .0425, 1.04, -.04); half a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; half2 q = half2(-1.04, 1.04) * a + r.zw; return f0 * q.x + q.y; }
half AlpGlint(half3 n, half3 v, half3 l, half rough) { half3 h = normalize(v + l); half a = max(rough * rough, .012), nh = saturate(dot(n, h)), d = nh * nh * (a * a - 1) + 1; half lh = max(dot(l, h), .1); return min(a * a / (d * d * lh * lh * (rough * 4 + 2)), 40); }
#endif
