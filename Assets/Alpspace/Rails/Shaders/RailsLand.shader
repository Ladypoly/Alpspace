// The mountains round the line: one picture with light and shadow painted in, and close by the snow's and the stone's own grain.
Shader "Alpspace/Rails/Land" {
Properties { [NoScaleOffset] _MainTex ("Lit land, stone in alpha", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+20" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(RailReach(ws)); o.uv = i.uv; o.ws = ws; o.n = TransformObjectToWorldNormal(i.normal); o.fog = AlpFog(ws); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 m = abs(normalize(i.n)); half4 t = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, i.uv, smoothstep(.88, .60, m.y) * 5); // the picture is laid on from above: on steep walls it is drawn out to streaks, there only its broad tone counts
            float2 p = m.y > .62 ? i.ws.xz : m.x > m.z ? i.ws.zy : i.ws.xy;
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .043), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .0117 + .3);
            half g = lerp(.80 + d.r * .22 + e.r * .20, .15 + d.b * .85 + e.b * .95, t.a); half near = saturate(i.fog.a * 1.5);
            // stone close by: snow lies on its ledges, level bands that the big picture is too coarse for
            half4 k = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, float2(p.x * .0060 + i.ws.y * .0009, i.ws.y * .031 + p.x * .0021)), q = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, float2(p.x * .021, i.ws.y * .083));
            half ledge = smoothstep(.50, .68, k.r * .62 + q.r * .38 + (e.r - .5) * .35) * t.a * (1 - near) * saturate(m.y * 2.2 - .25); t.rgb = lerp(t.rgb, t.rgb * half3(3.6, 4.1, 4.6) + half3(.02, .03, .05), ledge * .85);
            return RailOut(t.rgb * lerp(g, 1, near), i.fog);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
