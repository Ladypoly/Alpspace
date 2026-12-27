// The evening round this mountain: a dome that goes with the eye, behind everything. It hides itself from whoever stands far off to the side (in the hut), where the shared sky rules.
Shader "Alpspace/Rails/Sky" {
Properties { [NoScaleOffset] _MainTex ("Clouds, cover in alpha", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+450" }
    Pass {
        Cull Off ZWrite On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.d = i.vertex.xyz;
            float here = abs(_WorldSpaceCameraPos.x - UNITY_MATRIX_M._m03) < 2400; o.pos = here > .5 ? AlpSkyClip(TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * AlpSkyAt(1470)), 20) : float4(0, 0, -2, 1); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d); half3 c = AlpSky(d); half s = saturate(dot(d, ALP_SUN));
            float2 uv = float2(atan2(d.x, d.z) / 6.2831853 + .5 + RailTime() * .00010, pow(saturate(asin(d.y) / 1.5707963), .625)), gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half4 t = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy); half a = t.a * smoothstep(.005, .07, d.y);
            half near = s * s; near *= near; near *= near; half thin = t.a * (1 - t.a) * 4;
            c = lerp(c, t.rgb * 1.45 + half3(1.5, .80, .32) * near * thin, a);
            c += half3(3.5, 2.7, 1.7) * (smoothstep(.99930, .99962, s) * (1 - a * .7)) + half3(.9, .50, .18) * pow(s, 260) * (1 - a * .4);
            return half4(RailTone(lerp(c, AlpHaze(d), smoothstep(.02, -.03, d.y))), 1);
        }
        ENDHLSL
    }
} }
