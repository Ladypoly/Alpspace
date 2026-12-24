// Snow spray and speed streaks: a puff, shaded like a ball by the evening sun, glowing at its rim against the light; _Break tears it into snow, _Hard makes it clumps.
Shader "Alpspace/Fx" {
Properties { _Tint ("Colour", Color) = (1,1,1,1) _Break ("Torn by noise", Range(0,1)) = 0 _Hard ("Clumps", Range(0,1)) = 0 [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Noise); SAMPLER(sampler_Noise);
        CBUFFER_START(UnityPerMaterial) half4 _Tint; half _Break, _Hard; CBUFFER_END
        struct A { float4 vertex : POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half4 c : TEXCOORD0; float4 uv : TEXCOORD1; float3 ws : TEXCOORD2; half4 sun : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.c = i.color * _Tint;
            float seed = frac(i.color.r * 91.7); // red only says which puff this is
            o.uv = float4(i.uv, i.uv * .23 + float2(seed, frac(seed * 7.3))); if (_Break > 0) o.c.r = o.c.g;
            o.sun.xyz = mul((float3x3)UNITY_MATRIX_V, ALP_SUN); // puffs face the eye, so the sun is turned into its view
            half back = saturate(dot(normalize(o.ws - _WorldSpaceCameraPos), ALP_SUN)); o.sun.w = back * back * back;
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half2 q = i.uv.xy * 2 - 1; half4 c = i.c;
            half rr = dot(q, q), r = saturate(1 - rr);
            if (_Break > 0) {
                half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r;
                half body = saturate(r * 1.5 + (n - .5) * 1.7 * _Break - .12) * r; // noise eats it from the outside in
                half a = lerp(body, smoothstep(.10, .34, body), _Hard);
                half3 ball = half3(q + (n - .5) * .9, sqrt(max(r, .04)));
                half lit = saturate(dot(normalize(ball), i.sun.xyz) * .5 + .5);
                c.rgb *= lerp(AlpMix(half3(.52, .63, .92), half3(.30, .25, .47)), AlpMix(half3(1.12, 1.0, .86), half3(.95, .56, .42)), lit * lit) + AlpMix(half3(1, .66, .36), half3(.85, .36, .15)) * i.sun.w * (1 - r) * 1.1;
                c.a *= a;
            } else { c.a *= r * r; }
            return c;
        }
        ENDHLSL
    }
} }
