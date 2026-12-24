// The snow a moving board throws up: out and back from its edges, high on the outside of a turn, low on both sides when it runs straight,
// a splash all round where a jump comes down. One small mesh per rider: every puff and lump flies its own arc here, over and over, with nothing to do for the processor.
// The object's scale carries the numbers: x how much goes left, y how much goes right (0 to 1.4), z the speed in whole m/s and, after the point, how much sun there is.
// Mesh: x and y the corner, z where along the edge (0 nose, 1 tail), red side (0 left, 1 right), green and blue two numbers of its own, alpha kind (0 lump, 1 soft puff).
Shader "Alpspace/Wing" {
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-12" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Noise); SAMPLER(sampler_Noise);
        struct A { float4 vertex : POSITION; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half2 k : TEXCOORD1; half3 to : TEXCOORD2; half3 sun : TEXCOORD3; half3 shade : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
            float l = length(X), r = length(Y), z = length(Z); X /= l; Y /= r; Z /= z; float speed = floor(z), sunny = saturate((z - speed - .05) / .9);
            float side = i.color.r * 2 - 1, much = i.color.r > .5 ? r : l, c = i.vertex.z, soft = i.color.a, own = i.color.b, span = lerp(.62, .95, soft);
            float turn = _Time.y / span + i.color.g, age = frac(turn), t = age * span; own = frac(own + floor(turn) * .381); // another throw every time round
            float push = (.35 + .75 * own) * lerp(.60, 1, smoothstep(0, .6, c)), reach = frac(own * 7.31);
            float outward = (.5 + 4.6 * much) * push * (.45 + .75 * reach), up = (1.2 + 5.4 * much) * push * lerp(1, .80, soft);
            float3 p = float3(side * (.14 + outward * t * (1 - .3 * age)), up * t - 4.9 * t * t * lerp(1, .40, soft) + .02, lerp(.80, -.72, c) + (1 - c) * (2.5 + 5.5 * much) * t - speed * t * (.05 + lerp(.42, .50, soft) * t));
            float size = lerp(.014 + .034 * reach * reach, (.17 + .80 * age) * (.42 + .65 * saturate(much)) * (.65 + .7 * reach), soft) * step(frac(own * 3.7), .30 + much * .9);
            float3 mid = at + X * p.x + Y * p.y + Z * p.z, v = mid - _WorldSpaceCameraPos; float d = max(length(v), .01); v /= d;
            float3 R = normalize(cross(float3(0, 1, 0), v)), U = cross(v, R), ws = mid + (R * i.vertex.x + U * i.vertex.y) * size; o.pos = TransformWorldToHClip(ws);
            o.uv = float4(i.vertex.xy, i.vertex.xy * lerp(.42, .20, soft) + float2(own, reach)); o.to = half3(dot(ALP_SUN, R), dot(ALP_SUN, U), -dot(ALP_SUN, v));
            float in_ = saturate(age * 12), out_ = 1 - age; o.k = half2(lerp(.9, .80, soft) * in_ * lerp(saturate(out_ * 3), out_ * out_ * (3 - 2 * out_), soft) * saturate(much * 6 - .1) * smoothstep(lerp(.9, .3, soft), lerp(2.2, 1.2, soft), d) * (1 - AlpFog(mid).a), soft);
            half back = saturate(dot(v, ALP_SUN)); back *= back * back; // light shining through it
            o.sun = ALP_SUNLIGHT * (sunny * (1.12 + back * .9)); o.shade = ALP_SHADELIGHT * lerp(1.25, 1.6, soft) + ALP_SUNLIGHT * .08; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r, rr = dot(i.uv.xy, i.uv.xy), r = saturate(1 - rr);
            half body = saturate(r * 1.5 + (n - .5) * lerp(3.4, 2.3, i.k.y) - .12) * r; body = lerp(smoothstep(.10, .30, body), body, i.k.y);
            half3 ball = normalize(half3(i.uv.xy + (n - .5) * lerp(2.6, .6, i.k.y), sqrt(max(r, .04)))); half lit = saturate(dot(ball, i.to) * .45 + .55);
            return half4(i.sun * lit + i.shade, body * i.k.x);
        }
        ENDHLSL
    }
} }
