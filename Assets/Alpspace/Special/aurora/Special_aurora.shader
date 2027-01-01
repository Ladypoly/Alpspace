Shader "Alpspace/Special/Aurora" {
Properties { [NoScaleOffset] _T0 ("0", 2D) = "white" {} [NoScaleOffset] _T1 ("1", 2D) = "white" {} [NoScaleOffset] _T2 ("2", 2D) = "white" {} [NoScaleOffset] _T3 ("3", 2D) = "white" {} [NoScaleOffset] _T4 ("4", 2D) = "white" {} _Half ("Half width, half length, middle", Vector) = (.27, .92, 0, 0) [Toggle] _Own ("One's own board: shows boost, landing, steering", Float) = 0 [Toggle] _Room ("Stands in the gondola, under its lamps", Float) = 0 _Probe ("Lit by the probes round it", Range(0,1)) = 0 [Toggle] _Stunt ("Does specials", Float) = 0 _Still ("Fixed time for pictures, below 0 runs", Float) = -1 _SrcBlend ("", Float) = 1 _DstBlend ("", Float) = 0 _ZWrite ("", Float) = 1 [Enum(Both,0,Front,2)] _Cull ("Faces drawn", Float) = 0 }
SubShader { Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    HLSLINCLUDE
    #include "Assets/Alpspace/Shaders/Alp.hlsl"
    #include "Assets/Alpspace/Shaders/AlpStunt.hlsl"
    #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/AmbientProbe.hlsl" // SampleSH
    CBUFFER_START(UnityPerMaterial) float4 _Half; float _Own, _Room, _Probe, _Stunt, _Still, _DstBlend; CBUFFER_END
    float _AlpOwnBoost, _AlpOwnLand, _AlpOwnHit, _AlpOwnLean; // the ride's graph (tools/RideGraph.cs)
    TEXTURE2D(_T0); SAMPLER(sampler_T0); TEXTURE2D(_T1); SAMPLER(sampler_T1); TEXTURE2D(_T2); SAMPLER(sampler_T2); TEXTURE2D(_T3); SAMPLER(sampler_T3); TEXTURE2D(_T4); SAMPLER(sampler_T4);
    #define TEX(t, uv) SAMPLE_TEXTURE2D(_##t, sampler_##t, uv)
    #define TEXL(t, uv, l) SAMPLE_TEXTURE2D_LOD(_##t, sampler_##t, uv, l)
    #define TEXG(t, uv, a, b) SAMPLE_TEXTURE2D_GRAD(_##t, sampler_##t, uv, a, b)
    #define TIME (_Still < 0 ? _Time.y : _Still)
    #define BOOST (_AlpOwnBoost * _Own)
    #define RING (_Own > .5 ? _Time.y - _AlpOwnLand : 99.)
    #define HIT (_AlpOwnHit * _Own)
    #define LEAN (_AlpOwnLean * _Own)
    #define WIDE 2.
    #define FURWARM float3(1.09, 1.03, .92) // the game's sky is bluer than the lab's
    #define UNROLL [unroll]
    #pragma warning (disable : 4000) // several ways out of one function, all of them give a colour
    #define HALFW _Half.x
    #define HALFL _Half.y
    #define ZC _Half.z
    static float3 gSun; // the sun as the board sees it
    static half3 gLit; // how bright it is here, against the open sky: dark in a tunnel, orange by the lava, as today's boards have it (AlpGear.shader)
    #define SUN gSun
    #define SUNC ((_Room > .5 ? half3(.82, .59, .38) : half3(1.05, .86, .62)) * gLit)
    #define SKYLO ((_Room > .5 ? half3(.20, .12, .07) : half3(.42, .46, .58)) * gLit)
    #define SKYHI ((_Room > .5 ? half3(.22, .20, .21) : half3(.36, .48, .72)) * gLit)
#ifndef FURWARM
#define FURWARM 1.
#endif
#ifndef UNROLL
#define UNROLL
#endif
#ifndef WIDE
#define WIDE 1.   // pictures that go above 1 are kept at half brightness in the game
#endif
// Shared by the lab (Blender, GLSL) and Unity (HLSL). Only what both languages know: no matrices, no "= 0" for vectors, floats written with a dot.
struct In { float3 p; float3 n; float4 t; float2 uv; float4 c; float3 v; };   // place in the board's own space, normal, tangent, picture place, vertex colours, direction to the eye
half3 AlpLit(half3 col, half3 n, half3 v, half gloss) {   // the game's sun and sky, as the boards have them
    half d = saturate(dot(n, SUN) * .9 + .1); half3 l = SUNC * d + lerp(SKYLO, SKYHI, n.y * .5 + .5); half3 h = normalize(v + SUN); half f = 1. - saturate(dot(n, v)); f *= f; f *= f;
    half s = saturate(dot(n, h)); s *= s; s *= s; s *= s; s *= s; s *= s; return col * l + gloss * (SUNC * s * 1.3 + f * half3(.35, .45, .60)); }
half Rim(half3 n, half3 v) { half f = 1. - saturate(dot(n, v)); return f * f * f; }
float2 Turn(float2 p, float a) { float s = sin(a), c = cos(a); return float2(c * p.x - s * p.y, s * p.x + c * p.y); }
float3 Bump(In i, float3 m) { float3 b = cross(i.n, i.t.xyz) * i.t.w; return normalize(i.t.xyz * m.x + b * m.y + i.n * m.z); }
half3 Hue(half a) { return .5 + .5 * cos(6.2832 * (a + half3(0., .33, .67))); }
float3 IntoIce(float3 v, float3 n, float eta) { float c = dot(n, v); float k = 1. - eta * eta * (1. - c * c); return -v * eta + n * (eta * c - sqrt(max(k, 0.))); }   // the ray bent into the ice
half3 Around(half3 r) { half3 c = lerp(half3(.50, .50, .58), half3(.16, .30, .66), smoothstep(.0, .75, r.y)); c = lerp(c, half3(1.05, .86, .74), smoothstep(.16, .0, abs(r.y - .04))); c = lerp(c, half3(.56, .54, .62), smoothstep(.0, -.35, r.y)); half s = saturate(dot(r, SUN)); s *= s; s *= s; s *= s; s *= s; return c + half3(1.9, 1.5, 1.0) * s * s; }   // snow, horizon, sky and sun as a mirror sees them
half3 Mirror(half3 n, half3 v) { return Around(n * (2. * dot(n, v)) - v); }
float3 Inside(In i, float eta, float flat_) { float3 d = IntoIce(i.v, normalize(i.n), eta); return d / max(abs(d.y), flat_) * (d.y > 0. ? -1. : 1.); }
half3 CornerLight(half3 n) { return SUNC * saturate(dot(n, SUN) * .9 + .1) + lerp(SKYLO, SKYHI, n.y * .5 + .5); }   // the same light, once a corner
// Polar Lights: curtains of light that wander inside clear ice, and thin ones that rise from it. T0 curtains from above (line, veil, hue, noise), T1 frost, cracks, ridges, grain.
void Move(inout float3 p, inout float3 n, inout float2 u, inout float4 c) { if (c.x > .8) { float a = u.y * u.y; p += n * (sin(u.x * 11. - TIME * .9) * .016 + sin(u.x * 23. + TIME * .6) * .007) * a; } }

#ifdef CHEAP
#define DEEP 2
#else
#define DEEP 5
#endif
float3 Polar(float h) { float3 a = lerp(half3(.04, 1.35, .42), half3(.05, .95, 1.05), smoothstep(.10, .38, h)); a = lerp(a, half3(.22, .42, 1.75), smoothstep(.38, .60, h)); return lerp(a, half3(.95, .20, 1.45), smoothstep(.60, .92, h)); }
float4 Look(In i) {
    if (i.c.y > .5) { float x = abs(i.uv.y * 2. - 1.); float3 w = AlpLit(half3(.035, .07, .14), i.n, i.v, .2); float g = smoothstep(.72, .66, x) * smoothstep(.40, .46, x); return float4(w + Polar(frac(i.uv.x * 2.2 - TIME * .06) * .9) * g * .9, 1.); }
    if (i.c.x > .8) {   // risen curtains
        float t = i.uv.y, u = i.uv.x + sin(i.uv.x * 7. + TIME * .35) * .03; float r1 = TEX(T1, float2(u * 1.3 - TIME * .008, t * .04 + .2)).w, r2 = TEX(T1, float2(u * .45 + TIME * .011, .63 + t * .03)).x; float ray = smoothstep(.22, .80, r1 * .5 + r2 * .5); float hi = .45 + .55 * r2; float body = exp(-t * 2.6 / hi) * smoothstep(1., .55, t); float hem = smoothstep(.0, .05, t) * exp(-t * 9.);
        float face = .55 + .45 * (1. - abs(dot(i.n, i.v))); float a = saturate((body * (.30 + 1.0 * ray) + hem * .45) * face) * i.c.z; half3 c = Polar(saturate(i.c.w * .55 + t * .75 + .14 * sin(i.uv.x * 6. + TIME * .22))); return float4(c * a * 1.05, a * .80); }
    float f = 1. - saturate(dot(i.n, i.v)); float4 fr = TEX(T1, i.p.xz * 3.1 + i.p.y * 1.7);
    if (i.c.x > .4) { float3 w = AlpLit(lerp(half3(.62, .78, .90), half3(.92, .96, 1.), fr.x), normalize(i.n + (fr.xyz - .5) * .5), i.v, .2); return float4(w, 1.); }
    float3 n = normalize(i.n + (float3(fr.x, fr.z, fr.w) - .5) * .10); float3 d = IntoIce(i.v, n, .76); d /= max(abs(d.y), .30);
    half3 sum = half3(.0, .0, .0); float w = 1.; float2 s = float2(1. / .74, 1. / 1.9); float h0 = i.c.z * .22 - .11;
    UNROLL for (int k = 0; k < DEEP; k++) { float t = .006 + .021 * float(k) * 5. / float(DEEP); float2 q = (i.p.xz + d.xz * t) * s; q.x += .5 + .030 * sin(q.y * 12. + TIME * .45) + (i.c.w - .5) * .22; q.y += TIME * .012; float4 a = TEX(T0, q); sum += Polar(saturate(a.z * .92 + h0 + .05 * float(k))) * (a.x * 2.1 + a.y * a.y * .55) * w; w *= .80; } sum *= 1. + .55 * (5. / float(DEEP) - 1.);
    float2 bq = (i.p.xz + float2(-d.x, d.z) * .16) * s; bq.y += TIME * .012; bq.x += .5; float4 b = TEX(T0, bq); sum += Polar(saturate(b.z * .92 + h0)) * b.y * b.y * .45;   // seen again in the far wall
    float breath = .82 + .18 * sin(TIME * .8 + i.c.w * 6.28); sum *= breath * (1. + .8 * BOOST);
    float3 deep = lerp(half3(.006, .028, .085), half3(.020, .105, .215), saturate(i.n.y * .5 + .5)); half3 col = deep * (SUNC * .5 + SKYHI) + sum * .78;
    float ex = min(i.uv.x, 1. - i.uv.x); float line_ = smoothstep(.045, .0, ex) * .8 + smoothstep(.16, .0, ex) * .22; half3 ice = AlpLit(half3(.62, .84, .96), n, i.v, 0.); float frost = saturate(line_ + fr.y * .34 + smoothstep(.66, .90, fr.x) * .26 * saturate(i.n.y) + f * f * .30); col = lerp(col, ice, frost * .58);
    return float4(col + AlpLit(half3(0., 0., 0.), n, i.v, .42), 1.);
}

    #ifdef SHADER_API_MOBILE
// Polar Lights, cheap: two depths of light, worked out at the corners.
void Pre(In i, out float4 a, out float4 b) {
    float3 d = IntoIce(i.v, i.n, .76); d /= max(abs(d.y), .30); float2 s = float2(1. / .74, 1. / 1.9); float2 q = i.p.xz + d.xz * .018, r = i.p.xz + d.xz * .070; q *= s; r *= s; q.x += .5 + .03 * sin(q.y * 12. + TIME * .45) + (i.c.w - .5) * .22; r.x += .5 + .03 * sin(r.y * 12. + TIME * .45) + (i.c.w - .5) * .22; q.y += TIME * .012; r.y += TIME * .012;
    a = float4(q, r); float f = 1. - saturate(dot(i.n, i.v)); b = float4(CornerLight(i.n), f); }
half3 Pole(half h) { return lerp(lerp(half3(.05, 1.25, .60), half3(.18, .50, 1.60), smoothstep(.20, .55, h)), half3(.95, .20, 1.45), smoothstep(.55, .92, h)); }
float4 Lite(In i, float4 a, float4 b) {
    half f = b.w; half3 l = b.xyz;
    if (i.c.y > .5) { half x = abs(i.uv.y * 2. - 1.); return float4(half3(.035, .07, .14) * l + Pole(frac(i.uv.x * 2.2 - TIME * .06) * .9) * step(abs(x - .56), .12), 1.); }
    if (i.c.x > .8) { half t = i.uv.y; half r = TEX(T1, float2(i.uv.x * 1.3 - TIME * .008, .2)).w; half k = saturate((1. - t) * (1. - t) * smoothstep(0., .06, t) * (.25 + smoothstep(.25, .8, r)) * i.c.z); return float4(Pole(i.c.w * .55 + t * .75) * k * 1.05, k * .8); }
    if (i.c.x > .4) return float4(half3(.80, .88, .95) * l, 1.);
    half4 s = TEX(T0, a.xy), t = TEX(T0, a.zw); half h = i.c.z * .22 - .11; half3 sum = Pole(saturate(s.z * .92 + h)) * (s.x * 2.6 + s.y * s.y * .8) + Pole(saturate(t.z * .92 + h + .12)) * (t.x * 1.6 + t.y * t.y * .8); sum *= .9 + .7 * BOOST;
    half ex = min(i.uv.x, 1. - i.uv.x); half frost = saturate(smoothstep(.05, .0, ex) * .8 + f * f * .32 + .06); half3 col = half3(.013, .066, .150) * 1.3 + sum * .85; return float4(lerp(col, half3(.62, .84, .96) * l, frost * .58) + half3(.35, .45, .60) * f * f * f * f * .4, 1.);
}

    #endif

    struct A { float4 vertex : POSITION; float3 normal : NORMAL; float4 tangent : TANGENT; float4 color : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
    float3 Place(inout float3 p, inout float3 n) { Stunt q = (Stunt)0; float3 w = TransformObjectToWorld(p); if (_Stunt > .5 && StuntOn(q)) { StuntBoard(q, p, n, true); w = StuntWorld(q, p); } return w; }
    float3 Calm(float3 c) { float p = max(max(c.r, c.g), max(c.b, 1e-4)); return p > .76 ? c * ((1 - .0576 / (p - .52)) / p) : c; } // the game's camera has no curve of its own: bright colours come to rest below white and keep their hue
    // from the scene into the board's own space. In a special the object's scale is no size but three numbers (AlpStunt.hlsl): it stays out of this
    float3x3 Axes(out float3 size) { float4x4 w = GetObjectToWorldMatrix(); float3 X = float3(w._m00, w._m10, w._m20), Y = float3(w._m01, w._m11, w._m21), Z = float3(w._m02, w._m12, w._m22); size = max(float3(length(X), length(Y), length(Z)), 1e-4); X /= size.x; Y /= size.y; Z /= size.z; if (size.x > 8 && size.y > 5.5) size = 1; return float3x3(X, Y, Z); }
    float3 Sun() { float3 size; float3x3 m = Axes(size); return normalize(mul(m, _Room > .5 ? normalize(m[1] + float3(0, 1.1, 0)) : ALP_SUN)); }
    float3 Eye() { float3 size; float3x3 m = Axes(size); return mul(m, GetCameraPositionWS() - TransformObjectToWorld(float3(0, 0, 0))) / size; }
    half3 Lit(float3 n) { float3 size; half3 w = mul(n, Axes(size)), open = half3(1.05, .86, .62) * saturate(dot(w, ALP_SUN) * .9 + .1) + lerp(half3(.42, .46, .58), half3(.36, .48, .72), w.y * .5 + .5); return lerp(half3(1, 1, 1), min(max(SampleSH(w), 0) * 1.25 / open, 1.6), _Probe * .82); }
    ENDHLSL
    Pass { Blend [_SrcBlend] [_DstBlend] ZWrite [_ZWrite] Cull [_Cull]
        HLSLPROGRAM
        #pragma target 3.5
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; float3 n : TEXCOORD1; float4 t : TEXCOORD2; float2 uv : TEXCOORD3; float4 c : TEXCOORD4; float3 eye : TEXCOORD5; half4 fog : TEXCOORD6; half3 lit : TEXCOORD7;
        #ifdef SHADER_API_MOBILE
            float4 wa : TEXCOORD8; half4 wb : TEXCOORD9;
        #endif
        UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = i.normal; float2 u = i.uv; float4 c = i.color; Move(p, n, u, c); o.p = p; o.n = n; o.t = i.tangent; o.uv = u; o.c = c; float3 n0 = n, ws = Place(p, n); o.eye = Eye(); o.pos = TransformWorldToHClip(ws); o.fog = AlpFog(ws) * (1 - _Room); o.lit = Lit(n0);
        #ifdef SHADER_API_MOBILE
            gLit = o.lit; In q; q.p = o.p; q.n = normalize(o.n); q.t = o.t; q.uv = u; q.c = c; q.v = normalize(o.eye - o.p); gSun = Sun(); Pre(q, o.wa, o.wb);
        #endif
            return o; }
        half4 frag(V v) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v); gSun = Sun(); gLit = v.lit; In i; i.p = v.p; i.v = normalize(v.eye - v.p); i.n = normalize(v.n); i.t = float4(normalize(v.t.xyz - i.n * dot(v.t.xyz, i.n) + 1e-6), v.t.w); i.uv = v.uv; i.c = v.c; 
        #ifdef SHADER_API_MOBILE
            float4 o = Lite(i, v.wa, v.wb);
        #else
            float4 o = Look(i);
        #endif
            o.rgb = Calm(o.rgb); return half4(lerp(o.rgb, v.fog.rgb * (_DstBlend > .5 ? o.a : 1), v.fog.a), saturate(o.a)); }
        ENDHLSL }
    Pass { Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R Cull [_Cull]
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = i.normal; float2 u = i.uv; float4 c = i.color; Move(p, n, u, c); o.pos = TransformWorldToHClip(Place(p, n)); return o; }
        half4 frag(V i) : SV_Target { return i.pos.z; }
        ENDHLSL }
} }
