Shader "Alpspace/Special/Yeti" {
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
// Yeti Feet: the same skin a few times, each a little further out, holes between the hairs. It leans, sways, and a shiver runs over it. T0 hair length, its relief, clumps; T1 skin relief, wrinkles, blotches.
void Move(inout float3 p, inout float3 n, inout float2 u, inout float4 c) { if (c.x < .55 && c.y < .5) { float h = c.w * c.w * c.z; float w = sin(p.z * 9. + p.x * 4. - TIME * 2.2) + .5 * sin(p.z * 21. - p.x * 9. - TIME * 3.4); p.x += w * .0045 * h; p.z -= (.010 + .006 * w) * h; } }

float4 Look(In i) {
    if (i.c.y > .5) { float x = i.uv.y * 2. - 1., s = i.uv.x * 34.; float pl = abs(sin(s + x * 1.9 * sign(x + .0001) * 1.6)); half3 c = lerp(half3(.34, .015, .012), half3(.86, .06, .035), smoothstep(.05, .7, pl)); return float4(AlpLit(c * (1. - .4 * x * x), i.n, i.v, .06), 1.); }
    float f = 1. - saturate(dot(i.n, i.v));
    if (i.c.x > .7) { float on = saturate(BOOST * 5.5 - i.c.z * 5.); float r = TEX(T1, float2(i.uv.x * .9, i.uv.y * .22)).z; half3 c = lerp(half3(.30, .15, .05), half3(.86, .62, .28), i.uv.y * .8 + r * .35); float ex = abs(i.uv.x * 2. - 1.), ey = abs(i.uv.y - .50) * 2.; ex *= ex; ey *= ey; float e = ex * (.75 + .25 * ex) + ey * ey; if (e > 1.) return half4(0., 0., 0., -1.); float bed = smoothstep(.52, .95, e); c = lerp(c, half3(.30, .15, .17), bed * .75); c = lerp(c, half3(.95, .80, .58), smoothstep(.72, .95, i.uv.y) * .6); float3 n = normalize(i.n + i.t.xyz * (r - .5) * .5); return float4(AlpLit(c, n, i.v, .55) + c * half3(2.1, 1.25, .45) * on * (1.1 - .7 * bed) + half3(.9, .35, .05) * f * f * .35, 1.); }
    if (i.c.x > .55) { float4 a = TEX(T1, i.uv * float2(1.5, .8) + i.c.z * 2.7), b = TEX(T1, i.uv * float2(3., 2.) + .3); float3 n = Bump(i, normalize(float3((a.xy + b.xy - 1.) * float2(.9, 1.3), 1.))); half3 c = lerp(half3(.085, .070, .165), half3(.27, .20, .36), a.z * .8 + b.w * .4); c = lerp(c, half3(.46, .23, .32), smoothstep(.55, 1., i.uv.y) * .45); c *= .45 + .55 * smoothstep(.10, .45, i.uv.y); return float4(AlpLit(c, n, i.v, .16) + half3(.50, .16, .24) * f * f * .35, 1.); }
    // fur: warm white, dark only at the root, the sun glows through the tips
    float h = i.c.w; float2 u = i.uv * float2(1., 1.15); u.y -= h * h * .10; float4 a = TEX(T0, u);
#ifdef CHEAP
    float4 big = half4(.5, .5, .5, .5);
#else
    float4 big = TEX(T0, i.uv * .27 + .4);
#endif
    float len = a.x * (.74 + .40 * big.w);
    if (h > .01 && len < h * .90 + .03) return half4(0., 0., 0., -1.);
    
#ifdef CHEAP
    h = max(h, .40);   // a skin or two only: the lowest one already shows hair, not roots
#endif
    float top = saturate(len); float3 n = normalize(Bump(i, normalize(float3((a.y * 2. - 1.) * .55, (a.z * 2. - 1.) * .40, 1.))) + half3(0., .15, 0.)); float few = HALFW < .25 ? .22 : .06; float deep = smoothstep(-.06, .62, h * .62 + top * .46 + few);
    float2 fw = fwidth(u) * 512.; half small = saturate(max(fw.x, fw.y) * .45 - .30); deep = lerp(deep, .88, small * .62);   // hairs smaller than a point: calm white fur instead of grey speckles
    half3 c = lerp(half3(.46, .41, .42), half3(.88, .845, .815), deep); c = lerp(c, half3(1.02, .985, .935), smoothstep(.45, .95, h * .6 + top * .5 + few * .5)); c = lerp(c, c * half3(.90, .90, .97), smoothstep(.5, .85, big.w) * .35);
    c *= FURWARM; float under = saturate(i.p.y * 5. + .78); half3 col = AlpLit(c, n, i.v, 0.) * (.46 + .56 * deep) * (.62 + .38 * under);
    float back = saturate(-dot(i.v, SUN) * .6 + .5); float tip = smoothstep(.35, 1., h * .6 + top * .5); col += SUNC * half3(.34, .24, .15) * tip * (.25 * saturate(dot(i.n, SUN) * .5 + .5) + back * f * 1.1);
    float run = sin(i.p.z * 5. + i.p.x * 2. - TIME * 1.3) * .5 + .5; run *= run; run *= run; col += half3(.52, .54, .60) * f * f * (.12 + .35 * h) * under + half3(.50, .58, .72) * run * smoothstep(.55, 1., h * .55 + top * .55) * .22;
    return float4(col, 1.);
}

    #ifdef SHADER_API_MOBILE
// Yeti Feet, cheap: one read a layer, light from the corners.
void Pre(In i, out float4 a, out float4 b) {
    float f = 1. - saturate(dot(i.n, i.v)); float run = sin(i.p.z * 5. + i.p.x * 2. - TIME * 1.3) * .5 + .5; run *= run; float back = saturate(-dot(i.v, SUN) * .6 + .5); b = float4(CornerLight(normalize(i.n + float3(0., .15, 0.))) * FURWARM * (.62 + .38 * saturate(i.p.y * 5. + .78)), f); float2 u = i.uv * float2(1., 1.15); u.y -= i.c.w * i.c.w * .10; a = float4(u, back * f * .40 + f * f * .22, run * run * .20); }
float4 Lite(In i, float4 a, float4 b) {
    half f = b.w; half3 l = b.xyz;
    if (i.c.y > .5) { half x = i.uv.y * 2. - 1.; return float4(lerp(half3(.34, .015, .012), half3(.86, .06, .035), abs(sin(i.uv.x * 34. + x * 3.))) * l, 1.); }
    if (i.c.x > .7) { half ex = i.uv.x * 2. - 1., ey = i.uv.y * 2. - 1.; ey *= ey; half e = ex * ex + ey * ey; if (e > 1.) return float4(0., 0., 0., -1.); half on = saturate(BOOST * 5.5 - i.c.z * 5.); half3 c = lerp(lerp(half3(.42, .27, .11), half3(.92, .72, .42), i.uv.y), half3(.30, .15, .17), smoothstep(.55, .95, e) * .75); return float4(c * (l + half3(2.1, 1.25, .45) * on) + f * f * .12, 1.); }
    if (i.c.x > .55) { half r = TEX(T1, i.uv * float2(1.5, .8) + i.c.z * 2.7).z; return float4(lerp(half3(.085, .070, .165), half3(.33, .23, .38), r) * l, 1.); }
    half h = i.c.w; half len = TEX(T0, a.xy).x * .94; if (h > .01 && len < h * .90 + .03) return float4(0., 0., 0., -1.);
    float2 fw = fwidth(a.xy) * 512.; half up = lerp(saturate(h * .62 + len * .50 + .05), .84, saturate(max(fw.x, fw.y) * .45 - .30) * .6); half3 c = lerp(half3(.42, .37, .38), half3(1.02, .985, .935), smoothstep(.0, .72, up)); half tip = up * up; return float4(c * l * (.50 + .52 * up) + half3(1., .80, .58) * (a.z * tip) + half3(.50, .58, .72) * (a.w * tip), 1.);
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
