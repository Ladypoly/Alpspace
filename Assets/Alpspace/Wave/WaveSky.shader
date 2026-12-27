// The storm, painted all round by tools/wave_sky.py, drawn behind everything that stands; it writes depth, so the game's own sky is never drawn. A thin torn layer drives under it, and it glimmers where the sun is.
Shader "Alpspace/WaveSky" {
Properties { [NoScaleOffset] _MainTex ("Storm", 2D) = "gray" {} [NoScaleOffset] _Clouds ("Drift", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+400" }
    Pass {
        ZWrite On Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "WaveKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.d = i.vertex.xyz; o.pos = AlpSkyClip(TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * AlpSkyAt(1475)), 20); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d); float2 uv = float2(atan2(d.x, d.z) / 6.2831853 + .5, sqrt(saturate(asin(d.y) / 1.5707963)));
            float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half3 c = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy).rgb; half sun = saturate(dot(d, WAVE_SUN));
            float2 p = d.xz / max(d.y + .10, .04); half2 q = half2(SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * .11 + _Time.y * float2(.0035, -.0016), 1).r, SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, p * .27 + _Time.y * float2(.0060, -.0030) + .4, 1).r);
            half rag = smoothstep(.52, .82, q.x * .62 + q.y * .38) * smoothstep(.02, .22, d.y); half3 dark = lerp(half3(.060, .092, .110), half3(.30, .25, .19), sun * sun * sun); c = lerp(c, dark, rag * .55 * (1 - .75 * smoothstep(.93, .99, sun)));
            half s8 = sun * sun; s8 *= s8; s8 *= s8; c += half3(1, .86, .60) * s8 * s8 * .12;
            return half4(lerp(c, WaveHaze(d), smoothstep(.012, -.01, d.y)), 1);
        }
        ENDHLSL
    }
} }
