Shader "Alpspace/Snow" {
Properties {
    [NoScaleOffset] _MainTex ("Baked light and colour, ice in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; half3 sky : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz);
            o.pos = TransformWorldToHClip(o.ws);
            o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.normal);
            o.fog = AlpFog(o.ws);
            float3 v = normalize(o.ws - _WorldSpaceCameraPos);
            float3 r = reflect(v, normalize(o.n)); r.y = abs(r.y) + .05;
            o.sky = AlpSky(normalize(r));
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half3 n = normalize(i.n);
            float2 side = n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy;
            float2 p = n.y > .6 ? i.ws.xz : side;
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21);
            half4 e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            float3 v = normalize(_WorldSpaceCameraPos - i.ws);
            half lum = dot(b.rgb, half3(.3, .5, .2));
            half steep = smoothstep(.62, .40, n.y);
            // snow: wind ripples, glints that flash as the eye moves
            half g = saturate(.62 + (d.r - .5) * .9 + (e.r - .5) * .8);
            half3 snow = b.rgb * lerp(half3(.70, .80, 1.0), half3(1.08, 1.05, 1.0), g);
            half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23)) );
            half spark = d.a * smoothstep(.86, 1, glint) * lum;
            half back = pow(saturate(dot(-v, ALP_SUN)), 6);
            snow += half3(1, .86, .66) * spark * 2.2 + half3(1, .62, .34) * back * lum * .12;
            // rock shows where nothing holds snow
            half band = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, float2((i.ws.x + i.ws.z) * .012, i.ws.y * .09)).b;
half crack = smoothstep(.18, .62, d.b);
            half3 stone = (b.rgb + half3(.03, .04, .08)) * lerp(half3(.24, .24, .34), half3(.80, .58, .44), saturate(smoothstep(.3, .7, band) * .55 + lum * .7 - .1)) * (.42 + crack * 1.05);
            snow = lerp(snow, stone, steep * smoothstep(.40, .55, e.b * .6 + band * .5 + steep * .18) * (1 - b.a));
            // ice: cracks, depth and the sky in it
            half f = 1 - saturate(dot(n, v)); f = f * f;
            half3 ice = b.rgb * (.30 + d.g * .62 + e.g * .42) + i.sky * (.05 + f * .55) * (.35 + lum * .5);
            half3 h = normalize(v + ALP_SUN);
            ice += half3(1, .70, .40) * pow(saturate(dot(normalize(n + (d.ggg - .5) * half3(.35, 0, .35)), h)), 90) * lum * .8;
            half3 c = lerp(snow, ice, b.a);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
