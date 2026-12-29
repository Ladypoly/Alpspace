// Mist that rises out of the cracks. In the ice it carries the blue light from below, under the sky it is white. TEXCOORD0: x how thick here, y metres along the crack.
Shader "Alpspace/AbyssMist" {
Properties { [NoScaleOffset] _MainTex ("Clouds", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+10" }
    Blend One OneMinusSrcAlpha ZWrite Off Cull Off
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        #define TEXC(u) half4(.5, .5, .5, .5)
        #define TEXD(u) half4(0, 0, .5, .5)
        #include "AbyssKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 q : TEXCOORD0; half4 c : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); float l = distance(ws, _WorldSpaceCameraPos), t = _Time.y;
            o.q = float4(i.uv.y * .021 + t * .004, i.vertex.y * .034 - t * .030, i.uv.y * .047 - t * .007, i.vertex.y * .071 - t * .055);
            half in_ = AbyssIn(i.vertex.xyz); half a = i.uv.x * saturate(l / 9 - .35) * (1 - smoothstep(260, 420, l)); // open before the eye goes through
            o.c = half4(lerp(half3(.30, .66, 1.0), half3(.10, .56, .80), in_), a * lerp(.9, .34, in_)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half w = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.q.xy).r * .62 + SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.q.zw).r * .48;
            half a = i.c.a * smoothstep(.34, .86, w) * .66; return half4(i.c.rgb * a, a * .35);
        }
        ENDHLSL
    }
} }
