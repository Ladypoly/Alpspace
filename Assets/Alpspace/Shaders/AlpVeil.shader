// A flurry that closes over the eyes for a jump between places. _Tint.a runs 0 to 1: shut from .4 to .62, open at 1.
Shader "Alpspace/Veil" {
Properties { _Tint ("Colour, time in alpha", Color) = (.92,.95,1,0) _Glow ("Flakes", Color) = (1,1,1,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Overlay" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint, _Glow; CBUFFER_END
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); o.d = i.vertex.xyz; return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 d = normalize(i.d); half t = _Tint.a, shut = saturate(t / .4) * saturate((1 - t) / .38);
            float2 u = float2(atan2(d.x, d.z) * 5, d.y * 7 + _Time.y * 1.6 + t * 6); float2 c = frac(u) - .5; float k = frac(sin(dot(floor(u), float2(12.9, 78.2))) * 43758.5);
            half flake = smoothstep(.22 * k, 0, length(c + (k - .5) * .5)) * shut;
            half edge = saturate(shut * 1.7 - (.7 - abs(d.y) * .5 - k * .12));
            return half4(lerp(_Tint.rgb * (.86 + .14 * d.y), _Glow.rgb, flake), saturate(max(edge, flake * .9)));
        }
        ENDHLSL
    }
} }
