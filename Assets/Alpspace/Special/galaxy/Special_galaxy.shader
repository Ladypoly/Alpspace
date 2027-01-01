Shader "Alpspace/Special/Galaxy" {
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
// Galaxy: a spiral turning deep under the surface, stars at three depths, a planet and a comet. T0 rim colour + where the sky shows, T1 relief, cracks, heat, T2 round spiral, T3 stars + noise, T4 planet.
void Move(inout float3 p, inout float3 n, inout float2 u, inout float4 c) { if (c.x > .75) { float a = saturate(u.y); p += n * sin(u.y * 9. - TIME * 1.6) * .006 * a; p.y += sin(u.y * 5. - TIME * 1.1) * .010 * a; } }

float4 Look(In i) {
    if (i.c.y > .5) { float3 w = lerp(half3(.86, .84, .80), half3(1., .26, .06), smoothstep(.62, .66, abs(i.uv.y * 2. - 1.))); w *= .84 + .16 * sin(i.uv.x * 900.); return float4(AlpLit(w, i.n, i.v, .1), 1.); }
    float f = 1. - saturate(dot(i.n, i.v));
    if (i.c.x > .75) {   // coma and tail
        if (dot(i.n, i.v) < 0.) return half4(0., 0., 0., -1.);
        float a = saturate(i.uv.y), front = saturate(-i.uv.y * 11.); float s1 = TEX(T3, float2(i.uv.x * 2., i.uv.y * .8 - TIME * .16)).w, s2 = TEX(T3, float2(i.uv.x * 5. + .3, i.uv.y * 1.3 - TIME * .24)).w; float s = smoothstep(.34, .78, s1 * .55 + s2 * .45 + .16 * (1. - a));
        float soft = saturate((1. - f) * 1.5); float headz = 1. - smoothstep(.02, .16, a); float d = saturate(s * (1. - .88 * headz) + .02 * headz) * soft * (1. - smoothstep(.60, 1., a)) + headz * f * f * .9 * smoothstep(1., .80, f) * .7; half3 c = lerp(lerp(half3(.55, 1.15, 1.7), half3(.16, .62, 1.7), smoothstep(0., .30, a)), half3(.42, .22, 1.5), smoothstep(.30, .9, a)); return float4(c * d, d * .85); }
    if (i.c.x > .55 && i.c.x < .65) { float k = TEX(T3, i.n.xy * .45 + i.n.z * .2).w; half3 c = lerp(half3(.012, .016, .035), half3(.045, .065, .12), smoothstep(.40, .65, k)); return float4(AlpLit(c, i.n, i.v, 0.) + half3(.35, .85, 1.35) * (f * f * f * .9 + .5 * smoothstep(.62, .80, k)), 1.); }
    if (i.c.x > .35 && i.c.x < .45) {   // rings
        float r = i.uv.x; float g = TEX(T3, float2(r * .9 + .13, .37)).w * .6 + TEX(T3, float2(r * 2.7, .71)).w * .4; float gap = smoothstep(.02, .05, abs(r - .60)) * smoothstep(.0, .04, r) * smoothstep(1., .96, r); float grain = TEX(T3, float2(i.uv.y * 9. + TIME * .02, r * 1.5)).w; if (gap * (.25 + g + grain * .5) < .55) return half4(0., 0., 0., -1.);
        half3 c = lerp(half3(.62, .36, .30), half3(1., .86, .62), smoothstep(.3, .7, g)) * (.7 + .5 * grain); float3 n = dot(i.n, i.v) < 0. ? -i.n : i.n; return float4(AlpLit(c, half3(0., 1., 0.), i.v, 0.) * .95 + c * .10, 1.); }
    if (i.c.x > .15 && i.c.x < .25) { float2 u = float2(i.uv.x + TIME * .018, i.uv.y); float4 a = TEX(T4, u + float2((TEX(T3, float2(i.uv.x * 2. + TIME * .010, i.uv.y * 3.)).w - .5) * .03, 0.)); half3 c = a.xyz * (.80 + .4 * a.w); float3 l = AlpLit(c, i.n, i.v, .10); return float4(l + half3(1.2, .52, .30) * f * f * f * (.35 + .65 * saturate(dot(i.n, SUN) + .4)), 1.); }
    if (i.c.x > .65 && i.c.x < .75) { float k = TEX(T3, i.p.zy * 6.).w, m = TEX(T3, i.p.zy * 17. + i.p.x * 8.).w; half3 c = lerp(half3(.30, .27, .40), half3(.80, .77, .86), smoothstep(.35, .7, k * .6 + m * .4)); return float4(AlpLit(c, i.n, i.v, .05), 1.); }
    if (i.c.x > .25 && i.c.x < .35) {   // the broken planet's inside: shells, and a core that lies behind the surface
        float r = length(i.uv); float2 q = i.uv - i.v.zy / max(abs(i.v.x), .35) * .35; float rc = length(q); float k = TEX(T3, i.uv * .9 + float2(TIME * .010, 0.)).w; float e = r + (k - .5) * .16; half3 c = lerp(half3(1.6, .62, .14), half3(.62, .10, .05), smoothstep(.45, .62, e)); c = lerp(c, half3(.12, .035, .05), smoothstep(.72, .80, e)); c = lerp(c, half3(3.2, 2.3, 1.1), smoothstep(.42, .20, rc) * smoothstep(.75, .5, r)); return float4(c * (.80 + .4 * k), 1.); }
    // rim and sky
    float4 a = TEX(T0, i.uv), b = TEX(T1, i.uv); float2 m = b.xy * 2. - 1.; float3 n = Bump(i, normalize(float3(m, sqrt(max(.05, 1. - dot(m, m)))))); float in_ = smoothstep(.55, .75, a.w);
    float wave = .5 + .5 * sin(length(i.p.xz * float2(2.2, 1.)) * 7. - TIME * .9); half3 rock = AlpLit(a.xyz, n, i.v, .06); float cr = b.z * b.z; rock += lerp(half3(.45, .12, 1.3), half3(1.6, .70, .22), b.w) * cr * (.55 + .85 * wave);
    float3 d = IntoIce(i.v, half3(0., 1., 0.), .80); d /= -min(d.y, -.42); float2 g0 = ddx(i.p.xz), g1 = ddy(i.p.xz);
    float2 S = float2(HALFW, HALFL); float2 p2 = i.p.xz + d.xz * .16; p2.y -= ZC; float2 e = p2 / S; float rr = length(e); p2 -= d.xz * .09 * smoothstep(.1, .9, rr); e = Turn(p2 / S, TIME * .10); float2 k0 = g0 / S * .5, k1 = g1 / S * .5; float4 mid = TEXG(T2, e * .47 + .5, k0, k1);
#ifdef CHEAP
    half3 mist = half3(0., 0., 0.), s1 = half3(0., 0., 0.), s3 = half3(0., 0., 0.), s2 = TEXG(T3, (i.p.xz + d.xz * .11) * 1.7 + .37, g0 * 1.7, g1 * 1.7).xyz;
#else
    float2 e2 = Turn((i.p.xz - float2(0., ZC) + d.xz * .075) / S, TIME * .13 + .5); half3 mist = TEXG(T2, e2 * .47 + .5, k0 * 6., k1 * 6.).xyz;
    half3 s1 = TEXG(T3, (i.p.xz + d.xz * .42) * 2.6, g0 * 2.6, g1 * 2.6).xyz, s2 = TEXG(T3, (i.p.xz + d.xz * .11) * 1.7 + .37, g0 * 1.7, g1 * 1.7).xyz, s3 = TEXG(T3, (i.p.xz + d.xz * .02) * 1.05 + .71, g0 * 1.05, g1 * 1.05).xyz;
#endif
    float neb = TEXG(T3, (i.p.xz + d.xz * .42) * .8, g0, g1).w; half3 sky = lerp(half3(.006, .008, .040), half3(.075, .022, .19), smoothstep(.35, .75, neb)) + s1 * .7 * (1. - .8 * mid.w); sky += mid.xyz * WIDE * 1.25 + mist * WIDE * .16 + s2 * 1.3 + s3 * 1.5; sky += half3(1.6, 1.05, .55) * BOOST * mid.w * .5;
    float g = f * f * f; sky += half3(.14, .18, .34) * g; return float4(lerp(rock, sky, in_), 1.);
}

    #ifdef SHADER_API_MOBILE
// Galaxy, cheap: depth and light worked out at the corners, three picture reads at most.
void Pre(In i, out float4 a, out float4 b) {
    float3 d = IntoIce(i.v, float3(0., 1., 0.), .80); d /= -min(d.y, -.42); float2 e = (i.p.xz + d.xz * .16 - float2(0., ZC)) / float2(HALFW, HALFL); a = float4(Turn(e, TIME * .10) * .47 + .5, (i.p.xz + d.xz * .11) * 1.7 + .37);
    float f = 1. - saturate(dot(i.n, i.v)); b = float4(CornerLight(i.n), f); }
float4 Lite(In i, float4 a, float4 b) {
    half x = i.c.x, f = b.w; half3 l = b.xyz;
    if (i.c.y > .5) return float4(lerp(half3(.80, .78, .74), half3(1., .26, .06), step(.64, abs(i.uv.y * 2. - 1.))) * l, 1.);
    if (x > .75) { half t = saturate(i.uv.y); half s = TEX(T3, float2(i.uv.x * 3., i.uv.y - TIME * .18)).w; half k = smoothstep(.34, .74, s + .12 * (1. - t)) * saturate((1. - f) * 1.5) * (1. - t); return float4(half3(.35, .90, 1.6) * k, k * .7); }
    if (x > .35 && x < .45) { half r = i.uv.x; half k = abs(r - .60); if (k < .04 || r < .03 || r > .97) return float4(0., 0., 0., -1.); return float4(lerp(half3(.62, .36, .30), half3(1., .86, .62), .5 + .5 * sin(r * 34.)) * l, 1.); }
    if (x > .15 && x < .25) { half3 c = TEX(T4, float2(i.uv.x + TIME * .018, i.uv.y)).xyz; return float4(c * l + half3(1.2, .52, .30) * f * f * f * .5, 1.); }
    if (x > .55 && x < .75) return float4((x > .65 ? half3(.55, .52, .63) : half3(.03, .04, .08)) * l + half3(.35, .85, 1.35) * f * f * f * .8, 1.);
    if (x > .25 && x < .35) { half r = length(i.uv); return float4(lerp(half3(2.0, 1.1, .35), half3(.40, .07, .04), smoothstep(.15, .75, r)), 1.); }
    half4 t0 = TEX(T0, i.uv); half4 k1 = TEX(T1, i.uv); half3 rock = t0.xyz * l + lerp(half3(.45, .12, 1.3), half3(1.6, .70, .22), k1.w) * (k1.z * k1.z * (.75 + .5 * sin(i.p.z * 5. - TIME * .9))); half in_ = smoothstep(.55, .75, t0.w); half4 m = TEX(T2, a.xy); half4 s = TEX(T3, a.zw);
    half3 sky = lerp(half3(.006, .008, .040), half3(.075, .022, .19), s.w) + m.xyz * WIDE * 1.3 + s.xyz * 1.3 + half3(1.6, 1.05, .55) * (BOOST * m.w * .5); return float4(lerp(rock, sky, in_), 1.);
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
            clip(o.a); o.rgb = Calm(o.rgb); return half4(lerp(o.rgb, v.fog.rgb * (_DstBlend > .5 ? o.a : 1), v.fog.a), saturate(o.a)); }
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
