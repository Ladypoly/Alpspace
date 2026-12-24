// The boost meter: three slanted segments on one flat card. The card has no depth, so the ride's graph writes the number there:
// the object's z scale is .01 + how full (0 to 1), and 2 more while the boost burns.
Shader "Alpspace/Meter" {
Properties { _Low ("Colour, empty end", Color) = (.16,.72,1,1) _High ("Colour, full end", Color) = (1,.80,.16,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Overlay" "DisableBatching"="True" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Low, _High; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 full : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.pos = TransformObjectToHClip(i.vertex.xyz); o.uv = i.uv;
            float4x4 m = GetObjectToWorldMatrix(); float z = length(float3(m._m02, m._m12, m._m22)) - .01;
            half burn = step(1.5, z), k = saturate(z - burn * 2);
            o.full = half3(k, burn, smoothstep(.93, .97, k) * (.65 + .35 * sin(_Time.y * 7)));
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            // the card is 6.6 times as wide as high; everything leans forward by half its height
            float x = i.uv.x * 6.6 - i.uv.y * .5, w = 6.1 / 3, px = fwidth(x);
            float s = floor(x / w), in_ = x - s * w; half on = step(0, s) * step(s, 2);
            float edge = min(min(in_ - .05, w - .05 - in_), min(i.uv.y - .04, .96 - i.uv.y)); // to the nearest side of its segment
            half shape = saturate(edge / px + .5) * on, inner = saturate((edge - .09) / px + .5);
            half fill = saturate((i.full.x * 6.1 - x) / px + .5) * inner, t = saturate(x / 6.1);
            half3 c = lerp(_Low.rgb, _High.rgb, t * t); c *= .86 + .3 * i.uv.y;
            c = lerp(c, half3(1, .97, .85), saturate(i.full.z * .55 + i.full.y * (.35 + .35 * sin(x * 5 - _Time.y * 26))));
            half tip = saturate(1 - abs(i.full.x * 6.1 - x) * 7) * inner * step(.02, i.full.x); // where the level stands
            half3 back = lerp(lerp(half3(.95, .97, 1), half3(1, .86, .35), i.full.z), half3(.05, .08, .20), inner);
            half4 o = half4(lerp(back, c + tip * .5, fill), shape * lerp(lerp(.85, .55, inner), 1, fill));
            return o;
        }
        ENDHLSL
    }
} }
