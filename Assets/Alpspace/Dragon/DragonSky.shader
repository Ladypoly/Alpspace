// The evening painted all round by tools/dragon_sky.py, and over it the northern light: green curtains that wander, with rays that run along them. It writes depth, so the game's own sky is never drawn.
Shader "Alpspace/DragonSky" {
Properties { [NoScaleOffset] _MainTex ("Evening", 2D) = "gray" {} [NoScaleOffset] _Clouds ("Drift", 2D) = "gray" {} _Rush ("The dragon breathes", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+400" }
    Pass {
        ZWrite On Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        CBUFFER_START(UnityPerMaterial) half _Rush; CBUFFER_END
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.d = i.vertex.xyz; o.pos = AlpSkyClip(TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * AlpSkyAt(1475)), 20); return o; }
        half3 Curtain(float az, float el, float seed, float low, float tall, float2 span, float t) { // one curtain: its hem wanders, rays stand on it
            float hem = low + .050 * sin(az * 2.3 + seed + t * .05) + .026 * sin(az * 6.1 - t * .08 + seed * 2) + .010 * sin(az * 17 + t * .21 + seed);
            float h = (el - hem) / tall; if (h < -.12 || h > 1.6) return 0;
            half ray = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(az * .62 + seed + t * .0032 + h * .012, seed * .37 + t * .0011), 1).r, fine = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(az * 2.6 - t * .0060 + seed, .5 + seed * .2), 1).r;
            half k = smoothstep(.34, .78, ray * .72 + fine * .36), up = saturate(h), body = smoothstep(-.10, .03, h) * exp(-up * lerp(6.5, 2.4, k)) * (.25 + 1.2 * k) * smoothstep(1.6, .8, h);
            half on = smoothstep(span.x, span.x + .7, az) * smoothstep(span.y, span.y - .7, az);
            return lerp(half3(.10, 1.0, .52), half3(.30, .22, .85), saturate(up * 1.7 - .15)) * (body * on);
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d); float az = atan2(d.x, d.z), el = asin(d.y); float2 uv = float2(az / 6.2831853 + .5, sqrt(saturate(el / 1.5707963)));
            float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half3 c = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy).rgb;
            UNITY_BRANCH if (d.y > .10) { float t = _Time.y; half3 a = Curtain(az, el, 1.3, .36, .42, float2(-1.0, 2.6), t) * .62 + Curtain(az, el, 4.1, .52, .50, float2(-2.9, 1.0), t) * .42; c += a * ((1 - .6 * saturate(dot(c, half3(.4, .5, .3)) * 2)) * (1 + _Rush * 1.6)); }
            return half4(lerp(c, DragonHaze(d), max(smoothstep(.006, -.008, d.y), .82 * smoothstep(.085, -.010, d.y))), 1);
        }
        ENDHLSL
    }
} }
