// Small things in the night air. _Kind 0: stars, places on the unit ball; Light: size, own number. 1: snow that floats round the eye; vertex 0 to 1 in a box. 
Shader "Alpspace/FairAir" {
Properties { _Kind ("0 stars, 1 snow", Float) = 0 _Box ("Box, metres", Vector) = (26, 16, 26, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20" }
    Pass {
        Blend One One ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "FairKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _Box; float _Kind; CBUFFER_END
        struct V { float4 pos : SV_POSITION; half2 uv : TEXCOORD0; half3 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 cam = _WorldSpaceCameraPos; float t = _Time.y; o.uv = i.uv; float size; float3 ws;
            if (_Kind < .5) { float up = AlpSkyAt(1475) * .98; ws = cam + i.vertex.xyz * up; size = i.light.x * up; half low = smoothstep(.015, .16, i.vertex.y); o.col = i.color.rgb * low * (.72 + .28 * sin(t * (1.1 + frac(i.light.y * 7) * 1.6) + i.light.y * 70)); }
            else {
                half own = i.color.b * 6.28; float3 p = i.vertex.xyz + (float3(.35, -.75, -.25) * t + float3(sin(t * .7 + own), sin(t * .9 + own * 2) * .3, cos(t * .6 + own)) * .45) / _Box.xyz; float3 q = frac(p - cam / _Box.xyz) - .5; ws = cam + q * _Box.xyz; half edge = max(abs(q.x), max(abs(q.y), abs(q.z))); float l = length(ws - cam);
                size = lerp(.010, .022, i.color.r) * (1 + .02 * l); o.col = half3(.42, .50, .66) * ((1 - smoothstep(.34, .5, edge)) * smoothstep(1.2, 3.5, l) * .65);
            }
            float4 c = TransformWorldToHClip(ws); if (_Kind < .5) c = AlpSkyClip(c, 25); c.xy += i.uv * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * size; o.pos = c; return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half a = saturate(1 - dot(i.uv, i.uv)); return half4(i.col * (a * a), 0); }
        ENDHLSL
    }
} }
