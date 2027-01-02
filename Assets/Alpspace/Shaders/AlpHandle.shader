// The grab rings in the air (RideBuild.Handles): unlit, each breathing round its own middle (uv.xyz), colour from the vertices
Shader "Alp/Handle" {
    SubShader {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+10" "RenderPipeline" = "UniversalPipeline" }
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 pos : POSITION; half4 col : COLOR; float3 mid : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos : SV_POSITION; half4 col : COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float beat = sin(_Time.y * 5.0 + i.mid.x * 9.0 + i.mid.y * 7.0);
                float3 p = i.mid + (i.pos.xyz - i.mid) * (1.0 + 0.13 * beat);
                o.pos = TransformObjectToHClip(p); o.col = half4(i.col.rgb * half(1.1 + 0.25 * beat), 0.92); return o;
            }
            half4 frag(V i) : SV_Target { return i.col; }
            ENDHLSL
        }
    }
}
