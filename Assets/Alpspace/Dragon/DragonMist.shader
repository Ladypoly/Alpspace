// The mist that lies in the valleys, seen from above: slow swells of it, lit along their backs.
Shader "Alpspace/DragonMist" {
Properties { [NoScaleOffset] _Clouds ("Drift", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+300" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half4 fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(DragonReach(o.ws)); o.fog = DragonFarFog(o.ws); return o; }
        half Height(float2 p) { half a = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, p * .00031 + _Time.y * float2(.00045, .0002)).r, b = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, p * .00103 + a * .06 - _Time.y * float2(.0003, .0009)).r, c = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, p * .0036 + b * .05).r; return a * .60 + b * .30 + c * .10; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half h = Height(i.ws.xz), h2 = Height(i.ws.xz + DR_SUN.xz * 90); half lit = saturate(.46 + (h - h2) * 3.6), top = smoothstep(.30, .70, h); half3 v = normalize(i.ws - _WorldSpaceCameraPos); half to = saturate(dot(normalize(v.xz), normalize(DR_SUN.xz)) * .5 + .5);
            half3 c = lerp(half3(.105, .080, .215), half3(.21, .155, .33), top) * (.75 + .4 * top) + half3(1.15, .47, .22) * (lit * lit * (.30 + .55 * to * to) * (.4 + .6 * top));
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }
