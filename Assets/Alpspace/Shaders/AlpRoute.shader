// The way ahead on the cable car's board: the wire over its pylons, gold as far as we have come, a small cabin on it, and the goal at its end.
// The card has no depth, so the graph writes the number there: z scale is .01 + how far (0 to 1), and 2 more when the goal is the slope, not the hut.
Shader "Alpspace/Route" {
Properties { _Wide ("Width over height", Float) = 7 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" "DisableBatching"="True" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Wide; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half2 far_ : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); o.uv = i.uv;
            float4x4 m = GetObjectToWorldMatrix(); float z = length(float3(m._m02, m._m12, m._m22)) - .01; half s = step(1.5, z); o.far_ = half2(saturate(z - s * 2), s); return o; }
        #define ENDS (_Wide - 1.1)
        float Wire(float x) { float u = saturate((x - .4) / (ENDS - .4)) * 4, f = frac(u); return .30 + .36 * u / 4 - f * (1 - f) * .34 * step(u, 3.999); } // four spans, climbing
        float Box(float2 p, float2 h, float r) { p = abs(p) - h + r; return length(max(p, 0)) + min(max(p.x, p.y), 0) - r; }
        float Seg(float2 p, float2 a, float2 b) { p -= a; b -= a; return length(p - b * saturate(dot(p, b) / dot(b, b))); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 p = float2(i.uv.x * _Wide, i.uv.y); float e = max(fwidth(p.y), 1e-4); half4 o = 0; float at = lerp(.55, ENDS - .35, i.far_.x);
            #define INK(d, c) { half k = saturate(.5 - (d) / e); o = half4(lerp(o.rgb, c, k), max(o.a, k)); }
            half3 snow = half3(1, .97, .90), gold = half3(1, .80, .22);
            for (int n = 0; n < 5; n++) { float x = lerp(.4, ENDS, n * .25); INK(Seg(p, float2(x, 0), float2(x, Wire(x + (n > 3 ? -.001 : 0)))) - .016, snow * .62) }
            float on = step(.4, p.x) * step(p.x, ENDS), w = (p.y - Wire(p.x)) * .93; INK(max(abs(w) - .017, .5 - on), snow * .72) INK(max(max(abs(w) - .030, .5 - on), p.x - at), gold)
            float2 q = p - float2(at, Wire(at)); INK(Seg(q, 0, float2(0, -.12)) - .016, gold) INK(length(q) - .045, gold) INK(Box(q - float2(0, -.235), float2(.17, .125), .05), half3(.90, .13, .09)) INK(Box(q - float2(0, -.205), float2(.125, .05), .02), half3(.80, .92, 1))
            float2 g = p - float2(_Wide - .55, .16); half lit = .75 + .25 * step(.97, i.far_.x);
            if (i.far_.y < .5) { INK(Box(g - float2(0, .14), float2(.23, .15), .015), half3(.72, .36, .15) * lit) INK(max(dot(float2(abs(g.x), g.y - .55), float2(.62, .785)), .26 - g.y), snow) INK(Box(g - float2(.09, .15), float2(.055, .055), .01), gold) INK(Box(g - float2(-.09, .10), float2(.05, .10), .01), half3(.30, .14, .07)) }
            else { INK(max(dot(float2(abs(g.x + .06), g.y - .62), float2(.80, .60)), .0 - g.y), half3(.36, .50, .80) * lit) INK(max(dot(float2(abs(g.x + .06), g.y - .62), float2(.80, .60)), .40 + .05 * sin(g.x * 38) - g.y), snow) INK(Seg(g, float2(.32, 0), float2(.32, .50)) - .015, snow) INK(max(Box(g - float2(.20, .42), float2(.12, .08), .01), -9), half3(.90, .13, .09)) }
            clip(o.a - .004); return o;
        }
        ENDHLSL
    }
} }
