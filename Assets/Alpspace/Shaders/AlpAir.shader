// The air going up out of the wind tunnel: thin streaks that climb and fade, on an open tube. uv: round the tube, height 0..1
Shader "Alp/Air" {
    SubShader {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Pass {
            Blend SrcAlpha One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 pos : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.pos.xyz); o.uv = i.uv; return o; }
            half4 frag(V i) : SV_Target {
                float lane = floor(i.uv.x * 48.0), seed = frac(sin(lane * 91.7) * 4375.85);
                float t = frac(i.uv.y * (1.2 + seed) - _Time.y * (1.1 + seed * 0.9) + seed * 7.0);
                float across = 1.0 - abs(frac(i.uv.x * 48.0) * 2.0 - 1.0);
                float a = smoothstep(0.55, 1.0, t) * pow(across, 3.0) * step(0.45, seed) * smoothstep(0.0, 0.08, i.uv.y) * (1.0 - i.uv.y);
                return half4(0.75, 0.9, 1.0, a * 0.55);
            }
            ENDHLSL
        }
    }
}
