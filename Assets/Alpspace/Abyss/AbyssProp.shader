// Flags, boards and huts of Black Abyss: Alpspace/Prop, and light from the ice where there is a roof of it, so that red stays red in the halls.
Shader "Alpspace/AbyssProp" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} _Bright ("Brightness", Range(0,3)) = 1.08 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        #define TEXC(u) half4(.5, .5, .5, .5)
        #define TEXD(u) half4(0, 0, .5, .5)
        #include "AbyssKit.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Bright; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; float2 light : TEXCOORD3; half in_ : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz);
            if (i.color.a > .5) ws.z += sin(_Time.y * 7 + i.vertex.y * 2.2 + i.vertex.x) * .16;
            o.pos = TransformWorldToHClip(ws);
            o.uv = i.uv; o.light = AlpLightUV(i.light); float ice = i.color.a; o.col = half4(i.color.rgb * _Bright, saturate(1 - abs(ice - .3) * 10) > 0 ? .62 : 0); /* icicles: light comes through them */ o.fog = AlpFog(ws); o.in_ = AbyssIn(i.vertex.xyz);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.light);
            #else
            half3 lit = ALP_FARLIGHT;
            #endif
            lit = max(lit, half3(.62, .66, .74) * i.in_); // a flag in a hall is there to be read
            half3 c = t.rgb * lerp(i.col.rgb * (lit + i.col.a), half3(1.35, 1.2, 1.0), t.a);
            return half4(lerp(c, i.fog.rgb, i.fog.a * (1 - t.a * .5) * (1 - .6 * i.in_)), 1);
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
        #define ALP_META_COLOR(t, c) t.rgb * c.rgb
        #include "../Shaders/AlpMeta.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Bright; CBUFFER_END
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
