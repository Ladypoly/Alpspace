// Ash and glowing embers in the air. One small mesh that travels with the eye: every flake keeps its place in the world until it leaves the box.
// Vertex: 0 to 1 in the box. uv: corner, -1 to 1. Colour: r size, g glows, b a number of its own.
Shader "Alpspace/Embers" {
Properties { _Box ("Box, metres", Vector) = (36, 22, 36, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _Box; CBUFFER_END
        struct V { float4 pos : SV_POSITION; half2 uv : TEXCOORD0; half4 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float t = _Time.y; half own = i.color.b * 6.28; half glow = step(.5, i.color.g);
            float3 cam = _WorldSpaceCameraPos, p = i.vertex.xyz + float3(.9, lerp(-.55, .85, glow), .35) * t / _Box.xyz + float3(sin(t * .9 + own), sin(t * 1.3 + own * 2), cos(t * .7 + own)) * .35 / _Box.xyz;
            float3 q = frac(p - cam / _Box.xyz) - .5, ws = cam + q * _Box.xyz; half edge = max(abs(q.x), max(abs(q.y), abs(q.z))); float l = length(ws - cam);
            float size = lerp(.010, .026, i.color.r) * lerp(1.25, 1, glow); float4 c = TransformWorldToHClip(ws); float a = own + t * lerp(1.6, .5, glow); half2 k = half2(i.uv.x * cos(a) - i.uv.y * sin(a), (i.uv.x * sin(a) + i.uv.y * cos(a)) * lerp(.55, 1, glow));
            c.xy += float2(k.x * UNITY_MATRIX_P._m00, k.y * UNITY_MATRIX_P._m11) * size; o.pos = c; o.uv = i.uv;
            half seen = (1 - smoothstep(.38, .5, edge)) * smoothstep(.6, 1.6, l); half flick = .55 + .45 * sin(t * 7 + own * 5);
            o.col = lerp(half4(half3(.20, .17, .19) * .8, .8), half4(half3(1.0, .36, .06) * flick, .15), glow) * seen; return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half d = saturate(1 - dot(i.uv, i.uv)); return i.col * smoothstep(0, .5, d); }
        ENDHLSL
    }
} }
