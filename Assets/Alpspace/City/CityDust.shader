// Snow the wind carries through the city: fine flakes that glitter against the sun and now and then a veil of powder. One small mesh that travels with the eye.
// Vertex: 0 to 1 in the box. uv: corner, -1 to 1. Colour: r size, g 1 for a veil, b a number of its own.
Shader "Alpspace/CityDust" {
Properties { _Box ("Box, metres", Vector) = (34, 16, 34, 0) _Veil ("Box of the veils", Vector) = (110, 26, 110, 0) [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        CBUFFER_START(UnityPerMaterial) float4 _Box, _Veil; CBUFFER_END
        struct V { float4 pos : SV_POSITION; half4 uv : TEXCOORD0; half4 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float t = _Time.y; half own = i.color.b * 6.28, veil = step(.5, i.color.g); float3 box = lerp(_Box.xyz, _Veil.xyz, veil), cam = _WorldSpaceCameraPos;
            float3 wind = lerp(float3(2.6, -.55, 1.1), float3(5.2, -.25, 2.0), veil), p = i.vertex.xyz + wind * t / box + float3(sin(t * 1.1 + own), sin(t * 1.7 + own * 2) * .5, cos(t * .8 + own)) * .3 * (1 - veil) / box;
            float3 q = frac(p - cam / box) - .5, ws = cam + q * box; float l = length(ws - cam); half edge = max(abs(q.x), max(abs(q.y), abs(q.z))), sun = saturate(dot((ws - cam) / max(l, .01), ALP_SUN)); sun *= sun; sun *= sun;
            float4 c = TransformWorldToHClip(ws); float size = lerp(lerp(.006, .014, i.color.r) * (1 + l * .05), 3.4 + 2.6 * i.color.r, veil); float2 k = i.uv * float2(lerp(1, 2.2, veil), lerp(1, .55, veil));
            c.xy += float2(k.x * UNITY_MATRIX_P._m00, k.y * UNITY_MATRIX_P._m11) * size; o.pos = c; o.uv = half4(i.uv, own, veil);
            half seen = (1 - smoothstep(.36, .5, edge)) * smoothstep(lerp(.5, 14, veil), lerp(1.4, 30, veil), l);
            half3 lit = lerp(half3(.86, .92, 1.04), half3(1.25, 1.12, .98), sun); o.col = half4(lit, seen * lerp(.55 + .45 * sin(t * 6 + own * 7) * i.color.r, .16 + .16 * sun, veil)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half d = saturate(1 - dot(i.uv.xy, i.uv.xy));
            half a = i.uv.w > .5 ? d * d * smoothstep(.25, .85, SAMPLE_TEXTURE2D_BIAS(_Clouds, sampler_Clouds, i.uv.xy * float2(.10, .07) + i.uv.z + float2(-_Time.y * .02, 0), 2).r) : smoothstep(0, .6, d); return half4(i.col.rgb, i.col.a * a);
        }
        ENDHLSL
    }
} }
