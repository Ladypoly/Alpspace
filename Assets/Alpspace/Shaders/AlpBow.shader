// The powder a moving board breaks at its nose: lumps and soft puffs leap ahead, curl out to both sides and blow back past it, most of it to the outside of a turn.
// One small mesh per rider, flown entirely here. Snow and nothing else: no light of its own.
// The object sits at the nose, z the way it rides, y off the snow. Its scale carries the numbers: x how much snow (0 to 1.4), y the turn (1 straight on, 1.9 hard to the right, .1 hard
// to the left), z the speed in whole m/s and, after the point, how much sun there is.
// Mesh: x and y the corner, red side (0 left, 1 right), green and blue two numbers of its own, alpha kind (0 lump, 1 soft puff).
Shader "Alpspace/Bow" {
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-11" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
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
            float much = length(X), lean = length(Y), z = length(Z); X /= much; Y /= lean; Z /= z; float speed = floor(z), sunny = saturate((z - speed - .05) / .9);
            float side = i.color.r * 2 - 1; much *= 1 - (lean - 1) * side * .8; // the outside of the turn gets it
            float soft = i.color.a, own = i.color.b, span = lerp(.42, .72, soft), turn = _Time.y / span + i.color.g, age = frac(turn), t = age * span; own = frac(own + floor(turn) * .381); float reach = frac(own * 7.31); // another throw every time round
            float outward = (.5 + 3.1 * much) * (.40 + .85 * reach), up = (.8 + 3.0 * much) * (.45 + .65 * own), ahead = (.8 + 8.0 * much) * (.3 + .7 * frac(own * 3.1));
            float3 p = float3(side * (.10 + .08 * reach + outward * t), up * t - 4.9 * t * t * lerp(1, .55, soft) + .02, .10 * own - .05 + ahead * t - speed * t * t * lerp(.30, .40, soft));
            float size = lerp(.011 + .026 * reach * reach, (.13 + .62 * age) * (.40 + .60 * saturate(much)) * (.65 + .7 * reach), soft) * step(frac(own * 3.7), .25 + much * .95);
            float3 mid = at + X * p.x + Y * p.y + Z * p.z, v = mid - _WorldSpaceCameraPos; float d = max(length(v), .01); v /= d;
            float3 R = normalize(cross(float3(0, 1, 0), v)), U = cross(v, R), ws = mid + (R * i.vertex.x + U * i.vertex.y) * size; o.pos = TransformWorldToHClip(ws);
            o.uv = float4(i.vertex.xy, i.vertex.xy * lerp(.42, .22, soft) + float2(own, reach)); o.to = half3(dot(ALP_SUN, R), dot(ALP_SUN, U), -dot(ALP_SUN, v));
            float in_ = saturate(age * 14), out_ = 1 - age; o.k = half2(lerp(.95, .74, soft) * in_ * lerp(saturate(out_ * 3), out_ * out_ * (3 - 2 * out_), soft) * saturate(much * 6 - .1) * smoothstep(lerp(.7, .4, soft), lerp(1.4, 1.2, soft), d) * (1 - AlpFog(mid).a), soft);
            half back = saturate(dot(v, ALP_SUN)); back *= back * back; // light shining through it
            o.sun = ALP_SUNLIGHT * (sunny * (1.12 + back * .9)); o.shade = ALP_SHADELIGHT * lerp(1.3, 1.6, soft) + ALP_SUNLIGHT * .08; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r, rr = dot(i.uv.xy, i.uv.xy), r = saturate(1 - rr);
            half body = saturate(r * 1.5 + (n - .5) * lerp(3.4, 2.3, i.k.y) - .12) * r; body = lerp(smoothstep(.10, .30, body), body, i.k.y) * i.k.x;
            half3 ball = normalize(half3(i.uv.xy + (n - .5) * lerp(2.6, .6, i.k.y), sqrt(max(r, .04)))); half lit = saturate(dot(ball, i.to) * .45 + .55);
            return half4((i.sun * lit + i.shade) * body, body);
        }
        ENDHLSL
    }
} }
