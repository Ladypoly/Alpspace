// Dark stone without a layout of its own: the picture is laid on from the side a face looks to. Picture: r tone, g hollows, ba which way the grain faces.
// Vertex colour: r tone of this column, g how near the foot, b 1 for ice, .5 for settled snow (drawn as RailsSnow draws the slope). Snow lies wherever it can lie.
Shader "Alpspace/Rails/Basalt" {
Properties { [NoScaleOffset] _MainTex ("Grain", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "RailsKit.hlsl"
        #define RailsMix(a, b) (a)
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; float2 light : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(RailReach(o.ws)); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.light = AlpLightUV(i.light); o.fog = AlpFog(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n), m = abs(n);
            float2 p = m.y > .75 ? i.ws.xz : m.x > m.z ? i.ws.zy : i.ws.xy;
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, p * .21 + i.col.r * 3.7);
            half2 g = t.ba * 2 - 1; half3 q = m.y > .75 ? half3(g.x, 0, g.y) : m.x > m.z ? half3(0, g.y, g.x) : half3(g.x, g.y, 0);
            half3 f = normalize(n + q * .9), v = normalize(_WorldSpaceCameraPos - i.ws), baked = AlpBakedLight(i.light);
            UNITY_BRANCH if (abs(i.col.b - .5) < .12) {
                half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21); half2 to = half2(-.45, .89); half e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + to * .018).r, w = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .043 + .31).r;
                half smooth = saturate(dot(n, ALP_SUN)), seen = RailSeen(baked, smooth), calm = lerp(.4, 1, smoothstep(.45, .85, n.y)); float dist = length(_WorldSpaceCameraPos - i.ws); half near = saturate(1.2 - dist / 70), close = saturate(1.3 - dist / 26), ripple = 0;
                half r1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13).r, r2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13 + to * .016).r; float2 wq = float2(p.x * .31 + p.y * .95, p.x * .95 - p.y * .31) * float2(.46, .075); // the slope's own ripples and drifts run on over it
                UNITY_BRANCH if (close > .01) ripple = (SAMPLE_TEXTURE2D_LOD(_Detail, sampler_Detail, wq, 0).r - SAMPLE_TEXTURE2D_LOD(_Detail, sampler_Detail, wq + float2(.030, 0), 0).r) * 1.5 * close;
                half k = saturate(.62 + ((d.r - e) * .75 * near + (r1 - r2) * .70 + ripple * 1.1) * calm * (.45 + .55 * seen) + ((w - .5) * .80 + (r1 - .5) * .25) * calm); half3 light = baked * lerp(half3(.44, .56, .84), half3(1.05, .99, .91), k);
                half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back; half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23)));
                half3 s = half3(.97, .96, .98) * light + half3(1, .80, .52) * (d.a * smoothstep(.86, 1, glint) * seen * (1.6 + back * 3)) + half3(1, .52, .20) * back * (.05 + seen * .12);
                return RailOut(s, i.fog);
            }
            half snowy = smoothstep(.55, .85, f.y + (t.g - .5) * .35 + i.col.g * .60 * smoothstep(.05, .55, n.y));
            half4 big = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, p * float2(.037, .052) + .37), fine = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, p * .83 + .11); // whole beds of it lighter and darker, and grain for who stands close
            half3 stone = lerp(half3(.082, .080, .092), half3(.255, .238, .235), saturate(t.r * .55 + big.r * .65 - .1)) * (.8 + .4 * i.col.r) * (.35 + t.g * .9) * (.62 + big.g * .55) * (.70 + fine.g * .5);
            half3 c = lerp(stone, half3(.86, .88, .93), snowy) * baked * (.62 + .75 * saturate(dot(f, ALP_SUN) * .5 + .5));
            half rim = 1 - saturate(dot(f, v)); rim *= rim; // glassy stone takes the sky along its edges
            c += (1 - snowy) * rim * rim * t.g * lerp(baked, AlpSky(reflect(-v, f)), .5) * .22;
            UNITY_BRANCH if (i.col.b > .02) { // old ice: cracks and bubbles lie deeper than its face and slide past each other as you move, and light soaks through it
                float2 look = m.y > .75 ? v.xz : m.x > m.z ? v.zy : v.xy; half deep = max(dot(n, v), .35);
                half4 low = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, (p - look / deep * 1.1) * .075 + i.col.r); half in1 = 1 - low.g, face = saturate(dot(n, v));
                half3 g2 = normalize(n + q * .35); half r2 = 1 - saturate(dot(g2, v)); r2 *= r2;
                half3 body = lerp(half3(.020, .150, .290), half3(.20, .58, .74), saturate(low.r * .75 + r2 * .7 + i.col.r * .2 - .15)); // thick and dark in the middle, pale where it turns away
                half3 ice = body * (baked * 1.15 + half3(.030, .075, .105)) + smoothstep(.45, .85, in1) * face * baked * half3(.30, .50, .56) * .55;
                ice += r2 * r2 * lerp(baked, AlpSky(reflect(-v, g2)), .4) * .55 + pow(saturate(dot(reflect(-v, g2), ALP_SUN)), 24) * baked * .5;
                half frost = smoothstep(.62, .88, g2.y + (t.g - .5) * .3); c = lerp(c, lerp(ice, half3(.80, .89, .97) * baked, frost), i.col.b);
            }
            return RailOut(c, i.fog);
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
        #define ALP_META_COLOR(t, c) (abs((c).b - .5) < .12 ? half3(.86, .88, .92) : lerp(half3(.13, .115, .12), half3(.34, .62, .72), (c).b))
        #include "RailsMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
