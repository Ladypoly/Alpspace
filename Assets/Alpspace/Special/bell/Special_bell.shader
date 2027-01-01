Shader "Alpspace/Special/Bell" {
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
// Village Run: the great bell. T0 engraving (normal, height, hollows), T1 the Alps as a mirror sees them, T2 the walking cow, 12 pictures, T3 collar, T4 its relief. RING seconds since the landing, HIT how good, LEAN steering -1..1.
float Side(float3 p) { return HALFW < .25 ? (p.x > 0. ? .125 : -.125) : 0.; }
float Wave(float3 p) {   // the light starts under the boots where the bell hit the snow, runs once to both ends and is gone
    float a = RING * .62 - length(p - float3(Side(p), -.06, 0.)); float ring = smoothstep(-.022, .004, a) * smoothstep(.060, .018, a); float tail = step(0., a) * exp(-max(a, 0.) / .11) * .22; return (ring + tail) * smoothstep(3.2, 1.7, RING) * (.14 + .86 * HIT * HIT); }
void Move(inout float3 p, inout float3 n, inout float2 u, inout float4 c) {
    if (c.y < .5 && c.z > .4 && c.z < .6) { float full = HALFW < .25 ? .42 : .90; float a = clamp(LEAN * .75 + .55 * HIT * exp(-RING * 1.1) * sin(RING * 6.), -1., 1.) * full; float2 o = float2(Side(p), c.w); float2 q = Turn(p.xy - o, a); p.xy = q + o; float2 m = Turn(n.xy, a); n.xy = m; } }

float3 Sky(float3 e, float rough) { float2 q = float2(atan2(e.x, e.z) / 6.2832 + .5, saturate(e.y * .5 + .5)); half3 c = TEXL(T1, q, rough).xyz * WIDE; float l = dot(c, half3(.35, .5, .15)); l = smoothstep(.12, 1.05, l); l = l * l * 1.30 + .045; c = c / max(dot(c, half3(.35, .5, .15)), .05); return lerp(float3(l, l, l), c * l, .08) * (SKYLO.z / .42) * lerp(.42, 1., saturate(SUNC.x)); }
half3 Metal(half3 n, half3 v, half polish, half hollow) {   // warm bronze, bright on the edges, dark brown in the grooves
    half3 e = n * (2. * dot(n, v)) - v; half f = Rim(n, v); half3 b = lerp(half3(1.42, .47, .115), half3(1.75, .94, .36), saturate(f + polish * .34)); half3 k = Sky(e, lerp(3.0, .4, polish)); half3 c = b * (k * lerp(.50, 1.10, polish) + .035 * (SKYLO.z / .42)); half g = smoothstep(.45, 1.5, k.y); c = lerp(c, half3(1.02, .93, .82) * k.y, g * .42); half s = saturate(dot(e, SUN)); s *= s; s *= s; s *= s; c += b * SUNC * .085 * saturate(dot(n, SUN)) + half3(1.35, 1.12, .92) * SUNC * s * s * lerp(.22, .9, polish); half3 pat = AlpLit(half3(.085, .028, .012), n, v, .06); return lerp(c, pat, hollow); }
float4 Look(In i) {
    half3 warm = half3(1.7, .52, .075);
    if (i.c.y > .5) { float4 t = TEX(T3, i.uv); float4 r = TEX(T4, i.uv); float3 n = Bump(i, normalize(float3(r.xy * 2. - 1., 1.))); return float4(lerp(AlpLit(t.xyz, n, i.v, .10), Metal(n, i.v, .9, 0.), t.w), 1.); }
    if (i.c.z > .4 && i.c.z < .6) return float4(Metal(i.n, i.v, .75, 0.) * .7 + warm * BOOST * BOOST * .30 * saturate(.5 - i.n.z * .6), 1.);
    if (i.c.z > .6) { float d = i.c.w; half3 c = Metal(i.n, i.v, .30, .45) * (.62 - .56 * saturate(d * 1.5)); float L = BOOST * BOOST; float3 core = lerp(warm, half3(2.3, 1.15, .36), saturate(d * 1.3 - .25) * BOOST); return float4(c + core * L * (.05 + .30 * d + 1.9 * d * d) * (.94 + .06 * sin(TIME * 1.6)), 1.); }   // empty: dark bronze. Full: the light stands deep inside and fades to the lip
    float4 e = TEX(T0, float2(i.uv.x * 2., i.uv.y)); float3 m = float3(e.xy * 2. - 1., 1.); float h = e.z; float hollow = saturate((.52 - e.w) * 5.) * .92; float polish = saturate(.42 + h * .62); float line_ = smoothstep(.15, .55, h);
    bool ski = HALFW < .25; bool big = i.p.x > 0.; float b0 = ski ? (big ? 0.7101 : 0.7403) : 0.6846, b1 = ski ? (big ? 0.7809 : 0.8118) : 0.7733, N = ski ? (big ? 5. : 4.) : 6.; float y = (i.uv.y - b0) / (b1 - b0);
    if (y > 0. && y < 1.) {
        float x = i.uv.x * N - TIME * .161; float id = floor(x); id = id - N * floor(id / N); float s = id > 1.5 && id < 2.5 ? .66 : 1.; float2 q = float2((frac(x) - .5) / s + .5, .03 + y * .94 / s); float2 g = float2(N, .94 / (b1 - b0)) / s;
        float k = floor(frac(TIME / 1.7 / s + id * .37) * 12.); float4 a = half4(.5, .5, 0., 0.); if (max(abs(q.x - .5), abs(q.y - .5)) < .495) a = TEXG(T2, (float2(k - 4. * floor(k / 4. + .01), floor(k / 4. + .01)) + q) / float2(4., 3.), ddx(i.uv) * g / float2(4., 3.), ddy(i.uv) * g / float2(4., 3.));
        float on = smoothstep(.04, .14, a.z); m = float3((a.xy * 2. - 1.) * on, 1.); hollow = lerp(.93, saturate((a.w - .72) * 5.) * .80, on); polish = lerp(.15, lerp(1., .62, saturate(a.w * 1.8)), on); line_ = on * .7; }
    float3 n = Bump(i, normalize(m)); half3 col = Metal(n, i.v, polish, hollow); float g_ = Wave(i.p); float idle = .035 + .025 * sin(TIME * 1.2566 - i.p.z * 2.); col += half3(1.95, .84, .15) * (g_ * (.75 + 3.4 * line_) + idle * line_) ; col += warm * BOOST * BOOST * .32 * smoothstep(.965, 1., i.uv.y); return float4(col, 1.);
}

    #ifdef SHADER_API_MOBILE
// The great bell, cheap: the mirror picture once, the engraving once, the cows once.
void Pre(In i, out float4 a, out float4 b) {
    bool ski = HALFW < .25; bool big = i.p.x > 0.; float b0 = ski ? (big ? 0.7101 : 0.7403) : 0.6846, b1 = ski ? (big ? 0.7809 : 0.8118) : 0.7733, N = ski ? (big ? 5. : 4.) : 6.; a = float4(i.uv.x * N - TIME * .161, (i.uv.y - b0) / (b1 - b0), 0., frac(TIME / 1.7)); b = float4(CornerLight(i.n), 1. - saturate(dot(i.n, i.v))); }
half3 Bronze(float3 n, float3 v, half polish) { float3 e = n * (2. * dot(n, v)) - v; half k = TEXL(T1, float2(e.x * .25 + .25 + step(e.z, 0.) * .5 * 0., saturate(e.y * .5 + .5)), 2.).y * WIDE; k = k * k * .9 + .05; return lerp(half3(1.42, .47, .115), half3(1.35, .95, .60), saturate(k * .5 + polish * .3)) * k * (.55 + .6 * polish); }
float4 Lite(In i, float4 a, float4 b) {
    half3 warm = half3(1.7, .52, .075); half3 l = b.xyz; half L = BOOST * BOOST;
    if (i.c.y > .5) return float4(TEX(T3, i.uv).xyz * l, 1.);
    if (i.c.z > .4) { half d = i.c.z > .6 ? i.c.w : 0.; half3 c = half3(.50, .20, .06) * l * (.75 - .68 * saturate(d * 1.5)); return float4(c + lerp(warm, half3(2.3, 1.15, .36), saturate(d * 1.3 - .25) * BOOST) * (L * (.05 + .30 * d + 1.9 * d * d)), 1.); }
    half4 e = TEX(T0, float2(i.uv.x * 2., i.uv.y)); half3 m = half3(e.xy * 2. - 1., 1.); half line_ = smoothstep(.15, .55, e.z), dark = saturate((.52 - e.w) * 5.) * .92, polish = saturate(.42 + e.z * .62);
    if (a.y > 0. && a.y < 1.) { half k = floor(frac(a.w + floor(a.x) * .37) * 12.); half4 t = TEXL(T2, (float2(k - 4. * floor(k * .25 + .01), floor(k * .25 + .01)) + float2(frac(a.x) * .98 + .01, .03 + a.y * .94)) / float2(4., 3.), 1.); half on = smoothstep(.04, .14, t.z); m = half3((t.xy * 2. - 1.) * on, 1.); dark = .93 - .85 * on; polish = .15 + .6 * on; line_ = on * .7; }
    float g = 0.; if (RING < 3.2) g = Wave(i.p);
    half3 c = Bronze(Bump(i, normalize(m)), i.v, polish); c = lerp(c, half3(.085, .028, .012) * l, dark); c += half3(1.95, .84, .15) * (g * (.75 + 3.4 * line_) + .035 * line_) + warm * (L * .32 * smoothstep(.965, 1., i.uv.y)); return float4(c, 1.);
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
