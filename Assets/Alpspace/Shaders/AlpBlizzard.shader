// Snow driving past the cable car: each flake is a soft card drawn out along its way, and a few wide veils of blown powder. All of it moves here, nothing on the CPU.
// UV is the card's corner, second UV (phase, size), size over 2 for a veil. Nothing ever comes through the glass.
Shader "Alpspace/Blizzard" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" "DisableBatching"="True" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct V { float4 pos : SV_POSITION; half4 col : TEXCOORD0; float3 uv : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float t = _Time.y, ph = i.light.x, size = i.light.y; bool veil = size > 1.5; float3 p = i.vertex.xyz; float len = veil ? 34 : 26, fast = veil ? 7.5 : 5.4 + 1.8 * frac(size * 13);
            float run = frac(ph * 7.31 - (t * 1.4 + _AlpWay * .77) * fast / (6 * len)); p.z = (run - .5) * len; float fall = veil ? .25 : 1.0 + .8 * frac(size * 29);
            if (!veil) { p.y = frac((p.y + 2.5) / 7.5 - t * fall / 7.5) * 7.5 - 2.5; float w = t * (1.1 + size) + ph * 40; p.xy += float2(sin(w), cos(w * 1.3)) * .16; }
            half a = smoothstep(0, .16, run) * smoothstep(1, .80, run); float gap = max(abs(p.x) - 1.62, abs(p.z) - 2.42); a *= smoothstep(veil ? 1.2 : .12, veil ? 2.4 : .55, gap);
            float3 ws = TransformObjectToWorld(p), eye = ws - _WorldSpaceCameraPos; float l = max(length(eye), .01); float3 d = eye / l;
            float3 way = normalize(float3(0, -fall, -fast)), across = cross(way, d); across /= max(length(across), .05); float2 c = i.uv - .5;
            float r = veil ? 1 : (.015 + .030 * size * size) * (1 + l * .06), drawn = veil ? 1 : 2.5;
            ws += veil ? way * c.x * 6.5 + across * c.y * 2.3 : way * c.x * r * drawn * 2 + across * c.y * r * 2;
            o.pos = AlpOnlyInside(TransformWorldToHClip(ws)); half3 m = AlpMist(d); o.col = half4(veil ? m * 1.10 : lerp(half3(1.02, 1.04, 1.08), m * 1.12, saturate(l * .055)), a * (veil ? .55 : .96 * saturate(1.25 - l * .05)));
            o.uv = float3(i.uv, veil ? 1 + ph : 0); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 c = i.uv.xy * 2 - 1; half k = saturate(1 - dot(c, c)); half n = i.uv.z > .5 ? smoothstep(.38, .75, SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, i.uv.xy * float2(.55, .26) + i.uv.z * 3.7 + float2(_Time.y * .05, 0)).r) : 1;
            return half4(i.col.rgb, i.col.a * k * (i.uv.z > .5 ? k * n : saturate(k * 1.7)));
        }
        ENDHLSL
    }
} }
