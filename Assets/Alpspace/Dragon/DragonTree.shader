Shader "Alpspace/DragonTree" {
Properties { [NoScaleOffset] _MainTex ("Trees", 2D) = "white" {} _Cutoff ("Cutoff", Range(0,1)) = .42 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        Cull Off
        AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Cutoff; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = AlpSway(TransformObjectToWorld(i.vertex.xyz), i.color.a, 1.1);
            o.pos = TransformWorldToHClip(DragonReach(ws));
            o.uv = i.uv; o.col = i.color.rgb; o.fog = DragonFog(ws);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, i.uv, -.6);
            half a = saturate((t.a - _Cutoff) / max(fwidth(t.a), .02) + .5);
            clip(a - .1);
            half3 c = t.rgb * i.col * 1.12;
            return half4(lerp(c, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) t.rgb
        #include "../Shaders/AlpMeta.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Cutoff; CBUFFER_END
        ENDHLSL
    }
} }
