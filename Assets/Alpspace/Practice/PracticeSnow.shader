// The practice track's piled snow. Its light stands in the vertex colours (taken from First Thaw's own light picture), its look is ThawGround's snow, so both read as one mountain.
Shader "Alpspace/PracticeSnow" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 vertex : POSITION; half3 light : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 lit : TEXCOORD1; float2 uv : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.lit = i.light * 1.25; o.uv = i.uv; o.fog = AlpFog(o.ws); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 p = i.ws.xz; float3 w = _WorldSpaceCameraPos - i.ws; float dist = length(w); float3 v = w / dist; half near = saturate(1.25 - dist / 260), lum = dot(i.lit, half3(.3, .5, .2));
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31); half2 to = normalize(ALP_SUN.xz);
            half r0 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21 + to * .018).r, r1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13).r, r2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .061 + .13 + to * .016).r;
            // the groomer's comb runs down the track; it fades where its lines would flicker
            half track = smoothstep(5.0, 4.7, abs(i.uv.x)) * step(i.uv.y, 1), fine = saturate(1.2 - dist * .045), comb = (sin(i.uv.x * 52) * .5) * fine * track;
            half g = saturate(.62 + ((d.r - r0) * .75 * near * (1 - track * .6) + (r1 - r2) * .50 + comb * .16) * (.4 + lum) * 1.15 + (e.r - .5) * .70 + (r1 - .5) * .20);
            half3 snow = min(i.lit, .46 + .44 * (1 - exp(-max(i.lit - .46, 0) / .44))) * lerp(half3(.56, .68, .88), half3(1.06, 1.04, 1.0), g);
            half spark = d.a * smoothstep(.86, 1, frac(d.a * 7.0 + dot(v, half3(31, 17, 23)))) * lum * near; snow += half3(1, .97, .90) * spark * 1.7;
            half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back; snow += half3(1, .92, .78) * back * lum * .10;
            // dyed snow: the edge to jump from in the colour of each lane, a broken line where to crouch, and the rims of the run
            float2 px = fwidth(i.uv) + .02; float x = abs(i.uv.x), z = -i.uv.y; half on = step(x, 5.02) * step(0, z); int lane = clamp((int)floor(2.5 - i.uv.x / 2.0), 0, 4); float mid = abs(frac(i.uv.x / 2.0 + .5) - .5) * 2.0; // how far from the middle of the lane
            half3 own = lane == 0 ? half3(.05,.26,.72) : lane == 1 ? half3(.95,.45,.03) : lane == 2 ? half3(.80,.05,.30) : lane == 3 ? half3(.03,.45,.20) : half3(.35,.10,.62);
            half lip = smoothstep(px.y, 0, abs(z - .55) - .42) * smoothstep(px.x, 0, mid - .88), start = smoothstep(px.y, 0, abs(z - 41.4) - .16) * smoothstep(px.x, 0, mid - .58), crouch = smoothstep(px.y, 0, abs(z - 12) - .2) * smoothstep(px.x, 0, mid - .66), rim = smoothstep(px.x, 0, abs(x - 4.92) - .09) * step(z, 43);
            half dye = max(max(lip, start), max(crouch, rim)) * on * (.8 + (d.r - .5) * .8); snow = lerp(snow, snow * lerp(own, half3(.05,.26,.72), saturate(max(crouch, rim))) * 1.6, saturate(dye));
            return half4(lerp(snow, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
