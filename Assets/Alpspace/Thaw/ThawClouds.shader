// The spring sky's clouds: a painted ring of heaped clouds that drifts round the eye. R how bright, G how thick, B the rim that glows against the sun
Shader "Alpspace/ThawClouds" {
Properties { [NoScaleOffset] _MainTex ("Clouds", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-50" }
    Pass {
        Blend One OneMinusSrcAlpha
        ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.d = i.vertex.xyz;
            o.pos = TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * AlpSkyAt(1470)); return o; // behind everything the long view pulls closer
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d); float2 uv = float2(atan2(d.x, d.z) / 6.2831853 + .5 + _Time.y * .00012, sqrt(saturate(asin(d.y) / 1.5707963)));
            float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half4 t = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy); half s = saturate(dot(d, ALP_SUN)); s *= s; s *= s; s *= s;
            half3 c = lerp(half3(.42, .53, .70), half3(1.0, .985, .955), t.r) + half3(.55, .50, .40) * t.b * s;
            half low = smoothstep(.16, .0, d.y); c = lerp(c, AlpHaze(d), low * .75); half a = t.g * smoothstep(0, .035, d.y);
            return half4(c * a, a);
        }
        ENDHLSL
    }
} }
