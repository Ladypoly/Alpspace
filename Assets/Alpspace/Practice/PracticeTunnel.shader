// The ice tunnel from the foot of the landing up to the start of the trick ramp, seen from inside. Long streaks lie along the way, so one feels how fast it goes; nothing crosses it, nothing blinks.
// Two seams of light wander slowly up and down the walls. Drawn before the ground, so inside nothing behind the ice costs anything.
// colour: how high (0 floor, 1 roof), how much floor, how much daylight, which wall. uv: once round, metres along (tools/practice_shape.py tunnel)
Shader "Alpspace/PracticeTunnel" {
Properties { [NoScaleOffset] _Detail ("Snow R, ice G", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry-20" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "../Shaders/Alp.hlsl"
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 vertex : POSITION; half4 how : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 a : TEXCOORD0; float4 b : TEXCOORD1; half4 how : TEXCOORD2; half4 fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws);
            o.a = float4(i.uv.x * 3, i.uv.y * .0061, i.uv.x * 11 + .3, i.uv.y * .0137); o.b = float4(i.uv.x * 2 + .6, i.uv.y * .0029, 0, 0);
            o.how = half4(i.how.r - .40 - .11 * sin(i.uv.y / 42 + step(.5, i.how.a) * 2.4), i.how.g, i.how.b, i.how.r); o.fog = AlpFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.a.xy), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.a.zw), f = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.b.xy);
            half st = (d.g - .5) * .9 + (e.r - .5) * 1.0 + (f.g - .5) * .6; half much = clamp(1 + st, .35, 1.9); // light and dark along the way
            float dy = i.how.x, w = max(.021, fwidth(dy) * 1.2); half core = exp(-dy * dy / (w * w)) * (.021 / w), halo = exp(-abs(dy) * 7);
            half3 ice = half3(.034, .145, .250) * much * lerp(1.1, .72, i.how.w) + core * half3(.34, .80, .95) + halo * half3(.035, .21, .30);
            half3 snow = half3(.17, .33, .47) * lerp(1, much, .75) + halo * half3(.02, .10, .14); half3 c = lerp(ice, snow, smoothstep(.35, .75, i.how.y + (e.r - .5) * .25));
            half day = i.how.z; c = c * (1 - .72 * day) + day * half3(.42, .53, .67) * lerp(1, much, .4);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }
