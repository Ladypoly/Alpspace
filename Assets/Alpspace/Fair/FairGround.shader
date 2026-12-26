// The snow of Midnight Fair in moonlight and lamplight, and a little blue ice. _Plain: snow on decks and roofs, without a picture of its own.
Shader "Alpspace/FairGround" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
    _Plain ("No picture", Float) = 0
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "FairKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) float _Plain; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.fog = FairFog(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = _Plain > .5 ? half4(1, 1, 1, 0) : SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
            #if defined(LIGHTMAP_ON)
            half3 lit = FairNoBlack(AlpBakedLight(i.uv.zw));
            #else
            half3 lit = FAIR_SHADE + FAIR_MOONLIGHT * saturate(dot(normalize(i.n), FAIR_MOON)); // before a bake
            #endif
            half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws); half3 c = FairSnow(b.rgb * half3(.95, .97, 1), lit, i.ws, n, v, TEXTURE2D_ARGS(_Detail, sampler_Detail));
            UNITY_BRANCH if (b.a > .02) {
                float2 deep = v.xz / max(v.y, .35); half g0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.ws.xz * .21).g, g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (i.ws.xz - deep * .5) * .13 + .17).g;
                half veins = smoothstep(.52, .86, g0) * .6 + smoothstep(.50, .82, g1) * .45; half f = 1 - saturate(dot(n, v)); f *= f; half3 r = reflect(-v, n); r.y = abs(r.y); half s = saturate(dot(r, FAIR_MOON)); s *= s; s *= s; s *= s; s *= s; s *= s;
                half3 ice = lit * (half3(.05, .16, .26) + half3(.34, .52, .60) * veins * .7) + FairSkyColour(r) * (.10 + f * .8) + half3(.8, .9, 1) * s * .7; c = lerp(c, ice, smoothstep(.30, .60, b.a + (g0 - .5) * .3));
            }
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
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
        #define ALP_META_COLOR(t, c) (_Plain > .5 ? half3(.84, .88, .92) : t.rgb * half3(.84, .88, .92))
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Plain; CBUFFER_END
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
