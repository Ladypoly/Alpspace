// Melt water: runs down the ribbon, clear over the stones, white where it falls. uv.x across, uv.y along in 6 m; colour r fall, g inside, b beginning
Shader "Alpspace/ThawStream" {
Properties { [NoScaleOffset] _Soil ("Lumps in alpha, gravel in blue", 2D) = "gray" {} [NoScaleOffset] _Light ("Light", 2D) = "gray" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-30" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_Soil); SAMPLER(sampler_Soil);
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 v : TEXCOORD1; half4 fog : TEXCOORD2; half3 lit : TEXCOORD3; half3 col : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.uv = i.uv; o.col = i.color.rgb; o.v = _WorldSpaceCameraPos - ws; o.fog = ThawFog(ws); o.lit = ThawLightV(i.vertex.xz);
            o.pos = TransformWorldToHClip(ThawReach(ws + normalize(o.v) * min(length(o.v) * .004, 2.5))); return o; // a little towards the eye, so coarse far ground never cuts it
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 v = normalize(i.v); float t = _Time.y; half fall = i.col.r;
            half a = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, float2(i.uv.x * .22, i.uv.y * lerp(1.1, .16, fall) - t * lerp(.30, .30, fall))).a, b = SAMPLE_TEXTURE2D(_Soil, sampler_Soil, float2(i.uv.x * .53 + .4, i.uv.y * lerp(2.3, .25, fall) - t * lerp(.55, .42, fall))).a;
            half foam = smoothstep(.80 - fall * .72, 1.06 - fall * .55, a * .55 + b * .55 + (abs(i.uv.x) - .5) * .10), edge = smoothstep(0, .45, i.col.g + (a - .5) * .35) * i.col.b;
            half3 n = normalize(half3((a - b) * .35, 1, (a + b - 1) * .35)); half f = 1 - saturate(dot(v, n)); f = .04 + .7 * f * f * f;
            half3 r = reflect(-v, n); r.y = abs(r.y); half3 c = lerp(half3(.035, .115, .115) * i.lit, AlpSky(r) * .8, f) + half3(1, .96, .88) * pow(saturate(dot(n, normalize(v + ALP_SUN))), 140) * i.lit.r * 1.6;
            c = lerp(c, half3(.92, .96, 1) * (i.lit * .95 + .06), foam * .9);
            return half4(lerp(c, i.fog.rgb, i.fog.a), edge * lerp(.42 + f * .55, 1, foam));
        }
        ENDHLSL
    }
} }
