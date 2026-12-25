// Confetti for the winners: a few hundred little cards in one mesh, thrown from two places and flown by this shader alone. The graph says when it
// began (_AlpCheer, on Unity's clock); after that nothing moves on the processor. Vertex: where it is thrown from. uv: corner, -1 to 1.
// uv1: two numbers of its own. Colour: the paper's, a a third number.
Shader "Alpspace/Confetti" {
Properties { _Lasts ("Seconds in the air", Float) = 8 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" }
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Lasts; CBUFFER_END
        float _AlpCheer;
        struct V { float4 pos : SV_POSITION; half3 col : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float a = i.light.x, b = i.light.y, c = i.color.a, t = _Time.y - _AlpCheer - b * .5, side = sign(i.vertex.z);
            float k = 1.6 + c, run = (1 - exp(-k * max(t, 0))) / k; // air stops paper quickly, then it sinks and swings
            float3 v = float3(-1.6 + 3.2 * frac(a * 7.3), 6.5 + 5.0 * c, -side * (1.0 + 6.0 * a));
            float3 p = i.vertex.xyz + v * run; p.y -= (.75 + .55 * b) * (max(t, 0) - run); p.xz += .16 * float2(sin(t * (2 + a * 2) + b * 40), cos(t * (1.6 + b * 2) + a * 40)) * saturate(t);
            float w = t * (5 + 6 * a) + b * 30, q = a * 40 + t * 1.7; float3 x = float3(cos(q), 0, sin(q)), n = float3(-sin(q) * cos(w), sin(w), cos(q) * cos(w)), y = cross(n, x);
            float size = (t > 0 && t < _Lasts && p.y > .02) ? saturate((_Lasts - t) * 2) : 0; // before, after and on the ground: nothing
            p += (x * i.uv.x * .016 + y * i.uv.y * .028) * size;
            o.pos = TransformWorldToHClip(TransformObjectToWorld(p)); o.col = i.color.rgb * (.62 + .5 * abs(n.y)); return o;
        }
        half4 frag(V i) : SV_Target { return half4(i.col, 1); }
        ENDHLSL
    }
} }
