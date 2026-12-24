// The hut: light is in the picture. _Move 0 still, 1 flags (vertex red = loose edge), 2 flames (vertex red = height), 3 twinkling bulbs, 4 a light running along.
Shader "Alpspace/Baked" {
Properties { [NoScaleOffset] _MainTex ("Baked picture", 2D) = "white" {} [Enum(Still,0,Flag,1,Fire,2,Twinkle,3,Pulse,4)] _Move ("Movement", Float) = 0 _Bright ("Brightness", Range(0,3)) = 1 _Cut ("Cut out", Range(0,1)) = 0 [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        Cull [_Cull]
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma shader_feature_local _ALPHATEST_ON
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Move, _Bright, _Cut, _Cull; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 fog : TEXCOORD1; half b : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); half r = i.color.r, t4 = _Move; float t = _Time.y; o.b = _Bright;
            if (t4 > .5 && t4 < 1.5) { float w = t * 5.5 + ws.x * 3.1 + ws.y * 2.2 + ws.z * 3.1; ws += half3(.35, .18, 1) * r * sin(w) * .11; o.b *= 1 + r * cos(w) * .14; }
            else if (t4 > 1.5 && t4 < 2.5) { float a = t * 7 + ws.x * 9, b = t * 5.3 + ws.z * 11; ws.xz += r * r * float2(sin(a) + .5 * sin(a * 2.3 + ws.y * 6), sin(b) + .5 * sin(b * 1.9 + ws.y * 5)) * .055; ws.y += r * sin(t * 9 + ws.x * 5 + ws.z * 7) * .05; o.b *= 1.05 + .1 * sin(t * 11 + ws.x); }
            else if (t4 > 2.5 && t4 < 3.5) o.b *= .8 + .35 * sin(t * 1.7 + dot(floor(ws * 1.5), float3(1.7, 2.9, 4.3)));
            else if (t4 > 3.5) o.b *= .75 + .6 * smoothstep(.6, 1, sin(t * 2.2 - (ws.x + ws.y * 2 + ws.z) * 2.0));
            o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.fog = AlpFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            #if _ALPHATEST_ON
            clip(c.a - _Cut);
            #endif
            return half4(lerp(c.rgb * i.b, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
