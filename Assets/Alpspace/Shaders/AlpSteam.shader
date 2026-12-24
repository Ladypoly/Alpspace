// A plume: one card that turns to the eye. uv: across, up. uv1: width in metres, a number of its own. Colour r: how thick.
Shader "Alpspace/Steam" {
Properties { [NoScaleOffset] _MainTex ("Noise", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half3 at : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); float2 to = ws.xz - GetCameraPositionWS().xz; float l = max(length(to), .1); float2 side = float2(-to.y, to.x) / l;
            float h = i.uv.y, sway = sin(_Time.y * .4 + i.light.y * 9 + h * 2.4) * h * i.light.x * .35;
            ws.xz += side * i.uv.x * i.light.x * (.45 + 1.15 * h) + float2(.8, -.3) * (h * h * i.light.x * 1.6) + side * sway;
            o.pos = TransformWorldToHClip(ws); half4 fog = AlpFog(ws);
            float2 p = float2(i.uv.x * .20, h * .55) + i.light.y; o.uv = float4(p - float2(0, _Time.y * .055), p * 1.9 - float2(_Time.y * .008, _Time.y * .10));
            half3 c = AlpMix(half3(.92, .93, .97), lerp(half3(.95, .42, .25), half3(.34, .25, .32), saturate(h * 1.7))); // lit from below by what it comes out of
            o.col = half4(lerp(c, fog.rgb, fog.a), i.color.r * (1 - smoothstep(.55, 1, h)) * smoothstep(0, .05, h) * saturate(l * .05 - .25) * (1 - fog.a * .7)); // gone before it could cover the view
            o.at = half3(i.uv, 0); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half n = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy).r * .6 + SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.zw).r * .4;
            half x = i.at.x, a = saturate((n - .28 - x * x * .34) * 2.6) * (1 - x * x);
            return half4(i.col.rgb * (.75 + n * .5), a * i.col.a);
        }
        ENDHLSL
    }
} }
