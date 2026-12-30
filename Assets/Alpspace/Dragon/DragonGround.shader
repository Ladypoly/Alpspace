// The snow of Dragon's Rest in the last light; where the wind swept it off, old blue ice.
Shader "Alpspace/DragonGround" {
Properties { [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; float4 dist : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(DragonReach(o.ws)); o.uv = float4(i.uv, AlpLightUV(i.light)); o.n = TransformObjectToWorldNormal(i.normal); o.fog = DragonFog(o.ws); o.dist = float4(distance(o.ws, _WorldSpaceCameraPos), i.color.rgb); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); half3 n = normalize(i.n), lit = DragonDrift(DragonLight(i.uv.zw, n), i.dist.yz); lit += half3(.090, .086, .150) * saturate(1 - dot(lit, half3(.35, .45, .2)) * 3.6); // light the snow around throws into deep shade
            float2 p = n.y > .6 ? i.ws.xz : n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy;
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            half3 v = normalize(_WorldSpaceCameraPos - i.ws); half ice01 = smoothstep(.34, .56, b.a * i.dist.w + (d.r - .5) * .45);
            half3 white = b.a > .55 ? half3(.95, .95, .97) : saturate((b.rgb - half3(.055, .150, .200) * b.a) / (1 - b.a)); 
            float2 s2 = normalize(DR_SUN.xz); half dl = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + s2 * .035).r, el = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31 + s2 * .022).r; // the low sun finds every ridge the wind left
            half plain = saturate(dot(n, DR_SUN)), seen = DragonSeen(lit, plain), near = saturate(1.15 - i.dist.x * .028), ridge = (d.r - dl) * .22 * near + (e.r - el) * .95; ridge = ridge / (1 + abs(ridge) * 3.0); ridge *= smoothstep(.5, .7, n.y); half3 snowlit = lit * (1 + ridge * .45 * (1 - seen)) + DR_SUNLIGHT * ((ridge * .58 + .06) * seen);
            d.r = lerp(.5, d.r, .25 + .75 * near); d.a *= near; half3 c = DragonSnow(white * snowlit, d, e, v);
            UNITY_BRANCH if (ice01 > .004) {
                float2 deep = v.xz / max(v.y, .30); half4 k = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (i.ws.xz - deep * .5) * .13 + .4);
                half3 ice = lerp(half3(.05, .17, .27), half3(.22, .55, .64), smoothstep(.3, .75, e.g * .5 + k.g * .5)) * (lit * 1.35 + .05) + lit * half3(.30, .50, .55) * (smoothstep(.60, .95, d.g) * .35);
                half3 m = normalize(n + half3(d.g - .5, 0, e.g - .5) * .10); half f = 1 - saturate(dot(m, v)); f *= f; f *= f; half3 r = reflect(-v, m); r.y = abs(r.y);
                ice = lerp(ice, DragonSkyColour(r), .05 + .55 * f); half s = saturate(dot(r, DR_SUN)); s *= s; s *= s; s *= s; s *= s; s *= s; ice += DR_SUNLIGHT * s * .8 * saturate(lit.r * 1.6 - .4);
                c = lerp(c, ice, ice01);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.88, .88, .91)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
