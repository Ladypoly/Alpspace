// The timber of the trick ramp: the hut's own wood sheet, its light in the vertex colours (tools/practice_shape.py). No light map of its own.
// The fourth of the colour says what it is: 0 bare wood, .5 painted (the colour is the paint, the grain only shades it), 1 a lamp, which shines by itself.
Shader "Alpspace/PracticeTimber" {
Properties { [NoScaleOffset] _MainTex ("The hut's timber sheet", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 lit : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.lit = half4(i.color.rgb * 1.25, i.color.a); o.fog = AlpFog(ws); return o; }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half3 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb; half grain = .45 + saturate(dot(t, half3(.21, .72, .07)) / .55) * .7; half3 c = i.lit.rgb * (i.lit.a > .75 ? 1 : i.lit.a > .25 ? grain : t); return half4(lerp(c, i.fog.rgb, i.fog.a), 1); }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
