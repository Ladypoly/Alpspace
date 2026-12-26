// The boost level, lit into the board and the skis: a strip of light along both edges that fills from tail to nose, and three arrows on the nose, one for each third.
// It lies on the deck as one thin skin. The object's x scale carries the number: 1 + how full (0 to 1), and 2 more while the boost burns; the shader takes it out again.
// Mesh: uv x across the deck (-1 to 1), y metres along it from the middle, z half its width there, w half its length.
Shader "Alpspace/Boost" {
Properties { _Low ("Colour, empty end", Color) = (0,.50,1,1) _High ("Colour, full end", Color) = (1,.45,0,1) _Arrow ("Arrows: first one at, step, slant, half thickness", Vector) = (.415,.105,.55,.023) _Edge ("Width of the strips", Float) = .022 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-5" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Low, _High; float4 _Arrow; float _Edge; CBUFFER_END
        struct A { float4 vertex : POSITION; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 lamp : TEXCOORD1; half full : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21); float unit = max(length(Y), 1e-4), z = length(X) / unit - 1;
            float3 ws = float3(m._m03, m._m13, m._m23) + X / (z + 1) * i.vertex.x + Y * i.vertex.y + float3(m._m02, m._m12, m._m22) * i.vertex.z; o.pos = TransformWorldToHClip(ws); o.uv = i.uv;
            half burn = step(1.5, z), k = saturate(z - burn * 2), ready = smoothstep(.93, .97, k);
            o.full = k; o.lamp = half4(lerp(_Low.rgb, _High.rgb, smoothstep(.62, .95, k)) * (1 + ready * .4 * (.5 + .5 * sin(_Time.y * 6.5)) + burn * .3), burn); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float x = abs(i.uv.x) * i.uv.z, z = i.uv.y, rim = (1 - abs(i.uv.x)) * i.uv.z, px = max(fwidth(z), fwidth(rim)) + 1e-5;
            float strip = abs(rim - .5 * _Edge) - .36 * _Edge; half stripOn = saturate((i.full * 2 * i.uv.w - i.uv.w - z) / px + .5) * step(.004, i.full);
            float q = (z + x * _Arrow.z - _Arrow.x) / _Arrow.y; float n = clamp(round(q), 0, 2), reach = i.uv.z * .60;
            float arrow = max(abs(q - n) * _Arrow.y - _Arrow.w, x - reach); half arrowOn = saturate((saturate(i.full * 3 - n) * reach * 1.02 - x) / px + .5) * step(.004, i.full * 3 - n);
            half run = i.lamp.a * saturate(sin(z * 16 + _Time.y * 15)); // light runs back along the deck while it burns
            float mid = _Arrow.x + _Arrow.y - reach * _Arrow.z * .5, plate = max(abs(z - mid) - _Arrow.y - reach * _Arrow.z * .5 - .034, x - reach - .012); // a dark glass under the arrows, so they read on every print
            half a = saturate(.5 - strip / px), b = saturate(.5 - arrow / px), bed = saturate(.5 - (min(strip - .005, plate)) / px);
            half on = max(a * stripOn, b * arrowOn), glow = max(exp(-max(strip, 0) * 90) * stripOn, exp(-max(arrow, 0) * 90) * arrowOn) * (1 - on) * .5;
            half3 c = lerp(half3(.012, .018, .035), half3(.07, .10, .16), max(a, b)); // glass, and lamps that are off
            c = lerp(c, i.lamp.rgb + run * .5, on) + i.lamp.rgb * glow; half cover = max(bed * .95, on);
            return half4(c * max(cover, glow), cover);
        }
        ENDHLSL
    }
} }
