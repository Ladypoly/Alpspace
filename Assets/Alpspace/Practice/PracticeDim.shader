// The way back up to the start of the trick ramp: the picture dims while the board is carried, most at the edges, and is never shut. The object's size says how much, 0 to 1: the graph sets nothing else.
// It is drawn around the eye wherever the object stands, before all see-through things, so the verdict stays bright on it.
Shader "Alpspace/PracticeDim" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" "DisableBatching"="True" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "../Shaders/Alp.hlsl"
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 way : TEXCOORD0; half much : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.way = i.vertex.xyz; o.much = saturate(length(TransformObjectToWorldDir(float3(1, 0, 0), false))); o.pos = TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz); return o; }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half ahead = dot(normalize(i.way), -UNITY_MATRIX_V[2].xyz); return half4(.035, .045, .07, i.much * lerp(.58, .92, smoothstep(.97, .78, ahead))); }
        ENDHLSL
    }
} }
