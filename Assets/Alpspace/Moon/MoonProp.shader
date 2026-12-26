// Everything built on the moon: painted steel, foil, wood, windows that glow by themselves (the sheet's alpha), a breath of frost on top.
Shader "Alpspace/MoonProp" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} _Bright ("Brightness", Range(0,3)) = 1.1 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Bright; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 air : TEXCOORD2; half3 n : TEXCOORD3; float3 ws : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.ws = ws; o.pos = TransformWorldToHClip(MoonReach(ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.col = half4(i.color.rgb * _Bright, saturate(1 - abs(i.color.a - .3) * 10) > 0 ? 1 : 0); o.air = MoonAir(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.uv.zw), a = i.col.rgb;
            #else
            half3 lit = ALP_FARLIGHT * i.col.rgb, a = 1;
            #endif
            lit += half3(.048, .046, .062) * (1.2 - .5 * i.n.y);
            half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws); half l = MoonLum(t.rgb), lum = MoonLum(lit); half metal = step(i.uv.y, .5); // the sheet's lower half is what was built for space
            half3 c = t.rgb * a * MoonKnee(lit + i.col.a * .4, .70, .40);
            half f = 1 - saturate(dot(n, v)); f *= f; half3 r = reflect(-v, n); half s = saturate(dot(r, MOON_SUN)); s *= s; s *= s; s *= s; s *= s;
            c += (MoonMirror(r) * (.03 + f * .30) * saturate(lum * 2.2 + .1) + MOON_SUNLIGHT * s * .55 * saturate(lit.g * 1.6 - .4)) * (.20 + l) * (.35 + .65 * metal);
            half rime = smoothstep(.78, 1.08, n.y * .80 + (l - .30) * .75) * (1 - t.a); c = lerp(c, half3(.92, .94, 1.0) * MoonKnee(lit, .64, .34) * (.82 + .3 * l), rime * .75);
            c = lerp(c, t.rgb * a * 1.45, t.a);
            return half4(lerp(c, i.air.rgb, i.air.a * (1 - t.a * .8)), 1);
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
