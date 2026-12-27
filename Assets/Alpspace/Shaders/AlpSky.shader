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
            // Five mountains bring a sky of their own and hide this one by depth alone. Where a headset gets that wrong, a bright day would flash through the night: so over them this sky is as dark as theirs.
            float3 here = _WorldSpaceCameraPos; float up = saturate(d.y * 1.4);
            if (here.z < -3800) return half4(abs(here.x) < 1500 ? half3(.002, .002, .005) : here.x > 0 ? lerp(half3(.064, .096, .206), half3(.022, .031, .083), up) : lerp(half3(.199, .126, .174), half3(.021, .024, .065), up), 1); // the moon, the fair, the dragon
            if (here.x > 7500) return half4(lerp(half3(.224, .260, .249), half3(.181, .189, .176), up), 1); // the wave
            if (here.x < -4500 && here.x > -7500) return half4(lerp(half3(.409, .338, .369), half3(.221, .226, .388), up), 1); // the railway
            half3 c = AlpSky(d);
            UNITY_BRANCH if (AlpSpring() > .5) { // spring: a clear sky; the mountain brings its own clouds, and the peaks round it are real
                half s0 = saturate(dot(d, ALP_SUN)); c += half3(1, .96, .86) * (smoothstep(.99955, .99975, s0) * 4 + pow(s0, 1400) * 1.2 + pow(s0, 160) * .22);
                return half4(lerp(c, AlpHaze(d), smoothstep(.0, -.05, d.y)), 1);
            }
            // high cirrus
            float2 p = d.xz / max(d.y + .12, .05);
            half w = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * float2(.10, .034) + _Time.y * .0006, 1).r * .6 + SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * float2(.27, .08) + .4, 1).r * .4;
            half cl = smoothstep(.50, .72, w) * smoothstep(.05, .3, d.y);
            c = lerp(c, AlpMix(half3(1.0, .74, .62), half3(.60, .17, .11)) * (.72 + .5 * saturate(dot(d, ALP_SUN))), cl * .55);
            half sun = saturate(dot(d, ALP_SUN));
            c += AlpMix(half3(1.0, .86, .6) * (smoothstep(.99955, .99975, sun) * 3 + pow(sun, 900) * .9), half3(1.0, .30, .10) * (smoothstep(.9985, .99875, sun) * .8 + pow(sun, 160) * .35)); // low and red behind the ash
            float az = atan2(d.x, d.z) / 6.2831853 + .5, e = asin(d.y) * 57.29578;
            half3 hz = AlpHaze(d);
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
