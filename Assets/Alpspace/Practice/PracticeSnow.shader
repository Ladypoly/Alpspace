// The trick ramp's snow, rock and ice in one.  Its light stands in the vertex colours (taken from First Thaw's own light picture), its look is ThawGround's snow, so both read as one mountain.
Shader "Alpspace/PracticeSnow" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, glint A", 2D) = "gray" {} [NoScaleOffset] _Soil ("Rock G", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        struct A { float4 vertex : POSITION; half3 normal : NORMAL; half4 light : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half4 lit : TEXCOORD1; float2 uv : TEXCOORD2; half4 fog : TEXCOORD3; half3 n : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.lit = half4(i.light.rgb * 1.25, i.light.a); o.n = TransformObjectToWorldNormal(i.normal); o.uv = i.uv; o.fog = AlpFog(o.ws); return o; }
        half4 Grain(float2 q, float2 a, float2 b) { float2 s = float2(.055, .042), l = float2(.017, .012), f = float2(.21, .17); return half4(SAMPLE_TEXTURE2D_GRAD(_Soil, sampler_Soil, q * s, a * s, b * s).g, SAMPLE_TEXTURE2D_GRAD(_Soil, sampler_Soil, q * l + .2, a * l, b * l).g, SAMPLE_TEXTURE2D_GRAD(_Soil, sampler_Soil, q * f + .6, a * f, b * f).g, 0); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 face = abs(cross(ddy(i.ws), ddx(i.ws))); float2 p = i.uv.x > 9.4 && i.uv.x < 9.6 && face.x > face.y ? i.ws.zy : i.ws.xz; /* 9.5: the strip under the yard's snow (PracticeSeam): where it stands upright, its grain is laid from the side */ float3 w = _WorldSpaceCameraPos - i.ws; float dist = length(w); float3 v = w / dist; half3 lit = i.lit.rgb; half near = saturate(1.25 - dist / 260), lum = dot(lit, half3(.3, .5, .2));
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31); half2 to = normalize(ALP_SUN.xz);
            half r0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + to * .018).r, r1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13).r, r2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13 + to * .016).r;
            // the groomer's comb runs down the track; it fades where its lines would flicker
            half track = smoothstep(5.0, 4.7, abs(i.uv.x)) * step(i.uv.y, 1), fine = saturate(1.2 - dist * .045), comb = (sin(i.uv.x * 52) * .5) * fine * track;
            half g = saturate(.62 + ((d.r - r0) * .75 * near * (1 - track * .6) + (r1 - r2) * .50 + comb * .16) * (.4 + lum) * 1.15 + (e.r - .5) * .70 + (r1 - .5) * .20);
            half3 snow = min(lit, .46 + .44 * (1 - exp(-max(lit - .46, 0) / .44))) * lerp(half3(.56, .68, .88), half3(1.06, 1.04, 1.0), g);
            half spark = d.a * smoothstep(.86, 1, frac(d.a * 7.0 + dot(v, half3(31, 17, 23)))) * lum * near; snow += half3(1, .97, .90) * spark * 1.7;
            half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back; snow += half3(1, .92, .78) * back * lum * .10;
            // sprayed on the snow as racers do it, soft and patchy: the edge to jump from in the colour of each lane, and where to crouch
            float2 px = fwidth(i.uv) + .02; float x = abs(i.uv.x), z = -i.uv.y; half on = step(x, 5.02) * step(0, z) * step(i.uv.y, 1); int lane = clamp((int)floor(2.5 - i.uv.x / 2.0), 0, 4); float mid = abs(frac(i.uv.x / 2.0 + .5) - .5) * 2.0; // how far from the middle of the lane
            half3 own = lane == 0 ? half3(.05,.26,.72) : lane == 1 ? half3(.95,.45,.03) : lane == 2 ? half3(.80,.05,.30) : lane == 3 ? half3(.03,.45,.20) : half3(.35,.10,.62);
            half fray = (d.r - .5) * .5, lip = smoothstep(.18, 0, abs(z - .75) - .40 + fray) * smoothstep(.16, 0, mid - .80 + fray), start = smoothstep(.12, 0, abs(z - 49.0) - .12 + fray * .5) * smoothstep(.14, 0, mid - .50 + fray), crouch = smoothstep(.16, 0, abs(z - 14) - .16 + fray * .6) * smoothstep(.14, 0, mid - .62 + fray);
            half dye = max(max(lip, start), crouch) * on * (.62 + (d.r - .5) * .9); snow = lerp(snow, snow * lerp(own, half3(.05,.26,.72), saturate(crouch)) * 1.6, saturate(dye));
            // bare rock: read from the side, the grey of the great peak; the snow's rim breaks up along its grain
            half3 n = normalize(i.n); float3 dx = ddx(i.ws), dy = ddy(i.ws);
            UNITY_BRANCH if (i.lit.a > .02) {
                // from the three sides, blended where the face turns: no stretched grain under an overhang, no crease where the side changes
                half3 m = abs(n); m *= m; m *= m; m *= m; m /= m.x + m.y + m.z; half r3 = 0, r4 = 0, r5 = 0;
                UNITY_BRANCH if (m.x > .06) { half4 q = Grain(i.ws.zy, dx.zy, dy.zy); r3 += q.x * m.x; r4 += q.y * m.x; r5 += q.z * m.x; } else m.x = 0;
                UNITY_BRANCH if (m.y > .06) { half4 q = Grain(i.ws.xz, dx.xz, dy.xz); r3 += q.x * m.y; r4 += q.y * m.y; r5 += q.z * m.y; } else m.y = 0;
                UNITY_BRANCH if (m.z > .06) { half4 q = Grain(i.ws.xy, dx.xy, dy.xy); r3 += q.x * m.z; r4 += q.y * m.z; r5 += q.z * m.z; } else m.z = 0;
                half sum = 1 / (m.x + m.y + m.z); r3 *= sum; r4 *= sum; r5 *= sum;
                half3 rock = (half3(.085, .078, .072) + half3(.56, .53, .49) * saturate(r3 * .80 + r4 * .42 + r5 * .28 - .34)) * lit; half bare = smoothstep(.30, .62, i.lit.a + (r3 - .5) * .55 + (r4 - .5) * .35); rock *= lerp(.62, 1, smoothstep(.55, .85, bare)); snow = lerp(snow, rock, bare);
            }
            UNITY_BRANCH if (i.uv.y > 62) { half3 plain = lerp(lit * half3(.80, .90, 1.0), snow, smoothstep(.35, .7, n.y)); // ice, 140: rough and lit through, below that it runs out into the snow; 180: the slab to read on, dark and calm
                float2 q = abs(n.y) > .6 ? p : abs(n.x) > abs(n.z) ? i.ws.zy : i.ws.xy; half slab = step(160, i.uv.y) * step(i.uv.y, 200), g1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (q - v.xz * .4) * .23 + .17).g, g2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, (q - v.xz * 1.3) * .08 + .61).g, k = saturate(g1 * .7 + g2 * .6);
                half fres = 1 - saturate(dot(n, v)); fres *= fres; half3 ice = (lit + .16) * lerp(half3(.10, .42, .60), half3(.55, .88, .97), k) + half3(.01, .07, .10) + fres * half3(.20, .34, .42) + half3(1, .95, .85) * pow(saturate(dot(normalize(n + (g1 - .5) * .5), normalize(v + ALP_SUN))), 50) * lum * .5;
                snow = lerp(ice, half3(.012, .050, .095) + half3(.02, .07, .10) * k, slab);
                half din = i.uv.x; snow = lerp(snow, lerp(half3(.16, .44, .58), half3(.03, .12, .22), smoothstep(0, .75, din)) * (.45 + k * .9) + half3(.10, .55, .75) * smoothstep(.75, 1, din) * (.6 + g2 * .5), step(200, i.uv.y)); // inside: darker the deeper, and a blue glow from where it goes on
                half icy = smoothstep(.22, .62, (i.uv.y - 60) * .0125 + (k - .62) * .5 * step(i.uv.y, 139)); snow = lerp(plain, snow, icy);
            }
            return half4(lerp(snow, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
