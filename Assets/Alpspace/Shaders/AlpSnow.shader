Shader "Alpspace/Snow" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; half3 sky : TEXCOORD4; float2 light : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz);
            o.pos = TransformWorldToHClip(o.ws);
            o.uv = i.uv; o.light = AlpLightUV(i.light); o.n = TransformObjectToWorldNormal(i.normal);
            o.fog = AlpFog(o.ws);
            float3 v = normalize(o.ws - _WorldSpaceCameraPos);
            float3 r = reflect(v, normalize(o.n)); r.y = abs(r.y) + .05;
            o.sky = AlpSky(normalize(r));
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half3 a = b.rgb, lit = AlpBakedLight(i.light); b.rgb *= lit;
            half3 n = normalize(i.n);
            float2 side = n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy;
            float2 p = n.y > .6 ? i.ws.xz : side;
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21);
            half4 e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            float3 v = normalize(_WorldSpaceCameraPos - i.ws);
            half lum = dot(b.rgb, half3(.3, .5, .2));
            // snow: the texture holds wind ripples and lumps as if lit by the sun, stronger where the sun reaches; their hollows glow blue
            half g = saturate(.60 + ((d.r - .5) * 1.15 + (e.r - .5) * 1.0) * (.35 + lum * .8));
            half3 snow = b.rgb * lerp(half3(.62, .74, 1.0), half3(1.12, 1.07, 1.0), g);
            half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23)) );
            half spark = d.a * smoothstep(.86, 1, glint) * saturate(1.3 - length(_WorldSpaceCameraPos - i.ws) * .025) * lum;
            half back = pow(saturate(dot(-v, ALP_SUN)), 6);
            snow += half3(1, .86, .66) * spark * 2.2 + half3(1, .62, .34) * back * lum * .12;
            UNITY_BRANCH if (AlpSpring() > 0) { // round the hut this snow meets First Thaw's: the same light bend, ripples and colours as in ThawGround
                half2 to = normalize(ALP_SUN.xz); half r0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + to * .018).r, r1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13).r, r2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13 + to * .016).r;
                half l2 = dot(lit, half3(.3, .5, .2)), g3 = saturate(.62 + ((d.r - r0) * .75 + (r1 - r2) * .50) * (.4 + l2) * 1.15 + (e.r - .5) * .70 + (r1 - .5) * .20);
                half3 bent = min(lit, .46 + .44 * (1 - exp(-max(lit - .46, 0) / .44)));
                half3 fresh = bent * lerp(1, a, .85) * lerp(half3(.56, .68, .88), half3(1.06, 1.04, 1.0), g3) + half3(1, .97, .90) * spark * 1.7;
                snow = lerp(snow, fresh, AlpSpring());
            }
            // the volcano's bare ground: where the picture is dark there is stone. Its own grain breaks the edge, so snow stays lying in the cracks
            half dark = saturate(1.35 - max(a.r, max(a.g, a.b)) * 5) * _AlpMood, bare = smoothstep(.30, .52, dark + (d.b - .5) * 1.8 + (e.b - .5) * 2.0) * step(.02, dark);
            half3 stone = half3(.105, .092, .098) * lit * saturate(.60 + (d.b - .5) * 5) * saturate(.62 + (e.b - .5) * 5) * 1.9;
            snow = lerp(snow, stone, bare);
            // ice: cracks, depth and the sky in it
            half f = 1 - saturate(dot(n, v)); f = f * f;
            half3 ice = 0;
            UNITY_BRANCH if (b.a > .02) { // cracks lie at two depths and slide past each other as you move; snow has blown over it in patches
                float2 deep = v.xz / max(v.y, .35);
                half g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * .5) * .13 + .17).g, g2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * 1.8) * .055 + .61).g;
                half veins = smoothstep(.52, .86, d.g) * .55 + smoothstep(.50, .82, g1) * .45 + smoothstep(.50, .80, g2) * .30;
                ice = b.rgb * (.34 + g2 * .5) + lit * half3(.34, .52, .60) * veins * .62 + i.sky * (.04 + f * .62) * (.35 + lum * .5);
                half drift = smoothstep(.50, .74, e.r * .75 + d.r * .35 - .02); ice = lerp(ice, lit * half3(.80, .88, .97), drift * .75);
            }
            half3 h = normalize(v + ALP_SUN);
            ice += half3(1, .70, .40) * pow(saturate(dot(normalize(n + (d.ggg - .5) * half3(.35, 0, .35)), h)), 90) * lum * .8;
            half3 c = lerp(snow, ice, b.a);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.86, .88, .92)
        #include "AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
