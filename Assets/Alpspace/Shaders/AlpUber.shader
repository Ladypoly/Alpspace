// The props of the specials: a yeti, a cowbell, a fondue pot ... One mesh a move (tools/uber_props.py), one material for all, switched on only while a special runs, and moved here alone.
// Colours sit on the points, alpha is how much they shine. Lit like the boards (AlpGear.shader).
Shader "Alpspace/Uber" {
Properties { _Probe ("Lit by the probes round it (tools/ProbeBuild.cs)", Range(0,1)) = 1 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True" }
    Cull Off
    HLSLINCLUDE
    #pragma warning (disable : 4000) // the compiler takes a return inside an if for a way without one
    #include "Alp.hlsl"
    #include "AlpStunt.hlsl"
    CBUFFER_START(UnityPerMaterial) half _Probe; CBUFFER_END
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float2 a : TEXCOORD0; float2 b : TEXCOORD1; float2 c : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/AmbientProbe.hlsl"
        struct V { float4 pos : SV_POSITION; half3 lit : TEXCOORD0; half3 shine : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.lit = o.shine = 0; o.fog = 0; o.pos = float4(2, 2, 2, 1);
            Stunt q; if (!StuntOn(q)) return o;
            float3 p = i.vertex.xyz, n = i.normal; StuntProp(q, i.a, i.b, i.c, p, n, true); float3 ws = StuntWorld(q, p); half3 N = normalize(mul(q.turn, n)), view = normalize(GetCameraPositionWS() - ws), h = normalize(view + ALP_SUN);
            o.pos = TransformWorldToHClip(ws);
            half3 light = half3(1.05, .86, .62) * saturate(dot(N, ALP_SUN) * .9 + .1) + lerp(half3(.42, .46, .58), half3(.36, .48, .72), N.y * .5 + .5); light = lerp(light, SampleSH(N) * 1.25, _Probe * .82);
            o.lit = i.color.rgb * light * .92; half rim = pow(1 - saturate(abs(dot(N, view))), 4); o.shine = i.color.a * (half3(1, .9, .72) * pow(saturate(dot(N, h)), 40) * 1.3 + rim * half3(.35, .45, .6)) * (1 - .45 * _Probe); o.fog = AlpFog(ws); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return half4(lerp(i.lit + i.shine, i.fog.rgb, i.fog.a), 1); }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = float4(2, 2, 2, 1); Stunt q; if (!StuntOn(q)) return o; float3 p = i.vertex.xyz, n = 0; StuntProp(q, i.a, i.b, i.c, p, n, false); o.pos = TransformWorldToHClip(StuntWorld(q, p)); return o; }
        half4 frag(V i) : SV_Target { return i.pos.z; }
        ENDHLSL
    }
} }
