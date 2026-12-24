// Lava, and the warm water of the springs. It glows by itself; what it lights is baked. uv: across -1 to 1, metres along.
// Colour: r how near the bank, g how fast it runs, b 1 for water.
Shader "Alpspace/Lava" {
Properties { [NoScaleOffset] _MainTex ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+5" }
    Pass {
        Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; half beat : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz);
            ws.y += sin(_Time.y * .7 + i.uv.y * .5) * .05 * (1 - i.color.r);
            o.pos = TransformWorldToHClip(ws); o.col = i.color; o.fog = AlpFog(ws);
            float2 p = float2(i.uv.x * .23, i.uv.y * .040); float t = _Time.y * i.color.g;
            o.uv = float4(p - float2(0, t * .035), p * 2.7 + float2(.37, -t * .062));
            o.beat = .88 + .12 * sin(_Time.y * 1.3 + ws.x * .07 + ws.z * .05);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half big = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy).r, small = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.zw + big * .10).r;
            half skin = abs(big - .5) * 2.4 + (small - .5) * .9; // plates of crust with bright seams between them
            half cold = saturate(skin * 1.5 + i.col.r * .55 - .12), heat = (1 - cold) * i.beat;
            half3 lava = lerp(half3(.045, .012, .010), half3(.86, .085, .012), smoothstep(.05, .45, heat));
            lava = lerp(lava, half3(1.0, .40, .045), smoothstep(.38, .74, heat)); lava = lerp(lava, half3(1.0, .80, .36), smoothstep(.72, 1.0, heat));
            half3 water = lerp(half3(.16, .74, .72), half3(.03, .30, .36), saturate(skin * .7 + .1)) * i.beat + smoothstep(.62, .72, small) * .25 * half3(1, .75, .7) + i.col.r * half3(.35, .30, .24);
            half3 c = lerp(lava, water, i.col.b);
            return half4(lerp(c, i.fog.rgb, i.fog.a * lerp(.55, .9, i.col.b)), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
