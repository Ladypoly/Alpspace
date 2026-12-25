// Things that go by themselves: the train on its viaduct, balloons on the wind. Moved here, so that no script and no physics is needed.
// A train (_Travel above 0) runs along its own x axis and is squeezed flat and black where its tunnels begin. Second UV: a number of its own for each balloon.
Shader "Alpspace/Mover" {
Properties { [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} _Travel ("Metres per round, 0 floats", Float) = 0 _Period ("Seconds per round", Float) = 24 _Lo ("From", Float) = -50 _Hi ("To", Float) = 50 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) float _Travel, _Period, _Lo, _Hi; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz; half seen = 1;
            if (_Travel > 0) { float s = p.x + _Lo + frac(_Time.y / _Period) * _Travel; p.x = clamp(s, _Lo, _Hi); seen = saturate(min(s - _Lo, _Hi - s) / 5); p.y += sin(_Time.y * 9 + s * .4) * .012; }
            else { float t = _Time.y * .22 + i.light.x * 40; p += float3(sin(t * .43) * 9, sin(t) * 3, cos(t * .31) * 7); }
            float3 ws = TransformObjectToWorld(p); half3 n = TransformObjectToWorldNormal(i.normal); o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.fog = AlpFog(ws);
            half sun = saturate(dot(n, ALP_SUN) * .85 + .15); half through = _Travel > 0 ? 0 : .16; // cloth lets some sun through
            o.col = half4(i.color.rgb * (ALP_SUNLIGHT * (sun + through) + ALP_SHADELIGHT * (1.25 + .35 * n.y)) * seen, seen); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half3 c = t.rgb * lerp(i.col.rgb * 1.08, half3(1.35, 1.2, 1.0) * i.col.a, t.a);
            return half4(lerp(c, i.fog.rgb, i.fog.a * (1 - t.a * .5)), 1);
        }
        ENDHLSL
    }
} }
