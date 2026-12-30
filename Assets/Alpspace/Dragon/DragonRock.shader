// The mountain's own stone in the last light: AlpRock's pictures, snow on what looks up, a little ice in the cracks.
Shader "Alpspace/DragonRock" {
Properties { [NoScaleOffset] _MainTex ("Colour, crack shade in alpha", 2D) = "white" {} [NoScaleOffset] _Shape ("Facing, ice in alpha", 2D) = "bump" {} _Stone ("Kind of stone", Color) = (.50,.44,.47,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Shape); SAMPLER(sampler_Shape);
        CBUFFER_START(UnityPerMaterial) half4 _Stone; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 turn : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half2 turn : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; half3 eye : TEXCOORD4; half3 n : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(DragonReach(ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.turn = i.turn; o.col = i.color; o.n = TransformObjectToWorldNormal(i.normal); o.fog = DragonFog(ws); o.eye = normalize(_WorldSpaceCameraPos - ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy), s = SAMPLE_TEXTURE2D(_Shape, sampler_Shape, i.uv.xy);
            half3 m = s.xyz * 2 - 1, n = half3(m.x * i.turn.x + m.z * i.turn.y, m.y, m.z * i.turn.x - m.x * i.turn.y);
            #if defined(LIGHTMAP_ON)
            half3 baked = AlpBakedLight(i.uv.zw); half foot = i.col.g, tone = i.col.b;
            #else
            half3 baked = i.col.rgb * ALP_FARLIGHT; half foot = i.col.a, tone = .5;
            #endif
            half white = smoothstep(.34, .60, dot(t.rgb, half3(.3, .5, .2))) * smoothstep(.15, .5, n.y); // the picture's own snow
            half glaze = saturate(smoothstep(.25, .85, foot * .9 + (t.a - .6) * .6 + (1 - n.y) * .10) + smoothstep(.45, .80, 1 - t.a) * .55); // ice at the foot and in the cracks
            half3 c = lerp(t.rgb * _Stone.rgb * lerp(.75, 1.2, tone), half3(.86, .91, .95), white);
            half plain = saturate(dot(normalize(i.n), DR_SUN)), seen = saturate((baked.r - .26) / (max(plain, .12) * .80)), open = min(t.a * 1.15, 1);
            half3 light = max(baked - DR_SUNLIGHT * (seen * plain), baked * .15) * open + DR_SUNLIGHT * (saturate(dot(n, DR_SUN)) * seen);
            half3 lit = c * light; lit = lerp(lit, half3(.10, .42, .42) * (light * .9 + half3(.03, .06, .06)) + light * t.a * .10, glaze * (1 - white) * .8);
            half f = 1 - saturate(dot(n, i.eye)); f *= f; half3 r = reflect(-i.eye, n); half g = saturate(dot(r, DR_SUN)); g *= g; g *= g; g *= g; g *= g;
            lit += (DragonSkyColour(r) * (f * f * .30 + .02) + DR_SUNLIGHT * g * seen * .9) * open * (1 - white);
            return half4(lerp(lit, i.fog.rgb, i.fog.a), 1);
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
