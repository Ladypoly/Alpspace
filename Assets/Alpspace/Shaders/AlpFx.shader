// Snow spray, speed streaks and board tracks. _Mode 0: soft puff; 1: a pressed track, darker middle and a raised rim.
Shader "Alpspace/Fx" {
Properties { _Tint ("Colour", Color) = (1,.97,.92,1) [Enum(Puff,0,Track,1)] _Mode ("Shape", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint; half _Mode; CBUFFER_END
        struct A { float4 vertex : POSITION; half4 color : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half4 c : TEXCOORD0; float2 uv : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); o.c = i.color * _Tint; o.uv = i.uv; return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half2 q = i.uv * 2 - 1; half4 c = i.c;
            if (_Mode < .5) { half r = saturate(1 - dot(q, q)); c.a *= r * r; c.rgb *= .85 + .2 * i.uv.y; }
            else { half e = abs(q.y); half rim = smoothstep(.62, .8, e) * smoothstep(1, .86, e); c.rgb = lerp(half3(.30, .38, .62), half3(1, .95, .86), rim); c.a *= smoothstep(1, .9, e) * (.42 + rim * .4); }
            return c;
        }
        ENDHLSL
    }
} }
