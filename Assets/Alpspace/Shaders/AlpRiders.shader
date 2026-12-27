// The bars on the second board of the cable car: two columns of three riders, each bar as long as that rider's download. The numbers come from the
// graph (Cabin:r0 to r5, below 0: nobody), and glide to where they are said to be by nothing but their own small steps.
Shader "Alpspace/Riders" {
Properties { _Wide ("Width over height", Float) = 4.444 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Wide; CBUFFER_END
        float _AlpCar0, _AlpCar1, _AlpCar2, _AlpCar3, _AlpCar4, _AlpCar5;
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformObjectToHClip(i.vertex.xyz); o.uv = i.uv; return o; }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 p = float2(i.uv.x * _Wide * 3, (1 - i.uv.y) * 3); float half_ = _Wide * 1.5, col = step(half_, p.x), row = min(floor(p.y), 2), e = max(fwidth(p.y), 1e-4); // one row is one unit high
            float3 a = float3(_AlpCar0, _AlpCar2, _AlpCar4), b = float3(_AlpCar1, _AlpCar3, _AlpCar5); float3 c = lerp(a, b, col); float how = row < .5 ? c.x : row < 1.5 ? c.y : c.z;
            float2 q = float2(p.x - half_ * (col + .5), p.y - row - .76); float len = half_ * .5 - .42; const float r = .085; // the middle of the bar, its half length, its half height
            float d = length(float2(max(abs(q.x) - len, 0), q.y)) - r, fill = max(length(float2(max(abs(q.x) - len, 0), q.y)) - r * .62, q.x - lerp(-len - r, len + r, saturate(how)));
            half rim = saturate(.5 - (abs(d) - .012) / e), bed = saturate(.5 - d / e), on = saturate(.5 - fill / e); half3 done = how > .995 ? half3(.36, .92, .45) : half3(1, .80, .22);
            half4 o = half4(half3(.06, .04, .03), bed * .75); o = half4(lerp(o.rgb, half3(1, .92, .74), rim), max(o.a, rim * .8)); o = half4(lerp(o.rgb, done * (1 + .15 * q.y / r), on), max(o.a, on));
            o.a *= step(0, how); clip(o.a - .004); return o;
        }
        ENDHLSL
    }
} }
