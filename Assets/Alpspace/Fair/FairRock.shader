// Stone at night, most of it snowed in: AlpRock's pictures in moonlight.
Shader "Alpspace/FairRock" {
Properties { [NoScaleOffset] _MainTex ("Colour, crack shade in alpha", 2D) = "white" {} [NoScaleOffset] _Shape ("Facing, ice in alpha", 2D) = "bump" {} _Stone ("Kind of stone", Color) = (.52,.54,.62,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "FairKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Shape); SAMPLER(sampler_Shape);
        CBUFFER_START(UnityPerMaterial) half4 _Stone; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 turn : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half2 turn : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.uv = float4(i.uv, AlpLightUV(i.light)); o.turn = i.turn; o.col = i.color; o.fog = FairFog(ws); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy), s = SAMPLE_TEXTURE2D(_Shape, sampler_Shape, i.uv.xy); half3 m = s.xyz * 2 - 1, n = normalize(half3(m.x * i.turn.x + m.z * i.turn.y, m.y, m.z * i.turn.x - m.x * i.turn.y));
            #if defined(LIGHTMAP_ON)
            half3 baked = AlpBakedLight(i.uv.zw); half foot = i.col.g;
            #else
            half3 baked = i.col.rgb * ALP_FARLIGHT; half foot = i.col.a;
            #endif
            half white = max(smoothstep(.34, .60, dot(t.rgb, half3(.3, .5, .2))) * smoothstep(.15, .5, n.y), smoothstep(.45, .8, n.y + foot * .5)); half3 c = lerp(t.rgb * _Stone.rgb, half3(.86, .91, .97), white);
            half k = .55 + .75 * saturate(dot(n, FAIR_MOON)); return half4(lerp(c * baked * k * min(t.a * 1.15, 1), i.fog.rgb, i.fog.a), 1);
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
        #define ALP_META_COLOR(t, c) t.rgb * _Stone.rgb
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Stone; CBUFFER_END
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
