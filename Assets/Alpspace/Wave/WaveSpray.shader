// Fine spray that never came down, and snow that drives with the storm. uv: corner, -1 to 1.
// Hanging (_Drive 0): vertex the drop's place, uv1 x its size in metres, y a number of its own; it glitters. Driving (_Drive 1): vertex 0 to 1 in a box that travels with the eye, colour r size, b own.
// Beam (_Drive 2): the lighthouse's light: uv x along, y across; it turns.
Shader "Alpspace/WaveSpray" {
Properties { _Drive ("0 hangs, 1 drives, 2 beam, 3 shaft", Float) = 0 _Box ("Box, metres", Vector) = (34, 18, 34, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "WaveKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _Box; float _Drive; CBUFFER_END
        struct V { float4 pos : SV_POSITION; half2 uv : TEXCOORD0; half4 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float t = _Time.y; float3 cam = _WorldSpaceCameraPos; o.uv = i.uv;
            if (_Drive > 2.5) { // light that falls through a broken deck
                float3 ws = TransformObjectToWorld(i.vertex.xyz), v = ws - cam; float l = length(v); o.pos = TransformWorldToHClip(ws); half to = saturate(dot(v / l, WAVE_SUN)); half3 n = normalize(TransformObjectToWorldNormal(i.normal)); half flat = abs(dot(n, v / l));
                o.col = half4(half3(1, .80, .50) * ((.10 + .26 * to * to) * smoothstep(.05, .5, flat) * smoothstep(1.5, 9, l) * (1 - smoothstep(120, 170, l))), 0); return o;
            }
            if (_Drive > 1.5) {
                float a = t * .42; float3 p = i.vertex.xyz; p = float3(p.x * cos(a) + p.z * sin(a), p.y, p.z * cos(a) - p.x * sin(a)); float3 ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(ws);
                float3 v = normalize(ws - cam); half3 dir = normalize(TransformObjectToWorldDir(float3(sin(a), 0, cos(a)))); half toward = saturate(dot(-v, dir) * .5 + .5); toward *= toward;
                o.col = half4(half3(1, .82, .52) * (.10 + .34 * toward * toward), 0); return o;
            }
            if (_Drive > .5) {
                half own = i.color.b * 6.28; float3 p = i.vertex.xyz + (float3(3.4, -1.1, -2.2) * t + float3(sin(t * .9 + own), sin(t * 1.3 + own * 2), cos(t * .7 + own)) * .4) / _Box.xyz;
                float3 q = frac(p - cam / _Box.xyz) - .5, ws = cam + q * _Box.xyz; half edge = max(abs(q.x), max(abs(q.y), abs(q.z))); float l = length(ws - cam); float4 c = TransformWorldToHClip(ws), c2 = TransformWorldToHClip(ws + float3(3.4, -1.1, -2.2) * .035);
                float2 along = c2.xy / c2.w - c.xy / c.w; along /= max(length(along), 1e-5); float size = lerp(.0022, .0052, i.color.r); float2 k = along * i.uv.y * 2.6 + float2(-along.y, along.x) * i.uv.x;
                c.xy += k * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * size; o.pos = c; half a = (1 - smoothstep(.36, .5, edge)) * smoothstep(2.2, 6, l) * smoothstep(1, 2.5, c.w) * .45; if (a <= .004 || c2.w < .5) o.pos = float4(0, 0, -5, 1); /* none close to the face */ o.col = half4(half3(.52, .60, .66) * a, a); return o;
            }
            half falls = step(.45, i.light.y); float fall = frac(t * (.07 + .06 * frac(i.light.y * 7)) + i.light.y * 13) * falls; // half of it hangs, the other half drifts off the lip as fine powder
            float3 ws = TransformObjectToWorld(i.vertex.xyz + float3(sin(t * .3 + i.light.y * 40), cos(t * .23 + i.light.y * 60), 0) * .05 + float3(1.6 * sin(i.light.y * 90 + t * .5), -7.5 * fall, -2.5) * fall); float l = length(ws - cam); float4 c = TransformWorldToHClip(ws); float size = max(i.light.x, l * .0011);
            c.xy += i.uv * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * size; o.pos = c; half to = saturate(dot(normalize(ws - cam), WAVE_SUN)); half flick = pow(saturate(sin(t * 1.7 + i.light.y * 90 + dot(normalize(ws - cam), float3(37, 23, 41)))), 6);
            half a = (1 - falls + falls * smoothstep(0, .12, fall) * smoothstep(1, .55, fall)) * saturate(i.light.x / size) * (1 - smoothstep(160, 260, l)) * smoothstep(.4, 1.5, l) * .8; o.col = half4((half3(.40, .56, .56) + WAVE_SUNLIGHT * (to * to * .7 + flick * 1.6)) * a, a * .7); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (_Drive > 1.5) { half e = 1 - i.uv.y * i.uv.y; half k = 1 - i.uv.x; if (_Drive > 2.5) { e *= e; k = smoothstep(0, .16, i.uv.x) * smoothstep(1, .30, i.uv.x); } else k *= k; return i.col * (e * e * k); }
            return i.col * smoothstep(0, .6, saturate(1 - dot(i.uv, i.uv)));
        }
        ENDHLSL
    }
} }
