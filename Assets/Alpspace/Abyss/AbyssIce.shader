// The glacier. Corner colours: r daylight that soaks through (root), g openness, b blown snow, a depth down a crack. TEXCOORD1: rgb light on it (root), a share of it that is sun. No lightmap: every corner brings its light along.
Shader "Alpspace/AbyssIce" {
Properties { [NoScaleOffset] _MainTex ("Skin", 2D) = "gray" {} [NoScaleOffset] _Deep ("Inside: splits R, bubbles G, layers B, clouds A", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Deep); SAMPLER(sampler_Deep);
        #define TEXC(u) SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, u)
        #define TEXD(u) SAMPLE_TEXTURE2D(_Deep, sampler_Deep, u)
        #include "AbyssKit.hlsl"
        struct A { float4 vertex : POSITION; half4 normal : NORMAL; half4 color : COLOR; half4 light : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; half4 n : TEXCOORD1; half4 c : TEXCOORD2; half4 l : TEXCOORD3; half4 fog : TEXCOORD4; half3 sky : TEXCOORD5; float3 eye : TEXCOORD6; half4 mood : TEXCOORD7; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.p = i.vertex.xyz; o.n = half4(i.normal.xyz, AbyssIn(i.vertex.xyz)); o.fog = AlpFog(ws); o.mood = AbyssMood(i.vertex.xyz, o.n.w);
            o.eye = TransformWorldToObject(_WorldSpaceCameraPos);
            o.c = half4(i.color.r * i.color.r * 2, i.color.g, i.color.b, i.color.a * 62); o.l = half4(i.light.rgb * i.light.rgb * 3, i.light.a);
            float3 r = reflect(normalize(ws - _WorldSpaceCameraPos), normalize(o.n.xyz + half3(0, .0005, 0))); r.y = abs(r.y) + .05; o.sky = AlpSky(normalize(r)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 c = AbyssIce(i.p, normalize(i.n.xyz + half3(0, .0005, 0)), i.eye - i.p, i.c.r, i.c.g, i.c.b, i.c.a, i.l.rgb, i.l.a * half3(1.45, 1.16, .80), i.sky);
            return half4(AbyssAir(AbyssTint(c, i.mood), i.n.w, i.p, i.eye, i.fog.rgb, i.fog.a * (1 - smoothstep(2, 22, i.c.a))), 1);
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
        #define ALP_META_COLOR(t, c) half3(.36, .56, .68)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
