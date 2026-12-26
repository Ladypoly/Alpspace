// Crystals with light inside: brightest at the root, clear at the tip, every facet its own mirror. Colour: hue, alpha 0 root to 1 tip.
Shader "Alpspace/MoonCrystal" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "MoonKit.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half4 col : TEXCOORD0; half4 air : TEXCOORD1; half3 n : TEXCOORD2; float3 ws : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(MoonReach(o.ws)); o.n = TransformObjectToWorldNormal(i.normal); o.col = i.color; o.air = MoonAir(o.ws); return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws), r = reflect(-v, n); half f = 1 - saturate(dot(n, v));
            float2 p = (abs(n.x) > abs(n.z) ? i.ws.zy : i.ws.xy) * float2(.30, .11); float2 deep = v.xz * .22; // veils that hang inside it
            half in1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p + deep).g, in2 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * 2.1 - deep * 1.7 + .4).b;
            half h = i.col.a, wave = .80 + .20 * sin(_Time.y * .8 - h * 3 + i.ws.z * .11);
            half3 hue = i.col.rgb, core = hue * hue; half3 c = lerp(hue * 1.05 + .12, core * .30, smoothstep(0, .95, h)) * (.38 + in1 * .95) * wave;
            c += hue * (in2 * in2 * .9 * (1 - h * .5)) + (hue * .6 + .4) * (f * f * f * .85);
            half3 m = MoonMirror(r); half s = saturate(dot(r, MOON_SUN)); s *= s; s *= s; s *= s; s *= s; half face = frac(dot(round(n * 7), half3(.37, .73, .19)) * 3.1); c = c * (.62 + .62 * face) + m * .55 + s * half3(1, .95, .9) * .8;
            return half4(lerp(c, i.air.rgb, i.air.a * .6), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
