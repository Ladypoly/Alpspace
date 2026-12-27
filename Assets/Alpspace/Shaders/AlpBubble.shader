// The shield round another rider: a soap bubble's rim with bands of frost running over it. Small on the screen, so it may be see-through; nobody sees their own.
Shader "Alpspace/Bubble" {
Properties { [HDR] _Tint ("Colour", Color) = (.35,.8,1.3,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half4 c : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz * (1 + .025 * sin(_Time.y * 5 + i.vertex.y * 6))); half3 N = TransformObjectToWorldNormal(i.normal), v = GetCameraPositionWS() - ws; half d = length(v), rim = 1 - saturate(dot(N, v / d));
            half band = .5 + .5 * sin(i.vertex.y * 9 + i.vertex.x * 5 - _Time.y * 4), a = saturate(rim * rim * 1.1 + band * .12 + .05) * saturate((d - 2) * .5);
            o.pos = TransformWorldToHClip(ws); o.c = half4(_Tint.rgb * a, a * .35); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return i.c; }
        ENDHLSL
    }
} }
