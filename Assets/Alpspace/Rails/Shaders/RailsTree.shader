Shader "Alpspace/Rails/Tree" {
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
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Cutoff; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = AlpSway(TransformObjectToWorld(i.vertex.xyz), i.color.a, 1.1);
            o.pos = TransformWorldToHClip(RailReach(ws));
            o.uv = i.uv; float3 v = normalize(ws - _WorldSpaceCameraPos); half b = saturate(dot(v, ALP_SUN)); b *= b; o.col = half4(i.color.rgb, b * b * saturate(i.color.r * 1.5 - .45)); o.fog = AlpFog(ws);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, i.uv, -.6);
            half a = saturate((t.a - _Cutoff) / max(fwidth(t.a), .02) + .5);
            clip(a - .1);
            half3 c = t.rgb * i.col.rgb * 1.12 + half3(1.0, .50, .16) * (i.col.a * (1 - a * .7 + t.g * .8)); // twigs and hanging snow light up against the sun
            return half4(RailTone(lerp(c, i.fog.rgb, i.fog.a)), a);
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
        #include "RailsMeta.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Cutoff; CBUFFER_END
        ENDHLSL
    }
} }
