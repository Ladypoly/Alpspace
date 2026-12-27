// Snow on the goggles after a hit: solid clumps round the edge of the view that slide down and fall off, each in its own time (the corners' alpha). They hang on the
// eyes' own space, so nothing trails behind a turning head, and being solid they cost next to nothing. _SnowFaceAt: when it hit, set by the graph of AL_Snow.
Shader "Alpspace/Splat" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry-50" }
    Pass {
        Cull Back ZTest LEqual
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        float _SnowFaceAt;
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half4 c : TEXCOORD0; float3 at : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float t = _Time.y - _SnowFaceAt; half own = i.color.a, hold = .25 + own * .75, fall = max(0, t - hold), gone = step(0, t) * step(t, 2.2);
            float3 p = i.vertex.xyz; p.y -= fall * (.10 + .25 * own) + fall * fall * 1.1; p *= gone * lerp(.6, 1, saturate(t * 14)); p.z = -p.z; // the view looks along -z
            #if defined(UNITY_STEREO_INSTANCING_ENABLED) || defined(UNITY_STEREO_MULTIVIEW_ENABLED)
            p.x += unity_StereoEyeIndex == 0 ? .032 : -.032;
            #endif
            half3 n = i.normal; half light = saturate(dot(n, normalize(half3(-.35, .85, -.30))) * .62 + .42);
            o.c = half4(lerp(half3(.30, .43, .70), half3(.95, .97, 1.0), light), 1); o.at = i.vertex.xyz * 170; o.pos = mul(UNITY_MATRIX_P, float4(p, 1)); if (gone < .5) o.pos = float4(2, 2, 2, 1); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float3 q = i.at, a = floor(q), b = floor(q * .43 + 7); half g = frac(sin(dot(a, float3(12.99, 78.23, 37.72))) * 43758.55), h = frac(sin(dot(b, float3(39.35, 11.13, 83.15))) * 24634.63); return half4(i.c.rgb * (.86 + .12 * g + .08 * h), 1); }
        ENDHLSL
    }
} }
