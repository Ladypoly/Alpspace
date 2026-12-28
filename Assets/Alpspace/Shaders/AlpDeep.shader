// A whole section from far off in one draw: its picture was taken from the lit section itself (VillageBuild.Paint), so snow, rock, caps, houses and light are the real ones.
// Firs are cards out of the same picture and turn to the eye: uv1.x is how far a corner stands beside the trunk, their light is in the vertex colour.
Shader "Alpspace/Deep" {
Properties { [NoScaleOffset] _MainTex ("Picture, divided by 1.5, cut in alpha", 2D) = "white" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); float3 v = ws - _WorldSpaceCameraPos;
            ws.xz += normalize(float2(v.z, -v.x) + 1e-5) * i.light.x;
            o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.fog = AlpFog(ws);
            half b = saturate(dot(normalize(v), ALP_SUN)); b *= b; o.col = half4(i.color.rgb * ALP_FARLIGHT, b * b * b * .12); // snow glows a little towards the sun, as close by
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half a = saturate((t.a - .36) / max(fwidth(t.a), .02) + .5); clip(a - .1);
            half3 c = t.rgb * i.col.rgb; c += half3(1, .62, .34) * i.col.a * dot(c, half3(.3, .5, .2));
            return half4(lerp(c, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
} }
