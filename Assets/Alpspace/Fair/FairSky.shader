// The night all round, painted by tools/fair_sky.py: Milky Way, moonlit peaks in a sea of clouds. _Kind 0 the dome, 1 stars (little squares that twinkle), 2 the mountain's own flanks, which sink into the clouds (colour a), 3 snow that floats round the eye.
Shader "Alpspace/FairSky" {
Properties { [NoScaleOffset] _MainTex ("Night", 2D) = "black" {} [NoScaleOffset] _Moon ("Moon", 2D) = "white" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+400" }
    Pass {
        ZWrite On Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "FairKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Moon); SAMPLER(sampler_Moon);
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.d = i.vertex.xyz; o.pos = AlpSkyClip(TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * AlpSkyAt(1475)), 20); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 d = normalize(i.d); float e = asin(clamp(d.y, -1, 1)) / 1.5707963; float2 uv = float2(atan2(d.x, d.z) / 6.2831853 + .5, .30 + .70 * sign(e) * sqrt(abs(e)) * (e < 0 ? .55 : 1)); // finer at the horizon
            float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0; if (abs(gx.y) > .1) gx.y = 0; if (abs(gy.y) > .1) gy.y = 0;
            half4 p = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy); half3 c = p.rgb * .5; c *= c * 4 * .55;
            float3 r = normalize(cross(float3(0, 1, 0), FAIR_MOON)), u = cross(FAIR_MOON, r); float2 q = float2(dot(d, r), dot(d, u)) / .062; float w = length(q) * step(0, dot(d, FAIR_MOON)) + step(dot(d, FAIR_MOON), 0) * 9;
            half3 disc = SAMPLE_TEXTURE2D_LOD(_Moon, sampler_Moon, q * .49 + .5, 1).rgb * half3(1.10, 1.04, .90); c += half3(.40, .50, .72) * .16 * exp(-max(w - 1, 0) * .75) + half3(.42, .50, .66) * .22 * exp(-max(w - 1, 0) * 3.2); c = lerp(c, disc, smoothstep(1.015, .985, w));
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
