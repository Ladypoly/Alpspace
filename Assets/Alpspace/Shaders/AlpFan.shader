// The wind tunnel behind the terrace (tools/FanBuild.cs): paint from the vertices, a cheap metal/roughness look with the sun, the sky and one reflection lookup
// (it is not in the hut's light bake). uv.x = 1: a fan blade, turning about the fan's own upright axis. uv.y: 1 + smoothness for metal, else smoothness
Shader "Alp/Fan" {
    SubShader {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        Pass {
            Tags { "LightMode" = "UniversalForward" }
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
            struct A { float4 pos : POSITION; float3 n : NORMAL; half4 col : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos : SV_POSITION; half4 col : COLOR; float3 n : TEXCOORD0; float3 w : TEXCOORD1; float3 local : TEXCOORD2; float2 surf : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p = i.pos.xyz, n = i.n;
                if (i.uv.x > 0.5) { float s, c; sincos(_Time.y * 9.0, s, c); float2x2 r = float2x2(c, -s, s, c); p.xz = mul(r, p.xz); n.xz = mul(r, n.xz); }
                o.n = TransformObjectToWorldNormal(n); o.w = TransformObjectToWorld(p); o.local = p; o.pos = TransformWorldToHClip(o.w);
                float metal = step(1.0, i.uv.y); o.surf = float2(metal, i.uv.y - metal); o.col = i.col; return o;
            }
            half4 frag(V i, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target {
                float3 n = normalize(i.n), view = normalize(GetCameraPositionWS() - i.w); if (dot(n, view) < 0) n = -n;
                float3 sunDir = normalize(float3(0.35, 0.75, -0.55)), halfway = normalize(sunDir + view);
                // a little unevenness: brushed rings on metal, grain on paint and wood
                float grain = frac(sin(dot(floor(i.local * float3(23.0, 140.0, 23.0)), float3(12.9898, 78.233, 37.719))) * 43758.5453) - 0.5;
                half metal = i.surf.x, smooth_ = saturate(i.surf.y + grain * 0.1);
                half3 base = i.col.rgb * (1.0 + grain * 0.07);
                half sun = saturate(dot(n, sunDir)), facing = saturate(dot(n, view));
                half3 sky = lerp(half3(0.34, 0.36, 0.44), half3(0.62, 0.68, 0.80), n.y * 0.5 + 0.5);
                half3 f0 = lerp(half3(0.04, 0.04, 0.04), base, metal);
                half3 fres = f0 + (max(half3(smooth_, smooth_, smooth_), f0) - f0) * pow(1.0 - facing, 5.0);
                float power = exp2(2.0 + smooth_ * 8.0);
                half3 glint = fres * pow(saturate(dot(n, halfway)), power) * (power + 8.0) * 0.04 * sun * half3(1.0, 0.94, 0.84);
                half4 probe = SAMPLE_TEXTURECUBE_LOD(unity_SpecCube0, samplerunity_SpecCube0, reflect(-view, n), (1.0 - smooth_) * 6.0);
                half3 env = DecodeHDREnvironment(probe, unity_SpecCube0_HDR);
                half3 light = sky + half3(0.75, 0.68, 0.56) * sun;
                half3 col = base * light * (1.0 - metal * 0.65) + env * fres * (0.35 + smooth_ * 0.65) + glint;
                return half4(MixFog(col, ComputeFogFactor(TransformWorldToHClip(i.w).z)), 1);
            }
            ENDHLSL
        }
    }
}
