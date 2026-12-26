// The powder a moving board breaks at its nose: lumps and soft puffs leap ahead, curl out to both sides and blow back past it. With speed, and most of all with the boost
// burning, tongues of light wrap round the nose and the powder glows with them. One small mesh per rider, flown entirely here.
// The object sits at the nose, z the way it rides, y off the snow. Its scale carries the numbers: x how much snow (0 to 1.4), y how much power (0 to 1, and .01 more), z the speed in
// whole m/s and, after the point, how much sun there is.
// Mesh: snow has x and y the corner, red side (0 left, 1 right), green and blue two numbers of its own, alpha kind (0 lump, 1 soft puff).
// A tongue has x across it, y along it (0 before the nose, 1 behind), red side, green its own beat, blue which one (0 inner, 1 outer), alpha .5.
Shader "Alpspace/Bow" {
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} _Cool ("Light of speed", Color) = (.02,.42,1,1) _Hot ("Light of the boost", Color) = (1,.30,.01,1) }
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
        CBUFFER_START(UnityPerMaterial) half4 _Cool, _Hot; CBUFFER_END
        struct A { float4 vertex : POSITION; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half3 k : TEXCOORD1; half3 to : TEXCOORD2; half3 sun : TEXCOORD3; half3 shade : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        // the harder it pushes, the further ahead it breaks: whoever looks down the hill, not at the board, sees it too
        float3 Along(float s, float side, float o, float power) { return float3(side * (.03 + (.36 + .20 * o) * (1 + .9 * power) * pow(s, .62)), .05 + (.13 + .15 * o) * (1 + .6 * power) * sin(3.1416 * saturate(s * 1.05)), .34 + .16 * o + (1.0 + .7 * o) * power - (2.0 + 1.4 * power) * pow(s, 1.35)); }
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
            float much = length(X), power = length(Y), z = length(Z); X /= much; Y /= power; Z /= z; float speed = floor(z), sunny = saturate((z - speed - .05) / .9); power = saturate(power - .01);
            float side = i.color.r * 2 - 1; half3 lamp = lerp(_Cool.rgb, _Hot.rgb, smoothstep(.45, .85, power));
            if (abs(i.color.a - .5) < .2) { // a tongue of light
                float s = i.vertex.y; float3 a = Along(s, side, i.color.b, power), b = Along(s + .03, side, i.color.b, power), p = at + X * a.x + Y * a.y + Z * a.z, v = p - _WorldSpaceCameraPos; float d = max(length(v), .01);
                float3 way = X * (b.x - a.x) + Y * (b.y - a.y) + Z * (b.z - a.z), R = normalize(cross(way, v)); float wide = (.03 + .15 * power) * (.30 + .70 * sin(3.1416 * saturate(s * .85 + .15)));
                float3 ws = p + R * i.vertex.x * wide; o.pos = TransformWorldToHClip(ws); o.uv = float4(i.vertex.x, s, i.color.g, 0);
                o.k = half3(saturate(power * 1.3) * saturate(s * 7) * (1 - s) * smoothstep(.35, .8, d) * (1 - AlpFog(p).a), 0, 1); o.to = 0; o.sun = lamp; o.shade = 0; return o;
            }
            float soft = i.color.a, own = i.color.b, span = lerp(.42, .72, soft), turn = _Time.y / span + i.color.g, age = frac(turn), t = age * span; own = frac(own + floor(turn) * .381); float reach = frac(own * 7.31); // another throw every time round
            float outward = (.5 + 3.1 * much) * (.40 + .85 * reach), up = (.8 + 3.0 * much) * (.45 + .65 * own), ahead = (.8 + 8.0 * much) * (.3 + .7 * frac(own * 3.1));
            float3 p = float3(side * (.10 + .08 * reach + outward * t), up * t - 4.9 * t * t * lerp(1, .55, soft) + .02, .10 * own - .05 + ahead * t - speed * t * t * lerp(.30, .40, soft));
            float size = lerp(.011 + .026 * reach * reach, (.13 + .62 * age) * (.40 + .60 * saturate(much)) * (.65 + .7 * reach), soft) * step(frac(own * 3.7), .25 + much * .95);
            float3 mid = at + X * p.x + Y * p.y + Z * p.z, v = mid - _WorldSpaceCameraPos; float d = max(length(v), .01); v /= d;
            float3 R = normalize(cross(float3(0, 1, 0), v)), U = cross(v, R), ws = mid + (R * i.vertex.x + U * i.vertex.y) * size; o.pos = TransformWorldToHClip(ws);
            o.uv = float4(i.vertex.xy, i.vertex.xy * lerp(.42, .22, soft) + float2(own, reach)); o.to = half3(dot(ALP_SUN, R), dot(ALP_SUN, U), -dot(ALP_SUN, v));
            float in_ = saturate(age * 14), out_ = 1 - age; o.k = half3(lerp(.95, .74, soft) * in_ * lerp(saturate(out_ * 3), out_ * out_ * (3 - 2 * out_), soft) * saturate(much * 6 - .1) * smoothstep(lerp(.7, .4, soft), lerp(1.4, 1.2, soft), d) * (1 - AlpFog(mid).a), soft, 0);
            half back = saturate(dot(v, ALP_SUN)); back *= back * back; // light shining through it
            o.sun = ALP_SUNLIGHT * (sunny * (1.12 + back * .9)); o.shade = ALP_SHADELIGHT * lerp(1.3, 1.6, soft) + ALP_SUNLIGHT * .08 + lamp * (power * .42 * exp(-age * 2.5)); return o; // the light at the nose shines into the snow round it
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half x = 1 - abs(i.uv.x), flame = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(i.uv.x * .16 + i.uv.z, i.uv.y * 1.5 - _Time.y * 2.6 + i.uv.z)).r; // light runs back round the nose, ragged at its edges
            half tongue = saturate((x + (flame - .5) * 3.2 - .34) * 1.7) * i.k.x, core = saturate((x - .66) * 3 + (flame - .5) * 3.4) * i.k.x;
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r, rr = dot(i.uv.xy, i.uv.xy), r = saturate(1 - rr);
            half body = saturate(r * 1.5 + (n - .5) * lerp(3.4, 2.3, i.k.y) - .12) * r; body = lerp(smoothstep(.10, .30, body), body, i.k.y) * i.k.x;
            half3 ball = normalize(half3(i.uv.xy + (n - .5) * lerp(2.6, .6, i.k.y), sqrt(max(r, .04)))); half lit = saturate(dot(ball, i.to) * .45 + .55);
            return lerp(half4((i.sun * lit + i.shade) * body, body), half4(i.sun * (tongue * 1.25) + half3(1, .85, .6) * (core * .9), tongue * .85), i.k.z);
        }
        ENDHLSL
    }
} }
