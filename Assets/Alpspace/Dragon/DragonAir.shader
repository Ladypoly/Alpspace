// What moves in the air. _Kind 1: snow adrift, vertex 0 to 1 in a box that travels with the eye, colour r size, b own. 3: light between the ribs, uv x along, y across. 4: smoke over the chimneys, vertex the chimney, uv corner, uv1 x when, y own.
Shader "Alpspace/DragonAir" {
Properties { [NoScaleOffset] _Clouds ("Drift", 2D) = "gray" {} _Kind ("1 snow, 3 shafts, 4 smoke", Float) = 1 _Box ("Box, metres", Vector) = (30, 16, 30, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        CBUFFER_START(UnityPerMaterial) float4 _Box; float _Kind; CBUFFER_END
        struct V { float4 pos : SV_POSITION; half2 uv : TEXCOORD0; half4 col : TEXCOORD1; float2 way : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float t = _Time.y; float3 cam = _WorldSpaceCameraPos; o.uv = i.uv; o.way = 0;
            if (_Kind > 3.5) {
                float a = frac(t * .055 + i.light.x); float3 ws = TransformObjectToWorld(i.vertex.xyz) + float3(3.2 * a * a + sin(a * 7 + i.light.y * 40) * .35, 11 * a, 1.4 * a); float l = length(ws - cam); float4 c = TransformWorldToHClip(ws); float s, k; sincos(a * 1.4 + i.light.x * 30, s, k);
                c.xy += float2(i.uv.x * k - i.uv.y * s, i.uv.x * s + i.uv.y * k) * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * (.45 + 2.6 * a); o.pos = c; half to = saturate(dot((ws - cam) / l, DR_SUN)); half d = smoothstep(0, .08, a) * (1 - a) * (1 - a) * .34 * smoothstep(3, 9, l) * smoothstep(420, 300, l);
                o.col = half4((DR_SHADELIGHT * 1.1 + DR_SUNLIGHT * (.16 + .5 * to * to * to)) * d, d); o.way = i.light.xy * 3 + a * .1; return o;
            }
            if (_Kind > 2.5) {
                float3 ws = TransformObjectToWorld(i.vertex.xyz), v = ws - cam; float l = length(v); o.pos = TransformWorldToHClip(ws); half to = saturate(dot(v / l, DR_SUN)); half3 n = normalize(TransformObjectToWorldNormal(i.normal)); half flat = abs(dot(n, v / l));
                o.col = half4(half3(1, .54, .25) * ((.10 + .30 * to * to) * smoothstep(.05, .5, flat) * smoothstep(1.5, 9, l) * (1 - smoothstep(190, 260, l))), 0); o.way = float2(i.uv.x * .8 + i.vertex.x * .05, i.uv.y * .07 + i.vertex.z * .013 + t * .006); return o;
            }
            float3 wind = float3(1.1, -.55, -.7); half own = i.color.b * 6.28; float3 p = i.vertex.xyz + (wind * t + float3(sin(t * .6 + own), sin(t * .8 + own * 2), cos(t * .5 + own)) * .55) / _Box.xyz;
            float3 q = frac(p - cam / _Box.xyz) - .5, ws = cam + q * _Box.xyz; half edge = max(abs(q.x), max(abs(q.y), abs(q.z))); float l = length(ws - cam); float4 c = TransformWorldToHClip(ws);
            c.xy += i.uv * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * lerp(.010, .026, i.color.r); o.pos = c; half to = saturate(dot((ws - cam) / l, DR_SUN)); half a = (1 - smoothstep(.36, .5, edge)) * smoothstep(1.6, 4, l) * .62; if (a <= .004) o.pos = float4(0, 0, -5, 1); // none close to the face
            half flick = saturate(sin(t * 2.3 + own * 9)); flick *= flick; o.col = half4((half3(.44, .38, .60) + DR_SUNLIGHT * (to * to * .55 + flick * .35)) * a, a * .8); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (_Kind > 3.5) { half e = saturate(1 - dot(i.uv, i.uv)), s = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, i.uv * .11 + i.way).r; return i.col * (e * e * smoothstep(.25, .75, s + e * .25)); }
            if (_Kind > 2.5) { half e = 1 - i.uv.y * i.uv.y, s = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, i.way).r; e *= e; return i.col * (e * e * smoothstep(0, .16, i.uv.x) * smoothstep(1, .45, i.uv.x) * (.45 + s)); }
            return i.col * smoothstep(0, .6, saturate(1 - dot(i.uv, i.uv)));
        }
        ENDHLSL
    }
} }
