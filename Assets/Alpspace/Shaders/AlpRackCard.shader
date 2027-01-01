// The picture of a special in the show frame while its shape is still on its way (part 25 of the frame, tools/SpecialScene.cs). _RackShow: twice the design's place on its page, 1 more for the skis (RideGraph.SaveRack).
Shader "Alpspace/RackCard" {
Properties { [NoScaleOffset] _MainTex ("Twelve side by side, boards above skis", 2D) = "white" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" "DisableBatching"="True" }
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); float _RackShow;
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float n = floor(_RackShow + .5), d = floor(n * .5), skis = n - d * 2; o.pos = TransformObjectToHClip(i.vertex.xyz);
            o.uv = float3((d + clamp(i.uv.x, .01, .99)) / 12, (clamp(i.uv.y, .003, .997) + 1 - skis) * .5, i.uv.y * 1.4 - _Time.y * .35); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); clip(c.a - .45); half band = saturate(1 - abs(frac(i.uv.z) - .5) * 5); // a soft light runs over it: something is coming
            return half4(c.rgb * half3(.62, .70, .82) + band * half3(.10, .13, .17), 1);
        }
        ENDHLSL
    }
} }
