// Lamps: one small square each that looks at the eye, a bright filament in a round glow. They run in rows, softly, never faster than one and a half times a second. uv: corner; Light: size in metres, pattern (0 steady, 1 runs); colour rgb, alpha where in the row it comes; Hang: what a cabin of the wheel hangs from.
Shader "Alpspace/FairBulb" {
Properties { _Ride ("0 stands, 1 wheel, 2 turns", Float) = 0 _Pace ("Degrees a second", Float) = 0 _Least ("Smallest, share of the distance", Float) = .0016 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
    Pass {
        Blend One One ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "FairKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Ride, _Pace, _Least; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 hang : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half2 uv : TEXCOORD0; half3 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 n = 0; float3 ws = TransformObjectToWorld(FairRide(i.vertex.xyz, i.hang, _Ride, _Pace, n)), v = ws - _WorldSpaceCameraPos; float l = length(v);
            float own = i.light.x * 3.0, size = clamp(max(own, l * _Least), 0, own * 9); ws -= v / max(l, .01) * min(size * .5, l * .3); float4 c = TransformWorldToHClip(ws); c.xy += i.uv * float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11) * size; o.pos = c; o.uv = i.uv;
            half run = frac(_Time.y * 1.35 - i.color.a); half on = lerp(1, .38 + .75 * smoothstep(0, .18, run) * (1 - smoothstep(.42, .75, run)), i.light.y); half4 fog = FairFog(ws);
            half thin = saturate(own / size); o.col = i.color.rgb * on * lerp(1, .55 + .45 * thin, 1) * (1 - fog.a * .72) * smoothstep(.15, .6, l); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half r2 = dot(i.uv, i.uv), a = saturate(1 - r2); half core = saturate(1.25 - r2 * 9);
            return half4(i.col * (a * a * a * .55 + core * .9) + core * core * half3(.75, .68, .55), 0);
        }
        ENDHLSL
    }
} }
