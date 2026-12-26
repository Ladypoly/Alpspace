// The mountain's flanks beyond the run: moonlit snow that sinks into the sea of clouds. Colour: r light, g how deep it lies in the clouds.
Shader "Alpspace/FairLand" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "FairKit.hlsl"
        struct V { float4 pos : SV_POSITION; half3 col : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz), v = ws - _WorldSpaceCameraPos; float l = length(v); half3 n = TransformObjectToWorldNormal(i.normal); half4 fog = FairFog(ws);
            if (l > 1180) ws = _WorldSpaceCameraPos + v * ((1180 + 270 * (1 - exp((1180 - l) * .0004))) / l);
            half3 c = half3(.90, .94, 1) * (FAIR_SHADE + FAIR_MOONLIGHT * saturate(dot(n, FAIR_MOON))) * i.color.r; o.col = lerp(c, FairHaze(v / l), max(fog.a, i.color.g)); o.pos = TransformWorldToHClip(ws); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return half4(i.col, 1); }
        ENDHLSL
    }
} }
