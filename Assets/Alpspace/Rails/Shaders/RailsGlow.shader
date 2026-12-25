// Light round a lamp: cards that turn to the eye. Place: the lamp. uv: corner. uv1: radius, seconds of its rhythm (0 always on). uv2: when in the rhythm it comes on, and for how long. Colour: its light; alpha 1 flashes while it is on.
Shader "Alpspace/Rails/Glow" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+5" }
    Pass {
        Blend One One
        ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "RailsKit.hlsl"
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 size : TEXCOORD1; float2 beat : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half2 q : TEXCOORD0; half3 col : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz), look = ws - _WorldSpaceCameraPos; float l = length(look); look /= max(l, .01); float t = RailTime(), on = 1;
            if (i.size.y > 0) { on = frac(t / i.size.y - i.beat.x) < i.beat.y; if (i.color.a > .5) on *= .25 + .75 * step(.45, frac(t * 1.7)); }
            float3 side = normalize(cross(float3(0, 1, 0), look)), up = cross(look, side); float r = i.size.x * (1 + l * .004) * (on > 0 ? 1 : 0);
            o.q = i.uv * 2 - 1; o.pos = TransformWorldToHClip(RailReach(ws - look * min(.45, l * .3) + (side * o.q.x + up * o.q.y) * r)); o.col = i.color.rgb * on * saturate(l * .3 - .3) * (1 - AlpFog(ws).a); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half g = saturate(1 - dot(i.q, i.q)); return half4(i.col * (g * g * g * .42 + pow(g, 26) * 1.5), 0); }
        ENDHLSL
    }
} }
