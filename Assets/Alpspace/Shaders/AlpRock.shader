// Sculpted rock and ice. Atlas: colour with crack shading in alpha; second map: the way each point faces, ice in alpha.
// Near: vertex colour g snow drifted over the foot, b tone of this piece; uv1 the lightmap. Far: rgb the light, a drift. uv2: the turn of this piece.
Shader "Alpspace/Rock" {
Properties { [NoScaleOffset] _MainTex ("Colour, crack shade in alpha", 2D) = "white" {} [NoScaleOffset] _Shape ("Facing, ice in alpha", 2D) = "bump" {} _Stone ("Kind of stone", Color) = (1,1,1,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Shape); SAMPLER(sampler_Shape);
        CBUFFER_START(UnityPerMaterial) half4 _Stone; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 turn : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half2 turn : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; half4 eye : TEXCOORD4; half3 n : TEXCOORD5; float2 light : TEXCOORD6; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz);
            o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.turn = i.turn; o.col = i.color; o.n = TransformObjectToWorldNormal(i.normal); o.light = AlpLightUV(i.light); o.fog = AlpFog(ws);
            o.eye.xyz = normalize(_WorldSpaceCameraPos - ws); half b = saturate(dot(-o.eye.xyz, ALP_SUN)); o.eye.w = b * b * b;
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv), s = SAMPLE_TEXTURE2D(_Shape, sampler_Shape, i.uv);
            half3 m = s.xyz * 2 - 1, n = half3(m.x * i.turn.x + m.z * i.turn.y, m.y, m.z * i.turn.x - m.x * i.turn.y);
            #if defined(LIGHTMAP_ON)
            half3 baked = AlpBakedLight(i.light); half foot = i.col.g, tone = i.col.b;
            #else
            half3 baked = i.col.rgb * ALP_FARLIGHT; half foot = i.col.a, tone = .5;
            #endif
            half ice = s.a, drift = smoothstep(.25, .75, foot + (t.a - .7) * .5);
            half3 c = lerp(t.rgb * lerp(1, _Stone.rgb, 1 - s.a) * lerp(half3(.86, .90, .98), half3(1.12, 1.04, .96), tone), half3(.92, .94, .97), drift);
            // the lightmap knows the smooth rock; the picture knows every crack. Take the sun out of the light and put it back crack by crack.
            half smooth = saturate(dot(normalize(i.n), ALP_SUN)), seen = saturate((baked.r - .24) / (max(smooth, .12) * .80)) * (1 - _AlpMood), open = min(t.a * 1.15, 1);
            half sun = saturate(dot(n, ALP_SUN)) * seen;
            half3 light = max(baked - ALP_SUNLIGHT * (seen * smooth), baked * .12) * open + ALP_SUNLIGHT * sun;
            light *= lerp(1, .55 + .9 * saturate(dot(n, half3(-.35, .8, .5)) * .5 + .5), _AlpMood); // by night no crack can be told from the light alone
            half3 lit = c * light;
            // ice: light soaks through it, its rim takes the sky, wet ridges flash in the sun
            half f = 1 - saturate(dot(n, i.eye.xyz)); f *= f;
            half3 soak = c * (half3(.10, .30, .34) + half3(.55, .85, .80) * (seen * (.18 + i.eye.w) + .10 * open));
            half3 flash = half3(1, .78, .5) * pow(saturate(dot(n, normalize(i.eye.xyz + ALP_SUN))), 48) * seen * 1.3;
            lit += ice * (soak + half3(.20, .30, .48) * f + flash);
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
        #include "AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
