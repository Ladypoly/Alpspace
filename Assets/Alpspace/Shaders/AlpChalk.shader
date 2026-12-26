// What players draw on the hut's two boards: the page paints both on one black sheet (page/src/chalkpaint.ts), a face shows its part of it.
// Black is no chalk. The grain is in the picture already.
Shader "Alpspace/Chalk" {
Properties { _Light ("Light on it", Vector) = (.80,.76,.70,0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+20" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_AlpChalk); SAMPLER(sampler_AlpChalk); float _AlpChalkOn;
        CBUFFER_START(UnityPerMaterial) half4 _Light; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); if (_AlpChalkOn < .5) o.pos = float4(2, 2, 2, 1); /* no picture yet: outside the view */ o.uv = i.uv; return o; }
        half4 frag(V i) : SV_Target {
            float2 d = float2(ddx(i.uv.x), ddy(i.uv.y)) * .25; // the page's picture has no smaller copies: four looks keep far lines from crawling
            half3 c = (SAMPLE_TEXTURE2D(_AlpChalk, sampler_AlpChalk, i.uv + d).rgb + SAMPLE_TEXTURE2D(_AlpChalk, sampler_AlpChalk, i.uv - d).rgb + SAMPLE_TEXTURE2D(_AlpChalk, sampler_AlpChalk, i.uv + float2(d.x, -d.y)).rgb + SAMPLE_TEXTURE2D(_AlpChalk, sampler_AlpChalk, i.uv + float2(-d.x, d.y)).rgb) * .25;
            return half4(c * _Light.rgb, max(c.r, max(c.g, c.b)));
        }
        ENDHLSL
    }
} }
