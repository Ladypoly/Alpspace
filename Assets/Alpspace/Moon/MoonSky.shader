// Space, drawn behind everything that stands; it writes depth, so the game's own sky is never drawn. _Part 0: black, the band of far stars, the sun. 1: near stars, little squares. 2: the ringed planet on a piece of the sphere.
Shader "Alpspace/MoonSky" {
Properties { [NoScaleOffset] _MainTex ("Picture", 2D) = "black" {} _Part ("0 space, 1 stars, 2 planet", Float) = 0 [Enum(Off,0,On,1)] _Z ("Depth", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Behind", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+400" }
    Pass {
        ZWrite [_Z] Cull Off Blend One [_Dst]
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "MoonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) float _Part, _Z, _Dst; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; half4 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float far = AlpSkyAt(1485) * (_Part < .5 ? 1 : _Part < 1.5 ? .98 : .97); o.d = _Part < .5 ? i.vertex.xyz : float3(i.uv, 0); o.col = i.color; o.pos = AlpSkyClip(TransformWorldToHClip(_WorldSpaceCameraPos + i.vertex.xyz * far), _Part < .5 ? 20 : _Part < 1.5 ? 25 : 29);
            if (_Part > .5 && _Part < 1.5) o.pos.xy += i.uv * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * (i.light.x * far); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (_Part > 1.5) return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.d.xy);
            if (_Part > .5) { half r = saturate(1 - dot(i.d.xy, i.d.xy)); return half4(i.col.rgb * (r * r), 0); }
            float3 d = normalize(i.d); float2 uv = float2(atan2(d.x, d.z) / 6.2831853 + .5, asin(d.y) / 3.14159265 + .5);
            float2 gx = ddx(uv), gy = ddy(uv); if (abs(gx.x) > .5) gx.x = 0; if (abs(gy.x) > .5) gy.x = 0;
            half3 c = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, uv, gx, gy).rgb; c = max(c - .006, 0) * .62;
            float s = saturate(dot(d, MOON_SUN)), a = 1 - s; c += half3(1, .97, .90) * (smoothstep(.00016, .00010, a) * 4 + exp(-a * 2600) * .9 + exp(-a * 260) * .16 + exp(-a * 60) * .035); // a small hard disc, its glare is in the eye
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
