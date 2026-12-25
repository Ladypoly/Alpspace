// Daylight that falls through a hole in the ice: a round shaft, brightest where it is looked through longest, with snow dust drifting down in it. Normal: out of the shaft. TEXCOORD0.x: how strong here.
Shader "Alpspace/AbyssShaft" {
Properties { [NoScaleOffset] _MainTex ("Clouds", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+20" }
    Blend One One ZWrite Off Cull Back
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; half3 n : TEXCOORD1; half4 v : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz), e = _WorldSpaceCameraPos - ws; o.pos = TransformWorldToHClip(ws); o.p = i.vertex.xyz; o.n = i.normal;
            float l = length(e); o.v = half4(e / l, i.uv.x * saturate(l / 14 - .25) * (1 - smoothstep(170, 300, l))); return o; } // fades before the eye goes into it
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 v = normalize(i.v.xyz), a = half3(-.5505, .4204, .7206); half3 across = v - a * dot(v, a); half f = saturate(dot(normalize(i.n), normalize(across + 1e-4))); f *= f * f;
            float2 q = float2(dot(i.p, float3(.70, 0, .53)), dot(i.p, float3(.23, .90, -.36)));
            half w = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q * float2(.055, .006) + float2(0, _Time.y * .004)).r * .7 + SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q * float2(.021, .013) + _Time.y * float2(.002, .009)).r * .6;
            return half4(half3(.13, .46, .62) * (f * i.v.w * (.18 + w * .55) * .42), 0);
        }
        ENDHLSL
    }
} }
