// Water that froze while it broke. uv: metres along the crest and up the face, over 16. Light: the lightmap.
// Colour: r how thick the ice is behind this place, g how much foam, b how freely the sun shines on its other side, a over .5: up the face is to the left of the crest's direction.
// Picture: r height, g where foam lies first, ba which way the skin faces.
Shader "Alpspace/WaveIce" {
Properties { [NoScaleOffset] _MainTex ("Face of a wave", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G", 2D) = "gray" {} [NoScaleOffset] _Crack ("Cracks R, bubbles G", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "WaveKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Crack); SAMPLER(sampler_Crack);
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; float4 uv : TEXCOORD4; half2 life : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.uv = float4(i.uv, AlpLightUV(i.light)); o.fog = WaveFog(o.ws);
            // life: broad light that wanders slowly through the ice, and now and then a crack that runs along the wall and is gone. x light, y crack
            float t = _Time.y; float3 q = o.ws; half s1 = sin(q.z * .052 - t * .42 + sin(q.x * .06 + t * .17) * 1.4 + q.y * .07), s2 = sin(q.z * .021 + t * .23 + q.y * .11);
            float cell = floor(q.z / 140), own = frac(sin(cell * 12.99) * 437.58), turn = frac(t / (9 + 5 * own) + own); // every 140 m keep their own time
            float at = (q.z / 140 - cell) * .8 + .1, run = turn * 14 - at * 1.2; half flash = smoothstep(0, .10, run) * exp(-max(run, 0) * 3.2) * smoothstep(1.9, 1.5, turn * 14) * smoothstep(.10, .16, at) * smoothstep(.90, .84, at);
            o.life = half2(saturate(s1 * .6 + s2 * .4) * 1.0, flash); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n0 = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws), baked = AlpBakedLight(i.uv.zw);
            half3 along = normalize(half3(0, 0, 1) - n0 * n0.z), up = cross(n0, along) * (i.col.a > .5 ? 1 : -1);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy), w = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy * float2(.23, .17) + .37);
            half2 g = (t.ba * 2 - 1) * .85 + (w.ba * 2 - 1) * .75;
            half3 n = normalize(n0 + along * g.x + up * g.y);
            half face = saturate(dot(n0, v)), thin = 1 - i.col.r;
            // a second skin deeper in: bubbles and old foam that slide past the face as you move
            half2 look = half2(dot(v, along), dot(v, up)) / max(face, .35); half4 low = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy * .61 - look * .055 + .19);
            half thick = saturate(sqrt(i.col.r) * 1.04 - .03 + (t.r - .5) * .34 + (w.r - .5) * .40);
            // colour of the light that comes through this much ice
            half3 through = lerp(half3(.42, .92, .66), half3(.045, .40, .31), smoothstep(0, .15, thick)); through = lerp(through, half3(.006, .085, .088), smoothstep(.11, .42, thick)); through = lerp(through, half3(.0015, .016, .021), smoothstep(.36, .80, thick));
            half behind = saturate(dot(-n, WAVE_SUN) * .65 + .35), to = saturate(dot(-v, WAVE_SUN)); to *= to;
            half3 sun = WAVE_SUNLIGHT * (i.col.b * behind * (.75 + 1.6 * to));
            half lum = dot(baked, half3(.3, .5, .2));
            half3 body = through * (sun * (1.10 + .85 * i.life.x) + half3(.02, .12, .09) * i.life.x + baked * .85 + half3(.040, .075, .080)) * (.50 + .90 * t.r);
            body += smoothstep(.45, .9, low.g) * through * (baked + sun * .6) * .55 * face; // old foam inside
            UNITY_BRANCH if (i.life.y > .01) { half k = SAMPLE_TEXTURE2D(_Crack, sampler_Crack, i.uv.xy * .75 + .13).r; body += half3(.45, 1.0, .82) * (k * k * 1.6 + .05) * i.life.y; }
            // the skin takes the sky, wet ribs flash
            half f = 1 - saturate(dot(n, v)); f *= f; f *= f;
            half3 r = reflect(-v, n); half open = saturate(lum * 2.2);
            half3 above = WaveSkyColour(r); above = lerp(above, dot(above, half3(.3, .5, .2)) * half3(.55, 1.08, 1.0), .72); // green water, never brown
            half3 ice = lerp(body, above * (.35 + .65 * open), (.035 + .60 * f) * (1 - .6 * t.g));
            half glint = saturate(dot(r, WAVE_SUN)); glint *= glint; glint *= glint; glint *= glint; glint *= glint; glint *= glint; ice += half3(.80, 1.0, .86) * glint * glint * saturate(baked.r * 1.6 - .35) * .55;
            ice = ice * (1.06 / (1 + .22 * dot(ice, half3(.3, .5, .2)))); // the brightest places keep their green
            // foam
            half most = i.col.g, foam = smoothstep(1.02 - most, 1.30 - most, t.g * .80 + w.g * .34 + .10);
            half3 slit = WaveSnowLight(baked), white = half3(.84, .93, .95) * (slit * (.72 + .45 * t.r) + sun * half3(.30, .42, .36) * thin + half3(.02, .035, .04));
            half3 c = lerp(ice, white, foam);
            // snow, wherever it can lie
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.ws.xz * .21); half snow = smoothstep(.62, .84, n0.y + g.y * .10 + (d.r - .5) * .22 + (w.r - .5) * .18);
            c = lerp(c, half3(.94, .97, .99) * slit * lerp(half3(.72, .82, .93), half3(1.10, 1.07, 1.03), saturate(.62 + (d.r - .5) * (.5 + lum * .6))), snow);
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
        #define ALP_META_COLOR(t, c) lerp(lerp(half3(.30, .78, .66), half3(.05, .22, .24), (c).r), half3(.80, .88, .90), (c).g * .7)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
