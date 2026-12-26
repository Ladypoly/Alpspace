// The land out to the horizon: its light is painted in (tools/slopes/moon_drop_far.py), close by it takes the grain of the snow. Further off than headsets draw it is pulled nearer.
Shader "Alpspace/MoonFar" {
Properties { [NoScaleOffset] _MainTex ("Land, lit", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+50" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 p : TEXCOORD1; half4 air : TEXCOORD2; half near : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(MoonReach(ws)); o.uv = i.uv; o.p = ws.xz; o.air = MoonAir(ws); o.near = exp(-length(ws - _WorldSpaceCameraPos) * .0045); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb; float2 s = float2(-.0135, .0177); half l = MoonLum(c);
            half e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.p * .021).r - SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.p * .021 + s).r, d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.p * .0043 + .3).r - SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.p * .0043 + .3 + s).r;
            c *= 1 + (e * 1.4 * i.near + d * .28) * smoothstep(.1, .5, l);
            return half4(lerp(c, i.air.rgb, i.air.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
