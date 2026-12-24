// Pace riders and guide rings: a lit rim with bands running up it, drawn over the snow without hiding it.
Shader "Alpspace/Ghost" {
Properties { [HDR] _Tint ("Colour", Color) = (1,.7,.1,1) _Fill ("Body", Range(0,1)) = .22 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint; half _Fill; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half3 c : TEXCOORD0; float y : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); half3 N = TransformObjectToWorldNormal(i.normal), v = GetCameraPositionWS() - ws; half d = length(v);
            half rim = pow(1 - abs(dot(N, v / d)), 2);
            o.pos = TransformWorldToHClip(ws); o.c = half3(_Fill + rim, saturate((d - 2) * .4) * saturate((900 - d) * .01), 0); o.y = i.vertex.y; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half band = .8 + .2 * sin(i.y * 26 - _Time.y * 9), a = saturate(i.c.x * band) * i.c.y;
            return half4(_Tint.rgb * a, a * .55);
        }
        ENDHLSL
    }
} }
