// The eyes shut for a moment: a jump between places that nothing else can hide. _Tint.a runs 0 to 1: shut from .4 to .62, open at 1. Dark and even: no snow, nothing that moves, no white flash.
Shader "Alpspace/Veil" {
Properties { _Tint ("Colour, time in alpha", Color) = (.92,.95,1,0) _Glow ("Flakes", Color) = (1,1,1,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Overlay" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint, _Glow; CBUFFER_END
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half t = _Tint.a, shut = saturate(t / .4) * saturate((1 - t) / .38); return half4(half3(.035, .045, .07) * saturate(_Tint.r + _Tint.g + _Tint.b) /* black for a black tint */, shut * shut * (3 - 2 * shut));
        }
        ENDHLSL
    }
} }
