// The mammoth: once in the ice of its hall, once awake in the sun by the finish. Corner colours: r what it is (hair, tusk, eye; root), g how dark, b frost, a how far up the trunk's tip goes. TEXCOORD1: rgb light on it (root), a a share of it that is sun. It breathes and lifts its trunk here, no bones.
Shader "Alpspace/AbyssMammoth" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} _Awake ("Awake", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        #define TEXC(u) half4(.5, .5, .5, .5)
        #define TEXD(u) half4(0, 0, .5, .5)
        #include "AbyssKit.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Awake; CBUFFER_END
        struct A { float4 vertex : POSITION; half4 normal : NORMAL; half4 color : COLOR; half4 light : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 p : TEXCOORD0; half3 n : TEXCOORD1; half4 c : TEXCOORD2; half4 l : TEXCOORD3; half4 fog : TEXCOORD4; float3 eye : TEXCOORD5; half2 wake : TEXCOORD6; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 v = i.vertex.xyz; float t = _Time.y;
            float lift = i.color.a, up = _Awake * (.45 + .55 * smoothstep(-.2, .9, sin(t * .42))); // now and then it holds the trunk high
            v.y += lift * lift * (up * 5.2 + _Awake * .35 * sin(t * 1.7 + lift * 4)); v.x += lift * _Awake * .5 * sin(t * .9 + lift * 3);
            v += i.normal.xyz * _Awake * .10 * sin(t * 1.15) * (1 - lift); // breath
            float3 ws = TransformObjectToWorld(v); o.pos = TransformWorldToHClip(ws); o.p = i.vertex.xyz; o.n = i.normal.xyz; o.fog = AlpFog(ws); o.eye = TransformWorldToObject(_WorldSpaceCameraPos);
            o.c = half4(i.color.r * i.color.r * 2, i.color.gb, lift); o.l = half4(i.light.rgb * i.light.rgb * 3, i.light.a); o.wake.y = AbyssIn(i.vertex.xyz); o.wake.x = max(_Awake, 1 - smoothstep(24, 62, distance(_WorldSpaceCameraPos, ws))); return o; // who comes near is looked at
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half3 n = normalize(i.n), v = normalize(i.eye - i.p); half in_ = i.wake.y;
            half side = step(abs(n.z), abs(n.x)); float2 q = lerp(i.p.xy, i.p.zy, side);
            half4 a = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, q * float2(.95, .085)), b = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, q * float2(.24, .030) + .37), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.p.xz * .21);
            half hair = saturate((a.r - .5) * 2.6 + (b.r - .5) * 2.2 + .5), tusk = saturate(1 - abs(i.c.r - 1) * 2), eye = saturate(i.c.r * 2 - 3);
            half3 lit = max(i.l.rgb, half3(.10, .16, .24) * lerp(.7, 1, in_)); half f = 1 - saturate(dot(n, v)); f *= f;
            half3 c = lerp(half3(.055, .024, .012), half3(.36, .185, .088), hair) * lerp(.55, 1.15, 1 - i.c.g) * lit * 1.35 + lit * half3(.50, .34, .20) * f * hair * .8; // locks, and light in their ends
            c = lerp(c, lerp(half3(.62, .52, .38), half3(.92, .88, .78), b.g) * lit * (1.05 - .5 * i.c.g), tusk);
            half snow = smoothstep(.42, .70, i.c.b * lerp(1, .62, i.wake.x * (1 - _Awake)) + (e.r - .5) * .5 + (hair - .5) * .30) * (1 - tusk * .5); c = lerp(c, AbyssSnow(i.p, lit, e.r), snow);
            c = lerp(c, half3(.02, .012, .008) + half3(1, .62, .22) * (.25 + .9 * i.wake.x) * saturate(1.2 - f) , eye); // shut and dull from far, amber from near
            return half4(AbyssAir(c, in_, i.p, i.eye, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) half3(.16, .09, .05)
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
} }
