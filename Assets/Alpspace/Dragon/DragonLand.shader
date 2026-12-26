// The mountain's own flanks below the run, down into the mist: snow, and rock where it is too steep for it. Its light is worked out here.
Shader "Alpspace/DragonLand" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} [NoScaleOffset] _Rock ("Stone", 2D) = "gray" {} _Mist ("Height of the mist", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+200" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURE2D(_Rock); SAMPLER(sampler_Rock);
        CBUFFER_START(UnityPerMaterial) float _Mist; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(DragonReach(o.ws)); o.n = TransformObjectToWorldNormal(i.normal); o.fog = DragonFarFog(o.ws); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n0 = normalize(i.n); float2 side = float2(dot(i.ws.xz, normalize(float2(-n0.z, n0.x) + 1e-3)), i.ws.y); half4 a = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.ws.xz * .011), b = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, side * float2(.019, .011) + .3), c2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.ws.xz * .0023 + .6);
            half3 n = normalize(n0 + half3(a.r - .5, (b.b - .5) * .6, c2.r - .5) * .75); half snow = smoothstep(.60, .74, n0.y + (a.r - .5) * .35 + (b.b - .5) * .55 + (c2.r - .5) * .25);
            half3 lit = DR_SUNLIGHT * saturate(dot(n, DR_SUN)) + DR_SHADELIGHT * (.8 + .3 * n.y); half3 c = lerp(half3(.075, .062, .080) * (.4 + 1.3 * b.b), half3(.86, .86, .92), snow) * lit;
            c = lerp(c, i.fog.rgb, i.fog.a); half low = saturate((_Mist + 95 + c2.r * 90 - i.ws.y) / 120); half to = saturate(dot(normalize((i.ws - _WorldSpaceCameraPos).xz), normalize(DR_SUN.xz)) * .5 + .5);
            return half4(lerp(c, lerp(lerp(half3(.16, .118, .27), half3(.46, .22, .25), to * to), i.fog.rgb, i.fog.a), low * low * (3 - 2 * low)), 1);
        }
        ENDHLSL
    }
} }
