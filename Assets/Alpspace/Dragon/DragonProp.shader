// Everything the village built: dark staves and shingles in the last light, snow and rime on what looks up, panes that glow.
Shader "Alpspace/DragonProp" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} _Bright ("Brightness", Range(0,3)) = 1.5 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Bright; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; float3 ws : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); if (i.color.a > .5) ws.z += sin(_Time.y * 7 + i.vertex.y * 2.2 + i.vertex.x) * .16;
            o.ws = ws; o.pos = TransformWorldToHClip(DragonReach(ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.col = half4(i.color.rgb * _Bright, i.color.a > .5 ? -1 : abs(i.color.a - .3) < .1 ? 1 : 0); o.fog = DragonFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.uv.zw), a = i.col.rgb; lit += half3(.120, .112, .190) * saturate(1 - dot(lit, half3(.35, .45, .2)) * 3.6); // light the snow around throws into deep shade, as on the ground
            half rag = i.col.a < -.5 ? 1 : 0;
            #else
            half3 lit = ALP_FARLIGHT * i.col.rgb, a = 1; half rag = 0;
            #endif
            i.col.a = saturate(i.col.a);
            half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws); lit = lerp(lit, DR_SUNLIGHT * (.22 + .45 * abs(dot(n, DR_SUN))) + DR_SHADELIGHT, rag); half l = dot(t.rgb, half3(.3, .5, .2)), lum = dot(lit, half3(.3, .5, .2));
            half3 c = t.rgb * a * (lit + i.col.a * .55);
            half f = 1 - saturate(dot(n, v)); f *= f; half3 r = reflect(-v, n); half s = saturate(dot(r, DR_SUN)); s *= s; s *= s; s *= s; s *= s;
            c += (DragonSkyColour(r) * (f * .22 * saturate(lum * 2)) + DR_SUNLIGHT * s * .5 * saturate(lit.r * 1.6 - .4)) * (.25 + l) * (1 - i.col.a * .4);
            half rime = smoothstep(.70, 1.05, n.y * .70 + dot(n, half3(.55, .1, -.55)) * .40 + (l - .30) * .95) * (1 - t.a) * (1 - rag); // cloth that waves shakes the snow off and takes the evening light itself: its few points of baked light are too coarse
            half4 mid = half4(.5, 0, .5, 0); half3 snow = DragonSnow(half3(.95, .95, .97) * lit, mid, mid, v) * (.80 + .22 * l); half heap = smoothstep(.66, .84, min(t.g, t.b)) * smoothstep(1.1, 1.4, min(a.g, a.b)) * (1 - i.col.a) * (1 - t.a); // the same snow as on the ground
            c = lerp(DragonKnee(c, .62, .34), snow, max(rime * .85, heap));
            c = lerp(c, t.rgb * half3(1.55, 1.30, 1.0), t.a);
            return half4(lerp(c, i.fog.rgb, i.fog.a * (1 - t.a * .55)), 1);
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
