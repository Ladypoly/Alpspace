// The whole mountain and the land round it in one mesh: rings of squares that follow the eye, fine near it, coarse far off, and read their height from a picture.
// Near squares are the collider's own; further off they melt into the next coarser ring, so nothing pops and nothing gaps.
// vertex: x, z in squares from the middle, y the size of the squares in metres. _Still 1: the land beyond the rings, a mesh that stays where it is and ducks under them.
Shader "Alpspace/ThawGround" {
Properties {
    [NoScaleOffset] _Height ("Height, metres", 2D) = "black" {} [NoScaleOffset] _FarHeight ("Height of the far land", 2D) = "black" {}
    [NoScaleOffset] _Cover ("Snow R, soil G, wet to ice B", 2D) = "white" {} [NoScaleOffset] _Light ("Baked light", 2D) = "gray" {}
    [NoScaleOffset] _Far ("Far land, lit", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} [NoScaleOffset] _Soil ("Grass R, rock G, gravel B, lumps A", 2D) = "gray" {} _Still ("Still land", Float) = 0
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_Far); SAMPLER(sampler_Far); TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        CBUFFER_START(UnityPerMaterial) float _Still; CBUFFER_END
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; float4 v : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 at = ThawAt(); float2 eye = ThawHead().xz - at.xz; float c = i.vertex.y;
            float2 mid = round(eye / (2 * c)) * 2 * c, xz = mid + i.vertex.xz * c;
            float2 odd = frac(abs(i.vertex.xz) * .5) * 2 * c; // half way between two corners of the coarser ring
            float2 far = abs(xz - eye); float k = saturate((max(far.x, far.y) / c - 18) / 8);
            float y, low = 0;
            if (_Still > .5) {
                xz = i.vertex.xz; y = i.vertex.y; c = 16; far = abs(xz - eye); float d = max(far.x, far.y);
                low = 120 * (1 - smoothstep(780, 800, d)) + 7 * (1 - smoothstep(900, 1010, d));
            } else {
                y = Ground(xz); if (c > 20) k = 0;
                if (k > 0 && odd.x + odd.y > 0) y = lerp(y, (Ground(xz + odd) + Ground(xz - odd)) * .5, k);
                if (c > 5 && FieldOpen(xz)) y -= 14; // far off, where a tunnel goes in: out of its mouth, and nobody sees the rest
            }
            float e = max(c, 8);
            o.n = normalize(half3(Ground(xz - float2(e, 0)) - Ground(xz + float2(e, 0)), 2 * e, Ground(xz - float2(0, e)) - Ground(xz + float2(0, e))));
            o.p = float3(xz.x, y, xz.y); float3 ws = o.p + at - float3(0, low + (y > -90 ? PeakRoom(xz) * (12 + .45 * max(y, 0)) : 0), 0);
            o.pos = TransformWorldToHClip(ThawReach(ws)); o.fog = ThawFog(ws); o.v.xyz = _WorldSpaceCameraPos - ws;
            if (_Still < .5 && c < 5 && FieldOpen(xz)) o.pos = asfloat(-1).xxxx; // no number at all: whatever touches this point is not drawn
            float2 edge = min(xz - FIELD, FIELD + FIELD_SIZE - xz); o.v.w = saturate(min(edge.x, edge.y) / 220); // 0: far land only
            return o;
        }
        half3 Knee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); } // bright light bends over softly instead of burning out
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 xz = i.p.xz; float dist = length(i.v.xyz); half3 v = i.v.xyz / dist;
            half3 c = 0;
            UNITY_BRANCH if (i.v.w < 1) {
                c = SAMPLE_TEXTURE2D(_Far, sampler_Far, (xz - FARLAND) / FARLAND_SIZE).rgb;
                half2 g = half2(SAMPLE_TEXTURE2D(_Soil, sampler_Soil, i.p.xy * .0031 + i.p.z * .0011).g, SAMPLE_TEXTURE2D(_Soil, sampler_Soil, i.p.zy * .0083).g); c *= .84 + (g.x + g.y) * .18; // grain for steep faces that the picture is too coarse for
            }
            half3 far = c;
            UNITY_BRANCH if (i.v.w > 0) {
                half4 b = SAMPLE_TEXTURE2D(_Cover, sampler_Cover, FieldUV(xz)); half3 lit = ThawLight(xz); half lum = dot(lit, half3(.3, .5, .2));
                half3 n = normalize(i.n); half near = saturate(1.25 - dist / 260); // fine grain only where it can be seen
                half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, xz * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, xz * .037 + .31);
                half4 s = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz * .23), w = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz * .021 + .37);
                // rock: read from the side, so steep faces keep their grain
                half3 a = n * n; float2 side = a.x > a.z ? i.p.zy : i.p.xy;
                half steep = smoothstep(.80, .60, n.y);
                half r1 = lerp(s.g, SAMPLE_TEXTURE2D(_Soil, sampler_Soil, side * float2(.11, .15)).g, steep), r2 = lerp(w.g, SAMPLE_TEXTURE2D(_Soil, sampler_Soil, side * float2(.013, .021) + .2).g, steep);
                // --- snow: wind ripples and lumps, light side and blue side, softer and wetter further down
                half warm = smoothstep(-700, -1180, i.p.y); // spring has got this far up
                // the picture is a height: a step towards the sun tells which side of a ripple is lit
                half2 to = normalize(ALP_SUN.xz); half r0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, xz * .21 + to * .018).r, r1_ = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, xz * .061 + .13).r, r2_ = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, xz * .061 + .13 + to * .016).r;
                half slope_ = ((d.r - r0) * lerp(.75, .45, warm) * near + (r1_ - r2_) * .50) * (.4 + lum) * 1.15; half g = saturate(.62 + slope_ + (e.r - .5) * .70 + (r1_ - .5) * .20);
                half3 snow = Knee(lit, .46, .44) * lerp(half3(.56, .68, .88), half3(1.06, 1.04, 1.0), g);
                snow *= 1 - warm * saturate((w.a - .45) * .20 + (s.a - .5) * .08); // old spring snow is a little grey, dimpled by the sun
                half glint = frac(d.a * 7.0 + dot(v, half3(31, 17, 23))), spark = d.a * smoothstep(.86, 1, glint) * lum * near;
                snow += half3(1, .97, .90) * spark * lerp(1.7, .8, warm);
                half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back; snow += half3(1, .92, .78) * back * lum * .10;
                // --- ice: deep blue, with cracks that lie under it
                half ice = saturate(b.b * 2 - 1);
                UNITY_BRANCH if (ice > .02) {
                    float2 q = n.y > .55 ? xz : side, deep = v.xz / max(v.y, .35);
                    half g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (q - deep * .5) * .13 + .17).g, g2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (q - deep * 1.8) * .055 + .61).g;
                    half3 blue = (lit + .10) * lerp(half3(.10, .42, .60), half3(.50, .86, .96), saturate(g1 * .7 + g2 * .6)) + half3(.01, .07, .10);
                    blue += half3(1, .95, .85) * pow(saturate(dot(normalize(n + (d.g - .5) * .4), normalize(v + ALP_SUN))), 60) * lum * .6;
                    snow = lerp(snow, blue, smoothstep(.1, .8, ice + (e.r - .5) * .5));
                }
                // --- under it: rock, gravel, last year's grass, green
                half soil = b.g, wet = saturate(1 - b.b * 2) * (1 - ice);
                half3 rock = lerp(half3(.075, .071, .070), half3(.56, .52, .47), saturate(r1 * .62 + r2 * .58 - .12)); rock *= lerp(half3(.92, .97, 1.06), half3(1.10, 1.0, .88), w.a); rock = lerp(rock, rock * half3(.78, .84, .62), saturate(w.a * 1.6 - 1) * warm);
                half cold = smoothstep(-160, -40, i.p.y); rock = lerp(rock, half3(.15, .155, .17) + half3(.42, .41, .405) * saturate(r1 * .95 + r2 * .60 - .42), cold); // round the hut the grey of the great peak
                half3 grit = lerp(half3(.10, .088, .078), half3(.46, .425, .385), s.b * lerp(1, .6, w.g));
                half3 straw = lerp(half3(.14, .100, .052), half3(.58, .47, .27), saturate(s.r * .9 + (w.a - .5) * .25));
                half3 green = lerp(half3(.040, .068, .020), half3(.30, .405, .115), saturate(s.r * .95 + (w.a - .5) * .35)); green = lerp(green, green * half3(1.35, 1.12, .75), smoothstep(.45, .8, w.r));
                half t = soil + (s.a - .5) * .22 + (w.a - .5) * .12;
                half3 bare = lerp(lerp(rock, grit, smoothstep(.12, .24, t)), lerp(straw, green, smoothstep(.70, .92, t)), smoothstep(.42, .54, t));
                bare *= lit * (1 - wet * .45);
                half shine = wet * saturate(s.b * .5 + .3); half f = 1 - saturate(v.y); f *= f;
                bare += shine * (AlpSky(half3(-v.x, abs(v.y) + .1, -v.z)) * (.05 + f * .45) * (.3 + lum) + half3(1, .95, .85) * pow(saturate(dot(normalize(half3(n.x, 1, n.z) + half3(s.b - .5, 0, d.r - .5) * .5), normalize(v + ALP_SUN))), 50) * lum);
                // the snow's rim breaks up along grass and stones, thin snow lets them through, and it casts a small shade
                half rim = b.r + ((s.a - .5) * .34 + (lerp(s.r, r1, step(soil, .3)) - .5) * .30 + (w.a - .5) * .16) * (1 - abs(b.r * 2 - 1) * .55), hard = lerp(.30, .10, near);
                half on = smoothstep(.5 - hard, .5 + hard, rim);
                bare *= lerp(1, .58, smoothstep(.10, .48, rim) * near);
                c = lerp(bare, snow, on);
                c = lerp(far, c, i.v.w);
            }
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
