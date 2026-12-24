Shader "Alpspace/Sky" {
Properties { [NoScaleOffset] _Ranges ("Three mountain bands", 2D) = "black" {} [NoScaleOffset] _Clouds ("Detail", 2D) = "gray" {} }
SubShader {
    Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
    Cull Off ZWrite Off
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Ranges); SAMPLER(sampler_Ranges);
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); o.d = i.vertex.xyz; return o; }
        half4 band(float az, float e, float lo, float hi, float row, float turns, float shift) {
            float v = saturate((e - lo) / (hi - lo));
            float u = frac(az * turns + shift);
            float2 uv = float2(u, (2 - row + .004 + v * .992) / 3);
            float2 dx = float2(ddx(az) * turns, ddx(v) / 3), dy = float2(ddy(az) * turns, ddy(v) / 3);
            if (abs(dx.x) > .2) dx.x = 0; if (abs(dy.x) > .2) dy.x = 0;
            half4 c = SAMPLE_TEXTURE2D_GRAD(_Ranges, sampler_Ranges, uv, dx, dy);
            c.a *= e > lo && e < hi;
            return c;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d);
            half3 c = AlpSky(d);
            // high cirrus
            float2 p = d.xz / max(d.y + .12, .05);
            half w = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * float2(.10, .034) + _Time.y * .0006, 1).r * .6 + SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * float2(.27, .08) + .4, 1).r * .4;
            half cl = smoothstep(.50, .72, w) * smoothstep(.05, .3, d.y);
            c = lerp(c, AlpMix(half3(1.0, .74, .62), half3(.60, .17, .11)) * (.72 + .5 * saturate(dot(d, ALP_SUN))), cl * .55);
            half sun = saturate(dot(d, ALP_SUN));
            c += AlpMix(half3(1.0, .86, .6) * (smoothstep(.99955, .99975, sun) * 3 + pow(sun, 900) * .9), half3(1.0, .30, .10) * (smoothstep(.9985, .99875, sun) * .8 + pow(sun, 160) * .35)); // low and red behind the ash
            float az = atan2(d.x, d.z) / 6.2831853 + .5, e = asin(d.y) * 57.29578;
            half3 hz = AlpHaze(d);
            // the great volcano beyond the valley, still awake: a cone with a broken top, lava in its gullies, and its smoke lit from below
            if (_AlpMood > .5) {
                float size = 1.45, seen = e; float x = ((az - .5) * 360 - 17) / size, w = abs(x) / 19; e /= size; // degrees from its middle
                half n = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(x * .021 + .3, e * .017), 1).r - .5, n2 = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(x * .09, e * .05 + .2), 1).r - .5;
                float slope = 15.5 * pow(saturate(1 - w), 1.75) + n * 1.2 * saturate(w * 5), crest = 11.6 + n2 * .9 + abs(x) * .22;
                float high = min(slope, crest); half inside = smoothstep(high + .10, high - .10, e);
                // smoke first: it leans away on the wind and swells as it climbs
                float up = e - 10.8, lean = x - up * .42 - sin(up * .30 + 1) * .8, wide = 1.5 + max(up, 0) * .36;
                half puff = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(lean / wide * .13 + .5, up * .030 - _Time.y * .0035), 1).r * .6 + SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(lean * .055, up * .075 - _Time.y * .009), 1).r * .4;
                half smoke = smoothstep(1.15, .35, abs(lean) / wide + (.5 - puff) * 1.7) * smoothstep(-.6, .6, up) * smoothstep(34, 14, up);
                half3 soot = lerp(half3(.075, .042, .062), half3(.42, .17, .13), saturate(puff * 1.7 - .55 + (x < 0 ? .1 : 0))) + half3(1.0, .26, .05) * exp(-max(up, 0) * .42) * (.55 + .35 * sin(_Time.y * .9 + puff * 6)) * .9;
                c = lerp(c, soot, smoke * .92);
                half3 rock = lerp(half3(.055, .036, .055), half3(.30, .13, .11), saturate(.45 - x * .05 + n2 * 2.4) * .8); // the sun's side is the left one
                rock = lerp(rock, half3(.50, .30, .34), smoothstep(.02, .20, n2 + n * .4 + (e - 6.5) * .02) * smoothstep(3, 7, e) * .55);
                float gully = abs(frac(x * .135 / max(1 - e / 17, .15) + n * .55 + .08) - .5) * 2; // lava down some of its gullies, breaking up lower down
                half run = smoothstep(.115, .02, gully) * smoothstep(1.5, 5, e + n2 * 9) + smoothstep(.6, 0, abs(e - crest + .25)) * step(abs(x), 3.2) * .7;
                rock += (half3(1.0, .28, .045) * run + half3(.5, .10, .02) * smoothstep(.42, .0, gully) * smoothstep(2, 9, e) * .35) * (.85 + .15 * sin(_Time.y * .7 + e));
                c = lerp(c, lerp(rock, hz, .30 + .5 * smoothstep(7, 0, e)), inside); e = seen;
            }
            half4 r = band(az, e, -7, 13.0, 2, 3, .30); c = lerp(c, lerp(r.rgb * AlpMix(1, half3(.42, .26, .33)), hz, .58), r.a);
            r = band(az, e, -9, 14.5, 0, 2, .12); c = lerp(c, lerp(r.rgb * AlpMix(1, half3(.30, .19, .26)), hz, .36), r.a);
            // the sea of clouds under it all
            float2 q = d.xz / max(-d.y + .02, .02);
            half m = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, q * .05, 2).r;
            half3 sea = lerp(AlpMix(half3(.50, .52, .80), half3(.14, .085, .15)), AlpMix(half3(1.0, .80, .72), half3(.58, .22, .16)), saturate(m * 1.4 - .15 + sun * .25));
            c = lerp(c, lerp(hz, sea, saturate(-d.y * 5)), smoothstep(-2.5, -6.5, e));
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
