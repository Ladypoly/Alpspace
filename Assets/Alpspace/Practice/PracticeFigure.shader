// The figure that shows a trick at the start: solid, so that it stands out against a bright sky, lit in the vertices by the one sun. A light band runs up it: a guide, not a rider.
Shader "Alpspace/PracticeFigure" {
Properties { _Tint ("Colour", Color) = (1,.45,.05,1) _Dark ("Board", Color) = (.05,.12,.35,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint, _Dark; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half3 c : TEXCOORD0; float y : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); half3 N = TransformObjectToWorldNormal(i.normal);
            o.pos = TransformWorldToHClip(TransformObjectToWorld(i.vertex.xyz)); o.c = lerp(_Dark.rgb, _Tint.rgb, step(.02, i.vertex.y)) * (.55 + .30 * N.y + .55 * saturate(dot(N, half3(-.62, .60, -.50)))); o.y = i.vertex.y; return o; }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return half4(i.c * (1 + .35 * smoothstep(.93, 1, sin(i.y * 3 - _Time.y * 3))), 1); }
        ENDHLSL
    }
} }
