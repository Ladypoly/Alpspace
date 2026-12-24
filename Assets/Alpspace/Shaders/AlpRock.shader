Shader "Alpspace/Rock" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz);
            o.pos = TransformWorldToHClip(ws);
            o.uv = float4(i.uv * 1.7, i.uv * .33); o.col = i.color; o.fog = AlpFog(ws);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.uv.xy);
            half4 e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.uv.zw);
            // weathered faces: broad stains, sharp cracks, cool shade and warm sun
            half crack = smoothstep(.18, .62, d.b);
            half stain = smoothstep(.30, .70, e.b);
            half lum = dot(i.col.rgb, half3(.3, .5, .2));
            half3 tone = lerp(half3(.24, .24, .34), half3(.80, .58, .44), saturate(stain * .55 + lum * .75 - .1));
            half3 stone = (i.col.rgb + half3(.035, .045, .085)) * tone * (.42 + crack * 1.05);
            half cover = smoothstep(.34, .58, i.col.a + (e.r - .5) * .8 - (d.b - .5) * .7);
            half3 c = lerp(stone, (i.col.rgb + half3(.02, .03, .06)) * lerp(half3(.82, .90, 1), 1.08, d.r), cover);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
