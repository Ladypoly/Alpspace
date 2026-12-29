// The boost of another rider, to be seen from far off: two jets of flame out of the tail, a streak of light behind them and a ring that bursts open when it lights.
// Flown entirely here, one small mesh and one draw per board; its object is switched off unless somebody boosts.
// The object sits at the tail, z the way it rides, y off the snow. Its scale carries the numbers: x how strong (0 to 1), y how long it burns (1 just lit, 2 from .7 s on), z the speed in m/s.
// Mesh: x and y the corner, red side (0 left, 1 right), green and blue two numbers of its own, alpha kind (0 flame, .33 streak, .66 ring, 1 glow).
Shader "Alpspace/Blaze" {
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-8" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Noise); SAMPLER(sampler_Noise);
        struct A { float4 vertex : POSITION; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 k : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO }; // k: kind, age, strength
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
            float much = length(X), lit = length(Y), speed = length(Z); X /= much; Y /= lit; Z /= speed; lit = saturate(lit - 1); much = saturate(much);
            float side = i.color.r * 2 - 1, far = length(at - _WorldSpaceCameraPos), wide = 1 + saturate((far - 9) / 70) * 3.2; // a friend far down the slope still shows
            float3 root = at + X * side * .085 * wide, ws; float age = 0, a = 1; float2 uv = i.vertex.xy, n = i.color.gb;
            if (i.color.a < .17) { // flame: little puffs blown out backwards, small and hot first, wide and dark at the end
                float turn = _Time.y * 4.2 + n.x; age = frac(turn); float own = frac(n.y + floor(turn) * .381), ang = own * 43.0;
                float3 mid = root - Z * (.02 + age * (1.35 + speed * .042) * (.55 + .45 * much)) + (X * cos(ang) + Y * sin(ang)) * (.02 + .16 * age) * own * wide + Y * age * age * .22;
                float3 v = normalize(mid - _WorldSpaceCameraPos), R = normalize(cross(float3(0, 1, 0), v)), U = cross(v, R);
                ws = mid + (R * uv.x + U * uv.y) * lerp(.050, .20, sqrt(age)) * (.75 + .5 * own) * wide * much; a = saturate(age * 12) * (1 - age * age); uv = uv * .5; o.uv = float4(i.vertex.xy, uv * .55 + float2(own * 7.0, n.x));
            } else if (i.color.a < .5) { // streak: a band turned to the eye, along the way it came
                age = i.vertex.y; float3 mid = root - Z * age * (1.4 + speed * .24) + Y * .03, v = normalize(mid - _WorldSpaceCameraPos), R = normalize(cross(Z, v) + X * .001);
                ws = mid + R * i.vertex.x * lerp(.105, .025, age) * wide * much; a = (1 - age) * (1 - age) * .85; o.uv = float4(i.vertex.x, 0, age * 1.6 + _Time.y * 3.1, n.x);
            } else if (i.color.a < .83) { // ring: x round it, y across its band
                age = lit; float w = i.vertex.x * 6.28318, r = (.18 + 1.15 * sqrt(lit)) * min(wide, 2) + (i.vertex.y - .5) * lerp(.30, .06, lit);
                ws = at - Z * (.1 + lit * .9) + (X * cos(w) + Y * sin(w)) * r + Y * .25; a = (1 - lit) * step(.001, 1 - lit); o.uv = float4(0, i.vertex.y * 2 - 1, i.vertex.x * 3, lit);
            } else { // glow at the nozzle, and its light on the snow round it
                float3 v = normalize(at - _WorldSpaceCameraPos), R = normalize(cross(float3(0, 1, 0), v)), U = cross(v, R); ws = at - Z * .12 - v * .12 + (R * uv.x + U * uv.y) * (.36 + (1 - lit) * .30) * wide * much; a = .8; o.uv = float4(uv, 0, 0);
            }
            o.pos = TransformWorldToHClip(ws); float d = length(ws - _WorldSpaceCameraPos);
            o.k = half4(i.color.a, age, much * a * smoothstep(.35, 1.1, d) * (1 - AlpFog(ws).a * .6), 0); return o;
        }
        half3 Heat(half t) { return lerp(lerp(half3(1.55, 1.30, .72), half3(1.45, .56, .06), saturate(t * 2.6)), half3(.80, .10, .10), saturate(t * 1.7 - .6)); } // white gold, orange, deep red: it has to stand out on white snow
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r, r = saturate(1 - dot(i.uv.xy, i.uv.xy)), s = i.k.z;
            if (i.k.x < .17) { half b = saturate(r * 1.7 + (n - .5) * 2.2 - .25 - i.k.y * .35) * s; return half4(Heat(i.k.y + (1 - r) * .35) * b, b * .8); }
            if (i.k.x < .5) { half b = r * r * s * saturate(.6 + n); return half4(Heat(.25 + i.k.y * .6 + (1 - r) * .3) * b, b * .92); }
            if (i.k.x < .83) { half b = r * r * s * saturate(.5 + n); return half4(Heat(.22 + i.k.y * .6) * b, b * .9); }
            half g = r * r * r * s; return half4(half3(1.5, .82, .24) * g * .85, g * .30);
        }
        ENDHLSL
    }
} }
