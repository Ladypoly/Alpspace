// Inside the mountain, on the way back up to the start of the trick ramp: a tunnel of ice flows past round the eyes while the board is carried. The object's size says how far it is closed, 0 to 1: it closes from behind
// towards the far end and opens from the far end, so its light is the way out. Drawn after the world's solid things and before the sky: boards, hands and signs inside it stay. A ring of light every 22 m, less than two a second.
Shader "Alpspace/PracticeTube" {
Properties { [NoScaleOffset] _Detail ("Ice G", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="AlphaTest+40" "DisableBatching"="True" }
    Pass {
        ZWrite On ZTest LEqual Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        static const float Speed = 38;
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 at : TEXCOORD0; float3 way : TEXCOORD1; half2 much : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        float2 bend(float z) { return float2(sin(z * .043) * 2.6 + sin(z * .019) * 5, sin(z * .031) * 1.6); } // the tunnel's own way through the ice
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            #if defined(USING_STEREO_MATRICES)
            float3 eye = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
            #else
            float3 eye = _WorldSpaceCameraPos;
            #endif
            float run = fmod(_Time.y, 600) * Speed, z = i.vertex.z, far = z + run, a = i.uv.x * 6.2831853; float2 q = i.vertex.xy;
            q *= 1 + .10 * sin(far * .42 + a * 2) + .07 * sin(far * .23 - a * 3); // bulges
            float2 h = bend(run + .5) - bend(run - .5); q += bend(far) - bend(run) - h * z; // straight ahead where the eye is, winding further on
            float3 p = float3(q, z); o.pos = TransformWorldToHClip(eye + p); 
            if (o.pos.w > 2.6) { float d = 2.6 + (o.pos.w - 2.6) * .004; o.pos.z = (UNITY_MATRIX_P._m23 - UNITY_MATRIX_P._m22 * d) / d * o.pos.w; } // further off than the nose of the board it hides the rocks that stand in the mountain, and still folds in the right order
            o.way = p; o.at = float4(i.uv.x, far, z, 0); o.much = half2(saturate(length(TransformObjectToWorldDir(float3(1, 0, 0), false))), 0); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 t = float2(i.at.x * 3, i.at.y * .055); half g = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, t).g, k = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, t * float2(2, 2.3) + .37).g, ice = saturate(g * .75 + k * .45);
            half ahead = normalize(i.way).z; clip(lerp(-1.15, 1.02, i.much.x) - ahead + (ice - .5) * .22 * (1 - i.much.x)); // the edge of the opening is broken ice
            half off = saturate(abs(i.at.z) / 105), ring = pow(saturate(cos(i.at.y * .2856) * .5 + .5), 14); // a soft ring of light every 22 m
            half3 c = lerp(half3(.018, .085, .16), half3(.16, .46, .60), ice * ice) * (.62 + ring * .75) + half3(.10, .42, .52) * ring * .30;
            c = lerp(c, half3(.42, .82, .95), off * off * step(0, i.at.z)); c *= 1 - .75 * off * step(i.at.z, 0) * 3 * (1 - off);
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
