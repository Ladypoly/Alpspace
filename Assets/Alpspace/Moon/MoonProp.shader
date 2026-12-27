// Everything built on the moon: painted steel, foil, wood, windows that glow by themselves (the sheet's alpha), a breath of frost on top.
Shader "Alpspace/MoonProp" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} _Bright ("Brightness", Range(0,3)) = 1.1 _Calm ("Contrast taken away near the eye", Range(0,1)) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) half _Bright, _Calm; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 air : TEXCOORD2; half4 n : TEXCOORD3; float3 ws : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.ws = ws; o.pos = TransformWorldToHClip(MoonReach(ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = half4(TransformObjectToWorldNormal(i.normal), i.uv.y > .8755 && i.uv.y < .937 ? 1 : 0); o.col = half4(i.color.rgb * _Bright, saturate(1 - abs(i.color.a - .3) * 10) > 0 ? 1 : 0); o.air = MoonAir(ws); return o;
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
            half3 n = normalize(i.n.xyz), v = normalize(_WorldSpaceCameraPos - i.ws); half l = MoonLum(t.rgb), lum = MoonLum(lit); half metal = step(i.uv.y, .5); // the sheet's lower half is what was built for space
            half3 c = t.rgb * a * MoonKnee(lit + i.col.a * .4, .70, .40);
            half f = 1 - saturate(dot(n, v)); f *= f; half3 r = reflect(-v, n); half s = saturate(dot(r, MOON_SUN)); s *= s; s *= s; s *= s; s *= s;
            c += (MoonMirror(r) * (.03 + f * .30) * saturate(lum * 2.2 + .1) + MOON_SUNLIGHT * s * .55 * saturate(lit.g * 1.6 - .4)) * (.20 + l) * (.35 + .65 * metal);
            half rime = smoothstep(.78, 1.08, n.y * .80 + (l - .30) * .75) * (1 - t.a); c = lerp(c, half3(.92, .94, 1.0) * MoonKnee(lit, .64, .34) * (.82 + .3 * l), rime * .75);
            UNITY_BRANCH if (i.n.w > .5 && n.y > .6) { // snow one rides on: laid on from above with the ground's own grain, or the strip's edges would show as lines across the way
                #if defined(LIGHTMAP_ON)
                lit = AlpBakedLightFine(i.uv.zw) + half3(.03, .03, .04);
                #endif
                float2 p = i.ws.xz, s2 = float2(-.0135, .0177); half away = 1 - saturate(length(_WorldSpaceCameraPos - i.ws) * .011), sun = saturate(lit.g * 1.6 - .25);
                half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .19), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .031 + .31); half d2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .19 + s2).r, e2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .031 + .31 + s2 * .7).r;
                half grain = clamp((d.r - d2) * .30 * away + (e.r - e2) * .26, -.13, .13), glint = frac(d.a * 7 + dot(v, half3(31, 17, 23)));
                c = half3(.93, .92, .95) * MoonKnee(lit * .80, .54, .30) * (1 + grain * (.22 + .62 * sun) + (d.r - .5) * .04 * away) + half3(1, .97, .92) * (d.a * smoothstep(.88, 1, glint) * saturate(1.2 - length(_WorldSpaceCameraPos - i.ws) * .04) * sun * .8);
            }
            c = lerp(c, t.rgb * a * 1.45, t.a);
            // in the rocket the ribs rush past the head at 40 m/s: at full contrast that is a strobe over the whole view, so what is near grows even, as fast things do to the eye
                        if (_Calm > 0 && i.n.w < .5) c *= pow(.105 / max(MoonLum(c), .02), _Calm * (1 - smoothstep(12, 58, length(_WorldSpaceCameraPos - i.ws)))); // light and dark come together, the colours stay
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
        CBUFFER_START(UnityPerMaterial) half _Bright, _Calm; CBUFFER_END
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
