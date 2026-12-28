// Snow that the wind blows off the great peak: one soft banner that always turns its side to the eye. It starts on the summit; uv: along the wind, across it.
Shader "Alpspace/ThawPlume" {
Properties { [NoScaleOffset] _Soil ("Lumps A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-60" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half2 fade : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float u = i.uv.x, t = _Time.y; float3 wind = normalize(float3(.93, .16, -.10)), at = float3(-59, 712, -452) + ThawAt() + wind * (u * 210 - 6);
            at.y += sin(u * 5 - t * .7) * 7 * u - 16 * u * u; float3 up = normalize(cross(wind, at - ThawHead())); up *= up.y < 0 ? -1 : 1;
            float3 ws = at + up * ((i.uv.y - .22) * (9 + 74 * u)); o.uv = i.uv; o.fade = half2(smoothstep(0, .07, u) * pow(1 - u, 1.4), 0);
            o.pos = TransformWorldToHClip(ThawReach(ws)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float t = _Time.y; float2 q = float2(i.uv.x * .55, (i.uv.y - .3) * (.10 + .30 * i.uv.x));
            half a = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, q * float2(.9, 1.6) - float2(t * .035, 0)).a, b = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, q * float2(2.1, 3.4) - float2(t * .075, .3)).a;
            half y = i.uv.y * 2 - .8; half on = saturate(1 - y * y * 1.0) * saturate(a * .9 + b * .7 - .26 - i.uv.x * .20);
            return half4(half3(.95, .965, 1), saturate(on * 2.1) * i.fade.x * .85);
        }
        ENDHLSL
    }
} }
