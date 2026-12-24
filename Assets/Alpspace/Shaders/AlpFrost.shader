// Ice flowers creeping in from the window frames. UV: metres along the pane, 0 at the frame to 1 where the glass is clear.
Shader "Alpspace/Frost" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 sky : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.sky = AlpMist(normalize(ws - _WorldSpaceCameraPos)) * half3(1.10, 1.12, 1.16); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half n = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, float2(i.uv.x * .55, i.uv.y * .10)).r, f = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, float2(i.uv.x * 2.3 + i.uv.y * .22, i.uv.y * .45 - i.uv.x * .7)).r;
            half a = saturate((n * 1.3 + .14 - i.uv.y) * 2.0); a *= a * (.45 + .8 * smoothstep(.35, .7, f)); return half4(i.sky, saturate(a) * .85);
        }
        ENDHLSL
    }
} }
