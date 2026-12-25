// The lake: clear at its shore, deep green and blue further out, the mountains upside down in it (a round picture taken from its middle). Ripples run with the wind.
// vertex colour r: depth
Shader "Alpspace/ThawWater" {
Properties { [NoScaleOffset] _Round ("Picture round the lake", 2D) = "gray" {} [NoScaleOffset] _Soil ("Lumps in alpha", 2D) = "gray" {} [NoScaleOffset] _Light ("Light", 2D) = "gray" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_Round); SAMPLER(sampler_Round); TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        struct A { float4 vertex : POSITION; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; float3 v : TEXCOORD1; half4 fog : TEXCOORD2; half deep : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.p = i.vertex.xyz; o.pos = TransformWorldToHClip(ThawReach(ws)); o.v = _WorldSpaceCameraPos - ws; o.fog = ThawFog(ws); o.deep = i.color.r;
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float d = length(i.v); half3 v = i.v / d; float2 xz = i.p.xz, t = _Time.y * float2(.012, .017);
            half fine = saturate(1.1 - d / 90);
            // the slope of small waves, from two pictures that slide over each other
            half a = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz * .045 + t).a, b = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz.yx * .071 - t * 1.3).a, e = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz * .31 + t * 5).a, f = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz.yx * .27 - t * 4).a;
            half2 w = half2(a - b, a + b - 1) * .030 + half2(e - f, e + f - 1) * .040 * fine; w *= lerp(1, .30, saturate(d / 500)) * (.30 + .8 * saturate(SAMPLE_TEXTURE2D(_Soil, sampler_Soil, xz * .0021 + t * .2).a * 1.6 - .3)); // calm in some places, ruffled in others
            half3 n = normalize(half3(w.x, 1, w.y)), r = reflect(-v, n); r.y = abs(r.y) + .004;
            float el = asin(saturate(r.y)) / 1.5707963;
            float2 uv = float2(atan2(r.x, r.z) / 6.2831853 + .5, sqrt(el)); float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half3 sky = SAMPLE_TEXTURE2D_GRAD(_Round, sampler_Round, uv, gx, gy).rgb;
            half fr = 1 - saturate(v.y); fr = .03 + .97 * fr * fr * fr * fr * fr; fr = min(fr * 1.15, .92) * lerp(1, .55, saturate((d - 250) / 700)); // from high up the water's own colour shows
            half3 lit = ThawLight(xz); half deep = saturate(i.deep);
            half3 body = lerp(half3(.22, .56, .50), half3(.010, .150, .185), saturate(sqrt(deep) * 1.35)) * (lit * .8 + .08);
            half s = saturate(dot(n, normalize(v + ALP_SUN))); half3 glit = half3(1, .95, .86) * (pow(s, 900) * 6 + pow(s, 120) * .22) * saturate(lit.r * 1.6 - .3);
            half see = lerp(saturate(.10 + deep * 16), 1, saturate(d / 260)); // the stones on the ground show near the shore
            half alpha = saturate(max(see, fr) + dot(glit, 1));
            half3 c = lerp(body, sky, fr) + glit;
            return half4(lerp(c, i.fog.rgb, i.fog.a), alpha);
        }
        ENDHLSL
    }
} }
