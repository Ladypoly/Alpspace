// Dark stone without a layout of its own: the picture is laid on from the side a face looks to. Picture: r tone, g hollows, ba which way the grain faces.
// Vertex colour: r tone of this column, g how near the foot, b 1 for ice. Snow lies wherever it can lie.
Shader "Alpspace/Basalt" {
Properties { [NoScaleOffset] _MainTex ("Grain", 2D) = "gray" {} }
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
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; float2 light : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.light = AlpLightUV(i.light); o.fog = AlpFog(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n), m = abs(n);
            float2 p = m.y > .75 ? i.ws.xz : m.x > m.z ? i.ws.zy : i.ws.xy;
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, p * .21 + i.col.r * 3.7);
            half2 g = t.ba * 2 - 1; half3 q = m.y > .75 ? half3(g.x, 0, g.y) : m.x > m.z ? half3(0, g.y, g.x) : half3(g.x, g.y, 0);
            half3 f = normalize(n + q * .9), v = normalize(half3(_WorldSpaceCameraPos - i.ws)), baked = AlpBakedLight(i.light);
            half snowy = smoothstep(.55, .85, f.y + (t.g - .5) * .35 + i.col.g * .75 * step(.02, n.y + .3));
            half3 stone = lerp(AlpMix(half3(.115, .105, .110), half3(.060, .054, .060)), AlpMix(half3(.330, .295, .275), half3(.165, .140, .140)), t.r) * (.8 + .4 * i.col.r) * (.35 + t.g * .9);
            half3 c = lerp(stone, half3(.86, .88, .93), snowy) * baked * (.62 + .75 * saturate(dot(f, half3(-.35, .75, .55)) * .5 + .5));
            half rim = 1 - saturate(dot(f, v)); rim *= rim; // glassy stone takes the sky along its edges
            c += (1 - snowy) * rim * rim * t.g * lerp(baked, AlpSky(reflect(-v, f)), .5) * .22;
            UNITY_BRANCH if (i.col.b > .02) { // old ice: cracks and bubbles lie deeper than its face and slide past each other as you move, and light soaks through it
                float2 look = m.y > .75 ? v.xz : m.x > m.z ? v.zy : v.xy; half deep = max(dot(n, v), .35);
                half4 low = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, (p - look / deep * 1.1) * .075 + i.col.r); half in1 = 1 - low.g, face = saturate(dot(n, v));
                half3 g2 = normalize(n + q * .35); half r2 = 1 - saturate(dot(g2, v)); r2 *= r2;
                half3 body = lerp(half3(.020, .150, .290), half3(.20, .58, .74), saturate(low.r * .75 + r2 * .7 + i.col.r * .2 - .15)); // thick and dark in the middle, pale where it turns away
                half3 ice = body * (baked * 1.15 + half3(.030, .075, .105)) + smoothstep(.45, .85, in1) * face * baked * half3(.30, .50, .56) * .55;
                ice += r2 * r2 * lerp(baked, AlpSky(reflect(-v, g2)), .4) * .55 + pow(saturate(dot(reflect(-v, g2), half3(.25, .85, .46))), 24) * baked * .5;
                half frost = smoothstep(.62, .88, g2.y + (t.g - .5) * .3); c = lerp(c, lerp(ice, half3(.80, .89, .97) * baked, frost), i.col.b);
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
        #define ALP_META_COLOR(t, c) lerp(half3(.13, .115, .12), half3(.34, .62, .72), (c).b)
        #include "AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
