// The great peak behind the hut: everything (rock, snow, ice, sun and shade) is in one picture, tools/thaw_peak.py. Alpha: bare rock, which gets a fine grain when one stands close.
// Snow blows off its top: see ThawPlume.
Shader "Alpspace/ThawPeak" {
Properties { [NoScaleOffset] _MainTex ("Lit picture, rock A", 2D) = "gray" {} [NoScaleOffset] _Soil ("Grain G", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+5" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 fog : TEXCOORD1; half near : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz, ws = p + ThawAt(); o.uv = float4(i.uv, p.x * .8 + p.z * .6, p.y); o.near = saturate(1.3 - distance(ws, _WorldSpaceCameraPos) / 420);
            o.pos = TransformWorldToHClip(ThawReach(ws)); o.fog = ThawFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
            half g = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, i.uv.zw * float2(.045, .030)).g; c.rgb *= 1 + (g - .5) * lerp(.14, .95, c.a) * i.near;
            return half4(lerp(c.rgb, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
