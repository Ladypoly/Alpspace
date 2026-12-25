// Everything built: the trim sheet under the baked light. Its own light and dark serve as relief: joints, rivets and grain are lit by the real sun where the lightmap says the sun is there.
Shader "Alpspace/Rails/Prop" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; float2 light : TEXCOORD3; half4 n : TEXCOORD4; half4 rim : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz);
            if (i.color.a > .5) ws.z += sin(RailTime() * 7 + i.vertex.y * 2.2 + i.vertex.x) * .16;
            o.pos = TransformWorldToHClip(RailReach(ws)); o.uv = i.uv; o.light = AlpLightUV(i.light); o.fog = AlpFog(ws);
            half ice = saturate(1 - abs(i.color.a - .3) * 10) > 0 ? .62 : 0; o.col = half4(i.color.rgb, ice); // icicles: light comes through them
            half3 n = TransformObjectToWorldNormal(i.normal), v = normalize(_WorldSpaceCameraPos - ws); o.n = half4(n, saturate(dot(n, ALP_SUN)));
            half f = 1 - saturate(dot(n, v)); f *= f; o.rim = half4(AlpSky(reflect(-v, n)) * f * f, pow(saturate(dot(n, normalize(v + ALP_SUN))), 24));
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.light);
            half seen = RailSeen(lit, i.n.w), l = dot(t.rgb, half3(.3, .55, .15));
            half2 g = half2(l - SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv + float2(-.0010, .0007)).g, 0); lit += ALP_SUNLIGHT * seen * clamp(g.x * 1.6, -i.n.w * .8, .6);
            lit += seen * ALP_SUNLIGHT * i.rim.w * l * .35;
            #else
            half3 lit = ALP_FARLIGHT;
            #endif
            half3 c = t.rgb * lerp(i.col.rgb * (lit + i.col.a * half3(1.0, .82, .72)), half3(2.6, 2.0, 1.35), t.a) + i.rim.rgb * dot(lit, .333) * .35 * (1 - t.a);
            i.fog.a *= 1 - t.a * .5; return RailOut(c, i.fog);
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
        #include "RailsMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
