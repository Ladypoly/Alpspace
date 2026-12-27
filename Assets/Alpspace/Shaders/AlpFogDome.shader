// Inside of the fog: slow billows, faint shapes of slopes that come and go, nothing with an edge. UV runs once round and from below to above.
Shader "Alpspace/FogDome" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+20" "DisableBatching"="True" }
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half3 mist : TEXCOORD1; half3 shape : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 d = normalize(i.vertex.xyz); float t = _Time.y; o.pos = AlpOnlyInside(TransformObjectToHClip(i.vertex.xyz)); o.mist = AlpMist(d);
            float side = sin(i.uv.x * 6.2831853); // the fog streams backwards on both sides
            o.uv = float4(i.uv.x * 3 + cos(i.uv.x * 6.2831853) * .08 - t * .004, i.uv.y * 2.2 + t * .010, i.uv.x * 7 + side * .05 + t * .006, i.uv.y * 5 + t * .022);
            o.shape = half3(1 - smoothstep(.25, .85, abs(d.y)), d.y, 0); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half a = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.xy, 3).r, b = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, i.uv.zw, 3).r, g = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, float2(i.uv.x * .3333, .37), 4).r;
            half slope = smoothstep(.16, -.22, i.shape.y - (g - .5) * .9) * i.shape.x, thick = saturate(a * .65 + b * .45);
            half3 c = i.mist * (1 + ((a - .5) * .20 + (b - .5) * .13) * i.shape.x); c = lerp(c, i.mist * half3(.80, .86, .94), slope * (1 - thick) * .55);
            return half4(c, 1);
        }
        ENDHLSL
    }
} }
