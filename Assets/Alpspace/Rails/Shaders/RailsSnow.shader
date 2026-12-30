// Snow in evening light. The lightmap has the big shapes; ripples and lumps from the detail picture are lit by the real sun, their hollows glow blue, light soaks through crests that stand against it.
Shader "Alpspace/Rails/Snow" {
Properties {
    [NoScaleOffset] _MainTex ("Colour, ice in alpha", 2D) = "white" {}
    [Enum(Off,0,Front,1,Back,2)] _Cull ("Faces left out", Float) = 2 // the far copies draw both sides: a valley wall seen from outside is a hill, not a thin rim in the sky
    [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        Cull [_Cull]
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 fog : TEXCOORD3; half3 sky : TEXCOORD4; float2 light : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz);
            o.pos = TransformWorldToHClip(RailReach(o.ws));
            o.uv = i.uv; o.light = AlpLightUV(i.light); o.n = TransformObjectToWorldNormal(i.normal);
            o.fog = AlpFog(o.ws);
            float3 v = normalize(o.ws - _WorldSpaceCameraPos), r = reflect(v, normalize(o.n)); r.y = abs(r.y) + .05;
            o.sky = AlpSky(normalize(r));
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half3 lit = AlpBakedLight(i.light), n = normalize(i.n);
            float2 side = n.x * n.x > n.z * n.z ? i.ws.zy : i.ws.xy, p = n.y > .6 ? i.ws.xz : side;
            float3 v = _WorldSpaceCameraPos - i.ws; half dist = length(v); v /= dist; half near = saturate(1.2 - dist / 70); // fine grain only close up, further off calm drifts
            half2 to = half2(-.45, .89); // a step towards the sun: where the snow rises in it, it is lit, behind a lump it falls into blue
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31);
            half r0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + to * .018).r, r1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13).r, r2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13 + to * .016).r;
            half smooth = saturate(dot(n, ALP_SUN)), seen = RailSeen(lit, smooth), calm = lerp(.4, 1, smoothstep(.45, .85, n.y));
            // close up the ripples the wind has drawn across the way; long drifts lie in the picture
            half ripple = 0;
            float2 wq = float2(p.x * .31 + p.y * .95, p.x * .95 - p.y * .31) * float2(.46, .075); half close = saturate(1.3 - dist / 26); UNITY_BRANCH if (close > .01) ripple = (SAMPLE_TEXTURE2D_LOD(_Detail, sampler_Detail, wq, 0).r - SAMPLE_TEXTURE2D_LOD(_Detail, sampler_Detail, wq + float2(.030, 0), 0).r) * 1.5 * close;
            half slope_ = ((d.r - r0) * .75 * near + (r1 - r2) * .70 + ripple * 1.1) * calm * (.45 + .55 * seen), g = saturate(.62 + slope_ + ((e.r - .5) * .80 + (r1 - .5) * .25) * calm);
            half3 light = lit * lerp(half3(.44, .56, .84), half3(1.05, .99, .91), g);
            // tracks of those who rode here before: a board's single line and pairs of skis, they come and go
            half old = saturate(1.25 - dist / 60) * smoothstep(.72, .84, n.y) * (1 - saturate(b.a * 9)); float2 way = i.ws.xz;
            UNITY_BRANCH if (old > .01) {
                float a1 = way.x + sin(way.y * .061) * 3.1 + sin(way.y * .023 + 1.7) * 6, a2 = way.x + sin(way.y * .105 + .6) * 4.6 - sin(way.y * .017) * 5, d1 = (frac(a1 / 11) - .5) * 11, d2 = (frac(a2 / 19) - .5) * 19; float soft = .035 + dist * .004;
                half groove = (1 - smoothstep(.045, .045 + soft, abs(abs(d1) - .17))) * smoothstep(.47, .56, e.r * .6 + r1 * .4), board = (1 - smoothstep(.13, .13 + soft * 1.6, abs(d2))) * smoothstep(.45, .54, r1 * .4 + e.r * .6), rim = (1 - smoothstep(.05, .05 + soft, abs(d2 - .27))) * (board > 0 || abs(d2) < .4) * smoothstep(.45, .54, r1 * .4 + e.r * .6);
                light *= lerp(1, half3(.74, .81, .95), saturate(groove + board) * old * .85) * (1 + rim * old * .10 * seen);
            }
            half marked = saturate((b.g - max(b.r, b.b)) * 9); b.rgb = lerp(b.rgb, b.ggg, saturate(marked * 4));
            half3 snow = b.rgb * light * half3(.97, .96, .98);
            half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back;
            half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23))), spark = d.a * smoothstep(.86, 1, glint) * seen * near;
            snow += b.rgb * (half3(1, .80, .52) * spark * (1.6 + back * 3) + half3(1, .52, .20) * back * seen * (.10 + .22 * saturate(e.r - .35)));
            UNITY_BRANCH if (marked > .02) { half bare = smoothstep(.0, .06, d.r * .6 + r1 * .4 - 1.02 + marked * .44); snow = lerp(snow, half3(.165, .152, .158) * lit * saturate(.55 + d.b * .7 + (d.r - r0) * 4), bare * near); }
            half f = 1 - saturate(dot(n, v)); f = f * f;
            half3 c = snow;
            UNITY_BRANCH if (b.a > .02) { // ice: cracks lie at two depths and slide past each other as you move; snow has blown over it in patches
                float2 deep = v.xz / max(v.y, .35); half lum = dot(lit, half3(.3, .5, .2));
                half g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * .5) * .13 + .17).g, g2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (p - deep * 1.8) * .055 + .61).g;
                half veins = smoothstep(.52, .86, d.g) * .55 + smoothstep(.50, .82, g1) * .45 + smoothstep(.50, .80, g2) * .30;
                half3 ice = b.rgb * lit * (.34 + g2 * .5) + lit * half3(.34, .52, .60) * veins * .62 + i.sky * (.06 + f * .75) * (.35 + lum * .5);
                half drift = smoothstep(.50, .74, e.r * .75 + d.r * .35 - .02); ice = lerp(ice, lit * half3(.80, .88, .97), drift * .75);
                ice += half3(1.3, .80, .38) * pow(saturate(dot(normalize(n + (d.ggg - .5) * half3(.35, 0, .35)), normalize(v + ALP_SUN))), 70) * seen;
                c = lerp(snow, ice, b.a);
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
        #define ALP_META_COLOR(t, c) t.rgb * half3(.86, .88, .92)
        #include "RailsMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
