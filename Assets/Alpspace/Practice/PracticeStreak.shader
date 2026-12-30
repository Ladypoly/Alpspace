// The soft streak behind a rider in the air, in the colour of the lane: brightest behind the board, gone at both edges and at its end. No glow, no sparks.
Shader "Alpspace/PracticeStreak" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "../Shaders/Alp.hlsl"
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 c : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformWorldToHClip(TransformObjectToWorld(i.vertex.xyz)); o.uv = i.uv; o.c = i.color; return o; }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half e = i.uv.y * (1 - i.uv.y) * 4; return half4(i.c.rgb, i.c.a * e); }
        ENDHLSL
    }
} }
